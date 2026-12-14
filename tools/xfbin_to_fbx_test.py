#!/usr/bin/env python3
"""Checks tools/xfbin.py, tools/xfbin_to_fbx.py and tools/xfbin_info.py.

Unit (always; no game data): a made-up character written here as xfbin files (9tst01bod1: a 4-bone clump, a skinned
and a rigid NUD model, a material and an XRGB8 NTP3 texture; 9tst01mot1: one animation moving the 4 bones with
FLOAT3 / INT1_FLOAT3 / INT1_FLOAT4 (with a tick -1 end key) / SHORT4 / FLOAT1 curves, a material entry, an effect
locator clump parented to the hand with a SHORT1 visibility curve, a camera, and a Trail chunk of the same name)
read back and converted:
  - the reader gets every value back (bones, parents, rest, faces, weights, texture pixels, key frames);
  - the model FBX (read with fbx_bin.py): bone hierarchy, rest locals (C^-1 L C; a root A^-1 L C), mesh vertices in
    the rest space (mesh bone world x NUD vertex), cluster weights, TransformLink = the bone's world from the Lcl
    chain, texture PNG pixels, V-flipped UVs;
  - the animation FBX through fbx_anim.py: 30 fps file read at its 60 fps (key k at frame 2k), game locals equal
    the animation's known locals at every key, the skin deformed by the FBX's bones = A x the game's, Euler XYZ
    continuous over a 400 degree turn;
  - the sidecar (effect locator: visible frames, parent bone, nearest bone; camera; Trail chunk bones), the CSV and
    xfbin_info.

Real (--real DIR, or $ASBR_XFBIN_DIR; nothing from it is kept): each CODE with CODEbod1.xfbin in DIR (4fgm01, 4hws01
...) converted into a temporary folder: every anm converts, every FBX's bone count is its clump's, its frame count
the anm header's, no NaN key anywhere. The files are only read (python3 -I recommended).

  python3 -I tools/xfbin_to_fbx_test.py [--real DIR] [--code CODE ...]
"""
import argparse
import csv
import json
import math
import os
import re
import struct
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fbx_anim as FA  # noqa: E402
import fbx_bin as FB  # noqa: E402
import xfbin as X  # noqa: E402
import xfbin_info  # noqa: E402
import xfbin_to_fbx as XF  # noqa: E402

FAIL = []


def ok(cond, what):
    print('%s %s' % ('ok  ' if cond else 'FAIL', what))
    if not cond:
        FAIL.append(what)


# ---------------------------------------------------------------- a minimal xfbin writer (the reader's layout)
class _Page:
    def __init__(self, b):
        self.b, self.local, self.refs, self.chunks = b, [], [], []

    def idx(self, t, p, n):
        mi = self.b.map(t, p, n)
        if mi not in self.local:
            self.local.append(mi)
        return self.local.index(mi)

    def add(self, t, p, n, data, ver=0x79):
        li = self.idx(t, p, n)
        self.chunks.append((li, ver, data))
        return li

    def ref(self, name, t, p, n):
        self.refs.append((self.b.s(self.b.names, name), self.b.map(t, p, n)))
        return len(self.refs) - 1


class Builder:
    def __init__(self):
        self.types, self.paths, self.names, self.maps, self.pages = [], [], [], [], []

    @staticmethod
    def s(lst, v):
        if v not in lst:
            lst.append(v)
        return lst.index(v)

    def map(self, t, p, n):
        k = (self.s(self.types, t), self.s(self.paths, p), self.s(self.names, n))
        if k not in self.maps:
            self.maps.append(k)
        return self.maps.index(k)

    def page(self):
        pg = _Page(self)
        self.pages.append(pg)
        return pg

    def build(self):
        for pg in self.pages:
            pg.page_li = pg.idx('nuccChunkPage', '', 'Page0')
        indices = [i for pg in self.pages for i in pg.local]
        refs = [r for pg in self.pages for r in pg.refs]

        def blob(lst):
            return b''.join(x.encode('cp932') + b'\0' for x in lst)
        tb, pb, nb = blob(self.types), blob(self.paths), blob(self.names)
        d = bytearray(b'NUCC' + struct.pack('>I', 0x79) + bytes(20))
        d += struct.pack('>10I', len(self.types), len(tb), len(self.paths), len(pb), len(self.names), len(nb),
                         len(self.maps), 12 * len(self.maps), len(indices), len(refs))
        d += tb + pb + nb
        d += bytes(-len(d) % 4)
        for m in self.maps:
            d += struct.pack('>3I', *m)
        for r in refs:
            d += struct.pack('>2I', *r)
        d += struct.pack('>%dI' % len(indices), *indices)
        for pg in self.pages:
            for li, ver, data in pg.chunks + [(pg.page_li, 0x79, struct.pack('>II', len(pg.local), len(pg.refs)))]:
                d += struct.pack('>IIHH', len(data), li, ver, 0) + data
        return bytes(d)


# ---------------------------------------------------------------- the made-up character
CODE = '9tst01'
BOD_PATH = 'c\\9tst01\\max\\9tst01bod1.max'
EFF_PATH = 'c\\9tst01\\max\\9tst01eff.max'
TEX_NAME = 't_9tst01_body_d_#0'
BONES = [  # name, parent, pos, rot (Euler degrees), scale
    ('TransN', -1, (0.0, 3.0, 0.0), (0.0, 0.0, 15.0), (1.0, 1.0, 1.0)),
    ('9tst01t0 hip', 0, (0.0, 0.0, 100.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)),
    ('9tst01t0 arm', 1, (20.0, 0.0, 10.0), (-90.0, 10.0, -90.0), (1.0, 1.0, 1.0)),
    ('9tst01t0 hand', 2, (25.0, 0.0, 0.0), (0.0, 0.0, 20.0), (1.0, 1.0, 1.0)),
]
SKIN = dict(pos=[(-5, -2, 90), (5, -2, 110), (40, -2, 110), (50, -2, 112)],
            bones=[(1, 0, 0, 0), (2, 0, 0, 0), (2, 3, 0, 0), (3, 0, 0, 0)],
            weights=[(1, 0, 0, 0), (1, 0, 0, 0), (0.5, 0.5, 0, 0), (1, 0, 0, 0)],
            strip=[0, 1, 2, 3])
RIGID = dict(pos=[(0, 0, 0), (2, 0, 0), (0, 2, 0), (2, 2, 1)], strip=[0, 1, 2, -1, 2, 1, 3])
TEX_BGRA = [[(0, 0, 255, 255), (0, 255, 0, 255)], [(255, 0, 0, 255), (10, 20, 30, 0)]]
NFRAMES = 10
PIXELS_RGB = [[(255, 0, 0), (0, 255, 0)], [(0, 0, 255), (30, 20, 10)]]


def _half2(u, v):
    return np.array([u, v], '>f2').tobytes()


def make_nud(group, mesh, skinned):
    n = len(mesh['pos'])
    verts, vadd = bytearray(), bytearray()
    for i, p in enumerate(mesh['pos']):
        col = bytes((255, 128 + i, 0, 255))
        uv = _half2(0.25 * i, 0.5)
        xyz = struct.pack('>4f', p[0], p[1], p[2], 1.0) + struct.pack('>4f', 0.0, -1.0, 0.0, 1.0)
        if skinned:
            verts += col + uv
            vadd += xyz + struct.pack('>4I', *mesh['bones'][i]) + struct.pack('>4f', *mesh['weights'][i])
        else:
            verts += xyz + col + uv
    polys = struct.pack('>%dh' % len(mesh['strip']), *mesh['strip'])
    polys += bytes(-len(polys) % 16)
    names = group.encode() + b'\0'
    mat = struct.pack('>II3H2B2H2fi', 0x94010161, 0, 0, 1, 0, 0, 0, 0, 0x405, 0, 0, 0)
    mat += struct.pack('>iIHH6BIH', 0x10080000, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0)
    mat += struct.pack('>II3BBI', 0, 0, 0, 0, 0, 0, 0)
    head_len = 0x30 + 48 + 48
    poly0 = head_len + len(mat)
    vert0 = poly0 + len(polys)
    vadd0 = vert0 + len(verts)
    total = vadd0 + len(vadd) + len(names)
    d = b'NDP3' + struct.pack('>IHHHH', total, 0x0200, 1, 0, len(BONES) - 1)
    d += struct.pack('>IIII', poly0 - 0x30, len(polys), len(verts), len(vadd)) + struct.pack('>4f', 0, 0, 0, 50)
    d += struct.pack('>8f', *([0.0] * 8)) + struct.pack('>I', 0) + struct.pack('>HHhH', 0, 0, -1, 1)
    d += struct.pack('>I', 0)
    d += struct.pack('>III', 0, 0, 0) + struct.pack('>HBB', n, 0x11 if skinned else 0x01, 0x12)
    d += struct.pack('>4I', head_len, 0, 0, 0) + struct.pack('>HBB', len(mesh['strip']), 0x04, 0) + bytes(12)
    assert len(d) == head_len
    return d + mat + polys + bytes(verts) + bytes(vadd) + names


def make_ntp3():
    w = h = 2
    data = bytes(c for row in TEX_BGRA for px in row for c in px)
    hsize = 0x50
    hd = bytearray(hsize)
    struct.pack_into('>IIIH', hd, 0, hsize + len(data), 0, len(data), hsize)
    hd[0x11], hd[0x13] = 1, 14
    struct.pack_into('>HH', hd, 0x14, w, h)
    return b'NTP3' + struct.pack('>HH', 0x0200, 1) + bytes(8) + bytes(hd) + data


def build_bod():
    b = Builder()
    pg = b.page()
    coords = [pg.add('nuccChunkCoord', BOD_PATH, n, struct.pack('>10f', *pos, *rot, *sc, 1.0) + struct.pack('>H', 0))
              for n, _p, pos, rot, sc in BONES]
    nut = make_ntp3()
    tex = pg.add('nuccChunkTexture', 'c\\9tst01\\tex\\body_d.nut', TEX_NAME,
                 struct.pack('>HHHHI', 0, 2, 2, 0, len(nut)) + nut)
    mat = pg.add('nuccChunkMaterial', BOD_PATH, 'mat_body',
                 struct.pack('>HBBf3BB', 1, 255, 0, 0.5, 0, 0, 0, 0) + struct.pack('>hHiI', 1, 0, 0, tex))
    clump_li = pg.idx('nuccChunkClump', BOD_PATH, CODE + 'bod1')
    models = []
    for name, mesh, skinned, mesh_bone in (('9tst01t1 body', SKIN, True, 0), ('9tst01t1 ring', RIGID, False, 3)):
        nud = make_nud(name, mesh, skinned)
        models.append(pg.add('nuccChunkModel', BOD_PATH, name, struct.pack(
            '>HHHBBIIIII', 0, 1, 0, 0, 0, 0, clump_li, 0, mesh_bone, len(nud)) + nud + struct.pack('>HI', 1, mat),
            ver=0x7A))
    cd = struct.pack('>IHBB', 0, len(BONES), 0, 0) + struct.pack('>%dh' % len(BONES), *[x[1] for x in BONES])
    cd += struct.pack('>%dI' % len(BONES), *coords) + struct.pack('>HBBI', len(models), 0, 0, 0)
    cd += struct.pack('>%dI' % len(models), *models) + struct.pack('>h', -1)
    pg.add('nuccChunkClump', BOD_PATH, CODE + 'bod1', cd)
    return b.build()


def qconj_z(deg):
    """the stored (x, y, z, w) of a local rotation Rz(deg): its quaternion conjugated"""
    h = math.radians(deg) / 2
    return (0.0, 0.0, -math.sin(h), math.cos(h))


def qconj_x(deg):
    h = math.radians(deg) / 2
    return (-math.sin(h), 0.0, 0.0, math.cos(h))


def short4(q):
    return tuple(int(max(-32768, min(32767, round(v * 0x8000)))) for v in q)


def arm_angle(k):
    return 18.0 * k if k <= 5 else 90.0 - 12.0 * (k - 5)


def expected_locals(k):
    """the animation's known locals (xfbin space) at frame k, bone by bone"""
    T = lambda t: XF.trs(t, np.eye(3), (1, 1, 1))  # noqa: E731
    return [T((2.0 * k, 3.0, 0.5 * k)) @ XF.trs((0, 0, 0), XF.rot(2, 15 + 3 * k), (1, 1, 1)),
            T((0, 0, 100)) @ XF.trs((0, 0, 0), XF.rot(2, 40 * k), (1, 1, 1)),
            XF.trs((20, 0, 10 + k), XF.rot(0, arm_angle(k)), (1, 1, 1)),
            XF.trs((25, 0, 0), XF.rot(2, 20), (1 + 0.05 * k, 1, 1))]


def _curve(index, fmt, rows, kf):
    return (index, fmt, rows, kf)


def build_mot():
    b = Builder()
    anm = CODE + '_atk'
    apath = 'c\\9tst01\\anm\\9tst01_atk.max'
    pg = b.page()
    pg.idx('nuccChunkAnm', apath, anm)
    r_clump = pg.ref('9tst01t0 body', 'nuccChunkClump', BOD_PATH, CODE + 'bod1')
    r_bones = [pg.ref(n, 'nuccChunkCoord', BOD_PATH, n) for n, *_ in BONES]
    r_mat = pg.ref('mat_body', 'nuccChunkMaterial', BOD_PATH, 'mat_body')
    r_eff = pg.ref('9tst01eff', 'nuccChunkClump', EFF_PATH, '9tst01eff')
    r_loc = pg.ref('eff_loc', 'nuccChunkCoord', EFF_PATH, 'eff_loc')
    cam = pg.idx('nuccChunkCamera', 'c\\9tst01\\cam\\cam.max', 'cam_tst')
    ks = range(NFRAMES + 1)
    one = [(1.0, 1.0, 1.0)]
    entries = [
        (0, 0, 1, [_curve(0, 0x05, [(2.0 * k, 3.0, 0.5 * k) for k in ks], '3f'),
                   _curve(1, 0x0A, [(0,) + qconj_z(15), (1000,) + qconj_z(45), (-1, 0.0, 0.0, 0.0, 1.0)], 'i4f'),
                   _curve(2, 0x05, one, '3f'), _curve(3, 0x0B, [(1.0,)], 'f')]),
        (0, 1, 1, [_curve(0, 0x05, [], '3f'), _curve(1, 0x11, [short4(qconj_z(40 * k)) for k in ks], '4h'),
                   _curve(2, 0x05, [], '3f'), _curve(3, 0x0B, [], 'f')]),
        (0, 2, 1, [_curve(0, 0x06, [(0, 20.0, 0.0, 10.0), (1000, 20.0, 0.0, 20.0)], 'i3f'),
                   _curve(1, 0x0A, [(0,) + qconj_x(0), (500,) + qconj_x(90), (1000,) + qconj_x(30)], 'i4f'),
                   _curve(2, 0x05, one, '3f'), _curve(3, 0x0B, [(1.0,)], 'f')]),
        (0, 3, 1, [_curve(0, 0x05, [(25.0, 0.0, 0.0)], '3f'), _curve(1, 0x11, [short4(qconj_z(20))], '4h'),
                   _curve(2, 0x05, [(1 + 0.05 * k, 1.0, 1.0) for k in ks], '3f'), _curve(3, 0x0B, [(1.0,)], 'f')]),
        (0, 4, 4, [_curve(0, 0x0B, [(0.5,)], 'f'), _curve(1, 0x0B, [(0.25,)], 'f')]),
        (1, 0, 1, [_curve(0, 0x05, [(0.0, 0.0, 5.0)], '3f'), _curve(1, 0x0A, [(0, 0.0, 0.0, 0.0, 1.0)], 'i4f'),
                   _curve(2, 0x05, one, '3f'),
                   _curve(3, 0x0F, [(0x8000 if 2 <= k <= 4 else 0,) for k in ks], 'H')]),
        (-1, 0, 2, [_curve(0, 0x06, [(0, 0.0, -300.0, 150.0), (1000, 50.0, -300.0, 150.0)], 'i3f'),
                    _curve(1, 0x0A, [(0, 0.0, 0.0, 0.0, 1.0)], 'i4f'), _curve(2, 0x0B, [(45.0,)], 'f')]),
    ]
    parents = [((0, 0), (0, 1)), ((0, 1), (0, 2)), ((0, 2), (0, 3)), ((0, 3), (1, 0))]
    d = bytearray(struct.pack('>II6H', NFRAMES * 100, 100, len(entries), 0, 2, 1, 0, len(parents)))
    d += struct.pack('>IHH', r_clump, 5, 0) + struct.pack('>5I', *r_bones, r_mat)
    d += struct.pack('>IHH', r_eff, 1, 0) + struct.pack('>I', r_loc)
    d += struct.pack('>I', cam)
    for (pc, pb), (cc, cb) in parents:
        d += struct.pack('>hHhH', pc, pb, cc, cb)
    for clump, idx, fmt, curves in entries:
        d += struct.pack('>hHHH', clump, idx, fmt, len(curves))
        for ci, cf, rows, _kf in curves:
            d += struct.pack('>HHHh', ci, cf, len(rows), 0)
        for _ci, _cf, rows, kf in curves:
            for row in rows:
                d += struct.pack('>' + kf, *row)
            d += bytes(-len(d) % 4)
    pg.chunks.append((0, 0x79, bytes(d)))
    tp = b.page()                                   # the Trail of the same name, on the hand
    tp.idx('nuccChunkCoord', BOD_PATH, '9tst01t0 hand')
    tp.add('nuccChunkTrail', 'c\\9tst01\\eff\\trail.max', anm, bytes(24))
    return b.build()


# ---------------------------------------------------------------- reading FBX back
def fbx_scene(path):
    _v, nodes = FB.load(path)
    objs = FB.find(nodes, 'Objects')[0][2]
    byid = {n[1][0]: n for n in objs}
    conns = [c[1] for c in FB.find(nodes, 'Connections')[0][2] if c[0] == 'C']
    return nodes, objs, byid, conns


def nm(node):
    return node[1][1].split(b'\x00')[0].decode()


def kid(node, name):
    for k in node[2]:
        if k[0] == name:
            return k[1][0] if k[1] else None
    return None


def lcl(node):
    p = FB.props70(node)
    return [p.get('Lcl Translation', [0, 0, 0]), p.get('Lcl Rotation', [0, 0, 0]), p.get('Lcl Scaling', [1, 1, 1])]


def unit(tmp):
    src = os.path.join(tmp, 'src')
    out = os.path.join(tmp, 'out')
    os.makedirs(src)
    with open(os.path.join(src, CODE + 'bod1.xfbin'), 'wb') as f:
        f.write(build_bod())
    with open(os.path.join(src, CODE + 'mot1.xfbin'), 'wb') as f:
        f.write(build_mot())

    # ---- reader
    bod = X.load(os.path.join(src, CODE + 'bod1.xfbin'))
    cl = bod.clumps()[0]
    ok([b['name'] for b in cl['bones']] == [b[0] for b in BONES], 'reader: clump bone names')
    ok([b['parent'] for b in cl['bones']] == [b[1] for b in BONES], 'reader: clump parents')
    ok(all(np.allclose(b['pos'], s[2]) and np.allclose(b['rot'], s[3]) for b, s in zip(cl['bones'], BONES)),
       'reader: rest positions / rotations')
    ms = [m.parsed() for m in X.all_models(cl)]
    skin = ms[0]['nud']['groups'][0]['meshes'][0]
    rig = ms[1]['nud']['groups'][0]['meshes'][0]
    ok(np.allclose(skin['pos'], SKIN['pos']) and np.allclose(skin['weights'], SKIN['weights'])
       and (skin['bone_ids'] == np.array(SKIN['bones'])).all(), 'reader: skinned NUD vertices, bone ids, weights')
    ok(skin['faces'].tolist() == [[1, 2, 0], [3, 2, 1]] and rig['faces'].tolist() == [[1, 2, 0], [1, 3, 2]],
       'reader: triangle strips with a -1 restart')
    ok(np.allclose(rig['pos'], RIGID['pos']) and rig['bone_ids'] is None and ms[1]['mesh_bone'] == 3,
       'reader: rigid NUD mesh on its mesh bone')
    ok(np.allclose(skin['uv'][0][:, 0], [0, 0.25, 0.5, 0.75]) and np.allclose(skin['color'][0], [1, 128 / 255, 0, 1]),
       'reader: UVs (halves) and vertex colours')
    tex = bod.of_type('nuccChunkTexture')[0].parsed()
    img = X.decode_ntp3(tex['nut'])
    ok(img[..., :3].tolist() == [[list(p) for p in r] for r in PIXELS_RGB] and (img[..., 3] == 255).all(),
       'reader: XRGB8 NTP3 decodes (BGRA, alpha forced opaque)')
    mot = X.load(os.path.join(src, CODE + 'mot1.xfbin'))
    a = mot.anms()[0].parsed()
    ok(a['frames'] == NFRAMES and a['frame_size'] == 100, 'reader: anm frame count %g, frame size 100' % a['frames'])
    ok([c['name'] for c in a['clumps']] == [CODE + 'bod1', '9tst01eff'] and a['clumps'][0]['ref_name'] ==
       '9tst01t0 body', 'reader: anm clumps by their map name, the instance as ref_name')
    ok(a['clumps'][0]['bone_types'][-1] == 'nuccChunkMaterial' and len(a['entries']) == 7,
       'reader: a clump bone list may hold materials; 7 entries')
    fr, v = X.curve_keys(a['entries'][0]['curves'][1], 100)
    ok(fr.tolist() == [0.0, 10.0], 'reader: keyed curve frames from ticks, the tick -1 end key dropped')
    fr, v = X.curve_keys(a['entries'][5]['curves'][3], 100)
    ok(v[:, 0].tolist() == [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0], 'reader: SHORT1 visibility read unsigned / 0x8000')
    ok(a['entries'][6]['kind'] == 'camera' and a['entries'][6]['name'] == 'cam_tst', 'reader: camera entry')

    # ---- convert
    sm = XF.convert(src, CODE, out, log=lambda *_: None)
    ok([m['file'] for m in sm['models']] == [CODE + '_model.fbx'] and sm['anims'] == 1 and not sm['skipped'],
       'convert: one model, one animation, nothing skipped')
    sk = XF.Skeleton(cl)

    # ---- model FBX
    nodes, objs, byid, conns = fbx_scene(os.path.join(out, CODE + '_model.fbx'))
    gs = FB.props70(FB.find(nodes, 'GlobalSettings')[0])
    ok(gs['UpAxis'][0] == 1 and gs['UnitScaleFactor'][0] == 1.0 and gs['TimeMode'][0] == 6
       and gs['CustomFrameRate'][0] == 30.0, 'model: Y up, cm, 30 fps (TimeMode 6)')
    limbs = {i: n for i, n in byid.items() if n[0] == 'Model' and n[1][2] == b'LimbNode'}
    par = {a_: b_ for how, a_, b_, *_ in conns if how == b'OO' and a_ in limbs and (b_ in limbs or b_ == 0)}
    names = {i: nm(n) for i, n in limbs.items()}
    byname = {v: k for k, v in names.items()}
    ok(sorted(names.values()) == sorted(b[0] for b in BONES), 'model: one LimbNode a bone')
    ok(all(names.get(par[byname[b[0]]]) == (BONES[b[1]][0] if b[1] >= 0 else None) for b in BONES),
       'model: bone hierarchy (the root under the scene root)')
    worst = 0
    fbx_world = {}
    for i, b in enumerate(BONES):
        L = FA._matrix(*lcl(limbs[byname[b[0]]]))
        g = (np.linalg.inv(XF.A) if b[1] < 0 else np.linalg.inv(XF.C)) @ L @ XF.C
        worst = max(worst, np.abs(g - sk.rest[i]).max())
        fbx_world[i] = L if b[1] < 0 else fbx_world[b[1]] @ L
    ok(worst < 1e-4, 'model: rest locals back (C^-1 L C, root A^-1 L C), worst %.2g' % worst)
    geos = {nm(n): n for n in objs if n[0] == 'Geometry'}
    gskin = [g for k, g in geos.items() if k.startswith('9tst01t1 body')][0]
    grig = [g for k, g in geos.items() if k.startswith('9tst01t1 ring')][0]
    vs = np.array(kid(gskin, 'Vertices')).reshape(-1, 3)
    vr = np.array(kid(grig, 'Vertices')).reshape(-1, 3)
    w0, w3 = sk.world[0], sk.world[3]
    ok(np.allclose(vs, (w0[:3, :3] @ np.array(SKIN['pos'], float).T).T + w0[:3, 3], atol=1e-4),
       'model: skinned vertices = mesh bone world x NUD position')
    ok(np.allclose(vr, (w3[:3, :3] @ np.array(RIGID['pos'], float).T).T + w3[:3, 3], atol=1e-4),
       'model: rigid vertices placed by their mesh bone (the hand)')
    mesh_models = [n for n in objs if n[0] == 'Model' and n[1][2] == b'Mesh']
    ok(all(np.allclose(lcl(m)[1], [-90, 0, 0]) for m in mesh_models), 'model: meshes turned Z up -> Y up (-90 X)')
    uv = np.array(kid([k for k in gskin[2] if k[0] == 'LayerElementUV'][0], 'UV')).reshape(-1, 2)
    ok(np.allclose(uv[:, 1], 0.5) and np.allclose(sorted(uv[:, 0]), [0, 0.25, 0.5, 0.75]),
       'model: UVs written (V flipped: 1 - v)')
    skin_id = [a_ for how, a_, b_, *_ in conns if how == b'OO' and b_ == gskin[1][0] and byid[a_][0] == 'Deformer'][0]
    clusters = [byid[a_] for how, a_, b_, *_ in conns if how == b'OO' and b_ == skin_id]
    cbone = {c[1][0]: names[a_] for how, a_, b_, *_ in conns if how == b'OO' and a_ in limbs
             for c in clusters if c[1][0] == b_}
    wmat = np.zeros((4, len(BONES)))
    lk_worst = 0
    for c in clusters:
        bi = [b[0] for b in BONES].index(cbone[c[1][0]])
        for vi, wv in zip(kid(c, 'Indexes'), kid(c, 'Weights')):
            wmat[vi, bi] += wv
        link = np.array(kid(c, 'TransformLink')).reshape(4, 4).T
        lk_worst = max(lk_worst, np.abs(link - fbx_world[bi]).max())
    exp_w = np.zeros((4, len(BONES)))
    for vi in range(4):
        for bb, ww in zip(SKIN['bones'][vi], SKIN['weights'][vi]):
            exp_w[vi, bb] += ww
    ok(np.allclose(wmat, exp_w), 'model: cluster weights = the NUD weights')
    ok(lk_worst < 1e-4, 'model: TransformLink = the bone world from the Lcl chain (rest), worst %.2g' % lk_worst)
    png = os.path.join(out, 'tex', TEX_NAME + '.png')
    from PIL import Image
    want = [[list(p) for p in r] for r in PIXELS_RGB]
    ok(os.path.exists(png) and np.array(Image.open(png))[..., :3].tolist() == want,
       'model: texture exported as PNG with its pixels')
    tex_ids = [i for i, n in byid.items() if n[0] == 'Texture']
    ok(any(how == b'OP' and a_ in tex_ids and rest and rest[0] == b'DiffuseColor' for how, a_, b_, *rest in conns),
       'model: material diffuse texture connected')

    # ---- animation FBX through fbx_anim.py
    afbx = os.path.join(out, 'anims', CODE + '_atk.fbx')
    bones, frames = FA.load(afbx)
    ok(frames == 2 * NFRAMES + 1, 'anim: fbx_anim reads %d frames (60 fps reading of 10 frames at 30 fps)' % frames)
    r0 = sk.rest[0]
    worst = 0
    for k in range(NFRAMES + 1):
        gl = FA.game_locals(bones, 2 * k)
        exp = expected_locals(k)
        exp[0] = np.linalg.inv(r0) @ exp[0]          # fbx_anim's root: relative to its rest
        worst = max(worst, max(np.abs(gl[b[0]] - e).max() for b, e in zip(BONES, exp)))
    ok(worst < 2e-3, 'anim: fbx_anim game locals = the known locals at every key, worst %.2g' % worst)
    _n, aobjs, abyid, aconns = fbx_scene(afbx)
    stack = [n for n in aobjs if n[0] == 'AnimationStack'][0]
    ok(nm(stack) == CODE + '_atk' and FB.props70(stack)['LocalStop'][0] == round(NFRAMES / 30 * 46186158000),
       'anim: AnimationStack named after the anm, LocalStop 10 frames at 30 fps')
    hip_id = [i for i, n in abyid.items() if n[0] == 'Model' and nm(n) == '9tst01t0 hip'][0]
    rnode = [a_ for how, a_, b_, *rest in aconns if how == b'OP' and b_ == hip_id and rest[0] == b'Lcl Rotation'][0]
    rz = [byid_ for byid_ in (abyid[a_] for how, a_, b_, *rest in aconns if b_ == rnode and rest[0] == b'd|Z')][0]
    zs = np.array(kid(rz, 'KeyValueFloat'))
    ok(np.abs(np.diff(zs)).max() < 40.5 and abs(zs[-1] - zs[0] - 400) < 0.1,
       'anim: Euler Z continuous over a 400 degree turn (steps <= 40, total %.1f)' % (zs[-1] - zs[0]))
    # the skin deformed by the FBX's bones at each key = A x the game's skinning
    clus = {cbone[c[1][0]]: np.array(kid(c, 'Transform')).reshape(4, 4).T for c in clusters}
    worst = 0
    for k in range(NFRAMES + 1):
        fw = {}
        for i, b in enumerate(BONES):
            L = FA._matrix(*bones[b[0]]['sample'](2 * k))
            fw[i] = L if b[1] < 0 else fw[b[1]] @ L
        gw = sk.worlds(expected_locals(k))
        for vi in range(4):
            v = np.r_[vs[vi], 1]
            f = sum(ww * (fw[bb] @ clus[BONES[bb][0]] @ v) for bb, ww in zip(SKIN['bones'][vi], SKIN['weights'][vi])
                    if ww)
            gm = sum(ww * (gw[bb] @ np.linalg.inv(sk.world[bb]) @ v) for bb, ww in zip(SKIN['bones'][vi],
                                                                                       SKIN['weights'][vi]) if ww)
            worst = max(worst, np.abs(f - XF.A @ gm).max())
    ok(worst < 0.05, 'anim: skin deformed by the FBX = A x the game skinning at every key, worst %.2g cm' % worst)

    # ---- sidecar, CSV, info
    side = json.load(open(os.path.join(out, 'anims', CODE + '_atk.json')))
    eff = side['effects'][0] if side['effects'] else {}
    ok(eff.get('root_bone') == 'eff_loc' and eff.get('visible_frames') == [[2, 4]],
       'sidecar: effect locator and its visible frames 2-4')
    ok(eff.get('parent', {}).get('bone') == '9tst01t0 hand' and eff.get('nearest_bone', {}).get('name') ==
       '9tst01t0 hand' and abs(eff['nearest_bone']['mean_distance'] - 5) < 0.01,
       'sidecar: locator parent (cross-clump) and nearest bone 5 cm away')
    ok(side['clumps'][0]['visible_frames'] == [[0, 10]] and side['clumps'][0]['fbx'] == 'anims/9tst01_atk.fbx',
       'sidecar: the character clump, its FBX and visible frames')
    ok(side['others'] and side['others'][0]['kind'] == 'camera' and side['others'][0]['curves']['0']['frames'] ==
       [0.0, 10.0], 'sidecar: camera entry with its key frames')
    ok(side['chunks'] and side['chunks'][0]['type'] == 'nuccChunkTrail' and side['chunks'][0]['bones'] ==
       ['9tst01t0 hand'], 'sidecar: Trail chunk of the same name, its bone')
    rows = list(csv.DictReader(open(os.path.join(out, CODE + '_anims.csv'))))
    ok(len(rows) == 1 and rows[0]['frames'] == '10' and rows[0]['status'] == 'converted' and rows[0]['fps'] == '30',
       'csv: one row, 10 frames, converted, 30 fps')
    info = xfbin_info.info(os.path.join(src, CODE + 'mot1.xfbin'), False, False, ())
    ok(info['anims'][0]['frames'] == 10 and info['anims'][0]['clumps'][0]['bones'] == 4,
       'xfbin_info: the animation, 10 frames, 4 bones (the material not counted)')
    ok('9tst01t0 hand' in xfbin_info.text(xfbin_info.info(os.path.join(src, CODE + 'bod1.xfbin'), True, True, ())),
       'xfbin_info: text dump lists the bones')


# ---------------------------------------------------------------- real files
def real(src, codes, tmp):
    files = sorted(os.listdir(src))
    codes = codes or sorted({f[:-len('bod1.xfbin')] for f in files if re.match(r'^[0-9a-z]+bod1\.xfbin$', f)})
    for code in codes:
        out = os.path.join(tmp, code)
        sm = XF.convert(src, code, out, models=False, log=lambda *_: None)
        anm_files = [f for f in files if re.match(r'^%s(mot\d|ghh\d)' % code, f)]
        chunks = [(f, c) for f in anm_files for c in X.load(os.path.join(src, f)).anms()]
        rows = list(csv.DictReader(open(os.path.join(out, '%s_anims.csv' % code))))
        ok(len(rows) == len(chunks) and not sm['skipped'],
           '%s: every anm converted (%d anms, %d rows, %d skipped)' % (
               code, len(chunks), len(rows), len(sm['skipped'])))
        skels = {}
        for f in files:
            if re.match(r'^[0-9a-z]+(bod\d+(_f)?|acc\d+)\.xfbin$', f):
                for cl in X.load(os.path.join(src, f)).clumps():
                    skels.setdefault(cl['name'], len(cl['bones']))
        nfbx = bad_bones = bad_frames = nan = 0
        msgs = []
        for row in rows:
            for fn in row['fbx'].split():
                nfbx += 1
                path = os.path.join(out, 'anims', fn)
                _v, nodes = FB.load(path)
                objs = FB.find(nodes, 'Objects')[0][2]
                limbs = sum(1 for n in objs if n[0] == 'Model' and n[1][2] == b'LimbNode')
                clump = None
                side = json.load(open(os.path.join(out, 'anims', row['name'] + '.json')))
                for c in side['clumps']:
                    if c['fbx'] == 'anims/' + fn:
                        clump = c['name']
                if clump is None or limbs != skels.get(clump):
                    bad_bones += 1
                    msgs.append('%s: %d bones, clump %s has %s' % (fn, limbs, clump, skels.get(clump)))
                stack = [n for n in objs if n[0] == 'AnimationStack'][0]
                stop = FB.props70(stack)['LocalStop'][0] / 46186158000 * 30
                if abs(stop - float(row['frames'])) > 1e-3 or abs(side['frames'] - float(row['frames'])) > 1e-9:
                    bad_frames += 1
                    msgs.append('%s: %g frames, header %s' % (fn, stop, row['frames']))
                for n in objs:
                    if n[0] == 'AnimationCurve':
                        if not np.isfinite(np.asarray(kid(n, 'KeyValueFloat'), float)).all():
                            nan += 1
        hdr = {}
        for f, c in chunks:
            a = c.parsed()
            hdr.setdefault(c.name, a['frame_count'] / X.TICKS)
        mism = [r['name'] for r in rows if abs(float(r['frames']) - hdr[r['name'].split('@')[0]]) > 1e-9]
        for m in msgs[:10]:
            print('     ' + m)
        ok(not bad_bones, '%s: %d FBX, each with its clump\'s bone count' % (code, nfbx))
        ok(not bad_frames and not mism, '%s: frame counts = the anm headers (stack length, sidecar, csv)' % code)
        ok(not nan, '%s: no NaN / inf key in any curve' % code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--real', default=os.environ.get('ASBR_XFBIN_DIR'))
    ap.add_argument('--code', action='append', default=[])
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        unit(os.path.join(tmp, 'unit'))
        if a.real:
            real(a.real, a.code, os.path.join(tmp, 'real'))
        else:
            print('(no --real DIR / ASBR_XFBIN_DIR: the real-file checks are skipped)')
    print('\n%s' % ('ALL OK' if not FAIL else '%d FAILED' % len(FAIL)))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
