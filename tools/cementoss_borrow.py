#!/usr/bin/env python3
"""Cementoss v3.0: nine normals borrowed from other fighters (the user), their Smash 4 animations retargeted onto his
skeleton (fighters/cementoss/README.md "v3.0").

  python3 -I tools/cementoss_borrow.py motions SRC MARIO SOURCES PAC_IN PAC_OUT [--only KEY,...] [--json OUT.json]

SRC      his rip's Ch101 folder (the skeleton is built from it as tools/cementoss_build.py does: ue4_fighter.Skeleton)
MARIO    Mario's vanilla fighter folder (the base: his bind frames are Mario's turned onto his limbs)
SOURCES  a folder of the sources' vanilla files: <fighter>/model/body/c00/model.vbn, <fighter>/motion/body/main.pac
         (ness, sonic, murabito, peach, ganon, roy, koopa, donkey) and gaogaen/ (Ultimate's Incineroar, the user's
         gaogaen.zip: model/body/c00/model.nusktb, motion/body/c00/e01throwb.nuanmb; Bowser's vbn for its skeleton,
         as the port: koopa profile)
PAC_IN   his body/main.pac (v2.5's); PAC_OUT gets it with the borrowed motions in their slots

The retarget (Smash to Smash). His motions from Mario's are Mario's world rotations on his bones (ue4_fighter
retarget_frames): his bone frames are Mario's turned onto his limbs, so a limb points where Mario's does. A source
fighter's bind pose isn't Mario's, so each standard bone's world rotation is first made "Mario's at that moment":
  W_mario(t) = W_src(t) . inv(R_src_bind) . B . R_mario_bind
B the smallest turn taking Mario's bind direction of the bone (to its child: the config's "dirs") onto the source's:
the limb then points where the source's points, twisting as the source's twists away from its own bind. The rest is
retarget_frames' (positions from his bone lengths; TransN / RotN / HipN / ThrowN's places about TransN x the ratio of
his hip height to the source's). Fingers the source shares by name take its turn the same way; the rest keep their
bind about their parent.

Per motion (MOVES): the source motion, a re-timing (Ganondorf's down tilt: its wind-up to the first hit at 70 % of its
frames), his flips taken out (Sonic's up air as his down air: the body turned back about the side axis through the
hip as Sonic turns over, so his head stays up and the legs chop down), ThrowN kept from his own motion (the pummels: the held fighter stays where his grab holds it).
"""
import argparse
import json
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402
import ue4_fighter as U  # noqa: E402

PREFIX = 'FitMarioBodyMain'
# slot file (his main.pac, Mario's names) -> spec
MOVES = {
    'C05AttackAirHi': dict(src='ness', motion='C05AttackAirHi'),
    'C05LandingAirHi': dict(src='ness', motion='C05LandingAirHi'),
    # Sonic's up air flips him over forward (pitch 43 -> 196 by frame 4), kicks upside down, and flips on round to
    # upright (frames 34 - 48): the flips taken out (flip: the two turns' frames), so his head stays up and the legs
    # chop down; the first and last frames are Sonic's own (upright: the jump before, the fall after)
    'C05AttackAirLw': dict(src='sonic', motion='C05AttackAirHi', flip=((0, 4), (34, 48))),
    'C05LandingAirLw': dict(src='sonic', motion='C05LandingAirHi'),
    'C05AttackAirN': dict(src='murabito', motion='C05AttackAirN'),
    'C05LandingAirN': dict(src='murabito', motion='C05LandingAirN'),
    'E00CatchAttack': dict(src='peach', motion='C00Attack11', throwN='E00CatchWait'),
    # the second pummel: the unused angled-down forward tilt's slot (motion kind 0x5B: he has no forward tilt, so
    # nothing plays it; its file name is the executable's for that slot)
    'C01AttackS3Lw': dict(src='peach', motion='C00Attack12', throwN='E00CatchWait'),
    'C02AttackLw3': dict(src='ganon', motion='C02AttackLw3', squeeze=(10, 0.7)),
    'E01ThrowF': dict(src='roy', motion='E01ThrowF'),
    'E01ThrowLw': dict(src='koopa', motion='E01ThrowLw'),
    'E01ThrowHi': dict(src='donkey', motion='E01ThrowHi'),
    'E01ThrowB': dict(src='gaogaen', motion='e01throwb'),
}


def our_skeleton(src, mario):
    import cementoss_build as B
    base = os.path.join(mario, 'model', 'body', 'c00')
    sk = U.Skeleton(U.Psk(B.psk_of(src, 'Default')), os.path.join(base, 'model.vbn'),
                    open(os.path.join(base, 'model.jtb'), 'rb').read(), B.config())
    bb = sk.base_bones
    sk.base_local = [np.linalg.inv(sk.base_world[p]) @ sk.base_world[i] if 0 <= p < len(bb) else sk.base_world[i]
                     for i, (_n, p, _h) in enumerate(bb)]
    return sk


def unit(m):
    """the rotation of a world matrix's 3x3 (polar: a squashed / stretched parent's shear left out; Sonic's landing
    squashes his bust to x0.27 and his hand x2, Incineroar stretches his limbs up to x1.45, Ultimate's way)"""
    u, _s, vt = np.linalg.svd(m)
    r = u @ vt
    if np.linalg.det(r) < 0:
        u[:, -1] *= -1
        r = u @ vt
    return r


# ---------------------------------------------------------------- sources: bind and per-frame world, by bone name
class SmashSource:
    def __init__(self, vbn, pac, motion):
        bones, bind = U.base_bind(vbn)
        self.bones = bones
        self.bind = {n: np.array(m) for (n, _p, _h), m in zip(bones, bind)}
        self.local0 = [np.linalg.inv(bind[p]) @ bind[i] if 0 <= p < len(bones) else np.array(bind[i])
                       for i, (_n, p, _h) in enumerate(bones)]
        ents = dict(omo.pac_read(pac))
        name = [n for n in ents if n.endswith(motion + '.omo') and 'BodyMain' in n]
        assert len(name) == 1, (motion, name)
        self.o = omo.Omo(ents[name[0]])
        self.frames = self.o.frames

    def world(self, fr):
        W = []
        for i, (_n, p, h) in enumerate(self.bones):
            s = self.o.sample(h, fr)
            if s is None:
                m = self.local0[i]
            else:
                m = np.eye(4)
                m[:3, :3] = U.qmat(np.array(s[1])) * np.array(s[2])
                m[:3, 3] = s[0]
            W.append(m if not 0 <= p < len(self.bones) else W[p] @ m)
        return {n: w for (n, _p, _h), w in zip(self.bones, W)}


class UltimateSource:
    """an Ultimate motion on the port's skeleton (tools/ultimate_fighter.py Skeleton with the base's vbn: the standard
    bones by their Smash 4 names), as the port plays it"""

    def __init__(self, model_dir, base_vbn, nuanmb):
        import ssbh_data_py as s
        import ultimate_fighter as UF
        sk = UF.Skeleton(s.skel_data.read_skel(os.path.join(model_dir, 'model.nusktb')), UF.read_vbn(base_vbn))
        self.sk = sk
        bw = sk.world()
        self.bind = {b[0]: w for b, w in zip(sk.bones, bw)}
        anim = s.anim_data.read_anim(nuanmb)
        self.frames = int(round(anim.final_frame_index)) + 1
        tracks, _vis = UF.ult_tracks(anim, self.frames)
        self.locs = UF.pose(sk, tracks, self.frames, UF.helper_constraints(model_dir))

    def world(self, fr):
        W = []
        for i, b in enumerate(self.sk.bones):
            m = np.array(self.locs[i][fr])
            W.append(m if b[1] < 0 else W[b[1]] @ m)
        return {b[0]: w for b, w in zip(self.sk.bones, W)}


def source(sources, spec):
    if spec['src'] == 'gaogaen':
        g = os.path.join(sources, 'gaogaen')
        return UltimateSource(os.path.join(g, 'model', 'body', 'c00'),
                              os.path.join(sources, 'koopa', 'model', 'body', 'c00', 'model.vbn'),
                              os.path.join(g, 'motion', 'body', 'c00', spec['motion'] + '.nuanmb'))
    d = os.path.join(sources, spec['src'])
    return SmashSource(os.path.join(d, 'model', 'body', 'c00', 'model.vbn'), os.path.join(d, 'motion', 'body', 'main.pac'),
                       spec['motion'])


# ---------------------------------------------------------------- the retarget
def hip_height(bind):
    return float(bind['HipN'][1, 3] - bind['TransN'][1, 3])


def turns(sk, src):
    """per Mario bone name the source shares: inv(R_src_bind) . B . R_mario_bind (W_mario = W_src . this)"""
    cfg = sk.cfg
    mw = {n: m for (n, _p, _h), m in zip(sk.base_bones, sk.base_world)}
    out = {}
    for n, m in mw.items():
        if n not in src.bind:
            continue
        rm, rf = unit(m[:3, :3]), unit(src.bind[n][:3, :3])
        b = np.eye(3)
        d = cfg['dirs'].get(n)
        kid = d[0] if d else None
        if kid is None:
            kids = [c for c, p, _h in sk.base_bones if 0 <= p < len(sk.base_bones) and sk.base_bones[p][0] == n]
            kid = kids[0] if len(kids) == 1 else None
        if kid and kid in mw and kid in src.bind:
            dm = mw[kid][:3, 3] - m[:3, 3]
            ds = src.bind[kid][:3, 3] - src.bind[n][:3, 3]
            if np.linalg.norm(dm) > 1e-4 and np.linalg.norm(ds) > 1e-4:
                b = U.align(dm, ds)
        out[n] = rf.T @ b @ rm
    return out


def retarget(sk, src, k):
    """the source motion on his skeleton: [(R list, P list)] per frame (retarget_frames' rules, the source's world
    rotations made Mario's first)"""
    T = turns(sk, src)
    fingers = sk.cfg.get('fingers', {})
    rev_f = {u: b for b, u in fingers.items() if not b.startswith('_')}
    spine = sk.cfg.get('spine_blend', {})
    out = []
    for fr in range(src.frames):
        Ws = src.world(fr)
        W = {}
        for n, t in T.items():
            if n in Ws:
                m = np.eye(4)
                m[:3, :3] = unit(Ws[n][:3, :3]) @ t
                m[:3, 3] = Ws[n][:3, 3]
                W[n] = m
        R, P = [None] * len(sk.bones), [None] * len(sk.bones)
        t0 = W['TransN'][:3, 3] * k
        for i, (name, parent, _h, s) in enumerate(sk.bones):
            bn = name if name in sk.std else rev_f.get(s)
            if name in ('TransN', 'RotN', 'HipN') or (name in sk.std and s is None and bn in W):
                R[i] = W[name][:3, :3]
                P[i] = t0 + (W[name][:3, 3] - W['TransN'][:3, 3]) * k
                continue
            if bn is not None and bn in W:
                R[i] = W[bn][:3, :3]
            pr, pp = R[parent], P[parent]
            P[i] = pp + pr @ (sk.R[parent].T @ (sk.P[i] - sk.P[parent]))
            if R[i] is None:
                R[i] = pr @ (sk.R[parent].T @ sk.R[i])
        for n, (lo, hi, t) in spine.items():
            if n in sk.by_name:
                i, a_, b_ = sk.by_name[n], sk.by_name[lo], sk.by_name[hi]
                ra = R[a_] @ (sk.R[a_].T @ sk.R[i])
                rb = R[b_] @ (sk.R[b_].T @ sk.R[i])
                R[i] = U.qmat(U.slerp(U.mat2q(ra), U.mat2q(rb), t))
        out.append((R, P))
    return out


def our_frames(sk, data):
    """one of his own motions (OMO bytes, his bones) as world (R, P) per frame"""
    o = omo.Omo(data)
    out = []
    for fr in range(o.frames):
        R, P = [], []
        for i, (name, parent, h, _s) in enumerate(sk.bones):
            smp = o.sample(h, fr)
            m = np.eye(4)
            if smp is None:
                m[:3, :3] = sk.R[i] if parent < 0 else sk.R[parent].T @ sk.R[i]
                m[:3, 3] = sk.P[i] if parent < 0 else sk.R[parent].T @ (sk.P[i] - sk.P[parent])
            else:
                m[:3, :3] = U.qmat(np.array(smp[1]))
                m[:3, 3] = smp[0]
            if parent >= 0:
                pr = R[parent]
                R.append(pr @ m[:3, :3])
                P.append(P[parent] + pr @ m[:3, 3])
            else:
                R.append(m[:3, :3])
                P.append(m[:3, 3])
        out.append((R, P))
    return out


def squeeze(frames, at, share):
    """frames 0 .. at played in round(at x share) frames, the rest as they were (the wind-up faster, the swing the
    source's): returns (frames, the new frame of `at`)"""
    na = int(round(at * share))
    out = [U.sample_at(frames, j * at / float(na)) for j in range(na)]
    return out + frames[at:], na


def pitch_x(deg):
    a = math.radians(deg)
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def torso_pitch(sk, frames):
    """the torso's pitch per frame (HipN -> NeckN from up, degrees, + toward his front), unwrapped"""
    h, n = sk.by_name['HipN'], sk.by_name['NeckN']
    out = []
    for _R, P in frames:
        d = np.asarray(P[n]) - np.asarray(P[h])
        a = math.degrees(math.atan2(d[2], d[1]))
        if out:
            a += 360.0 * round((out[-1] - a) / 360.0)
        out.append(a)
    return out


def unflip(sk, frames, flip):
    """the source's two half turns (frames a0 - a1, b0 - b1: its torso pitch going on by about 180 each) taken out:
    every bone but TransN turned back about the side (X) axis through HipN by F(t), F following the torso's pitch from
    0 to 180 over the first turn and from 180 to 360 over the second (360 = none); the pose's own lean stays"""
    (a0, a1), (b0, b1) = flip
    ph = torso_pitch(sk, frames)
    hi, ti = sk.by_name['HipN'], sk.by_name['TransN']
    out, F = [], []
    for f, (R, P) in enumerate(frames):
        if f <= a0:
            v = 0.0
        elif f < a1:
            v = 180.0 * (ph[f] - ph[a0]) / (ph[a1] - ph[a0])
        elif f <= b0:
            v = 180.0
        elif f < b1:
            v = 180.0 + 180.0 * (ph[f] - ph[b0]) / (ph[b1] - ph[b0])
        else:
            v = 360.0
        F.append(v)
        q = pitch_x(-v if ph[a1] > ph[a0] else v)
        c = np.asarray(P[hi])
        out.append(([r if i == ti else q @ r for i, r in enumerate(R)],
                    [p if i == ti else c + q @ (np.asarray(p) - c) for i, p in enumerate(P)]))
    return out, F


def build(sk, sources, spec, mine=None):
    """the spec's frames on his skeleton + facts (frame counts, ratio, the pivot)"""
    src = source(sources, spec)
    ours_h = float(sk.P[sk.by_name['HipN']][1] - sk.P[sk.by_name['TransN']][1])
    k = ours_h / hip_height(src.bind)
    frames = retarget(sk, src, k)
    info = dict(source=spec['src'], motion=spec['motion'], frames_src=src.frames, k=round(k, 4))
    if spec.get('squeeze'):
        at, share = spec['squeeze']
        frames, na = squeeze(frames, at, share)
        info['squeeze'] = [at, na]
    if spec.get('flip'):
        before = torso_pitch(sk, frames)
        frames, F = unflip(sk, frames, spec['flip'])
        info['flip'] = [round(v) for v in F]
        info['pitch_src'] = [round(v) for v in before]
        info['pitch'] = [round(v) for v in torso_pitch(sk, frames)]
    if spec.get('throwN') and mine is not None:
        held = our_frames(sk, mine[spec['throwN']])
        ti = sk.by_name['ThrowN']
        frames = [(R[:ti] + [held[min(f, len(held) - 1)][0][ti]] + R[ti + 1:],
                   P[:ti] + [held[min(f, len(held) - 1)][1][ti]] + P[ti + 1:]) for f, (R, P) in enumerate(frames)]
        info['throwN'] = spec['throwN']
    info['frames'] = len(frames)
    return frames, info


def motions(a):
    sk = our_skeleton(a.src, a.mario)
    main = omo.pac_read(a.pac_in)
    mine = {n[len(PREFIX):-4]: d for n, d in main}
    only = a.only.split(',') if a.only else None
    report = {}
    new = {}
    for key, spec in MOVES.items():
        if only and key not in only:
            continue
        frames, info = build(sk, a.sources, spec, mine)
        head = omo.Omo(mine[key]).head
        new[PREFIX + key + '.omo'] = U.omo_bytes(head, sk, frames)
        report[key] = info
        print('%-16s <- %-9s %-16s %3d frames (source %d), ratio %.3f%s' % (
            key, spec['src'], spec['motion'], info['frames'], info['frames_src'], info['k'],
            ''.join(' %s %s' % (x, info[x]) for x in ('squeeze', 'throwN') if x in info)))
    omo.pac_write(a.pac_out, [(n, new.get(n, d)) for n, d in main])
    if a.json:
        json.dump(report, open(a.json, 'w'), indent=1)


# ---------------------------------------------------------------- scripts (game / effect / sound / expression)
# His scripts for the borrowed moves: the source's own, its bones moved to his joints (model.jtb table 0: joint n =
# entry n - 1; 0 TransN) and its bone-attached sizes / offsets scaled to his body; the source's sounds and effects only
# where they are common ones (sound bank 0, effect bank 0x100), its voice clip his attack voice (his MHUR pool); the
# rest (fighter sounds, fighter effects) left out, a swing / landing sound of his in a dropped one's place.
VOICE = 0x80000007          # his attack voice pick (MHUR's pool: tools/cementoss_sound.py)
LANDING_SE = 0x2001C        # his landing sound (Mario's bank, renumbered as his)
SWING_SE = {False: 0x35, True: 0x36}        # common swings: light, heavy (damage 8 and up)
ARM = ('LShoulderJ', 'LArmJ', 'LHandN', 'RShoulderJ', 'RArmJ', 'RHandN', 'LHaveN', 'RHaveN')
LEG = ('LLegJ', 'LKneeJ', 'LFootJ', 'LToeN', 'RLegJ', 'RKneeJ', 'RFootJ', 'RToeN')
SIZE_CLAMP = (0.8, 1.5)     # a hitbox's size scales with its limb, within this (Ness's 7.2 head hitbox x 2.5 = 18 was
                            # out of all proportion with his head; Ganondorf's leg x 0.7 too thin)
HIT_GEOM = ('Size', 'X', 'Y', 'Z', 'X2', 'Y2', 'Z2')
FX_GEOM = ('X', 'Y', 'Z')


def joints(model_dir):
    """[bone name of joint n] (n = 0 TransN, 1.. table 0, 1000.. table 1), {bind world 4x4 by name}"""
    bones, bind = U.base_bind(os.path.join(model_dir, 'model.vbn'))
    d = open(os.path.join(model_dir, 'model.jtb'), 'rb').read()
    n1, n2 = struct.unpack('>HH', d[:4])
    t = struct.unpack('>%dh' % (n1 + n2), d[4:4 + 2 * (n1 + n2)])
    names = {0: 'TransN'}
    for i in range(n1):
        names[i + 1] = bones[t[i]][0]
    for i in range(n2):
        names[1000 + i] = bones[t[n1 + i]][0]
    return names, {n: np.array(m) for (n, _p, _h), m in zip(bones, bind)}


def body_ratios(ours, src):
    def ln(W, a, b):
        return float(np.linalg.norm(W[a][:3, 3] - W[b][:3, 3]))
    out = {}
    for what, f in (('leg', lambda W: ln(W, 'LLegJ', 'LKneeJ') + ln(W, 'LKneeJ', 'LFootJ')),
                    ('arm', lambda W: ln(W, 'LShoulderJ', 'LArmJ') + ln(W, 'LArmJ', 'LHandN')),
                    ('body', lambda W: float(W['HipN'][1, 3] - W['TransN'][1, 3]))):
        out[what] = f(ours) / f(src)
    return out


def ratio_for(bone, r):
    return r['leg'] if bone in LEG else r['arm'] if bone in ARM else r['body']


class Remap:
    """a source fighter's joints -> his, and the sizes with them"""

    def __init__(self, ours_dir, src_dir):
        self.ours, ow = joints(ours_dir)
        self.src, sw = joints(src_dir)
        self.r = body_ratios(ow, sw)
        self.by_name = {}
        for k, n in sorted(self.ours.items(), key=lambda kv: -kv[0]):
            self.by_name[n] = k
        self.log = []

    def bone(self, j):
        name = self.src.get(j)
        if name not in self.by_name:
            raise KeyError('source joint %d (%s) has no joint of his' % (j, name))
        return self.by_name[name], name

    def fix(self, c, geom):
        syn = c.info.get('syntax') or []
        if 'Bone' not in syn:
            return c
        bi = syn.index('Bone')
        jid, name = self.bone(int(c.params[bi]))
        c.params[bi] = jid
        r = ratio_for(name, self.r)
        for g in geom:
            if g in syn:
                f = min(max(r, SIZE_CLAMP[0]), SIZE_CLAMP[1]) if g == 'Size' else r
                c.params[syn.index(g)] = round(float(c.params[syn.index(g)]) * f, 3)
        if c.name.lower() in HIT_CMDS_L:
            self.log.append('%s: joint %s -> %d (%s), x%.2f' % (c.name, name, jid, name, r))
        return c


HIT_CMDS_L = {'hitbox', 'special_hitbox', 'extended_special_hitbox', 'extended_hitbox', 'extra_special_hitbox',
              'extended_collateral_hitbox', 'collateral_hitbox'}
EFFECT_ARGS = ('Graphic', 'GFXRight', 'GFXLeft')


def common_effect(g):
    return (int(g) >> 16) == 0x100


def set_p(c, key, v):
    c.params[c.info['syntax'].index(key)] = v


def get_p(c, key):
    return c.params[c.info['syntax'].index(key)]


def borrow_script(cmds, kind, remap, heavy=False, frame_map=None, landing=False):
    """one of the source's scripts made his (see above); kind: 'game' / 'effect' / 'sound' / 'expression'"""
    import copy
    import acmd
    out = []
    for c in cmds:
        if c.ident == acmd.END:
            continue
        c = copy.deepcopy(c)
        n = c.name
        syn = c.info.get('syntax') or []
        if n == 'FRAME' and frame_map:
            set_p(c, 'Frames', float(frame_map(float(get_p(c, 'Frames')))))
        if kind == 'effect':
            gs = [get_p(c, a) for a in EFFECT_ARGS if a in syn]
            if gs and not all(common_effect(g) for g in gs):
                continue
            if n == 'Terminate_Graphic_Effect' and not common_effect(get_p(c, 'Graphic')):
                continue
            remap.fix(c, FX_GEOM + ('Size',))
        elif kind == 'sound':
            if n == 'Low_Voice_Clip':
                set_p(c, 'Sequence', VOICE)
            elif 'SFX' in syn and int(get_p(c, 'SFX')) >> 16:
                set_p(c, 'SFX', LANDING_SE if landing else SWING_SE[heavy])
        elif kind == 'game':
            remap.fix(c, HIT_GEOM)
        out.append(c)
    return out + [acmd.Command(acmd.END)]


def C(name, **kw):
    import cementoss_build as B
    return B.C(name, **kw)


def special_hitbox(i, bone, dmg, angle, kbg, fkb, bkb, size, x, y=0.0, z=0.0, hitlag=1.0, sfx_level=1, sfx_type=2,
                   typ=6, part=0, no_grab_release=0, clang=1):
    import cementoss_build as B
    kw = dict(zip(B.HIT_KEYS, [i, part, bone, float(dmg), angle, kbg, fkb, bkb, float(size), float(x), float(y),
                               float(z), 0, 0.0, float(hitlag), 1.0, clang, 1, 0, sfx_level, sfx_type, 3, 1, typ]))
    kw.update({'HitBits': 0x3F, 'Unk41': 0, 'CollisionPart': 0xF, 'NoScale': 0, 'Shieldable': 1, 'Reflectable': 0,
               'Absorbable': 0, 'Rehit': 0, 'IgnoreInvuln': 0, 'HitAllStates': 0, 'FacingRestrict': 3,
               'NoGrabRelease': no_grab_release, 'TeamDamage': 0, 'DisableHitlag': 0, 'NoGFX': 0, 'Flinchless': 0,
               'Shape': 0})
    return C('Special_Hitbox', **kw)


# his down air (Sonic's up air turned head up): Sonic's two hits at Sonic's frames (10-12 the scissor's link hits, 14-15
# the chop), on his legs instead of Sonic's TransN column (that stayed above him, the legs now below). The chop: the
# legs (thighs, shins to above the ankle) the sweetspot, launching up at 85 with medium-low growth and bouncing him,
# the feet / lower ankles the sourspot, a weak spike, no bounce. The lower IDs win where both reach a fighter, so a
# fighter touching the legs gets the sweetspot. The bounce: his MSC (cementoss.c cem_dair_frame) tells the two apart
# by his own hitstop: Smash 4's hitlag floor((damage x 0.3846 + 5) x multiplier): sweetspot 6 % x1.3 = 9 frames,
# sourspot 4 % x0.8 = 5 (and the link hits' 3 % x1 = 6, before the chop's Hit_Reset): 7 or more = the sweetspot.
DAIR = dict(
    link=dict(frame=10, end=13, dmg=3.0, kbg=100, legs=dict(angle=280, fkb=90), feet=dict(angle=298, fkb=120)),
    chop=dict(frame=14, end=16,
              sweet=dict(dmg=6.0, angle=85, kbg=65, bkb=66, hitlag=1.3, sfx_level=2),
              sour=dict(dmg=4.0, angle=280, kbg=40, bkb=20, hitlag=0.8, sfx_level=1)),
    # (joint id, bone length offset, radius): his thigh 3.6, shin 4.36 long, X along the bone
    legs=[(4, 1.8, 3.6), (8, 1.8, 3.6), (5, 1.4, 2.6), (9, 1.4, 2.6)],
    feet=[(6, 0.6, 3.0), (10, 0.6, 3.0)],
    flag_on=5, flag_off=16)
DAIR_SWEET_HITSTOP = 7


def dair_game():
    import acmd
    d = DAIR
    lk, ch = d['link'], d['chop']
    out = [C('FRAME', Frames=float(d['flag_on'])), C('ON_FLAG', Variable=0x2100000D), C('FRAME', Frames=float(lk['frame']))]
    i = 0
    for spot, boxes in (('legs', d['legs']), ('feet', d['feet'])):
        v = lk[spot]
        for j, x, r in boxes:
            out.append(special_hitbox(i, j, lk['dmg'], v['angle'], lk['kbg'], v['fkb'], 0, r, x, sfx_level=1))
            i += 1
    out += [C('FRAME', Frames=float(lk['end'])), C('Remove_All_Hitboxes'), C('FRAME', Frames=float(ch['frame'])),
            C('Hit_Reset')]
    i = 0
    for spot, boxes in (('sweet', d['legs']), ('sour', d['feet'])):
        v = ch[spot]
        for j, x, r in boxes:
            out.append(special_hitbox(i, j, v['dmg'], v['angle'], v['kbg'], 0, v['bkb'], r, x, hitlag=v['hitlag'],
                                      sfx_level=v['sfx_level']))
            i += 1
    out += [C('FRAME', Frames=float(ch['end'])), C('Remove_All_Hitboxes'), C('FRAME', Frames=float(d['flag_off'])),
            C('OFF_FLAG', Variable=0x2100000D), acmd.Command(acmd.END)]
    return out


def hitlag_frames(dmg, mul):
    return int(math.floor((dmg * 0.3846154 + 5.0) * mul))


# the pummels: Peach's jab 1 / 2 damage (2 / 3 %) on a pummel's hitbox (Mario's: Special_Hitbox on the held fighter at
# TransN + (10 up, 10 ahead), 361, FKB 30, clank off, NoGrabRelease), at Peach's jab hit frame (2) for its 2 frames
PUMMELS = {'catchattack': ('C00Attack11', 'attack11', 2.0), 'catchattack2': ('C00Attack12', 'attack12', 3.0)}
PUMMEL_HIT = dict(frame=2, end=4, angle=361, kbg=100, fkb=30, size=5.0, y=10.0, z=10.0)


def pummel_game(dmg):
    import acmd
    p = PUMMEL_HIT
    return [C('FRAME', Frames=float(p['frame'])),
            special_hitbox(0, 0, dmg, p['angle'], p['kbg'], p['fkb'], 0, p['size'], 0.0, p['y'], p['z'],
                           sfx_level=0, sfx_type=2, typ=1, no_grab_release=1, clang=0),
            C('FRAME', Frames=float(p['end'])), C('Remove_All_Hitboxes'), acmd.Command(acmd.END)]


# which source script each of his scripts takes (his name: (source, the source's script name, options))
SCRIPTS = {
    'attackairhi': ('ness', 'attackairhi', dict(angle=350, hitlag_mul=1.5)),
    'landingairhi': ('ness', 'landingairhi', dict(landing=True)),
    'attackairlw': ('sonic', 'attackairhi', dict(game=dair_game, mirror_y=True)),
    'landingairlw': ('sonic', 'landingairhi', dict(landing=True)),
    'attackairn': ('murabito', 'attackairn', {}),
    'landingairn': ('murabito', 'landingairn', dict(landing=True)),
    'catchattack': ('peach', 'attack11', dict(game=lambda: pummel_game(2.0))),
    'catchattack2': ('peach', 'attack12', dict(game=lambda: pummel_game(3.0))),
    'attacklw3': ('ganon', 'attacklw3', dict(squeeze=(10, 0.7))),
    'throwf': ('roy', 'throwf', {}),
    'throwlw': ('koopa', 'throwlw', dict(throw_kbg=1.25)),
    'throwhi': ('donkey', 'throwhi', {}),
}
SLOT_0x5B = 'CatchAttack2'      # motion kind 0x5B (Mario's angled-down forward tilt, unused by him): the second pummel


def squeeze_map(at, share):
    na = int(round(at * share))

    def f(x):
        return round(x * na / float(at)) if x <= at else x - (at - na)
    return f


# Incineroar's back throw: Ultimate's game script (the smashline dump, WuBoytH/SSBU-Dumped-Scripts
# smashline/gaogaen/gaogaen/ThrowB.txt) through the port pipeline's translator (tools/ultimate_acmd.py: ATTACK_ABS ->
# Throw_Specifier, ATTACK + set_catch_only_all -> a hitbox on the held fighter with NoGrabRelease, ATK_HIT_ABS ->
# Throw_Applier on ThrowN, REVERSE_LR -> Reverse_Direction), its frame-28 hit folded into the throw (GAO_FOLD below); its effect / sound / expression scripts by hand from the dump's (Ultimate's names have no Smash 4 ids
# of their own): sys_atk_smoke 22 and sys_crown 28 (reference/ultimate_sys_effects.json), the grab swing / heavy
# throw / slam common sounds at 1 / 18 / 28 and his voice at 15 (vc_gaogaen_attack06's frame), rbkind_attackm + quake
# L at 28 (reference/ultimate_sound_map.json: RUMBLE 13, QUAKE 5)
GAO_OTHERS = {
    'effect': [('FRAME', dict(Frames=22.0)),
               ('Graphic_Effect2', dict(Graphic=0x1000020, Bone=0, X=0.0, Y=0.0, Z=0.0, XRot=0.0, YRot=180.0, ZRot=0.0,
                                        Size=1.0, RandomX=0.0, RandomY=0.0, RandomZ=0.0, RandomXRot=0.0,
                                        RandomYRot=0.0, RandomZRot=0.0, Terminate=0)),
               ('FRAME', dict(Frames=28.0)),
               ('Graphic_Effect2', dict(Graphic=0x1000008, Bone=0, X=0.0, Y=0.0, Z=0.0, XRot=0.0, YRot=0.0, ZRot=0.0,
                                        Size=0.9, RandomX=0.0, RandomY=0.0, RandomZ=0.0, RandomXRot=0.0,
                                        RandomYRot=0.0, RandomZRot=0.0, Terminate=0))],
    'sound': [('FRAME', dict(Frames=1.0)), ('Sound_Effect', dict(SFX=0x120)),
              ('FRAME', dict(Frames=15.0)), ('Low_Voice_Clip', dict(Sequence=VOICE)),
              ('FRAME', dict(Frames=18.0)), ('Sound_Effect', dict(SFX=0x121)),
              ('FRAME', dict(Frames=28.0)), ('Sound_Effect', dict(SFX=0x127))],
    'expression': [('SLOPE', dict(SlopeStatus=6)), ('FT_ATTACK_ABS_CAMERA_QUAKE', dict(Kind=0, CameraQuake=0)),
                   ('FRAME', dict(Frames=28.0)), ('Rumble', dict(Kind=0xD, StartFrame=0)), ('QUAKE', dict(Kind=5))],
}


# Ultimate's frame-28 hit (14 %, 32 deg, KBG 80 / BKB 60, set_catch_only_all: only the held fighter, and its
# disable_hitlag argument true: no hitstop) touches nobody but the thrown fighter there; Smash 4 has no catch-only hitbox
# (a NoGrabRelease one still hits bystanders: the coordinator / user: it mustn't), so its 14 % is folded into the throw:
# the throw's ABS damage (applied at the release, frame 30, 2 frames after Ultimate's hit). The launch kept: Ultimate's
# throw is 0 % with KBG 340 / BKB 57 on a percent that already holds the 14; with the 14 in the throw's own damage the
# knockback formula ((p/10 + p d/20) 200/(w+100) 1.4 + 18) kbg/100 + bkb gives the same launch with KBG 340 x 0.1/0.8 =
# 42.5 and BKB 57 + 18 x (3.4 - 0.425) = 110.55: KBG 43 / BKB 110 (within 0.42 % of Ultimate's launch for weights 60 -
# 140 at 0 - 200 %: tools/cementoss_borrow_test.py)
GAO_FOLD = dict(frame=28.0, damage=14.0, kbg=43, bkb=110)


def throw_kb(p, d, w, kbg, bkb):
    return ((p / 10.0 + p * d / 20.0) * 200.0 / (w + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def gaogaen_throwb(dump_txt, ours_dir, ratio):
    """the translated script with the catch-only hit folded into the throw (GAO_FOLD); returns (commands, skipped,
    the hit as Ultimate has it: {damage, angle, kbg, bkb, no_hitlag ...} for the README / tests)"""
    import acmd
    import ultimate_acmd as UA
    body = UA.functions(open(dump_txt).read())['game_throwb']
    tr = UA.Translator(UA.joint_ids(ours_dir))
    cmds = tr.script(body)
    hit = None
    out = []
    i = 0
    while i < len(cmds):
        c = cmds[i]
        if c.name.lower() in HIT_CMDS_L:
            syn = c.info['syntax']
            hit = {k: c.params[syn.index(k)] for k in ('Damage', 'Angle', 'KBG', 'BKB', 'Hitlag', 'DisableHitlag',
                                                       'NoGrabRelease')}
            i += 1
            continue
        if c.name == 'Remove_All_Hitboxes' and hit is not None:
            i += 1
            continue
        if c.name == 'Throw_Specifier' and int(get_p(c, 'Kind')) == 0:
            assert float(get_p(c, 'Damage')) == 0.0 and int(get_p(c, 'KBG')) == 340 and int(get_p(c, 'BKB')) == 57
            set_p(c, 'Damage', GAO_FOLD['damage'])
            set_p(c, 'KBG', GAO_FOLD['kbg'])
            set_p(c, 'BKB', GAO_FOLD['bkb'])
        out.append(c)
        i += 1
    assert hit and float(hit['Damage']) == GAO_FOLD['damage'], hit
    # the frames the hit's lines left without anything after them (28 / 29) go: the release's FRAME(30) stays
    cleaned = []
    for j, c in enumerate(out):
        if c.name == 'FRAME' and j + 1 < len(out) and out[j + 1].name == 'FRAME':
            continue
        cleaned.append(c)
    if not cleaned or cleaned[-1].ident != acmd.END:
        cleaned.append(acmd.Command(acmd.END))
    del ratio
    return cleaned, tr.skipped, hit


def scripts(a):
    import acmd
    import cementoss_build as B
    import fighter_param_vl as V
    body = os.path.join(a.fighter, 'script', 'animcmd', 'body')
    ours_dir = a.model
    files = {k: acmd.ACMDFile.load(os.path.join(body, k + '.bin')) for k in ('game', 'effect', 'sound', 'expression')}
    hip = joints(ours_dir)[1]['HipN'][1, 3]
    log = []
    for name, (src, sname, opt) in SCRIPTS.items():
        sdir = os.path.join(a.sources, src)
        remap = Remap(ours_dir, os.path.join(sdir, 'model', 'body', 'c00'))
        fmap = squeeze_map(*opt['squeeze']) if opt.get('squeeze') else None
        heavy = False
        for kind in ('game', 'effect', 'sound', 'expression'):
            sf = acmd.ACMDFile.load(os.path.join(sdir, 'script', 'animcmd', 'body', kind + '.bin'))
            sc = sf.scripts.get(acmd.crc(sname), [acmd.Command(acmd.END)])
            if kind == 'game':
                if opt.get('game'):
                    new = opt['game']()
                else:
                    new = borrow_script(sc, 'game', remap, frame_map=fmap)
                for c in new:
                    syn = c.info.get('syntax') or []
                    if c.name.lower() in HIT_CMDS_L:
                        heavy = heavy or float(c.params[3]) >= 8.0
                        if 'angle' in opt:
                            c.params[syn.index('Angle')] = opt['angle']
                        if 'hitlag_mul' in opt:
                            c.params[syn.index('Hitlag')] = round(float(c.params[syn.index('Hitlag')]) * opt['hitlag_mul'], 3)
                    if c.name == 'Throw_Specifier' and opt.get('throw_kbg') and int(get_p(c, 'Kind')) == 0:
                        set_p(c, 'KBG', int(round(int(get_p(c, 'KBG')) * opt['throw_kbg'])))
            else:
                new = borrow_script(sc, kind, remap, heavy=heavy, frame_map=fmap, landing=opt.get('landing', False))
                if kind == 'effect' and opt.get('mirror_y'):
                    for c in new:
                        syn = c.info.get('syntax') or []
                        if 'Bone' in syn and int(get_p(c, 'Bone')) == 0 and 'Y' in syn:
                            set_p(c, 'Y', round(2.0 * hip - float(get_p(c, 'Y')), 3))
                            set_p(c, 'Z', round(-float(get_p(c, 'Z')), 3))
            files[kind].scripts[acmd.crc(name)] = new
            for c in new:                   # no -0.0 (Sm4shCommand shows it as 0 and compiles +0: not a round trip)
                c.params = [0.0 if isinstance(v, float) and v == 0 else v for v in c.params]
        log.append((name, src, sname, remap.r, remap.log))
    # Incineroar's back throw
    gsrc = UltimateSource(os.path.join(a.sources, 'gaogaen', 'model', 'body', 'c00'),
                          os.path.join(a.sources, 'koopa', 'model', 'body', 'c00', 'model.vbn'),
                          os.path.join(a.sources, 'gaogaen', 'motion', 'body', 'c00', 'e01throwb.nuanmb'))
    gr = body_ratios(joints(ours_dir)[1], gsrc.bind)['body']
    cmds, skipped, hit = gaogaen_throwb(a.gao_dump, ours_dir, gr)
    files['game'].scripts[acmd.crc('throwb')] = cmds
    for kind, seq in GAO_OTHERS.items():
        files[kind].scripts[acmd.crc('throwb')] = [C(n, **kw) for n, kw in seq] + [acmd.Command(acmd.END)]
    log.append(('throwb', 'gaogaen', 'ThrowB (Ultimate)', {'body': gr}, ['skipped: %s' % skipped,
                                                                       'frame-28 hit folded into the throw: %s' % hit]))
    n_marked, n_skipped = B.cement_marks(files['game'])
    for kind, f in files.items():
        f.save(os.path.join(body, kind + '.bin'))
    # motion kind 0x5B: the second pummel's scripts
    mt = os.path.join(body, 'motion.mtable')
    tab = bytearray(open(mt, 'rb').read())
    struct.pack_into('>I', tab, 4 * 0x5B, acmd.crc(SLOT_0x5B))
    open(mt, 'wb').write(bytes(tab))
    for name, src, sname, r, lg in log:
        print('%-13s <- %-8s %-12s ratios %s' % (name, src, sname, ', '.join('%s %.2f' % kv for kv in sorted(r.items()))))
        for line in lg:
            print('    ' + line)
    print('cement marks: %d scripts (%d skipped)' % (n_marked, n_skipped))
    for kind in (a.show or '').split(','):
        if not kind:
            continue
        for name in list(SCRIPTS) + ['throwb']:
            print('%s %s' % (kind, name))
            print(acmd.fmt_script(files[kind].scripts[acmd.crc(name)], '    '))
    del V


# cancel (IASA) frames: fighter_param_vl group 1 byte 2 of the motion kind, the source's own (its vanilla vl file; the
# back throw Ultimate's motion_list cancel frame for throw_b, CLAUDE.md); the down tilt's x0.7 wind-up takes 3 frames off
CANCEL = {0x6B: (42, 'Ness up air'), 0x6C: (40, "Sonic's up air"), 0x68: (36, 'Villager neutral air'),
          0x5D: (33, "Ganondorf's down tilt 36, 3 frames less wind-up"), 0x78: (32, 'Roy forward throw'),
          0x7B: (85, 'Bowser down throw'), 0x7A: (44, 'Donkey Kong up throw'),
          0x79: (52, "Incineroar back throw (Ultimate's motion_list throw_b)"),
          0x5B: (0, 'the second pummel: a pummel ends with its motion (CatchAttack 0x76 has 0)')}
# landing lag (fighter_param, his kind 0x48): the sources' aerials' own
LANDING = {'landing_attack_air_frame_n': (14, 'Villager'), 'landing_attack_air_frame_hi': (14, 'Ness'),
           'landing_attack_air_frame_lw': (11, "Sonic (his up air's)"),
           # which throws the held fighter's weight slows (bit = motion - 0x78: F 1, B 2, Hi 4, Lw 8; the Throw status
           # init, func_1081, reads it): Bowser's down throw is (his row: 12, up + down); Roy's forward / DK's up 0;
           # the back throw: Mario's 0 kept (Ultimate's flag isn't in the files here)
           'throw_weight_flags': (8, "Bowser's down throw")}


def params(a):
    import fighter_param_vl as V
    vf = V.load(a.vl_in, 'mario')
    for m, (v, why) in sorted(CANCEL.items()):
        (_p, t), = V.find(vf, 'm0[%d].2' % m, '0', {})
        print('  vl 0x%03X cancel %3d (was %3d): %s' % (m, v, t.value, why))
        t.set(v)
    open(a.vl_out, 'wb').write(vf.build())
    subprocess_args = [sys.executable, os.path.join(HERE, 'fighter_param.py'), 'set', a.param_in, a.param_out, '0x48'] + \
        ['%s=%d' % (k, v) for k, (v, _w) in sorted(LANDING.items())]
    import subprocess
    subprocess.run(subprocess_args, check=True)


LINKS = [('HipN', 'WaistN'), ('WaistN', 'BustN'), ('BustN', 'NeckN'), ('NeckN', 'HeadN'), ('HipN', 'LLegJ'),
         ('LLegJ', 'LKneeJ'), ('LKneeJ', 'LFootJ'), ('LFootJ', 'LToeN'), ('HipN', 'RLegJ'), ('RLegJ', 'RKneeJ'),
         ('RKneeJ', 'RFootJ'), ('RFootJ', 'RToeN'), ('BustN', 'LShoulderJ'), ('LShoulderJ', 'LArmJ'),
         ('LArmJ', 'LHandN'), ('BustN', 'RShoulderJ'), ('RShoulderJ', 'RArmJ'), ('RArmJ', 'RHandN')]


def _line(img, a, b, col):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for t in np.linspace(0, 1, n):
        x, y = int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t))
        if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
            img[y, x] = col


def live_hitboxes(sc, f):
    """the hitboxes out at frame f of a game script (FRAME / WAIT / Remove_All_Hitboxes, by ID): [(command, launches up
    (angle < 180: drawn blue; the rest orange))]"""
    t, out = 0.0, {}
    for c in sc:
        n = c.name
        if n == 'FRAME':
            t = float(c.params[0])
        elif n == 'WAIT':
            t += float(c.params[0])
        if t > f:
            break
        if n == 'Remove_All_Hitboxes':
            out = {}
        elif n.lower() in HIT_CMDS_L:
            syn = c.info['syntax']
            out[int(c.params[syn.index('ID')])] = (c, int(c.params[syn.index('Angle')]) < 180)
    return list(out.values())


def sheet(a):
    """KEY@f1,f2,... rows: his model posed by the built pac (the game's side camera, facing right), the source's
    skeleton (scaled by the hip ratio, pivot / turn as built) drawn over it in red, his ThrowN as a yellow cross"""
    from PIL import Image
    import nud_preview as NP
    sk = our_skeleton(a.src, a.mario)
    items, bones, bind = NP.load(a.model)
    pk = dict(omo.pac_read(a.pac))
    size = a.size
    rows = []
    game = None
    if a.game:
        import acmd
        game = acmd.ACMDFile.load(a.game)
        jn, _b = joints(a.model)
    for row in a.rows:
        key, frs = row.split('@')
        script = None
        if ':' in frs:
            frs, script = frs.split(':')
        spec = MOVES[key]
        o = omo.Omo(pk[PREFIX + key + '.omo'])
        src = source(a.sources, spec)
        ours_h = float(sk.P[sk.by_name['HipN']][1] - sk.P[sk.by_name['TransN']][1])
        k = ours_h / hip_height(src.bind)
        tiles = []
        for f in [int(x) for x in frs.split(',')]:
            posed = NP.pose(items, bones, bind, o, min(f, o.frames - 1))
            view = (0.0, a.cy, a.span)
            img = NP.draw(posed, size, view, 90.0, floor=(0.0, -a.span, a.span)).copy()

            def scr(p):
                return (((p[2] - view[0]) / view[2] + 0.5) * size, (0.5 - (p[1] - view[1]) / view[2]) * size)
            fs = f
            if spec.get('squeeze'):
                at, share = spec['squeeze']
                na = int(round(at * share))
                fs = f * at / float(na) if f < na else f - na + at
            if not spec.get('flip'):
                Ws = src.world(min(int(round(fs)), src.frames - 1))
                t0 = Ws['TransN'][:3, 3]
                for u, v in LINKS:
                    if u in Ws and v in Ws:
                        _line(img, scr(t0 * k + (Ws[u][:3, 3] - t0) * k), scr(t0 * k + (Ws[v][:3, 3] - t0) * k),
                              (230, 60, 60))
            w = omo.world(o, bones, min(f, o.frames - 1))
            if game is not None and script:
                for c, (sweet) in live_hitboxes(game.scripts[acmd.crc(script)], f):
                    syn = c.info['syntax']
                    m = np.array(w[jn[int(c.params[syn.index('Bone')])]])
                    loc = np.array([float(c.params[syn.index(k)]) for k in ('X', 'Y', 'Z')] + [1.0])
                    cx, cy = scr((m @ loc)[:3])
                    rr = float(c.params[syn.index('Size')]) / view[2] * size
                    col = (60, 220, 255) if sweet else (255, 140, 40)
                    for t in np.linspace(0, 2 * math.pi, 90):
                        xx, yy = int(cx + rr * math.cos(t)), int(cy + rr * math.sin(t))
                        if 0 <= xx < size and 0 <= yy < size:
                            img[yy, xx] = col
            if 'ThrowN' in w:
                x, y = scr(np.array(w['ThrowN'])[:3, 3])
                for d in range(-4, 5):
                    for (xx, yy) in ((x + d, y), (x, y + d)):
                        if 0 <= int(xx) < size and 0 <= int(yy) < size:
                            img[int(yy), int(xx)] = (250, 230, 40)
            tiles.append(NP.label(img, '%s %d' % (key[3:], f)))
        rows.append(tiles)
    cols = max(len(r) for r in rows)
    im = Image.new('RGB', (cols * size, len(rows) * size))
    for j, r in enumerate(rows):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('motions')
    for n in ('src', 'mario', 'sources', 'pac_in', 'pac_out'):
        p.add_argument(n)
    p.add_argument('--only')
    p.add_argument('--json')
    p = sub.add_parser('scripts', help='his game / effect / sound / expression scripts for the borrowed moves, in place')
    for n in ('fighter', 'model', 'sources', 'gao_dump'):
        p.add_argument(n)
    p.add_argument('--show', help='print these files\' new scripts (game,effect,sound,expression)')
    p = sub.add_parser('params', help='the cancel frames (vl) and landing lags (fighter_param)')
    for n in ('vl_in', 'vl_out', 'param_in', 'param_out'):
        p.add_argument(n)
    p = sub.add_parser('sheet')
    for n in ('src', 'mario', 'sources', 'pac', 'model', 'out'):
        p.add_argument(n)
    p.add_argument('rows', nargs='+', help='KEY@f1,f2,...')
    p.add_argument('--size', type=int, default=150)
    p.add_argument('--cy', type=float, default=13.0)
    p.add_argument('--span', type=float, default=40.0)
    p.add_argument('--game', help='his game.bin: KEY@frames:script draws the hitboxes out at each frame')
    a = ap.parse_args()
    {'motions': motions, 'sheet': sheet, 'scripts': scripts, 'params': params}[a.cmd](a)


if __name__ == '__main__':
    main()
