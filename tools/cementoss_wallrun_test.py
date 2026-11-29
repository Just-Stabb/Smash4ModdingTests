#!/usr/bin/env python3
"""Cementoss v2.6: the wall run (fighters/cementoss/cementoss.c "the WALL RUN") run in the MSC VM against real stage
collision: a stage's .lvd lines (its static collisions) plus cement boxes laid out as the cave makes them, the game's
line test answered from those lines (the first line the segment meets from its front side, the point a little off it
along its normal as the game's ray test gives it, its kind from its normal: floor / wall / ceiling).

  python3 tools/cementoss_wallrun_test.py CEMENTOSS.MSCSB STAGE_ROOT

STAGE_ROOT: a data folder with stage/melee/BattleField_f/param/BattleField_f00.lvd and DxYorster/param/DxYorster_00.lvd
(game data: never committed).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lvd as L  # noqa: E402
from cementoss_msc_test import V2Game, v2_vm, f2i, i2f  # noqa: E402

FAILS = []


def check(ok, what):
    print('%s %s' % ('ok  ' if ok else 'FAIL', what))
    if not ok:
        FAILS.append(what)


class World:
    """the stage's lines: (x0, y0, x1, y1, nx, ny, passable)"""
    def __init__(self):
        self.lines = []

    def add_lvd(self, path):
        for c in L.LVD(path).collisions:
            if c.flags[1]:
                continue                                    # a moving collision: left out
            for i in range(len(c.verts) - 1):
                (x0, y0), (x1, y1) = c.verts[i], c.verts[i + 1]
                nx, ny = c.normals[i]
                self.lines.append((x0, y0, x1, y1, nx, ny, bool(c.flags[3])))

    def add_box(self, x0, y0, x1, y1):
        """a cement block as the cave makes it (v2.5: left side up, top, right side down, bottom)"""
        self.lines += [(x0, y0, x0, y1, -1.0, 0.0, False), (x0, y1, x1, y1, 0.0, 1.0, False),
                       (x1, y1, x1, y0, 1.0, 0.0, False), (x1, y0, x0, y0, 0.0, -1.0, False)]

    def ray(self, ax, ay, bx, by, passable):
        dx, dy = bx - ax, by - ay
        best = None
        for x0, y0, x1, y1, nx, ny, pas in self.lines:
            if pas and not passable:
                continue
            if dx * nx + dy * ny >= 0:
                continue                                    # met from behind: the game's test passes through
            ex, ey = x1 - x0, y1 - y0
            den = dx * ey - dy * ex
            if abs(den) < 1e-9:
                continue
            t = ((x0 - ax) * ey - (y0 - ay) * ex) / den
            u = ((x0 - ax) * dy - (y0 - ay) * dx) / den
            if 0 <= t <= 1 and -1e-6 <= u <= 1 + 1e-6 and (best is None or t < best[0]):
                best = (t, ax + dx * t + nx * 0.08, ay + dy * t + ny * 0.08, nx, ny)
        return best


class WallGame(V2Game):
    def __init__(self, world):
        V2Game.__init__(self)
        self.world = world
        self.pitch = []
        self.motion_end = False

    def sys(self, sid, a):
        if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
            v = self.vars
            hit = self.world.ray(v.get(0x0F0003D0, 0.0), v.get(0x0F0003D1, 0.0), v.get(0x0F0003D2, 0.0),
                                 v.get(0x0F0003D3, 0.0), i2f(a[1]) > 2.5)
            if hit:
                t, x, y, nx, ny = hit
                v.update({0x0F0003D4: 1.0, 0x0F0003D6: x, 0x0F0003D7: y, 0x0F0003D9: nx, 0x0F0003DA: ny,
                          0x0F0003D8: 1.0 if ny >= 0.6 else (3.0 if ny <= -0.6 else 2.0)})
            else:
                v[0x0F0003D4] = 0.0
            return 0
        if sid == 0x27 and a[:2] == [1, 0]:                  # ModelModule(1, joint 0, pitch, ...)
            self.pitch.append(round(i2f(a[2]), 1))
            return 0
        if sid == 0x12 and a == [0x2712]:
            return 0
        return V2Game.sys(self, sid, a)


def run(path, world, x, y, lr, frames=500, status=0x4, stick=(1.0, 0.0), jump_at=None):
    """running at (x, y) facing lr into the wall run; returns the path (x, y, pitch) and the status changes"""
    vm, _g = v2_vm(path)
    vm.game = g = WallGame(world)
    g.lr = lr
    g.vars[0x0F000000], g.vars[0x0F000001] = x, y
    g.vars[0x0F000260], g.vars[0x0F000111] = stick[0] * lr, stick[1]
    vm.g[4], vm.g[18] = status, 0
    vm.changes = []
    vm.F('cem_wr_frame')
    if not vm.changes or vm.changes[-1][0] != 0x158:
        return [], vm.changes, g, vm
    vm.changes = []
    vm.g[4], vm.g[18] = 0x158, 2
    vm.F('cem_wr_main')
    trail = [(g.vars[0x0F000000], g.vars[0x0F000001], g.pitch[-1] if g.pitch else None)]
    for f in range(1, frames):
        vm.g[24] = 0x200000 if jump_at == f else 0
        if not vm.changes:
            vm.F('cem_wr_loop')
        trail.append((g.vars[0x0F000000], g.vars[0x0F000001], g.pitch[-1] if g.pitch else None))
        if vm.changes:
            break
    return trail, vm.changes, g, vm


def main():
    path, root = sys.argv[1], sys.argv[2]
    bf = os.path.join(root, 'stage', 'melee', 'BattleField_f', 'param', 'BattleField_f00.lvd')
    yi = os.path.join(root, 'stage', 'melee', 'DxYorster', 'param', 'DxYorster_00.lvd')
    # 1. Battlefield + an alpha pillar (L1, v2.5: 31 wide, 47 tall) standing at x 20 - 51: running right into it,
    # up its side (feet at x 20, pitched back 90), over its top onto it (Run there)
    w = World()
    w.add_lvd(bf)
    w.add_box(20.0, 0.11, 50.99, 47.08)
    trail, ch, g, vm = run(path, w, 12.0, 0.11, 1.0)
    up = [t for t in trail if t[1] < 46.5]
    check(trail and all(abs(t[0] - 19.97) < 0.1 for t in up[1:]) and all(t[2] == -90.0 for t in up[1:]) and
          ch and ch[-1][0] == 0x4 and trail[-1][1] > 47.0 and 20.0 <= trail[-1][0] <= 25.0,
          'Battlefield, a pillar ahead (facing right): up its side at x 20 (pitched -90), over the top, Run on it at '
          '(%.2f, %.2f) after %d frames: %s' % (trail[-1][0], trail[-1][1], len(trail), ch))
    steps = [round(b[1] - a[1], 3) for a, b in zip(up[1:], up[2:])][:5]
    check(steps and abs(steps[0] - 1.74) < 0.01 and steps == sorted(steps),
          'its speed: MHUR\'s dash 800 -> 1000 cm/s (1.74 -> 2.175 a frame over 240 frames): %s' % steps)
    # 2. facing left, into the pillar's right side
    trail, ch, g, vm = run(path, w, 56.0, 0.11, -1.0)
    up = [t for t in trail if t[1] < 46.5]
    check(trail and all(abs(t[0] - 51.07) < 0.1 for t in up[1:]) and all(t[2] == -90.0 for t in up[1:]) and
          ch and ch[-1][0] == 0x4 and trail[-1][1] > 47.0,
          'facing left: up the pillar\'s right side (pitched -90 in his own frame), onto its top: (%.2f, %.2f) %s'
          % (trail[-1][0], trail[-1][1], ch))
    # 3. no wall ahead: nothing; the stick not held: nothing; not running: nothing
    for kw, what in (({'x': -40.0}, 'nothing ahead'), ({'stick': (0.3, 0.0)}, 'the stick not held his way'),
                     ({'status': 0x0}, 'standing (Wait)')):
        args = dict(x=12.0, y=0.11, lr=1.0)
        args.update(kw)
        trail, ch, g, vm = run(path, w, **args)
        check(not trail, 'no wall run: %s' % what)
    # 4. a tall wall (taller than 7 s of running): off it at 420 frames
    w2 = World()
    w2.add_lvd(bf)
    w2.add_box(20.0, 0.11, 50.0, 2000.0)
    trail, ch, g, vm = run(path, w2, 12.0, 0.11, 1.0, frames=600)
    check(ch and ch[-1][0] == 0xE and len(trail) - 1 in (420, 421), '7 s up a tall wall: off it (Fall) at frame %d %s'
          % (len(trail) - 1, ch))
    # 5. the jump: his regular jump (Jump) with the run's velocity + MHUR's wall jump (the normal push 1.305, rise
    # 2.384): on the wall (facing right: run up 1.8, push left), both facings, and the hand-over in the Jump status
    for lr, x in ((1.0, 12.0), (-1.0, 56.0)):
        trail, ch, g, vm = run(path, w, x, 0.11, lr, jump_at=10)
        vx, vy = i2f(vm.g.get(names('cem_wz'), 0)), i2f(vm.g.get(names('cem_wfy'), 0))
        v = 1.74 + 0.435 * 9 / 240.0
        check(ch and ch[-1][0] == 0xB and abs(vx - (-lr * 1.305)) < 0.01 and abs(vy - (v + 2.384)) < 0.02,
              'jump off the wall (facing %+d): Jump (his regular one), velocity (%.3f, %.3f) = the run %.3f up + '
              'MHUR\'s push %.3f away + rise 2.384' % (lr, vx, vy, v, -lr * 1.305))
        vm.g[4] = 0xB
        g.energy = {1: [0.0, 0.0], 2: [0.0, 0.0], 3: [0.0, 0.0]}
        vm.F('cem_wr_frame')
        check(abs(g.energy[3][0] - vx) < 1e-3 and abs(g.energy[1][1] - vy) < 1e-3,
              '  the Jump status\'s first frame takes it (%.3f, %.3f)' % (g.energy[3][0], g.energy[1][1]))
    # 6. DxYorster: a 60-degree slope (normal 0.87, 0.5) on its left mound: up it from its foot, facing left
    w3 = World()
    w3.add_lvd(yi)
    trail, ch, g, vm = run(path, w3, -66.0, 29.88, -1.0, frames=80)
    check(trail and ch and ch[-1][0] == 0x4 and trail[-1][1] > 35.0,
          'DxYorster (Yoshi\'s Island Melee), facing left on the left mound\'s 45-degree side: up its 60-degree face '
          '(pitched %s), over its top: Run at (%.2f, %.2f) after %d frames %s' % (
              sorted(set(t[2] for t in trail if t[2] is not None)), trail[-1][0] if trail else 0,
              trail[-1][1] if trail else 0, len(trail), ch))
    # the jump at a slope / the top edge: the velocity's direction follows the surface's normal there
    w4 = World()
    w4.add_box(0.0, -10.0, 40.0, 0.0)
    w4.lines += [(40.0, 0.0, 60.0, 30.0, -0.832, 0.555, False)]      # a 56-degree slope up to the right
    trail, ch, g, vm = run(path, w4, 36.0, 0.0, 1.0, frames=40, jump_at=8)
    vx, vy = i2f(vm.g.get(names('cem_wz'), 0)), i2f(vm.g.get(names('cem_wfy'), 0))
    v = 1.74 + 0.435 * 7 / 240.0
    want = (0.555 * v - 0.832 * 1.305, 0.832 * v + 0.555 * 1.305 + 2.384)
    check(trail and ch and ch[-1][0] == 0xB and all(t[2] == round(math.degrees(math.atan2(-0.832, 0.555)), 1)
                                                     for t in trail[2:-1]) and
          abs(vx - want[0]) < 0.02 and abs(vy - want[1]) < 0.02,
          'a 56-degree slope: up it pitched %.1f, the jump at frame 8: (%.3f, %.3f) = the run along it + MHUR\'s push '
          'along its normal + rise %s' % (trail[-2][2], vx, vy, tuple(round(x_, 3) for x_ in want)))
    # the top edge: a jump the frame he is round it (on the floor above it is Run: the ground jump there)
    trail, ch, g, vm = run(path, w, 12.0, 0.11, 1.0, jump_at=24)
    vx, vy = i2f(vm.g.get(names('cem_wz'), 0)), i2f(vm.g.get(names('cem_wfy'), 0))
    check(ch and ch[-1][0] == 0xB and vy > 3.5 and abs(vx + 1.305) < 0.01,
          'a jump just under the top edge (frame 24): (%.3f, %.3f): up the wall + the push off it' % (vx, vy))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


_NAMES = {}


def names(n):
    if not _NAMES:
        from cementoss_msc_test import names_of, SRC
        _NAMES.update(names_of(SRC)[1])
    return _NAMES[n]


if __name__ == '__main__':
    main()
