#!/usr/bin/env python3
"""Giga Mac v23 - v28.2 (fighters/gigamac/README.md "GigaMac v23", "GigaMac v25"): his down special in his compiled MSC, frame by frame in the
neutral special test's simulator (tools/gigamac_nspecial_msc_test.py NSim: the air run test's status flow, the MSC
interpreter, the kinetics mocked, AttackModule recorded and the boxes out simulated), with the other fighters as player
slots (their place, status, situation, hitstun; position / status / SLOT_FACE writes recorded), and Giga Mac
Platinum's own MSC (fighters/gigamac/weapons/platinum.c) run the same way against a mocked owner.

  python3 tools/gigamac_dspecial_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--article PLATINUM.mscsb]
        [--acmd IN_DIR OUT_FIGHTER] [--game-base GAME.bin] [--main-pac IN_MAIN.pac] [--common-fx COMMON_FX]
        [--own-fx DATA/fighter/gigamac/effect/gigamac]

  --article: the stand's compiled MSC (with fighters/gigamac/weapons/platinum.c)
  --acmd:    IN_DIR his body animcmd before v23 (+ motion.mtable), OUT_FIGHTER tools/gigamac_down_special.py's fighter
             folder (its body / weapon scripts, motions and model)
  --main-pac: his main.pac before v23 (the slam / landing / stand motions' sources)
  --game-base: (v24) the game.bin the tool started from instead of IN_DIR's (tools/gigamac_acmd_base.py: the user's
             hand-edited one): the reference for the scripts the tool doesn't write

Frames are move frames: frame 1 is the down special's main (the B press); the stand is made there (gm_pl_t 1).
Checked (G: the ground move and the stand's pull, A: the air slam, P: the stand's MSC, S: its scripts / motions / model):
- G1 the summon: the article (index 4) made once on frame 1, its code (VAR_24 73, its check VAR_29 7349; v23: VAR_24 1) and place (VAR_26 / 27: 14 ahead, his
  feet) and mode (VAR_25 0); SpecialLw (0x285) at rate 2.25, Wait asked for on frame 30 (actionable 31); stopped in
  place;
- G2 the tap: special let go: mode 1 on frame 8; the fighters in the area chosen on frame 9 (the hit is the stand's
  frame 10), pulled frames 11 - 16: each frame at most 14 / 6 toward the point (12 ahead of the stand), 14 at most in
  all, one already near it ends there; on the ground X only, in the air X and Y;
- G3 the hold: special held to frame 8: mode 2 (the article's VAR_25), chosen on frame 29, pulled frames 31 - 40 to
  the point exactly whatever the distance (in the air: X and Y);
- G4 the area: the capsule (12 behind to 64 ahead of the stand, 24 up, radius 26 + 2 for the body, the fighter's point
  6 above its feet): in front / behind him / just under his feet in; past its reach / far above / far under it out;
  Giga Mac himself never;
- G5 the ledge: a fighter at the ledge (CliffWait 0x74, the tether's hang, situation 1) never pulled; one catching it
  mid-pull let go;
- G6 through invincibility and shields: a shielding fighter (guard 0x1B) pulled as any;
- G7 facing: SLOT_FACE (0x0F0003CE) written every pull frame for every pulled fighter: + slot to face right when he is
  to its right, - slot else;
- G8 hitstun / tumble: a fighter in hitstun (its HITSTUN > 0) or tumble (DamageFall 0x4C) before the hit: DamageFly
  (0x47) written to its status on the first pull frame, once; the others not;
- G9 the lockout: gm_dl_ok() 0 on the ground while the stand is out (tap 42 / hold 66 frames), 1 in the air (the slam
  doesn't use the stand) and after; a KO ends it; every entry point to 0x155 in the source behind gm_dl_ok();
- A1 the slam's startup: SpecialAirLw (0x28D) at rate 1, no stand, his X speed x 0.6, a hop (+1.4, gravity 0.15); no
  box before frame 18;
- A2 the body hit from frame 18: ids 0 (ahead, FacingRestrict 3) / 1 (behind, 4): 12 %, 45, KBG 75, BKB 45, shield
  damage 0, no rehit, Ground/Air 3; made once (one hit a target per slam);
- A3 the fall: gravity 0.35, at most 5 a frame, X x 0.985 a frame, the slam's last pose held (rate 0 at its frame 26);
  off stage 600 frames: still 0x155, the body hit still out, no status asked for;
- A4 the landing: SpecialLwHit (0x289), the body hit gone, the landing hit (ids 2 / 3: Ground/Air 1, 120 degrees,
  FacingRestrict 3 / 4, 2 up, radius 4, 26 ahead / behind) for 2 frames; Wait asked for 40 frames after (end lag);
  landing in the startup: no landing hit, the same lag;
- A5 out of the slam: his gravity / max fall / air control back, the air X cap flag (0x20000044) set in it and clear
  after;
- P1 (--article) the stand's MSC: no owner: (v24) shown from frame 1 in TapR's first pose held (rate 0), not placed,
  removed after 120 frames (v23: hidden, 10); v23's code 1, 73 without the check, the check alone, 73.4: not his; the
  owner found (v24: the slot with VAR_24 73 +- 0.25 and VAR_29 7349, whatever its KIND reads; the nearest), its code
  taken, TapR (facing right) / TapL, placed at VAR_26 / 27 + 9 / -6 every frame, Hold from
  the same frame once VAR_25 is 2, removed at its motion's end (40 / 64 frames) or when he is KO'd; v24: his facing as
  it is made (set_lr, update_rot_y_lr; kept when he turns later), scale 1.363 each time it is placed;
  its report (his VAR_28 = 3) on the frame it finds him and sets its motion, none with no owner;
- S1 (--acmd) the scripts: body 0x285 / 0x289 / 0x28D (v23 - v27: and 0x291) as tools/gigamac_down_special.py writes them (no hitbox:
  the MSC's), every other script as IN_DIR's; the stand's 4 (motion.mtable order), its hit (frame 10 / 30, the capsule,
  2 %, BKB 10, KB 10 / 10, HitstunMul -24, shield damage 0 (never negative), DisableHitlag, Hitbox_Hold 2, gone after
  2; v24: in its frame, x 1.363 + 9 up = the area); every command formats and parses back; the files re-encode to
  themselves; v24 (fx_checks) the effects: the flash and the wind's streaks only, white / gray, each aimed at the
  stand's chest, each gust's streaks later and nearer, from both sides inside the area, from frame 9 / 10 through the
  pull, at most 20 at once; the L scripts the R ones;
- S2 (--acmd) the motions: the slam (27 frames) and landing (40) in main.pac, the rest as IN's; the stand's 4 (40 / 64
  frames: gm_pl_len - 2), Tap and Hold the same on frames 0 - 9; v24 (pose_checks): L = R, upright, the chest 30
  off its facing, the legs hanging, the bob, its boots at his knees, the arms spread at the inhale (v28: the pump of
  his Down Taunt, AppealLwR 46 - 54, landing on the hit's motion frame, then its held guard); the model: the
  expression
  meshes hidden, every material but the eyes' alpha-blended, every texture id the article's (0x40C948xx) and in its
  model.nut, the colour textures semi-transparent; v24: the hair (texture 0) near-black.

v25 (README "GigaMac v25"; the numbers above are v23's where these differ): the tap's hit and its pull's first frame on
move frame 26 (pulled 26 - 33: 30 over 8 frames, toward the point, a fighter nearer it ends there), his stance slowed
from the decision to the hit (his motion frame ~20 at it), Wait asked on 46 (actionable 47); the hold's hit 58 (pulled
58 - 67), Wait on 30 (actionable 31); the tap's area to 96 ahead (the hold's 64); the stand out 56 / 156 frames
(lockout 58 / 158), its removal writing his VAR_28 0; SLOT_FACE toward the stand (G7); no status written to anyone
(G8: v23's DamageFly write relaunched tumbling fighters from their earlier hit); HitstunMul -17 (21 frames of stun);
G10 the hold's window: standing / dash / pivot grab and shield (GuardOn) refused (gm_hold_blocked, func_16, func_49)
from the stand's report until the pull starts (frame 58) or the stand is gone; the dodges, the side special, jump,
walk free; the tap never blocked; G11 Walk / a jump / a shield after the window from frame 32: still pulled 58 - 67;
A4 the landing: a box (FacingRestrict 3 ahead / 4 behind, Ground/Air 1, radius 7 on the fighter) for each opponent on
the floor he lands on however far (180 / 150), walked along by the line test (a mock of the exe's: DSim.stage's
floor segments), none on a platform above, on separate ground past a gap, in the air or at the ledge; facing left
mirrored; landing on a platform: only who stands on it; up a slope: hit.

v26 (README "GigaMac v26"; the user: "Held down special's pull effect sometimes doesn't happen and seems smaller than
the pull hitbox"): S1 the stand's 4 effect scripts empty (its flash and wind are its MSC's); P2 (--article) the wind
made by the stand's MSC (pl_gust, EffectModule 0x272C: PtcCommonMagicpotWind on bone 0, flag 1, coloured) on every
path: tapped (its schedule exactly, the summon flash once on frame 1, nothing past the pull's last frame 33); held,
the switch read on frames 5 - 12 (the tap's gusts before it, the hold's from it, every 3 frames from 9 through 67:
gusts started during the pull 58 - 67); his VAR_25 back to 0 / 1 later (let go, a reset): the same; facing left,
near the ledge, on a platform: the same requests (bone 0's frame); found late (frames 4 / 8 / 11: its own count, the
hold's gusts in full); KO'd mid-way: none after; no owner: no effect; a second stand during the first's linger: its
own full wind, the first's unchanged; at most 12 out at once. P3 the extent: each mode's pieces span the hitbox's
reach end to end (ahead: Z1 + radius, 122 tapped / 90 held; behind: radius - Z0, 38), set out at their far ends,
blowing inward, travelling to their near ends, inside the capsule's height, size 1+; with --common-fx (the common
bank, .ptcl / .efc without the extension) one round's rings simulated by tools/fx_render.py cover 90 %+ of the reach.

v28 (README "GigaMac v28"; the user: "make the wind gust one full big gust that extends far and is large", "the pull
doesn't work on opponents on platforms above Giga Mac", "make the hold version have more range", "do the end pump of
Down Taunt"): P2 one gust on the pump's landing (the hit's motion frame: tap 25, hold 57), its request then its stretch
(EffectModule 0x30 for the handle, 0x19 its X / Y / Z scale) on every path; P3 it starts at the area's far end on the
capsule's axis, blows -Z through the stand, stretched to reach -38 behind, as wide as its request; with --common-fx its
rings cover 90 %+ of the reach and reach out past the capsule's radius. G12 other floors: VAR_2 the grounded targets
standing more than 3 above / under his floor (a platform above: 24.1 and 40; him on a platform: one on the main floor
8 under), pulled X as on the ground (the tap's 30 at most) and Y the rest of the way to his floor evenly, GROUND 0 every
pull frame, on the last put on the floor under them (GROUND 1, its height) or falling with none (situation 2, GROUND
5); the same level (his floor, a platform 2 over it), airborne targets and ones out of the area (him 24.1 up: the main
floor under him) as before; tap and hold. G4 the hold's reach 110 (v23 - v27: 64; the area's far end 151 ahead of
him). S2 the pump (AppealLwR's own local rotations at 46 / 54 / the end, the fist raised to the head and pulled down).

v28.2 (README "GigaMac v28.2"; the user: "make the held down special hit from anywhere in front of Giga Mac", "Except
for far below him", "make Giga Mac Platinum follow Giga Mac", "make it smaller by a bit", "make Platinum disappear when
Giga Mac is hit", "more and larger wind on the same axis as fighters that covers a large area"): B the hold takes anyone
ahead of him at any distance (50 / 136 / 200 / 300 on his floor, both facings; on a platform 60 up; 200 up in the air;
three at once), its pull 10 frames or more (12.5 a frame at most to the farthest, VAR_31), 40 at most (800 ahead);
the tap unchanged. C not more than 40 under his feet (30 / 40 under taken, 50 / 150 not; from a platform), not level
or behind (both facings), the ledge / tether / KO'd exclusions; his place and facing at the pull's start. D the stand's
place eases 0.4 of the way to 14 ahead of him a frame, 21 from him at most (walking, dashing, jumping, off a ledge,
moving fast), its facing its own; the pull's point from where it is then. E he is hit: damage up (armour too), a grab /
capture / damage / KO status (his MSC's or the exe's), the guard point's flag: his VAR_28 9, his state cleared, the pull
stopped (a lifted target settled) on his next frame (in hitlag); a shield, dodges, healing, a hit before the move: not.
P2 the wind in waves (every WIND_EVERY = 13 frames through the pull), P3 the pieces' world layout (two heights, along the stage, rings
upright, 2 - 125 / 2 - 292 covered; simulated with --common-fx), P4 the stand's vanish (its hit and wind gone, the
flash, VAR_28 0, a 6-frame shrink; told before it found him), P5 it follows VAR_26 / 27, its waves where it is. S the
stand x 0.85 (1.159, lifted 8.35), its hit's world numbers unchanged, the hold's hit out 42 frames. H (the user: "make
Platinum's hold version have less time before pulling"): the hold's hit / pull's first frame 58 -> 39 (HIT_HOLD; the
stand's frame 57 -> 38), its pull 39 - 48, the stand out 137 frames (lockout 139); every hold check above runs on it
(G3 / G10 - G12 / B / E / P2 - P4), the pump landing on the stand's 38 (P2 / S1).
C (v28.5): the pull's cone his own grey bank's 0x3490000 (tools/gigamac_grey_cone.py); with --own-fx its bank read
(entry, set, model, the greys, effect_ref_check's model checks) and, with --common-fx, drawn next to 0x1000001.
"""
import math
import os
import re
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402
import gigamac_nspecial_msc_test as ns  # noqa: E402
import rolloff_hold_test as rh  # noqa: E402

f2i, i2f = ar.f2i, ar.i2f
FAILS = []
MSC = None
SW, SLW_HIT, SAIR, SAIR_HIT = 0x285, 0x289, 0x28D, 0x291
LEN = {SW: 63, SLW_HIT: 40, SAIR: 27}
RATE = 2.25
AHEAD, FRONT, TAP_D, TAP_N, HOLD_N = 14.0, 12.0, 30.0, 8, 10        # v25: the tap 30 over 8 (v23: 14 over 6)
DECIDE, HIT_TAP, HIT_HOLD, LEN_TAP, LEN_HOLD = 8, 26, 39, 61, 76  # move frames (v25 - v28.1: 8, 26, 58, 58, 158;
# v23: 10, 30, 42, 66); v28.2: the hold's hit / pull 58 -> 39 (the user: "less time before pulling"), LEN 58 / 139;
# v28.3 (the user: "make Platinum fade away shortly after down special finishes the pull"): gm_pl_len = the hit + the
# pull's frames + FADE_AFTER + FADE_FRAMES + 1: tap 61, hold 76 with its 10-frame pull (106 with 40)
FADE_AFTER, FADE_FRAMES = 10, 16    # v28.3: the fade (platinum.c pl_fade_out, tools/gigamac_down_special.py)
TAP_MOT, HOLD_MOT = 60, 137         # v28.3: the stand's motions' frames (v28.2: 56 / 137)
DEPTH = 16.0                        # v28.3: its model this far behind the article (world -Z); the article at Z 0
Z0, Z1, CY, R, MARGIN, BODY = -12.0, 96.0, 24.0, 26.0, 2.0, 6.0     # v25: Z1 the tap's (v23: 64, the hold's still)
Z1_HOLD = 110.0                     # v28: the hold's reach 1.5 x (v23 - v27: 64)
TAP_ACT, HOLD_ACT = 47, 31          # v25: actionable (Wait asked the frame before)
STUN = 21                           # v25: the pull's stun (HitstunMul -17 on KB 10: 10 x 0.4 + 17)
HOLD_GAP = 90                       # v25: the hold's stand stays this long after its pull
STAND_S, LIFT = 1.159, 8.35                 # v28.2: the stand's scale (v24 - v28.1: his 1.09 x 1.25 = 1.363, now x 0.85)
                                            # and lift over his floor (v24: 9; its boots kept at his knees)
STAND_S_V28 = 1.363
BELOW_MAX, PULL_SPEED, PULL_MAX = 40.0, 12.5, 40   # v28.2: the hold's search / pull (gigamac.c gm_ds_*)
FOLLOW_K, LAG_MAX = 0.4, 1.5        # v28.2: the stand's follow (gm_pl_follow_k / gm_pl_lag_max)
FADE_N, FADE_TO = 6, 0.2            # v28.2: its vanish (platinum.c pl_fade_n, tools/gigamac_down_special.py PL_FADE_*)
START, KEEP, DRAG, HOP, HOP_G, FALL_G, FALL_MAX, SLAM_END = 20, 0.6, 0.985, 1.4, 0.15, 0.35, 5.0, 26.0
# v28.3 (the user: "The falling hitbox should also be timed to the punch"): START 20 (v23 - v28.2: 18): the punch,
# SpecialAirLw's motion frame 19 (his right fist fully out ahead)
PUNCH_MF = 19
BKB_BODY, BKB_LAND = 70, 85         # v28.3 (the user: "more knockback (at least a bit more than enough to send into
#                                     tumble)"; v23 - v28.2: 45 / 60)
LAND_LAG = 40
SLOT_FACE = 0x0F0003CE
FLY = 0x47
OWN_FX = None                       # v28.5 (--own-fx DIR): his bank as installed (fighter/gigamac/effect/gigamac/)
FX_BANK = None                      # v26 (--common-fx): common.010d0000 (its .ptcl / .efc): the wind simulated (P3)


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail and not good else ''))
    if not good:
        FAILS.append(what)


def f32(v):
    return struct.unpack('>f', struct.pack('>f', v))[0]


def near(a, b, e=1e-3):
    return abs(a - b) <= e


class DSim(ns.NSim):
    """NSim with player slots: slot 0 is Giga Mac, others {x, y, st, sit, hs, kind}"""
    def __init__(self, path, cpath, floor=-1e9):
        ns.NSim.__init__(self, path, cpath, floor=floor)
        ar.LEN.update(LEN)
        self.others = {}
        self.writes, self.faces, self.status_w, self.articles = [], [], [], []
        self.gnd_w, self.sit_w = [], []
        self.my_st = None
        self.dmg = 0.0
        # v25: the stage's floors for the line test (exe_v46v_line: LINE_X0 / Y0 / X1 / Y1 0x0f0003d0 - 3d3, LINE_TEST
        # 0x0f0003d4 = Space + 2 x Floors; hit 3d4, distance 3d5, the point 3d6 / 3d7, its kind 3d8 (1 a floor))
        self.stage = [(-1000.0, floor, 1000.0, floor)] if floor > -1e8 else []
        self.line_tests = 0

    def add(self, s, x, y, st=0x0, sit=0, hs=0.0, kind=0x3):
        self.others[s] = dict(x=x, y=y, st=st, sit=sit, hs=hs, kind=kind)

    def oslot(self, v):
        if 0x0f000020 <= v < 0x0f000040:
            s, q = divmod(v - 0x0f000020, 4)
            if s == 0:
                return {0: self.x, 1: self.y, 2: 0.0, 3: 1.0}[q]
            o = self.others.get(s)
            return 0.0 if o is None else {0: o['x'], 1: o['y'], 2: 0.0, 3: 1.0}[q]
        if 0x0f000040 <= v < 0x0f0000a0 and (v - 0x0f000040) % 8 == 0:
            t = (v - 0x0f000040) // 8
            o = self.others.get(t - 3) if t >= 4 else None
            return o['hs'] if o else 0.0
        if v == 0x0f0000a2:
            return float(self.my_st if self.my_st is not None else self.G('global4'))
        if 0x0f0000a0 <= v < 0x0f000100:
            t, q = divmod(v - 0x0f0000a0, 8)
            if t == 3:
                return float({2: self.G('global4'), 5: 0x49}.get(q, 0))
            o = self.others.get(t - 3) if t >= 4 else None
            return float({2: o['st'], 5: o['kind']}.get(q, 0)) if o else 0.0
        if 0x0f000100 <= v < 0x0f000200:
            t, q = divmod(v - 0x0f000100, 0x20)
            o = self.others.get(t - 3) if t >= 4 else None
            if q == 0x16:
                return float(o['sit']) if o else float(self.sit)
            if q == 0x17 and t == 0:
                return self.dmg                                 # v28.2: his damage % (SELF_DAMAGE 0x0f000117)
            return 0.0
        return None

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x20:                                                   # ArticleModule
            self.articles.append((self.frame(), tuple(a)))
            return 0
        if sid == 0x17 and len(a) > 1 and not (0x0f000300 <= a[1] < 0x0f000400):
            v = self.oslot(a[1])
            if v is not None:
                return f2i(v)
        if sid == 0x16 and op == 0 and 0x0f0003d0 <= a[2] <= 0x0f0003d4:
            self.floats[a[2]] = i2f(a[1])
            if a[2] == 0x0f0003d4:
                self.line_test()
            return 0
        if sid == 0x16 and op == 0:
            v, at = i2f(a[1]), a[2]
            if at == SLOT_FACE:
                self.faces.append((self.frame(), v))
                return 0
            if 0x0f000024 <= at < 0x0f000040:
                s, q = divmod(at - 0x0f000020, 4)
                self.writes.append((self.frame(), s, q, v))
                if s in self.others and q in (0, 1):
                    self.others[s]['xy'[q]] = v
                return 0
            if 0x0f0000a0 <= at < 0x0f000100 and (at - 0x0f0000a0) % 8 == 2:
                self.status_w.append((self.frame(), (at - 0x0f0000a0) // 8 - 3, v))
                return 0
            if 0x0f0000a0 <= at < 0x0f000100 and (at - 0x0f0000a0) % 8 == 6:     # v28: GROUND (its collision)
                sl = (at - 0x0f0000a0) // 8 - 3
                self.gnd_w.append((self.frame(), sl, v))
                if sl in self.others:
                    self.others[sl]['gnd'] = v
                return 0
            if 0x0f000100 <= at < 0x0f000200 and (at - 0x0f000100) % 0x20 == 0x16:  # v28: SITUATION
                sl = (at - 0x0f000100) // 0x20 - 3
                self.sit_w.append((self.frame(), sl, v))
                if sl in self.others:
                    self.others[sl]['sit'] = int(v)
                return 0
        return ns.NSim.sys(self, sid, a)

    def line_test(self):
        """the nearest floor segment the line crosses (the mock of the exe's line test, floors only)"""
        self.line_tests += 1
        x0, y0, x1, y1 = (self.floats.get(0x0f0003d0 + k, 0.0) for k in range(4))
        best = None
        for sx0, sy0, sx1, sy1 in self.stage:
            dx, dy, ex, ey = x1 - x0, y1 - y0, sx1 - sx0, sy1 - sy0
            den = dx * ey - dy * ex
            if abs(den) < 1e-12:
                continue
            t = ((sx0 - x0) * ey - (sy0 - y0) * ex) / den
            u = ((sx0 - x0) * dy - (sy0 - y0) * dx) / den
            if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0 and (best is None or t < best):
                best = t
        for k in range(4, 9):
            self.floats[0x0f0003d0 + k] = 0.0
        if best is not None:
            hx, hy = x0 + best * (x1 - x0), y0 + best * (y1 - y0)
            self.floats.update({0x0f0003d4: 1.0, 0x0f0003d5: math.hypot(hx - x0, hy - y0), 0x0f0003d6: hx,
                                0x0f0003d7: hy, 0x0f0003d8: 1.0})

    def frame(self):
        """the move frame: a step's is its index + 1 (frame 1 is the down special's main, run by the test's shift
        before the first step, at the end of the press frame); outside a step (the first shift), 1"""
        b = getattr(self, 'base', 0)
        return self.cur - b + 1 if self.in_step else len(self.trace) - b + 1

    def var(self, n):
        return self.floats.get(0x0f000300 + n, 0.0)

    def call(self, name):
        return self.vm.call(self.fn[name])


def ground(c, held=False, others=()):
    s = DSim(MSC, c, floor=0.0)
    s.shift(0x0)
    for o in others:
        s.add(*o)
    s.held = {1} if held else set()
    s.trace_from = len(s.trace)
    s.base = len(s.trace)
    s.shift(0x155)
    return s


def run(s, n, **kw):
    return [s.step(**kw) for _ in range(n)]


def pulls(s, slot):
    return [(f, q, v) for f, sl, q, v in s.writes if sl == slot]


# ---------------------------------------------------------------- G
def g_checks(c):
    s = ground(c)
    check('G1 the article made once, on frame 1, index 4', s.articles == [(1, (0x2710, 4))], str(s.articles))
    check('G1 its code / place / mode: VAR_24 73 and its check VAR_29 7349 (v24; v23: VAR_24 1), VAR_26 = x + 14, '
          'VAR_27 = y, VAR_25 0',
          s.var(24) == 73.0 and s.var(29) == 7349.0 and near(s.var(26), s.x + AHEAD) and near(s.var(27), s.y) and
          s.var(25) == 0.0, str((s.var(24), s.var(29), s.var(26), s.var(27), s.var(25))))
    check('G1 SpecialLw at rate 2.25', s.motion == SW and near(s.rate, RATE), str((s.motion, s.rate)))
    tr = run(s, 60, held=set())
    asked = [f for f, st in s.asked if st == 0x0 and f > 1]
    check('G1 the tap: Wait asked for on frame %d (actionable %d; v25, v23: 31)' % (TAP_ACT - 1, TAP_ACT),
          asked[:1] == [TAP_ACT - 1], str(s.asked))
    check('G1 stopped in place', all(r['x'] == 0.0 for r in tr[:TAP_ACT - 2]))
    check('G1 the article not made again', len(s.articles) == 1)
    mf = {r['f'] if 'f' in r else i + 1: r['mf'] for i, r in enumerate(tr)}
    check('G1 v25 the tap\'s stance slowed from the decision to the hit: his motion frame at the hit (%d) %.2f, '
          'the hold\'s %.2f' % (HIT_TAP, mf.get(HIT_TAP - 1, -1), 0.0), 15.0 < mf.get(HIT_TAP - 1, 0) < 25.0,
          str([round(mf.get(k, -1), 2) for k in (7, 8, 9, 20, 25, 26, 27, 40)]))
    s = ground(c, held=True)
    run(s, 7, held={1})
    run(s, 40, held=set())
    asked = [f for f, st in s.asked if st == 0x0 and f > 1]
    check('G1 the hold: Wait asked for on frame %d (actionable %d, before the pull on %d)' % (
        HOLD_ACT - 1, HOLD_ACT, HIT_HOLD), asked[:1] == [HOLD_ACT - 1], str(s.asked))

    # G2 the tap: a ground fighter 80 ahead, one in the air 90 ahead and 30 up, one right next to the point
    gx = 0.0
    sx = gx + AHEAD
    px = sx + FRONT
    s = ground(c, others=[(1, 80.0, 0.0), (2, 90.0, 30.0, 0xe, 2), (3, px + 1.0, 0.0)])
    run(s, 6, held=set())
    check('G2 mode undecided to frame 7', s.var(25) == 0.0)
    run(s, 1, held=set())
    check('G2 tap: mode 1 on frame 8', s.var(25) == 1.0, str(s.var(25)))
    run(s, 50, held=set())
    p1 = pulls(s, 1)
    fr1 = sorted(set(f for f, q, v in p1))
    check('G2 pulled frames %d - %d (v25: the hit and the pull\'s first frame on move frame %d; v23: 11 - 16)' % (
        HIT_TAP, HIT_TAP + TAP_N - 1, HIT_TAP), fr1 == list(range(HIT_TAP, HIT_TAP + TAP_N)), str(fr1))
    check('G2 ground: X only', all(q == 0 for f, q, v in p1), str(p1[:3]))
    xs = [80.0] + [v for f, q, v in p1 if q == 0]
    steps = [xs[i] - xs[i + 1] for i in range(len(xs) - 1)]
    check('G2 each frame %g / %d toward the point' % (TAP_D, TAP_N), all(near(d, TAP_D / TAP_N) for d in steps),
          str(steps))
    check('G2 %g in all (v25: v23\'s 14 x 2.14)' % TAP_D, near(80.0 - s.others[1]['x'], TAP_D), str(s.others[1]['x']))
    p2 = pulls(s, 2)
    check('G2 air: X and Y', {q for f, q, v in p2} == {0, 1})
    d0 = math.hypot(90.0 - px, 30.0 - 0.0)
    d1 = math.hypot(s.others[2]['x'] - px, s.others[2]['y'] - 0.0)
    check('G2 air: %g nearer the point' % TAP_D, near(d0 - d1, TAP_D, 1e-2), '%g -> %g' % (d0, d1))
    check('G2 one near the point ends there', near(s.others[3]['x'], px), str(s.others[3]['x']))

    # G3 the hold
    s = ground(c, held=True, others=[(1, 80.0, 0.0), (2, -20.0, 30.0, 0xe, 2), (3, 30.0, 0.0)])
    run(s, 7, held={1})
    check('G3 hold: mode 2 on frame 8 (the article\'s VAR_25)', s.var(25) == 2.0, str(s.var(25)))
    run(s, 80, held=set())
    p1 = pulls(s, 1)
    fr1 = sorted(set(f for f, q, v in p1))
    check('G3 pulled frames %d - %d (v25; v23: 31 - 40)' % (HIT_HOLD, HIT_HOLD + HOLD_N - 1),
          fr1 == list(range(HIT_HOLD, HIT_HOLD + HOLD_N)), str(fr1))
    check('G3 to the point exactly (ground: X)', near(s.others[1]['x'], px) and s.others[1]['y'] == 0.0,
          str(s.others[1]))
    check('G3 v28.2 behind him (20 behind, in the air): not taken (the hold takes the ones ahead of him alone; v25 - '
          'v28.1: in the area behind, pulled)', not pulls(s, 2) and s.others[2]['x'] == -20.0, str(s.others[2]))
    xs = [80.0] + [v for f, q, v in p1 if q == 0]
    steps = [xs[i] - xs[i + 1] for i in range(len(xs) - 1)]
    check('G3 an even pull (linear)', all(near(d, steps[0]) for d in steps), str(steps))
    check('G3 near one: there too', near(s.others[3]['x'], px))

    # G4 the area
    def pulled(o, held=False):
        s = ground(c, held=held, others=[o])
        run(s, 8, held={1} if held else set())
        run(s, 60, held=set())
        return bool(pulls(s, o[0]))
    ax0, ax1 = sx + Z0 - R - MARGIN, sx + Z1 + R + MARGIN
    check('G4 in front (60 ahead) in', pulled((1, 60.0, 0.0)))
    check('G4 behind him (10 behind, on his floor) in', pulled((1, -10.0, 0.0)))
    check('G4 20 behind on his floor out (the area\'s back end is 2 ahead of him, 24 up)', not pulled((1, -20.0, 0.0)))
    check('G4 just under his feet (5 under) in', pulled((1, 30.0, -5.0, 0xe, 2)))
    check('G4 the far end in (%g)' % (ax1 - 1), pulled((1, ax1 - 1.0, CY - BODY)))
    check('G4 past its reach out (%g)' % (ax1 + 1), not pulled((1, ax1 + 1.0, CY - BODY)))
    check('G4 behind past it out (%g)' % (ax0 - 1), not pulled((1, ax0 - 1.0, CY - BODY)))
    check('G4 far above out (y 60)', not pulled((1, 30.0, CY + R + MARGIN - BODY + 1.0, 0xe, 2)))
    check('G4 far under out (y -30)', not pulled((1, 30.0, CY - R - MARGIN - BODY - 1.0, 0xe, 2)))
    s = ground(c)
    run(s, 60, held=set())
    check('G4 Giga Mac himself never', not pulls(s, 0) and not [w for w in s.faces])

    # G5 the ledge
    check('G5 CliffWait never pulled', not pulled((1, 40.0, -10.0, 0x74, 1)))
    check('G5 a tether hang never pulled', not pulled((1, 40.0, -10.0, 0xf4, 2)))
    check('G5 situation 1 never pulled', not pulled((1, 40.0, -10.0, 0xe, 1)))
    s = ground(c, others=[(1, 60.0, 0.0, 0xe, 2)])
    run(s, HIT_TAP + 1, held=set())
    n0 = len(pulls(s, 1))
    s.others[1]['st'] = 0x73
    run(s, 10, held=set())
    check('G5 one catching it mid-pull let go', n0 > 0 and len(pulls(s, 1)) == n0, '%d -> %d' % (n0, len(pulls(s, 1))))

    # G6 shields
    check('G6 a shielding fighter pulled', pulled((1, 40.0, 0.0, 0x1b, 0)))

    # G7 facing, G8 no status written (v25)
    s = ground(c, others=[(1, 60.0, 0.0), (2, -16.0, 0.0), (3, 70.0, 10.0, 0x46, 2, 12.0), (4, 80.0, 30.0, 0x4c, 2),
                          (5, 8.0, 0.0)])
    run(s, 50, held=set())
    want = []
    for f in range(HIT_TAP, HIT_TAP + TAP_N):
        for sl in (1, 2, 3, 4):
            want.append((f, sl))
    got = [(f, int(abs(v)) - 1) for f, v in s.faces]
    gg = sorted(g for g in got if g[1] != 5)
    check('G7 SLOT_FACE every pull frame for every pulled fighter', gg == sorted(want),
          'extra %s missing %s' % (sorted(set(gg) - set(want))[:6], sorted(set(want) - set(gg))[:6]))
    first = {}
    for f, v in s.faces:
        first.setdefault(int(abs(v)) - 1, 1 if v > 0 else -1)
    last = {int(abs(v)) - 1: (1 if v > 0 else -1) for f, v in s.faces}
    check('G7 v25 faces the stand: past it -slot (left), behind him +slot (right); one between him and the stand '
          '(8) faces right, then left once pulled past it (to the point, 12 beyond)',
          first.get(1) == -1 and first.get(2) == 1 and first.get(3) == -1 and first.get(4) == -1 and
          first.get(5) == 1 and last.get(5) == -1, '%s %s' % (first, last))
    check('G8 v25 no status written to anyone (v23 wrote DamageFly 0x47 to the hitstun / tumbling ones on the first '
          'pull frame: it relaunched them from their earlier hit\'s speed; the stand\'s own hit gives the weak flinch '
          'with no launch)', s.status_w == [], str(s.status_w))

    # G9 the lockout
    s = ground(c)
    check('G9 locked on the ground from frame 1', s.call('gm_dl_ok') == 0)
    run(s, LEN_TAP - 2, held=set())
    check('G9 locked to the tap stand\'s end (frame %d)' % (LEN_TAP - 1), s.call('gm_dl_ok') == 0, str(s.var(0)))
    run(s, 1, held=set())
    check('G9 free after it (frame %d)' % LEN_TAP, s.call('gm_dl_ok') == 1, str(s.var(0)))
    s = ground(c, held=True)
    run(s, 8, held={1})
    run(s, LEN_HOLD - 10, held=set())
    check('G9 the hold: locked to frame %d' % (LEN_HOLD - 1), s.call('gm_dl_ok') == 0)
    run(s, 1, held=set())
    check('G9 the hold: free on frame %d' % LEN_HOLD, s.call('gm_dl_ok') == 1)
    s = ground(c)
    run(s, 5, held=set())
    s.sit = 2
    s.gset('global18', 2)
    check('G9 in the air: the slam free while the stand is out', s.call('gm_dl_ok') == 1)
    s = ground(c)
    run(s, 5, held=set())
    s.my_st = 0xb1
    run(s, 1, held=set())
    s.my_st = None
    check('G9 a KO ends it', s.var(0) == 0.0 and s.call('gm_dl_ok') == 1)
    src = open(c).read()
    ent = [m.start() for m in re.finditer(r'func_16\(0x155, 0x1\);', src)]
    ok = all('if (gm_dl_ok())' in src[e - 200:e] for e in ent)
    check('G9 every entry point (%d) behind gm_dl_ok()' % len(ent), len(ent) == 4 and ok)

    # G10 (v25) the hold's window: no grab, no shield from the hold's decision until the pull starts
    def blocked(s, st):
        s.vm.steps = 0
        return s.vm.call(s.fn['gm_hold_blocked'], [st]) != 0
    grabs, shield = (0x35, 0x37, 0x39), 0x1b
    free = (0x1f, 0x20, 0x21, 0x22, 0x153, 0xb, 0x1, 0x3, 0x0)
    s = ground(c, held=True)
    run(s, 7, held={1})
    check('G10 before the stand reports (his VAR_28 not 3): nothing blocked', not any(
        blocked(s, st) for st in grabs + (shield,)))
    s.floats[0x0f00031c] = 3.0                                  # the stand found him (pl_find's report)
    run(s, HOLD_ACT + 2 - 8, held=set())
    check('G10 frame %d (actionable): standing / dash / pivot grab (0x35 / 0x37 / 0x39) and shield (GuardOn 0x1B) '
          'blocked' % (HOLD_ACT + 2), all(blocked(s, st) for st in grabs + (shield,)))
    check('G10   spot dodge, rolls, air dodge (0x1F - 0x22), the side special (0x153, its command grab), jump, walk, '
          'dash, wait free', not any(blocked(s, st) for st in free))
    for flag in ('gm_hold_block_escape', 'gm_hold_block_airdodge', 'gm_hold_block_ss'):
        s.vm.steps = 0
        check('G10   %s() 0 (the switch kept off: the user\'s answer)' % flag, s.vm.call(s.fn[flag], []) == 0)
    src = open(c).read()
    m = re.search(r'void func_16\(int arg0, int arg1\)\n\{\n(.*?)\n\}', src, re.S)
    check('G10   func_16 (the generic status change, global11) returns first when gm_hold_blocked(its status)',
          bool(m and m.group(1).lstrip().startswith('if (gm_hold_blocked(arg0))')), m.group(1)[:80] if m else '')
    m = re.search(r'int func_49\(\)\n\{(.*?)\n\}', src, re.S)
    check('G10   the shield check (func_49) behind it: a held shield doesn\'t swallow other inputs (its condition, not '
          'func_16 alone)', bool(m and 'gm_hold_blocked(0x1b)' in m.group(1)), m.group(1)[:200] if m else 'no func_49')
    run(s, HIT_HOLD - 1 - (HOLD_ACT + 2), held=set())
    check('G10 frame %d (the last before the pull): still blocked' % (HIT_HOLD - 1),
          all(blocked(s, st) for st in grabs + (shield,)), str(s.var(0)))
    run(s, 1, held=set())
    check('G10 frame %d (the pull starts): grabs and shield back' % HIT_HOLD,
          not any(blocked(s, st) for st in grabs + (shield,)), str(s.var(0)))
    s = ground(c, held=True)
    run(s, 7, held={1})
    s.floats[0x0f00031c] = 3.0
    run(s, 30, held=set())
    s.floats[0x0f00031c] = 0.0                                  # the stand gone early (pl_remove's report)
    check('G10 the stand gone (VAR_28 0, pl_remove): grabs and shield back at once',
          not any(blocked(s, st) for st in grabs + (shield,)))
    s = ground(c)
    s.floats[0x0f00031c] = 3.0
    bad = []
    for k in range(LEN_TAP + 2):
        run(s, 1, held=set())
        if any(blocked(s, st) for st in grabs + (shield,)):
            bad.append(k + 2)
    check('G10 the tap: never blocked', not bad, str(bad[:5]))

    # G11 (v25) acting during the hold: the pull keeps working whatever he does
    for st, sit, name in ((0x1, 0, 'Walk'), (0xb, 2, 'a jump'), (0x1b, 0, 'shield after the window')):
        s = ground(c, held=True, others=[(1, 80.0, 0.0)])
        run(s, 7, held={1})
        run(s, HOLD_ACT + 1 - 8, held=set())
        s.sit = sit
        s.shift(st)
        run(s, 60, held=set())
        fr1 = sorted(set(f for f, q, v in pulls(s, 1)))
        check('G11 %s from frame %d: still pulled on %d - %d' % (name, HOLD_ACT + 1, HIT_HOLD, HIT_HOLD + HOLD_N - 1),
              fr1 == list(range(HIT_HOLD, HIT_HOLD + HOLD_N)), str(fr1))


# ---------------------------------------------------------------- G12 (v28) other floors, the hold's reach
PLAT = 24.1                         # Battlefield's side platforms' height in these tests


def plat_run(c, stage, others, held=False, my_y=0.0, frames=90, lr=1.0):
    """him standing at (0, my_y) facing right (lr) on `stage` (the line test's floor segments), the others placed; the
    whole move run; VAR_2 (the lifted targets) read after every frame"""
    s = DSim(MSC, c, floor=my_y)
    s.y = my_y
    s.lr = lr
    s.stage = list(stage)
    s.shift(0x0)
    for o in others:
        s.add(*o)
    s.held = {1} if held else set()
    s.trace_from = len(s.trace)
    s.base = len(s.trace)
    s.shift(0x155)
    masks = []
    for i in range(frames):
        s.step(held={1} if held and i < 7 else set())
        masks.append(int(s.var(2)))
    return s, masks


def g12_checks(c):
    hit = {False: HIT_TAP, True: HIT_HOLD}
    nn = {False: TAP_N, True: HOLD_N}
    px = AHEAD + FRONT                                       # the point (him at 0 facing right)
    main = (-80.0, 0.0, 80.0, 0.0)
    side = (20.0, PLAT, 60.0, PLAT)
    high = (60.0, 40.0, 100.0, 40.0)

    def path(s, sl):
        """per pull frame: (frame, x, y) after its first X / Y writes"""
        out = {}
        for f, q, v in pulls(s, sl):
            out.setdefault(f, {}).setdefault(q, v)
        return [(f, out[f].get(0), out[f].get(1)) for f in sorted(out)]

    for held in (False, True):
        nm = 'the hold' if held else 'the tap'
        h, n = hit[held], nn[held]
        frames = list(range(h, h + n))
        # above: the side platform (24.1) and a higher one (40), a grounded fighter on each; one on his floor; one in
        # the air over the platform
        s, masks = plat_run(c, [main, side, high], [(1, 40.0, PLAT), (2, 80.0, 40.0), (3, 50.0, 0.0),
                                                    (4, 45.0, PLAT + 10.0, 0xe, 2)], held=held)
        want = (1 << 1) | (1 << 2)
        bit = lambda sl: 1 << sl  # noqa: E731
        sel = h if held else h - 1              # v28.2: the hold's search on its pull's first frame (his place then)
        check('G12 v28 %s: VAR_2 the grounded fighters on a platform above (24.1, 40), set on frame %d (%s), cleared '
              'at the end; not the one on his floor or the airborne one'
              % (nm, sel, 'v28.2: the pull\'s first, the hold\'s search' if held else 'the one before the hit'),
              want in masks and set(masks) <= {0, want} and masks.index(want) == sel - 2, str(sorted(set(masks))))
        for sl, y0 in ((1, PLAT), (2, 40.0)):
            p = path(s, sl)
            ys = [y0] + [y for f, x, y in p]
            dy = [ys[i] - ys[i + 1] for i in range(len(ys) - 1)]
            check('G12 v28 %s: the one on the platform at %g pulled on frames %d - %d, X and Y: Y down evenly to his '
                  'floor (%s)' % (nm, y0, h, h + n - 1, ', '.join('%.2f' % y for y in ys[1:4]) + ' ...'),
                  [f for f, x, y in p] == frames and all(x is not None and y is not None for f, x, y in p) and
                  all(near(d, y0 / n, 1e-3) for d in dy), str(p[:3]))
            xs = [{1: 40.0, 2: 80.0}[sl]] + [x for f, x, y in p]
            if held:
                okx = near(xs[-1], px, 1e-3)
                what = 'to the point (%g) exactly' % px
            else:
                okx = all(near(xs[i] - xs[i + 1], TAP_D / TAP_N, 1e-3) or near(xs[i + 1], px, 1e-3)
                          for i in range(len(xs) - 1)) and near(xs[-1], max(px, xs[0] - TAP_D), 1e-3)
                what = 'as a grounded one: %g / %d a frame, %g at most, to %g' % (TAP_D, TAP_N, TAP_D, xs[-1])
            check('G12 v28 %s: its X %s' % (nm, what), okx, str(xs))
            g = [(f, v) for f, sl2, v in s.gnd_w if sl2 == sl]
            check('G12 v28 %s: its collision none (GROUND 0) on every pull frame, GROUND 1 on the last (put on the '
                  'floor under it: y %g)' % (nm, s.others[sl]['y']),
                  [f for f, v in g if v == 0.0] == frames and [(f, v) for f, v in g if v != 0.0] == [(h + n - 1, 1.0)]
                  and near(s.others[sl]['y'], 0.0, 1e-3), str(g))
            check('G12 v28 %s: its situation never written (it stays on the ground)' % nm,
                  not [w for w in s.sit_w if w[1] == sl], str(s.sit_w))
        check('G12 v28 %s: one on his floor as before (X only, its collision and situation untouched)' % nm,
              [f for f, x, y in path(s, 3)] == frames and all(y is None for f, x, y in path(s, 3)) and
              not [w for w in s.gnd_w + s.sit_w if w[1] == 3], str(path(s, 3)[:2]))
        check('G12 v28 %s: the airborne one over the platform as before (X and Y, never lifted: no collision write)'
              % nm, [f for f, x, y in path(s, 4)] == frames and all(y is not None for f, x, y in path(s, 4)) and
              not [w for w in s.gnd_w + s.sit_w if w[1] == 4] and near(s.others[4]['y'], 0.0, 1e-3)
              if held else not [w for w in s.gnd_w + s.sit_w if w[1] == 4], str(s.others[4]))
        check('G12 v28 %s: no status written to anyone' % nm, not s.status_w, str(s.status_w))

        # above, no floor under where it ends: his floor ends at 20 (the point 26 over a gap): falls (situation 2,
        # GROUND 5)
        s, masks = plat_run(c, [(-80.0, 0.0, 20.0, 0.0), side], [(1, 40.0, PLAT)], held=held)
        g = [(f, v) for f, sl2, v in s.gnd_w if sl2 == 1]
        check('G12 v28 %s: one taken off the platform with no floor where it ends (x %.1f, past his floor\'s end 20): '
              'falls on the last pull frame (situation 2, GROUND 5)' % (nm, s.others[1]['x']),
              s.sit_w == [(h + n - 1, 1, 2.0)] and g[-1] == (h + n - 1, 5.0) and s.others[1]['sit'] == 2,
              str((s.sit_w, g[-2:])))

        # below: him on a platform. At 24.1 a fighter on the main floor is out of the area (its point 6 up, the
        # area's 24 +- 28 over his floor: feet 10 under his floor at most); on a low one (8) it is in: lifted to his
        # floor and put on it
        s, masks = plat_run(c, [main, (-20.0, PLAT, 40.0, PLAT)], [(1, 60.0, 0.0)], held=held, my_y=PLAT)
        if held:
            p = path(s, 1)
            check('G12 v28.2 the hold: him on a platform at 24.1: one on the main floor under it (24.1 under his feet, '
                  'within %g) taken: lifted to his platform (y %.2f, x %.1f, GROUND 1)'
                  % (BELOW_MAX, s.others[1]['y'], s.others[1]['x']),
                  2 in masks and [f for f, x, y in p] == frames and near(s.others[1]['y'], PLAT, 1e-3) and
                  near(s.others[1]['x'], px, 1e-3) and [(f, v) for f, sl2, v in s.gnd_w if sl2 == 1][-1] ==
                  (h + n - 1, 1.0), str((p[:2], s.others[1])))
        else:
            check('G12 v28 %s: him on a platform at 24.1: one on the main floor under it out of the area (not pulled)'
                  % nm, not pulls(s, 1) and not masks.count(2), str(pulls(s, 1)[:2]))
        s, masks = plat_run(c, [main, (-20.0, 8.0, 40.0, 8.0)], [(1, 60.0, 0.0), (2, 30.0, 8.0)], held=held,
                            my_y=8.0)
        p = path(s, 1)
        g = [(f, v) for f, sl2, v in s.gnd_w if sl2 == 1]
        check('G12 v28 %s: him on a low platform (8): one on the main floor in VAR_2, lifted up to 8 evenly, put on '
              'his platform (GROUND 1, y %.2f, x %.1f); one beside him on it as before' % (
                  nm, s.others[1]['y'], s.others[1]['x']),
              2 in masks and set(masks) <= {0, 2} and [f for f, x, y in p] == frames and
              all(near(p[i][2], 8.0 * (i + 1) / n, 1e-3) for i in range(n)) and g[-1] == (h + n - 1, 1.0) and
              near(s.others[1]['y'], 8.0, 1e-3) and not [w for w in s.gnd_w if w[1] == 2],
              str((p[:2], g[-1:], masks.count(2))))

        # the same level: a platform at his floor's height (+- 3: gm_pl_ftol) and his own floor: not lifted
        s, masks = plat_run(c, [main, (30.0, 2.0, 70.0, 2.0)], [(1, 50.0, 2.0), (2, 40.0, 0.0)], held=held)
        check('G12 v28 %s: the same level (his floor, a platform 2 over it): not lifted, X only' % nm,
              set(masks) == {0} and not s.gnd_w and not s.sit_w and
              all(y is None for sl in (1, 2) for f, x, y in path(s, sl)) and
              [f for f, x, y in path(s, 1)] == frames, str(path(s, 1)[:2]))
        # 4 over: lifted (down to his floor)
        s, masks = plat_run(c, [main, (30.0, 4.0, 70.0, 4.0)], [(1, 50.0, 4.0)], held=held)
        check('G12 v28 %s: a platform 4 over his floor: lifted (past gm_pl_ftol 3)' % nm,
              2 in masks and near(s.others[1]['y'], 0.0, 1e-3), str((masks.count(2), s.others[1])))

    # the hold's reach (v28: 1.5 x): its area's far end Z1_HOLD + R + margin ahead of the stand
    def pulled_at(x, held):
        s, masks = plat_run(c, [main], [(1, x, CY - BODY, 0xe, 2)], held=held)
        return bool(pulls(s, 1))
    far = AHEAD + Z1_HOLD + R + MARGIN
    check('G4 v28.2 the hold: v28\'s far end (%g ahead of him) and past it (%g) both in (it takes anyone ahead: B)'
          % (far - 1, far + 1), pulled_at(far - 1.0, True) and pulled_at(far + 1.0, True))
    check('G4 v28 the tap\'s unchanged: %g out' % (AHEAD + Z1 + R + MARGIN + 1),
          not pulled_at(AHEAD + Z1 + R + MARGIN + 1.0, False))


# ---------------------------------------------------------------- B / C (v28.2) the hold takes anyone ahead of him
def hold_n(far):
    """the hold's pull frames for its farthest target `far` from the point (gm_pl_select)"""
    return min(PULL_MAX, max(HOLD_N, int(math.ceil(far / PULL_SPEED - 1e-6))))


def b_checks(c):
    wide = (-1000.0, 0.0, 1000.0, 0.0)
    px = AHEAD + FRONT

    def one(o, stage=(wide,), lr=1.0, my_y=0.0, frames=110):
        s, masks = plat_run(c, list(stage), [o], held=True, frames=frames, lr=lr, my_y=my_y)
        p = sorted(set(f for f, q, v in pulls(s, o[0])))
        return s, masks, p

    for x in (50.0, 136.0, 200.0, 300.0):
        for lr in (1.0, -1.0):
            s, masks, p = one((1, lr * x, 0.0), lr=lr)
            n = hold_n(x - px)
            xs = [lr * x] + [v for f, q, v in pulls(s, 1) if q == 0]
            step = max(abs(xs[i + 1] - xs[i]) for i in range(len(xs) - 1))
            check('B1 v28.2 the hold, facing %s: one on his floor %g ahead taken (v28: %s), pulled on frames %d - %d '
                  '(%d: VAR_31 %d), to the point (%g) exactly, %.2f a frame at most (%g)'
                  % ('right' if lr > 0 else 'left', x, 'in' if x <= AHEAD + Z1_HOLD + R + MARGIN else 'out', HIT_HOLD,
                     HIT_HOLD + n - 1, n, s.var(31), lr * px, step, PULL_SPEED),
                  p == list(range(HIT_HOLD, HIT_HOLD + n)) and int(s.var(31)) == n and
                  near(s.others[1]['x'], lr * px, 1e-3) and step <= PULL_SPEED + 1e-3, str((p[:2], p[-1:], s.var(31))))
    # above, on a platform; high in the air
    s, masks, p = one((1, 150.0, 60.0), stage=(wide, (100.0, 60.0, 200.0, 60.0)))
    g = [(f, v) for f, sl2, v in s.gnd_w if sl2 == 1]
    n = hold_n(math.hypot(150.0 - px, 60.0))
    check('B2 v28.2 the hold: one standing on a platform 60 up, 150 ahead: taken, lifted (VAR_2), to the point and put '
          'on his floor (GROUND 1, y %.2f, x %.2f), %d frames' % (s.others[1]['y'], s.others[1]['x'], n),
          2 in masks and p == list(range(HIT_HOLD, HIT_HOLD + n)) and near(s.others[1]['x'], px, 1e-3) and
          near(s.others[1]['y'], 0.0, 1e-3) and g[-1] == (HIT_HOLD + n - 1, 1.0), str((p[:1], g[-1:], s.others[1])))
    s, masks, p = one((1, 120.0, 200.0, 0xe, 2))
    n = hold_n(math.hypot(120.0 - px, 200.0))
    check('B3 v28.2 the hold: one high in the air (200 up, 120 ahead): taken, X and Y to the point (%.2f, %.2f), %d '
          'frames' % (s.others[1]['x'], s.others[1]['y'], n),
          p == list(range(HIT_HOLD, HIT_HOLD + n)) and near(s.others[1]['x'], px, 1e-3) and
          near(s.others[1]['y'], 0.0, 1e-3))
    # C: below him (his floor ends 80 ahead: offstage past it)
    short = (-1000.0, 0.0, 80.0, 0.0)
    for y, want, what in ((-30.0, True, '30 under his feet, below the stage\'s edge'),
                          (-BELOW_MAX, True, 'exactly %g under' % BELOW_MAX),
                          (-50.0, False, '50 under'), (-150.0, False, 'far under, offstage')):
        s, masks, p = one((1, 110.0, y, 0xe, 2), stage=(short,))
        check('C1 v28.2 the hold: one %s (y %g, 110 ahead): %s (gm_ds_below_max %g)'
              % (what, y, 'taken, to the point' if want else 'not taken', BELOW_MAX),
              (bool(p) and near(s.others[1]['x'], px, 1e-3) and near(s.others[1]['y'], 0.0, 1e-3)) if want
              else (not p and s.others[1]['x'] == 110.0), str((p[:1], s.others[1])))
    s, masks, p = one((1, 60.0, PLAT - 30.0 + 0.0, 0xe, 2), my_y=PLAT,
                      stage=(wide, (-20.0, PLAT, 40.0, PLAT)))
    check('C1 v28.2 the hold: him on a platform (24.1): one 30 under his feet taken', bool(p))
    s, masks, p = one((1, 60.0, 0.0), my_y=50.0, stage=(wide, (-20.0, 50.0, 40.0, 50.0)))
    check('C1 v28.2 the hold: him on a platform 50 up: one on the main floor (50 under) not taken', not p, str(p[:2]))
    # behind / level / just ahead, both facings
    for lr in (1.0, -1.0):
        nm = 'right' if lr > 0 else 'left'
        for o, want, what in (((1, -lr * 50.0, 0.0), False, '50 behind him, on his floor'),
                              ((1, -lr * 5.0, 30.0, 0xe, 2), False, '5 behind, in the air'),
                              ((1, 0.0, 30.0, 0xe, 2), False, 'level with him (his X), in the air'),
                              ((1, lr * 0.5, 30.0, 0xe, 2), True, '0.5 ahead, in the air')):
            s, masks, p = one(o, lr=lr)
            check('C2 v28.2 the hold, facing %s: one %s: %s' % (nm, what, 'taken' if want else 'not taken'),
                  bool(p) == want, str((p[:1], s.others[1])))
    # the exclusions kept
    for o, what in (((1, 100.0, -10.0, 0x74, 1), 'on the ledge (CliffWait)'),
                    ((1, 100.0, -10.0, 0xf4, 2), 'a tether hang'), ((1, 100.0, 0.0, 0xb1, 2), 'KO\'d (0xB1)')):
        s, masks, p = one(o)
        check('C3 v28.2 the hold: one %s 100 ahead: not taken (the exclusions kept)' % what, not p)
    # the cap: 800 ahead: 40 frames, faster than the speed
    s, masks, p = one((1, 800.0, 0.0), frames=110)
    xs = [800.0] + [v for f, q, v in pulls(s, 1) if q == 0]
    check('B4 v28.2 the hold: one 800 ahead (past the blast zone\'s reach): the time capped at %d frames (VAR_31 %d), '
          'to the point (%.2f) at %.2f a frame' % (PULL_MAX, s.var(31), s.others[1]['x'], xs[0] - xs[1]),
          p == list(range(HIT_HOLD, HIT_HOLD + PULL_MAX)) and near(s.others[1]['x'], px, 1e-3))
    # several: the farthest sets the frames, all at the point together
    s, masks = plat_run(c, [wide], [(1, 60.0, 0.0), (2, 250.0, 0.0), (3, 180.0, 90.0, 0xe, 2)], held=True,
                        frames=110)
    n = hold_n(250.0 - px)
    last = {sl: max(f for f, q, v in pulls(s, sl)) for sl in (1, 2, 3)}
    check('B5 v28.2 the hold: three (60, 250, 180 / 90 up): the farthest\'s %d frames for all, all at the point on '
          'frame %d' % (n, HIT_HOLD + n - 1), set(last.values()) == {HIT_HOLD + n - 1} and
          all(near(s.others[sl]['x'], px, 1e-3) for sl in (1, 2, 3)), str(last))
    # the search: his place and facing at the pull's start (not the press's)
    for move, turn, o, want, what in ((-30.0, False, (1, -10.0, 0.0), True,
                                       'he walked back to -30 by then: one at -10 (behind where he pressed it, ahead of '
                                       'him now) taken'),
                                      (0.0, True, (1, -60.0, 0.0), True, 'he turned round by then: one 60 behind the '
                                                                          'stand (ahead of him now) taken'),
                                      (0.0, True, (1, 60.0, 0.0), False, 'he turned round by then: one 60 ahead of the '
                                                                          'stand (behind him now) not')):
        s = DSim(MSC, c, floor=0.0)
        s.stage = [wide]
        s.shift(0x0)
        s.add(*o)
        s.held = {1}
        s.trace_from = len(s.trace)
        s.base = len(s.trace)
        s.shift(0x155)
        for i in range(100):
            if i == HOLD_ACT:
                s.shift(0x0)
                s.x += move
                if turn:
                    s.lr = -1.0
            s.step(held={1} if i < 7 else set())
        check('C4 v28.2 the hold\'s search: %s' % what, bool(pulls(s, 1)) == want, str(pulls(s, 1)[:1]))
    # the tap unchanged: its area alone, its 8 frames
    s, masks = plat_run(c, [wide], [(1, 200.0, 0.0), (2, 60.0, 0.0)], held=False)
    check('B6 v28.2 the tap unchanged: one 200 ahead not taken, one 60 ahead taken on %d - %d, VAR_31 %d'
          % (HIT_TAP, HIT_TAP + TAP_N - 1, TAP_N), not pulls(s, 1) and
          sorted(set(f for f, q, v in pulls(s, 2))) == list(range(HIT_TAP, HIT_TAP + TAP_N)) and s.var(31) == TAP_N)


# ---------------------------------------------------------------- D (v28.2) the stand follows him
def follow_run(c, path, lr_at=None, tail=40):
    """the hold (its stand out LEN_HOLD frames), him back in Wait from his actionable frame, then moved along path(k) = (x,
    y) for k = 0.. frames; -> (sim, [(frame, VAR_26, VAR_27, his x, his y)])"""
    s = ground(c, held=True)
    run(s, 7, held={1})
    run(s, HOLD_ACT - 8, held=set())
    s.shift(0x0)
    out = []
    for k in range(tail):
        s.x, s.y = path(k)
        if lr_at is not None and k == lr_at:
            s.lr = -s.lr
        s.step(held=set())
        out.append((k, s.var(26), s.var(27), s.x, s.y))
    return s, out


def d_checks(c):
    paths = (('walking (1.1 a frame)', lambda k: (1.1 * k, 0.0)),
             ('dashing (2.2 a frame)', lambda k: (2.2 * k, 0.0)),
             ('jumping (up 3.5, gravity 0.15)', lambda k: (0.8 * k, max(0.0, 3.5 * k - 0.075 * k * k))),
             ('falling off a ledge (out 1.2, down to 3 a frame)', lambda k: (1.2 * k, -min(3.0, 0.1 * k) * k)),
             ('moved fast behind it (-8 across, 4 up a frame: the clamp holds it)', lambda k: (-8.0 * k, 4.0 * k)),
             ('walking back (-1.1 a frame)', lambda k: (-1.1 * k, 0.0)))
    m = AHEAD * LAG_MAX
    for what, fn in paths:
        s, out = follow_run(c, fn)
        bad, dmax = [], 0.0
        x, y = out[0][1], out[0][2]
        for k in range(1, len(out)):
            _k, vx, vy, hx, hy = out[k]
            ex, ey = x + (hx + AHEAD - x) * FOLLOW_K, y + (hy - y) * FOLLOW_K
            d = math.hypot(ex - hx, ey - hy)
            if d > m:
                ex, ey = hx + (ex - hx) * m / d, hy + (ey - hy) * m / d
            if not (near(vx, ex, 2e-3) and near(vy, ey, 2e-3)):
                bad.append((k, vx, vy, ex, ey))
            x, y = vx, vy
            dmax = max(dmax, math.hypot(vx - hx, vy - hy))
        _k, vx, vy, hx, hy = out[-1]
        check('D1 v28.2 %s: the stand\'s place (VAR_26 / 27) eases %g of the way to %g ahead of him each frame, %.1f '
              'from him at most (the clamp %g = %g x %g); its offset at the end (%.1f, %.1f)'
              % (what, FOLLOW_K, AHEAD, dmax, m, LAG_MAX, AHEAD, vx - hx, vy - hy),
              not bad and dmax <= m + 1e-3, str(bad[:2]))
    s, out = follow_run(c, lambda k: (0.0, 0.0), lr_at=5)
    check('D2 v28.2 he turns round (frame 5 of 60): the stand keeps its facing (VAR_4 %g) and its place %g ahead of '
          'it (%.2f)' % (s.var(4), AHEAD, out[-1][1]), s.var(4) == 1.0 and near(out[-1][1], AHEAD, 1e-3))
    # the pull from where the stand is now: him walking through the pull
    s = DSim(MSC, c, floor=0.0)
    s.stage = [(-1000.0, 0.0, 1000.0, 0.0)]
    s.shift(0x0)
    s.add(1, 150.0, 0.0)
    s.held = {1}
    s.trace_from = len(s.trace)
    s.base = len(s.trace)
    s.shift(0x155)
    ends = []
    for i in range(100):
        if i == HOLD_ACT:
            s.shift(0x0)
        if i >= HOLD_ACT:
            s.x += 1.0
        s.step(held={1} if i < 7 else set())
        ends.append((s.frame(), s.var(26), s.others[1]['x']))
    n = hold_n(150.0 - AHEAD - FRONT)
    lastf = HIT_HOLD + n - 1
    at = [e for e in ends if e[0] == lastf]
    check('D3 v28.2 him walking through the hold\'s pull: the target at the stand\'s point where it is then (its X %.2f '
          '+ %g = %.2f) on the pull\'s last frame (%d)' % (at[0][1] if at else -1, FRONT, at[0][2] if at else -1, lastf),
          bool(at) and near(at[0][2], at[0][1] + FRONT, 1e-3), str(at))


# ---------------------------------------------------------------- E (v28.2) he is hit: the stand goes
def e_run(c, held, hit_at, hit, frames=None):
    """the down special (tap / hold) with a target ahead; hit(s) applied before step hit_at (his state as the exe
    leaves it after the hit's frame); -> (sim, VAR_28 / VAR_0 after each step)"""
    s = DSim(MSC, c, floor=0.0)
    s.stage = [(-1000.0, 0.0, 1000.0, 0.0), (30.0, PLAT, 70.0, PLAT)]
    s.shift(0x0)
    s.add(1, 50.0, PLAT)
    s.held = {1} if held else set()
    s.trace_from = len(s.trace)
    s.base = len(s.trace)
    s.shift(0x155)
    out = []
    for i in range(frames or 80):
        if i == hit_at:
            hit(s)
        s.step(held={1} if held and i < 7 else set())
        out.append((s.frame(), s.var(28), s.var(0)))
    return s, out


def w_run(c, held, frames=130, hit_at=None, far=False):
    """v28.4: the down special with a target ahead (far: 200 out, the hold's long pull); -> (sim, [(move frame, SoundModule
    args)] his MSC's sounds, step by step; hit_at: 12 %% on him before that step)"""
    s = DSim(MSC, c, floor=0.0)
    s.stage = [(-1000.0, 0.0, 1000.0, 0.0), (30.0, PLAT, 70.0, PLAT)]
    s.shift(0x0)
    s.add(1, 200.0 if far else 50.0, 0.0 if far else PLAT)
    s.held = {1} if held else set()
    s.trace_from = len(s.trace)
    s.base = len(s.trace)
    n0 = len(s.snd_log)
    s.shift(0x155)
    out = [(1, a) for _n, a in s.snd_log[n0:]]
    for i in range(frames):
        if i == hit_at:
            s.dmg += 12.0
        n0 = len(s.snd_log)
        s.step(held={1} if held and i < 7 else set())
        out += [(s.frame(), a) for _n, a in s.snd_log[n0:]]
    return s, out


def w_checks(c):
    """v28.4 (the user: "remove the sound effects from grounded down special on giga mac and just make it his down smash
    voiceline and a common wind sound effect"): his MSC plays the common bank's wind (snd_se_common_C_tornado, 0x15E:
    gigamac.c gm_pl_wind_se) on the pull's first frame (its hit's: the first wave) and stops it (SoundModule 0x2714) 12
    frames after the pull's last (gm_pl_wind_tail), or with the stand (his hit: gm_pl_reset); no other sound from his
    MSC in the move (the voice is his sound script's: S1)"""
    wind, tail = 0x15e, 12
    for held, hit, n, what in ((False, HIT_TAP, TAP_N, 'the tap'), (True, HIT_HOLD, HOLD_N, 'the hold, a near target')):
        s, out = w_run(c, held)
        want = [(hit, (0x2710, wind)), (hit + n + tail, (0x2714, wind))]
        ln = hit + n + FADE_AFTER + FADE_FRAMES + 1
        check('W1 v28.4 %s: the common wind 0x15E played on frame %d (the pull\'s first: its first wave), stopped on %d '
              '(its pull %d frames + %d; again, harmless, as the stand ends on %d), no other sound from his MSC'
              % (what, hit, hit + n + tail, n, tail, ln),
              out == want + [(ln, (0x2714, wind))], str(out))
    s, out = w_run(c, True, far=True, frames=160)
    ws = [o for o in out if o[1][1] == wind]
    n = int(round(s.var(31)))
    check('W1 v28.4 the hold, a far target (200 out: its pull %d frames, his VAR_31): played on %d, stopped %d after '
          'its pull\'s last (%d)' % (n, HIT_HOLD, tail, HIT_HOLD + n + tail),
          ws[:2] == [(HIT_HOLD, (0x2710, wind)), (HIT_HOLD + n + tail, (0x2714, wind))] and
          all(o[1][0] == 0x2714 for o in ws[2:]) and n > HOLD_N, str((ws, n)))
    for held, at, what in ((False, HIT_TAP + 3, 'the tap'), (True, HIT_HOLD + 4, 'the hold')):
        s, out = w_run(c, held, hit_at=at)
        ws = [o for o in out if o[1][1] == wind]
        check('W2 v28.4 %s, hit mid-pull (before his step %d): the wind stopped as the stand goes (his frame %d), '
              'not played again' % (what, at, at + 2),
              ws == [(HIT_TAP if not held else HIT_HOLD, (0x2710, wind)), (at + 2, (0x2714, wind))], str(ws))
    s, out = w_run(c, False, hit_at=15)
    check('W2 v28.4 the tap, hit before its pull (step 15): the wind never played (only its harmless stop as the stand '
          'goes)', not [o for o in out if o[1] == (0x2710, wind)], str(out))


def e_checks(c):
    def gone_on(out, f):
        return [g for g, v28, v0 in out if v28 == 9.0][:1] == [f] and all(v0 == 0.0 for g, v28, v0 in out if g >= f)

    def dmg(v):
        def h(s):
            s.dmg += v
        return h

    def status(st):
        def h(s):
            s.my_st = st
        return h
    for held, at, what in ((False, 15, 'the tap, before its hit'), (False, HIT_TAP + 3, 'the tap, mid-pull'),
                           (True, HIT_HOLD - 5, 'the hold, before its pull'), (True, HIT_HOLD + 4, 'the hold, mid-pull')):
        s, out = e_run(c, held, at, dmg(12.0))
        f = at + 2
        n0 = len(pulls(s, 1))
        later = [w for w in pulls(s, 1) if w[0] > f]
        check('E1 v28.2 %s: hit (12 %%) after his frame %d: the stand told to go (his VAR_28 9) on his next frame (%d), '
              'his state cleared (VAR_0 0: the move usable again), the pull stopped (%d writes, none after)'
              % (what, at + 1, f, n0), gone_on(out, f) and not later and s.call('gm_dl_ok') == 1, str(out[at - 1:at + 3]))
        if held and at > HIT_HOLD:
            g = [(gf, v) for gf, sl, v in s.gnd_w if sl == 1]
            check('E1 v28.2 %s: the target lifted off its platform put back on a floor or let fall (its collision '
                  'back: GROUND %s on %d)' % (what, g[-1][1] if g else None, f),
                  bool(g) and g[-1][0] == f and g[-1][1] in (1.0, 5.0), str(g[-3:]))
    s, out = e_run(c, False, 20, lambda s: (dmg(9.0)(s), setattr(s, 'hitstop', 8)))
    check('E2 v28.2 seen in his hitlag (8 frames of it): on his first frame after the hit, not after the hitlag',
          gone_on(out, 22), str(out[19:23]))
    s, out = e_run(c, True, HIT_HOLD - 5, dmg(14.0))
    check('E3 v28.2 a hit through armour (damage up, his status unchanged: 0x155 / the move\'s): the stand goes',
          gone_on(out, HIT_HOLD - 3))
    for st, what in ((0x3f, 'grabbed (CapturePulled 0x3F, no damage yet)'), (0x41, 'held (CaptureWait 0x41)'),
                     (0xb8, 'a command grab\'s capture (0xB8)'), (0x46, 'a hit\'s reaction with no damage (0x46)'),
                     (0xb1, 'KO\'d (0xB1)')):
        s, out = e_run(c, False, 20, status(st))
        check('E4 v28.2 %s: the stand goes' % what, gone_on(out, 22), str(out[19:23]))

    def guard(s):
        s.gset('gm_ss_guard', 1)
        s.flags.add(0x21000010)
    s, out = e_run(c, False, 20, guard)
    check('E5 v28.2 a hit on the side special\'s guard point (its flag 0x21000010 while gm_ss_guard): the stand goes',
          gone_on(out, 22), str(out[19:23]))

    def flag_only(s):
        s.flags.add(0x21000010)
    s, out = e_run(c, False, 20, flag_only)
    check('E5 v28.2 the guard flag alone (no guard point out): stays', not [o for o in out if o[1] == 9.0])
    for st, what in ((0x1b, 'shielding (GuardOn 0x1B)'), (0x1d, 'a shield hit (GuardDamage 0x1D)'),
                     (0x1f, 'a spot dodge (intangible: a hit passes)'), (0x22, 'an air dodge (0x22)')):
        s, out = e_run(c, False, 20, status(st), frames=50)
        check('E6 v28.2 %s, no damage: the stand stays (VAR_28 never 9, VAR_0 counting)' % what,
              not [o for o in out if o[1] == 9.0] and out[-1][2] > 0.0, str(out[-1]))
    # a hit before it is made: seen on his frames before the move (VAR_0 0: nothing to remove), the move then made: stays
    s = DSim(MSC, c, floor=0.0)
    s.shift(0x0)
    run(s, 3, held=set())
    s.dmg = 30.0
    run(s, 2, held=set())
    s.held = set()
    s.trace_from = len(s.trace)
    s.base = len(s.trace)
    s.shift(0x155)
    out = []
    for _ in range(40):
        s.step(held=set())
        out.append(s.var(28))
    check('E7 v28.2 a hit landing before the move starts (30 %% taken 2 frames before): the stand made after it stays '
          '(only a hit from its first frame on removes it)', 9.0 not in out and s.var(0) > 30.0, str(out[:3]))
    s, out = e_run(c, False, 0, dmg(5.0))
    check('E7 v28.2 a hit landing on the move\'s first frame (after his MSC: seen on frame 2): the stand goes',
          gone_on(out, 2), str(out[:3]))
    s, out = e_run(c, False, 20, lambda s: setattr(s, 'dmg', s.dmg - 10.0))
    check('E8 v28.2 his damage down (healed): stays', not [o for o in out if o[1] == 9.0])


# ---------------------------------------------------------------- A
def air(c, height=300.0, floor=-1e9, vx=2.0):
    s = DSim(MSC, c, floor=floor)
    s.shift(0x0)
    s.sit, s.y = 2, height
    s.shift(0xE)
    s.step()
    s.vx = vx
    s.e2_on = False
    s.trace_from = len(s.trace)
    s.base = len(s.trace)
    s.shift(0x155)
    return s


def a_checks(c):
    s = air(c)
    check('A1 SpecialAirLw at rate 1, no stand', s.motion == SAIR and s.rate == 1.0 and not s.articles,
          str((s.motion, s.rate, s.articles)))
    check('A1 his X x 0.6', near(s.vx, 2.0 * KEEP), str(s.vx))
    check('A1 the hop: +1.4, gravity 0.15', near(s.vy, HOP) and near(s.accel, -HOP_G), str((s.vy, s.accel)))
    tr = run(s, 600)
    made = [(f, a[1]) for f, a in s.box_log if a[0] == 0x272c]
    first = next((r for r in tr if r['boxes']), {'mf': -1})
    check('A2 v28.3 the body hit made on frame %d, out from SpecialAirLw\'s motion frame %d (the punch: his fist fully '
          'out; v23 - v28.2: frame 18, motion 17, the fist still behind him), ids 0 / 1, once' % (START, first['mf']),
          made == [(START, 0), (START, 1)] and near(first['mf'], PUNCH_MF), str((made, first['mf'])))
    b0, b1 = tr[START - 1]['boxes'].get(0), tr[START - 1]['boxes'].get(1)
    check('A2 none before frame %d' % START, all(not r['boxes'] for r in tr[:START - 2]))
    fields = ['ID', 'Part', 'Bone', 'Damage', 'Angle', 'KBG', 'FKB', 'BKB', 'Size', 'X', 'Y', 'Z', 'Effect', 'Trip',
              'Hitlag', 'SDI', 'Clang', 'Rebound', 'ShieldDamage', 'SFXLevel', 'SFXType', 'Ground/Air',
              'Direct/Indirect', 'Type', 'HitBits', 'Unk41', 'CollisionPart', 'NoScale', 'Shieldable', 'Reflectable',
              'Absorbable', 'Rehit', 'IgnoreInvuln', 'HitAllStates', 'FacingRestrict', 'NoGrabRelease', 'TeamDamage',
              'DisableHitlag', 'NoGFX', 'Flinchless', 'X2', 'Y2', 'Z2']
    floats = {'Damage', 'Size', 'X', 'Y', 'Z', 'Trip', 'Hitlag', 'SDI', 'X2', 'Y2', 'Z2'}

    def fv(b):
        return {n: (i2f(v) if n in floats else v) for n, v in zip(fields, b[1:])}
    if b0 and b1:
        f0, f1 = fv(b0), fv(b1)
        check('A2 12 %%, 45, KBG 75, v28.3 BKB %d (v23 - v28.2: 45)' % BKB_BODY,
              all(near(f[k], v) for f in (f0, f1) for k, v in (('Damage', 12.0), ('Angle', 45), ('KBG', 75),
                                                              ('BKB', BKB_BODY))), str(f0))
        check('A2 away from him: ahead FacingRestrict 3, behind 4', f0['FacingRestrict'] == 3 and
              f1['FacingRestrict'] == 4 and f0['Z'] > 0 and f1['Z'] < 0, str((f0['Z'], f1['Z'])))
        check('A2 shield damage 0, no rehit, Ground/Air 3', all(f['ShieldDamage'] == 0 and f['Rehit'] == 0 and
                                                                 f['Ground/Air'] == 3 for f in (f0, f1)))
    else:
        check('A2 the body boxes out on frame %d' % START, False, str(tr[START - 1]['boxes']))
    check('A3 still 0x155 after 600 frames of fall, the body hit still out',
          s.G('global4') == 0x155 and set(tr[-1]['boxes']) == {0, 1}, str((hex(s.G('global4')), tr[-1]['boxes'].keys())))
    check('A3 no status asked for in the fall', [st for f, st in s.asked if f > 1] == [], str(s.asked[:5]))
    check('A3 the fall: gravity 0.35, at most 5', near(tr[START + 2]['acc'], -FALL_G) and near(tr[-1]['vy'], -FALL_MAX),
          str((tr[START + 2]['acc'], tr[-1]['vy'])))
    vxs = [r['vx'] for r in tr]
    check('A3 X: kept in the startup, x 0.985 a frame in the fall',
          all(near(v, 2.0 * KEEP) for v in vxs[:START - 2]) and near(vxs[START + 5] / vxs[START + 4], DRAG, 1e-4),
          str(vxs[START - 3:START + 6]))
    hold = [r for r in tr[40:] if r['rate'] != 0.0 or not near(r['mf'], tr[40]['mf'])]
    check('A3 the slam\'s last pose held in the fall (rate 0 at frame 26)', not hold and tr[40]['mf'] >= SLAM_END,
          str(tr[40]['mf']))

    # A4 the landing (v25: every opponent standing on the floor he lands on, however far; nobody else)
    def landing(stage, floor, others, hx=0.0, lr=1.0):
        s = air(c, height=floor + 60.0, floor=floor, vx=0.0)
        s.x, s.lr = hx, lr
        s.stage = stage
        for o in others:
            s.add(*o)
        tr = run(s, 120)
        land = next(i + 1 for i, r in enumerate(tr) if r['mot'] == SLW_HIT)
        made = {}
        for f, a in s.box_log:
            if a[0] == 0x272c and a[1] not in (0, 1):
                made[a[1]] = fv(a)
        return s, tr, land, made
    main = [(-200.0, 0.0, 200.0, 0.0)]
    plat = [(40.0, 24.1, 90.0, 24.1)]                           # Battlefield's side platforms' height (24.1)
    island = [(230.0, 0.0, 400.0, 0.0)]                         # separate ground at the same height, 30 apart
    others = [(1, 180.0, 0.0), (2, -150.0, 0.0), (3, 60.0, 24.1), (4, 300.0, 0.0), (5, 50.0, 30.0, 0xe, 2),
              (6, 20.0, 0.0, 0x74, 1)]
    s, tr, land, made = landing(main + plat + island, 0.0, others)
    hit = sorted(round(b['Z2'] * 1.09 * 1.0, 1) for b in made.values())
    check('A4 the landing: SpecialLwHit, the body hit gone, a landing box for each opponent on his floor: 180 ahead '
          'and 150 behind (2 boxes; v24: fixed boxes 26 ahead / behind)', tr[land - 1]['mot'] == SLW_HIT and
          0 not in tr[land - 1]['boxes'] and 1 not in tr[land - 1]['boxes'] and hit == [-150.0, 180.0],
          str((land, hit, sorted(made))))
    check('A4   none for the one on a platform above (24.1), on separate ground (300: past a 30 gap), in the air, at '
          'the ledge', len(made) == 2)
    bs = sorted(made.values(), key=lambda b: b['Z2'])
    if len(bs) == 2:
        check('A4   facing: the one ahead FacingRestrict 3, behind 4 (launched toward him); grounded only (Ground/Air '
              '1), 120 degrees, shield damage 0, radius 7, on the fighter (its feet + 7)',
              bs[1]['FacingRestrict'] == 3 and bs[0]['FacingRestrict'] == 4 and
              all(b['Ground/Air'] == 1 and b['Angle'] == 120 and b['ShieldDamage'] == 0 and
                  near(b['Size'] * 1.09, 7.0, 1e-2) and near(b['Y'] * 1.09, 7.0, 1e-2) for b in bs),
              str([(b['FacingRestrict'], b['Ground/Air'], b['Angle'], b['Size'], b['Y']) for b in bs]))
        check('A4   v28.3 6 %%, KBG 30, BKB %d (v23 - v28.2: 60)' % BKB_LAND,
              all(near(b['Damage'], 6.0) and b['KBG'] == 30 and b['BKB'] == BKB_LAND for b in bs),
              str([(b['Damage'], b['KBG'], b['BKB']) for b in bs]))
        check('A4   shieldable as any hitbox (a shield blocks it: shield damage 0, no push of its own)',
              all(b['Shieldable'] for b in bs), str([b['Shieldable'] for b in bs]))
    on = [i + 1 for i, r in enumerate(tr) if any(k not in (0, 1) for k in r['boxes'])]
    check('A4 the landing boxes out 2 frames (VAR_14 of them removed)', on == [land, land + 1], str(on))
    waits = [f for f, st in s.asked if st == 0x0 and f > land]
    check('A4 Wait asked for 40 frames after the landing (end lag)', waits[:1] and LAND_LAG - 1 <= waits[0] - land <= LAND_LAG,
          str((land, waits[:1])))
    # facing left: the one ahead is the one on his left
    s, tr, land, made = landing(main, 0.0, [(1, -120.0, 0.0), (2, 90.0, 0.0)], lr=-1.0)
    bz = {round(b['Z2'] * 1.09): b['FacingRestrict'] for b in made.values()}
    check('A4 facing left: the one on his left (120) ahead, FacingRestrict 3; the one on his right (90) behind, 4',
          bz == {120: 3, -90: 4}, str(bz))
    # landing on a platform: only who stands on it
    s, tr, land, made = landing(main + [(-40.0, 30.0, 40.0, 30.0)], 30.0,
                                [(1, 30.0, 30.0), (2, 100.0, 0.0), (3, -100.0, 0.0)])
    check('A4 landing on a platform: the one on it hit, the ones on the floor under it not', len(made) == 1 and
          near(list(made.values())[0]['Z2'] * 1.09, 30.0, 0.1), str({k: b['Z2'] for k, b in made.items()}))
    # a slope: the floor walks up it
    s, tr, land, made = landing([(-200.0, 0.0, 60.0, 0.0), (60.0, 0.0, 200.0, 40.0)], 0.0, [(1, 150.0, 25.71)])
    check('A4 up a slope on the same floor (to 25.7 high, 150 ahead): hit', len(made) == 1, str(made.keys()))
    # (from a level floor the hop alone lasts 18.7 frames, past the startup: a floor met at once, e.g. a rising slope)
    s = air(c, height=4.0, floor=5.0)
    s.add(1, 30.0, 5.0)
    tr = run(s, 80)
    made = [a[1] for f, a in s.box_log if a[0] == 0x272c]
    asked = [(f, st) for f, st in s.asked if f > 1]
    check('A4 v28.3 landing before the punch (frame %d): no hit, no shockwave (not SpecialLwHit, whose effect script '
          'has it): LandingFallSpecial (0x19) %d frames (work float 0; v23 - v28.2: SpecialLwHit with no hit)'
          % (START, LAND_LAG), made == [] and not any(r['mot'] == SLW_HIT for r in tr) and asked[:1] and
          asked[0][1] == 0x19 and s.floats.get(0x0) == float(LAND_LAG), str((made, asked[:2], s.floats.get(0x0))))
    # A5
    s = air(c, height=60.0, floor=0.0)
    run(s, 2)
    check('A5 the X cap off in the slam', 0x20000044 in s.flags)
    run(s, 100)
    check('A5 after: his gravity, max fall, air control back, the cap flag clear',
          near(s.accel, -ar.GRAV) and near(s.maxf, ar.MAXF) and s.e2_on and 0x20000044 not in s.flags,
          str((s.accel, s.maxf, s.e2_on)))


# ---------------------------------------------------------------- P (the stand's MSC)
class Art:
    """the stand's MSC against a mocked owner (slot 0: kind 0x49 at (0, 0)), frame by frame (global14 = pl_frame)"""
    def __init__(self, path, cpath, lr=1.0, owner=True):
        fns, gls = ar.names(cpath)
        self.vm = rh.VM(path)
        self.vm.game = self
        self.fn = {n: self.vm.m.scripts[i] for i, n in enumerate(fns)}
        self.lr, self.owner = lr, owner
        self.f = {0x0f000340: 73.0, 0x0f000341: 0.0, 0x0f000342: 20.0, 0x0f000343: 5.0, 0x0f000345: 7349.0,
                  0x0f000347: float(TAP_N)}          # v28.2: his VAR_31 (the pull's frames: gm_pl_spawn's 8)
        self.held = []                      # v24: motions set at rate 0 (the still first pose), (frame, motion, frame)
        self.st, self.kind = 0x155, 0x49
        self.motions, self.place, self.vis, self.removed, self.mframe = [], [], [], None, 0.0
        self.t = 0
        self.face, self.scale = [], []      # v24: (frame, set_lr value / 'rot' for update_rot_y_lr), (frame, scale)
        self.olr = lr                       # his facing (his slot's 0x0f000023)
        self.fx = []                        # v26: EffectModule requests: (frame, its motion frame, args)
        self.atk = []                       # v28.2: AttackModule calls: (frame, op)
        self.seq = []                       # v28.2: (frame, 'place' / 'wind'): their order

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x17:
            v = a[1]
            if v in self.f:
                return f2i(self.f[v])
            if v == 0x0f000023:
                return f2i(self.olr if self.owner else 0.0)
            if v == 0x0f0000ba:
                return f2i(float(self.st))
            if v == 0x0f0000bd:
                return f2i(float(self.kind if self.owner else 0x3))
            return f2i(0.0)
        if sid == 0x16 and op == 0:
            self.f[a[2]] = i2f(a[1])
            return 0
        if sid == 0x15:
            return f2i(self.lr if op == 0 else 0.0)
        if sid == 0x14 and op == 0x3:
            self.place.append((self.t, i2f(a[1]), i2f(a[2]), i2f(a[3])))
            self.seq.append((self.t, 'place'))
            return 0
        if sid == 0x2E:
            self.atk.append((self.t, op))
            return 0
        if sid == 0x14 and op == 0x0:
            self.face.append((self.t, i2f(a[1])))
            self.lr = i2f(a[1])
            return 0
        if sid == 0x14 and op == 0x2:
            self.face.append((self.t, 'rot'))
            return 0
        if sid == 0x14 and op == 0x2713:
            self.scale.append((self.t, i2f(a[1])))
            return 0
        if sid == 0x12 and op == 0x1:
            if len(a) > 3 and i2f(a[3]) == 0.0:
                self.held.append((self.t, a[1], i2f(a[2])))
            else:
                self.motions.append((self.t, a[1], i2f(a[2])))
            self.mframe = i2f(a[2])
            return 0
        if sid == 0x13 and op == 0x1:
            return f2i(self.mframe)
        if sid == 0x39:
            self.vis.append((self.t, a[1] if len(a) > 1 else None))
            return 0
        if sid == 0x1C:
            self.fx.append((self.t, int(round(self.mframe)), tuple(a)))
            if op == 0x272c and a[1] in __import__('gigamac_down_special').PULL_FX:     # v28.4: the pull's dust / cone (v28.2: wind; v28.5 the cone 0x3490000)
                self.seq.append((self.t, 'wind'))
            return 1
        if sid == 0x21 and op == 0x9:
            if self.removed is None:
                self.removed = self.t
            return 0
        return 0

    def step(self):
        self.t += 1
        self.vm.call(self.fn['pl_frame'])
        self.mframe += 1.0


def p_checks(path, cpath):
    a = Art(path, cpath, owner=False)
    a.f[0x0f000340] = 0.0
    for _ in range(130):
        a.step()
    check('P1 v24: no owner: shown from frame 1 (before the search) and never hidden',
          a.vis[:1] == [(1, 1)] and all(v != 0 for _t, v in a.vis), str(a.vis[:3]))
    check('P1 v24: no owner: TapR\'s first pose held (motion 0, frame 0, rate 0), set once, no other motion',
          a.held == [(1, 0, 0.0)] and a.motions == [], str((a.held, a.motions)))
    check('P1 v24: no owner: it stays 120 frames, removed on frame 121 (v23: 11)', a.removed == 121, str(a.removed))
    check('P1 v24: no owner: not placed, scaled or turned (it stays where it was made: his hand)',
          a.place == [] and a.scale == [] and a.face == [], str((a.place[:1], a.scale[:1], a.face[:1])))
    check('P1 v24: no owner: no report (VAR_28 never written)', 0x0f000344 not in a.f)
    for code, chk, what in ((1.0, 7349.0, 'v23\'s code 1'), (73.0, 0.0, '73 without the check (e.g. a Mewtwo\'s '
                                                                         'angle of 73)'),
                            (0.0, 7349.0, 'the check without the code'), (73.4, 7349.0, '73.4 (outside 0.25)')):
        a = Art(path, cpath)
        a.f[0x0f000340], a.f[0x0f000345] = code, chk
        a.step()
        check('P1 v24: %s: not his (not found, the still pose)' % what,
              a.motions == [] and a.held == [(1, 0, 0.0)] and 0x0f000344 not in a.f, str((a.motions, a.held)))
    for kind in (0x49, 0x29, 0x3, 0x0, 0x48):
        a = Art(path, cpath)
        a.kind = kind
        for _ in range(5):
            a.step()
        check('P1 v24: found by the code alone, whatever his slot\'s KIND reads (0x%X): TapR, the report, still out on '
              'frame 5' % kind, a.motions == [(1, 0, 0.0)] and a.f.get(0x0f000344) == 3.0 and a.removed is None,
              str((a.motions, a.f.get(0x0f000344), a.removed)))
    a = Art(path, cpath)
    a.f[0x0f000340] = 73.2
    a.step()
    check('P1 v24: 73.2 (within 0.25) is his', a.motions == [(1, 0, 0.0)], str(a.motions))
    a = Art(path, cpath)
    a.step()
    check('P1 the owner found, its code taken (his VAR_24 0, v24: VAR_29 0)',
          a.f[0x0f000340] == 0.0 and a.f[0x0f000345] == 0.0)
    check('P1 v24: shown from frame 1 (the still pose first, then TapR from frame 0 at rate 1 on the same frame)',
          a.vis[:1] == [(1, 1)] and a.held == [(1, 0, 0.0)], str((a.vis[:2], a.held)))
    check('P1 v24: its report on that frame: his VAR_28 = 3 (found, its motion set: his fallback hit stays off)',
          a.f.get(0x0f000344) == 3.0, str(a.f.get(0x0f000344)))
    check('P1 TapR facing right, shown', a.motions == [(1, 0, 0.0)] and (1, 1) in a.vis, str(a.motions))
    check('P1 placed at VAR_26 / VAR_27 + %g (lifted), v28.3 Z 0 (its hit and wind on the fighters\' plane; v24 - '
          'v28.2: -6; the model behind: S2)' % LIFT, a.place[-1][1:] == (20.0, f32(5.0 + LIFT), 0.0),
          str(a.place[-1:]))
    check('P1 facing his way: set_lr(1), then update_rot_y_lr (the model turned), on frame 1',
          a.face == [(1, 1.0), (1, 'rot')], str(a.face))
    check('P1 its scale %g (v28.2: v24\'s his 1.09 x 1.25 x 0.85, the user\'s "smaller by a bit": PostureModule 0x2713) '
          'before it is placed' % STAND_S,
          a.scale[:1] == [(1, f32(STAND_S))], str(a.scale[:2]))
    # v28.3: removed when its fade ends (the hit + the pull's frames + 25: this sim's his VAR_31 stays the tap's 8;
    # v28.2 at its motions' ends 56 / 137; v25: 56 / 156; v23: 40 / 64)
    RT, RH = HIT_TAP + TAP_N + 25, HIT_HOLD + TAP_N + 25
    for _ in range(RT - 2):
        a.step()
    check('P1 placed every frame', len(set(t for t, *_r in a.place)) == RT - 1)
    check('P1 scaled every frame (each time it is placed), the same scale',
          len(a.scale) == len(a.place) and {t for t, _v in a.scale} == set(range(1, RT)) and
          {v for _t, v in a.scale} == {f32(STAND_S)}, str(a.scale[:3]))
    check('P1 not turned again while he faces the same way', a.face == [(1, 1.0), (1, 'rot')], str(a.face[-3:]))
    check('P1 the tap: not removed before its end (frame %d)' % RT, a.removed is None)
    a.step()
    check('P1 the tap: removed on frame %d' % RT, a.removed == RT, str(a.removed))
    check('P1 v25: removed: its report back to 0 (his VAR_28: his grabs / shield free again, gm_hold_blocked)',
          a.f.get(0x0f000344) == 0.0, str(a.f.get(0x0f000344)))
    a = Art(path, cpath, lr=-1.0)
    a.step()
    check('P1 TapL facing left, the model turned left (set_lr(-1), update_rot_y_lr)',
          a.motions == [(1, 2, 0.0)] and a.face == [(1, -1.0), (1, 'rot')], str((a.motions, a.face)))
    a = Art(path, cpath, lr=-1.0)
    a.olr = 1.0                     # its own facing left as made, his right: his wins
    a.step()
    check('P1 his facing, not the one it was made with',
          a.motions == [(1, 0, 0.0)] and a.face == [(1, 1.0), (1, 'rot')], str((a.motions, a.face)))
    for _ in range(4):
        a.step()
    a.olr = -1.0
    a.step()
    check('P1 he turns later: it keeps the facing it was made with (the pull area\'s: his VAR_4), the same motion',
          a.face == [(1, 1.0), (1, 'rot')] and len(a.motions) == 1, str((a.face, a.motions)))
    a = Art(path, cpath)
    for _ in range(7):
        a.step()
    a.f[0x0f000341] = 2.0
    a.step()
    check('P1 the hold from the same frame (HoldR)', a.motions[-1] == (8, 1, 7.0), str(a.motions))
    for _ in range(RH - 9):
        a.step()
    check('P1 the hold: still out on frame %d (v28.3: its fade %d - %d frames after its pull; v25 - v28.2: %d frames '
          'after it)' % (RH - 1, FADE_AFTER, FADE_AFTER + FADE_FRAMES - 1, HOLD_GAP),
          a.removed is None, str(a.removed))
    a.step()
    check('P1 the hold: removed on frame %d' % RH, a.removed == RH, str(a.removed))
    a = Art(path, cpath)
    for _ in range(5):
        a.step()
    a.st = 0xb1
    a.step()
    check('P1 v25: KO\'d: its report back to 0 at once', a.f.get(0x0f000344) == 0.0, str(a.f.get(0x0f000344)))
    for _ in range(FADE_N):
        a.step()
    check('P1 v28.2 KO\'d on frame 6: its vanish (P4), removed on frame %d (v24 - v28.1: at once)' % (5 + FADE_N),
          a.removed == 5 + FADE_N, str(a.removed))


# ---------------------------------------------------------------- S (scripts, motions, model)
def cmds_eq(a, b):
    """the same commands, floats to float32 precision"""
    return len(a) == len(b) and all(x.ident == y.ident and len(x.params) == len(y.params) and all(
        abs(float(u) - float(v)) <= 1e-5 * max(1.0, abs(float(v))) for u, v in zip(x.params, y.params))
        for x, y in zip(a, b))


def fx_checks(w, GD):
    """v26: the stand's effect scripts empty: its effects (the summon flash, the wind) are its MSC's (p2_checks)"""
    import acmd
    e = acmd.ACMDFile.load(os.path.join(w, 'effect.bin'))
    for m in GD.MOTIONS:
        sc = e.scripts.get(acmd.crc('Platinum' + m))
        check('S1 v26 %s: its effect script empty (v25: the flash and the gusts; now platinum.c pl_gust\'s)' % m,
              sc is not None and [x.ident for x in sc] == [acmd.END], str(sc and len(sc)))


# ---------------------------------------------------------------- v26: the wind (the stand's MSC, pl_gust)
def gust_req(a):
    """an EffectModule(0x272C) request -> (id, bone, (x, y, z), (rx, ry, rz), size, flag, rgb)"""
    f = [i2f(v) for v in a]
    return (a[1], a[2], tuple(f[3:6]), tuple(f[6:9]), f[9], a[16], tuple(f[17:20]))


def gust_world(GD, req):
    """a request's numbers in the world over his floor at the stand: (z, y) start, the travel's direction (z, y), its
    length (WIND_TRAVEL x the world size)"""
    _g, _b, (x, y, z), (rx, ry, rz), size, _fl, _c = req
    import fx_render as FX
    d = FX.rot_xyz(np.radians([rx, ry, rz])) @ np.array([0.0, 0.0, 1.0])
    return (z * STAND_S, y * STAND_S + LIFT), (float(d[2]), float(d[1])), size * STAND_S * GD.WIND_TRAVEL, float(d[0])


def gust_run(path, cpath, n, switch=None, found=1, lr=1.0, after=None, place=(20.0, 5.0), pull_n=HOLD_N):
    """the stand's MSC for n frames: his VAR_25 2 from frame `switch` (None: tapped), his code there from frame `found`,
    after: {frame: {var: value}} later writes to his shared variables; v28.2: held, his VAR_31 pull_n from the hold's
    pull's first frame (his search) -> Art"""
    a = Art(path, cpath, lr=lr)
    if switch is not None:
        after = dict(after or {})
        after.setdefault(HIT_HOLD - 1, {})[0x0f000347] = float(pull_n)
    a.f[0x0f000342], a.f[0x0f000343] = place
    code = a.f[0x0f000340]
    if found > 1:
        a.f[0x0f000340] = 0.0
    for k in range(1, n + 1):
        if k == found:
            a.f[0x0f000340], a.f[0x0f000345] = code, 7349.0
        if switch is not None and k == switch:
            a.f[0x0f000341] = 2.0
        for var, v in (after or {}).get(k, {}).items():
            a.f[var] = v
        a.step()
        if a.removed is not None:
            break
    return a


def wave_expect(GD, hold, n):
    """v28.2: the requests pl_gust makes over a use with a pull of n frames: [(stand frame, [request, ...])], each request
    as gust_req gives it (the generator's numbers: v28.4 pull_pieces (dust, the grey cone) in bone 0's frame, local())"""
    reqs = [(gid, 0, (0.0, f32(GD.local(y, GD.LIFT)), f32(GD.local(z))), (f32(xr), f32(yr), f32(zr)),
             f32(GD.local(size)), 1, tuple(float(v) for v in rgb))
            for gid, (z, y), xr, yr, zr, size, rgb in GD.pull_pieces(hold)]
    return [(f, reqs) for f in GD.wind_waves(hold, n)]


def waves(a, GD):
    """[(motion frame, [request, ...])]: the pull's requests (0x272C; v28.4 its dust / cone, v28.2 WIND) made, grouped by
    frame"""
    out = {}
    for _t, mf, r in a.fx:
        if r[0] == 0x272c and r[1] in GD.PULL_FX + (GD.WIND,):
            out.setdefault(mf, []).append(gust_req(r))
    return sorted(out.items())


def same_waves(g, w):
    return len(g) == len(w) and all(fa == fb and len(ra) == len(rb) and all(
        x[:2] == y[:2] and x[5:] == y[5:] and all(near(u, v, 1e-4) for u, v in zip(x[2] + x[3] + (x[4],),
                                                                                y[2] + y[3] + (y[4],)))
        for x, y in zip(ra, rb)) for (fa, ra), (fb, rb) in zip(g, w))


def kills(a, GD):
    """the frames the pull's effects are killed on (v28.4: EffectModule 0x2723 id, 1, 1 for its dust and its cone, both on
    that frame, each once: every one of them on the stand at once)"""
    k = [(t, r[1]) for t, _m, r in a.fx if r[0] == 0x2723 and tuple(r[2:4]) == (1, 1)]
    return sorted(t for t in {t for t, _g in k} if sorted(g for u, g in k if u == t) == sorted(GD.PULL_FX))


def p2_checks(path, cpath):
    """v26 / v28 / v28.2: the wind made by the stand's MSC on every path: v28.2 waves of pieces (WIND_EVERY frames apart)
    through the pull, each set out ahead of the stand where it is then"""
    import gigamac_down_special as GD
    at_tap, at_hold = GD.gust_at(False), GD.gust_at(True)

    def flashes(a):
        return [(t, mf, gust_req(r)) for t, mf, r in a.fx if r[0] == 0x272c and r[1] == GD.FLASH]

    # the tap: its pull 8 frames (his VAR_31 8: gm_pl_spawn)
    a = gust_run(path, cpath, 60)
    got = waves(a, GD)
    want = wave_expect(GD, False, TAP_N)
    check('P2 v28.4 the tap: the pull in waves on frames %s (its hit\'s %d, the pull\'s first, and every %d to its '
          'last), %d pieces each (EffectModule 0x272C, bone 0, flag 1: %d dash smoke 0x1000009 white, size %g, and the '
          'cone 0x%X grey %s, size %g; no rotation): as tools/gigamac_down_special.py pull_pieces'
          % ([f for f, _r in want], at_tap, GD.WIND_EVERY, len(want[0][1]), len(GD.DUST_Z[False]), GD.DUST_SIZE,
             GD.CONE, GD.CONE_RGB, GD.CONE_SIZE[False]),
          same_waves(got, want), str([(f, len(r)) for f, r in got]))
    fl = flashes(a)
    check('P2 v26 the summon flash on frame 1 (its bone placed), once, at its chest (v28.2: on the smaller model, %.1f '
          'up), purple' % (fl[0][2][2][1] * STAND_S + LIFT if fl else -1),
          len(fl) == 1 and fl[0][1] == 1 and near(fl[0][2][2][1] * STAND_S_V28 + 9.0, GD.WIND_AIM[1], 0.01) and
          fl[0][2][6] == tuple(float(v) for v in GD.FX_PURPLE) and fl[0][2][5] == 1, str(fl))
    check('P2 v28.4 the tap: nothing but the flash and the pull\'s dust / cone (no wind 0x10000B0: v25 - v28.3\'s, '
          'gone), both killed with the stand at its end only',
          all(r[0] in (0x272c, 0x2723) and (r[0] != 0x272c or r[1] in GD.PULL_FX + (GD.FLASH,)) for _t, _m, r in a.fx)
          and not [r for _t, _m, r in a.fx if r[1] == GD.WIND] and
          kills(a, GD) == [a.removed], str([r[:2] for _t, _m, r in a.fx]))
    # the hold, decided on each frame it can be; its pull 10 frames (a near target) or 40 (the cap): his VAR_31 set by
    # his search on the pull's first frame
    for sw in (5, 6, 7, 8, 9, 10, 12):
        for n in (HOLD_N, PULL_MAX):
            a = gust_run(path, cpath, 170, switch=sw, pull_n=n)
            got = waves(a, GD)
            want = wave_expect(GD, True, n)
            check('P2 v28.2 the hold (switched on frame %d), its pull %d frames: waves on %s, %d pieces each, the '
                  'tap\'s never' % (sw, n, [f for f, _r in want], len(want[0][1])), same_waves(got, want),
                  str([(f, len(r)) for f, r in got]))
    a = gust_run(path, cpath, 170, switch=8, pull_n=HOLD_N)
    check('P2 v26 the hold: the flash once (frame 1), not again at the switch', len(flashes(a)) == 1)
    for v in (0.0, 1.0):
        b = gust_run(path, cpath, 170, switch=8, pull_n=HOLD_N, after={20: {0x0f000341: v}, 40: {0x0f000341: v}})
        check('P2 v26 the hold: his VAR_25 back to %g on frames 20 / 40 (let go, a reset): the same waves' % v,
              waves(b, GD) == waves(a, GD))
    for kw, what in (({'lr': -1.0}, 'facing left'), ({'place': (160.0, 0.0)}, 'near the ledge (160 out)'),
                     ({'place': (-40.0, 60.0)}, 'on a platform')):
        b = gust_run(path, cpath, 170, switch=8, pull_n=HOLD_N, **kw)
        b.olr = kw.get('lr', 1.0)
        check('P2 v26 the hold %s: the same waves (in bone 0\'s frame: the model turned / placed)' % what,
              waves(b, GD) == waves(a, GD) and len(flashes(b)) == 1)
    for fd in (4, 8, 11):
        b = gust_run(path, cpath, 190, switch=8, found=fd, pull_n=HOLD_N)
        check('P2 v28.2 found on frame %d (the hold decided on 8): the hold\'s waves by its own frame count%s'
              % (fd, ' (TapR and HoldR set the same frame)' if fd >= 8 else ''),
              same_waves(waves(b, GD), wave_expect(GD, True, HOLD_N)) and len(flashes(b)) == 1,
              str([(f, len(r)) for f, r in waves(b, GD)]))
    # the hold's hit out through its pull: removed (AttackModule 0x2719) at its last frame + 2
    for n in (HOLD_N, 25, PULL_MAX):
        b = gust_run(path, cpath, 170, switch=8, pull_n=n)
        rm = [t for t, op in b.atk if op == 0x2719]
        check('P2 v28.2 the hold, its pull %d frames: its hit removed by the MSC on stand frame %d (the pull\'s last + 2; '
              'its script\'s own Remove after %d), and at its end' % (n, at_hold + n + 2, GD.HB_FRAMES_HOLD),
              rm[:1] == [at_hold + n + 2 + 1] and rm[-1] == b.removed, str((rm, b.removed)))
    # KO'd: its vanish (v28: removed at once)
    b2 = Art(path, cpath)
    for k in range(1, 60):
        if k == 8:
            b2.f[0x0f000341] = 2.0
        if k == 30:
            b2.st = 0xb1
        b2.step()
        if b2.removed is not None:
            break
    check('P2 v28.2 KO\'d on frame 30 (the hold\'s waves due on %d): its vanish, no wave, removed on %d'
          % (at_hold, 30 + FADE_N - 1), b2.removed == 30 + FADE_N - 1 and waves(b2, GD) == [], str(b2.removed))
    b = Art(path, cpath, owner=False)
    b.f[0x0f000340] = 0.0
    for _ in range(130):
        b.step()
    check('P2 v26 no owner (the still stand): no effect at all (its end\'s dust / cone kill alone)',
          {r[0] for _t, _m, r in b.fx} == {0x2723} and b.fx[0][0] == b.removed, str(b.fx[:2]))
    first = gust_run(path, cpath, 100, switch=8, pull_n=HOLD_N)
    second = Art(path, cpath)
    second.f = first.f
    first.f[0x0f000340], first.f[0x0f000345], first.f[0x0f000341] = 73.0, 7349.0, 0.0
    n0 = len(waves(first, GD))
    for k in range(1, 80):
        if k == 8:
            first.f[0x0f000341] = 2.0
        second.step()
        first.step()
    check('P2 v28.2 a second stand during the first\'s linger: the second its own hold waves, the first none more '
          '(its pull long done) and still its hold',
          same_waves(waves(second, GD), wave_expect(GD, True, HOLD_N)) and len(waves(first, GD)) == n0 and
          first.motions[-1][1] == 1, str((len(waves(first, GD)), n0)))
    extent_checks(GD)
    own_bank_checks(GD)
    vanish_art_checks(path, cpath, GD)
    follow_art_checks(path, cpath, GD)


def own_bank_checks(GD):
    """v28.5 (the user wanted a GREY cone: 0x1000001 at 150 drew muted yellow / violet): the cone is his own bank's
    0x3490000 (bank 0x349, which kind 0x49 loads from fighter/gigamac/effect/gigamac/: base_effects' own folder),
    tools/gigamac_grey_cone.py's copy of 0x1000001 with every material gain and colour key R = G = B; with --own-fx (that
    folder as installed) the bank is read: its one entry, set and model, the greys, tools/effect_ref_check.py's checks of
    its model (textures, blends, black, shape, texture-id clashes); with --common-fx too, drawn by fx_render next to
    0x1000001 (each lit pixel's channel spread)"""
    check('C1 v28.5 the cone is 0x%X: his own bank (0x%X = 0x300 + kind 0x49), entry %d; not common 0x%X (Little Mac\'s '
          'and everyone\'s hit shockwave stays untouched); the pull\'s pieces %s'
          % (GD.CONE, GD.CONE >> 16, GD.CONE & 0xFFFF, GD.CONE_V284, ['0x%X' % g for g in GD.PULL_FX]),
          GD.CONE >> 16 == 0x349 and GD.CONE_V284 not in GD.PULL_FX and GD.CONE in GD.PULL_FX)
    if OWN_FX is None:
        return
    import efc as E
    import ptcl as PT
    import gigamac_grey_cone as GC
    import effect_ref_check as ERC
    base = os.path.join(OWN_FX, GC.BANK)
    f = E.Efc(open(base + '.efc', 'rb').read())
    p = PT.Ptcl(open(base + '.ptcl', 'rb').read())
    n = GD.CONE & 0xFFFF
    ent = f.entries[n] if n < len(f.entries) else None
    check('C2 v28.5 the bank (%s.efc / .ptcl): entry %d of %d: set %s of %d (%s, %d emitters), model %s (%s)'
          % (GC.BANK, n, len(f.entries), ent and ent[1], len(p.sets), p.set_name(0) if p.sets else None,
             len(p.sets[0]['emitters']) if p.sets else 0, ent and ent[2], f.models),
          ent is not None and 1 <= ent[1] <= len(p.sets) and ent[2] == 1 and f.models == [GC.MODEL] and
          os.path.isfile(os.path.join(OWN_FX, 'model', GC.MODEL, 'model.nud')) and not p.validate())
    bad = GC.check(OWN_FX)
    check('C3 v28.5 its colours grey: every colour key of its %d spark emitters and every NU_effColorGain of its model '
          '(model.mta per frame, model.nud) R = G = B' % len(p.sets[0]['emitters']), not bad, '; '.join(bad[:4]))
    root = os.path.join(OWN_FX, *[os.pardir] * 4)
    out = []
    ov = ERC.Overlay([os.path.normpath(root)])
    rep_ = lambda lv, code, msg: out.append((lv, code, msg))     # noqa: E731
    ERC.check_materials(ov, 'gigamac', GC.MODEL, [GD.CONE], rep_)
    ERC.check_shape(ov, 'gigamac', GC.MODEL, [GD.CONE], rep_)
    ERC.check_clashes(ov, 'gigamac', rep_)
    check('C4 v28.5 tools/effect_ref_check.py on its model (R7 textures, R8 blends, R9 flags, R10 black, R12 / R13 '
          'shape, R11 texture-id clashes): no ERROR (%d WARN)' % sum(1 for lv, _c, _m in out if lv == 'WARN'),
          not any(lv == 'ERROR' for lv, _c, _m in out), str(out[:4]))
    if FX_BANK is None:
        return
    import fx_render as FX
    import gigamac_nspecial_preview as NSP
    spread = {}
    for name, b, gid in (('v28.4', NSP.Bank(FX_BANK), GD.CONE_V284), ('v28.5', NSP.Bank(base), GD.CONE)):
        sp = []
        for age in (2, 5, 8, 11, 14):
            e = NSP.Fx(gid, b.emitters(gid), 0, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 1.0, GD.CONE_RGB, 1, False)
            e.mdl = b.model(gid)
            e.fixed = np.eye(4)
            e.sims = [FX.simulate(em, (0, e.cm, 1.0, None), list(range(20)), seed=j + 1) for j, em in enumerate(e.ems)]
            cv = FX.Canvas.__new__(FX.Canvas)
            cv.x0, cv.y1, cv.ppu, cv.w, cv.h = -15.0, 50.0, 2.0, 300, 200
            cv.rgb = np.zeros((200, 300, 3))
            for em, parts, cm in NSP.fx_parts(e, age + 1, None, None):
                if isinstance(em, str):
                    NSP.draw_model_tris(cv.rgb, parts, lambda P_: ((P_[:, 2] - cv.x0) * 2.0, (cv.y1 - P_[:, 1]) * 2.0))
                else:
                    FX.draw(cv, em, parts, cm)
            px = cv.image().reshape(-1, 3).astype(float)
            lit = px[px.max(1) > 25]
            sp.append(float((lit.max(1) - lit.min(1)).mean()) if len(lit) else 0.0)
        spread[name] = sp
    check('C5 v28.5 drawn (fx_render, colour %s, on black, ages 2 - 14): each lit pixel\'s channel spread %s (v28.4 '
          '0x1000001: %s): grey'
          % (GD.CONE_RGB, '/'.join('%.1f' % v for v in spread['v28.5']), '/'.join('%.0f' % v for v in spread['v28.4'])),
          max(spread['v28.5']) <= 3.0 and min(spread['v28.4']) >= 20.0)


def extent_checks(GD):
    """v28.4 (the user: "use a dust effect towards Platinum and a gray cone instead of the current effects for the pull"):
    the pull's pieces in the world (over his floor at the stand; bone 0's Z ahead along its facing, X the depth): the
    dash smoke on his floor ahead of the stand, unturned (its plume drifts back along its -Z: toward the stand), over the
    pull's reach; the cone's apex at the stand's front at the hitbox's height, unturned (it opens along +Z: away from
    Platinum), grey, its length over the pull's hitbox; with --common-fx, the dust simulated with fx_render (the
    emitters' own data): drifting in toward the stand along the floor, over the reach"""
    import fx_render as FX
    import gigamac_nspecial_preview as NSP
    bank = NSP.Bank(FX_BANK) if FX_BANK else None
    cone_len = 127.0                                    # EffCommonHitNormalShockWave's wave (wind1): out to 127 at size 1
    for hold, reach, box in ((False, Z1 + R, Z1 + R), (True, GD.WIND_Z[True][-1], Z1_HOLD + R)):
        name = 'hold' if hold else 'tap'
        reqs = wave_expect(GD, hold, HOLD_N if hold else TAP_N)[0][1]
        dust = [r for r in reqs if r[0] == GD.DASH_SMOKE]
        cone = [r for r in reqs if r[0] == GD.CONE]
        dz = [z * STAND_S for _g, _b, (_x, _y, z), _r, _s, _f, _c in dust]
        dy = {round(y * STAND_S + LIFT, 2) for _g, _b, (_x, y, _z), _r, _s, _f, _c in dust}
        check('P3 v28.4 the %s\'s dust: %d dash smokes (0x1000009) a wave on his floor (%s up), %s ahead of the stand, '
              'unturned (their plume\'s -Z toward the stand), on the fighters\' plane, world size %.2f, white'
              % (name, len(dust), sorted(dy), ', '.join('%.0f' % v for v in dz), dust[0][4] * STAND_S),
              len(dust) >= 3 and dy == {0.0} and all(r[3] == (0.0, 0.0, 0.0) and r[2][0] == 0.0 and
                                                       near(r[4] * STAND_S, GD.DUST_SIZE, 0.01) and
                                                       r[6] == (255.0, 255.0, 255.0) for r in dust) and
              near(dz[-1], reach, 0.5) and dz[0] <= 45.0 and max(b - a for a, b in zip(dz, dz[1:])) <= 51.0, str(dz))
        (_g, _b, (cx, cy, cz), crot, csz, _f, crgb), = cone
        ln = cone_len * csz * STAND_S
        check('P3 v28.4 the %s\'s cone: one (v28.5 0x3490000, his own grey copy of the v20 hit cone 0x1000001) a wave, its apex %.0f ahead of the stand at %.0f '
              'up (the hitbox\'s height %g), unturned (it opens along +Z: away from Platinum), %.0f long (to %.0f ahead: '
              'over the pull\'s hitbox, %g), grey %s'
              % (name, cz * STAND_S, cy * STAND_S + LIFT, GD.HB_Y, ln, cz * STAND_S + ln, box, crgb),
              cx == 0.0 and crot == (0.0, 0.0, 0.0) and near(cy * STAND_S + LIFT, GD.HB_Y, 0.01) and
              near(cz * STAND_S, GD.CONE_Z, 0.01) and cz * STAND_S + ln >= box and
              crgb == tuple(float(v) for v in GD.CONE_RGB) and len(set(crgb)) == 1 and 100.0 <= crgb[0] <= 200.0)
        lv = GD.pull_live(hold, HOLD_N if hold else TAP_N), GD.pull_live(hold, PULL_MAX if hold else TAP_N)
        check('P3 v28.4 the %s: pieces live at once at most %s'
              % (name, '%d (its pull %d frames)' % (lv[0], TAP_N) if not hold else
                 '%d (its shortest pull, %d frames) / %d (its longest, %d)' % (lv[0], HOLD_N, lv[1], PULL_MAX)),
              lv[0] >= len(reqs) and lv[1] >= lv[0])
        if bank is None:
            continue
        zs, ys, xs, drift, spans = [], [], [], [], []
        import nud_preview as NP
        md = bank.model(GD.DASH_SMOKE)
        for k, (gid, _b, xyz, rot, size, _fl, _c) in enumerate(dust):
            for age in range(md['frames']):        # its model's puffs while at least half seen
                posed = NP.pose(md['items'], md['bones'], md['bind'], md['omo'], age)
                for j, it in enumerate(posed):
                    g = md['gain'][j][min(age, len(md['gain'][j]) - 1)]
                    if (g[3] if len(g) > 3 else 1.0) >= 0.5:
                        spans.append((xyz[2] * STAND_S + size * STAND_S * float(it['pos'][:, 2].min()),
                                      xyz[2] * STAND_S + size * STAND_S * float(it['pos'][:, 2].max())))
            e = NSP.Fx(gid, bank.emitters(gid), 0, list(xyz), list(rot), size, (255, 255, 255), 1, False)
            G = np.diag([STAND_S, STAND_S, STAND_S, 1.0])
            G[:3, 3] = (0.0, LIFT, 0.0)
            e.fixed = G
            e.sims = [FX.simulate(em, (0, e.cm, size * STAND_S, None), list(range(40)), seed=j + 1)
                      for j, em in enumerate(e.ems)]
            mean = {}
            for f in range(1, 36):
                pz = []
                for _em, q, _cm in NSP.fx_parts(e, f, None, None):
                    for prt in q:
                        xs.append(float(prt[0][0]))
                        ys.append(float(prt[0][1]))
                        zs.append(float(prt[0][2]))
                        pz.append(float(prt[0][2]))
                if pz:
                    mean[f] = sum(pz) / len(pz)
            drift.append(mean[max(mean)] - mean[min(mean)])
        cover = np.zeros(int(reach) + 1, bool)
        for z in zs:
            if 0 <= z <= reach:
                cover[int(z)] = True
        for z0, z1 in spans:
            cover[max(0, int(math.ceil(z0))):max(0, min(int(reach), int(z1)) + 1)] = True
        frac = float(cover.mean())
        lo = min(min(zs), min(a for a, _b in spans))
        check('P3 v28.4 the %s\'s dust simulated (fx_render, the emitters\' own data, and its model\'s puffs while at '
              'least half seen): over %.0f %% of 0 - %g ahead (%.0f - %.0f), the particles %.0f - %.0f up, depth within '
              '%.0f, each drifting %s toward the stand'
              % (name, 100 * frac, reach, lo, max(zs), min(ys), max(ys), max(abs(v) for v in xs),
                 '/'.join('%.0f' % -d for d in drift)),
              frac >= 0.9 and lo <= 5.0 and lo >= -20.0 and min(ys) >= -1.0 and max(ys) <= 50.0 and
              max(abs(v) for v in xs) <= 30.0 and all(d <= -12.0 for d in drift))


def vanish_art_checks(path, cpath, GD):
    """v28.2: the stand's vanish (his VAR_28 9 from gm_pl_vanish, or he is KO'd): its hit and wind gone at once, the
    summon flash, his VAR_28 0 at once, then FADE_N frames shrinking to FADE_TO, removed"""
    for when, hold, what in ((20, False, 'the tap, before its hit'), (28, False, 'the tap, mid-pull'),
                             (HIT_HOLD - 5, True, 'the hold, before its pull'), (HIT_HOLD + 4, True, 'the hold, mid-pull')):
        a = gust_run(path, cpath, when - 1, switch=8 if hold else None, pull_n=PULL_MAX)
        nw = len(waves(a, GD))
        a.f[0x0f000344] = 9.0                    # his gm_pl_vanish
        a.step()
        t0 = a.t
        rm = [t for t, op in a.atk if op == 0x2719]
        check('P4 v28.2 %s (told on frame %d): its hit removed (AttackModule 0x2719) and its pull\'s dust / cone killed '
              '(v28.4: 0x2723 0x1000009 / the cone (v28.5 0x3490000), 1, 1) on that frame, the flash there (at its chest), his VAR_28 back to 0 at once'
              % (what, t0), rm[-1:] == [t0] and kills(a, GD) == [t0] and
              [t for t, _m, r in a.fx if r[0] == 0x272c and r[1] == GD.FLASH][-1:] == [t0] and
              a.f.get(0x0f000344) == 0.0, str((rm, kills(a, GD), a.f.get(0x0f000344))))
        for _ in range(FADE_N + 2):
            a.step()
            if a.removed is not None:
                break
        sc = [v for t, v in a.scale if t > t0]
        want = [f32(STAND_S * (1.0 - (1.0 - FADE_TO) * k / FADE_N)) for k in range(2, FADE_N + 1)]
        check('P4 v28.2 %s: then shrinking (%s) and removed on frame %d (%d frames: a quick fade, not a pop); no '
              'wave more, not placed again' % (what, ', '.join('%.2f' % v for v in sc), t0 + FADE_N - 1, FADE_N),
              all(near(x, y, 1e-4) for x, y in zip(sc, want)) and len(sc) == len(want) and
              a.removed == t0 + FADE_N - 1 and len(waves(a, GD)) == nw and
              not [p for p in a.place if p[0] > t0], str((sc, a.removed)))
    # told before it found him (his VAR_28 9 already): it finds him, doesn't report 3, vanishes
    a = Art(path, cpath)
    a.f[0x0f000340] = 0.0
    a.step()
    a.f[0x0f000340], a.f[0x0f000345], a.f[0x0f000344] = 73.0, 7349.0, 9.0
    a.step()
    check('P4 v28.2 he was hit before it found him (his VAR_28 9 then): no report (3), its vanish on the frame it finds '
          'him (his VAR_28 0)', a.f.get(0x0f000344) == 0.0 and [t for t, op in a.atk if op == 0x2719] == [2],
          str((a.f.get(0x0f000344), a.atk)))
    # a shield hit / nothing: his VAR_28 3: no vanish
    a = gust_run(path, cpath, 80)
    check('P4 v28.2 his VAR_28 3 (no hit): never vanishes (the tap to its end)', a.removed == LEN_TAP - 2 and
          not [p for p in a.scale if p[1] < STAND_S - 1e-3], str(a.removed))


def follow_art_checks(path, cpath, GD):
    """v28.2: the stand placed every frame at his VAR_26 / VAR_27 (his MSC eases them after him: gm_pl_follow): it
    moves with them, its waves set out where it is on their frame (placed first, the same frame), its facing its own"""
    a = Art(path, cpath)
    for k in range(1, 60):
        a.f[0x0f000342] = 20.0 + 2.0 * k
        a.f[0x0f000343] = 5.0 + (k % 7)
        a.step()
    ok = all(p[1] == f32(20.0 + 2.0 * p[0]) and p[2] == f32(5.0 + (p[0] % 7) + LIFT) for p in a.place)
    check('P5 v28.2 its place follows his VAR_26 / VAR_27 every frame (moved 2 a frame, bobbing), %g over them' % LIFT,
          ok and {p[0] for p in a.place} == set(range(1, 60)), str(a.place[:3]))
    order = [(t, kind) for t, kind in a.seq if kind in ('place', 'wind')]
    wt = sorted({t for t, kind in order if kind == 'wind'})
    check('P5 v28.2 each wave made after its place on that frame (its pieces set out where it is then): frames %s'
          % wt, wt and all(order.index((t, 'place')) < order.index((t, 'wind')) for t in wt), str(order[-6:]))
    a = Art(path, cpath)
    for k in range(1, 30):
        if k == 10:
            a.olr = -1.0
        a.step()
    check('P5 v28.2 he turns: it keeps the facing it was made with (set once)', a.face == [(1, 1.0), (1, 'rot')],
          str(a.face))


WIND_LEN = 30.0                     # a gust's travel at size 1 (tools/gigamac_down_special.py WIND_TRAVEL)


def _qn(q):
    q = np.array(q, float)
    return q if q[3] >= 0 else -q


def pose_checks(sp, model, pac_in, GD):
    """v24: the stand's motions: an upright float facing its way (no turn of its own)"""
    import omo
    bones = omo.vbn_read(os.path.join(model, 'model.vbn'))

    def P(o, f, b):
        return np.array(omo.world(o, bones, f)[b], float)[:3, 3]
    # v28.3: L = R but for RotN, moved back DEPTH (world -Z) by each facing: R along the article's +X, L along -X
    d = DEPTH / STAND_S
    for m in ('Tap', 'Hold'):
        oR, oL = omo.Omo(sp['FitGigamacPlatinum%sR.omo' % m]), omo.Omo(sp['FitGigamacPlatinum%sL.omo' % m])
        rot = bones[1][2]
        same, offs = True, []
        for _n, _p, h in bones:
            for f in range(0, oR.frames, 7):
                a_, b_ = oR.sample(h, f), oL.sample(h, f)
                if a_ is None or b_ is None:
                    same = same and a_ == b_
                    continue
                if h == rot:
                    offs.append(tuple(np.array(P(oR, f, 'RotN')) - np.array(P(oL, f, 'RotN'))))
                    same = same and np.allclose(a_[1], b_[1], atol=1e-5)
                else:
                    same = same and all(np.allclose(x, y, atol=1e-5) for x, y in zip(a_, b_))
        check('S2 v28.3 %sL = %sR (v23\'s 60 degree turns gone) but for RotN: moved %g world units back (the article\'s '
              '+X x %.2f in R: world -Z facing right; -X in L: world -Z facing left; X apart %.2f)'
              % (m, m, DEPTH, d, offs[0][0] if offs else 0), same and offs and
              all(np.allclose(o_, (2 * d, 0.0, 0.0), atol=1e-3) for o_ in offs), str(offs[:2]))
    tap, hold = omo.Omo(sp['FitGigamacPlatinumTapR.omo']), omo.Omo(sp['FitGigamacPlatinumHoldR.omo'])
    up, fronts, low, bob = [], [], [], []
    for f in range(tap.frames):
        hip, neck = P(tap, f, 'HipN'), P(tap, f, 'NeckN')
        v = neck - hip
        up.append(math.degrees(math.acos(v[1] / np.linalg.norm(v))))
        fronts.append(GD.front_angle(tap, bones, f))
        low.append(min(P(tap, f, 'LToeN')[1], P(tap, f, 'RToeN')[1]))
        bob.append(P(tap, f, 'RotN')[1])
    check('S2 upright: the spine (HipN to NeckN) within 25 degrees of vertical on every frame (max %.0f)' % max(up),
          max(up) <= 25.0)
    # v28: the taunt's body turns with the pump (its guard before it more side-on, the punch swinging the chest out):
    # its facing set in the held guard after the landing
    land = HIT_TAP - 1
    held = fronts[land + 5:]
    check('S2 facing its way: the chest %d degrees off its facing toward the camera in the held guard after the pump '
          '(frames %d - %d: %.0f - %.0f; his Wait: 33); the guard before it steady (%.0f - %.0f), the punch swinging '
          'it (%.0f - %.0f)' % (-GD.FRONT, land + 5, len(fronts) - 1, min(held), max(held),
                                min(fronts[:land - GD.PUMP_RUN]), max(fronts[:land - GD.PUMP_RUN]),
                                min(fronts[land - GD.PUMP_RUN:land + 5]), max(fronts[land - GD.PUMP_RUN:land + 5])),
          all(abs(a - GD.FRONT) <= 8 for a in held) and
          max(fronts[:land - GD.PUMP_RUN]) - min(fronts[:land - GD.PUMP_RUN]) < 1.0)
    w = omo.world(tap, bones, 0)
    hipy = np.array(w['HipN'])[1, 3]
    check('S2 the legs hang: both toes under the hip by 6+ (model units)', all(hipy - y >= 6 for y in low[:1]),
          str((hipy, low[0])))
    check('S2 a bob of RotN +- %g every %d frames' % (GD.BOB, GD.BOB_PERIOD),
          near(max(bob) - min(bob), 2 * GD.BOB, 0.05), str(max(bob) - min(bob)))
    d = dict(omo.pac_read(pac_in))
    wait = omo.Omo(d['FitLittlemacBodyMainA00Wait1.omo'])
    knee = [np.array(omo.world(wait, bones, f)[k])[1, 3] * 1.09 for f in range(0, wait.frames, 5)
            for k in ('LKneeJ', 'RKneeJ')]
    import nud_preview as NP
    items, nb, bind = NP.load(model)
    lows = []
    for f in (0, 8, 13, 22, 30):
        pts = np.concatenate([it['pos'] for it in NP.pose(items, nb, bind, tap, f)])
        lows.append(pts[:, 1].min() * STAND_S + LIFT)
    check('S2 its boots at his knees: the lowest vertex x %g + %g up %.1f - %.1f over his floor '
          '(his knees in Wait %.1f - %.1f)' % (STAND_S, LIFT, min(lows), max(lows), min(knee), max(knee)),
          min(knee) - 1.0 <= min(lows) and max(lows) <= max(knee) + 1.0)
    # v28: the pump (his Down Taunt's last, AppealLwR): its upper body the taunt's frame by frame, the pump landing
    # (frame 54: the fist pulled down to his chin) on the hit's motion frame, the guard before it (42) PUMP_RUN
    # frames earlier, the fist raised over his head between (50), pulled down by the landing
    src = omo.Omo(d[GD.PUMP])
    h = {nm: hh for nm, _p, hh in bones}
    skip = {h[b] for b in GD.LEG_BONES + GD.LEG_ROOTS + ('HipN', 'TransN', 'RotN')}

    def same_local(o, f, sf):
        return max(max(abs(x - y) for x, y in zip(_qn(o.sample(nd[1], f)[1]), _qn(src.sample(nd[1], sf)[1])))
                   for nd in o.nodes if nd[1] not in skip and src.node(nd[1]) is not None)
    for o, hit, name, end in ((tap, HIT_TAP, 'tap', GD.PUMP_LAND + tap.frames - HIT_TAP),
                              (hold, HIT_HOLD, 'hold', GD.PUMP_HOLD)):
        land, start = hit - 1, hit - 1 - GD.PUMP_RUN
        e1, e0, e2 = same_local(o, land, int(GD.PUMP_LAND)), same_local(o, start, int(GD.PUMP_FROM)), \
            same_local(o, o.frames - 1, int(round(end)))
        check('S2 v28 the %s: the upper body his Down Taunt\'s: its frame %d (the pump\'s landing) on motion frame %d '
              '(the hit\'s), its frame %d (the guard) on %d, %d on its last (%d) (local rotations within %.4f / %.4f / '
              '%.4f)' % (name, GD.PUMP_LAND, land, GD.PUMP_FROM, start, end, o.frames - 1, e1, e0, e2),
              e1 < 0.01 and e0 < 0.01 and e2 < 0.01)
        hy = [max(P(o, f, 'LHandN')[1], P(o, f, 'RHandN')[1]) for f in range(start, land + 1)]
        head = P(o, land - 4, 'HeadN')[1]
        check('S2 v28 the %s\'s pump: a fist raised to the head (%.1f, the head %.1f) and pulled down by the landing '
              '(%.1f)' % (name, max(hy), head, hy[-1]), max(hy) >= head - 1.0 and max(hy) - hy[-1] >= 3.0)
    same = all(max(abs(x - y) for u, v in zip(tap.sample(n[1], f), hold.sample(n[1], f)) for x, y in zip(u, v)) < 1e-3
               for n in tap.nodes for f in range(10))
    check('S2 Tap / Hold the same on frames 0 - 9 (the switch keeps the frame)', same)


def s_checks(din, dout, pac_in, game_base=None):
    import acmd
    import gigamac_acmd_base as AB
    import omo
    import gigamac_down_special as GD
    b = os.path.join(dout, 'script', 'animcmd', 'body')
    d = open(os.path.join(din, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    mine = {(k, mt[sl]) for k, sl in GD.body_scripts()}
    for k in ('game', 'effect', 'sound', 'expression'):
        fi, fo = acmd.ACMDFile.load(AB.path(din, k, game_base)), acmd.ACMDFile.load(os.path.join(b, k + '.bin'))
        same = all(fo.scripts.get(h) is not None and [(x.ident, x.params) for x in fo.scripts[h]] ==
                   [(x.ident, x.params) for x in sc] for h, sc in fi.scripts.items() if (k, h) not in mine)
        check('S1 body %s: every other script as before' % k, same)
        for (kk, sl), lines in GD.body_scripts().items():
            if kk == k:
                want = [GD.cmd(t) for t in lines] + [acmd.Command(acmd.END)]
                got = fo.scripts.get(mt[sl])
                check('S1 body %s 0x%X as written' % (k, sl), got is not None and cmds_eq(got, want))
        raw = open(os.path.join(b, k + '.bin'), 'rb').read()
        fo.save(os.path.join(os.path.dirname(MSC), '_rt.bin'))
        check('S1 body %s re-encodes to itself' % k, open(os.path.join(os.path.dirname(MSC), '_rt.bin'), 'rb').read() == raw)
        os.remove(os.path.join(os.path.dirname(MSC), '_rt.bin'))
    hit_names = {'extended_special_hitbox', 'special_hitbox', 'hitbox', 'extra_extended_special_hitbox'}
    g = acmd.ACMDFile.load(os.path.join(b, 'game.bin'))
    check('S1 no hitbox in the body\'s down special scripts (the MSC makes them; v28: 0x291 not the down special\'s, '
          'v27\'s weak throw)',
          all(acmd.INFO[x.ident]['name'].lower() not in hit_names for sl in (SW, SLW_HIT, SAIR)
              for x in g.scripts[mt[sl]]))
    w = os.path.join(dout, 'script', 'animcmd', 'weapon', 'platinum')
    d = open(os.path.join(w, 'motion.mtable'), 'rb').read()
    wm = struct.unpack('>%dI' % (len(d) // 4), d)
    check('S1 the stand\'s motion.mtable: TapR, HoldR, TapL, HoldL',
          list(wm) == [acmd.crc('Platinum' + m) for m in GD.MOTIONS])
    wg = acmd.ACMDFile.load(os.path.join(w, 'game.bin'))
    syn = acmd.INFO[acmd.BY_NAME['extra_extended_special_hitbox']]['syntax']
    for m, hit, z1 in (('TapR', HIT_TAP, Z1), ('HoldR', HIT_HOLD, Z1_HOLD), ('TapL', HIT_TAP, Z1),
                       ('HoldL', HIT_HOLD, Z1_HOLD)):
        sc = wg.scripts[acmd.crc('Platinum' + m)]
        names = [acmd.INFO[x.ident]['name'] for x in sc]
        hb = [x for x in sc if acmd.INFO[x.ident]['name'].lower() == 'extra_extended_special_hitbox']
        fr = [x.params[0] for x in sc if acmd.INFO[x.ident]['name'].lower() == 'frame']
        if not hb:
            check('S1 %s: its hit' % m, False)
            continue
        f = dict(zip(syn, hb[0].params))
        # v24: the script's numbers are in the stand's frame (lifted LIFT, x its scale): x STAND_S + LIFT = the world's
        wy, wy2, wz, wz2, wr = (f['Y'] * STAND_S + LIFT, f['Y2'] * STAND_S + LIFT, f['Z'] * STAND_S, f['Z2'] * STAND_S,
                                f['Size'] * STAND_S)
        check('S1 %s: the hit on frame %d, the capsule in the world (Y 24, Z -12 to %g (v25: the tap 96), radius 26: '
              'the MSC\'s pull area) = the script\'s x %g + %g up, NoScale 0 (v28.2: the stand smaller, its hit not)'
              % (m, hit, z1, STAND_S, LIFT),
              fr[:1] == [hit] and all(near(a, b, 0.01) for a, b in ((wy, CY), (wy2, CY), (wz, Z0), (wz2, z1), (wr, R)))
              and f['NoScale'] == 0, str((wy, wz, wz2, wr)))
        check('S1 %s: 2 %%, BKB 10, KBG 0, HitstunMul -17 (v25: %d frames of stun = 10 x 0.4 + 17; v23 -24), shield '
              'damage 0, DisableHitlag' % (m, STUN), f['Damage'] == 2 and
              f['BKB'] == 10 and f['KBG'] == 0 and f['HitstunMul'] == -(STUN - 4) and f['ShieldDamage'] == 0 and
              f['DisableHitlag'] == 1 and f['IgnoreInvuln'] == 0)
        kb = [x.params for x in sc if acmd.INFO[x.ident]['name'].lower() == 'hitbox_kb_limit']
        hold = [x.params for x in sc if acmd.INFO[x.ident]['name'].lower() == 'hitbox_hold']
        gone = GD.HB_FRAMES_HOLD if 'Hold' in m else 2
        check('S1 %s: KB 10 / 10 (the same at every %%), Hitbox_Hold 2, gone after %d%s' % (
            m, gone, ' (v28.2: out through the longest pull, %d frames + 2; the MSC removes it at its pull\'s end + 2)'
            % PULL_MAX if 'Hold' in m else ''),
              kb == [[0, 10, 10]] and hold == [[0, 2]] and 'Remove_All_Hitboxes' in names and
              (gone == PULL_MAX + 2 or 'Tap' in m) and
              [x.params[0] for x in sc if acmd.INFO[x.ident]['name'].lower() == 'wait'] == [gone], str((kb, hold)))
    fx_checks(w, GD)
    # v28.4 (the user: "remove the sound effects from grounded down special ... just make it his down smash voiceline and
    # a common wind sound effect"): the summon's one sound his down smash's voice; the stand silent; the air's kept
    snd = acmd.ACMDFile.load(os.path.join(b, 'sound.bin'))
    sid = [x.params[0] for x in snd.scripts.get(acmd.crc('AttackLw4'), [])
           if acmd.INFO[x.ident]['name'] == 'Sound_Effect']
    lw = [(acmd.INFO[x.ident]['name'], list(x.params)) for x in snd.scripts[mt[SW]] if x.ident != acmd.END]
    check('S3 v28.4 SpecialLw\'s sound (0x%X): his down smash\'s voice alone (Sound_Effect 0x82C0006, AttackLw4\'s first '
          'of %s; v25 - v28.3 nothing here, the stand\'s wind 0x82B001D)' % (SW, ['0x%X' % v for v in sid]),
          lw == [('Sound_Effect', [0x82C0006])] and sid[:1] == [0x82C0006], str(lw))
    ws = acmd.ACMDFile.load(os.path.join(w, 'sound.bin'))
    check('S3 v28.4 the stand\'s sound.bin: its four motions\' scripts empty (v25 - v28.3: the wind 0x82B001D)',
          sorted(ws.scripts) == sorted(acmd.crc('Platinum' + m) for m in GD.MOTIONS) and
          all([x.ident for x in sc] in ([], [acmd.END]) for sc in ws.scripts.values()), str(ws.scripts))
    si = acmd.ACMDFile.load(AB.path(din, 'sound', game_base))
    check('S3 v28.4 SpecialAirLw\'s sounds kept (0x%X as in the base)' % SAIR,
          [(x.ident, x.params) for x in snd.scripts[mt[SAIR]]] == [(x.ident, x.params) for x in si.scripts[mt[SAIR]]] or
          ('sound', SAIR) in GD.body_scripts())
    for k in ('game', 'effect', 'sound', 'expression'):
        p = os.path.join(w, k + '.bin')
        fo = acmd.ACMDFile.load(p)
        ok = True
        for h, sc in fo.scripts.items():
            for x in sc:
                if x.ident == acmd.END:
                    continue
                try:
                    y = GD.cmd(str(x))
                    ok = ok and y.ident == x.ident and len(y.params) == len(x.params) and all(
                        abs(float(a) - float(b)) <= 1e-4 * max(1.0, abs(float(b))) for a, b in zip(y.params, x.params))
                except Exception as e:  # noqa: BLE001
                    print('    round trip:', x, e)
                    ok = False
        check('S1 the stand\'s %s: every command formats and parses back' % k, ok)
    # S2 motions
    pin, pout = dict(omo.pac_read(pac_in)), dict(omo.pac_read(os.path.join(dout, 'motion', 'body', 'main.pac')))
    check('S2 the slam (27 frames) and the landing (40) in main.pac',
          omo.Omo(pout[GD.PAC_SLAM]).frames == 27 and omo.Omo(pout[GD.PAC_LAND]).frames == 40)
    check('S2 the rest of main.pac as before', all(pout[n] == x for n, x in pin.items() if n not in (GD.PAC_SLAM, GD.PAC_LAND))
          and set(pin) == set(pout))
    sp = dict(omo.pac_read(os.path.join(dout, 'motion', 'platinum', 'main.pac')))
    lens = [omo.Omo(sp['FitGigamacPlatinum%s.omo' % m]).frames for m in GD.MOTIONS]
    check('S2 the stand\'s motions %d / %d frames (v28.3: the tap 4 longer, to its fade\'s end)' % (TAP_MOT, HOLD_MOT),
          lens == [TAP_MOT, HOLD_MOT, TAP_MOT, HOLD_MOT], str(lens))
    pose_checks(sp, os.path.join(dout, 'model', 'platinum', 'c00'), pac_in, GD)
    # the model
    import nud
    import nut
    md = os.path.join(dout, 'model', 'platinum', 'c00')
    meshes = nud.read(os.path.join(md, 'model.nud'))
    dn, texs = nut.load(os.path.join(md, 'model.nut'))
    ids = {t.tex_id for t in texs}
    hidden = [m.name for m in meshes if all((p.idx == 0).all() for p in m.polygons)]
    check('S2 the expression meshes hidden, Eye / FaceN / Gamemodel shown',
          sorted(hidden) == sorted(m.name for m in meshes if any('_%s_' % h in m.name for h in GD.HIDDEN_MESHES))
          and len(hidden) == 7, str(hidden))
    mats = [(m.name, mt) for m in meshes for p in m.polygons for mt in p.materials]
    check('S2 every material but the eyes\' alpha-blended (src / dst 1)',
          all((mt.src, mt.dst) == ((0, 0) if '_Eye_' in n else (1, 1)) for n, mt in mats))
    refs = {t['hash'] for _n, mt in mats for t in mt.textures}
    check('S2 every texture the article\'s (0x40C948xx) and in its model.nut (or a common one)',
          all(r in ids or r >> 24 == 0x10 for r in refs) and all(0x40C94800 <= i < 0x40C94810 for i in ids),
          str(sorted(hex(i) for i in refs)))
    alpha = {}
    for t in texs:
        if t.tex_id - 0x40C94800 in (0, 2, 8):
            alpha[t.tex_id - 0x40C94800] = float(nut.decode(dn, t)[..., 3].mean()) / 255.0
    check('S2 the colour textures semi-transparent (%s)' % ', '.join('%d: %.2f' % kv for kv in sorted(alpha.items())),
          len(alpha) == 3 and all(near(v, 0.55, 0.01) for v in alpha.values()))
    # v24: the hair black (texture 0: the hair meshes' only colour texture, FaceN / Talk* / Gamemodel polygons)
    hair = [t for t in texs if t.tex_id == 0x40C94800]
    rgb = nut.decode(dn, hair[0])[..., :3].reshape(-1, 3).astype(float) if hair else np.zeros((1, 3)) + 255
    lum = float((rgb @ np.array([0.299, 0.587, 0.114])).mean())
    users = sorted({n for n, mt in mats if any(t['hash'] == 0x40C94800 for t in mt.textures)})
    check('S2 the hair black: texture 0 near-black (mean %s, luminance %.1f; not 0: the lighting still shades it), the '
          'same 55 %% alpha, on the hair polygons (%s)' % (rgb.mean(0).round().tolist(), lum, ', '.join(users)),
          5 < lum < 40 and rgb.max() < 60 and 'Gamemodel' in users)

# ---------------------------------------------------------------- F (v28.3): the stand's fade, its depth
def f_checks(path, cpath, c):
    """the user (v28.3): "make Platinum fade away shortly after down special finishes the pull and make Platinum moved
    further into the back layer of the camera, more behind Giga Mac\""""
    import gigamac_down_special as GD
    pat = GD.fade_shown()
    for what, switch, n in (('the tap', None, TAP_N), ('the hold, its 10-frame pull', 8, HOLD_N),
                            ('the hold, a 25-frame pull', 8, 25), ('the hold, a 40-frame pull', 8, PULL_MAX)):
        hold = switch is not None
        b = gust_run(path, cpath, 200, switch=switch, pull_n=n)
        at = GD.gust_at(hold)
        last = at + n - 1                               # the pull's last frame (the stand's pl_t)
        f0 = last + FADE_AFTER + 1                      # Art.t = pl_t + 1
        f1 = f0 + FADE_FRAMES - 1
        vis = {}
        for t, v in b.vis:
            vis[t] = v
        before = [t for t, v in b.vis if v == 0 and t < f0]
        got = [vis.get(t) == 1 for t in range(f0, f1 + 1)]
        shown = sum(got)
        check('F1 v28.3 %s: the pull\'s last frame %d (his %d); the fade on its frames %d - %d (his %d - %d: %d after '
              'the pull), shown on %d of its %d frames (%s), removed on its frame %d (his %d); not hidden before it'
              % (what, last, last + 1, f0 - 1, f1 - 1, f0, f1, FADE_AFTER, shown, FADE_FRAMES,
                 ''.join('#' if g else '.' for g in got), f1, f1 + 1),
              got == pat and not before and b.removed == f1 + 1 and b.removed == GD.removal_frame(hold, n) + 1,
              str((got, before[:3], b.removed)))
        firsts = [got[:4].count(True), got[-4:].count(True)]
        check('F1   %s: fading: most frames shown at its start (%d of the first 4), few at its end (%d of the last 4)'
              % (what, firsts[0], firsts[1]), firsts[0] >= 3 and firsts[1] <= 1)
        zs = {z for _t, _x, _y, z in b.place}
        check('F2 v28.3 %s: the article (its bone 0: its hit, its wind) at Z 0 on every frame' % what, zs == {0.0},
              str(zs))
    # his side: the move free again 2 frames after the stand's removal (gm_pl_len), the hold's by its pull's frames
    s = ground(c)
    lens = []
    for m, n in ((1, TAP_N), (2, HOLD_N), (2, 25), (2, PULL_MAX)):
        s.floats[0x0f000300 + 31] = float(n)
        lens.append((m, n, s.vm.call(s.fn['gm_pl_len'], [m])))
    want = [(m, n, GD.removal_frame(m == 2, n) + 3) for m, n, _l in lens]
    check('F3 v28.3 gm_pl_len (his frame the move is free again: the stand removed + 2): %s (tools/gigamac_down_special.py '
          'removal_frame + 3; v28.2 tap 58, hold 139)' % ', '.join('%s %d-frame pull %d' % ('tap' if m == 1 else 'hold',
                                                                                            n, l) for m, n, l in lens),
          lens == want and lens[0][2] == LEN_TAP and lens[1][2] == LEN_HOLD, str((lens, want)))
    # the flash where the model is
    for lr in (1.0, -1.0):
        b = gust_run(path, cpath, 3, lr=lr)
        fl = [gust_req(r) for _t, _mf, r in b.fx if r[0] == 0x272c and r[1] == GD.FLASH]
        fx, fz = GD.flash_x(lr)
        check('F4 v28.3 facing %s: the summon flash on bone 0 at (%.2f, %.2f) model units across (x, z): at the model\'s '
              'chest %g behind' % ('right' if lr > 0 else 'left', fx, fz, DEPTH),
              fl and near(fl[0][2][0], fx, 1e-3) and near(fl[0][2][2], fz, 1e-3) and
              near(math.hypot(fx, fz) * STAND_S, DEPTH, 1e-2), str(fl[:1]))


# ---------------------------------------------------------------- I (v28.3): no invincibility in the down special
def i_checks(din, dout, cpath_gm, cpath_pl, game_base=None):
    """the user (v28.3): "remove the invulnerability from all versions of down special": its scripts (his 0x285 /
    0x289 / 0x28D, the stand's 4 x 4) and its MSC (status 0x155's functions and all they call; the stand's MSC) set no
    invincibility / intangibility / armor: no Body_Collision, Body_State_Set, Set_Bone_Intangibility, Armor_Set,
    Set_Armor, no counter flag (0x2100000E: Little Mac's counter window, his vanilla scripts 0x286 / 0x287 only), no
    HitModule / DamageModule call"""
    import re
    import acmd
    import gigamac_down_special as GD
    bad_cmds = {'body_collision', 'body_state_set', 'set_bone_intangibility', 'armor_set', 'set_armor'}
    d = open(os.path.join(din, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    found, seen = [], 0
    for k in ('game', 'effect', 'sound', 'expression'):
        f = acmd.ACMDFile.load(os.path.join(dout, 'script', 'animcmd', 'body', k + '.bin'))
        for sl in (SW, SLW_HIT, SAIR):
            for x in f.scripts.get(mt[sl], []):
                seen += 1
                nm = acmd.INFO.get(x.ident, {}).get('name', '').lower()
                if nm in bad_cmds or (nm in ('on_flag', 'off_flag') and 0x2100000E in x.params):
                    found.append(('body', k, hex(sl), nm))
        g = acmd.ACMDFile.load(os.path.join(dout, 'script', 'animcmd', 'weapon', GD.ART, k + '.bin'))
        for h, sc in g.scripts.items():
            for x in sc:
                seen += 1
                nm = acmd.INFO.get(x.ident, {}).get('name', '').lower()
                if nm in bad_cmds or nm in ('on_flag', 'off_flag'):
                    found.append(('platinum', k, hex(h), nm))
    check('I1 v28.3 the down special\'s scripts (his 0x285 / 0x289 / 0x28D, the stand\'s): no Body_Collision / '
          'Body_State_Set / Set_Bone_Intangibility / armor / counter flag (%d commands read)' % seen, not found,
          str(found))

    def funcs(path):
        src = open(path).read()
        out = {}
        for m in re.finditer(r'^[a-z][\w ]*?\b(\w+)\(([^)]*)\)\s*\n\{', src, re.M):
            i = m.end()
            depth, j = 1, i
            while depth:
                depth += {'{': 1, '}': -1}.get(src[j], 0)
                j += 1
            out[m.group(1)] = src[i:j]
        return out
    gm = funcs(cpath_gm)
    todo, reach = ['func_2309', 'func_2310', 'func_2311', 'func_2312'], set()
    while todo:
        f = todo.pop()
        if f in reach or f not in gm:
            continue
        reach.add(f)
        todo += [x for x in re.findall(r'\b(\w+)\(', gm[f]) if x in gm]
    hits = sorted((f, m) for f in reach for m in re.findall(r'\b(HitModule|DamageModule)\w*\(', gm[f]))
    pl = funcs(cpath_pl)
    phits = sorted((f, m) for f, b in pl.items() for m in re.findall(r'\b(HitModule|DamageModule)\w*\(', b))
    check('I2 v28.3 his MSC: status 0x155 (pre / main / loop / end) and the %d functions it reaches call no HitModule / '
          'DamageModule (no invincibility / intangibility set); the stand\'s MSC none either' % len(reach),
          len(reach) > 20 and not hits and not phits, str((hits[:5], phits[:5])))


def main():
    global MSC
    a = sys.argv[1:]
    opts = {}
    global FX_BANK
    global OWN_FX
    for o, n in (('--article', 1), ('--acmd', 2), ('--main-pac', 1), ('--game-base', 1), ('--common-fx', 1),
                 ('--own-fx', 1)):
        if o in a:
            i = a.index(o)
            opts[o] = a[i + 1:i + 1 + n]
            del a[i:i + 1 + n]
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    MSC = a[0]
    FX_BANK = opts.get('--common-fx', [None])[0]
    OWN_FX = opts.get('--own-fx', [None])[0]
    c = a[1] if len(a) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    ar.MSC = ns.MSC = MSC
    g_checks(c)
    g12_checks(c)
    b_checks(c)
    d_checks(c)
    e_checks(c)
    w_checks(c)
    a_checks(c)
    if '--article' in opts:
        p_checks(opts['--article'][0], os.path.join(os.path.dirname(HERE), 'fighters/gigamac/weapons/platinum.c'))
        p2_checks(opts['--article'][0], os.path.join(os.path.dirname(HERE), 'fighters/gigamac/weapons/platinum.c'))
        f_checks(opts['--article'][0], os.path.join(os.path.dirname(HERE), 'fighters/gigamac/weapons/platinum.c'), c)
    if '--acmd' in opts and '--main-pac' in opts:
        s_checks(opts['--acmd'][0], opts['--acmd'][1], opts['--main-pac'][0], opts.get('--game-base', [None])[0])
        i_checks(opts['--acmd'][0], opts['--acmd'][1], c,
                 os.path.join(os.path.dirname(HERE), 'fighters/gigamac/weapons/platinum.c'))
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
