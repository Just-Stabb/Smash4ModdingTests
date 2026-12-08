#!/usr/bin/env python3
"""GigaMac v27's up special (v28: the hold on his fist, the weak throw's knockback x 3), the jab's and the side special throw's weight (fighters/gigamac/README.md "GigaMac v27";
the MSC: fighters/gigamac/gigamac.c "GigaMac v27"; the exe's Hitbox_KB_Weight / Throw_KB_Weight:
tools/gigamac_uspec_cave.py).

  python3 tools/gigamac_up_special.py --acmd ACMD_IN --pac MAIN.pac --model BODY_C00 --out OUT_FIGHTER \
      [--game-base GAME.bin]

  ACMD_IN     his body animcmd (game / effect / sound / expression.bin + motion.mtable: the latest of each)
  MAIN.pac    his motion/body/main.pac (v23's)
  BODY_C00    his model/body/c00 (model.vbn: the bones the ThrowN moves are worked out on)
  GAME.bin    the body game.bin to start from instead of ACMD_IN's (the user's hand-edited one: their hitbox stats;
              tools/gigamac_acmd_base.py; the output is checked to differ from it only in the scripts below)
  OUT_FIGHTER the fighter/gigamac folder to write:
    script/animcmd/body/{game, effect, sound, expression}.bin
    motion/body/main.pac   the 4 motions below (the rest as they are)

The motions (Little Mac's up special slots, his Rising Uppercut gone since v27):
  0x279 SpecialHiStart (the leap, status 0x162): his JumpSquat frames 0 - 13, blending over frames 14 - 16 (weights
        BLEND) into CatchDash's lunge from its frame 4; v28.3 the lunge (CatchDash 4 - 16) stretched over LUNGE_N 17
        frames (motion 14 - 31), then CatchDash 17 - 55 (71 frames; v27 - v28.2: CatchDash 7 - 55 1:1, 66). CatchDash's forward drift
        (TransN z, 0 -> 16 -> 25.5: the dash's root motion) is taken out: the MSC's leap moves him.
  0x275 SpecialHi (the hold, 0x15F; v28 12 frames): a HOLD_IN-frame lead-in (the leap's frame GRAB_ON blending into
        AttackAirLw 10; ThrowN from the MSC's grab point to the glove), then AttackAirLw's frames 10 - 14 and back
        (HOLD_FRAMES: the loop, frames 4 - 11, the MSC's gm_uh_hold_in()), ThrowN (the held fighter's feet) on his
        down arm every frame: its body centred on the forearm and glove (glove_point; v27: fixed at (0, -2, 12)).
  0x281 SpecialAirHiStart (the finisher): LandingAirLw, ThrowN on the glove on frame 0, at BURY_POINT from frame 1
        (the release on frame 1, the MSC's victim 14 ahead on his floor).
  0x291 SpecialAirLwHit (the weak forward throw): ThrowF, ThrowN moved from the hold's (the glove) to ThrowF's over
        WEAK_BLEND frames (no jump at the switch).

The scripts:
  0x279  game: the grab box (Extended_Grab_Collision, TargetStatus 0x3F) on motion frames GRAB_ON - GRAB_OFF - 1
         (v28.3 18 - 30: to the arms closed at the stretched lunge's end; v27 - v28.2 18 - 25, CatchDash 8 - 15); sound: the take-off and CatchDash's swing / voice; expression:
         the take-off's rumble. The shockwave, its dust and the take-off's dust are the MSC's (gm_uh_wave / gm_uh_leap).
  0x275  empty (the hold: no hit).
  0x281  game: Throw_Applier on frame 1 (no knockback: a release), the bury hit (Effect 0xB, Part 0) on frames
         BURY_ON - BURY_OFF - 1, the launch (Part 1: its own hit record, so it lands on the buried fighter) on frames
         LAUNCH_ON - LAUNCH_OFF - 1: LAUNCH (45 degrees; v28.2 KBG 60, BKB 108, 1.5 x v28's 40 / 72) with Hitbox_KB_Weight 100 (the
         user: "The final hit should ignore weight"); effect: the landing's smoke, shockwave and crack, the launch's
         explosion; sound / expression: the impact, the quake.
  0x291  game: his forward throw (the base game.bin's throwf: the user's numbers) at WEAK of its damage, KBG and BKB,
         v28.1 KBG and BKB fitted so its knockback is WEAK x throwf's (fit_kb);
         effect / sound / expression: throwf's.
  attack13 (Jab 3, his one jab): Hitbox_KB_Weight(ID, 100) on each hitbox (the user: "make his jab ignore weight").
  specialsjumpend (the side special's throw, 0x15F): Throw_KB_Weight(Kind=0, Weight=100) ("make side special's throw
         ignore weight").
"""
import argparse
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import omo  # noqa: E402
import gigamac_acmd_base as AB  # noqa: E402
from gigamac_side_special import cmd  # noqa: E402
from gigamac_down_special import _sample  # noqa: E402

PRE = 'FitLittlemacBodyMain'
SPECIAL_HI_START, SPECIAL_HI, SPECIAL_AIR_HI_START, SPECIAL_AIR_LW_HIT = 0x279, 0x275, 0x281, 0x291
PAC_LEAP = PRE + 'D02SpecialHiStart.omo'
PAC_HOLD = PRE + 'D02SpecialHi.omo'
PAC_FINISH = PRE + 'D02SpecialAirHiStart.omo'
PAC_WEAK = PRE + 'D03SpecialAirLwHit.omo'
SRC_SQUAT = PRE + 'A03JumpSquat.omo'
SRC_LUNGE = PRE + 'E00CatchDash.omo'
SRC_DAIR = PRE + 'C05AttackAirLw.omo'
SRC_LAND = PRE + 'C05LandingAirLw.omo'
SRC_THROWF = PRE + 'E01ThrowF.omo'

# ---------------------------------------------------------------- the leap's motion
SQUAT_END = 13            # JumpSquat's frames 0 - 13 (the MSC's take-off: gm_uh_takeoff() 14)
BLEND = (0.25, 0.5, 0.75)  # motion frames 14 - 16: JumpSquat 13 -> the lunge's first CatchDash frames (lunge_src)
LUNGE_LAST = 55           # CatchDash's last frame (56 frames): the motion 71 frames (v27 - v28.2: 66)
# v28.3 (the user: "increase the duration of the lunge as well as distance by 1.4x"): the lunge (the take-off, motion
# 14 = CatchDash 4, to the arms closed, CatchDash 16: v27 - v28.2 motion 26, 12 frames) stretched to LUNGE_N 17 frames
# (x 1.42: the MSC's gm_uh_lunge_n()), CatchDash sampled between its frames; after it CatchDash 16 - 55 at its own speed
LUNGE_FROM, LUNGE_TO = 4, 16                    # CatchDash's lunge: the take-off's frame to the arms closed (+1)
LUNGE_N = 17
GRAB_ON, GRAB_OFF = 18, 31  # the grab box on motion frames 18 - 30 (v27 - v28.2: 18 - 25; the MSC's gm_uh_grab_on /
#                             gm_uh_grab_off): out from the same frame (the pulled targets meet it there), to the arms
#                             closed at the stretched lunge's end
# its capsule (bone 0: his position; the lunge's drift taken out): CatchDash's hands relative to him on its frames 8 -
# 15 (z 13 - 18 at the reach, 2 - 5 closed, y 6 - 16), the box from GRAB_Z0 to GRAB_Z1 ahead at GRAB_Y, GRAB_R wide
GRAB_R, GRAB_Y, GRAB_Z0, GRAB_Z1 = 5.0, 8.0, 7.0, 21.0
TAKEOFF_SFX = 0x82B0022   # his old up special's jump sound

# ---------------------------------------------------------------- the hold / finisher / weak throw
HOLD_FRAMES = (10, 11, 12, 13, 14, 13, 12, 11)   # AttackAirLw: the punch held down, a slight pump (a loop)
# v28 (the user: "make Giga Mac hold opponents over his arm and hand"; v27: ThrowN fixed at (0, -2, 12), beside his
# legs): ThrowN follows his down arm (AttackAirLw's down punch: the right arm, RHandN) every frame, the held fighter's
# body centred on the forearm and glove. HOLD_CENTRE: the forearm + glove vertices' centroid in RHandN's frame (about
# 1 up the forearm from the hand bone); ThrowN is the victim's feet (its own ThrowN lined up with his), so it goes
# VICTIM_BODY (game units) under that point, at depth 0 (the stage's plane; the arm is 8 toward the camera)
HOLD_BONE = 'RHandN'
HOLD_CENTRE = (0.236, -0.985, 0.068)
VICTIM_BODY = 6.0
MODEL_SCALE = 1.09                 # his model's scale in game (game units = model units x this)
HOLD_IN = 4                        # 0x275's lead-in (frames 0 - 3, the MSC's gm_uh_hold_in(): the loop is 4 - 11):
#                                    the body from the leap's frame GRAB_ON to AttackAirLw HOLD_FRAMES[0], ThrowN from
#                                    the MSC's grab point (where a target is pulled to; the middle of the box) to the
#                                    glove: no snap at the catch
GRAB_POINT = (0.0, 2.7, 13.0)      # the MSC's gm_uh_grab_y / gm_uh_grab_x (game units: x depth, y up, z ahead)
BURY_POINT = (0.0, 0.0, 14.0)      # the finisher's release: the MSC puts the victim 14 ahead on his floor (game units)
WEAK_BLEND = 5                     # the weak throw's ThrowN: from the hold's (the glove) to ThrowF's over these frames
WEAK = 0.65                        # the weak throw: his forward throw's damage x this; its knockback (v28.1) this x
#                                    the forward throw's, the real knockback (below)
# v28.1 (the user: "Tone it down but make it 35% weaker than original forward throw"; v27: KBG / BKB x 0.65 each, which
# with its lower damage gave 0.62 - 0.53 x the knockback; v28: v27's x 3): KBG / BKB fitted so the launch knockback
# (Smash 4's formula: the percent after the throw's own damage, weight 100, no Throw_KB_Weight on either) is WEAK x
# the forward throw's (the base game.bin's throwf: the user's numbers) at each of KB_PERCENTS (the integers with the
# smallest worst error); the same for its hitbox against throwf's
KB_PERCENTS = (0.0, 50.0, 100.0, 150.0)
KB_WEIGHT = 100.0

# the finisher (LandingAirLw, 31 frames; ACMD frame N runs when the motion frame reaches N - 1)
RELEASE_AT = 2            # Throw_Applier: motion frame 1 (the MSC puts the victim on his floor on frame 2)
RELEASE = dict(Damage=4, Angle=270, KBG=0, BKB=0)
BURY_ON, BURY_OFF = 3, 8  # motion frames 2 - 6
BURY = dict(Damage=6, Angle=270, KBG=0, BKB=30, Effect=0xB, Hitlag=1.5, SFXLevel=2)
LAUNCH_ON, LAUNCH_OFF = 13, 15   # motion frames 12 - 13
LAUNCH_V28 = dict(Damage=9, Angle=45, KBG=40, BKB=72, Effect=0, Hitlag=1.5, SFXLevel=2)
# v28.2 (the user: "increase the knockback of the final hit of Giga Mac's up special", "About 1.5x"): KBG / BKB fitted
# (fit_kb) so the launch knockback is STRONG x v28's at every KB_PERCENTS, the damage (9), angle (45) and
# Hitbox_KB_Weight 100 kept: with the same damage the exact answer is both x 1.5 (KBG 60, BKB 108)
STRONG = 1.5
HIT_Y, HIT_R, HIT_Z = 5.0, 7.0, (8.0, 18.0)       # the two boxes ahead on his floor (the victim put at 14 ahead)
# v28.2: a third launch box, low, round the point the victim is held at (14 ahead): a buried fighter's body sunk in the
# floor still meets the launch whatever its size (the two at HIT_Y reach 2 under his feet)
LOW_Y, LOW_R, LOW_Z = -3.0, 8.0, 14.0
WEIGHT = 100              # Hitbox_KB_Weight / Throw_KB_Weight: every fighter takes a 100-weight fighter's knockback
EXPLOSION, LANDING_SMOKE, SHOCKWAVE, QUAKE_FX = 0x1000017, 0x1000006, 0x1000001, 0x1000038
THROW_BONE = 0x1A
THROW_VARS = 'TargetObjectVar=0x11000005, TargetHitGroupVar=0x11000006, TargetHitNoVar=0x11000007'


# ================================================================ motions
def _blend(a, b, t):
    """(pos, quat, scl) a -> b by t (nlerp)"""
    qa, qb = np.array(a[1]), np.array(b[1])
    if np.dot(qa, qb) < 0:
        qb = -qb
    q = qa * (1 - t) + qb * t
    q = q / (np.linalg.norm(q) or 1.0)
    if q[3] < 0:
        q = -q
    return (tuple(np.array(a[0]) * (1 - t) + np.array(b[0]) * t), tuple(q),
            tuple(np.array(a[2]) * (1 - t) + np.array(b[2]) * t))


def lunge_src(m):
    """v28.3: CatchDash's frame shown on the leap's motion frame m >= SQUAT_END + 1 (the lunge stretched to LUNGE_N
    frames, then 1:1)"""
    i = m - (SQUAT_END + 1)
    if i <= LUNGE_N:
        return LUNGE_FROM + i * float(LUNGE_TO - LUNGE_FROM) / LUNGE_N
    return float(LUNGE_TO + i - LUNGE_N)


def leap_frames():
    """[(source, frame, blend source frame or None, weight)] for each of the leap motion's frames"""
    out = [('squat', float(m), None, 0.0) for m in range(SQUAT_END + 1)]
    for i, w in enumerate(BLEND):
        out.append(('blend', float(SQUAT_END), lunge_src(SQUAT_END + 1 + i), w))
    m = SQUAT_END + 1 + len(BLEND)
    while lunge_src(m) <= LUNGE_LAST + 1e-9:
        out.append(('lunge', lunge_src(m), None, 0.0))
        m += 1
    return out


def leap_motion(pac, bones):
    sq, lu = omo.Omo(pac[SRC_SQUAT]), omo.Omo(pac[SRC_LUNGE])
    out = omo.Omo(pac[SRC_LUNGE])
    fr = leap_frames()
    out.frames = len(fr)
    trans = bone_hash(bones, 'TransN')
    hashes = [n[1] for n in lu.nodes] + [n[1] for n in sq.nodes if lu.node(n[1]) is None]
    for h in hashes:
        smp = []
        for kind, a, b, w in fr:
            if kind == 'squat':
                s = _sample(sq, h, a) if sq.node(h) else _sample(lu, h, 0.0)
            elif kind == 'lunge':
                s = _sample(lu, h, a) if lu.node(h) else _sample(sq, h, float(SQUAT_END))
            else:
                s0 = _sample(sq, h, a) if sq.node(h) else _sample(lu, h, b)
                s1 = _sample(lu, h, b) if lu.node(h) else s0
                s = _blend(s0, s1, w)
            smp.append(s)
        if h == trans:              # the lunge's root drift out: the MSC moves him
            smp = [((0.0, 0.0, 0.0), s[1], s[2]) for s in smp]
        tr = set(omo.tracks(lu, h)) | set(omo.tracks(sq, h))
        omo.set_node(out, h, [s[0] for s in smp] if 'pos' in tr or h == trans else None,
                     [s[1] for s in smp] if 'rot' in tr else None, [s[2] for s in smp] if 'scl' in tr else None)
    return out.encode()


def bone_hash(bones, name):
    for n, _p, h in bones:
        if n == name:
            return h
    raise KeyError(name)


def set_thrown(o, bones, targets):
    """ThrowN's position on each frame so that its model position is targets[f] (its rotation kept)"""
    names = [b[0] for b in bones]
    i = names.index('ThrowN')
    parent = bones[bones[i][1]][0]
    h = bones[i][2]
    pos, rot = [], []
    for f in range(o.frames):
        w = omo.world(o, bones, f)
        p = np.array(omo.inv(w[parent])) @ np.array(list(targets[f]) + [1.0])
        pos.append(tuple(float(v) for v in p[:3]))
        s = o.sample(h, f)
        rot.append(s[1] if s else (0.0, 0.0, 0.0, 1.0))
    tr = omo.tracks(o, h)
    scl = [o.sample(h, f)[2] for f in range(o.frames)] if 'scl' in tr else None
    omo.set_node(o, h, pos, rot, scl)


def thrown_at(o, bones, f):
    return tuple(float(v) for v in np.array(omo.world(o, bones, f)['ThrowN'])[:3, 3])


def _model(p):
    """game units -> his model's"""
    return tuple(float(v) / MODEL_SCALE for v in p)


def glove_point(o, bones, f):
    """ThrowN's model position for frame f of o: the held fighter's body on the forearm and glove (HOLD_CENTRE in
    HOLD_BONE's frame), its feet VICTIM_BODY under it, depth 0"""
    p = np.array(omo.world(o, bones, f)[HOLD_BONE]) @ np.array(list(HOLD_CENTRE) + [1.0])
    return (0.0, float(p[1]) - VICTIM_BODY / MODEL_SCALE, float(p[2]))


def hold_motion(pac, bones, leap):
    """0x275: HOLD_IN lead-in frames (the leap's frame GRAB_ON -> AttackAirLw HOLD_FRAMES[0]), then HOLD_FRAMES (the
    loop, frames HOLD_IN - HOLD_IN + 7); ThrowN on the glove every loop frame, from the grab point over the lead-in"""
    src = omo.Omo(pac[SRC_DAIR])
    lp = omo.Omo(leap)
    out = omo.Omo(pac[SRC_DAIR])
    out.frames = HOLD_IN + len(HOLD_FRAMES)
    hashes = [n[1] for n in src.nodes] + [n[1] for n in lp.nodes if src.node(n[1]) is None]
    for h in hashes:
        tr = set(omo.tracks(src, h)) if src.node(h) else set()
        tr |= set(omo.tracks(lp, h)) if lp.node(h) else set()
        s1 = src.sample(h, HOLD_FRAMES[0]) if src.node(h) else lp.sample(h, GRAB_ON)
        s0 = lp.sample(h, GRAB_ON) if lp.node(h) else s1
        smp = [_blend(s0, s1, i / float(HOLD_IN)) for i in range(HOLD_IN)]
        smp += [src.sample(h, f) if src.node(h) else s1 for f in HOLD_FRAMES]
        omo.set_node(out, h, [s[0] for s in smp] if 'pos' in tr else None, [s[1] for s in smp] if 'rot' in tr else None,
                     [s[2] for s in smp] if 'scl' in tr else None)
    loop = [glove_point(out, bones, f) for f in range(HOLD_IN, out.frames)]
    g0 = _model(GRAB_POINT)
    lead = [tuple(g0[k] + (loop[0][k] - g0[k]) * i / float(HOLD_IN) for k in range(3)) for i in range(HOLD_IN)]
    set_thrown(out, bones, lead + loop)
    return out.encode(), loop


def finish_motion(pac, bones):
    """0x281: ThrowN on the glove on frame 0 (LandingAirLw's own arm), then at the bury point (the release on frame 1)"""
    o = omo.Omo(pac[SRC_LAND])
    set_thrown(o, bones, [glove_point(o, bones, 0)] + [_model(BURY_POINT)] * (o.frames - 1))
    return o.encode()


def weak_motion(pac, bones, hold_at):
    """0x291: ThrowF, ThrowN from the hold's (hold_at: the loop's first frame, on the glove) to ThrowF's own over
    WEAK_BLEND frames"""
    o = omo.Omo(pac[SRC_THROWF])
    own = [thrown_at(o, bones, f) for f in range(o.frames)]
    tg = []
    for f in range(o.frames):
        t = min(1.0, f / float(WEAK_BLEND))
        tg.append(tuple(hold_at[i] * (1 - t) + own[f][i] * t for i in range(3)))
    set_thrown(o, bones, tg)
    return o.encode()


def body_pac(pac, bones):
    d = dict(pac)
    leap = leap_motion(d, bones)
    hold, loop = hold_motion(d, bones, leap)
    new = {PAC_LEAP: leap, PAC_HOLD: hold, PAC_FINISH: finish_motion(d, bones), PAC_WEAK: weak_motion(d, bones, loop[0])}
    names = [n for n, _x in pac]
    for n in new:
        assert n in names, n
    return [(n, new.get(n, x)) for n, x in pac]


# ================================================================ ACMD
def ge3(graphic, x, y, z, size, terminate=1):
    return ('Graphic_Effect3(Graphic=0x%X, Bone=0, X=%g, Y=%g, Z=%g, XRot=0, YRot=0, ZRot=0, Size=%g, RandomX=0, '
            'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=%d)' % (graphic, x, y, z, size,
                                                                                             terminate))


def throw_spec(kind, damage, angle, kbg, bkb, sfx_level=0, sfx_type=0):
    return ('Throw_Specifier(Kind=%d, Part=0, Damage=%g, Angle=%d, KBG=%d, WBKB=0, BKB=%d, Effect=0, Trip=0, '
            'HitlagMult=1, SDIMult=1, SFXLevel=%d, SFXType=%d, FacingRestriction=3, DisableHitlag=1, NoReaction=1, '
            'Type=8)' % (kind, damage, angle, kbg, bkb, sfx_level, sfx_type))


def hitbox(i, part, z, h, y=HIT_Y, r=HIT_R):
    return ('Hitbox(ID=%d, Part=%d, Bone=0, Damage=%g, Angle=%d, KBG=%d, FKB=0, BKB=%d, Size=%g, X=0, Y=%g, Z=%g, '
            'Effect=%d, Trip=0, Hitlag=%g, SDI=1, Clang=1, Rebound=0, ShieldDamage=0, SFXLevel=%d, SFXType=1, '
            'Ground/Air=3, Direct/Indirect=1, Type=4)' % (i, part, h['Damage'], h['Angle'], h['KBG'], h['BKB'], r,
                                                          y, z, h['Effect'], h['Hitlag'], h['SFXLevel']))


def launch_boxes():
    """[(id, y, z, r)]: the launch's boxes (v28's two, v28.2's low one)"""
    return [(i, HIT_Y, z, HIT_R) for i, z in enumerate(HIT_Z)] + [(len(HIT_Z), LOW_Y, LOW_Z, LOW_R)]


def grab_box():
    return ('Extended_Grab_Collision(ID=0, Bone=0, Size=%g, X=0, Y=%g, Z=%g, TargetStatus=0x3F, SituationMask=3, X2=0, '
            'Y2=%g, Z2=%g)' % (GRAB_R, GRAB_Y, GRAB_Z0, GRAB_Y, GRAB_Z1))


def finisher_game():
    g = [throw_spec(0, RELEASE['Damage'], RELEASE['Angle'], RELEASE['KBG'], RELEASE['BKB']),
         throw_spec(1, 3, 361, 100, 60),
         'FRAME(Frames=%d)' % RELEASE_AT,
         'Throw_Applier(Kind=0, Bone=0x%X, %s)' % (THROW_BONE, THROW_VARS),
         'FRAME(Frames=%d)' % BURY_ON]
    g += [hitbox(i, 0, z, BURY) for i, z in enumerate(HIT_Z)]
    g += ['FRAME(Frames=%d)' % BURY_OFF, 'Remove_All_Hitboxes()', 'FRAME(Frames=%d)' % LAUNCH_ON]
    g += [hitbox(i, 1, z, LAUNCH, y, r) for i, y, z, r in launch_boxes()]
    g += ['Hitbox_KB_Weight(ID=%d, Weight=%d)' % (i, WEIGHT) for i, _y, _z, _r in launch_boxes()]
    g += ['FRAME(Frames=%d)' % LAUNCH_OFF, 'Remove_All_Hitboxes()']
    return g


def knockback(p0, damage, kbg, bkb, weight=KB_WEIGHT):
    """Smash 4's launch knockback of a hit (or a throw) at p0 % before it: its damage counted first"""
    p = p0 + damage
    return ((p / 10.0 + p * damage / 20.0) * 200.0 / (weight + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def fit_kb(damage, kbg, bkb, new_damage, ratio=WEAK):
    """(KBG, BKB, worst error): the integers making knockback(new_damage, KBG, BKB) ratio x knockback(damage, kbg,
    bkb) at every KB_PERCENTS, the worst relative error smallest"""
    want = [ratio * knockback(p, damage, kbg, bkb) for p in KB_PERCENTS]
    best = None
    for g in range(0, 301):
        for b in range(0, 301):
            e = max(abs(knockback(p, new_damage, g, b) / w - 1.0) for p, w in zip(KB_PERCENTS, want))
            if best is None or e < best[2] - 1e-12:
                best = (g, b, e)
    return best


def _launch():
    g, b, _e = fit_kb(LAUNCH_V28['Damage'], LAUNCH_V28['KBG'], LAUNCH_V28['BKB'], LAUNCH_V28['Damage'], STRONG)
    return dict(LAUNCH_V28, KBG=g, BKB=b)


LAUNCH = _launch()      # v28.2: KBG 60, BKB 108


def _num(text, k):
    import re
    m = re.search(r'\b%s=(0x[0-9A-Fa-f]+|-?[0-9.]+)' % k, text)
    v = m.group(1)
    return float(int(v, 16)) if v.startswith('0x') else float(v)


def _scaled(text, keys):
    """a command's text: its damage x WEAK (2 places), its KBG / BKB fitted (fit_kb: WEAK x its knockback)"""
    import re
    for k in ('WBKB', 'FKB'):
        assert '%s=' % k not in text or _num(text, k) == 0, 'set knockback: not fitted (%s)' % text
    d0 = _num(text, 'Damage')
    d1 = round(d0 * WEAK, 2)
    g, b, _e = fit_kb(d0, _num(text, 'KBG'), _num(text, 'BKB'), d1)

    def one(m):
        k = m.group(1)
        if k not in keys:
            return m.group(0)
        return '%s=%s' % (k, '%g' % d1 if k == 'Damage' else '%d' % (g if k == 'KBG' else b))
    return re.sub(r'\b(Damage|KBG|BKB)=(0x[0-9A-Fa-f]+|-?[0-9.]+)', one, text)


def weak_game(base_game):
    """the base's throwf at WEAK of its damage, its KBG / BKB fitted to WEAK of its knockback (v28.1) (Throw_Specifier
    Kind 0 and its hitboxes; the Kind 1 (a hit on the held fighter by another's attack) as it is)"""
    out = []
    for c in base_game.scripts[acmd.crc('throwf')]:
        if c.ident == acmd.END:
            continue
        t = str(c)
        if c.name == 'Throw_Specifier' and int(c.params[0]) != 0:
            out.append(t)
        elif c.name in ('Throw_Specifier', 'Hitbox', 'Special_Hitbox', 'Extended_Hitbox', 'Extended_Special_Hitbox'):
            out.append(_scaled(t, ('Damage', 'KBG', 'BKB')))
        else:
            out.append(t)
    return out


def copy_script(f, name):
    return [str(c) for c in f.scripts[acmd.crc(name)] if c.ident != acmd.END]


def body_scripts(files):
    """{(kind, slot or script name): lines}"""
    g = files['game']
    land_fx = [ge3(LANDING_SMOKE, 0, 0, 0, 2.2, 0), ge3(SHOCKWAVE, 0, 1, 0, 1.6, 0), ge3(QUAKE_FX, 0, 0, 6, 1.6, 0)]
    jab = copy_script(g, 'attack13')
    i = max(k for k, t in enumerate(jab) if t.startswith('Hitbox(')) + 1
    ids = sorted({int(c.params[0]) for c in g.scripts[acmd.crc('attack13')] if c.name == 'Hitbox'})
    jab[i:i] = ['Hitbox_KB_Weight(ID=%d, Weight=%d)' % (k, WEIGHT) for k in ids]
    sj = copy_script(g, 'specialsjumpend')
    i = max(k for k, t in enumerate(sj) if t.startswith('Throw_Specifier(')) + 1
    sj[i:i] = ['Throw_KB_Weight(Kind=0, Weight=%d)' % WEIGHT]
    return {
        ('game', SPECIAL_HI_START): ['FRAME(Frames=%d)' % (GRAB_ON + 1), grab_box(), 'FRAME(Frames=%d)' % (GRAB_OFF + 1),
                                     'Remove_All_Grab_Collisions()'],
        ('effect', SPECIAL_HI_START): [],
        ('sound', SPECIAL_HI_START): ['FRAME(Frames=15)', 'Sound_Effect(SFX=0x%X)' % TAKEOFF_SFX,
                                      'FRAME(Frames=%d)' % (GRAB_ON + 1), 'Sound_Effect(SFX=0x71)', 'WAIT(Frames=2)',
                                      'Sound_Effect2(SFX=0x82B0006)', 'WAIT(Frames=3)', 'Stop_Sound_Effect(SFX=0x71)'],
        ('expression', SPECIAL_HI_START): ['SLOPE(SlopeStatus=6)', 'FRAME(Frames=15)', 'Rumble(Kind=0x12, StartFrame=0)'],
        ('game', SPECIAL_HI): [], ('effect', SPECIAL_HI): [], ('sound', SPECIAL_HI): [], ('expression', SPECIAL_HI): [],
        ('game', SPECIAL_AIR_HI_START): finisher_game(),
        ('effect', SPECIAL_AIR_HI_START): land_fx + ['FRAME(Frames=%d)' % LAUNCH_ON,
                                                     ge3(EXPLOSION, 0, HIT_Y, sum(HIT_Z) / 2, 1.0)],
        ('sound', SPECIAL_AIR_HI_START): ['Sound_Effect(SFX=0x120)', 'Sound_Effect3(SFX=0x82B0015)',
                                          'FRAME(Frames=%d)' % LAUNCH_ON, 'Sound_Effect(SFX=0x82B003B)',
                                          'Low_Voice_Clip(Sequence=0x803A0000)'],
        ('expression', SPECIAL_AIR_HI_START): ['FT_ATTACK_ABS_CAMERA_QUAKE(Kind=0, CameraQuake=0)', 'SLOPE(SlopeStatus=6)',
                                               'Rumble(Kind=0x13, StartFrame=0)', 'QUAKE(Kind=4)',
                                               'FRAME(Frames=%d)' % LAUNCH_ON, 'Rumble(Kind=0x12, StartFrame=0)',
                                               'QUAKE(Kind=5)'],
        ('game', SPECIAL_AIR_LW_HIT): weak_game(g),
        ('effect', SPECIAL_AIR_LW_HIT): copy_script(files['effect'], 'throwf'),
        ('sound', SPECIAL_AIR_LW_HIT): copy_script(files['sound'], 'throwf'),
        ('expression', SPECIAL_AIR_LW_HIT): copy_script(files['expression'], 'throwf'),
        ('game', 'attack13'): jab,
        ('game', 'specialsjumpend'): sj,
    }


def build_body_acmd(acmd_in, out, game_base=None):
    """the body's 4 files: ACMD_IN's (game.bin: game_base when given) with the scripts above written; each checked to
    differ from its base only in those"""
    d = open(os.path.join(acmd_in, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    files = {k: acmd.ACMDFile.load(AB.path(acmd_in, k, game_base)) for k in AB.KINDS}
    sc = body_scripts(files)
    mine = {k: set() for k in AB.KINDS}
    for (kind, slot), lines in sc.items():
        h = mt[slot] if isinstance(slot, int) else acmd.crc(slot)
        files[kind].scripts[h] = [cmd(t) for t in lines] + [acmd.Command(acmd.END)]
        mine[kind].add(h)
    os.makedirs(out, exist_ok=True)
    for k, f in files.items():
        f.save(os.path.join(out, k + '.bin'))
        AB.check_only(AB.path(acmd_in, k, game_base), os.path.join(out, k + '.bin'), mine[k], 'gigamac_up_special')
    return files, mt


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--acmd', required=True)
    ap.add_argument('--pac', required=True)
    ap.add_argument('--model', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--game-base', help='the body game.bin to start from instead of ACMD_IN/game.bin (the user\'s '
                    'hand-edited one, tools/gigamac_acmd_base.py)')
    a = ap.parse_args()
    build_body_acmd(a.acmd, os.path.join(a.out, 'script', 'animcmd', 'body'), a.game_base)
    pac = omo.pac_read(a.pac)
    bones = omo.vbn_read(os.path.join(a.model, 'model.vbn'))
    os.makedirs(os.path.join(a.out, 'motion', 'body'), exist_ok=True)
    omo.pac_write(os.path.join(a.out, 'motion', 'body', 'main.pac'), body_pac(pac, bones))
    for root, _d, fs in os.walk(a.out):
        for f in sorted(fs):
            p = os.path.join(root, f)
            print('%8d %s' % (os.path.getsize(p), os.path.relpath(p, a.out)))


if __name__ == '__main__':
    main()
