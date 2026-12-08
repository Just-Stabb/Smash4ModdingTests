#!/usr/bin/env python3
"""Giga Mac v15: solid while walking (fighters/gigamac/README.md "GigaMac v15", gigamac.c gm_solid_update) in his
compiled MSC, frame by frame: the per-frame hook's gm_solid_update run in the MSC interpreter with the position
variables mocked (him in slot 0, others in slots 1 - 3: X / Y / present, their status), GroundModule(0x2726, d) (1: his
floor ends within d ahead of him) from his floor's end.

  python3 tools/gigamac_solid_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c]

A frame here: each other fighter moves by its own speed (clamped at its wall / its floor's end: the game's own
collision), then his update (gm_solid_update: the X it writes for them is their set_pos, his own a hold), then his walk
moves him by his speed (his kinetics after his status). Checked:
- walking / dashing / running / launched (fast and very fast: past him in one frame) / airborne / tumbling fighters
  coming at him (from in front and from behind) are stopped: never on his other side, the centres never closer than
  gm_sl_w() less his own step (the one frame his move comes after his update); he is never moved back (his X never
  below last frame's);
- a standing fighter in front is pushed ahead at his walking speed; he isn't slowed by it;
- in WalkBrake (0x2) the same; in Wait / Dash / any other status nothing is moved;
- rolls (EscapeF / EscapeB, the getup / tech / trip / ledge rolls) pass through, untouched; a fighter that ends a roll
  overlapping him is put out on the side it rolled to (behind him);
- a fighter jumping over his column (its feet over gm_sl_h()) or below it passes;
- a fighter pinned against a wall: he is held (no further than his step into it), the fighter stays at the wall;
- a fighter on his floor in front near its end: never pushed past gm_sl_foot() short of the end (never off the ledge),
  he is held there; behind him (moving away from it) no ledge rule.
- v27 (the user: "make Giga Mac solid during jab"): in his jab (Attack 0x25: Jab 3, his one jab, and its repeats) the
  walk's push (18 high): walking / dashing / running fighters from either side stopped, one inside him put out, rolls
  through, platforms (21.1, 24.1) not reached; once he leaves it (Wait, a hit, a grab, the ledge, a KO) nothing is.
Exit 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as rh  # noqa: E402
from gigamac_airrun_msc_test import names  # noqa: E402

f2i, i2f = rh.f2i, rh.i2f
FAILS = []
W, BELOW, H, FOOT, STUCK = 12.0, 6.0, 18.0, 4.0, 0.5   # gigamac.c gm_sl_w / below / h (v25; v15 - v24: 30) / foot / stuck
WALK = 1.1                                             # his walking speed (about his max walk) a frame


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


class Other:
    def __init__(self, x, y=0.0, st=0x0, vx=0.0, vy=0.0, wall=None, edge=None):
        self.x, self.y, self.st, self.vx, self.vy, self.wall, self.edge = x, y, st, vx, vy, wall, edge
        self.writes = 0

    def move(self):
        nx = self.x + self.vx
        for lim in (self.wall, self.edge):           # its wall / its floor's end stop it (the game's collision)
            if lim is not None and (self.x - lim) * (nx - lim) < 0:
                nx = lim
        self.x = nx
        self.y += self.vy


class World:
    def __init__(self, x=0.0, lr=1.0, status=0x1, edge=None, wall=None):
        self.x, self.y, self.lr, self.status, self.edge, self.wall = x, 0.0, lr, status, edge, wall
        self.o = {}

    def sys(self, sid, a):
        f = i2f
        if sid == 0x15 and len(a) == 1:                                         # PostureModuleF
            return f2i({0: self.lr, 1: self.x, 2: self.y}.get(a[0], 0.0))
        if sid == 0x17 and len(a) == 2 and a[0] == 0 and 0x0F000000 <= a[1] < 0x0F000400:
            i = a[1]
            if 0x0F000020 <= i < 0x0F000040:
                sl, q = divmod(i - 0x0F000020, 4)
                if sl == 0:
                    return f2i((self.x, self.y, 0.0, self.lr)[q])
                o = self.o.get(sl)
                return f2i(0.0 if o is None else (o.x, o.y, 0.0, 1.0)[q])
            if 0x0F0000A0 <= i < 0x0F000100 and (i - 0x0F0000A0) % 8 == 2:
                sl = (i - 0x0F0000A0) // 8 - 3
                if sl == 0:
                    return f2i(float(self.status))
                o = self.o.get(sl)
                return f2i(float(o.st) if o else 0.0)
            return f2i(0.0)
        if sid == 0x16 and len(a) == 3 and a[0] == 0 and 0x0F000000 <= a[2] < 0x0F000400:
            i, v = a[2], f(a[1])
            if i == 0x0F000000:
                self.x = v
            elif 0x0F000020 <= i < 0x0F000040 and (i - 0x0F000020) % 4 == 0:
                sl = (i - 0x0F000020) // 4
                o = self.o[sl]
                o.x = v
                o.writes += 1
                if o.wall is not None and (v - o.wall) * (o.wall - self.x) > 0:
                    o.x = o.wall                         # set_pos into a wall: the game's collision puts it back
            return 0
        if sid == 0x1A and a and a[0] == 0x2726:                                 # GroundModule: the floor ends within d
            d = f(a[1])
            return int(self.edge is not None and (self.edge - self.x) * self.lr <= d)
        return 0


class Sim:
    def __init__(self, path, cpath, **kw):
        fns, gls = names(cpath)
        self.vm = rh.VM(path)
        self.fn = {n: self.vm.m.scripts[i] for i, n in enumerate(fns)}
        self.gi = {n: i for i, n in enumerate(gls)}
        self.w = World(**kw)
        self.vm.game = self.w
        self.speed = WALK

    def gset(self, n, v):
        self.vm.g[self.gi[n]] = v & 0xFFFFFFFF

    def frame(self):
        w = self.w
        for o in w.o.values():
            o.move()
        self.gset('global4', w.status)
        self.vm.steps = 0
        self.vm.call(self.fn['gm_solid_update'], [])
        x0 = w.x
        nx = w.x + self.speed * w.lr if w.status in (0x1, 0x2) else w.x
        if w.edge is not None and (nx - w.edge) * w.lr > 0:
            nx = w.edge                                   # his Walk's cliff stop (v10)
        w.x = nx
        return x0

    def run(self, n):
        out = []
        for _ in range(n):
            before = self.w.x
            upd = self.frame()
            out.append(dict(x=self.w.x, upd=upd, before=before, o={k: (o.x, o.y) for k, o in self.w.o.items()}))
        return out


def gaps(tr, sl):
    """the centre spacing after his update (the set_pos) and at the frame's end"""
    return [abs(r['o'][sl][0] - r['x']) for r in tr]


def blocked(c, label, o, frames=60, status=0x1, lr=1.0):
    s = Sim(MSC, c, lr=lr, status=status)
    s.w.o[1] = o
    side0 = 1 if o.x > 0 else -1
    tr = s.run(frames)
    side_ok = all((r['o'][1][0] - r['upd']) * side0 > 0 for r in tr)
    g = min(gaps(tr, 1))
    back = min((tr[k]['upd'] - tr[k - 1]['upd']) * lr for k in range(1, len(tr)))
    check('%s: stopped on its side (never past him), centres >= %.1f less his step (min %.2f), he never moved back '
          '(behind the last frame\'s X)' % (label, W, g), side_ok and g >= W - WALK - 1e-4 and back >= -1e-5,
          'his least advance %.3f' % back)
    return s, tr


def main():
    global MSC
    a = sys.argv[1:]
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    MSC = a[0]
    c = a[1] if len(a) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    print('== blocked: coming at him')
    blocked(c, 'a walking fighter from in front (Walk 0x1, 1.0 a frame)', Other(40.0, st=0x1, vx=-1.0))
    blocked(c, 'a dashing fighter from in front (Dash 0x3, 2.2)', Other(40.0, st=0x3, vx=-2.2))
    blocked(c, 'a running fighter from behind (Run 0x4, 2.0), he walks away', Other(-40.0, st=0x4, vx=2.0))
    blocked(c, 'a launched fighter (DamageFly 0x47, 6 a frame)', Other(60.0, st=0x47, vx=-6.0))
    blocked(c, 'a very fast launched fighter (DamageFlyRoll 0x48, 25 a frame: past him in one frame)',
            Other(60.0, st=0x48, vx=-25.0))
    blocked(c, 'an airborne fighter at his chest height (Fall 0xE, 10 up, drifting 1.2)', Other(40.0, y=10.0, st=0xE,
                                                                                              vx=-1.2))
    blocked(c, 'a tumbling fighter (DamageFall 0x5B, 3 up)', Other(40.0, y=3.0, st=0x5B, vx=-1.5))
    blocked(c, 'in WalkBrake (0x2): a dashing fighter', Other(40.0, st=0x3, vx=-2.2), status=0x2)
    blocked(c, 'facing left: a walking fighter from in front', Other(-40.0, st=0x1, vx=1.0), lr=-1.0)
    s, tr = blocked(c, 'a fighter walking into him head on, both pressing', Other(20.0, st=0x1, vx=-1.0), frames=80)
    held = tr[-1]['x'] - tr[-30]['x']
    print('     (both pressing: he holds his ground, %.2f in the last 30 frames; it walks in place)' % held)
    print('== pushed: a standing fighter in front')
    s = Sim(MSC, c)
    s.w.o[1] = Other(20.0, st=0x0)
    tr = s.run(60)
    pushed = [r for r in tr if s.w.o[1].writes]
    adv = tr[-1]['x'] - tr[-21]['x']
    check('a standing fighter (Wait) is pushed ahead at his speed, he isn\'t slowed (%.2f in 20 frames, his %.2f)'
          % (adv, 20 * WALK), abs(adv - 20 * WALK) < 1e-3 and abs(tr[-1]['o'][1][0] - tr[-1]['upd'] - W) < 1e-4 and
          pushed, 'its gap after his update %.3f' % (tr[-1]['o'][1][0] - tr[-1]['upd']))
    s = Sim(MSC, c)
    s.w.o[1] = Other(5.0, st=0x0)
    tr = s.run(3)
    check('already overlapping on his walk\'s first frame (5 in front): put out in front at %.0f' % W,
          abs(tr[0]['o'][1][0] - tr[0]['upd'] - W) < 1e-4)
    s = Sim(MSC, c)
    s.w.o[1] = Other(-5.0, st=0x0)
    tr = s.run(3)
    check('already overlapping behind: put out behind', abs(tr[0]['o'][1][0] - tr[0]['upd'] + W) < 1e-4)
    for st, name in ((0x0, 'Wait'), (0x3, 'Dash'), (0x4, 'Run'), (0x1E, 'GuardDamage'), (0x16, 'Landing')):
        s = Sim(MSC, c, status=st)
        s.w.o[1] = Other(5.0, st=0x0)
        s.run(5)
        check('him in %s (0x%X): nothing moved' % (name, st), s.w.o[1].writes == 0 and s.w.o[1].x == 5.0)
    print('== passing through')
    for st, name in ((0x20, 'EscapeF'), (0x21, 'EscapeB'), (0x55, 'the getup roll'), (0x65, 'the tech roll'),
                     (0x88, 'a trip roll'), (0x89, 'the other trip roll'), (0x77, 'the ledge roll')):
        s = Sim(MSC, c)
        o = s.w.o[1] = Other(20.0, st=st, vx=-2.0)
        tr = s.run(20)
        check('%s (0x%X) from in front passes through him, untouched' % (name, st),
              o.writes == 0 and tr[-1]['o'][1][0] < tr[-1]['x'] - W)
    s = Sim(MSC, c)
    o = s.w.o[1] = Other(14.0, st=0x20, vx=-2.0)
    s.run(9)
    o.st, o.vx = 0x0, 0.0
    tr = s.run(3)
    check('a roll that ends overlapping him (%.1f from his centre, past it): put out behind him, the side it rolled to'
          % (o.x - tr[0]['upd']), tr[-1]['o'][1][0] < tr[-1]['upd'] - W + 1e-4, '%.2f' % (tr[-1]['o'][1][0] -
                                                                                       tr[-1]['upd']))
    s = Sim(MSC, c)
    o = s.w.o[1] = Other(30.0, y=H + 2.0, st=0xE, vx=-2.0)
    tr = s.run(40)
    check('a fighter over his column (its feet %.0f up) passes over' % (H + 2), o.writes == 0 and o.x < tr[-1]['x'])
    # v25: the common stages' lowest platforms (their .lvd: Lylat Cruise's sides 21.1 over the main floor, Kalos' hilts
    # 23.9, Battlefield 24.1): a fighter standing there, ahead of him or right over him, is never pushed; on his floor,
    # standing / crouching (Squat 0x6, SquatWait 0x7) / a short fighter (its feet are what counts: at his) still is
    for py in (21.1, 23.9, 24.1):
        for ox, what in ((16.0, 'ahead of him'), (0.0, 'right over him')):
            s = Sim(MSC, c)
            o = s.w.o[1] = Other(ox, y=py, st=0x0)
            s.run(30)
            check('v25: a fighter standing on a platform %g over his floor, %s: not pushed' % (py, what), o.writes == 0)
    for st, what in ((0x0, 'standing'), (0x6, 'crouching (Squat)'), (0x7, 'crouching (SquatWait)')):
        s = Sim(MSC, c)
        o = s.w.o[1] = Other(16.0, st=st)
        tr = s.run(30)
        check('v25: a fighter on his floor in front, %s (feet at his, as a short one\'s): still pushed ahead' % what,
              o.writes > 0 and o.x >= tr[-1]['x'] + W - 1.5, '%d writes, %.1f ahead' % (o.writes, o.x - tr[-1]['x']))
    s = Sim(MSC, c)
    o = s.w.o[1] = Other(30.0, y=-(BELOW + 3.0), st=0x1, vx=-1.0)
    tr = s.run(40)
    check('a fighter on a floor %.0f below his passes under' % (BELOW + 3), o.writes == 0 and o.x < tr[-1]['x'])
    for st, name in ((0x3F, 'held (CapturePulled)'), (0x73, 'on the ledge'), (0xB1, 'KO\'d'), (0xB2, 'respawning')):
        s = Sim(MSC, c)
        o = s.w.o[1] = Other(5.0, st=st)
        s.run(5)
        check('a fighter %s (0x%X): not moved' % (name, st), o.writes == 0)
    s = Sim(MSC, c)
    o = s.w.o[1] = Other(5.0, st=0x14D)
    s.run(2)
    check('a taunting fighter (0x14D) is solid', o.writes > 0)
    print('== walls and ledges')
    s = Sim(MSC, c)
    o = s.w.o[1] = Other(20.0, st=0x0, wall=26.0)
    tr = s.run(40)
    stop = tr[-1]['x']
    g = min(gaps(tr, 1))
    # (the wall is found by the fighter not staying where it was put: the first frame there he is one step deeper, and
    # the hold needs it gm_sl_stuck() deeper than his own advance: at most two steps and that)
    check('a fighter against a wall (26) in front: he is held, no deeper than two steps + %.1f (centres >= %.1f: min '
          '%.2f), it stays at the wall' % (STUCK, W - 2 * WALK - STUCK, g), g >= W - 2 * WALK - STUCK - 1e-4 and
          o.x == 26.0 and
          abs(tr[-1]['x'] - tr[-10]['x']) <= WALK + 1e-4, 'he stops at %.2f' % stop)
    for edge in (30.0, 21.0):
        s = Sim(MSC, c, edge=edge)
        o = s.w.o[1] = Other(18.0, st=0x0, edge=edge)
        tr = s.run(60)
        past = max(r['o'][1][0] for r in tr)
        g = min(gaps(tr, 1))
        start = 18.0
        check('a fighter standing at %.0f in front, its floor ending at %.0f: never pushed past %.0f short of it (or '
              'where it stood, if nearer: most %.2f), never pulled in, never off; he held (centres >= %.1f: min %.2f)'
              % (start, edge, FOOT, past, W - 2 * WALK - STUCK, g),
              past <= max(edge - FOOT, start) + 1e-3 and min(r['o'][1][0] for r in tr) >= start - 1e-4 and
              g >= W - 2 * WALK - STUCK - 1e-4)
    s = Sim(MSC, c, lr=1.0)
    s.w.edge = None
    o = s.w.o[1] = Other(-10.0, st=0x0, edge=-30.0)
    tr = s.run(5)
    check('behind him (he walks away from it): pushed out behind on the first frame, then left (he walks away)',
          abs(tr[0]['o'][1][0] - tr[0]['upd'] + W) < 1e-4 and o.writes == 1)
    print('== v27: solid in the jab (Attack 0x25: Jab 3 and its repeats)')
    blocked(c, 'v27 jab: a walking fighter from in front', Other(40.0, st=0x1, vx=-1.0), status=0x25)
    blocked(c, 'v27 jab: a dashing fighter from in front (Dash 2.2)', Other(40.0, st=0x3, vx=-2.2), status=0x25)
    blocked(c, 'v27 jab: a running fighter from behind (Run 2.0)', Other(-40.0, st=0x4, vx=2.0), status=0x25)
    blocked(c, 'v27 jab facing left: a dashing fighter from in front', Other(-40.0, st=0x3, vx=2.2), status=0x25,
            lr=-1.0)
    s = Sim(MSC, c, status=0x25)
    o = s.w.o[1] = Other(5.0, st=0x0)
    tr = s.run(3)
    check('v27 jab: a fighter standing inside him is put out in front (%.0f)' % W, abs(o.x - tr[-1]['upd'] - W) < 1e-4)
    for py in (21.1, 24.1):
        s = Sim(MSC, c, status=0x25)
        o = s.w.o[1] = Other(10.0, y=py, st=0x0)
        s.run(20)
        check('v27 jab: a fighter on a platform %g over his floor: not pushed (the walk\'s height, 18)' % py,
              o.writes == 0)
    s = Sim(MSC, c, status=0x25)
    o = s.w.o[1] = Other(20.0, st=0x20, vx=-2.0)
    tr = s.run(20)
    check('v27 jab: a roll passes through', o.writes == 0 and tr[-1]['o'][1][0] < tr[-1]['x'] - W)
    for st, name in ((0x0, 'Wait (the jab over)'), (0x45, 'Damage (hit out of it)'), (0x3B, 'Catch (a grab)'),
                     (0x73, 'CliffWait (the ledge)'), (0xB1, 'Dead (KO)')):
        s = Sim(MSC, c, status=0x25)
        o = s.w.o[1] = Other(30.0, st=0x3, vx=-2.2)
        s.run(14)
        w0 = o.writes
        s.w.status = st
        s.run(10)
        check('v27 jab (it blocked a dash: %d frames held off) then %s (0x%X): no longer solid (the dash passes, not '
              'moved)' % (w0, name, st), w0 > 0 and o.writes == w0 and o.x < s.w.x,
              'writes %d -> %d, at %.1f' % (w0, o.writes, o.x))
    print('== two others at once')
    s = Sim(MSC, c)
    s.w.o[1] = Other(40.0, st=0x3, vx=-2.2)
    s.w.o[2] = Other(-30.0, st=0x1, vx=1.0)
    s.w.o[3] = Other(25.0, st=0x20, vx=-2.0)
    tr = s.run(50)
    check('a dash in front and a walk behind blocked, a roll through, together',
          all(r['o'][1][0] - r['upd'] >= W - WALK - 1e-4 and r['upd'] - r['o'][2][0] >= W - WALK - 1e-4 for r in tr)
          and s.w.o[3].writes == 0 and tr[-1]['o'][3][0] < tr[-1]['x'])
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
