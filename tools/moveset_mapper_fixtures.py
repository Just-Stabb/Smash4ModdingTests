#!/usr/bin/env python3
"""Test fixtures for the Moveset Mapper (tools/MovesetMapper, tools/moveset_mapper.py): made-up FBX rigs and animations
and a made-up Smash 4 base fighter. Deterministic, no game data. The base fighter's model needs numpy (tools/nud.py, tools/nut.py).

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
  skinned/           the 3D preview's model: model.fbx (Blender-style: a textured mesh "Skin" skinned to 5 bones with
                     blended weights, Transform = inv(TransformLink) x the mesh's world, a BindPose; quads and a
                     concave pentagon; normals by polygon vertex, UVs index-to-direct; materials skin_mat (tex/skin.png,
                     a 2x2 PNG) and missing_mat (tex/missing.png, not there: drawn in its DiffuseColor); a rigid mesh
                     "Knuckle" on the hand with a GeometricTranslation), anims/wave.fbx (the skeleton only, one take),
                     anims/wave@prop_rig.fbx + anims/wave.json (a companion skeleton's animation, visible frames 0-9; two rate sets with rates, hits and hitboxes,
                     as tools/xfbin_to_fbx.py writes them) and prop_model.fbx (the model that skeleton drives: triangles
                     only, every point clustered)
  base/testbase/     a Smash 4 fighter folder: model/body/c00/model.vbn (34 Smash-named bones), model.nud (two rigged
                     quads) + model.nut (one RGBA8 texture), motion/body/main.pac (19 motions, FitTestbaseBodyMain*.omo;
                     C01AttackS3S turns LShoulderJ 90 degrees), motion/bodyentry, bodyresult, bodyroutemap, and
                     script/animcmd/body/game.bin (an ACMD file holding scripts for some of them: AttackAirN's frame speed
                     2 then 1 (Set_Frame_Speed)), effect.bin (AttackS3S's effects: a following effect coloured by
                     LAST_EFFECT_SET_COLOR and turned off, a one-shot, a sword trail) and motion.mtable (the animation
                     IDs: Sm4shCommand's order; H00LightGet's script left out, so it is "unlisted")
  asbr_like/         an ASBR-like clip folder for the auto-map (tools/MovesetMapper/rules/asbr.json): model.fbx (the skinned
                     model again) and anims/9abc01_*.fbx (made-up names as tools/xfbin_to_fbx.py names ASBR's, each with
                     a sidecar NAME.json holding a rate set: rates, a first hit, a hitbox's height); expected.json
                     "automap": the suggestions the rules must give for testbase's slots
  stand_like/        (v0.5.1) a character with a Stand (slot parts): anims/9abc01_* (Stand-mode clips by their PRM entry,
                     spa_05 with a Stand Rush window), stand/anims/9xyz01_* (the Stand's clips: the skinned model beside
                     the character, with hitboxes) + stand/model.fbx, rules/ (asbr.json and the override stand_test.json: a "Stand on" set
                     with the part "stand", picks by entry, a held pose and a move borrowed from testbase)
  stand_forms/       (v0.5.2) one fighter's two forms: anims/9def01_* (one set of basics), stand/anims/9uvw01_* (the
                     Stand's: Stand-mode basics with entries of their own, PL_ANM_BAS_S_X, or none) + stand/model.fbx,
                     rules/stand_forms.json (the part's "pair_entry" / "pair" maps, a pick with its own "parts", sets
                     that "inherit": Stand on from main, Half's damage moves from Stand on; "for_now" chooses)
  expected.json      what a reader must find: per FBX file its version, kind, fps, bones (name, parent), meshes,
                     clips (name, first frame, frame count, fps), the bones' rest world positions; per clip the
                     channel values (translation, rotation in degrees, scaling) of every bone at sampled frames, from
                     the curves written (the generator's own values); "skinned": every skinned point at rest and
                     at frame 7 of wave (sum of w x bone world x Transform x p / sum of w), the pentagon, the textures;
                     "base"."model": the base model's meshes and its arm's tip at rest and at the motion's end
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


def acmd_bytes(names, commands=None):
    """a big-endian ACMD file: each script its commands (BASE_ACMD: (id, [params]), an int param a word, a float one
    an IEEE float) then "script end" (0x5766F889); a script with none just the end"""
    commands = commands or {}
    hs = sorted((crc32(n), n) for n in names)
    head = 0x10 + 8 * len(hs)
    out = b'ACMD' + struct.pack('>HHII', 0, 0, len(hs), sum(len(commands.get(n, [])) + 1 for n in names))
    body = b''
    for h, n in hs:
        out += struct.pack('>II', h, head + len(body))
        for ident, params in commands.get(n, []):
            body += struct.pack('>I', ident)
            for v in params:
                body += struct.pack('>f', v) if isinstance(v, float) else struct.pack('>i', v)
        body += struct.pack('>I', 0x5766F889)
    return out + body


# the base fighter's game script hitboxes (Sm4shCommand's built-in command ids and parameter lists, SALT CMD_INFO.cs)
FRAME, WAIT, SET_FRAME_DURATION = 0x42ACFE7D, 0x4B7B6E51, 0x7172A764
HITBOX, EXT_HITBOX, GRAB, CLEAR, GRAB_CLEAR = 0xB738EABD, 0x2988D50F, 0x548F2D4C, 0x9245E1A8, 0xF3A464AC


def hitbox(i, bone, size, x, y, z, damage=9.0, angle=361, end=None):
    """Hitbox (24 params) or, with end, Extended_Hitbox (27: + X2, Y2, Z2)"""
    p = [i, 0, bone, damage, angle, 100, 0, 30, size, x, y, z, 0, 0.0, 1.0, 1.0, 1, 1, 0, 1, 1, 3, 1, 0]
    return (EXT_HITBOX, p + list(end)) if end else (HITBOX, p)


def bone_index(name):
    return [b[0] for b in BASE_BONES].index(name)


# AttackS3S (28 frames, LShoulderJ turning 0 -> 90 about Z): FRAME 5 a sphere on LHandN (id 0) and a capsule along
# the arm from LShoulderJ (id 1); WAIT 3; clear (live on game frames 5-7, 0-based 4-6); FRAME 12 a grab box on LHandN,
# WAIT 2, grab boxes cleared (0-based 11-12). AttackS4S (45 frames, no track): Set_Frame_Duration 2 (half speed from
# the next frame), FRAME 10 a hitbox on TransN (id 2, bone 0), WAIT 2, clear.
BASE_ACMD = {
    'AttackS3S': [(FRAME, [5.0]), hitbox(0, bone_index('LHandN'), 3.5, 1.0, 0.0, 0.0),
                  hitbox(1, bone_index('LShoulderJ'), 2.0, 0.0, 0.0, 0.0, damage=7.0, end=(1.6, 0.0, 0.0)),
                  (WAIT, [3.0]), (CLEAR, []), (FRAME, [12.0]), (GRAB, [0, bone_index('LHandN'), 4.0, 0.0, 1.0, 0.0, 0, 0]),
                  (WAIT, [2.0]), (GRAB_CLEAR, [])],
    'AttackS4S': [(SET_FRAME_DURATION, [2.0]), (FRAME, [10.0]), hitbox(2, 0, 5.0, 0.0, 6.0, 4.0, damage=15.0),
                  (WAIT, [2.0]), (CLEAR, [])],
}


# (v0.4.0) the frame speed: AttackAirN (40 frames) at FSM 2 from the start (Set_Frame_Speed: from the next frame), 1 from
# FRAME 10 (its script frame: the animation frame + 1)
SET_FRAME_SPEED = 0xA546845C
BASE_ACMD['AttackAirN'] = [(SET_FRAME_SPEED, [2.0]), (FRAME, [10.0]), (SET_FRAME_SPEED, [1.0])]

# (v0.4.0) effect.bin: AttackS3S's effects, with Events.cfg's command ids and parameters (Sm4shCommand's names):
# FRAME 2 External_Graphic (EFFECT_FOLLOW) 0x1000009 on LHandN, offset (0, 1, 0), turned 90 about Z, size 1.5, then
# LAST_EFFECT_SET_COLOR (1, 0.2, 0.2); FRAME 5 Graphic_Effect (a one-shot EFFECT) 0x1000013 on TransN (bone 0) at
# (0, 0, 3), size 2 (no effect files: the viewer's default life, 20 frames); FRAME 6 Sword_Glow from LShoulderJ to LHandN
# (blur 4); FRAME 10 Terminate_Graphic_Effect (EFFECT_OFF_KIND) 0x1000009; FRAME 12 Terminate_Sword_Glow (fade 3)
EXTERNAL_GRAPHIC, GRAPHIC_EFFECT, LAST_EFFECT_SET_COLOR = 0xFC061097, 0xC84B610E, 0x09C4CC49
SWORD_GLOW, TERMINATE_GRAPHIC_EFFECT, TERMINATE_SWORD_GLOW = 0xD7F6CBCD, 0xE8F38CA3, 0x6539137D
FX_FOLLOW, FX_ONESHOT = 0x1000009, 0x1000013
BASE_EFFECT_ACMD = {
    'AttackS3S': [(FRAME, [2.0]), (EXTERNAL_GRAPHIC, [FX_FOLLOW, bone_index('LHandN'), 0.0, 1.0, 0.0, 0.0, 0.0, 90.0, 1.5, 1]),
                  (LAST_EFFECT_SET_COLOR, [1.0, 0.2, 0.2]),
                  (FRAME, [5.0]), (GRAPHIC_EFFECT, [FX_ONESHOT, 0, 0.0, 0.0, 3.0, 0.0, 0.0, 0.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0]),
                  (FRAME, [6.0]), (SWORD_GLOW, [4, 143, 4, bone_index('LShoulderJ'), 0.0, 0.0, 0.0, bone_index('LHandN'), 0.0, 0.0, 0.0, 1,
                                               0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0, 0, 0, 0, 0]),
                  (FRAME, [10.0]), (TERMINATE_GRAPHIC_EFFECT, [FX_FOLLOW, 0, 0]),
                  (FRAME, [12.0]), (TERMINATE_SWORD_GLOW, [3])],
}
# the animation IDs (motion.mtable: script hashes, big-endian, in this order); LightGet is not listed
MTABLE = ['Wait1', 'Wait2', 'WalkSlow', 'Dash', 'Run', 'JumpSquat', 'JumpF', 'Fall', 'Guard', 'EscapeF', 'Attack11',
          'AttackS3S', 'AttackS4S', 'AttackAirN', 'SpecialN', 'ThrowF', 'DamageHi1', 'CliffCatch']


def base_effects_expected():
    """AttackS3S's effects as the Hitbox Viewer runs them, in real frames (1-based; the effect's first and last live frame)"""
    return {'AttackS3S': {
        'follow': {'id': '0x%X' % FX_FOLLOW, 'bone': 'LHandN', 'offset': [0, 1, 0], 'rotation': [0, 0, 90], 'size': 1.5,
                   'color': [1, 0.2, 0.2], 'first': 2, 'last': 9, 'kind': 'follow (until EFFECT_OFF_KIND on frame 10)'},
        'oneshot': {'id': '0x%X' % FX_ONESHOT, 'bone': 'TransN', 'offset': [0, 0, 3], 'size': 2.0, 'first': 5, 'last': 23,
                    'kind': 'one-shot: no effect files, the viewer\'s default life (20 frames; it ends as the Hitbox '
                            'Viewer ends it, on frame start + life - 1, so real frames 5-23 show it)'},
        'trail': {'bones': ['LShoulderJ', 'LHandN'], 'first': 6, 'last': 14, 'blur': 4, 'fade': 3},
        # the following effect's origin (LHandN + its offset in the bone's axes, the arm turning) on 0-based game frames
        'follow_origin': {str(g): base_hitbox_world('LHandN', (0, 1, 0), g) for g in (1, 6, 8)}},
        'AttackAirN': {'fsm': [2, 1], 'note': 'Set_Frame_Speed 2 (from the next frame), FRAME 10 Set_Frame_Speed 1: '
                       'anim 0, 2, 4, 6, 8, 10 (FRAME 10 reached on real frame 6), then 11, 12 ... 39: 35 real frames'},
        'mtable': MTABLE}


def base_hitbox_world(bone, offset, frame):
    """a hitbox offset from a bone (the fixture's bones have no rest rotation) in AttackS3S at anim frame `frame`:
    LShoulderJ and its children turned 90 x frame / 27 degrees about Z around LShoulderJ"""
    names = [b[0] for b in BASE_BONES]
    under = set()
    n = bone
    while n:
        under.add(n)
        n = BASE_BONES[names.index(n)][1]
    p = [base_world(bone)[i] + offset[i] for i in range(3)]
    if BASE_ANIMATED[1] not in under:
        return [round(c, 5) for c in p]
    c = base_world(BASE_ANIMATED[1])
    a = math.radians(BASE_ANIMATED[2] * frame / 27.0)
    # the offset turns with the bone (it's in the bone's space), so the whole point turns about LShoulderJ
    d = (p[0] - c[0], p[1] - c[1])
    return [round(c[0] + d[0] * math.cos(a) - d[1] * math.sin(a), 5), round(c[1] + d[0] * math.sin(a) + d[1] * math.cos(a), 5),
            round(p[2], 5)]


def base_hitboxes_expected():
    """per script: the live hitboxes on each 0-based game frame (id, kind, bone, size), and their world ends on
    AttackS3S's game frames 4 and 6 (anim frames 4 and 6)"""
    s3 = {}
    for g in range(28):
        live = []
        if 4 <= g <= 6:
            live = ['0 hit LHandN 3.5', '1 capsule LShoulderJ 2']
        if 11 <= g <= 12:
            live = ['0 grab LHandN 4']
        s3[str(g)] = live
    ends = {}
    for g in (4, 6):
        ends[str(g)] = {'0': [base_hitbox_world('LHandN', (1, 0, 0), g)] * 2,
                        '1': [base_hitbox_world('LShoulderJ', (0, 0, 0), g), base_hitbox_world('LShoulderJ', (1.6, 0, 0), g)]}
    return {'AttackS3S': {'frames': 28, 'live': s3, 'ends': ends,
                          'hit_frames': [[4, 6], [11, 12]]},
            'AttackS4S': {'note': 'Set_Frame_Duration 2: the motion at half speed, so FRAME 10 comes about game frame 19 '
                                  'and the 45-frame motion lasts about 89 game frames (the runner\'s exact frames are checked)'}}


BASE_ANIMATED = ('C01AttackS3S', 'LShoulderJ', 90.0)     # the one motion with a track: the bone turns 0 -> 90 about Z


def base_world(name):
    for n, parent, pos in BASE_BONES:
        if n == name:
            w = base_world(parent) if parent else (0.0, 0.0, 0.0)
            return tuple(w[i] + pos[i] for i in range(3))
    raise KeyError(name)


def base_quads():
    """the base model's two quads: (name, [(position, bone)] x 4); a torso from HipN up to BustN, an arm along the
    left arm (the shoulder end on LShoulderJ, the hand end on LArmJ)"""
    hy, by = base_world('HipN')[1], base_world('BustN')[1]
    sx, ay = base_world('LShoulderJ')[0], base_world('LArmJ')[1]
    hx = base_world('LHandN')[0]
    return [('Torso', [((-1, hy, 0), 'HipN'), ((1, hy, 0), 'HipN'), ((1, by, 0), 'BustN'), ((-1, by, 0), 'BustN')]),
            ('Arm', [((sx, ay - 0.2, 0), 'LShoulderJ'), ((hx, ay - 0.2, 0), 'LArmJ'), ((hx, ay + 0.2, 0), 'LArmJ'),
                     ((sx, ay + 0.2, 0), 'LShoulderJ')])]


def base_model_bytes():
    """(model.nud, model.nut): the quads rigged to the vbn's bones, one 4x4 RGBA8 texture (0x40000001) on the
    torso, the arm untextured (tools/nud.py, tools/nut.py: these need numpy)"""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import numpy as np
    import nud
    import nut
    idx = {b[0]: i for i, b in enumerate(BASE_BONES)}
    meshes = []
    for name, pts in base_quads():
        p = nud.Polygon()
        p.pos = np.array([q for q, _b in pts], np.float32)
        p.nrm = np.tile([0, 0, 1], (4, 1))
        p.bit = p.tan = np.tile([1, 0, 0], (4, 1))
        p.col = np.full((4, 4), 127)
        p.uvs = [np.array([(0, 1), (1, 1), (1, 0), (0, 0)], np.float32)]
        p.idx = np.array([0, 1, 2, 0, 2, 3])
        p.bones = np.array([[idx[b], 0, 0, 0] for _q, b in pts])
        p.weights = np.array([[255, 0, 0, 0]] * 4)
        m = nud.Material(flags=0x94010161, cull=0x405)
        if name == 'Torso':
            m.textures = [dict(hash=0x40000001, map_mode=0, wrap_s=1, wrap_t=1, min_f=1, mag_f=1, mip=6, unk=0, unk2=0)]
        m.props = [('NU_colorSamplerUV', [1, 1, 0, 0]), ('NU_materialHash', [0])]
        p.materials = [m]
        meshes.append(nud.Mesh(name, [p], bind=4))
    img = np.zeros((4, 4, 4), np.uint8)
    img[..., 3] = 255
    img[:2, :, 0] = 230                     # the top half red, the bottom half green
    img[2:, :, 1] = 200
    return nud.write(meshes), nut.write_ntp3([(0x40000001, 14, [img])])


def animated_omo(frames):
    """BASE_ANIMATED's OMO: the bone's rotation track (tools/omo.py)"""
    import omo                              # (base_model_bytes put tools/ on the path)
    o = omo.Omo(omo_bytes(frames))
    deg = BASE_ANIMATED[2]
    q = [(0.0, 0.0, math.sin(math.radians(deg * f / (frames - 1)) / 2), math.cos(math.radians(deg * f / (frames - 1)) / 2))
         for f in range(frames)]
    omo.set_node(o, crc32(BASE_ANIMATED[1]), rot=q)
    return o.encode()


def arm_tip_end():
    """the arm quad's top hand-end point at the animated motion's last frame: turned 90 degrees about Z around
    LShoulderJ"""
    p = base_quads()[1][1][2][0]
    c = base_world(BASE_ANIMATED[1])
    a = math.radians(BASE_ANIMATED[2])
    d = (p[0] - c[0], p[1] - c[1])
    return [round(c[0] + d[0] * math.cos(a) - d[1] * math.sin(a), 5), round(c[1] + d[0] * math.sin(a) + d[1] * math.cos(a), 5),
            round(p[2], 5)]


def write_base(root):
    f = os.path.join(root, 'testbase')
    os.makedirs(os.path.join(f, 'model', 'body', 'c00'), exist_ok=True)
    with open(os.path.join(f, 'model', 'body', 'c00', 'model.vbn'), 'wb') as fh:
        fh.write(vbn_bytes(BASE_BONES))
    nud_b, nut_b = base_model_bytes()
    with open(os.path.join(f, 'model', 'body', 'c00', 'model.nud'), 'wb') as fh:
        fh.write(nud_b)
    with open(os.path.join(f, 'model', 'body', 'c00', 'model.nut'), 'wb') as fh:
        fh.write(nut_b)
    for folder, motions in BASE_MOTIONS.items():
        d = os.path.join(f, 'motion', folder)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'main.pac'), 'wb') as fh:
            fh.write(pac_bytes([('FitTestbaseBodyMain%s.omo' % k, animated_omo(n) if (folder, k) == ('body', BASE_ANIMATED[0])
                                 else omo_bytes(n)) for k, n in motions]))
    s = os.path.join(f, 'script', 'animcmd', 'body')
    os.makedirs(s, exist_ok=True)
    with open(os.path.join(s, 'game.bin'), 'wb') as fh:
        fh.write(acmd_bytes(BASE_SCRIPTS, BASE_ACMD))
    with open(os.path.join(s, 'effect.bin'), 'wb') as fh:
        fh.write(acmd_bytes(BASE_SCRIPTS, BASE_EFFECT_ACMD))
    with open(os.path.join(s, 'motion.mtable'), 'wb') as fh:
        fh.write(b''.join(struct.pack('>I', crc32(n)) for n in MTABLE))


# ---------------------------------------------------------------- a skinned model (the 3D preview)
# bones in Blender's Z-up armature space (the file's: (x, z, -y) under the "Armature" Null turned -90 about X)
SKIN_BONES = [('root', None, (0, 0, 0)), ('hip', 'root', (0, 0, 10)), ('chest', 'hip', (0, 0, 20)),
              ('head', 'chest', (0, 0, 24)), ('arm', 'chest', (4, 0, 18)), ('hand', 'arm', (10, 0, 18))]
# the mesh "Skin" (its model turned -90 about X too, so the points are Z-up): two quads up the body, a quad on the
# arm, a concave pentagon (a notch at (0, 0, 25)) on the head; per point (position, [(bone, weight)])
SKIN_POINTS = [
    ((-2, 0, 0), [('hip', 1.0)]), ((2, 0, 0), [('hip', 1.0)]),
    ((2, 0, 10), [('hip', 0.5), ('chest', 0.5)]), ((-2, 0, 10), [('hip', 0.5), ('chest', 0.5)]),
    ((2, 0, 20), [('chest', 1.0)]), ((-2, 0, 20), [('chest', 1.0)]),
    ((2, 0, 17), [('arm', 1.0)]), ((6, 0, 17), [('arm', 0.25), ('hand', 0.75)]),
    ((6, 0, 19), [('arm', 0.3), ('hand', 0.9)]), ((2, 0, 19), [('chest', 0.2), ('arm', 0.8)]),
    ((-3, 0, 22), [('head', 1.0)]), ((3, 0, 22), [('head', 1.0)]), ((3, 0, 28), [('head', 1.0)]),
    ((0, 0, 25), [('head', 1.0)]), ((-3, 0, 28), [('head', 1.0)]),
]
SKIN_POLYS = [[0, 1, 2, 3], [3, 2, 4, 5], [6, 7, 8, 9], [10, 11, 12, 13, 14]]
SKIN_POLY_MATS = [0, 0, 1, 0]
SKIN_TEX = [[(255, 0, 0, 255), (0, 255, 0, 255)], [(0, 0, 255, 255), (255, 255, 255, 255)]]   # tex/skin.png, rows top down
MISSING_DIFFUSE = (0.2, 0.4, 0.8)
# the companion prop: its own skeleton (Y-up, no armature), a triangle-only mesh every point of which has a cluster
PROP_BONES = [('prop_root', None, (0, 5, 3)), ('prop_tip', 'prop_root', (0, 9, 3))]
PROP_POINTS = [((-0.5, 5, 3), 'prop_root'), ((0.5, 5, 3), 'prop_root'), ((0.5, 9, 3), 'prop_tip'),
               ((-0.5, 9, 3), 'prop_tip')]
PROP_TRIS = [[0, 1, 2], [0, 2, 3]]
SKIN_FRAME = 7          # the posed frame expected.json gives the skinned points at
# wave.json's "rate_sets", as a converter writes them (tools/xfbin_to_fbx.py --prm, docs/xfbin-conversion.md): two
# entries playing the clip; rates in the clip's own frames; hits; hitboxes (a sphere on the hand, frames 3 - 6; a capsule
# along the arm in its own axes, 2 - 8; a box on the chest, Start - End; on and off frames both live)
WAVE_RATE_SETS = [
    {'entry': 'PL_ANM_WAVE_A', 'source': 'wave_prm.xfbin@wave_a 0x000100',
     'rates': [{'from': 0, 'rate': 2.0}, {'from': 3, 'rate': 1.0}, {'from': 5, 'rate': 1.5}],
     'hits': [{'hitbox': 0, 'from': 3, 'to': 6, 'damage': None}],
     'hitboxes': [
         {'id': 0, 'group': 0, 'on': 3, 'off': 6, 'bone': 'hand', 'offset': [0.0, 1.0, 0.0], 'shape': 'sphere',
          'radius': 3.0, 'end': None, 'fields': {}, 'unsure': []},
         {'id': 1, 'group': 1, 'on': 2, 'off': 8, 'bone': 'arm', 'space': 'bone', 'offset': [0.0, 0.0, 0.0],
          'shape': 'capsule', 'radius': 1.5, 'end': [6.0, 0.0, 0.0], 'fields': {}, 'unsure': []},
         {'id': 2, 'group': 2, 'on': 'Start', 'off': 'End', 'bone': 'chest', 'offset': [0.0, 5.0, 2.0], 'shape': 'box',
          'half_size': [3.0, 4.0, 2.0], 'radius': None, 'end': None, 'fields': {}, 'unsure': []}]},
    {'entry': 'PL_ANM_WAVE_B', 'source': 'wave_prm.xfbin@wave_b 0x000200',
     'rates': [{'from': 0, 'rate': 1.0}, {'from': 10, 'rate': 3.0}],
     'hits': [{'hitbox': 0, 'from': 12, 'to': 14, 'damage': None}], 'hitboxes': []}]


def png_bytes(rows):
    """an RGBA PNG (stdlib)"""
    raw = b''.join(b'\0' + bytes(c for px in row for c in px) for row in rows)

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', len(rows[0]), len(rows), 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def flat16(m):
    """a 4x4 (row-major lists) as FBX stores it: column-major"""
    return [float(m[r][c]) for c in range(4) for r in range(4)]


def inv_rigid(m):
    r = transpose3([row[:3] for row in m[:3]])
    t = [-sum(r[i][k] * m[k][3] for k in range(3)) for i in range(3)]
    return affine(r, t)


def apply4(m, p):
    return [sum(m[i][k] * p[k] for k in range(3)) + m[i][3] for i in range(3)]


def skin_scene():
    sc = Scene()
    sc.add(Bone('Armature', None, (0, 0, 0), typ='Null', rot=(-90, 0, 0)))
    for name, parent, (x, y, z) in SKIN_BONES:
        sc.add(Bone(name, parent or 'Armature', (x, z, -y)))
    return sc


def prop_scene():
    sc = Scene()
    for name, parent, pos in PROP_BONES:
        sc.add(Bone(name, parent, pos))
    return sc


def wave_take():
    t = Take('Armature|Wave', 20, 30.0)
    n = t.frames
    t.set('hip', 'Lcl Translation', 2, [10 + 2 * math.sin(f / (n - 1) * math.pi) for f in range(n)])
    t.set('chest', 'Lcl Rotation', 0, [30.0 * f / (n - 1) for f in range(n)])
    t.set('arm', 'Lcl Rotation', 1, [-60.0 * f / (n - 1) for f in range(n)])
    t.set('hand', 'Lcl Rotation', 2, [45.0 * math.sin(f / (n - 1) * 2 * math.pi) for f in range(n)])
    return t


def prop_take():
    t = Take('Take 001', 20, 30.0)
    n = t.frames
    t.set('prop_root', 'Lcl Translation', 0, [10.0 * f / (n - 1) for f in range(n)])
    t.set('prop_tip', 'Lcl Rotation', 2, [-90.0 * f / (n - 1) for f in range(n)])
    return t


def posed_world(sc, take, name, f):
    """a bone's world at integer frame f: its Lcl channels from the take (Euler XYZ, linear keys a frame), else rest"""
    b = sc.by[name]
    t = list(sc.lcl_t(b))
    r = list(b.rot)
    ch = take.ch.get(name, {}) if take else {}
    for ax in range(3):
        if ch.get('Lcl Translation') and ch['Lcl Translation'][ax] is not None:
            t[ax] = ch['Lcl Translation'][ax][f]
        if ch.get('Lcl Rotation') and ch['Lcl Rotation'][ax] is not None:
            r[ax] = ch['Lcl Rotation'][ax][f]
    local = affine(euler_m(r, 'XYZ'), t)
    return local if b.parent is None else mm4(posed_world(sc, take, b.parent, f), local)


def mesh_model_node(mid, name, rot=(0, 0, 0), geo_t=None):
    props = [P('Lcl Rotation', 'vec', *rot)]
    if geo_t:
        props.append(P('GeometricTranslation', 'vec3', *geo_t))
    return N('Model', [('L', mid), ('NAME', ('Model', name)), ('S', 'Mesh')],
             [N('Version', [('I', 232)]), N('Properties70', [], props)])


def geometry_node(gid, name, points, polys, normals=None, uvs=None, uv_index=None, poly_mats=None):
    pvi = []
    for poly in polys:
        pvi += poly[:-1] + [-poly[-1] - 1]
    kids = [N('Vertices', [('d', [float(c) for p in points for c in p])]), N('PolygonVertexIndex', [('i', pvi)])]
    layer = []
    if normals is not None:
        kids.append(N('LayerElementNormal', [('I', 0)], [
            N('Version', [('I', 101)]), N('Name', [('S', '')]), N('MappingInformationType', [('S', 'ByPolygonVertex')]),
            N('ReferenceInformationType', [('S', 'Direct')]), N('Normals', [('d', [float(c) for n in normals for c in n])])]))
        layer.append('LayerElementNormal')
    if uvs is not None:
        kids.append(N('LayerElementUV', [('I', 0)], [
            N('Version', [('I', 101)]), N('Name', [('S', 'UVMap')]), N('MappingInformationType', [('S', 'ByPolygonVertex')]),
            N('ReferenceInformationType', [('S', 'IndexToDirect')]), N('UV', [('d', [float(c) for u in uvs for c in u])]),
            N('UVIndex', [('i', uv_index)])]))
        layer.append('LayerElementUV')
    if poly_mats is not None:
        kids.append(N('LayerElementMaterial', [('I', 0)], [
            N('Version', [('I', 101)]), N('Name', [('S', '')]), N('MappingInformationType', [('S', 'ByPolygon')]),
            N('ReferenceInformationType', [('S', 'IndexToDirect')]), N('Materials', [('i', poly_mats)])]))
        layer.append('LayerElementMaterial')
    kids.append(N('Layer', [('I', 0)], [N('Version', [('I', 100)])] +
                  [N('LayerElement', [], [N('Type', [('S', t)]), N('TypedIndex', [('I', 0)])]) for t in layer]))
    return N('Geometry', [('L', gid), ('NAME', ('Geometry', name)), ('S', 'Mesh')], kids)


def material_node(mid, name, diffuse):
    return N('Material', [('L', mid), ('NAME', ('Material', name)), ('S', '')], [
        N('Version', [('I', 102)]), N('ShadingModel', [('S', 'phong')]),
        N('Properties70', [], [N('P', [('S', 'DiffuseColor'), ('S', 'Color'), ('S', ''), ('S', 'A')] +
                                 [('D', float(c)) for c in diffuse])])])


def texture_node(tid, name, rel):
    return N('Texture', [('L', tid), ('NAME', ('Texture', name)), ('S', '')], [
        N('Type', [('S', 'TextureVideoClip')]), N('Version', [('I', 202)]), N('TextureName', [('NAME', ('Texture', name))]),
        N('FileName', [('S', 'C:/nowhere/' + rel)]), N('RelativeFilename', [('S', rel)])])


def skin_objects(sc, gid, mesh_mid, mesh_world, clusters, objs, conns):
    """a Skin deformer on the geometry, a Blender-style cluster a bone (Transform = inv(link) x the mesh's world,
    TransformLink = the bone's rest world) and a BindPose"""
    skid = sc.nid()
    objs.append(N('Deformer', [('L', skid), ('NAME', ('Deformer', 'Armature')), ('S', 'Skin')],
                  [N('Version', [('I', 101)]), N('Link_DeformAcuracy', [('D', 50.0)])]))
    conns.append(('OO', skid, gid))
    nodes = [(mesh_mid, mesh_world)]
    for bone, idx, wts in clusters:
        clid = sc.nid()
        link = sc.rest_world(bone)
        objs.append(N('Deformer', [('L', clid), ('NAME', ('SubDeformer', bone)), ('S', 'Cluster')], [
            N('Version', [('I', 100)]), N('UserData', [('S', ''), ('S', '')]), N('Indexes', [('i', idx)]),
            N('Weights', [('d', wts)]), N('Transform', [('d', flat16(mm4(inv_rigid(link), mesh_world)))]),
            N('TransformLink', [('d', flat16(link))])]))
        conns.append(('OO', clid, skid))
        conns.append(('OO', sc.ids[bone], clid))
        nodes.append((sc.ids[bone], link))
    pid = sc.nid()
    objs.append(N('Pose', [('L', pid), ('NAME', ('Pose', 'BindPose')), ('S', 'BindPose')], [
        N('Type', [('S', 'BindPose')]), N('Version', [('I', 100)]), N('NbPoseNodes', [('I', len(nodes))])] +
        [N('PoseNode', [], [N('Node', [('L', i)]), N('Matrix', [('d', flat16(m))])]) for i, m in nodes]))


def skin_clusters(points):
    by = {}
    for i, (_p, ws) in enumerate(points):
        for bone, w in ws:
            by.setdefault(bone, ([], []))
            by[bone][0].append(i)
            by[bone][1].append(w)
    return [(b, by[b][0], by[b][1]) for b, _p, _x in SKIN_BONES if b in by]


def write_skinned(root):
    """skinned/model.fbx (the textured, skinned model), skinned/tex/skin.png, skinned/anims/wave.fbx (its skeleton
    only, one take), skinned/anims/wave@prop_rig.fbx + wave.json (a companion skeleton's animation, visible 0-9),
    skinned/prop_model.fbx (the model that skeleton drives); returns expected.json's "skinned" entry"""
    d = os.path.join(root, 'skinned')
    os.makedirs(os.path.join(d, 'tex'), exist_ok=True)
    os.makedirs(os.path.join(d, 'anims'), exist_ok=True)
    with open(os.path.join(d, 'tex', 'skin.png'), 'wb') as f:
        f.write(png_bytes(SKIN_TEX))

    # the model
    sc = skin_scene()
    top = scene_tree(sc, [], 6)
    objs, conns = top[3].kids, []
    gid, mid, pgid, pmid = sc.nid(), sc.nid(), sc.nid(), sc.nid()
    mesh_world = affine(euler_m((-90, 0, 0)), (0, 0, 0))
    corners = [i for poly in SKIN_POLYS for i in poly]
    uv_tab = [(0, 0), (1, 0), (1, 1), (0, 1), (0.75, 0.75)]
    uv_index = [k % 4 if len(poly) == 4 else 4 for poly in SKIN_POLYS for k in range(len(poly))]
    objs.append(geometry_node(gid, 'Skin', [p for p, _w in SKIN_POINTS], SKIN_POLYS, normals=[(0, -1, 0)] * len(corners),
                              uvs=uv_tab, uv_index=uv_index, poly_mats=SKIN_POLY_MATS))
    objs.append(mesh_model_node(mid, 'Skin', rot=(-90, 0, 0)))
    conns += [('OO', gid, mid), ('OO', mid, 0)]
    for k, (mname, diffuse, rel) in enumerate((('skin_mat', (0.9, 0.9, 0.9), 'tex/skin.png'),
                                                ('missing_mat', MISSING_DIFFUSE, 'tex/missing.png'))):
        matid, tid = sc.nid(), sc.nid()
        objs.append(material_node(matid, mname, diffuse))
        objs.append(texture_node(tid, mname + '_tex', rel))
        conns += [('OO', matid, mid), ('OP', tid, matid, 'DiffuseColor')]
    skin_objects(sc, gid, mid, mesh_world, skin_clusters(SKIN_POINTS), objs, conns)
    # a rigid mesh on the hand (no clusters): one triangle, its points offset by GeometricTranslation (1, 0, 0)
    objs.append(geometry_node(pgid, 'Knuckle', [(0, 0, 0), (1, 0, 0), (0, 0, 1)], [[0, 1, 2]]))
    objs.append(mesh_model_node(pmid, 'Knuckle', geo_t=(1, 0, 0)))
    conns += [('OO', pgid, pmid), ('OO', pmid, sc.ids['hand'])]
    _add_conns(top, conns)
    write_binary(os.path.join(d, 'model.fbx'), top)

    # its animation (skeleton only)
    take = wave_take()
    write_binary(os.path.join(d, 'anims', 'wave.fbx'), scene_tree(sc, [take], 6))

    # the prop: a model with its own skeleton, an animation of that skeleton next to wave.fbx
    ps = prop_scene()
    top = scene_tree(ps, [], 6)
    objs, conns = top[3].kids, []
    gid, mid = ps.nid(), ps.nid()
    eye = affine(euler_m((0, 0, 0)), (0, 0, 0))
    objs.append(geometry_node(gid, 'PropMesh', [p for p, _b in PROP_POINTS], PROP_TRIS))
    objs.append(mesh_model_node(mid, 'PropMesh'))
    conns += [('OO', gid, mid), ('OO', mid, 0)]
    cl = [(b, [i for i, (_p, bb) in enumerate(PROP_POINTS) if bb == b], [1.0, 1.0]) for b, _x, _y in PROP_BONES]
    skin_objects(ps, gid, mid, eye, cl, objs, conns)
    _add_conns(top, conns)
    write_binary(os.path.join(d, 'prop_model.fbx'), top)
    ptake = prop_take()
    write_binary(os.path.join(d, 'anims', 'wave@prop_rig.fbx'), scene_tree(ps, [ptake], 6))
    with open(os.path.join(d, 'anims', 'wave.json'), 'w') as f:
        json.dump({'name': 'wave', 'clumps': [{'name': 'prop_rig', 'fbx': 'wave@prop_rig.fbx',
                                               'visible_frames': [[0, 9]]}],
                   'rate_sets': WAVE_RATE_SETS}, f, indent=1)

    # what the reader must find: the skinned points (the file's axes) at rest and at SKIN_FRAME, Σ w · bone world
    # (posed) · Transform · p / Σ w (the converter's and tools/fbx_preview.py's skinning)
    def skinned(f, tk):
        out = []
        for p, ws in SKIN_POINTS:
            acc, tot = [0.0, 0.0, 0.0], 0.0
            for bone, w in ws:
                m = mm4(posed_world(sc, tk, bone, f), mm4(inv_rigid(sc.rest_world(bone)), mesh_world))
                q = apply4(m, p)
                acc = [acc[i] + w * q[i] for i in range(3)]
                tot += w
            out.append([round(c / tot, 5) for c in acc])
        return out

    def rigid(f, tk):
        m = posed_world(sc, tk, 'hand', f)
        return [[round(c, 5) for c in apply4(m, (p[0] + 1, p[1], p[2]))] for p in ((0, 0, 0), (1, 0, 0), (0, 0, 1))]

    def prop(f, tk):
        return [[round(c, 5) for c in apply4(mm4(posed_world(ps, tk, b, f), inv_rigid(ps.rest_world(b))), p)]
                for p, b in PROP_POINTS]
    def hitbox_spots(f):
        """the rate set's hitboxes at frame f, as the Mapper must place them (the file is Y up, cm, its top bone still,
        so "character" space is the world's axes): sphere / box at bone position + offset; the capsule in the arm's
        own axes ("space": "bone"): bone world x offset / end"""
        out = {}
        for h in WAVE_RATE_SETS[0]['hitboxes']:
            on = 0 if h['on'] == 'Start' else h['on']
            off = 1 << 20 if h['off'] == 'End' else h['off']
            if not on <= f <= off:          # both included (docs/xfbin-conversion.md)
                continue
            w = posed_world(sc, take, h['bone'], f)
            if h.get('space') == 'bone':
                a, b = apply4(w, h['offset']), apply4(w, h['end'])
            else:
                a = [w[i][3] + h['offset'][i] for i in range(3)]
                b = None
            out[str(h['id'])] = {'a': [round(c, 5) for c in a], 'b': [round(c, 5) for c in b] if b else None}
        return out
    return {'model': 'skinned/model.fbx', 'anim': 'skinned/anims/wave.fbx', 'clip': take.name, 'frame': SKIN_FRAME,
            'rate_sets': WAVE_RATE_SETS, 'hitboxes_at': {str(f): hitbox_spots(f) for f in (2, 4, 6)},
            'prop_model': 'skinned/prop_model.fbx', 'prop_anim': 'skinned/anims/wave@prop_rig.fbx',
            'prop_visible': [[0, 9]],
            'meshes': {'Skin': {'points': len(SKIN_POINTS), 'polygons': len(SKIN_POLYS), 'ngons': 1,
                                'triangles': sum(len(p) - 2 for p in SKIN_POLYS), 'clusters': len(skin_clusters(SKIN_POINTS)),
                                'materials': ['skin_mat', 'missing_mat'], 'poly_materials': SKIN_POLY_MATS,
                                'rest': skinned(0, None), 'posed': skinned(SKIN_FRAME, take)},
                       'Knuckle': {'points': 3, 'rest': rigid(0, None), 'posed': rigid(SKIN_FRAME, take)},
                       'PropMesh': {'points': 4, 'rest': prop(0, None), 'posed': prop(SKIN_FRAME, ptake)}},
            'ngon': {'points': [list(SKIN_POINTS[i][0]) for i in SKIN_POLYS[3]], 'triangles': 3, 'area': 27.0,
                     'notch': [0, 0, 27]},
            'texture': {'file': 'skinned/tex/skin.png', 'size': [2, 2],
                        'missing_material': 'missing_mat', 'missing_color': [int(round(c * 255)) for c in MISSING_DIFFUSE]}}


# ---------------------------------------------------------------- an ASBR-like clip folder for the auto-map
# made-up clips named as tools/xfbin_to_fbx.py names ASBR's (a character code, then atk_5l, bas_nut ...) with sidecars
# holding rate sets, for tools/MovesetMapper/rules/asbr.json: (name, frames, rates, first hit, hitbox height or None)
ASBR_LIKE = [
    ('9abc01_atk_5l', 10, [(0, 2.0), (3, 1.0), (5, 1.5)], 4, -25.0),
    ('9abc01_atk_5m', 20, [(0, 1.0)], 6, -70.0),
    ('9abc01_atk_5h', 25, [(0, 1.5), (7, 1.0), (12, 4.0), (20, 0.8)], 8, -20.0),
    ('9abc01_atk_2h', 25, [(0, 1.0)], 8, 80.0),
    ('9abc01_atk_8l', 20, [(0, 1.0)], 5, 5.0),
    ('9abc01_atk_6nage_hit', 30, [(0, 1.0)], None, None),
    ('9abc01_spa_01', 30, [(0, 2.0), (7, 1.0)], None, None),
    ('9abc01_bas_nut', 40, [(0, 1.0)], None, None),
    ('9abc01_bas_jojo_01_st', 5, [], None, None),
    ('9abc01_bas_jojo_01_lp', 20, [], None, None),
    ('9abc01_bas_jojo_01_ed', 5, [], None, None),
    ('9abc01_bas_walk_front', 38, [(0, 1.0)], None, None),
    ('9abc01_bas_dash_front', 15, [(0, 1.0)], None, None),
    ('9abc01_bas_nut_jump', 3, [(0, 1.0)], None, None),
    ('9abc01_bas_jump_front', 20, [(0, 1.0)], None, None),
    ('9abc01_bas_jump_lp', 10, [], None, None),
    ('9abc01_grd_nut_lp', 5, [], None, None),
    ('9abc01_bas_step_front_st', 7, [(0, 1.0)], None, None),
    ('9abc01_bas_step_front_ed', 6, [(0, 1.0)], None, None),
    ('9abc01_dmg_nut_jl', 15, [(0, 1.0)], None, None),
    ('9abc01_dem_win_01_st', 30, [], None, None),
    ('9abc01_dem_win_01_lp', 20, [], None, None),
    ('9abc01_dem_start_01_st', 40, [], None, None),
    ('9abc01_dem_start_01_lp', 20, [], None, None),
    ('9abc01_fce_atk_h_01', 2, [], None, None),
    ('9abc01_zzz_mystery', 12, [], None, None),
]
# what the auto-map must suggest for the base fighter testbase's slots with rules/asbr.json, worked out by hand from the
# rules: (slot, clips joined, level, confidence); the rest of the testbase's slots keep the base (bodyroutemap isn't
# among the rules' folders, so its two slots keep the base too)
ASBR_LIKE_EXPECTED = [
    ('body/A00Wait1', ['9abc01_bas_nut'], 'high', 0.9),
    ('body/A00Wait2', ['9abc01_bas_jojo_01_st', '9abc01_bas_jojo_01_lp', '9abc01_bas_jojo_01_ed'], 'medium', 0.55),
    ('body/A01WalkSlow', ['9abc01_bas_walk_front'], 'high', 0.75),
    ('body/A02Dash', ['9abc01_bas_dash_front'], 'high', 0.8),
    ('body/A02Run', ['9abc01_bas_dash_front'], 'medium', 0.65),
    ('body/A03JumpSquat', ['9abc01_bas_nut_jump'], 'high', 0.85),
    ('body/A03JumpF', ['9abc01_bas_jump_front'], 'high', 0.8),
    ('body/A04Fall', ['9abc01_bas_jump_lp'], 'high', 0.85),
    ('body/B00Guard', ['9abc01_grd_nut_lp'], 'high', 0.85),
    ('body/B02EscapeF', ['9abc01_bas_step_front_st', '9abc01_bas_step_front_ed'], 'medium', 0.6),
    ('body/C00Attack11', ['9abc01_atk_5l'], 'high', 0.95),
    ('body/C01AttackS3S', ['9abc01_atk_5m'], 'high', 0.8),
    ('body/C03AttackS4S', ['9abc01_atk_5h'], 'high', 0.9),
    ('body/C05AttackAirN', ['9abc01_atk_8l'], 'high', 0.8),
    ('body/D00SpecialN', ['9abc01_spa_01'], 'medium', 0.6),
    ('body/E01ThrowF', ['9abc01_atk_6nage_hit'], 'high', 0.85),
    ('body/F00DamageHi1', ['9abc01_dmg_nut_jl'], 'high', 0.85),
    ('body/G01CliffCatch', [], 'keep', 0.0),
    ('body/H00LightGet', [], 'keep', 0.0),
    ('bodyentry/J00Entry', ['9abc01_dem_start_01_st', '9abc01_dem_start_01_lp'], 'high', 0.8),
    ('bodyresult/J02Lose', [], 'keep', 0.0),
    ('bodyresult/J02Win1', ['9abc01_dem_win_01_st'], 'high', 0.85),
    ('bodyresult/J02Win1Wait', ['9abc01_dem_win_01_lp'], 'high', 0.85),
    ('bodyroutemap/A00Wait1', [], 'keep', 0.0),
    ('bodyroutemap/J01AppealHi', [], 'keep', 0.0),
]
# the reasons for a few (the plain-words text the review screen shows)
ASBR_LIKE_WHY = {
    'body/C00Attack11': '5L: light standing attack, a fast first hit (real frame 6) suits a jab → jab 1',
    'body/C03AttackS4S': '5H: strong standing attack, a long startup (first hit on real frame 12) suits a smash → forward smash',
    'body/C01AttackS3S': '5M: medium standing attack → forward tilt',
    'body/G01CliffCatch': "no clip looks like ledge grab: keep the base's own animation",
}
# with the usual Smash slots (tools/moveset_automap.py SMASH_SLOTS): the up smash takes 2H, already the down smash's,
# for its high hitbox, less the reuse penalty
ASBR_LIKE_SMASH = {'body/AttackLw4': ('9abc01_atk_2h', 'high', 0.9), 'body/AttackHi4': ('9abc01_atk_2h', 'low', 0.45)}


def asbr_like_take(name, frames, k):
    """a made-up take on the skinned model's skeleton: every clip moves a little differently (k)"""
    t = Take(name, frames, 30.0)
    n = max(2, frames)
    t.set('hip', 'Lcl Translation', 2, [10 + (1 + k % 3) * math.sin(f / (n - 1) * math.pi) for f in range(frames)])
    t.set('chest', 'Lcl Rotation', 0, [(10 + 5 * (k % 4)) * math.sin(f / (n - 1) * math.pi) for f in range(frames)])
    t.set('arm', 'Lcl Rotation', 1, [-(20 + 7 * (k % 5)) * f / (n - 1) for f in range(frames)])
    t.set('hand', 'Lcl Rotation', 2, [45.0 * math.sin(f / (n - 1) * 2 * math.pi * (1 + k % 2)) for f in range(frames)])
    return t


def write_asbr_like(root):
    """asbr_like/model.fbx (the skinned model again) and tex/, asbr_like/anims/NAME.fbx + NAME.json (rate_sets: the rates,
    a hit and a box hitbox on the chest at the given height); returns expected.json's "automap" entry"""
    import shutil
    d = os.path.join(root, 'asbr_like')
    os.makedirs(os.path.join(d, 'anims'), exist_ok=True)
    os.makedirs(os.path.join(d, 'tex'), exist_ok=True)
    shutil.copyfile(os.path.join(root, 'skinned', 'model.fbx'), os.path.join(d, 'model.fbx'))
    shutil.copyfile(os.path.join(root, 'skinned', 'tex', 'skin.png'), os.path.join(d, 'tex', 'skin.png'))
    sc = skin_scene()
    for k, (name, frames, rates, hit, y) in enumerate(ASBR_LIKE):
        write_binary(os.path.join(d, 'anims', name + '.fbx'), scene_tree(sc, [asbr_like_take(name, frames, k)], 6))
        side = {'name': name, 'frames': frames - 1, 'fps': 30.0}
        if rates or hit is not None:
            rs = {'entry': 'PL_ANM_' + name.split('_', 1)[1].upper(), 'source': '9abc01prm.bin.xfbin@9abc01prm_mot 0x%06X' % (0x100 * (k + 1)),
                  'rates': [{'from': f, 'rate': r} for f, r in rates], 'hits': [], 'hitboxes': [], 'cancels': [{'frame': 'Start', 'op': 'set'}]}
            if hit is not None:
                rs['hits'] = [{'hitbox': 1, 'from': hit, 'to': hit + 2, 'damage': 'DAMAGE_ID_SMALL_UC'}]
                rs['hitboxes'] = [{'id': 0, 'group': 1, 'on': hit, 'off': hit + 2, 'bone': 'chest', 'offset': [0.0, y, 4.0],
                                   'shape': 'box', 'half_size': [3.0, 3.0, 3.0], 'radius': None, 'end': None, 'fields': {}, 'unsure': []}]
            side['rate_sets'] = [rs]
        with open(os.path.join(d, 'anims', name + '.json'), 'w') as f:
            json.dump(side, f, indent=1)
    return {'folder': 'asbr_like/anims', 'model': 'asbr_like/model.fbx', 'rules': 'asbr',
            'clips': [c[0] for c in ASBR_LIKE], 'skipped': ['9abc01_fce_atk_h_01'],
            'expected': [{'slot': s, 'clips': c, 'level': lv, 'confidence': conf} for s, c, lv, conf in ASBR_LIKE_EXPECTED],
            'why': ASBR_LIKE_WHY,
            'smash': {k: {'clip': v[0], 'level': v[1], 'confidence': v[2]} for k, v in ASBR_LIKE_SMASH.items()}}


# (v0.5.1) a character with a Stand (a slot part): stand_like/anims/9abc01_* are the character's clips (Stand-mode ones
# by their PRM entry, PL_ANM_*_S_*), stand_like/stand/anims/9xyz01_* the Stand's own (the skinned model again, beside
# the character: its model stand_like/stand/model.fbx), with the same PRM entries; stand_like/rules/ holds asbr.json and an override that makes
# a "Stand on" set with the part "stand" (tools/MovesetMapper/rules/asbr_4fgm01.json's shape)
# (name, frames, [rate sets: (entry, rates, hit (first, last) or None, stand rush windows)])
STAND_CHAR = [
    ('9abc01_bas_nut', 20, [('PL_ANM_BAS_NUT', [], None, [])]),
    ('9abc01_atk_5l', 14, [('PL_ANM_ATK_5L', [], (3, 4), [])]),
    ('9abc01_atk_s_5l', 16, [('PL_ANM_ATK_S_5L', [(0, 1.0)], None, [])]),
    ('9abc01_atk_s_8l', 20, [('PL_ANM_ATK_S_8L', [(0, 1.0)], None, []), ('PL_ANM_ATK_S_8M', [(0, 0.5)], None, [])]),
    ('9abc01_spa_05', 24, [('PL_ANM_SPA_S_10', [(0, 1.0)], None, [(5, 10)]), ('PL_ANM_SPA_S_15', [(0, 1.0)], None, [])]),
]
STAND_PART = [
    ('9xyz01_atk_s_5l', 18, [('PL_ANM_ATK_S_5L', [(0, 1.0)], (4, 6), [])]),
    ('9xyz01_atk_s_8l', 12, [('PL_ANM_ATK_S_8L', [(0, 1.0)], (3, 5), [])]),
    ('9xyz01_atk_s_8m', 30, [('PL_ANM_ATK_S_8M', [(0, 1.0)], (8, 12), [])]),
    ('9xyz01_spa_05', 26, [('PL_ANM_SPA_S_10', [(0, 1.0)], (6, 9), [])]),
]
STAND_RULES = {
    'format': 'moveset-mapper-rules', 'version': 1, 'name': 'stand_test', 'extends': 'asbr', 'title': 'a test character with a Stand',
    'detect': '^9abc01',
    'parts': [{'id': 'stand', 'label': 'The Stand', 'clips': '^9xyz01_', 'folder': '../stand/anims'}],
    'sets': [
        {'id': 'main', 'label': 'Stand off', 'except_prm': '^PL_ANM_(ATK|SPA)_S_'},
        {'id': 'stand_on', 'label': 'Stand on', 'only_prm': '^PL_ANM_(ATK|SPA)_S_', 'choose_rest': True,
         'choose_why': 'not chosen yet', 'parts': ['stand'],
         'pick': [
             {'slots': 'Attack11', 'clip': 'atk_s_5l', 'entry': 'PL_ANM_ATK_S_5L', 'why': 'the Stand-on jab is 5L'},
             {'slots': 'AttackAirN', 'clip': 'atk_s_8l', 'entry': 'PL_ANM_ATK_S_8M', 'why': 'the Stand-on neutral air is JM'},
             {'slots': 'SpecialN', 'clip': 'spa_05', 'entry': 'PL_ANM_SPA_S_10', 'why': 'the Stand-on neutral special',
              'notes': 'Stand Rush window: anm frames 5-10.'},
             {'slots': 'AttackS4S', 'clip': 'atk_s_8l', 'hold': True, 'borrow': {'part': 'stand', 'fighter': 'testbase', 'motion': 'AttackS3S'},
              'choose': 'the character holds a pose meanwhile', 'why': "the Stand does testbase's forward tilt"},
         ]},
    ],
}


def _stand_sidecar(path, name, frames, sets, k, code, bone, offset):
    """a clip's sidecar with these rate sets: [(entry, rates, hit (first, last) or None, stand rush windows)]"""
    side = {'name': name, 'frames': frames - 1, 'fps': 30.0, 'rate_sets': []}
    for i, (entry, rates, hit, rush) in enumerate(sets):
        rs = {'entry': entry, 'source': '%sprm.bin.xfbin@%sprm_mot 0x%06X' % (code, code, 0x100 * (k + 1) + i),
              'rates': [{'from': f, 'rate': r} for f, r in rates], 'hits': [], 'hitboxes': [],
              'cancels': [{'frame': 'Start', 'op': 'set'}],
              'stand_rush': {'allowed': True, 'windows': [{'from': a0, 'to': b0} for a0, b0 in rush]} if rush else None}
        if hit is not None:
            rs['hits'] = [{'hitbox': 1, 'from': hit[0], 'to': hit[1], 'damage': 'DAMAGE_ID_SMALL_UC'}]
            rs['hitboxes'] = [{'id': 0, 'group': 1, 'on': hit[0], 'off': hit[1], 'bone': bone, 'offset': offset,
                               'shape': 'sphere', 'half_size': None, 'radius': 3.0, 'end': None, 'fields': {}, 'unsure': []}]
        side['rate_sets'].append(rs)
    with open(path, 'w') as f:
        json.dump(side, f, indent=1)


def write_stand_like(root):
    """stand_like/: the character's clips, the Stand's clips and model, the rules (STAND_*); returns expected.json's
    "stand" entry"""
    import shutil
    d = os.path.join(root, 'stand_like')
    for sub in ('anims', os.path.join('stand', 'anims'), 'rules', 'tex'):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    shutil.copyfile(os.path.join(root, 'skinned', 'model.fbx'), os.path.join(d, 'model.fbx'))
    shutil.copyfile(os.path.join(root, 'skinned', 'tex', 'skin.png'), os.path.join(d, 'tex', 'skin.png'))
    shutil.copyfile(os.path.join(root, 'skinned', 'model.fbx'), os.path.join(d, 'stand', 'model.fbx'))
    os.makedirs(os.path.join(d, 'stand', 'tex'), exist_ok=True)
    shutil.copyfile(os.path.join(root, 'skinned', 'tex', 'skin.png'), os.path.join(d, 'stand', 'tex', 'skin.png'))
    sk = skin_scene()
    sidecar = _stand_sidecar
    for k, (name, frames, sets) in enumerate(STAND_CHAR):
        write_binary(os.path.join(d, 'anims', name + '.fbx'), scene_tree(sk, [asbr_like_take(name, frames, k)], 6))
        sidecar(os.path.join(d, 'anims', name + '.json'), name, frames, sets, k, '9abc01', 'chest', [0.0, 0.0, 4.0])
    for k, (name, frames, sets) in enumerate(STAND_PART):
        t = asbr_like_take(name, frames, k + 7)
        t.set('root', 'Lcl Translation', 0, [-12.0] * frames)        # (the Stand beside the character)
        write_binary(os.path.join(d, 'stand', 'anims', name + '.fbx'), scene_tree(sk, [t], 6))
        sidecar(os.path.join(d, 'stand', 'anims', name + '.json'), name, frames, sets, k, '9xyz01', 'hand', [0.0, 0.0, 0.0])
    here = os.path.dirname(os.path.abspath(__file__))
    shutil.copyfile(os.path.join(here, 'MovesetMapper', 'rules', 'asbr.json'), os.path.join(d, 'rules', 'asbr.json'))
    with open(os.path.join(d, 'rules', 'stand_test.json'), 'w') as f:
        json.dump(STAND_RULES, f, indent=1)
    return {'folder': 'stand_like/anims', 'part_folder': 'stand_like/stand/anims', 'part_model': 'stand_like/stand/model.fbx',
            'rules': 'stand_like/rules/stand_test.json', 'char': [c[0] for c in STAND_CHAR], 'part': [c[0] for c in STAND_PART]}


# (v0.5.2) two forms of one fighter (Yuya's Stand off / Stand on, tools/MovesetMapper/rules/asbr_4fgm01.json's shape):
# stand_forms/anims/9def01_* the character's clips (one set of basics for both forms), stand_forms/stand/anims/9uvw01_*
# the Stand's, whose Stand-mode basics carry entries of their own (PL_ANM_BAS_S_X against the character's PL_ANM_BAS_X:
# paired by the part's entry map) or none (grd_s_nut_lp: paired by its name map); bas_s_jump_lp has no entry and
# bas_s_fall holds PL_ANM_BAS_S_FALL, so the entry map (bas_s_fall) wins over the name map (bas_s_jump_lp). The rules:
# "Stand on" picks its basics (the character's own clips with the Stand's), leaves other basics to the user with Stand
# off's clip for now (for_now), its attacks to the user, and inherits the rest from main; "Half" inherits only the
# damage moves, from Stand on (a chain: Half -> Stand on -> main); the main set's neutral special names the Stand as the
# pick's own part
FORMS_CHAR = [
    ('9def01_bas_nut', 20, [('PL_ANM_NUT', [], None, []), ('PL_ANM_BAS_NUT', [], None, [])]),
    ('9def01_bas_jump_front', 16, [('PL_ANM_BAS_JUMP_FRONT', [], None, [])]),
    ('9def01_bas_jump_lp', 12, [('PL_ANM_BAS_FALL', [], None, [])]),
    ('9def01_bas_walk_front', 24, [('PL_ANM_BAS_WALK_FRONT', [(0, 1.0)], None, [])]),
    ('9def01_grd_nut_lp', 10, [('PL_ANM_GRD_NUT_LP', [], None, [])]),
    ('9def01_dmg_nut_jl', 14, [('PL_ANM_DMG_NUT_JL', [], None, [])]),
    ('9def01_atk_5l', 14, [('PL_ANM_ATK_5L', [], (3, 4), [])]),
    ('9def01_atk_s_5l', 16, [('PL_ANM_ATK_S_5L', [(0, 1.0)], None, [])]),
    ('9def01_spa_04', 22, [('PL_ANM_SPA_04', [(0, 1.0)], None, [])]),
]
FORMS_PART = [
    ('9uvw01_bas_s_nut', 20, [('PL_ANM_NUT', [], None, []), ('PL_ANM_BAS_S_NUT', [], None, [])]),
    ('9uvw01_bas_s_jump_front', 16, [('PL_ANM_BAS_S_JUMP_FRONT', [], None, [])]),
    ('9uvw01_bas_s_fall', 12, [('PL_ANM_BAS_S_FALL', [], None, [])]),
    ('9uvw01_bas_s_jump_lp', 12, []),
    ('9uvw01_bas_s_walk_front', 24, [('PL_ANM_BAS_S_WALK_FRONT', [(0, 1.0)], None, [])]),
    ('9uvw01_grd_s_nut_lp', 10, []),
    ('9uvw01_atk_s_5l', 18, [('PL_ANM_ATK_S_5L', [(0, 1.0)], (4, 6), [])]),
    ('9uvw01_spa_04', 22, [('PL_ANM_SPA_04', [(0, 1.0)], (8, 10), [])]),
]
FORMS_RULES = {
    'format': 'moveset-mapper-rules', 'version': 1, 'name': 'stand_forms', 'extends': 'asbr', 'title': 'a test fighter with two forms',
    'detect': '^9def01',
    'parts': [{'id': 'stand', 'label': 'The Stand', 'clips': '^9uvw01_', 'folder': '../stand/anims',
               'pair_entry': [['^PL_ANM_(BAS|GRD)_(.*)$', 'PL_ANM_$1_S_$2']], 'pair': [['^(bas|grd)_(.*)$', '$1_s_$2']]}],
    'pick': [{'slots': 'SpecialN', 'clip': 'spa_04', 'entry': 'PL_ANM_SPA_04', 'parts': ['stand'], 'why': 'the Stand-off neutral special, with the Stand'}],
    'sets': [
        {'id': 'main', 'label': 'Stand off', 'except_prm': '^PL_ANM_(ATK|SPA)_S_'},
        {'id': 'stand_on', 'label': 'Stand on', 'only': '^(bas_(nut|jump_front|jump_lp)|grd_nut_lp)$', 'only_prm': '^PL_ANM_(ATK|SPA)_S_',
         'parts': ['stand'], 'inherit': 'main',
         'pick': [
             {'slots': 'Wait1', 'clip': 'bas_nut', 'confidence': 0.9, 'why': 'the Stand-on idle, with the Stand'},
             {'slots': 'JumpF', 'clip': 'bas_jump_front', 'confidence': 0.8, 'why': 'the Stand-on jump, with the Stand'},
             {'slots': 'Fall', 'clip': 'bas_jump_lp', 'confidence': 0.85, 'why': 'the Stand-on fall, with the Stand'},
             {'slots': 'Guard', 'clip': 'grd_nut_lp', 'why': 'the Stand-on shield, with the Stand'},
             {'slots': 'Attack11', 'clip': 'atk_s_5l', 'entry': 'PL_ANM_ATK_S_5L', 'why': 'the Stand-on jab is 5L'},
         ],
         'choose': [{'slots': '^(Wait.*|Walk.*|Dash|Run|Jump.*|Fall.*|Guard.*)$', 'for_now': 'main', 'why': 'yours to pick'},
                    {'slots': '^(Attack.*|Special.*)$', 'why': 'not chosen yet'}]},
        {'id': 'half', 'label': 'Half', 'inherit': 'stand_on', 'inherit_slots': '^Damage', 'choose_rest': True, 'choose_why': 'the rest is yours'},
    ],
}


def write_stand_forms(root):
    """stand_forms/: the character's clips, the Stand's clips and model, the rules (FORMS_*); returns expected.json's
    "forms" entry"""
    import shutil
    d = os.path.join(root, 'stand_forms')
    for sub in ('anims', os.path.join('stand', 'anims'), os.path.join('stand', 'tex'), 'rules', 'tex'):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    for to in ('', 'stand'):
        shutil.copyfile(os.path.join(root, 'skinned', 'model.fbx'), os.path.join(d, to, 'model.fbx'))
        shutil.copyfile(os.path.join(root, 'skinned', 'tex', 'skin.png'), os.path.join(d, to, 'tex', 'skin.png'))
    sk = skin_scene()
    for k, (name, frames, sets) in enumerate(FORMS_CHAR):
        write_binary(os.path.join(d, 'anims', name + '.fbx'), scene_tree(sk, [asbr_like_take(name, frames, k)], 6))
        _stand_sidecar(os.path.join(d, 'anims', name + '.json'), name, frames, sets, k, '9def01', 'chest', [0.0, 0.0, 4.0])
    for k, (name, frames, sets) in enumerate(FORMS_PART):
        t = asbr_like_take(name, frames, k + 5)
        t.set('root', 'Lcl Translation', 0, [-12.0] * frames)        # (the Stand beside the character)
        write_binary(os.path.join(d, 'stand', 'anims', name + '.fbx'), scene_tree(sk, [t], 6))
        _stand_sidecar(os.path.join(d, 'stand', 'anims', name + '.json'), name, frames, sets, k, '9uvw01', 'hand', [0.0, 0.0, 0.0])
    here = os.path.dirname(os.path.abspath(__file__))
    shutil.copyfile(os.path.join(here, 'MovesetMapper', 'rules', 'asbr.json'), os.path.join(d, 'rules', 'asbr.json'))
    with open(os.path.join(d, 'rules', 'stand_forms.json'), 'w') as f:
        json.dump(FORMS_RULES, f, indent=1)
    return {'folder': 'stand_forms/anims', 'part_folder': 'stand_forms/stand/anims', 'part_model': 'stand_forms/stand/model.fbx',
            'rules': 'stand_forms/rules/stand_forms.json',
            'char': [c[0] for c in FORMS_CHAR], 'part': [c[0] for c in FORMS_PART]}


def _add_conns(top, conns):
    for c in conns:
        props = [('S', c[0]), ('L', c[1]), ('L', c[2])]
        if len(c) > 3:
            props.append(('S', c[3]))
        top[4].kids.append(N('C', props))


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

    exp['skinned'] = write_skinned(out)
    exp['automap'] = write_asbr_like(out)
    exp['stand'] = write_stand_like(out)
    exp['forms'] = write_stand_forms(out)
    write_base(os.path.join(out, 'base'))
    exp['base'] = {'fighter': 'base/testbase', 'bones': [b[0] for b in BASE_BONES],
                   'motions': {k: [[m, n] for m, n in v] for k, v in BASE_MOTIONS.items()},
                   'scripts': BASE_SCRIPTS,
                   'hitboxes': base_hitboxes_expected(),
                   'effects': base_effects_expected(),
                   'model': {'meshes': [n for n, _p in base_quads()], 'animated': list(BASE_ANIMATED),
                             'arm_tip_rest': [round(c, 5) for c in base_quads()[1][1][2][0]],
                             'arm_tip_end': arm_tip_end()}}
    with open(os.path.join(out, 'expected.json'), 'w') as f:
        json.dump(exp, f, indent=1, sort_keys=True)
    print('fixtures in %s: %d FBX files, the base fighter testbase' % (out, len(exp['files'])))


if __name__ == '__main__':
    main()
