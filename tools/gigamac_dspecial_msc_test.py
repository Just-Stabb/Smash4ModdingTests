#!/usr/bin/env python3
"""Giga Mac v23 - v25 (fighters/gigamac/README.md "GigaMac v23", "GigaMac v25"): his down special in his compiled MSC, frame by frame in the
neutral special test's simulator (tools/gigamac_nspecial_msc_test.py NSim: the air run test's status flow, the MSC
interpreter, the kinetics mocked, AttackModule recorded and the boxes out simulated), with the other fighters as player
slots (their place, status, situation, hitstun; position / status / SLOT_FACE writes recorded), and Giga Mac
Platinum's own MSC (fighters/gigamac/weapons/platinum.c) run the same way against a mocked owner.

  python3 tools/gigamac_dspecial_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--article PLATINUM.mscsb]
        [--acmd IN_DIR OUT_FIGHTER] [--game-base GAME.bin] [--main-pac IN_MAIN.pac]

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
- S1 (--acmd) the scripts: body 0x285 / 0x289 / 0x28D / 0x291 as tools/gigamac_down_special.py writes them (no hitbox:
  the MSC's), every other script as IN_DIR's; the stand's 4 (motion.mtable order), its hit (frame 10 / 30, the capsule,
  2 %, BKB 10, KB 10 / 10, HitstunMul -24, shield damage 0 (never negative), DisableHitlag, Hitbox_Hold 2, gone after
  2; v24: in its frame, x 1.363 + 9 up = the area); every command formats and parses back; the files re-encode to
  themselves; v24 (fx_checks) the effects: the flash and the wind's streaks only, white / gray, each aimed at the
  stand's chest, each gust's streaks later and nearer, from both sides inside the area, from frame 9 / 10 through the
  pull, at most 20 at once; the L scripts the R ones;
- S2 (--acmd) the motions: the slam (27 frames) and landing (40) in main.pac, the rest as IN's; the stand's 4 (40 / 64
  frames: gm_pl_len - 2), Tap and Hold the same on frames 0 - 9; v24 (pose_checks): L = R, upright, the chest 30
  off its facing, the legs hanging, the bob, its boots at his knees, the arms spread at the inhale; the model: the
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
DECIDE, HIT_TAP, HIT_HOLD, LEN_TAP, LEN_HOLD = 8, 26, 58, 58, 158  # v25 (v23: 10, 30, 42, 66): move frames
Z0, Z1, CY, R, MARGIN, BODY = -12.0, 96.0, 24.0, 26.0, 2.0, 6.0     # v25: Z1 the tap's (v23: 64, the hold's still)
Z1_HOLD = 64.0
TAP_ACT, HOLD_ACT = 47, 31          # v25: actionable (Wait asked the frame before)
STUN = 21                           # v25: the pull's stun (HitstunMul -17 on KB 10: 10 x 0.4 + 17)
HOLD_GAP = 90                       # v25: the hold's stand stays this long after its pull
STAND_S, LIFT = 1.363, 9.0                  # v24: the stand's scale (his 1.09 x 1.25) and lift over his floor
START, KEEP, DRAG, HOP, HOP_G, FALL_G, FALL_MAX, SLAM_END = 18, 0.6, 0.985, 1.4, 0.15, 0.35, 5.0, 26.0
LAND_LAG = 40
SLOT_FACE = 0x0F0003CE
FLY = 0x47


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
        self.my_st = None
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
    check('G3 from behind him too, in the air: X and Y to the point', near(s.others[2]['x'], px) and
          near(s.others[2]['y'], 0.0), str(s.others[2]))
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
    check('A2 the body hit made on frame 18, ids 0 / 1, once', made == [(START, 0), (START, 1)], str(made))
    b0, b1 = tr[START - 1]['boxes'].get(0), tr[START - 1]['boxes'].get(1)
    check('A2 none before frame 18', all(not r['boxes'] for r in tr[:START - 2]))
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
        check('A2 12 %, 45, KBG 75, BKB 45', all(near(f[k], v) for f in (f0, f1) for k, v in
                                                 (('Damage', 12.0), ('Angle', 45), ('KBG', 75), ('BKB', 45))), str(f0))
        check('A2 away from him: ahead FacingRestrict 3, behind 4', f0['FacingRestrict'] == 3 and
              f1['FacingRestrict'] == 4 and f0['Z'] > 0 and f1['Z'] < 0, str((f0['Z'], f1['Z'])))
        check('A2 shield damage 0, no rehit, Ground/Air 3', all(f['ShieldDamage'] == 0 and f['Rehit'] == 0 and
                                                                 f['Ground/Air'] == 3 for f in (f0, f1)))
    else:
        check('A2 the body boxes out on frame 18', False, str(tr[START - 1]['boxes']))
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
    check('A4 landing in the startup: no hit, the same lag', made == [] and any(r['mot'] == SLW_HIT for r in tr),
          str(made))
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
        self.f = {0x0f000340: 73.0, 0x0f000341: 0.0, 0x0f000342: 20.0, 0x0f000343: 5.0, 0x0f000345: 7349.0}
        self.held = []                      # v24: motions set at rate 0 (the still first pose), (frame, motion, frame)
        self.st, self.kind = 0x155, 0x49
        self.motions, self.place, self.vis, self.removed, self.mframe = [], [], [], None, 0.0
        self.t = 0
        self.face, self.scale = [], []      # v24: (frame, set_lr value / 'rot' for update_rot_y_lr), (frame, scale)
        self.olr = lr                       # his facing (his slot's 0x0f000023)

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
    check('P1 placed at VAR_26 / VAR_27 + %g (lifted), Z -6' % LIFT, a.place[-1][1:] == (20.0, 5.0 + LIFT, -6.0),
          str(a.place[-1:]))
    check('P1 facing his way: set_lr(1), then update_rot_y_lr (the model turned), on frame 1',
          a.face == [(1, 1.0), (1, 'rot')], str(a.face))
    check('P1 its scale %g (his 1.09 x 1.25: PostureModule 0x2713) before it is placed' % STAND_S,
          a.scale[:1] == [(1, f32(STAND_S))], str(a.scale[:2]))
    RT, RH = LEN_TAP - 2, LEN_HOLD - 2          # v25: its motions' lengths (56 / 156; v23: 40 / 64)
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
    check('P1 the hold: still out on frame %d (v25: %d frames after its pull)' % (RH - 1, HOLD_GAP),
          a.removed is None, str(a.removed))
    a.step()
    check('P1 the hold: removed on frame %d' % RH, a.removed == RH, str(a.removed))
    a = Art(path, cpath)
    for _ in range(5):
        a.step()
    a.st = 0xb1
    a.step()
    check('P1 removed when he is KO\'d', a.removed == 6, str(a.removed))
    check('P1 v25: and its report back to 0', a.f.get(0x0f000344) == 0.0, str(a.f.get(0x0f000344)))


# ---------------------------------------------------------------- S (scripts, motions, model)
def cmds_eq(a, b):
    """the same commands, floats to float32 precision"""
    return len(a) == len(b) and all(x.ident == y.ident and len(x.params) == len(y.params) and all(
        abs(float(u) - float(v)) <= 1e-5 * max(1.0, abs(float(v))) for u, v in zip(x.params, y.params))
        for x, y in zip(a, b))


def fx_checks(w, GD):
    """v25: the stand's effect scripts: the wind, gusts of PtcCommonMagicpotWind blowing in on the stand (v24: streaks
    of PtcCommonAttackLine)"""
    import acmd
    import fx_render as FX
    import gigamac_nspecial_preview as NSP
    e = acmd.ACMDFile.load(os.path.join(w, 'effect.bin'))
    # the pull in the scripts' FRAME numbers: FRAME(N) fires on the stand's frame N = his move frame N (README v18 / v25)
    tap, hold = (HIT_TAP, HIT_TAP + TAP_N - 1), (HIT_HOLD, HIT_HOLD + HOLD_N - 1)
    for m, (p0, p1) in (('TapR', tap), ('HoldR', hold), ('TapL', tap), ('HoldL', hold)):
        text = acmd.fmt_script(e.scripts[acmd.crc('Platinum' + m)])
        calls, last = [], None
        for F_, name, a in NSP.parse_script(text):
            if name == 'Graphic_Effect':
                last = [F_, a, None]
                calls.append(last)
            elif name == 'LAST_EFFECT_SET_COLOR' and last is not None:
                last[2] = (a['Red'], a['Green'], a['Blue'])
        gids = {int(a['Graphic']) for _f, a, _c in calls}
        check('S1 %s: effects: the summon flash and the wind gusts (PtcCommonMagicpotWind) only (v24\'s streaks gone)'
              % m, gids == {GD.FLASH, GD.WIND}, str(sorted(hex(g) for g in gids)))
        st = [(f, a, c) for f, a, c in calls if int(a['Graphic']) == GD.WIND]
        cols = {c for _f, _a, c in st}
        check('S1 %s: every gust white or gray (R = G = B within 8, 120 - 255; no purple): %s' % (m, sorted(cols)),
              all(c is not None and max(c) - min(c) <= 8 and 120 <= min(c) for c in cols) and (255, 255, 255) in cols
              and len(cols) >= 3)
        # in the world: x STAND_S + LIFT (the stand's frame, as the hit); +Z (the gust's travel) from the call's rotation
        ok_aim, ok_reach, ok_area, sides, frames_ = True, True, True, set(), set()
        for f, a, c in st:
            z, y = a['Z'] * STAND_S, a['Y'] * STAND_S + LIFT
            d = FX.rot_xyz(np.radians([a['XRot'], a['YRot'], a['ZRot']])) @ np.array([0.0, 0.0, 1.0])
            to = np.array([0.0, GD.WIND_AIM[1] - y, GD.WIND_AIM[0] - z])
            dist = float(np.linalg.norm(to))
            ok_aim = ok_aim and float(np.dot(d, to)) / dist > math.cos(math.radians(2.0)) and abs(d[0]) < 1e-6
            ok_reach = ok_reach and abs(a['Size'] * STAND_S * GD.WIND_TRAVEL - dist) < 1.0 and dist > 25.0
            ok_area = ok_area and math.hypot(z - min(max(z, Z0), Z1), y - CY) <= R + MARGIN
            sides.add(1 if z > 0 else -1)
            frames_.add(int(f))
        check('S1 %s: each gust blows in: its +Z (the rings\' travel) aimed at the stand\'s chest (within 2 degrees)' % m,
              ok_aim)
        check('S1 %s: each gust\'s size its distance to the chest / %g (its rings end there), from 25 out or more' % (
              m, GD.WIND_TRAVEL), ok_reach)
        check('S1 %s: from both sides (ahead and behind), inside the pull area, %d gusts' % (m, len(st)),
              sides == {1, -1} and ok_area and len(st) >= 7)
        lo, hi = min(frames_), max(frames_)
        check('S1 %s: the gusts from frame 9 (after the decision, frame %d) through the build-up, at most 3 frames '
              'apart, the last by the hit (%d) and still blowing through the pull (to %d): %d - %d' % (
                  m, DECIDE, p0, p1, lo, hi),
              lo == 9 and p0 - 4 <= hi <= p0 and hi + 24 >= p1 and
              all(b_ - a_ <= 3 for a_, b_ in zip(sorted(frames_), sorted(frames_)[1:])))
        life = 29                                   # a call's rings: births over 7 frames, life 22
        peak = max(sum(1 for f, _a, _c in st if f <= k < f + life) for k in range(0, 200))
        check('S1 %s: at most %d gusts at once (%d: the shared pool of 100)' % (m, 12, peak), peak <= 12)
        fl = [(f, a, c) for f, a, c in calls if int(a['Graphic']) == GD.FLASH]
        check('S1 %s: the summon flash on frame 0 at its chest (%g over his floor), purple' % (m, GD.WIND_AIM[1]),
              len(fl) == 1 and fl[0][0] == 0 and near(fl[0][1]['Y'] * STAND_S + LIFT, GD.WIND_AIM[1], 0.01) and
              fl[0][2] == GD.FX_PURPLE)
    r, l = e.scripts[acmd.crc('PlatinumTapR')], e.scripts[acmd.crc('PlatinumTapL')]
    check('S1 the L scripts the R ones (the model turned by the MSC: bone 0\'s +Z is its facing either way)',
          [(x.ident, x.params) for x in r] == [(x.ident, x.params) for x in l])


def pose_checks(sp, model, pac_in, GD):
    """v24: the stand's motions: an upright float facing its way (no turn of its own)"""
    import omo
    bones = omo.vbn_read(os.path.join(model, 'model.vbn'))
    check('S2 TapL = TapR, HoldL = HoldR (v23\'s 60 degree turns gone)',
          sp['FitGigamacPlatinumTapL.omo'] == sp['FitGigamacPlatinumTapR.omo'] and
          sp['FitGigamacPlatinumHoldL.omo'] == sp['FitGigamacPlatinumHoldR.omo'])
    tap, hold = omo.Omo(sp['FitGigamacPlatinumTapR.omo']), omo.Omo(sp['FitGigamacPlatinumHoldR.omo'])

    def P(o, f, b):
        return np.array(omo.world(o, bones, f)[b], float)[:3, 3]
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
    check('S2 facing its way: the chest %d degrees off its facing toward the camera on every frame (his Wait: 33) '
          '(%.0f - %.0f)' % (-GD.FRONT, min(fronts), max(fronts)), all(abs(a - GD.FRONT) <= 8 for a in fronts))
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
    # the breath: the head back and the arms out at the pull (frame 13 / 33) against frame 0
    for o, k, name in ((tap, HIT_TAP + 1, 'tap'), (hold, HIT_HOLD + 3, 'hold')):
        span0 = np.linalg.norm(P(o, 0, 'LHandN') - P(o, 0, 'RHandN'))
        span1 = np.linalg.norm(P(o, k, 'LHandN') - P(o, k, 'RHandN'))
        check('S2 the %s\'s inhale on frame %d: the arms spread (hands %.1f apart, %.1f on frame 0)'
              % (name, k, span1, span0),
              span1 > span0 * 1.3)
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
    check('S1 no hitbox in the body\'s down special scripts (the MSC makes them)',
          all(acmd.INFO[x.ident]['name'].lower() not in hit_names for sl in (SW, SLW_HIT, SAIR, SAIR_HIT)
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
              'the MSC\'s pull area) = the script\'s x %g + %g up, NoScale 0' % (m, hit, z1, STAND_S, LIFT),
              fr[:1] == [hit] and all(near(a, b, 0.01) for a, b in ((wy, CY), (wy2, CY), (wz, Z0), (wz2, z1), (wr, R)))
              and f['NoScale'] == 0, str((wy, wz, wz2, wr)))
        check('S1 %s: 2 %%, BKB 10, KBG 0, HitstunMul -17 (v25: %d frames of stun = 10 x 0.4 + 17; v23 -24), shield '
              'damage 0, DisableHitlag' % (m, STUN), f['Damage'] == 2 and
              f['BKB'] == 10 and f['KBG'] == 0 and f['HitstunMul'] == -(STUN - 4) and f['ShieldDamage'] == 0 and
              f['DisableHitlag'] == 1 and f['IgnoreInvuln'] == 0)
        kb = [x.params for x in sc if acmd.INFO[x.ident]['name'].lower() == 'hitbox_kb_limit']
        hold = [x.params for x in sc if acmd.INFO[x.ident]['name'].lower() == 'hitbox_hold']
        check('S1 %s: KB 10 / 10 (the same at every %%), Hitbox_Hold 2, gone after 2' % m,
              kb == [[0, 10, 10]] and hold == [[0, 2]] and 'Remove_All_Hitboxes' in names and
              [x.params[0] for x in sc if acmd.INFO[x.ident]['name'].lower() == 'wait'] == [2], str((kb, hold)))
    fx_checks(w, GD)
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
    check('S2 the stand\'s motions 40 / 64 frames (gm_pl_len - 2)', lens == [LEN_TAP - 2, LEN_HOLD - 2, LEN_TAP - 2,
                                                                            LEN_HOLD - 2], str(lens))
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


def main():
    global MSC
    a = sys.argv[1:]
    opts = {}
    for o, n in (('--article', 1), ('--acmd', 2), ('--main-pac', 1), ('--game-base', 1)):
        if o in a:
            i = a.index(o)
            opts[o] = a[i + 1:i + 1 + n]
            del a[i:i + 1 + n]
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    MSC = a[0]
    c = a[1] if len(a) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    ar.MSC = ns.MSC = MSC
    g_checks(c)
    a_checks(c)
    if '--article' in opts:
        p_checks(opts['--article'][0], os.path.join(os.path.dirname(HERE), 'fighters/gigamac/weapons/platinum.c'))
    if '--acmd' in opts and '--main-pac' in opts:
        s_checks(opts['--acmd'][0], opts['--acmd'][1], opts['--main-pac'][0], opts.get('--game-base', [None])[0])
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
