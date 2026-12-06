#!/usr/bin/env python3
"""Giga Mac's dash build-up (v6, uncapped on the ground from v7; fighters/gigamac/README.md "Dash build-up") in his compiled MSC, run frame by
frame with the air-run test's simulator (tools/gigamac_airrun_msc_test.py: the game's status flow in the MSC
interpreter, the modules mocked):

  python3 tools/gigamac_dash_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--v11 V11.mscsb V11.c]

Checked: the speed curve of a standing dash through Dash into Run (start, the same acceleration every frame, no
cap), the kinetic set-up (type 0x6, energy 3's limit lifted, energy 2 at 0), Run's animation rate, the resets (a
dash-dance re-dash, TurnDash, TurnRun, RunBrake, an attack), the dash exit multiplier, running off a ledge with
the speed and still accelerating, and landing back into Run keeping it.
v11: the build-up 0.03 -> 0.01 a frame (the speed table at 1 / 2 / 3 / 5 s, before / after; when he passes his walk);
the ledge run's X speed summed over the energies the game sums (energy 3 + energy 2, the air control, with the air's
friction and X cap: the air-run test's Sim.full) equal to the ground's on the frame he leaves and growing by the same
step; an aerial / the jump out of the air run keep that speed as the roll-off's momentum (compared with a roll-off's
carried speed in plain Fall, Hero's mechanism: the cap held off while the stick holds the way, air friction).
v12: sections 9 - 11 run with the exe's kinetic set-up as read (the air-run test's Sim.exe, RUN_TR there): the kinetic
type change turns the energies on / off, FALL gives the summed X to energy 2 and turns energy 0 (the motion's TransN) on,
his X is the sum of the energies that are on. 11: what Fall's air run sets (energy 3 on, 2 and 0 off; Fall's main
after the type's set-up), the X after a short dash, the end of the air run (the X handed to energy 2); with --v11, v11's
mscsb in the same model: the fixed Run-motion speed the user saw (RUN_TR a frame whatever the dash or the stick).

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
START, ACC, CAP17, AIRCAP = 0.18, 0.01, 17.0, 100.0   # v11: ACC 0.03 -> 0.01
ACC_V10 = 0.03
WALK_AVG = 0.6633                # his walk's average speed (v8: a step 46.43 in 50 + 20 frames)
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
    argv = sys.argv[1:]
    v11 = None
    if '--v11' in argv:
        k = argv.index('--v11')
        v11 = argv[k + 1:k + 3]
        argv = argv[:k] + argv[k + 3:]
    if len(argv) not in (1, 2):
        sys.exit(__doc__)
    MSC = argv[0]
    c = argv[1] if len(argv) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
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
    check('1: the first frame is well under his walk (0.6633)', tr[0]['vx'] < 0.3, '%.3f' % tr[0]['vx'])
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
          abs(rate - min(5.0, (v600 - ACC) / RUN_TRANS)) < 0.01 or abs(rate - min(5.0, v600 / RUN_TRANS)) < 0.01,
          'rate %.3f at speed %.2f' % (rate, v600))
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
          abs(mv[0]['vx'] - vx) < 2 * ACC + 1e-4, '%.3f, %.3f' % (vx, mv[-1]['vx']))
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
    s, tr = dash(c, 1700)
    v_ground = tr[-1]['vx']
    s.sit = 2
    tr = [s.step(stick=FWD) for _ in range(4)]
    fall = [r['vx'] for r in tr if r['st'] == 0xE]
    check('7: off a ledge at %.2f (past v6\'s 17): the air run starts from that whole speed, then + %.2f a frame (the '
          'game\'s air cap %g still applies in the exe)' % (v_ground, ACC, AIRCAP),
          fall and v_ground <= fall[0] <= v_ground + 3 * ACC + 1e-4 and fall[0] > CAP17,
          ', '.join('%.3f' % v for v in fall))

    v11_checks(c)
    v12_checks(c, v11)
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


def full(c, floor=-1e9, msc=None):
    s = Dash(msc or MSC, c, floor=floor)
    s.full, s.e2x, s.exe = True, 0.0, True       # v12: the exe's kinetic set-up (ar.RUN_TR)
    s.e3_on, s.e2_on = True, False
    return s


def v11_checks(c):
    # ---- 8: the build-up's speed table, v10 (0.03) / v11 (0.01): the speed on the frame (n: frames since the dash)
    print('     the build-up (speed a frame = %.2f + accel x (frame - 1)): v10 accel %.2f | v11 %.2f' % (START, ACC_V10, ACC))
    s, tr = dash(c, 301)
    for secs in (1, 2, 3, 5):
        n = 60 * secs
        print('       %d s (frame %d): v10 %.2f | v11 %.2f' % (secs, n, START + ACC_V10 * (n - 1), tr[n - 1]['vx']))
    k_old = next(i for i in range(1, 400) if START + ACC_V10 * (i - 1) > WALK_AVG)
    k_new = next(i for i, r in enumerate(tr) if r['vx'] > WALK_AVG) + 1
    print('       past his walk\'s average %.4f: v10 frame %d (%.2f s) | v11 frame %d (%.2f s)' % (
        WALK_AVG, k_old, k_old / 60.0, k_new, k_new / 60.0))
    check('8: v11\'s build-up: %.2f a frame from %.2f (frame 60: %.2f, frame 300: %.2f)' % (
        ACC, START, START + ACC * 59, START + ACC * 299),
        abs(tr[59]['vx'] - (START + ACC * 59)) < 1e-3 and abs(tr[299]['vx'] - (START + ACC * 299)) < 1e-3)

    # ---- 9: off a ledge: the X speed summed over the energies, the ground's and the air run's
    print('     the ledge run (stick forward): his X a frame summed over the energies that are on (0: the motion, 2: the '
          'air control, 3), the last 3 ground frames | the first 6 air frames')
    for secs in (0.5, 1, 3, 5):
        s = full(c)
        s.shift(0x0)
        s.shift(0x3)
        g = [s.step(stick=FWD) for _ in range(int(60 * secs))]
        s.sit = 2
        a = [s.step(stick=FWD) for _ in range(40)]
        tx = [r['tx'] for r in g[-3:] + a]
        steps = [round(y - x, 4) for x, y in zip(tx, tx[1:])]
        print('       run %.1f s: %s | %s   (energy 2 in the air: %s)' % (
            secs, ' '.join('%.2f' % v for v in tx[:3]), ' '.join('%.2f' % v for v in tx[3:9]),
            ' '.join('%.2f' % r['e2'] for r in a[1:7])))
        check('9: run %.1f s off a ledge: the air run\'s X (all energies) goes on from the ground\'s, + %.2f every frame '
              '(no drift on top, no skipped step) for 40 air frames' % (secs, ACC),
              all(abs(d - ACC) < 1e-4 for d in steps) and s.G('gm_ar_on') == 1, str(steps[:8]))

    # ---- 10: the jump / an aerial out of the air run: the roll-off's momentum
    def air_run(secs, air):
        s = full(c)
        s.shift(0x0)
        s.shift(0x3)
        for _ in range(int(60 * secs)):
            s.step(stick=FWD)
        s.sit = 2
        tr = [s.step(stick=FWD) for _ in range(air)]
        return s, tr

    def rolloff_ref(v, vy, stick, n, flags_from):
        # a roll-off's carried speed in plain Fall (Hero's: the roll's energy 3 X, which FALL's set-up gives to energy 2,
        # the cap off, the mark, the way he moves)
        r = full(c)
        r.shift(0x2)
        r.kinetic(0x6)
        r.sit, r.vy, r.vx, r.e2x = 2, vy, v, 0.0
        r.shift(0xE)
        r.flags.add(0x20000044)
        r.gset('global64', 1)
        r.gset('rolloff_dir', f2i(1.0))
        r.gset('rolloff_last_x', f2i(r.x))
        return [r.step(stick=stick) for _ in range(n)]

    for secs in (1, 3):
        s, tr = air_run(secs, 20)
        last = tr[-1]['tx']
        jt = [s.step(cmd=0x200000, stick=FWD, held=('jump',))] + [s.step(stick=FWD, held=('jump',)) for _ in range(40)]
        k = next((i for i, r in enumerate(jt) if r['st'] == 0xB), None)
        if k is None:
            check('10: run %d s, the jump out of the air run' % secs, False, str([hex(v) for v in s.status_log[-4:]]))
            continue
        jump = jt[k:]
        cv = i2f(s.G('gm_ar_cv'))
        ref = rolloff_ref(cv, 0.0, FWD, len(jump), None)
        print('       run %d s, 20 air frames, jump: X last air-run frame %.3f | JumpSquat %s | Jump %s ... | the '
              'roll-off reference %s ...' % (secs, last, ' '.join('%.3f' % r['tx'] for r in jt[:k]),
                                             ' '.join('%.3f' % r['tx'] for r in jump[:5]),
                                             ' '.join('%.3f' % r['tx'] for r in ref[:5])))
        check('10: run %d s: the jump keeps the air run\'s X (%.3f: the JumpSquat holds it, Jump\'s first frame starts '
              'from it), the cap off, the roll-off\'s mark (global64 1, rolloff_dir 1)' % (secs, last),
              abs(jt[0]['tx'] - last - ACC) < 1e-4 and all(abs(r['tx'] - jt[0]['tx'] - ACC) < 1e-4 for r in jt[1:k])
              and abs(jump[0]['tx'] - jt[k - 1]['tx']) < 1e-4 and 0x20000044 in s.flags and s.G('global64') == 1,
              '%.3f / %.3f / %.3f' % (last, jt[0]['tx'], jump[0]['tx']))
        check('10: run %d s: the jump\'s X frame by frame as a roll-off\'s carried speed (air friction %.3f, the stick\'s '
              'drift on top, %d frames)' % (secs, ar.AIR_BRAKE, len(jump)),
              all(abs(a['tx'] - b['tx']) < 1e-4 for a, b in zip(jump, ref)),
              str([(round(a['tx'], 3), round(b['tx'], 3)) for a, b in zip(jump, ref)][:6]))
        rel = [s.step(stick=NEUTRAL) for _ in range(3)]
        check('10: run %d s: letting go of the stick in the jump puts the cap back (rolloff_hold_update), as after a '
              'roll-off' % secs, 0x20000044 not in s.flags and s.G('global64') == 0 and abs(rel[-1]['vx']) <= ar.AIR_STABLE + 1e-6)
        # an aerial (A with the stick neutral)
        s, tr = air_run(secs, 20)
        last = tr[-1]['tx']
        at = [s.step(buttons=1, stick=NEUTRAL)] + [s.step(stick=NEUTRAL) for _ in range(10)]
        k = next((i for i, r in enumerate(at) if r['st'] == 0x34), None)
        ref = rolloff_ref(i2f(s.G('gm_ar_cv')), 0.0, NEUTRAL, 10, None)
        check('10: run %d s: an aerial out of the air run starts from its X (%.3f, the press frame + %.2f -> %s, as the '
              'moves out of it), then as a roll-off\'s carried speed; '
              'with the stick neutral the next frame puts the cap back, as a roll-off\'s (%s)' % (
                  secs, last, ACC, '%.3f' % at[k]['tx'] if k is not None else '-',
                  ' '.join('%.3f' % r['tx'] for r in at[k:k + 3]) if k is not None else '-'),
              k is not None and abs(at[0]['tx'] - (last + ACC)) < 1e-4 and abs(at[k]['tx'] - (last + 2 * ACC)) < 1e-4
              and all(abs(a['tx'] - b['tx']) < 1e-4 for a, b in zip(at[k:], ref)),
              'ref %s' % ' '.join('%.3f' % r['tx'] for r in ref[:3]))
    # the air dodge keeps it too (cap off: v11), the up special doesn't (its own movement; the air run ends)
    s, tr = air_run(3, 20)
    s.step(cmd=0x400000, stick=FWD)
    dg = [s.step(stick=FWD) for _ in range(5)]
    check('10: the air dodge out of the air run keeps its X with the cap off (%.3f)' % dg[0]['vx'],
          all(r['st'] == 0x22 for r in dg) and 0x20000044 in s.flags and dg[0]['vx'] > ar.AIR_STABLE)


def v12_checks(c, v11):
    # ---- 11: the ledge run's X in the exe's set-up (v12; the user on v11: "the ledge dash still moves at what seems to be
    # a set speed which is much faster than normal", "It keeps the same speed when I let go")
    def off(n_ground, msc=None, cc=None):
        s = full(cc or c, msc=msc)
        s.shift(0x0)
        s.shift(0x3)
        g = [s.step(stick=FWD) for _ in range(n_ground)]
        s.sit = 2
        return s, g

    s, g = off(10)
    a = [s.step(stick=FWD)]
    check('11: off a ledge Dash -> Fall (the status the air run is in: 0xE)', s.G('global4') == 0xE and
          s.G('gm_ar_on') == 1, hex(s.G('global4')))
    sets = [cl[1][:2] for cl in s.calls if cl[0] == 0x10]
    check('11: Fall\'s main ran after FALL\'s set-up (its kinetic 0x13): energy 3 on, energy 2 off at X 0, energy 0 (the '
          'Run motion\'s TransN) off at 0', s.kin == 0x13 and s.e3_on and not s.e2_on and s.e2x == 0.0
          and not s.e0_on and s.e0x == 0.0 and (0xb, 3) in sets and (0xc, 0) in sets and (0xc, 2) in sets,
          'kin 0x%x e0 %s e2 %s e3 %s' % (s.kin, s.e0_on, s.e2_on, s.e3_on))
    for n_ground in (5, 10, 30, 60, 180):
        s, g = off(n_ground)
        a = [s.step(stick=FWD) for _ in range(60)]
        tx = [r['tx'] for r in g[-2:] + a]
        steps = [round(y - x, 4) for x, y in zip(tx, tx[1:])]
        print('       dash %3d frames: ground %s | air %s ... frame 60 %.3f' % (
            n_ground, ' '.join('%.3f' % v for v in tx[:2]), ' '.join('%.3f' % v for v in tx[2:7]), tx[-1]))
        check('11: dash %d frames (ground speed %.2f): off the ledge his X goes on from it + %.2f a frame for 60 frames '
              '(energy 3 alone: energy 0 and 2 off)' % (n_ground, g[-1]['tx'], ACC),
              all(abs(d - ACC) < 1e-4 for d in steps) and all(r['e0'] == 0.0 and r['e2'] == 0.0 for r in a),
              str(steps[:6]))
    # letting go: the air run ends after gm_ar_letgo_grace() frames (v13: 8; v12: gm_ar_release(), 3), its X goes to energy
    # 2, the air's own friction
    s, g = off(30)
    a = [s.step(stick=FWD) for _ in range(10)]
    v_end = a[-1]['tx']
    rel = [s.step(stick=NEUTRAL) for _ in range(ar.GRACE + 9)]
    k = next((i for i, r in enumerate(rel) if r['on'] == 0), None)
    after = rel[k:] if k is not None else []
    print('       let go after 10 air frames (X %.3f): %s' % (v_end, ' '.join('%.3f' % r['tx'] for r in rel)))
    check('11: let go: the air run ends (Fall with his speed): X handed to energy 2 (energy 3 at 0, energies 0 / 2 on), then '
          'the air friction %.3f a frame, no jump in speed' % ar.AIR_BRAKE,
          k is not None and s.e2_on and s.e0_on and s.vx == 0.0 and all(r['e3'] == 0.0 for r in after)
          and all(abs(y['tx'] - x['tx'] + ar.AIR_BRAKE) < 1e-4 for x, y in zip(after, after[1:]))
          and abs(after[0]['tx'] - v_end) < (ar.GRACE + 1) * ACC + ar.AIR_BRAKE + 1e-4,
          'k %s' % k)
    if v11:
        print('     v11 (%s) in the same set-up:' % v11[0])
        for n_ground in (10, 60):
            s, g = off(n_ground, msc=v11[0], cc=v11[1])
            a = [s.step(stick=FWD) for _ in range(30)] + [s.step(stick=NEUTRAL) for _ in range(3)]
            print('       v11 dash %d frames: ground %.3f | air %s | stick let go %s' % (
                n_ground, g[-1]['tx'], ' '.join('%.3f' % r['tx'] for r in a[:5]),
                ' '.join('%.3f' % r['tx'] for r in a[-3:])))
            check('11: v11 reproduces the report: dash %d frames (ground %.2f), off the ledge a fixed %.3f a frame (the Run '
                  'motion\'s TransN, energy 0) whatever the dash, with the stick let go too' % (
                      n_ground, g[-1]['tx'], ar.RUN_TR),
                  all(abs(r['tx'] - ar.RUN_TR) < 1e-4 for r in a[1:]), str([round(r['tx'], 3) for r in a[:4]]))


if __name__ == '__main__':
    sys.exit(main())
