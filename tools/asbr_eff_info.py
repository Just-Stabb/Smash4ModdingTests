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
uses, from its references and its page map (their bodies are not decoded). --only keeps the textures / clumps / animations / chunks whose name contains
one of the strings. See docs/asbr-stand-effects.md.
"""
import argparse
import json
import os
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


def info(path, only=(), png_dir=None):
    xf = X.load(path)
    out = dict(file=os.path.basename(path))
    out['textures'] = [texture_info(c, png_dir) for c in xf.of_type('nuccChunkTexture') if _keep(c.name, only)]
    out['clumps'] = [clump_info(cl) for cl in xf.clumps() if _keep(cl['name'], only)]
    out['animations'] = [anim_info(c) for c in xf.anms() if _keep(c.name, only)]
    out['particles'] = [other_info(c) for c in xf.chunks
                        if c.type in ('nuccChunkParticle', 'nuccChunkBillboard', 'nuccChunkTrail') and _keep(c.name, only)]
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
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('file')
    ap.add_argument('--only', nargs='+', default=())
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--png', metavar='OUT_DIR', help='write the decoded textures here (outside the repository)')
    args = ap.parse_args()
    o = info(args.file, args.only, args.png)
    print(json.dumps(o, indent=1) if args.json else text(o))


if __name__ == '__main__':
    main()
