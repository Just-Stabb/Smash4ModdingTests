#!/usr/bin/env python3
"""Giga Mac v18 (fighters/gigamac/README.md "GigaMac v18"): his neutral special (the Flash Fist) and Crash Run in his
compiled MSC, frame by frame in the air run test's simulator (tools/gigamac_airrun_msc_test.py: the game's status flow,
the MSC interpreter, the kinetics mocked), with AttackModule / EffectModule / DamageModule recorded and the boxes and
effects that are out simulated (0x272C makes / replaces an id, 0x2718 removes one; EffectModule 0x2717 puts one out,
0x9 kills it).

  python3 tools/gigamac_nspecial_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--param FIGHTER_PARAM.bin]
        [--acmd IN_DIR OUT_DIR] [--game-base GAME.bin] [--pac MAIN.pac --vbn MODEL.vbn]

  --param: kind 0x49's walk_speed_max (0x3000003) and Crash Run's joint (0x130000CB) from it (else 0.6633 / 3, v17's)
  --acmd:  IN_DIR his v14 animcmd/body (+ motion.mtable), OUT_DIR tools/gigamac_neutral_special.py's game / effect.bin
  --game-base: (v24) the game.bin the tool started from instead of IN_DIR's (tools/gigamac_acmd_base.py: the user's
             hand-edited one): the reference for the scripts the tool doesn't write
  --pac / --vbn: his main.pac and model.vbn: the body boxes' coverage on the move's animations

Frames are move frames: frame 1 is SpecialN's (0x152, the B press; its main asks for 0x157, whose main runs at the end of
frame 1). A record is the status that ran its loop that frame; a box made in a loop or main is out for that frame's hit
detection (made before it: the scripts run first).
Checked (N: the neutral special, C: Crash Run):
- N1 the timeline: 0x157 (the charge animation, rate 1) frames 2 - 21, the punch (0x15B) on its own on frame 22 (its
  main at the end of frame 21), nothing pressed or held; the same with every button held / pressed throughout (no
  charge: never 0x158 / 0x15C, no release); Wait asked for on frame 87 (actionable 88; v21: the recovery doubled, v18: 57), Fall in the air; the KO meter
  full: KO Uppercut (0x15D) as vanilla;
- N2 the boxes: the body (ids 3 - 7, Part 2) out frames 4 - 58 (v21; v18: 42) (the nullify window: frame 4 to the recovery's frame
  32 of 60; v18: 16 of 30); the pull (id 1, and 2 in the air) on frame 23 only; the line (id 0) frames 24 - 27: half its length on
  24, all of it on 25 - 27, gone on 28; nothing else; nothing left after the move, nor after a hit / KO mid-move;
- N3 the values: the line (17 %, 48, KBG 75, BKB 80, hitlag x2, SDI 0, Clang 1, rebound 0, shield damage 0, shieldable,
  every target, from his front to 1101 game units ahead at the fist's height: 9.2 / 5.5 in the air), the pull (no
  damage, 270 / 90, WBKB 90, flinchless windboxes), the body boxes (no damage, HitBits 0, Clang 1, not shieldable,
  flinchless, their joints); derived: shield damage 2 / 5 (17 x 1.19 of 50), hitstop 23, shield stun 30 (13
  natural), the knockback table, the pull's reach onto the line;
- N4 the movement: the punch barely forward (0.5 a frame braking 0.05: 2.75), the motion's own movement off; the
  recovery's rate 0.729 from frame 28 (v21: 60 frames: 28 - 87; v18: 1.4838, 30), the sound variable (the strong punch);
  the armor (vanilla's) in the startup only;
- N5 the air: the same frames, the line 5.5 above bone 0, both pulls; landing in the startup / the recovery: the rate
  kept (1 / 0.729), the end on frame 87;
- N6 shields: the shields the line hits (guard damage, in hitlag, ahead within its reach, on its level) get 30 frames of
  stun (1030) and a slide of 6 (the speed for d = 6 under their brake), from frame 25 while the line is out and 4
  frames after; behind him / out of reach / off its level / not in guard damage / not in hitlag / after the window:
  untouched;
- N7 (--acmd) the scripts: game 0x239 / 0x24D empty, the effect scripts tools/gigamac_neutral_special.py writes (blue,
  the line growing with the hitbox (v19): its 8 nearest particles on ACMD frame 4 = the hitbox's first (half-length)
  frame, the far 8 on 5 = its full-length frame, ended on 8), every other script as IN_DIR's (v19's nair:
  tools/gigamac_nair_msc_test.py; v23: not the down special's, tools/gigamac_dspecial_msc_test.py); each command formats and parses back to the same bytes; the files re-encode to
  themselves;
  v20: the shockwave (0x1000001) once on ACMD frame 4: YRot 180 (back along the arm), just ahead of the fist, at
  its height, size 0.25, white (765 x 3);
  v21: the beam down the line's middle (common 0x1000070) 8 times on bone 0 at the line's height, size 0.6, its blue:
  the near 4 on ACMD frame 4 (from the fist past the hitbox's half), the far 4 on 5 (past its end), overlapping, ended
  on 8 with the line;
  v22: the slash down the line's centre (common 0x1000092 PtcCommonAttackLineB) 13 times on bone 0 at the line's
  height, unturned, blue (90, 170, 560), sizes 2 / 3 / 4 from the fist then 5: the near 7 on ACMD frame 4 (its tail at
  the fist, its first head in the close view, its head past the hitbox's half), the far 6 on 5 (its head past the
  hitbox's end on 25, past the line's particles on 26), each piece's tail over the last one's head, ended on 8;
- N8 (--pac / --vbn) every joint of his body inside a body box (or within 1 model unit of one: the guarding elbow, the
  feet) on every frame they're out of SpecialNStart / SpecialNDash and the air ones;
- N9 the air's gravity (the user's v18 addition): the startup (frames 2 - 23) at 0.75 of his gravity (0.09 a frame);
  the release (frame 24): his vertical speed 0, held 8 frames (24 - 31: the air stall, rising or falling before it);
  then the gentle fall (the side special throw's: 0.025 a frame, at most 0.6) to the end (87); his own gravity (0.12)
  in the Fall after it and after a hit mid-move; nothing on the ground; landing in the stall / the gentle fall: the
  punch carries on on the ground (no landing lag), Wait on frame 87; off an edge mid-recovery: the gentle fall;
  the per-frame vertical speed printed;
- N10 the flash (the user's v18 additions): the line connecting (a hit or a shield: AttackModule 0x2727 mask 6, read in
  the loop after the collision; the mock sets the kinds and freezes him for his hitstop) redraws the line's 16
  particles and the arm's outline (gigamac_neutral_special.py's places) white / blue every 2 frames for 12 frames,
  then blue every 4 while the line is out; each connection (a hit or a shield) also plays
  snd_se_LittlemacG_KOgeuge_Burst (0x82B002C) once; a clank, the pull's hit (0x2724 at the line's start), a connection after the
  line: nothing; a second fighter hit later: again; v19: with the motion held at the line's half-length frame (a game
  that freezes it before its advance), every redraw while the line is half out draws only its 8 nearest particles, and
  the frame it grows redraws all 16 at once in the colour of the moment (mid-flash or in the blue redraws);
  v21 / v22: each redraw ends the beam and the slash at once and draws them again (the near half while the line is
  half out) white / in their own blue with the line; once the line is gone and the flash over both are ended by kind
  (0x2723 with 0, 0: their particles play out);
- N12 (v22) the slash's clean-up: never drawn by the MSC on a whiff; ended by kind (0x2723 0x1000092, 0, 0) at the
  punch's normal end; v24: an interrupt cuts it (N13);
- N13 (v24, the user: "neutral special's effects persist when Giga Mac is hit during the move"): interrupted on every
  move frame 1 - 87, ground and air (a hit: Damage 0x45; and on frames 1 / 10 / 23 / 24 / 30 / 60 / 87 a grab
  (CapturePull 0x3F), a KO (Dead 0xB1), a ledge grab in the air (CliffCatch 0x73)): the status's end ends at once (0x2723
  with 1, 1) every effect id the move's effect scripts (tools/gigamac_neutral_special.py) or the MSC (0x272C / 0x2717
  requests) put out, none faded instead, none left out in the simulated set; the scripts' sounds stopped (0x2714); the
  startup into the punch and the punch's own end (frame 87) cut nothing (as before);
- N11 the screen shake (v19, the user's additions): the release's one-shot quake (CameraModule(3, 4): quake_camera
  "m") on the line's first frame (24) of every use, ground and air, hit or whiff; on a hit (a hurtbox, the flash's
  read: frame 25 for a hit on 24) the stronger one (kind 6, "xl") and the strong rumble 0x12, once a connection; a
  shield, a clank, the pull's hit: none of those; nothing else asked (no kind 1, no stop needed);
- C1 Crash Run: from a standing dash, the effect (common 0x10000EA on joint 0x130000CB, the game's own run offsets) and
  its hitbox (id 0 on that joint: the fs_speedbooster item's attack script's values) out from the first frame his speed
  (gm_dash_v, read before that frame's build-up) is past walk_speed_max, never before; on every frame of Dash and Run
  after it (put out again at Run's first frame), the hitbox exactly while the effect shows;
- C2 off: RunBrake, Turn, a re-dash (the speed back to the dash's start), his speed set under walk in Run,
  Walk, a dash attack, a jump squat and the jump, shield, Dead (a KO) and Rebirth; on again in a new run past walk;
  (v24: TurnRun keeps it: C6);
- C3 the air run: off a ledge with the stick forward: on in its Fall; the air run's end (the stick let go, the grace
  out): off; Fall without the air run (off a ledge without the stick, from Wait): never on; the air run landing in
  Run: on;
- C5 (v24: rehit 16, v21's once a target a run gone): the hitbox's rehit 16 (the game's own, per target, while it
  stays: within a status it stays out after a connection, so another target can be hit at once); a status change
  (Dash -> Run) within 16 of his frames of the last connection (AttackModule 0x2727 mask 6) puts the effect out again
  and the hitbox only on the 16th frame after the connection (not the 15th), his hitlag frames (StopModule(1)) not
  counted; at or past 16, at once; the next run has it at once; a flag from before the hitbox came out is cleared
  (0x2724) and ignored;
- C6 (v24) a run's turn: Run with it on -> TurnRun (-> TurnRunBrake): the effect and the hitbox put out again and kept
  every turn frame, his facing flipped by the turn (PostureModule(1) on its count, fighter_param 0x13000050) so the
  hitbox (facing restriction 3) launches the new way, at either facing; Run after the turn: off (the run's speed
  starts again at 0.18, v6) until past walk; TurnRun entered with it off: not started;
- C4 the run unchanged: the dash speed's curve (0.18 + 0.01 a frame) through Dash and Run as before.
Exit 1 on a failure.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402
import gigamac_dash_msc_test as dt  # noqa: E402

f2i, i2f = ar.f2i, ar.i2f
FAILS = []
# motion lengths (main.pac: SpecialNStart / SpecialAirNStart 120, SpecialNDash 50, SpecialAirNDash 52)
LEN = {0x22d: 120, 0x241: 120, 0x239: 50, 0x24d: 52}
START_G, START_A, PUNCH_G, PUNCH_A = 0x22d, 0x241, 0x239, 0x24d
GO, PULL, LINE0, LINE1, BODY0, BODY1, ASK_END = 21, 23, 24, 27, 4, 58, 87   # v21: the recovery doubled (v18: 42, 57)
RATE, V, BRAKE = 0.729, 0.5, 0.05                                        # v21 (v18: 1.4838)
DMG, ANG, KBG, BKB, HITLAG, R, Z0, Z1, YG, YA = 17.0, 48, 75, 80, 2.0, 6.0, 8.0, 1010.0, 9.2, 5.5
PULL_DY, PULL_R, PULL_Z0, PULL_Z1, PULL_WBKB = 8.5, 4.6, 10.0, 28.0, 90
SCALE = 1.09                     # his fighter_param scale: hitbox sizes and offsets x it
SHIELD_MUL, SHIELD_HP = 1.19, 50.0   # the game's shield damage multiplier / full shield (Sm4sh_params.xlsx)
STUN, PUSH_D = 30, 6.0
G_MUL, STALL, FALL_ACC, FALL_MAX = 0.75, 8, 0.025, 0.6   # the air's gravity (gm_ns_grav_mul / stall / fall_acc / fall)
STALL1 = LINE0 + STALL - 1       # the stall's last frame (31); the gentle fall from 32
BLAST = 1057.0                   # the farthest blast zone from a stage's edge he can stand on (README)
BODY_IDS = (3, 4, 5, 6, 7)
BODY_BONES = {3: 0x3, 4: 0xd, 5: 0x13, 6: 0x16, 7: 0x11}      # HipN, BustN, HeadN, RArmJ, LHandN (model.jtb n - 1)
CR_FX, WALK, CR_JOINT = 0x10000ea, 0.6633, 3
CR_DMG, CR_ANG, CR_BKB = 2.0, 50, 95      # v21: the hitbox (gigamac.c gm_cr_dmg / ang / bkb), KBG 0
MARIO = 0x3
MAXF_ = ar.MAXF
NOTHING = 0xFFFFFFFF


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def F(a, k):
    return i2f(a[k])


class Track:
    """AttackModule / EffectModule / DamageModule recorded, the boxes / effects out simulated; MathF"""
    def track_init(self):
        self.boxes, self.box_log, self.fx, self.fx_log, self.dmg_log = {}, [], {}, [], []
        self.asked, self.in_step, self.cur = [], False, 0
        self.hit_kinds, self.snd_log, self.hitstop = 0, [], 0
        self.cam_log = []                       # v19: CameraModule (the quakes) and ControlModule 0x2714 (rumble)

    def frame(self):
        """the move frame being run (1-based): in a step, its own (its loop, or a main its request runs at its
        end); outside one (a shift by the test), the next"""
        return self.cur if self.in_step else len(self.trace) + 1

    def stepped(self, base, *a, **kw):
        self.cur, self.in_step = len(self.trace) + 1, True
        try:
            return base(self, *a, **kw)
        finally:
            self.in_step = False

    def track(self, sid, a):
        op = a[0] if a else None
        n = self.frame()
        if sid == 0x2E:
            self.box_log.append((n, tuple(a)))
            if op == 0x2727:                     # what the attack connected with since 0x2724 (mask: a[1])
                return int(self.hit_kinds & (a[1] if len(a) > 1 else 0x7f) != 0)
            if op == 0x2724:
                self.hit_kinds = 0
                return 0
            if op == 0x272c:
                self.boxes[a[1]] = tuple(a)
            elif op == 0x2718:
                self.boxes.pop(a[1], None)
            elif op == 0x2719:
                self.boxes.clear()
            return 0
        if sid == 0x1C:
            self.fx_log.append((n, tuple(a)))
            if op == 0x2717:
                self.fx[a[1]] = tuple(a)
            elif op == 0x9:
                self.fx.pop(a[1], None)
            return 0
        if sid == 0x24:
            self.dmg_log.append((n, tuple(a)))
            return 0
        if sid == 0x1E:
            self.snd_log.append((n, tuple(a)))
            return 0
        if sid == 0xD or (sid == 0xE and op == 0x2714):
            self.cam_log.append((n, sid, tuple(a)))
            return 0 if sid == 0xD else None
        if sid == 0xA:                                                    # MathF
            if op == 0:
                return f2i(math.sqrt(max(0.0, i2f(a[1]))))
            return f2i(0.0)
        return None

    def snap(self, rec):
        rec['boxes'] = dict(self.boxes)
        rec['fx'] = set(self.fx)
        rec['mf'], rec['rate'] = self.mframe, self.rate
        return rec

    def gf(self, name):
        return i2f(self.vm.call(self.fn[name]) or 0)


class NSim(Track, ar.Sim):
    def __init__(self, path, cpath, floor=-1e9):
        ar.Sim.__init__(self, path, cpath, floor=floor)
        ar.LEN.update(LEN)
        self.track_init()
        self.slots, self.pushes, self.e3_brake, self.e3_fresh = {}, [], 0.0, False

    def slot(self, v):
        me = dict(x=self.x, y=self.y, st=self.G('global4'), kind=0x49, hl=0)
        if 0x0f000020 <= v < 0x0f000040:
            s, q = divmod(v - 0x0f000020, 4)
            o = me if s == 0 else self.slots.get(s)
            if o is None:
                return 0.0
            return {0: o['x'], 1: o['y'], 2: 0.0, 3: 1.0}[q]
        if 0x0f00005b <= v < 0x0f00009b and (v - 0x0f00005b) % 8 == 0:
            s = (v - 0x0f00005b) // 8
            o = me if s == 0 else self.slots.get(s)
            return float(o['hl']) if o else 0.0
        if 0x0f0000b8 <= v < 0x0f0000f8:
            t, q = divmod(v - 0x0f0000a0, 8)
            o = me if t == 3 else self.slots.get(t - 3)
            if o is None:
                return 0.0
            return float({2: o['st'], 5: o['kind']}.get(q, 0))
        return None

    def sys(self, sid, a):
        r = self.track(sid, a)
        if r is not None:
            return r
        op = a[0] if a else None
        if sid == 0x15:                                                   # PostureModuleF: facing, x, y
            return f2i({0: self.lr, 1: self.x, 2: self.y}.get(op, 0.0))
        if sid == 0x17 and len(a) > 1 and a[1] not in self.floats:
            v = self.slot(a[1])
            if v is not None:
                return f2i(v)
        if sid == 0x16 and op == 0 and 0x0f0000b8 <= a[2] < 0x0f0000f8 and (a[2] - 0x0f0000a0) % 8 == 7:
            self.pushes.append((self.frame(), (a[2] - 0x0f0000a0) // 8 - 3, i2f(a[1])))
            return 0
        if sid == 0x10 and op == 0xe and a[1] == 3:                       # energy 3 reset
            self.calls.append((sid, tuple(a)))
            self.vx, self.e3_brake = 0.0, 0.0
            return 0
        if sid == 0x10 and op == 0x10 and a[1] == 3:                      # energy 3's brake
            self.calls.append((sid, tuple(a)))
            self.e3_brake = i2f(a[2])
            return 0
        if sid == 0x10 and op == 0x11 and a[1] == 3:
            self.e3_fresh = True
        return ar.Sim.sys(self, sid, a)

    def shift(self, new):
        self.asked.append((self.frame(), new))
        ar.Sim.shift(self, new)

    def step(self, *a, **kw):
        if self.e3_brake and not self.e3_fresh:   # (mock) energy 3: a frame moves him, the next brakes first
            d = min(abs(self.vx), self.e3_brake)
            self.vx -= d if self.vx > 0 else -d
        self.e3_fresh = False
        keep = (self.mframe, self.x, self.y, self.vy, self.vx) if self.hitstop > 0 else None
        rec = self.stepped(ar.Sim.step, *a, **kw)
        if keep:                              # (mock) his hitstop: the loop runs, nothing moves, the motion holds
            self.mframe, self.x, self.y, self.vy, self.vx = keep
            rec.update(x=self.x, y=self.y, vy=self.vy)
            self.hitstop -= 1
        rec['accel'] = self.accel
        return self.snap(rec)


def ns_start(c, air=False, height=300.0, floor=-1e9, meter=0.0):
    s = NSim(MSC, c, floor=floor)
    s.shift(0x0)
    if air:
        s.sit, s.y = 2, height
        s.shift(0xE)
    s.floats[0x2f] = meter
    s.trace_from = len(s.trace)
    s.shift(0x152)                         # move frame 1: SpecialN's main (it asks for 0x157)
    return s


def run(s, n, **kw):
    return [s.step(**kw) for _ in range(n)]


def frames_where(tr, cond):
    return [i + 1 for i, r in enumerate(tr) if cond(r)]


def span(fs):
    return (fs[0], fs[-1]) if fs and fs == list(range(fs[0], fs[-1] + 1)) else tuple(fs)


def knockback(dmg, kbg, bkb, pct, weight, wbkb=0):
    if wbkb:
        p, d = 10.0, float(wbkb)
    else:
        p, d = pct + dmg, dmg
    return ((p / 10.0 + p * d / 20.0) * 200.0 / (weight + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def timeline_checks(c):
    s = ns_start(c)
    tr = run(s, ASK_END + 13)
    st = [r['st'] for r in tr]
    check('N1: 0x152 on frame 1, the startup (0x157) frames 2 - %d, the punch (0x15B) from frame %d, nothing pressed'
          % (GO, GO + 1), st[0] == 0x152 and all(v == 0x157 for v in st[1:GO]) and st[GO] == 0x15b,
          ' '.join('%d:%x' % (i + 1, v) for i, v in enumerate(st[:24]) if i == 0 or v != st[i - 1]))
    m157 = [r['mot'] for r in tr[1:GO]]
    check('N1: the startup is the charge animation (SpecialNStart 0x22D) at rate 1',
          all(m == START_G for m in m157) and all(r['rate'] == 1.0 for r in tr[1:GO]))
    ends = [(f, n) for f, n in s.asked if n in (0x0, 0xE) and f >= GO]
    check('N1: Wait asked for on frame %d (the punch\'s motion frame 49: actionable on %d)' % (ASK_END, ASK_END + 1),
          ends and ends[0] == (ASK_END, 0x0), str(ends[:2]))
    check('N1: never the charge (0x158), the release / max dash (0x15C), or anything but 0x152 / 0x157 / 0x15B before '
          'the end', all(v in (0x152, 0x157, 0x15b) for v in st[:ASK_END]) and 0x158 not in s.status_log)

    # every button held and pressed throughout: the same
    s2 = ns_start(c)
    tr2 = run(s2, ASK_END + 13, held={0, 1, 2, 3, 4, 5, 6, 7, 8}, pressed={0, 1, 2, 3, 4, 5, 6, 7, 8}, buttons=0xFFFF)
    st2 = [r['st'] for r in tr2]
    check('N1: every button held / pressed every frame: the same frames (no charge, no early or late punch)',
          st2[:ASK_END] == st[:ASK_END] and 0x158 not in s2.status_log)
    s3 = ns_start(c)
    tr3 = run(s3, 10, held={1}, pressed={1})
    tr3 += run(s3, ASK_END + 3)               # the button let go on frame 11
    check('N1: the button let go mid-startup: the same frames (no release)', [r['st'] for r in tr3][:ASK_END] ==
          st[:ASK_END])
    s4 = ns_start(c, meter=100.0)
    s4.step()
    check('N1: the KO meter full: KO Uppercut (0x15D), as vanilla', s4.G('global4') == 0x15d,
          hex(s4.G('global4')))
    return s, tr


def box_checks(s, tr, air=False):
    tag = 'N5 (air)' if air else 'N2'
    body = frames_where(tr, lambda r: all(i in r['boxes'] for i in BODY_IDS))
    anyb = frames_where(tr, lambda r: any(i in r['boxes'] for i in BODY_IDS))
    check('%s: the body boxes (ids 3 - 7) out frames %d - %d (the nullify window: the recovery\'s frame 32 of 60 its '
          'last: v21, v18 16 of 30)' % (tag, BODY0, BODY1), span(body) == (BODY0, BODY1) and body == anyb, str(span(anyb)))
    pull = frames_where(tr, lambda r: 1 in r['boxes'] or 2 in r['boxes'])
    check('%s: the pull boxes on frame %d only' % (tag, PULL), pull == [PULL], str(pull))
    line = frames_where(tr, lambda r: 0 in r['boxes'])
    check('%s: the line (id 0) out frames %d - %d' % (tag, LINE0, LINE1), span(line) == (LINE0, LINE1), str(line))
    if line:
        z2 = [F(tr[f - 1]['boxes'][0], 43) for f in line]
        half = Z0 + (Z1 - Z0) * 0.5
        check('%s: its far end: half on frame %d (%.0f), all of it on %d - %d (%.0f: %.0f game units)' % (
            tag, LINE0, half, LINE0 + 1, LINE1, Z1, Z1 * SCALE), abs(z2[0] - half) < 1e-3 and
            all(abs(z - Z1) < 1e-3 for z in z2[1:]), str(z2))
    other = frames_where(tr, lambda r: set(r['boxes']) - set(BODY_IDS) - {0, 1, 2})
    check('%s: no other box' % tag, not other, str(other))
    check('%s: nothing left out after the move' % tag, not tr[-1]['boxes'] and not s.boxes, str(sorted(s.boxes)))
    return line


def value_checks(s, tr):
    ln = tr[LINE0]['boxes'][0]          # frame 25: all of it
    y = F(ln, 11)
    want = {1: 0, 2: 0, 3: 0, 5: ANG, 6: KBG, 7: 0, 8: BKB, 13: 0, 17: 1, 18: 0, 19: 0, 22: 3, 24: 4,
            25: 0x3f, 29: 1, 30: 0, 31: 0, 32: 0, 33: 0, 34: 0, 35: 3, 38: 0, 39: 0, 40: 0}
    bad = {k: ln[k] for k, v in want.items() if ln[k] != v}
    fl = {4: DMG, 9: R, 10: 0.0, 12: Z0, 14: 0.0, 15: HITLAG, 16: 0.0, 41: 0.0, 42: y, 43: Z1}
    bad.update({k: F(ln, k) for k, v in fl.items() if abs(F(ln, k) - v) > 1e-4})
    check('N3: the line: 17 %%, %d degrees, KBG %d, BKB %d, size %g (%.1f), from Z %g to %g on bone 0, hitlag x%g, SDI '
          '0, Clang 1 (the exe: wins every clank), rebound 0, shield damage 0, shieldable, every target (0x3F), both '
          'situations, facing 3' % (ANG, KBG, BKB, R, R * SCALE, Z0, Z1, HITLAG), not bad, str(bad))
    check('N3: its height: the fist\'s on the ground (%.1f above bone 0)' % YG, abs(y - YG) < 1e-4, '%.2f' % y)
    sd = (F(ln, 4) + ln[19]) * SHIELD_MUL / SHIELD_HP
    check('N3: shield damage %.2f of %g = %.3f (2 / 5: 0.4; exactly 2 / 5 needs shield damage -0.19: never negative)'
          % ((F(ln, 4) + ln[19]) * SHIELD_MUL, SHIELD_HP, sd), abs(sd - 0.4) < 0.01 and ln[19] >= 0)
    hs = min(30, int((F(ln, 4) * 0.3846154 + 5.0) * F(ln, 15)))
    check('N3: hitstop (17 x 0.3846 + 5) x %g = %d frames (high; 11 at x1)' % (F(ln, 15), hs), hs == 23)
    nat = int(DMG * 0.58 + 4.0)
    stun = s.vm.call(s.fn['gm_ns_stun'])
    check('N3: shield stun %d frames (17 %%\'s own: %d)' % (stun, nat), stun == STUN and stun >= 2 * nat)
    print('     knockback (KB; launch speed KB x 0.03) at 0 / 30 / 60 / 100 %:')
    for w, who in ((60, 'Pikachu-light (60)'), (100, 'Mario (100)'), (135, 'Bowser (135)')):
        print('       %-20s %s' % (who, '  '.join('%5.1f' % knockback(DMG, KBG, BKB, p, w) for p in (0, 30, 60, 100))))
    k0, k60 = knockback(DMG, KBG, BKB, 0, 100), knockback(DMG, KBG, BKB, 60, 100)
    check('N3: high base knockback, decent growth: %.0f at 0 %%, %.0f at 60 %% (Mario; vanilla Straight Lunge\'s full '
          'charge 28 %% / 361 / KBG 90 / BKB 50: %.0f at 0 %%)' % (k0, k60, knockback(28, 90, 50, 0, 100)),
          100 <= k0 <= 125 and 160 <= k60 <= 185)
    reach = (Z1 + R) * SCALE
    check('N3: the line reaches %.0f game units ahead of him (the farthest blast zone: %.0f)' % (reach, BLAST),
          reach > BLAST)
    # the pull
    pl = tr[PULL - 1]['boxes'][1]
    want = {2: 1, 5: 270, 6: 100, 7: PULL_WBKB, 8: 0, 22: 2, 24: 0xd, 29: 0, 38: 1, 39: 1, 40: 1}
    bad = {k: pl[k] for k, v in want.items() if pl[k] != v}
    bad.update({k: F(pl, k) for k, v in {4: 0.0, 9: PULL_R, 11: YG + PULL_DY, 12: PULL_Z0, 42: YG + PULL_DY,
                                          43: PULL_Z1, 15: 1.0}.items() if abs(F(pl, k) - v) > 1e-4})
    check('N3: the pull (frame %d, Part 1): no damage, 270 (down onto the line), WBKB %d / KBG 100, size %g, %.1f above '
          'the line, Z %g - %g, ground fighters\' situation off (in the line already), flinchless / no hitlag / no '
          'graphic, not shieldable' % (PULL, PULL_WBKB, PULL_R, PULL_DY, PULL_Z0, PULL_Z1), not bad, str(bad))
    # its reach: a fighter's centre anywhere in the pull moves onto the line in the line's frames
    worst = (PULL_DY + PULL_R) * SCALE
    edge = R * SCALE
    print('     the pull: a centre up to %.1f off the line\'s middle (its edge: %.1f); moved over frames %d - %d '
          '(launch decay 0.051, gravity 0.1 against an upward pull):' % (worst, edge, LINE0, LINE1))
    ok = True
    for w in (60, 80, 100, 115, 135):
        v = knockback(0, 100, 0, 0, w, PULL_WBKB) * 0.03
        moved = sum(max(0.0, v - 0.051 * i) for i in range(4)) - 0.1 * (1 + 2 + 3)
        left = worst - moved
        print('       weight %3d: %.2f a frame, %.1f moved, the centre %.1f off (%s)' % (
            w, v, moved, left, 'in' if left <= edge else 'its hurtbox in'))
        ok = ok and left <= edge + 3.0
    check('N3: the pull moves every weight (60 - 135) onto the line in time (its centre within the line\'s radius + '
          '3, a hurtbox\'s least half size)', ok)
    # body boxes
    bb = tr[BODY0 - 1]['boxes']
    bad = {}
    for i in BODY_IDS:
        b = bb[i]
        w = {2: 2, 3: BODY_BONES[i], 17: 1, 25: 0, 29: 0, 30: 0, 31: 0, 38: 1, 39: 1, 40: 1}
        bad.update({(i, k): b[k] for k, v in w.items() if b[k] != v})
        if F(b, 4) != 0.0:
            bad[(i, 4)] = F(b, 4)
    check('N3: the body boxes: Part 2, no damage, HitBits 0 (no target: they meet hitboxes only), Clang 1, not '
          'shieldable / reflectable / absorbable, no hitlag / graphic, flinchless; on HipN, BustN, HeadN, RArmJ, LHandN',
          not bad, str(bad))
    check('N3: radii 10 / 10 / 8 / 5 (the arm a capsule X 8 -> -17) / 5',
          [F(bb[i], 9) for i in BODY_IDS] == [10.0, 10.0, 8.0, 5.0, 5.0] and F(bb[6], 10) == 8.0 and
          F(bb[6], 41) == -17.0)


def move_checks(s, tr):
    k = GO                                 # index of frame 22 (the punch's first loop)
    x0 = tr[k - 1]['x']
    x1 = tr[ASK_END - 1]['x']
    check('N4: the punch barely moves him: %.2f forward (0.5 a frame braking 0.05; the mock: a frame moves, the next '
          'brakes first; 2.25 if the game brakes before the first move)' % (x1 - x0), abs((x1 - x0) - 2.75) < 0.02)
    sets = [cl for cl in s.calls if cl[0] == 0x10 and cl[1][:2] in ((0x11, 3), (0x10, 3))]
    vs = [round(i2f(cl[1][2]), 4) for cl in sets]
    check('N4: energy 3 set 0.5 x his facing, brake 0.05 (not the charge\'s lunge)', vs[-2:] == [0.5, 0.05], str(vs))
    off0 = [cl for cl in s.calls if cl[0] == 0x10 and cl[1][:2] == (0xc, 0)]
    check('N4: the motion\'s own movement (energy 0) off in the punch', bool(off0))
    rates = [(i + 1, round(r['rate'], 4)) for i, r in enumerate(tr[GO:ASK_END - 1], GO)]
    first = next((f for f, v in rates if v != 1.0), None)
    check('N4: the recovery: rate %g from frame 28 (the line\'s last 27), %d frames 28 - %d (v21: doubled)' % (
              RATE, ASK_END - 27, ASK_END),
          first == 28 and all(v == RATE for f, v in rates if f >= 28), str(rates[4:9]))
    snd = [cl for cl in s.calls if cl[0] == 0x16 and cl[1][0] == 0 and cl[1][2] == 0x1000006]
    check('N4: the punch\'s sound variable 0x1000006 = 1 (the strong punch, a full charge\'s)',
          snd and all(i2f(cl[1][1]) == 1.0 for cl in snd))
    arm = [(f, a) for f, a in s.dmg_log if a[0] == 0xb]
    check('N4: the armor (vanilla\'s DamageModule(0xb, 3, param 0x500000D)) from the startup\'s main (the end of frame '
          '1), off at the punch (frame %d)' % GO, len(arm) == 2 and arm[0][1][1] == 3 and arm[0][0] == 1 and
          arm[1] == (GO, (0xb, 0, 0)), str(arm))


def air_checks(c):
    s = ns_start(c, air=True)
    tr = run(s, ASK_END + 13)
    st = [r['st'] for r in tr]
    check('N5: in the air the same frames (0x157 2 - 21, 0x15B 22 - %d) on SpecialAirNStart' % ASK_END + ' / SpecialAirNDash',
          all(v == 0x157 for v in st[1:GO]) and all(v == 0x15b for v in st[GO:ASK_END]) and
          tr[2]['mot'] == START_A and tr[GO + 1]['mot'] == PUNCH_A)
    ends = [(f, n) for f, n in s.asked if n in (0x0, 0xE) and f >= GO]
    check('N5: Fall asked for on frame %d' % ASK_END, ends and ends[0] == (ASK_END, 0xE), str(ends[:2]))
    box_checks(s, tr, air=True)
    ln = tr[LINE0]['boxes'][0]
    check('N5: the line %.1f above bone 0 in the air (the fist with the air motion\'s TransN)' % YA,
          abs(F(ln, 11) - YA) < 1e-4 and abs(F(ln, 42) - YA) < 1e-4, '%.2f' % F(ln, 11))
    pl = tr[PULL - 1]['boxes']
    check('N5: both pulls in the air: id 1 270 above, id 2 90 below (%.1f), both situations' % PULL_DY,
          pl[1][5] == 270 and pl[2][5] == 90 and pl[1][22] == 3 and pl[2][22] == 3 and
          abs(F(pl[1], 11) - (YA + PULL_DY)) < 1e-4 and abs(F(pl[2], 11) - (YA - PULL_DY)) < 1e-4)
    # landing in the startup (frame ~10), in the recovery (after 28)
    for name, h, lo, hi, rate in (('the startup', 4.0, 2, GO, 1.0), ('the recovery', 0.0, 29, ASK_END, RATE)):
        s = ns_start(c, air=True, height=200.0, floor=0.0)
        tr = []
        for i in range(ASK_END + 13):
            if i == (8 if lo == 2 else 34):
                s.y, s.vy = 0.05, -1.0
            tr.append(s.step())
        land = next((i + 1 for i, r in enumerate(tr) if r['sit'] == 0), None)
        st = [r['st'] for r in tr]
        after = [r['rate'] for r in tr[land:hi - 1]] if land else []
        ends = [(f, n) for f, n in s.asked if n in (0x0, 0xE) and f >= GO]
        check('N5: landing in %s (frame %s): the status kept, the rate %g kept, the punch on frame %d, the end on %d '
              '(Wait)' % (name, land, rate, GO + 1, ASK_END), land and lo <= land < hi and st[GO] == 0x15b and
              all(abs(v - rate) < 1e-6 for v in after) and ends and ends[0] == (ASK_END, 0x0),
              '%s %s' % (sorted(set(round(v, 4) for v in after)), ends[:1]))


def gravity_checks(c):
    g = ar.GRAV
    for v0, label in ((0.0, 'from a standstill in the air'), (2.5, 'rising (a jump\'s 2.5)')):
        s = ns_start(c, air=True, height=500.0)
        s.vy = v0
        tr = run(s, ASK_END + 9)
        vy = [r['vy'] for r in tr]
        y = [r['y'] for r in tr]

        def chg(k):
            return vy[k - 1] - vy[k - 2]
        st = [round(chg(k), 4) for k in range(2, LINE0)]
        check('N9 %s: the startup (frames 2 - %d) at %g of his gravity (%.3f a frame; his own %.2f)' % (
            label, LINE0 - 1, G_MUL, g * G_MUL, g), all(abs(v + g * G_MUL) < 1e-4 for v in st), str(sorted(set(st))))
        stall = vy[LINE0 - 1:STALL1]
        check('N9 %s: the release (frame %d): the air stall, his vertical speed 0 for %d frames (%d - %d), not moving '
              'up or down' % (label, LINE0, STALL, LINE0, STALL1), all(v == 0.0 for v in stall) and
              all(abs(yy - y[LINE0 - 2]) < 1e-9 for yy in y[LINE0 - 1:STALL1]) and vy[STALL1] != 0.0,
              str([round(v, 3) for v in vy[LINE0 - 2:STALL1 + 1]]))
        want = [max(-FALL_MAX, -FALL_ACC * (k - STALL1)) for k in range(STALL1 + 1, ASK_END + 1)]
        got = vy[STALL1:ASK_END]
        check('N9 %s: then the gentle fall (frames %d - %d): %g a frame more, at most %g' % (
            label, STALL1 + 1, ASK_END, FALL_ACC, FALL_MAX), all(abs(a - b) < 1e-4 for a, b in zip(got, want)),
            '%.3f -> %.3f' % (got[0], got[-1]))
        aft = [round(chg(k), 4) for k in range(ASK_END + 2, ASK_END + 9)]
        check('N9 %s: his own gravity again in the Fall after it (%.2f a frame)' % (label, g),
              tr[ASK_END]['st'] != 0x15b and all(abs(v + g) < 1e-4 for v in aft), str(sorted(set(aft))))
        x0, x1 = tr[GO - 1]['x'], tr[ASK_END - 1]['x']
        check('N9 %s: the punch barely moves him across (%.2f)' % (label, x1 - x0), abs(x1 - x0) < 3.0)
        if v0 == 0.0:
            print('     the air\'s vertical speed a frame (move frame: speed; height from the B press):')
            for k in (1, 2, 10, 21, 22, 23, 24, 28, 31, 32, 33, 40, 50, 60, 70, 80, 87, 88, 90):
                print('       %2d (%s): %7.3f  %7.2f' % (k, {0x152: 'SpecialN', 0x157: 'startup', 0x15b: 'punch',
                                                            0xe: 'Fall'}.get(tr[k - 1]['st'], hex(tr[k - 1]['st'])),
                                                    vy[k - 1], y[k - 1] - 500.0))
            print('     a drop of %.1f over the move (%.1f with his own gravity throughout)' % (
                500.0 - y[ASK_END - 1], sum(min(MAXF_, g * k) for k in range(1, ASK_END + 1))))
    # on the ground: no gravity change during the move
    s = ns_start(c)
    run(s, ASK_END + 9)
    bad = [cl for cl in s.calls if cl[0] == 0x10 and cl[1][:2] in ((0xf, 1), (0x11, 1), (0x15, 1)) and
           round(i2f(cl[1][2]), 4) in (round(-g * G_MUL, 4), 0.0, -FALL_ACC, FALL_MAX)]
    check('N9: on the ground none of it (no lighter gravity, stall or gentle fall)', not bad, str(bad[:3]))
    # landing in the stall / the gentle fall: the punch carries on on the ground
    for name, at, push in (('the stall', 26, True), ('the gentle fall', 40, False)):
        s = ns_start(c, air=True, height=500.0)
        tr = run(s, at - 1)
        s.floor = s.y - (0.0 if push else 1.0)
        tr += run(s, ASK_END + 9 - at + 1)
        land = next((i + 1 for i, r in enumerate(tr) if r['sit'] == 0), None)
        st = [r['st'] for r in tr]
        ends = [(f, n) for f, n in s.asked if n in (0x0, 0xE) and f >= GO]
        check('N9: landing in %s (frame %s): the punch carries on on the ground (no landing status, no landing lag), '
              'its recovery\'s rate kept, Wait on frame %d' % (name, land, ASK_END),
              land and LINE0 <= land < ASK_END and all(v == 0x15b for v in st[GO:ASK_END]) and
              all(abs(r['rate'] - RATE) < 1e-6 for r in tr[28:ASK_END - 1]) and ends and ends[0] == (ASK_END, 0x0) and
              all(r['vy'] == 0.0 for r in tr[land:ASK_END]), str(ends[:1]))
    s = ns_start(c)
    run(s, 39)
    s.sit = 2                                              # the ground goes (a platform's edge) mid-recovery
    tr = run(s, 10)
    ch = [round(tr[i]['vy'] - tr[i - 1]['vy'], 4) for i in range(2, 10)]
    check('N9: off an edge mid-recovery (after the release): the gentle fall (%g a frame)' % FALL_ACC,
          tr[1]['st'] == 0x15b and all(abs(v + FALL_ACC) < 1e-4 for v in ch), str(sorted(set(ch))))
    for f, what in ((10, 'the startup'), (27, 'the stall'), (45, 'the gentle fall')):
        s = ns_start(c, air=True, height=500.0)
        run(s, f)
        s.shift(0x45)
        check('N9: a hit in %s (frame %d): his own gravity again (%.2f, at most %.1f)' % (what, f, g, ar.MAXF),
              abs(s.accel + g) < 1e-6 and abs(s.maxf - ar.MAXF) < 1e-6, '%.3f / %.2f' % (s.accel, s.maxf))


LINE_FX, HOLD_FX, HIT_SE = 0x3290001, 0x3290002, 0x82b002c
BEAM_FX = 0x1000070               # v21: the beam down the line's middle (common PtcCommonDragoonAttack)
SLASH_FX = 0x1000092              # v22: the slash down the line's centre (common PtcCommonAttackLineB)
# PtcCommonAttackLineB's extent along +Z a size unit (tools/fx_render.py stage 1, its 4 stripes and their size
# curve: 0.4 -> 1.5 of their length over the first fifth of their 6-frame life): on its first frame -3.8 .. +4.0, once
# out (from its second) -14 .. +16 (150 long at size 5)
SLASH_BACK0, SLASH_HEAD0, SLASH_BACK, SLASH_HEAD = 3.8, 4.0, 14.0, 16.0
FLASH_N, FLASH_EVERY = 12, 2


def redraws(s):
    """gm_ns_fx's redraws by frame: the kills (EffectModule 0x2723) and the colour requests (0x272C); v21: the beam's
    (its kill at once in 'bkill', its copies in 'beam'; its fades (0x2723, 0, 0) are not redraws: beam_fades())"""
    out = {}
    new = lambda: dict(kills=[], line=[], arm=[], beam=[], bkill=[], slash=[], skill=[])   # noqa: E731
    for f, a in s.fx_log:
        if a[0] == 0x2723 and a[1] in (LINE_FX, HOLD_FX):
            out.setdefault(f, new())['kills'].append(tuple(a[1:4]))
        elif a[0] == 0x2723 and a[1] == BEAM_FX and tuple(a[2:4]) == (1, 1):
            out.setdefault(f, new())['bkill'].append(tuple(a[1:4]))
        elif a[0] == 0x2723 and a[1] == SLASH_FX and tuple(a[2:4]) == (1, 1):
            out.setdefault(f, new())['skill'].append(tuple(a[1:4]))
        elif a[0] == 0x272c:
            d = out.setdefault(f, new())
            col = tuple(int(round(F(a, k))) for k in (17, 18, 19))
            if a[1] == BEAM_FX:
                d['beam'].append((a[2], F(a, 3), round(F(a, 4), 4), round(F(a, 5), 4), round(F(a, 9), 4), a[16], col))
            elif a[1] == SLASH_FX:
                d['slash'].append((a[2], F(a, 3), round(F(a, 4), 4), round(F(a, 5), 4), tuple(F(a, k) for k in (6, 7, 8)),
                                   round(F(a, 9), 4), a[16], col))
            elif a[1] == LINE_FX and a[2] == 0:
                d['line'].append((F(a, 3), round(F(a, 4), 4), F(a, 5), F(a, 9), a[16], col))
            else:
                d['arm'].append((a[1], a[2], round(F(a, 3), 4), F(a, 7), round(F(a, 9), 4), a[16], col))
    return out


def slash_ends(s):
    """v22: the frames the slash was ended by kind with its particles left to play out (EffectModule 0x2723,
    0x1000092, 0, 0: gm_ns_slash_end)"""
    return [f for f, a in s.fx_log if a[0] == 0x2723 and a[1] == SLASH_FX and tuple(a[2:4]) == (0, 0)]


def beam_fades(s):
    """v21: the frames the beam was faded (EffectModule 0x2723, 0x1000070, 0, 0: gm_ns_beam_end)"""
    return [f for f, a in s.fx_log if a[0] == 0x2723 and a[1] == BEAM_FX and tuple(a[2:4]) == (0, 0)]


def flash_run(c, events, air=False, n=90):
    """events {frame: (kinds, hitstop)}: after that frame's step its collision connected with kinds (1 << kind:
    1 clank, 2 a hurtbox, 4 a shield), and his hitstop starts"""
    s = ns_start(c, air=air)
    for k in range(1, n + 1):
        s.step()
        if k in events:
            kinds, hs = events[k]
            s.hit_kinds |= kinds
            s.hitstop = hs
    return s


def flash_checks(c):
    import gigamac_neutral_special as NSP
    blue, white = tuple(NSP.LINE_BLUE), tuple(NSP.FLASH_WHITE)
    s = flash_run(c, {})
    check('N10: no connection: no redraw, no sound (v21: no beam fade either: the script ends its own)',
          not redraws(s) and not s.snd_log and not beam_fades(s))
    check('N12: no connection: the MSC draws no slash (v22: the effect script\'s only) and ends it once, by kind, at the '
          'punch\'s end (frame %d: %s)' % (ASK_END, slash_ends(s)),
          not any(a[0] == 0x272c and a[1] == SLASH_FX for _f, a in s.fx_log) and slash_ends(s) == [ASK_END])
    hs = 23
    s = flash_run(c, {LINE0: (2, hs)})
    rd = redraws(s)
    d = LINE0 + 1
    snd = [(f, a) for f, a in s.snd_log]
    check('N10: a hit on frame %d (its collision; %d frames of his hitstop): the sound 0x%X (snd_se_LittlemacG_'
          'KOgeuge_Burst) once, on frame %d (the loop after the collision)' % (LINE0, hs, HIT_SE, d),
          snd == [(d, (0x2710, HIT_SE))], str(snd))
    want = [(d + FLASH_EVERY * i, white if i % 2 == 0 else blue) for i in range(FLASH_N // FLASH_EVERY)]
    got = [(f, rd[f]['line'][0][5]) for f in sorted(rd)]
    check('N10: the flash: the line and the arm white / blue every %d frames for %d frames (%s), white first, blue last'
          % (FLASH_EVERY, FLASH_N, ', '.join('%d %s' % (f, 'W' if c_ == white else 'B') for f, c_ in want)),
          got[:len(want)] == want, str(got[:8]))
    rest = got[len(want):]
    check('N10: then the line kept blue (redrawn every 4 frames) while it is out (the rest of the hitstop: the line '
          'hitbox holds), none after it goes', rest and all(c_ == blue for _f, c_ in rest) and
          [f for f, _c in rest] == list(range(d + FLASH_N + 2, d + FLASH_N + 2 + 4 * len(rest), 4)) and
          all(s.trace[f - 1]['boxes'].get(0) for f, _c in rest), str(rest))
    lz = [round(z, 4) for z in NSP.line_z()]
    ok = True
    for f in sorted(rd):
        r = rd[f]
        ok = ok and sorted(r['kills']) == [(LINE_FX, 1, 1), (HOLD_FX, 1, 1)]
        ok = ok and [round(e[2], 4) for e in r['line']] == lz and all(
            e[0] == 0.0 and e[1] == YG and e[3] == NSP.LINE_SIZE and e[4] == 1 for e in r['line'])
        ok = ok and [e[:5] for e in r['arm']] == [(g, b, round(x, 4), yr, round(sz, 4)) for g, b, x, yr, sz in NSP.ARM] and all(
            e[5] == 1 for e in r['arm']) and len(set([e[5] for e in r['line']] + [e[6] for e in r['arm']])) == 1
    check('N10: each redraw: the old line / arm effects ended at once (0x2723, 1, 1), the line\'s 16 particles and the '
          'arm\'s three where the effect script puts them (bone matrix), one colour', ok)
    bz = [round(z, 4) for z in NSP.beam_z()]
    ok = bool(rd)
    bad_b = None
    for f in sorted(rd):
        r = rd[f]
        want_b = tuple(NSP.FLASH_WHITE) if r['line'][0][5] == white else tuple(NSP.BEAM_BLUE)
        good = r['bkill'] == [(BEAM_FX, 1, 1)] and [e[3] for e in r['beam']] == bz and all(
            e[0] == 0 and e[1] == 0.0 and e[2] == round(YG, 4) and e[4] == NSP.BEAM_SIZE and e[5] == 1 and e[6] == want_b
            for e in r['beam'])
        if not good and bad_b is None:
            bad_b = (f, r['bkill'], r['beam'][:2])
        ok = ok and good
    fades = beam_fades(s)
    last = max(rd)
    check('N10: v21, the beam with them: each redraw ends the old beams at once and draws its %d copies where the effect '
          'script puts them (bone 0, Z %g - %g, the line\'s height, size %g), white with the line\'s white, its own blue '
          '%s with the line\'s blue; faded once (0x2723, 0, 0) after the last redraw (frame %d) once the line is gone '
          'and the flash over: frame %s' % (NSP.BEAM_N, bz[0], bz[-1], NSP.BEAM_SIZE, NSP.BEAM_BLUE, last, fades),
          ok and len(fades) == 1 and fades[0] > last and s.trace[fades[0] - 1]['boxes'].get(0) is None,
          '%s %s' % (fades, bad_b))
    sz = [round(z, 4) for z, _k in NSP.slash_zs()]
    ok = bool(rd)
    bad_s = None
    for f in sorted(rd):
        r = rd[f]
        want_s = tuple(NSP.FLASH_WHITE) if r['line'][0][5] == white else tuple(NSP.SLASH_BLUE)
        good = r['skill'] == [(SLASH_FX, 1, 1)] and [(e[3], e[5]) for e in r['slash']] == [
            (round(z, 4), round(k, 4)) for z, k in NSP.slash_zs()] and all(
            e[0] == 0 and e[1] == 0.0 and e[2] == round(YG, 4) and e[4] == (0.0, 0.0, 0.0) and e[6] == 1 and
            e[7] == want_s for e in r['slash'])
        if not good and bad_s is None:
            bad_s = (f, r['skill'], r['slash'][:2])
        ok = ok and good
    ends = slash_ends(flash_run(c, {LINE0: (2, hs)}, n=ASK_END + hs + 3))   # (to the punch's end, hs frames later)
    check('N10: v22, the slash with them: each redraw ends the old slash at once (0x2723, 1, 1: the script\'s and the '
          'last redraw\'s) and draws its %d pieces where the effect script puts them (bone 0, Z %g - %g, the line\'s '
          'height, unturned, its sizes %s), white with the line\'s white, its own blue %s with the line\'s blue; ended '
          '(0x2723, 0, 0) with the beam once the line is gone and the flash over, and again at the punch\'s end: frames %s '
          '(the beam\'s fade %s)' % (NSP.SLASH_N, sz[0], sz[-1], sorted(set(k for _z, k in NSP.slash_zs())),
                                     NSP.SLASH_BLUE, ends, fades),
          ok and ends == [fades[0], ASK_END + hs], '%s %s' % (ends, bad_s))
    s = flash_run(c, {LINE0: (4, 15)})
    rd = redraws(s)
    got = [(f, rd[f]['line'][0][5]) for f in sorted(rd)]
    check('N10: shielded: the same flash, and the sound once (the user: \"also play the sound when it\'s shielded\")',
          got[:len(want)] == want and s.snd_log == [(d, (0x2710, HIT_SE))], str(s.snd_log))
    s = flash_run(c, {LINE0: (1, 10)})
    check('N10: a clank only (a projectile the line beats): no flash, no sound', not redraws(s) and not s.snd_log)
    s = flash_run(c, {PULL: (2, 0)})
    check('N10: the pull\'s hit (frame %d): not the line\'s (0x2724 at the line\'s start): no flash, no sound' % PULL,
          not redraws(s) and not s.snd_log)
    s = flash_run(c, {LINE1: (2, 0)})
    rd = redraws(s)
    check('N10: a hit on the line\'s last frame (%d): the flash from %d, the sound once' % (LINE1, LINE1 + 1),
          sorted(rd)[:1] == [LINE1 + 1] and s.snd_log == [(LINE1 + 1, (0x2710, HIT_SE))], str(s.snd_log))
    s = flash_run(c, {LINE0: (2, 0), LINE0 + 2: (2, 0)})
    rd = redraws(s)
    check('N10: a second fighter hit later (frame %d): the sound again, the flash from the start (white)' % (LINE0 + 2),
          [f for f, _a in s.snd_log] == [LINE0 + 1, LINE0 + 3] and rd.get(LINE0 + 3, {}).get('line', [[0] * 6])[0][5] ==
          white, str(s.snd_log))
    s = flash_run(c, {LINE1 + 2: (2, 0)})
    check('N10: a connection after the line is gone: nothing', not redraws(s) and not s.snd_log)
    s = flash_run(c, {LINE0: (6, hs)}, air=True)
    rd = redraws(s)
    check('N10: in the air: the line redrawn at its air height (%.1f)' % YA,
          rd and all(e[1] == YA for f in rd for e in rd[f]['line']) and len(s.snd_log) == 1)
    # v19: the line's length in the redraws. The mock's hitstop holds the motion after its advance (the line full on
    # the next loop); a game that holds it before the advance keeps the line half out through the hitstop
    lz = [round(z, 4) for z in NSP.line_z()]
    for hs2, tag in ((hs, 'the whole flash in the hitstop, the growth in the blue redraws'),
                     (4, 'a short hitstop: the growth mid-flash, between two redraws')):
        s = ns_start(c)
        for k in range(1, 70):
            s.step()
            if k == LINE0:
                s.hit_kinds |= 2
                s.hitstop = hs2
                s.mframe = 2.0                        # (held at the half-length frame)
        rd = redraws(s)
        halfs = [f for f in sorted(rd) if f < LINE0 + hs2 + 2]
        grow = LINE0 + hs2 + 2                       # the loop after the motion moves on again: the line full
        line_z2 = {f: [round(e[2], 4) for e in rd[f]['line']] for f in rd}
        want_col = white if ((grow - (LINE0 + 1)) < FLASH_N and ((grow - (LINE0 + 1)) // FLASH_EVERY) % 2 == 0) else blue
        bz2 = {f: [e[3] for e in rd[f]['beam']] for f in rd}
        bz = [round(z, 4) for z in NSP.beam_z()]
        sz2 = {f: [e[3] for e in rd[f]['slash']] for f in rd}
        sz = [round(z, 4) for z, _k in NSP.slash_zs()]
        ok = halfs and all(line_z2[f] == lz[:NSP.LINE_HALF] and bz2[f] == bz[:NSP.BEAM_HALF] and
                           sz2[f] == sz[:NSP.SLASH_HALF] for f in halfs) and \
            bz2[grow] == bz and all(bz2[f] == bz for f in rd if f > grow) and grow in rd and \
            sz2[grow] == sz and all(sz2[f] == sz for f in rd if f > grow) and \
            line_z2[grow] == lz and rd[grow]['line'][0][5] == want_col and \
            all(line_z2[f] == lz for f in rd if f > grow) and \
            sorted(rd[grow]['kills']) == [(LINE_FX, 1, 1), (HOLD_FX, 1, 1)] and len(rd[grow]['arm']) == 3
        check('N10: v19, the motion held at the line\'s half-length frame (%d-frame hitstop: %s): the redraws on frames %s '
              'draw its %d nearest particles (and the arm; v21: the beam\'s near %d; v22: the slash\'s near %d); frame %d (the '
              'line full) redraws all %d at once in %s, every redraw after it all %d' % (
                  hs2, tag, halfs[:3] + ['...'] if len(halfs) > 3 else halfs, NSP.LINE_HALF, NSP.BEAM_HALF, NSP.SLASH_HALF,
                                                 grow, NSP.LINE_N, 'white' if want_col == white else 'blue', NSP.LINE_N),
              ok, str([(f, len(line_z2[f]), rd[f]['line'][0][5] if rd[f]['line'] else None) for f in sorted(rd)][:14]))


def quake_checks(c):
    cam = lambda s: [(f, sid, a) for f, sid, a in s.cam_log]   # noqa: E731
    rel = (LINE0, 0xD, (3, 4))
    for air in (False, True):
        s = flash_run(c, {}, air=air)
        check('N11: %s, a whiff: the release\'s quake (kind 4, "m") on frame %d, nothing else' % (
            'in the air' if air else 'on the ground', LINE0), cam(s) == [rel], str(cam(s)))
    s = flash_run(c, {LINE0: (2, 23)})
    want = [rel, (LINE0 + 1, 0xD, (3, 6)), (LINE0 + 1, 0xE, (0x2714, 0x12, 0))]
    check('N11: a hit on frame %d: the release\'s quake, then on %d (with the flash and the sound) the stronger quake (kind '
          '6, "xl") and the strong rumble (0x12), once' % (LINE0, LINE0 + 1), cam(s) == want, str(cam(s)))
    s = flash_run(c, {LINE0: (4, 15)})
    check('N11: shielded: only the release\'s quake (the user: stronger "on hit")', cam(s) == [rel], str(cam(s)))
    s = flash_run(c, {LINE0: (6, 23)})
    check('N11: a hit and a shield together: the hit\'s quake once', cam(s) == want, str(cam(s)))
    s = flash_run(c, {LINE0: (1, 10)})
    check('N11: a clank only: the release\'s quake only', cam(s) == [rel], str(cam(s)))
    s = flash_run(c, {PULL: (2, 0)})
    check('N11: the pull\'s hit: the release\'s quake only', cam(s) == [rel], str(cam(s)))
    s = flash_run(c, {LINE0: (2, 0), LINE0 + 2: (2, 0)})
    check('N11: a second fighter hit later (frame %d): the hit\'s quake and rumble again (the game ignores a kind 6 asked '
          'again within 11 frames of its start)' % (LINE0 + 2),
          [x for x in cam(s) if x[2] == (3, 6)] == [(LINE0 + 1, 0xD, (3, 6)), (LINE0 + 3, 0xD, (3, 6))], str(cam(s)))
    s = flash_run(c, {LINE1 + 2: (2, 0)})
    check('N11: a connection after the line is gone: the release\'s quake only', cam(s) == [rel], str(cam(s)))


def move_fx_ids():
    """every effect id the move's effect scripts put out (tools/gigamac_neutral_special.py) and its sounds"""
    import re
    import gigamac_neutral_special as NSP
    ids, snd = set(), set()
    for (kind, _sl), lines in NSP.scripts().items():
        for t in lines:
            m = re.search(r'Graphic=(0x[0-9A-Fa-f]+)', t)
            if kind == 'effect' and m and not t.startswith('Terminate'):
                ids.add(int(m.group(1), 16))
    snd |= {0x82B001D, 0x82B001F, 0x82B0020}      # the startup's / punch's sound scripts (Little Mac's, unchanged)
    return ids, snd


def interrupt_checks(c):
    for f, what in ((3, 'the startup before the body boxes'), (10, 'the startup'), (23, 'the pull'),
                    (25, 'the line'), (35, 'the recovery'), (BODY1 + 6, 'the recovery, the body boxes gone')):
        for to, name in ((0x45, 'a hit (Damage)'), (0xb1, 'a KO (Dead)')):
            s = ns_start(c)
            run(s, f)
            s.shift(to)
            check('N2: %s on frame %d (%s): nothing left out' % (name, f, what), not s.boxes, str(sorted(s.boxes)))
    # v24, N13: every effect cut on every interrupt frame
    ids, snd = move_fx_ids()
    bad, n = [], 0
    for air in (False, True):
        # f: the move frame the interrupt comes on (before its loop: after f - 1 steps; frame 1's own is SpecialN's
        # main, which asks for 0x157 at once: one step)
        cases = [(f, 0x45) for f in range(1, ASK_END + 1)]
        cases += [(f, to) for f in (1, 10, 23, 24, 30, 60, 87) for to in ((0x3F, 0xB1, 0x73) if air else (0x3F, 0xB1))]
        for f, to in cases:
            s = ns_start(c, air=air)
            run(s, max(f - 1, 1))
            seen = ids | {a[1] for _f, a in s.fx_log if a[0] in (0x272c, 0x2717)}
            n0, s0 = len(s.fx_log), len(s.snd_log)
            st = s.G('global4')
            s.shift(to)
            cut = {a[1] for _f, a in s.fx_log[n0:] if a[0] == 0x2723 and tuple(a[2:4]) == (1, 1)}
            fade = {a[1] for _f, a in s.fx_log[n0:] if a[0] == 0x2723 and tuple(a[2:4]) != (1, 1)}
            stop = {a[1] for _f, a in s.snd_log[s0:] if a[0] == 0x2714}
            left = {k for k in s.fx if k in seen}
            n += 1
            if not (seen <= cut and not fade and snd <= stop and not left and st in (0x157, 0x15B)):
                bad.append((air, f, hex(to), hex(st), sorted(hex(i) for i in seen - cut), sorted(fade),
                            sorted(hex(i) for i in snd - stop), sorted(left)))
    check('N13: v24: interrupted on every frame 1 - %d (ground and air: a hit; a grab, a KO, a ledge grab on 7 frames; '
          '%d cases): every effect the move put out (%s) ended at once (0x2723, 1, 1), none faded, none left; its '
          'sounds stopped' % (ASK_END, n, ' '.join('0x%X' % i for i in sorted(ids))), not bad, str(bad[:3]))
    s = ns_start(c)
    run(s, GO - 1)
    n0 = len(s.fx_log)
    run(s, 3)
    cut = [a for _f, a in s.fx_log[n0:] if a[0] == 0x2723 and tuple(a[2:4]) == (1, 1) and a[1] in ids]
    check('N13: v24: the startup going on into the punch cuts nothing (move frames %d - %d)' % (GO, GO + 2),
          s.G('global4') == 0x15B and not cut, str(cut[:3]))


def shield_checks(c):
    s = ns_start(c)
    run(s, 2)
    y = s.y
    s.slots = {1: dict(x=300.0, y=y, st=30, kind=MARIO, hl=1),          # tracked
               2: dict(x=-60.0, y=y, st=30, kind=MARIO, hl=1),          # behind him
               3: dict(x=1200.0, y=y, st=30, kind=MARIO, hl=1),         # past the reach
               4: dict(x=300.0, y=y + 30, st=30, kind=MARIO, hl=1),     # off its level
               5: dict(x=300.0, y=y, st=0x1b, kind=MARIO, hl=1),        # shielding, not hit (GuardOn)
               6: dict(x=300.0, y=y, st=30, kind=MARIO, hl=0)}          # guard damage, out of hitlag
    run(s, 28)                                                          # to frame 30
    late = dict(x=200.0, y=y, st=30, kind=MARIO, hl=1)
    run(s, 2)
    s.slots[7] = late                                                   # appears on frame 33 (after the window)
    run(s, 6)
    by = {}
    for f, sl, v in s.pushes:
        by.setdefault(sl, []).append((f, round(v, 4)))
    b = i2f(s.vm.call(s.fn['gm_bomb_brake'], [MARIO]))
    v0 = min(1.8, (math.sqrt(b * b + 8.0 * b * PUSH_D) - b) / 2.0)
    one = by.get(1, [])
    fr = sorted(set(f for f, _ in one))
    check('N6: a shield the line hits (ahead, in guard damage and its hitlag, on its level): from frame %d, every frame '
          'it\'s in that hitlag' % (LINE0 + 1), fr and fr[0] == LINE0 + 1 and fr == list(range(fr[0], 39)), str(fr[:3]))
    vals = sorted(set(v for _, v in one))
    check('N6: its stun %d (1000 + %d: the exe sets the shield stun) and its slide speed %.3f (d = %g under its brake '
          '%.4f; the explosion\'s 22: %.3f)' % (1000 + STUN, STUN, v0, PUSH_D, b,
                                               min(1.8, (math.sqrt(b * b + 8.0 * b * 22) - b) / 2.0)),
          vals == sorted({round(v0, 4), float(1000 + STUN)}), str(vals))
    check('N6: behind him / past the reach / off its level / not in guard damage / out of hitlag / after the window: '
          'untouched', not any(k in by for k in (2, 3, 4, 5, 6, 7)), str(sorted(by)))
    sa = ns_start(c, air=True)
    run(sa, 2)
    sa.slots = {1: dict(x=300.0, y=sa.y - 4.0, st=30, kind=MARIO, hl=1)}
    for _ in range(30):
        sa.slots[1]['y'] = sa.y - 4.0                   # (on his level as he moves)
        sa.step()
    check('N6: in the air, on the line\'s level (%.1f above his feet, -10): tracked' % (YA * SCALE),
          any(sl == 1 for _, sl, _v in sa.pushes))


FIST_C_G, FIST_C_A = 22.5, 25.2   # v20: the fist's centre (RHaveN) along bone 0 on the release frame (main.pac, / 1.09)


def acmd_checks(din, dout, game_base=None):
    import acmd
    import gigamac_acmd_base as AB
    import gigamac_down_special as GD
    import gigamac_neutral_special as NSP
    from gigamac_side_special import cmd
    d = open(os.path.join(din, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    want = NSP.scripts()
    for kind in ('game', 'effect'):
        raw = open(os.path.join(dout, kind + '.bin'), 'rb').read()
        f = acmd.ACMDFile.load(os.path.join(dout, kind + '.bin'))
        g = acmd.ACMDFile.load(AB.path(din, kind, game_base))
        check('N7: %s.bin re-encodes to itself' % kind, f.encode() == raw)
        mine = {mt[sl] for (k, sl) in want if k == kind}
        # v23: the down special's own scripts (tools/gigamac_down_special.py; checked in gigamac_dspecial_msc_test.py)
        mine |= {mt[sl] for (k, sl) in GD.body_scripts() if k == kind}
        other = [h for h in set(f.scripts) | set(g.scripts) if h not in mine and
                 (h not in f.scripts or h not in g.scripts or
                  b''.join(c.encode() for c in f.scripts[h]) != b''.join(c.encode() for c in g.scripts[h]))]
        check('N7: %s: every other script as the base\'s (%s)' % (kind, os.path.basename(AB.path(din, kind, game_base))),
              not other, str([hex(h) for h in other[:5]]))
        for (k, sl), lines in sorted(want.items()):
            if k != kind:
                continue
            got = f.scripts.get(mt[sl])
            exp = [cmd(t) for t in lines] + [acmd.Command(acmd.END)]
            same = got is not None and b''.join(c.encode() for c in got) == b''.join(c.encode() for c in exp)
            rt = got is not None and all(cmd(str(c).replace('=var ', '=')).encode() == c.encode() for c in got
                                         if c.ident != acmd.END)   # (a variable prints as 'var 0x...')
            check('N7: %s 0x%X: as written (%d commands), each round-trips (format -> parse -> the same bytes)' % (
                kind, sl, len(got or [])), same and rt)
    game = acmd.ACMDFile.load(os.path.join(dout, 'game.bin'))
    check('N7: game 0x239 / 0x24D empty (no vanilla hitbox, no Set_Frame_Duration resetting the recovery\'s rate)',
          all([c.ident for c in game.scripts[mt[sl]]] == [acmd.END] for sl in (PUNCH_G, PUNCH_A)))
    eff = acmd.ACMDFile.load(os.path.join(dout, 'effect.bin'))
    for sl, y in ((PUNCH_G, YG), (PUNCH_A, YA)):
        frame, eg, term = 0, [], {}
        for c in eff.scripts[mt[sl]]:
            n = c.name
            if n.upper().startswith('FRAME') or n.upper().startswith('SYNCHRONOUS'):
                frame = int(c.params[0])
            if n == 'External_Graphic':
                p = c.params
                eg.append(dict(f=frame, g=p[0], bone=p[1], x=p[2], y=p[3], z=p[4], xrot=p[5], yrot=p[6], zrot=p[7],
                               size=p[8], col=None))
            if n == 'LAST_EFFECT_SET_COLOR' and eg:
                eg[-1]['col'] = tuple(c.params)
            if n == 'Terminate_Graphic_Effect':
                term[c.params[0]] = frame
        line = [e for e in eg if e['g'] == NSP.LINE and e['bone'] == 0]
        zs = [e['z'] for e in line]
        near = [e['z'] for e in line if e['f'] == 4]
        far = [e['z'] for e in line if e['f'] == 5]
        half = Z0 + (Z1 - Z0) * 0.5
        check('N7: effect 0x%X: the line\'s %d particles at its height %.1f, each blue %s, growing with the hitbox (v19): '
              '%d on ACMD frame 4 (the hitbox\'s half-length frame, motion frame 2: Z %g - %g, to %g with half a particle; '
              'the hitbox to %g + %g), %d on ACMD frame 5 (its full length: Z %g - %g, past %g); ended on ACMD frame %s '
              '(its last frame + 1)' % (
                  sl, len(line), y, line[0]['col'] if line else None, len(near), min(near or [0]), max(near or [0]),
                  max(near or [0]) + 40, half, R, len(far), min(far or [0]), max(far or [0]), Z1, term.get(NSP.LINE)),
              line and all(e['f'] in (4, 5) and abs(e['y'] - y) < 1e-3 and e['col'] == NSP.LINE_BLUE for e in line) and
              len(line) == NSP.LINE_N and near == [round(z, 4) for z in NSP.line_z()[:NSP.LINE_HALF]] and
              far == [round(z, 4) for z in NSP.line_z()[NSP.LINE_HALF:]] and len(near) == len(far) and
              max(near) + 40 >= half + R and max(near) - 40 < half and min(far) - 40 <= max(near) + 40 and
              max(zs) + 40 >= Z1 and term.get(NSP.LINE) == 8)
        arm = [(e['g'], e['bone'], round(e['x'], 4), e['yrot'], round(e['size'], 4)) for e in eg if e['bone'] in (0x15, 0x16, 0x17)
               and e['f'] == 4]
        check('N7: effect 0x%X: the arm\'s outline with the line (ACMD frame 4, ended on 8): the line\'s particle along '
              'RShoulderJ / RArmJ (YRot 90 onto the bone), the fist glow on RHandN, each the line\'s blue' % sl,
              arm == [tuple(round(v, 4) if isinstance(v, float) else v for v in a) for a in NSP.ARM] and
              all(e['col'] == NSP.LINE_BLUE for e in eg if e['bone'] in (0x15, 0x16, 0x17) and e['f'] == 4) and
              term.get(NSP.HOLD) == 8, str(arm))
        # v20: the shockwave turned back toward him round the fist and arm, white
        sh = [e for e in eg if e['g'] == NSP.SHOCK]
        fist = FIST_C_G if sl == PUNCH_G else FIST_C_A
        check('N7: effect 0x%X: the shockwave (0x1000001, v20) once on ACMD frame 4 on bone 0, XRot 0 / YRot 180 / ZRot 0 '
              '(its +Z, the way its cone opens, back along his arm), its apex at Z %s (the fist\'s centre %.1f: ahead '
              'of it by %s), Y %s (the fist\'s height), size %s, colour %s (white: every channel x3)' % (
                  sl, sh[0]['z'] if sh else None, fist, sh and round(sh[0]['z'] - fist, 2), sh and round(sh[0]['y'], 2),
                  sh and sh[0]['size'], sh and sh[0]['col']),
              len(sh) == 1 and sh[0]['f'] == 4 and sh[0]['bone'] == 0 and (sh[0]['xrot'], sh[0]['yrot'], sh[0]['zrot'])
              == (0, 180, 0) and 0 < sh[0]['z'] - fist < 4 and abs(sh[0]['y'] - NSP.SHOCK_Y) < 1e-3 and
              sh[0]['size'] == NSP.SHOCK_SIZE and sh[0]['col'] == NSP.SHOCK_WHITE and
              len(set(sh[0]['col'])) == 1 and sh[0]['col'][0] > 255)
        # v21: the beam down the line's middle (common 0x1000070: each a 40 x 400 stripe x its size, centred)
        bm = [e for e in eg if e['g'] == NSP.BEAM]
        bnear = [round(e['z'], 4) for e in bm if e['f'] == 4]
        bfar = [round(e['z'], 4) for e in bm if e['f'] == 5]
        half_len = 200 * NSP.BEAM_SIZE
        check('N7: effect 0x%X: the beam (v21: common 0x1000070 PtcCommonDragoonAttack, the line\'s middle) %d times on '
              'bone 0 at the line\'s height %.1f, unturned, size %s (each %g long), blue %s: %d on ACMD frame 4 (Z %s - %s: '
              'the fist %g to %s, past the hitbox\'s half %g), %d on ACMD 5 (to %s, past %g), each reaching the next; ended '
              'on ACMD frame %s with the line' % (
                  sl, len(bm), y, bm and bm[0]['size'], 2 * half_len, bm and bm[0]['col'], len(bnear), min(bnear or [0]),
                  max(bnear or [0]), NSP.FIST_Z, max(bnear or [0]) + half_len, half, len(bfar), max(bfar or [0]) + half_len,
                  Z1, term.get(NSP.BEAM)),
              len(bm) == NSP.BEAM_N and all(e['bone'] == 0 and abs(e['y'] - y) < 1e-3 and abs(e['x']) < 1e-6 and
                                            (e['xrot'], e['yrot'], e['zrot']) == (0, 0, 0) and
                                            abs(e['size'] - NSP.BEAM_SIZE) < 1e-6 and e['col'] == NSP.BEAM_BLUE for e in bm)
              and bnear == [round(z, 4) for z in NSP.beam_z()[:NSP.BEAM_HALF]] and
              bfar == [round(z, 4) for z in NSP.beam_z()[NSP.BEAM_HALF:]] and
              min(bnear) - half_len <= NSP.FIST_Z + 1e-3 and max(bnear) + half_len >= half + R and
              max(bfar) + half_len >= Z1 and NSP.BEAM_STEP < 2 * half_len and term.get(NSP.BEAM) == NSP.LINE_LAST_FRAME)
        # v22: the slash down the line's centre (common 0x1000092: a streak along +Z, its head forward; on its first frame
        # SLASH_BACK0 / SLASH_HEAD0 a size unit back / ahead of its centre, from its second SLASH_BACK / SLASH_HEAD)
        sl_ = [e for e in eg if e['g'] == NSP.SLASH]
        snear = [(round(e['z'], 4), round(e['size'], 4)) for e in sl_ if e['f'] == 4]
        sfar = [(round(e['z'], 4), round(e['size'], 4)) for e in sl_ if e['f'] == 5]
        want = [(round(z, 4), round(k, 4)) for z, k in NSP.slash_zs()]
        ext = lambda pcs, back, head: (min(z - back * k for z, k in pcs), max(z + head * k for z, k in pcs))  # noqa
        pcs = snear + sfar or [(0, 0)]
        tail = ext(pcs, SLASH_BACK, SLASH_HEAD)[0]
        head24, head25, head26 = ext(snear or [(0, 0)], 0, SLASH_HEAD0)[1], ext(sfar or [(0, 0)], 0, SLASH_HEAD0)[1], \
            ext(sfar or [(0, 0)], 0, SLASH_HEAD)[1]
        first_head = pcs[0][0] + SLASH_HEAD * pcs[0][1]
        joined = all(b[0] - SLASH_BACK * b[1] < a[0] + SLASH_HEAD * a[1] for a, b in zip(pcs, pcs[1:]))
        check('N7: effect 0x%X: the slash (v22: common 0x1000092 PtcCommonAttackLineB, the line\'s centre) %d times on '
              'bone 0 at the line\'s height %.1f, unturned (its head along +Z), sizes %s (30 x its size long once out), '
              'blue %s: %d on ACMD frame 4 (%s: its tail from Z %g at the fist %g, its first head at %g, in the close view, '
              'its head to %g on move frame 24, past the hitbox\'s half %g + %g), %d on ACMD 5 (its head to %g on 25, '
              'past the hitbox\'s end %g + %g, and %g on 26, past the line\'s particles\' 1130), each piece\'s tail over '
              'the last one\'s head; ended on ACMD frame %s with the line' % (
                  sl, len(sl_), y, sorted(set(k for _z, k in pcs)), sl_ and sl_[0]['col'], len(snear), snear[:3],
                  tail, NSP.FIST_Z, first_head, head24, half, R, len(sfar), head25, Z1, R, head26, term.get(NSP.SLASH)),
              len(sl_) == NSP.SLASH_N and all(e['bone'] == 0 and abs(e['y'] - y) < 1e-3 and abs(e['x']) < 1e-6 and
                                              (e['xrot'], e['yrot'], e['zrot']) == (0, 0, 0) and
                                              e['col'] == NSP.SLASH_BLUE for e in sl_) and
              snear == want[:NSP.SLASH_HALF] and sfar == want[NSP.SLASH_HALF:] and
              0 <= tail <= NSP.FIST_Z and first_head < 74 and head24 >= half + R and head24 < half + 60 and
              head25 >= Z1 + R and head26 >= 1130 and joined and term.get(NSP.SLASH) == NSP.LINE_LAST_FRAME)


def coverage_checks(pac, vbn):
    import omo
    bones = omo.vbn_read(vbn)
    t0 = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 21, 22, 17, 18, 19, 20, 24, 23, 25)
    shapes = [(3, 10, (0, 0, 0), (0, 0.01, 0)), (0xd, 10, (0, 0, 0), (0, 0.01, 0)), (0x13, 8, (0, 0, 0), (0, 0.01, 0)),
              (0x16, 5, (8, 0, 0), (-17, 0, 0)), (0x11, 5, (0, 0, 0), (0, 0.01, 0))]
    check('N8: the body boxes\' joints (model.jtb n - 1): HipN, BustN, HeadN, RArmJ, LHandN',
          [bones[t0[b - 1]][0] for b, _r, _a, _c in shapes] == ['HipN', 'BustN', 'HeadN', 'RArmJ', 'LHandN'])

    def pt(m, p):
        return tuple(sum(m[i][j] * (p[j] if j < 3 else 1.0) for j in range(4)) for i in range(3))

    def seg(p, a, b):
        ab = [b[i] - a[i] for i in range(3)]
        ap = [p[i] - a[i] for i in range(3)]
        L = sum(x * x for x in ab)
        t = 0.0 if L == 0 else max(0.0, min(1.0, sum(ab[i] * ap[i] for i in range(3)) / L))
        return math.sqrt(sum((p[i] - (a[i] + ab[i] * t)) ** 2 for i in range(3)))

    pk = dict(omo.pac_read(pac))
    core = ['HipN', 'WaistN', 'BustN', 'NeckN', 'HeadN', 'LShoulderJ', 'LHandN', 'RShoulderJ', 'RArmJ', 'RHandN',
            'LLegJ', 'LKneeJ', 'RLegJ', 'RKneeJ']
    edge = ['LArmJ', 'LFootJ', 'RFootJ']
    # the startup from its motion frame 2 (move frame 4) to 19 (the punch's start); the punch to 27.5
    for mot, frs in (('SpecialNStart', range(2, 20)), ('SpecialNDash', range(0, 28)),
                     ('SpecialAirNStart', range(2, 20)), ('SpecialAirNDash', range(0, 28))):
        o = omo.Omo(pk['FitLittlemacBodyMainD00%s.omo' % mot])
        worst = {}
        for fr in frs:
            W = omo.world(o, bones, fr)
            pts = {j: pt(W[j], (0, 0, 0)) for j in core + edge}
            pts['the fist'] = pt(W['RHandN'], (-3.83, 0, 0))
            for j, p in pts.items():
                d = min(seg(p, pt(W[bones[t0[b - 1]][0]], a), pt(W[bones[t0[b - 1]][0]], cc)) - r
                        for b, r, a, cc in shapes)
                worst[j] = max(worst.get(j, -99.0), d)
        out = {j: round(v, 2) for j, v in worst.items() if v > 0}
        check('N8: %s (frames %d - %d): every joint inside a body box (the guarding elbow, the feet within 1 unit)' % (
            mot, frs[0], frs[-1]), all(worst[j] <= 0 for j in core + ['the fist']) and
            all(worst[j] <= 1.0 for j in edge), 'outside: %s' % out if out else '')


# ---------------------------------------------------------------- Crash Run
class CR(Track, dt.Dash):
    def __init__(self, path, cpath, floor=-1e9):
        dt.Dash.__init__(self, path, cpath, floor=floor)
        self.track_init()
        self.floats[0x3000003] = WALK
        self.ints[0x130000cb] = CR_JOINT
        self.ints[0x13000050] = 1                         # v24: TurnRun's frames to its facing flip (his: 1)
        self.stop = 0                                     # v24 (mock): his hitstop frames left (StopModule(1))

    def sys(self, sid, a):
        r = self.track(sid, a)
        if r is not None:
            return r
        if sid == 0x30 and a and a[0] == 0x1:             # StopModule(1): in hitstop
            return int(self.stop > 0)
        if sid == 0x14 and a and a[0] == 0x1:             # PostureModule(1): TurnRun's facing flip
            self.lr = -self.lr
            return 0
        return dt.Dash.sys(self, sid, a)

    def step(self, *a, **kw):
        dv = i2f(self.G('gm_dash_v'))
        rec = self.stepped(dt.Dash.step, *a, **kw)
        if self.stop > 0:
            self.stop -= 1
        rec['dv0'] = dv
        rec['ar'] = self.G('gm_ar_on')
        rec['lr'] = self.lr
        return self.snap(rec)


def cr_dash(c, n, floor=-1e9, stick=dt.FWD):
    s = CR(MSC, c, floor=floor)
    s.shift(0x0)
    s.shift(0x3)
    return s, [s.step(stick=stick) for _ in range(n)]


def on(r):
    return CR_FX in r['fx']


def cr_checks(c):
    s, tr = cr_dash(c, 300)
    want_on = [r['st'] in (0x3, 0x4) and r['dv0'] > WALK for r in tr]
    got = [on(r) for r in tr]
    f_on = got.index(True) + 1 if True in got else None
    check('C1: Crash Run on from frame %s of the dash (his speed past walk %.4f: %.2f before that frame), never before'
          % (f_on, WALK, tr[f_on - 1]['dv0'] if f_on else 0), f_on and got == want_on and tr[f_on - 2]['dv0'] <= WALK)
    check('C1: its hitbox (id 0) out exactly while the effect shows (300 frames of Dash / Run)',
          all((0 in r['boxes']) == on(r) for r in tr))
    k_run = next(i for i, r in enumerate(tr) if r['st'] == 0x4)
    starts = [f for f, a in s.fx_log if a[0] == 0x2717 and a[1] == CR_FX]
    check('C1: put out once (Dash -> Run on frame %d, before his speed passes walk)' % (k_run + 1),
          starts == [f_on] and f_on > k_run + 1, str(starts))
    s2 = CR(MSC, c)
    s2.shift(0x0)
    s2.shift(0x3)
    s2.step(stick=dt.FWD)
    s2.gset('gm_dash_v', f2i(1.0))                        # (a fast Dash: past walk before Run)
    tr2 = [s2.step(stick=dt.FWD) for _ in range(20)]
    k2 = next(i for i, r in enumerate(tr2) if r['st'] == 0x4)
    st2 = [f for f, a in s2.fx_log if a[0] == 0x2717 and a[1] == CR_FX]
    check('C1: past walk in Dash: on in Dash, put out again at Run\'s first frame (a status change keeps it on)',
          all(on(r) and 0 in r['boxes'] for r in tr2) and st2 == [2, k2 + 2], str(st2))
    # v24: rehit 16: a connection, then a status change (the game forgets whom it hit when the hitbox is made again):
    # the new hitbox waits for the 16th of his frames out of hitlag after the frame that read the connection (his
    # hitlag on that frame and after it not counted)
    for frm, to, stop, gap in ((0x3, 0x4, 0, 5), (0x3, 0x4, 4, 5), (0x4, 0x8, 0, 10), (0x4, 0x8, 3, 13),
                               (0x4, 0x8, 0, 20)):
        if frm == 0x3:
            s3 = CR(MSC, c)
            s3.shift(0x0)
            s3.shift(0x3)
            s3.step(stick=dt.FWD)
            s3.gset('gm_dash_v', f2i(1.0))
            s3.step(stick=dt.FWD)
        else:
            s3, _tr = cr_dash(c, 120)
        s3.hit_kinds |= 2                                 # the hitbox connected (a hurtbox) in that frame's collision
        s3.stop = stop                                    # and his hitlag starts
        hit_f = len(s3.trace) + 1                         # the frame that reads the connection
        tr3 = [s3.step(stick=dt.FWD) for _ in range(gap)]
        stay = all(0 in r['boxes'] and r['st'] == frm for r in tr3)
        s3.shift(to)
        tr3 += [s3.step(stick=dt.FWD if to == 0x4 else dt.BACK) for _ in range(25)]
        f0 = hit_f + gap                                  # the new status's first frame
        with_box = [hit_f + i for i, r in enumerate(tr3) if i >= gap and 0 in r['boxes']]
        want = max(hit_f + 16 + max(stop - 1, 0), f0)
        check('C5: v24, rehit 16: a hit read on frame %d (%d frames of his hitlag from it), %s -> %s on frame %d: the '
              'hitbox stays till then (another target can be hit at once); after it the effect at once, the hitbox '
              'from frame %s on (want %d: the 16th of his frames out of hitlag after the read, not the 15th)' % (
                  hit_f, stop, {3: 'Dash', 4: 'Run'}[frm], {4: 'Run', 8: 'TurnRun'}[to], f0,
                  with_box[0] if with_box else None, want),
              stay and with_box == list(range(want, hit_f + len(tr3))) and all(on(r) for r in tr3[gap:]),
              str([(hex(r['st']), on(r), 0 in r['boxes']) for r in tr3[gap - 1:gap + 3]]))
    b0 = s3.boxes[0]
    check('C5: v24, the hitbox\'s rehit 16 (the game\'s own, per target: each target its own 16 frames while it stays '
          'out)', b0[32] == 16, str(b0[32]))
    s3.lr = 1.0                                           # (the last case turned him)
    s3.shift(0x5)                                         # the run's end (RunBrake)
    s3.step()
    s3.shift(0x0)
    s3.shift(0x3)
    tr4 = [s3.step(stick=dt.FWD) for _ in range(80)]
    got4 = [(on(r), 0 in r['boxes']) for r in tr4]
    check('C5: the next run: the hitbox again with the effect (past walk on frame %s)' % (
        [o for o, _b in got4].index(True) + 1 if (True, True) in got4 else None),
          (True, True) in got4 and all(o == b_ for o, b_ in got4) and s3.G('gm_cr_hit') == 0)
    s5 = CR(MSC, c)
    s5.shift(0x0)
    s5.shift(0x3)
    s5.step(stick=dt.FWD)
    s5.gset('gm_dash_v', f2i(1.0))
    s5.hit_kinds |= 2                                     # left over from before the box (another move's): cleared
    tr5 = [s5.step(stick=dt.FWD) for _ in range(20)]
    check('C5: a connection flag left from before the hitbox came out (0x2724 when it is put out): ignored, the hitbox '
          'stays and is put out again in Run', all(on(r) and 0 in r['boxes'] for r in tr5), str(s5.G('gm_cr_hit')))
    e = s.fx[CR_FX]
    check('C1: the effect: common 0x10000EA (PtcCommonSpeedBooster) on joint %d (fighter_param 0x130000CB, HipN), '
          'offsets 0x30000CD - CF, size 1' % CR_JOINT, e[2] == CR_JOINT and [F(e, k) for k in (3, 4, 5)] ==
          [0.0, 0.0, 0.0] and F(e, 9) == 1.0, str(e))
    b = s.boxes[0]
    want = {1: 0, 2: 0, 3: CR_JOINT, 5: CR_ANG, 6: 0, 7: 0, 8: CR_BKB, 13: 0, 17: 0, 18: 1, 19: 1, 20: 1, 21: 0xb,
            22: 3, 23: 0, 24: 0, 25: 0x3f, 29: 1, 32: 16, 35: 3, 38: 0}
    bad = {k: b[k] for k, v in want.items() if b[k] != v}
    bad.update({k: F(b, k) for k, v in {4: CR_DMG, 9: 9.0, 15: 1.0, 16: 1.0}.items() if abs(F(b, k) - v) > 1e-6})
    check('C1: the hitbox (v21, the user: "send opponents into tumble at an angle a moving Giga Mac can combo off of", '
          '"make it not have growth"): %g %%, %d degrees, KBG 0, no set knockback, BKB %d, size 9 (9.8: the flare\'s '
          'core) on the effect\'s joint, rebound, shield damage 1, SFX 1 / 0xB, indirect, every target, rehit 16 (v24), '
          'facing 3 (launched the way he runs), hitlag x1 (on: DisableHitlag 0), SDI x1' % (CR_DMG, CR_ANG, CR_BKB),
          not bad, str(bad))
    # the knockback the game makes of those values (KnockbackCalc.cs: Sm4sh-Calculator's formula; KBG 0 multiplies the
    # percent / weight term away), light / middle / heavy at 0 % and 150 %, no rage, standing and crouch-cancelled
    dmg, ang, kbg, wbkb, bkb = F(b, 4), b[5], b[6], b[7], b[8]

    def kb(p, w, r=1.0):
        if wbkb:
            return ((1 + wbkb / 2.0) * (200.0 / (w + 100)) * 1.4 + 18) * kbg / 100.0 + bkb
        return (((p + dmg) / 10 + (p + dmg) * dmg / 20) * 1.4 * (200.0 / (w + 100)) + 18) * kbg / 100.0 * r + bkb * r
    kbs = {(n, p): kb(p, w) for n, w in (('Pikachu', 79), ('Mario', 98), ('Bowser', 130)) for p in (0, 150)}
    check('C1: v21, its knockback: the same at every percent and weight (no growth): %s; tumble (80+: hitstun %d), '
          'crouch-cancelled too (x 0.85: %.2f); launch speed %.2f at %d degrees' % (
              ', '.join('%s %d %%: %.1f' % (n, p, v) for (n, p), v in sorted(kbs.items())),
              int(CR_BKB * 0.4), CR_BKB * 0.85, CR_BKB * 0.03, ang),
          len(set(round(v, 6) for v in kbs.values())) == 1 and min(kbs.values()) == CR_BKB and CR_BKB * 0.85 >= 80
          and kbg == 0 and wbkb == 0 and 1 <= dmg <= 3, str(kbs))
    vx = [r['vx'] for r in tr]
    check('C4: the dash speed as before: 0.18 + 0.01 a frame through Dash and Run (300 frames)',
          all(abs(v - (dt.START + dt.ACC * i)) < 1e-3 for i, v in enumerate(vx)))

    def off_after(label, act, n_after=3, stick=dt.NEUTRAL, pre=120):
        s, tr = cr_dash(c, pre)
        assert on(tr[-1]), label
        act(s)
        mid = not (CR_FX in s.fx or 0 in s.boxes)
        tr2 = [s.step(stick=stick) for _ in range(n_after)]
        check('C2: %s: off at once (the effect killed, the hitbox gone), stays off' % label,
              mid and not any(on(r) or 0 in r['boxes'] for r in tr2) if label[:4] != 'spee' else
              not any(on(r) or 0 in r['boxes'] for r in tr2),
              str([(hex(r['st']), on(r)) for r in tr2]))
        return s
    for name, st in (('RunBrake', 0x5), ('Turn', 0x6), ('Walk', 0x1), ('a dash attack', 0x27),
                     ('a jump squat', 0xa), ('the jump', 0xb), ('shield (GuardOn)', 0x1b), ('a KO (Dead)', 0xb1),
                     ('the respawn (Rebirth)', 0xb2), ('a hit (Damage)', 0x45)):
        off_after(name, lambda s, st=st: s.shift(st))

    def slow(s):
        s.gset('gm_dash_v', f2i(WALK))
    s = off_after('speed at walk in Run (gm_dash_v = walk_speed_max)', slow, stick=dt.FWD, n_after=1)
    r = s.step(stick=dt.FWD)
    check('C2: on again the next frame: Run\'s build-up puts him past walk again', on(r) and 0 in r['boxes'])
    s, tr = cr_dash(c, 3)
    s.gset('gm_dash_v', f2i(1.0))                         # (on in Dash)
    s.step(stick=dt.FWD)
    assert on(s.trace[-1])
    s.step(stick=dt.BACK, cmd=0x20000)                    # a dash-dance re-dash: Dash again, the speed from 0.18
    tr2 = [s.step(stick=dt.BACK) for _ in range(5)]
    check('C2: a re-dash (Dash -> Dash, the speed back to the start): off', s.status_log[-1] == 0x3 and
          not any(on(r) for r in tr2), str([hex(v) for v in s.status_log[-3:]]))
    s, tr = cr_dash(c, 120)
    s.shift(0xb1)
    s.step()
    s.shift(0x0)
    s.shift(0x3)
    tr2 = [s.step(stick=dt.FWD) for _ in range(80)]
    got = [on(r) for r in tr2]
    check('C2: after a KO, a new run: on again only past walk', got.index(True) == f_on - 1 if True in got else False,
          str(got.index(True) + 1 if True in got else None))
    # v24, C6: a run's turn keeps it, at either facing
    for lr0 in (1.0, -1.0):
        s = CR(MSC, c)
        s.lr = lr0
        s.shift(0x0)
        s.shift(0x3)
        tr = [s.step(stick=(lr0, 0.0)) for _ in range(120)]
        assert on(tr[-1]) and s.lr == lr0
        n0 = len(s.fx_log)
        s.shift(0x8)                                      # Run -> TurnRun
        trt = [s.step(stick=(-lr0, 0.0)) for _ in range(12)]
        again = [f for f, a in s.fx_log[n0:] if a[0] == 0x2717 and a[1] == CR_FX]
        lrs = sorted({r['lr'] for r in trt})
        check('C6: v24, facing %+d: TurnRun (12 frames): the effect and the hitbox put out again once, on every frame; '
              'his facing flipped by the turn (%s): the hitbox (facing restriction 3) launches the new way' % (lr0, lrs),
              all(on(r) and 0 in r['boxes'] for r in trt) and len(again) == 1 and lrs == [-lr0] and
              s.boxes[0][35] == 3, str([(hex(r['st']), on(r), 0 in r['boxes'], r['lr']) for r in trt[:3]]))
        s.shift(0x9)                                      # -> TurnRunBrake (the mock's own loop leaves it at once)
        check('C6: v24, facing %+d: TurnRun -> TurnRunBrake keeps it (the status change)' % lr0,
              CR_FX in s.fx and 0 in s.boxes and s.G('gm_cr_s') != 0)
        s.shift(0x8)
        s.shift(0x4)                                      # -> Run: the speed starts again at 0.18 (v6)
        s.vm.call(s.reg[(3, 0x4)])                        # (Run's init, func_750: the game runs it at the change)
        trr = [s.step(stick=(-lr0, 0.0)) for _ in range(60)]
        f_back = next((i + 1 for i, r in enumerate(trr) if on(r)), None)
        check('C6: v24, facing %+d: Run after the turn: off from its first frame (the run\'s speed 0.18 again), on again '
              'past walk (Run frame %s)' % (lr0, f_back),
              not on(trr[0]) and 0 not in trr[0]['boxes'] and f_back and trr[f_back - 2]['dv0'] <= WALK)
    s, tr = cr_dash(c, 5)                                 # Dash at 0.2: under walk, off
    s.shift(0x4)
    s.step(stick=dt.FWD)
    s.shift(0x8)
    trt = [s.step(stick=dt.BACK) for _ in range(6)]
    check('C6: v24, TurnRun entered with it off (under walk): never put out there', not any(on(r) for r in trt))

    # the air run
    s, tr = cr_dash(c, 120)
    s.sit = 2
    tr2 = [s.step(stick=dt.FWD) for _ in range(30)]
    fall = [r for r in tr2 if r['st'] == 0xE]
    check('C3: off a ledge with the stick forward: on through the air run\'s Fall (put out again in it)',
          fall and all(r['ar'] and on(r) and 0 in r['boxes'] for r in fall) and
          any(a[0] == 0x2717 for f, a in s.fx_log if f > 120), '%d Fall frames' % len(fall))
    tr3 = [s.step(stick=dt.NEUTRAL) for _ in range(ar.GRACE + 4)]
    k = next((i for i, r in enumerate(tr3) if not r['ar']), None)
    check('C3: the stick let go: on through the air run\'s grace (%d frames), off the frame it ends (gm_ar_stop)' %
          ar.GRACE,
          k is not None and all(on(r) for r in tr3[:k]) and not any(on(r) or 0 in r['boxes'] for r in tr3[k:]),
          'the air run off on frame %s of %d' % (k + 1 if k is not None else None, len(tr3)))
    s, tr = cr_dash(c, 120)
    s.sit = 2
    tr2 = [s.step(stick=dt.NEUTRAL) for _ in range(10)]
    check('C3: off a ledge without the stick (plain Fall): off', not any(on(r) for r in tr2) and
          not any(r['ar'] for r in tr2))
    s = CR(MSC, c)
    s.shift(0x0)
    s.sit, s.y = 2, 100.0
    s.shift(0xE)
    s.gset('gm_dash_v', f2i(5.0))
    tr2 = [s.step(stick=dt.FWD) for _ in range(10)]
    check('C3: Fall from anything but a run (a high speed left over): off', not any(on(r) for r in tr2))
    s, tr = cr_dash(c, 120, floor=-15.0)
    s.sit = 2
    tr2 = [s.step(stick=dt.FWD) for _ in range(120)]
    k = next((i for i, r in enumerate(tr2) if r['st'] == 0x4 and i and tr2[i - 1]['st'] == 0xE), None)
    check('C3: the air run landing in Run: on in Run', k is not None and all(on(r) for r in tr2[k:]),
          str(k))


def main():
    global MSC
    a = sys.argv[1:]
    opts = {}
    for o, n in (('--param', 1), ('--acmd', 2), ('--pac', 1), ('--vbn', 1), ('--game-base', 1)):
        if o in a:
            i = a.index(o)
            opts[o] = a[i + 1:i + 1 + n]
            del a[i:i + 1 + n]
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    MSC = a[0]
    c = a[1] if len(a) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    ar.MSC = dt.MSC = MSC
    global WALK, CR_JOINT
    if '--param' in opts:
        import subprocess
        def get(k):
            out = subprocess.run([sys.executable, os.path.join(HERE, 'fighter_param.py'), 'get', opts['--param'][0],
                                  '73', k], check=True, capture_output=True, text=True).stdout
            return out.strip().splitlines()[-1].split('=')[1].strip()
        WALK, CR_JOINT = float(get('0x3000003')), int(get('0x130000cb'), 0)
        print('     kind 0x49: walk_speed_max %g, Crash Run\'s joint %d' % (WALK, CR_JOINT))
    s, tr = timeline_checks(c)
    box_checks(s, tr)
    value_checks(s, tr)
    move_checks(s, tr)
    air_checks(c)
    gravity_checks(c)
    flash_checks(c)
    quake_checks(c)
    interrupt_checks(c)
    shield_checks(c)
    if '--acmd' in opts:
        acmd_checks(*opts['--acmd'], opts.get('--game-base', [None])[0])
    if '--pac' in opts and '--vbn' in opts:
        coverage_checks(opts['--pac'][0], opts['--vbn'][0])
    cr_checks(c)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
