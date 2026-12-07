#!/usr/bin/env python3
"""Giga Mac's long walk in his compiled MSC (tools/gigamac_walk.py; fighters/gigamac/README.md "Long walk"), run in the
MSC interpreter of tools/rolloff_hold_test.py:

  python3 tools/gigamac_walk_msc_test.py GIGAMAC.mscsb [FIGHTER_PARAM.bin] [fighters/gigamac/gigamac.c]

- the Walk status's pre (sv_set_mem(1, 0, 1)) sets the MOTION kinetic type 0xF (StatusModule(5, situation 0, 0xF ...));
- its exec (sv_set_mem(1, 4, 1) = gm_walk_exec), frame by frame over a whole loop with the stick held at full / half /
  0.3 tilt, starting from a stand (work float 0x1000006 = 0): in a step the rate it leaves is Little Mac's (the
  normalised walk speed x work float 0x1000007), so at full tilt 1.0 once it has accelerated (2 frames) and at
  half tilt 0.5; in a delay 1.0 at every tilt (v24: gm_walk_drate(), 4 / 3: its 20 motion frames in 15 game frames);
  at the last delay's last frame (2 x (step + delay) - that rate) the motion is restarted at frame 0 (MotionModule(1,
  the motion, 0, ...)), never before;
- v16 (README "GigaMac v16"): every tilt in the walk range (at least the walk threshold, common 0x2000001) walks as at
  full tilt: the step rate is full tilt's at 1.0 / 0.5 / 0.3 / 0.2 tilt, the cycle the same length (the half / 0.3 tilt
  rates above are v4 - v15's);
- the frames a whole cycle takes at each tilt (the animation advanced by the rate the exec leaves): a step takes
  STEP / tilt frames, a delay DELAY_FRAMES / DELAY_RATE (v24: 15, v8 - v23: 20; counted as exec frames).
- v24, the specials in the stride lock: on every lock frame each special's button (global24 0x1000 / 0x2000 / 0x4000 /
  0x8000) starts it (0x152 / 0x153 / 0x154 / 0x155); every other button bit starts nothing there; the down special not
  while the stand is out (gm_dl_ok: VAR_0 > 0); outside the lock the specials as before.
- v11 (README "GigaMac v11"), the stride lock: Walk's loop (func_710) frame by frame over a whole cycle with the stick let
  go (Little Mac's WalkBrake / Wait transitions due): from each lead foot's lift-off (motion frames 3 and 73) to its
  plant (44, 114) it reads nothing after the floor check (no stick, button or status call: no attack, special, jump,
  shield, dodge, grab, turn, dash or stop can start) and changes no status; before the lift-off and from the plant on it
  goes to WalkBrake as before; the floor going (Fall) still ends it in the lock; and Walk's exec: a stride never slows
  before its plant (the stick let go or tilted less: the rate it had, at least gm_walk_rmin() 0.5 with the stick let
  go), then slows past it as before; tilted further it speeds up as before.
The walk stats come from FIGHTER_PARAM.bin's kind 0x49 row when given (else gigamac_walk.py's values).
Exit 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_walk as GW  # noqa: E402
import rolloff_hold_test as rh  # noqa: E402
from gigamac_airrun_msc_test import names  # noqa: E402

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
        self.calls = []
        self.enabled = False        # v24: WorkModule(0x15, ...) (a status's transition enabled) answers 1

    def sys(self, sid, a):
        f = rh.i2f
        self.calls.append((sid, tuple(a)))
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
        if sid == 0x16 and len(a) == 2 and a[0] == 0x15 and self.enabled:   # WorkModule(0x15, id): enabled
            return 1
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


def stride_checks(path, cpath, p):
    print('== v11: the stride lock')
    fns, gls = names(cpath)
    vm = rh.VM(path)
    fn = {n: vm.m.scripts[i] for i, n in enumerate(fns)}
    gi = {n: i for i, n in enumerate(gls)}
    gset = lambda n, v: vm.g.__setitem__(gi[n], v & 0xFFFFFFFF)  # noqa: E731
    addr = {id(sc): a for a, sc in vm.at.items()}
    # func_16 changes status through global11: point it at func_17 (StatusModule(3, status, ...)) to see each change
    gset('global11', addr[id(fn['func_17'])])
    gset('global48', 0)                                      # func_84: the stick along his facing, let go
    lock_frames = [f for f in range(GW.n_frames()) if 3 <= f % GW.cycle() < 44]
    rows = {}
    for f in range(GW.n_frames()):
        g = G(p, 0.0)
        vm.game = g
        g.frame = float(f)
        gset('global18', 0)
        vm.call(fn['func_710'])
        chg = [c for c in g.calls if c[0] == 0x18 and c[1] and c[1][0] == 0x3]
        # v24: func_43's own read with no button pressed (its status-flag hook, WorkModule(0x10, 0x20000074))
        reads = [c for c in g.calls if not (c[0] == 0x13 and c[1] == (0x1,)) and
                 c[:2] not in ((0x16, (0x10, 0x2000000B)), (0x16, (0x10, 0x20000074)))]
        rows[f] = (chg, reads)
    inl = [f for f in rows if f in lock_frames]
    out = [f for f in rows if f not in lock_frames]
    check('the loop in a stride (motion frames 3 - 43, 73 - 113: %d frames): only the floor checks and (v24) the '
          'specials\' check, no other read, no status change' % len(inl),
          all(not rows[f][0] and not rows[f][1] for f in inl),
          str([(f, rows[f]) for f in inl if rows[f][0] or rows[f][1]][:3]))
    check('  outside (0 - 2, 44 - 72, 114 - 140: %d frames) the stick let go goes to WalkBrake (0x2) as before' % len(out),
          all(rows[f][0] and rows[f][0][0][1][1] == 0x2 for f in out),
          str([(f, rows[f][0]) for f in out if not (rows[f][0] and rows[f][0][0][1][1] == 0x2)][:3]))
    print('     locked from motion frame %d to %d and %d to %d (the lead foot\'s lift-off to its plant)' % (
        min(f for f in inl if f < 70), max(f for f in inl if f < 70), min(f for f in inl if f >= 70), max(inl)))
    g = G(p, 0.0)
    vm.game = g
    g.frame = 20.0
    gset('global18', 2)
    vm.call(fn['func_710'])
    chg = [c for c in g.calls if c[0] == 0x18 and c[1] and c[1][0] == 0x3]
    check('  the floor going (situation air) in a stride: Fall (0xE) as before', chg and chg[0][1][1] == 0xE, str(chg))
    gset('global18', 0)

    # v24: the specials (and nothing else) on every frame of the lock
    specials = {0x1000: 0x152, 0x2000: 0x153, 0x4000: 0x154, 0x8000: 0x155}
    others = [1 << b for b in range(32) if (1 << b) not in specials]

    def press(f, bits, stand=0.0):
        g = G(p, 0.0)
        g.enabled = True
        g.w[0x0f000300] = stand                         # the stand's frames out (gm_pl_t, VAR_0)
        vm.game = g
        g.frame = float(f)
        gset('global18', 0)
        gset('global24', bits)
        vm.call(fn['func_710'])
        gset('global24', 0)
        return [c[1][1] for c in g.calls if c[0] == 0x18 and c[1] and c[1][0] == 0x3]
    for bit, st in sorted(specials.items()):
        got = {f: press(f, bit) for f in inl}
        check('v24: in the lock (%d frames) the special button 0x%X starts 0x%X on every frame' % (len(inl), bit, st),
              all(got[f] == [st] for f in inl), str([(f, got[f]) for f in inl if got[f] != [st]][:3]))
    bad = [(f, hex(b), r) for f in inl for b in others for r in [press(f, b)] if r]
    check('v24: in the lock every other button bit (%d) starts nothing, on every frame' % len(others), not bad,
          str(bad[:4]))
    got = [press(f, 0x8000, stand=5.0) for f in inl]
    check('v24: in the lock the down special not while the stand is out (gm_dl_ok)', not any(got), str(got[:3]))
    outs = [f for f in out if f % 10 == 5]
    check('v24: outside the lock (frames %s) the specials as before' % outs,
          all(press(f, bit) == [st] for f in outs for bit, st in specials.items()))

    def walk(start, then, at=10.0, frames=60):
        """Walk's exec from a stand at tilt start, the stick changed to then at motion frame at: (frame, rate) each frame"""
        g = G(p, start)
        vm.game = g
        vm.call(fn['gm_bomb_walk_begin'])                  # Walk's init (func_765) for v8 / v11: a new walk
        vm.g[gi['gm_bomb_prev']] = rh.f2i(-1.0)
        g.frame, out = 0.0, []
        for _k in range(400):
            if g.frame >= at:
                g.stick = then
            vm.g[gi['global48']] = rh.f2i(abs(g.stick))   # func_84: the stick along his facing
            before = len(g.rates)
            vm.call(fn['gm_walk_exec'])
            r = g.rates[-1] if len(g.rates) > before else 1.0
            out.append((g.frame, r))
            g.frame += r
            if g.frame >= 44.0 + frames:
                break
        return out

    full = [r for f, r in walk(1.0, 1.0, 100.0) if 10.0 <= f < 44.0][-1]   # full tilt's stride rate
    for start, then, at, what in ((1.0, 0.0, 10.0, 'full tilt, let go at frame 10'),
                                  (1.0, 0.0, 30.0, 'full tilt, let go at frame 30'),
                                  (1.0, 0.5, 10.0, 'full tilt, half tilt from frame 10'),
                                  (0.5, 1.0, 10.0, 'half tilt, full tilt from frame 10'),
                                  (0.3, 0.0, 10.0, '0.3 tilt, let go at frame 10'),
                                  (0.5, 0.0, 30.0, 'half tilt, let go at frame 30')):
        tr = walk(start, then, at)
        last = [r for f, r in tr if f < at][-1]                  # the stride's rate when the stick changed
        mid = [r for f, r in tr if at + 1.0 <= f < 44.0]
        after = [r for f, r in tr if 44.0 <= f < 50.0]
        if then > start:
            check('stride %s: speeds up as before (rate %.2f -> %.2f)' % (what, last, mid[-1]),
                  abs(mid[-1] - then) < 0.03 and mid == sorted(mid))
            continue
        if then > 0.0:
            ref = walk(start, start, at)
            check('stride %s: v16: a smaller tilt is still full tilt: the same rates as full tilt held, through the '
                  'plant and after (%s / %s)' % (what, ' '.join('%.2f' % r for r in mid[::8]),
                                                 ' '.join('%.2f' % r for r in after[:4])),
                  len(ref) == len(tr) and all(abs(x[1] - y[1]) < 1e-6 for x, y in zip(tr, ref)) and
                  abs(after[0] - full) < 1e-3)
            continue
        want = max(last, 0.5) if then == 0.0 else last
        check('stride %s: never slower than its rate then (%.2f%s) to the plant (%s), then slows past it (%s)' % (
            what, last, ', the stick let go: at least 0.5' if then == 0.0 else '',
            ' '.join('%.2f' % r for r in mid[::8]), ' '.join('%.2f' % r for r in after[:4])),
            mid and all(abs(r - want) < 1e-3 for r in mid) and after and after[0] < want)
    print('%d failed' % len(FAILS))


def main():
    if len(sys.argv) not in (2, 3, 4):
        sys.exit(__doc__)
    path = sys.argv[1]
    p = params(sys.argv[2] if len(sys.argv) >= 3 else None)
    cpath = sys.argv[3] if len(sys.argv) == 4 else os.path.join(HERE, '..', 'fighters', 'gigamac', 'gigamac.c')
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
    cyc_frames = {}
    for tilt in (1.0, 0.5, 0.3, 0.2):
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
        check('tilt %.1f: step rate %.3f (want 1.0: v16, any walk tilt is full tilt)' % (tilt, steps[-1] if steps else -1),
              steps and abs(steps[-1] - 1.0) < 0.02)
        cyc_frames[tilt] = frames
        d1 = [fr for fr in rate_by if step <= fr < cyc]
        d2 = [fr for fr in rate_by if cyc + step <= fr]
        check('tilt %.1f: v24: delay rate %.4f in every delay frame (gm_walk_drate)' % (tilt, GW.DELAY_RATE),
              delays and all(abs(r - GW.DELAY_RATE) < 1e-6 for r in delays), '%d frames' % len(delays))
        check('tilt %.1f: v24: each delay 15 game frames (v8 - v23: 20; its 20 motion frames at 4 / 3): %d / %d (the '
              'second with its restart frame)' % (tilt, len(d1), len(d2)), len(d1) == 15 and len(d2) == 15)
        check('tilt %.1f: restarted at frame %.2f (the last delay\'s last frame, >= %.2f)' % (
            tilt, restart_at if restart_at is not None else -1, end - GW.DELAY_RATE),
            restart_at is not None and end - GW.DELAY_RATE <= restart_at < end and g.changes[-1] == (0xC, 0.0))
        print('     tilt %.1f: a cycle (2 steps + 2 delays) in %d frames (steps ~%.0f frames each, delays %d / %.4f)' % (
            tilt, frames + 1, step, delay, GW.DELAY_RATE))
    check('v16: the cycle as long at every walk tilt as at full tilt (%s)' % cyc_frames,
          len(set(cyc_frames.values())) == 1)
    stride_checks(path, cpath, p)
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
