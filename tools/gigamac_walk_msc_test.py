#!/usr/bin/env python3
"""Giga Mac's long walk in his compiled MSC (tools/gigamac_walk.py; fighters/gigamac/README.md "Long walk"), run in the
MSC interpreter of tools/rolloff_hold_test.py:

  python3 tools/gigamac_walk_msc_test.py GIGAMAC.mscsb [FIGHTER_PARAM.bin]

- the Walk status's pre (sv_set_mem(1, 0, 1)) sets the MOTION kinetic type 0xF (StatusModule(5, situation 0, 0xF ...));
- its exec (sv_set_mem(1, 4, 1) = gm_walk_exec), frame by frame over a whole loop with the stick held at full / half /
  0.3 tilt, starting from a stand (work float 0x1000006 = 0): in a step the rate it leaves is Little Mac's (the
  normalised walk speed x work float 0x1000007), so at full tilt 1.0 once it has accelerated (2 frames) and at
  half tilt 0.5; in a delay 1.0 at every tilt; at the last delay's last frame (2 x (step + delay) - 1) the motion is
  restarted at frame 0 (MotionModule(1, the motion, 0, ...)), never before;
- the frames a whole cycle takes at each tilt (the animation advanced by the rate the exec leaves): a step takes
  STEP / tilt frames, a delay DELAY_FRAMES.
The walk stats come from FIGHTER_PARAM.bin's kind 0x49 row when given (else gigamac_walk.py's values).
Exit 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_walk as GW  # noqa: E402
import rolloff_hold_test as rh  # noqa: E402

FAILS = []


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


class G:
    def __init__(self, params, stick):
        self.p = params
        self.stick = stick
        self.frame = 0.0
        self.kind = 0xC
        self.w = {0x1000006: 0.0, 0x1000007: 1.0}
        self.rates = []
        self.changes = []
        self.status = []

    def sys(self, sid, a):
        f = rh.i2f
        if sid == 0x17 and len(a) == 2 and a[0] == 0:              # WorkModuleF(0, id)
            v = a[1]
            if v in self.w:
                return rh.f2i(self.w[v])
            if v in self.p:
                return rh.f2i(self.p[v])
            return rh.f2i(1.0 if v in (0x18, 0x2000289) else 0.0)
        if sid == 0x16 and len(a) == 3 and a[0] == 0:              # WorkModule(0, value, id): float set
            self.w[a[2]] = f(a[1])
            return 0
        if sid == 0xF and a == [0]:                                # ControlModuleF(0): stick x
            return rh.f2i(self.stick)
        if sid == 0x13 and a == [0x1]:                             # MotionModuleF(1): frame
            return rh.f2i(self.frame)
        if sid == 0x13 and a == [0]:
            return rh.f2i(float(GW.n_frames()))
        if sid == 0x12 and a == [0x7]:                             # MotionModule(7): kind
            return self.kind
        if sid == 0x12 and len(a) == 2 and a[0] == 0x4:            # MotionModule(4, rate)
            self.rates.append(f(a[1]))
            return 0
        if sid == 0x12 and len(a) == 4 and a[0] == 0x1:            # MotionModule(1, kind, frame, rate)
            self.changes.append((a[1], f(a[2])))
            return 0
        if sid == 0x12 and a and a[0] == 0x6:                      # MotionModule(6): blending
            return 0
        if sid == 0x12 and len(a) == 2 and a[0] == 0:              # MotionModule(0, kind): end frame
            return GW.n_frames()
        if sid == 0x18 and a and a[0] == 0x5:
            self.status.append(tuple(a))
            return 0
        return 0


def registered(vm, cat, status):
    """the script sv_set_mem(1, cat, status, script) registers"""
    for s in vm.m.scripts:
        cmds = s.cmds
        for k, c in enumerate(cmds):
            if c.command == 0x2D and c.parameters[1] == 3 and c.parameters[0] == 4 and k >= 4:
                vals = [cmds[j].parameters[0] if cmds[j].command in (0xA, 0xD) else None for j in range(k - 4, k)]
                if vals[:3] == [1, cat, status]:
                    return vm.at.get(vals[3])
    return None


def params(fp):
    vals = {0x3000003: GW.avg_speed(), 0x3000001: 0.15, 0x3000002: 0.1, 0x3000004: 0.2, 0x3000005: 0.5,
            0x3000006: 0.0, 0x3000007: 0.07, 0x2000002: 0.5, 0x2000004: 5.0, 0x2000001: 0.18}
    if fp:
        got = GW.fpm_get(fp, ['walk_speed_max', 'walk_accel_mul', 'walk_accel_add', 'walk_slow_speed_mul',
                              'walk_middle_ratio', 'walk_fast_ratio', 'ground_brake'])
        for i, n in enumerate(('walk_accel_mul', 'walk_accel_add', 'walk_speed_max', 'walk_slow_speed_mul',
                               'walk_middle_ratio', 'walk_fast_ratio', 'ground_brake')):
            vals[0x3000001 + i] = got[n]
    return vals


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    path = sys.argv[1]
    p = params(sys.argv[2] if len(sys.argv) == 3 else None)
    print('== %s (walk_speed_max %.4f, walk_fast_ratio %g)' % (path, p[0x3000003], p[0x3000006]))
    vm = rh.VM(path)
    pre, exe = registered(vm, 0, 1), registered(vm, 4, 1)
    check('Walk pre / exec registered', pre is not None and exe is not None)
    g = G(p, 1.0)
    vm.game = g
    vm.call(pre)
    check('pre: MOTION kinetic type 0xF', any(s[:3] == (5, 0, 0xF) for s in g.status), str(g.status))
    step, delay, cyc = GW.STEP_FRAMES, GW.DELAY_FRAMES, GW.cycle()
    end = GW.n_frames()
    for tilt in (1.0, 0.5, 0.3):
        g = G(p, tilt)
        vm.game = g
        frames, restart_at, t, rate_by = 0, None, 0, {}
        while frames < 3 * end / tilt + 10 and restart_at is None:
            before = len(g.rates)
            n_changes = len(g.changes)
            vm.call(exe)
            rate = g.rates[-1] if len(g.rates) > before else None
            rate_by[g.frame] = rate
            if len(g.changes) > n_changes:
                restart_at = g.frame
                g.frame = g.changes[-1][1]
                break
            g.frame += rate if rate is not None else 1.0
            frames += 1
        steps = [r for fr, r in rate_by.items() if (fr % cyc) < step and fr > 3]
        delays = [r for fr, r in rate_by.items() if (fr % cyc) >= step]
        check('tilt %.1f: step rate %.3f (want %.1f)' % (tilt, steps[-1] if steps else -1, tilt),
              steps and abs(steps[-1] - tilt) < 0.02)
        check('tilt %.1f: delay rate 1.0 in every delay frame' % tilt, delays and all(abs(r - 1.0) < 1e-6
                                                                                       for r in delays),
              '%d frames' % len(delays))
        check('tilt %.1f: restarted at frame %.2f (the last delay\'s last frame, >= %d)' % (
            tilt, restart_at if restart_at is not None else -1, end - 1),
            restart_at is not None and end - 1 <= restart_at < end and g.changes[-1] == (0xC, 0.0))
        print('     tilt %.1f: a cycle (2 steps + 2 delays) in %d frames (steps ~%.0f frames each, delays %d)' % (
            tilt, frames + 1, step / tilt, delay))
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
