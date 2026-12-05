#!/usr/bin/env python3
"""Cementoss's speeds after a hit, on the game's own kinetic code (v3.4.3; fighters/cementoss/README.md "v3.4.3").

  python3 -I tools/cementoss_kinetic_test.py GAME.rpx cementoss.mscsb [--src cementoss.c]

The RPX's real fighter KineticModule (ctor 0x02E78B58, its energies, the kinetic-type setter 0x02C4FA00 / 0x02E7EE14,
the per-frame update 0x02C50058, the sum 0x02C508EC, the MSC handlers 0x02E79100 / 0x02C534E0) runs in unicorn with
the modules it calls faked (WorkModule: Mario's air stats and fighter_param_common's values; DamageModule: the hit's
launch speed; the status: air, its data zero). His compiled MSC runs in tools/cementoss_msc_test.py's interpreter with
KineticModule / KineticModuleF and SPEED_X / SPEED_Y (0x0F000332 / 333: the cave's sum of every energy) answered by it.
--src: the source the mscsb was built from (its function names; default the repo's).

A launch: the kinetic type 0x22 (DamageFlyHi / Lw: energy 4 reset, type 2, to the DamageModule's speed), frames of
tumble, then the status he acts in (its kinetic type), then his MSC:
- set speed: cem_set_speed (every caller: the wall run, forward air homing, gamma's push, the tech, up special) gives
  exactly the speed asked; energy 4 (the launch) holds nothing (v3.4.2: the launch's leftover added)
- direct ones: the down special's stall (cem_g_stall) and his specials' set-up (cem_situation) drop the launch too;
  every function of his that sets an energy's speed (op 0x11 / 0xE on energies 1 - 3) drops it (a source check; the
  universal roll-off's code, rolloff_*, left as Hero's reference has it)
- the air tech in 8 directions (and neutral) after four launches: energy 4 zero on every frame of it, and he moves the
  held way: at the shift's end (frame 9) at least 9.4 units (90 % of the shift's 1.305 x 8) along the stick past the
  neutral tech's path (the air speed cap 2.5 across trims it where the launch's x0.3 meets it; straight down, his fall
  speed: above it gravity only slows him to it, while the neutral path accelerates), and still 5 past it at its end
  (down, gravity brings both paths to his fall speed, so the 0.435 kept that way fades); a launch the game puts
  back on energy 4 in the middle of the tech is dropped (v3.4.2 cleared it its first 8 frames only)
- v3.4.4, the wall run (`wall_run`): his MSC up a wall (cementoss_wallrun_test's line test) on the game's kinetic
  update, after no launch and after one: 60 frames on it, every energy's sum 0 (his MSC places him), gravity off,
  energy 4 empty, his feet rising (the same on v3.4.2 / v3.4.3: the user's wall run report not reproduced here)
Not modelled: energies 5 - 7 (their update needs modules faked here; mask 3: energies 0 - 4 updated), the post-update
speed caps (0x0275FF54), the fighter's own setter's overrides (its vt +0x1C takes kinetic types > 0x63 only; the
types used here are the common set-up's). Exits 1 on a failure.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
COMMON_CSV = os.path.join(os.path.dirname(HERE), 'reference', 'params', 'fighter_param_common.csv')
from unicorn import UC_HOOK_CODE  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR  # noqa: E402
from kind_expand_test import Emu  # noqa: E402
import rpx_patch as R  # noqa: E402

def f2w(v): return struct.unpack('>I', struct.pack('>f', v))[0]
def w2f(w): return struct.unpack('>f', struct.pack('>I', w & 0xffffffff))[0]
def d2f(q): return struct.unpack('>d', struct.pack('>Q', q))[0]
def f2d(v): return struct.unpack('>Q', struct.pack('>d', v))[0]

KM_CTOR = 0x02E78B58
SETTER_VT = 0x1012C72C
NEW = 0x03374578
MSC_KIN = 0x02E79100
UPDATE = 0x02C50058
SUM = 0x02C508EC
SETTYPE = 0x02C4FA00
DAMAGE_SET = 0x02C5474C
ASSERT = 0x032C4E20
MODS = {0x20: 'status', 0x28: 'work', 0x2C: 'ground', 0x44: 'motion', 0x54: 'm54', 0x18: 'posture', 0x24: 'm24',
        0x30: 'm30', 0x38: 'm38', 0x3C: 'm3c', 0x40: 'm40', 0x48: 'm48', 0x4C: 'm4c', 0x50: 'm50', 0x58: 'm58',
        0x5C: 'm5c', 0x60: 'm60', 0x64: 'm64', 0x68: 'm68', 0x6C: 'm6c', 0x70: 'm70', 0x74: 'm74', 0x78: 'm78',
        0x7C: 'm7c', 0x80: 'm80', 0x84: 'm84', 0x88: 'm88', 0x8C: 'm8c', 0x90: 'm90', 0x94: 'm94', 0x98: 'm98',
        0x9C: 'm9c', 0xA0: 'ma0', 0x10: 'm10', 0x14: 'm14', 0x1C: 'm1c'}


class Sim:
    def __init__(self, rpx, params=None):
        e = self.e = Emu(rpx)
        mu = e.mu
        mu.reg_write(UC_PPC_REG_MSR, mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
        d, _s, _e, secs = R.load(rpx)
        for s in secs:          # ps_merge10 fN, fN, fN (the compiler's ps1 save): no-op here
            if s[1] == 1 and s[3] and s[3] < 0x10000000 and s[2] & 4:
                data = bytearray(R.section_data(d, s))
                for o in range(0, len(data) - 3, 4):
                    w = struct.unpack_from('>I', data, o)[0]
                    if w >> 26 == 4 and (w >> 1) & 0x3FF == 592:
                        mu.mem_write(s[3] + o, struct.pack('>I', 0x60000000))
        self.log = []
        self.params = dict(params or {})
        self.flags = {}
        self.ints = {}
        self.situation = 2
        self.unknown = set()
        # stub region
        self.nstub = 0x6000
        self.stubs = e.alloc(4 * self.nstub, b'\0')
        for i in range(self.nstub):
            e.setw(self.stubs + 4 * i, 0x4E800020)
        self.stubfn = {}
        mu.hook_add(UC_HOOK_CODE, self._stub_hit, None, self.stubs, self.stubs + 4 * self.nstub)
        self.next_stub = 0
        e.stub(NEW, lambda em: em.alloc(em.r(3), b'\0'))
        e.stub(ASSERT, lambda em: self.log.append(('assert', em.r(4))))
        # accessor + fake modules
        self.acc = e.alloc(0x200, b'\0')
        self.mods = {}
        for off, name in MODS.items():
            if off == 0x34:
                continue
            self.mods[name] = self.fake_module(name)
            e.setw(self.acc + off, self.mods[name])
        km = self.km = e.alloc(0x600, b'\0')
        e.call(KM_CTOR, km, self.acc)
        e.setw(self.acc + 0x34, km)
        self.setter = e.alloc(0x40, b'\0')
        e.setw(self.setter, SETTER_VT)
        e.setw(km + 0x124, self.setter)
        self.pos = [0.0, 0.0]
        self.dmg = e.alloc(0x80, b'\0')
        mgr = e.alloc(0x200, b'\0')                  # the fighter data manager ([0x102F7024]): kind 0's data
        fd = e.alloc(0x1000, b'\0')
        e.setw(mgr + 0x24, fd)
        e.setw(fd + 0x54 + 0x518, f2w(1.0))
        e.setw(0x102F7024, mgr)
        import csv
        tab = e.alloc(0x1000, b'\0')                 # the common param table ([0x102FDC70], index = id's low bits)
        for row in csv.DictReader(open(COMMON_CSV)):
            i = int(row['index'])
            try:
                v = float(row['value'])
            except ValueError:
                continue
            ident = int(row['id'], 16)
            if row['type'] == 'float':
                e.setw(tab + 4 * i, f2w(v))
                self.params.setdefault(ident, v)
            else:
                e.setw(tab + 4 * i, int(v))
                self.ints.setdefault(ident, int(v))
        e.setw(0x102FDC70, tab)
        rate = e.alloc(0x10, b'\0')                 # the frame rate ([0x102F6C48]: +0 / +4, both 1)
        e.setw(rate, f2w(1.0)); e.setw(rate + 4, f2w(1.0))
        e.setw(0x102F6C48, rate)

    def _stub_hit(self, mu, a, size, ud):
        fn = self.stubfn.get(a)
        if fn:
            fn()

    def new_stub(self, fn):
        a = self.stubs + 4 * self.next_stub
        self.next_stub += 1
        self.stubfn[a] = fn
        return a

    def fake_module(self, name):
        e = self.e
        obj = e.alloc(0x40, b'\0')
        vt = e.alloc(0x800, b'\0')
        e.setw(obj, vt)
        for o in range(0, 0x800, 4):
            e.setw(vt + o, self.new_stub(lambda o=o, name=name: self.module_call(name, o)))
        return obj

    def ret(self, r3=0, f1=None):
        self.e.mu.reg_write(UC_PPC_REG_3, r3 & 0xffffffff)
        if f1 is not None:
            self.e.mu.reg_write(UC_PPC_REG_FPR1, f2d(f1))

    def module_call(self, name, o):
        e = self.e
        r4 = e.r(4)
        if name == 'work':
            if o == 0x44:                       # float param / work float
                v = self.params.get(r4)
                if v is None:
                    self.unknown.add(('float', hex(r4), hex(e.mu.reg_read(UC_PPC_REG_LR))))
                    v = 0.0
                self.log.append(('wf', hex(r4), v))
                return self.ret(0, v)
            if o == 0xE4:                       # flag?
                v = self.flags.get(r4, 0)
                self.log.append(('flag', hex(r4), v))
                return self.ret(v)
            if o == 0x84:
                v = self.ints.get(r4, 0)
                self.log.append(('wi', hex(r4), v))
                return self.ret(v)
            if o == 0x4C:
                self.params[r4] = d2f(e.mu.reg_read(UC_PPC_REG_FPR1))
                self.log.append(('wf=', hex(r4), self.params[r4]))
                return self.ret(0)
            if o in (0xF4, 0xFC):
                self.flags[r4] = 1 if o == 0xF4 else 0
                self.log.append(('flag=', hex(r4), self.flags[r4]))
                return self.ret(0)
        if name == 'status' and o == 0x174:     # the status's data (+8 flags: 0x20000 skips the speed caps)
            if not hasattr(self, 'sdata'):
                self.sdata = e.alloc(0x40, b'\0')
            return self.ret(self.sdata)
        if name == 'm54' and o == 0x11C:        # DamageModule: the hit's data (+0xC / +0x10 the launch speed)
            return self.ret(self.dmg)
        if name == 'status' and o == 0xDC:
            self.log.append(('situation', self.situation))
            return self.ret(self.situation)
        self.log.append(('call', name, hex(o), hex(r4), hex(e.mu.reg_read(UC_PPC_REG_LR))))
        self.unknown.add((name, hex(o), hex(e.mu.reg_read(UC_PPC_REG_LR))))
        return self.ret(0, 0.0)

    # ---- the module
    def energy(self, i):
        tab = self.e.w(self.km + 0x10)
        return self.e.w(tab + 0x10 * i)

    def state(self, i):
        en = self.energy(i)
        b = bytes(self.e.mu.mem_read(en, 0x58))
        x, y = struct.unpack_from('>ff', b, 0)
        return dict(x=round(x, 4), y=round(y, 4), on=b[0x18], susp=b[0x19])

    def call(self, fn, *args):
        import collections
        if not hasattr(self, 'trace'):
            self.trace = collections.deque(maxlen=60)
            self.e.mu.hook_add(UC_HOOK_CODE, lambda mu, a, sz, ud: self.trace.append(a))
        try:
            return self.e.call(fn, *args, count=2000000)
        except Exception:
            print('crash in', hex(fn), [hex(a) for a in self.trace][-25:], self.log[-6:])
            print({r: hex(self.e.r(r)) for r in range(32)})
            raise

    def msc(self, *words):
        e = self.e
        args = e.alloc(0x40, b'\0')
        for i, w in enumerate(words):
            e.setw(args + 4 * i, f2w(w) if isinstance(w, float) else w)
        fr = e.alloc(0x10, b'\0')
        e.setw(fr, args)
        e.setw(fr + 4, len(words))
        return self.call(MSC_KIN, self.km, fr)

    def mscf(self, *words):
        e = self.e
        args = e.alloc(0x40, b'\0')
        for i, w in enumerate(words):
            e.setw(args + 4 * i, f2w(w) if isinstance(w, float) else w)
        fr = e.alloc(0x10, b'\0')
        e.setw(fr, args)
        e.setw(fr + 4, len(words))
        return self.call(0x02C534E0, self.km, fr)

    def settype(self, t):
        return self.call(SETTYPE, self.km, t)

    def launch(self, vx, vy, kinetic=0x22):
        self.e.setw(self.dmg + 0xC, f2w(vx))
        self.e.setw(self.dmg + 0x10, f2w(vy))
        return self.settype(kinetic)

    def hit(self, vx, vy):
        e = self.e
        spd = e.alloc(0x10, b'\0')
        e.setw(spd, f2w(vx)); e.setw(spd + 4, f2w(vy))
        out = e.alloc(0x20, b'\0')
        self.call(DAMAGE_SET, 4, self.acc, 1, spd, out)

    def total(self, mask=0xffffffff):
        self.e.call(SUM, self.km, mask)
        return w2f(self.e.r(3)), w2f(self.e.r(4))

    def frame(self, mask=3):
        self.call(UPDATE, self.km, mask)
        vx, vy = self.total()
        self.pos[0] += vx
        self.pos[1] += vy
        return vx, vy


    def put_e4(self, vx, vy):
        """energy 4 given a speed and on (what a launch leaves there)"""
        en = self.energy(4)
        self.e.setw(en, f2w(vx))
        self.e.setw(en + 4, f2w(vy))
        self.e.mu.mem_write(en + 0x18, b'\x01')


MARIO = {0x3000014: 0.07, 0x3000015: 0.01, 0x3000016: 1.15, 0x3000017: 0.015, 0x3000018: 0.08715, 0x3000019: 1.5,
         0x300001a: 0.015, 0x300001b: 2.4, 0x3000023: 10.0, 0x3000024: 2.5, 0x3000007: 0.045}   # his row is Mario's
FAILS = []


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        FAILS.append(what)


def setup(a, launch=(3.0, 2.0), tumble=20, kinetic=0x5A):
    """a launch (kinetic 0x22), `tumble` frames of it, then the status he acts in (`kinetic`); his MSC bridged"""
    import cementoss_msc_test as T
    T.SRC = a.src
    S = Sim(a.rpx, MARIO)

    class KG(T.V2Game):
        def sys(self, sid, args):
            if sid == 0x10:
                return S.msc(*args)
            if sid == 0x11:
                return S.mscf(*args)
            if sid == 0x17 and len(args) == 2 and args[0] == 0 and args[1] in (0x0F000332, 0x0F000333):
                return T.f2i(S.total()[args[1] - 0x0F000332])
            return T.V2Game.sys(self, sid, args)
    vm, g0 = T.v2_vm(a.mscsb)
    g = KG()
    g.__dict__.update(g0.__dict__)
    vm.game = g
    vm.F('cem_v2_frame')
    S.settype(0)
    S.launch(*launch)
    for _ in range(tumble):
        S.frame()
    S.settype(kinetic)
    vm.g[18] = 2
    g.sit = 2
    S.T = T
    return S, vm, g


def e4(S):
    st = S.state(4)
    return abs(st['x']) + abs(st['y'])


def tech_run(a, launch, stick, regive=None):
    """the tech after a launch: (tried, his path: his position against the tech's start after each of its 25 frames,
    the most energy 4 held after the tech's MSC on any frame)"""
    S, vm, g = setup(a, launch)
    for _ in range(3):
        S.frame()
    vm.g[4] = 0x4C
    g.vars[0x0F000040] = 0.0
    g.vars[0x0F000260], g.vars[0x0F000111] = stick
    vm.g[24] = 0x200000
    tried = vm.F('cem_tech_try')
    S.settype(0x32)                     # status 0x157's pre (func_2253): kinetic 0x32, before the main
    p0 = list(S.pos)
    path = []
    vm.F('cem_tech_main')
    left = [e4(S)]
    S.frame()
    path.append((S.pos[0] - p0[0], S.pos[1] - p0[1]))
    for t in range(1, 25):
        vm.g[24] = 0
        if regive and t == regive[0]:
            S.put_e4(*regive[1])
        vm.F('cem_tech_loop')
        left.append(e4(S))
        S.frame()
        path.append((S.pos[0] - p0[0], S.pos[1] - p0[1]))
    return tried, path, max(left)


def wall_run(a, launch, frames=60, wall_x=30.0):
    """the wall run (status 0x158) up a wall at wall_x (cementoss_wallrun_test's line test), its main then its loop each
    frame with the game's kinetic update after: [(x, y, (speed x, y), energy 4 held, gravity on)], the status it left for"""
    import cementoss_wallrun_test as W
    S, vm, g = setup(a, launch, 20, 0x5A)
    T = S.T
    world = W.World()
    world.lines.append((wall_x, 1000.0, wall_x, -100.0, -1.0, 0.0, False))
    world.lines.append((-200.0, 0.0, 200.0, 0.0, 0.0, 1.0, False))

    class KW(W.WallGame):
        def sys(self, sid, args):
            if sid == 0x10:
                return S.msc(*args)
            if sid == 0x11:
                return S.mscf(*args)
            return W.WallGame.sys(self, sid, args)
    g2 = KW(world)
    g2.__dict__.update({k: v for k, v in g.__dict__.items() if k not in ('world', 'pitch', 'mops', 'motion_end')})
    vm.game = g2
    S.situation = 0
    vm.g[18] = 0
    g2.sit = 0
    g2.lr = 1.0
    g2.vars[0x0F000000], g2.vars[0x0F000001] = wall_x - 1.0, 0.0
    g2.vars[0x0F000260] = 1.0                       # the stick his way
    vm.g[4] = 0x4                                   # Run
    n0 = len(vm.changes)
    vm.F('cem_wr_try')
    if len(vm.changes) == n0 or vm.changes[-1][0] != 0x158:
        return [], 'never started: %s' % vm.changes[n0:]
    vm.g[4] = 0x158
    S.settype(0x32)                                 # cem_wr_pre's kinetic
    n0 = len(vm.changes)
    vm.call(vm.func(T.names_of(a.src)[0]['cem_wr_main']), [])
    out = []
    why = None
    for f in range(frames):
        if f:
            vm.F('cem_wr_loop')
        if len(vm.changes) > n0:
            why = 'left for 0x%X at frame %d' % (vm.changes[-1][0], f)
            break
        st = S.state(4)
        sp = S.frame()
        out.append((g2.vars[0x0F000000], g2.vars[0x0F000001], sp, abs(st['x']) + abs(st['y']), S.state(1)['on']))
    return out, why


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rpx')
    ap.add_argument('mscsb')
    ap.add_argument('--src', default=os.path.join(os.path.dirname(HERE), 'fighters', 'cementoss', 'cementoss.c'))
    a = ap.parse_args()
    # ---- the cause, on the game's code: the launch outlives hitstun on energy 4, back on at every kinetic type change
    S, vm, g = setup(a, (3.0, 2.0), 20, 0)
    st = S.state(4)
    check(st['on'] == 1 and abs(st['x']) > 1.5,
          'cause: 20 frames after a (3, 2) launch and a new status (kinetic type 0) energy 4 is on with the launch\'s '
          'leftover (%.3f, %.3f): the type change turned it on (0x02E7F8D4), it decays 0.051 a frame' % (st['x'], st['y']))
    # ---- cem_set_speed: exactly the speed asked
    for launch in ((3.0, 2.0), (-4.0, 3.0), (2.5, -2.0)):
        for kinetic in (0, 0x5A, 0x32):
            for want in ((0.0, 0.0), (1.5, 0.5), (-1.0, 1.2)):
                S, vm, g = setup(a, launch, 20, kinetic)
                vm.F('cem_set_speed', S.T.f2i(want[0]), S.T.f2i(want[1]))
                got = S.total()
                ok = abs(got[0] - want[0]) < 1e-3 and abs(got[1] - want[1]) < 1e-3 and e4(S) < 1e-6
                S.frame()
                st = S.state(4)
                ok = ok and abs(st['x']) + abs(st['y']) < 1e-6
                check(ok, 'cem_set_speed%s after a %s launch (kinetic 0x%X): his speed %s, energy 4 empty and staying so '
                          '(v3.4.2: the launch\'s leftover added)' % (want, launch, kinetic, tuple(round(v, 3) for v in got)))
    # ---- direct ones
    S, vm, g = setup(a, (2.0, -5.0), 10, 0)
    vm.F('cem_g_stall')
    got = S.total()
    check(abs(got[1] + 0.6) < 1e-3 and abs(got[0]) < 1.0 and e4(S) < 1e-6,
          'the down special\'s stall (cem_g_stall) after a downward launch: he falls at 0.6 at most (%.3f, %.3f)' % got)
    S, vm, g = setup(a, (3.0, 2.0), 20, 0)
    vm.F('cem_situation')
    check(e4(S) < 1e-6, 'his specials\' set-up (cem_situation) drops the launch (energy 4: %.3f)' % e4(S))
    import re
    text = open(a.src).read()
    bad = []
    for m in re.finditer(r'^(?:void|int|float)\s+(\w+)\s*\([^)]*\)[^\n]*\n\{(.*?)^\}', text, re.M | re.S):
        name, body = m.group(1), m.group(2)
        if not (name.startswith('cem_') or name == 'rolloff_fall_speed' or name == 'rolloff_update'):
            continue
        if name.startswith('rolloff_') or name == 'cem_drop_launch':
            continue                    # the universal roll-off (Hero's reference): left as it is
        if re.search(r'KineticModule\(0x(?:11|e), 0x[123]\b', body) and 'cem_drop_launch();' not in body:
            bad.append(name)
    check(not bad, 'every function of his that sets an energy\'s speed (op 0x11 / 0xE on 1 - 3) drops the launch '
                   '(cem_drop_launch): missing in %s' % (bad or 'none'))
    # ---- the air tech in every direction after a launch
    d = 0.7071
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1), (d, d), (-d, d), (d, -d), (-d, -d))
    for launch in ((3.0, 2.0), (-3.0, 2.0), (4.0, -3.0), (0.0, 6.0)):
        tried, base, _ = tech_run(a, launch, (0.0, 0.0))
        for dx, dy in dirs:
            tried, path, left = tech_run(a, launch, (dx, dy))
            shift = (path[8][0] - base[8][0]) * dx + (path[8][1] - base[8][1]) * dy
            end = (path[-1][0] - base[-1][0]) * dx + (path[-1][1] - base[-1][1]) * dy
            check(tried == 1 and shift >= 9.4 and end >= 5.0 and left < 1e-6,
                  'air tech after a %s launch, stick (%+.2f, %+.2f): past the neutral tech\'s path %.1f along the stick at '
                  'the shift\'s end (frame 9), %.1f at its end (moved (%.1f, %.1f), neutral (%.1f, %.1f)); energy 4 empty '
                  'every frame' % (launch, dx, dy, shift, end, path[-1][0], path[-1][1], base[-1][0], base[-1][1]))
    for t in (5, 12, 20):
        tried, path, left = tech_run(a, (3.0, 2.0), (-1.0, 0.0), regive=(t, (2.0, 1.0)))
        tried0, path0, _ = tech_run(a, (3.0, 2.0), (-1.0, 0.0))
        check(left < 1e-6 and abs(path[-1][0] - path0[-1][0]) < 1e-3,
              'air tech: a launch put back on energy 4 at its frame %d is dropped the same frame (moved %.1f, without '
              'it %.1f; v3.4.2: only its first 8 frames)' % (t, path[-1][0], path0[-1][0]))
    # ---- v3.4.4: the wall run on the game's kinetic code (the user: "Running up walls is bugged now and forces
    # Cementoss down immediately rather than running up the wall"; the coordinator's suspect: v3.4.3's cem_drop_launch,
    # KineticModule(7, 4), in cem_set_speed, which cem_wr_main calls). Up a wall (a line at x 30, facing him), after no
    # launch and after one: every frame of the run his MSC places him (cem_wr_place), no energy moves him (the sum of
    # the energies 0 - 4 zero after each frame's update, gravity off, energy 4 empty), he stays in the run (0x158) and
    # his feet rise by its speed. Both v3.4.2 and v3.4.3 pass it: v3.4.3's drop changes nothing the run uses
    for launch in ((0.0, 0.0), (3.0, 2.0)):
        tr, why = wall_run(a, launch)
        sp = [t[2] for t in tr]
        worst = max(abs(vx) + abs(vy) for vx, vy in sp) if sp else 9.0
        ys = [t[1] for t in tr]
        check(len(tr) == 60 and worst < 1e-4 and max(t[3] for t in tr) < 1e-6 and max(t[4] for t in tr) == 0 and
              all(b_ > a_ + 1.5 for a_, b_ in zip(ys, ys[1:])),
              'the wall run after %s: 60 frames up a wall, on it every frame (%s), no energy moving him (the most '
              'speed %.4f), gravity off, energy 4 empty; his feet up %.1f (%.2f a frame at least)'
              % ('a %s launch' % (launch,) if launch[0] else 'no launch', why or 'still running', worst,
                 (ys[-1] - ys[0]) if ys else 0.0, min(b_ - a_ for a_, b_ in zip(ys, ys[1:])) if len(ys) > 1 else 0.0))
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
