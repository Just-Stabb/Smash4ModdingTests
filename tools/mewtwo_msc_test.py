#!/usr/bin/env python3
"""Mewtwo's up air shadow balls (fighters/mewtwo/README.md "Up air"): the built shadowball.mscsb run in
tools/rolloff_hold_test.py's MSC interpreter, the modules stubbed, and the built game.bin's attackairhi read.

  python3 tools/mewtwo_msc_test.py USER_SHADOWBALL.mscsb BUILT_SHADOWBALL.mscsb BUILT_GAME.bin

USER_SHADOWBALL: the user's shadowball.mscsb (its decompiled source names the built file's functions / globals, as
tools/mewtwo_build.py compiles it); BUILT_*: tools/mewtwo_build.py's output.

- the script: inside the `jumps used == 3` branch, 11 balls at frames 9, 11, ..., 29, each GENERATE_ARTICLE(0) +
  Set_ExAnchored_Article_Action(0, 2) right after a SET_FLOAT(angle, VAR_24) with the user's angles 20 - 210; VAR_24
  back to 0 at 31; the other branch unchanged (no balls).
- the ball: Mewtwo (kind 0x33) in a player slot, his VAR_24 (SLOTn_SHARED_0) holding the script's angle as the ball is
  shot (status 2: func_57, then its loop every frame; the game's shoot sets energy 0 to 1.6 along the facing, before
  or after the status's init: both orders; after: its first frame is the game's, forward), the ball moved by energy 0
  for 30 frames: its flight is at the angle
  (0 forward, 90 up) along Mewtwo's facing, at the shot's speed, for every one of the 11, facing right and left; the
  angle taken (VAR_24 cleared); with nothing waiting (the neutral special's ball) the flight is the game's (forward);
  an angle set later (the next ball's) is not taken by a ball already flying; the nearest Mewtwo's is taken when two
  have one waiting. Exits 1 on a failure.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import mewtwo_build as B  # noqa: E402
import rolloff_hold_test as R  # noqa: E402

f2i, i2f, s32 = R.f2i, R.i2f, R.s32
SPEED = 1.6                     # vl param 0x02000002 (shadowball's uncharged speed)
FAILS = []


def check(what, ok, detail=''):
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, (': ' + detail) if detail and not ok else ''))
    if not ok:
        FAILS.append(what)


def names_of(text):
    fns = re.findall(r'^(?:void|int|float)\s+(\w+)\s*\(', text, re.M)
    gls = re.findall(r'^(?:int|float)\s+(\w+);', text, re.M)
    return {n: i for i, n in enumerate(fns)}, {n: i for i, n in enumerate(gls)}


class Ball:
    """the modules the shadowball's status 2 reads / writes; slots {s: [kind, x, y, var24]}"""

    def __init__(self, lr=1.0, x=0.0, y=30.0):
        self.lr, self.x, self.y = lr, x, y
        self.e0 = [0.0, 0.0]
        self.slots = {}
        self.kin_sets = []
        self.ints = {0x1000000C: 2, 0x12000000: 80, 0x1200000F: 12, 0x1000000B: 1, 0x10000007: 0}

    def sys(self, sid, a):
        if sid == 0x17 and len(a) == 2 and a[0] == 0:                  # WorkModuleF(0, var)
            v = a[1]
            if 0x0F0000A0 <= v < 0x0F000100:                            # slot info: kind at 8 x (s + 3) + 5
                s, n = divmod(v - 0x0F0000A0, 8)
                s -= 3
                return f2i(float(self.slots[s][0])) if s in self.slots and n == 5 else 0
            if 0x0F000020 <= v < 0x0F000040:
                s, n = divmod(v - 0x0F000020, 4)
                return f2i(self.slots[s][1 + n]) if s in self.slots and n < 2 else 0
            if 0x0F000340 <= v < 0x0F000380:
                s, k = divmod(v - 0x0F000340, 8)
                return f2i(self.slots[s][3]) if s in self.slots and k == 0 else 0
            return 0
        if sid == 0x16:                                                # WorkModule
            if a[0] == 0 and len(a) == 3 and 0x0F000340 <= a[2] < 0x0F000380:
                s, k = divmod(a[2] - 0x0F000340, 8)
                if s in self.slots and k == 0:
                    self.slots[s][3] = i2f(a[1])
                return 0
            if a[0] == 0x6:
                return self.ints.get(a[-1], 0)
            if a[0] == 0x7:
                self.ints[a[-1]] = a[1]
            if a[0] == 0xA:
                self.ints[a[-1]] = self.ints.get(a[-1], 0) - 1
            return 0
        if sid == 0x15:                                                # PostureModuleF
            return f2i({0: self.lr, 1: self.x, 2: self.y}.get(a[0], 0.0))
        if sid == 0x11 and a[0] in (0xA, 0xB) and a[1] == 0:           # KineticModuleF: energy 0's speed
            return f2i(self.e0[a[0] - 0xA])
        if sid == 0x10 and a[0] == 0x11 and a[1] == 0:                 # KineticModule(0x11, 0, x, y)
            self.e0 = [i2f(a[2]), i2f(a[3])]
            self.kin_sets.append(tuple(self.e0))
            return 0
        if sid == 0xA:                                                 # MathF
            x = i2f(a[1])
            return f2i({0: lambda: math.sqrt(max(x, 0.0)), 4: lambda: math.cos(x), 5: lambda: math.sin(x)}
                       .get(a[0], lambda: 0.0)())
        return 0

    def shoot(self):
        """the game's shoot method (0x02B1BFA0): energy 0 along the facing at the uncharged speed"""
        self.e0 = [SPEED * self.lr, 0.0]

    def step(self):
        """the native status 2 per-frame (0x02B1CBF4): position += energy 0's speed"""
        self.x += self.e0[0]
        self.y += self.e0[1]


class VM(R.VM):
    pass


def new_vm(path, fns, gls):
    vm = VM(path)
    vm.F = lambda n, *a: vm.call(vm.func(fns[n]), list(a))
    vm.G = lambda n: vm.g.get(gls[n], 0)
    return vm


def fly(vm, game, shoot_first=True, frames=30):
    """the shot: status 2's init (func_57) and its loop; the ball's travel (dx, dy). Shot after the init, the shot's
    first frame flies as the game shot it (forward: the loop turns it at its end): its travel from the 2nd frame"""
    x0, y0 = game.x, game.y
    if shoot_first:
        game.shoot()
    vm.F('func_57')
    if not shoot_first:
        game.shoot()
    for k in range(frames):
        game.step()
        vm.F('sb_loop')
        if k == 0 and not shoot_first:
            x0, y0 = game.x, game.y
    return game.x - x0, game.y - y0


def angle_of(dx, dy, lr):
    return math.degrees(math.atan2(dy, dx * lr)) % 360


def script_angles(game_bin):
    f = acmd.ACMDFile.load(game_bin)
    s = f.script('attackairhi')
    names = [c.name for c in s]
    ti, fi = names.index('True'), names.index('False')
    balls, frame, pending, ok_pairs = [], 0.0, None, True
    for i in range(ti + 1, fi):
        c = s[i]
        if c.name == 'FRAME':
            frame = c.params[0]
        elif c.name == 'SET_FLOAT' and c.params[1] == B.VAR_24:
            pending = c.params[0]
            if pending == 0:
                balls.append(('clear', frame))
        elif c.name == 'GENERATE_ARTICLE':
            ok_pairs &= s[i + 1].name == 'Set_ExAnchored_Article_Action' and s[i + 1].params == [0, 2] and \
                s[i - 1].name == 'SET_FLOAT' and s[i - 1].params[1] == B.VAR_24
            balls.append((frame, pending))
    other = [c.name for c in s[fi + 1:]]
    return balls, ok_pairs, other


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    user_sb, built_sb, game_bin = sys.argv[1:]
    want = [(float(f), float(a)) for f, a in B.UPAIR_BALLS]
    balls, ok_pairs, other = script_angles(game_bin)
    shots = [b for b in balls if b[0] != 'clear']
    check('script: 11 balls at frames 9 - 29 with the user\'s angles 20 - 210', shots == want, str(shots))
    check('script: each ball is SET_FLOAT(angle, VAR_24), GENERATE_ARTICLE(0), Set_ExAnchored_Article_Action(0, 2)',
          ok_pairs)
    check('script: VAR_24 cleared at frame 31', ('clear', float(B.UPAIR_CLEAR)) in balls)
    check('script: no ball in the other branch', 'GENERATE_ARTICLE' not in other)

    fns, gls = names_of(B.shadowball_source(user_sb))
    for lr in (1.0, -1.0):
        for order in (True, False):
            bad = []
            for f, a in B.UPAIR_BALLS:
                vm = new_vm(built_sb, fns, gls)
                vm.game = g = Ball(lr=lr, x=10.0 * lr, y=40.0)
                g.slots[2] = [0x33, 0.0, 30.0, float(a)]               # Mewtwo in player slot 3, his VAR_24 = a
                g.slots[0] = [0x10, 50.0, 0.0, 0.0]                     # someone else
                dx, dy = fly(vm, g, order)
                got = angle_of(dx, dy, lr)
                dist = math.hypot(dx, dy)
                err = min(abs(got - a), 360 - abs(got - a))
                if err > 0.05 or abs(dist - (30 if order else 29) * SPEED) > 0.01 or g.slots[2][3] != 0.0:
                    bad.append('%d: %.2f deg, %.1f units, VAR_24 %g' % (a, got, dist, g.slots[2][3]))
            check('ball: each of the 11 flies at its angle along the facing at its speed, angle taken '
                  '(lr %+d, shot %s the init)' % (lr, 'before' if order else 'after'), not bad, '; '.join(bad))

    vm = new_vm(built_sb, fns, gls)
    vm.game = g = Ball(lr=-1.0)
    g.slots[1] = [0x33, 0.0, 30.0, 0.0]
    dx, dy = fly(vm, g)
    check('ball: nothing waiting (the neutral special\'s): flown as the game shoots it (forward), never set',
          abs(angle_of(dx, dy, -1.0)) < 1e-6 and dy == 0 and not g.kin_sets, '%.2f %.2f' % (dx, dy))

    vm = new_vm(built_sb, fns, gls)
    vm.game = g = Ball()
    g.slots[1] = [0x33, 0.0, 30.0, 20.0]
    g.shoot()
    vm.F('func_57')
    for k in range(6):
        if k == 3:
            g.slots[1][3] = 30.0                                       # the next ball's angle, 2+ frames later
        g.step()
        vm.F('sb_loop')
    check('ball: a later angle (the next ball\'s) is left for the next ball',
          g.slots[1][3] == 30.0 and abs(angle_of(g.e0[0], g.e0[1], 1.0) - 20) < 0.01)

    vm = new_vm(built_sb, fns, gls)
    vm.game = g = Ball(x=0.0, y=30.0)
    g.slots[0] = [0x33, 200.0, 30.0, 90.0]
    g.slots[4] = [0x33, 5.0, 30.0, 150.0]
    dx, dy = fly(vm, g)
    check('ball: two Mewtwos with an angle waiting: the nearest one\'s taken, the other\'s left',
          abs(angle_of(dx, dy, 1.0) - 150) < 0.05 and g.slots[0][3] == 90.0 and g.slots[4][3] == 0.0)

    vm = new_vm(built_sb, fns, gls)
    vm.game = g = Ball()
    g.slots[3] = [0x48, 0.0, 30.0, 90.0]                               # Cementoss's VAR_24 (his own codes)
    dx, dy = fly(vm, g)
    check('ball: another fighter\'s VAR_24 is never read', dy == 0 and g.slots[3][3] == 90.0)

    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
