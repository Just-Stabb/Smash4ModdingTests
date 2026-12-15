#!/usr/bin/env python3
"""An ASBR character's model (CyberConnect2 xfbin: NDP3 meshes, NTP3 textures) as a Smash 4 fighter's or article's
model folders on a base's (fighters/yuya/model.json; README "Phase 2: models").

  python3 -I tools/asbr_model.py CONFIG.json SRC_DIR BASE_MODEL_DIR OUT_DIR [--only body,tico]

CONFIG.json     fighters/NAME/model.json: per model ("body", "tico") the source xfbin, the base folder, the bone map
                (tools/xfbin_skeleton.py), the base mesh slots our meshes go into, each material's template, the
                colour sets and which costume takes which
SRC_DIR         the character's xfbins (read only, never executed; run with python3 -I)
BASE_MODEL_DIR  the base fighter's vanilla model folder (fighter/rosetta/model: body/c00, tico/c00)
OUT_DIR         gets fighter/NAME/model/<out>/cNN (and lNN for the body: copies, M6) and skeleton.json beside them

Each folder: model.vbn / model.jtb (xfbin_skeleton), model.nud, model.nut, metal.nud, the base's other files (moi,
mta, flp, ik, xmb, nhb, material animation pacs), an empty model.sb (no swing bones; no model.sbwl).

Meshes. Positions in bind space: scale x A x the source's rest position (A: Z up -> Y up); normals turned by A;
tangents from the UVs. Every vertex skinned (bind 4, four bones, byte weights summing to 255) on our bones (a dropped
source bone's weight to its nearest kept ancestor; none on TransN / RotN: HipN). The base's mesh list is kept by name
and order (model.moi, the material animations name them): the slots the config names take our polygons, the others
one empty triangle.

Materials, as tools/ultimate_fighter.py maps an Ultimate port's: the base's body material (0x9A011063, colour /
normal / the system ramp) or its skin material (0x9A211067, a copy of its skin ramp in our .nut). Textures:
  colour   the material's first texture (t_..._d_#0), taken from the costume's colour set (t_..._d_#N in CODEcolN)
  normal   its _n (ASBR's are tangent space with Z in blue, as Smash 4's), alpha 255 (no occlusion map)
  eyes     ASBR draws the iris (second texture, UV set 1, alpha) over the eye white (first texture, UV set 0): baked
           into one texture (the iris over the white's colour in that colour set, rolled by half), UVs = UV set 1 +
           0.5 (xfbin_to_fbx.bake_layers; the eye white is flat)
  cut-outs a material whose colour texel at a triangle's centre has alpha < 128 somewhere (Yuya's eyelash cards) is
           alpha-tested (518, ref 128), as ASBR draws them (docs/xfbin-conversion.md, "Eyelashes")
  specular neutral (white) at the material's mean _s level (ASBR's specular map; Rosalina's body material's own is a
           green-blue tint); the opaque one's occlusion floor neutral grey; the skin material's tints kept (a human's)
Textures: power-of-two sizes up to 1024 (ultimate_fighter.Textures), BC3 with alpha / BC1, ids from
tools/fighter_texture_ids.py (body cNN, the article's block).
"""
import argparse
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import nud  # noqa: E402
import nut  # noqa: E402
import xfbin  # noqa: E402
import xfbin_skeleton as XS  # noqa: E402
import xfbin_to_fbx as XF  # noqa: E402
import ultimate_fighter as UF  # noqa: E402
import fighter_texture_ids as FT  # noqa: E402

WHITE = 127
EMPTY_SB = os.path.join(ROOT, 'reference', 'enemy_model_defaults', 'model.sb')
SKIP_FILES = ('model.vbn', 'model.jtb', 'model.nud', 'model.nut', 'metal.nud', 'model.sb', 'model.sbwl')
ALPHA_TEST = (518, 128)


def stem(name):
    return XF._tex_stem(name)


# ---------------------------------------------------------------- source
class Source:
    """an xfbin's textures by name ({name: RGBA}), decoded on demand"""

    def __init__(self, *paths):
        self.chunks = {}
        for p in paths:
            for c in xfbin.load(p).of_type('nuccChunkTexture'):
                self.chunks.setdefault(c.name, c)
        self.cache = {}

    def get(self, name):
        if name not in self.cache:
            c = self.chunks.get(name)
            if c is None:
                return None
            t = xfbin.parse_texture(c)
            self.cache[name] = xfbin.decode_ntp3(t['nut']) if t['nut'] else None
        return self.cache[name]

    def colour_set(self, name, k):
        """t_x_d_#0 -> t_x_d_#k (the costume's colour set), else the name itself"""
        if name.endswith('_#0'):
            alt = name[:-1] + str(k)
            if self.get(alt) is not None:
                return alt
        return name


def tangents(pos, nrm, uv, faces):
    """per-vertex tangents (xyz) and handedness from the UVs (Lengyel)"""
    n = len(pos)
    tan, bit = np.zeros((n, 3)), np.zeros((n, 3))
    p0, p1, p2 = pos[faces[:, 0]], pos[faces[:, 1]], pos[faces[:, 2]]
    w0, w1, w2 = uv[faces[:, 0]], uv[faces[:, 1]], uv[faces[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    d1, d2 = w1 - w0, w2 - w0
    r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    r = np.where(np.abs(r) < 1e-12, 1e-12, r)
    sd = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r[:, None]
    td = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r[:, None]
    for k in range(3):
        np.add.at(tan, faces[:, k], sd)
        np.add.at(bit, faces[:, k], td)
    t = tan - nrm * (tan * nrm).sum(1, keepdims=True)
    bad = np.linalg.norm(t, axis=1) < 1e-9
    t[bad] = np.cross(nrm[bad], [0.0, 1.0, 0.0]) + 1e-6
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    sign = np.where((np.cross(nrm, t) * bit).sum(1) < 0, -1.0, 1.0)
    return t, np.cross(nrm, t) * sign[:, None]


def skin_weights(me, sk):
    """(bone indices [n, 4], byte weights [n, 4]) on our bones"""
    ids, w = me['bone_ids'], me['weights']
    n = len(ids)
    hip = sk.by_name['HipN']
    idx = np.zeros((n, 4), np.int64)
    bw = np.zeros((n, 4))
    for v in range(n):
        acc = {}
        for b, x in zip(ids[v], w[v]):
            if x <= 0:
                continue
            o = sk.src_of.get(int(b), hip)
            o = hip if o < 2 else o                 # nothing on TransN / RotN (the header's range starts at HipN)
            acc[o] = acc.get(o, 0.0) + float(x)
        lst = sorted(((x, b) for b, x in acc.items()), reverse=True)[:4] or [(1.0, hip)]
        for k, (x, b) in enumerate(lst):
            idx[v, k], bw[v, k] = b, x
    bw = bw / np.maximum(bw.sum(1, keepdims=True), 1e-9)
    out = np.floor(bw * 255).astype(np.int64)
    out[:, 0] += 255 - out.sum(1)
    idx = np.where(out == 0, idx[:, :1], idx)
    return idx, out


# ---------------------------------------------------------------- materials
def neutral(v, level):
    return [level, level, level] + list(v[3:])


def material(tmpl, kind, label, colour, normal, spec_level, alpha_test, ramp=None):
    m = tmpl[kind].copy()
    m.textures[0]['hash'] = colour
    m.textures[1]['hash'] = normal
    if ramp is not None and kind == 'skin':
        m.textures[2]['hash'] = ramp
    for t in m.textures[:2]:
        t['wrap_s'] = t['wrap_t'] = 1                  # ASBR's: repeat (the eyes' iris tiles round UV 0)
    if alpha_test:
        m.alpha_func, m.ref_alpha = ALPHA_TEST
    _bits, val = UF.float_hash(label)
    props = []
    for name, v in m.props:
        if name == 'NU_materialHash':
            v = [val, 0.0, 0.0, 0.0]
        elif name == 'NU_specularColor' and kind != 'skin':
            v = neutral(v, spec_level)
        elif name == 'NU_aoMinGain' and kind != 'skin':
            v = neutral(v, 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2])
        props.append((name, v))
    m.props = props
    return m


def sample(img, uv):
    return XF._sample(img, uv)


def eye_bake(white_img, iris, uv0):
    """the iris over the eye white's colour (the median of its texels under UV set 0), rolled by half"""
    c = np.median(sample(white_img, uv0)[:, :3].astype(np.float64), 0)
    a = iris[..., 3:4].astype(np.float64) / 255
    rgb = np.round(iris[..., :3] * a + c * (1 - a)).astype(np.uint8)
    px = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])
    return np.roll(px, (px.shape[0] // 2, px.shape[1] // 2), (0, 1)), [int(x) for x in c]


def empty_slot(tmpl, colour, normal):
    """one empty triangle (ultimate_fighter.empty_polygon) on our own textures (M5: the base's aren't in our .nut)"""
    p = UF.empty_polygon(tmpl)
    p.materials[0].textures[0]['hash'] = colour
    p.materials[0].textures[1]['hash'] = normal
    val = UF.float_hash('empty slot')[1]               # not the base material's (a pattern or animation keyed on it)
    p.materials[0].props = [(n, [val, 0.0, 0.0, 0.0] if n == 'NU_materialHash' else v) for n, v in p.materials[0].props]
    return p


def pattern_mta(data, mat_hash, ids):
    """the base's texture-pattern model.mta (Luma's: one frame a costume's colour) moved onto our material: its first
    pattern with a key a frame gets MAT_HASH and our colour ids (frame k -> ids[k]); the others match no material.
    Byte-patched in place: tools/mta.py writes no texture patterns"""
    import struct
    d = bytearray(data)
    _unk, _frames, _s, _e, _r, mc, mo = struct.unpack('>7I', d[4:32])
    done = False
    for i in range(mc):
        e = struct.unpack('>I', d[mo + 4 * i:mo + 4 * i + 4])[0]
        has_pat = d[e + 16]
        po = struct.unpack('>I', d[e + 20:e + 24])[0]
        pd = struct.unpack('>I', d[po:po + 4])[0] if has_pat else 0
        kc = struct.unpack('>I', d[pd + 4:pd + 8])[0] if pd else 0
        if pd and not done and kc >= len(ids):
            ko = struct.unpack('>I', d[pd + 8:pd + 12])[0]
            struct.pack_into('>I', d, e + 4, mat_hash)
            struct.pack_into('>i', d, pd, ids[0])
            for j in range(kc):
                fr = struct.unpack('>i', d[ko + 8 * j + 4:ko + 8 * j + 8])[0]
                struct.pack_into('>i', d, ko + 8 * j, ids[min(max(fr, 0), len(ids) - 1)])
            done = True
        else:
            struct.pack_into('>I', d, e + 4, UF.float_hash('unused pattern %d' % i)[0])
            if pd:                              # its keys: our first colour (no base id left in the file)
                ko = struct.unpack('>I', d[pd + 8:pd + 12])[0]
                struct.pack_into('>i', d, pd, ids[0])
                for j in range(kc):
                    struct.pack_into('>i', d, ko + 8 * j, ids[0])
    assert done, 'no texture pattern with %d keys in the base\'s model.mta' % len(ids)
    return bytes(d)


def flat_normal():
    img = np.zeros((16, 16, 4), np.uint8)
    img[...] = (128, 128, 255, 255)
    return img


# ---------------------------------------------------------------- one model
def proxy_points(cfg, src_dir, scale):
    """the extra joints' bind points: the named bones of another clump (Highway Star's hurt spheres)"""
    extra = cfg['bones'].get('extra', [])
    if not any('proxy_of' in e for e in extra):
        return cfg['bones']
    xf = xfbin.load(os.path.join(src_dir, cfg['proxy_source']))
    cl = xf.clumps()[0]
    bones = XS.clump_bones(cl, scale)
    pre = cl['bones'][1]['name'] if len(cl['bones']) > 1 else ''
    by = {XS.short_name(n, pre): w for n, _p, w in bones}
    out = dict(cfg['bones'])
    out['extra'] = [dict(e, at=[round(float(x), 5) for x in by[e['proxy_of']][:3, 3]]) if 'proxy_of' in e else e
                    for e in extra]
    return out


def build(cfg, key, src_dir, base_root, out_root, fighter, scale, log=print):
    m = cfg
    base = os.path.join(base_root, m['base'])
    bmap = proxy_points(m, src_dir, scale)
    sk, clump = XS.build(os.path.join(src_dir, m['xfbin']), base, bmap, scale)
    xsk = XF.Skeleton(clump)
    meshes = XF.model_meshes(xsk, xfbin.all_models(clump))
    base_nud = nud.read(os.path.join(base, 'model.nud'))
    tmpl = UF.templates(base_nud)
    src = Source(os.path.join(src_dir, m['xfbin']), *[os.path.join(src_dir, c) for c in m['colours']])
    # geometry (shared by the costumes)
    geo = []
    for me in meshes:
        pos = scale * (me['pos'] @ XS.A.T)
        nrm = me['nrm'] @ XS.A.T if me['nrm'] is not None else np.tile([0.0, 1.0, 0.0], (len(pos), 1))
        nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        uv0 = me['uvs'][0]
        tan, bit = tangents(pos, nrm, uv0, me['faces'])
        idx, bw = skin_weights(me, sk)
        mp = me['mat_chunk'].parsed()
        names = [t.name for t in mp['textures'][0]] if mp['textures'] else []
        geo.append(dict(me=me, pos=pos, nrm=nrm, tan=tan, bit=bit, idx=idx, bw=bw, names=names))
    report = dict(bones=len(sk.bones), palette=None, meshes=[], costumes={})
    out_dirs = []
    for cn, k in enumerate(m['costumes']):
        tag = 'c%02d' % cn
        out = os.path.join(out_root, 'fighter', fighter, 'model', m['out'], tag)
        tex_id = FT.article_id(fighter, m['article'], cn) if m.get('article') else FT.body_id(fighter, cn)
        tex = UF.Textures(None, tex_id)
        flat = tex.add(('flat normal',), flat_normal(), 16)
        ramp = None
        if 'skin' in tmpl:
            base_ramp = tmpl['skin'].textures[2]['hash']
            ramp = tex.add(('skin ramp',), UF.base_texture(os.path.join(base, 'model.nut'), base_ramp), 256)
        polys = []
        notes = {}
        pat_cols, pat_ids = set(), {}
        for g in geo:
            me, names = g['me'], g['names']
            mcfg = m['materials'].get(me['material'], {'template': 'opaque'})
            kind = mcfg['template']
            col_name = src.colour_set(names[0], k)
            col_img = src.get(col_name)
            uvs = [me['uvs'][0]]
            if mcfg.get('eye'):
                iris = src.get(names[1])
                baked, white = eye_bake(col_img, iris, me['uvs'][0])
                colour = tex.add(('eye', names[1], tuple(white)), baked)
                uvs = [me['uvs'][1] + XF.BAKE_OFFSET]
                notes[me['material']] = 'iris baked over #%02x%02x%02x' % tuple(white)
                cut = False
                spec = 0.05
            else:
                cut = bool((sample(col_img, uvs[0][me['faces']].mean(1))[:, 3] < 128).any())
                img = col_img
                if (img[..., 3] < 128).any():
                    img = UF.bleed(img)
                colour = tex.add(('col', col_name), img)
                spec_name = next((src.colour_set(n, k) for n in names if stem(n).endswith('_s')), None)
                spec_img = src.get(spec_name) if spec_name else None
                spec = float(sample(spec_img, uvs[0])[:, :3].mean() / 255) if spec_img is not None else 0.2
                spec = min(1.0, max(0.05, 2 * spec))
            nor_name = next((n for n in names if stem(n).endswith('_n') and not n.startswith('haching')), None)
            if nor_name and src.get(nor_name) is not None and not mcfg.get('eye'):
                nimg = src.get(nor_name).copy()
                nimg[..., 3] = 255
                normal = tex.add(('nor', nor_name), nimg)
            else:
                normal = flat
            mat = material(tmpl, kind, m.get('pattern', {}).get('hash_label', me['material']), colour, normal, spec,
                           cut, ramp)
            if m.get('pattern'):
                pat_cols.add(stem(col_name))
                for k2 in set(m['pattern']['frames']):
                    n2 = src.colour_set(names[0], k2)
                    pat_ids.setdefault(k2, tex.add(('col', n2), UF.bleed(src.get(n2)) if (
                        src.get(n2)[..., 3] < 128).any() else src.get(n2)))
            p = nud.Polygon()
            p.pos, p.nrm, p.tan, p.bit = g['pos'], g['nrm'], g['tan'], g['bit']
            p.bones, p.weights = g['idx'], g['bw']
            p.uvs = uvs
            p.col = np.full((len(g['pos']), 4), WHITE)
            p.idx = me['faces'].reshape(-1)
            p.materials = [mat]
            p.label = me['material']
            polys.append(p)
            if cn == 0:
                report['meshes'].append('%s: %d vertices, %s%s%s' % (me['name'], len(g['pos']), kind,
                                                                    ', alpha test' if cut else '',
                                                                    ', ' + notes[me['material']] if me['material'] in notes else ''))
        # the base's mesh list, ours in the configured slots
        slot_polys = {}
        for p in polys:
            slot = next(s for s, sel in m['slots'].items() if sel == '*' or p.label in sel)
            slot_polys.setdefault(slot, []).append(p)
        first = polys[0].materials[0].textures[0]['hash']
        out_meshes = [nud.Mesh(bm.name, slot_polys.get(bm.name) or [empty_slot(tmpl, first, flat)], -1, 4)
                      for bm in base_nud]
        os.makedirs(out, exist_ok=True)
        for f in sorted(os.listdir(base)):
            if f not in SKIP_FILES and os.path.isfile(os.path.join(base, f)):
                shutil.copy(os.path.join(base, f), os.path.join(out, f))
        shutil.copy(EMPTY_SB, os.path.join(out, 'model.sb'))
        if m.get('pattern'):
            assert len(pat_cols) == 1, 'a colour pattern needs one colour texture for every material: %s' % pat_cols
            mta_path = os.path.join(out, 'model.mta')
            frames = m['pattern']['frames']
            data = pattern_mta(open(mta_path, 'rb').read(), UF.float_hash(m['pattern']['hash_label'])[0],
                               [pat_ids[k2] for k2 in frames])
            open(mta_path, 'wb').write(data)
            report['pattern'] = 'model.mta frames 0-%d (the costume\'s colour, as Luma\'s): colour sets %s' % (
                len(frames) - 1, frames)
        open(os.path.join(out, 'model.vbn'), 'wb').write(sk.vbn())
        open(os.path.join(out, 'model.jtb'), 'wb').write(sk.jtb())
        data = nud.write(out_meshes)
        open(os.path.join(out, 'model.nud'), 'wb').write(data)
        # metal: the base's metal material on every polygon (its metal texture copied, our normal map)
        metal = nud.read(os.path.join(base, 'metal.nud'))
        mm = next(p.materials[0] for mm_ in metal for p in mm_.polygons if len(p.materials[0].textures) >= 3).copy()
        metal_tex = tex.add(('metal',), UF.base_texture(os.path.join(base, 'model.nut'), mm.textures[0]['hash']), 256)
        mmeshes = []
        for om in out_meshes:
            mp_ = []
            for p in om.polygons:
                mt = mm.copy()
                mt.textures[0]['hash'] = metal_tex
                if len(mt.textures) >= 3 and mt.textures[2]['hash'] >> 24 != 0x10:
                    mt.textures[2]['hash'] = p.materials[0].textures[1]['hash']
                for t in mt.textures:
                    if t['hash'] >> 24 not in (0x10,) and t['hash'] not in [i for i, _ in tex.images]:
                        t['hash'] = metal_tex
                mp_.append(UF._with(p, [mt]))
            mmeshes.append(nud.Mesh(om.name, mp_, -1, 4))
        open(os.path.join(out, 'metal.nud'), 'wb').write(nud.write(mmeshes))
        open(os.path.join(out, 'model.nut'), 'wb').write(tex.nut())
        b0, b1 = np.frombuffer(data[0x0C:0x10], '>i2')
        report['palette'] = 'NUD bone range %d-%d: the game\'s matrix palette %d (+1 header) of the %d bones' % (
            b0, b1, b1 + 1, len(sk.bones))
        report['costumes'][tag] = dict(colour_set=k, textures=len(tex.images), tex_ids='0x%08X-0x%08X' % (
            tex_id, tex_id + len(tex.images) - 1))
        out_dirs.append(out)
        log('%s %s: colour set %d, %d textures from 0x%08X' % (key, tag, k, len(tex.images), tex_id))
    if not m.get('article'):
        for cn in range(len(m['costumes'])):        # the low models (the magnifier, 8-player Smash): copies (M6)
            c = os.path.join(out_root, 'fighter', fighter, 'model', m['out'], 'c%02d' % cn)
            low = os.path.join(out_root, 'fighter', fighter, 'model', m['out'], 'l%02d' % cn)
            if os.path.isdir(low):
                shutil.rmtree(low)
            shutil.copytree(c, low)
    side = sk.sidecar(scale)
    side['report'] = report
    return sk, side


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('config')
    ap.add_argument('src')
    ap.add_argument('base')
    ap.add_argument('out')
    ap.add_argument('--only', help='comma-separated model keys')
    ap.add_argument('--sidecar-dir', help='where the skeleton.json sidecars go (default OUT)')
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    keys = a.only.split(',') if a.only else list(cfg['models'])
    for key in keys:
        sk, side = build(cfg['models'][key], key, a.src, a.base, a.out, cfg['fighter'], cfg.get('scale', 0.1))
        d = a.sidecar_dir or a.out
        os.makedirs(d, exist_ok=True)
        json.dump(side, open(os.path.join(d, '%s_skeleton.json' % key), 'w'), indent=1)
        print('%s: %d bones; %s' % (key, len(sk.bones), side['report']['palette']))
        for line in side['report']['meshes']:
            print('  ' + line)


if __name__ == '__main__':
    main()
