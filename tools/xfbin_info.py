#!/usr/bin/env python3
"""Lists what a CyberConnect2 .xfbin holds (tools/xfbin.py): chunks, the clumps' bones, the models, the materials and
textures, the animations (frames, clumps, entries, key formats). Text, or JSON with --json.

  python3 tools/xfbin_info.py FILE.xfbin [FILE ...] [--json] [--chunks] [--bones] [--anim NAME ...]

--chunks: every chunk (type, name, path, size, page); --bones: every bone of each clump (parent, rest position /
rotation (Euler degrees, xfbin order: R = Rx Ry Rz) / scale); --anim NAME: that animation's entries and curves.
Untrusted files are only read (run it with python3 -I).
"""
import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import xfbin as X  # noqa: E402


def _r(v, n=4):
    return [round(float(x), n) for x in v]


def info(path, chunks=False, bones=False, anims=()):
    xf = X.load(path)
    out = dict(file=os.path.basename(path), nucc_id=xf.nucc_id, pages=len(xf.pages), chunk_maps=len(xf.maps),
               chunk_types=dict(sorted(collections.Counter(c.type for c in xf.chunks).items())))
    if chunks:
        out['chunks'] = [dict(page=xf.pages.index(c.page) if c.page in xf.pages else None, type=c.type, name=c.name,
                              path=c.path, size=len(c.data), version=c.version) for c in xf.chunks]
    out['clumps'] = []
    for cl in xf.clumps():
        d = dict(name=cl['name'], path=cl['path'], bones=len(cl['bones']),
                 roots=[b['name'] for b in cl['bones'] if b['parent'] < 0], models=[])
        if bones:
            d['bone_list'] = [dict(index=i, name=b['name'],
                                   parent=cl['bones'][b['parent']]['name'] if b['parent'] >= 0 else None,
                                   pos=_r(b['pos']), rot=_r(b['rot']), scale=_r(b['scale']))
                              for i, b in enumerate(cl['bones'])]
        for m in X.all_models(cl):
            md = dict(name=m.name, type=m.type)
            if m.type == 'nuccChunkModel' and m.data:
                p = m.parsed()
                md['mesh_bone'] = cl['bones'][p['mesh_bone']]['name'] if p['mesh_bone'] < len(cl['bones']) else None
                md['materials'] = [x.name for x in p['materials']]
                if p['nud']:
                    md['meshes'] = [dict(group=g['name'], vertices=len(me['pos']), triangles=len(me['faces']),
                                         vertex_format='0x%02X' % me['vertex_size'], uv_format='0x%02X' % me['uv_size'],
                                         skinned=me['bone_ids'] is not None,
                                         shader='0x%X' % me['materials'][0]['flags'] if me['materials'] else None)
                                    for g in p['nud']['groups'] for me in g['meshes']]
            d['models'].append(md)
        out['clumps'].append(d)
    out['materials'] = [dict(name=c.name, textures=[[t.name for t in g] for g in c.parsed()['textures']])
                        for c in xf.of_type('nuccChunkMaterial')]
    out['textures'] = []
    for c in xf.of_type('nuccChunkTexture'):
        t = c.parsed()
        out['textures'].append(dict(name=c.name, path=c.path, width=t.get('width'), height=t.get('height'),
                                    format=t.get('format_name'), mips=t.get('mips'), has_data=bool(t.get('nut'))))
    out['anims'] = []
    for c in xf.anms():
        a = c.parsed()
        d = dict(name=c.name, frames=a['frames'], frame_count_ticks=a['frame_count'], frame_size_ticks=a['frame_size'],
                 loop=a['loop'], clumps=[dict(name=cl['name'], instance=cl['ref_name'],
                                              bones=sum(t == 'nuccChunkCoord' for t in cl['bone_types']),
                                              materials=sum(t == 'nuccChunkMaterial' for t in cl['bone_types']))
                                         for cl in a['clumps']],
                 others=[dict(type=o.type, name=o.name) for o in a['others']],
                 entries=dict(collections.Counter(e['kind'] for e in a['entries'])),
                 key_formats=dict(sorted(collections.Counter(
                     '%s/%d %s' % (e['kind'], cv['index'], cv['format_name'])
                     for e in a['entries'] for cv in e['curves']).items())))
        if c.name in anims:
            d['entry_list'] = [dict(kind=e['kind'], name=e['name'], clump=e['clump'],
                                    curves=[dict(index=cv['index'], format=cv['format_name'], keys=cv['count'],
                                                 first=_r(cv['rows'][0]) if cv['rows'] else None)
                                            for cv in e['curves']]) for e in a['entries']]
        out['anims'].append(d)
    return out


def text(d):
    L = ['%s: NUCC 0x%X, %d pages, %d chunk maps' % (d['file'], d['nucc_id'], d['pages'], d['chunk_maps']),
         '  chunks: ' + ', '.join('%s %d' % (k[9:] if k.startswith('nuccChunk') else k, v)
                                  for k, v in d['chunk_types'].items())]
    for c in d.get('chunks', []):
        L.append('    [p%s] %-22s %-40s %7d  %s' % (c['page'], c['type'][9:], c['name'], c['size'], c['path']))
    for cl in d['clumps']:
        L.append('clump %s (%s): %d bones, roots %s' % (cl['name'], cl['path'], cl['bones'], ', '.join(cl['roots'])))
        for b in cl.get('bone_list', []):
            L.append('    %3d %-34s parent %-34s pos %s rot %s scale %s' % (
                b['index'], b['name'], b['parent'], b['pos'], b['rot'], b['scale']))
        for m in cl['models']:
            L.append('  model %s (%s)%s%s' % (
                m['name'], m['type'][9:], ' mesh bone %s' % m['mesh_bone'] if m.get('mesh_bone') else '',
                ' materials %s' % ', '.join(m['materials']) if m.get('materials') else ''))
            for me in m.get('meshes', []):
                L.append('    %s: %d vertices, %d triangles, vertex %s uv %s, %s, shader %s' % (
                    me['group'], me['vertices'], me['triangles'], me['vertex_format'], me['uv_format'],
                    'skinned' if me['skinned'] else 'rigid (mesh bone)', me['shader']))
    for m in d['materials']:
        L.append('material %s: %s' % (m['name'], ' | '.join(', '.join(g) for g in m['textures'])))
    for t in d['textures']:
        L.append('texture %s: %sx%s %s mips %s%s' % (
            t['name'], t['width'], t['height'], t['format'], t['mips'], '' if t['has_data'] else ' (no data here)'))
    for a in d['anims']:
        L.append('anim %s: %g frames (%d ticks, %d a key), loop %d, clumps %s%s; entries %s' % (
            a['name'], a['frames'], a['frame_count_ticks'], a['frame_size_ticks'], a['loop'],
            ', '.join('%s%s (%d bones)' % (
                c['name'], '' if c['instance'] == c['name'] else ' as ' + c['instance'], c['bones'])
                for c in a['clumps']),
            ''.join('; %s %s' % (o['type'][9:], o['name']) for o in a['others']),
            ', '.join('%s %d' % kv for kv in a['entries'].items())))
        L.append('    key formats: ' + ', '.join('%s x%d' % kv for kv in a['key_formats'].items()))
        for e in a.get('entry_list', []):
            L.append('    %-10s %-36s %s' % (e['kind'], e['name'], '; '.join(
                '%d %s x%d %s' % (c['index'], c['format'], c['keys'], c['first']) for c in e['curves'])))
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--chunks', action='store_true')
    ap.add_argument('--bones', action='store_true')
    ap.add_argument('--anim', nargs='*', default=[])
    a = ap.parse_args()
    res = [info(f, a.chunks, a.bones, set(a.anim)) for f in a.files]
    if a.json:
        print(json.dumps(res if len(res) > 1 else res[0], indent=1))
    else:
        print('\n\n'.join(text(d) for d in res))


if __name__ == '__main__':
    main()
