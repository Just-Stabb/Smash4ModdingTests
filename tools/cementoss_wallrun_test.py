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

    def add_lvd(self, path, moving=False):
        for c in L.LVD(path).collisions:
            if c.flags[1] and not moving:
                continue                                    # a moving collision: left out (unless asked for)
            for i in range(len(c.verts) - 1):
                (x0, y0), (x1, y1) = c.verts[i], c.verts[i + 1]
                nx, ny = c.normals[i]
                self.lines.append((x0, y0, x1, y1, nx, ny, bool(c.flags[3])))

    def add_box(self, x0, y0, x1, y1):
        """a cement block as the cave makes it (v2.5: left side up, top, right side down, bottom)"""
        self.lines += [(x0, y0, x0, y1, -1.0, 0.0, False), (x0, y1, x1, y1, 0.0, 1.0, False),
                       (x1, y1, x1, y0, 1.0, 0.0, False), (x1, y0, x0, y0, 0.0, -1.0, False)]

    two_sided = False                                       # v2.7: a test model whose line test meets either side

    def ray(self, ax, ay, bx, by, passable):
        dx, dy = bx - ax, by - ay
        best = None
        for x0, y0, x1, y1, nx, ny, pas in self.lines:
            if pas and not passable:
                continue
            if dx * nx + dy * ny >= 0 and not self.two_sided:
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
        self.mops = []                                      # v2.6.1: every ModelModule op on joint 0
        self.motion_end = False

    def sys(self, sid, a):
        if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
            v = self.vars
            hit = self.world.ray(v.get(0x0F0003D0, 0.0), v.get(0x0F0003D1, 0.0), v.get(0x0F0003D2, 0.0),
                                 v.get(0x0F0003D3, 0.0), i2f(a[1]) < 2.5)
            if hit:
                t, x, y, nx, ny = hit
                v.update({0x0F0003D4: 1.0, 0x0F0003D6: x, 0x0F0003D7: y, 0x0F0003D9: nx, 0x0F0003DA: ny,
                          0x0F0003D8: 1.0 if ny >= 0.6 else (3.0 if ny <= -0.6 else 2.0)})
            else:                                           # v3.4.5: a miss as the game's Line_Test leaves it
                x0, y0, x1, y1 = (v.get(0x0F0003D0 + i, 0.0) for i in range(4))   # (line_test_cave.py ltc_none):
                v.update({0x0F0003D4: 0.0, 0x0F0003D5: math.hypot(x1 - x0, y1 - y0), 0x0F0003D6: x1,  # the end, the
                          0x0F0003D7: y1, 0x0F0003D8: 0.0, 0x0F0003D9: 0.0, 0x0F0003DA: 0.0})       # length, 0s
            return 0
        if sid == 0x27 and a[:2] == [1, 0]:                  # ModelModule(1, joint 0, ...): v3.3.3 never used (it
            self.mops.append(('jrot', round(i2f(a[2]), 1)))  # turned him out of the stage plane in game)
            return 0
        if sid == 0x14 and a[:1] == [4]:                     # v3.3.3: PostureModule(4, x, y, z): the posture rotation
            r = tuple(round(i2f(v), 1) for v in a[1:4])      # (degrees, relative to his facing, +X tilts forward)
            self.pitch.append(r[0])
            self.mops.append(('rot', r[0]) if r[1:] == (0.0, 0.0) else ('rot3', r))
            return 0
        if sid == 0x27 and a[:2] == [7, 0]:                  # ModelModule(7, joint 0, x, y, z): its translation held
            self.mops.append(('trans', tuple(round(i2f(v), 3) for v in a[2:5])))
            return 0
        if sid == 0x27 and a[:2] == [2, 0]:                  # ModelModule(2, joint 0): an override removed
            self.mops.append(('remove',))
            return 0
        if sid == 0x12 and a == [0x2712]:
            return 0
        return V2Game.sys(self, sid, a)


def run(path, world, x, y, lr, frames=500, status=0x4, stick=(1.0, 0.0), jump_at=None, entry='cem_wr_frame'):
    """running at (x, y) facing lr into the wall run; returns the path (x, y, pitch) and the status changes. entry:
    the per-frame hook (cem_wr_frame) or Dash / Run's own wall check (func_641, StopWall's)"""
    vm, _g = v2_vm(path)
    vm.game = g = WallGame(world)
    g.lr = lr
    g.vars[0x0F000000], g.vars[0x0F000001] = x, y
    g.vars[0x0F000260], g.vars[0x0F000111] = stick[0] * lr, stick[1]
    vm.g[4], vm.g[18] = status, 0
    vm.changes = []
    vm.F(entry)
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
    check(not trail, 'DxYorster (Yoshi\'s Island Melee), facing left at its left mound\'s 60-degree face: no wall run '
          '(MHUR: a floor up to 60 degrees, MovableFloorDegrees)')
    # the jump at a slope / the top edge: the velocity's direction follows the surface's normal there
    w4 = World()
    w4.add_box(0.0, -10.0, 40.0, 0.0)
    w4.lines += [(40.0, 0.0, 50.92, 30.0, -0.9397, 0.342, False)]   # a 70-degree slope up to the right
    trail, ch, g, vm = run(path, w4, 36.0, 0.0, 1.0, frames=40, jump_at=8)
    vx, vy = i2f(vm.g.get(names('cem_wz'), 0)), i2f(vm.g.get(names('cem_wfy'), 0))
    v = 1.74 + 0.435 * 7 / 240.0
    want = (0.342 * v - 0.9397 * 1.305, 0.9397 * v + 0.342 * 1.305 + 2.384)
    check(trail and ch and ch[-1][0] == 0xB and all(t[2] == round(math.degrees(math.atan2(-0.9397, 0.342)), 1)
                                                     for t in trail[2:-1]) and
          abs(vx - want[0]) < 0.02 and abs(vy - want[1]) < 0.02,
          'a 70-degree slope: up it pitched %.1f, the jump at frame 8: (%.3f, %.3f) = the run along it + MHUR\'s push '
          'along its normal + rise %s' % (trail[-2][2], vx, vy, tuple(round(x_, 3) for x_ in want)))
    # the top edge: a jump the frame he is round it (on the floor above it is Run: the ground jump there)
    trail, ch, g, vm = run(path, w, 12.0, 0.11, 1.0, jump_at=24)
    vx, vy = i2f(vm.g.get(names('cem_wz'), 0)), i2f(vm.g.get(names('cem_wfy'), 0))
    check(ch and ch[-1][0] == 0xB and vy > 3.5 and abs(vx + 1.305) < 0.01,
          'a jump just under the top edge (frame 24): (%.3f, %.3f): up the wall + the push off it' % (vx, vy))
    # v2.6.1 A / v3.3.2 (the user's clip: his body drawn "running in the wrong axis in the center of the stage" while
    # he ran up a pillar): ModelModule op 7 on joint 0 places the whole model at a WORLD point (the game's Star KO,
    # func_223); v2.6.1 gave it (0, 0, 0): his body was drawn at the stage's origin. Every frame he is turned, op 7
    # gets his feet (the point just set); leaving the run removes both overrides (op 2 x 2)
    for lr, x, end in ((1.0, 12.0, None), (-1.0, 56.0, None), (1.0, 12.0, 10)):
        trail, ch, g, vm = run(path, w, x, 0.11, lr, jump_at=end)
        rots = [i for i, m in enumerate(g.mops) if m[0] == 'rot']
        held = all(i + 1 < len(g.mops) and (g.mops[i + 1][0] == 'trans' or g.mops[i:i + 2] == [('rot', 0.0), ('remove',)])
                   for i in rots)
        tail = g.mops[-3:]
        check(rots and held and tail == [('rot', 0.0), ('remove',), ('remove',)] and ch and
              not any(m[0] in ('jrot', 'rot3') for m in g.mops),
              'v2.6.1 / v3.3.3 facing %+d%s: each frame turned (the posture rotation, X only) and placed (op 7) (%d), '
              'upright and the override removed at the end (%s -> 0x%X)'
              % (lr, ', a jump at 10' if end else '', len(rots), tail, ch[-1][0] if ch else -1))
    # v3.3.2: where his body is drawn, each frame of the run: the model's root at op 7's point (else his position),
    # turned by the pitch about it; his body's middle (HipN, 11.03 above TransN in his skeleton) along the turned up
    # axis. Within 0.1 of his feet / 12 of them, on cement (a pillar, both sides) and on a stage wall (an lvd-style
    # line from a floor), the whole way up and onto the top
    wall = World()
    wall.lines += [(-100.0, 0.0, 30.0, 0.0, 0.0, 1.0, False), (30.0, 0.0, 30.0, 80.0, -1.0, 0.0, False),
                   (30.0, 80.0, 100.0, 80.0, 0.0, 1.0, False)]
    for wname, world, x, lr in (('a pillar\'s left side', w, 12.0, 1.0), ('a pillar\'s right side', w, 56.0, -1.0),
                                ('a stage wall', wall, 22.0, 1.0)):
        drawn = body_path(path, world, x, 0.11, lr)
        worst_root = max(d[0] for d in drawn) if drawn else 99.0
        worst_mid = max(d[1] for d in drawn) if drawn else 99.0
        worst_up = max(d[2] for d in drawn) if drawn else 99.0
        worst_fwd = max(d[3] for d in drawn) if drawn else 99.0
        check(drawn and worst_root < 0.1 and worst_mid < 12.0,
              'v3.3.2 %s: his model drawn at his feet every frame (%d, root off by %.3f at most, his middle %.2f from '
              'his feet)' % (wname, len(drawn), worst_root, worst_mid))
        # v3.3.3 (the user: "once again on the wrong axis"): his drawn body (the posture rotation applied to his
        # model's axes: up Y, front his facing, turned about the side axis, + forward) has its up along the surface's
        # normal (away from the wall) and its front along the way he runs (up the wall), within 3 degrees every frame
        check(drawn and worst_up < 3.0 and worst_fwd < 3.0,
              'v3.3.3 %s, facing %+d: his body\'s up away from the surface (worst %.2f degrees off its normal), his '
              'front the way he runs (worst %.2f degrees)' % (wname, lr, worst_up, worst_fwd))
    # v2.6.1 B (the user: a dash started next to a wall went to StopWall): Dash / Run's own wall check (func_641)
    # starts the wall run first; 0, 1, 4 from the pillar's face, both facings, dash and run, and from the hook
    for st, sname in ((0x3, 'dash'), (0x4, 'run'), (0x7, 'turn'), (0x8, 'run turn')):
        for d in (0.0, 1.0, 4.0):
            for lr in (1.0, -1.0):
                for entry in ('func_641', 'cem_wr_frame'):
                    x = 20.0 - d if lr > 0 else 50.99 + d
                    trail, ch, g, vm = run(path, w, x, 0.11, lr, status=st, entry=entry)
                    top = trail and trail[-1][1] > 47.0
                    check(bool(trail) and top and ch and ch[-1][0] == 0x4,
                          'v2.6.1 %s started %.0f from the pillar, facing %+d (%s): the wall run, up and onto it (%s)'
                          % (sname, d, lr, entry, ch))
    for d in (0.0, 4.0):
        trail, ch, g, vm = run(path, w, 20.0 - d, 0.11, 1.0, status=0x3, entry='func_641', stick=(0.0, 0.0))
        check(not trail, 'v2.6.1 a dash %.0f from it, the stick let go: no wall run (StopWall as before)' % d)
    # Battlefield's own walls: its main stage's sides only go down from the floor's ends (no wall rises from a floor
    # he can dash on), so there's no Battlefield wall to dash into: its edges are the roll-off's (checked here: the
    # stage alone, a dash to the right end, no wall run)
    wb = World()
    wb.add_lvd(bf)
    trail, ch, g, vm = run(path, wb, 66.0, 0.11, 1.0, status=0x3, entry='func_641')
    check(not trail, 'v2.6.1 Battlefield alone, a dash at its right end: no wall to run up (its sides go down)')
    # 7. v3.4.2 (the user: "Running up walls should only allow Cementoss to reach the top of the structure if he has
    # enough space to fit by (he can run between smaller than character spaced gaps right now)"): his body (19.4 tall
    # along the surface's normal, 4.5 either side of his feet: cem_wr_body_h / _w, his run / dash ECB) needs room
    for gap, fits in ((12.0, False), (18.0, False), (21.0, True), (30.0, True)):
        w7 = World()
        w7.add_lvd(bf)
        w7.add_box(20.0, 0.11, 50.99, 47.08)
        w7.add_box(5.0, 47.08 + gap, 70.0, 47.08 + gap + 10.0)      # a block over the pillar's top, gap above it
        trail, ch, g, vm = run(path, w7, 12.0, 0.11, 1.0)
        top = bool(trail) and ch and ch[-1][0] == 0x4 and trail[-1][1] > 47.0
        check(bool(trail) and top == fits and (fits or (ch and ch[-1][0] == 0xE and
                                                         max(t[1] for t in trail) < 47.2)),
              'v3.4.2 up a pillar with a block %.0f over its top: %s (end %s at (%.2f, %.2f), highest feet %.2f)'
              % (gap, 'onto the top (Run)' if fits else 'never onto the top, drops off (Fall)', ch,
                 trail[-1][0] if trail else 0, trail[-1][1] if trail else 0, max(t[1] for t in trail) if trail else 0))
    for gap, fits in ((12.0, False), (19.0, False), (20.0, True), (30.0, True)):
        w8 = World()
        w8.add_lvd(bf)
        w8.add_box(20.0, 0.11, 50.99, 47.08)
        w8.add_box(20.0 - gap - 20.0, 0.11, 20.0 - gap, 200.0)    # a tall block behind him, gap from the pillar
        trail, ch, g, vm = run(path, w8, 20.0 - min(gap, 10.0) + 4.0, 0.11, 1.0)
        top = bool(trail) and ch and ch[-1][0] == 0x4 and trail[-1][1] > 47.0
        check(top == fits and (fits or not trail),
              'v3.4.2 a block %.0f behind him as he runs into the pillar: %s (%d frames, %s)'
              % (gap, 'up and onto the top' if fits else 'no wall run (no room for him on the wall)', len(trail), ch))
    # 8. v3.4.5 (the user: "running up walls is still broken and doesn't work"; his clip on Pokemon Stadium 2: a dash
    # into his own pillar standing on the main floor, stopped at its face, never up it). From a dash / run / its turns,
    # started 0 - 6 from the face, the stick held: the wall run starts (status 0x158) and his feet rise every frame for
    # 30 frames. On Pokemon Stadium 2's own floor (its lvd: every collision is a moving one, taken here as it stands
    # in its first form) and on a floor that rises a hair away from the wall (0.002 over 100: the game's floats; any
    # floor sloping up away from the face): v3.4.2 - v3.4.4's room check (cem_wr_fits) cast its middle ray along the
    # floor at his feet, met the floor behind him and refused every start
    ps2 = os.path.join(root, 'stage', 'lvd_only', 'melee', 'XStadium', 'param', 'XStadium_00.lvd')
    floors = []
    if os.path.exists(ps2):
        wp = World()
        wp.add_lvd(ps2, moving=True)
        wp.add_box(20.0, 0.0, 51.0, 60.0)
        floors.append(('Pokemon Stadium 2', wp, 0.0, lambda x: 0.0))
    else:
        check(False, 'v3.4.5: Pokemon Stadium 2\'s lvd (%s) missing' % ps2)
    for rise in (0.002, 0.5):
        wn = World()
        k = rise / 100.0
        wn.lines += [(-100.0, k * 120.0, 20.0, 0.0, k / math.hypot(k, 1), 1 / math.hypot(k, 1), False),
                     (51.0, 0.0, 171.0, k * 120.0, -k / math.hypot(k, 1), 1 / math.hypot(k, 1), False)]
        wn.add_box(20.0, 0.0, 51.0, 60.0)
        floors.append(('a floor rising %.3f over 100 away from the pillar' % rise, wn, 0.0,
                       (lambda k_: lambda x: k_ * (20.0 - x) if x < 20.0 else k_ * (x - 51.0))(k)))
    for fname, wld, _y, fy in floors:
        for st, sname in ((0x3, 'dash'), (0x4, 'run'), (0x7, 'dash turn'), (0x8, 'run turn')):
            for d in (0.0, 3.0, 6.0):
                for lr in (1.0, -1.0):
                    for entry in ('func_641', 'cem_wr_frame'):
                        x = 20.0 - d if lr > 0 else 51.0 + d
                        trail, ch, g, vm = run(path, wld, x, fy(x), lr, status=st, entry=entry, frames=31)
                        rising = len(trail) >= 31 and all(b[1] > a[1] + 1.0 for a, b in zip(trail[1:31], trail[2:31]))
                        check(rising, 'v3.4.5 %s: a %s %.0f from the pillar, facing %+d (%s): the wall run, his feet '
                              'up every frame for 30 frames (%d frames on it, feet %.2f -> %.2f, %s)'
                              % (fname, sname, d, lr, entry, len(trail), trail[0][1] if trail else 0,
                                 trail[-1][1] if trail else 0, ch))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


def body_path(path, world, x, y, lr, frames=500):
    """each frame of a wall run: (how far the drawn model root is from his position, how far his drawn middle is).
    The game's rules (v3.3.2): a joint 0 op 7 places the model's root at that world point until removed (op 2), else
    it is at his position; v3.3.3: the posture rotation (PostureModule 4) turns it (about its side axis, + forward);
    with the angles of his drawn up / front from the surface's normal / the way he runs"""
    vm, _g = v2_vm(path)
    vm.game = g = WallGame(world)
    g.lr = lr
    g.vars[0x0F000000], g.vars[0x0F000001] = x, y
    g.vars[0x0F000260], g.vars[0x0F000111] = lr, 0.0
    vm.g[4], vm.g[18] = 0x4, 0
    vm.changes = []
    vm.F('cem_wr_frame')
    if not vm.changes or vm.changes[-1][0] != 0x158:
        return []
    vm.changes = []
    vm.g[4], vm.g[18] = 0x158, 2
    out = []

    def frame(fn):
        n = len(g.mops)
        vm.F(fn)
        root, pitch = None, 0.0
        for m in g.mops[:]:
            if m[0] == 'trans':
                root = m[1]
            elif m[0] == 'rot':
                pitch = m[1]
            elif m[0] == 'remove':
                root, pitch = None, 0.0
        px, py = g.vars[0x0F000000], g.vars[0x0F000001]
        rx, ry = (root[0], root[1]) if root else (px, py)
        # v3.3.3: the posture rotation turns his model about its side axis, + forward (toward his facing): his up
        # (0, 1) goes to (lr sin a, cos a), his front (lr, 0) to (lr cos a, -sin a)
        a = math.radians(pitch)
        ux, uy = lr * math.sin(a), math.cos(a)
        fx, fy = lr * math.cos(a), -math.sin(a)
        mx, my = rx + ux * 11.03, ry + uy * 11.03
        hip = math.hypot(mx - px, my - py)
        nx, ny = i2f(vm.g.get(names('cem_tdx'), 0)), i2f(vm.g.get(names('cem_tdy'), 0))
        tx, ty = lr * ny, -lr * nx                          # the way he runs (cem_wr_loop's T)
        ang = lambda ax, ay, bx, by: abs(math.degrees(math.atan2(ax * by - ay * bx, ax * bx + ay * by)))  # noqa: E731
        return n, math.hypot(rx - px, ry - py), hip, ang(ux, uy, nx, ny), ang(fx, fy, tx, ty)

    frame('cem_wr_main')
    for f in range(1, frames):
        if vm.changes:
            break
        _n, droot, dmid, dup, dfwd = frame('cem_wr_loop')
        if not vm.changes:
            out.append((droot, dmid, dup, dfwd))
    return out


_NAMES = {}


def names(n):
    if not _NAMES:
        from cementoss_msc_test import names_of, SRC
        _NAMES.update(names_of(SRC)[1])
    return _NAMES[n]


if __name__ == '__main__':
    main()
