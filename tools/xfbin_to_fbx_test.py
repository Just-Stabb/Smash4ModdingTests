#!/usr/bin/env python3
"""Checks tools/xfbin.py, tools/xfbin_to_fbx.py, tools/xfbin_info.py and tools/asbr_prm.py.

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
    xfbin_info;
  - a made-up PRM (9tst01prm.bin: a motion chunk with three entries, speed changes out of frame order, at Start /
    End and twice on one frame, a hitbox with its damage block, a 2-byte opcode; and a chunk that is not a motion
    PRM) read back by asbr_prm.py, and its rate sets in the converted animation's sidecar and CSV; Stand Rush from
    the cancel masks (bit 0x4000 in a Stand-mode attack, windows, a Stand's PRM linked to the user's);
  - a made-up two-layer eye (9eye01: an eye white on UV set 0 from col0 / col1, an ARGB8 iris with its pupil at the
    corners on UV set 1, and an opaque NU_blendParam 0 layer that must not be baked): the baked PNG, the UV layers,
    each vertex's colour = the game's two layers there, fbx_preview reads it, an animated material curve in the
    sidecar's material_anims, and a card on alpha-0 texels listed as alpha_cutout and not drawn by fbx_preview.

Real (--real DIR, or $ASBR_XFBIN_DIR; nothing from it is kept): each CODE with CODEbod1.xfbin in DIR (4fgm01, 4hws01
...) converted into a temporary folder: every anm converts, every FBX's bone count is its clump's, its frame count
the anm header's, no NaN key anywhere; with every CODEprm*.xfbin in DIR given to --prm: every motion PRM chunk
parses to its end, Yuya's 5L / 5M / 5H / 2L / 2M / 2H rates are the known ones, and they reach the sidecars; Stand
Rush on exactly Yuya's SPA_S_10 (11-26) and SPA_S_12 (11-22) of the Stand-mode attacks, for both characters; no
animation changes an eye material; every model's second colour layer is baked (or a 0 blend, or its textures are
not in the files), and Yuya's eyes show, at every vertex, the iris-over-white colour the game draws, the pupil at
the front; the skin's alpha_cutout triangles are Yuya's eyelash cards (solid black texels near the eyes). The files
are only read (python3 -I recommended).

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
import asbr_prm  # noqa: E402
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


# ---------------------------------------------------------------- a made-up PRM
def prm_command(frame, op, name='', speed=None, damage=None, box=None, mask=None):
    c = bytearray(asbr_prm.COMMAND)
    if mask is not None:
        struct.pack_into('<I', c, 0x00, mask)
    c[0x08:0x08 + len(name)] = name.encode()
    struct.pack_into('<HH', c, 0x30, frame, 0)
    struct.pack_into('<H', c, 0x34, op)
    if speed is not None:
        struct.pack_into('<f', c, 0x4C, speed)
    if box is not None:
        struct.pack_into('<5if', c, 0x38, *box)
    if op in asbr_prm.TAIL_OPS:
        t = bytearray(asbr_prm.TAIL)
        if damage:
            t[0x18:0x18 + len(damage)] = damage.encode()
        c += t
    return bytes(c)


def prm_entry(event, anm, commands):
    h = bytearray(asbr_prm.HEADER)
    h[0:len(event)] = event.encode()
    h[0x20:0x20 + len(anm)] = anm.encode()
    struct.pack_into('<I', h, 0x6C, len(commands))
    return bytes(h) + b''.join(commands)


PRM_BOX = (20, 30, 40, 50, -25, 12.5)           # +0x38 .. +0x48 ints, +0x4C float
PRM_ENTRIES = [
    ('PL_ANM_ATK_5L', CODE + '_atk', [
        prm_command(asbr_prm.START, 0x8D), prm_command(asbr_prm.START, 0x48, speed=0.5),
        prm_command(0, 0x48, speed=2.0), prm_command(4, 0x20, 'hand', damage='DAMAGE_ID_TEST', box=PRM_BOX),
        prm_command(5, 0x48, speed=1.5), prm_command(3, 0x48, speed=1.0), prm_command(7, 0x48, speed=1.0),
        prm_command(7, 0x48, speed=1.25), prm_command(6, 0x21), prm_command(4, 0x8B), prm_command(9, 0x105),
        prm_command(asbr_prm.END, 0x48, speed=1.0)]),
    ('', CODE + '_atk', [prm_command(2, 0x48, speed=1.5), prm_command(8, 0xC1, damage='')]),
    ('PL_ANM_NUT', CODE + '_nut', []),
]
PRM_RATES = [[{'from': 0, 'rate': 2.0}, {'from': 3, 'rate': 1.0}, {'from': 5, 'rate': 1.5}, {'from': 7, 'rate': 1.25}],
             [{'from': 0, 'rate': 1.0}, {'from': 2, 'rate': 1.5}],
             [{'from': 0, 'rate': 1.0}]]


def build_prm(entries=PRM_ENTRIES):
    body = b''.join(prm_entry(*e) for e in entries)
    head = bytearray(0x2C)
    struct.pack_into('<I', head, 4, asbr_prm.MAGIC)
    struct.pack_into('<I', head, 0x28, len(entries))
    data = bytes(head) + body
    data = struct.pack('>I', len(data) - 4) + data[4:]
    b = Builder()
    pg = b.page()
    pg.add('nuccChunkBinary', 'c\\9tst01\\prm\\9tst01prm_load.bin', CODE + 'prm_load', bytes(64))
    pg.add('nuccChunkBinary', 'c\\9tst01\\prm\\9tst01prm_mot.bin', CODE + 'prm_mot', data)
    return b.build(), data


def prm_unit(tmp, src, model_out):
    raw, data = build_prm()
    path = os.path.join(src, CODE + 'prm.bin.xfbin')
    with open(path, 'wb') as f:
        f.write(raw)
    es = asbr_prm.load(path)
    ok(len(es) == 3 and [e['chunk'] for e in es] == [CODE + 'prm_mot'] * 3,
       'prm: three entries from the motion chunk (the other binary chunk skipped)')
    ok([e['event'] for e in es] == ['PL_ANM_ATK_5L', '', 'PL_ANM_NUT'] and [e['anm'] for e in es] ==
       [CODE + '_atk', CODE + '_atk', CODE + '_nut'], 'prm: event and anm names')
    ok([e['rates'] for e in es] == PRM_RATES,
       'prm: rates in frame order, Start / End, last on a frame wins, unchanged rates dropped, from 0')
    ok(es[0]['hits'] == [{'hitbox': 1, 'from': 4, 'to': 6, 'damage': 'DAMAGE_ID_TEST'}] and
       es[1]['commands'][1]['damage'] is None, 'prm: hitbox on / off frames, damage blocks read and skipped')
    ok(es[0]['cancels'] == [{'frame': 'Start', 'op': 'set', 'mask': '0x000000'},
                            {'frame': 4, 'op': 'add', 'mask': '0x000000'}] and
       es[0]['commands'][10]['opcode'] == 0x105, 'prm: cancel frames, a 2-byte opcode')
    ok(es[0]['offset'] == 0x2C and es[1]['offset'] == 0x2C + len(prm_entry(*PRM_ENTRIES[0])),
       'prm: entry offsets')
    bad = data[:0x28] + struct.pack('<I', 4) + data[0x2C:]
    try:
        asbr_prm.parse_chunk(bad)
        raised = False
    except asbr_prm.PrmError:
        raised = True
    ok(raised, 'prm: a chunk whose entries do not end at its end is refused')
    out = os.path.join(tmp, 'out_prm')
    XF.convert(src, CODE, out, models=False, log=lambda *_: None, prm=[path])
    side = json.load(open(os.path.join(out, 'anims', CODE + '_atk.json')))
    rs = side['rate_sets']
    ok([r['rates'] for r in rs] == PRM_RATES[:2] and [r['entry'] for r in rs] == ['PL_ANM_ATK_5L', '(entry 1)'],
       'sidecar: both entries playing the anm, with their rates')
    ok(rs[0]['source'] == '%sprm.bin.xfbin@%sprm_mot 0x00002C' % (CODE, CODE) and
       rs[0]['applies_to'] == ['anims/%s_atk.fbx' % CODE] and rs[0]['hits'][0]['from'] == 4,
       'sidecar: rate set source, the FBX it applies to, hits')
    rows = list(csv.DictReader(open(os.path.join(out, CODE + '_anims.csv'))))
    ok(rows[0]['rate_sets'] == '2' and rows[0]['rate_changes'] == '2' and rows[0]['hitboxes'] == '1',
       'csv: rate set and hitbox counts')
    hb = rs[0]['hitboxes'][0] if rs[0]['hitboxes'] else {}
    ok(len(rs[0]['hitboxes']) == 1 and hb['on'] == 4 and hb['off'] == 6 and hb['group'] == 1 and hb['id'] == 0,
       'hitbox: ATKHIT_ON / OFF frames, group, id')
    ok(hb.get('bone') == '9tst01t0 hand' and hb.get('bone_raw') == 'hand' and hb['shape'] == 'box' and
       hb['offset'] == [0.0, -25.0, 50.0] and hb['half_size'] == [40.0, 30.0, 20.0] and hb['radius'] is None and
       hb['end'] is None and hb['damage'] == 'DAMAGE_ID_TEST' and hb['fields']['f_0x4C'] == 12.5 and
       hb['fields']['i_0x38'] == 20 and hb['unsure'], 'hitbox: bone resolved, offset / half sizes / raw fields')
    # the space: centre = the bone's position + the offset in the character's frame (turned with the root)
    import fbx_preview as FP
    sc = FP.Scene(os.path.join(model_out, CODE + '_model.fbx'))
    an = FP.Scene(os.path.join(out, 'anims', CODE + '_atk.fbx'))
    rest = sc.worlds()
    sk = XF.Skeleton(X.load(os.path.join(src, CODE + 'bod1.xfbin')).clumps()[0])
    worst = 0
    for k in range(NFRAMES + 1):
        c, ax, half = FP.hitbox_world(sc, FP.posed_worlds(sc, an, k), rest, hb)
        gw = sk.worlds(expected_locals(k))
        rot = gw[0][:3, :3] @ np.linalg.inv(sk.world[0][:3, :3])
        game = gw[3][:3, 3] + rot @ (np.array([0, -1.0, 0]) * 50 + np.array([0, 0, 1.0]) * -25)
        worst = max(worst, np.abs(c - XF.A[:3, :3] @ game).max())
    ok(worst < 0.05, 'hitbox: fbx_preview.hitbox_world on the FBX = A x (hand position + root-turned (forward 50, '
       'up -25)) in game space, every frame, worst %.2g cm' % worst)
    ok(FP.live(hb, 4) and FP.live(hb, 6) and not FP.live(hb, 3) and not FP.live(hb, 7), 'hitbox: live on 4 - 6')
    ok(rs[0]['stand_rush'] is None and rows[0]['stand_rush'] == '0', 'stand rush: none on a Stand-off move')
    stand_rush_unit(tmp, src)


# Stand Rush: the user's PRM (cancel masks) and a Stand's PRM (none) of the same events
def _cancel(frame, op, mask):
    return prm_command(frame, {'set': 0x8D, 'add': 0x8B, 'sub': 0x8C}[op], mask=mask)


S, E = asbr_prm.START, asbr_prm.END
RUSH_USER = [
    ('PL_ANM_ATK_5L', CODE + '_u5l', [_cancel(S, 'set', 0), _cancel(4, 'add', 0x59E046), _cancel(7, 'sub', 0x4000)]),
    ('PL_ANM_SPA_S_10', CODE + '_u10', [_cancel(S, 'set', 0), _cancel(26, 'sub', 0x09C000),     # out of frame order
                                        _cancel(11, 'add', 0x094000), _cancel(23, 'add', 0x008000)]),
    ('PL_ANM_SPA_S_11', CODE + '_u11', [_cancel(S, 'set', 0), _cancel(15, 'add', 0x090000),
                                        _cancel(35, 'sub', 0x090000)]),
    ('PL_ANM_SPA_S_12', CODE + '_u12', [_cancel(3, 'add', 0x4000), _cancel(5, 'sub', 0x4000),
                                        _cancel(8, 'set', 0x4000)]),
    ('PL_ANM_SPA_S_13', CODE + '_u13', [_cancel(S, 'set', 0)]),
    ('PL_ANM_ATK_S_5L', CODE + '_u5ls', [_cancel(S, 'set', 0xFFFFFFFF), _cancel(E, 'set', 0)]),
    ('PL_ANM_STY_S_OUT', CODE + '_uout', [_cancel(18, 'set', 0xFFFFFFFF)]),
]
RUSH_STAND = [('PL_ANM_SPA_S_10', CODE + '_atk', [_cancel(S, 'set', 0)]),
              ('PL_ANM_SPA_S_11', CODE + '_s11', []),
              ('PL_ANM_SPA_S_17', CODE + '_s17', [])]


def stand_rush_unit(tmp, src):
    paths = []
    for name, entries in (('9tstruprm.bin.xfbin', RUSH_USER), ('9tstrsprm.bin.xfbin', RUSH_STAND)):
        paths.append(os.path.join(tmp, name))
        with open(paths[-1], 'wb') as f:
            f.write(build_prm(entries)[0])
    us = {e['event']: e for e in asbr_prm.load(paths[0])}
    sr = {k: e['stand_rush'] for k, e in us.items()}
    ok(us['PL_ANM_SPA_S_10']['cancels'][2] == {'frame': 11, 'op': 'add', 'mask': '0x094000'},
       'stand rush: the cancel mask is the command\'s u32 at +0x00')
    ok(sr['PL_ANM_ATK_5L'] is None and sr['PL_ANM_STY_S_OUT'] is None,
       'stand rush: none on a Stand-off move or a Stand-mode non-attack, bit 0x4000 or not')
    ok(sr['PL_ANM_SPA_S_10']['allowed'] is True and sr['PL_ANM_SPA_S_10']['windows'] == [{'from': 11, 'to': 26}],
       'stand rush: bit 0x4000 added at 11 and cleared at 26 (commands out of frame order)')
    ok(sr['PL_ANM_SPA_S_12']['windows'] == [{'from': 3, 'to': 5}, {'from': 8, 'to': 'End'}],
       'stand rush: two windows, a SET opening one to the End')
    ok([sr[k]['allowed'] for k in ('PL_ANM_SPA_S_11', 'PL_ANM_SPA_S_13', 'PL_ANM_ATK_S_5L')] == [False] * 3 and
       sr['PL_ANM_SPA_S_11']['windows'] == [], 'stand rush: not on other bits, a 0 mask or a full-mask SET')
    st = {e['event']: e['stand_rush'] for e in asbr_prm.load(paths[1])}
    ok(st['PL_ANM_SPA_S_10']['allowed'] is None and st['PL_ANM_SPA_S_17']['allowed'] is None,
       'stand rush: unknown in a PRM with no cancel mask (a Stand\'s)')
    by = asbr_prm.by_anm(paths)
    lk = by[CODE + '_atk'][0]['stand_rush']
    ok(lk['allowed'] is True and lk['windows'] == [{'from': 11, 'to': 26}] and
       lk['source'] == '9tstruprm.bin.xfbin@%sprm_mot 0x%06X' % (CODE, us['PL_ANM_SPA_S_10']['offset']) and
       by[CODE + '_u10'][0]['stand_rush']['source'] == lk['source'] and len(lk['unsure']) == 3,
       'stand rush: the Stand\'s entry takes the user\'s of the same event, with its source')
    ok(by[CODE + '_s11'][0]['stand_rush']['allowed'] is False and
       by[CODE + '_s17'][0]['stand_rush']['allowed'] is None, 'stand rush: linked no; unknown with no user entry')
    out = os.path.join(tmp, 'out_rush')
    XF.convert(src, CODE, out, models=False, log=lambda *_: None, prm=paths)
    rs = json.load(open(os.path.join(out, 'anims', CODE + '_atk.json')))['rate_sets']
    rows = list(csv.DictReader(open(os.path.join(out, CODE + '_anims.csv'))))
    ok(len(rs) == 1 and rs[0]['stand_rush'] == lk and rows[0]['stand_rush'] == '1',
       'sidecar / csv: the rate set\'s stand_rush')


# ---------------------------------------------------------------- reading FBX back
# ---------------------------------------------------------------- a made-up two-layer eye (ASBR's eye shader)
ECODE = '9eye01'
EPATH = 'c\\9eye01\\max\\9eye01bod1.max'
EBONES = [('TransN', -1, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)),
          ('9eye01t0 head', 0, (0.0, 0.0, 150.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0))]
W_, R_, G_, B_, K_, T_ = (255, 255, 255, 255), (200, 30, 30, 255), (90, 90, 90, 255), (30, 60, 200, 255), \
    (0, 0, 0, 255), (0, 0, 0, 0)
Z_ = (0, 0, 0, 0)
EBASE = [[W_, W_, Z_, Z_]] * 4       # col0: the eye white on the left half (u < 0.5), cut-out black on the right
EBASE1 = [[G_, G_, R_, R_]] * 4                          # col1: a grey one
EIRIS = [[K_, T_, T_, B_], [T_, T_, T_, T_], [T_, T_, T_, T_], [B_, T_, T_, B_]]   # pupil + iris at the corners
EOPAQUE = [[G_] * 4] * 4                                 # an opaque second colour texture (a blend layer)
# 4 vertices: UV set 0 in the white patch, UV set 1 around (0, 0) (the iris centre, repeating)
EYE_UV0 = [(0.1, 0.1), (0.3, 0.1), (0.1, 0.4), (0.3, 0.4)]
EYE_UV1 = [(0.0, 0.0), (0.75, 0.0), (0.25, 0.25), (0.5, 0.5)]
EYE_POS = [(-1, -5, 150), (1, -5, 150), (-1, -5, 152), (1, -5, 152)]
FACE_UV0 = [(0.6, 0.1), (0.9, 0.1), (0.6, 0.4), (0.9, 0.4)]   # the face card: on the cut-out (alpha 0) half


def make_ntp3_px(rows, fmt=17):
    """an NTP3 of RGBA rows (ARGB8, or XRGB8 for fmt 14): B, G, R, A bytes a texel, as decode_ntp3 reads"""
    h, w = len(rows), len(rows[0])
    data = bytes(c for row in rows for (r, g, b, a) in row for c in (b, g, r, a))
    hd = bytearray(0x50)
    struct.pack_into('>IIIH', hd, 0, 0x50 + len(data), 0, len(data), 0x50)
    hd[0x11], hd[0x13] = 1, fmt
    struct.pack_into('>HH', hd, 0x14, w, h)
    return b'NTP3' + struct.pack('>HH', 0x0200, 1) + bytes(8) + bytes(hd) + data


def make_nud2(group, pos, uv0, uv1, ntex, blend=None):
    """a rigid NDP3 mesh with two UV sets and vertex colours (uvsize 0x22), its material ntex textures, and an
    NU_blendParam prop when blend is given"""
    verts = bytearray()
    for p, a, b in zip(pos, uv0, uv1):
        verts += struct.pack('>4f', *p, 1.0) + struct.pack('>4f', 0.0, -1.0, 0.0, 1.0) + bytes((255, 255, 255, 255))
        verts += _half2(*a) + _half2(*b)
    strip = list(range(len(pos)))
    polys = struct.pack('>%dh' % len(strip), *strip)
    polys += bytes(-len(polys) % 16)
    names = group.encode() + b'\0' + b'NU_blendParam\0'
    mat = struct.pack('>II3H2B2H2fi', 0x0001F130, 0, 2, ntex, 0, 0, 0, 0, 0, 0, 0, 0)
    for _ in range(ntex):
        mat += struct.pack('>iIHH6BIH', 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0)
    if blend is None:
        mat += struct.pack('>II3BBI', 0, 0, 0, 0, 0, 0, 0)
    else:
        mat += struct.pack('>II3BBI', 0, len(group) + 1, 0, 0, 0, 1, 0) + struct.pack('>f', blend)
    head_len = 0x30 + 48 + 48
    poly0 = head_len + len(mat)
    vert0 = poly0 + len(polys)
    total = vert0 + len(verts) + len(names)
    d = b'NDP3' + struct.pack('>IHHHH', total, 0x0200, 1, 0, len(EBONES) - 1)
    d += struct.pack('>IIII', poly0 - 0x30, len(polys), len(verts), 0) + struct.pack('>4f', 0, 0, 0, 50)
    d += struct.pack('>8f', *([0.0] * 8)) + struct.pack('>I', 0) + struct.pack('>HHhH', 0, 0, -1, 1)
    d += struct.pack('>I', 0)
    d += struct.pack('>III', 0, 0, 0) + struct.pack('>HBB', len(pos), 0x01, 0x22)
    d += struct.pack('>4I', head_len, 0, 0, 0) + struct.pack('>HBB', len(strip), 0x04, 0) + bytes(12)
    assert len(d) == head_len
    return d + mat + polys + bytes(verts) + names


def build_eye_bod():
    b = Builder()
    pg = b.page()
    coords = [pg.add('nuccChunkCoord', EPATH, n, struct.pack('>10f', *pos, *rot, *sc, 1.0) + struct.pack('>H', 0))
              for n, _p, pos, rot, sc in EBONES]
    base = pg.idx('nuccChunkTexture', 'c/9eye01/tex/t_9eye01_body_d.nut', 't_9eye01_body_d_#0')   # in col0
    tex = {}
    for name, rows in (('t_9eye01_iris', EIRIS), ('t_9eye01_body02_d', EOPAQUE)):
        nut = make_ntp3_px(rows)
        tex[name] = pg.add('nuccChunkTexture', 'c/9eye01/tex/%s.nut' % name, name,
                           struct.pack('>HHHHI', 0, 4, 4, 0, len(nut)) + nut)
    mats = {}
    for name, second in (('9eye01bod1_eye', 't_9eye01_iris'), ('9eye01bod1_skin', 't_9eye01_body02_d')):
        mats[name] = pg.add('nuccChunkMaterial', EPATH, name, struct.pack('>HBBf3BB', 1, 205, 0, 0.0, 0, 0, 0, 0) +
                            struct.pack('>hHi2I', 2, 0, 0, base, tex[second]))
    clump_li = pg.idx('nuccChunkClump', EPATH, ECODE + 'bod1')
    models = []
    for name, mat, blend, uv0 in (('9eye01t0 eye_r', '9eye01bod1_eye', None, EYE_UV0),
                                  ('9eye01t0 face', '9eye01bod1_skin', 0.0, FACE_UV0)):
        nud = make_nud2(name, EYE_POS, uv0, EYE_UV1, 2, blend)
        models.append(pg.add('nuccChunkModel', EPATH, name, struct.pack(
            '>HHHBBIIIII', 0, 1, 0, 0, 0, 0, clump_li, 0, 1, len(nud)) + nud + struct.pack('>HI', 1, mats[mat]),
            ver=0x7A))
    cd = struct.pack('>IHBB', 0, len(EBONES), 0, 0) + struct.pack('>%dh' % len(EBONES), *[x[1] for x in EBONES])
    cd += struct.pack('>%dI' % len(EBONES), *coords) + struct.pack('>HBBI', len(models), 0, 0, 0)
    cd += struct.pack('>%dI' % len(models), *models) + struct.pack('>h', -1)
    pg.add('nuccChunkClump', EPATH, ECODE + 'bod1', cd)
    return b.build()


def build_eye_col(k, rows):
    b = Builder()
    pg = b.page()
    nut = make_ntp3_px(rows)
    name = 't_9eye01_body_d_#%d' % k
    pg.add('nuccChunkTexture', 'c/9eye01/tex/%s.nut' % name, name, struct.pack('>HHHHI', 0, 4, 4, 0, len(nut)) + nut)
    return b.build()


def build_eye_mot():
    """one animation: the head still, the eye material's curve 0 animated (0, 0.1 .. 0.4), curve 1 constant"""
    b = Builder()
    anm, apath = ECODE + '_look', 'c\\9eye01\\anm\\9eye01_look.max'
    pg = b.page()
    pg.idx('nuccChunkAnm', apath, anm)
    r_clump = pg.ref('9eye01t0 body', 'nuccChunkClump', EPATH, ECODE + 'bod1')
    r_bones = [pg.ref(n, 'nuccChunkCoord', EPATH, n) for n, *_ in EBONES]
    r_mat = pg.ref('9eye01bod1_eye', 'nuccChunkMaterial', EPATH, '9eye01bod1_eye')
    n = 4
    entries = [
        (0, 1, 1, [_curve(0, 0x05, [(0.0, 0.0, 150.0)], '3f'), _curve(1, 0x0A, [(0, 0.0, 0.0, 0.0, 1.0)], 'i4f'),
                   _curve(2, 0x05, [(1.0, 1.0, 1.0)], '3f'), _curve(3, 0x0B, [(1.0,)], 'f')]),
        (0, 2, 4, [_curve(0, 0x0B, [(0.1 * k,) for k in range(n + 1)], 'f'), _curve(1, 0x0B, [(205.0,)], 'f')]),
    ]
    d = bytearray(struct.pack('>II6H', n * 100, 100, len(entries), 0, 1, 0, 0, 0))
    d += struct.pack('>IHH', r_clump, 3, 0) + struct.pack('>3I', *r_bones, r_mat)
    for clump, idx, fmt, curves in entries:
        d += struct.pack('>hHHH', clump, idx, fmt, len(curves))
        for ci, cf, rows, _kf in curves:
            d += struct.pack('>HHHh', ci, cf, len(rows), 0)
        for _ci, _cf, rows, kf in curves:
            for row in rows:
                d += struct.pack('>' + kf, *row)
            d += bytes(-len(d) % 4)
    pg.chunks.append((0, 0x79, bytes(d)))
    return b.build()


def _texel(img, u, v):
    """nearest texel (repeat) at game UV (u, v); rounded first, so a UV read back through 1 - (1 - v) lands alike"""
    h, w = img.shape[:2]
    return img[int(math.floor(round(v * h, 6))) % h, int(math.floor(round(u * w, 6))) % w]


def eye_unit(tmp):
    """the eye shader's two layers baked into one texture on the first UV layer (bake_layers)"""
    from PIL import Image
    import fbx_preview as FP
    src, out = os.path.join(tmp, 'src'), os.path.join(tmp, 'out')
    os.makedirs(src)
    for fn, data in ((ECODE + 'bod1.xfbin', build_eye_bod()), (ECODE + 'col0.xfbin', build_eye_col(0, EBASE)),
                     (ECODE + 'col1.xfbin', build_eye_col(1, EBASE1)), (ECODE + 'mot1.xfbin', build_eye_mot())):
        with open(os.path.join(src, fn), 'wb') as f:
            f.write(data)
    logs = []
    XF.convert(src, ECODE, out, log=logs.append)
    info = json.load(open(os.path.join(out, ECODE + '_model.json')))
    lay = info['materials']['9eye01bod1_eye'].get('layer', {})
    ok(lay.get('kind') == 'overlay' and lay.get('layer') == 't_9eye01_iris' and lay.get('base_colour') == [255] * 3
       and lay.get('baked') == 't_9eye01_iris_on_ffffff' and lay.get('base_spread') == 0,
       'eye: the iris layer is baked over the eye white its UV set 0 shows (%s)' % lay.get('baked'))
    ok(info['materials']['9eye01bod1_eye']['slots'] == {'DiffuseColor': 't_9eye01_iris_on_ffffff'},
       'eye: the baked texture is the material\'s diffuse')
    sl = info['materials']['9eye01bod1_skin']
    ok(sl.get('layer', {}).get('kind') == 'blend' and sl['layer'].get('weight') == 0.0 and
       sl['slots'].get('DiffuseColor') == 't_9eye01_body_d_#0',
       'eye: an opaque second colour layer (NU_blendParam 0) is not baked; the first texture stays the diffuse')
    want = np.array(EIRIS, np.float64)
    a = want[..., 3:4] / 255
    comp = np.dstack([np.round(want[..., :3] * a + 255 * (1 - a)), np.full((4, 4), 255)])
    baked = np.asarray(Image.open(os.path.join(out, 'tex', 't_9eye01_iris_on_ffffff.png')))
    ok(baked.tolist() == np.roll(comp, (2, 2), (0, 1)).astype(np.uint8).tolist(),
       'eye: baked PNG = the iris over white, rolled by half (pupil at the centre)')
    comp1 = np.dstack([np.round(want[..., :3] * a + 90 * (1 - a)), np.full((4, 4), 255)])
    baked1 = np.asarray(Image.open(os.path.join(out, 'tex', 'col1', 't_9eye01_iris_on_ffffff.png')))
    ok(baked1.tolist() == np.roll(comp1, (2, 2), (0, 1)).astype(np.uint8).tolist(),
       'eye: tex/col1/ gets the same file over its colour set\'s base (grey)')
    # the FBX: UV layers, and every vertex shows what the game's two layers show there
    _n, objs, byid, conns = fbx_scene(os.path.join(out, ECODE + '_model.fbx'))
    geo = [n for n in objs if n[0] == 'Geometry' and nm(n).startswith('9eye01t0 eye_r')][0]
    uvl = sorted((k[1][0], kid(k, 'Name').split(b'\x00')[0].decode() if isinstance(kid(k, 'Name'), bytes)
                  else kid(k, 'Name'), np.array(kid(k, 'UV')).reshape(-1, 2), np.array(kid(k, 'UVIndex')))
                 for k in geo[2] if k[0] == 'LayerElementUV')
    ok([x[1] for x in uvl] == ['UV_baked', 'UV_0', 'UV_1'], 'eye: UV layers UV_baked, UV_0, UV_1')
    pvi = np.array(kid(geo, 'PolygonVertexIndex'))
    corner_v = np.where(pvi < 0, -pvi - 1, pvi)
    per = {}
    for k, _name, uvs, idx in uvl:
        g = np.zeros((len(EYE_POS), 2))
        g[corner_v] = uvs[idx]
        g[:, 1] = 1 - g[:, 1]
        per[k] = g
    ok(np.allclose(per[0], np.array(EYE_UV1) + 0.5) and np.allclose(per[1], EYE_UV0, atol=2e-4)
       and np.allclose(per[2], EYE_UV1),
       'eye: UV_baked = UV set 1 + 0.5 (V flipped in the file); UV set 0 and 1 kept after it')
    iris, base = np.array(EIRIS, np.uint8), np.array(EBASE, np.uint8)
    game = []
    for (u0, v0), (u1, v1) in zip(EYE_UV0, EYE_UV1):
        t, bc = _texel(iris, u1, v1).astype(float), _texel(base, u0, v0).astype(float)
        game.append(np.round(t[:3] * t[3] / 255 + bc[:3] * (1 - t[3] / 255)).tolist())
    got = [_texel(baked, u, v)[:3].tolist() for u, v in per[0]]
    ok(got == game and got[0] == [0, 0, 0] and got[1] == [30, 60, 200],
       'eye: each vertex shows the game\'s colour there (pupil at UV (0, 0), iris at the corners): %s' % got)
    items = {it['name']: it for it in FP.meshes(FP.Scene(os.path.join(out, ECODE + '_model.fbx')))}
    it = [v for k, v in items.items() if k.startswith('9eye01t0 eye_r')][0]
    ok(it['img'].tolist() == baked.tolist(), 'eye: fbx_preview (the Mapper\'s reading) draws the baked texture')
    # alpha cut-outs (the eyelash cards): listed, and alpha-tested by fbx_preview as the Mapper does
    cut = info['materials']['9eye01bod1_skin'].get('alpha_cutout', {})
    ok(cut.get('triangles') == 2 and cut.get('of') == 2 and 'alpha_cutout' not in info['materials']['9eye01bod1_eye'],
       'eye: the card on alpha 0 texels is listed as alpha_cutout (2 of 2 triangles); the baked eye is not')
    face = [v for k, v in items.items() if k.startswith('9eye01t0 face')][0]
    ok(face['alpha_test'] and not it['alpha_test'], 'eye: fbx_preview alpha-tests the textures with alpha only')
    import nud_preview as NP
    posed = FP.pose(FP.Scene(os.path.join(out, ECODE + '_model.fbx')), [face])
    view = NP.fit(posed, 0, 1.5)
    bg = NP.draw([dict(posed[0], img=np.zeros((4, 4, 4), np.uint8) + 1, alpha_test=False)], 32, view)[0, 0]
    on = NP.draw(posed, 32, view)
    off = NP.draw([dict(posed[0], alpha_test=False)], 32, view)
    ok((on == bg).all() and (off != bg).any(axis=-1).sum() > 50,
       'eye: with the alpha test the cut-out card draws nothing; without it, a solid patch (%d px)' %
       (off != bg).any(axis=-1).sum())
    # the sidecar: material curves that change during the animation
    side = json.load(open(os.path.join(out, 'anims', ECODE + '_look.json')))
    ma = side.get('material_anims')
    ok(ma == [dict(material='9eye01bod1_eye', clump=ECODE + 'bod1',
                   curves={'0': [[float(k), round(0.1 * k, 6)] for k in range(5)]})],
       'eye: sidecar material_anims = the animated material curve only (%s)' % ma)
    row = list(csv.DictReader(open(os.path.join(out, ECODE + '_anims.csv'))))[0]
    ok(row.get('material_anims') == '1', 'eye: CSV material_anims column')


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
    ok(side.get('rate_sets') == [], 'sidecar: no --prm, no rate sets')
    prm_unit(tmp, src, out)


# Yuya's rates (4fgm01prm.bin, 4fgm01prm_mot), docs/xfbin-conversion.md
KNOWN_RATES = {
    '4fgm01_atk_5l': [(0, 2.0), (3, 1.0), (5, 1.5)],
    '4fgm01_atk_5m': [(0, 2.0), (6, 1.0), (8, 2.0)],
    '4fgm01_atk_5h': [(0, 1.5), (7, 1.0), (12, 4.0), (20, 0.8)],
    '4fgm01_atk_2l': [(0, 1.0), (4, 1.5)],
    '4fgm01_atk_2m': [(0, 2.0), (5, 1.5), (7, 2.0)],
    '4fgm01_atk_2h': [(0, 1.5), (8, 1.0), (10, 1.5)],
}


KNOWN_RUSH = [('PL_ANM_SPA_S_10', '_spa_05', [{'from': 11, 'to': 26}]),        # "Highway Star!"
              ('PL_ANM_SPA_S_12', '_spa_07', [{'from': 11, 'to': 22}])]        # "Sniff sniff sniff!"


# ---------------------------------------------------------------- real files
def real(src, codes, tmp):
    files = sorted(os.listdir(src))
    codes = codes or sorted({f[:-len('bod1.xfbin')] for f in files if re.match(r'^[0-9a-z]+bod1\.xfbin$', f)})
    prms = [os.path.join(src, f) for f in files if re.match(r'^[0-9a-z]+prm.*\.xfbin$', f)]
    try:
        entries = {os.path.basename(p): asbr_prm.load(p) for p in prms}
        perr = None
    except asbr_prm.PrmError as e:
        entries, perr = {}, str(e)
    ok(perr is None, 'prm: every motion PRM chunk of %d files parses to its end (%d entries)%s' % (
        len(prms), sum(len(v) for v in entries.values()), ': ' + perr if perr else ''))
    by = asbr_prm.by_anm(prms) if perr is None else {}
    for anm, want in KNOWN_RATES.items():
        if '4fgm01prm.bin.xfbin' in entries:
            got = [(r['from'], round(r['rate'], 4)) for r in by[anm][0]['rates']] if anm in by else None
            ok(got == want, 'prm: %s rates %s' % (anm, got))
    if '4fgm01prm.bin.xfbin' in entries:
        for code in ('4fgm01', '4hws01'):
            got = sorted((e['event'], e['anm'], str(e['stand_rush']['windows'])) for es in by.values() for e in es
                         if e['stand_rush'] and e['stand_rush']['allowed'] and e['anm'].startswith(code))
            want = sorted((ev, code + anm, str(w)) for ev, anm, w in KNOWN_RUSH)
            nall = sum(1 for es in by.values() for e in es if e['stand_rush'] and e['anm'].startswith(code))
            ok(got == want and nall >= 15, '%s: Stand Rush on %s (of %d Stand-mode attacks)' % (
                code, [g[0] for g in got], nall))
    for code in codes:
        out = os.path.join(tmp, code)
        sm = XF.convert(src, code, out, models=False, log=lambda *_: None, prm=prms)
        if code == '4fgm01' and '4fgm01prm.bin.xfbin' in entries:
            rs = json.load(open(os.path.join(out, 'anims', '4fgm01_atk_5l.json')))['rate_sets']
            ok(rs and [(r['from'], r['rate']) for r in rs[0]['rates']] == KNOWN_RATES['4fgm01_atk_5l'],
               '4fgm01: atk_5l sidecar rate set')
        print('     %s: %d of %d animations with rate sets' % (code, sm['anims_with_rate_sets'], sm['anim_rows']))
        if code == '4fgm01' and '4fgm01prm.bin.xfbin' in entries:
            sk = XF.Skeleton(X.load(os.path.join(src, code + 'bod1.xfbin')).clumps()[0])
            anms = {c.name: c for c in X.load(os.path.join(src, code + 'mot1.xfbin')).anms()}
            for anm, limb in (('4fgm01_atk_5l', 'foot'), ('4fgm01_atk_5h', 'foot')):
                hb = json.load(open(os.path.join(out, 'anims', anm + '.json')))['rate_sets'][0]['hitboxes'][0]
                a = anms[anm].parsed()
                at = np.array([float(hb['on'])])
                ci = [i for i, c in enumerate(a['clumps']) if c['name'] == sk.name][0]
                locs = XF.clump_locals(a, ci, sk, at)
                gw = sk.worlds([locs[i][0] if i in locs else sk.rest[i] for i in range(len(sk.names))])
                rot = gw[0][:3, :3] @ np.linalg.inv(sk.world[0][:3, :3])
                axes = rot @ np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]]).T   # left, up, forward in game space
                centre = gw[sk.index[hb['bone']]][:3, 3] + axes @ np.array(hb['offset'])
                inside = [n for n in sk.names if limb in n and
                          (np.abs(axes.T @ (gw[sk.index[n]][:3, 3] - centre)) <= np.array(hb['half_size'])).all()]
                ok(inside, '%s: frame %s hitbox (%s) holds %s' % (anm, hb['on'], hb['bone'], inside or 'no ' + limb))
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
        eye_mats = [(r['name'], m['material']) for r in rows
                    for m in json.load(open(os.path.join(out, 'anims', r['name'] + '.json')))['material_anims']
                    if 'eye' in m['material']]
        ok(not eye_mats, '%s: no animation changes an eye material (%d anims change any material); the eyes move by '
           'bone' % (code, sum(int(r['material_anims']) for r in rows)))
        real_eyes(src, code, os.path.join(tmp, code + '_models'))


def real_eyes(src, code, out):
    """the models: every two-UV-set colour layer handled; Yuya's irises baked and drawn where the game draws them"""
    from PIL import Image
    import fbx_preview as FP
    XF.convert(src, code, out, anims=False, log=lambda *_: None)
    for js in sorted(f for f in os.listdir(out) if f.endswith('.json') and not f.endswith('_summary.json')):
        info = json.load(open(os.path.join(out, js)))
        layers = {k: v['layer'] for k, v in info['materials'].items() if 'layer' in v}
        two = sorted({m['material'] for m in info['meshes'] if m['uv_sets'] >= 2})
        lost = [m for m in two if m not in layers and XF.texture_layer(info['materials'][m]['textures'][:2])]
        ok(not lost, '%s: every material with a second colour layer on UV set 1 is baked or a 0 blend (%s)%s' % (
            js, ', '.join('%s: %s' % (k, v['kind']) for k, v in sorted(layers.items())) or 'none',
            ' LOST: %s' % lost if lost else ''))
        ok(all(v['kind'] == 'overlay' or (v['kind'] == 'blend' and not v['weight']) or
               (v['kind'] == 'not baked' and 'missing' in v['note']) for v in layers.values()),
           '%s: no layer left unbaked unless its textures are not in the files (shared effect textures)' % js)
    if code != '4fgm01':
        return
    info = json.load(open(os.path.join(out, '4fgm01_model.json')))
    eyes = {k: v['layer'] for k, v in info['materials'].items() if 'layer' in v}
    ok(sorted(eyes) == ['4fgm01bod1_eye_l', '4fgm01bod1_eye_r'] and
       all(v['kind'] == 'overlay' and v['layer'] == 't_4fgm01_iris' and v['base_colour'] == [255, 255, 255]
           and v['base_spread'] == 0 for v in eyes.values()),
       '4fgm01: both eyes bake t_4fgm01_iris over a flat white eye white')
    img = {n: np.asarray(Image.open(os.path.join(out, info['textures'][n])).convert('RGBA'))
           for n in ('t_4fgm01_iris', 't_4fgm01_body01_d_#0', 't_4fgm01_iris_on_ffffff')}
    cl = X.load(os.path.join(src, '4fgm01bod1.xfbin')).clumps()[0]
    game = {m['name']: m['uvs'] for m in XF.model_meshes(XF.Skeleton(cl), X.all_models(cl))}
    items = {it['name']: it for it in FP.meshes(FP.Scene(os.path.join(out, '4fgm01_model.fbx')))}
    # the eyelash cards: cut-out triangles of solid black texels round the eyes, nowhere else
    cut = info['materials']['4fgm01bod1_skin'].get('alpha_cutout', {})
    meshes = {m['name']: m for m in XF.model_meshes(XF.Skeleton(cl), X.all_models(cl))}
    eyes_c = [meshes[n]['pos'].mean(0) for n in meshes if ' eye_' in n]
    face = meshes[[n for n in meshes if n.startswith('4fgm01t0 face (1)')][0]]
    cen = face['uvs'][0][face['faces']].mean(1)
    tx = XF._sample(img['t_4fgm01_body01_d_#0'], cen)
    sel = tx[:, 3] < 128
    dist = np.min([np.linalg.norm(face['pos'][face['faces']].mean(1)[sel] - e, axis=1) for e in eyes_c], 0)
    ok(cut.get('triangles') == int(sel.sum()) > 100 and cut.get('meshes') == [face['name']] and
       (tx[sel, :3].max(1) < 40).all() and dist.max() < 10,
       '4fgm01: alpha_cutout = %d face triangles, all solid black texels within %.1f of an eye (the eyelash cards)'
       % (sel.sum(), dist.max()))
    for side in ('eye_r', 'eye_l'):
        name = [n for n in game if '4fgm01t0 %s ' % side in n][0]
        uv0, uv1 = game[name]
        fuv = items[name]['uv']
        bad = 0
        for (a0, b0), (a1, b1), (u, v) in zip(uv0, uv1, fuv):
            t = _texel(img['t_4fgm01_iris'], a1, b1).astype(float)
            bc = _texel(img['t_4fgm01_body01_d_#0'], a0, b0).astype(float)
            want = np.round(t[:3] * t[3] / 255 + bc[:3] * (1 - t[3] / 255))
            bad += np.abs(_texel(img['t_4fgm01_iris_on_ffffff'], u, v)[:3] - want).max() > 1
        front = int(np.argmin(np.abs(uv1).max(1)))
        pupil = _texel(img['t_4fgm01_iris_on_ffffff'], *fuv[front])[:3]
        ok(bad == 0 and pupil.max() < 60,
           '4fgm01 %s: all %d vertices show the game\'s iris-over-white colour (%d differ); the front vertex '
           '(UV set 1 %s) the pupil %s' % (side, len(uv0), bad, np.round(uv1[front], 3).tolist(), pupil.tolist()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--real', default=os.environ.get('ASBR_XFBIN_DIR'))
    ap.add_argument('--code', action='append', default=[])
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        unit(os.path.join(tmp, 'unit'))
        eye_unit(os.path.join(tmp, 'eye'))
        if a.real:
            real(a.real, a.code, os.path.join(tmp, 'real'))
        else:
            print('(no --real DIR / ASBR_XFBIN_DIR: the real-file checks are skipped)')
    print('\n%s' % ('ALL OK' if not FAIL else '%d FAILED' % len(FAIL)))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
