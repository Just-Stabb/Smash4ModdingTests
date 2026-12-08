#!/usr/bin/env python3
"""Spirit Bomb (Lucario) and Super Spirit Bomb (Mega Lucario): the built scripts run in tools/rolloff_hold_test.py's MSC
interpreter (the weapons' statuses frame by frame, the fighters' functions), the modules stubbed (a small world: 8
player slots' position variables, hitstun, status, kind, motion frame; the ball's place / scale / VARs / contacts),
and the built ACMD read back.

  python3 tools/lucario_spiritbomb_test.py [PKG_DIR]

Without PKG_DIR the four scripts are compiled from fighters/lucario[m]/(lucario[m].c, weapons/auraball.c) and only
the MSC checks run; with it (tools/lucario_spiritbomb_build.py's OUT_DIR) the ACMD checks run too. Exits 1 on a failure.
"""
import math
import os
import re
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rolloff_hold_test as R  # noqa: E402

f2i, i2f, s32 = R.f2i, R.i2f, R.s32
FAILS = []
COUNT = [0]
CF3 = 0xF31                                     # callFunc3 rewritten into a syscall
SV = 139.3                                      # Smashville's main platform (XVillage00.lvd COL_00_Floor01)
LUCARIO, MEGA, KIRBY = 0x1E, 0x3D, 0x08
NSPECIAL = 0x152
BLAST = (-240.0, 240.0, 200.0, -140.0)          # left, right, top, bottom


def check(what, ok, detail=''):
    COUNT[0] += 1
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, (': ' + str(detail)) if detail != '' and not ok else ''))
    if not ok:
        FAILS.append(what)


def names_of(text):
    fns = re.findall(r'^(?:void|int|float)\s+(\w+)\s*\(', text, re.M)
    gls = re.findall(r'^(?:int|float)\s+(\w+);', text, re.M)
    return {n: i for i, n in enumerate(fns)}, {n: i for i, n in enumerate(gls)}


def compile_msc(src, out):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x',
                        os.path.join(HERE, 'mscinfo.xml'), src, '-o', out], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


class VM(R.VM):
    """callFunc3 (op 0x31) registers the loop (a syscall CF3 with the function's address last) instead of running it;
    calls to the intercepted scripts go to their Python stand-ins"""

    def __init__(self, path):
        R.VM.__init__(self, path)
        self.stand_in = {}
        for s in self.m.scripts:
            for c in s.cmds:
                if c.command == 0x31:
                    c.command, c.parameters = 0x2D, [c.parameters[0] + 1, CF3]

    def call(self, script, args=()):
        f = self.stand_in.get(id(script))
        if f is not None:
            return f(*args)
        return R.VM.call(self, script, args)


class Prog:
    def __init__(self, mscsb, csrc, game):
        self.vm = VM(mscsb)
        self.fns, self.gls = names_of(open(csrc).read())
        assert len(self.fns) == len(self.vm.m.scripts), (len(self.fns), len(self.vm.m.scripts))
        self.vm.game = game

    def fn(self, n):
        return self.vm.m.scripts[self.fns[n]]

    def run(self, n, *args):
        r = self.vm.call(self.fn(n), [a if isinstance(a, int) else f2i(a) for a in args])
        return r

    def runf(self, n, *args):
        return i2f(self.run(n, *args) or 0)

    def G(self, n):
        return s32(self.vm.g.get(self.gls[n], 0))

    def GF(self, n):
        return i2f(self.vm.g.get(self.gls[n], 0))

    def setG(self, n, v):
        self.vm.g[self.gls[n]] = v if isinstance(v, int) else f2i(v)

    def stub(self, name, f):
        self.vm.stand_in[id(self.fn(name))] = f


# ---------------------------------------------------------------- the world (weapon side)
class Slot:
    def __init__(self, x=0.0, y=0.0, face=1.0, status=0, kind=0x10, frame=0.0):
        self.x, self.y, self.face, self.status, self.kind, self.frame = x, y, face, status, kind, frame
        self.hitstun, self.push, self.vars = 0.0, 0.0, {}


class World:
    def __init__(self):
        self.slots = {}

    def var(self, i):
        if 0x0F000020 <= i < 0x0F000040:
            s = self.slots.get((i - 0x0F000020) // 4)
            if s is None:
                return 0.0
            return (s.x, s.y, 0.0, s.face)[(i - 0x0F000020) % 4]
        if 0x0F000058 <= i < 0x0F000098 and (i - 0x0F000058) % 8 == 0:
            s = self.slots.get((i - 0x0F000058) // 8)
            return s.hitstun if s else 0.0
        if 0x0F0000BA <= i < 0x0F0000FA:
            s = self.slots.get((i - 0x0F0000BA) // 8)
            q = (i - 0x0F0000BA) % 8
            if s is None:
                return 0.0
            return {0: float(s.status), 1: 0.0, 2: s.frame, 3: float(s.kind), 4: 0.0, 5: s.push}.get(q, 0.0)
        return None

    def set_var(self, i, v):
        if 0x0F000020 <= i < 0x0F000040:
            s = self.slots.get((i - 0x0F000020) // 4)
            if s is not None:
                q = (i - 0x0F000020) % 4
                if q == 0:
                    s.x = v
                elif q == 1:
                    s.y = v
            return True
        if 0x0F000058 <= i < 0x0F000098 and (i - 0x0F000058) % 8 == 0:
            s = self.slots.get((i - 0x0F000058) // 8)
            if s:
                s.hitstun = v
            return True
        if 0x0F0000BF <= i < 0x0F0000FF and (i - 0x0F0000BF) % 8 == 0:
            s = self.slots.get((i - 0x0F0000BF) // 8)
            if s:
                s.push = v
            return True
        if 0x0F000340 <= i < 0x0F000380:
            s = self.slots.get((i - 0x0F000340) // 8)
            if s:
                s.vars[0x0F000318 + (i - 0x0F000340) % 8] = v
            return True
        return False


class Ball:
    """the weapon's modules"""

    def __init__(self, world, x=0.0, y=0.0, face=1.0, aura=1.0, cmax=90):
        self.w = world
        self.x, self.y, self.z, self.face, self.scale, self.aura = x, y, 0.0, face, 1.0, aura
        self.vars, self.ints = {}, {0x10000007: 0, 0x1000000B: cmax}
        self.contact = 0
        self.wall = False
        self.removed = False
        self.loop = None
        self.status = 0
        self.modes = []
        self.ground_calls = set()
        self.prog = None

    def sys(self, sid, a):
        if sid == CF3:
            self.loop = a[-1]
            return 0
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            i = a[1]
            if i == 0x9:
                return f2i(self.aura)
            if 0x0F000300 <= i < 0x0F000320:
                return f2i(self.vars.get(i, 0.0))
            v = self.w.var(i)
            return f2i(v if v is not None else 0.0)
        if sid == 0x16:
            if a[0] == 0 and len(a) == 3:
                v, i = i2f(a[1]), a[2]
                if 0x0F000300 <= i < 0x0F000320:
                    self.vars[i] = v
                else:
                    self.w.set_var(i, v)
                return 0
            if a[0] == 6 and len(a) == 2:
                return self.ints.get(a[1], 0)
            if a[0] == 7 and len(a) == 3:
                self.ints[a[2]] = s32(a[1])
                return 0
            return 0
        if sid == 0x15:
            return f2i({0: self.face, 1: self.x, 2: self.y, 3: self.z, 7: self.scale}.get(a[0], 0.0))
        if sid == 0x14:
            if a[0] == 3:
                self.x, self.y, self.z = i2f(a[1]), i2f(a[2]), i2f(a[3])
            elif a[0] == 0x2713:
                self.scale = i2f(a[1])
            return 0
        if sid == 0x2E:
            if a[0] == 0x2726:
                return int(bool(self.contact & a[1]))
            return 0
        if sid == 0x12 and a and a[0] == 1:
            self.modes.append(self.vars.get(0x0F000300, 0.0))
            return 0
        if sid == 0x18 and a and a[0] == 3:
            self.status = a[1]
            self.prog.run({0: self.main0, 1: self.main1, 2: self.main2}[a[1]])
            return 0
        if sid == 0x21 and a and a[0] == 9:
            self.removed = True
            return 0
        if sid == 0x1A:
            self.ground_calls.add(a[0])
            if a[0] == 0x2722:
                return int(self.wall)
            return 0
        if sid == 0x2C:
            return f2i(BLAST[a[0]])
        return 0

    @property
    def mode(self):
        return self.vars.get(0x0F000300, 0.0)

    def frame(self, contact=0):
        self.contact = contact
        if self.loop and not self.removed:
            self.prog.vm.call(self.prog.vm.at[self.loop])
        self.contact = 0


def weapon(form, mscsb, world, owner_slot, ball_kw):
    b = Ball(world, **ball_kw)
    p = Prog(mscsb, os.path.join(ROOT, 'fighters', form, 'weapons', 'auraball.c'), b)
    b.prog = p
    pre = 'sb_' if form == 'lucario' else 'ssb_'
    b.main0, b.main1, b.main2 = pre + 'haved_main', pre + 'charge_main', pre + 'shoot_main'
    for n in ('func_48', 'func_52', 'func_59'):
        p.stub(n, lambda *a, n=n: b.__dict__.setdefault('vanilla', []).append(n))
    p.run(b.main0)
    return b, p


# ---------------------------------------------------------------- Spirit Bomb
def sb_tests(mscsb):
    print('--- Spirit Bomb (the ball)')
    w = World()
    w.slots[0] = Slot(0.0, 0.0, 1.0, NSPECIAL, LUCARIO)
    b, p = weapon('lucario', mscsb, w, 0, dict(x=6.0, y=10.0))
    check('made at Lucario in his neutral special: Spirit Bomb (sb_mode 1)', p.G('sb_mode') == 1 and p.G('sb_owner') == 0)
    # the stages
    lv = {c: p.run('sb_level_of', c, 90) for c in (0, 22, 23, 44, 45, 67, 68, 89, 90)}
    check('stages by the charge: < 1/4 1, 1/4 2, 1/2 3, 3/4 4, full 5', lv == {0: 1, 22: 1, 23: 2, 44: 2, 45: 3,
                                                                          67: 3, 68: 4, 89: 4, 90: 5}, lv)
    hits = [p.run('sb_hits_of', k) for k in range(1, 6)]
    check('hits a stage (the final one included): 5 at the lowest, more each stage', hits[0] == 5 and all(
        hits[k + 1] > hits[k] for k in range(4)), hits)
    # the hand: no hitbox, slowed charge
    p.run(b.main1)
    check('in his hand: VAR_0 1 (its ACMD block has no hitbox)', b.mode == 1.0)
    for _ in range(113):
        b.frame()
    check('the charge in his hand: 112.5 frames to full (90 / 1.25)', b.ints[0x10000007] == 90, b.ints[0x10000007])
    b2, p2 = weapon('lucario', mscsb, w, 0, dict(x=6.0, y=10.0))
    p2.run(b2.main1)
    for _ in range(56):
        b2.frame()
    check('half way: charge 44 (56 / 1.25)', b2.ints[0x10000007] == 44, b2.ints[0x10000007])
    # Kirby's copy: vanilla
    wk = World()
    wk.slots[1] = Slot(0.0, 0.0, 1.0, NSPECIAL, KIRBY)
    bk, pk = weapon('lucario', mscsb, wk, 1, dict(x=6.0, y=10.0))
    pk.run(bk.main1)
    pk.run(bk.main2)
    check("Kirby's copy (kind 8): the vanilla scripts (func_48 / 52 / 59), VAR_0 0", pk.G('sb_mode') == 0 and
          bk.__dict__.get('vanilla') == ['func_48', 'func_52', 'func_59'] and bk.mode == 0.0, bk.__dict__.get('vanilla'))

    def shot(stage_c, aura=1.0, face=1.0, scale=2.0, target=None, slots=None):
        wd = World()
        wd.slots[0] = Slot(0.0, 0.0, face, NSPECIAL, LUCARIO)
        if target:
            wd.slots[1] = Slot(*target)
        for k, s in (slots or {}).items():
            wd.slots[k] = s
        bb, pp = weapon('lucario', mscsb, wd, 0, dict(x=6.0 * face, y=10.0, face=face, aura=aura))
        pp.run(bb.main1)
        bb.ints[0x10000007] = stage_c
        bb.scale = scale
        pp.run(bb.main2)
        return wd, bb, pp

    wd, bb, pp = shot(90, aura=1.0)
    check('the shot: back into status 1 (never removed by a hit), flying (VAR_0 2)', bb.status == 1 and bb.mode == 2.0)
    check('straight: no vertical speed at the release', pp.GF('sb_vy') == 0.0)
    check('size: the shot\'s own scale (charge and aura, Aura Sphere\'s) x 1.15', abs(bb.scale - 2.3) < 1e-4, bb.scale)
    check('VAR_1 (its radius) = 2.2 x its scale', abs(bb.vars[0x0F000301] - 2.2 * 2.3) < 1e-3)
    sp = {}
    for a in (0.66, 1.0, 1.8):
        _, b3, p3 = shot(90, aura=a)
        sp[a] = p3.GF('sb_vx')
    check('speed with the aura: x (0.85 + 0.15 aura), stage 5 1.8 at aura 1', abs(sp[1.0] - 1.8) < 1e-4 and
          sp[0.66] < sp[1.0] < sp[1.8], sp)
    _, b4, p4 = shot(90, face=-1.0)
    check('thrown the way he faces (left)', p4.GF('sb_vx') < 0)
    speeds = []
    for c in (0, 23, 45, 68, 90):
        _, b5, p5 = shot(c)
        speeds.append(round(p5.GF('sb_vx'), 3))
    check('faster each stage', all(speeds[k + 1] > speeds[k] for k in range(4)), speeds)

    # tracking: an opponent 30 over the line far away; the X travelled before its vertical speed moves
    starts, turns = [], []
    for c in (0, 23, 45, 68, 90):
        wd, b6, p6 = shot(c, target=(400.0, 40.0, -1.0, 0, 0x10))
        x0 = b6.x
        start = None
        vys = []
        for _ in range(250):
            xb = b6.x
            b6.frame()
            vy = p6.GF('sb_vy')
            vys.append(vy)
            if start is None and vy != 0.0:
                start = xb - x0                 # where it was when it began to curve
            if b6.removed or p6.G('sb_phase') != 1:
                break
        starts.append(start)
        d = [vys[k + 1] - vys[k] for k in range(len(vys) - 1) if vys[k + 1] != vys[k]]
        turns.append(round(max(d), 3) if d else None)
    expect = [None, 0.5 * SV, 0.3 * SV, 0.15 * SV, 0.02 * SV]
    ok = starts[0] is None and all(starts[k] is not None and expect[k] <= starts[k] <= expect[k] + 1.9
                                   for k in range(1, 5))
    check('tracking from the X travelled: none, then 69.65 (half Smashville), 41.8, 20.9, 2.8 units', ok, starts)
    check('the turn a frame grows with the stage (0.03, 0.03, 0.06, 0.1, 0.2)', turns[0] is None and
          turns[1:] == [0.03, 0.06, 0.1, 0.2], turns)

    # hits, the latch, the lift, the final hit
    for c, lvn in ((0, 1), (45, 3), (90, 5)):
        wd, b7, p7 = shot(c, target=(30.0, 2.0, -1.0, 0, 0x10))
        b7.x, b7.y = 28.0, 10.0
        nh = p7.run('sb_hits_of', lvn)
        hits_done, held, stun, ys = 0, True, True, []
        b7.frame(contact=2)
        hits_done += 1
        f = 0
        while b7.mode == 2.0 and f < 200:
            f += 1
            c2 = 2 if f % 6 == 0 else 0
            if c2:
                hits_done += 1
            b7.frame(contact=c2)
            v = wd.slots[1]
            held &= abs(v.x - b7.x) < 1e-3 and abs(v.y - (b7.y - 8.0)) < 1e-3
            stun &= v.hitstun >= 14.0
            ys.append(b7.y)
        check('stage %d: %d small hits, then the final one (%d in all)' % (lvn, nh - 1, nh),
              b7.mode == 3.0 and hits_done == nh - 1, (b7.mode, hits_done))
        check('stage %d: the fighter held at its centre, hitstun kept >= 14' % lvn, held and stun)
        check('stage %d: lifted %.1f a hit (it rises to it over 3 frames)' % (lvn, p7.runf('sb_lift_of', lvn)),
              abs(p7.GF('sb_ty') - 10.0 - (nh - 1) * p7.runf('sb_lift_of', lvn)) < 1e-3 and
              all(ys[k + 1] >= ys[k] for k in range(len(ys) - 1)), p7.GF('sb_ty'))
        s0 = b7.scale
        for _ in range(3):
            b7.frame()
        check('stage %d: the final hit grows the ball and its hitbox x1.6 (detached: not held)' % lvn,
              abs(b7.scale - 2.3 * 1.6) < 1e-3 and abs(b7.vars[0x0F000301] - 2.2 * 2.3 * 1.6) < 1e-2, (s0, b7.scale))
        wd.slots[1].x += 20.0
        b7.frame()
        check('stage %d: then the burst (VAR_0 4), removed after it' % lvn, b7.mode == 4.0 and
              abs(wd.slots[1].x - b7.x) > 10)
        for _ in range(30):
            b7.frame()
        check('stage %d: removed' % lvn, b7.removed)
    lifts = [p.runf('sb_lift_of', k) for k in range(1, 6)]
    check('the small hits lift more each stage', all(lifts[k + 1] > lifts[k] for k in range(4)), lifts)
    # shield, absorb, wall, life
    wd, b8, p8 = shot(90, target=(30.0, 2.0, -1.0, 27, 0x10))
    b8.frame(contact=4)
    check('a shield: its one small hit, then a small pop (VAR_0 5), its hitbox gone', b8.mode == 5.0)
    for _ in range(13):
        b8.frame()
    check('a shield: removed 12 frames later', b8.removed)
    wd, b9, p9 = shot(90)
    b9.frame(contact=16)
    check('absorbed (an absorber: kind 16): removed', b9.removed)
    wd, b10, p10 = shot(0)
    for _ in range(101):
        b10.frame()
    check('its life (100 frames), then the fizzle (VAR_0 6)', b10.mode == 6.0)
    wd, b11, p11 = shot(0)
    b11.wall = True
    b11.frame()
    check('a wall: the fizzle', b11.mode == 6.0)


# ---------------------------------------------------------------- Super Spirit Bomb (the bomb)
def ssb_tests(mscsb):
    print('--- Super Spirit Bomb (the bomb)')

    def made(opponents, mega=(0.0, 0.0, 1.0), slot=0):
        w = World()
        w.slots[slot] = Slot(mega[0], mega[1], mega[2], NSPECIAL, MEGA, frame=76.0)
        for k, s in opponents.items():
            w.slots[k] = s
        b, p = weapon('lucariom', mscsb, w, slot, dict(x=mega[0], y=mega[1] + 10.0))
        p.run(b.main2)
        return w, b, p

    w, b, p = made({1: Slot(-80.0, 30.0)})
    check('made at Mega Lucario in his neutral special (kind 0x3D): Super Spirit Bomb', p.G('sb_mode') == 1)
    check('the shot takes it back into status 1, forming (VAR_0 7: no hitbox)', b.status == 1 and b.mode == 7.0)
    check('no native growth (int 7 = int 0xB)', b.ints[0x10000007] == b.ints[0x1000000B])
    w.slots[0].frame = 120.0
    b.frame()
    check('forming over him: 7.5 m up, 1.5 m ahead (37.8, 7.56 units)', abs(b.x - 7.56) < 1e-3 and
          abs(b.y - 37.8) < 1e-3, (b.x, b.y))
    check('growing: scale at his frame 120 = 0.1 + 0.9 x 44 / 103', abs(b.scale - (0.1 + 0.9 * 44 / 103.0)) < 1e-3,
          b.scale)
    w.slots[0].frame = 179.0
    b.frame()
    vx, vy = p.GF('ssb_vx'), p.GF('ssb_vy')
    dx, dy = -80.0 - 7.56, 38.0 - 37.8
    ang = math.degrees(math.atan2(vy, vx))
    check('thrown at his frame 179 toward the nearest opponent, any direction (behind him here)',
          b.mode == 8.0 and abs(ang - math.degrees(math.atan2(dy, dx))) < 0.5, (b.mode, ang))
    check('its speed 1.25 a frame', abs(math.hypot(vx, vy) - 1.25) < 1e-4)
    # the nearest: of two
    w2, b2, p2 = made({1: Slot(200.0, 0.0), 2: Slot(0.0, 150.0), 3: Slot(-60.0, 100.0, status=0xB1)})
    w2.slots[0].frame = 179.0
    b2.frame()
    check('aimed at the nearest (up here), a KO\'d one (Dead) skipped', p2.G('ssb_target') == 2 and
          p2.GF('ssb_vy') > 1.2, p2.G('ssb_target'))
    # it fizzles when he leaves the move first
    w3, b3, p3 = made({1: Slot(100.0, 0.0)})
    w3.slots[0].status = 0x47
    b3.frame()
    check('he is hit before the throw: it fizzles (VAR_0 11), then gone, his cooldown told', b3.mode == 11.0)
    for _ in range(17):
        b3.frame()
    check('...removed, VAR_31 (SLOT1_SHARED_7) = 1', b3.removed and w3.slots[0].vars.get(0x0F00031F) == 1.0)
    # homing: a target behind it after the throw; the turn
    w4, b4, p4 = made({1: Slot(150.0, 37.8)})
    w4.slots[0].frame = 179.0
    b4.frame()
    w4.slots[1].x, w4.slots[1].y = -150.0, 37.8 - 8.0
    v0 = (p4.GF('ssb_vx'), p4.GF('ssb_vy'))
    path, dv = [], []
    for _ in range(12):
        pv = (p4.GF('ssb_vx'), p4.GF('ssb_vy'))
        b4.frame()
        nv = (p4.GF('ssb_vx'), p4.GF('ssb_vy'))
        dv.append(math.hypot(nv[0] - pv[0], nv[1] - pv[1]))
        path.append((round(b4.x, 2), round(b4.y, 2)))
    check('homing: the turn a frame at most its own speed (|dv| <= 1.25), its speed kept',
          max(dv) <= 1.25 + 1e-4 and abs(math.hypot(p4.GF('ssb_vx'), p4.GF('ssb_vy')) - 1.25) < 1e-4, max(dv))
    check('homing: turned round toward a target behind it within 3 frames', p4.GF('ssb_vx') < -1.2 and v0[0] > 1.2,
          path[:4])
    # re-picked when its target is KO'd
    w5, b5, p5 = made({1: Slot(100.0, 40.0), 2: Slot(-100.0, 40.0)})
    w5.slots[0].frame = 179.0
    b5.frame()
    w5.slots[1].status = 0xB1
    b5.frame()
    check('its target KO\'d: the next nearest', p5.G('ssb_target') == 2)
    # terrain, the blast zone, the life
    check('no wall / floor check (only GroundModule 0x2715: through platforms)', b5.ground_calls == {0x2715},
          b5.ground_calls)
    w6, b6, p6 = made({1: Slot(1000.0, 37.8)})
    w6.slots[0].frame = 179.0
    b6.frame()
    for _ in range(300):
        b6.frame()
    check('kept inside the blast zone (12 in from its right edge: 228), never removed there',
          abs(b6.x - 228.0) < 1e-3 and not b6.removed, b6.x)
    for _ in range(25):
        b6.frame()
    check('its life (320 frames of flight): then it explodes where it is (VAR_0 9)', b6.mode == 9.0 or b6.mode == 10.0,
          b6.mode)
    for _ in range(50):
        b6.frame()
    check('...the burst, removed, Mega Lucario told (VAR_31)', b6.removed and w6.slots[0].vars.get(0x0F00031F) == 1.0)
    # contact: hit -> stops, pulls, explodes
    for kind, label in ((2, 'a hit'), (4, 'a shield')):
        w7, b7, p7 = made({1: Slot(60.0, 20.0)})
        w7.slots[0].frame = 179.0
        b7.frame()
        for _ in range(5):
            b7.frame()
        at = (b7.x, b7.y)
        v = w7.slots[1]
        v.x, v.y = b7.x + 25.0, b7.y - 8.0 + 10.0
        if kind == 2:
            v.hitstun = 20.0
        else:
            v.status = 28
        b7.frame(contact=kind)
        dists, stuns, push = [], [], []
        for f in range(1, 90):
            if kind == 2:
                v.hitstun = max(0.0, v.hitstun - 1.0)
            b7.frame(contact=0)
            dists.append(math.hypot(v.x - b7.x, v.y + 8.0 - b7.y))
            stuns.append(v.hitstun)
            push.append(v.push)
            if b7.mode == 9.0:
                break
        check('%s: it stops there' % label, abs(b7.x - at[0]) < 1e-3 and abs(b7.y - at[1]) < 1e-3)
        check('%s: 8 small hits (VAR_0 12 every 10 frames after the first), then the explosion (VAR_0 9)' % label,
              b7.modes.count(12.0) == 7 and b7.mode == 9.0, (b7.modes.count(12.0), b7.mode))
        if kind == 2:
            pulls = [p7.runf('ssb_pull_of', k) for k in range(1, 9)]
            check('a hit: each small hit pulls it closer than the last (0.2, 0.3, ... of the way)', all(
                pulls[k + 1] > pulls[k] for k in range(7)) and dists[-1] < 1.0, (pulls, round(dists[-1], 3)))
            check('a hit: its hitstun kept >= 18 (more than the 10 frames between hits) to the explosion',
                  min(stuns[:-1]) >= 18.0 and stuns[-1] > 0, min(stuns))
        else:
            check('a shield: its shieldstun kept (PUSH 1014: 14 frames, more than the 10 between hits), not pulled',
                  min(push) >= 1014.0 and abs(v.x - (at[0] + 25.0)) < 1e-3, (min(push), v.x))


# ---------------------------------------------------------------- the fighters
class Body:
    def __init__(self):
        self.ints, self.floats = {}, {0x5000000: 90.0}
        self.calls = []
        self.frame = 0.0
        self.stick = 0.0
        self.len = 112
        self.end = False
        self.y = 0.0
        self.opp = (0.0, 0.0)               # (distance, X fwd) of the nearest opponent
        self.keep = 1.0
        self.vars = {}
        self.wm15 = {0x1E000062}

    def sys(self, sid, a):
        if sid == CF3:
            self.calls.append(('loop', a[-1]))
            return 0
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            i = a[1]
            if i == 0x0F000110:
                return f2i(self.stick)
            if i == 0x0F000001:
                return f2i(self.y)
            if i == 0x0F00000B:
                return f2i(self.opp[0])
            if i == 0x0F00000C:
                return f2i(self.opp[1])
            if i == 0x0F0003CF:
                return f2i(self.keep)
            if 0x0F000300 <= i < 0x0F000320:
                return f2i(self.vars.get(i, 0.0))
            return f2i(self.floats.get(i, 0.0))
        if sid == 0x16:
            if a[0] == 6 and len(a) == 2:
                return self.ints.get(a[1], 0)
            if a[0] == 7 and len(a) == 3:
                self.ints[a[2]] = s32(a[1])
                return 0
            if a[0] == 0 and len(a) == 3:
                if 0x0F000300 <= a[2] < 0x0F000320:
                    self.vars[a[2]] = i2f(a[1])
                elif a[2] == 0x0F0003CF:
                    self.keep = i2f(a[1])
                return 0
            if a[0] == 0x15 and len(a) == 2:
                return int(a[1] in self.wm15)
            return 0
        if sid == 0x13 and a == [1]:
            return f2i(self.frame)
        if sid == 0x12:
            if a == [0]:
                return self.len
            if a and a[0] == 0x2712:
                return int(self.end)
            if a and a[0] in (4, 0x2711):
                self.calls.append(('motion', a[0], i2f(a[1])))
            return 0
        if sid == 0x14:
            self.calls.append(('posture',) + tuple(a))
            return 0
        if sid == 0x10:
            self.calls.append(('kinetic',) + tuple(i2f(x) if k >= 2 else x for k, x in enumerate(a)))
            return 0
        if sid == 0x11:
            return f2i(3.0 if a[1] == 2 else -1.0 if a[1] == 3 else 0.0)
        if sid == 0x18 and a == [1]:
            return 0
        return 0


def fighter(form, mscsb):
    body = Body()
    p = Prog(mscsb, os.path.join(ROOT, 'fighters', form, form + '.c'), body)
    statuses = []
    p.stub('func_79', lambda *a: statuses.append(a[0]))
    p.setG('global11', p.fn('func_79').bounds[0])
    return body, p, statuses


def lucario_tests(mscsb):
    print('--- Lucario (the charge, the B-reverse)')
    body, p, st = fighter('lucario', mscsb)
    body.ints[0x10000083] = 30
    p.run('func_2271')
    rate = [c for c in body.calls if c[:2] == ('motion', 4)]
    check('Hold: the motion\'s rate 112 / (90 x 1.25): full at its end, 112 frames from 0',
          rate and abs(rate[-1][2] - 112.0 / 112.5) < 1e-4, rate)
    c = []
    for _ in range(120):
        p.run('sb_charge')
        c.append(body.ints[0x10000083])
    check('Hold: the charge (int 0x10000083) +0.8 a frame from the stored 30, capped at 90',
          c[0] == 30 and c[4] == 34 and c[74] == 90 and c[-1] == 90, (c[:6], c[73:76]))
    body.ints[0x10000083] = 52
    p.run('func_2271')
    p.run('sb_charge')
    check('a cancelled charge is kept: the next Hold goes on from it (52)', body.ints[0x10000083] == 52)
    # B-reverse
    for situ, label in ((0, 'ground'), (2, 'air')):
        body.calls = []
        p.setG('sb_brev', 0)
        p.setG('global18', situ)
        body.frame, body.stick = 2.0, -0.8
        p.run('sb_brev_check')
        p.run('sb_brev_check')
        turns = [x for x in body.calls if x[:2] in (('posture', 1), ('posture', 2))]
        kin = [x for x in body.calls if x[0] == 'kinetic']
        ok = len(turns) == 2 and (situ == 0 and not kin or situ == 2 and any(x[1:3] == (0x11, 2) and x[3] == -3.0
                                                                            for x in kin))
        check('B-reverse (%s): the stick back in the first 4 frames turns him once%s' % (
            label, ', his air speed turned' if situ else ''), ok, body.calls)
    body.calls = []
    p.setG('sb_brev', 0)
    body.frame, body.stick = 5.0, -0.8
    p.run('sb_brev_check')
    check('no B-reverse after frame 4', not body.calls)
    src = open(os.path.join(ROOT, 'fighters', 'lucario', 'lucario.c')).read()
    sb = src[src.index('// Spirit Bomb (his neutral special'):]
    wsrc = open(os.path.join(ROOT, 'fighters', 'lucario', 'weapons', 'auraball.c')).read()
    check('no armour: no DamageModule in Spirit Bomb\'s code', 'DamageModule' not in sb and
          'DamageModule' not in wsrc[wsrc.index('#define SB_KIND'):])


def mega_tests(mscsb):
    print('--- Mega Lucario (the trigger, the move, the cooldown)')
    body, p, st = fighter('lucariom', mscsb)
    p.setG('aura_exe', 1)

    def press(situ):
        del st[:]
        p.setG('global18', situ)
        p.setG('global24', 0x1000)
        p.run('func_43' if situ == 0 else 'func_58')
        return list(st)

    check('neutral special as Mega Lucario: straight into SpecialNStart (0x152), ground', press(0) == [0x152], st)
    check('...and in the air', press(2) == [0x152], st)
    # the Start main: no charge read, its loop
    body.ints[0x10000083] = 90
    body.calls = []
    p.setG('global18', 0)
    p.run('func_2302')
    check('a stored charge (90) is ignored: no Hold / Shoot (0x157 / 0x159), no flag for one', 0x159 not in st and
          0x157 not in st)
    del st[:]
    p.setG('ssb_out', 0)
    p.setG('ssb_cool', 0)
    turns, vys = [], []
    for f in range(0, 238):
        body.frame = float(f)
        body.opp = (60.0, -30.0)
        body.calls = []
        p.setG('global18', 0 if f < 39 else 2)
        p.run('func_2303')
        turns += [f for x in body.calls if x[:2] == ('posture', 1)]
        vys += [(f, x[3]) for x in body.calls if x[0] == 'kinetic' and x[1:3] == (0x11, 1)]
        body.y += vys[-1][1] if vys and vys[-1][0] == f else 0.0
    check('he turns toward the nearest opponent behind him (every 8 frames) until the throw (179), not after',
          turns and all(t % 8 == 0 and t < 179 for t in turns), turns[:5])
    check('the rise: 46 units over his start by frame 72 (XV2\'s root), ~43 at the end', 40.0 < body.y < 47.0,
          body.y)
    check('no Hold / Shoot from it', 0x157 not in st and 0x159 not in st)
    body.end, body.frame = True, 237.0
    del st[:]
    p.setG('global18', 2)
    p.run('func_2303')
    check('the motion\'s end in the air: Fall (0xE)', st == [0xE], st)
    body.end = False
    # the cooldown
    p.setG('ssb_out', 0)
    p.setG('ssb_cool', 0)
    body.frame = 74.0
    p.setG('global18', 2)
    p.run('ssb_frame')
    check('the bomb out (from his frame 74): neutral special does nothing', p.G('ssb_out') > 0 and press(0) == [] and
          press(2) == [])
    for _ in range(400):
        p.run('ssb_update')
    check('...the timer does not start while it is out', p.G('ssb_cool') == 0 and p.G('ssb_out') > 0)
    body.vars[0x0F00031F] = 1.0
    p.run('ssb_update')
    check('the bomb gone (VAR_31 from it): 600 frames of cooldown, VAR_31 cleared', p.G('ssb_cool') == 600 and
          p.G('ssb_out') == 0 and body.vars[0x0F00031F] == 0.0, p.G('ssb_cool'))
    n = 0
    while not p.run('ssb_ready') and n < 1000:
        if n in (1, 300, 598):
            if press(0) or press(2):
                break
        p.run('ssb_update')
        n += 1
    check('during the cooldown nothing (ground and air); ready again 600 frames after the removal', n == 600 and
          press(0) == [0x152], n)
    p.setG('ssb_cool', 300)
    p.setG('global4', 0xB1)
    p.run('ssb_update')
    p.setG('global4', 0)
    check('a KO (Dead) clears it', p.G('ssb_cool') == 0)
    p.setG('ssb_cool', 300)
    body.keep = 0.0
    p.run('ssb_update')
    check('a training reset (PLAYER_KEEP 0) clears it', p.G('ssb_cool') == 0)
    body.keep = 1.0
    src = open(os.path.join(ROOT, 'fighters', 'lucariom', 'lucariom.c')).read()
    check('no armour in Super Spirit Bomb\'s code', 'DamageModule' not in src[src.index('int ssb_ready()'):])


def lucario_unaffected(mscsb):
    print('--- Lucario: no cooldown')
    src = open(os.path.join(ROOT, 'fighters', 'lucario', 'lucario.c')).read()
    check('Lucario\'s transitions are not gated (the regular Spirit Bomb has no cooldown)', 'ssb_' not in src)
    body, p, st = fighter('lucario', mscsb)
    for _ in range(3):
        del st[:]
        p.setG('global18', 0)
        p.setG('global24', 0x1000)
        p.run('func_43')
        if st != [0x152]:
            break
    check('Lucario: neutral special -> 0x152 every time', st == [0x152], st)


# ---------------------------------------------------------------- the ACMD
def acmd_tests(pkg):
    import acmd
    print('--- the ACMD')
    hb_id = acmd.BY_NAME['extra_special_hitbox']
    syn = acmd.INFO[hb_id]['syntax']

    def blocks(form, fn):
        f = acmd.ACMDFile.load(os.path.join(pkg, 'fighter', form, 'script/animcmd/weapon/auraball', fn + '.bin'))
        cs = [c for c in f.scripts[0x556BA434] if c.ident != acmd.END]
        out, k = {}, 0
        while k < len(cs):
            c = cs[k]
            assert c.ident == acmd.BY_NAME['float_var_compare'] and c.params[0] == 0x0F000300, c
            n = cs[k + 1].params[0] - 2
            j, used = k + 2, 0
            blk = []
            while used < n:
                blk.append(cs[j])
                used += acmd.INFO[cs[j].ident]['size']
                j += 1
            out[c.params[2]] = blk
            k = j
        return out

    def hbs(blk):
        return [dict(zip(syn, c.params)) for c in blk if c.ident == hb_id]

    g = blocks('lucario', 'game')
    check('Spirit Bomb: the vanilla charge script while VAR_0 is 0 (Kirby\'s copy)', 0.0 in g and any(
        c.ident == acmd.BY_NAME['special_hitbox'] for c in g[0.0]))
    check('Spirit Bomb in his hand (VAR_0 1): no hitbox', not hbs(g.get(1.0, [])))
    small = hbs(g[2.0])
    check('Spirit Bomb small hits: Rehit 6, held (Hitbox_Hold 2), damage VAR_2, size 2.2 with the ball',
          len(small) == 1 and small[0]['Rehit'] == 6 and abs(small[0]['Size'] - 2.2) < 1e-5 and small[0]['NoScale'] == 0 and
          any(c.ident == acmd.BY_NAME['hitbox_hold'] and c.params == [0, 2] for c in g[2.0]))
    fin = g[3.0]
    per = {}
    k = 0
    while k < len(fin):
        c = fin[k]
        if c.ident == acmd.BY_NAME['float_var_compare']:
            per[int(c.params[2])] = hbs(fin[k + 2:k + 2 + 8])
        k += 1
    check('the final hit: 87 degrees at every stage', all(h['Angle'] == 87 for v in per.values() for h in v) and
          len(per) == 5, {k: v[0]['Angle'] for k, v in per.items()})
    hs = [per[k][0]['HitstunMul'] or 1.0 for k in range(1, 6)]
    check('the final hit\'s hitstun: more at the middle stage, more again at the last', hs[2] > hs[0] and hs[4] > hs[2],
          hs)
    check('the final hit clears the hit log first (it hits the held fighter)', fin[0].ident == acmd.BY_NAME[
        'hit_log_clear'])
    allsb = [h for m, b in g.items() if m != 0.0 for h in hbs(b)]
    check('Spirit Bomb: not reflectable, absorbable', all(h['Reflectable'] == 0 and h['Absorbable'] == 1
                                                          for h in allsb))
    check('Spirit Bomb: shield damage never negative', all(h['ShieldDamage'] >= 0 for h in allsb))
    gm = blocks('lucariom', 'game')
    check('Super Spirit Bomb forming (VAR_0 7): no hitbox', not hbs(gm.get(7.0, [])))
    sm = hbs(gm[8.0]) + hbs(gm[12.0])
    bl = hbs(gm[9.0])
    check('Super Spirit Bomb: not reflectable, not absorbable', all(h['Reflectable'] == 0 and h['Absorbable'] == 0
                                                                    for h in sm + bl))
    check('Super Spirit Bomb small hits: shield damage 0 (low: only their 1.5%), never negative',
          all(h['ShieldDamage'] == 0 for h in sm) and all(h['ShieldDamage'] >= 0 for h in bl))
    power = 0.69 * 1.8
    total = 8 * sm[0]['Damage'] * power + bl[0]['Damage'] * power
    check('about 40%% in all (8 small hits + the explosion, x his aura power 1.242): %.1f, the explosion %.0f%%' % (
        total, 100 * bl[0]['Damage'] * power / total), 38.0 <= total <= 42.0 and bl[0]['Damage'] * power > total / 2)
    check('the explosion: 84 degrees (XV2 BDM 3), KO knockback, 35.3 units (7 m)', all(
        h['Angle'] == 84 and h['BKB'] >= 60 and abs(h['Size'] - 35.28) < 1e-3 for h in bl))
    check('the small hits: 32.8 units (6.5 m), extra hitstun, held', all(abs(h['Size'] - 32.76) < 1e-3 and
                                                                         h['HitstunMul'] < 0 for h in sm))
    body = acmd.ACMDFile.load(os.path.join(pkg, 'fighter/lucariom/script/animcmd/body/game.bin'))
    sc = body.scripts[acmd.crc('SpecialNStart')]
    names = [acmd.INFO[c.ident]['name'] for c in sc]
    check('Mega Lucario\'s SpecialNStart: the bomb made at frame 75, shot into its script at 76',
          names[:4] == ['FRAME', 'GENERATE_ARTICLE', 'FRAME', 'Set_ExAnchored_Article_Action'] and
          sc[0].params[0] == 75.0 and sc[2].params[0] == 76.0, names)
    lb = acmd.ACMDFile.load(os.path.join(pkg, 'fighter/lucario/script/animcmd/body/game.bin'))
    sc = lb.scripts[acmd.crc('SpecialNShoot')]
    check('Lucario\'s SpecialNShoot: the release at frame 9', sc[0].params[0] == 9.0)
    for form in ('lucario', 'lucariom'):
        for fn in ('game', 'effect', 'sound'):
            path = os.path.join(pkg, 'fighter', form, 'script/animcmd/weapon/auraball', fn + '.bin')
            raw = open(path, 'rb').read()
            check('%s weapon %s.bin round-trips' % (form, fn), acmd.ACMDFile.load(path).encode() == raw)


def main():
    pkg = sys.argv[1] if len(sys.argv) > 1 else None
    tmp = tempfile.mkdtemp()
    built = {}
    for form in ('lucario', 'lucariom'):
        out = os.path.join(tmp, form + '.mscsb')
        compile_msc(os.path.join(ROOT, 'fighters', form, form + '.c'), out)
        wout = os.path.join(tmp, form + '_auraball.mscsb')
        compile_msc(os.path.join(ROOT, 'fighters', form, 'weapons', 'auraball.c'), wout)
        built[form] = (out, wout)
        if pkg:
            for a, b in ((out, os.path.join(pkg, 'fighter', form, 'script/msc', form + '.mscsb')),
                         (wout, os.path.join(pkg, 'fighter', form, 'script/msc/auraball/auraball.mscsb'))):
                check('%s rebuilds byte for byte' % os.path.relpath(b, pkg), open(a, 'rb').read() == open(b, 'rb').read())
    sb_tests(built['lucario'][1])
    ssb_tests(built['lucariom'][1])
    lucario_tests(built['lucario'][0])
    mega_tests(built['lucariom'][0])
    lucario_unaffected(built['lucario'][0])
    if pkg:
        acmd_tests(pkg)
    print('%d checks, %d failed' % (COUNT[0], len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
