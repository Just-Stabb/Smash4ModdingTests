#!/usr/bin/env python3
"""Spirit Bomb (Lucario) and Super Spirit Bomb (Mega Lucario): the built scripts run in tools/rolloff_hold_test.py's MSC
interpreter (the weapons' statuses frame by frame, the fighters' functions), the modules stubbed (a small world: 8
player slots' position variables, hitstun, status, kind, motion frame; the ball's place / scale / VARs / contacts),
and the built ACMD read back.

  python3 tools/lucario_spiritbomb_test.py [PKG_DIR [LUCARIO_DIR LUCARIOM_DIR KIRBY_DIR SOUNDLABELTABLE]]
                                           [--motions SHIPPED_MOTION_BODY_DIR VANILLA_MOTION_BODY_DIR]

Without PKG_DIR the four scripts are compiled from fighters/lucario[m]/(lucario[m].c, weapons/auraball.c) and only
the MSC checks run; with it (tools/lucario_spiritbomb_build.py's OUT_DIR, with tools/lucario_spiritbomb_sound.py's banks
in it) the ACMD checks run too. With the install (fighter/lucario, fighter/lucariom, fighter/kirby as the user has
them, and sound/config/soundlabeltable.bin) the sounds are checked: the tones replaced are reached by those IDs only,
nothing else plays them (every ACMD of the three, the package's over the install's; the MSC sources; the sound
sequences), every other tone is the install's, their loudness; and the banks are read back by Sm4shCommand's own sound
code (tools/lucario_spiritbomb_sound_check.cs, Mono): parsed, rebuilt byte for byte, each ID resolved and decoded.
Exits 1 on a failure.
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
import lucario_spiritbomb_sound as SND  # noqa: E402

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
        if 0x0F000340 <= i < 0x0F000380:            # SLOTn_SHARED_k: that fighter's VAR_(24 + k)
            s = self.slots.get((i - 0x0F000340) // 8)
            return s.vars.get(0x0F000318 + (i - 0x0F000340) % 8, 0.0) if s else 0.0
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
        self.motions = []               # MotionModule(1, motion, ...) in order
        self.ground_calls = set()
        self.prog = None
        self.sounds = []                # SoundModule (0x2710 play / 0x2714 stop, id)
        self.stage = []                 # Line_Test's stage: (x0, y0, x1, y1, passable platform)
        self.line = {}                  # LINE_* (0x0F0003D0 - 3DA)
        self.line_runs = []             # LINE_TEST values written

    def line_test(self, code):
        """exe_v46v_line's LINE_TEST = Space + 2 x Floors (world space here): the first stage line the segment
        LINE_X0 / Y0 -> X1 / Y1 meets (passable platforms left out with Floors 1); 1 met / 0, its point, its kind"""
        self.line_runs.append(code)
        floors = int(code) // 2
        x0, y0 = self.line.get(0x0F0003D0, 0.0), self.line.get(0x0F0003D1, 0.0)
        x1, y1 = self.line.get(0x0F0003D2, 0.0), self.line.get(0x0F0003D3, 0.0)
        best = None
        for ax, ay, bx, by, plat in self.stage:
            if plat and floors:
                continue
            ex, ey, fx, fy = x1 - x0, y1 - y0, bx - ax, by - ay
            den = ex * fy - ey * fx
            if abs(den) < 1e-9:
                continue
            t = ((ax - x0) * fy - (ay - y0) * fx) / den
            u = ((ax - x0) * ey - (ay - y0) * ex) / den
            if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0 and (best is None or t < best[0]):
                ny = abs(fx) / math.hypot(fx, fy)
                best = (t, 1.0 if ny >= 0.6 else 2.0)
        L = math.hypot(x1 - x0, y1 - y0)
        t, kind = best if best else (1.0, 0.0)
        self.line.update({0x0F0003D4: 1.0 if best else 0.0, 0x0F0003D5: t * L, 0x0F0003D6: x0 + t * (x1 - x0),
                          0x0F0003D7: y0 + t * (y1 - y0), 0x0F0003D8: kind})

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
            if 0x0F0003D0 <= i <= 0x0F0003DA:
                return f2i(self.line.get(i, 0.0))
            v = self.w.var(i)
            return f2i(v if v is not None else 0.0)
        if sid == 0x16:
            if a[0] == 0 and len(a) == 3:
                v, i = i2f(a[1]), a[2]
                if 0x0F000300 <= i < 0x0F000320:
                    self.vars[i] = v
                elif 0x0F0003D0 <= i <= 0x0F0003DA:
                    self.line[i] = v
                    if i == 0x0F0003D4:
                        self.line_test(v)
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
            self.motions.append(a[1])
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
        if sid == 0x1E:
            self.sounds.append((a[0], a[1] if len(a) > 1 else None))
            return 0
        return 0

    @property
    def mode(self):
        return self.vars.get(0x0F000300, 0.0)

    def strike(self):
        """the game's hit: the fighter its hitbox reached (the nearest within 40, not its owner) goes into Damage
        (0x45) with hitstun, unless invincible / intangible (Slot.invuln): then no hit is taken"""
        best = None
        for k, sl in self.w.slots.items():
            if k == getattr(self, 'owner', -1) or sl.status in (0xB1, 0xB2):
                continue
            d = math.hypot(sl.x - self.x, sl.y + 8.0 - self.y)
            if d < 40.0 and (best is None or d < best[0]):
                best = (d, sl)
        if best and not getattr(best[1], 'invuln', False):
            sl = best[1]
            if not 0x45 <= sl.status <= 0x4C:
                sl.status = 0x45
            sl.hitstun = max(sl.hitstun, 20.0)

    def frame(self, contact=0):
        if contact & 2:
            self.strike()
        self.contact = contact
        if self.loop and not self.removed:
            self.prog.vm.call(self.prog.vm.at[self.loop])
        self.contact = 0
        if getattr(self, 'anchor', None) and not self.removed:
            self.x, self.y = self.anchor()      # the game's: a held (anchored) article is put at his hand each frame


def weapon(form, mscsb, world, owner_slot, ball_kw):
    b = Ball(world, **ball_kw)
    b.owner = owner_slot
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
        check('stage %d: XV2\'s Shot_Short at each small hit (the MSC: %d)' % (lvn, nh - 1),
              b7.sounds == [(0x2710, SND.SB_SE_HIT)] * (nh - 1), b7.sounds)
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
    check('absorbed (an absorber: kind 16): removed, its Shot_L stopped', b9.removed and
          b9.sounds == [(0x2714, SND.SB_SE_SHOT)], b9.sounds)
    wd, b10, p10 = shot(0)
    for _ in range(101):
        b10.frame()
    check('its life (100 frames), then the fizzle (VAR_0 6)', b10.mode == 6.0)
    wd, b11, p11 = shot(0)
    b11.wall = True
    b11.frame()
    check('a wall: the fizzle', b11.mode == 6.0)

    # v1.3: only a hit that struck someone latches (invincible / intangible: it flies on)
    for label, invuln, kind in (('invincible (the hit connects, nobody is struck)', True, 2),
                                ('intangible (no contact at all)', False, 0)):
        wd, bi, pi = shot(90, target=(30.0, 2.0, -1.0, 0, 0x10))
        wd.slots[1].invuln = invuln
        bi.x, bi.y = 28.0, 10.0
        bi.frame(contact=kind)
        for _ in range(8):
            bi.frame()
        v = wd.slots[1]
        check('v1.3: %s: no latch, it flies on (VAR_0 2), the fighter neither moved nor in hitstun' % label,
              bi.mode == 2.0 and pi.G('sb_phase') == 1 and bi.x > 40.0 and (v.x, v.y) == (30.0, 2.0) and
              v.hitstun == 0.0 and SND.SB_SE_HIT not in [q[1] for q in bi.sounds], (bi.mode, bi.x, v.x, v.y))
    wd, bl, pl = shot(90, target=(30.0, 2.0, -1.0, 0, 0x10))
    bl.x, bl.y = 28.0, 10.0
    bl.contact = 0
    bl.strike = lambda: None
    bl.frame(contact=2)                 # the hit's damage status a frame later (SB_PEND)
    wd.slots[1].status, wd.slots[1].hitstun = 0x45, 20.0
    bl.frame()
    check('v1.3: a hit whose damage status comes a frame late still latches', pl.G('sb_phase') == 2, pl.G('sb_phase'))
    wd, bn, pn = shot(90, target=(30.0, 2.0, -1.0, 0, 0x10))
    bn.x, bn.y = 28.0, 10.0
    bn.frame(contact=2)
    check('v1.3: a normal hit: latched on the fighter struck', pn.G('sb_phase') == 2 and
          abs(wd.slots[1].x - bn.x) < 1e-3)

    # v1.3: the stage (Line_Test: solid ground and walls stop it as a shield does; passable platforms passed)
    def run_stage(bb, pp, n=150):
        ys, xs = [], []
        for _ in range(n):
            bb.frame()
            xs.append(bb.x)
            ys.append(bb.y)
            if pp.G('sb_phase') != 1:
                break
        return xs, ys

    r_half = lambda bb: 2.2 * bb.scale * 0.5
    wd, bw, pw = shot(90)
    bw.stage = [(60.0, -50.0, 60.0, 100.0, False)]
    xs, ys = run_stage(bw, pw)
    check('v1.3: a wall: it stops there as on a shield (its small pop, VAR_0 5), half its radius off the wall, Shot_L '
          'stopped, no final hit', bw.mode == 5.0 and max(xs) <= 60.0 and abs(bw.x - (60.0 - r_half(bw))) < 1e-2 and
          (0x2714, SND.SB_SE_SHOT) in bw.sounds and 4.0 not in bw.modes and 3.0 not in bw.modes,
          (bw.mode, round(bw.x, 3), bw.sounds))
    check('v1.3: the line test in world space with the passable platforms left out (LINE_TEST 3)',
          set(bw.line_runs) == {3.0}, set(bw.line_runs))
    for _ in range(13):
        bw.frame()
    check('v1.3: a wall: removed after its pop', bw.removed)
    wd, bf, pf = shot(90)
    bf.stage = [(-500.0, 0.0, 500.0, 0.0, False)]
    pf.setG('sb_vy', -0.6)
    xs, ys = run_stage(bf, pf)
    check('v1.3: the floor (thrown down into it): stopped above it (its pop)', bf.mode == 5.0 and min(ys) >= 0.0 and
          abs(bf.y - r_half(bf) * 0.6 / math.hypot(1.8, 0.6)) < 1e-2, (bf.mode, round(bf.y, 3)))
    wd, bt, pt = shot(90, target=(300.0, -90.0, -1.0, 0, 0x10))
    bt.stage = [(-500.0, -20.0, 500.0, -20.0, False)]
    xs, ys = run_stage(bt, pt)
    check('v1.3: tracking an opponent below the floor: it curves down into the floor and stops there, not through',
          bt.mode == 5.0 and min(ys) >= -20.0 and bt.y < 0.0, (bt.mode, round(min(ys), 3)))
    wd, bp, pp_ = shot(90, target=(300.0, -90.0, -1.0, 0, 0x10))
    bp.stage = [(-500.0, 5.0, 500.0, 5.0, True), (-500.0, -40.0, 500.0, -40.0, False)]
    xs, ys = run_stage(bp, pp_)
    check('v1.3: a passable platform in the way: passed (below it), then stopped by the solid floor under it',
          bp.mode == 5.0 and min(ys) < 5.0 and min(ys) >= -40.0 and bp.y < -30.0, (bp.mode, round(min(ys), 3)))
    wd, bc, pc = shot(90)
    bc.stage = [(-500.0, 0.0, 500.0, 0.0, False)]
    xs, ys = run_stage(bc, pc, 60)
    check('v1.3: flying along above the floor (not into it): flies on', bc.mode == 2.0 and pc.G('sb_phase') == 1)

    # v1.3: the ball's charge is his (VAR_29 = his charge + 1), never its own count apart from his
    wd = World()
    wd.slots[0] = Slot(0.0, 0.0, 1.0, NSPECIAL, LUCARIO)
    bh, ph = weapon('lucario', mscsb, wd, 0, dict(x=6.0, y=10.0))
    ph.run(bh.main1)
    wd.slots[0].vars[0x0F00031D] = 61.0
    bh.frame()
    c1 = bh.ints[0x10000007]
    wd.slots[0].vars[0x0F00031D] = 0.0
    for _ in range(4):
        bh.frame()
    check('v1.3: in his hand the ball\'s charge is his own (told: VAR_29 61 -> 60); untold: its own count (5 / 1.25)',
          c1 == 60 and bh.ints[0x10000007] == 4, (c1, bh.ints[0x10000007]))


# ---------------------------------------------------------------- v1.2: every fire path gives a Spirit Bomb
def fire_path_tests(built):
    mscsb = built['lucario'][1]
    print('--- Spirit Bomb: whose ball (every fire path)')

    def make(lslot, others=None, ball=(0.0, 0.0)):
        w = World()
        w.slots[0] = lslot
        for k, v in (others or {}).items():
            w.slots[k] = v
        b, p = weapon('lucario', mscsb, w, 0, dict(x=ball[0], y=ball[1]))
        return w, b, p

    def lucario(x=150.0, status=0, on=1.0, face=1.0):
        sl = Slot(x, 0.0, face, status, LUCARIO)
        sl.vars[0x0F00031E] = on
        return sl
    # status 0 (his ACMD's GENERATE_ARTICLE at Start frame 0): the ball not at his hand yet
    _, b, p = make(lucario(150.0, status=0, on=1.0))
    check('made 150 units from him (not placed yet), his status float not yet 0x152, his VAR_30 1: Spirit Bomb',
          p.G('sb_mode') == 1 and p.G('sb_owner') == 0 and b.mode == 1.0)
    for st, label in ((NSPECIAL, 'Start'), (0x157, 'Hold'), (0x158, 'Max'), (0x159, 'Shoot')):
        _, b, p = make(lucario(300.0, status=st, on=0.0))
        check('his status %s (0x%X), VAR_30 0, 300 units away: Spirit Bomb' % (label, st), p.G('sb_mode') == 1)
    _, b, p = make(lucario(10.0, status=0x47, on=0.0))
    check('a Lucario out of the move (neither): not his (the vanilla path, VAR_0 0)', p.G('sb_mode') == 0 and
          b.mode == 0.0)
    # the retry: not found when made, found at status 1 (Hold) or straight at status 2 (a stored full charge)
    w, b, p = make(lucario(150.0, status=0, on=0.0))
    w.slots[0].vars[0x0F00031E] = 1.0
    p.run(b.main1)
    check('not found when made, found at its status 1 (his Hold): Spirit Bomb in his hand (VAR_0 1, no vanilla '
          'status 1)', p.G('sb_mode') == 1 and b.mode == 1.0 and 'func_52' not in b.__dict__.get('vanilla', []),
          b.__dict__.get('vanilla'))
    w, b, p = make(lucario(150.0, status=0, on=0.0))
    w.slots[0].vars[0x0F00031E] = 1.0
    b.ints[0x10000007] = 90
    p.run(b.main2)
    check('a stored full charge (status 0 -> 2, no Hold), found at the shot: Spirit Bomb stage 5 flying',
          p.G('sb_mode') == 1 and p.G('sb_lv') == 5 and b.mode == 2.0 and b.status == 1 and
          'func_59' not in b.__dict__.get('vanilla', []))
    # every path: tap / partial / full, ground / air (the same statuses), B-reversed, at least stage 1
    for c, lv, label in ((0, 1, 'a tap (charge 0)'), (30, 2, 'released early (30)'), (60, 3, 'partial (60)'),
                         (90, 5, 'full (Max)')):
        for face in (1.0, -1.0):
            w, b, p = make(lucario(0.0, status=NSPECIAL, face=face), ball=(6.0 * face, 10.0))
            b.face = face
            p.run(b.main1)
            w.slots[0].status = 0x159
            b.ints[0x10000007] = c
            p.run(b.main2)
            check('%s%s: Spirit Bomb stage %d, flying %s' % (label, ', B-reversed' if face < 0 else '', lv,
                                                            'left' if face < 0 else 'right'),
                  p.G('sb_mode') == 1 and p.G('sb_lv') == lv and b.mode == 2.0 and p.GF('sb_vx') * face > 0 and
                  not b.__dict__.get('vanilla', [])[1:], (p.G('sb_lv'), b.mode, b.__dict__.get('vanilla')))
    # Kirby's copy (kind 8): vanilla only when a Kirby is nearer than any Lucario and within 20 units
    _, b, p = make(lucario(150.0, on=1.0), {1: Slot(3.0, 4.0, 1.0, 0x152, KIRBY)})
    check('a Kirby 5 units from it, the Lucario 150: Kirby\'s copy (vanilla)', p.G('sb_mode') == 0)
    _, b, p = make(lucario(150.0, on=1.0), {1: Slot(60.0, 0.0, 1.0, 0x152, KIRBY)})
    check('a Kirby 60 units from it (beyond 20), the Lucario 150 in his move: Spirit Bomb', p.G('sb_mode') == 1)
    _, b, p = make(lucario(2.0, on=1.0), {1: Slot(5.0, 0.0, 1.0, 0x152, KIRBY)})
    check('a Kirby 5 units, the Lucario 2: Spirit Bomb', p.G('sb_mode') == 1)
    _, b, p = make(lucario(150.0, on=1.0), {1: lucario(40.0, on=1.0)})
    check('two Lucarios in the move: the nearer\'s (slot 1)', p.G('sb_owner') == 1)
    # v1.5 (kirby_copies_v1): a Kirby whose VAR_30 is 1 (his Lucario copy's Spirit Bomb, kirby.c lsbk_frame) owns it
    def kirby(x, on=1.0, status=0x1EB):
        sl = Slot(x, 0.0, 1.0, status, KIRBY)
        sl.vars[0x0F00031E] = on
        return sl
    w = World()
    w.slots[1] = kirby(3.0)
    b, p = weapon('lucario', mscsb, w, 1, dict(x=0.0, y=0.0))
    check('v1.5: a Kirby with VAR_30 1 (no Lucario): Spirit Bomb, his (slot 1)', p.G('sb_mode') == 1 and
          p.G('sb_owner') == 1 and b.mode == 1.0)
    _, b, p = make(lucario(150.0, on=1.0), {1: kirby(3.0)})
    check('v1.5: a Kirby with VAR_30 1 5 units from it, a Lucario in his move 150: the Kirby\'s Spirit Bomb',
          p.G('sb_mode') == 1 and p.G('sb_owner') == 1)
    _, b, p = make(lucario(2.0, on=1.0), {1: kirby(5.0)})
    check('v1.5: the Lucario nearer than the flagged Kirby: the Lucario\'s', p.G('sb_mode') == 1 and p.G('sb_owner') == 0)
    w = World()
    w.slots[1] = kirby(3.0, on=0.0)
    b, p = weapon('lucario', mscsb, w, 1, dict(x=0.0, y=0.0))
    check('v1.5: a Kirby with VAR_30 0 (an older kirby.mscsb): the vanilla ball', p.G('sb_mode') == 0 and b.mode == 0.0)
    w = World()
    w.slots[1] = kirby(3.0, on=0.0)
    b, p = weapon('lucario', mscsb, w, 1, dict(x=0.0, y=0.0))
    w.slots[1].vars[0x0F00031E] = 1.0
    w.slots[1].vars[0x0F00031D] = 46.0
    p.run(b.main1)
    b.frame()
    check('v1.5: a Kirby found at the ball\'s status 1, its charge his (VAR_29 = 45 + 1)', p.G('sb_mode') == 1 and
          b.ints[0x10000007] == 45, b.ints.get(0x10000007))
    b.ints[0x10000007] = 90
    w.slots[1].status = 0x1EE
    p.run(b.main2)
    check('v1.5: the Kirby\'s full charge thrown: stage 5, flying', p.G('sb_lv') == 5 and b.mode == 2.0 and
          b.status == 1)
    # the phases: motions 4 and 5 in turn (each a real motion change: the script from the top, its effects made)
    w, b, p = make(lucario(0.0, status=NSPECIAL), ball=(6.0, 10.0))
    p.run(b.main1)
    b.ints[0x10000007] = 90
    w.slots[1] = Slot(30.0, 2.0)
    p.run(b.main2)
    b.x, b.y = 28.0, 10.0
    b.frame(contact=2)
    for f in range(1, 80):
        b.frame(contact=2 if f % 6 == 0 else 0)
        if b.removed:
            break
    mm = list(zip(b.motions, b.modes))
    check('each phase another motion (4 / 5 in turn): hand, flight, then the hits, final, burst',
          len(mm) >= 4 and all(mm[k][0] != mm[k + 1][0] for k in range(len(mm) - 1)) and
          {m for m, _ in mm} == {4, 5}, mm)
    # the fighter: his VAR_30
    body, pf, st = fighter('lucario', built['lucario'][0])
    body.vars[0x0F00031E] = 0.0
    pf.run('func_2261')
    check('Lucario\'s Start main (ground and air: 0x152): VAR_30 1 before his ACMD\'s frame 0',
          body.vars.get(0x0F00031E) == 1.0)
    got = {}
    for g in (0, NSPECIAL, 0x157, 0x158, 0x159, 0x47, 0xB1):
        pf.setG('global4', g)
        pf.run('sb_flag_update')
        got[g] = body.vars.get(0x0F00031E)
    check('every frame: VAR_30 1 in Start / Hold / Max / Shoot (0x152 / 157 / 158 / 159), 0 otherwise',
          got == {0: 0.0, NSPECIAL: 1.0, 0x157: 1.0, 0x158: 1.0, 0x159: 1.0, 0x47: 0.0, 0xB1: 0.0}, got)
    # Super Spirit Bomb's: wherever it is made
    w = World()
    w.slots[2] = Slot(200.0, 0.0, 1.0, 0, MEGA)
    mega_at(w, 75.0, 2)
    b, p = weapon('lucariom', built['lucariom'][1], w, 2, dict(x=0.0, y=0.0))
    check('Super Spirit Bomb made 200 units from him, his status float stale, his VAR_30 1: his (slot 2)',
          p.G('sb_mode') == 1 and p.G('sb_owner') == 2)
    w.slots[2].vars[0x0F00031E] = 0.0
    b, p = weapon('lucariom', built['lucariom'][1], w, 2, dict(x=0.0, y=0.0))
    w.slots[2].vars[0x0F00031E] = 1.0
    p.run(b.main2)
    check('...not found when made: found at the shot (into its forming script, VAR_0 7)', p.G('sb_mode') == 1 and
          b.mode == 7.0 and b.status == 1)


# ---------------------------------------------------------------- Super Spirit Bomb (the bomb)
def mega_at(w, f, slot=0, on=1.0):
    """Mega Lucario's MSC in the move: his VAR_30 (in it) and VAR_29 (its frame, ssb_n); his motion frame is left
    where the short vanilla motion stopped (v1.2: the bomb never reads it)"""
    w.slots[slot].vars[0x0F00031E] = on
    w.slots[slot].vars[0x0F00031D] = f


def ssb_tests(mscsb):
    print('--- Super Spirit Bomb (the bomb)')

    def made(opponents, mega=(0.0, 0.0, 1.0), slot=0):
        w = World()
        w.slots[slot] = Slot(mega[0], mega[1], mega[2], NSPECIAL, MEGA, frame=13.0)
        mega_at(w, 76.0, slot)
        for k, s in opponents.items():
            w.slots[k] = s
        b, p = weapon('lucariom', mscsb, w, slot, dict(x=mega[0], y=mega[1] + 10.0))
        p.run(b.main2)
        return w, b, p

    w, b, p = made({1: Slot(-80.0, 30.0)})
    check('made at Mega Lucario in his neutral special (kind 0x3D): Super Spirit Bomb', p.G('sb_mode') == 1)
    check('the shot takes it back into status 1, forming (VAR_0 7: no hitbox)', b.status == 1 and b.mode == 7.0)
    check('no native growth (int 7 = int 0xB)', b.ints[0x10000007] == b.ints[0x1000000B])
    mega_at(w, 120.0)
    b.frame()
    check('forming over him: 7.5 m up, 1.5 m ahead (37.8, 7.56 units)', abs(b.x - 7.56) < 1e-3 and
          abs(b.y - 37.8) < 1e-3, (b.x, b.y))
    check('growing: scale at his frame 120 = 0.1 + 0.9 x 44 / 103', abs(b.scale - (0.1 + 0.9 * 44 / 103.0)) < 1e-3,
          b.scale)
    mega_at(w, 179.0)
    b.frame()
    vx, vy = p.GF('ssb_vx'), p.GF('ssb_vy')
    dx, dy = -80.0 - 7.56, 38.0 - 37.8
    ang = math.degrees(math.atan2(vy, vx))
    check('thrown at his frame 179 toward the nearest opponent, any direction (behind him here)',
          b.mode == 8.0 and abs(ang - math.degrees(math.atan2(dy, dx))) < 0.5, (b.mode, ang))
    check('its speed 1.25 a frame', abs(math.hypot(vx, vy) - 1.25) < 1e-4)
    # the nearest: of two
    w2, b2, p2 = made({1: Slot(200.0, 0.0), 2: Slot(0.0, 150.0), 3: Slot(-60.0, 100.0, status=0xB1)})
    mega_at(w2, 179.0)
    b2.frame()
    check('aimed at the nearest (up here), a KO\'d one (Dead) skipped', p2.G('ssb_target') == 2 and
          p2.GF('ssb_vy') > 1.2, p2.G('ssb_target'))
    # it fizzles when he leaves the move first
    w3, b3, p3 = made({1: Slot(100.0, 0.0)})
    w3.slots[0].status = 0x47
    mega_at(w3, 100.0, on=0.0)           # his ssb_update clears VAR_30 out of the move
    b3.frame()
    check('he is hit before the throw: it fizzles (VAR_0 11), then gone, his cooldown told', b3.mode == 11.0)
    for _ in range(17):
        b3.frame()
    check('...removed, VAR_31 (SLOT1_SHARED_7) = 1', b3.removed and w3.slots[0].vars.get(0x0F00031F) == 1.0)
    check('...Fire and Born stopped at its removal', b3.sounds == [(0x2714, SND.SSB_SE_FIRE), (0x2714, SND.SSB_SE_BORN)],
          b3.sounds)
    # homing: a target behind it after the throw; the turn
    w4, b4, p4 = made({1: Slot(150.0, 37.8)})
    mega_at(w4, 179.0)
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
    mega_at(w5, 179.0)
    b5.frame()
    w5.slots[1].status = 0xB1
    b5.frame()
    check('its target KO\'d: the next nearest', p5.G('ssb_target') == 2)
    # terrain, the blast zone, the life
    check('no wall / floor check (only GroundModule 0x2715: through platforms)', b5.ground_calls == {0x2715},
          b5.ground_calls)
    w6, b6, p6 = made({1: Slot(1000.0, 37.8)})
    mega_at(w6, 179.0)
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
    check('...Fire and Born stopped at its removal (no contact: no Act)', b6.sounds == [
        (0x2714, SND.SSB_SE_FIRE), (0x2714, SND.SSB_SE_BORN)], b6.sounds)
    # contact: hit -> stops, pulls, explodes
    for kind, label in ((2, 'a hit'), (4, 'a shield')):
        w7, b7, p7 = made({1: Slot(60.0, 20.0)})
        mega_at(w7, 179.0)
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
        check('%s: XV2\'s Act at the contact (the MSC; the later hits\' from VAR_0 12\'s ACMD)' % label,
              b7.sounds == [(0x2710, SND.SSB_SE_ACT)], b7.sounds)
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
    # v1.3: an invincible / intangible fighter at the contact (the hit connected, nobody struck): never pulled
    w7, b7, p7 = made({1: Slot(60.0, 20.0)})
    mega_at(w7, 179.0)
    for _ in range(6):
        b7.frame()
    v = w7.slots[1]
    v.invuln = True
    v.x, v.y = b7.x + 25.0, b7.y - 8.0 + 10.0
    x0, y0 = v.x, v.y
    b7.frame(contact=2)
    for _ in range(90):
        b7.frame()
        if b7.mode == 9.0:
            break
    check('v1.3: an invincible fighter at its contact: not pulled, never held in hitstun (only a hit that struck pulls)',
          (v.x, v.y) == (x0, y0) and v.hitstun == 0.0 and b7.mode == 9.0, (v.x - x0, v.y - y0, v.hitstun, b7.mode))


# ---------------------------------------------------------------- Super Spirit Bomb: his MSC and the bomb together
def ssb_coupled_tests(built, v12=False):
    """his move (func_2302 / func_2303) and the bomb's script run together, frame by frame, with the game's article
    handling as v1.2's clip showed it: an article made by ArticleModule(0x2710) is held (anchored) at his hand, put
    there by the game every frame, and removed with him leaving the move, until the shot (0x2719: ACMD
    Set_ExAnchored_Article_Action) lets it go; a bare status request (0x2713) changes its status only"""
    body, pb, st = fighter('lucariom', built['lucariom'][0])
    pb.setG('aura_exe', 1)
    pb.setG('global18', 0)
    pb.setG('global4', 0x152)
    pb.setG('ssb_out', 0)
    pb.setG('ssb_cool', 0)
    w = World()
    me = Slot(0.0, 0.0, 1.0, NSPECIAL, MEGA)
    me.vars = body.vars                             # his VAR_24-31 are his SLOT0_SHARED_0-7
    w.slots[0] = me
    w.slots[1] = Slot(200.0, 0.0)                   # an opponent on the ground 200 ahead (the clip's DK)
    pb.run('func_2302')
    ball, made_at, shot_at, gone_at, hit_at = None, None, None, None, None
    for k in range(0, 600):
        if k < 238:
            body.calls, body.articles = [], []
            pb.setG('global18', 0 if k < 39 else 2)
            pb.run('func_2303')
            vy = [x[3] for x in body.calls if x[0] == 'kinetic' and x[1:3] == (0x11, 1)]
            body.y += vy[-1] if vy else 0.0
            me.y = body.y
            for a in body.articles:
                if a == (0x2710, 0):
                    ball, pw = weapon('lucariom', built['lucariom'][1], w, 0, dict(x=5.0, y=body.y + 20.0))
                    ball.anchor = lambda: (me.x + 5.0 * me.face, me.y + 20.0)
                    pw.run(ball.main1)
                    made_at = pb.G('ssb_n')
                elif a[0] in (0x2719, 0x2713) and ball is not None:
                    if a[0] == 0x2719 and not v12:   # v12: as v1.2's bare status request (0x2713)
                        ball.anchor = None
                    pw.run(ball.main2)
                    shot_at = pb.G('ssb_n')
            if st:                                  # the move's end: out of it
                pb.setG('global4', 0)
                pb.run('ssb_update')
                if ball is not None and getattr(ball, 'anchor', None):
                    ball.removed = True             # the game: a held article goes with the move
        if ball is None or ball.removed:
            if ball is not None and gone_at is None:
                gone_at = k + 1
            if k >= 238:
                break
            continue
        v = w.slots[1]
        near = math.hypot(v.x - ball.x, v.y + 8.0 - ball.y) < 32.76 + 6.0
        if near and hit_at is None and ball.mode == 8.0:
            v.hitstun = 30.0
            hit_at = k + 1
            ball.frame(contact=2)
        else:
            ball.frame()
    return dict(made=made_at, shot=shot_at, gone=gone_at, hit=hit_at, ball=ball)


def ssb_coupled_checks(built):
    print('--- Super Spirit Bomb: his move and the bomb together (the game\'s held article)')
    r = ssb_coupled_tests(built)
    check('made at his frame 75, let go at 76 (0x2719)', r['made'] == 75 and r['shot'] == 76, (r['made'], r['shot']))
    check('thrown at 179: reaches an opponent 200 units ahead on the ground (contact, VAR_0 8 -> 2) and explodes, '
          'not removed at his move\'s end (238)', r['hit'] is not None and 179 < r['hit'] < 179 + 320 and
          (r['gone'] is None or r['gone'] > r['hit']), r)
    r = ssb_coupled_tests(built, v12=True)
    check('the model reproduces v1.2\'s clip (a status request only: held at his hand): never thrown, no hit, gone at '
          'his move\'s end (238)', r['hit'] is None and r['gone'] == 238, r)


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
        self.sounds = []
        self.status = 0x152                 # StatusModule(0)
        self.inst = {}                      # instance floats written (WorkModule(0, v, id < 0x80))
        self.inst_writes = []
        self.articles = []                  # ArticleModule calls
        self.ctrl = set()                   # ControlModule (op, arg) answered 1 (0x2712 3: shield held; 0x2710 1: B)
        self.cancel = 0                     # CancelModule(0x2713): the window (no ACMD / vl opens it in Hold)
        self.cancel_asked = 0
        self.effects = []                   # EffectModule calls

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
                elif a[2] < 0x80:
                    self.inst[a[2]] = i2f(a[1])
                    self.inst_writes.append(a[2])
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
        if sid == 0x18 and a == [0]:
            return self.status
        if sid == 0x20:
            self.articles.append(tuple(a))
            return 0
        if sid == 0x1E:
            self.sounds.append((a[0], a[1] if len(a) > 1 else None))
            return 0
        if sid == 0xE and len(a) == 2:
            return int((a[0], a[1]) in self.ctrl)
        if sid == 0x23 and a == [0x2713]:
            self.cancel_asked += 1
            return self.cancel
        if sid == 0x1C:
            self.effects.append(tuple(a))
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
    body.ints[0x10000083] = 0
    p.run('func_2271')
    body.sounds = []
    ups = []
    for f in range(120):
        n = len(body.sounds)
        p.run('sb_charge')
        if len(body.sounds) > n:
            ups.append((f, body.ints[0x10000083]))
    check('Hold from 0: XV2\'s Charge at each stage up (the charge 23, 45, 68, 90 of 90: quarters), not otherwise',
          [c for _f, c in ups] == [23, 45, 68, 90] and body.sounds == [(0x2710, SND.SB_SE_CHARGE)] * 4, (ups, body.sounds))
    body.ints[0x10000083] = 52
    p.run('func_2271')
    body.sounds = []
    p.run('sb_charge')
    check('a cancelled charge is kept: the next Hold goes on from it (52)', body.ints[0x10000083] == 52)
    for _ in range(60):
        p.run('sb_charge')
    check('...its stage ups from there only (4, then full: 2 Charges)', body.sounds == [(0x2710, SND.SB_SE_CHARGE)] * 2,
          body.sounds)
    body.sounds = []
    p.setG('sb_se_t', 0)
    for _ in range(100):
        p.run('sb_se_max')
    check('held at full (Max): Charge every 36 frames (2 in 100)', body.sounds == [(0x2710, SND.SB_SE_CHARGE)] * 2,
          body.sounds)
    src0 = open(os.path.join(ROOT, 'fighters', 'lucario', 'lucario.c')).read()
    mx = src0[src0.index('void func_2276()'):src0.index('void func_2278()')]
    check('Max (0x158): its main resets the count, its loop ticks it first', 'sb_se_t = 0;' in mx and
          mx[mx.index('void func_2277()'):].split('{', 1)[1].lstrip().startswith('sb_se_max();'))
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
    hold_exit_tests(mscsb)


def hold_exit_tests(mscsb):
    """the charge's exits: Hold's loop (func_2272) frame by frame. v1.4: no cancel window at all in Start / Hold / Max
    (Aura Sphere's CancelModule(0x2713) -> func_39 / func_41, every ground / air action, removed: "jumping out of
    spirit bomb or landing with it while charging lets Lucario cancel into anything and resets the charge"), the
    ground <-> air change keeps the status, the charge and the slowed rate"""
    print('--- Lucario: the charge\'s exits (jump, landing, shield, a hit)')

    def hold(situ, charge):
        body, p, st = fighter('lucario', mscsb)
        free = []
        p.stub('func_39', lambda *a: free.append(39) or 0)
        p.stub('func_41', lambda *a: free.append(41) or 0)
        body.ints[0x10000083] = charge
        p.setG('global18', situ)
        p.setG('global19', situ)
        p.run('func_2271')
        return body, p, st, free

    def tick(body, p, n=1):
        for _ in range(n):
            p.run('func_2272')

    # ground charge, jump pressed (every input: the jump's flags as any other): no free action, the charge goes on
    body, p, st, free = hold(0, 20)
    p.setG('global24', 0x7FFFFFFF)
    tick(body, p, 30)
    check('v1.4: ground charge, jump / any input held: still charging (no status asked but the rolls Aura Sphere '
          'allows), never every action (func_39), the window not even read', not free and set(st) <= {0x20, 0x21} and
          body.cancel_asked == 0, (free, st, body.cancel_asked))
    body, p, st, free = hold(0, 20)
    tick(body, p, 30)
    check('...no input: the charge goes on from 20 (+0.8 a frame), no status change, VAR_29 tells it (charge + 1)',
          not st and body.ints[0x10000083] == 44 and abs(body.vars.get(0x0F00031D, -1) - (p.GF('sb_acc') + 1.0)) < 1e-4,
          (st, body.ints[0x10000083]))
    # the window, were it opened (an ACMD ENABLE_CANCEL, a vl cancel frame): v1.4 never reads it in the charge
    body.cancel = 1
    body.ctrl.add((0x2710, 0x0))
    c = body.ints[0x10000083]
    tick(body, p, 5)
    check('v1.4: the cancel window open, attack / jump held (%d frames): no func_39 / func_41, no status, the charge '
          'going on (%d -> %d)' % (5, c, body.ints[0x10000083]), not free and not st and body.ints[0x10000083] > c,
          (free, st))
    body.ctrl.discard((0x2710, 0x0))
    for fn, name in (('func_2262', 'Start'), ('func_2277', 'Max')):
        b2, p2, st2, free2 = hold(0, 20)
        b2.cancel = 1
        b2.end = False
        for situ in (0, 2):
            p2.setG('global18', situ)
            p2.setG('global19', situ)
            p2.run(fn)
        check('v1.4: %s (%s) with the window open, ground and air: no func_39 / func_41' % (name, fn),
              not free2 and b2.cancel_asked == 0, (free2, b2.cancel_asked))
    # a jump mid-charge on the ground, then the landing: the whole round trip in Hold
    body, p, st, free = hold(0, 25)
    body.cancel = 1
    tick(body, p, 5)
    c0 = body.ints[0x10000083]
    p.setG('global19', 0)
    p.setG('global18', 2)                    # off the ground (a jump's take-off / a ledge)
    body.calls = []
    tick(body, p)
    kin_air = [c for c in body.calls if c[0] == 'kinetic']
    tick(body, p, 8)
    p.setG('global19', 2)
    p.setG('global18', 0)                    # the landing
    body.calls = []
    tick(body, p)
    rates = [c for c in body.calls if c[:2] == ('motion', 4)]
    check('v1.4: ground charge -> airborne -> landing: never out of Hold (no status, no func_39 / 41), air then ground '
          'kinetics, the charge never reset (%d -> %d)' % (c0, body.ints[0x10000083]),
          not st and not free and any(k[1:3] == (0, 0xa) for k in kin_air) and body.ints[0x10000083] >= c0 + 7,
          (st, free, kin_air, body.ints[0x10000083]))
    check('v1.4: the landing\'s motion change keeps Spirit Bomb\'s slowed rate (MotionModule(0x4) = length / (full x '
          'SB_SLOW) = %s, not Aura Sphere\'s length / full)' % (rates[0][2] if rates else None),
          len(rates) == 1 and abs(rates[0][2] - body.len / 112.5) < 1e-4, rates)
    # air charge -> landing: the same status, charge kept, ground kinetics
    body, p, st, free = hold(2, 30)
    tick(body, p, 10)
    c0 = body.ints[0x10000083]
    p.setG('global19', 2)
    p.setG('global18', 0)
    body.calls = []
    tick(body, p)
    kin = [c for c in body.calls if c[0] == 'kinetic']
    check('v1.3: air charge -> landing: still in Hold (no status asked), its charge kept and going on (%d -> %d), '
          'ground kinetics (KineticModule(0, 6))' % (c0, body.ints[0x10000083]),
          not st and not free and c0 <= body.ints[0x10000083] <= c0 + 1 and p.GF('sb_acc') > c0 and any(k[1:3] == (0, 6) for k in kin), (st, kin))
    p.setG('global19', 0)
    tick(body, p, 10)
    body.ctrl.add((0x2710, 0x1))
    c1 = body.ints[0x10000083]
    tick(body, p)
    check('...air -> land -> release: the shot (0x159) with the charge it had (%d)' % c1,
          st == [0x159] and body.ints[0x10000083] in (c1, c1 + 1), (st, body.ints[0x10000083]))
    # shield cancel (ground): shield (0x1B), the charge stored
    body, p, st, free = hold(0, 40)
    tick(body, p, 5)
    body.wm15.add(0x1E000029)
    body.ctrl.add((0x2712, 0x3))
    c2 = body.ints[0x10000083]
    tick(body, p)
    check('v1.3: shield cancel: Guard (0x1B), the charge kept (%d) for the next Start' % c2,
          st == [0x1B] and body.ints[0x10000083] in (c2, c2 + 1) and not free, (st, body.ints[0x10000083]))
    # a hit during the charge: out of the move; the aura ended by his MSC, the charge never zeroed by it
    body, p, st, free = hold(0, 40)
    p.setG('global4', 0x157)
    p.run('sb_flag_update')
    body.effects = []
    c3 = body.ints[0x10000083]
    p.setG('global4', 0x45)
    p.run('sb_flag_update')
    p.run('sb_flag_update')
    kills = [e for e in body.effects if e[0] == 0x2723]
    check('v1.3: a hit during the charge (Damage 0x45): XV2\'s aura and fire ended once (EffectModule 0x2723), '
          'VAR_30 0, the charge (%d) untouched' % c3, sorted(k[1] for k in kills) == [0x31E0020, 0x31E0026] and
          body.vars.get(0x0F00031E) == 0.0 and body.ints[0x10000083] == c3, (kills, body.vars.get(0x0F00031E)))
    body2, p2, st2, _f = hold(0, 0)
    p2.setG('global4', 0x157)
    p2.run('sb_flag_update')
    body2.effects = []
    for g in (0x152, 0x157, 0x158):
        p2.setG('global4', g)
        p2.run('sb_flag_update')
    check('...in Start / Hold / Max: the aura left alone', not body2.effects, body2.effects)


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
    check('the Start main: his VAR_30 1 (in the move), VAR_29 0, the count 0', body.vars.get(0x0F00031E) == 1.0 and
          body.vars.get(0x0F00031D) == 0.0 and p.G('ssb_n') == 0)
    del st[:]
    p.setG('ssb_out', 0)
    p.setG('ssb_cool', 0)
    turns, vys, arts, ends, frames = [], [], [], [], []
    body.len, body.end = 14, False
    for k in range(0, 237):
        # the motion played may be the 14-frame vanilla SpecialNStart (the user's case): it stops at its end
        body.frame = float(min(k, 13))
        body.end = k >= 13
        body.opp = (60.0, -30.0)
        body.calls, body.articles = [], []
        p.setG('global18', 0 if k < 39 else 2)
        p.run('func_2303')
        n = p.G('ssb_n')
        frames.append((n, body.vars.get(0x0F00031D), body.vars.get(0x0F00031E)))
        turns += [n for x in body.calls if x[:2] == ('posture', 1)]
        vys += [(k, x[3]) for x in body.calls if x[0] == 'kinetic' and x[1:3] == (0x11, 1)]
        body.y += vys[-1][1] if vys and vys[-1][0] == k else 0.0
        arts += [(n, a) for a in body.articles]
        if st:
            ends.append(n)
    check('his count, not the motion: 1 a frame from the first, VAR_29 = it, VAR_30 1 (the motion stopped at 14)',
          all(fr == (k + 1, float(k + 1), 1.0) for k, fr in enumerate(frames)), frames[:3])
    check('the status does not end at the short motion\'s end (frame 14): it runs 237 frames on', ends == [], ends)
    check('the bomb made at his frame 75 (ArticleModule generate 0), shot at 76 with the game\'s shot (0x2719, 0: '
          'ACMD Set_ExAnchored_Article_Action, vanilla Lucario\'s SpecialNShoot): let go of his hand',
          arts == [(75, (0x2710, 0)), (76, (0x2719, 0))], arts)
    check('...never a bare status request (0x2713: v1.2\'s bomb stayed anchored to his hand, never thrown, removed '
          'at the move\'s end)', not any(a[0] == 0x2713 for _n, a in arts), arts)
    check('he turns toward the nearest opponent behind him (every 8 frames) until the throw (179), not after',
          turns and all(t % 8 == 0 and t < 179 for t in turns), turns[:5])
    check('the rise: 46 units over his start by frame 72 (XV2\'s root), ~43 at the end', 40.0 < body.y < 47.0,
          body.y)
    check('no Hold / Shoot from it', 0x157 not in st and 0x159 not in st)
    del st[:]
    p.setG('global18', 2)
    p.run('func_2303')
    check('frame 238 (the move\'s end) in the air: Fall (0xE)', st == [0xE] and p.G('ssb_n') == 238, st)
    p.setG('ssb_n', 237)
    del st[:]
    p.setG('global18', 0)
    p.run('func_2303')
    check('...on the ground: Wait (0)', st == [0], st)
    body.end = False
    body.len = 112
    # out of the move: the bomb is told
    p.setG('global4', 0x47)
    p.run('ssb_update')
    check('out of the move (hit: status 0x47): VAR_30 and VAR_29 cleared (a forming bomb fizzles)',
          body.vars.get(0x0F00031E) == 0.0 and body.vars.get(0x0F00031D) == 0.0)
    p.setG('global4', 0x152)
    body.vars[0x0F00031E] = 1.0
    p.run('ssb_update')
    check('...in it: left alone', body.vars.get(0x0F00031E) == 1.0)
    p.setG('global4', 0)
    # the cooldown
    p.setG('ssb_out', 0)
    p.setG('ssb_cool', 0)
    p.setG('ssb_n', 75)
    p.setG('global18', 2)
    p.run('ssb_frame')
    check('the bomb out (from his frame 75): neutral special does nothing', p.G('ssb_out') > 0 and press(0) == [] and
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

    def blocks(form, fn, h=0x556BA434):
        f = acmd.ACMDFile.load(os.path.join(pkg, 'fighter', form, 'script/animcmd/weapon/auraball', fn + '.bin'))
        cs = [c for c in f.scripts[h] if c.ident != acmd.END]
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
    # v1.4 ("the final hit of each charge has too little hitstun"): Smash 4's knockback on Marth (weight 90) with the
    # stage's small hits taken first (weapons/auraball.c sb_hits_of / sb_small_dmg / sb_final_dmg, aura 1)
    def kb(pct, d, kbg, bkb, w=90.0):
        p = pct + d
        return ((p / 10.0 + p * d / 20.0) * (200.0 / (w + 100.0)) * 1.4 + 18.0) * kbg / 100.0 + bkb
    kb0 = []
    for lv in range(1, 6):
        h = per[lv][0]
        hits = {1: 5, 2: 6, 3: 7, 4: 8, 5: 10}[lv]
        smalls = (0.9 + 0.1 * lv) * (hits - 1)
        kb0.append(kb(smalls, 3.5 + 2.5 * lv + (lv // 5), h['KBG'], h['BKB']))
    check('v1.4: the final hit tumbles at every stage from 0 %% (knockback >= 80 on Marth: %s), more each stage, '
          'at least vanilla Aura Sphere\'s full charge (81.7) from stage 1' % [round(k, 1) for k in kb0],
          all(k >= 80 for k in kb0) and all(b > a for a, b in zip(kb0, kb0[1:])) and kb0[0] >= 81.7, kb0)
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
    names = [[acmd.INFO[c.ident]['name'] for c in body.scripts[acmd.crc(n)]] for n in ('SpecialNStart',
                                                                                       'SpecialAirNStart')]
    check('Mega Lucario\'s SpecialNStart: no GENERATE_ARTICLE (v1.2: his MSC makes the bomb at its own frame 75)',
          names[0] == ['Script_End'], names)
    # v1.2: the phases play motions 4 and 5 in turn: both scripts hold the same blocks
    van = (0x031E0012, 0x031E000F)
    for form in ('lucario', 'lucariom'):
        for fn in ('game', 'effect', 'sound'):
            a, b = blocks(form, fn), blocks(form, fn, 0x2DCF555F)
            check('%s weapon %s: motion 5 (0x2DCF555F) has motion 4\'s blocks (VAR_0 > 0)' % (form, fn),
                  {k: [(c.ident, c.params) for c in v] for k, v in a.items() if k} ==
                  {k: [(c.ident, c.params) for c in v] for k, v in b.items() if k})
        eb = blocks(form, 'effect')
        modes = (1, 2, 3, 4, 5, 6) if form == 'lucario' else (7, 8, 9, 11, 12)
        for m in modes:
            blk = eb.get(float(m), [])
            killed = {c.params[0] for c in blk if c.name == 'Terminate_Graphic_Effect'}
            made_ = [c for c in blk if c.name == 'External_Graphic']
            check('%s ball VAR_0 %d: Aura Sphere\'s own look ended (0x31E0012 / 0x31E000F), its own effects made' % (
                form, m), set(van) <= killed and made_ and not {c.params[0] for c in made_} & set(van),
                  (sorted(killed), [hex(c.params[0]) for c in made_]))
        for h in (0x556BA434, 0x2DCF555F):
            for m, blk in blocks(form, 'effect', h).items():
                if m:
                    check('%s ball %08X VAR_0 %d: no Aura Sphere effect made' % (form, h, int(m)), not [
                        c for c in blk if c.name == 'External_Graphic' and c.params[0] in van])
    gl = blocks('lucario', 'game')
    el = blocks('lucario', 'effect')
    check('Spirit Bomb flying (VAR_0 2, the hitbox\'s block): visible (v1: no effects, the ball invisible)',
          hbs(gl[2.0]) and [c for c in el[2.0] if c.name == 'External_Graphic'])
    le = acmd.ACMDFile.load(os.path.join(pkg, 'fighter/lucario/script/animcmd/body/effect.bin')).scripts
    aura_ids = None
    for n in ('SpecialNStart', 'SpecialAirNStart'):
        eg_ = [c for c in le[acmd.crc(n)] if c.name == 'External_Graphic' and c.params[0] >> 16 == 0x31E and
               (c.params[0] & 0xFFFF) >= 0x20]
        syn = acmd.INFO[eg_[0].ident]['syntax'] if eg_ else []
        aura_ids = [c.params[0] for c in eg_]
        check('v1.3: Lucario\'s %s: XV2\'s aura and fire on his right hand (RHandN 0x14, XV2\'s b_R_Hand) at XV2\'s '
              'scales 0.5 / 0.6 (v1.2: round his middle at 2 / 1, "lodged in his core")' % n,
              len(eg_) == 2 and all(c.params[1] == 0x14 and c.params[syn.index('Y')] == 0.0 for c in eg_) and
              [round(c.params[syn.index('Size')], 3) for c in eg_] == [0.5, 0.6], [c.params for c in eg_])
    def egs(n):
        return [c.params[0] for c in le.get(acmd.crc(n)) or [] if c.name == 'External_Graphic']
    check('v1.3: the aura started once (Start), not again in Hold (v1.2: two of each)',
          not [g for g in egs('SpecialNHold') if g in aura_ids], egs('SpecialNHold'))
    kills = lambda n: [c.params[0] for c in le.get(acmd.crc(n)) or [] if c.name.startswith('Terminate_Graphic')]
    check('v1.3: the shot ends it (SpecialNShoot / SpecialAirNShoot: both terminated)',
          all(set(aura_ids) <= set(kills(n)) for n in ('SpecialNShoot', 'SpecialAirNShoot')),
          (kills('SpecialNShoot'), kills('SpecialAirNShoot')))
    check('v1.3: no Aura Sphere ball (0x31E001F) at full charge (SpecialNMax: the "regular aura sphere on full '
          'charge")', 0x31E001F not in egs('SpecialNMax') + egs('SpecialAirNMax'),
          (egs('SpecialNMax'), egs('SpecialAirNMax')))
    src = open(os.path.join(ROOT, 'fighters', 'lucario', 'lucario.c')).read()
    check('v1.3: his MSC\'s aura ids are the ACMD\'s (SB_AURA / SB_FIRE)', aura_ids == [
        int(re.search(r'#define SB_AURA (0x[0-9a-f]+)', src).group(1), 16),
        int(re.search(r'#define SB_FIRE (0x[0-9a-f]+)', src).group(1), 16)], aura_ids)
    lb = acmd.ACMDFile.load(os.path.join(pkg, 'fighter/lucario/script/animcmd/body/game.bin'))
    sc = lb.scripts[acmd.crc('SpecialNShoot')]
    check('Lucario\'s SpecialNShoot: the release at frame 9', sc[0].params[0] == 9.0)
    # the sounds (XV2's: tools/lucario_spiritbomb_sound.py)
    def sounds(blk):
        return [(c.name, c.params[0]) for c in blk if 'Sound' in c.name or c.name == 'FRAME']
    ws = blocks('lucario', 'sound')
    shot, hit = ('Sound_Effect', SND.SB_SE_SHOT), ('Sound_Effect', SND.SB_SE_HIT)
    stop = ('Stop_Sound_Effect', SND.SB_SE_SHOT)
    check('Spirit Bomb sounds: Shot_L at the release (VAR_0 2), Shot_Short + Shot_L at the final hit (it stopped '
          'first), Shot_L stopped and Shot_Short at the pop / fizzle, none in his hand', sounds(ws[2.0]) == [shot] and
          sounds(ws[3.0]) == [stop, hit, shot] and sounds(ws[5.0]) == sounds(ws[6.0]) == [stop, hit] and
          not sounds(ws.get(1.0, [])) and 4.0 not in ws, {k: sounds(v) for k, v in ws.items() if k})
    check('Spirit Bomb: no new sound while VAR_0 is 0 (Kirby\'s copy: the vanilla charge script, silent)',
          not set(ALL_SE) & {v for _n, v in sounds(ws.get(0.0, []))})
    wm = blocks('lucariom', 'sound')
    stops = [('Stop_Sound_Effect', SND.SSB_SE_FIRE), ('Stop_Sound_Effect', SND.SSB_SE_BORN)]
    check('Super Spirit Bomb sounds: Born at its frame 13 (his 89: XV2 166 in v1.4\'s timing), Fire from the throw, '
          'Act each later small hit, Fire / Born stopped then End at the explosion, stopped at the fizzle',
          sounds(wm[7.0]) == [('FRAME', 13.0), ('Sound_Effect', SND.SSB_SE_BORN)] and sounds(wm[8.0]) == [('Sound_Effect', SND.SSB_SE_FIRE)]
          and sounds(wm[12.0]) == [('Sound_Effect', SND.SSB_SE_ACT)] and
          sounds(wm[9.0]) == stops + [('Sound_Effect', SND.SSB_SE_END)] and sounds(wm[11.0]) == stops and 10.0 not in wm,
          {k: sounds(v) for k, v in wm.items()})
    lbs = acmd.ACMDFile.load(os.path.join(pkg, 'fighter/lucario/script/animcmd/body/sound.bin')).scripts
    check('Lucario\'s SpecialNStart / SpecialAirNStart: XV2\'s Charge (Aura Sphere\'s charge loop out)', all(
        sounds(lbs[acmd.crc(n)]) == [('Sound_Effect', SND.SB_SE_CHARGE)] for n in ('SpecialNStart', 'SpecialAirNStart')))
    check('Lucario\'s SpecialNHold: his voice at frame 2 only (Aura Sphere\'s charge loops A1 / A2 / A3 out)',
          sounds(lbs[acmd.crc('SpecialNHold')]) == [('FRAME', 2.0), ('Transient_Sound_Effect', 0x560002)])
    mbs = acmd.ACMDFile.load(os.path.join(pkg, 'fighter/lucariom/script/animcmd/body/sound.bin')).scripts
    want = [('Transient_Sound_Effect', SND.SSB_SE_KIDAME), ('FRAME', 40.0), ('Transient_Sound_Effect', SND.SSB_SE_JUMP),
            ('FRAME', 75.0), ('Transient_Sound_Effect', SND.SSB_SE_ACT), ('Transient_Sound_Effect', 0x91F0002)]
    check('Mega Lucario\'s SpecialNStart / SpecialAirNStart: Kidame 0, Jump 40, Act 75 (XV2\'s BAC 0 / 80 / 150 x 0.5, '
          'transient: they end with the move), his voice at the bomb', all(
              sounds(mbs[acmd.crc(n)]) == want for n in ('SpecialNStart', 'SpecialAirNStart')))
    for form in ('lucario', 'lucariom'):
        path = os.path.join(pkg, 'fighter', form, 'script/animcmd/body/sound.bin')
        check('%s body sound.bin round-trips' % form, acmd.ACMDFile.load(path).encode() == open(path, 'rb').read())
    for form in ('lucario', 'lucariom'):
        for fn in ('game', 'effect', 'sound'):
            path = os.path.join(pkg, 'fighter', form, 'script/animcmd/weapon/auraball', fn + '.bin')
            raw = open(path, 'rb').read()
            check('%s weapon %s.bin round-trips' % (form, fn), acmd.ACMDFile.load(path).encode() == raw)


# ---------------------------------------------------------------- the sounds (the banks)
ALL_SE = {sid: (form, ti, name, wav, tgt) for form, (_b, ents) in SND.TONES.items()
          for sid, ti, name, wav, tgt, _k in ents}
# where each may be played (the package's scripts; the MSC: by its #define)
# (v1.2: the balls' phases play motions 4 and 5 in turn: both scripts hold the blocks)
SE_USERS = {SND.SB_SE_CHARGE: {('lucario', 'body', 'SpecialNStart'), ('lucario', 'body', 'SpecialAirNStart')},
            SND.SB_SE_SHOT: {('lucario', 'weapon/auraball', 0x556BA434), ('lucario', 'weapon/auraball', 0x2DCF555F)},
            SND.SB_SE_HIT: {('lucario', 'weapon/auraball', 0x556BA434), ('lucario', 'weapon/auraball', 0x2DCF555F)},
            SND.SSB_SE_KIDAME: {('lucariom', 'body', 'SpecialNStart'), ('lucariom', 'body', 'SpecialAirNStart')},
            SND.SSB_SE_JUMP: {('lucariom', 'body', 'SpecialNStart'), ('lucariom', 'body', 'SpecialAirNStart')},
            SND.SSB_SE_ACT: {('lucariom', 'body', 'SpecialNStart'), ('lucariom', 'body', 'SpecialAirNStart'),
                             ('lucariom', 'weapon/auraball', 0x556BA434), ('lucariom', 'weapon/auraball', 0x2DCF555F)},
            SND.SSB_SE_BORN: {('lucariom', 'weapon/auraball', 0x556BA434), ('lucariom', 'weapon/auraball', 0x2DCF555F)},
            SND.SSB_SE_FIRE: {('lucariom', 'weapon/auraball', 0x556BA434), ('lucariom', 'weapon/auraball', 0x2DCF555F)},
            SND.SSB_SE_END: {('lucariom', 'weapon/auraball', 0x556BA434), ('lucariom', 'weapon/auraball', 0x2DCF555F)}}
SE_DEFINES = {'fighters/lucario/lucario.c': {'SB_SE_CHARGE'},
              'fighters/lucario/weapons/auraball.c': {'SB_SE_SHOT', 'SB_SE_HIT'},
              'fighters/lucariom/weapons/auraball.c': {'SSB_SE_ACT', 'SSB_SE_BORN', 'SSB_SE_FIRE'}}


def msc_sound_ids():
    """the sound IDs the MSC sources (Lucario's, Mega Lucario's, Kirby's) name: {id: [(file, the #define or None)]}"""
    out = {}
    files = []
    for form in ('lucario', 'lucariom', 'kirby'):
        d = os.path.join(ROOT, 'fighters', form)
        for r, _ds, fs in os.walk(d):
            files += [os.path.join(r, f) for f in fs if f.endswith('.c')]
    for path in sorted(files):
        rel = os.path.relpath(path, ROOT)
        for line in open(path):
            m = re.match(r'\s*#define\s+(\w+)\s+0x([0-9a-fA-F]+)', line)
            for h in re.findall(r'0x([0-9a-fA-F]{6,8})\b', line):
                v = int(h, 16)
                if v in ALL_SE:
                    out.setdefault(v, []).append((rel, m.group(1) if m and int(m.group(2), 16) == v else None))
    return out


def msc_sound_tests():
    print('--- the sounds (the MSC)')
    allids = msc_sound_ids()
    # v1.5 (kirby_copies_v1): Kirby's Lucario copy plays XV2's Charge from his MSC (kirby.c lsbk_se_charge, as
    # lucario.c's sb_se_charge); every other use is Lucario's / Mega Lucario's #defines
    kirby = {v: [r for r, _n in us if r.startswith('fighters/kirby')] for v, us in allids.items()}
    ids = {v: [(r, n) for r, n in us if not r.startswith('fighters/kirby')] for v, us in allids.items()}
    ids = {v: us for v, us in ids.items() if us}
    named = {rel: {n for v in ids.values() for r, n in v if r == rel} for rel in SE_DEFINES}
    check('the MSC names the replaced tones\' IDs only in its #defines (SB_SE_* / SSB_SE_*), as '
          'tools/lucario_spiritbomb_sound.py has them', all(n is not None for v in ids.values() for _r, n in v) and
          named == SE_DEFINES and all(getattr(SND, n) == v for v, us in ids.items() for _r, n in us), ids)
    klines = [line.split('//')[0] for line in open(os.path.join(ROOT, 'fighters/kirby/kirby.c'))]
    klines = [line for line in klines if '0x230060' in line.lower()]
    check('v1.5: Kirby\'s MSC (kirby.c, his weapons) names only XV2\'s Charge (0x230060), in code once, in '
          'lsbk_se_charge (his Lucario copy\'s Spirit Bomb)', {v for v, rs in kirby.items() if rs} == {SND.SB_SE_CHARGE}
          and set(kirby[SND.SB_SE_CHARGE]) == {'fighters/kirby/kirby.c'} and len(klines) == 1 and
          'lsbk_se_charge' in klines[0], (kirby, klines))


def acmd_ids(path):
    import acmd
    f = acmd.ACMDFile.load(path)
    out = {}
    for h, cs in f.scripts.items():
        for c in cs:
            for prm in c.params:
                if isinstance(prm, int) and prm in ALL_SE:
                    out.setdefault(prm, set()).add(h)
    return out


def scripts_of(root):
    out = {}
    for r, _ds, fs in os.walk(os.path.join(root, 'script', 'animcmd')):
        for f in fs:
            if f.endswith('.bin'):
                out[os.path.relpath(os.path.join(r, f), root)] = os.path.join(r, f)
    return out


def sound_tests(pkg, ldir, mdir, kdir, table_path):
    import acmd
    import fighter_own_bank as FB
    import fighter_sound as FS
    import minecraft_sound as ms
    print('--- the sounds (the banks)')
    table = FB.Table(open(table_path, 'rb').read())
    names = {acmd.crc(n): n for n in ('SpecialNStart', 'SpecialAirNStart')}
    # who plays them: every ACMD of Lucario / Mega Lucario (the package's over the install's) and Kirby
    found = {}
    for form, src in (('lucario', ldir), ('lucariom', mdir), ('kirby', kdir)):
        files = scripts_of(src)
        if form != 'kirby':
            files.update(scripts_of(os.path.join(pkg, 'fighter', form)))
        for rel, path in sorted(files.items()):
            part = os.path.dirname(os.path.relpath(rel, 'script/animcmd'))
            for sid, hs in acmd_ids(path).items():
                for h in hs:
                    found.setdefault(sid, set()).add((form, part, names.get(h, h)))
    check('the replaced tones\' IDs: played only by the new scripts (Lucario / Mega Lucario / Kirby ACMD, every '
          'file)', all(found.get(sid, set()) == SE_USERS[sid] for sid in ALL_SE),
          {hex(k): sorted(map(str, v)) for k, v in found.items() if v != SE_USERS.get(k)})
    check('Kirby\'s ACMD plays none of them (his copy: Lucario\'s Aura Sphere tones Special_N01 / N01_S / M / L, '
          'kept)', not any(f == 'kirby' for v in found.values() for f, _p, _n in v))
    seqs = []
    for src, nm in ((ldir, 'Lucario'), (mdir, 'LucarioM')):
        _v, _sid, ss = FS.sqb(open(os.path.join(src, 'sound', 'soundseq_%s.sqb' % nm), 'rb').read())
        seqs += [ch[0] for q in ss if q for ch in q[2]]
    check('nor the sound sequences (soundseq_Lucario / LucarioM.sqb)', not set(seqs) & set(ALL_SE))
    for form, (bank_name, ents) in SND.TONES.items():
        src = ldir if form == 'lucario' else mdir
        old = open(os.path.join(src, 'sound', bank_name + '.nus3bank'), 'rb').read()
        new = open(os.path.join(pkg, 'fighter', form, 'sound', bank_name + '.nus3bank'), 'rb').read()
        _n, bank_id = FB.binf(old)
        row = table.row_of(bank_id)
        labels = table.tones(row)
        for sid, ti, tname, wav, tgt, keep in ents:
            check('%s 0x%X: row 0x%X\'s label 0x%X reaches tone %d (%s), no other label does' % (
                bank_name, sid, row, sid & 0xFFFF, ti, tname), sid >> 16 == row and labels[sid & 0xFFFF] == ti and
                labels.count(ti) == 1)
            nm0, _v0, a0 = SND.tone_audio(old, ti)
            nm1, v1, a1 = SND.tone_audio(new, ti)
            x = SND.decode_idsp(a1)[:, 0]
            eff = SND.loudness(x) + v1
            secs = len(x) / SND.RATE
            n0 = struct.unpack('>I', a0[0x10:0x14])[0]
            check('%s: was a silent placeholder (%d samples), now %s (%.2f s, one-shot, volume %+.1f dB <= +1.5, '
                  'loudness %.1f dB, the target %.1f +- 2.5)' % (tname, n0, wav, secs, v1, eff, tgt),
                  nm0 == nm1 == tname and n0 <= SND.PLACEHOLDER_MAX * SND.RATE and
                  not SND.decode_idsp(a0).any() and struct.unpack('>H', a1[0x4C:0x4E])[0] == 0 and
                  v1 <= 1.5 and abs(eff - tgt) <= 2.5 and secs > 0.5)
        # v1.4 ("still loud by comparison to other sounds"): every tone of the two moves under Aura Sphere's own (the
        # same bank's Special_N01 / N05 - N07 _S / _M / _L): its loudness + volume under the quietest Aura Sphere
        # release (N05_S), its peak + volume under every Aura Sphere release's (N05 - N07)
        refs = []
        _s, t_all = ms.tones_of(new)
        for i in range(len(t_all)):
            try:
                nm, vv, aa = SND.tone_audio(new, i)
            except Exception:       # noqa: BLE001
                continue
            if re.search(r'_Special_N0[1567]_[SML]$', nm):
                xx = SND.decode_idsp(aa)[:, 0]
                refs.append((nm, SND.loudness(xx) + vv, 20 * math.log10(max(1e-9, abs(xx).max())) + vv))
        rel = min(r[1] for r in refs if r[0].endswith('_N05_S'))
        pk = min(r[2] for r in refs if not r[0].endswith(('_N01_S', '_N01_M', '_N01_L')))
        mine_lv = []
        for sid, ti, tname, _w, _t, _k in ents:
            _nm, vv, aa = SND.tone_audio(new, ti)
            xx = SND.decode_idsp(aa)[:, 0]
            mine_lv.append((tname, round(float(SND.loudness(xx) + vv), 1),
                            round(float(20 * math.log10(abs(xx).max()) + vv), 1)))
        check('v1.4: %s: every Spirit Bomb tone quieter than Aura Sphere\'s (loudness under N05_S %.1f, peak under '
              'every Aura Sphere release\'s, the lowest %.1f dB): %s' % (bank_name, rel, pk, mine_lv),
              len(refs) >= 12 and all(lv < rel and p_ < pk for _n, lv, p_ in mine_lv), mine_lv)
        _s, t_old = ms.tones_of(old)
        _s, t_new = ms.tones_of(new)
        mine = {ti for _sid, ti, _n, _w, _t, _k in ents}
        same = True
        for i in range(len(t_old)):
            if i in mine:
                continue
            try:
                h0, n0, r0 = ms.parse_entry(t_old[i])
                h1, n1, r1 = ms.parse_entry(t_new[i])
            except (IndexError, AssertionError):
                same &= t_old[i] == t_new[i]
                continue
            same &= (h0, n0, r0[:4], r0[12:]) == (h1, n1, r1[:4], r1[12:]) and \
                SND.tone_audio(old, i)[2] == SND.tone_audio(new, i)[2]
        check('%s: %d tones as before, every other tone the install\'s (entry and audio)' % (bank_name, len(t_old)),
              len(t_old) == len(t_new) and same)
    # Sm4shCommand's own sound code (v1.7.33+ Nus3Bank / Idsp / SoundLabelTable)
    cs_check(pkg, ldir, mdir, table_path)


def cs_check(pkg, ldir, mdir, table_path):
    d = os.path.join(HERE, 'Sm4shCommand', 'SM4SHCommand', 'Classes', 'Sound')
    mono = '/usr/lib/mono/4.5'
    csc = '/usr/lib/dotnet/sdk/8.0.134/Roslyn/bincore/csc.dll'
    if not (os.path.isfile(csc) and os.path.isdir(mono)):
        check('Sm4shCommand\'s sound code: Mono / Roslyn here', False, 'not found: skipped')
        return
    tmp = tempfile.mkdtemp()
    exe = os.path.join(tmp, 'SbSoundCheck.exe')
    r = subprocess.run(['dotnet', csc, '-nologo', '-out:' + exe, '-nostdlib'] +
                       ['-r:%s/%s.dll' % (mono, n) for n in ('mscorlib', 'System', 'System.Core')] +
                       [os.path.join(HERE, 'lucario_spiritbomb_sound_check.cs')] +
                       [os.path.join(d, f) for f in ('Nus3Bank.cs', 'Idsp.cs', 'SoundLabelTable.cs')],
                       capture_output=True, text=True)
    check('lucario_spiritbomb_sound_check.cs compiles with Sm4shCommand\'s Nus3Bank / Idsp / SoundLabelTable',
          r.returncode == 0, (r.stdout + r.stderr)[-600:])
    if r.returncode:
        return
    keep = [0x23005F, 0x2300A1, 0x2300A2, 0x2300A3, 0x230062, 0x230098, 0x2300C7, 0x8670034, 0x8670065, 0x8670037]
    ids = sorted(ALL_SE) + keep

    def run(root, sub):
        banks = [os.path.join(root, *(sub(form) + ['sound', b + '.nus3bank'])) for form, (b, _e) in SND.TONES.items()]
        return subprocess.run(['mono', exe, table_path] + banks + ['--'] + ['%X' % i for i in ids],
                              capture_output=True, text=True)
    r = run(pkg, lambda form: ['fighter', form])
    r0 = subprocess.run(['mono', exe, table_path, os.path.join(ldir, 'sound', 'snd_se_Lucario.nus3bank'),
                         os.path.join(mdir, 'sound', 'snd_se_LucarioM.nus3bank'), '--'] + ['%X' % i for i in keep],
                        capture_output=True, text=True)
    was = {int(ln.split()[1], 16): ln.split() for ln in r0.stdout.split('\n') if ln.startswith('ID ')}
    lines = r.stdout.split('\n')
    bl = [ln.split() for ln in lines if ln.startswith('BANK ')]
    check('Sm4shCommand\'s Nus3Bank loads both banks and rebuilds them byte for byte (Build)', r.returncode == 0 and
          len(bl) == 2 and all(b[4] == '1' for b in bl), r.stdout[-400:] + r.stderr[-400:])
    got = {int(ln.split()[1], 16): ln.split() for ln in lines if ln.startswith('ID ')}
    ok = True
    for sid, (form, ti, name, _w, _t) in ALL_SE.items():
        g = got.get(sid)
        ok &= g is not None and g[2] != 'NONE' and int(g[3]) == ti and g[4] == name and g[5:9] == [
            'Audio', 'IDSP', '1', '48000'] and g[10] == '0' and float(g[11]) <= 1.5 and int(g[12]) > 20000
    check('...each new ID resolved through soundlabeltable to its tone: audio, IDSP, mono 48 kHz, one-shot, decoded '
          '(Idsp.Decode) at a peak over 20000', ok, {hex(k): v[2:] for k, v in got.items()})
    check('...Aura Sphere\'s own IDs (Kirby\'s copy, the vanilla auraball, Mega Lucario\'s) reach the same tones as in '
          'the install (tone, name, length, loop, volume, decoded peak)', len(was) == len(keep) and
          all(got.get(i) == was[i] for i in keep), {hex(k): (got.get(k), v) for k, v in was.items() if got.get(k) != v})


def motion_tests(mdir, vdir):
    """the Super Spirit Bomb animation as shipped (v1: fighter/lucariom/motion/body) against Mega Lucario's vanilla
    pacs (his motion table's keys: the RPX's kind 0x3D table names the same FitLucarioBody...SpecialNStart files)"""
    import omo
    print('--- Mega Lucario\'s Super Spirit Bomb animation (the pacs)')
    lucario = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(mdir))), 'lucario', 'motion', 'body')
    for part in ('main', 'lhand', 'rhand'):
        got = {n: omo.Omo(d).frames for n, d in omo.pac_read(os.path.join(mdir, part + '.pac'))}
        van = {n: omo.Omo(d).frames for n, d in omo.pac_read(os.path.join(vdir, part + '.pac'))}
        for m in ('SpecialNStart', 'SpecialAirNStart'):
            want = [n for n in van if n.endswith('D00' + m + '.omo')]
            check('%s.pac: %s under the vanilla name (%s), 238 frames (vanilla %s)' % (
                part, m, want[0] if want else '?', van.get(want[0]) if want else '?'),
                len(want) == 1 and got.get(want[0]) == 238, {n: f for n, f in got.items() if m in n})
        check('%s.pac: every vanilla entry kept (%d)' % (part, len(van)), set(van) <= set(got), set(van) - set(got))
    # v1.3 ("stiffer than it should be"): the right hand's fingers curl as XV2's (v1: no rotation track, the vanilla
    # Start has none: the hand flat and still), for both forms; Lucario's tail and swing helpers move (v1: rest)
    def moving(pac, motion, names):
        e = {n: omo.Omo(d) for n, d in omo.pac_read(pac)}
        o = [v for n, v in e.items() if n.endswith('D00' + motion + '.omo')][0]
        out = []
        for nd in o.nodes:
            if names is None or nd[1] in names:
                qs = [o.sample(nd[1], f)[1] for f in range(o.frames)]
                out.append(max(2 * math.degrees(math.acos(min(1.0, abs(sum(a * b for a, b in zip(qs[0], q))))))
                               for q in qs))
        return out
    fing = {0x6A235803, 0xF37522B5, 0xB8A0EB7B}       # RIndex1N, RMiddle1N, RRing1N (both forms' model.vbn)
    for d, label in ((mdir, 'Mega Lucario'), (lucario, 'Lucario')):
        for m in ('SpecialNStart', 'SpecialAirNStart'):
            if os.path.exists(os.path.join(d, 'rhand.pac')):
                mv = moving(os.path.join(d, 'rhand.pac'), m, fing)
                check('v1.3: %s %s: the right hand\'s fingers move (XV2\'s curls: %s degrees; v1 none)' % (
                    label, m, [round(x) for x in mv]), len(mv) == 3 and min(mv) > 20, mv)
    if os.path.exists(os.path.join(lucario, 'lucariopt2.pac')):
        for m in ('SpecialNStart', 'SpecialNHold', 'SpecialNMax', 'SpecialNShoot'):
            mv = moving(os.path.join(lucario, 'lucariopt2.pac'), m, None)
            sw = moving(os.path.join(lucario, 'lucariosw1.pac'), m, None)
            check('v1.3: Lucario %s: his tail and swing helpers move (vanilla\'s own, stretched; the tail up to %d '
                  'degrees; v1 still)' % (m, max(mv)), max(mv) > 5 and max(sw) > 1, (mv, sw))


def main():
    mot = None
    if '--motions' in sys.argv:
        k = sys.argv.index('--motions')
        mot = sys.argv[k + 1:k + 3]
        del sys.argv[k:k + 3]
    pkg = sys.argv[1] if len(sys.argv) > 1 else None
    inst = sys.argv[2:6] if len(sys.argv) > 5 else None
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
    fire_path_tests(built)
    ssb_tests(built['lucariom'][1])
    lucario_tests(built['lucario'][0])
    mega_tests(built['lucariom'][0])
    ssb_coupled_checks(built)
    lucario_unaffected(built['lucario'][0])
    msc_sound_tests()
    if pkg:
        acmd_tests(pkg)
    if pkg and inst:
        sound_tests(pkg, *inst)
    if mot:
        motion_tests(*mot)
    print('%d checks, %d failed' % (COUNT[0], len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
