#!/usr/bin/env python3
"""Yuya / Highway Star: normals borrowed from other Smash 4 fighters (fighters/yuya/README.md "Borrowed moves"), their
vanilla animations retargeted onto Yuya's ASBR body (motion/body) and Highway Star's ASBR Stand (motion/tico), with
their vanilla hitboxes, timing and cancel frames.

  python3 -I tools/yuya_borrow.py motions SOURCES BODY_VBN TICO_VBN BODY_PAC TICO_PAC OUT_DIR [--only KEY,...]
  python3 -I tools/yuya_borrow.py scripts SOURCES MODEL_DIR MOTION_DIR ANIMCMD OUT_ANIMCMD
  python3 -I tools/yuya_borrow.py vl VL_IN VL_OUT
  python3 -I tools/yuya_borrow.py preview SOURCES MODEL_DIR MOTION_DIR OUT_DIR [--animcmd OUT_ANIMCMD]

SOURCES  a folder of vanilla fighter folders: <fighter>/model/body/c00/model.vbn (+ model.jtb), motion/body/main.pac,
         script/animcmd/body/{game,effect,sound,expression}.bin, motion.mtable (read only: game data, run -I)
BODY_PAC / TICO_PAC the installed motion/body/main.pac / motion/tico/main.pac; OUT_DIR gets body/main.pac and
         tico/main.pac with the borrowed motions in their slots (and the three new StandOn body motions appended)

The retarget (Smash to an ASBR skeleton; tools/cementoss_borrow.py's world-rotation method). Each target bone that has
a source bone takes the source's world rotation turned by its bind difference,
  R_tgt(t) = R_src(t) . inv(R_src_bind) . B . R_tgt_bind
B the smallest turn taking the target's bind direction of the bone (to its child) onto the source's: the limb points
where the source's points and twists as it twists away from its own bind. Positions: the root bones' (TransN, RotN,
HipN, ThrowN) are the source's x k (k = Yuya's / Highway Star's hip height over the source's), every other bone hangs
from its chain parent at its own bind length. Highway Star's ASBR skeleton is not one chain (his foot, hand and head
are children of the thigh, the upper arm and the waist), so his chain parents are given (CHAIN_TICO): thigh -> calf
-> foot, clavicle -> upper arm -> forearm -> hand, waist -> spine -> chest -> neck -> head. Bones with no source bone:
the limb helpers (twist / elbow / knee bones) keep their bind about their parent; the rest (face, hair, coat, fingers,
Highway Star's eye) keep the local they have in a reference frame of his own motions (REF), so his face, coat and
hands look as they do in his idle (fingers: his jab's fist).

Per motion (MOVES): the source motion; `retime` (a source frame -> game frame map, Bayonetta's Set_Frame_Duration
baked); `flip` (Captain Falcon's down air turned upside down about the side axis through HipN, quickly at the start and
back upright by the end: his legs kick up over his head: Yuya's up air); `turn` (Ganondorf's forward air turned round
about the vertical axis so the chop strikes behind: Highway Star's back air).
"""
import argparse
import json
import math
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402

BODY_PREFIX = 'FitRosettaBodyMain'
TICO_PREFIX = 'FitRosettaTicoMain'

# Bayonetta's AttackS32: Set_Frame_Duration(0.6) at frame 1, unk_B2E91D0C(0.85) at frame 19 (after the hit; the same
# MotionModule slot as FT_MOTION_RATE, docs/acmd-params/misc-b.md: read as the frame duration 0.85 from there)
BAYO_FSM = ((1.0, 0.6), (19.0, 0.85))


def fsm_map(segs):
    """source frame s -> game frame, frame durations [(from frame, duration)] (1.0 before the first)"""
    def g(s):
        t, at, dur = 0.0, 0.0, 1.0
        for f0, d in segs:
            if s <= f0:
                break
            t += (f0 - at) * dur
            at, dur = f0, d
        return t + (s - at) * dur
    return g


# key -> spec. kind body / tico; slot: the motion file (prefix + slot + .omo); src / motion: the source's
MOVES = {
    # Yuya, Stand off
    'body_utilt': dict(kind='body', slot='C02AttackHi3', src='bayonetta', motion='C01AttackS32', fsm=BAYO_FSM,
                       script='attacks32', our='attackhi3', vl=0x5C, cancel=52, blend=4),
    'body_ftilt': dict(kind='body', slot='C01AttackS3S', src='littlemac', motion='C00Attack12', script='attack12',
                       our='attacks3', vl=0x58, cancel=22, blend=4),
    'body_usmash': dict(kind='body', slot='C04AttackHi4', src='fox', motion='C04AttackHi4', script='attackhi4',
                        our='attackhi4', vl=0x63, cancel=50),      # Fox's 56, 6 frames less (request 2026-12-19)
    'body_usmash_hold': dict(kind='body', slot='C04AttackHi4Charge', src='fox', motion='C04AttackHi4Charge',
                             script=None, our=None, vl=0x64),
    'body_bair': dict(kind='body', slot='C05AttackAirB', src='donkey', motion='C05AttackAirB', script='attackairb',
                      our='attackairb', vl=0x6A, cancel=32, landing=('donkey', 'b'),
                      retune={('Damage', 13.0): dict(Damage=12.0, KBG=92), ('Damage', 8.0): dict(Damage=7.0, KBG=95)}),
    'body_bair_land': dict(kind='body', slot='C05LandingAirB', src='donkey', motion='C05LandingAirB', script=None,
                           our=None, vl=0x6F),
    'body_uair': dict(kind='body', slot='C05AttackAirHi', src='captain', motion='C05AttackAirLw', script='attackairlw',
                      our='attackairhi', vl=0x6B, cancel=45, flip=(0, 6, 24, 40), landing=('captain', 'lw'),
                      retune={('ID', 1): dict(Angle=270, BKB=10)}),
    'body_uair_land': dict(kind='body', slot='C05LandingAirHi', src='captain', motion='C05LandingAirLw', script=None,
                           our=None, vl=0x70),
    # Highway Star (Stand on): his tico slots (Luma's names), Yuya's StandOn body motion beside each
    'tico_utilt': dict(kind='tico', slot='C02AttackHi3', src='peach', motion='C02AttackHi3', script='attackhi3',
                       our='attackhi3', body='C02StandOnAttackHi3', body_from='C00StandOnAttack11', vl=0x267,
                       cancel=38),
    'tico_usmash': dict(kind='tico', slot='C04AttackHi4', src='ganon', motion='C04AttackHi4', script='attackhi4',
                        our='attackhi4', body='C04StandOnAttackHi4', body_from='C03StandOnAttackS4S', vl=0x268,
                        cancel=42),
    # (his AttackAirB, tico motion 0x10, is the Stand-off side special's footprint carrier: tools/yuya_specials_acmd.py;
    # his back air plays Luma's unused AttackS4Hi, tico motion 0x16)
    'tico_bair': dict(kind='tico', slot='C03AttackS4Hi', src='ganon', motion='C05AttackAirF', script='attackairf',
                      our='attacks4hi', body='C05StandOnAttackAirB', body_from='C05StandOnAttackAirN', vl=0x269,
                      cancel=45, turn=(0, 5, 44, 56), landing=('ganon', 'f'), behind=(0, 5, 44, 56)),
    'tico_uair': dict(kind='tico', slot='C05AttackAirHi', src='szerosuit', motion='C05AttackAirHi',
                      script='attackairhi', our='attackairhi', body='C05StandOnAttackAirHi',
                      body_from='C05StandOnAttackAirN', vl=0x25A, cancel=34, landing=('szerosuit', 'hi')),
}
NEW_BODY = ('C02StandOnAttackHi3', 'C04StandOnAttackHi4', 'C05StandOnAttackAirB')    # motion slots 0x267 - 0x269

# Highway Star's bones and their source bones (L side; R mirrored by name), with the chain child that gives the
# bone's direction (target child, source child)
TICO_MAP = {
    'TransN': ('TransN', None), 'RotN': ('RotN', None), 'HipN': ('HipN', None),
    'LLegJ': ('LLegJ', ('l_calf', 'LKneeJ')), 'l_calf': ('LKneeJ', ('LFootJ', 'LFootJ')),
    'LFootJ': ('LFootJ', ('l_toe0', 'LToeN')), 'l_toe0': ('LToeN', None),
    'WaistN': ('WaistN', ('spine1', 'BustN')), 'spine1': ('WaistN', ('spine2', 'BustN')),
    'spine2': ('BustN', ('neck', 'NeckN')), 'neck': ('NeckN', ('HeadN', 'HeadN')), 'HeadN': ('HeadN', None),
    'l_clavicle': ('LShoulderN', ('LArmJ', 'LShoulderJ')), 'LArmJ': ('LShoulderJ', ('l_forearm', 'LArmJ')),
    'l_forearm': ('LArmJ', ('LHandN', 'LHandN')), 'LHandN': ('LHandN', None),
}
CHAIN_TICO = {'LFootJ': 'l_calf', 'LHandN': 'l_forearm', 'HeadN': 'neck', 'LArmJ': 'l_clavicle'}
BODY_MAP = {n: (n, None) for n in (
    'TransN', 'RotN', 'HipN', 'LLegJ', 'LKneeJ', 'LFootJ', 'LToeN', 'WaistN', 'BustN', 'LShoulderN', 'LShoulderJ',
    'LArmJ', 'LHandN', 'NeckN', 'HeadN', 'LHaveN', 'ThrowN')}
BODY_DIRS = {'LLegJ': 'LKneeJ', 'LKneeJ': 'LFootJ', 'LFootJ': 'LToeN', 'WaistN': 'BustN', 'BustN': 'NeckN',
             'NeckN': 'HeadN', 'LShoulderN': 'LShoulderJ', 'LShoulderJ': 'LArmJ', 'LArmJ': 'LHandN'}
for _n, _c in BODY_DIRS.items():
    BODY_MAP[_n] = (_n, (_c, _c))
ROOTS = ('TransN', 'RotN', 'HipN', 'ThrowN')
HELPER = ('arm_bone', 'elbow', 'knee', 'leg_sub', 'leg_bone', 'clavicle_bone', 'arm_sub')


def mirror_name(n):
    if n.startswith('L') and n[1:2].isupper():
        return 'R' + n[1:]
    if n.startswith('l_'):
        return 'r_' + n[2:]
    return n


def both_sides(m):
    out = dict(m)
    for t, (s, d) in m.items():
        rt = mirror_name(t)
        if rt != t:
            out[rt] = (mirror_name(s), None if d is None else (mirror_name(d[0]), mirror_name(d[1])))
    return out


def both_chain(c):
    out = dict(c)
    for t, p in c.items():
        out[mirror_name(t)] = mirror_name(p)
    return out


TICO_MAP = both_sides(TICO_MAP)
BODY_MAP = both_sides(BODY_MAP)
CHAIN_TICO = both_chain(CHAIN_TICO)


# ---------------------------------------------------------------- math
def qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mat2q(m):
    q = np.array(omo.mat2q([[float(m[i][j]) for j in range(3)] for i in range(3)]))
    return q


def unit(m):
    u, _s, vt = np.linalg.svd(np.asarray(m, np.float64)[:3, :3])
    r = u @ vt
    if np.linalg.det(r) < 0:
        u[:, -1] *= -1
        r = u @ vt
    return r


def align(a, b):
    a = np.asarray(a, np.float64) / np.linalg.norm(a)
    b = np.asarray(b, np.float64) / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if c < -0.9999:
        p = np.cross(a, [1, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 1, 0])
        p /= np.linalg.norm(p)
        return 2 * np.outer(p, p) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def rot_x(deg):
    a = math.radians(deg)
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def rot_y(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def trs(p, q, s=(1.0, 1.0, 1.0)):
    m = np.eye(4)
    m[:3, :3] = qmat(q) * np.asarray(s)
    m[:3, 3] = p
    return m


# ---------------------------------------------------------------- skeletons
def vbn_bind(path):
    """[(name, parent or -1, hash)], [local 4x4], [world 4x4] (parents resolved in any order)"""
    d = open(path, 'rb').read()
    e = '<' if d[:4] == b' NBV' else '>'
    n = struct.unpack(e + 'I', d[8:12])[0]
    raw = omo.vbn_read(path)
    bones = [(nm, p if 0 <= p < len(raw) else -1, h) for nm, p, h in raw]
    off = 28 + 76 * n
    loc = []
    for i in range(len(bones)):
        v = struct.unpack(e + '9f', d[off + 36 * i:off + 36 * i + 36])
        m = np.eye(4)
        m[:3, :3] = rot_z_rad(v[5]) @ rot_y_rad(v[4]) @ rot_x_rad(v[3]) @ np.diag(v[6:9])
        m[:3, 3] = v[0:3]
        loc.append(m)
    world = [None] * len(bones)

    def w(i):
        if world[i] is None:
            p = bones[i][1]
            world[i] = loc[i] if p < 0 else w(p) @ loc[i]
        return world[i]
    for i in range(len(bones)):
        w(i)
    return bones, loc, world


def rot_x_rad(a):
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def rot_y_rad(a):
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def rot_z_rad(a):
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def topo(bones):
    order, seen = [], set()

    def visit(i):
        if i in seen:
            return
        p = bones[i][1]
        if p >= 0:
            visit(p)
        seen.add(i)
        order.append(i)
    for i in range(len(bones)):
        visit(i)
    return order


class Skel:
    def __init__(self, vbn):
        self.bones, self.loc0, self.bind = vbn_bind(vbn)
        self.by_name = {b[0]: i for i, b in enumerate(self.bones)}
        self.order = topo(self.bones)
        self.R = [unit(m) for m in self.bind]
        self.P = [np.array(m[:3, 3]) for m in self.bind]

    def world(self, o, fr):
        """[world 4x4] of an Omo at frame fr (bones it lacks: bind local)"""
        W = [None] * len(self.bones)
        for i in self.order:
            name, p, h = self.bones[i]
            s = o.sample(h, min(fr, o.frames - 1))
            m = self.loc0[i] if s is None else trs(*s)
            W[i] = m if p < 0 else W[p] @ m
        return W

    def locals_of(self, o, fr):
        out = []
        for i, (name, p, h) in enumerate(self.bones):
            s = o.sample(h, min(fr, o.frames - 1))
            out.append(self.loc0[i] if s is None else trs(*s))
        return out

    def hip_height(self):
        return float(self.P[self.by_name['HipN']][1] - self.P[self.by_name['TransN']][1])


class Source:
    def __init__(self, sources, fighter, motion):
        d = os.path.join(sources, fighter)
        self.fighter = fighter
        self.sk = Skel(os.path.join(d, 'model', 'body', 'c00', 'model.vbn'))
        ents = dict(omo.pac_read(os.path.join(d, 'motion', 'body', 'main.pac')))
        name = [n for n in ents if n.endswith('BodyMain' + motion + '.omo')]
        assert len(name) == 1, (fighter, motion, name)
        self.o = omo.Omo(ents[name[0]])
        self.frames = self.o.frames
        self._cache = {}

    def world(self, fr):
        fr = min(max(int(fr), 0), self.frames - 1)
        if fr not in self._cache:
            W = self.sk.world(self.o, fr)
            self._cache[fr] = {b[0]: w for b, w in zip(self.sk.bones, W)}
        return self._cache[fr]


# ---------------------------------------------------------------- the retarget
def turns(tgt, src, rmap):
    """{target bone: (source bone, T)}: R_tgt = R_src . T"""
    out = {}
    sb = {b[0]: i for i, b in enumerate(src.sk.bones)}
    for t, (s, d) in rmap.items():
        if t not in tgt.by_name or s not in sb:
            continue
        ti, si = tgt.by_name[t], sb[s]
        rm, rf = tgt.R[ti], src.sk.R[si]
        b = np.eye(3)
        if d and d[0] in tgt.by_name and d[1] in sb:
            dm = tgt.P[tgt.by_name[d[0]]] - tgt.P[ti]
            ds = src.sk.P[sb[d[1]]] - src.sk.P[si]
            if np.linalg.norm(dm) > 1e-4 and np.linalg.norm(ds) > 1e-4:
                b = align(dm, ds)
        out[t] = (s, rf.T @ b @ rm)
    return out


def is_helper(name):
    return any(h in name for h in HELPER)


def chain_order(tgt, chain):
    """the target bones in an order where every chain parent comes first"""
    par = {i: tgt.by_name.get(chain.get(b[0]), b[1]) for i, b in enumerate(tgt.bones)}
    order, seen = [], set()

    def visit(i):
        if i in seen:
            return
        if par[i] >= 0:
            visit(par[i])
        seen.add(i)
        order.append(i)
    for i in range(len(tgt.bones)):
        visit(i)
    return order, par


def retarget(tgt, src, rmap, chain, ref_locals, k, frame_at=None, n=None):
    """world (R, P) lists per game frame. frame_at(g) -> source frame (float) for game frame g; n frames"""
    T = turns(tgt, src, rmap)
    order, par = chain_order(tgt, chain)
    n = n or src.frames
    out = []
    for g in range(n):
        x = frame_at(g) if frame_at else float(g)
        a = int(math.floor(x))
        t = x - a
        Wa, Wb = src.world(a), src.world(min(a + 1, src.frames - 1))
        R, P = [None] * len(tgt.bones), [None] * len(tgt.bones)
        for i in order:
            name, ap, _h = tgt.bones[i]
            if name in T:
                s, Tm = T[name]
                ra, rb = unit(Wa[s]) @ Tm, unit(Wb[s]) @ Tm
                R[i] = ra if t < 1e-6 else qmat(slerp(mat2q(ra), mat2q(rb), t))
                if name in ROOTS or par[i] < 0:
                    P[i] = (Wa[s][:3, 3] * (1 - t) + Wb[s][:3, 3] * t) * k
                    continue
            vp = par[i]
            if vp < 0:
                R[i], P[i] = np.eye(3), np.zeros(3)
                continue
            if R[i] is None:
                # no source bone: a helper keeps its bind about its parent, the rest the reference frame's local
                p = ap if ap >= 0 else vp
                lr = tgt.R[p].T @ tgt.R[i] if is_helper(name) else unit(ref_locals[i])
                R[i] = R[p] @ lr
                if p == vp:
                    lp = tgt.R[p].T @ (tgt.P[i] - tgt.P[p]) if is_helper(name) else ref_locals[i][:3, 3]
                    P[i] = P[p] + R[p] @ lp
                    continue
            P[i] = P[vp] + R[vp] @ (tgt.R[vp].T @ (tgt.P[i] - tgt.P[vp]))
        out.append((R, P))
    return out


def slerp(a, b, t):
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + t * (b - a)
        return q / np.linalg.norm(q)
    th = math.acos(d)
    return (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / math.sin(th)


def flip_frames(tgt, frames, flip):
    """turned about the side (X) axis through HipN by F(t): 0 -> -180 over flip[0] - flip[1] (a back flip: the head goes
    back, the legs up over it), held, -180 -> -360 over flip[2] - flip[3] (on round to upright). Every bone but TransN"""
    f0, f1, f2, f3 = flip
    hi, ti = tgt.by_name['HipN'], tgt.by_name['TransN']
    out, F = [], []
    for f, (R, P) in enumerate(frames):
        if f <= f0:
            v = 0.0
        elif f < f1:
            v = -180.0 * smooth((f - f0) / float(f1 - f0))
        elif f <= f2:
            v = -180.0
        elif f < f3:
            v = -180.0 - 180.0 * smooth((f - f2) / float(f3 - f2))
        else:
            v = -360.0
        F.append(v)
        q = rot_x(v)
        c = np.asarray(P[hi])
        out.append(([r if i == ti else q @ r for i, r in enumerate(R)],
                     [p if i == ti else c + q @ (np.asarray(p) - c) for i, p in enumerate(P)]))
    return out, F


def turn_frames(tgt, frames, turn):
    """turned round about the vertical axis through TransN: 0 -> 180 over turn[0] - turn[1], held, 180 -> 360 over
    turn[2] - turn[3] (on round to the front)"""
    f0, f1, f2, f3 = turn
    out, F = [], []
    for f, (R, P) in enumerate(frames):
        if f <= f0:
            v = 0.0
        elif f < f1:
            v = 180.0 * smooth((f - f0) / float(f1 - f0))
        elif f <= f2:
            v = 180.0
        elif f < f3:
            v = 180.0 + 180.0 * smooth((f - f2) / float(f3 - f2))
        else:
            v = 360.0
        F.append(v)
        q = rot_y(v)
        out.append(([q @ r for r in R], [q @ np.asarray(p) for p in P]))
    return out, F


def to_locals(tgt, R, P):
    L = []
    for i, (name, p, _h) in enumerate(tgt.bones):
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = R[i], P[i]
        if p >= 0:
            pm = np.eye(4)
            pm[:3, :3], pm[:3, 3] = R[p], P[p]
            m = np.linalg.inv(pm) @ m
        L.append(m)
    return L


def omo_bytes(tgt, frames, head):
    import asbr_anim_to_omo as A
    n = len(frames)
    o = omo.Omo(b'OMO ' + head + struct.pack('>HHH', 0, n, 0) + struct.pack('>III', 0x20, 0x20, 0x20))
    locs = [to_locals(tgt, R, P) for R, P in frames]
    for i, (_name, _p, h) in enumerate(tgt.bones):
        pos = np.array([l[i][:3, 3] for l in locs])
        rot = np.array([mat2q(unit(l[i])) for l in locs])
        for j in range(1, n):          # a continuous track
            if np.dot(rot[j], rot[j - 1]) < 0:
                rot[j] = -rot[j]
        A._node(o, h, pos, rot, np.ones((n, 3)))
    return o.encode()


def frames_of(tgt, o):
    out = []
    for fr in range(o.frames):
        W = tgt.world(o, fr)
        out.append(([unit(w) for w in W], [np.array(w[:3, 3]) for w in W]))
    return out


def sample_frames(frames, x):
    x = min(max(x, 0.0), len(frames) - 1.0)
    a = int(math.floor(x))
    b = min(a + 1, len(frames) - 1)
    t = x - a
    if t < 1e-6 or a == b:
        return frames[a]
    R = [qmat(slerp(mat2q(ra), mat2q(rb), t)) for ra, rb in zip(frames[a][0], frames[b][0])]
    P = [pa + (pb - pa) * t for pa, pb in zip(frames[a][1], frames[b][1])]
    return (R, P)


def retime(frames, src_key, dst_key, n):
    """frames re-timed piecewise linearly: source key frames src_key[j] land on game frames dst_key[j]; n frames"""
    out = []
    for g in range(n):
        x = float(np.interp(g, dst_key, src_key))
        out.append(sample_frames(frames, x))
    return out


# ---------------------------------------------------------------- the build
def pac_dict(path):
    return omo.pac_read(path)


def ref_locals(tgt, pac_entries, prefix, wait, fist=None, fist_frame=0):
    """the reference locals: his idle's frame 0, the fingers from fist (his jab at its hit)"""
    ents = dict(pac_entries)
    o = omo.Omo(ents[prefix + wait + '.omo'])
    L = tgt.locals_of(o, 0)
    if fist:
        of = omo.Omo(ents[prefix + fist + '.omo'])
        Lf = tgt.locals_of(of, fist_frame)
        for i, (name, _p, _h) in enumerate(tgt.bones):
            if 'finger' in name:
                L[i] = Lf[i]
    return L


def body_proxies(tgt, frames, hs_frames, hs_tgt):
    """Yuya's HS_TrallN / HS_NeckN / HS_SpineN keyed where Highway Star's TransN / neck / WaistN are in his own motion
    (tools/asbr_anim_to_omo.py's proxies: Yuya's ACMD can draw on him)"""
    pairs = (('HS_TrallN', 'TransN'), ('HS_NeckN', 'neck'), ('HS_SpineN', 'WaistN'))
    out = []
    for f, (R, P) in enumerate(frames):
        R, P = list(R), list(P)
        hR, hP = hs_frames[min(f, len(hs_frames) - 1)]
        for mine, his in pairs:
            i, j = tgt.by_name[mine], hs_tgt.by_name[his]
            R[i], P[i] = hR[j], hP[j]
        out.append((R, P))
    return out


def build_move(key, spec, sources, tgts, refs, log=print):
    """(frames, info) of one move on its kind's skeleton"""
    tgt = tgts[spec['kind']]
    src = Source(sources, spec['src'], spec['motion'])
    k = tgt.hip_height() / src.sk.hip_height()
    rmap, chain = (TICO_MAP, CHAIN_TICO) if spec['kind'] == 'tico' else (BODY_MAP, {})
    info = dict(source=spec['src'], motion=spec['motion'], frames_src=src.frames, k=round(k, 4))
    if spec.get('fsm'):
        g = fsm_map(spec['fsm'])
        n = int(math.ceil(g(src.frames - 1))) + 1
        src_of = [float(np.interp(x, [g(s) for s in range(src.frames)], list(range(src.frames)))) for x in range(n)]
        frames = retarget(tgt, src, rmap, chain, refs[spec['kind']], k, frame_at=lambda x: src_of[x], n=n)
        info['fsm'] = spec['fsm']
    else:
        frames = retarget(tgt, src, rmap, chain, refs[spec['kind']], k)
    if spec.get('flip'):
        frames, F = flip_frames(tgt, frames, spec['flip'])
        info['flip'] = [round(v) for v in F]
    if spec.get('turn'):
        frames, F = turn_frames(tgt, frames, spec['turn'])
        info['turn'] = [round(v) for v in F]
    info['frames'] = len(frames)
    return frames, info, k


def game_frame(spec, f):
    """a source script frame -> this build's (the Set_Frame_Duration baked)"""
    return fsm_map(spec['fsm'])(f) if spec.get('fsm') else f


def stand_body(key, spec, n, tgts, pacs, hs_frames, hit_frame, hold_frame=None):
    """Yuya's StandOn body for a Highway Star move: his own StandOn clip (body_from) re-timed so its first hit lands on
    Highway Star's (and its charge frame on his, for the up smash), to the move's length n; the proxies keyed from
    Highway Star's motion"""
    tgt = tgts['body']
    ents = dict(pacs['body'])
    o = omo.Omo(ents[BODY_PREFIX + spec['body_from'] + '.omo'])
    fr = frames_of(tgt, o)
    src_hit = BODY_FROM_HIT[spec['body_from']]
    sk, dk = [0.0], [0.0]
    if hold_frame is not None:
        sk.append(BODY_FROM_HOLD[spec['body_from']])
        dk.append(float(hold_frame))
    sk += [float(src_hit), float(o.frames - 1)]
    dk += [float(hit_frame), float(n - 1)]
    frames = retime(fr, sk, dk, n)
    return body_proxies(tgt, frames, hs_frames, tgts['tico'])


# the StandOn clips Yuya's new StandOn bodies come from: their first hit (their game script's) and charge frame
BODY_FROM_HIT = {'C00StandOnAttack11': 3, 'C03StandOnAttackS4S': 11, 'C05StandOnAttackAirN': 7}
BODY_FROM_HOLD = {'C03StandOnAttackS4S': 8}
HIT_FRAME = {'tico_utilt': 9, 'tico_usmash': 21, 'tico_bair': 14, 'tico_uair': 6}
HOLD_FRAME = {'tico_usmash': 10}


def build_motions(a, log=print):
    tgts = {'body': Skel(a.body_vbn), 'tico': Skel(a.tico_vbn)}
    pacs = {'body': pac_dict(a.body_pac), 'tico': pac_dict(a.tico_pac)}
    refs = {'body': ref_locals(tgts['body'], pacs['body'], BODY_PREFIX, 'A00Wait1', 'C00Attack11', 4),
            'tico': ref_locals(tgts['tico'], pacs['tico'], TICO_PREFIX, 'A00Wait1', 'C00Attack11', 4)}
    only = a.only.split(',') if a.only else None
    new = {'body': {}, 'tico': {}}
    report = {}
    for key, spec in MOVES.items():
        if only and key not in only:
            continue
        frames, info, _k = build_move(key, spec, a.sources, tgts, refs, log)
        kind = spec['kind']
        prefix = BODY_PREFIX if kind == 'body' else TICO_PREFIX
        ents = dict(pacs[kind])
        name = prefix + spec['slot'] + '.omo'
        head = omo.Omo(ents[name]).head if name in ents else omo.Omo(ents[prefix + 'A00Wait1.omo']).head
        new[kind][name] = omo_bytes(tgts[kind], frames, head)
        report[key] = info
        log('%-17s %s %-24s <- %-9s %-18s %3d frames (source %d), k %.3f%s%s' % (
            key, kind, spec['slot'], spec['src'], spec['motion'], info['frames'], info['frames_src'], info['k'],
            ' flip' if 'flip' in info else '', ' turn' if 'turn' in info else ''))
        if kind == 'tico':
            bname = BODY_PREFIX + spec['body'] + '.omo'
            bf = stand_body(key, spec, len(frames), tgts, pacs, frames, HIT_FRAME[key], HOLD_FRAME.get(key))
            bents = dict(pacs['body'])
            bhead = omo.Omo(bents[BODY_PREFIX + spec['body_from'] + '.omo']).head
            new['body'][bname] = omo_bytes(tgts['body'], bf, bhead)
            log('%-17s body %-24s <- %s re-timed (hit %d -> %d), %d frames' % (
                '', spec['body'], spec['body_from'], BODY_FROM_HIT[spec['body_from']], HIT_FRAME[key], len(bf)))
    os.makedirs(os.path.join(a.out, 'body'), exist_ok=True)
    os.makedirs(os.path.join(a.out, 'tico'), exist_ok=True)
    for kind in ('body', 'tico'):
        ents = [(n, new[kind].pop(n, d)) for n, d in pacs[kind]]
        ents += sorted(new[kind].items())       # the new StandOn motions, appended
        omo.pac_write(os.path.join(a.out, kind, 'main.pac'), ents)
    json.dump(report, open(os.path.join(a.out, 'borrow_motions.json'), 'w'), indent=1)
    return report


# ---------------------------------------------------------------- the scripts
# ACMD joint ids: a body's id n = model.jtb table 0 entry n - 1 (docs/ultimate-fighter-port.md). The eight sources'
# jtb and Yuya's body's are the standard 26 (read and checked by `scripts`); Highway Star's are his skeleton's 14 at
# 2000 + i (a weapon's joint is 0x7D0 + its jtb entry: the exe's converter 0x030B63A0; 2001 + i up to 1219e put each
# hitbox on the next bone, tools/yuya_tico_joints.py)
STD_JTB = ('TransN', 'RotN', 'HipN', 'LLegJ', 'LKneeJ', 'LFootJ', 'LToeN', 'RLegJ', 'RKneeJ', 'RFootJ', 'RToeN',
           'WaistN', 'BustN', 'LShoulderN', 'LShoulderJ', 'LArmJ', 'LHandN', 'NeckN', 'HeadN', 'RShoulderN',
           'RShoulderJ', 'RArmJ', 'RHandN', 'LHaveN', 'RHaveN', 'ThrowN')
TICO_JOINTS = ('TransN', 'RotN', 'HipN', 'LLegJ', 'LFootJ', 'RLegJ', 'RFootJ', 'WaistN', 'EyeN', 'HeadN', 'LArmJ',
               'LHandN', 'RArmJ', 'RHandN')
TICO_ID0 = 2000
# a source bone -> Highway Star's bone of the same part (TICO_MAP read backwards; held items on the hand)
SRC2TICO = both_chain({'TransN': 'TransN', 'RotN': 'RotN', 'HipN': 'HipN', 'LLegJ': 'LLegJ', 'LKneeJ': 'l_calf',
                       'LFootJ': 'LFootJ', 'LToeN': 'l_toe0', 'WaistN': 'WaistN', 'BustN': 'spine2', 'NeckN': 'neck',
                       'HeadN': 'HeadN', 'LShoulderN': 'l_clavicle', 'LShoulderJ': 'LArmJ', 'LArmJ': 'l_forearm',
                       'LHandN': 'LHandN', 'LHaveN': 'LHandN'})
LIMBS = {'leg': {'src': ('LLegJ', 'LKneeJ', 'LFootJ'), 'body': ('LLegJ', 'LKneeJ', 'LFootJ'),
                 'tico': ('LLegJ', 'l_calf', 'LFootJ')},
         'arm': {'src': ('LShoulderJ', 'LArmJ', 'LHandN'), 'body': ('LShoulderJ', 'LArmJ', 'LHandN'),
                 'tico': ('LArmJ', 'l_forearm', 'LHandN')}}
SCALE_BODY = 1.15           # Yuya's fighter_param 44 (Highway Star's posture scale is the same: tico.c yy_scale)
SRC_SCALE = {'szerosuit': 1.0, 'ganon': 0.96, 'peach': 1.0, 'captain': 1.05, 'donkey': 1.0, 'bayonetta': 1.03,
             'fox': 1.08, 'littlemac': 1.09}        # their fighter_param 44 (vanilla fighter_param.bin)
HIT_NAMES = ('hitbox', 'special_hitbox', 'extended_hitbox', 'extended_special_hitbox')
KEEP_FLAGS = {0x2100000D: 'aerial: landing lag on', 0x2100001B: 'smash: charge frame'}
SWING_L, SWING_H = 0x6E, 0x6F          # se_common_swing_05 / 06 (tools/ultimate_sound_map.json: 110 / 111)
SMASH_HOLD_SND = 0x11C                 # his hold scripts' charge sound (Rosalina's): stopped on the release
LINE, IMPACT = 0x100008D, 0x100008F    # dropped: ASBR draws no swing line / impact (tools/yuya_fx.py drop_lines)
GROUND_FX = (0x1000019, 0x100000A, 0x1000020, 0x1000024, 0x1000029)   # dust / ground cracks: not on the Stand (he floats)
SPECIAL_TAIL = [0x3F, 0, 0xF, 0, 1, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0]   # HitBits .. Flinchless as his scripts' (no Shape)
# a move's hit type / sound kept unless it is the source's own magic / fire (Highway Star punches)
SFX_SWAP = {0x10: 1, 0x8: 1}           # Magic / Burn -> Punch
TYPE_SWAP = {0xF: 4}                   # Magic -> Hand
# per move: (sound frame (source), sound) Yuya plays (body script; for Highway Star's moves his StandOn one)
SOUNDS = {'body_ftilt': [(5, SWING_L)], 'body_utilt': [(12, SWING_L)],
          'body_usmash': [(4, -SMASH_HOLD_SND), (8, SWING_H)], 'body_bair': [(7, SWING_H)],
          'body_uair': [(16, SWING_H)], 'tico_utilt': [(10, SWING_L)],
          'tico_usmash': [(11, -SMASH_HOLD_SND), (20, SWING_H)], 'tico_bair': [(14, SWING_H)],
          'tico_uair': [(4, SWING_L)]}
EXPR_KEEP = ('SLOPE', 'Slope_Full', 'Rumble', 'EXECUTE', 'Item_Visibility')


def cmdn(name, *params):
    import acmd
    return acmd.Command(acmd.BY_NAME[name.lower()], list(params))


def syn(c):
    return list(c.info.get('syntax') or [])


def chain_len(sk, names):
    return sum(float(np.linalg.norm(sk.P[sk.by_name[b]] - sk.P[sk.by_name[a]])) for a, b in zip(names, names[1:]))


def limb_of(name):
    n = name[1:] if name[:1] in 'LR' else name
    if n in ('LegJ', 'KneeJ', 'FootJ', 'ToeN'):
        return 'leg'
    if n in ('ShoulderN', 'ShoulderJ', 'ArmJ', 'HandN', 'HaveN'):
        return 'arm'
    return 'body'


def read_jtb(path):
    d = open(path, 'rb').read()
    n1, n2 = struct.unpack('>HH', d[:4])
    return list(struct.unpack('>%dh' % n1, d[4:4 + 2 * n1]))


class Mover:
    """one move's source and its built target: FK both sides, the per-bone turns and limb ratios"""
    def __init__(self, key, spec, a, tgts, pacs):
        self.key, self.spec = key, spec
        self.kind = spec['kind']
        self.src = Source(a.sources, spec['src'], spec['motion'])
        jtb = os.path.join(a.sources, spec['src'], 'model', 'body', 'c00', 'model.jtb')
        if os.path.exists(jtb):
            names = [self.src.sk.bones[i][0] for i in read_jtb(jtb)]
            assert tuple(names) == STD_JTB, (spec['src'], names)
        self.tgt = tgts[self.kind]
        prefix = BODY_PREFIX if self.kind == 'body' else TICO_PREFIX
        self.o = omo.Omo(pacs[self.kind][prefix + spec['slot'] + '.omo'])
        self.k = self.tgt.hip_height() / self.src.sk.hip_height()
        rmap = TICO_MAP if self.kind == 'tico' else BODY_MAP
        self.T = turns(self.tgt, self.src, rmap)
        self.ratio = {'body': self.k}
        for limb, d in LIMBS.items():
            self.ratio[limb] = chain_len(self.tgt, d[self.kind]) / chain_len(self.src.sk, d['src'])
        self.g = fsm_map(spec['fsm']) if spec.get('fsm') else (lambda s: float(s))
        self.size_k = (SCALE_BODY if self.kind == 'body' else 1.0) / SRC_SCALE[spec['src']]
        self._w = {}

    def frame(self, fs):
        """a source script frame -> this build's (integer: FRAME / the animation frame)"""
        return int(round(self.g(fs)))

    def tworld(self, fr):
        fr = max(0, min(int(fr), self.o.frames - 1))
        if fr not in self._w:
            W = self.tgt.world(self.o, fr)
            self._w[fr] = {b[0]: w for b, w in zip(self.tgt.bones, W)}
        return self._w[fr]

    def tbone(self, sname):
        return sname if self.kind == 'body' else SRC2TICO.get(sname)

    def joint(self, tname):
        """(ACMD id, bone name) of the joint a target bone hangs from"""
        if self.kind == 'body':
            return STD_JTB.index(tname) + 1, tname
        n = tname
        while n not in TICO_JOINTS:
            n = self.tgt.bones[self.tgt.bones[self.tgt.by_name[n]][1]][0]
        return TICO_ID0 + TICO_JOINTS.index(n), n

    def place(self, bone_id, off, fs):
        """a source hit's point (its bone id, its offset) on source frame fs -> (target joint id, joint name, local
        offset, model point at the target's frame, the ratio used, the anchor)"""
        Ws = self.src.world(int(round(fs)))
        off = np.asarray(off, float)
        ft = self.frame(fs)
        Wt = self.tworld(ft)
        if bone_id > 0:
            sname = STD_JTB[bone_id - 1]
            local = off
        elif not (self.spec.get('flip') or self.spec.get('turn')):
            # a bone-0 hit of a move played as the source played it: it stays where the source has it, from the
            # fighter's place (Fox's up smash's low front hit), its offset x the body ratio
            r = self.ratio['body']
            lt = off * r
            return 0, 'TransN', lt, Wt['TransN'][:3, 3] + lt, r, 'bone 0'
        else:
            # a bone-0 hit: its offset is from the fighter's place, which a moving motion (move flag 0x4: Bayonetta's
            # forward tilt 2) carries along with TransN; anchored on the source bone nearest to it on that frame, so it
            # moves with the part of the body it covers (Captain Falcon's flipped kick, Highway Star's turned chop)
            off = off + Ws['TransN'][:3, 3]
            best = None
            for t, (sname, _Tm) in self.T.items():
                if sname in ('TransN', 'RotN', 'ThrowN') or sname not in Ws:
                    continue
                d = float(np.linalg.norm(Ws[sname][:3, 3] - off))
                if best is None or d < best[0]:
                    best = (d, sname)
            sname = best[1]
            W = Ws[sname]
            local = unit(W).T @ (off - W[:3, 3])
        tname = self.tbone(sname)
        Tm = self.T[tname][1]
        r = self.ratio[limb_of(sname)]
        lt = Tm.T @ local * r
        W = Wt[tname]
        p = W[:3, 3] + unit(W) @ lt
        jid, jname = self.joint(tname)
        J = Wt[jname]
        lj = unit(J).T @ (p - J[:3, 3])
        return jid, jname, lj, p, r, sname

    def hit(self, c, fs, notes):
        """a source hitbox command -> ours (Special_Hitbox / Extended_Special_Hitbox)"""
        import acmd
        names = syn(c)
        p = retuned(self.spec, dict(zip(names, c.params)))
        ext = 'X2' in p
        pts = [(p['X'], p['Y'], p['Z'])] + ([(p['X2'], p['Y2'], p['Z2'])] if ext else [])
        placed = [self.place(int(p['Bone']), q, fs) for q in pts]
        jid = placed[0][0]
        if ext and placed[1][0] != jid:       # both ends on the first end's joint
            J = self.tworld(self.frame(fs))[placed[0][1]]
            placed[1] = (jid, placed[0][1], unit(J).T @ (placed[1][3] - J[:3, 3])) + placed[1][3:]
        r = placed[0][4]
        out = [p[n] for n in names[:24]]
        out[2] = jid
        out[8] = round(float(p['Size']) * r * self.size_k, 3)
        out[9:12] = [round(float(v), 2) for v in placed[0][2]]
        ang = int(p['Angle'])
        if self.spec.get('flip') and ang < 360:
            out[4] = (360 - ang) % 360          # upside down: a spike sends up
        out[18] = max(0, int(p['ShieldDamage']))
        out[20] = SFX_SWAP.get(int(p['SFXType']), int(p['SFXType']))
        out[23] = TYPE_SWAP.get(int(p['Type']), int(p['Type']))
        tail = [p[n] for n in names[24:40]] if c.name.lower().startswith(('special', 'extended_special')) \
            else list(SPECIAL_TAIL)
        if self.spec.get('turn'):
            tail[10] = 4                        # FacingRestrict 4: launched the way he struck (behind Yuya)
        if ext:
            params = out + tail + [round(float(v), 2) for v in placed[1][2]]
            cmd = acmd.Command(acmd.BY_NAME['extended_special_hitbox'], params)
        else:
            cmd = acmd.Command(acmd.BY_NAME_SIZE[('special_hitbox', 42)], out + tail + [0])
        notes.append(dict(frame=self.frame(fs) + 1, src_frame=fs + 1, id=int(p['ID']), src_bone=int(p['Bone']),
                          anchor=placed[0][5], joint=placed[0][1], dmg=float(p['Damage']), angle=out[4],
                          kbg=int(p['KBG']), fkb=int(p['FKB']), bkb=int(p['BKB']), size_src=float(p['Size']),
                          size=out[8], ratio=round(r, 3), off=out[9:12], hitlag=float(p['Hitlag']),
                          sdi=float(p['SDI']), facing=tail[10], capsule=ext))
        return cmd


def retuned(spec, p):
    """a source hitbox's params with the move's `retune` (request 2026-12-19): {(field, source value): {field: new}}
    for each box whose field has that value. Up air (Falcon's down air): box 1, the sideways sourspot (361, BKB 40),
    takes box 0's 270 (90 flipped) / BKB 10; back air (DK's): 13 % KBG 97 -> 12 % KBG 92, 8 % KBG 100 -> 7 % KBG 95.
    tools/yuya_autocombo_acmd.py made the same change on the shipped game.bin"""
    for (field, val), new in spec.get('retune', {}).items():
        if float(p[field]) == float(val):
            p = dict(p, **new)
    return p


def src_script(sources, fighter, fname, name):
    import acmd
    f = acmd.ACMDFile.load(os.path.join(sources, fighter, 'script', 'animcmd', 'body', fname + '.bin'))
    return f.scripts.get(acmd.crc(name), [])


def flat(cmds, strict=True):
    """[(frame, cmd)] of a script whose blocks hold no timing (tools/yuya_fx.py segments); strict False: a script with
    timing in a block read straight through, its block commands left out (an effect script's ground / air branch)"""
    import acmd
    import yuya_fx as FX
    segs = FX.segments(cmds)
    if segs is not None:
        return [(f, c) for f, cs in segs for c in cs]
    assert not strict, 'timing inside a block'
    out, at = [], 0.0
    for c in cmds:
        if c.name == 'FRAME':
            at = max(at, float(c.params[0]))
        elif c.name == 'WAIT':
            at += float(c.params[0])
        elif c.ident != acmd.END and c.ident not in FX.BLOCKS and c.name not in ('Float_Compare', 'IS_FLAG'):
            out.append((at, c))
    return out


def to_script(items):
    """[(frame, cmd)] -> a FRAME-ordered script"""
    import acmd
    import yuya_fx as FX
    by = {}
    for f, c in items:
        by.setdefault(int(f), []).append(c)
    return FX.merge([(float(f), cs) for f, cs in sorted(by.items())], [])[:-1] + [acmd.Command(acmd.END)]


def keep_flag(mv, v):
    """the landing-lag flag on an aerial, the charge flag on a smash; every other flag is the source's own (jab /
    combo follow-ups, Bayonetta's bullet arts)"""
    return (v == 0x2100000D and bool(mv.spec.get('landing'))) or (v == 0x2100001B and 'usmash' in mv.key)


def game_items(mv, cmds, notes, keep_flags=True):
    """the source game script's hits / removals / kept flags at this build's frames; [(frame, cmd)], dropped"""
    import acmd
    hits, other, dropped = [], [], []
    for f, c in flat(cmds):
        n = c.name.lower()
        g = mv.frame(f)
        if n in HIT_NAMES:
            hits.append((g, mv.hit(c, f, notes)))
        elif n in ('remove_all_hitboxes', 'remove_hitbox', 'set_weight_hitbox'):
            hits.append((g, c))
        elif n in ('on_flag', 'off_flag') and keep_flag(mv, int(c.params[0])):
            other.append((g, c))
        elif n in ('set_bone_intangibility', 'undo_bone_collision') and mv.kind == 'body':
            hits.append((g, c))
        elif c.ident != acmd.END:
            dropped.append('%s@%g' % (c.name, f))
    return hits, (other if keep_flags else []), dropped


def effect_items(mv, cmds):
    """the source's common effects (bank 0x100, no swing line / impact) on our bones, at our frames"""
    out, dropped = [], []
    for f, c in flat(cmds, strict=False):
        names = syn(c)
        if 'Graphic' in names or 'GraphicWork' in names:
            gid = int(c.params[0])
            if gid >> 16 != 0x100 or gid in (LINE, IMPACT) or (mv.kind == 'tico' and gid in GROUND_FX):
                dropped.append('%s 0x%X@%g' % (c.name, gid, f))
                continue
            if c.name == 'Terminate_Graphic_Effect':
                out.append((mv.frame(f), c))
                continue
            bi = names.index('Bone')
            b = int(c.params[bi])
            params = list(c.params)
            if b > 0:
                jid, _j, lj, _p, _r, _a = mv.place(b, [float(c.params[bi + 1 + i]) for i in range(3)], f)
                params[bi] = jid
                params[bi + 1:bi + 4] = [round(float(v), 2) for v in lj]
            else:
                params[bi + 1:bi + 4] = [round(float(v) * mv.k, 2) for v in c.params[bi + 1:bi + 4]]
            out.append((mv.frame(f), type(c)(c.ident, params)))
        elif c.name not in ('LAST_EFFECT_SET_RATE',):
            dropped.append('%s@%g' % (c.name, f))
    return out, dropped


def hit_polls(mv, game, ink):
    """Yuya's hit effect on every live frame of each window (tools/yuya_fx.py hit_poll): at the window's strongest
    box, where it is on that frame"""
    import yuya_fx as FX
    items = []
    for f0, f1, boxes in FX.flat_windows(game):
        lvl = FX.window_level(boxes)
        top = max(boxes, key=lambda b: float(b.params[3]))
        jid = int(top.params[2])
        jname = 'TransN' if jid == 0 else STD_JTB[jid - 1] if mv.kind == 'body' else TICO_JOINTS[jid - TICO_ID0]
        off = np.array([float(x) for x in top.params[9:12]])
        items.append((int(f0), [cmdn('SET_FLOAT', 0.0, FX.VAR_HIT)]))
        for g in range(int(f0) + 1, int(min(f1, f0 + FX.HIT_POLL_MAX)) + 2):
            Wg = mv.tworld(g)
            W = Wg[jname]
            # (a bone-0 effect is placed from the fighter's place: a moving motion's TransN travel is his, not the
            # model's)
            p = off if jid == 0 else W[:3, 3] + unit(W) @ off - Wg['TransN'][:3, 3]
            items.append((g, FX.hit_poll(lvl, p, ink=ink)))
    return [(f, c) for f, cs in items for c in cs]


def expr_items(mv, cmds):
    out = []
    for f, c in flat(cmds, strict=False):
        if c.name in EXPR_KEEP:
            out.append((mv.frame(f), c))
    return out


def build_scripts(a, log=print):
    """the borrowed moves' game / effect / sound / expression scripts; body motion.mtable + 3 (0x267 - 0x269)"""
    import acmd
    import yuya_chain_acmd as CH
    import yuya_autocombo_acmd as AC
    tgts = {'body': Skel(os.path.join(a.model, 'body', 'model.vbn')),
            'tico': Skel(os.path.join(a.model, 'tico', 'model.vbn'))}
    pacs = {k: dict(omo.pac_read(os.path.join(a.motion, k, 'main.pac'))) for k in ('body', 'tico')}
    files = {}
    for kind, sub in (('body', 'body'), ('tico', os.path.join('weapon', 'tico'))):
        for fn in ('game', 'effect', 'sound', 'expression'):
            path = os.path.join(a.animcmd, sub, fn + '.bin')
            if os.path.exists(path):
                files[(kind, fn)] = acmd.ACMDFile.load(path)
    report = {}
    for key, spec in MOVES.items():
        if not spec.get('script'):
            continue
        mv = Mover(key, spec, a, tgts, pacs)
        kind = spec['kind']
        notes = []
        game, flags, dropped = game_items(mv, src_script(a.sources, spec['src'], 'game', spec['script']), notes)
        g_cmds = to_script(game + (flags if kind == 'body' else []))
        if spec['our'] in CH.SCRIPTS and not spec.get('landing'):
            # (the chain's knockback test: tilts and smashes; Highway Star's back air plays Luma's attacks4hi, an
            # aerial now: no chain)
            g_cmds = CH.prologue(CH.BODY_VAR if kind == 'body' else CH.TICO_VAR) + g_cmds
            if kind == 'body' and spec['our'] in AC.STUN_SCRIPTS:
                AC.stun(g_cmds)             # the autocombo's hitstun after the hits (tools/yuya_autocombo_acmd.py)
        files[(kind, 'game')].scripts[acmd.crc(spec['our'])] = g_cmds
        eff, edrop = effect_items(mv, src_script(a.sources, spec['src'], 'effect', spec['script']))
        polls = hit_polls(mv, g_cmds, ink=kind == 'body')
        files[(kind, 'effect')].scripts[acmd.crc(spec['our'])] = to_script(eff + polls)
        snd = [(mv.frame(f), cmdn('Stop_Sound_Effect', -s) if s < 0 else cmdn('Sound_Effect', s))
               for f, s in SOUNDS[key]]
        expr = expr_items(mv, src_script(a.sources, spec['src'], 'expression', spec['script']))
        if kind == 'body':
            files[('body', 'sound')].scripts[acmd.crc(spec['our'])] = to_script(snd)
            files[('body', 'expression')].scripts[acmd.crc(spec['our'])] = to_script(expr)
        else:
            # Highway Star: no sound of his own (his Luma swing taken out); Yuya's StandOn script beside it carries the
            # move's flags (landing lag, charge frame), the swing sound and the rumble
            files[('tico', 'sound')].scripts[acmd.crc(spec['our'])] = [acmd.Command(acmd.END)]
            sname = spec['body'][3:].lower()
            files[('body', 'game')].scripts[acmd.crc(sname)] = to_script(flags)
            files[('body', 'effect')].scripts[acmd.crc(sname)] = [acmd.Command(acmd.END)]
            files[('body', 'sound')].scripts[acmd.crc(sname)] = to_script(snd)
            files[('body', 'expression')].scripts[acmd.crc(sname)] = to_script(expr)
        report[key] = dict(source='%s %s' % (spec['src'], spec['script']), ours=spec['our'], kind=kind,
                           k=round(mv.k, 3), ratios={n: round(v, 3) for n, v in mv.ratio.items()},
                           size_k=round(mv.size_k, 3), hits=notes, flags=[(f + 1, str(c)) for f, c in flags],
                           dropped=dropped + edrop, effects=[(f + 1, str(c)) for f, c in eff],
                           sounds=[(f + 1, str(c)) for f, c in snd])
        log('%-12s %-5s %-12s <- %-9s %-12s %d hits, flags %s; dropped %s' % (
            key, kind, spec['our'], spec['src'], spec['script'], len(notes),
            ', '.join('%d %s' % (f + 1, c.name) for f, c in flags) or '-', ', '.join(dropped + edrop) or '-'))
    for (kind, fn), f in files.items():
        sub = 'body' if kind == 'body' else os.path.join('weapon', 'tico')
        os.makedirs(os.path.join(a.out, sub), exist_ok=True)
        f.save(os.path.join(a.out, sub, fn + '.bin'))
    mt = open(os.path.join(a.animcmd, 'body', 'motion.mtable'), 'rb').read()
    assert len(mt) // 4 == 0x267, 'body motion.mtable: %d entries, not 0x267' % (len(mt) // 4)
    mt += b''.join(struct.pack('>I', acmd.crc(n[3:].lower())) for n in NEW_BODY)
    open(os.path.join(a.out, 'body', 'motion.mtable'), 'wb').write(mt)
    json.dump(report, open(os.path.join(a.out, 'borrow_scripts.json'), 'w'), indent=1, default=str)
    return report



# ---------------------------------------------------------------- vl group 1
VL_COUNT0, VL_COUNT = 0x267, 0x26A
VL_COPY = {0x267: 0x5C, 0x268: 0x63, 0x269: 0x6A}       # a new row starts as its Stand-off slot's


def vl_rows():
    """{motion: (blend, cancel)} the borrowed moves set in vl group 1 (bytes 1 and 2): the source's cancel (motion_list:
    their vl group 1 byte 2), Bayonetta's on this build's frames (her frame durations baked: 52 -> 40); the holds and
    landings 0 (the source's: the whole motion); blend 4 on the two tilts that are a combo's second hit (the source's
    0: it starts from hit 1's last pose, here from his idle)"""
    out = {}
    for key, spec in MOVES.items():
        c = spec.get('cancel', 0)
        if c and spec.get('fsm'):
            c = int(round(fsm_map(spec['fsm'])(c)))
        out[spec['vl']] = (spec.get('blend', 0), c)
    return out


def build_vl(a, log=print):
    import fighter_param_vl as V
    vf = V.load(a.vl_in, 'rosetta')
    n0 = len(vf.members[0].entries)
    assert n0 in (VL_COUNT0, VL_COUNT), 'vl group 1: 0x%X entries' % n0
    V.set_count(vf, 'm0', VL_COUNT)

    def byte(i, k, v=None):
        (_p, tt), = V.find(vf, 'm0[%d].%d' % (i, k), '0', {})
        if v is not None:
            tt.set(v)
        return tt.value
    if n0 == VL_COUNT0:
        for i, base in VL_COPY.items():
            for k in range(6):
                byte(i, k, byte(base, k))
    rows = {}
    for m, (blend, cancel) in sorted(vl_rows().items()):
        was = (byte(m, 1), byte(m, 2))
        byte(m, 1, blend)
        byte(m, 2, cancel)
        rows[m] = (was, (blend, cancel))
        log('vl group 1 [0x%03X] blend %d -> %d, cancel %d -> %d' % (m, was[0], blend, was[1], cancel))
    open(a.vl_out, 'wb').write(vf.build())
    return rows


# ---------------------------------------------------------------- previews
# Highway Star's place beside Yuya in model units (tico.c: the preset (40, 50, 10) with the depth folded into forward
# distance, x 0.1; his and Yuya's scale 1.15 apply to both); per move where tico.c places him otherwise
HS_PLACE = {'default': (math.hypot(40.0, 50.0) * 0.1, 1.0)}


def hs_place(key):
    return HS_PLACE.get(MOVES[key].get('place', 'default'), HS_PLACE['default'])


def stick(img_size, view, pts_lines, colour=(240, 200, 90)):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (img_size, img_size), (46, 48, 58))
    d = ImageDraw.Draw(im)
    cx, cy, span = view

    def px(p):
        return (((p[2] - cx) / span + 0.5) * img_size, (0.5 - (p[1] - cy) / span) * img_size)
    for a, b in pts_lines:
        d.line([px(a), px(b)], fill=colour, width=3)
    return np.asarray(im)


def hit_circles(img, view, circles, size):
    """circles [(model point, radius, colour)] drawn side on (z right, y up)"""
    from PIL import Image, ImageDraw
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    cx, cy, span = view
    for p, r, col in circles:
        x, y = ((p[2] - cx) / span + 0.5) * size, (0.5 - (p[1] - cy) / span) * size
        rr = r / span * size
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col, width=2)
    return np.asarray(im)


def preview(a, log=print):
    """a sheet per move: the source fighter's skeleton (stick, side on) above Yuya / Highway Star at the same frames,
    the hitboxes of this build's game scripts circled (red Yuya's, magenta Highway Star's) where they are live"""
    import nud_preview as NP
    from PIL import Image
    tgts = {'body': Skel(os.path.join(a.model, 'body', 'model.vbn')),
            'tico': Skel(os.path.join(a.model, 'tico', 'model.vbn'))}
    models = {k: NP.load(os.path.join(a.model, k)) for k in ('body', 'tico')}
    pacs = {k: dict(omo.pac_read(os.path.join(a.motion, k, 'main.pac'))) for k in ('body', 'tico')}
    games = {}
    if a.animcmd:
        import acmd
        games = {'body': acmd.ACMDFile.load(os.path.join(a.animcmd, 'body', 'game.bin')),
                 'tico': acmd.ACMDFile.load(os.path.join(a.animcmd, 'weapon', 'tico', 'game.bin'))}
    os.makedirs(a.out, exist_ok=True)
    size = a.size
    only = a.only.split(',') if a.only else None
    for key, spec in MOVES.items():
        if only and key not in only:
            continue
        kind = spec['kind']
        prefix = BODY_PREFIX if kind == 'body' else TICO_PREFIX
        o = omo.Omo(pacs[kind][prefix + spec['slot'] + '.omo'])
        src = Source(a.sources, spec['src'], spec['motion'])
        n = o.frames
        keys = sorted(set(int(round(x)) for x in np.linspace(0, n - 1, a.frames)) | set(PREVIEW_AT.get(key, ())))
        g = fsm_map(spec['fsm']) if spec.get('fsm') else (lambda s: s)
        src_of = [float(np.interp(x, [g(s) for s in range(src.frames)], list(range(src.frames)))) for x in range(n)]
        live = live_boxes(games, spec, key)
        row_src, row_ours = [], []
        dz = hs_place(key)
        for fr in keys:
            W = src.world(int(round(src_of[min(fr, n - 1)])))
            lines = [(W[b[0]][:3, 3], W[src.sk.bones[b[1]][0]][:3, 3]) for b in src.sk.bones
                     if b[1] >= 0 and b[0] in STICK and src.sk.bones[b[1]][0] in STICK]
            posed = []
            circles = []
            if kind == 'tico':
                bo = omo.Omo(pacs['body'][BODY_PREFIX + spec['body'] + '.omo'])
                posed += NP.pose(*models['body'], bo, min(fr, bo.frames - 1))
                hp = NP.pose(*models['tico'], o, fr)
                fwd = dz[0] * behind_side(spec, fr)
                for it in hp:
                    it['pos'] = it['pos'] + np.array([0.0, dz[1], fwd])
                posed += hp
                off = np.array([0.0, dz[1], fwd])
            else:
                posed += NP.pose(*models['body'], o, fr)
                bo = None
                off = np.zeros(3)
            for (f0, f1, boxes) in live:
                if f0 <= fr < f1:           # FRAME(f0) is live from the animation's frame f0 (game frame f0 + 1)
                    W2 = tgts[kind].world(o, fr)
                    for bone, pts, r in boxes:
                        for q in pts:
                            if bone is None:        # bone 0: from his place, which TransN's travel moves
                                p = W2[tgts[kind].by_name['TransN']][:3, 3] + q
                            else:
                                M = W2[tgts[kind].by_name[bone]]
                                p = M[:3, 3] + unit(M) @ q
                            circles.append((p + off, r, (255, 60, 60) if kind == 'body' else (255, 60, 255)))
            view = VIEW.get(kind if kind == 'body' else 'pair')
            img = NP.draw(posed, size, view, yaw=90)
            img = hit_circles(img, view, circles, size)
            row_ours.append(NP.label(img, '%s %d' % (spec['slot'], fr + 1)))
            sv = (0.0, view[1] / max(src.sk.hip_height() / tgts[kind].hip_height(), 1e-3) * 0 + 10.0 / (
                tgts[kind].hip_height() / src.sk.hip_height()), view[2] / (tgts[kind].hip_height() / src.sk.hip_height()))
            row_src.append(NP.label(stick(size, sv, lines), '%s %s %.1f' % (spec['src'], spec['motion'],
                                                                              src_of[min(fr, n - 1)] + 1)))
        sheet = np.vstack([np.hstack(row_src), np.hstack(row_ours)])
        path = os.path.join(a.out, key + '.png')
        Image.fromarray(sheet).save(path)
        log('%s: %s (frames %s)' % (key, path, ', '.join(str(k + 1) for k in keys)))


STICK = ('TransN', 'HipN', 'LLegJ', 'LKneeJ', 'LFootJ', 'LToeN', 'RLegJ', 'RKneeJ', 'RFootJ', 'RToeN', 'WaistN', 'BustN',
         'NeckN', 'HeadN', 'LShoulderN', 'LShoulderJ', 'LArmJ', 'LHandN', 'RShoulderN', 'RShoulderJ', 'RArmJ', 'RHandN')
VIEW = {'body': (2.0, 11.0, 34.0), 'pair': (4.0, 12.0, 40.0)}
# frames every sheet shows besides its even spread: the first live hitbox frame (the animation's, FRAME n)
PREVIEW_AT = {'body_utilt': (11,), 'body_ftilt': (1,), 'body_usmash': (8, 10), 'body_bair': (7, 9), 'body_uair': (16,),
              'tico_utilt': (9,), 'tico_usmash': (21,), 'tico_bair': (3, 14), 'tico_uair': (6,)}


def behind_side(spec, f):
    """Highway Star's distance in front x this on Yuya's frame f (tico.c yy_bair_side): 1 -> -1 -> 1 as his turn"""
    if not spec.get('behind'):
        return 1.0
    f0, f1, f2, f3 = spec['behind']
    if f <= f0:
        return 1.0
    if f < f1:
        return 1.0 - 2.0 * smooth((f - f0) / float(f1 - f0))
    if f <= f2:
        return -1.0
    if f < f3:
        return -1.0 + 2.0 * smooth((f - f2) / float(f3 - f2))
    return 1.0


def live_boxes(games, spec, key):
    """[(first live frame, last, [(bone index, [local points], radius in model units)])] of this build's game script
    (radius: Yuya's script sizes are world (x his 1.15 already), Highway Star's x his posture scale in game)"""
    if not games or not spec.get('our'):
        return []
    import acmd
    import yuya_fx as FX
    kind = spec['kind']
    tgt_names = STD_JTB if kind == 'body' else TICO_JOINTS
    first = 1 if kind == 'body' else TICO_ID0
    out = []
    for f0, f1, boxes in FX.flat_windows(games[kind].scripts.get(acmd.crc(spec['our']), [])) or []:
        rows = []
        for b in boxes:
            names = syn(b)
            p = dict(zip(names, b.params))
            jid = int(p['Bone'])
            bone = tgt_names[jid - first] if jid >= first else None
            pts = [np.array([float(p['X']), float(p['Y']), float(p['Z'])])]
            if 'X2' in p:
                pts.append(np.array([float(p['X2']), float(p['Y2']), float(p['Z2'])]))
            r = float(p['Size']) / (SCALE_BODY if kind == 'body' else 1.0)
            rows.append((bone, pts, r))
        out.append((f0, f1, rows))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('motions')
    for x in ('sources', 'body_vbn', 'tico_vbn', 'body_pac', 'tico_pac', 'out'):
        m.add_argument(x)
    m.add_argument('--only')
    p = sub.add_parser('preview')
    for x in ('sources', 'model', 'motion', 'out'):
        p.add_argument(x)
    p.add_argument('--animcmd')
    p.add_argument('--only')
    p.add_argument('--frames', type=int, default=7)
    p.add_argument('--size', type=int, default=220)
    sc = sub.add_parser('scripts')
    for x in ('sources', 'model', 'motion', 'animcmd', 'out'):
        sc.add_argument(x)
    v = sub.add_parser('vl')
    v.add_argument('vl_in')
    v.add_argument('vl_out')
    a = ap.parse_args()
    if a.cmd == 'vl':
        build_vl(a)
    elif a.cmd == 'motions':
        build_motions(a)
    elif a.cmd == 'scripts':
        build_scripts(a)
    elif a.cmd == 'preview':
        preview(a)


if __name__ == '__main__':
    main()
