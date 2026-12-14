#!/usr/bin/env python3
"""Test fixtures for the Moveset Mapper (tools/MovesetMapper, tools/moveset_mapper.py): made-up FBX rigs and animations
and a made-up Smash 4 base fighter. Deterministic, no game data.

  python3 tools/moveset_mapper_fixtures.py OUTDIR

Writes into OUTDIR:
  rig_a.fbx          binary FBX 7400, Blender-style: an "Armature" Null (-90 about X: Z-up bones in a Y-up file) over a
                     UE4-mannequin-named rig (root, pelvis, spine_01-03, clavicle_l, upperarm_l, ...), two extra bones
                     (weapon_r: a Null a skin cluster links, ik_foot_root / ik_foot_l), a mesh "Body" and a mesh
                     "Sword"; three takes at 60 fps: "Armature|Idle" (40 frames), "Armature|Attack" (30),
                     "Armature|Empty" (no curves, 10)
  rig_a_7500.fbx     the same in binary FBX 7500 (64-bit node records)
  rig_b_ascii.fbx    ASCII FBX 7.4, a Mixamo-named rig ("mixamorig:Hips", LeftUpLeg ...) at 30 fps (TimeMode 14,
                     CustomFrameRate 30): PreRotation on the arms, RotationOrder ZXY on the head, one take
                     "mixamo.com" from frame 1 to 20 (LocalStart 1)
  clips/             a folder of rig A files with one take each at 30 fps: walk.fbx ("Armature|Walk", 24 frames),
                     jump.fbx ("Armature|Jump", 16: the pelvis's Z curve has 5 keys, linear), taunt.fbx
                     ("Armature|Taunt", 20: constant keys on the head, cubic keys on the spine)
  base/testbase/     a Smash 4 fighter folder: model/body/c00/model.vbn (34 Smash-named bones), motion/body/main.pac
                     (19 motions, FitTestbaseBodyMain*.omo), motion/bodyentry, bodyresult, bodyroutemap, and
                     script/animcmd/body/game.bin (an ACMD file holding scripts for some of them)
  expected.json      what a reader must find: per FBX file its version, kind, fps, bones (name, parent), meshes,
                     clips (name, first frame, frame count, fps), the bones' rest world positions; per clip the
                     channel values (translation, rotation in degrees, scaling) of every bone at sampled frames, from
                     the curves written (the generator's own values)
"""
import json
import math
import os
import struct
import sys
import zlib

TICKS = 46186158000


# ---------------------------------------------------------------- an FBX node tree and its writers
class N:
    def __init__(self, name, props=(), kids=()):
        self.name, self.props, self.kids = name, list(props), list(kids)


def _bin_prop(t, v):
    if t == 'S':
        b = v.encode('latin-1') if isinstance(v, str) else v
        return b'S' + struct.pack('<I', len(b)) + b
    if t == 'NAME':                                     # (class, name): "name\x00\x01class"
        b = (v[1] + '\x00\x01' + v[0]).encode('latin-1')
        return b'S' + struct.pack('<I', len(b)) + b
    if t == 'L':
        return b'L' + struct.pack('<q', v)
    if t == 'I':
        return b'I' + struct.pack('<i', v)
    if t == 'D':
        return b'D' + struct.pack('<d', v)
    if t == 'F':
        return b'F' + struct.pack('<f', v)
    if t == 'C':
        return b'C' + struct.pack('<B', 1 if v else 0)
    if t == 'Y':
        return b'Y' + struct.pack('<h', v)
    if t in ('f', 'd', 'l', 'i', 'b'):
        fmt = {'f': 'f', 'd': 'd', 'l': 'q', 'i': 'i', 'b': 'b'}[t]
        raw = struct.pack('<%d%s' % (len(v), fmt), *v)
        if len(v) > 8:                                  # longer arrays zlib-compressed (encoding 1)
            comp = zlib.compress(raw, 9)
            return t.encode() + struct.pack('<III', len(v), 1, len(comp)) + comp
        return t.encode() + struct.pack('<III', len(v), 0, len(raw)) + raw
    raise ValueError(t)


def _bin_node(n, at, wide):
    props = b''.join(_bin_prop(t, v) for t, v in n.props)
    nm = n.name.encode()
    hl = (25 if wide else 13) + len(nm) + len(props)
    body = b''
    pos = at + hl
    for k in n.kids:
        b = _bin_node(k, pos, wide)
        body += b
        pos += len(b)
    null = bytes(25 if wide else 13)
    if n.kids or not n.props:
        body += null
    end = at + hl + len(body)
    head = struct.pack('<QQQ' if wide else '<III', end, len(n.props), len(props))
    return head + struct.pack('<B', len(nm)) + nm + props + body


def write_binary(path, top, version=7400):
    wide = version >= 7500
    out = bytearray(b'Kaydara FBX Binary  \x00\x1a\x00' + struct.pack('<I', version))
    for n in top:
        out += _bin_node(n, len(out), wide)
    out += bytes(25 if wide else 13)
    out += bytes(16)                                    # (a stand-in footer: readers stop at the null record)
    with open(path, 'wb') as f:
        f.write(bytes(out))


def _fmt_float(x):
    r = repr(float(x))
    return r[:-2] if r.endswith('.0') else r


def _asc_val(t, v):
    if t == 'S':
        return '"%s"' % v.replace('"', '&quot;')
    if t == 'NAME':
        return '"%s::%s"' % (v[0], v[1])
    if t in ('D', 'F'):
        return _fmt_float(v)
    if t in ('I', 'L', 'Y'):
        return str(int(v))
    if t == 'C':
        return 'T' if v else 'F'
    raise ValueError(t)


def _asc_node(n, ind):
    pad = '\t' * ind
    arr = [p for p in n.props if p[0] in ('d', 'f', 'l', 'i', 'b')]
    if arr:
        t, v = arr[0]
        vals = ','.join(str(int(x)) if t in ('l', 'i', 'b') else _fmt_float(x) for x in v)
        # long arrays wrap over lines, as the FBX SDK writes them
        chunks = [vals[i:i + 120] for i in range(0, len(vals), 120)] if len(v) > 30 else [vals]
        body = ('\n' + pad + '\t').join(chunks)
        return '%s%s: *%d {\n%s\ta: %s\n%s}\n' % (pad, n.name, len(v), pad, body, pad)
    s = '%s%s: %s' % (pad, n.name, ', '.join(_asc_val(t, v) for t, v in n.props))
    if n.kids or not n.props:
        s += ' {\n' + ''.join(_asc_node(k, ind + 1) for k in n.kids) + pad + '}'
    return s + '\n'


def write_ascii(path, top):
    text = ('; FBX 7.4.0 project file\n; Moveset Mapper test fixture (tools/moveset_mapper_fixtures.py)\n'
            '; ----------------------------------------------------\n\n' + ''.join(_asc_node(n, 0) for n in top))
    with open(path, 'w', newline='\n') as f:
        f.write(text)


# ---------------------------------------------------------------- scene building
def P(name, kind, *vals):
    """a Properties70 P entry: (name, type, label, flags, values...)"""
    types = {'int': ('int', 'Integer', ''), 'double': ('double', 'Number', ''), 'enum': ('enum', '', ''),
             'ktime': ('KTime', 'Time', ''), 'vec': (name, '', 'A'), 'vec3': ('Vector3D', 'Vector', ''),
             'number': ('Number', '', 'A'), 'string': ('KString', '', '')}
    t, label, flags = types[kind]
    props = [('S', name), ('S', t), ('S', label), ('S', flags)]
    for v in vals:
        if kind in ('int', 'enum'):
            props.append(('I', v))
        elif kind == 'ktime':
            props.append(('L', v))
        elif kind == 'string':
            props.append(('S', v))
        else:
            props.append(('D', float(v)))
    return N('P', props)


def euler_m(deg, order='XYZ'):
    """3x3 (nested lists) rotation from x / y / z degrees, the axes applied in `order` (XYZ: Rz Ry Rx)"""
    def rot(ax, a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return {'X': [[1, 0, 0], [0, c, -s], [0, s, c]], 'Y': [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                'Z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax]
    m = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for ax in order:
        m = mm3(rot(ax, deg['XYZ'.index(ax)]), m)
    return m


def mm3(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mm4(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def affine(r, t):
    return [r[0] + [t[0]], r[1] + [t[1]], r[2] + [t[2]], [0, 0, 0, 1]]


def transpose3(r):
    return [[r[j][i] for j in range(3)] for i in range(3)]


class Bone:
    def __init__(self, name, parent, world, typ='LimbNode', rot=(0, 0, 0), pre=None, order=0):
        self.name, self.parent, self.world, self.typ = name, parent, world, typ
        self.rot, self.pre, self.order = rot, pre, order


ORDERS = {0: 'XYZ', 1: 'XZY', 2: 'YZX', 3: 'YXZ', 4: 'ZXY', 5: 'ZYX'}


class Scene:
    """bones by name (world rest positions given, in the armature's space; rest rotations zero unless given, so a
    bone's Lcl Translation is its offset from its parent through the parents' rotations); takes; meshes"""

    def __init__(self, ascii_names=False):
        self.bones = []
        self.by = {}
        self.ids = {}
        self.next_id = 1000
        self.takes = []

    def nid(self):
        self.next_id += 7
        return self.next_id

    def add(self, b):
        self.bones.append(b)
        self.by[b.name] = b
        self.ids[b.name] = self.nid()

    def rest_rot(self, b):
        r = euler_m(b.rot, ORDERS[b.order])
        if b.pre is not None:
            r = mm3(euler_m(b.pre, 'XYZ'), r)
        return r

    def rest_world(self, name):
        """4x4 world rest matrix (the armature's space; Null ancestors included)"""
        b = self.by[name]
        local = affine(self.rest_rot(b), self.lcl_t(b))
        return local if b.parent is None else mm4(self.rest_world(b.parent), local)

    def lcl_t(self, b):
        if b.parent is None:
            return list(b.world)
        pw = self.rest_world(b.parent)
        d = [b.world[i] - pw[i][3] for i in range(3)]
        r = transpose3([row[:3] for row in pw[:3]])     # parents are unscaled: the inverse is the transpose
        return [sum(r[i][k] * d[k] for k in range(3)) for i in range(3)]


def model_node(sc, b):
    props = [P('Lcl Translation', 'vec', *sc.lcl_t(b)), P('Lcl Rotation', 'vec', *b.rot),
             P('Lcl Scaling', 'vec', 1, 1, 1)]
    if b.pre is not None:
        props.insert(0, P('PreRotation', 'vec3', *b.pre))
        props.insert(0, P('RotationActive', 'int', 1))
    if b.order:
        props.insert(0, P('RotationOrder', 'enum', b.order))
    return N('Model', [('L', sc.ids[b.name]), ('NAME', ('Model', b.name)), ('S', b.typ)],
             [N('Version', [('I', 232)]), N('Properties70', [], props), N('Shading', [('C', True)]),
              N('Culling', [('S', 'CullingOff')])])


def curve_node(cid, values, fps, start, kind='linear', keys=None):
    """an AnimationCurve: one key a frame (keys None) or at the given frames; kind linear / constant / cubic"""
    frames = list(range(len(values))) if keys is None else keys
    vals = [values[f] for f in frames]
    times = [int(round((start + f) / fps * TICKS)) for f in frames]
    n = len(vals)
    if kind == 'cubic':                                 # slopes per second from the neighbours (Catmull-Rom)
        flags, data, refs = [], [], []
        sl = []
        for k in range(n):
            a, b = max(k - 1, 0), min(k + 1, n - 1)
            sl.append((vals[b] - vals[a]) / ((times[b] - times[a]) / TICKS) if b > a else 0.0)
        for k in range(n):
            flags.append(0x08 | 0x400)
            data += [sl[k], sl[min(k + 1, n - 1)], 218434821, 0]
            refs.append(1)
    elif kind == 'constant':
        flags, data, refs = [0x02], [0.0, 0.0, 218434821, 0], [n]
    else:
        flags, data, refs = [0x4 | 0x100 | 0x2000 | 0x4000], [0.0, 0.0, 218434821, 0], [n]   # Blender's flags
    return N('AnimationCurve', [('L', cid), ('NAME', ('AnimCurve', '')), ('S', '')], [
        N('Default', [('D', float(vals[0]))]), N('KeyVer', [('I', 4009)]),
        N('KeyTime', [('l', times)]), N('KeyValueFloat', [('f', vals)]),
        N('KeyAttrFlags', [('i', flags)]), N('KeyAttrDataFloat', [('f', data)]), N('KeyAttrRefCount', [('i', refs)])])


def f32(x):
    return struct.unpack('<f', struct.pack('<f', x))[0]


class Take:
    """name, frames, fps, first frame; channels {bone: {prop: [per axis: values a frame or None]}}; per-curve kinds and
    key frames ({(bone, prop, axis): (kind, keys)})"""

    def __init__(self, name, frames, fps, start=0):
        self.name, self.frames, self.fps, self.start = name, frames, fps, start
        self.ch = {}
        self.kinds = {}

    def set(self, bone, prop, axis, values, kind='linear', keys=None):
        self.ch.setdefault(bone, {}).setdefault(prop, [None, None, None])[axis] = [f32(v) for v in values]
        self.kinds[(bone, prop, axis)] = (kind, keys)


def anim_objects(sc, take, objs, conns):
    sid, lid = sc.nid(), sc.nid()
    t0 = int(round(take.start / take.fps * TICKS))
    t1 = int(round((take.start + take.frames - 1) / take.fps * TICKS))
    objs.append(N('AnimationStack', [('L', sid), ('NAME', ('AnimStack', take.name)), ('S', '')],
                  [N('Properties70', [], [P('LocalStart', 'ktime', t0), P('LocalStop', 'ktime', t1),
                                          P('ReferenceStart', 'ktime', t0), P('ReferenceStop', 'ktime', t1)])]))
    objs.append(N('AnimationLayer', [('L', lid), ('NAME', ('AnimLayer', 'BaseLayer')), ('S', '')]))
    conns.append(('OO', lid, sid))
    short = {'Lcl Translation': 'T', 'Lcl Rotation': 'R', 'Lcl Scaling': 'S'}
    for bone in sorted(take.ch, key=lambda n: sc.ids[n]):
        for prop in ('Lcl Translation', 'Lcl Rotation', 'Lcl Scaling'):
            axes = take.ch[bone].get(prop)
            if not axes:
                continue
            cnid = sc.nid()
            dflt = [axes[k][0] if axes[k] else 0.0 for k in range(3)]
            objs.append(N('AnimationCurveNode', [('L', cnid), ('NAME', ('AnimCurveNode', short[prop])), ('S', '')],
                          [N('Properties70', [], [P('d|X', 'number', dflt[0]), P('d|Y', 'number', dflt[1]),
                                                  P('d|Z', 'number', dflt[2])])]))
            conns.append(('OO', cnid, lid))
            conns.append(('OP', cnid, sc.ids[bone], prop))
            for k, ax in enumerate(('d|X', 'd|Y', 'd|Z')):
                if axes[k] is None:
                    continue
                cid = sc.nid()
                kind, keys = take.kinds[(bone, prop, k)]
                objs.append(curve_node(cid, axes[k], take.fps, take.start, kind, keys))
                conns.append(('OP', cid, cnid, ax))


def scene_tree(sc, takes, timemode, custom_fps=24.0, version=7400, meshes=(), armature=None, cluster_on=None):
    gs = N('GlobalSettings', [], [N('Version', [('I', 1000)]), N('Properties70', [], [
        P('UpAxis', 'int', 1), P('UpAxisSign', 'int', 1), P('FrontAxis', 'int', 2), P('FrontAxisSign', 'int', 1),
        P('CoordAxis', 'int', 0), P('CoordAxisSign', 'int', 1), P('OriginalUpAxis', 'int', 2),
        P('OriginalUpAxisSign', 'int', 1), P('UnitScaleFactor', 'double', 1.0),
        P('OriginalUnitScaleFactor', 'double', 1.0), P('TimeMode', 'enum', timemode),
        P('CustomFrameRate', 'double', custom_fps)])])
    head = N('FBXHeaderExtension', [], [N('FBXHeaderVersion', [('I', 1003)]), N('FBXVersion', [('I', version)]),
                                        N('Creator', [('S', 'moveset_mapper_fixtures')])])
    objs, conns = [], []
    for b in sc.bones:
        objs.append(model_node(sc, b))
        conns.append(('OO', sc.ids[b.name], 0 if b.parent is None else sc.ids[b.parent]))
    for mname, parent in meshes:
        gid, mid = sc.nid(), sc.nid()
        objs.append(N('Geometry', [('L', gid), ('NAME', ('Geometry', mname)), ('S', 'Mesh')], [
            N('Vertices', [('d', [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1])]),
            N('PolygonVertexIndex', [('i', [0, 1, -3, 0, 2, -4])])]))
        objs.append(N('Model', [('L', mid), ('NAME', ('Model', mname)), ('S', 'Mesh')],
                      [N('Version', [('I', 232)]), N('Properties70', [], [])]))
        conns.append(('OO', gid, mid))
        conns.append(('OO', mid, 0 if parent is None else sc.ids[parent]))
        if cluster_on and mname == meshes[0][0]:
            skid, clid = sc.nid(), sc.nid()
            objs.append(N('Deformer', [('L', skid), ('NAME', ('Deformer', '')), ('S', 'Skin')],
                          [N('Version', [('I', 101)])]))
            objs.append(N('Deformer', [('L', clid), ('NAME', ('SubDeformer', '')), ('S', 'Cluster')],
                          [N('Version', [('I', 100)]), N('Indexes', [('i', [0, 1])]),
                           N('Weights', [('d', [1.0, 1.0])])]))
            conns.append(('OO', skid, gid))
            conns.append(('OO', clid, skid))
            conns.append(('OO', sc.ids[cluster_on], clid))
    for take in takes:
        anim_objects(sc, take, objs, conns)
    cn = []
    for c in conns:
        props = [('S', c[0]), ('L', c[1]), ('L', c[2])]
        if len(c) > 3:
            props.append(('S', c[3]))
        cn.append(N('C', props))
    takes_n = N('Takes', [], [N('Current', [('S', takes[0].name if takes else '')])])
    return [head, gs, N('Documents', [], [N('Count', [('I', 1)])]), N('Objects', [], objs), N('Connections', [], cn),
            takes_n]


# ---------------------------------------------------------------- rig A (UE4 names, Blender armature, Z-up bones)
def rig_a():
    sc = Scene()
    # the armature: a Null turned -90 about X (Blender's Z-up -> the file's Y-up)
    sc.add(Bone('Armature', None, (0, 0, 0), typ='Null', rot=(-90, 0, 0)))
    w = {
        'root': ('Armature', (0, 0, 0)), 'pelvis': ('root', (0, 0, 95)), 'spine_01': ('pelvis', (0, 0, 105)),
        'spine_02': ('spine_01', (0, 0, 120)), 'spine_03': ('spine_02', (0, 0, 135)),
        'neck_01': ('spine_03', (0, 0, 150)), 'head': ('neck_01', (0, 0, 160)), 'head_end': ('head', (0, 0, 180)),
        'thigh_l': ('pelvis', (10, 0, 92)), 'calf_l': ('thigh_l', (10, 1, 50)), 'foot_l': ('calf_l', (10, 0, 8)),
        'ball_l': ('foot_l', (10, -12, 2)),
        'clavicle_l': ('spine_03', (5, 0, 145)), 'upperarm_l': ('clavicle_l', (18, 0, 145)),
        'lowerarm_l': ('upperarm_l', (45, 2, 145)), 'hand_l': ('lowerarm_l', (70, 0, 145)),
        'thumb_01_l': ('hand_l', (73, -3, 144)), 'thumb_02_l': ('thumb_01_l', (76, -5, 143)),
        'index_01_l': ('hand_l', (78, -1, 145)), 'index_02_l': ('index_01_l', (82, -1, 145)),
        'index_03_l': ('index_02_l', (85, -1, 145)),
        'ik_foot_root': ('root', (0, 0, 0)), 'ik_foot_l': ('ik_foot_root', (10, 0, 8)),
    }
    order = ['root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'head_end',
             'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'thumb_01_l', 'thumb_02_l', 'index_01_l', 'index_02_l',
             'index_03_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thumb_01_r', 'thumb_02_r', 'index_01_r',
             'index_02_r', 'index_03_r', 'weapon_r', 'thigh_l', 'calf_l', 'foot_l', 'ball_l', 'thigh_r', 'calf_r',
             'foot_r', 'ball_r', 'ik_foot_root', 'ik_foot_l']
    for k in list(w):
        if k.endswith('_l') and not k.startswith('ik_'):
            p, (x, y, z) = w[k]
            w[k[:-2] + '_r'] = (p[:-2] + '_r' if p.endswith('_l') else p, (-x, y, z))
    w['weapon_r'] = ('hand_r', (-75, -5, 145))
    for name in order:
        parent, (x, y, z) = w[name]
        # positions given in Blender's Z-up armature space; the file's (the armature's -90 about X): (x, z, -y)
        sc.add(Bone(name, parent, (x, z, -y), typ='Null' if name == 'weapon_r' else 'LimbNode'))
    return sc


SWING = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'upperarm_l', 'lowerarm_l',
         'hand_l', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'thigh_r', 'calf_r', 'foot_l', 'foot_r']


def swing_take(sc, name, frames, fps, amp, start=0, phase=0.0):
    """every SWING bone's rotation as sines (one key a frame, linear), the pelvis bobbing in Z"""
    t = Take(name, frames, fps, start)
    for i, bone in enumerate(SWING):
        if bone not in sc.by:
            continue
        for ax in range(3):
            a = amp * (1.0 if ax == i % 3 else 0.3)
            t.set(bone, 'Lcl Rotation', ax, [a * math.sin(2 * math.pi * f / frames + phase + 0.7 * i + ax)
                                             for f in range(frames)])
    pel = sc.lcl_t(sc.by[SWING[0]]) if SWING[0] in sc.by else None
    if pel is not None:
        for ax in range(3):
            t.set(SWING[0], 'Lcl Translation', ax, [pel[ax] + (3.0 * math.sin(4 * math.pi * f / frames)
                                                               if ax == 2 else 0.0) for f in range(frames)])
    return t


def rig_a_takes(sc):
    idle = swing_take(sc, 'Armature|Idle', 40, 60.0, 6.0)
    attack = swing_take(sc, 'Armature|Attack', 30, 60.0, 40.0, phase=1.0)
    attack.set('hand_r', 'Lcl Scaling', 0, [1.0 + 0.5 * math.sin(math.pi * f / 29) for f in range(30)])
    attack.set('hand_r', 'Lcl Scaling', 1, [1.0] * 30)
    attack.set('hand_r', 'Lcl Scaling', 2, [1.0] * 30)
    empty = Take('Armature|Empty', 10, 60.0)
    return [idle, attack, empty]


# ---------------------------------------------------------------- rig B (Mixamo names, Y-up, ASCII)
def rig_b():
    sc = Scene()
    m = 'mixamorig:'
    w = [('Hips', None, (0, 100, 0)), ('Spine', 'Hips', (0, 110, 0)), ('Spine1', 'Spine', (0, 122, 0)),
         ('Spine2', 'Spine1', (0, 134, 0)), ('Neck', 'Spine2', (0, 150, 0)), ('Head', 'Neck', (0, 160, 1)),
         ('HeadTop_End', 'Head', (0, 180, 1)),
         ('LeftShoulder', 'Spine2', (6, 145, 0)), ('LeftArm', 'LeftShoulder', (17, 145, 0)),
         ('LeftForeArm', 'LeftArm', (43, 145, -1)), ('LeftHand', 'LeftForeArm', (67, 145, 0)),
         ('LeftHandIndex1', 'LeftHand', (75, 145, 2)), ('LeftHandIndex2', 'LeftHandIndex1', (79, 145, 2)),
         ('LeftHandIndex3', 'LeftHandIndex2', (82, 145, 2)),
         ('RightShoulder', 'Spine2', (-6, 145, 0)), ('RightArm', 'RightShoulder', (-17, 145, 0)),
         ('RightForeArm', 'RightArm', (-43, 145, -1)), ('RightHand', 'RightForeArm', (-67, 145, 0)),
         ('RightHandIndex1', 'RightHand', (-75, 145, 2)), ('RightHandIndex2', 'RightHandIndex1', (-79, 145, 2)),
         ('RightHandIndex3', 'RightHandIndex2', (-82, 145, 2)),
         ('LeftUpLeg', 'Hips', (9, 95, 0)), ('LeftLeg', 'LeftUpLeg', (9, 52, 1)), ('LeftFoot', 'LeftLeg', (9, 9, -2)),
         ('LeftToeBase', 'LeftFoot', (9, 2, 10)), ('LeftToe_End', 'LeftToeBase', (9, 2, 16)),
         ('RightUpLeg', 'Hips', (-9, 95, 0)), ('RightLeg', 'RightUpLeg', (-9, 52, 1)),
         ('RightFoot', 'RightLeg', (-9, 9, -2)), ('RightToeBase', 'RightFoot', (-9, 2, 10)),
         ('RightToe_End', 'RightToeBase', (-9, 2, 16))]
    for name, parent, pos in w:
        pre = None
        if name in ('LeftArm', 'RightArm'):
            pre = (0, 0, 90 if name.startswith('Left') else -90)
        sc.add(Bone(m + name, None if parent is None else m + parent, pos, pre=pre, order=4 if name == 'Head' else 0))
    return sc


def rig_b_takes(sc):
    m = 'mixamorig:'
    t = Take('mixamo.com', 20, 30.0, start=1)
    for i, bone in enumerate(['Hips', 'Spine', 'Spine1', 'Head', 'LeftArm', 'LeftForeArm', 'RightArm', 'LeftUpLeg']):
        for ax in range(3):
            t.set(m + bone, 'Lcl Rotation', ax, [15.0 * math.sin(2 * math.pi * f / 19 + i + ax) for f in range(20)])
    hips = sc.lcl_t(sc.by[m + 'Hips'])
    for ax in range(3):
        t.set(m + 'Hips', 'Lcl Translation', ax, [hips[ax] + (5.0 * f / 19 if ax == 2 else 0.0) for f in range(20)])
    return [t]


# ---------------------------------------------------------------- the clips folder (rig A, one take a file, 30 fps)
def folder_takes(sc):
    walk = swing_take(sc, 'Armature|Walk', 24, 30.0, 20.0, phase=0.5)
    jump = swing_take(sc, 'Armature|Jump', 16, 30.0, 10.0, phase=2.0)
    pel = sc.lcl_t(sc.by['pelvis'])
    keys = [0, 4, 8, 12, 15]
    zs = [pel[2] + v for v in (0.0, -10.0, 30.0, 20.0, 0.0)]
    vals = [0.0] * 16
    for k, z in zip(keys, zs):
        vals[k] = z
    jump.set('pelvis', 'Lcl Translation', 2, vals, kind='linear', keys=keys)
    taunt = swing_take(sc, 'Armature|Taunt', 20, 30.0, 25.0, phase=3.0)
    hk = [0, 5, 10, 19]
    hv = [0.0] * 20
    for k, v in zip(hk, (0.0, 30.0, -20.0, 5.0)):
        hv[k] = v
    for ax in range(3):
        taunt.set('head', 'Lcl Rotation', ax, hv if ax == 1 else [0.0] * 20, kind='constant',
                  keys=hk if ax == 1 else [0, 19])
    sk = [0, 6, 13, 19]
    sv = [0.0] * 20
    for k, v in zip(sk, (0.0, 20.0, -15.0, 10.0)):
        sv[k] = v
    taunt.set('spine_02', 'Lcl Rotation', 2, sv, kind='cubic', keys=sk)
    return [('walk.fbx', walk), ('jump.fbx', jump), ('taunt.fbx', taunt)]


def take_value(take, bone, prop, ax, f):
    """the value a reader must find at integer frame f (None: not a generator-known value, e.g. cubic)"""
    vals = take.ch[bone][prop][ax]
    kind, keys = take.kinds[(bone, prop, ax)]
    if keys is None:
        return vals[f]
    if kind == 'cubic':
        return vals[f] if f in keys else None
    i = max(k for k in range(len(keys)) if keys[k] <= f)
    if keys[i] == f or i == len(keys) - 1:
        return vals[keys[i]]
    if kind == 'constant':
        return vals[keys[i]]
    a, b = keys[i], keys[i + 1]
    return vals[a] + (vals[b] - vals[a]) * (f - a) / (b - a)


# ---------------------------------------------------------------- the base fighter (Smash names, made-up rest pose)
BASE_BONES = [
    # name, parent, local position (Y-up, facing +Z, the fighter's left at +X; about 12 units tall)
    ('TransN', None, (0, 0, 0)), ('RotN', 'TransN', (0, 6.0, 0)), ('HipN', 'RotN', (0, -0.5, 0)),
    ('LLegJ', 'HipN', (1.0, 0, 0)), ('LKneeJ', 'LLegJ', (0, -2.2, 0)), ('LFootJ', 'LKneeJ', (0, -2.0, 0)),
    ('LToeN', 'LFootJ', (0, -0.8, 1.2)),
    ('RLegJ', 'HipN', (-1.0, 0, 0)), ('RKneeJ', 'RLegJ', (0, -2.2, 0)), ('RFootJ', 'RKneeJ', (0, -2.0, 0)),
    ('RToeN', 'RFootJ', (0, -0.8, 1.2)),
    ('WaistN', 'HipN', (0, 1.0, 0)), ('BustN', 'WaistN', (0, 1.4, 0)),
    ('LShoulderN', 'BustN', (0.8, 0.9, 0)), ('LShoulderJ', 'LShoulderN', (0.9, 0, 0)),
    ('LArmJ', 'LShoulderJ', (1.6, 0, 0)), ('LHandN', 'LArmJ', (1.6, 0, 0)),
    ('LThumb1N', 'LHandN', (0.3, -0.2, 0.3)), ('LIndex1N', 'LHandN', (1.0, 0, 0.2)),
    ('LIndex2N', 'LIndex1N', (0.5, 0, 0)), ('LIndex3N', 'LIndex2N', (0.4, 0, 0)),
    ('RShoulderN', 'BustN', (-0.8, 0.9, 0)), ('RShoulderJ', 'RShoulderN', (-0.9, 0, 0)),
    ('RArmJ', 'RShoulderJ', (-1.6, 0, 0)), ('RHandN', 'RArmJ', (-1.6, 0, 0)),
    ('RThumb1N', 'RHandN', (-0.3, -0.2, 0.3)), ('RIndex1N', 'RHandN', (-1.0, 0, 0.2)),
    ('RIndex2N', 'RIndex1N', (-0.5, 0, 0)), ('RIndex3N', 'RIndex2N', (-0.4, 0, 0)),
    ('NeckN', 'BustN', (0, 1.2, 0)), ('HeadN', 'NeckN', (0, 1.0, 0.1)),
    ('LHaveN', 'LHandN', (0.6, 0, 0)), ('RHaveN', 'RHandN', (-0.6, 0, 0)), ('ThrowN', 'RotN', (0, 0, 0)),
]

BASE_MOTIONS = {
    'body': [('A00Wait1', 60), ('A00Wait2', 80), ('A01WalkSlow', 40), ('A02Dash', 16), ('A02Run', 30),
             ('A03JumpSquat', 3), ('A03JumpF', 40), ('A04Fall', 30), ('B00Guard', 20), ('B02EscapeF', 30),
             ('C00Attack11', 20), ('C01AttackS3S', 28), ('C03AttackS4S', 45), ('C05AttackAirN', 40),
             ('D00SpecialN', 50), ('E01ThrowF', 35), ('F00DamageHi1', 15), ('G01CliffCatch', 10),
             ('H00LightGet', 12)],
    'bodyentry': [('J00Entry', 90)],
    'bodyresult': [('J02Win1', 100), ('J02Win1Wait', 60), ('J02Lose', 120)],
    'bodyroutemap': [('A00Wait1', 60), ('J01AppealHi', 70)],
}
BASE_SCRIPTS = ['Wait1', 'Attack11', 'AttackS3S', 'AttackS4S', 'AttackAirN', 'SpecialN', 'ThrowF']


def crc32(s):
    return zlib.crc32(s.lower().encode()) & 0xFFFFFFFF


def vbn_bytes(bones):
    idx = {b[0]: i for i, b in enumerate(bones)}
    out = struct.pack('>4sHHI4I', b'VBN ', 1, 2, len(bones), len(bones), 0, 0, 0)
    for name, parent, _pos in bones:
        out += name.encode().ljust(64, b'\0') + struct.pack('>IiI', 0, 0x0FFFFFFF if parent is None else idx[parent],
                                                             crc32(name))
    for _name, _parent, pos in bones:
        out += struct.pack('>9f', pos[0], pos[1], pos[2], 0, 0, 0, 1, 1, 1)
    return out


def omo_bytes(frames):
    """an OMO with no bone tracks, `frames` long"""
    return b'OMO ' + struct.pack('>HHIH', 1, 3, 0x0E8, 0) + struct.pack('>HHH', 0, frames, 0) + \
        struct.pack('>III', 0x20, 0x20, 0x20)


def pac_bytes(entries):
    entries = sorted(entries, key=lambda e: e[0])
    n = len(entries)
    head = 0x10 + 12 * n
    names, noffs = b'', []
    for name, _ in entries:
        noffs.append(head + len(names))
        names += name.encode() + b'\0'
    pos = (head + len(names) + 15) // 16 * 16
    body, doffs = b'', []
    for i, (_, data) in enumerate(entries):
        doffs.append(pos + len(body))
        body += data
        if i + 1 < n:
            body += b'\0' * ((len(body) + 15) // 16 * 16 - len(body))
    out = b'KCAP' + struct.pack('>III', 0, n, 0)
    out += struct.pack('>%dI' % n, *noffs) + struct.pack('>%dI' % n, *doffs)
    out += struct.pack('>%dI' % n, *[len(d) for _, d in entries]) + names
    return out + b'\0' * (pos - len(out)) + body


def acmd_bytes(names):
    """a big-endian ACMD file: each script one "script end" command (0x5766F889)"""
    hs = sorted(crc32(n) for n in names)
    head = 0x10 + 8 * len(hs)
    out = b'ACMD' + struct.pack('>HHII', 0, 0, len(hs), 0)
    body = b''
    for k, h in enumerate(hs):
        out += struct.pack('>II', h, head + 4 * k)
        body += struct.pack('>I', 0x5766F889)
    return out + body


def write_base(root):
    f = os.path.join(root, 'testbase')
    os.makedirs(os.path.join(f, 'model', 'body', 'c00'), exist_ok=True)
    with open(os.path.join(f, 'model', 'body', 'c00', 'model.vbn'), 'wb') as fh:
        fh.write(vbn_bytes(BASE_BONES))
    for folder, motions in BASE_MOTIONS.items():
        d = os.path.join(f, 'motion', folder)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'main.pac'), 'wb') as fh:
            fh.write(pac_bytes([('FitTestbaseBodyMain%s.omo' % k, omo_bytes(n)) for k, n in motions]))
    s = os.path.join(f, 'script', 'animcmd', 'body')
    os.makedirs(s, exist_ok=True)
    with open(os.path.join(s, 'game.bin'), 'wb') as fh:
        fh.write(acmd_bytes(BASE_SCRIPTS))


# ---------------------------------------------------------------- expected values
def expected_for(sc, takes, version, kind, fps, meshes, cluster_on=None):
    bones = [b for b in sc.bones if b.typ in ('LimbNode', 'Root') or b.name == cluster_on]
    names = {b.name for b in bones}
    out = {'version': version, 'kind': kind, 'fps': fps,
           'bones': [{'name': b.name, 'parent': b.parent if b.parent in names else None} for b in bones],
           'meshes': sorted(m for m, _p in meshes),
           'rest_world': {b.name: [round(x, 6) for x in (sc.rest_world(b.name)[i][3] for i in range(3))] for b in bones},
           'clips': []}
    for t in takes:
        c = {'name': t.name, 'start': t.start, 'frames': t.frames, 'fps': t.fps, 'samples': []}
        frames = sorted(set(list(range(0, t.frames, 3)) + [t.frames - 1]))
        for bone in sorted(t.ch):
            for prop in sorted(t.ch[bone]):
                for ax in range(3):
                    if t.ch[bone][prop][ax] is None:
                        continue
                    for f in frames:
                        v = take_value(t, bone, prop, ax, f)
                        if v is not None:
                            c['samples'].append([bone, prop, ax, f, round(v, 5)])
        out['clips'].append(c)
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    os.makedirs(os.path.join(out, 'clips'), exist_ok=True)
    exp = {'format': 'moveset-mapper-fixtures', 'files': {}}

    a = rig_a()
    ta = rig_a_takes(a)
    meshes = [('Body', 'Armature'), ('Sword', 'weapon_r')]
    for name, ver in (('rig_a.fbx', 7400), ('rig_a_7500.fbx', 7500)):
        write_binary(os.path.join(out, name), scene_tree(a, ta, 3, version=ver, meshes=meshes, cluster_on='weapon_r'),
                     ver)
        exp['files'][name] = expected_for(a, ta, ver, 'binary', 60.0, meshes, cluster_on='weapon_r')

    b = rig_b()
    tb = rig_b_takes(b)
    write_ascii(os.path.join(out, 'rig_b_ascii.fbx'), scene_tree(b, tb, 14, custom_fps=30.0, meshes=[('Beta_Surface', None)]))
    exp['files']['rig_b_ascii.fbx'] = expected_for(b, tb, 7400, 'ascii', 30.0, [('Beta_Surface', None)])

    for fname, take in folder_takes(a):
        write_binary(os.path.join(out, 'clips', fname), scene_tree(a, [take], 6, meshes=meshes, cluster_on='weapon_r'))
        exp['files']['clips/' + fname] = expected_for(a, [take], 7400, 'binary', 30.0, meshes, cluster_on='weapon_r')

    write_base(os.path.join(out, 'base'))
    exp['base'] = {'fighter': 'base/testbase', 'bones': [b[0] for b in BASE_BONES],
                   'motions': {k: [[m, n] for m, n in v] for k, v in BASE_MOTIONS.items()},
                   'scripts': BASE_SCRIPTS}
    with open(os.path.join(out, 'expected.json'), 'w') as f:
        json.dump(exp, f, indent=1, sort_keys=True)
    print('fixtures in %s: %d FBX files, the base fighter testbase' % (out, len(exp['files'])))


if __name__ == '__main__':
    main()
