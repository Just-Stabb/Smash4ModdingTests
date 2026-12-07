#!/usr/bin/env python3
"""Giga Mac v14 / v15's side special (fighters/gigamac/README.md "GigaMac v14", "GigaMac v15") in his compiled MSC, frame by frame in the air
run test's simulator (tools/gigamac_airrun_msc_test.py: the game's status flow, the MSC interpreter, the kinetics
mocked), with the modules the move uses mocked too: position variables (the fighter table: him in slot 0, the victim
in slot 1, its status), ShieldModule / StopModule / CatchModule / LinkModule / JostleModule calls recorded.

  python3 tools/gigamac_specials_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--pac MAIN.pac --vbn MODEL.vbn]

What is the game's and only mocked here: the ACMD (the jump scripts' Add_Momentum: added to the vertical speed on
the motion frame they're on, tools/gigamac_side_special.py's values; the grab boxes catch: v15, the exe cave's slot 38
answers the capture's link event and sets flag 0x21000011, so the test sets the flag and puts the victim in the
capture, 0x3F, on a punch frame; Throw_Applier / the quake are the game script's, at the throw's motion frame RELEASE), the catch hold
and the link event's effect on the victim (the test moves it to Thrown, 0x44, when the link event is sent), the guard
point's hits (the cave's slot 42 sets flag 0x21000010 and floats 6 / 7: the test sets them), the landing (the mock's
floor). Checked:
- S: the startup doubled: 0x153 -> 0x15E, the jump at rate 0.625 (the custom's 1.25 / 2); no input: the punch (0x160)
  on the jump's end (motion frame 29), JUMP_AUTO frames in (the custom's: half); the take-off speeds / 2 and the
  gravity / 4 (the same arc, slowed); an early input (frame 1) or one at the earliest frame: the punch on the first
  frame the motion reaches 16 (JUMP_EARLY), not before; an input after it: the punch on its frame;
- G: the guard point (v15: from the leap's apex): its three shapes (group 2) off while he rises, on from the first
  frame his vertical speed is <= 0 (no input: the apex comes before the jump's end) or the punch's first frame (an early
  input: the punch before the apex), whichever is first, on through the punch, off when the punch's motion reaches 12 (its last active frame 11); a guard hit (flag 0x21000010, damage 13, x1.0 /
  damage 20, x1.5): StopModule(2, the game's hitstop: 10 / 19 frames), the flag cleared; none without the flag;
  left at once when the punch ends (FallSpecial / landing / a catch), the end turning them off;
- C: the catch (v15: flag 0x21000011, the cave's answer to the capture): the flag and a fighter in the capture near
  his grab point on a punch frame -> 0x15F next frame (v24: the guard point
  stays on), the catch hold (CatchModule 0x2710, slot 3), on its first main frame the link event (ThrownLw 0x7f, rate
  0.8 in 0x1000006, the victim id in 0x11000005), Jostle off for the victim; the flag with nobody seen: still
  caught (the throw's link event goes to the linked fighter); no flag (a fighter in the capture by someone else's grab,
  a fighter in another status): no catch; a flag left from the leap: cleared by the punch's start; the catch window;
- T: the throw: motion 0x26D (his ThrowLw; v16: the wind-up to motion frame 9 at 0.8 / 3, held 9 frames, the slam to the
  release (17) at 0.8 / 3, then 0.8: 107 game frames, the release on the 72nd; v17: the slam from the pause's end at
  0.8 (the throw's speed) through the release to the end: 87 game frames, the release on the 52nd; v15: 0.8
  throughout, 56 / 23; the
  victim's rate in the link event the one that meets him at the release; the quake kind 7 + rumble 0x12 at the release
  and every 12 frames, 5 in all, none after; a KO after the release stops them, a hit before it starts none); in the air his fall speed clamped to
  -0.6 within a few frames (from the punch's dive), no drift; HIGH: stays in the air through the release frame,
  FallSpecial (0x10) at the end; LOW: lands mid-throw before the release, the status stays 0x15F through the
  release and to the motion's end (no landing status), its kinetics the ground's (MOTION 0xF, correction 2), Wait at
  the end; EDGE: lands, then the ground goes (a platform's edge) mid-throw: still 0x15F, the air kinetics back,
  FallSpecial at the end; interrupted (a hit: Damage 0x45 / a KO) mid-throw: the end lets the catch go
  (CatchModule 0x2711) and puts Jostle back;
- v24, the guard point through the hold: on every throw frame in the air (HIGH: off once the throw ends); on the ground
  (LOW) on through the MSC's release frame (gm_ss_ph -2), off from the frame after (he can act); a hit on it in the hold
  (the cave's flag / floats, in the wind-up and in the slam): no hitstop, the flag cleared, still the throw with the
  guard point on, the release on the same frame as with no hit (the exe's slot 43 answering 0x15F:
  tools/gigamac_guard_hold_cave_test.py);
- A (v24, acting out of the throw on the ground): LOW at its release frame; each action (jab, the tilts, the smashes,
  the four specials, jump, shield, grab, dash, walk: the command bits / held button func_39 reads) pressed on the frame
  after the release -> the status Wait's check asks for; pressed on the release frame: nothing; nothing pressed: the
  throw to its end (87 frames, v17's) then Wait; a special held through the throw: out on the frame after the release;
  the release's quake / rumble on the release frame and the catch let go only at the throw's end (Throw_Applier, the
  game script's at the release's motion frame, has thrown the victim first), the quake's re-issues kept after acting;
  in the air (HIGH) inputs after the release do nothing, the throw to its end, Fall;
- v16: no FallSpecial: the whiff, the throw in the air end in Fall (0xE), and he can act from it (jump, aerial, side /
  up special, air dodge); no func_16(0x10) left in the side special's loops;
- W: the whiff: no catch -> the punch to its end -> Fall (v16); landing mid-punch -> 0x161; no catch hold, no link;
- shapes (with --pac / --vbn: his SpecialAirSBlow, frames 0 - 11, the shapes on their joints): the extended fist and
  forearm inside shape 2, the upper arm inside shape 1, his chest's front inside shape 0 (a projectile at chest height
  in front meets it); the back arm (RArmJ / RHandN), his back and his hips' back outside every shape.
Exit 1 on a failure.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402

f2i, i2f = ar.f2i, ar.i2f
FAILS = []
APEX = {}
THROWN = {}
LEN = {0x25d: 30, 0x265: 30, 0x269: 47, 0x26d: 45, 0x271: 52}
JUMP_RATE, BLOW_RATE, THROW_RATE = 0.625, 1.25, 0.8
WIND_RATE = 0.8 / 3.0             # v16: gm_ss_windup_rate
SLAM_RATE = 0.8                    # v17: gm_ss_slam_rate (v16: 0.8 / 3): from the pause's end at the throw's speed
PEAK, PAUSE = 9, 9                 # v16: gm_ss_peak (his hands' highest in ThrowLw) / gm_ss_pause
QUAKE_KIND, QUAKE_EVERY, QUAKE_N, RUMBLE = 7, 12, 5, 0x12
VICTIM_RATE = 17.0 / (PEAK / WIND_RATE + PAUSE + (17.0 - PEAK) / SLAM_RATE)
RELEASE = 17                    # the throw's Throw_Applier / quake motion frame (tools/gigamac_side_special.py)
PARAMS_F = {0x6000000: 1.2, 0x6000001: 1.5692, 0x6000002: 3.8, 0x6000003: 4.4308, 0x6000008: 0.015, 0x31: 0.12,
            # v24: the common stick thresholds (the ground action checks run in the throw now): squat, walk, dash
            0x200001A: -0.66, 0x200001B: 0.3, 0x200001C: 0.65, 0x200001D: -0.3, 0x200001E: -0.65, 0x2000001: 0.18,
            0x2000017: 0.6}
PARAMS_I = {0x16000006: 0, 0x16000007: 16, 0x1600000a: 20, 0x1600000b: 8, 0x13000074: 0}
VICTIM_ID = 0x10000123
CAUGHT = 0x21000011             # v15: the cave's slot 38 sets it when it answers the capture's link event in 0x160
# the jump scripts' Add_Momentum (tools/gigamac_side_special.py: the custom's x the V ratio / the slow-down 2), by motion
MOMENTUM = {0x25d: [(f, round(v * (1.9 / 1.4) / 2.0, 3)) for f, v in ((20, -0.7), (23, -0.7), (26, -0.7), (28, -1.0))],
            0x265: [(f, round(v * (1.8 / 1.3) / 2.0, 3)) for f, v in ((18, -0.8), (24, -0.5))]}


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


class Sim(ar.Sim):
    def __init__(self, path, cpath, floor=0.0):
        ar.Sim.__init__(self, path, cpath, floor=floor)
        ar.LEN.update(LEN)
        self.shapes = {0: 0, 1: 0, 2: 0}
        self.shield_log, self.stops, self.catch, self.links, self.jostle = [], [], [], [], []
        self.victim = None            # dict(x, y, st) in slot 1
        self.quakes, self.rumbles = [], []   # (record count, kind)
        self.asked = []
        self.ints.update(PARAMS_I)
        self.floats_f = dict(PARAMS_F)

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x17 and a[1] not in self.floats:                    # WorkModuleF: params, position variables
            v = a[1]
            if v in self.floats_f:
                return f2i(self.floats_f[v])
            if 0x0f000020 <= v < 0x0f000040:
                s, q = (v - 0x0f000020) // 4, (v - 0x0f000020) % 4
                o = dict(x=self.x, y=self.y) if s == 0 else (self.victim if s == 1 else None)
                if o is None:
                    return f2i(0.0)
                return f2i({0: o['x'], 1: o['y'], 2: 0.0, 3: 1.0}[q])
            if 0x0f0000a0 <= v < 0x0f0000f8:
                t, q = (v - 0x0f0000a0) // 8, (v - 0x0f0000a0) % 8
                if q == 2:
                    st = self.G('global4') if t == 3 else (self.victim['st'] if t == 4 and self.victim else 0)
                    return f2i(float(st))
                return f2i(0.0)
        if sid == 0x15:                                                  # PostureModuleF
            return f2i({0: self.lr, 1: self.x, 2: self.y}.get(op, 0.0))
        if sid == 0x36:                                                  # ShieldModule
            self.shield_log.append((len(self.trace), tuple(a)))
            if op == 0 and a[1] == 2 and a[4] == 2:
                self.shapes[a[2]] = a[3]
            return 0
        if sid == 0x30:                                                  # StopModule
            if op == 2:
                self.stops.append((len(self.trace), a[1]))
            return 0
        if sid == 0x3B:                                                  # CatchModule
            self.catch.append((len(self.trace), op))
            return 0
        if sid == 0x2A:                                                  # LinkModule
            if op == 0x271b:
                self.links.append((len(self.trace), tuple(a)))
                if self.victim:
                    self.victim['st'] = 0x44
            if op == 1:
                return VICTIM_ID
            return 0
        if sid == 0xD and a and a[0] == 0x3:                             # CameraModule: QUAKE
            self.quakes.append((len(self.trace), a[1]))
            return 0
        if sid == 0xE and a and a[0] == 0x2714:                          # ControlModule: Rumble
            self.rumbles.append((len(self.trace), a[1]))
            return 0
        if sid == 0x47:                                                  # JostleModule
            self.jostle.append((len(self.trace), tuple(a)))
            return 0
        return ar.Sim.sys(self, sid, a)

    def step(self, *a, **kw):
        mot, m0 = self.motion, self.mframe
        rec = ar.Sim.step(self, *a, **kw)
        if self.motion == mot and self.sit == 2:          # the game script's Add_Momentum on its frame (the next move)
            for f, v in MOMENTUM.get(mot, ()):
                if m0 < f <= self.mframe:
                    self.vy += v
        return rec

    def shift(self, new):
        self.asked.append(new)      # (the status asked for: the mock's Wait pre turns 0 into 0xA6, its item check)
        ar.Sim.shift(self, new)

    def guard_on(self):
        return all(self.shapes[i] for i in range(3))

    def guard_off(self):
        return not any(self.shapes[i] for i in range(3))


def start(c, air=False, height=0.0, floor=0.0):
    s = Sim(MSC, c, floor=floor)
    s.shift(0x0)
    if air:
        s.sit, s.y = 2, height
        s.shift(0xE)
    s.shift(0x153)
    return s


def run(s, n, until=None, **kw):
    out = []
    for _ in range(n):
        rec = s.step(**kw)
        rec['mf'], rec['rate'], rec['guard'], rec['sit'] = s.mframe, s.rate, s.guard_on(), s.sit
        rec['ph'] = s.G('gm_ss_ph') & 0xFFFFFFFF
        out.append(rec)
        if until and until(s, rec):
            break
    return out


def apex_of(tr):
    """the first leap record whose move didn't rise (his height <= the record before's), in the air"""
    for k in range(1, len(tr)):
        if tr[k]['st'] == 0x15e and tr[k]['sit'] == 2 and tr[k - 1]['sit'] == 2 and tr[k]['y'] <= tr[k - 1]['y']:
            return k
    return None


def first(tr, cond):
    for i, r in enumerate(tr):
        if cond(r):
            return i
    return None


def jump_checks(c):
    s = start(c)
    tr = run(s, 120, until=lambda s, r: r['st'] == 0x160)
    i15e = first(tr, lambda r: r['st'] == 0x15e)
    # (a record is the status that ran its loop that frame; a status asked for in a loop / main starts at the frame's
    # end, its main run there: so its first record is the next one, and the record before shows its main's state)
    check('S: SpecialS -> the jump (0x15E) next frame', i15e == 1, 'frame %s' % i15e)
    check('S: the jump plays at rate %.3f (the custom\'s 1.25 / 2)' % JUMP_RATE,
          s.motion == 0x269 or abs(tr[i15e]['rate'] - JUMP_RATE) < 1e-6, 'rate %.4f' % tr[i15e]['rate'])
    n_auto = first(tr, lambda r: r['st'] == 0x160)
    # the apex: the first jump frame his move doesn't rise. The loop reads his summed vertical speed before that frame's
    # gravity (the game's order: status, then the kinetics): the guard point comes on that frame or the one before
    apex = apex_of(tr)
    on = first(tr, lambda r: r['guard'])
    APEX['ground'] = (apex - i15e + 1, on - i15e + 1)
    check('S: no input: the apex (jump frame %d) before the jump\'s end (%d): the guard point on from jump frame %d, '
          'off while he rises, on to the punch' % (APEX['ground'][0], n_auto - i15e, APEX['ground'][1]),
          apex is not None and apex < n_auto - 1 and apex - 1 <= on <= apex + 1 and all(r['guard'] for r in tr[on:]) and
          all(tr[k]['y'] > tr[k - 1]['y'] for k in range(i15e + 1, on)))
    want = i15e + math.ceil((LEN[0x25d] - 1) / JUMP_RATE) + 1
    check('S: no input: the punch at the jump\'s end, %d jump frames (custom: %d)'
          % (want - i15e, math.ceil(29 / 1.25) + 1), n_auto == want, 'frame %s' % n_auto)
    s2 = start(c)
    tr2 = run(s2, 4)[i15e:]
    check('S: ground take-off V speed 3.8 / 2 (then gravity / 4)', abs(tr2[0]['vy'] - (3.8 / 2 - 0.12 / 4)) < 1e-3
          and abs(tr2[1]['vy'] - (3.8 / 2 - 2 * 0.12 / 4)) < 1e-3, 'vy %.4f %.4f' % (tr2[0]['vy'], tr2[1]['vy']))
    check('S: gravity during the jump 0.12 / 4', abs(s2.accel + 0.03) < 1e-6, 'accel %.4f' % s2.accel)
    check('S: H speed 1.2 / 2', abs(tr2[0]['vx'] - 0.6) < 1e-6, 'vx %.4f' % tr2[0]['vx'])
    # an early input (frame 1, and a press at the earliest frame the punch is allowed)
    res = {}
    for label, press in (('frame 1', 1), ('frame 10', 10)):
        s3 = start(c)
        tr3 = []
        for k in range(120):
            rec = s3.step(pressed=(0,) if k == press else ())
            rec['mf'], rec['guard'] = s3.mframe, s3.guard_on()
            tr3.append(rec)
            if rec['st'] == 0x160:
                break
        res[label] = (first(tr3, lambda r: r['st'] == 0x160), tr3)
    want_e = i15e + math.ceil(16 / JUMP_RATE) + 1
    for label, (n, tr3) in res.items():
        check('S: input at %s: the punch on the first frame the jump reaches 16 (jump frame %d; custom: %d)'
              % (label, want_e - i15e, math.ceil(16 / 1.25) + 1), n == want_e, 'frame %s' % n)
        check('S: input at %s: the punch before the apex (jump frame %s): guard point off through the jump, on from the '
              'punch\'s start (the custom\'s early punch unchanged)' % (label, APEX['ground'][0]),
              n is not None and n - i15e < APEX['ground'][0] and not any(r['guard'] for r in tr3[:n - 1]) and
              tr3[n - 1]['guard'] and tr3[n]['guard'])
    s4 = start(c)
    tr4 = []
    late = want_e + 6
    for k in range(120):
        rec = s4.step(pressed=(1,) if k == late else ())
        rec['guard'] = s4.guard_on()
        tr4.append(rec)
        if rec['st'] == 0x160:
            break
    n = first(tr4, lambda r: r['st'] == 0x160)
    check('S: input after the earliest frame (%d): the punch on its frame' % late, n == late + 1, 'frame %s' % n)
    a4 = apex_of(tr4)
    on = first(tr4, lambda r: r['guard'])
    want_on = min(a4 if a4 is not None else late, late)
    check('S: input after the earliest frame: the guard point from min(the apex, the punch: jump frame %s; the apex '
          '%s)' % (n - i15e + 1, 'after it' if a4 is None else a4 - i15e + 1), on is not None and want_on - 1 <= on <= want_on + 1 and
        all(r['guard'] for r in tr4[on:]), 'on at %s' % on)
    return n_auto - i15e, want_e - i15e


def guard_checks(c):
    s = start(c, air=True, height=200.0, floor=-1e9)
    tr = run(s, 120, until=lambda s, r: r['st'] == 0x160)
    n = len(tr) - 1                 # the punch's first record: calls logged at n were made from its start on
    i15e = first(tr, lambda r: r['st'] == 0x15e)
    apex = apex_of(tr)
    on = [x for x in s.shield_log if x[1][3] and x[0] < n]
    k = on[0][0] if on else None     # the record whose loop turned them on (shield_log holds the record count then)
    APEX['air'] = (apex - i15e + 1, (k - i15e + 1) if k is not None else None)
    check('G: the air leap: no guard point call while he rises; the three shapes on at the apex (jump frame %d, on '
          'from %s; the punch at %d)' % (APEX['air'] + (n - i15e + 1,)),
          apex is not None and apex < n and k is not None and apex - 1 <= k <= apex + 1 and
          [x[0] for x in on] == [k] * 3 and sorted(x[1][2] for x in on) == [0, 1, 2] and
          all(tr[j]['y'] > tr[j - 1]['y'] for j in range(i15e + 1, k)), str(on[:3]))
    check('G: on from the apex to the punch', all(r['guard'] for r in tr[k:]) and not any(r['guard'] for r in tr[:k]))
    # a hit on the guard point during the leap (after the apex): its hitstop too
    s = start(c, air=True, height=200.0, floor=-1e9)
    tr = run(s, 120, until=lambda s, r: s.guard_on())
    s.flags.add(0x21000010)
    s.floats[0x1000006], s.floats[0x1000007] = 13.0, 1.0
    run(s, 1)
    check('G: a guard hit in the leap (after the apex): StopModule(2, 10), the flag cleared',
          tr[-1]['st'] == 0x15e and [x[1] for x in s.stops] == [10] and 0x21000010 not in s.flags, str(s.stops))
    s.flags.add(0x21000010)
    s.shift(0x10)
    check('G: the leap left another way (FallSpecial): the guard point off', s.guard_off())
    s = start(c, air=True, height=200.0, floor=-1e9)
    run(s, 3)
    s.flags.add(0x21000010)
    run(s, 1)
    check('G: no guard point before the apex: a flag there is ignored by the leap (no hitstop)', not s.stops and
          s.guard_off())
    s = start(c, air=True, height=200.0, floor=-1e9)
    tr = run(s, 120, until=lambda s, r: r['st'] == 0x160)
    check('G: the punch\'s first frame: shapes 0 / 1 / 2 of group 2 on', s.guard_on())
    on_at = len(s.trace)
    tr = run(s, 40, until=lambda s, r: s.guard_off())
    off_mf = tr[-1]['mf']
    # (the loop reads the motion frame before the frame's advance: the record's is one step on)
    check('G: off once the punch\'s motion reaches 12 (frame 11 the last on)',
          s.guard_off() and 12.0 <= off_mf - BLOW_RATE < 12.0 + BLOW_RATE + 1e-6 and all(r['guard'] for r in tr[:-1]),
          'off at motion %.2f (read %.2f), %d frames on' % (off_mf, off_mf - BLOW_RATE, len(s.trace) - on_at))
    # a guard hit: the cave's flag / floats
    for dmg, mul, want in ((13.0, 1.0, 10), (20.0, 1.5, 19), (40.0, 2.0, 30)):
        s = start(c, air=True, height=200.0, floor=-1e9)
        run(s, 120, until=lambda s, r: r['st'] == 0x160)
        s.flags.add(0x21000010)
        s.floats[0x1000006], s.floats[0x1000007] = dmg, mul
        run(s, 1)
        check('G: a guard hit (%g, x%g): StopModule(2, %d), the flag cleared' % (dmg, mul, want),
              [x[1] for x in s.stops] == [want] and 0x21000010 not in s.flags, str(s.stops))
        run(s, 1)
        check('G: no more hitstop without the flag (%g)' % dmg, len(s.stops) == 1)
    s = start(c, air=True, height=200.0, floor=-1e9)
    run(s, 200, until=lambda s, r: r['st'] in (0x10, 0xE))
    check('G: the whiff to Fall (v16): the guard point off', s.guard_off())


def catch_at(c, punch_frame, air=True, height=200.0, floor=-1e9, victim_dx=8.0, victim_dy=2.0, st=0x3f, flag=True):
    """the punch; on its frame punch_frame a fighter appears in status st near his grab point, and (flag) the cave's
    answer to its capture event sets flag 0x21000011"""
    s = start(c, air=air, height=height, floor=floor)
    run(s, 120, until=lambda s, r: r['st'] == 0x160)
    tr = run(s, punch_frame)
    s.victim = dict(x=s.x + victim_dx * s.lr, y=s.y + victim_dy, st=st)
    if flag:
        s.flags.add(CAUGHT)
    tr += run(s, 2)
    return s, tr


def catch_checks(c):
    s, tr = catch_at(c, 3)
    check('C: the catch flag (0x21000011) and a fighter in the capture near his grab point on punch frame 3 -> 0x15F '
          'next frame, the flag cleared, that fighter the target', tr[-2]['st'] == 0x160 and tr[-1]['st'] == 0x15f and
          CAUGHT not in s.flags and s.G('gm_ss_target') == 1, '%s' % [hex(r['st']) for r in tr[-3:]])
    check('C: v24: the guard point on for the throw (0x160\'s end turns it off, 0x15F\'s main back on: the same frame)',
          s.guard_on())
    check('C: the catch hold (CatchModule 0x2710) at the throw\'s init', [o for _t, o in s.catch] == [0x2710],
          str(s.catch))
    run(s, 2)
    ok = len(s.links) == 1 and s.links[0][1][:3] == (0x271b, 0xb, 0x7f)
    check('C: the link event once on the throw\'s first main frame: ThrownLw (0x7f)', ok, str(s.links))
    check('C: v16 / v17: the thrown rate %.4f in 0x1000006 (the victim\'s ThrownLw reaches the release with him), the victim '
          'id in 0x11000005' % VICTIM_RATE,
          abs(s.floats.get(0x1000006, 0) - VICTIM_RATE) < 1e-5 and s.ints.get(0x11000005) == VICTIM_ID,
          '%.5f' % s.floats.get(0x1000006, 0))
    check('C: pushing off between him and the victim', any(a[:2] == (0, VICTIM_ID) for _t, a in s.jostle))
    s, tr = catch_at(c, 3, victim_dx=60.0)
    check('C: the flag with nobody seen near (60 away): still caught (the link event goes to the linked fighter), '
          'target -1', tr[-1]['st'] == 0x15f and s.G('gm_ss_target') & 0xFFFFFFFF == 0xFFFFFFFF)
    for label, kw in (('in the capture near (someone else\'s grab), no flag', dict(flag=False)),
                      ('in another status (Wait), no flag', dict(st=0x0, flag=False)),
                      ('in hitstun, no flag', dict(st=0x45, flag=False))):
        s, tr = catch_at(c, 3, **kw)
        check('C: a fighter %s: no catch' % label, tr[-1]['st'] == 0x160 and not s.catch)
    s, tr = catch_at(c, 15, flag=False)
    check('C: past the catch window (punch motion > 13; the grab boxes gone, the cave never sets the flag): no catch',
          tr[-1]['st'] == 0x160 and not s.catch, 'motion %.2f' % tr[-1]['mf'])
    s = start(c, air=True, height=200.0, floor=-1e9)
    run(s, 5)
    s.flags.add(CAUGHT)
    tr = run(s, 120, until=lambda s, r: r['st'] == 0x160)
    tr += run(s, 3)
    check('C: a flag left over in the leap: the punch\'s start clears it (no catch)', tr[-1]['st'] == 0x160 and
          not s.catch and CAUGHT not in s.flags)
    s, tr = catch_at(c, 9)
    check('C: on the last grab-box frames (the punch\'s motion %.2f): caught' % (tr[-3]['mf'] - BLOW_RATE),
          tr[-1]['st'] == 0x15f)


def throw_checks(c):
    # HIGH: the throw finishes in the air
    s, tr = catch_at(c, 3)
    t0 = len(s.trace)
    s.vy = -7.477                                   # the punch's dive (its game script's Add/Set_Momentum)
    tt = run(s, 120, until=lambda s, r: r['st'] != 0x15f)
    th = [r for r in tt if r['st'] == 0x15f]
    check('T: the throw\'s motion 0x26D, v16: the wind-up at %.4f (0.8 / 3)' % WIND_RATE,
          s.trace[t0]['mot'] == 0x26d and abs(th[0]['rate'] - WIND_RATE) < 1e-5, 'rate %.4f' % th[0]['rate'])
    # v16: the phases (a record's rate is the one the frame advanced by)
    rates = [round(r['rate'], 4) for r in th]
    k_pause = first(th, lambda r: r['rate'] == 0.0)
    n_pause = sum(1 for r in th if r['rate'] == 0.0)
    k_slam = k_pause + n_pause if k_pause is not None else None
    k_rel = first(th, lambda r: r['mf'] >= RELEASE)
    pk = th[k_pause - 1]['mf'] if k_pause else None
    check('T: v16: the wind-up to motion frame %d (his hands\' highest) at 0.8 / 3, then held %d frames (rate 0) at %.2f'
          % (PEAK, PAUSE, pk or -1), k_pause is not None and n_pause == PAUSE and
          all(abs(x - WIND_RATE) < 1e-4 for x in rates[:k_pause]) and PEAK <= th[k_pause]['mf'] < PEAK + WIND_RATE + 1e-4
          and len(set(round(r['mf'], 5) for r in th[k_pause:k_slam])) == 1, str(rates[:4]))
    check('T: v17: the slam at %.4f from the pause\'s end to the release (motion %d), then 0.8 to the end'
          % (SLAM_RATE, RELEASE),
          k_rel is not None and all(abs(x - SLAM_RATE) < 1e-4 for x in rates[k_slam:k_rel]) and
          all(abs(x - THROW_RATE) < 1e-4 for x in rates[k_rel + 1:-1]), str(rates[k_slam - 1:k_slam + 2]) + ' ... ' +
          str(rates[k_rel - 1:k_rel + 3]))
    old_rel, old_len = math.ceil(RELEASE / THROW_RATE), math.ceil((LEN[0x26d] - 1) / THROW_RATE)
    THROWN['release'], THROWN['len'], THROWN['old'] = k_rel + 1, len(th), (old_rel + 1, old_len + 1)
    check('T: v17: from the pause\'s end (his hands start down) every frame at the throw\'s speed 0.8, the release and '
          'after included (the wind-up and the pause as v16)', k_slam is not None and
          all(abs(x - THROW_RATE) < 1e-4 for x in rates[k_slam:-1]) and abs(SLAM_RATE - THROW_RATE) < 1e-9,
          str(sorted(set(rates[k_slam:-1]))))
    check('T: v17: the release on the throw\'s 52nd game frame (v16: 72), 87 frames in all (v16: 107)',
          k_rel + 1 == 52 and len(th) == 87, 'release %d, %d frames' % (k_rel + 1, len(th)))
    vic = VICTIM_RATE * (k_rel + 1)
    check('T: v16 / v17: the victim\'s ThrownLw at %.4f reaches the release frame with him (motion %.2f at his release, game '
          'frame %d of the throw)' % (VICTIM_RATE, vic, k_rel + 1), abs(vic - RELEASE) <= VICTIM_RATE + 0.1)
    k = first(th, lambda r: r['vy'] >= -0.6 - 0.05)
    check('T: in the air the fall speed clamped to -0.6 within 6 frames (from -7.5)', k is not None and k <= 6,
          'frame %s, vy %s' % (k, [round(r['vy'], 2) for r in th[:8]]))
    check('T: then a gentle fall (never below -0.6)', all(r['vy'] >= -0.6 - 1e-6 for r in th[k + 1:]))
    rel = first(th, lambda r: r['mf'] >= RELEASE)
    check('T: HIGH: in the air on the release frame (motion %d, %d frames in)' % (RELEASE, rel),
          rel is not None and th[rel]['sit'] == 2)
    want = (math.ceil(PEAK / WIND_RATE) + PAUSE + math.ceil((RELEASE - PEAK) / SLAM_RATE) +
            math.ceil((LEN[0x26d] - 1 - RELEASE) / THROW_RATE))
    check('T: HIGH: the throw lasts its motion (%d frames, v16) then Fall (0xE, v16: not FallSpecial)' % want,
          abs(len(th) - want) <= 1 and tt[-1]['st'] == 0xE, '%d frames, then 0x%x' % (len(th), tt[-1]['st']))
    check('T: HIGH: the gentle fall through the whole longer throw (never below -0.6)',
          all(r['vy'] >= -0.6 - 1e-6 for r in th[k + 1:]) and th[-1]['sit'] == 2)
    check('T: v24: HIGH (in the air through the release and to the end): the guard point on every throw frame, off '
          'after (Fall: the throw\'s end turns it off)', all(r['guard'] for r in th[:-1]) and not th[-1]['guard'] and
          not tt[-1]['guard'],
          '%d of %d on' % (sum(1 for r in th if r['guard']), len(th)))
    # (a record's status is the one the frame started in: the last 0x15F record is the frame the throw ended in, its end
    # having turned the guard point off)
    check('T: v24: HIGH: no hitstop, the flag not left on', not s.stops and 0x21000010 not in s.flags)
    # v16: the quake / rumble from the release: kind 7 every 12 frames, 5 times, nothing after
    run(s, 80)
    q = [(t - (t0 + k_rel), kd) for t, kd in s.quakes if kd == QUAKE_KIND]
    rb = [(t - (t0 + k_rel), kd) for t, kd in s.rumbles if kd == RUMBLE]
    wantq = [(1 + QUAKE_EVERY * i, QUAKE_KIND) for i in range(QUAKE_N)]
    check('T: v16: the quake: kind %d at the release then every %d frames, %d in all (to %d frames after), nothing after '
          '(80 frames on, in Fall / landed): %s' % (QUAKE_KIND, QUAKE_EVERY, QUAKE_N, QUAKE_EVERY * (QUAKE_N - 1), q),
          q == wantq)
    check('T: v16: the rumble 0x12 with each quake', rb == [(t, RUMBLE) for t, _k in wantq], str(rb))
    check('T: HIGH: no drift (X slows)', all(abs(th[i + 1]['vx']) <= abs(th[i]['vx']) + 1e-6 for i in range(len(th) - 1)))
    # LOW: lands mid-throw, before the release
    s, tr = catch_at(c, 3, floor=0.0)
    s.y, s.vy = 6.0, -2.0                           # caught low (the sim has no punch dive: put him there)
    tt = run(s, 120, until=lambda s, r: r['st'] != 0x15f)
    th = [r for r in tt if r['st'] == 0x15f]
    land = first(th, lambda r: r['sit'] == 0)
    rel = first(th, lambda r: r['mf'] >= RELEASE)
    check('T: LOW: lands mid-throw before the release (frame %s, release %s)' % (land, rel),
          land is not None and rel is not None and land < rel)
    check('T: LOW: no status change at the landing: 0x15F through the release to the motion\'s end (v16\'s length)',
          [hex(x) for x in sorted(set(r['st'] for r in tt[:-1]))] == ['0x15f'] and abs(len(th) - want) <= 1,
          '%d frames' % len(th))
    check('T: LOW: the quake at the release on the ground too', [kd for _t, kd in s.quakes][:1] == [QUAKE_KIND])
    R = first(th, lambda r: r['ph'] == 0xFFFFFFFE)       # the MSC's release frame (gm_ss_ph -2, the quake)
    check('T: v24: LOW: the guard point on from the catch through the release frame (throw frame %s), off from the frame '
          'after (he can act)' % R, R is not None and all(r['guard'] for r in th[:R + 1]) and
          not any(r['guard'] for r in th[R + 1:]), 'on %s' % [i for i, r in enumerate(th) if r['guard']][-3:])
    check('T: LOW: the ground\'s kinetics after the landing (MOTION 0xF, correction 2), Wait at the end',
          s.kin == 0xf and s.corr == 0x2 and s.asked[-1] == 0x0, 'kin 0x%x corr %d end 0x%x' % (s.kin, s.corr,
                                                                                                   s.asked[-1]))
    # EDGE: lands, then the ground goes mid-throw
    s, tr = catch_at(c, 3, floor=0.0)
    s.y, s.vy = 4.0, -2.0
    tt = run(s, 12)
    landed = any(r['sit'] == 0 for r in tt)
    s.floor, s.sit = -1e9, 2                         # walked off: the platform's edge
    tt += run(s, 120, until=lambda s, r: r['st'] != 0x15f)
    th = [r for r in tt if r['st'] == 0x15f]
    check('T: EDGE: landed, then off the edge: still 0x15F to the motion\'s end, Fall (v16) after',
          landed and abs(len(th) - want) <= 1 and tt[-1]['st'] == 0xE, '%d frames, end 0x%x' % (len(th), tt[-1]['st']))
    check('T: EDGE: the air kinetics back (correction 5, gentle gravity)', s.corr == 0x5 or tt[-1]['st'] == 0xE)
    # interrupted: a hit on him / a KO mid-throw
    for label, st in (('a hit (Damage 0x45)', 0x45), ('a KO (Dead 0xB1)', 0xB1)):
        s, tr = catch_at(c, 3)
        run(s, 8)
        s.catch = []
        s.jostle = []
        s.shift(st)
        check('T: interrupted by %s: the catch let go (0x2711), pushing back on' % label,
              [o for _t, o in s.catch] == [0x2711] and any(a[:2] == (0, 0x50000000) for _t, a in s.jostle),
              str(s.catch))
        run(s, 150)
        check('T: interrupted by %s before the release: no release quake (kind 7) at all' % label,
              not [k for _t, k in s.quakes if k == QUAKE_KIND], str(s.quakes))
    # v16: interrupted after the release: a KO stops the re-issues at once; a hit lets them finish (5 in all, then none)
    for label, st, n_want in (('a KO (Dead 0xB1)', 0xB1, 1), ('a hit (Damage 0x45)', 0x45, QUAKE_N),
                              ('respawning (Rebirth 0xB2)', 0xB2, 1)):
        s, tr = catch_at(c, 3)
        run(s, 200, until=lambda s, r: s.quakes)
        run(s, 3)
        s.shift(st)
        run(s, 120)
        q7 = [x for x in s.quakes if x[1] == QUAKE_KIND]
        check('T: v16: %s after the release: %d release quake(s) in all, none after (%s)' % (label, n_want, s.quakes),
              len(q7) == n_want)


def low_catch(c):
    """the LOW throw (caught low: lands before the release), to its release frame (the frame the MSC sets the release
    phase, gm_ss_ph -2): (sim, the throw's records)"""
    s, tr = catch_at(c, 3, floor=0.0)
    s.y, s.vy = 6.0, -2.0
    th = run(s, 120, until=lambda s, r: s.G('gm_ss_ph') & 0xFFFFFFFF == 0xFFFFFFFE)
    return s, th


# (name, input (the command bits / the held buttons func_39 reads), the status Wait's check (func_39) asks for:
# reference/msc-note-sheet/Actions_Fighters.csv)
ACTIONS = [('jab (A)', dict(cmd=0x1, buttons=1, stick=(0.0, 0.0)), 0x25),
           ('forward tilt', dict(cmd=0x2, buttons=1, stick=(0.5, 0.0)), 0x28),
           ('up tilt', dict(cmd=0x4, buttons=1, stick=(0.0, 0.5)), 0x29),
           ('down tilt', dict(cmd=0x8, buttons=1, stick=(0.0, -0.5)), 0x2A),
           ('forward smash', dict(cmd=0x10, buttons=1, stick=(1.0, 0.0)), 0x2B),
           ('up smash', dict(cmd=0x20, buttons=1, stick=(0.0, 1.0)), 0x31),
           ('down smash', dict(cmd=0x40, buttons=1, stick=(0.0, -1.0)), 0x2E),
           ('neutral special', dict(cmd=0x1000), 0x152), ('side special', dict(cmd=0x2000, stick=(1.0, 0.0)), 0x153),
           ('up special', dict(cmd=0x4000), 0x154), ('down special', dict(cmd=0x8000), 0x155),
           ('jump (button)', dict(cmd=0x200000, held=('jump',)), 0xA), ('shield', dict(cmd=0x400000, held=(0x3,)), 0x1B),
           ('grab', dict(cmd=0x20000000), 0x35), ('dash', dict(cmd=0x20000, stick=(1.0, 0.0)), 0x3),
           ('walk', dict(stick=(0.4, 0.0)), 0x1)]


def act_checks(c):
    """v24: act out of the throw on the ground from the frame after the release"""
    s, th = low_catch(c)
    rel = len(th)
    check('A: LOW: on the ground at the release (%d frames after the catch, motion %.2f)' % (rel, th[-1]['mf']),
          th[-1]['sit'] == 0 and th[-1]['st'] == 0x15f)
    for name, inp, want in ACTIONS:
        # pressed on the release frame itself: nothing (the throw goes on)
        s, th = low_catch(c)
        n = len(s.asked)
        # pressed on the frame before the release frame (the slam): nothing
        s4, _t = catch_at(c, 3, floor=0.0)
        s4.y, s4.vy = 6.0, -2.0
        run(s4, len(th) - 1)
        n4 = len(s4.asked)
        s4.step(**inp)
        early = s4.asked[n4:]
        s.step(**inp)
        got = s.asked[n:]
        check('A: %-16s on the frame after the release -> 0x%x (got %s); pressed on the release frame: nothing (%s)'
              % (name, want, [hex(x) for x in got], [hex(x) for x in early]),
              got[:1] == [want] and early == [])
    # nothing pressed: the throw to its end (actionable), then Wait (the length as v17's)
    s, th = low_catch(c)
    n = len(s.asked)
    tt = run(s, 60, until=lambda s, r: r['st'] != 0x15f)
    check('A: nothing pressed: the throw plays to its end (%d frames in all, v17: 87), then Wait' % (len(th) + len(tt) - 1),
          s.asked[n:][:1] == [0x0] and len(th) + len(tt) - 1 == 87, str([hex(x) for x in s.asked[n:]]))
    # held from before the release (mashing): out the first frame it can be
    s, tr = catch_at(c, 3, floor=0.0)
    s.y, s.vy = 6.0, -2.0
    n = len(s.asked)
    k = 0
    while len(s.asked) == n and k < 120:
        s.step(cmd=0x1000)
        k += 1
    check('A: the neutral special held through the throw: out on the frame after the release (%d frames after the '
          'catch; the release %d)' % (k, rel), k == rel + 1 and s.asked[n:][:1] == [0x152],
          str([hex(x) for x in s.asked[n:]]))
    # the release's hit / quake come first: the quake started on the release frame, the catch let go only at the end
    s, th = low_catch(c)
    q0 = [k for _t, k in s.quakes]
    catch0 = [o for _t, o in s.catch]
    s.step(cmd=0x1000)
    check('A: the release (quake kind 7, rumble 0x12) on the release frame, before he acts; the catch let go (0x2711) '
          'only at the throw\'s end, after the release frame (Throw_Applier, the game script\'s, at the same motion '
          'frame: the victim thrown)', q0[:1] == [QUAKE_KIND] and 0x2711 not in catch0 and
          [o for _t, o in s.catch][-1:] == [0x2711], '%s / %s' % (q0, s.catch))
    run(s, 70)
    q7 = [x for x in s.quakes if x[1] == QUAKE_KIND]
    check('A: acting out of it keeps the release quake\'s re-issues (%d in all)' % QUAKE_N, len(q7) == QUAKE_N, str(q7))
    # in the air the throw is unchanged: an input after the release does nothing, Fall at its end
    s, tr = catch_at(c, 3)
    s.vy = -7.477
    th = run(s, 120, until=lambda s, r: s.G('gm_ss_ph') & 0xFFFFFFFF == 0xFFFFFFFE)
    acted = []
    for name, inp in (('neutral special', dict(cmd=0x1000)), ('A', dict(buttons=1)), ('jump', dict(cmd=0x200000))):
        n = len(s.asked)
        s.step(**inp)
        acted += s.asked[n:]
    tt = run(s, 60, until=lambda s, r: r['st'] != 0x15f)
    check('A: in the air (HIGH): inputs after the release do nothing; the throw to its end (87), then Fall (0xE)',
          acted == [] and len(th) + 3 + len(tt) - 1 == 87 and tt[-1]['st'] == 0xE,
          '%s, %d frames, end 0x%x' % ([hex(x) for x in acted], len(th) + 3 + len(tt) - 1, tt[-1]['st']))
    # v24: a hit on the guard point in the hold (the cave's flag / floats): no hitstop, the throw goes on, its timing kept
    def held(air):
        if air:
            s, _tr = catch_at(c, 3)
            s.vy = -7.477
        else:
            s, _tr = catch_at(c, 3, floor=0.0)
            s.y, s.vy = 6.0, -2.0
        return s
    for label, air in (('ground (LOW)', False), ('air (HIGH)', True)):
        s = held(air)
        ref = len(run(s, 120, until=lambda s, r: s.G('gm_ss_ph') & 0xFFFFFFFF == 0xFFFFFFFE))
        s = held(air)
        tt = run(s, 20)
        s.flags.add(0x21000010)
        s.floats[0x1000006], s.floats[0x1000007] = 20.0, 1.5
        tt += run(s, 1)
        s.flags.add(0x21000010)                     # and one in the pause / slam
        tt += run(s, 25)
        rest = run(s, 120, until=lambda s, r: s.G('gm_ss_ph') & 0xFFFFFFFF == 0xFFFFFFFE)
        k = len(tt) + len(rest)
        check('A: %s: guard hits in the hold (20 %%, x1.5; one in the wind-up, one later): no hitstop, the flag cleared, '
              'still the throw with the guard point on, the release on its frame (%d)' % (label, k),
              not s.stops and 0x21000010 not in s.flags and all(r['st'] == 0x15f and r['guard'] for r in tt + rest)
              and k == ref, '%s, release %d (no hit: %d)' % (s.stops, k, ref))


def whiff_checks(c):
    s = start(c, air=True, height=300.0, floor=-1e9)
    tt = run(s, 200, until=lambda s, r: r['st'] in (0x10, 0xE))
    check('W: no catch: the punch to its end -> Fall (0xE; v16: not FallSpecial 0x10)', tt[-1]['st'] == 0xE)
    # v16: from that Fall he can act (Fall's own loop: a jump with a jump left, an aerial, a special, an air dodge)
    for label, kw in (('a jump (the jump button)', dict(cmd=0x200000, held=('jump',))), ('an aerial (A)', dict(cmd=0x1)),
                      ('side special again', dict(cmd=0x2000)), ('up special', dict(cmd=0x4000)),
                      ('an air dodge', dict(cmd=0x400000))):
        s2 = start(c, air=True, height=300.0, floor=-1e9)
        run(s2, 200, until=lambda s, r: r['st'] == 0xE)
        r2 = run(s2, 2, **kw)
        got = [r['st'] for r in r2]
        check('W: v16: out of that Fall %s comes out: %s' % (label, [hex(x) for x in got]),
              any(x not in (0xE, 0x10) for x in got))
    check('W: no catch hold, no link event', not s.catch and not s.links)
    s = start(c, air=True, height=40.0, floor=0.0)
    run(s, 120, until=lambda s, r: r['st'] == 0x160)
    s.y, s.vy = 8.0, -7.477                         # the punch's dive (its game script), near the floor
    tt = run(s, 200, until=lambda s, r: r['st'] in (0x161, 0x10, 0x19))
    check('W: landing mid-punch -> 0x161 (the custom\'s landing)', tt[-1]['st'] in (0x161, 0x19),
          'end 0x%x' % tt[-1]['st'])


def shapes_checks(pac, vbn):
    import omo
    import gigamac_guard_cave as G
    bones = omo.vbn_read(vbn)
    table0 = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 21, 22, 17, 18, 19, 20, 24, 23, 25)
    o = omo.Omo(dict(omo.pac_read(pac))['FitLittlemacBodyMainD01SpecialAirSBlow.omo'])

    def pt(m, p):
        return tuple(sum(m[i][j] * (p[j] if j < 3 else 1.0) for j in range(4)) for i in range(3))

    def seg_dist(p, a, b):
        ab = [b[i] - a[i] for i in range(3)]
        ap = [p[i] - a[i] for i in range(3)]
        L = sum(x * x for x in ab)
        t = 0.0 if L == 0 else max(0.0, min(1.0, sum(ab[i] * ap[i] for i in range(3)) / L))
        q = [a[i] + ab[i] * t for i in range(3)]
        return math.sqrt(sum((p[i] - q[i]) ** 2 for i in range(3)))

    def inside(W, p, which):
        out = []
        for k in which:
            sh = G.SHAPES[k]
            m = W[bones[table0[sh['joint']]][0]]
            out.append(seg_dist(p, pt(m, sh['p1']), pt(m, sh['p2'])) <= sh['radius'])
        return any(out)

    bad = {}
    for fr in range(0, 12):
        W = omo.world(o, bones, fr)
        P = {n: pt(W[n], (0, 0, 0)) for n in ('LShoulderJ', 'LArmJ', 'LHandN', 'RShoulderJ', 'RArmJ', 'RHandN',
                                               'BustN', 'HipN', 'WaistN')}
        fist = pt(W['LHandN'], (3.83, 0, 0))
        mid = lambda a, b: tuple((P[a][i] + P[b][i]) / 2 for i in range(3))   # noqa: E731
        tests = [('the fist', fist, (2,), True), ('the forearm', mid('LArmJ', 'LHandN'), (2,), True),
                 ('the upper arm', mid('LShoulderJ', 'LArmJ'), (1,), True),
                 ('the chest\'s front', (P['BustN'][0], P['BustN'][1], P['BustN'][2] + 2.5), (0,), True),
                 ('a projectile at chest height in front', (0.0, 8.0, 6.5), (0,), True),
                 ('the back arm (RArmJ)', P['RArmJ'], (0, 1, 2), False),
                 ('the back hand (RHandN)', P['RHandN'], (0, 1, 2), False),
                 ('his back (BustN - 3 z)', (P['BustN'][0], P['BustN'][1], P['BustN'][2] - 3.0), (0, 1, 2), False),
                 ('his hips\' back (HipN - 2 z)', (P['HipN'][0], P['HipN'][1], P['HipN'][2] - 2.0), (0, 1, 2), False)]
        for name, p, which, want in tests:
            if inside(W, p, which) != want:
                bad.setdefault(name, []).append(fr)
    for name, want in (('the fist', True), ('the forearm', True), ('the upper arm', True), ('the chest\'s front', True),
                       ('a projectile at chest height in front', True), ('the back arm (RArmJ)', False),
                       ('the back hand (RHandN)', False), ('his back (BustN - 3 z)', False),
                       ('his hips\' back (HipN - 2 z)', False)):
        check('shapes: %s %s on punch frames 0 - 11' % (name, 'inside' if want else 'outside every shape'),
              name not in bad, 'frames %s' % bad.get(name))


def main():
    global MSC
    a = [x for x in sys.argv[1:]]
    pac = vbn = None
    if '--pac' in a:
        i = a.index('--pac')
        pac = a[i + 1]
        del a[i:i + 2]
    if '--vbn' in a:
        i = a.index('--vbn')
        vbn = a[i + 1]
        del a[i:i + 2]
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    MSC = a[0]
    c = a[1] if len(a) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    jump_checks(c)
    guard_checks(c)
    print('     the apex (jump frame: the first he doesn\'t rise, the guard point on from): ground %s, air %s; the '
          'punch: no input 48, an early input 27' % (APEX['ground'], APEX['air']))
    catch_checks(c)
    throw_checks(c)
    act_checks(c)
    whiff_checks(c)
    if pac and vbn:
        shapes_checks(pac, vbn)
    import re
    src = open(c).read()
    body = {}
    for fn in ('func_2283', 'func_2292', 'func_2296', 'gm_ss_throw_loop'):
        m = re.search(r'\n[a-z]+ %s\(\)\n\{(.*?)\n\}' % fn, src, re.S)
        body[fn] = m.group(1) if m else ''
    check('v16: no side special status goes to FallSpecial (no func_16(0x10) in the leap / punch / landing / throw '
          'loops)', all(b and 'func_16(0x10' not in b for b in body.values()), str({k: bool(v) for k, v in body.items()}))
    if THROWN:
        print('     the throw (from its first frame): the release on game frame %d (v16: 72, v15: %d), %d frames in all '
              '(v16: 107, v15: %d)' % (THROWN['release'], THROWN['old'][0], THROWN['len'], THROWN['old'][1]))
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
