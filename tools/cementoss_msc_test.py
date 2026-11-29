#!/usr/bin/env python3
"""Cementoss's MSC (fighters/cementoss/cementoss.c, compiled) run in tools/rolloff_hold_test.py's small MSC interpreter,
the modules stubbed: his forward air's tracking (cem_fair_update, from the per-frame hook) and the forward-tilt input
doing the jab (cem_ftilt_jab in Mario's ground attack check, func_47).

  python3 tools/cementoss_msc_test.py cementoss.mscsb

Forward air: a fighter in the 40-unit area in front (the slots' places, position variables 0x0F000020 + 4s): frames 1 - 5
set his speed toward the point 9 in front of it, so he'd arrive at the hit (frame 16), at most 4 a frame (energy 3
across, energy 1 up / down); energy 2 (air control) zeroed every frame of the move; the air speed cap off for the move
and back after (unless a roll-off holds it). Nothing out of the area, behind him, too high, in another aerial, or on the
ground. Exits 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as R  # noqa: E402

FLAG = 0x20000044
f2i, i2f = R.f2i, R.i2f


class Game:
    def __init__(self):
        self.x, self.y, self.lr = 0.0, 20.0, 1.0
        self.slots = {}             # slot -> (x, y)
        self.self_slot = 0
        self.situation = 2
        self.motion = 0x69
        self.frame = 0.0
        self.e3 = [0.0, 0.0]
        self.e2 = [0.0, 0.0]
        self.e1 = 0.0
        self.flag = False
        self.flag_ops = []
        self.posture = []
        self.wm15 = set()

    def sys(self, sid, a):
        if sid == 0x17 and len(a) == 2 and a[0] == 0:              # WorkModuleF(0, var)
            v = a[1]
            if v == 0x0F000000:
                return f2i(self.x)
            if v == 0x0F000001:
                return f2i(self.y)
            if v == 0x0F000260:                                     # the stick, held the way he faces
                return f2i(self.lr)
            if 0x0F000020 <= v < 0x0F000040:
                s, n = divmod(v - 0x0F000020, 4)
                if s == self.self_slot:
                    pos = (self.x, self.y, 0.0, self.lr)
                elif s in self.slots:
                    pos = self.slots[s] + (0.0, 1.0)
                else:
                    return 0
                return f2i(pos[n])
            return 0
        if sid == 0x16:                                            # WorkModule
            if a[0] == 0x6 and a[-1] == 0x11000002:
                return self.motion
            if a[0] == 0x13 and a[-1] == FLAG:
                self.flag = True
                self.flag_ops.append('off')
            elif a[0] == 0x14 and a[-1] == FLAG:
                self.flag = False
                self.flag_ops.append('on')
            elif a[0] == 0x10 and a[-1] == FLAG:
                return int(self.flag)
            elif a[0] == 0x15:
                return int(a[1] in self.wm15)
            return 0
        if sid == 0x18 and a == [1]:
            return self.situation
        if sid == 0x13 and a == [1]:                               # MotionModuleF(1): frame
            return f2i(self.frame)
        if sid == 0x15 and a == [0]:                               # PostureModuleF(0): facing
            return f2i(self.lr)
        if sid == 0x14:                                            # PostureModule(...)
            self.posture.append(a)
            if a == [0x2710]:
                self.lr = -self.lr
            return 0
        if sid == 0x11 and len(a) == 2:                            # KineticModuleF(0xa / 0xb, energy)
            src = {3: self.e3, 2: self.e2}.get(a[1], [0.0, self.e1])
            return f2i(src[0] if a[0] == 0xA else src[1])
        if sid == 0x10 and len(a) >= 3 and a[0] == 0x11:            # KineticModule(0x11, energy, ...)
            if a[1] == 3:
                self.e3 = [i2f(a[2]), i2f(a[3])]
            elif a[1] == 2:
                self.e2 = [i2f(a[2]), i2f(a[3])]
            elif a[1] == 1:
                self.e1 = i2f(a[2])
            return 0
        return 0


class TVM(R.VM):
    def call(self, script, args=()):
        if script == 'STATUS':
            self.changes.append(list(args))
            return 0
        return super().call(script, args)


def vm_for(path):
    vm = TVM(path)
    vm.game = g = Game()
    vm.changes = []
    vm.at[0xDEAD0000] = 'STATUS'
    vm.g[11] = 0xDEAD0000           # func_16's status changer
    vm.hook_fn = vm.hook()
    return vm, g


def run_fair(path, opp, lr=1.0, motion=0x69, situation=2, frames=24, end_status=0xE, rolloff=False):
    vm, g = vm_for(path)
    g.lr, g.motion, g.situation = lr, motion, situation
    g.slots[3] = opp
    if rolloff:
        g.flag = True
        vm.g[64] = 1
    trace = []
    for f in range(frames):
        g.frame = float(f)
        vm.g[4] = 0x34 if f < frames - 2 else end_status
        if vm.g[4] != 0x34:
            g.motion = 0
        g.e2 = [0.7, g.e2[1]]                      # the stick's air control, every frame
        vm.call(vm.hook_fn)
        trace.append((f, tuple(g.e3), g.e1, tuple(g.e2), g.flag))
        g.x += g.e3[0] + g.e2[0]
        g.y += g.e1
    return trace, g


def main():
    path = sys.argv[1]
    fails = []

    def check(ok, what):
        print('%s %s' % ('ok  ' if ok else 'FAIL', what))
        if not ok:
            fails.append(what)

    # 1. an opponent 25 ahead, 5 up: homing on 1 - 5 toward 16 ahead / 5 up, arriving by frame 16
    tr, g = run_fair(path, (25.0, 25.0))
    vx = [t[1][0] for t in tr]
    check(abs(vx[1] - (25.0 - 9.0 - 0.0) / 15.0) < 1e-3, 'frame 1: across speed (gap 16 over 15 frames) = %.4f' % vx[1])
    check(all(abs(t[1][1]) < 1e-6 for t in tr), 'energy 3 up / down left at 0')
    check(abs(tr[1][2] - 5.0 / 15.0) < 1e-3, 'frame 1: up speed (5 over 15) = %.4f' % tr[1][2])
    check(all(abs(vx[f] - vx[5]) < 1e-6 for f in range(6, 22)), 'after frame 5 the speed is kept (%.4f)' % vx[5])
    check(all(t[3][0] == 0.0 for t in tr[:22]), 'no air control (energy 2 across zeroed) every frame of the move')
    check(all(t[4] for t in tr[0:22]), 'the air speed cap off for the move')
    check(not tr[-1][4] and tr[-2][3][0] == 0.7, 'out of the move: the cap back, air control back')
    reach = 25.0 + 9.0 * 0 - 9.0
    pos16 = sum(vx[1:16])
    check(abs(pos16 - reach) < 0.6, 'travelled %.2f by the hit (the gap was %.2f)' % (pos16, reach))
    # 2. out of the area: too far, behind, too high, on the ground, another aerial
    for opp, kw, what in (((45.0, 20.0), {}, '45 ahead'), ((-6.0, 20.0), {}, '6 behind'),
                          ((20.0, 45.0), {}, '25 above'), ((20.0, 20.0), {'situation': 0}, 'on the ground'),
                          ((20.0, 20.0), {'motion': 0x68}, 'neutral air')):
        tr, g = run_fair(path, opp, **kw)
        check(all(t[1] == (0.0, 0.0) and t[3][0] == 0.7 for t in tr) and not g.flag_ops,
              'nobody tracked: %s (no speed, air control kept, cap untouched)' % what)
    # 3. facing left, an opponent 30 to the left
    tr, g = run_fair(path, (-30.0, 20.0), lr=-1.0)
    check(abs(tr[1][1][0] - (-(30.0 - 9.0) / 15.0)) < 1e-3, 'facing left: speed %.4f to the left' % tr[1][1][0])
    # 4. the most: 4 a frame (an opponent 40 ahead, 20 below, frame 1: (31, -20) / 15 -> 2.46: under it)
    tr, g = run_fair(path, (40.0, 0.0))
    sp = (tr[1][1][0] ** 2 + tr[1][2] ** 2) ** 0.5
    check(sp <= 4.0 + 1e-4, 'speed %.3f within 4' % sp)
    # 5. a roll-off already holding the cap off: kept off after
    tr, g = run_fair(path, (25.0, 25.0), rolloff=True)
    check(tr[-1][4] and 'on' not in g.flag_ops, 'a roll-off\'s cap hold kept')

    # forward-tilt input -> the jab
    for stick, lr, turned, what in ((0.0, 1.0, False, 'neutral'), (-0.6, 1.0, True, 'stick back (facing right)'),
                                    (0.6, -1.0, True, 'stick back (facing left)'), (0.6, 1.0, False, 'stick forward')):
        vm, g = vm_for(path)
        g.wm15 = {0x1E000055, 0x1E000052}
        g.lr = lr
        vm.g[24] = 0x2                 # CONT_ATTACK_S3
        vm.g[18] = 0                   # on the ground
        vm.g[48] = f2i(stick)
        vm.call(vm.func(47))
        check(vm.changes == [[0x25, 1]] and (([0x2710] in g.posture) == turned),
              'forward tilt input, %s: status %s, turned %s' % (what, vm.changes, [0x2710] in g.posture))
    print('%d failures' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
