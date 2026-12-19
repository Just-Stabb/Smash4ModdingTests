#!/usr/bin/env python3
"""Reads an ASBR effect xfbin (CODEeff1.xfbin, or any xfbin holding effect models) for porting its effects: what each
effect is made of, how it is drawn, its colours and how it animates. Read only; nothing in a file is executed.

  python3 -I tools/asbr_eff_info.py FILE.xfbin [--only SUBSTR ...] [--json] [--png OUT_DIR]

Per texture: size, format, how much of it is covered (alpha), its colour (the alpha-weighted mean of the covered
texels, and the brightest covered texel), and with --png the decoded image in OUT_DIR (keep that outside the
repository: it is game data). Per clump: the bones (rest position), each model's meshes (vertices, triangles, bounds,
the bones a skinned mesh is weighted to, vertex colour / alpha, the NUD blend, cull and NU_ properties) and each
nuccChunkMaterial (glare, alpha byte, its float block, its textures). Per animation (nuccChunkAnm): length, loop, the
clumps it moves, which bone channels change, and every material curve that changes (min / max / first / last value,
with its period when it repeats). Particle, Billboard and Trail chunks are listed with the bones and pieces their page
uses, from its references and its page map. Each nuccChunkParticle's body is decoded as the game's code reads it
(docs/asbr-particle-code.md): per emitter record its piece, emission (burst / rate, the on / off keys), shape, life,
speed, rotation, fade, the three scale and colour keys with their middle times; for a billboard piece its tracks (UV
offset / scale etc., one sample every 2 Smash frames), its own mesh's extents and NUD blend, and the half extents it is
drawn at (mesh x scale key x --group-scale; Smash units = cm / 10). --only keeps the textures / clumps / animations /
chunks whose name contains one of the strings. See docs/asbr-stand-effects.md and docs/asbr-particle-code.md.

  python3 -I tools/asbr_eff_info.py ecmn.xfbin --only ecmn_stand_start00 [--group-scale 0.8]
"""
import argparse
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import xfbin as X  # noqa: E402

CHANNELS = {0: 'location', 1: 'rotation', 2: 'scale', 3: 'visibility'}


def _r(v, n=3):
    return [round(float(x), n) for x in v]


def _keep(name, only):
    return not only or any(s in name for s in only)


def texture_info(c, png_dir=None):
    t = X.parse_texture(c)
    out = dict(name=c.name, width=t.get('width'), height=t.get('height'), format=t.get('format_name'))
    if not t.get('nut') or 'error' in t:
        out['error'] = t.get('error', 'no NTP3 data')
        return out
    try:
        img = X.decode_ntp3(t['nut'])
    except Exception as e:  # noqa: BLE001 - report and go on (unknown formats)
        out['error'] = str(e)
        return out
    rgb = img[..., :3].astype(np.float64)
    a = img[..., 3].astype(np.float64) / 255
    lum = rgb.mean(-1) / 255
    covered = a > 0.02
    out['alpha_mean'] = round(float(a.mean()), 3)
    out['covered'] = round(float(covered.mean()), 3)
    if covered.any():
        w = a[covered]
        out['colour_alpha_weighted'] = '#%02X%02X%02X' % tuple(int(round(x)) for x in
                                                               (rgb[covered] * w[:, None]).sum(0) / w.sum())
        # the brightest covered texel (by luminance x alpha): the colour an additive effect peaks at
        k = np.argmax(np.where(covered, lum * a, -1))
        y, x = divmod(int(k), img.shape[1])
        out['brightest'] = '#%02X%02X%02X a=%d' % (img[y, x, 0], img[y, x, 1], img[y, x, 2], img[y, x, 3])
    out['grey'] = bool(np.abs(rgb[..., 0] - rgb[..., 1]).max() < 12 and np.abs(rgb[..., 1] - rgb[..., 2]).max() < 12)
    if png_dir:
        from PIL import Image
        os.makedirs(png_dir, exist_ok=True)
        p = os.path.join(png_dir, c.name.replace('#', '_') + '.png')
        Image.fromarray(img, 'RGBA').save(p)
        out['png'] = p
    return out


def nud_material(mt):
    props = {p['name']: _r(p['values'], 4) for p in mt['props'] if p['name']}
    return dict(shader='0x%X' % mt['flags'], src=mt['src'], dst=mt['dst'], alpha_test=mt['alpha_test'],
                cull=mt['cull'], textures=[dict(wrap_s=t['wrap_s'], wrap_t=t['wrap_t']) for t in mt['textures']],
                props=props)


def clump_info(cl):
    bones = cl['bones']
    out = dict(name=cl['name'], path=cl['path'],
               bones=[dict(name=b['name'], parent=bones[b['parent']]['name'] if b['parent'] >= 0 else None,
                           pos=_r(b['pos']), rot=_r(b['rot']), scale=_r(b['scale'])) for b in bones],
               models=[])
    for m in X.all_models(cl):
        md = dict(name=m.name, type=m.type)
        if m.type == 'nuccChunkModel' and m.data:
            p = m.parsed()
            md['mesh_bone'] = bones[p['mesh_bone']]['name'] if p['mesh_bone'] < len(bones) else p['mesh_bone']
            md['materials'] = []
            for mc in p['materials']:
                mm = mc.parsed() if mc.data else None
                if mm:
                    md['materials'].append(dict(name=mc.name, glare=round(mm['glare'], 4), alpha_byte=mm['alpha'],
                                                floats=_r(mm['floats'], 4),
                                                textures=[[t.name for t in g] for g in mm['textures']]))
            md['meshes'] = []
            for g in (p['nud'] or {}).get('groups', []):
                for me in g['meshes']:
                    pos = me['pos']
                    d = dict(group=g['name'], vertices=len(pos), triangles=len(me['faces']),
                             bounds=[_r(pos.min(0), 1), _r(pos.max(0), 1)])
                    if me['bone_ids'] is not None:
                        used = np.unique(me['bone_ids'][me['weights'] > 0])
                        d['skinned_to'] = [bones[i]['name'] if i < len(bones) else int(i) for i in used]
                    if me['color'] is not None:
                        col = me['color']
                        d['vertex_rgb_mean'] = _r(col[:, :3].mean(0))
                        d['vertex_alpha'] = dict(min=round(float(col[:, 3].min()), 3),
                                                 max=round(float(col[:, 3].max()), 3),
                                                 mean=round(float(col[:, 3].mean()), 3))
                    d['uv_bounds'] = [[_r(uv.min(0)), _r(uv.max(0))] for uv in me['uv']]
                    d['nud_materials'] = [nud_material(mt) for mt in me['materials']]
                    md['meshes'].append(d)
        out['models'].append(md)
    return out


def _period(v):
    """the smallest p > 0 (in keys) with v[i + p] == v[i] for every i, if the curve repeats; else None"""
    n = len(v)
    for p in range(1, n // 2 + 1):
        if np.allclose(v[p:], v[:-p], atol=1e-4):
            return p
    return None


def anim_info(c):
    a = X.parse_anm(c)
    out = dict(name=c.name, frames=a['frames'], loop=a['loop'],
               clumps=[dict(clump=cl['name'], instance=cl['ref_name'], bones=len(cl['bones'])) for cl in a['clumps']],
               bones={}, materials={})
    for e in a['entries']:
        if e['kind'] not in ('bone', 'material'):
            continue
        for cv in e['curves']:
            fr, vals = X.curve_keys(cv, a['frame_size'])
            if not len(vals):
                continue
            changes = len(vals) > 1 and not np.allclose(vals, vals[0], atol=1e-4)
            if e['kind'] == 'bone':
                ch = CHANNELS.get(cv['index'], cv['index'])
                if changes or ch == 'visibility':
                    out['bones'].setdefault(e['name'], {})[ch] = dict(
                        keys=len(vals), first=_r(vals[0]), last=_r(vals[-1]), min=_r(vals.min(0)), max=_r(vals.max(0)))
            else:
                d = out['materials'].setdefault(e['name'], {})
                v = vals[:, 0]
                if changes:
                    d[cv['index']] = dict(keys=len(v), first=round(float(v[0]), 4), last=round(float(v[-1]), 4),
                                          min=round(float(v.min()), 4), max=round(float(v.max()), 4),
                                          period_frames=(lambda p: p and round(p * a['frame_size'] / X.TICKS, 2))(
                                              _period(v)))
                else:
                    d[cv['index']] = round(float(v[0]), 4)
    return out


def other_info(c):
    refs = c.page.refs() if c.page else []
    # a Particle page with no references still lists the pieces it uses in its page map
    mis = [mi for _, mi in refs] + ([c.page.map_index(i) for i in range(c.page.size)] if c.page else [])
    effects = sorted({c.xf.maps[mi][2] for mi in mis if c.xf.maps[mi][0] in
                      ('nuccChunkAnm', 'nuccChunkBillboard', 'nuccChunkModel', 'nuccChunkTexture', 'nuccChunkClump',
                       'nuccChunkTrail')} - {c.name})
    bones = sorted({n for n, mi in refs if c.xf.maps[mi][0] == 'nuccChunkCoord'} |
                   {c.xf.maps[mi][2] for mi in mis if c.xf.maps[mi][0] == 'nuccChunkCoord'})
    return dict(type=c.type, name=c.name, size=len(c.data), page_effects=effects, page_bones=bones)


# ---------------------------------------------------------------- nuccChunkParticle / nuccChunkBillboard bodies
# Read from the game's code (docs/asbr-particle-code.md has the addresses: Switch main.bin, and the DRM-free PC exe for
# the blend tables). Big-endian, as the rest of an xfbin.
PARTICLE_RECORD = 0xD0     # file record; S (the record's body) = record + 0x10
PARTICLE_TABLE1 = 0x28     # the records start after the 0x28-byte header (5 x {u32, u16 count, u16 bytes})
SHAPES = {0: 'point', 1: 'flat ring (radius)', 2: 'sphere (radius, 1 if 0)', 3: 'shape 3 (0x756494 mode 0)',
          4: 'shape 4 (0x756494 mode 1)', 5: 'shape 5 (0x756494 mode 2)'}
VELOCITY = {0: 'outward from the centre', 1: 'inward', 2: 'random direction', 3: 'cone about +Y'}
ROTATION = {0: 'none', 1: 'random on each axis in [-pi, pi]', 2: 'along its motion', 3: 'random about y, along its motion'}
PIECES = {1: 'model', 2: 'anm', 5: 'billboard'}
# S fields: (offset, struct format, name)
S_FIELDS = [
    (0x00, 'B', 'emission'), (0x01, 'b', 'shape'), (0x02, 'b', 'velocity_mode'), (0x03, 'b', 'attach_mode'),
    (0x04, 'b', 'rotation_mode'), (0x05, 'B', 'fps_byte'), (0x06, 'H', 'flags'), (0x08, 'I', 'field_mask'),
    (0x0C, 'h', 'duration'), (0x10, 'f', 'count'), (0x14, 'f', 'radius'), (0x18, 'f', 'radius_random'),
    (0x1C, 'H', 'life'), (0x20, 'f', 'life_random'), (0x24, 'f', 'speed'), (0x28, 'f', 'speed_random'),
    (0x2C, 'f', 'cone_a'), (0x30, 'f', 'cone_b'), (0x34, 'f', 'cone_a_widen'), (0x38, 'f', 'cone_b_widen'),
    (0x3C, 'f', 'fade_in'), (0x40, 'f', 'fade_out'), (0x44, 'f', 'field_response'),
    (0x48, 'f', 'field_response_random'), (0x4C, '3f', 'scale0'), (0x58, '3f', 'scale_random'),
    (0x64, '3f', 'scale1'), (0x70, '3f', 'scale2'), (0x7C, 'f', 'scale_mid'), (0x80, '4f', 'colour0'),
    (0x90, '4f', 'colour1'), (0xA0, '4f', 'colour2'), (0xB0, 'f', 'colour_mid'),
]
# nuccChunkBillboard tracks, in data order: (letter, flag bit of its 2-bit count field, floats a sample, meaning)
BB_TRACKS = [('A', 1, 3, 'position offset'), ('B', 3, 1, 'angle'), ('C', 5, 2, 'size'), ('D', 7, 1, 'alpha'),
             ('E', 9, 2, 'tex0 UV offset'), ('F', 11, 2, 'tex0 UV scale'), ('G', 19, 1, 'material +0x2D4'),
             ('H', 21, 1, 'material +0x2D8'), ('I', 13, 1, 'material +0x2DC'), ('J', 15, 2, 'tex1 UV offset'),
             ('K', 17, 2, 'tex1 UV scale'), ('L', 23, 1, 'material +0x2E4 (/255)'), ('M', 25, 1, 'material +0x2E8')]
BB_TICKS_PER_SECOND = 3000  # a billboard steps 3000 / 60 = 50 ticks per 30 fps particle frame
# blend presets picked by a NUD material's dst nibbles (low: colour, high: alpha): (src factor, op, dst factor)
_F = ['ZERO', 'ONE', 'SRC_COLOR', 'INV_SRC_COLOR', 'SRC_ALPHA', 'INV_SRC_ALPHA', 'DST_COLOR', 'INV_DST_COLOR',
      'DST_ALPHA', 'INV_DST_ALPHA', 'SRC_ALPHA_SAT']
BLEND_COLOUR = [(1, 'ADD', 0), (4, 'ADD', 5), (4, 'ADD', 1), (4, 'REV_SUB', 1), (0, 'ADD', 4), (4, 'REV_SUB', 4),
                (8, 'ADD', 9), (8, 'ADD', 1), (8, 'REV_SUB', 1), (8, 'ADD', 0), (6, 'ADD', 0), (1, 'ADD', 5),
                (1, 'ADD', 1)]
BLEND_ALPHA = BLEND_COLOUR[:9] + [(0, 'ADD', 1), (0, 'ZERO', 0)] + BLEND_COLOUR[11:]
BLEND_NAMES = {0: 'opaque', 1: 'alpha blend', 2: 'additive', 3: 'subtractive', 10: 'multiply', 11: 'premultiplied',
               12: 'one + one'}


def nud_blend(dst):
    """a NUD material's dst -> the colour / alpha blend presets it picks"""
    def one(tab, i):
        if i >= len(tab):
            return 'preset %d (unknown)' % i
        s, op, d = tab[i]
        return '%s %s %s' % (_F[s], op, _F[d]) if op != 'ZERO' else 'ZERO'
    c, a = dst & 0xF, (dst >> 4) & 0xF
    return dict(colour_preset=c, colour=one(BLEND_COLOUR, c), colour_name=BLEND_NAMES.get(c, ''),
                alpha_preset=a, alpha=one(BLEND_ALPHA, a))


def parse_particle_record(d, o):
    """one 0xD0 file record at o -> its fields (S = o + 0x10)"""
    ref, index, u8, u12 = struct.unpack_from('>4I', d, o)
    s = o + 0x10
    rec = dict(owner_ref=ref, index=index, head_8=u8, head_c=u12)
    for off, fmt, name in S_FIELDS:
        v = struct.unpack_from('>' + fmt, d, s + off)
        rec[name] = v[0] if len(v) == 1 else list(v)
    rec['tail'] = d[s + 0xB4:s + 0xC0].hex()
    rec['fps'] = rec['fps_byte'] & 0x3F
    return rec


def parse_particle(d):
    """a nuccChunkParticle body -> header groups, records, piece table, node table, emission keys"""
    groups = [struct.unpack_from('>IHH', d, 8 * i) for i in range(5)]
    out = dict(groups=[dict(word=g[0], count=g[1], bytes=g[2]) for g in groups], records=[], pieces=[], nodes=[],
               emission=[])
    o = PARTICLE_TABLE1
    n1, b1 = groups[0][1], groups[0][2]
    stride1 = b1 // n1 if n1 else PARTICLE_RECORD
    for i in range(n1):
        out['records'].append(parse_particle_record(d, o + i * stride1))
    o += b1
    n2, b2 = groups[1][1], groups[1][2]
    for i in range(n2):
        e = struct.unpack_from('>8I', d, o + i * (b2 // n2))
        out['pieces'].append(dict(ref=e[0], record=e[1], hash=e[4], piece_type=e[7], raw=list(e)))
    o += b2
    n3, b3 = groups[2][1], groups[2][2]
    for i in range(n3):
        st = b3 // n3
        w = struct.unpack_from('>%dI' % (st // 4), d, o + i * st)
        out['nodes'].append(dict(coord_ref=w[0], record=w[1], clump_ref=w[12] if len(w) > 12 else None, raw=list(w)))
    o += b3 + groups[3][2]
    end = o + groups[4][2]
    # one entry a record: {u32 n, n keys}, padded to 8 bytes (the loader's step, 0x70D7C8: 2 words if n is 0, else
    # ((4n + 11) >> 2) & ~1)
    while o + 4 <= end and len(out['emission']) < n1:
        n = struct.unpack_from('>I', d, o)[0]
        if 4 + 4 * n > end - o:
            raise ValueError('emission table: %d keys at 0x%X run past the table' % (n, o))
        keys = struct.unpack_from('>%dI' % n, d, o + 4)
        out['emission'].append([dict(ms=k & 0x0FFFFFFF, start=bool(k >> 31 & 1), flag30=bool(k >> 30 & 1))
                                for k in keys])
        o += 4 * (2 if n == 0 else ((4 * n + 11) >> 2) & ~1)
    return out


def parse_billboard(d):
    """a nuccChunkBillboard body -> header and its tracks ({letter: [sample, ...]})"""
    ref, flags, count, _z, ticks = struct.unpack_from('>IIHHI', d, 0)
    o, tracks = 0x10, {}
    for letter, bit, w, meaning in BB_TRACKS:
        k = flags >> bit & 3
        n = (0, 1, count, count)[k]  # 0 / 1: rodata 0xF11D60's first two entries (read as 0 and 1)
        vals = [list(struct.unpack_from('>%df' % w, d, o + 4 * w * j)) for j in range(n)]
        o += 4 * w * n
        if letter == 'L':
            vals = [[v / 255 for v in s] for s in vals]
        tracks[letter] = dict(meaning=meaning, samples=[v[0] if w == 1 else v for v in vals])
    return dict(model_ref=ref, flags=flags & 0x7FFFFFF, samples=count, ticks_per_sample=ticks,
                game_frames_per_sample=ticks / (BB_TICKS_PER_SECOND / 60) * 2, tracks=tracks, used_bytes=o)


def key_at(k0, k1, k2, mid, t):
    """ASBR's three-key curve (0x754290): piecewise linear, k1 at the fraction mid of the life"""
    k0, k1, k2 = (np.asarray(k, float) for k in (k0, k1, k2))
    t = min(max(t, 0.0), 1.0)
    if t <= 0:
        return k0
    if t < mid:
        return k0 + (k1 - k0) * (t / mid if mid > 0 else 1.0)
    return k1 + (k2 - k1) * ((t - mid) / (1 - mid) if mid < 1 else 0.0)


def fade_at(fade_in, fade_out, t):
    """the alpha factor: up over the first fade_in of the life, down over the last fade_out (0x754794 / 0x753F58)"""
    f = 1.0
    if fade_in > 0 and t < fade_in:
        f = t / fade_in
    if fade_out > 0 and t > 1 - fade_out:
        f = min(f, (1 - t) / fade_out)
    return max(f, 0.0)


def _model_extent(c):
    """a billboard's own mesh: half extents (x, y) in cm and its NUD blend"""
    try:
        p = c.parsed()
    except Exception:  # noqa: BLE001
        return None
    lo, hi, mats = np.full(3, np.inf), np.full(3, -np.inf), []
    for g in (p.get('nud') or {}).get('groups', []):
        for me in g['meshes']:
            lo, hi = np.minimum(lo, me['pos'].min(0)), np.maximum(hi, me['pos'].max(0))
            mats += [(mt['src'], mt['dst'], mt['cull']) for mt in me['materials']]
    if not np.isfinite(lo).all():
        return None
    half = [round(float(max(abs(lo[k]), abs(hi[k]))), 2) for k in (0, 1)]
    return dict(min=_r(lo, 2), max=_r(hi, 2), half_cm=half,
                materials=[dict(src=s, dst=dd, cull=cu, blend=nud_blend(dd)) for s, dd, cu in mats])


def particle_info(c, group_scale=1.0):
    p = parse_particle(c.data)
    out = dict(type=c.type, name=c.name, size=len(c.data), records=[])
    piece_of = {e['record']: e for e in p['pieces']}
    for i, r in enumerate(p['records']):
        e = piece_of.get(r['index'], {})
        piece = c.ref(e['ref']) if e and c.page else None
        rec = dict(r)
        rec['piece'] = piece.name if piece else None
        rec['piece_type'] = PIECES.get(e.get('piece_type'), e.get('piece_type'))
        rec['emission_keys'] = p['emission'][i] if i < len(p['emission']) else []
        if piece is not None and piece.type == 'nuccChunkBillboard' and piece.data:
            bb = parse_billboard(piece.data)
            model = piece.ref(bb['model_ref']) if piece.page else None
            ext = _model_extent(model) if model is not None and model.type == 'nuccChunkModel' else None
            rec['billboard'] = dict(samples=bb['samples'], flags='0x%07X' % bb['flags'],
                                    game_frames_per_sample=bb['game_frames_per_sample'],
                                    tracks={k: v for k, v in bb['tracks'].items() if v['samples']}, mesh=ext)
            if ext:
                # what is drawn: the mesh x the scale key (x, y) x the group scale; cm, and Smash units (x 0.1)
                rec['half_cm'] = [[round(ext['half_cm'][a] * k[a] * group_scale, 1) for a in (0, 1)]
                                  for k in (r['scale0'], r['scale1'], r['scale2'])]
        out['records'].append(rec)
    return out


def particle_text(o):
    lines = ['%s %s (%d bytes)' % (o['type'], o['name'], o['size'])]
    for r in o['records']:
        life = r['life']
        lines.append('  record %d: %s %s' % (r['index'], r['piece_type'], r['piece']))
        em = ('burst of %g' % r['count']) if r['emission'] == 1 else ('%g a second' % r['count'])
        keys = ', '.join('%s %d ms' % ('on' if k['start'] else 'off', k['ms']) for k in r['emission_keys'])
        lines.append('    emission %s (%s); duration %s; shape %s, radius %g, radial random %g' % (
            em, keys, 'unlimited' if r['duration'] < 0 else r['duration'], SHAPES.get(r['shape'], r['shape']),
            r['radius'], r['radius_random']))
        lines.append('    life %d particle frames (%d Smash frames at 60 fps) x (1 + rand %g); fps %d; flags 0x%X%s' % (
            life, 2 * life, r['life_random'], r['fps'], r['flags'], '' if r['flags'] & 2 else ' (colour keys unused: RGB 1)'))
        lines.append('    velocity %s, speed %g x (1 + rand %g); cone %g / %g (widen %g / %g); rotation %s' % (
            VELOCITY.get(r['velocity_mode'], r['velocity_mode']), r['speed'], r['speed_random'], r['cone_a'],
            r['cone_b'], r['cone_a_widen'], r['cone_b_widen'], ROTATION.get(r['rotation_mode'], r['rotation_mode'])))
        lines.append('    fade in %g / out %g of the life; field mask 0x%X, response %g + rand %g' % (
            r['fade_in'], r['fade_out'], r['field_mask'], r['field_response'], r['field_response_random']))
        lines.append('    scale %s -> %s (at %.3f) -> %s; random %s (%s)' % (
            _r(r['scale0']), _r(r['scale1']), r['scale_mid'], _r(r['scale2']), _r(r['scale_random']),
            'per axis' if r['flags'] & 1 else 'uniform'))
        lines.append('    colour %s -> %s (at %.3f) -> %s' % (
            _r(r['colour0']), _r(r['colour1']), r['colour_mid'], _r(r['colour2'])))
        bb = r.get('billboard')
        if bb:
            lines.append('    billboard: %d samples, one every %g Smash frames, flags %s' % (
                bb['samples'], bb['game_frames_per_sample'], bb['flags']))
            for k, t in bb['tracks'].items():
                v = t['samples']
                if len(v) and not all(np.allclose(x, v[0]) for x in v):
                    lines.append('      %s %s: %s' % (k, t['meaning'], [_r(x) if isinstance(x, list) else round(x, 3)
                                                                         for x in v]))
                else:
                    lines.append('      %s %s: %s (constant)' % (k, t['meaning'], _r(v[0]) if isinstance(v[0], list)
                                                                  else round(v[0], 3)))
            m = bb['mesh']
            if m:
                lines.append('    mesh %s .. %s cm (half extents x / y %s cm); %s' % (m['min'], m['max'], m['half_cm'], '; '.join(
                    'src %d dst %d (%s: %s / alpha %s) cull 0x%X' % (x['src'], x['dst'], x['blend']['colour_name'],
                                                                     x['blend']['colour'], x['blend']['alpha'], x['cull'])
                    for x in m['materials'])))
                lines.append('    drawn half extents x / y at the three keys (mesh x scale key x group scale): %s cm = '
                             '%s Smash units' % (r['half_cm'], [[round(v / 10, 2) for v in x] for x in r['half_cm']]))
    return '\n'.join(lines)


def info(path, only=(), png_dir=None, group_scale=1.0):
    xf = X.load(path)
    out = dict(file=os.path.basename(path))
    out['textures'] = [texture_info(c, png_dir) for c in xf.of_type('nuccChunkTexture') if _keep(c.name, only)]
    out['clumps'] = [clump_info(cl) for cl in xf.clumps() if _keep(cl['name'], only)]
    out['animations'] = [anim_info(c) for c in xf.anms() if _keep(c.name, only)]
    out['particles'] = [other_info(c) for c in xf.chunks
                        if c.type in ('nuccChunkParticle', 'nuccChunkBillboard', 'nuccChunkTrail') and _keep(c.name, only)]
    out['particle_bodies'] = [particle_info(c, group_scale) for c in xf.chunks
                              if c.type == 'nuccChunkParticle' and c.data and _keep(c.name, only)]
    return out


def text(o):
    lines = ['%s' % o['file']]
    for t in o['textures']:
        lines.append('texture %(name)s: %(width)sx%(height)s %(format)s' % t + (
            '  covered %.0f%%, alpha mean %.2f, colour %s, brightest %s%s' % (
                100 * t['covered'], t['alpha_mean'], t.get('colour_alpha_weighted'), t.get('brightest'),
                ', grey' if t['grey'] else '') if 'covered' in t else '  (%s)' % t.get('error')))
    for cl in o['clumps']:
        lines.append('clump %s: %d bones' % (cl['name'], len(cl['bones'])))
        for b in cl['bones']:
            lines.append('  bone %-34s parent %-30s pos %s rot %s' % (b['name'], b['parent'], b['pos'], b['rot']))
        for m in cl['models']:
            lines.append('  model %s (%s) mesh bone %s' % (m['name'], m['type'], m.get('mesh_bone')))
            for mm in m.get('materials', []):
                lines.append('    material %(name)s glare %(glare)s alpha byte %(alpha_byte)s floats %(floats)s '
                             'textures %(textures)s' % mm)
            for me in m.get('meshes', []):
                lines.append('    mesh %s: %d vertices, %d triangles, bounds %s%s' % (
                    me['group'], me['vertices'], me['triangles'], me['bounds'],
                    ', skinned to %s' % me['skinned_to'] if 'skinned_to' in me else ''))
                if 'vertex_alpha' in me:
                    lines.append('      vertex rgb %s alpha %s' % (me['vertex_rgb_mean'], me['vertex_alpha']))
                for nm in me['nud_materials']:
                    lines.append('      nud %(shader)s src %(src)s dst %(dst)s cull %(cull)s props %(props)s' % nm)
    for a in o['animations']:
        lines.append('anim %s: %g frames, loop %d, clumps %s' % (
            a['name'], a['frames'], a['loop'], ', '.join('%s as %s' % (c['clump'], c['instance']) for c in a['clumps'])))
        for b, chs in a['bones'].items():
            for ch, d in chs.items():
                lines.append('  bone %s %s: %s' % (b, ch, d))
        for m, cvs in a['materials'].items():
            lines.append('  material %s: %s' % (m, cvs))
    for p in o['particles']:
        lines.append('%s %s (%d bytes): effects %s; bones %s' % (
            p['type'], p['name'], p['size'], p['page_effects'], p['page_bones']))
    for p in o.get('particle_bodies', []):
        lines.append(particle_text(p))
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('file')
    ap.add_argument('--only', nargs='+', default=())
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--png', metavar='OUT_DIR', help='write the decoded textures here (outside the repository)')
    ap.add_argument('--group-scale', type=float, default=1.0,
                    help="the effect group's scale for the drawn sizes (standAuraScale: 0.8 for Highway Star)")
    args = ap.parse_args()
    o = info(args.file, args.only, args.png, args.group_scale)
    print(json.dumps(o, indent=1) if args.json else text(o))


if __name__ == '__main__':
    main()
