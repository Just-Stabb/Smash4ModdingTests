#!/usr/bin/env python3
"""Giga Mac's dash build-up (v6, uncapped on the ground from v7; fighters/gigamac/README.md "Dash build-up") in his compiled MSC, run frame by
frame with the air-run test's simulator (tools/gigamac_airrun_msc_test.py: the game's status flow in the MSC
interpreter, the modules mocked):

  python3 tools/gigamac_dash_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c]

Checked: the speed curve of a standing dash through Dash into Run (start, the same acceleration every frame, no
cap), the kinetic set-up (type 0x6, energy 3's limit lifted, energy 2 at 0), Run's animation rate, the resets (a
dash-dance re-dash, TurnDash, TurnRun, RunBrake, an attack), the dash exit multiplier, running off a ledge with
the speed and still accelerating, and landing back into Run keeping it.

Mocked (the exe's, not the MSC's): the kinetics (energy 3's X is the speed, no friction; no ground cap: the game's
ground cap 0x2000289 = 17 is lifted for kind 0x49 by v7's executable, tools/gigamac_ground_cap_cave.py; the air cap
0x200028A = 100 is printed, not applied), the frame Dash's run window (group 0x1e00000a) opens
(DASH_WINDOW below), the Run motion's translation (RUN_TRANS a frame: rate 1.0 at 2.8, his run_speed_max) and the
common params set in Dash() below. Each check prints ok / FAIL; exit 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402
import rolloff_hold_test as rh  # noqa: E402

f2i, i2f = rh.f2i, rh.i2f
check, FAILS = ar.check, ar.FAILS
START, ACC, CAP17, AIRCAP = 0.18, 0.03, 17.0, 100.0
DASH_WINDOW = 12                 # mock: Dash's Run transition group opens after this many frames
RUN_TRANS = 2.8                  # mock: the Run motion's translation a frame (rate 1.0 at 2.8)
FWD, NEUTRAL, BACK = (1.0, 0.0), (0.0, 0.0), (-1.0, 0.0)


class Dash(ar.Sim):
    def __init__(self, path, cpath, floor=-1e9):
        ar.Sim.__init__(self, path, cpath, floor=floor)
        self.floats.update({0x200000e: 0.625, 0x2000014: -0.375, 0x200000d: 0.67, 0x2000019: 5.0,
                            0x2000001: 0.18, 0x2000011: 0.25, 0x2000289: CAP17})
        self.dash_frames = 0
        self.e2x = None

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x13 and op == 0 and a[1] == 0x12:                     # the Run motion's whole translation
            return f2i(RUN_TRANS * ar.LEN[0x12])
        if sid == 0x1B and op == 0:                                       # GroundModuleF(0): flat ground
            return f2i(1.0)
        if sid == 0x10 and op == 0x11 and a[1] == 2:
            self.e2x = i2f(a[2])
        return ar.Sim.sys(self, sid, a)

    def shift(self, new):
        old = self.G('global4')
        ex = self.reg.get((6, old))                                       # the status's exit (func_745 for Dash)
        if ex is not None:
            self.gset('global6', new)
            self.vm.call(ex)
        ar.Sim.shift(self, new)
        if new == 0x3:
            self.dash_frames = 0

    def step(self, **kw):
        if self.G('global4') == 0x3:
            self.dash_frames += 1
            if self.dash_frames <= DASH_WINDOW:
                self.groups_off.add(0x1e00000a)
            else:
                self.groups_off.discard(0x1e00000a)
        return ar.Sim.step(self, **kw)


def new(c, floor=-1e9):
    return Dash(MSC, c, floor=floor)


def dash(c, n, floor=-1e9, stick=FWD):
    """from Wait: Dash, then n frames with the stick held"""
    s = new(c, floor)
    s.shift(0x0)
    s.shift(0x3)
    tr = [s.step(stick=stick) for _ in range(n)]
    return s, tr


def main():
    global MSC
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    MSC = sys.argv[1]
    c = sys.argv[2] if len(sys.argv) == 3 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    ar.MSC = MSC

    # ---- 1: a standing dash: the curve
    s, tr = dash(c, 1200)
    sts = [r['st'] for r in tr]
    k_run = sts.index(0x4) if 0x4 in sts else None
    check('1: Dash -> Run with the stick held (Run from frame %s)' % (k_run + 1 if k_run is not None else '-'),
          k_run is not None and all(v == 0x3 for v in sts[:k_run]) and all(v == 0x4 for v in sts[k_run:]))
    want = [START + ACC * i for i in range(len(tr))]
    bad = [i for i, r in enumerate(tr) if abs(r['vx'] - want[i]) > 1e-3]
    check('1: speed a frame = %.2f + %.2f x (frame - 1), through Dash and into Run, no cap (1200 frames)' % (START, ACC),
          not bad, 'first off at frame %s: %.4f / %.4f' % ((bad[0] + 1, tr[bad[0]]['vx'], want[bad[0]]) if bad else
                                                             (0, 0, 0)))
    check('1: the first frame is well under his walk (0.6275)', tr[0]['vx'] < 0.3, '%.3f' % tr[0]['vx'])
    check('1: kinetic type 0x6 in Dash and Run', s.kin == 0x6, '0x%x' % s.kin)
    lifts = [cl for cl in s.calls if cl[0] == 0x10 and cl[1][:2] == (0x15, 3)]
    check('1: energy 3\'s limit lifted every frame (KineticModule(0x15, 3, -1, -1))',
          len(lifts) >= 1200 and all(i2f(cl[1][2]) == -1.0 for cl in lifts), '%d calls' % len(lifts))
    check('1: energy 2 (the game\'s dash speed) held at X 0', s.e2x == 0.0, str(s.e2x))
    print('     speed a frame (frame: speed):')
    for fr in (1, 10, 28, 60, 88, 120, 180, 240, 300, 420, 561, 600, 900, 1200):
        v = tr[fr - 1]['vx']
        print('       %4d (%5.2f s): %6.3f%s' % (fr, fr / 60.0, v, '   (v6: the game\'s ground cap held him at 17; v7: '
                                                                    'none for kind 0x49)' if v > CAP17 else ''))
    d = [0.0]
    for r in tr:
        d.append(d[-1] + r['vx'])
    print('     distance covered: 1 s %.0f, 3 s %.0f, 5 s %.0f, 10 s %.0f, 15 s %.0f, 20 s %.0f units' % (
        d[60], d[180], d[300], d[600], d[900], d[1200]))
    rate = s.rate
    v600 = tr[-1]['vx']
    check('1: Run\'s animation rate follows the speed (speed / its translation a frame), at most 5x (0x2000019)',
          abs(rate - 5.0) < 1e-4, 'rate %.3f at speed %.2f' % (rate, v600))
    s2, tr2 = dash(c, 60)
    check('1: Run\'s animation rate at 1 s (speed %.2f): %.3f' % (tr2[-1]['vx'], s2.rate),
          abs(s2.rate - (tr2[-1]['vx'] - ACC) / RUN_TRANS) < 0.02 or abs(s2.rate - tr2[-1]['vx'] / RUN_TRANS) < 0.02)

    # ---- 2: dash-dance re-dash / TurnDash: starts slow again
    s, tr = dash(c, 8)
    v8 = tr[-1]['vx']
    s.step(stick=BACK, cmd=0x20000)                       # the re-dash command (the turn-dash flick)
    tr = [s.step(stick=BACK) for _ in range(3)]
    check('2: a dash-dance re-dash (Dash -> Dash) starts slow again (%.2f -> %.2f)' % (v8, abs(tr[0]['vx'])),
          s.status_log[-1] == 0x3 and abs(abs(tr[0]['vx']) - START) < 1e-3 and
          abs(abs(tr[1]['vx']) - (START + ACC)) < 1e-3, str([hex(v) for v in s.status_log[-3:]]))
    s, tr = dash(c, 8)
    s.shift(0x7)                                          # TurnDash (the exe's turn), then Dash again
    s.step(stick=BACK)
    s.shift(0x3)
    tr = [s.step(stick=BACK) for _ in range(2)]
    check('2: Dash -> TurnDash -> Dash: the new dash starts slow', abs(abs(tr[0]['vx']) - START) < 1e-3)
    s, tr = dash(c, 8)
    s.shift(0x7)
    s.step(stick=FWD)
    s.shift(0x4)
    tr = [s.step(stick=FWD) for _ in range(2)]
    check('2: TurnDash -> Run: starts slow (only Dash -> Run carries the speed)', abs(abs(tr[0]['vx']) - START) < 1e-3)

    # ---- 3: a run's turn / brake / attack ends the build-up
    for name, mid in (('TurnRun (a turn)', 0x8), ('RunBrake (stopping)', 0x5), ('a dash attack', 0x27),
                      ('a jump squat', 0xA), ('shield (GuardOn)', 0x1B)):
        s, tr = dash(c, 120)
        v = tr[-1]['vx']
        s.shift(mid)
        s.step(stick=NEUTRAL)
        s.shift(0x4 if mid in (0x8, 0x5) else 0x3)
        tr = [s.step(stick=FWD) for _ in range(3)]
        check('3: run at %.2f, %s, then %s: starts slow again' % (v, name, 'Run' if mid in (0x8, 0x5) else 'Dash'),
              abs(abs(tr[0]['vx']) - START) < 1e-3 and abs(abs(tr[2]['vx']) - (START + 2 * ACC)) < 1e-3,
              '%.3f' % tr[0]['vx'])

    # ---- 4: Dash's exit: the game's dash exit multiplier (0.67) / the zeroing, on the build-up's speed
    s, tr = dash(c, 6)
    v = tr[-1]['vx']
    s.shift(0x0)
    check('4: Dash -> Wait: the speed x the dash exit multiplier 0.67 (as the game does to energy 2)',
          abs(s.vx - v * 0.67) < 1e-4, '%.3f -> %.3f' % (v, s.vx))
    s, tr = dash(c, 6)
    s.shift(0x2B)
    check('4: Dash -> forward smash: X 0 (as the game does to energy 2)', s.vx == 0.0, '%.3f' % s.vx)
    s, tr = dash(c, 6)
    v = tr[-1]['vx']
    s.shift(0x27)
    check('4: Dash -> dash attack: the speed kept (as the game)', abs(s.vx - v) < 1e-6)

    # ---- 5: off a ledge: the speed carried, still accelerating; moves keep it
    for secs in (1, 3):
        s, tr = dash(c, 60 * secs)
        s.sit = 2
        tr = [s.step(stick=FWD) for _ in range(61)]
        v_leave = tr[0]['vx']
        fall = [r for r in tr if r['st'] == 0xE]
        check('5: run %d s, off a ledge (stick forward): the air run carries the speed (%.2f) and keeps adding %.2f '
              'a frame' % (secs, v_leave, ACC),
              s.G('gm_ar_on') == 1 and len(fall) >= 59 and all(abs(b['vx'] - a['vx'] - ACC) < 1e-4
                                                              for a, b in zip(fall, fall[1:])),
              '%.3f -> %.3f over %d Fall frames' % (fall[0]['vx'], fall[-1]['vx'], len(fall)))
    s, tr = dash(c, 60)
    s.sit = 2
    tr = [s.step(stick=FWD) for _ in range(20)]
    vx = tr[-1]['vx']
    s.step(buttons=1, stick=(0.0, 0.8))                   # up tilt out of the air run
    mv = [s.step(stick=FWD) for _ in range(20)]
    check('5: a move out of the air run (up tilt) keeps the speed it started with, no acceleration',
          all(r['st'] == 0x29 for r in mv) and all(abs(r['vx'] - mv[0]['vx']) < 1e-6 for r in mv) and
          abs(mv[0]['vx'] - vx) < ACC + 1e-4, '%.3f, %.3f' % (vx, mv[-1]['vx']))
    s, tr = dash(c, 20)
    s.sit = 2
    s.step(stick=NEUTRAL)
    check('5: off a ledge without the stick forward: no air run (plain Fall)', s.G('gm_ar_on') == 0)

    # ---- 6: landing back into Run keeps the speed and the build-up
    s, tr = dash(c, 90, floor=-15.0)
    s.sit = 2
    tr = [s.step(stick=FWD) for _ in range(120)]
    k = next((i for i, r in enumerate(tr) if r['st'] == 0x4 and i and tr[i - 1]['st'] == 0xE), None)
    if k is None:
        check('6: landing into Run', False, str([hex(v) for v in s.status_log[-4:]]))
    else:
        run = tr[k:]
        check('6: the air run lands into Run with the speed (%.2f before, %.2f after) and keeps adding %.2f a frame' % (
            tr[k - 1]['vx'], run[1]['vx'], ACC),
            abs(run[1]['vx'] - tr[k - 1]['vx']) < 2 * ACC + 1e-4 and all(abs(b['vx'] - a['vx'] - ACC) < 1e-4
                                                                      for a, b in zip(run[1:], run[2:])) and s.kin == 0x6,
            'kinetic 0x%x' % s.kin)
    s, tr = dash(c, 90)
    s.sit = 2
    s.step(stick=FWD)
    s.vy = 0
    s.sit = 0
    s.gset('gm_ar_on', 0)                                 # (a landing the air run didn't take: Landing, then Run)
    s.shift(0x16)
    s.step(stick=FWD)
    s.shift(0x4)
    tr = [s.step(stick=FWD) for _ in range(2)]
    check('6: Run after anything else (Landing) starts slow', abs(tr[0]['vx'] - START) < 1e-3, '%.3f' % tr[0]['vx'])

    # ---- 7: no ground cap (v7): off a ledge past 17 the air run carries the whole speed
    s, tr = dash(c, 600)
    v_ground = tr[-1]['vx']
    s.sit = 2
    tr = [s.step(stick=FWD) for _ in range(4)]
    fall = [r['vx'] for r in tr if r['st'] == 0xE]
    check('7: off a ledge at %.2f (past v6\'s 17): the air run starts from that whole speed, then + %.2f a frame (the '
          'game\'s air cap %g still applies in the exe)' % (v_ground, ACC, AIRCAP),
          fall and v_ground <= fall[0] <= v_ground + 3 * ACC + 1e-4 and fall[0] > CAP17 + 1,
          ', '.join('%.3f' % v for v in fall))

    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
