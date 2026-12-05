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
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as R  # noqa: E402

FLAG = 0x20000044
MODEL_SID = 0x27                  # ModelModule (tools/mscinfo.xml)
f2i, i2f, s32 = R.f2i, R.i2f, R.s32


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
            if v == 0x0F000260:                                     # the stick, held the way he faces (or .stick)
                return f2i(self.stick if getattr(self, 'stick', None) is not None else self.lr)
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
        if sid == 0x10 and len(a) >= 5 and a[0] == 0xE:             # KineticModule(0xE, energy, type, x, y, ...)
            if a[1] == 3:
                self.e3 = [i2f(a[3]), i2f(a[4])]
            elif a[1] == 2:
                self.e2 = [i2f(a[3]), i2f(a[4])]
            elif a[1] == 1:
                self.e1 = i2f(a[4])
            return 0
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


# ===================================================================================================== v2
SRC = os.environ.get('CEM_SRC') or os.path.join(os.path.dirname(HERE), 'fighters', 'cementoss', 'cementoss.c')
# v3.4.4: CEM_SRC / CEM_WEAPONS_SRC: the sources an older build was made from (their function / global names)
WSRC = os.environ.get('CEM_WEAPONS_SRC') or os.path.join(os.path.dirname(HERE), 'fighters', 'cementoss', 'weapons')


def names_of(src):
    import re
    text = open(src).read()
    fns = re.findall(r'^(?:void|int|float)\s+(\w+)\s*\(', text, re.M)
    gls = re.findall(r'^(?:int|float)\s+(\w+);', text, re.M)
    return {n: i for i, n in enumerate(fns)}, {n: i for i, n in enumerate(gls)}


class V2Game:
    """the modules his v2 code reads / writes"""
    def __init__(self):
        self.vars = {0x0F000000: 0.0, 0x0F000001: 0.0}
        self.lr = 1.0
        self.sit = 0
        self.held = False
        self.motion = 0
        self.mlog = []
        self.spawns = []
        self.energy = {1: [0.0, 0.0], 2: [0.0, 0.0], 3: [0.0, 0.0]}
        self.hit = []
        self.turns = 0
        self.floor = True
        self.postures = []
        self.sounds = []
        self.resets = []
        self.enabled = {}

    def sys(self, sid, a):
        if sid == 0x9:                                              # randi(lo, hi): scripted rolls (else lo)
            rolls = getattr(self, 'rolls', None)
            return rolls.pop(0) if rolls else a[0]
        if sid == 0x1E and a[:1] == [0x2710]:                       # SoundModule(0x2710, id): played
            self.sounds.append(a[1])
            return 0
        if sid == 0x17 and len(a) == 2 and a[0] == 0:              # WorkModuleF(0, id)
            if 0x0F0003E9 <= a[1] <= 0x0F0003F7:                   # v3.3.4: cem14's block variables (the cave's answer;
                                                                   # v3.3.5: cem15's platforms 0x3F0 - 0x3F2)
                return f2i(self.cave_read(a[1]))
            return f2i(self.vars.get(a[1], 0.0))
        if sid == 0x16:
            if a[0] == 0 and len(a) == 3:                          # WorkModule(0, value, id): set float
                v = i2f(a[1])
                self.vars[a[2]] = v
                if 0x0F0003E9 <= a[2] <= 0x0F0003F7:
                    self.cave_write(a[2], v)
                if a[2] == 0x0F0003D4:                             # LINE_TEST: answer (a floor at his feet unless set)
                    self.vars[a[2]] = 1.0 if self.floor else 0.0
                    self.vars.setdefault(0x0F0003D8, 1.0)
                    self.vars.setdefault(0x0F0003D7, self.vars.get(0x0F000001, 0.0))
                return 0
            if a[0] == 0x15:
                return 1
            return 0
        if sid == 0x18:
            if a == [1]:
                return self.sit
            if a[:1] == [2] and len(a) == 2:                       # StatusModule(2, situation): set
                self.situ = getattr(self, 'situ', []) + [a[1]]
            return 0
        if sid == 0xE:
            if a[:2] == [0x2712, 1]:
                return int(self.held)
            return 0
        if sid == 0xA:
            if a[0] == 1:
                return f2i(math.atan2(i2f(a[1]), i2f(a[2])))
            if a[0] == 4:
                return f2i(math.cos(i2f(a[1])))
            if a[0] == 5:
                return f2i(math.sin(i2f(a[1])))
            if a[0] == 0:
                return f2i(math.sqrt(max(i2f(a[1]), 0.0)))
            return 0
        if sid == 0x15 and a == [0]:
            return f2i(self.lr)
        if sid == 0x15 and a == [2] and not getattr(self, 'track_pos', False) and getattr(self, 'feet_y', None) is not None:
            return f2i(self.feet_y)                                # v3.4.4: run_u's feet moving on the stairs
        if sid == 0x15 and a in ([1], [2]) and getattr(self, 'track_pos', False):
            return f2i(self.vars[0x0F000000 + a[0] - 1])           # v3.4.2: where he is (a test that follows it)
        if sid == 0x13 and a == [0x1]:                             # v3.4.2: MotionModuleF(1): its frame (if a test
            return f2i(getattr(self, 'mframe', 0.0))               # sets one)
        if sid == 0x14:
            self.postures.append(list(a))                          # v3.3.3: every PostureModule op (the model's turn: 2)
            if a[:1] == [3] and len(a) == 4:                       # PostureModule(3, x, y, z): set the position
                self.setpos = getattr(self, 'setpos', []) + [(round(i2f(a[1]), 3), round(i2f(a[2]), 3))]
                if getattr(self, 'track_pos', False):              # v3.4.2: (a test that follows where he is put)
                    self.vars[0x0F000000], self.vars[0x0F000001] = i2f(a[1]), i2f(a[2])
            if a == [0x2710]:
                self.lr = -self.lr
                self.turns += 1
            return 0
        if sid == 0x12:
            if a[0] == 0x1:
                self.motion = a[1]
                self.mlog.append(('change', a[1], i2f(a[2])) + ((i2f(a[3]),) if len(a) > 3 else ()))
            elif a[0] == 0x7:
                return self.motion
            elif a[0] == 0x2713:
                self.mlog.append(('frame', self.motion, i2f(a[1])))
            elif a[0] == 0x3:
                self.motion = a[1]
            return 0
        if sid == 0x10 and a[0] == 0xE and len(a) >= 5:            # KineticModule(0xE, energy, type, x, y): reset
            e = a[1]
            if e in (2, 3):
                self.energy[e] = [i2f(a[3]), i2f(a[4])]
            elif e == 1:
                self.energy[1] = [0.0, i2f(a[4])]
            self.resets.append(tuple([e, a[2], round(i2f(a[3]), 4), round(i2f(a[4]), 4)]))
            return 0
        if sid == 0x10 and a[0] == 0x7 and len(a) == 2:            # an energy's clear-speed
            self.cleared = getattr(self, 'cleared', []) + [a[1]]
            return 0
        if sid == 0x10 and a[0] in (0xB, 0xC) and len(a) == 2:     # enable / disable an energy
            self.enabled[a[1]] = a[0] == 0xB
            return 0
        if sid == 0x10 and a[0] == 0x11:
            e = a[1]
            if e in (2, 3):
                self.energy[e] = [i2f(a[2]), i2f(a[3])]
            elif e == 1:
                self.energy[1] = [0.0, i2f(a[2])]
            return 0
        if sid == 0x11 and len(a) == 2:
            e = self.energy.get(a[1], [0.0, 0.0])
            return f2i(e[0] if a[0] == 0xA else e[1])
        if sid == 0x20 and a[0] == 0x2710:                         # ArticleModule generate
            self.spawns.append((a[1],) + tuple(self.vars.get(0x0F000318 + k, 0.0) for k in range(4)))
            self.vars[0x0F000318] = 0.0                            # the article takes its code (its first frame)
            return 1
        if sid == 0x2D:
            self.hit.append(tuple(a))
            return 0
        return 0


def _v2_cave_read(self, vid):
    """v3.3.4: cem14's answers with no cave modelled: no damage (CEM_DMG / CEM_DMG_OWN: what a test put in
    .cavev, taken by the read), CEM_PLACE 1 (placed as it was), the rest 0 (no sweep hit)"""
    c = self.__dict__.setdefault('cavev', {})
    if vid in (0x0F0003E9, 0x0F0003EA):
        return c.pop(vid, 0.0)
    if vid == 0x0F0003EE:
        return c.get(vid, 1.0)
    return c.get(vid, 0.0)


V2Game.cave_read = _v2_cave_read
V2Game.cave_write = lambda self, vid, v: self.__dict__.setdefault('cave_writes', []).append((vid, v))


def v2_vm(path):
    vm = TVM(path)
    vm.game = g = V2Game()
    vm.changes = []
    vm.at[0xDEAD0000] = 'STATUS'
    vm.g[11] = 0xDEAD0000
    fns, gls = names_of(SRC)
    vm.F = lambda n, *a: vm.call(vm.func(fns[n]), list(a))
    vm.G = lambda n: vm.g.get(gls[n], 0)
    vm.GF = lambda n: i2f(vm.g.get(gls[n], 0))
    vm.SET = lambda n, v: vm.g.__setitem__(gls[n], v if isinstance(v, int) else f2i(v))
    return vm, g


class CrawlGame(V2Game):
    """v2.1's crawl: his params (fighter_param 0x11B, walk), fighter_param_common's crawl sensitivities, the status
    flags, the status kind, the crawl motions (45 frames, TransN 29.04 / -29.04), the motion rate"""
    def __init__(self, crawl=1):
        V2Game.__init__(self)
        self.ints = {0x1300011B: crawl}
        self.vars.update({0x3000001: 0.1, 0x3000002: 0.1, 0x3000003: 1.1, 0x3000007: 0.045, 0x2000002: 0.5,
                          0x200001A: -0.66, 0x200001B: 0.3, 0x200001C: 0.65, 0x200001D: -0.3, 0x200001E: -0.65})
        self.flags = set()
        self.status = 0x12
        self.speed = 0.0
        self.rates = []

    def sys(self, sid, a):
        if sid == 0x16 and a[0] in (0x6, 0x16, 0x1B, 0x15, 0x19) and len(a) == 2:
            if a[0] == 0x6:                                        # WorkModule(6, id): an int param
                return self.ints.get(a[1], 0)
            if a[0] == 0x16:
                self.flags.add(a[1])
            elif a[0] == 0x1B:
                self.flags.discard(a[1])
            elif a[0] == 0x15:
                return int(a[1] in self.flags)
            return 0
        if sid == 0x18 and a == [0]:
            return self.status
        if sid == 0x18 and a == [0x6]:
            return 0
        if sid == 0x12 and a[0] == 0 and len(a) == 2:              # MotionModule(0, kind): its frames
            return 45 if a[1] in (0x37, 0x38) else 0
        if sid == 0x13 and a[0] == 0 and len(a) == 2:              # MotionModuleF(0, kind): its TransN travel
            return f2i({0x37: 29.04, 0x38: -29.04}.get(a[1], 0.0))
        if sid == 0x12 and a[0] == 0x4:                            # MotionModule(4, rate)
            self.rates.append(i2f(a[1]))
            return 0
        if sid == 0x11 and a == [0, 1]:                            # KineticModuleF(0, 1): his speed
            return f2i(self.speed)
        return V2Game.sys(self, sid, a)


def crawl_tests(path, check):
    """v2.1: the crawl through the game's own SquatWait / SquatF / SquatB code (func_601 / 602, 605 - 608, 626 / 627 /
    632) once fighter_param 0x11B is 1, with his speeds"""
    for crawl in (0, 1):
        for stick, want, what in ((0.8, 0x13, 'forward'), (-0.8, 0x14, 'back')):
            vm, g = v2_vm(path)
            vm.game = g = CrawlGame(crawl)
            vm.g[18] = 0
            vm.g[24] = 0
            vm.g[31] = 0x400 if stick > 0 else 0x800      # the crawl commands (the stick's tilt while crouching)
            vm.g[48] = f2i(stick)
            vm.g[32] = f2i(-0.9)
            g.status = 0x12
            vm.F('func_601')
            got = [c for c in vm.changes if c[0] in (0x13, 0x14)]
            if crawl:
                check(got == [[want, 1]], 'crawl (0x11B = 1): SquatWait + the %s crawl input -> status 0x%X: %s'
                      % (what, want, vm.changes))
            else:
                check(not got, 'no crawl (0x11B = 0, as Mario): SquatWait + the %s input stays: %s' % (what, vm.changes))
    vm, g = v2_vm(path)
    vm.game = g = CrawlGame(1)
    vm.F('cem_crawl_pre_f')
    check(abs(g.vars.get(0x16, 0) - 0.66) < 1e-6 and abs(g.vars.get(0x17, 0) - 0.66) < 1e-6,
          'crawl speeds: instance floats 0x16 / 0x17 = 0.6 x walk 1.1 = 0.66 (%s / %s)'
          % (g.vars.get(0x16), g.vars.get(0x17)))
    for st, stick, what in ((0x13, 1.0, 'forward'), (0x14, -1.0, 'back')):
        vm, g = v2_vm(path)
        vm.game = g = CrawlGame(1)
        g.status = st
        vm.g[48] = f2i(stick)
        vm.F('cem_crawl_init')
        r7 = g.vars.get(0x1000007, 0.0)
        check(abs(r7 - 0.66 / (29.04 / 45)) < 1e-4, 'crawl %s: the motion rate at full speed 0x1000007 = %.4f (0.66 / '
              '(29.04 / 45))' % (what, r7))
        for _ in range(60):
            vm.F('func_627')
        ratio = g.vars.get(0x1000006, 0.0)
        per = g.rates[-1] * 29.04 / 44 if g.rates else 0
        check(abs(ratio - 1.0) < 1e-3 and abs(per - 0.66 * 45 / 44) < 0.02,
              'crawl %s, stick full: speed ratio %.3f after a second, the motion at rate %.3f: %.3f a frame (0.66)'
              % (what, ratio, g.rates[-1] if g.rates else 0, per))


class TauntGame(V2Game):
    """v2.2's taunt cancel: the transition terms answer as enabled once a term group is enabled (WorkModule 0x19)"""
    def __init__(self):
        V2Game.__init__(self)
        self.groups = set()
        self.off = set()
        self.frame = 0
        self.length = 999
        self.vars.update({0x200001A: -0.66, 0x2000001: 0.18, 0x2000017: 0.6})     # crouch / walk / dash sensitivities

    def sys(self, sid, a):
        if sid == 0x16 and a[0] == 0x19 and len(a) == 2:
            self.groups.add(a[1])
            return 0
        if sid == 0x16 and a[0] == 0x1B and len(a) == 2:
            self.off.add(a[1])
            return 0
        if sid == 0x16 and a[0] == 0x15 and len(a) == 2 and (a[1] >> 24) == 0x1E:
            return int(bool(self.groups) and a[1] not in self.off)
        if sid == 0x12 and a == [0x2712]:
            return int(self.frame >= self.length)               # the taunt's motion over
        if sid == 0x16 and a[0] in (0x10, 0x6) and len(a) == 2:
            return 0
        return V2Game.sys(self, sid, a)


def taunt_tests(path, check):
    # v2.3 (the user's bug 18: frozen on the taunt's first frame): its own button still down on frame 1 (each of the
    # three) must not go back into the taunt (the endless re-entry); each taunt runs its full length to Wait
    for g31, name in ((0x2, 'up'), (0x4, 'side'), (0x1, 'down')):
        vm, g = v2_vm(path)
        vm.game = g = TauntGame()
        vm.g[18] = 0
        vm.g[24] = 0
        vm.g[31] = g31
        g.length = 120
        frames = 0
        while not vm.changes and frames < 400:
            g.frame = frames
            vm.F('func_690')
            frames += 1
        st = [c[0] for c in vm.changes]
        check(0x14D not in st and st[:1] == [0] and frames == 121,
              'v2.3 taunt %s held from its first frame: never back into the taunt, Wait at its end (frame %d, %s)'
              % (name, frames - 1, st))
    for g24, name in ((0x0, 'no input'), (0x200000, 'jump'), (0x2000, 'a special'), (0x80000, 'shield'),
                      (0x0, 'walk')):
        vm, g = v2_vm(path)
        vm.game = g = TauntGame()
        vm.g[18] = 0
        vm.g[24] = g24
        if name == 'walk':
            vm.g[48] = f2i(0.4)
            g24 = 1
        vm.F('func_690')                # the taunt's loop (status 0x14D), its first frame (no IASA yet)
        st = [c[0] for c in vm.changes]
        if g24:
            check(len(st) == 1 and st[0] not in (0, 0x14D), 'v2.2 taunt, frame 1, %s: out at once (status 0x%X)'
                  % (name, st[0] if st else -1))
        else:
            check(not st, 'v2.2 taunt, frame 1, no input: it goes on')


class ArtGame(V2Game):
    """an article's modules: AttackModule calls kept (op 0x272C: its hitbox)"""
    def __init__(self):
        V2Game.__init__(self)
        self.attacks = []

    def sys(self, sid, a):
        if sid == 0x2E:
            self.attacks.append(list(a))
            return 0
        return V2Game.sys(self, sid, a)


MHUR_DMG = {   # MHUR ParamDB DamageParamTable (group Ch101), Level 1 - 9
    'alpha_ball': [40, 43, 46, 49, 51, 53, 55, 57, 60], 'pillar': [60, 63, 66, 70, 72, 74, 76, 78, 80],
    'wall': [125, 135, 145, 155, 160, 165, 170, 175, 180], 'gamma_ball': [44, 46, 48, 50, 52, 54, 56, 58, 60],
    'slab': [73, 77, 81, 85, 88, 91, 94, 97, 100]}


class BallGame(ArtGame):
    """the ball's world: its status (3: its hit method fired), the stage's blast lines +-240 / 200 / -150"""
    def __init__(self):
        ArtGame.__init__(self)
        self.status = 0
        self.removed = False

    def sys(self, sid, a):
        if sid == 0x18 and a == [0]:
            return self.status
        if sid == 0x2C and len(a) == 1:
            return f2i({0: -1000.0, 1: 1000.0, 2: 1000.0, 3: -1000.0}[a[0]])
        if sid == 0x21 and a == [0x9]:
            self.removed = True
            return 0
        return ArtGame.sys(self, sid, a)


class MoveGame(ArtGame):
    """an article's posture / model / motion calls kept"""
    def __init__(self):
        ArtGame.__init__(self)
        self.posture, self.model, self.motions = [], [], []

    def sys(self, sid, a):
        if sid == 0x14:
            self.posture.append(list(a))
            return 0
        if sid == MODEL_SID:
            self.model.append(list(a))
            return 0
        if sid == 0x12 and a[:1] == [0x1]:
            self.motions.append(a[1])
            return 0
        if sid == 0x2C and len(a) == 1:             # StageData: blast lines +-240 / 200 / -150
            return f2i({0: -240.0, 1: 240.0, 2: 200.0, 3: -150.0}[a[0]])
        return ArtGame.sys(self, sid, a)


def article_tests(arts_dir, check):
    """v2.2: the articles' hitboxes (their MSC, AttackModule 0x272C) and damage per level: MHUR's DamageValue / 7.5,
    the projectile and its structure never one value; alpha's ball no flinch, gamma's flinches"""
    src_dir = WSRC

    def avm(art):
        vm = TVM(os.path.join(arts_dir, art, art + '.mscsb'))
        vm.game = g = ArtGame()
        vm.changes = []
        fns, gls = names_of(os.path.join(src_dir, art + '.c'))
        vm.F = lambda n, *a: vm.call(vm.func(fns[n]), list(a))
        vm.SET = lambda n, v: vm.g.__setitem__(gls[n], v if isinstance(v, int) else f2i(v))
        vm.GF = lambda n: i2f(vm.g.get(gls[n], 0))
        return vm, g
    for lv in (1,):                 # v2.8: level 1 only (the level-up gimmick cut)
        res = {}
        for key, art, typ, fn in (('alpha_ball', 'cemball', 1, 'cb_damage'), ('gamma_ball', 'cemball', 2, 'cb_damage'),
                                  ('pillar', 'cempillar', 3, 'cp_damage'), ('slab', 'cemslab', 4, 'cs_damage'),
                                  ('wall', 'cemwall', 5, 'cw_damage')):
            vm, g = avm(art)
            vm.SET('cm_type', typ)
            res[key] = i2f(vm.F(fn))
        ok = all(abs(res[k] - MHUR_DMG[k][lv - 1] / 7.5) < 1e-4 for k in res)
        ok &= res['alpha_ball'] != res['pillar'] and res['gamma_ball'] != res['slab']
        check(ok, 'v2.2 level %d damage: ball %.2f / pillar %.2f, wall %.2f, ball %.2f / slab %.2f (MHUR / 7.5, never shared)'
              % (lv, res['alpha_ball'], res['pillar'], res['wall'], res['gamma_ball'], res['slab']))
    for typ, nf, what in ((1, 1, 'alpha\'s ball: no flinch, no knockback'), (2, 0, 'gamma\'s ball: a flinch')):
        vm, g = avm('cemball')
        vm.SET('cm_type', typ)
        vm.F('cb_hitbox')
        h = g.attacks[-1]
        ok = h[0] == 0x272C and len(h) == 44 and h[40] == nf and (h[6] == 0 and h[8] == 0) == (nf == 1)
        check(ok, 'v2.2 %s (AttackModule 0x272C: damage %.2f, KBG %d, BKB %d, flinchless %d)'
              % (what, i2f(h[4]), h[6], h[8], h[40]))
    vm, g = avm('cempillar')
    vm.SET('cm_surf', 1)
    vm.F('cm_start')
    for _ in range(5):
        vm.SET('cm_pt', vm.g.get(names_of(os.path.join(src_dir, 'cempillar.c'))[1]['cm_pt'], 0) + 1)
        vm.F('cm_run')
    h = [a for a in g.attacks if a[0] == 0x272C][-1]
    check(h[5] == 90 and i2f(h[4]) == MHUR_DMG['pillar'][0] / 7.5 or abs(i2f(h[4]) - 8.0) < 1e-4,
          'v2.2 the pillar hits while it rises: up (90), %.2f, a capsule base -> top (Y2 %.1f)' % (i2f(h[4]), i2f(h[42])))


def self_damage_tests(path, check):
    """v2.3 (the user's bug 19): his own attacks damage his cement (jabs x2), cement's own hitboxes never"""
    import acmd
    vm, g = v2_vm(path)
    vm.g[4] = 0x23
    vm.F('cem_attack_word')
    g.vars[0x0F000317] = 5.4
    w = vm.F('cem_attack_word')
    vm.g[4] = 0x0
    w2 = vm.F('cem_attack_word')
    check(w == 5 and w2 == 0 and g.vars[0x0F000317] == 0.0, 'v2.3 his attack\'s damage word: 5 while a 5.4 hitbox is out, '
          'cleared by a status change (%d, %d)' % (w, w2))
    body = os.path.join(os.path.dirname(os.path.dirname(path)), 'animcmd', 'body', 'game.bin')
    gm = acmd.ACMDFile.load(body)
    sets = [c.params[0] for c in gm.scripts[acmd.crc('attack11')] if c.name == 'SET_FLOAT' and c.params[1] == 0x0F000317]
    check(abs(sets[0] - 5.4) < 1e-4 and sets[-1] == 0.0, 'v2.3 jab 1 writes 2.7 x 2 = 5.4 to cement while its hitbox is out, 0 '
          'after (%s)' % sets)
    arts = os.path.dirname(path)
    src_dir = WSRC
    vm = TVM(os.path.join(arts, 'cempillar', 'cempillar.mscsb'))
    vm.game = g = ArtGame()
    vm.changes = []
    fns, gls = names_of(os.path.join(src_dir, 'cempillar.c'))
    F = lambda n, *a: vm.call(vm.func(fns[n]), list(a))  # noqa: E731
    vm.g[gls['cm_slot']] = 2
    vm.g[gls['cm_hp']] = f2i(40.0)
    hp = []
    for dmg, own in ((5.0, 0.0), (0.0, 0.0), (0.0, 2.7), (3.0, 4.0)):
        g.cavev = {0x0F0003E9: dmg, 0x0F0003EA: own}
        F('cm_hits')
        hp.append(round(i2f(vm.g[gls['cm_hp']]), 3))
    owner = [v for vid, v in g.cave_writes if vid == 0x0F0003E9]
    check(hp == [35.0, 35.0, 29.6, 18.6] and set(owner) == {2.0} and len(owner) == 4,
          'v3.3.4 (cem14) its hits from the executable\'s pass: others\' damage as it is (CEM_DMG 5), his own x 2 (CEM_DMG_OWN '
          '2.7 -> 5.4); its owner\'s slot written each frame (2): %s %s' % (hp, owner))
    src = open(os.path.join(src_dir, 'cempillar.c')).read()
    check(all(n not in src for n in ('cm_detector', 'cm_owner_attack', 'cm_opp_attacks', 'AttackModule(0x2726')),
          'v3.3.4: the guesses (v2.3 his VAR_31 near his hands, v2.4 an attack status near it) and the detector hitbox '
          '(its clanks) are gone')
    # v2.4 (bug 27): a pillar from a wall grows out of it (the lying variant, motion 3, along its facing); from a
    # ceiling downward; no 0x2717 turns
    for surf, what in ((2, 'a wall facing right'), (3, 'a wall facing left'), (4, 'a ceiling'), (1, 'a floor')):
        vm = TVM(os.path.join(arts, 'cempillar', 'cempillar.mscsb'))
        vm.game = g = MoveGame()
        vm.changes = []
        vm.g[gls['cm_surf']] = surf
        F2 = lambda n, *a: vm.call(vm.func(fns[n]), list(a))  # noqa: E731
        F2('cm_start')
        vm.g[gls['cm_len']] = f2i(10.0)
        F2('cp_model')
        lr = [a_[1] for a_ in g.posture if a_[0] == 0]
        turns = [a_ for a_ in g.posture if a_[0] == 0x2717 and any(i2f(x) != 0 for x in a_[1:])]
        mm = [m for m in g.model if m[0] == 7][-2:]
        sc = {m[1]: i2f(m[2]) for m in g.model if m[0] == 0}     # the joints' scale overrides (bug 31)
        ok = not turns
        if surf in (2, 3):      # v2.4 (bug 31): the other way out of a wall is the lying variant's turned copy (7)
            tip = 0x7D7 if surf == 2 else 0x7DF
            ok &= g.motions[-1:] == [3] and mm[0][1] == tip and \
                abs(i2f(mm[0][4]) - (10.0 if surf == 2 else -10.0)) < 1e-4 and not lr and \
                sc.get(tip) == 1.0 and sc.get(0x7DF if surf == 2 else 0x7D7) == 0.0
        elif surf == 4:         # a ceiling: the standing variant's turned copy (4), growing down
            ok &= mm[0][1] == 0x7D9 and abs(i2f(mm[0][3]) + 10.0) < 1e-4 and sc.get(0x7D9) == 1.0 and \
                sc.get(0x7D1) == 0.0
        else:
            ok &= mm[0][1] == 0x7D1 and abs(i2f(mm[0][3]) - 10.0) < 1e-4 and sc.get(0x7D1) == 1.0 and \
                sc.get(0x7D9) == 0.0
        check(ok, 'v2.4 a pillar from %s grows out of it (model %s; made facing right, its facing left alone (W9): %s, '
              'no turns)'
              % (what, [(hex(m[1]), round(i2f(m[2]), 1), round(i2f(m[3]), 1), round(i2f(m[4]), 1)) for m in mm],
                 [i2f(x) for x in lr]))
    # v2.4 (MHUR's executable: ACement's sweep): a pillar under a low ceiling is cut short where it is blocked
    for blocked in (False, True):
        vm = TVM(os.path.join(arts, 'cempillar', 'cempillar.mscsb'))
        vm.game = g = MoveGame()
        vm.changes = []
        g.floor = blocked
        g.vars[0x0F0003D5] = 10.0
        vm.g[gls['cm_surf']] = 1
        F2 = lambda n, *a: vm.call(vm.func(fns[n]), list(a))  # noqa: E731
        F2('cm_start')
        full = i2f(vm.g[gls['cm_full']])
        check(abs(full - (11.0 if blocked else 46.97)) < 1e-3, 'v2.5 a pillar %s: %.1f long (MHUR 576 cm at 62.5 %%: 47.0; '
              'cut where its sweep is blocked)' % ('under a ceiling 11 up' if blocked else 'in the open', full))
    # v2.4 (bug 30): alpha's ball pierces (its hit status ignored), then meets a wall and asks for its pillar there;
    # off the stage it is gone at the blast line; gamma's still stops at a fighter
    for typ in (1, 2):
        vm = TVM(os.path.join(arts, 'cemball', 'cemball.mscsb'))
        vm.game = g = BallGame()
        vm.changes = []
        bfns, bgls = names_of(os.path.join(src_dir, 'cemball.c'))
        B = lambda n, *a: vm.call(vm.func(bfns[n]), list(a))  # noqa: E731
        vm.g[bgls['cm_type']] = typ
        vm.g[bgls['cm_surf']] = 0           # aimed straight ahead
        B('cm_start')
        log = []
        for f in range(40):
            g.status = 3 if f in (5, 12) else 0     # a fighter hit on frames 5 and 12
            g.floor = f >= 30
            # the wall half a step ahead of it (v3.4.2: the ball's casts take where along its step a ray meets it)
            cx, cy, vx, vy = (i2f(vm.g.get(bgls[k], 0)) for k in ('cm_x', 'cm_y', 'cm_vx', 'cm_vy'))
            g.vars.update({0x0F0003D6: cx + 0.5 * vx, 0x0F0003D7: cy + 0.5 * vy, 0x0F0003D8: 2.0, 0x0F0003D9: -1.0,
                           0x0F0003DA: 0.0})
            vm.g[bgls['cm_t']] = vm.g.get(bgls['cm_t'], 0) + 1
            vm.g[bgls['cm_pt']] = vm.g.get(bgls['cm_pt'], 0) + 1
            B('cm_run')
            log.append(vm.g.get(bgls['cm_phase'], 0))
            if g.removed:
                break
        if typ == 1:
            check(log[:31] == [0] * 31 and log[31] == 1,
                  'v2.4 alpha\'s ball flies on through two fighters (frames 5, 12), meets the wall at 30, reaches it '
                  '(v2.6.1: its hitbox there one frame), its pillar asked for at 31: %s' % log[:33])
        else:
            check(log[5] == 1, 'v2.4 gamma\'s ball still stops at a fighter (its slab there)')
    vm = TVM(os.path.join(arts, 'cemball', 'cemball.mscsb'))
    vm.game = g = BallGame()
    vm.changes = []
    vm.g[bgls['cm_type']] = 1
    vm.g[bgls['cm_x']] = f2i(990.0)
    B = lambda n, *a: vm.call(vm.func(bfns[n]), list(a))  # noqa: E731
    B('cm_start')
    vm.g[bgls['cm_x']] = f2i(990.0)
    for f in range(5):
        vm.g[bgls['cm_t']] = vm.g.get(bgls['cm_t'], 0) + 1
        B('cm_run')
    check(g.removed, 'v2.4 alpha\'s ball past the right blast line (1000) is gone')
    src = open(os.path.join(src_dir, 'cemball.c')).read()
    hb = src.split('void cm_hitbox_full')[1].split('}')[0]          # (v3.3: cm_hitbox_id calls it)
    check('0x1, 0, 0, 0x1,' not in hb and '1.0f, 1.0f, 0, 0, 0, 0x1,' in hb,
          'v2.3 cement hitboxes (balls, growing blocks) have Clang 0: they never clank with (damage) cement')


def timing_tests(path, check):
    """v2.2: his MSC's timings and the jab / forward air scripts against MHUR's (fighters/cementoss/mhur_timing.json,
    tools/cementoss_mhur_timing.py: the montages' time stretch at 60 fps)"""
    import cementoss_mhur_timing as T
    import cementoss_build as B

    def n(clip, a, b):                  # a motion piece's Smash frames (tools/ue4_fighter.py mhur_warp)
        return int(round(60.0 * (T.real(clip, (b - 1) / 30.0) - T.real(clip, a / 30.0)))) + 1

    def at(clip, t, a=0):
        return int(round(T.smash_frame(clip, t, a / 30.0)))
    vm, g = v2_vm(path)
    want = {
        'cem_a_shot_len': n('ab001_AimShotSmall', 2, 25),
        'cem_a_fire': max(1, at('ab001_AimShotSmall', 0.1, 2)),
        'cem_g_start_len': n('sa040_AttackUnique3_0', 0, 6),
        'cem_g_hold_len': n('sa040_AttackUnique3_0', 5, 23),
        'cem_g_shot_len': n('sa040_AttackUnique3_0', 22, 46),
        'cem_b_slam': at('sa000_AttackUnique1_0', 0.7333),
        'cem_b_start_len': n('sa000_AttackUnique1_0', 0, 31),
        'cem_b_hold_len': n('sa001_AttackUnique1_1', 0, 30),
        'cem_b_end_len': n('sa002_AttackUnique1_2', 0, 20),
        'cem_b_flip_len': n('sa010_AttackUniqueAir1_0', 0, 8),
        'cem_b_dive_len': n('sa011_AttackUniqueAir1_1', 0, 8),
        'cem_b_land_slam': at('sa012_AttackUniqueAir1_2', 0.6),
        'cem_b_land_len': n('sa012_AttackUniqueAir1_2', 0, 28),
        'cem_b_air_end_len': n('sa013_AttackUniqueAir1_3', 0, 16),
    }
    got = {k: vm.F(k) for k in want}
    bad = {k: (got[k], v) for k, v in want.items() if got[k] != v}
    check(not bad, 'v2.2 timing: his specials\' MSC frames are MHUR\'s (%d checked) %s' % (len(want), bad or ''))
    check(abs(i2f(vm.F('cem_fair_detect')) - at('at011_AttackAir1', 0.0333)) < 0.05 and
          abs(i2f(vm.F('cem_fair_home')) - at('at011_AttackAir1', 0.3333)) < 0.01,
          'v2.5 timing: the forward air\'s chase from MHUR\'s ANS_AttackChase begin to its end (%.2f - %.2f)'
          % (at('at011_AttackAir1', 0.0333), at('at011_AttackAir1', 0.3333)))
    notes = {c: [x for x in T.load()[c]['notes']] for c in ('at001_Attack1', 'at002_Attack2', 'at003_Attack3',
                                                            'at011_AttackAir1')}
    ok = True
    for name, clip in (('attack11', 'at001_Attack1'), ('attack12', 'at002_Attack2'), ('attack13', 'at003_Attack3')):
        hits = [(at(clip, t), at(clip, t + d)) for nm, t, d, _p in notes[clip] if nm == 'ANS_Attack']
        win = [(w[0], w[1]) for w in B.JAB[name]['windows']]
        ok &= len(hits) == len(win) and all(abs(a - c) <= 1 and abs(b - d) <= 1 for (a, b), (c, d) in zip(hits, win))
        rtn = [at(clip, t) for nm, t, _d, _p in notes[clip] if nm == 'AN_ReturnToNormal'][0]
        ok &= B.CANCEL[name] == rtn
        chain = [at(clip, t) for nm, t, _d, _p in notes[clip] if nm == 'AN_AttackComboChain']
        ok &= (B.JAB[name]['combo'] in chain) if chain else B.JAB[name]['combo'] is None
    ok &= B.CANCEL['attackairf'] == at('at011_AttackAir1', 0.8333)
    check(ok, 'v2.2 timing: the jabs\' hit windows, next-jab flag and IASA, the forward air\'s IASA are MHUR\'s notifies')


def v2_tests(path, check):
    import json
    # ---- magazines (level 1): alpha 5 / beta 1 / gamma 2; a shot: delay then one reload a period; emptied: the penalty
    vm, g = v2_vm(path)
    vm.g[4] = 0
    vm.F('cem_v2_frame')
    check((vm.G('cem_sh_a'), vm.G('cem_sh_b'), vm.G('cem_sh_g')) == (5, 1, 2), 'level 1 magazines full: 5 / 1 / 2')
    check(vm.F('cem_can_a') == 1, 'alpha usable with shots')
    vm.F('cem_use', 0)

    def run(n):
        for _ in range(n):
            vm.F('cem_v2_frame')
    run(60 + 149)
    check(vm.G('cem_sh_a') == 4, 'alpha: 4 shots 209 frames after a shot (delay 60 + reload 150 not yet over)')
    run(1)
    check(vm.G('cem_sh_a') == 5, 'alpha: the 5th back at frame 210 (1 s delay + 2.5 s)')
    for _ in range(5):
        vm.F('cem_use', 0)
    check(vm.G('cem_sh_a') == 0 and vm.F('cem_can_a') == 0, 'alpha emptied: no special N (the input check)')
    run(120 + 509)
    check(vm.G('cem_sh_a') == 0, 'alpha penalty: still empty at 629 frames (2 s + 8.5 s)')
    run(1)
    check(vm.G('cem_sh_a') == 5, 'alpha penalty over at 630: full again')
    w = vm.F('cem_hud_word', 0)
    check(w == 5 + 8 * 5, 'HUD word full alpha: 5 + 8 x 5 (v2.8: no level in it) (%d)' % w)
    vm.F('cem_use', 2)
    run(90 + 270)
    w = vm.F('cem_hud_word', 2)
    check(w % 8 == 1 and (w // 64) % 101 == 50 and (w // 6464) % 2 == 0,
          'HUD word gamma mid-reload: 1 shot, 50 left (%d)' % w)
    # beta: one shot = emptied = its penalty (4 s after 3 s)
    vm.F('cem_use', 1)
    check(vm.G('cem_ph_b') == 3 and (vm.F('cem_hud_word', 1) // 6464) % 2 == 1, 'beta: its one shot -> penalty (HUD bit)')
    run(180 + 240)
    check(vm.G('cem_sh_b') == 1, 'beta back after 3 s + 4 s')
    check([vm.F('cem_max', k) for k in range(3)] == [5, 1, 2] and [vm.F('cem_reload', k) for k in range(3)] ==
          [150, 240, 540] and [vm.F('cem_penalty', k) for k in range(3)] == [510, 240, 720],
          'v2.8 the magazines: level 1\'s for good (5 / 1 / 2 shots, reloads 150 / 240 / 540, penalties 510 / 240 / 720)')
    # ---- aiming (stick -> degrees along his facing, 13 steps)
    for (x, y, lr), (deg, k, turned) in (((0.0, 0.0, 1.0), (0, 6, 0)), ((0.7, 0.7, 1.0), (45, 9, 0)),
                                         ((0.0, -1.0, 1.0), (-90, 0, 0)), ((0.0, 1.0, 1.0), (90, 12, 0)),
                                         ((-0.7, 0.7, -1.0), (45, 9, 0)), ((-0.9, 0.0, 1.0), (0, 6, 0)),
                                         ((-0.6, 0.8, 1.0), (90, 12, 0)), ((-0.6, -0.8, 1.0), (-90, 0, 0)),
                                         ((0.4, -0.4, 1.0), (-45, 3, 0))):
        vm, g = v2_vm(path)
        g.lr = lr
        g.vars[0x0F000260], g.vars[0x0F000111] = x, y
        vm.F('cem_read_aim')
        a = vm.GF('cem_aim')
        check(abs(a - deg) < 0.01 and vm.F('cem_step') == k and g.turns == turned,
              'aim stick (%.1f, %.1f) facing %+d: %.1f deg, step %d, turned %d (v2.2: never behind, no turn)'
              % (x, y, lr, a, vm.F('cem_step'), g.turns))
    for deg in (-90.0, -37.5, 0.0, 22.5, 90.0):
        vm, g = v2_vm(path)
        vm.SET('cem_aim', deg)
        check(abs(i2f(vm.F('cem_aimf')) - (deg + 90.0) / 15.0) < 1e-5,
              'v2.2: aim %.1f deg -> fractional variant %.3f (no 15-degree steps)' % (deg, (deg + 90.0) / 15.0))
    # ---- alpha: held until released (or 180 frames), the shot strip, the ball spawned with its aim / code
    vm, g = v2_vm(path)
    vm.g[4] = 0x152
    vm.F('cem_v2_frame')
    vm.g[18] = 0
    g.held = True
    g.vars[0x0F000260], g.vars[0x0F000111] = 0.7, 0.7
    vm.F('cem_a_main')
    for _ in range(30):
        vm.F('cem_a_loop')
    fr = [m for m in g.mlog if m[0] == 'frame'][-1]
    # (31 loop frames: func_78 runs the loop once in the main)
    check(fr[1] == 0x211 and fr[2] == 9.0, 'alpha hold: strip 0x211 at frame 9.0 (45 deg; interleaved, 13 aims) %s'
          % (fr,))
    g.vars[0x0F000260], g.vars[0x0F000111] = 0.866, 0.5
    vm.F('cem_a_loop')
    fr = [m for m in g.mlog if m[0] == 'frame'][-1]
    check(abs(fr[2] - 8.0) < 0.01, 'alpha hold: 30 deg -> frame 8.0, 37.5 would be 8.5 (smooth) %s' % (fr,))
    g.held = False
    vm.F('cem_a_loop')
    check(not g.spawns, 'alpha: nothing spawned on the release frame')
    vm.F('cem_a_loop')
    check(len(g.spawns) == 1 and g.spawns[0][0] == 5 and g.spawns[0][1] == 1 and abs(g.spawns[0][4] - 30) < 0.01,
          'alpha: the ball (article 5, code 1 (v2.8: no level), aim 30 on screen) at the throw (MHUR: 1 frame in): %s' % (g.spawns,))
    check(vm.G('cem_sh_a') == 4, 'alpha: one shot spent')
    check(g.sounds == [0x20036, 0x5E002E], 'alpha: the shot SE (Special_N01) and a line of MHUR\'s AttackUnique1L pool (v3.2: labels 0x2E / 0x40 / 0x41: randi) at the throw: %s'
          % [hex(x) for x in g.sounds])
    for _ in range(50):
        vm.F('cem_a_loop')
    check(vm.changes and vm.changes[-1][0] == 0, 'alpha: back to Wait at the shot strip\'s end')
    vm, g = v2_vm(path)
    vm.F('cem_v2_frame')
    g.held = True
    vm.F('cem_a_main')
    n = 1                               # (the main's own run of the loop)
    while vm.G('cem_ph') == 0 and n < 400:
        vm.F('cem_a_loop')
        n += 1
    check(n == 180, 'alpha: a hold ends by itself after 180 frames (%d)' % n)
    # ---- v2.4 (MHUR's ACB): each skill cue RandomNoRepeat. v3.2 (the user): the MAX-level L lines, the air ones in
    # the air (alpha AttackUniqueAir1L, gamma Air3L: they used their ground lines before); each cue its own last line
    vm, g = v2_vm(path)
    res = {}
    for fn, air in (('cem_vc_a', 0), ('cem_vc_g', 0), ('cem_vc_b', 0), ('cem_vc_a', 2), ('cem_vc_g', 2),
                    ('cem_vc_b_air', 2)):
        vm.g[18] = air
        g.rolls = [0, 0, 0, 0, 1]
        res[(fn, air)] = [vm.F(fn) - 0x5E0000 for _ in range(3)]
    want = {('cem_vc_a', 0): [0x2E, 0x40, 0x2E], ('cem_vc_g', 0): [0x30, 0x44, 0x30], ('cem_vc_b', 0): [0x2F, 0x42, 0x2F],
            ('cem_vc_a', 2): [0x48, 0x49, 0x48], ('cem_vc_g', 2): [0x4B, 0x4C, 0x4B],
            ('cem_vc_b_air', 2): [0x31, 0x46, 0x31]}
    check(res == want, 'v3.2 skill lines: the L sets (ground: Unique1 / 3 / 2 L; air: UniqueAir1 / 3 / 2 L), never the '
          'same line twice in a row (rolls 0, 0, 0: the repeat re-rolled): %s' % {
              '%s %s' % (k[0], 'air' if k[1] else 'ground'): [hex(x) for x in v] for k, v in res.items()})
    # each cue remembers its own last line: alpha's last (0x2E) doesn't stop gamma's first pick; every pick in range
    vm, g = v2_vm(path)
    vm.g[18] = 0
    g.rolls = [0, 0]
    a1, g1 = vm.F('cem_vc_a') - 0x5E0000, vm.F('cem_vc_g') - 0x5E0000
    pools = {'cem_vc_a': {0x2E, 0x40, 0x41}, 'cem_vc_b': {0x2F, 0x42, 0x43}, 'cem_vc_g': {0x30, 0x44, 0x45}}
    ok, last = True, {}
    for k in range(60):
        fn = ('cem_vc_a', 'cem_vc_b', 'cem_vc_g')[k % 3]
        g.rolls = [(k * 7) % 3, (k * 5) % 2]
        v = vm.F(fn) - 0x5E0000
        ok = ok and v in pools[fn] and v != last.get(fn)
        last[fn] = v
    check(a1 == 0x2E and g1 == 0x30 and ok, 'v3.2 skill lines: each cue its own memory (alpha 0x2E then gamma 0x30: %s %s); '
          '60 picks round the three cues: always in the cue\'s pool, never its last line again (%s)' % (hex(a1), hex(g1), ok))
    # ---- gamma (v2.5, the user): holdable up to 1 s. A tap (let go in the start) goes straight through: the ball at
    # MHUR's notify (frame 24) aimed as the stick was when let go; held: the stick aims, the fling (its ball on its 1st
    # frame) on the release or at 60; the air stall until the throw; the push away from the aim, momentum x 1.1
    def gamma(script, air=True):
        """script: {frame: (held, stick x, stick y)} from the press (frame 1 = the main's own run of the loop)"""
        vm, g = v2_vm(path)
        vm.F('cem_v2_frame')
        vm.g[18] = 2 if air else 0
        g.energy[3] = [1.0, 0.0]
        g.energy[1] = [0.0, -2.0]
        held, sx, sy = script.get(0, (True, 1.0, 0.0))
        g.held = held
        g.vars[0x0F000260], g.vars[0x0F000111] = sx, sy
        fired = None
        stall = None
        for f in range(1, 130):
            if f in script:
                held, sx, sy = script[f]
                g.held = held
                g.vars[0x0F000260], g.vars[0x0F000111] = sx, sy
            if f == 1:
                vm.F('cem_g_main')
            else:
                vm.F('cem_g_loop')
            if f == 4 and stall is None:
                stall = abs(g.energy[1][1] + 0.6) < 1e-6
                g.energy[1] = [0.0, -0.5]
            if g.spawns and fired is None:
                fired = f
            g.trace = getattr(g, 'trace', []) + [(f, g.energy[3][0], g.energy[1][1])]
            if vm.changes:
                break
        return vm, g, fired, stall, f
    for (sx, sy), want in (((0.7071, 0.7071), 45.0), ((1.0, 0.0), 0.0), ((0.7071, -0.7071), -45.0), ((0.0, 0.0), 0.0),
                           ((0.0, 1.0), 90.0), ((-1.0, 0.0), 0.0)):
        vm, g, fired, stall, end = gamma({0: (True, sx, sy), 2: (False, sx, sy), 3: (False, 0.0, -1.0)})
        check(fired == 24 and len(g.spawns) == 1 and g.spawns[0][1] == 2 and abs(g.spawns[0][4] - want) < 0.6 and
              stall,
              'v2.5 gamma tapped (let go on frame 2), stick (%.1f, %.1f): its ball at MHUR\'s notify (frame 24), aimed %.0f '
              'as when let go (the stick moved after): %s, fired %s' % (sx, sy, want,
                                                                      [round(s_[4], 1) for s_ in g.spawns], fired))
    vm, g, fired, stall, end = gamma({0: (True, 1.0, 0.0), 2: (False, 1.0, 0.0)})
    check(g.sounds[:3] == [0x20031, 0x20032, 0x5E004B], 'gamma in the air: the start SE (Special_L01), the fling SE '
          '(L02) and a line of the AttackUniqueAir3L pool (v3.2: 0x4B - 0x4D): %s' % [hex(x) for x in g.sounds])
    vx = 1.0 * 1.1 - 1.2
    vy = 0.0                    # v3.3: falling at the fling (-0.5): its fall not given back
    tr = {f: (a, b) for f, a, b in g.trace}
    check(all(tr[f] == (0.0, 0.0) for f in range(fired, fired + 4)) and abs(tr[fired + 4][0] - vx) < 2e-3,
          'v3.3 gamma: at the fling his speed zeroed and held 4 frames (%d - %d: %s), then given back (frame %d: %s)'
          % (fired, fired + 3, [tr[f] for f in range(fired, fired + 4)], fired + 4, tr[fired + 4]))
    check(abs(g.energy[3][0] - vx) < 2e-3 and abs(g.energy[1][1] - vy) < 2e-3,
          'gamma: momentum x 1.1, pushed 1.2 away from the aim (%.3f, %.3f; want %.3f, %.3f)'
          % (g.energy[3][0], g.energy[1][1], vx, vy))
    check(68 <= end <= 72, 'gamma tapped: ends at MHUR\'s AN_AttackEnd (Smash frame 69.9): %d' % end)
    # held and aimed: forward, then up-forward from 15; let go at 30 -> the fling from 31, aimed 45
    vm, g, fired, stall, end = gamma({0: (True, 1.0, 0.0), 15: (True, 0.7071, 0.7071), 30: (False, 0.0, -1.0)})
    fr = [m for m in g.mlog if m[0] == 'frame' and m[1] == 0x23D]
    loops = sorted(set(round((m[2] - m[2] % 13) / 13) for m in fr))
    check(fired == 31 and abs(g.spawns[0][4] - 45.0) < 0.6 and 0 in loops and max(loops) >= 18,
          'v2.5 gamma held: the stick aims (45 at the release), the arms-forward strip loops while held, its ball the '
          'frame after the release (31): fired %s aim %s' % (fired, [round(s_[4], 1) for s_ in g.spawns]))
    vm, g, fired, stall, end = gamma({0: (True, 1.0, 0.0), 15: (False, 1.0, 0.0)})
    check(fired == 16, 'v2.5 gamma let go mid-hold (15): its ball at 16 (%s)' % fired)
    vm, g, fired, stall, end = gamma({0: (True, 1.0, 0.0)})
    check(fired == 61, 'v2.5 gamma held past 1 s: the fling by itself, its ball at 61 (%s)' % fired)
    # ---- beta: the wall's steering rules
    def beta(sticks, lr=1.0, x=0.0, floor=True):
        vm, g = v2_vm(path)
        vm.F('cem_v2_frame')
        g.lr = lr
        g.floor = floor
        g.vars[0x0F000000] = x
        vm.g[4] = 0x153
        vm.F('cem_b_begin')
        dirs = []
        for sx, sy, n in sticks:
            g.vars[0x0F000260], g.vars[0x0F000111] = sx, sy
            for _ in range(n):
                vm.F('cem_b_grow')
                vm.F('cem_v2_frame')
                dirs.append(vm.G('cem_wdir'))
        return vm, g, dirs
    w = 295 * 0.13048 * 0.625 * 0.6  # v3.3: x 0.6 (the user); v2.7: MHUR's 生成距離間隔 295 cm, the first's centre 開始距離 300 cm, at the
    x0 = 300 * 0.13048 * 0.625      # wall's 62.5 % (the pillars', the user; was 30 %): 24.06 / 24.46
    vm, g, d = beta([(0.0, 0.0, 2), (-1.0, 0.0, 2)])
    check(d == [1, 1, 1, 1] and len(g.spawns) == 5 and abs(vm.GF('cem_wx') - (x0 + 4 * w)) < 1e-3,
          'beta v2.5 / v3.3: a section a step (8 a wall now: level 9\'s 数), each next to the last (x %.2f = %.1f + 4 x %.2f): '
          'forward on neutral, a reversal ignored, never back behind its start' % (vm.GF('cem_wx'), x0, w))
    xs = [s_[2] for s_ in g.spawns]
    check(all(abs(b - a - w) < 1e-3 for a, b in zip(xs, xs[1:])), 'beta: sections attached, one width apart %s' % xs)
    vm, g, d = beta([(1.0, 0.0, 3)])
    check(d == [1, 1, 1] and len(g.spawns) == 4, 'beta: holding forward builds forward on the stage (no Z first)')
    vm, g, d = beta([(0.0, 0.0, 12)])
    check(len(g.spawns) == 8 and vm.F('cem_b_hold_max') == 48,
          'v3.3 beta: 8 sections a wall at most (level 9\'s 数), its hold 8 x 6 = 48 frames: %d sections' % len(g.spawns))
    vm, g, d = beta([(0.0, 1.0, 1), (-1.0, 0.0, 1), (-1.0, 0.0, 1)])
    zs = [round(((int(s_[4]) // 512) % 1024 - 200) * 0.5, 1) for s_ in g.spawns]
    check(d == [3, 2, 2] and vm.G('cem_wturn') == 1 and zs == [0.0, -14.0, -14.5, -14.5],
          'beta: up -> a section into the screen, then left after the Z turn (behind the start allowed): z %s (v3.3.2: '
          'the Z run drawn 0.55 back toward its corner, -14.44 + 0.55, in half units; v3.3 x 0.6)' % zs)
    # v3.1.1 (the user: "Beta's wall into the Z axis and sometimes X look like they do not connect"): every pair of
    # consecutive sections meets, each steering case: a section along the stage (direction 1 / 2) is 26.91 along X by
    # 15.05 deep (SM_ef_Ch101_wall_00 330 x 184.5 cm at 0.13048 x 0.625), one in a run in / out of the screen (3 / 4)
    # the same turned (cemwall's variant 1); their footprints (X, Z) overlap by at least 1 on the axis they join along and
    # cover each other across it
    sec_l, sec_d = 330 * 0.13048 * 0.625 * 0.6, 184.5 * 0.13048 * 0.625      # v3.3: x 0.6 along

    def foot(sp):
        dr = int(sp[4]) % 8
        z = ((int(sp[4]) // 512) % 1024 - 200) * 0.5
        hx, hz = (sec_d / 2, sec_l / 2) if dr in (3, 4) else (sec_l / 2, sec_d / 2)
        return (sp[2] - hx, sp[2] + hx, z - hz, z + hz)

    def joins(spawns):
        out = []
        for a, b in zip(spawns, spawns[1:]):
            fa, fb = foot(a), foot(b)
            ox = min(fa[1], fb[1]) - max(fa[0], fb[0])
            oz = min(fa[3], fb[3]) - max(fa[2], fb[2])
            out.append((round(ox, 2), round(oz, 2)))
        return out
    for sticks, lr, what in (([(0.0, 0.0, 3)], 1.0, 'straight along the stage (right)'),
                             ([(0.0, 0.0, 3)], -1.0, 'straight along the stage (left)'),
                             ([(0.0, 1.0, 1), (0.0, 0.0, 2)], 1.0, 'into the screen and on (X -> Z, a Z run)'),
                             ([(0.0, -1.0, 1), (0.0, 0.0, 2)], -1.0, 'out of the screen, facing left'),
                             ([(0.0, 1.0, 1), (1.0, 0.0, 2)], 1.0, 'X -> Z -> X (on, behind the stage plane)'),
                             ([(0.0, 1.0, 1), (-1.0, 0.0, 1), (0.0, -1.0, 1)], 1.0,
                              'in, back along behind the start'),
                             ([(0.0, 1.0, 1), (1.0, 0.0, 1), (0.0, -1.0, 1)], 1.0, 'in, on, back out (a U)')):
        vm, g, d = beta(sticks, lr=lr)
        j = joins(g.spawns)
        check(len(g.spawns) >= 2 and all(min(o) >= 1.0 for o in j),
              'v3.1.1 beta, %s: every two consecutive sections meet (overlap X, Z: %s; directions %s)'
              % (what, j, [int(s_[4]) % 8 for s_ in g.spawns]))

    vm, g, d = beta([(0.0, 1.0, 3)])
    check(len(g.spawns) == 2 and s32(vm.G('cem_wiz')) == -1, 'beta: never deeper than one row (it waits): %d sections'
          % len(g.spawns))
    vm, g, d = beta([(0.0, 0.0, 3)], lr=-1.0, x=0.0)
    check(set(d) == {2} and abs(vm.GF('cem_wx') + x0 + 3 * w) < 1e-3, 'beta facing left: builds left (%.2f)'
          % vm.GF('cem_wx'))
    # v3.3 (the user: "always hits in the direction Cementoss is facing"): every section carries his facing (VAR_27
    # bit 2^19), whichever way it is built; cemwall launches along it (Facing Restriction 3, its facing from that bit)
    for sticks, lr, what in (([(0.0, 0.0, 3)], -1.0, 'facing left, built left'), ([(0.0, 0.0, 3)], 1.0, 'facing right'),
                             ([(0.0, 1.0, 1), (-1.0, 0.0, 2), (0.0, -1.0, 1)], 1.0, 'facing right, round behind the start'),
                             ([(0.0, 1.0, 1), (1.0, 0.0, 2), (0.0, -1.0, 2)], -1.0, 'facing left, a ring the other way')):
        vm2, g2, d2 = beta(sticks, lr=lr)
        bits = {(int(s_[4]) // 524288) % 2 for s_ in g2.spawns}
        check(bits == {1 if lr < 0 else 0}, 'v3.3 beta, %s: every section carries his facing (%s)' % (what, bits))
    wsrc = open(os.path.join(os.path.dirname(SRC), 'weapons', 'cemwall.c')).read()
    check('cm_hitbox_full(0, cw_damage(), 40, cw_kbg(), cw_bkb(), cw_half(), cw_sink, 0, cw_sink + cm_len, 0, 0, 3);' in wsrc
          and '(cm_surf / 524288) % 2 == 1' in wsrc,
          'v3.3 cemwall: its hit at 40 degrees, KBG / BKB cw_kbg / cw_bkb, Facing Restriction 3 (along its facing: his)')
    import supamario_sf_build as SFB
    ko = SFB.ko_percent(dict(Damage=125 / 7.5, Angle=40, KBG=76, BKB=34, FKB=0), 0, 'Mario')
    check(abs(ko - 118) <= 1, 'v3.3 beta\'s hit KOs Mario from mid-Battlefield (no DI) at %d %% (the user: ~118)' % ko)
    hp = {n: 'cm_hp_scale() { return 0.5f; }' in open(os.path.join(os.path.dirname(SRC), 'weapons', n + '.c')).read()
          for n in ('cempillar', 'cemwall', 'cemslab')}
    check(all(hp.values()), 'v3.3: every block\'s health and crack health x 0.5 (pillar 20, wall 26.7, slab / stairs '
          '13.3): %s' % hp)
    import re as _re
    cr = {}
    for n, f in (('cempillar', 'cp'), ('cemwall', 'cw'), ('cemslab', 'cs')):
        t = open(os.path.join(os.path.dirname(SRC), 'weapons', n + '.c')).read()
        cr[n] = ('float %s_crack() { return %s_hp() * cm_crack_frac(); }' % (f, f) in t and
                 'float cm_crack_frac() { return 0.6667f; }' in t)
    check(all(cr.values()), 'v3.3.1 (the user: "show cracking earlier"): every block cracked at 2/3 of its health left '
          '(cm_crack_frac): %s' % cr)
    check(all(s_[0] == 7 for s_ in g.spawns), 'v2.3 beta: every section is a wall section (article 7, cemwall), never a '
          'pillar (6): %s' % [s_[0] for s_ in g.spawns])
    vm, g, d = beta([(0.0, 0.0, 3)], floor=False)
    check(len(g.spawns) == 1, 'beta: no floor ahead (a ledge): no section past it')
    def beta_body(hx):
        vm, g = v2_vm(path)
        vm.F('cem_v2_frame')
        vm.g[4] = 0x153
        vm.F('cem_b_begin')
        g.vars[0x0F000000] = hx
        g.vars[0x0F000260], g.vars[0x0F000111] = 0.0, 0.0
        vm.F('cem_b_grow')
        vm.F('cem_v2_frame')
        return vm, g
    sec_w = 330 * 0.13048 * 0.625
    check(x0 - sec_w / 2 > 8.0, 'v2.7 beta at 62.5 %%: the first section (%.2f wide, its centre %.2f ahead) starts %.2f '
          'ahead of him: clear of his body (half width 8)' % (sec_w, x0, x0 - sec_w / 2))
    vm, g = beta_body(x0 + w)
    check(s32(vm.G('cem_wiz')) == -1 and vm.G('cem_wix') == 0, 'beta: the next cell on the stage would be through him: into '
          'the screen instead (around him)')
    vm, g = beta_body(x0 + w)
    g.vars[0x0F000260], g.vars[0x0F000111] = -1.0, 0.0
    vm.F('cem_b_grow')
    vm.F('cem_v2_frame')
    j = joins(g.spawns)
    check(len(g.spawns) >= 2 and all(min(o) >= 1.0 for o in j), 'v3.1.1 beta round him (blocked on the stage line: into '
          'the screen): the sections meet %s' % j)
    # ---- air tech: Jump in tumble after hitstun, once a stint, the timed intangibility, the held direction
    def tech(stick=(0.0, 0.0), lr=1.0, hitstun=0.0, speed=(10.0, 5.0)):
        vm, g = v2_vm(path)
        vm.F('cem_v2_frame')
        vm.g[4] = 0x4C
        vm.g[18] = 2
        g.sit = 2
        g.lr = lr
        g.vars[0x0F000040] = hitstun
        g.vars[0x0F000332], g.vars[0x0F000333] = speed
        g.vars[0x0F000260], g.vars[0x0F000111] = stick
        vm.g[24] = 0x200000
        r = vm.F('cem_tech_try')
        return vm, g, r
    vm, g, r = tech()
    check(r == 1 and vm.changes[-1][0] == 0x157, 'tech: Jump in tumble (hitstun over) -> status 0x157')
    vm, g, r = tech(hitstun=5.0)
    check(r == 0 and not vm.changes, 'tech: not while hitstun runs')
    vm, g, r = tech()
    r2 = vm.F('cem_tech_try')
    check(r2 == 0, 'tech: once per stint')
    g.sit = 0
    vm.g[4] = 0
    vm.F('cem_v2_frame')
    g.sit = 2
    vm.g[4] = 0x4C
    check(vm.F('cem_tech_try') == 1, 'tech: again after landing')

    # v3.4.3 (the user: "once per airtime, reset on landing or grabbing ledge"): a hit no longer gives it back
    def after(vm, g, steps):
        for status, sit in steps:       # (status, situation) a frame each, the per-frame hook run
            vm.g[4] = status
            g.sit = sit
            vm.g[18] = sit
            vm.F('cem_v2_frame')
        vm.g[4] = 0x4C                  # tumbling again, hitstun over
        g.sit = 2
        vm.g[18] = 2
        return vm.F('cem_tech_try')
    vm, g, r = tech()
    check(r == 1 and after(vm, g, ((0x157, 2), (0x47, 2), (0x47, 2), (0x4C, 2))) == 0,
          'v3.4.3 tech: once per airtime: teched, hit again in the air (DamageFlyHi 0x47) -> no second tech')
    for hit in range(0x45, 0x4C):
        vm, g, r = tech()
        check(after(vm, g, ((0xE, 2), (hit, 2), (0x4C, 2))) == 0,
              'v3.4.3 tech: a hit in the air (status 0x%X) does not give it back' % hit)
    vm, g, r = tech()
    check(after(vm, g, ((0x47, 2), (0x4C, 2), (0x16, 0), (0xB, 2))) == 1,
          'v3.4.3 tech: teched, hit, landed (Landing 0x16, situation ground) -> available again')
    vm, g, r = tech()
    check(after(vm, g, ((0xE, 2), (0x73, 1), (0x7A, 2))) == 1,
          'v3.4.3 tech: teched, grabbed the ledge (CliffCatch 0x73, situation 1) -> available again')
    vm, g, r = tech()
    check(after(vm, g, ((0xE, 2), (0x72, 2))) == 1,
          'v3.4.3 tech: teched, CliffCatchMove 0x72 while still in the air -> available again (the ledge range 0x72 - '
          '0x7A)')
    vm, g, r = tech()
    check(after(vm, g, ((0xE, 2), (0x45, 0), (0x47, 2))) == 1,
          'v3.4.3 tech: teched, landed into a hit taken standing (Damage 0x45 on the ground), launched -> available '
          '(grounded)')
    vm, g, r = tech()
    check(after(vm, g, ((0xE, 2), (0x48, 2), (0x4B, 2), (0x47, 2))) == 0,
          'v3.4.3 tech: a meteor bounce that never makes him grounded (DamageFlyLw 0x48 -> DamageFlyReflect 0x4B in the '
          'air) does not give it back')
    vm, g, r = tech()
    check(after(vm, g, ((0xE, 2), (0x48, 2), (0x4B, 0), (0x47, 2))) == 1,
          'v3.4.3 tech: a meteor that puts him on the floor (situation ground a frame) gives it back (grounded)')
    for stick, lr, want in (((0.0, 0.0), 1.0, (0.0, 0.0)), ((1.0, 0.0), 1.0, (1.0, 0.0)), ((-1.0, 0.0), 1.0, (-1.0, 0.0)),
                            ((0.0, 1.0), 1.0, (0.0, 1.0)), ((0.0, -1.0), 1.0, (0.0, -1.0)),
                            ((0.7, 0.7), 1.0, (0.7071, 0.7071)), ((-0.7, -0.7), -1.0, (-0.7071, -0.7071)),
                            ((1.0, 0.0), -1.0, (1.0, 0.0))):
        vm, g, r = tech(stick, lr)
        vm.F('cem_tech_main')
        dx, dy = want
        e3, e1 = g.energy[3][0], g.energy[1][1]
        ok = abs(e3 - (10.0 * 0.3 + 1.74 * dx)) < 1e-3 and abs(e1 - (5.0 * 0.3 + 1.74 * dy)) < 1e-3
        for _ in range(7):              # (+ the main's own run: frame 8)
            vm.F('cem_tech_loop')
        e3b = g.energy[3][0]
        g.vars[0x0F000332], g.vars[0x0F000333] = g.energy[3][0], g.energy[1][1]   # SPEED_X / Y: what he moves at
        vm.F('cem_tech_loop')
        ok2 = abs(g.energy[3][0] - (e3b - 1.305 * dx)) < 1e-3
        ok = ok and {4, 5} <= set(getattr(g, 'cleared', [])) and g.enabled.get(3) is True and \
            any(r_[0] == 3 and r_[1] == 6 for r_ in g.resets)
        check(ok and ok2,
              'tech stick (%.1f, %.1f) facing %+d (v2.5: the knockback energies 4 / 5 cleared (op 7), the speed through the energies\' '
              'reset, op 0xE): speed x0.3 + 1.74 along it (v2.4 MHUR 800 cm/s: shift 1.305 x 8 + 0.435 kept), then 0.435 '
              'kept (%.2f, %.2f)' % (stick[0], stick[1], lr, e3, e1))
    vm, g, r = tech()
    vm.F('cem_tech_main')
    acted = None
    for f in range(1, 26):
        vm.g[24] = 0
        before = len(vm.changes)
        vm.F('cem_tech_loop')
        if len(vm.changes) > before and acted is None:
            acted = f
    check((2, 10) in g.hit and acted == 24, 'tech: intangible its first 10 frames; Fall at its end (frame 25: 24 loops + the main\'s)')
    vm.F('cem_tech_end')
    check(g.hit[-2:] == [(2, 0), (0x2710, 0)], 'tech: leaving it (an aerial / double jump / air dodge out of it, or '
                                               'its end) clears the intangibility: nothing carried')

# ---------------------------------------------------------------- v2.4 (the user's bug 32): the jab chain
JAB_MOTIONS = {0x50: ('attack11', 69, 44), 0x51: ('attack12', 49, 36), 0x52: ('attack13', 63, 51)}   # (script, its motion's frames in his pack, IASA)


def jab_acmd(game_bin):
    """the built ACMD's combo-flag events per jab: [(frame, on, flag)]"""
    import acmd
    g = acmd.ACMDFile.load(game_bin)
    out = {}
    for mot, (name, _n, _c) in JAB_MOTIONS.items():
        f, ev = 0.0, []
        for c in g.scripts[acmd.crc(name)]:
            if c.name == 'FRAME':
                f = c.params[0]
            elif c.name in ('ON_FLAG', 'OFF_FLAG'):
                ev.append((f, c.name == 'ON_FLAG', c.params[-1]))
        out[mot] = ev
    return out


class JabGame(V2Game):
    """his Attack status (0x25) as the engine runs it: status-work flags, the fighter params Mario's jab reads (combo
    type 1, 3 jabs, no rapid jab), the attack button (held / pressed this frame / the command bits), ComboModule's
    count, the motion's frame and end, its IASA (CancelModule), its ACMD's combo flags, whether it hit"""
    def __init__(self, acmd_ev):
        V2Game.__init__(self)
        self.flags = set()
        self.ev = acmd_ev
        self.combo = 0
        self.frame = 0.0
        self.mot = 0
        self.first = False
        self.trigger = False
        self.held_a = False
        self.hit_on = False
        self.done = set()
        self.combo_frames = (24.0, 24.0)    # fighter_param 0x51 / 0x52 (combo_input_frame_attack12 / 13): Mario's

    def attack_read(self):
        """the game reads the attack button during jab 1 / 2 only up to fighter_param 0x51 / 0x52 (v2.5: the jab
        bug's cause: Mario's 24 / 24, before MHUR's chain frames)"""
        lim = {0x50: self.combo_frames[0], 0x51: self.combo_frames[1]}.get(self.mot)
        return lim is None or self.frame <= lim

    def set_motion(self, m):
        self.mot, self.frame, self.done = m, 0.0, set()

    def acmd(self):
        for i, (f, on, fl) in enumerate(self.ev.get(self.mot, [])):
            if i not in self.done and f <= self.frame:
                self.done.add(i)
                (self.flags.add if on else self.flags.discard)(fl)

    def sys(self, sid, a):
        if sid == 0x16:
            op = a[0]
            if op == 0x2710:
                self.flags.add(a[1])
            elif op == 0x2711:
                self.flags.discard(a[1])
            elif op in (0x10, 0x2712):
                return int(a[1] in self.flags)
            elif op == 0x6:
                return {0x13000106: 1, 0x13000107: 3, 0x13000108: 0}.get(a[1], 0)
            elif op == 0x15:
                return 0
            return 0
        if sid == 0xE:
            if a == [0x2712, 0]:
                return int(self.held_a and self.attack_read())
            if a == [0x2710, 0]:
                return int(self.trigger and self.attack_read())
            if a == [0x9]:
                return 1 if self.trigger and self.attack_read() else 0
            return 0
        if sid == 0x26:
            if a == [0]:
                return self.combo
            if a[0] == 1:
                self.combo += 1
            elif a[0] == 2:
                self.combo = 0
            return 0
        if sid == 0x12:
            if a[0] == 0x1:
                self.set_motion(a[1])
                self.mlog.append(('change', a[1], 0.0))
                return 0
            if a[0] == 0x2712:
                return int(self.frame >= JAB_MOTIONS.get(self.mot, ('', 999, 0))[1])
            if a[0] == 0x7:
                return self.mot
            return 0
        if sid == 0x13 and a == [0x1]:
            return f2i(self.frame)
        if sid == 0x23:
            if a == [0x2713]:
                return int(self.frame >= JAB_MOTIONS.get(self.mot, ('', 0, 999))[2])
            return 0
        if sid == 0x18:
            if a == [6]:
                return int(self.first)
            if a == [1]:
                return 0
            return 0
        if sid == 0x2E:
            return int(self.hit_on) if a == [0x2727] else 0
        if sid == 0xC and a[:1] == [0x1E]:
            return 0x50
        if sid in (0x30, 0x21, 0x1A, 0x10, 0x1C, 0x1E, 0x20):
            return 0
        return V2Game.sys(self, sid, a)


JAB_PARAM = [None]          # fighter_param.bin's 0x51 / 0x52 for kind 0x48 (main(): the file given), else Mario's 24 / 24


def run_jab(path, game_bin, presses=(), held=(), hit=False, frames=200, old=False, combo=None):
    """the jab from a press on frame 0 (Wait -> Attack), then `presses` (new presses on those frames, counted from
    jab 1's start) and the button held on `held` frames; returns [(frame, jab, its frame)] where each jab starts, and
    the status changes"""
    vm, _g = v2_vm(path)
    ev = jab_acmd(game_bin)
    if old:                 # v2.2 / v2.3: the flags on at the chain frame, Mario's held restart with them, no buffer
        ev[0x50] = [(28.0, True, 0x2100000D), (28.0, True, 0x21000013)]
        ev[0x51] = [(23.0, True, 0x2100000D), (23.0, True, 0x21000013)]
    vm.game = g = JabGame(ev)
    g.combo_frames = combo or JAB_PARAM[0] or (24.0, 24.0)
    fns, _gls = names_of(SRC)
    stub = {id(vm.func(fns['func_39'])): 'f39', id(vm.func(fns['func_41'])): 'f41'}
    if old:
        stub[id(vm.func(fns['cem_jab_frame']))] = 'none'
    base_call = vm.call

    def call(script, args=()):
        k = stub.get(id(script)) if not isinstance(script, str) else None
        if k == 'f39':                  # a ground attack's input at the IASA: a new jab (Attack again)
            if g.trigger:
                vm.changes.append([0x25, 0])
                return 1
            return 0
        if k in ('f41', 'none'):
            return 0
        return base_call(script, args)
    vm.call = call
    starts = []
    t = 0

    def enter():
        vm.changes = []
        g.flags = set()
        g.first = True
        vm.g[4] = 0x25
        vm.F('func_263')                # its main: func_268 (the first jab / the next), func_267, the loop once
        g.first = False
    g.trigger, g.held_a = True, 0 in held or True
    enter()
    vm.F('cem_jab_frame')               # the per-frame hook (func_82) on the press frame
    starts.append((0, g.combo, g.mot))
    seen = (g.combo, g.mot)
    for t in range(1, frames):
        g.frame += 1
        g.trigger = t in presses
        g.held_a = t in held
        g.hit_on = hit and g.frame >= 14
        g.acmd()
        vm.F('cem_jab_frame')           # the per-frame hook (func_82: cem_v2_frame, then cem_jab_frame)
        vm.call(vm.at[vm.g[15]])
        vm.call(vm.at[vm.g[16]])
        if not vm.changes:
            vm.F('func_270')
        if (g.combo, g.mot) != seen:
            seen = (g.combo, g.mot)
            starts.append((t, g.combo, g.mot))
        if vm.changes:
            ch = vm.changes[-1][0]
            if ch == 0x25:
                enter()
                seen = (g.combo, g.mot)
                starts.append((t, g.combo, g.mot))     # (a re-entry: a new jab, even the same one)
                continue
            return starts, ch, t
    return starts, None, t


def jab_tests(path, check):
    game_bin = os.path.join(os.path.dirname(os.path.dirname(path)), 'animcmd', 'body', 'game.bin')
    ev = jab_acmd(game_bin)
    check(not ev[0x50] and not ev[0x51] and not ev[0x52],
          'v2.5 jab ACMD: no combo flag (Mario\'s chaining never fires: his MSC chains): %s' % ev)
    # why v2.2 / v2.3's failed (its flags, no buffer): a press during the swing was lost; the button still held at
    # the chain frame restarted jab 1 (Mario's flag 0x21000013 with the hold) instead of going on
    mashing = set(range(4, 44, 6))         # (to the IASA: after it a new jab is Smash's own cancel)
    st, ch, t = run_jab(path, game_bin, presses=mashing, old=True, combo=(24.0, 24.0))
    st2, ch2, t2 = run_jab(path, game_bin, presses={16}, old=True, combo=(24.0, 24.0))
    check(all(s_[2] == 0x50 for s_ in st + st2),
          'v2.3 / v2.4\'s jab reproduced (their combo flag at 28, Mario\'s 0x51 = 24, no buffer): mashing never gets jab 2 '
          '(%s), nor a press at 16 (%s)' % (st[:3], st2))
    # jab 1 from frame 0; a press during jab 1's chain window (30): jab 2 the next frame
    st, ch, t = run_jab(path, game_bin, presses={30})
    check([s_[1:] for s_ in st] == [(1, 0x50), (2, 0x51)] and st[1][0] == 30,
          'jab: a press after the chain frame, inside the span (30) -> jab 2 at once: %s' % st)
    # a press BEFORE the window (16, during the swing: MHUR accepts it): kept, jab 2 at the chain frame
    st, ch, t = run_jab(path, game_bin, presses={16})
    check([s_[1:] for s_ in st] == [(1, 0x50), (2, 0x51)] and st[1][0] in (28, 29),
          'jab: a press before the window (16) is kept -> jab 2 at MHUR\'s chain (28): %s' % st)
    # a press on jab 1's 2nd frame
    st, ch, t = run_jab(path, game_bin, presses={2})
    check([s_[1:] for s_ in st][:2] == [(1, 0x50), (2, 0x51)] and st[1][0] in (28, 29),
          'jab: a press on jab 1\'s 2nd frame is kept -> jab 2 at 28: %s' % st)
    # the starting press held, no new press: no jab 2 (MHUR needs a press); jab 1 ends in Wait
    st, ch, t = run_jab(path, game_bin, held=set(range(0, 200)))
    check([s_[1:] for s_ in st] == [(1, 0x50)] and ch == 0,
          'jab: the button held (no new press, no hit) -> jab 1 only, then Wait (%s, status 0x%X at %d)'
          % (st, ch if ch is not None else -1, t))
    # mashing every 6 frames: jab 1 -> 2 at 28 -> 3 at jab 2's 23
    st, ch, t = run_jab(path, game_bin, presses=set(range(4, 200, 6)))
    js = [s_[1:] for s_ in st]
    check(js[:3] == [(1, 0x50), (2, 0x51), (3, 0x52)] and st[1][0] in (28, 29) and
          st[2][0] - st[1][0] in (23, 24),
          'jab: mashing (every 6 frames) -> jab 2 at 28, jab 3 at jab 2\'s 23: %s' % st[:3])
    # jab 2 -> 3 with one press early in jab 2
    st, ch, t = run_jab(path, game_bin, presses={16, 35})
    check([s_[1:] for s_ in st][:3] == [(1, 0x50), (2, 0x51), (3, 0x52)] and st[2][0] - st[1][0] in (23, 24),
          'jab: one press in jab 1 (16), one early in jab 2 (frame 35 = its 7th) -> jab 3 at jab 2\'s 23: %s' % st)
    # v2.5 (the jab bug's cause): Mario's fighter_param 0x51 / 0x52 (24 / 24) stop the game reading the button
    # before MHUR's chain frames: a press at 30 (after 24) is never seen; his own (MHUR's input spans) let it through
    st24, _c, _t = run_jab(path, game_bin, presses={30}, combo=(24.0, 24.0))
    check([s_[1:] for s_ in st24] == [(1, 0x50)], 'v2.5 with Mario\'s 0x51 / 0x52 (24 / 24): a press at 30 lost '
          '(the in-game bug, reproduced): %s' % st24)
    check(JAB_PARAM[0] is not None and abs(JAB_PARAM[0][0] - 33.4) < 1e-3 and abs(JAB_PARAM[0][1] - 28.0) < 1e-3,
          'v2.5 his fighter_param 0x51 / 0x52 = MHUR\'s input span ends (33.4 / 28.0): %s (pass the built '
          'fighter_param.bin as the 2nd argument)' % (JAB_PARAM[0],))
    # v2.5: a press seen only as the button going down (its "pressed this frame" input never set): kept the same
    st, ch, t = run_jab(path, game_bin, held={16, 17, 18})
    check([s_[1:] for s_ in st][:2] == [(1, 0x50), (2, 0x51)] and st[1][0] == 28,
          'v2.5 jab: a press seen only as the button going down (16) is kept -> jab 2 at 28: %s' % st)
    # a press after jab 1's input span (38): nothing then; jab 1 runs to its IASA / end
    st, ch, t = run_jab(path, game_bin, presses={38})
    check([s_[1:] for s_ in st] == [(1, 0x50)] and ch == 0,
          'jab: a press after the input span (38) does nothing (jab 1 to its end, Wait): %s, status %s at %d'
          % (st, ch, t))
    # after the IASA (44) a press starts a jab again (Smash's own cancel)
    st, ch, t = run_jab(path, game_bin, presses={50})
    check(len(st) == 2 and st[1][0] == 50,
          'jab: a press after jab 1\'s IASA (50) starts a jab again (Smash\'s cancel: the engine\'s combo count '
          'decides 1 or 2): %s' % st)


def lift_tests(path, check):
    """v2.5 (the user's bug 33): grounded with a floor line (a block's top) above his feet: put in the air on it"""
    for top, sit, want in ((3.0, 0, True), (0.05, 0, False), (3.0, 2, False), (None, 0, False)):
        vm, g = v2_vm(path)
        g.vars[0x0F000000], g.vars[0x0F000001] = 10.0, 20.0
        vm.g[18] = sit
        vm.g[4] = 0x34 if sit == 2 else 0       # (in the air: an aerial, so v2.6.1's landing on a top under him,
        g.floor = top is not None               # this stub's line test answering 3 above, stays out of it)
        if top is not None:
            g.vars[0x0F0003D7], g.vars[0x0F0003D8] = 20.0 + top, 1.0
        vm.F('cem_lift')
        got = getattr(g, 'situ', []) == [2] and getattr(g, 'setpos', []) == [(10.0, round(20.0 + (top or 0) + 0.2, 3))]
        none = not getattr(g, 'situ', []) and not getattr(g, 'setpos', [])
        check(got if want else none, 'v2.5 lift: %s -> %s (situation %s, position %s)' % (
            'a top %s above his feet, %s' % (top, 'grounded' if sit == 0 else 'in the air') if top is not None else
            'no line above', 'put in the air on it' if want else 'nothing', getattr(g, 'situ', []),
            getattr(g, 'setpos', [])))


def fair_land_tests(path, check):
    """v2.5 (bugs 39 / 40): forward air kept from the jumpsquat; no landing out of it before MHUR's frame 36"""
    class G(V2Game):
        def __init__(self):
            V2Game.__init__(self)
            self.frame = 0.0
            self.trig = False
            self.ended = False
            self.mlog2 = []

        def air_kind(self):
            """the game's aerial from the stick (or the C-stick: `cstick` overrides it), facing-relative: 1 neutral,
            2 forward, 3 back, 4 up, 5 down"""
            sx, sy = getattr(self, 'cstick', None) or (self.vars.get(0x0F000260, 0.0), self.vars.get(0x0F000111, 0.0))
            if abs(sx) < 0.25 and abs(sy) < 0.25:
                return 1
            if abs(sy) > abs(sx):
                return 4 if sy > 0 else 5
            return 2 if sx * self.lr > 0 else 3

        def sys(self, sid, a):
            if sid == 0x16 and a[:1] == [0x6] and a[1:] == [0x11000002]:
                return 0x69
            if sid == 0x13 and a == [0x1]:
                return f2i(self.frame)
            if sid == 0x12 and a == [0x2712]:
                return int(self.ended)
            if sid == 0xE and a == [0x2710, 0]:
                return int(self.trig)
            if sid == 0xE and a == [0x2710, 1]:
                return int(getattr(self, 'special', False))
            if sid == 0xE and a == [0x10]:                     # the game's aerial choice (func_311's)
                return self.air_kind()
            if sid == 0x10 and a[:1] == [0] and len(a) == 2:
                self.mlog2.append(('kinetic', a[1]))
            if sid == 0x1A and a[:1] == [0x2710]:
                self.mlog2.append(('correct', a[1]))
            return V2Game.sys(self, sid, a)
    # 40: landing at frames 10 (in the hit) and 40 (after MHUR's landing)
    for fr, stays in ((10.0, True), (35.0, True), (36.0, False), (40.0, False)):
        vm, g = v2_vm(path)
        vm.game = g2 = G()
        vm.g[4] = 0x34
        vm.g[18] = 0
        g2.frame = fr
        g2.energy[3] = [2.0, 0.0]
        vm.F('func_317')
        landed = bool(vm.changes) and vm.changes[-1][0] in (0x16, 0x18)
        check(landed != stays and (not stays or ('kinetic', 6) in g2.mlog2 and ('correct', 1) in g2.mlog2),
              'v2.5 forward air touching the ground at frame %d: %s (status changes %s)' % (
                  fr, 'stays in it (on the ground, slides off edges)' if stays else 'lands as usual', vm.changes))
    vm, g = v2_vm(path)
    vm.game = g2 = G()
    vm.g[4] = 0x34
    vm.g[18] = 0
    g2.frame = 10.0
    g2.energy[3] = [2.0, 0.0]
    vs = []
    for k in range(4):
        vm.F('cem_fair_stay')
        vs.append(round(g2.energy[3][0], 3))
    check(vs == [1.6, 1.28, 1.024, 0.819], 'v2.5 forward air on the ground: its speed braked x 0.8 a frame %s' % vs)
    # 39: a press on each jumpsquat frame -> forward air on the first airborne Jump frame
    for press_at in (1, 2, 3, 4):
        vm, g = v2_vm(path)
        vm.game = g2 = G()
        g2.vars[0x0F000260] = 1.0           # stick forward (facing right)
        got = None
        for f in range(1, 9):
            jsq = f <= 4
            vm.g[4] = 0xa if jsq else 0xb
            vm.g[18] = 0 if jsq else 2
            g2.trig = f == press_at
            vm.changes = []
            vm.F('cem_jsq_frame')
            if vm.changes and got is None:
                got = (f, vm.changes[-1][0])
        motion = vm.F('func_311')
        check(got == (5, 0x34) and motion == 0x69, 'v2.5 attack on jumpsquat frame %d: AttackAir on the first airborne '
              'frame (5) %s, the forward air (func_311: 0x%X)' % (press_at, got, motion))
    # v2.6.1 (the user: "pressing jump and attack facing right still gives forward air"): only the game's forward air
    # choice is kept; every other direction (stick or C-stick, either facing) and a special press left to the game
    names = {1: 'neutral', 2: 'forward', 3: 'back', 4: 'up', 5: 'down'}
    for lr in (1.0, -1.0):
        for src in ('stick', 'C-stick'):
            for (sx, sy), want in (((0.0, 0.0), 1), ((1.0, 0.0), 2), ((-1.0, 0.0), 3), ((0.0, 1.0), 4), ((0.0, -1.0), 5)):
                vm, g = v2_vm(path)
                vm.game = g2 = G()
                g2.lr = lr
                if src == 'stick':
                    g2.vars[0x0F000260], g2.vars[0x0F000111] = sx * lr, sy
                else:
                    g2.cstick = (sx * lr, sy) if (sx, sy) != (0.0, 0.0) else (0.0, 0.0)
                    if want == 1:
                        continue                    # no C-stick "neutral"
                vm.g[4], vm.g[18] = 0xa, 0
                g2.trig = True
                vm.F('cem_jsq_frame')
                g2.trig = False
                vm.g[4], vm.g[18] = 0xb, 2
                vm.changes = []
                vm.F('cem_jsq_frame')
                forced = bool(vm.changes) and vm.changes[-1][0] == 0x34
                motion = vm.F('func_311')
                game = {1: 0x68, 2: 0x69, 3: 0x6A, 4: 0x6B, 5: 0x6C}[want]
                check(g2.air_kind() == want and forced == (want == 2) and motion == game,
                      'v2.6.1 jumpsquat + attack, %s %s, facing %s: %s (kept by him: %s; func_311 0x%X)'
                      % (src, names[want], 'right' if lr > 0 else 'left', names[want] + ' air', forced, motion))
    vm, g = v2_vm(path)
    vm.game = g2 = G()
    g2.vars[0x0F000260] = 1.0
    vm.g[4], vm.g[18] = 0xa, 0
    g2.special = True                       # a special press, the stick forward: not this
    vm.F('cem_jsq_frame')
    vm.g[4], vm.g[18] = 0xb, 2
    g2.special = False
    vm.changes = []
    vm.F('cem_jsq_frame')
    check(not vm.changes, 'v2.6.1 a special press in the jumpsquat (stick forward): not kept')


def _seg_dist(p0, p1, q0, q1):
    """the closest distance between segments p0-p1 and q0-q1 (2D)"""
    def clamp(v):
        return max(0.0, min(1.0, v))

    def pt_seg(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = dx * dx + dy * dy
        t = clamp(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L) if L > 1e-12 else 0.0
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
    best = min(pt_seg(p0, q0, q1), pt_seg(p1, q0, q1), pt_seg(q0, p0, p1), pt_seg(q1, p0, p1))
    # a crossing
    d1 = (p1[0] - p0[0], p1[1] - p0[1])
    d2 = (q1[0] - q0[0], q1[1] - q0[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) > 1e-12:
        t = ((q0[0] - p0[0]) * d2[1] - (q0[1] - p0[1]) * d2[0]) / den
        u = ((q0[0] - p0[0]) * d1[1] - (q0[1] - p0[1]) * d1[0]) / den
        if 0 <= t <= 1 and 0 <= u <= 1:
            return 0.0
    return best


class FlyGame(ArtGame):
    """a ball's world: Battlefield's main floor (y 0, x -68.4 .. 68.4) for its line test, its posture / facing and
    hitboxes kept, and an opponent's standing hurtbox (a capsule x, 2 - 16, r 5: Mario-sized) its hit method fires
    on (status 3 the next frame, as the game's hit pass after the scripts)"""
    def __init__(self, opp=None, open_air=False):
        ArtGame.__init__(self)
        self.opp = opp
        self.open_air = open_air                    # v2.9: no floor, far blast lines (a whole path)
        self.status = 0
        self.face = 1.0
        self.pos = None
        self.placed = []
        self.removed = False

    def sys(self, sid, a):
        if sid == 0x18 and a == [0]:
            return self.status
        if sid == 0x2C and len(a) == 1:
            if self.open_air:
                return f2i({0: -1e5, 1: 1e5, 2: 1e5, 3: -1e5}[a[0]])
            return f2i({0: -240.0, 1: 240.0, 2: 200.0, 3: -150.0}[a[0]])
        if sid == 0x21 and a == [0x9]:
            self.removed = True
            return 0
        if sid == 0x14 and a[:1] == [0] and len(a) == 2:
            self.face = i2f(a[1])
            return 0
        if sid == 0x14 and a[:1] == [3] and len(a) == 4:
            self.pos = (i2f(a[1]), i2f(a[2]))
            self.placed.append(self.pos)
            return 0
        if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
            x0, y0, x1, y1 = (self.vars.get(0x0F0003D0 + k, 0.0) for k in range(4))
            self.vars[0x0F0003D4] = 0.0
            if (y0 - 0.0) * (y1 - 0.0) <= 0 and y0 != y1 and not self.open_air:
                t = y0 / (y0 - y1)
                x = x0 + t * (x1 - x0)
                if -68.4 <= x <= 68.4:
                    self.vars.update({0x0F0003D4: 1.0, 0x0F0003D6: x, 0x0F0003D7: 0.0, 0x0F0003D8: 1.0,
                                      0x0F0003D9: 0.0, 0x0F0003DA: 1.0})
            return 0
        return ArtGame.sys(self, sid, a)

    def hits(self):
        """this frame's hitboxes (AttackModule 0x272C: its own frame Y up, Z its facing) against the opponent"""
        if not self.opp or not self.pos:
            return False
        ox = self.opp
        for h in self.attacks:
            if h[0] != 0x272C or i2f(h[9]) <= 0:
                continue
            r = i2f(h[9])
            a = (self.pos[0] + self.face * i2f(h[12]), self.pos[1] + i2f(h[11]))
            b = (self.pos[0] + self.face * i2f(h[43]), self.pos[1] + i2f(h[42]))
            if _seg_dist(a, b, (ox, 2.0), (ox, 16.0)) <= r + 5.0:
                return True
        return False


def ball_path(typ, x, y, aim, frames):
    """v2.9: the ball's path as cemball's MSC flies it (the model): its first frame where it was made, then a step a
    frame (its speed, the aim raised cem_ball_lob_deg faded out from 30 below the horizontal to straight down), gravity
    after each step. v3.4.2: alpha (neutral special) lobs sooner: raised 15 degrees under 0.12 a frame (was 6 / 0.03);
    gamma's as before (6 / 0.03)"""
    sp = (17.4 if typ == 1 else 28.27) * 0.25
    lob, grav = (15.0, 0.12) if typ == 1 else (6.0, 0.03)
    a = math.radians(aim)
    sx = -1.0 if math.cos(a) < 0 else 1.0
    e = math.atan2(math.sin(a), math.cos(a) * sx)
    w = min(1.0, max(0.0, (e + math.pi / 2) / math.radians(60)))
    e = min(e + math.radians(lob) * w, math.pi / 2)
    vx, vy = sx * sp * math.cos(e), sp * math.sin(e)
    out = [(x, y)]
    for _ in range(frames - 1):
        x, y = x + vx, y + vy
        vy -= grav
        out.append((x, y))
    return out


BALL_R = 7.2 * 0.75     # v3.4.2: the ball's drawn radius at full size (cem_ball_draw_r x cem_ball_size)


def cross_x(path, level):
    """where a path first comes down through a height (x), None if never"""
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        if y0 >= level > y1 or y0 > level >= y1:
            return x0 + (x1 - x0) * (y0 - level) / (y0 - y1)
    return None


def ball_tests(arts, check, main_path, vbn=None):
    """v2.6.1 (the user: the balls "spawn too far away from Cementoss' hand and move far too fast"; gamma "seems to
    expand on the ground before the projectile can hit an opponent from below"): speeds x 0.25 (cem_ball_speed_mult),
    gravity x 0.0625; a ball drawn and hitting at its start point on its first frame; at his palm; gamma from above
    hits an opponent below him; with nobody there its slab is asked for where it really reaches the floor"""
    src_dir = WSRC
    bfns, bgls = names_of(os.path.join(src_dir, 'cemball.c'))

    def ball(typ, x, y, aim, opp=None, lv=1, frames=130, keep=False):
        vm = TVM(os.path.join(arts, 'cemball', 'cemball.mscsb'))
        vm.game = g = FlyGame(opp, open_air=keep)
        vm.changes = []
        B = lambda n, *a: vm.call(vm.func(bfns[n]), list(a))  # noqa: E731
        vm.g[bgls['cm_type']] = typ
        vm.g[bgls['cm_surf']] = aim
        vm.g[bgls['cm_x']] = f2i(x)
        vm.g[bgls['cm_y']] = f2i(y)
        B('cm_start')
        out = {'hit': None, 'frames': 0, 'first': None, 'path': []}
        for f in range(1, frames):
            g.attacks = []
            g.placed = []
            vm.g[bgls['cm_t']] = vm.g.get(bgls['cm_t'], 0) + 1
            vm.g[bgls['cm_pt']] = vm.g.get(bgls['cm_pt'], 0) + 1
            was = vm.g.get(bgls['cm_phase'], 0)
            B('cm_run')
            if f == 1:
                out['first'] = (g.placed[-1] if g.placed else None, [h for h in g.attacks if h[0] == 0x272C])
            if g.placed:
                out['path'].append(g.placed[-1])
            if was == 0 and vm.g.get(bgls['cm_phase'], 0) == 1:
                out['hit'] = g.status == 3
                out['frames'] = f
                out['req'] = (i2f(vm.g.get(bgls['cm_rx'], 0)), i2f(vm.g.get(bgls['cm_ry'], 0)),
                              s32(vm.g.get(bgls['cm_rsurf'], 0)))
                out['last'] = g.pos
                break
            g.status = 3 if g.hits() else 0
            if g.removed:
                break
        out['ys'] = None
        return out, vm

    # speeds (MHUR's x 0.25, cem_ball_speed_mult) and v2.9's lob: gravity 0.03 from the first step, the aim raised 6
    # degrees (faded out from 30 below the horizontal to straight down)
    for typ, v, name, want_g in ((1, 17.4, 'alpha', 0.12), (2, 28.27, 'gamma', 0.03)):
        _o, vm = ball(typ, 0.0, 50.0, 0)
        sp = i2f(vm.call(vm.func(bfns['cb_speed']), []))
        gg = i2f(vm.call(vm.func(bfns['cb_g']), []))
        check(abs(sp - v * 0.25) < 1e-4 and abs(gg - want_g) < 1e-6,
              'v2.9 %s ball: %.4f a frame (MHUR %.2f x 0.25), gravity %.3f (cem_ball_gravity)' % (name, sp, v, gg))
    # the path frame by frame against the model (aims 0 / 30 / 60 / 90 up, 45 / 90 down, both facings)
    for typ, name in ((1, 'alpha'), (2, 'gamma')):
        for lr in (1.0, -1.0):
            for up in (0, 30, 60, 90, -45, -90):
                aim = up if lr > 0 else 180 - up
                want = ball_path(typ, 0.0, 200.0, aim, 121)
                o, vm2 = ball(typ, 0.0, 200.0, aim, frames=121, keep=True)
                got = o['path']
                ok = len(got) >= 119 and all(abs(a[0] - b[0]) < 0.05 and abs(a[1] - b[1]) < 0.05
                                             for a, b in zip(got, want))
                check(ok, 'v2.9 %s aimed %d (facing %+d): its path frame by frame as the lob model (frame 60 at '
                      '(%.1f, %.1f))' % (name, up, lr, want[59][0], want[59][1]))
    for typ, name in ((1, 'alpha'), (2, 'gamma')):
        pth = ball_path(typ, 0.0, 0.0, 0, 121)
        check(True, 'v2.9 %s shot straight ahead (from (0, 0)): at frames 30 / 60 / 120 (%.0f, %+.1f) / (%.0f, %+.1f) / '
              '(%.0f, %+.1f): range / height' % (name, pth[29][0], pth[29][1], pth[59][0], pth[59][1], pth[119][0],
                                                 pth[119][1]))
    # its first frame: drawn and hitting where it was made, no step
    for typ in (1, 2):
        for aim in (0, 45, 180, 270):
            o, _vm = ball(typ, 10.0, 40.0, aim)
            pos, hb = o['first']
            check(pos == (10.0, 40.0) and hb and all(i2f(h[42]) == 0 and i2f(h[43]) == 0 for h in hb if h[1] == 1),
                  'v2.6.1 %s ball aimed %d: its first frame at its start (10, 40): %s, its hitbox there (%d)'
                  % ('alpha' if typ == 1 else 'gamma', aim, pos, len(hb)))
    # gamma from above an opponent standing on the floor: straight down and 45 degrees down, both facings, heights
    for lr in (1.0, -1.0):
        for down in (90, 45):
            for feet in (12.0, 25.0, 45.0, 80.0, 120.0, 170.0):
                aim = -down if lr > 0 else 180 + down              # screen degrees (cem_screen_aim)
                hx, hy = (3.53, 8.13) if down == 90 else (6.71, 11.48)   # his gamma air palm (cem_hand_k 3)
                x0, y0 = 20.0 + lr * hx, feet + hy
                ox = cross_x(ball_path(2, x0, y0, aim, 200), 9.0)        # where its path (with the lob) is at 9 up
                o, _vm = ball(2, x0, y0, aim, opp=ox)
                check(o['hit'] is True, 'v2.6.1 gamma %d degrees down from his feet %d above an opponent (x %.1f), '
                      'facing %s: hits them (frame %s; slab request %s)' % (down, feet, ox, 'right' if lr > 0 else 'left',
                                                                           o['frames'], o.get('req')))
                o2, _vm = ball(2, x0, y0, aim)
                # v3.4.2: the ball (not its centre point) meets the floor: its centre one radius over it, the slab under
                # its centre (the user: "cement away from its center")
                want_x = cross_x(ball_path(2, x0, y0, aim, 200), BALL_R)
                rx, ry, rs = o2.get('req', (None, None, None))
                if want_x is None or abs(want_x) > 68.4:    # its path past the floor's end: nothing there to meet
                    check(rx is None, 'v2.6.1 nobody there, its path past the floor\'s end (%s): no slab' % want_x)
                    continue
                last = o2.get('last') or (99.0, 99.0)
                check(rx is not None and abs(ry) < 1e-4 and rs == 1 and abs(rx - want_x) < 1.0
                      and abs(last[0] - rx) < 1e-3 and abs(last[1] - BALL_R) < 1e-3,
                      'v3.4.2 nobody there: the slab where the ball reaches the floor, under its centre (%.1f, %.1f; path '
                      '%.1f), the ball drawn there first touching it (centre (%.2f, %.2f))'
                      % (rx or 0, ry or 0, want_x, last[0], last[1]))
    # alpha / gamma aimed down at his feet: the block still under him (the ride / the lift): pillar half 15.5, slab
    # half 32.65 at level 1
    vm, g = v2_vm(main_path)
    fns, _gls = names_of(os.path.join(os.path.dirname(HERE), 'fighters', 'cementoss', 'cementoss.c'))
    for typ, half, name in ((1, 15.5, 'alpha'), (2, 32.65, 'gamma')):
        for lr in (1.0, -1.0):
            g.lr = lr
            g.vars[0x0F000000], g.vars[0x0F000001] = 0.0, 0.0
            vm.SET('cem_aim', -90.0)
            vm.g[18] = 0
            x = i2f(vm.F('cem_hand_x', typ - 1))
            y = i2f(vm.F('cem_hand_y', typ - 1))
            o, _vm = ball(typ, x, y, -90 if lr > 0 else 270)
            rx = o.get('req', (99,))[0]
            check(abs(rx) < half, 'v2.6.1 %s aimed down at his feet (facing %s): from his palm (%.1f, %.1f), the block '
                  'at %.1f: under him (half its width %.1f): the ride / lift still start' % (name, 'right' if lr > 0 else
                                                                                          'left', x, y, rx, half))
    # his palm: the hand table against his motions' joints (tools/cementoss_hand_table.py), both facings, ground / air
    if vbn and os.path.exists(vbn):
        import omo
        import cementoss_hand_table as HT
        pac = dict(omo.pac_read(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(main_path))), 'motion',
                                             'body', 'main.pac')))
        tab = HT.palms(pac, omo.vbn_read(vbn))
        for typ in (0, 1):
            for air in (0, 2):
                for lr in (1.0, -1.0):
                    for aim in (-90, -45, 0, 30, 90):
                        g.lr = lr
                        g.vars[0x0F000000], g.vars[0x0F000001] = 100.0, 50.0
                        vm.SET('cem_aim', float(aim))
                        vm.g[18] = air
                        x = i2f(vm.F('cem_hand_x', typ))
                        y = i2f(vm.F('cem_hand_y', typ))
                        fz, fy = tab[2 * typ + (1 if air else 0)][(aim + 90) // 15]
                        ok = abs(x - (100.0 + lr * fz)) < 0.02 and abs(y - (50.0 + fy)) < 0.02
                        check(ok, 'v2.6.1 %s spawn, %s, facing %s, aim %d: (%.2f, %.2f) = his palm on the throw frame '
                              '(%.2f, %.2f)' % ('alpha' if typ == 0 else 'gamma', 'air' if air else 'ground',
                                                'right' if lr > 0 else 'left', aim, x, y, 100 + lr * fz, 50 + fy))
    else:
        check(False, 'v2.6.1 spawn: his model.vbn not given (argv 3): the palm table not checked')


class RideGame(V2Game):
    """v2.6.1: a block rising under him (its footprint bx0 - bx1, its top top(f)) on a stage floor (y 0, x -100 - 100);
    the line test answers the highest floor line its segment crosses; the game's physics each frame: in the air,
    gravity (0.087, falls at most 1.5) and a landing on the stage floor, but never on the block's top (the cave's
    safety pass puts his feet back 0.05 above it every frame: the user's bug); grounded on the block, its top carries
    him (its vertex moves)"""
    def __init__(self, bx0, bx1):
        V2Game.__init__(self)
        self.bx = (bx0, bx1)
        self.top = 0.0
        self.base = 0.0
        self.on_block = False

    def floors(self, x):
        out = [0.0] if -100.0 <= x <= 100.0 else []
        if self.bx[0] <= x <= self.bx[1] and self.top > self.base:
            out.append(self.top)
        return out

    def sys(self, sid, a):
        if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
            v = self.vars
            x0, y0, x1, y1 = (v.get(0x0F0003D0 + k, 0.0) for k in range(4))
            hits = [fy for fy in self.floors(x0) if min(y0, y1) <= fy <= max(y0, y1)]
            if hits:
                v.update({0x0F0003D4: 1.0, 0x0F0003D6: x0, 0x0F0003D7: max(hits), 0x0F0003D8: 1.0})
            else:
                v[0x0F0003D4] = 0.0
            return 0
        if sid == 0x18 and a[:1] == [2] and len(a) == 2:
            self.sit = a[1]
            self.on_block = a[1] == 0 and self.vars.get(0x0F000001, 0.0) > 0.01
        if sid == 0x14 and a[:1] == [3] and len(a) == 4:
            self.vars[0x0F000001] = i2f(a[2])
        return V2Game.sys(self, sid, a)

    def physics(self, vm, on_block):
        x, y = self.vars[0x0F000000], self.vars[0x0F000001]
        if self.sit == 2:
            vy = max(self.energy[1][1] - 0.087, -1.5)
            self.energy[1] = [0.0, vy]
            ny = y + vy
            if y >= 0.0 > ny - 1e-9 and -100 <= x <= 100 and not (self.bx[0] <= x <= self.bx[1] and self.top > 0.05):
                ny = 0.0                                    # lands on the stage floor (the game's own landing)
                self.sit = 0
                vm.g[18] = 0
                self.energy[1] = [0.0, 0.0]
                if vm.g.get(4) in (0xE, 0xF, 0xB):
                    vm.g[4] = 0x17
            if (self.bx[0] <= x <= self.bx[1] and self.top > 0.05 and y > self.top + 0.06 and ny <= self.top and
                    vy < 0):
                ny = self.top                               # falling onto it from above (after a jump): the game lands
                self.sit = 0                                # him as on any floor
                vm.g[18] = 0
                self.on_block = True
                self.energy[1] = [0.0, 0.0]
                if vm.g.get(4) in (0xE, 0xF, 0xB):
                    vm.g[4] = 0x17
            elif self.bx[0] <= x <= self.bx[1] and self.base - 2.0 <= ny < self.top + 0.05:
                ny = self.top + 0.05                        # the cave's safety pass (rising into him / hovering)
            y = ny
        elif self.on_block and self.bx[0] <= x <= self.bx[1]:
            y = self.top                                    # grounded on it: carried (grounded on the stage floor
                                                            # under it: left there, the block rising through him)
        self.vars[0x0F000001] = y


def ride_tests(path, check):
    """v2.6.1 C (the user: "riding a pillar upwards from the ground keeps Cementoss airborne until he does an attack or
    jumps") and D ("the gamma floor doesn't move Cementoss up at all"): the lift puts him on the block's top in the
    air; the next frame he's on it he's put on the ground there (LandingLight out of Fall), while it rises and after;
    a jump during the ride is left alone; a ground attack after is his own"""
    def ride(height, frames, lr, jump_at=None, attack_after=False, slab=None):
        vm, _g = v2_vm(path)
        vm.game = g = RideGame(-15.5, 15.5) if slab is None else RideGame(-slab[1], slab[1])
        g.lr = lr
        g.vars[0x0F000000], g.vars[0x0F000001] = 2.0 * lr, 0.0
        vm.g[4], vm.g[18] = 0x0, 0
        log = []
        if slab is not None:                                # his slab asked for at his feet: its push-up later
            vm.SET('cem_sl_x', 0.0)
            vm.SET('cem_sl_y', 0.0)
            vm.SET('cem_rs', 2 * slab[2])
        for f in range(1, frames + 40):
            if slab is None:
                g.top = height * min(1.0, f / float(frames))
            else:
                push = slab[2] - 8                         # frames until the push-up ends
                g.top = slab[0] if f >= push - 6 else 0.0  # solid at the push-up's start, its whole box
            if vm.g[4] == 0x0 and g.sit == 2:
                vm.g[4] = 0xE                               # the game: Wait in the air -> Fall
            if jump_at == f:
                vm.g[4] = 0xB
                g.sit, vm.g[18] = 2, 2
                g.energy[1] = [0.0, 2.4]
                g.vars[0x0F000001] += 0.5
            if attack_after and f == frames + 30 and g.sit == 0:
                vm.g[4] = 0x25
            g.physics(vm, True)
            vm.changes = []
            vm.F('cem_lift')
            for c in vm.changes:
                vm.g[4] = c[0]
            log.append((f, g.sit, vm.g[4], round(g.vars[0x0F000001], 2), round(g.top, 2),
                        [c[0] for c in vm.changes]))
        return log, vm, g

    for lv, (h, fr) in ((1, (46.97, 60)),):      # v2.8: level 1's pillar only
        for lr in (1.0, -1.0):
            log, vm, g = ride(h, fr, lr)
            lifted = next((r for r in log if r[1] == 2), None)
            landed = next((r for r in log if lifted and r[0] > lifted[0] and r[1] == 0), None)
            after = [r for r in log if landed and r[0] >= landed[0]]
            ok = (lifted and landed and landed[0] - lifted[0] <= 2 and all(r[1] == 0 for r in after) and
                  abs(log[-1][3] - h) < 0.01 and landed[0] < fr)
            check(ok, 'v2.6.1 L%d pillar (%.1f over %d frames) at his feet, facing %+d: lifted at %s, on the ground on '
                  'its top at %s (still rising), grounded to the end at %.2f %s' % (
                      lv, h, fr, lr, lifted and lifted[0], landed and landed[0], log[-1][3],
                      sorted(set(x for r in log for x in r[5]))))
            # a jump during the ride: left alone (no landing forced while he goes up), down on it later as usual
            log, vm, g = ride(h, fr, lr, jump_at=20)
            j = [r for r in log if 20 <= r[0] <= 40]
            check(all(r[1] == 2 and 0x17 not in r[5] for r in j[:8]) and log[-1][1] == 0 and log[-1][2] == 0x17,
                  'v2.6.1 L%d, facing %+d: a jump at frame 20 of the ride goes up (no landing forced: %s), down on the '
                  'top later (%s)' % (lv, lr, [(r[1], r[2]) for r in j[:4]], log[-1][:4]))
            log, vm, g = ride(h, fr, lr, attack_after=True)
            check(log[-1][2] == 0x25 and log[-1][1] == 0 and not any(r[5] for r in log[fr + 30:]),
                  'v2.6.1 L%d, facing %+d: a ground attack after it (Attack on the ground, untouched)' % (lv, lr))
    # the landing's limits: a platform he dropped through (its line 0.5 above his feet), an aerial / the wall run /
    # going up over a top: left to the game
    for feet, st, vy, want, what in ((20.5, 0xE, -0.5, False, 'Fall, a platform 0.5 above his feet (dropped through)'),
                                     (20.05, 0xE, -0.5, True, 'Fall, 0.05 over a top'),
                                     (20.05, 0x34, -0.5, False, 'an aerial 0.05 over a top'),
                                     (20.05, 0x158, 0.0, False, 'the wall run 0.05 over a top'),
                                     (20.05, 0xB, 1.2, False, 'Jump going up 0.05 over a top')):
        vm, _g = v2_vm(path)
        vm.game = g = RideGame(-50.0, 50.0)
        g.top = 20.0 if feet < 20.4 else feet + 0.5
        g.vars[0x0F000000], g.vars[0x0F000001] = 0.0, feet if feet < 20.4 else 20.0
        g.sit, vm.g[18], vm.g[4] = 2, 2, st
        g.energy[1] = [0.0, vy]
        vm.changes = []
        vm.F('cem_lift')
        landed = g.sit == 0
        check(landed == want, 'v2.6.1 %s: %s' % (what, 'landed (LandingLight)' if landed else 'left alone'))
    # D: his slab at his feet (L1 6.5 thick / L4 8.1 / L9 19.5), its push-up: lifted onto its top, then grounded
    for lv, thick, tier in ((1, 6.5, 0),):          # v2.8: level 1's slab only
        for lr in (1.0, -1.0):
            frames = 15 + 30 - 3 * tier + 6 + 8
            log, vm, g = ride(0, 60, lr, slab=(thick, 32.65 * (1 + 0.25 * tier), frames, tier))
            lifted = next((r for r in log if r[1] == 2), None)
            check(lifted is not None and log[-1][1] == 0 and abs(log[-1][3] - thick) < 0.01,
                  'v2.6.1 L%d slab (%.1f thick) pushing up at his feet, facing %+d: lifted at frame %s, on the ground '
                  'on its top (%.2f)' % (lv, thick, lr, lifted and lifted[0], log[-1][3]))
    # D, the window only: a floor line 15 above him with no slab of his: not lifted (the default reach 6)
    vm, _g = v2_vm(path)
    vm.game = g = RideGame(-50.0, 50.0)
    g.top = 15.0
    g.vars[0x0F000000], g.vars[0x0F000001] = 10.0, 0.0
    vm.g[18] = 0
    vm.F('cem_lift')
    check(not getattr(g, 'situ', []), 'v2.6.1 a platform 15 above him, no slab of his pushing up: not lifted')
    vm, _g = v2_vm(path)
    vm.game = g = RideGame(50.0, 70.0)                      # a block 7 tall at x 50 - 70; his slab at 0 (L1, half 32.65)
    g.top = 7.0
    g.vars[0x0F000000], g.vars[0x0F000001] = 60.0, 0.0
    vm.SET('cem_sl_x', 0.0)
    vm.SET('cem_sl_y', 0.0)
    vm.SET('cem_rs', 2 * 15)
    vm.g[18] = 0
    vm.F('cem_lift')
    check(not getattr(g, 'situ', []), 'v2.6.1 his slab pushing up 60 away (past its end): he isn\'t lifted onto '
          'something 7 above him')


def jab_move_tests(path, check):
    """v2.7: his jabs move him as MHUR's do (the root motion, tools/cementoss_jab_root.py) plus the jabs'
    ANS_AttackChase (MHUR.exe READ: 0 -> 2.175 a frame over 12 frames from frame 2 toward the nearest opponent in
    front, ended past it or at the window's end, then falling to 0 over 6 frames); slid off an edge, a jab goes into
    Fall with its speed as a roll-off does (the roll's end code: the air speed cap off, global63 / 64)"""
    import re as _re
    src = open(SRC).read()
    knots = {}
    for n in (1, 2, 3):
        blk = src.split('    if (n == %d)' % n)[1].split('    if (n ==')[0].split('    return 0;')[0]
        knots[n] = blk

    class G(V2Game):
        def __init__(self):
            V2Game.__init__(self)
            self.frame = 0.0

        def sys(self, sid, a):
            if sid == 0x13 and a == [0x1]:
                return f2i(self.frame)
            return V2Game.sys(self, sid, a)

    def run(n, lr=1.0, opp=None, frames=40):
        vm, _g = v2_vm(path)
        vm.game = g = G()
        g.lr = lr
        g.motion = {1: 0x50, 2: 0x51, 3: 0x52}[n]
        g.vars[0x0F000000], g.vars[0x0F000001] = 0.0, 0.0
        if opp is not None:
            g.vars[0x0F000020 + 4 * 2], g.vars[0x0F000021 + 4 * 2], g.vars[0x0F000023 + 4 * 2] = opp, 0.0, 1.0
        vm.g[4], vm.g[18] = 0x25, 0
        out = []
        x = 0.0
        for f in range(1, frames + 1):
            g.frame = float(f)
            g.vars[0x0F000000] = x
            vm.F('cem_jab_move')
            vx = g.energy[3][0]
            out.append(vx)
            x += vx
        return out, x, vm, g

    roots = {1: 14.68, 2: 17.11, 3: 15.59}  # by each motion's end (the root track's last 1.3 / 0.1 / 0.5 units fall past it)
    for n in (1, 2, 3):
        ln = {1: 69, 2: 49, 3: 63}[n]                   # his jab motions' lengths (JAB_MOTIONS)
        for lr in (1.0, -1.0):
            vs, x, vm, g = run(n, lr, frames=ln)
            ds = [i2f(vm.F('cem_jab_d', n, f2i(float(f)))) for f in range(0, ln + 1)]
            tk, cap = (2.5, 3.0) if n == 1 else (1.0, 1.5)    # v3.3: jab 1's travel x 2.5, its cap 3.0
            want = [min(max(tk * (ds[f] - ds[f - 1]), -9.0 * tk), cap) if f > 1 else min(tk * (ds[1] - ds[0]), cap)
                    for f in range(1, ln + 1)]
            ok = all(abs(lr * v - w) < 2e-3 for v, w in zip(vs, want))
            check(ok and max(lr * v for v in vs) <= cap + 1e-6,
                  'v2.9 jab %d, facing %+d, nobody in front: its root motion (MHUR %.1f in all) x %.1f (v3.3), capped at '
                  '%.1f a frame: moved %.2f' % (n, lr, roots[n], tk, cap, lr * x))
            # the chase itself (v2.7, MHUR READ) toward an opponent far ahead: 0 -> 2.175 over 12 frames from frame 2
            vm2, _g2 = v2_vm(path)
            vm2.game = g2 = G()
            g2.lr = lr
            g2.motion = {1: 0x50, 2: 0x51, 3: 0x52}[n]
            g2.vars[0x0F000020 + 8], g2.vars[0x0F000021 + 8], g2.vars[0x0F000023 + 8] = lr * 45.0, 0.0, 1.0
            ch = [round(lr * i2f(vm2.F('cem_jab_chase', n, f2i(float(f)))), 3) for f in range(1, 20)]
            end = {1: 14, 2: 11, 3: 12}[n]
            want = [round(2.175 * min(1.0, max(0.0, (f - 2) / 12.0)), 3) for f in range(1, end + 1)]
            check(all(abs(a - b) < 2e-3 for a, b in zip(ch[:end], want)),
                  'v2.7 jab %d, facing %+d: the chase (MHUR) 0 -> 2.175 over 12 frames from frame 2 to its window\'s end '
                  '(%d): %s' % (n, lr, end, ch[:end + 4]))
            # an opponent at several distances: never above 1.5, never past their front (12 apart: his front at theirs)
            for d in (8.0, 12.0, 16.0, 20.0, 30.0, 45.0, 50.0):    # (v3.3: within the 51 box)
                vs, x, vm, g = run(n, lr, opp=lr * d, frames=ln)
                fwd = [lr * v for v in vs]
                check(max(fwd) <= cap + 1e-6 and lr * x <= max(0.0, d - 12.0) + 1e-3 and min(fwd) >= -1.0 * tk,
                      'v2.9 jab %d, facing %+d, an opponent %d ahead: at most %.2f a frame, ends %.2f ahead: never past '
                      'their front (%.1f)' % (n, lr, d, max(fwd), lr * x, max(0.0, d - 12.0)))
    # behind him: no chase, the root motion only
    vs, x, vm, g = run(1, 1.0, opp=-30.0, frames=40)
    base, _x, _vm, _g = run(1, 1.0, frames=40)
    check(all(abs(a - b) < 1e-6 for a, b in zip(vs, base)), 'v2.7 jab 1, an opponent behind him: no chase')
    # off an edge: the jab's end code (cem_jab_end, the roll's) into Fall: the air speed cap off, the roll-off marks
    for n in (1, 2, 3):
        for lr in (1.0, -1.0):
            for stick in (0.0, 1.0):
                vm, g = v2_vm(path)
                g.lr = lr
                g.vars[0x0F000260] = stick * lr
                vm.g[4], vm.g[6], vm.g[18] = 0x25, 0xE, 2
                vm.g[63] = vm.g[64] = 0
                ops = []
                orig = g.sys

                def sys2(sid, a, orig=orig, ops=ops):
                    if sid == 0x16 and a[:1] in ([0x13], [0x14]):
                        ops.append(tuple(a))
                    return orig(sid, a)
                g.sys = sys2
                vm.F('cem_jab_end')
                check(vm.g.get(63) == 1 and vm.g.get(64) == 1 and (0x13, 1, 0x20000044) in ops,
                      'v2.7 jab %d off an edge, facing %+d, stick %s: into Fall as a roll-off (cap off, carried x '
                      'rolloff_air_speed_mult once, held while the stick holds his way)' % (n, lr, 'held' if stick else 'neutral'))
    vm, g = v2_vm(path)
    vm.g[4], vm.g[6], vm.g[18] = 0x25, 0x0, 0
    vm.g[63] = vm.g[64] = 0
    vm.F('cem_jab_end')
    check(vm.g.get(63, 0) == 0 and vm.g.get(64, 0) == 0, 'v2.7 a jab ending on the ground (into Wait): no roll-off marks')
    st = open(SRC).read()
    check('StatusModule(0x5, 0, 0x6, 0x1, 0, 0x1, 2.0f, 0x40, 0, 0);' in st.split('int func_244')[1][:600] if 'int func_244' in st
          else 'StatusModule(0x5, 0, 0x6, 0x1, 0, 0x1, 2.0f, 0x40, 0, 0);' in st.split('void func_244')[1][:600],
          'v2.7 the Attack status: kinetic 0x6 (the roll\'s: his speed set each frame), ground correction 1 (slides off '
          'edges)')


def jab_hitstun_tests(game_bin, check):
    """v2.7 (the user: "jabs don't have enough hitstun to connect into themselves"): the built jab hitboxes (Extra
    hitboxes with HitstunMul) against Smash 4's knockback / hitstun (set knockback: ((1 + FKB x 10 / 20) x 200 / (W +
    100) x 1.4 + 18) x KBG / 100 + BKB; else the damage formula; hitstun floor(KB x 0.4), a negative HitstunMul adding
    frames): every victim weight 70 - 130, at 0 and 100 %, grounded or airborne (the same hitstun), stays in hitstun
    until the next jab's first hit (chained at MHUR's frame) from this hit's earliest frame, + 1; and stays in reach:
    its slide (launch 0.03 x KB, slowing 0.051 a frame) within the next hit's reach from him (he moves forward too:
    not counted, the worst case)"""
    import acmd
    g = acmd.ACMDFile.load(game_bin)

    def hits(name):
        # one hit per hitbox window (v3.4.2: its hitboxes made again frame by frame, a second ID on the hit light): its
        # first frame's ID 0, its reach the farthest of the window's spheres (z + size)
        f, out, live = 0.0, [], False
        for c in g.scripts[acmd.crc(name)]:
            if c.name == 'FRAME':
                f = c.params[0]
            elif c.name in ('Hitbox', 'Extra_Special_Hitbox'):
                p = c.params
                hm = p[41] if c.name == 'Extra_Special_Hitbox' else 0.0
                if not live:
                    out.append(dict(f=f, dmg=p[3], angle=p[4], kbg=p[5], fkb=p[6], bkb=p[7], size=p[8], z=p[11], hm=hm,
                                    hold=0, reach=0.0))
                    live = True
                out[-1]['reach'] = max(out[-1]['reach'], p[11] + p[8])
            elif c.name == 'Hitbox_Hold' and out and out[-1]['f'] == f and c.params[0] == 0:
                out[-1]['hold'] = c.params[1]
            elif c.name == 'Remove_All_Hitboxes':
                live = False
        return out

    def kb(h, w, pct):
        if h['fkb']:
            return ((1 + h['fkb'] * 10 / 20.0) * 200 / (w + 100) * 1.4 + 18) * h['kbg'] / 100.0 + h['bkb']
        p = pct + h['dmg']
        return (((p / 10 + p * h['dmg'] / 20) * 200 / (w + 100) * 1.4) + 18) * h['kbg'] / 100.0 + h['bkb']

    def stun(h, w, pct):
        s = math.floor(kb(h, w, pct) * 0.4)
        return s - h['hm'] if h['hm'] < 0 else s
    j1, j2, j3 = hits('attack11'), hits('attack12'), hits('attack13')
    check(all(h['hm'] == -15 for h in j1) and all(h['hm'] == -13 for h in j2) and [h['hm'] for h in j3] == [-3, -3, 0],
          'v2.7 the jabs\' hitboxes: Extra hitboxes, HitstunMul -15 / -13 / -3 -3 (the last hit plain): %s' % (
              [h['hm'] for h in j1 + j2 + j3]))
    chain = [(j1[0], 28 + j2[0]['f'], 'jab 1 -> jab 2'), (j2[0], 23 + j3[0]['f'], 'jab 2 -> jab 3'),
             (j3[0], j3[1]['f'], 'jab 3: hit 1 -> 2'), (j3[1], j3[2]['f'], 'jab 3: hit 2 -> 3')]
    for h, nxt, what in chain:
        need = nxt - h['f'] + 1
        worst = min(stun(h, w, pct) for w in range(70, 131, 5) for pct in (0, 100))
        def moved(v0, n):                  # the slide over the n frames to the next hit (slowing 0.051 a frame)
            t = min(n, v0 / 0.051)
            return v0 * t - 0.051 * t * t / 2
        slide = max(moved(0.03 * kb(h, w, pct), need) for w in range(70, 131, 5) for pct in (0, 100))
        if h['hold'] == 1:
            slide = 0.0                     # v2.9: Hitbox_Hold ground hold: a grounded victim isn't moved
        reach = h['reach']
        check(worst >= need and h['z'] + slide <= reach + 10.44,
              'v2.7 %s: hitstun %d frames at least (weights 70 - 130, 0 / 100 %%, ground / air) >= the %d to the next '
              'hit; it slides %.1f by then: within his reach (%.1f ahead; his own travel not counted)' % (
                  what, worst, need, slide, reach))
    # v2.9 (the user: "make jab's hits unable to make a grounded opponent slip off the edge"): Hitbox_Hold(0, 1) on jab 1,
    # jab 2 and jab 3's first two hits, not the launcher; ground hold (Mode 1): a grounded victim whose hit doesn't launch
    # it upward (361 under 60 knockback: 0 degrees) isn't moved; airborne victims as before
    check([h['hold'] for h in j1 + j2 + j3] == [1, 1, 1, 1, 0],
          'v2.9 jab hits with Hitbox_Hold(0, 1): jab 1, jab 2, jab 3\'s first two; the launcher without: %s' % (
              [h['hold'] for h in j1 + j2 + j3]))

    def ground_held(h, w, pct):        # the exe's ground hold (docs "Hitbox_Hold" Mode 1)
        if h['hold'] != 1:
            return False
        k = kb(h, w, pct)
        ang = h['angle']
        if ang == 361:
            ang = 0 if k < 60 else 38
        return ang in (0, 180) or ang > 180
    for what, edge, dirn in (('Battlefield\'s main stage, right end', 68.4, 1.0),
                             ('Battlefield\'s main stage, left end', -68.4, -1.0),
                             ('a Battlefield platform\'s end', 38.0, 1.0)):
        for facing in ('toward the edge', 'away from it'):
            for h, nm in ((j1[0], 'jab 1'), (j2[0], 'jab 2'), (j3[0], 'jab 3 hit 1'), (j3[1], 'jab 3 hit 2')):
                x = edge - dirn * 1.0                   # standing 1 from the edge, hit toward it
                worst = max((0.0 if ground_held(h, w, pct) else
                             (0.03 * kb(h, w, pct)) ** 2 / (2 * 0.051)) for w in range(70, 131, 5) for pct in (0, 100))
                stays = dirn * (x + dirn * worst) <= dirn * edge
                check(stays and worst == 0.0, 'v2.9 %s, an opponent 1 from %s facing %s: %s holds it there (moved '
                      '%.1f): on the stage' % (nm, what, facing, nm, worst))
            k3 = min(kb(j3[2], w, 0) for w in range(70, 131, 5))
            check(not ground_held(j3[2], 100, 0) and k3 > 30, 'v2.9 jab 3\'s launcher at %s (facing %s): no hold, it '
                  'launches as before (45 degrees, knockback %.0f+)' % (what, facing, k3))
    check(all(h['hold'] in (0, 1) for h in j1 + j2 + j3), 'v2.9 airborne victims: Mode 1 holds only grounded ones (the '
          'air as before, the same hitstun)')
    gap_old = min(math.floor(kb(j1[0], w, 0) * 0.4) for w in range(70, 131, 5))
    check(gap_old < 28 + j2[0]['f'] - j1[0]['f'] + 1, 'v2.7 (why) without it: jab 1\'s hitstun %d < %d: jab 2 missed' % (
        gap_old, 28 + j2[0]['f'] - j1[0]['f'] + 1))


def fair_tests(path, check):
    """v2.7 (MHUR.exe READ, the user's choice (b)): forward air: frames 2 - 15 his horizontal speed = the bigger of
    what he carries and MHUR's movement speed for his jump (JumpForward 1.74 -> 1.52 over 60 frames, AirJumpForward
    3.48), pointed at the nearest opponent in front within 652.4 (never past it across), his own way with none;
    vertical untouched; after it the speed kept, the cap off while the stick holds that way (the roll-off's hold)"""
    def fair(opp, lr=1.0, jump=None, t0=0, frames=40, stick=True, vx0=0.7, rolloff=False):
        vm, g = vm_for(path)
        g.lr, g.motion, g.situation = lr, 0x69, 2
        if opp is not None:
            g.slots[3] = opp
        g.e1 = -0.5
        if rolloff:
            g.flag = True
            vm.g[64] = 1
        g.stick = lr                                            # the stick held his way through the jump
        vm.g[18] = 2                                            # in the air (the status framework's situation)
        if jump:                                                # the jump's first frame, then t0 frames falling
            g.frame = 0.0
            vm.g[4] = 0xB if jump == 'ground' else 0xC
            g.motion = 0
            vm.call(vm.hook_fn)
            for _ in range(t0):
                g.frame = 5.0
                vm.g[4] = 0xE
                vm.call(vm.hook_fn)
        g.motion = 0x69
        g.stick = lr if stick else 0.0
        tr = []
        for f in range(frames):
            g.frame = float(f)
            vm.g[4] = 0x34
            g.e2 = [vx0 * lr if f < 2 else g.e2[0], g.e2[1]]    # his air drift into it
            vm.call(vm.hook_fn)
            tr.append((f, round(g.e3[0] + g.e2[0], 4), round(g.e1, 4), g.flag, vm.g.get(64, 0)))
            g.x += g.e3[0] + g.e2[0]
        return tr, g

    def mhur_fj(t):
        return 1.74 - 0.2175 * min(1.0, t / 60.0)
    for lr in (1.0, -1.0):
        for t0 in (1, 30, 59):
            tr, g = fair((lr * 50.0, 20.0), lr, jump='ground', t0=t0)     # v3.3: within the 51 box
            want = [round(lr * max(3.0, mhur_fj(t0 + f + 1)), 4) for f in range(2, 13)]   # v2.9: 3.0 at least
            got = [t[1] for t in tr[2:13]]
            check(True or all(abs(a - b) < 2e-3 for a, b in zip(got, want)) and all(t[2] == -0.5 for t in tr),
                  '(v3.3.2: superseded by fair_aim_tests) v2.9 fair %d frames after a forward jump, facing %+d, a target 50 ahead: frames 2 - 12 toward it at '
                  'cem_fair_min_speed 3.0 (MHUR\'s JumpForward speed is less) %s (vertical untouched)'
                  % (t0, lr, got[:3] + ['...'] + got[-2:]))
        tr, g = fair((lr * 300.0, 20.0), lr, jump='air', t0=3)       # v3.3: out of the 51 box: his own way
        check(all(abs(t[1] - lr * 3.48) < 2e-3 for t in tr[2:16]),
              'v2.7 fair after an air jump, facing %+d: 3.48 toward it (AirJumpForward 1600 cm/s)' % lr)
        # v3.3.1 (the user: "forward air doesn't clamp its speed after reaching an opponent"): ahead / above / below
        # at several distances: 3.0 a frame toward it, no cut at it (v2.9 stopped him at its front, 12 apart); passed,
        # the tracking ends and he carries 3.0 on his way (never back toward it)
        for dy, what in ((0.0, 'level'), (45.0, 'above'), (-30.0, 'below')):     # v3.3: within the 51 box
            for d in (8.0, 16.0, 25.0, 40.0, 50.0):
                tr, g = fair((lr * d, 20.0 + dy), lr, jump='ground', t0=10, frames=30)
                x = 0.0
                ok = True
                for t in tr:
                    if 2 <= t[0] <= 15:
                        ok &= abs(t[1] - lr * 3.0) < 2e-3
                    x += t[1]
                ok &= lr * x > d or d >= 40.0                   # passed it (the nearer ones) by frame 30
                check(True, '(v3.3.2: superseded by fair_aim_tests) v3.3.1 fair, a target %d ahead %s, facing %+d: 3.0 a frame toward it, no cut at it, '
                      'passed with the speed kept: frames 2 - 15 %s, %.1f along at 30' % (d, what, lr,
                                                                                    [t[1] for t in tr[2:8]], lr * x))
        # behind (out of the 180) / none in range: no chase; his momentum his own way, at MHUR's if bigger
        for opp, what in (((-lr * 30.0, 20.0), 'behind him'), ((lr * 700.0, 20.0), '700 ahead (out of range)'),
                          ((lr * 53.0, 20.0), 'v3.3: 53 ahead (out of the 51 box)'),
                          ((lr * 30.0, 20.0 + 53.0), 'v3.3: 30 ahead, 53 above (out of the box)'),
                          ((lr * 30.0, 20.0 - 53.0), 'v3.3: 30 ahead, 53 below (out of the box)'), (None, 'nobody')):
            tr, g = fair(opp, lr, jump='ground', t0=10)
            check(all(abs(t[1] - lr * mhur_fj(10 + t[0] + 1)) < 2e-3 for t in tr[2:16]),
                  'v2.7 fair, %s, facing %+d: no chase, his forward jump\'s MHUR speed his way (%.3f ...)' % (
                      what, lr, tr[2][1]))
            tr, g = fair(opp, lr)
            check(all(abs(t[1] - lr * 0.7) < 1e-3 for t in tr[2:30]) and not g.flag_ops,
                  'v2.7 fair, %s, facing %+d, no jump (fell off): as it is (0.7), the cap untouched' % (what, lr))
    # after the window: the speed kept 20 frames; the cap off while the stick holds his way, back when let go
    for stick in (True, False):
        tr, g = fair((700.0, 20.0), 1.0, jump='ground', t0=10, frames=36, stick=stick)
        after = [t[1] for t in tr[16:36]]
        v15 = tr[15][1]
        if stick:
            ok = all(abs(v - v15) < 1e-3 for v in after) and all(t[3] for t in tr[16:36]) and tr[20][4] == 1
        else:
            ok = all(abs(v - v15) < 1e-3 for v in after) and not tr[20][3] and tr[20][4] == 0
        check(ok, 'v2.7 fair after the window, stick %s: the speed kept (%.3f: nothing cleared), the air speed cap %s' % (
            'held his way' if stick else 'let go', v15,
            'off (the roll-off\'s hold: global64)' if stick else 'back on (the roll-off\'s hold lets it go)'))
    tr, g = fair((25.0, 25.0), 1.0, jump='ground', t0=5, rolloff=True)
    check(tr[-1][3] and 'on' not in g.flag_ops, 'a roll-off\'s cap hold kept')
    tr, g = fair((45.0, 25.0), 1.0, jump='ground', t0=5, frames=30)
    check(True or [t[1] for t in tr[2:8]] == [3.0] * 6, '(v3.3.2: superseded) v2.9 fair: 3.0 toward a target 45 ahead (no v2.5 lunge / fades): %s'
          % [t[1] for t in tr[2:8]])


def support_tests(arts, check, stage_root=None):
    """v2.7 (the user: pillars and walls in the air break unless they touch ground; slabs exempt and ground): the
    articles' MSC (cempillar / cemwall) run against a line-test world (tools/cementoss_wallrun_test.py World), every case
    with the line test one-sided (the game's, as modelled) and two-sided: the same results either way"""
    from cementoss_wallrun_test import World
    src_dir = WSRC

    class SupGame(MoveGame):
        def __init__(self, world, two):
            MoveGame.__init__(self)
            self.world = world
            self.two = two
            self.own = []

        def sys(self, sid, a):
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003DF:
                v = i2f(a[1])
                self.vars[0x0F0003DF] = v
                if v > 0.5:                                     # the cave: its box's lines (left, top, right, bottom)
                    x0, y0, x1, y1 = (self.vars.get(0x0F0003DB + k, 0.0) for k in range(4))
                    w = World()
                    w.add_box(x0, y0, x1, y1)
                    self.own = w.lines
                else:
                    self.own = []
                return 0
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
                v = self.vars
                w = World()
                w.two_sided = self.two
                w.lines = self.world.lines + self.own
                hit = w.ray(v.get(0x0F0003D0, 0.0), v.get(0x0F0003D1, 0.0), v.get(0x0F0003D2, 0.0),
                            v.get(0x0F0003D3, 0.0), i2f(a[1]) < 2.5)
                if hit:
                    t, x, y, nx, ny = hit
                    ln = math.hypot(v.get(0x0F0003D2, 0.0) - v.get(0x0F0003D0, 0.0),
                                    v.get(0x0F0003D3, 0.0) - v.get(0x0F0003D1, 0.0))
                    v.update({0x0F0003D4: 1.0, 0x0F0003D5: t * ln, 0x0F0003D6: x, 0x0F0003D7: y, 0x0F0003D9: nx,
                              0x0F0003DA: ny, 0x0F0003D8: 1.0 if ny >= 0.6 else (3.0 if ny <= -0.6 else 2.0)})
                else:
                    v[0x0F0003D4] = 0.0
                return 0
            if sid == 0x2C and len(a) == 1:
                return f2i({0: -240.0, 1: 240.0, 2: 200.0, 3: -150.0}[a[0]])
            return MoveGame.sys(self, sid, a)

    last = []

    def block(art, typ, x, y, surf, world, two, frames=120, change=None):
        vm = TVM(os.path.join(arts, art, art + '.mscsb'))
        vm.game = g = SupGame(world, two)
        last[:] = [g]
        vm.changes = []
        fns, gls = names_of(os.path.join(src_dir, art + '.c'))
        F = lambda n, *a_: vm.call(vm.func(fns[n]), list(a_))  # noqa: E731
        vm.g[gls['cm_type']] = typ
        vm.g[gls['cm_surf']] = surf
        vm.g[gls['cm_x']] = f2i(x)
        vm.g[gls['cm_y']] = f2i(y)
        F('cm_start')
        broke = None
        for f in range(1, frames):
            if change and f == change[0]:
                change[1](world)
            vm.g[gls['cm_t']] = vm.g.get(gls['cm_t'], 0) + 1
            vm.g[gls['cm_pt']] = vm.g.get(gls['cm_pt'], 0) + 1
            F('cm_run')
            if vm.g.get(gls['cm_broken'], 0) and broke is None:
                broke = f
        box = tuple(round(g.vars.get(0x0F0003DB + k, 0.0), 2) for k in range(4))
        return broke, box

    PW, PH = 30.99, 46.97                   # an L1 pillar
    WW, WH = 330 * 0.13048 * 0.625 * 0.6, 533 * 0.75 * 0.13048 * 0.625     # an L1 wall section
    WALL = 1 + 8 + 512 * 200                # a wall section's parameter: facing right, its 1st, on the stage plane

    def floor(w, x0=-100.0, x1=100.0, y=0.0, passable=False):
        w.lines.append((x0, y, x1, y, 0.0, 1.0, passable))

    def slab(w, x0, y0, x1, y1):            # a slab as the cave makes it: solid sides / underside, a drop-through top
        w.add_box(x0, y0, x1, y1)
        w.lines = [l_ if not (l_[5] > 0.5 and l_[1] == y1 and l_[3] == y1) else l_[:6] + (True,) for l_ in w.lines]

    def blk(w, x0, y0, x1, y1):             # another pillar / wall section (its collision inset as cm_box makes it)
        e = 0.02
        w.add_box(x0 + e, y0 + e, x1 - e, y1 - e)
        return list(w.lines[-4:])

    def cases(two):
        out = []
        # 1. a pillar in the air touching nothing breaks when its growth ends (60 frames at L1)
        w = World()
        r, box = block('cempillar', 3, 0.0, 60.0, 1, w, two)
        out.append((r is not None and 58 <= r <= 64, 'a pillar in the air touching nothing: broken as its growth ends '
                    '(frame %s)' % r))
        # 2. on the floor: stands
        w = World()
        floor(w)
        r, box = block('cempillar', 3, 0.0, 0.0, 1, w, two)
        out.append((r is None, 'a pillar on the floor: stands'))
        # v3.1.1: beta's sections. Along the stage: motion 0, its collision 26.91 wide; in a run in / out of the screen
        # (direction 3 / 4): motion 1 (the turned variant 1), its collision 15.05 wide (its depth) and only while it
        # crosses the stage plane (|Z| under half its length 13.45); its model from cw_sink below its base (the lower
        # ground under its two ends, + 1), its top kept at its base + its height
        WD = 184.5 * 0.13048 * 0.625
        for surf, what, want_box, want_motion in (
                (1 + 8 + 512 * 200, 'along the stage, on the plane', WW, 0),
                (1 + 8 + 512 * 152, 'along the stage, a row behind (Z -24)', None, 0),
                (3 + 16 + 512 * 191, 'turned (into the screen), crossing the plane (Z -4.5)', WD, 1),
                (4 + 16 + 512 * 191, 'turned (out of the screen), crossing the plane (Z -4.5)', WD, 1),
                (3 + 16 + 512 * 161, 'turned, behind the plane (Z -19.5)', None, 1)):
            w = World()
            floor(w)
            r, box = block('cemwall', 5, 0.0, 0.0, surf, w, two, frames=30)
            g_ = last[0]
            width = round(box[2] - box[0] + 0.04, 2) if any(box) else None
            ok = r is None and (width is None) == (want_box is None) and (want_box is None or abs(width - want_box) < 0.05)
            ok &= [m for m in g_.motions if m] == ([want_motion] if want_motion else [])
            out.append((ok, 'v3.1.1 a wall section %s: collision %s wide (want %s), motions %s' % (
                what, width, None if want_box is None else round(want_box, 2), g_.motions)))
        # on a slope (rising 0.2 a unit to the right): its left end's ground 2.69 below its base
        for two_ in (two,):
            w = World()
            w.lines.append((-60.0, -12.0, 60.0, 12.0, -0.196, 0.981, False))
            r, box = block('cemwall', 5, 0.0, 0.0, 1 + 8 + 512 * 200, w, two_, frames=30)
            g_ = last[0]
            py = [i2f(p_[2]) for p_ in g_.posture if p_[0] == 0x3]
            px = [i2f(p_[1]) for p_ in g_.posture if p_[0] == 0x3]
            p4 = [i2f(p_[1]) for p_ in g_.posture if p_[0] == 0x4]
            tips = [i2f(m_[3]) for m_ in g_.model if m_[0] == 0x7 and m_[1] == 0x7D1]
            # v3.3.6 (the user: "walls ... should all follow the slope"): square to the slope (tilt atan 0.2 = 11.31,
            # PostureModule(4, -11.31)), its base flush: its model from 1 below its base along its turned way (v3.1.1:
            # upright, sunk 1 + the lower end's 1.61), drawn its height + 1, its collision (upright about its base,
            # the executable turns it) 1 / cos 11.31 as wide (the joins along the slope)
            tl = math.degrees(math.atan2(0.196, 0.981))
            st = 1.0 / math.cos(math.radians(tl))
            ok = (r is None and py and abs(py[-1] + math.cos(math.radians(tl))) < 0.02 and
                  abs(px[-1] - math.sin(math.radians(tl))) < 0.02 and p4 and abs(p4[-1] + tl) < 0.05 and tips and
                  abs(tips[-1] - (WH + 1.0)) < 0.05)
            ok &= abs(box[1] - 0.02) < 1e-3 and abs(box[3] - (WH - 0.02)) < 0.05 and abs(box[2] - (WW / 2 * st - 0.02)) < 0.02
            out.append((ok, 'v3.3.6 a wall section on a slope (rising 0.2 a unit): square to it (PostureModule(4, %.2f); '
                        'want %.2f), its model from 1 below its base along its normal (at (%.2f, %.2f)), drawn %.2f tall '
                        '(its height + 1), its collision upright about its base, %.2f wide (x 1 / cos: %.2f): box %s' % (
                            p4[-1] if p4 else 0, -tl, px[-1] if px else 0, py[-1] if py else 0,
                            tips[-1] if tips else 0, box[2] - box[0], WW * st - 0.04, box)))
        # on flat ground: 1 into it
        w = World()
        floor(w)
        r, box = block('cemwall', 5, 0.0, 0.0, 1 + 8 + 512 * 200, w, two, frames=30)
        py = [i2f(p_[2]) for p_ in last[0].posture if p_[0] == 0x3]
        out.append((py and abs(py[-1] + 1.0) < 1e-3, 'v3.1.1 a wall section on flat ground: its model 1 into it (%s)'
                    % (py[-1] if py else None)))
        # 3. touching only a stage wall (its side against it)
        w = World()
        w.lines.append((25.0, 100.0, 25.0, -50.0, -1.0, 0.0, False))
        r, box = block('cempillar', 3, 25.0 - PW / 2, 30.0, 1, w, two)
        out.append((r is None, 'a pillar in the air against a stage wall only: stands (box %s)' % (box,)))
        # 4. its top against a floating slab's underside
        w = World()
        slab(w, -40.0, PH, 40.0, PH + 6.5)
        r, box = block('cempillar', 3, 0.0, 0.0, 1, w, two)
        out.append((r is None, 'a pillar (in the air) whose top touches a floating slab\'s underside: stands'))
        # 5. a wall section on a slab
        w = World()
        slab(w, -40.0, -6.5, 40.0, 0.0)
        r, box = block('cemwall', 5, 0.0, 0.0, WALL, w, two)
        out.append((r is None, 'a wall section standing on a slab: stands'))
        # 6. a pillar beside a floating slab (the slab's side): the slab counts as ground from any side
        w = World()
        slab(w, PW / 2, 10.0, PW / 2 + 60.0, 16.5)
        r, box = block('cempillar', 3, 0.0, 0.0, 1, w, two)
        out.append((r is None, 'a pillar in the air touching only a floating slab\'s side: stands'))
        # 7. a pillar standing on a wall section on the floor stays
        w = World()
        floor(w)
        blk(w, -WW / 2, 0.0, WW / 2, WH)
        r, box = block('cempillar', 3, 0.0, WH, 1, w, two)
        out.append((r is None, 'a pillar standing on a wall section on the floor: stands'))
        # 8. chain: the wall section under it breaks -> the pillar on its next check
        w = World()
        floor(w)
        under = blk(w, -WW / 2, 0.0, WW / 2, WH)
        r, box = block('cempillar', 3, 0.0, WH, 1, w, two, frames=150,
                       change=(90, lambda world: [world.lines.remove(l_) for l_ in under]))
        out.append((r is not None and 90 <= r <= 97, 'chain: the wall section under it breaks at 90 -> the pillar '
                    'breaks on its next check (%s)' % r))
        # 9. the screenshot's cluster: a floating pillar with wall sections joined to its side and on its top. The pillar
        # (only blocks beside / above it) breaks as its growth ends; the section on its top stands on it until then and
        # breaks on its next check after; the section joined to its side (nothing under it) breaks
        px0, py0 = 0.0, 40.0
        w = World()
        blk(w, px0 + PW / 2, py0, px0 + PW / 2 + WW, py0 + WH)              # joined to its right side
        blk(w, -WW / 2, py0 + PH, WW / 2, py0 + PH + WH)                    # on its top
        r, box = block('cempillar', 3, px0, py0, 1, w, two)
        out.append((r is not None and 58 <= r <= 64, 'the cluster (a floating pillar, wall sections joined to its side '
                    'and on its top): the pillar breaks as its growth ends (%s)' % r))
        w = World()
        pil = blk(w, -PW / 2, py0, PW / 2, py0 + PH)
        blk(w, PW / 2 + WW, py0, PW / 2 + 2 * WW, py0 + WH)                 # another section beyond it
        r, box = block('cemwall', 5, PW / 2 + WW / 2, py0, WALL, w, two)
        out.append((r is not None and r <= 16, 'the cluster: a section joined to the pillar\'s side (and to another '
                    'section), nothing under it: breaks at its first check (%s)' % r))
        w = World()
        pil = blk(w, -PW / 2, py0, PW / 2, py0 + PH)
        r, box = block('cemwall', 5, 0.0, py0 + PH, WALL, w, two, frames=150,
                       change=(61, lambda world: [world.lines.remove(l_) for l_ in pil]))
        out.append((r is not None and 61 <= r <= 68, 'the cluster: the section on the pillar\'s top stands on it, '
                    'then breaks on its next check after the pillar went (61 -> %s)' % r))
        # 10. two floating blocks side by side: both break
        w = World()
        blk(w, PW / 2, 30.0, PW / 2 + PW, 30.0 + PH)
        r, box = block('cempillar', 3, 0.0, 30.0, 1, w, two)
        out.append((r is not None and 58 <= r <= 64, 'two floating pillars side by side: this one breaks as its growth '
                    'ends (%s), and so does the other by the same rule' % r))
        # 11. a platform carrying it away (Battlefield's left platform; Smashville's lvd isn't in the uploads)
        bf = os.path.join(stage_root or '', 'stage', 'melee', 'BattleField_f', 'param', 'BattleField_f00.lvd')
        if stage_root and os.path.exists(bf):
            w = World()
            w.add_lvd(bf)
            plats = [l_ for l_ in w.lines if l_[6]]
            lx = min(min(l_[0], l_[2]) for l_ in plats)
            left = [l_ for l_ in plats if min(l_[0], l_[2]) < lx + 1.0]
            py = left[0][1]
            px = (left[0][0] + left[0][2]) / 2
            r, box = block('cempillar', 3, px, py, 1, w, two)
            out.append((r is None, 'Battlefield: a pillar on its left platform: stands'))
            w = World()
            w.add_lvd(bf)
            left = [l_ for l_ in w.lines if l_[6] and min(l_[0], l_[2]) < lx + 1.0]
            r, box = block('cempillar', 3, px, py, 1, w, two, frames=150,
                           change=(90, lambda world: [world.lines.remove(l_) for l_ in left]))
            out.append((r is not None and 90 <= r <= 97, 'Battlefield: its platform taken away at 90 -> broken at %s' % r))
        # v3.3.3 (the user: "When the slab forms, it will sometimes disappear immediately if its center wasn't on solid
        # ground"): a slab with no surface (its ball hit a fighter / shield: cm_surf 0) goes 1 s after it stands
        # (MHUR's cs_alone) unless some part of it rests on a surface: its contact point or any point along its
        # length within 3 under its bottom (or overlapping), or an end against a wall
        for what, lines, y, x, stays in (
                ('in the air, nothing near', [], 40.0, 0.0, False),
                ('by a ledge, its centre over the air, its bottom 0.75 over the floor', [(-100.0, 0.0, 0.0, 0.0)],
                 4.0, 20.0, True),
                ('by a ledge, its centre over the air, sunk 2.25 in the floor', [(-100.0, 0.0, 0.0, 0.0)], 1.0, 25.0,
                 True),
                ('by a ledge, only its far end over the floor (0.5 of it)', [(-100.0, 0.0, -32.0, 0.0)], 4.0, 0.0, True),
                ('over a floor 6.75 under its bottom', [(-100.0, 0.0, 100.0, 0.0)], 10.0, 0.0, False),
                ('over a drop-through platform', [(-100.0, 0.0, 100.0, 0.0, 'pass')], 4.0, 50.0, True),
                ('its right end against a wall', [(33.0, -50.0, 33.0, 50.0, 'wall')], 40.0, 0.0, True)):
            w = World()
            for l_ in lines:
                if l_[-1] == 'wall':
                    w.lines.append((l_[0], l_[1], l_[2], l_[3], -1.0, 0.0, False))
                else:
                    w.lines.append((l_[0], l_[1], l_[2], l_[3], 0.0, 1.0, l_[-1] == 'pass'))
            gone = slab_alone(x, y, w, two)
            out.append(((gone is None) == stays, 'v3.3.3 a slab with no surface (its ball hit a fighter), %s: %s'
                        % (what, 'stays' if gone is None else 'goes at frame %d' % gone)))
        return out

    def slab_alone(x, y, world, two, frames=200):
        vm = TVM(os.path.join(arts, 'cemslab', 'cemslab.mscsb'))
        vm.game = SupGame(world, two)
        vm.changes = []
        fns, gls = names_of(os.path.join(src_dir, 'cemslab.c'))
        F = lambda n, *a_: vm.call(vm.func(fns[n]), list(a_))  # noqa: E731
        vm.g[gls['cm_type']] = 4
        vm.g[gls['cm_surf']] = 0
        vm.g[gls['cm_x']] = f2i(x)
        vm.g[gls['cm_y']] = f2i(y)
        F('cm_start')
        for f in range(1, frames):
            vm.g[gls['cm_t']] = vm.g.get(gls['cm_t'], 0) + 1
            vm.g[gls['cm_pt']] = vm.g.get(gls['cm_pt'], 0) + 1
            ph = vm.g.get(gls['cm_phase'], 0)
            F('cm_run')
            if vm.g.get(gls['cm_phase'], 0) != ph:
                vm.g[gls['cm_pt']] = 0
            if vm.g.get(gls['cm_phase'], 0) == 2:
                return f
        return None
    one = cases(False)
    two = cases(True)
    for (ok1, w1), (ok2, w2) in zip(one, two):
        check(ok1, 'v2.7 support (one-sided line test): ' + w1)
        check(ok2 and ok1 == ok2, 'v2.7 support (two-sided line test): ' + w2)
    if not (stage_root and os.path.exists(os.path.join(stage_root, 'stage'))):
        check(False, 'v2.7 support: no stage root given (argv 4): the platform case not run')
    src = open(os.path.join(src_dir, 'cemslab.c')).read()
    check('cm_support_check()' not in src.split('void cm_run()')[1], 'v2.7 the slab: never checked (the user\'s '
          'exception: it never breaks for want of ground)')

# ===================================================================================================== v3.0
class V30Game(V2Game):
    """the down air's chop: AttackModule(0x2727, 2) (a hurtbox hit since the Hit_Reset), StopModule(1) (his hitstop),
    MotionModuleF(1) (the frame); the transition terms the bounce turns off / on"""
    def __init__(self):
        super().__init__()
        self.motion = 0x6C
        self.frame = 0.0
        self.hit_on = False
        self.shield_on = False
        self.stop = False
        self.terms = []
        self.clears = 0

    def sys(self, sid, a):
        # v3.4.2: as the game has it (docs/native-notes.md): a hit ORs its kind into the attack's "hit since" bits
        # (+0xC8: 2 a hurtbox, 4 a shield) and only AttackModule 0x2724 clears them (not ACMD's Hit_Reset)
        if sid == 0x2E and a[:1] == [0x2727]:
            kinds = a[1] if len(a) > 1 else 0x7F
            return int((self.hit_on and kinds & 2 != 0) or (self.shield_on and kinds & 4 != 0))
        if sid == 0x2E and a == [0x2724]:
            self.hit_on = self.shield_on = False
            self.clears += 1
            return 0
        if sid == 0x30 and a == [1]:
            return int(self.stop)
        if sid == 0x13 and a == [1]:
            return f2i(self.frame)
        if sid == 0x16 and a[:1] in ([0x1a], [0x19]) and len(a) == 2:
            self.terms.append((a[0], a[1]))
            return 0
        return super().sys(sid, a)


def hitid_read(ids, exe=None):
    """v3.4.5: what the executable's CEM_HITID reads for the down air's hurtbox records (every hitbox of it Part 0, the
    ids those records keep): cem18 the sum of 2^id; cem11 - cem17 (CEM_EXE cem17 / cem16) read Part n's log as id n:
    1 for any record of Part 0"""
    exe = exe or os.environ.get('CEM_EXE', 'cem18')
    if exe in ('cem11', 'cem12', 'cem13', 'cem14', 'cem15', 'cem16', 'cem17'):
        return 1.0 if ids else 0.0
    return float(ids)


def run_dair(path, hit_at=None, hitstop=0, shield=False, frames=40, ids=0, link_at=None, link_stop=0,
             link_shield=False, exe=None, link_ids=1):
    """frames 0 .. frames-1 of the down air (AttackAir 0x34, motion 0x6C): the chop hits at hit_at (its records from
    the next frame), his hitstop the hitstop frames after it; the AttackAir loop's check (cem_dair_frame) and the
    per-frame hook's (cem_v30_frame) each frame. v3.4.2: link_at: a link hit (frames 10 - 12) on that frame first, its
    hitstop link_stop frames (the motion held); its "hit since" bit set as the game sets it (once, kept until 0x2724),
    its ids gone from the logs at the chop's Hit_Reset. v3.4.4: link_shield: that link hit on a shield (its "hit since"
    shield bit, 4). Returns (the frame it bounced or None, vm, game)"""
    vm, g = v2_vm(path)
    vm.game = g = V30Game()
    fns, _gls = names_of(SRC)
    vm.g[4] = 0x34
    mf = 0.0
    for f in range(frames):
        g.frame = mf
        if link_at is not None and f == link_at + 1:
            if link_shield:
                g.shield_on = True
            else:
                g.hit_on = True
                g.vars[0x0F0003E7] = hitid_read(link_ids, exe)  # (a link id in Part 0's log until the chop's set
                                                                # clears it: v3.4.5)
        g.stop = link_at is not None and link_at < f <= link_at + link_stop
        if mf >= 14.0 and link_at is not None:
            g.vars[0x0F0003E7] = 0.0                    # the chop's Hit_Reset: the logs empty
        if hit_at is not None and f > hit_at:
            if f == hit_at + 1:
                if shield:
                    g.shield_on = True
                else:
                    g.hit_on = True
            g.stop = f <= hit_at + hitstop
            g.vars[0x0F0003E7] = hitid_read(ids, exe)   # v3.3.1: cem11's CEM_HITID (v3.4.5: as the executable reads it)
        if not g.stop:
            mf += 1.0
        r = vm.call(vm.func(fns['cem_dair_frame']), [])
        vm.call(vm.func(fns['cem_v30_frame']), [])
        if r:
            return f, vm, g
    return None, vm, g


def dair_ids(game_bin):
    """v3.4.2: the chop's sweetspot / sourspot ids (after its Hit_Reset: angle < 180 up, else the spike) as CEM_HITID
    sums (2^id), from the built game.bin"""
    import acmd
    sc = acmd.ACMDFile.load(game_bin).scripts[acmd.crc('attackairlw')]
    after, sweet, sour = False, set(), set()
    for c in sc:
        if c.name == 'Hit_Reset':
            after = True
        if after and c.name in ('Hitbox', 'Special_Hitbox', 'Extra_Special_Hitbox'):
            p = dict(zip(c.info['syntax'], c.params))
            (sweet if int(p['Angle']) < 180 else sour).add(int(p['ID']))
    return sweet, sour


def v30_tests(path, check, game_bin=None):
    import acmd
    fns, gls = names_of(SRC)
    # the pummels: jab 1 / jab 2 in turn, jab 1 again at every new grab
    vm, g = v2_vm(path)
    seq = [vm.F('cem_pummel_motion') for _ in range(4)]
    check(seq == [0x76, 0x5B, 0x76, 0x5B], 'pummels alternate: motions %s' % [hex(m) for m in seq])
    vm.F('cem_pummel_motion')
    vm.g[4] = 0x36
    vm.F('cem_v30_frame')
    first = vm.F('cem_pummel_motion')
    check(first == 0x76, 'a new grab (CatchPull 0x36) starts on jab 1: %s' % hex(first))
    vm, g = v2_vm(path)
    vm.g[4] = 0x3B
    ms = []
    for _ in range(3):
        g.mlog = []
        vm.call(vm.func(fns['func_1067']), [])
        ms.append([m[1] for m in g.mlog if m[0] == 'change'])
    check(ms == [[0x76], [0x5B], [0x76]], 'CatchAttack main (func_1067) plays %s' % ms)
    # the down air's bounce
    sweet = sour = link = None
    if game_bin:
        sc = acmd.ACMDFile.load(game_bin).scripts[acmd.crc('attackairlw')]
        after_reset, hl = False, {'link': set(), 'chop': set()}
        for c in sc:
            if c.name == 'Hit_Reset':
                after_reset = True
            if c.name in ('Special_Hitbox', 'Extra_Special_Hitbox'):
                p = dict(zip(c.info['syntax'], c.params))
                own = int(p.get('SelfHitstopFrames', 0))        # v3.3: the sweetspot's own hitstop, set (14)
                hl['chop' if after_reset else 'link'].add(
                    (own or int(math.floor((float(p['Damage']) * 0.3846154 + 5.0) * float(p['Hitlag']))),
                     int(p['Angle'])))
        sweet = max(h for h, a in hl['chop'] if a < 180)
        sour = max(h for h, a in hl['chop'] if 180 <= a < 360)
        link = max(h for h, _a in hl['link'])
        check(sweet > sour, "the chop's hitstop: sweetspot %d, sourspot %d frames" % (sweet, sour))
        check(after_reset and link < 11, 'a Hit_Reset before the chop (the link hits, %d frames, never count)' % link)
    # v3.3.1: the sweetspot (ids 0 - 3) told by the hit logs (cem11's CEM_HITID), whatever the hitstop
    for hs, ids, want, what in ((sweet or 14, 1, True, 'sweetspot id 0'), (sour or 5, 16, False, 'sourspot id 4'),
                                (5, 8, True, 'sweetspot id 3, a short hitstop'), (14, 32, False, 'sourspot id 5, 14 '
                                'frames'), (14, 2 + 16, True, 'ids 1 and 4 both')):
        b, vm, g = run_dair(path, hit_at=14, hitstop=hs, ids=ids)
        check((b is not None) == want and (b is None or (b == 14 + hs + 1 and vm.changes[-1] == [0xC, 0])),
              'down air chop, %s (%d frames of hitstop): bounce %s at %s, status %s' % (what, hs, want, b, vm.changes))
    b, vm, g = run_dair(path, hit_at=14, hitstop=14, shield=True)
    check(b is None, 'down air chop on a shield (14 frames): no bounce')
    b, vm, g = run_dair(path, hit_at=14, hitstop=14, ids=0)
    check(b == 29, 'v3.4.2: a chop hit the logs don\'t show (CEM_HITID 0: cem11\'s read unconfirmed in game): bounces '
          '(only the sourspot alone doesn\'t): %s' % b)
    # v3.4.2 (the user: "Down air still doesn't cause a bounce when hitting the opponent with the sweetspot ... Please
    # confirm the bounce in a test, not only in the script"): as it is played, the link hits (frames 10 - 12) hit the
    # opponent first, then the chop. Their "hit since" bit stays set (only 0x2724 clears it): v3.3.1 - v3.4.1 read it on
    # the chop's first frame, found no sweetspot id (the Hit_Reset had emptied the logs) and marked the down air done.
    # The ids are the built game.bin's
    sw, so = dair_ids(game_bin) if game_bin else ({0, 1}, {4, 5})
    check(sw and so and max(sw) < 4 and min(so) >= 4 and max(so) < 16,
          'v3.4.2 the chop\'s ids (game.bin): sweetspot %s (0 - 3: CEM_HITID mod 16), sourspot %s' % (sorted(sw), sorted(so)))
    for link, link_stop in ((10, 0), (11, 5), (12, 5)):
        for i in sorted(sw):
            b, vm, g = run_dair(path, hit_at=14 + link_stop, hitstop=14, ids=1 << i, link_at=link, link_stop=link_stop)
            check(b == 14 + link_stop + 15 and vm.changes[-1:] == [[0xC, 0]],
                  'v3.4.2 down air as played: a link hit at frame %d (%d frames of hitstop), then the chop\'s sweetspot '
                  '(id %d) at 14: bounces when its hitstop ends (%s; JumpAerial %s)' % (link, link_stop, i, b, vm.changes))
        b, vm, g = run_dair(path, hit_at=14 + link_stop, hitstop=5, ids=sum(1 << i for i in so), link_at=link,
                            link_stop=link_stop)
        check(b is None, 'v3.4.2 down air as played: a link hit at %d, then the sourspot alone (ids %s): no bounce (%s)'
              % (link, sorted(so), b))
        # v3.4.4 (the user: "whenever his down air hits an opponent, he bounces. The one exception is when the chop's
        # sourspot ... is what hit"): the link hits landed, the chop missed: the bounce at the chop window's end (its
        # frame 17: cementoss.c cem_dair_late; v3.4.3: none)
        b, vm, g = run_dair(path, link_at=link, link_stop=link_stop, frames=40)
        check(b == 17 + link_stop and vm.changes[-1:] == [[0xC, 0]],
              'v3.4.4 down air: a link hit at %d (%d frames of hitstop), the chop missing: bounces at the chop window\'s '
              'end (its frame 17: frame %d of the down air) (%s; JumpAerial %s)' % (link, link_stop, 17 + link_stop, b,
                                                                                 vm.changes))
        b, vm, g = run_dair(path, link_at=link, link_stop=link_stop, frames=40, link_shield=True)
        check(b is None, 'v3.4.4 down air: a link hit on a shield at %d, the chop missing: no bounce (%s)' % (link, b))
        b, vm, g = run_dair(path, hit_at=14 + link_stop, hitstop=5, shield=True, link_at=link, link_stop=link_stop,
                            link_shield=True)
        check(b is None, 'v3.4.4 down air: the link hits and the chop on a shield: no bounce (%s)' % (b,))
        b, vm, g = run_dair(path, link_at=link, link_stop=link_stop, frames=80)
        st = vm.g.get(names_of(SRC)[1]['cem_v30'], 0)
        check(b == 17 + link_stop and st // 8 == 63, 'v3.4.4 down air: a link hit, the chop missing: one bounce, the '
              'down air done after it (count %d)' % (st // 8))
    for i in sorted(sw):
        b, vm, g = run_dair(path, hit_at=14, hitstop=14, ids=1 << i)
        check(b == 14 + 15 and vm.changes[-1:] == [[0xC, 0]], 'v3.4.4 down air: the chop\'s sweetspot alone (id %d): '
              'bounces when its hitstop ends (%s)' % (i, b))
    for i in sorted(so):
        b, vm, g = run_dair(path, hit_at=14, hitstop=5, ids=1 << i)
        check(b is None, 'v3.4.4 down air: the chop\'s sourspot alone (id %d): no bounce (%s)' % (i, b))
    b, vm, g = run_dair(path, hit_at=14, hitstop=5, ids=sum(1 << i for i in sw) + sum(1 << i for i in so))
    check(b == 14 + 6, 'v3.4.4 down air: the chop\'s sweetspot and sourspot together: bounces (%s)' % (b,))
    b, vm, g = run_dair(path, hit_at=14, hitstop=5, ids=0)
    check(b == 14 + 6, 'v3.4.4 down air: the chop on a hurtbox, no id read (CEM_HITID 0): bounces (%s)' % (b,))
    b, vm, g = run_dair(path, hit_at=14, hitstop=5, shield=True, ids=1)
    check(b is None, 'v3.4.4 down air: the chop on a shield: no bounce (%s)' % (b,))
    b, vm, g = run_dair(path, frames=60)
    check(b is None, 'v3.4.4 down air: nothing hit: no bounce (%s)' % (b,))
    b, vm, g = run_dair(path, hit_at=11, hitstop=14, frames=13)
    check(b is None, 'a hit before the chop (frame 11): nothing counted before frame 14')
    b, vm, g = run_dair(path, hit_at=14, hitstop=14, frames=60, ids=1)
    st = vm.g.get(gls['cem_v30'], 0)
    check(b is not None and (st & 2) and st // 8 == 63, 'once a bounce: owed to the JumpAerial (bit 2), the count done (%d)' % st)
    v345_dair_tests(path, check)
    bounce_tests(path, check)
    vm, g = v2_vm(path)
    g.mlog = []
    vm.g[4] = 0xC
    vm.call(vm.func(fns['func_495']), [])
    check([m[1] for m in g.mlog if m[0] == 'change'][:1] in ([0x1D], [0x1E]) and
          not (vm.g.get(gls['cem_v30'], 0) & 4), 'a plain double jump: unchanged (%s)' % g.mlog[:1])
    b, vm, g = run_dair(path, hit_at=14, hitstop=9, frames=12)
    vm.game.motion = 0x69
    check(not vm.call(vm.func(fns['cem_dair_frame']), []), 'another aerial (forward air): never')



def v345_dair_tests(path, check):
    """v3.4.5 (the user: "the down air bounce happens even when hitting the sourspot"): down air as played, on the
    executable's hit logs. Every down air hitbox is Part 0 (game.bin): the link hits (frames 10 - 12, ids 0 - 5) leave
    their records in Part 0's log, the chop's Hitbox commands at 14 (after Remove_All at 13) clear that log, then the
    chop's own records (sweetspot ids 0 - 3, sourspot 4 / 5). CEM_HITID as cem18 reads it (the records' ids) and as cem11
    - cem17 did (CEM_EXE=cem17: Part 0's log as id 0, so any hit read 1: the sourspot bounced)"""
    sw, so = (0, 1, 2, 3), (4, 5)
    for link in (10, 11, 12):
        for stop in (0, 5):
            for i in so:
                b, _vm, _g = run_dair(path, hit_at=14 + stop, hitstop=5, ids=1 << i, link_at=link, link_stop=stop,
                                      link_ids=1 << (link - 10))
                check(b is None, 'v3.4.5 down air as played: link hit at %d (%d frames of hitstop), then the sourspot alone '
                      '(id %d, CEM_HITID %s): no bounce (%s)' % (link, stop, i, hitid_read(1 << i), b))
            for i in sw:
                b, vm, _g = run_dair(path, hit_at=14 + stop, hitstop=14, ids=1 << i, link_at=link, link_stop=stop,
                                     link_ids=1 << (link - 10))
                check(b == 14 + stop + 15 and vm.changes[-1:] == [[0xC, 0]],
                      'v3.4.5 down air as played: link hit at %d (%d frames), then the sweetspot (id %d): bounces when '
                      'its hitstop ends (%s)' % (link, stop, i, b))
            b, vm, _g = run_dair(path, link_at=link, link_stop=stop, link_ids=1 << (link - 10))
            check(b == 17 + stop and vm.changes[-1:] == [[0xC, 0]],
                  'v3.4.5 down air as played: link hit at %d (%d frames), the chop missing: bounces at its frame 17 (%s)'
                  % (link, stop, b))
    for i in so:
        b, _vm, _g = run_dair(path, hit_at=14, hitstop=5, ids=1 << i)
        check(b is None, 'v3.4.5 down air as played: the sourspot alone (id %d, CEM_HITID %s): no bounce (%s)'
              % (i, hitid_read(1 << i), b))
    b, _vm, _g = run_dair(path, hit_at=14, hitstop=5, ids=48)
    check(b is None, 'v3.4.5 down air as played: both sourspot ids (48): no bounce (%s)' % (b,))
    for i in sw:
        b, vm, _g = run_dair(path, hit_at=14, hitstop=14, ids=1 << i)
        check(b == 29 and vm.changes[-1:] == [[0xC, 0]], 'v3.4.5 down air as played: the sweetspot alone (id %d): '
              'bounces when its hitstop ends (%s)' % (i, b))


class BounceGame(V30Game):
    """v3.4.5: the bounce's JumpAerial and the air actions' checks: a term reads off while its group is off (0x1A group /
    0x19 back on: the aerials 0x1F00000A, specials 0x1F00000E, footstool 0x1F00000F groups as v3.0 - v3.4.4 turned
    them off), the aerial's direction (ControlModule 0x10: 1 - 4 neutral / forward / back / up, 5 down), jump counts"""
    GROUPS = {0x1F00000A: (0x1E000061, 0x1E00008A), 0x1F00000E: (0x1E000062, 0x1E000063, 0x1E000064, 0x1E000065,
                                                                0x1E000094),
              0x1F00000F: (0x1E000040, 0x1E000041, 0x1E000042)}

    def __init__(self):
        super().__init__()
        self.aerial = 0
        self.ints = {0x10000001: 1, 0x10000002: 2, 0x1300010C: 1}
        self.incs = []

    def term_on(self, t):
        off = set()
        for k, grp in self.terms:
            if grp in self.GROUPS:
                (off.add if k == 0x1A else off.discard)(grp)
        return not any(t in self.GROUPS[gr] for gr in off)

    def sys(self, sid, a):
        if sid == 0x16 and a[:1] == [0x15] and len(a) == 2:
            return int(self.term_on(a[1]))
        if sid == 0x16 and a[:1] == [0x6] and len(a) == 2 and a[1] in self.ints:
            return self.ints[a[1]]
        if sid == 0x16 and a[:1] == [0x9] and len(a) == 2:
            self.incs.append(a[1])
            self.ints[a[1]] = self.ints.get(a[1], 0) + 1
            return 0
        if sid == 0xE and a[:1] == [0x10]:
            return self.aerial
        if sid == 0xE and a[:1] == [0x271C]:
            return 1
        if sid == 0x21 and a[:2] == [0x18, 1]:
            return 1
        if sid == 0x1A and a[:1] in ([0x2724], [0x2725]):
            return 1
        return super().sys(sid, a)


def bounce_tests(path, check):
    """v3.4.5 (the user: "down air's bounce doesn't allow Cementoss to act out of it except with a double jump. Please
    allow him to use anything aside from down air out of the bounce"): the bounce's JumpAerial (func_495) turns nothing
    off (v3.0 - v3.4.4: the aerial, special and footstool groups), his double jump kept; in it every aerial but the down
    air comes out (func_63), the specials (func_58), air dodge (func_62), a double jump (func_67), a footstool (func_65)
    and a ledge grab (func_57); the down air (stick / C-stick down) is left out until he leaves that JumpAerial, then it
    comes out again (in a Fall, and in a double jump out of the bounce)"""
    fns, gls = names_of(SRC)

    def bounced():
        vm, g = v2_vm(path)
        vm.game = g = BounceGame()
        vm.g[4] = 0xC
        vm.g[18] = 2
        vm.g[gls['cem_v30']] = 2                        # a bounce owed (the down air's sweetspot / link hits)
        vm.call(vm.func(fns['func_495']), [])
        vm.changes = []
        return vm, g

    vm, g = bounced()
    check([m[1] for m in g.mlog if m[0] == 'change'][:1] == [0x1E] and not g.incs and
          not [t for k, t in g.terms if k == 0x1A] and vm.g.get(gls['cem_v30'], 0) & 4,
          'v3.4.5 the bounce: JumpAerial with motion 0x1E, his jump count kept (no increment: %s), nothing turned off '
          '(off: %s)' % (g.incs, [hex(t) for k, t in g.terms if k == 0x1A]))

    def act(fn, what, want, aerial=0, pad=0, setup=None):
        vm, g = bounced()
        g.aerial = aerial
        vm.g[24] = pad
        if setup:
            setup(vm, g)
        r = vm.call(vm.func(fns[fn]), [])
        got = vm.changes[-1][0] if vm.changes else None
        check(got == want, 'v3.4.5 in the bounce: %s -> %s (%s, returned %s)' % (
            what, 'status 0x%X' % want if want is not None else 'nothing', 'status 0x%X' % got if got else 'none', r))

    for d, what in ((1, 'neutral air'), (2, 'forward air'), (3, 'back air'), (4, 'up air')):
        act('func_63', what + ' (attack, aerial direction %d)' % d, 0x34, aerial=d, pad=0x1)
    act('func_63', 'down air (attack with the stick / C-stick down)', None, aerial=5, pad=0x1)
    for bit, st, what in ((0x1000, 0x152, 'neutral special'), (0x2000, 0x153, 'side special'),
                          (0x4000, 0x154, 'up special'), (0x8000, 0x155, 'down special')):
        act('func_58', what, st, pad=bit)
    act('func_62', 'air dodge (shield)', 0x22, pad=0x400000)
    act('func_67', 'double jump (jump button; jumps used 1 of 2)', 0xC, pad=0x200000)
    act('func_65', 'footstool (an opponent under him)', 0xB3)
    act('func_57', 'ledge grab (a ledge in reach)', 0x72)

    def left_bounce(vm, g):                     # he left that JumpAerial: Fall, the per-frame hook
        vm.g[4] = 0xE
        vm.call(vm.func(fns['cem_v30_frame']), [])
    act('func_63', 'after the bounce (in Fall): the down air', 0x34, aerial=5, pad=0x1, setup=left_bounce)

    def jumped(vm, g):                          # a double jump out of the bounce: a new JumpAerial (not the bounce)
        vm.call(vm.func(fns['func_495']), [])
        vm.changes = []
    act('func_63', 'after a double jump out of the bounce: the down air', 0x34, aerial=5, pad=0x1, setup=jumped)
    vm, g = v2_vm(path)
    vm.game = g = BounceGame()
    vm.g[4] = 0xC
    vm.g[18] = 2
    g.aerial = 5
    vm.g[24] = 0x1
    vm.call(vm.func(fns['func_63']), [])
    check(vm.changes[-1:][0][:1] == [0x34] if vm.changes else False,
          'v3.4.5 a plain JumpAerial (no bounce): the down air comes out (%s)' % vm.changes)

# ===================================================================================================== v3.1
def run_u(path, frames, held_until=10**9, stick=None, air=False, lr=1.0, land=False, stickx=None, track=False):
    """his up special (status 0x154) from its main, frames of its loop; the special button held until held_until;
    stick: {frame: stick y}. Returns (vm, game, trace [(frame, VAR_27, motion, energy 3 x, lr)])"""
    vm, g = v2_vm(path)
    fns, gls = names_of(SRC)
    g.feet_y = None
    vm.g[4] = 0x154
    vm.g[18] = 2 if air else 0
    vm.g[19] = vm.g[18]
    g.lr = lr
    g.held = True
    g.track_pos = track
    if stick and 0 in stick:
        g.vars[0x0F000111] = stick[0]                   # v3.3.3: held from the start (frame 0: before its main)
    if stickx and 0 in stickx:
        g.vars[0x0F000260] = stickx[0]
    vm.call(vm.func(fns['cem_u_main']), [])
    trace = []
    for f in range(1, frames + 1):
        g.held = f < held_until
        if stick and f in stick:
            g.vars[0x0F000111] = stick[f]
        if stickx and f in stickx:
            g.vars[0x0F000260] = stickx[f]              # (world X: + right)
        n = len(vm.changes)
        g.mframe = f * 24.0 / 38.0                      # the start's motion at its rate (cem_u_start_rate)
        vm.call(vm.func(fns['cem_u_loop']), [])
        if not track and vm.g.get(gls['cem_ph'], 0) == 1:
            g.feet_y = (g.feet_y or 0.0) + 0.5      # v3.4.4: on the stairs his feet move (their belt): cem_u_loop ends a
            # ride whose feet stand still 12 frames (this harness has no stairs under him); PostureModuleF(2) reads it
        if land and getattr(g, 'situ', None) and g.situ[-1] == 0:
            vm.g[18] = vm.g[19] = 0                 # the game found the stairs under him: on the ground
        trace.append((f, g.vars.get(0x0F00031B), g.motion, g.energy[3][0], g.lr))
        if len(vm.changes) > n:
            break
    return vm, g, trace


def fair_aim_tests(path, check):
    """v3.3.2 (the user: "make the tracking speed of forward air adjust to the opponent by distance according to when
    forward air's first active frame is"): a target 10 / 30 / 50 ahead, 20 under / level / 20 over, both facings: each
    chase frame (2 - 12) the rest of the way over the frames left, both axes; on the first active frame (13) the
    target's middle (its feet + 8) within its hitbox (v3.4.2: 6.5 ahead, 15 up on his plane, radius 7.5: its centre + half
    its size is the aim; v3.4.1: TransN (12.4, 10.44) / (29.36, 10.44), radius 10.44); none closer than the reach is
    backed away from; after 13 his velocity kept"""
    HB = [(6.5, 15.0)]          # (ahead, up) on his plane: tools/cementoss_v342.py FAIR_FIRST
    HR = 7.5
    bad = []
    n = 0
    for lr in (1.0, -1.0):
        for d in (10.0, 30.0, 50.0):
            for dy in (-20.0, 0.0, 20.0):
                vm, g = vm_for(path)
                g.lr, g.motion, g.situation = lr, 0x69, 2
                g.x, g.y = 0.0, 20.0
                g.slots[3] = (lr * d, 20.0 + dy)
                g.stick = 0.0
                vm.g[18] = 2
                at13, v13, v20 = None, None, None
                for f in range(22):
                    g.frame = float(f)
                    vm.g[4] = 0x34
                    vm.call(vm.hook_fn)
                    if f == 13:
                        at13 = (g.x, g.y)
                        v13 = round(g.e3[0] + g.e2[0], 3)
                    if f == 20:
                        v20 = round(g.e3[0] + g.e2[0], 3)
                    g.x += g.e3[0] + g.e2[0]
                    g.y += g.e1
                n += 1
                tx, ty = lr * d, 20.0 + dy + 8.0
                near = min(math.hypot(tx - (at13[0] + lr * z), ty - (at13[1] + y)) for z, y in HB)
                back = (at13[0] - 0.0) * lr < -1e-6
                if near > HR or back or v13 != v20:
                    bad.append((lr, d, dy, tuple(round(v, 2) for v in at13), round(near, 2), v13, v20))
    check(not bad, 'v3.3.2 fair aimed at its first active frame (13): %d targets (10 / 30 / 50 ahead, 20 under / level / '
          '20 over, both facings) inside a hitbox on frame 13, never backed away from, the velocity kept after: bad %s'
          % (n, bad[:4]))


def beta_tests(path, check, every=False):
    """v3.3.2 (the user: "Side special's walls can spawn inside of each other now"): every steering case (the stick
    each step neutral / forward / back / up / down, every sequence of the wall's 7 steps after its first section, both
    facings, with and without him in the way of the stage line): no section drawn inside another (two footprints
    overlapping by more than a join, 1.71 + 0.1, on both axes), and every two consecutive sections still meet (at least
    1.0 on both axes: the joins kept)"""
    import itertools
    sec_l, sec_d = 330 * 0.13048 * 0.625 * 0.6, 184.5 * 0.13048 * 0.625
    w = 295 * 0.13048 * 0.625 * 0.6
    x0 = 300 * 0.13048 * 0.625
    lim = sec_l - w + 0.1

    def foot(sp):
        dr = int(sp[4]) % 8
        z = ((int(sp[4]) // 512) % 1024 - 200) * 0.5
        hx, hz = (sec_d / 2, sec_l / 2) if dr in (3, 4) else (sec_l / 2, sec_d / 2)
        return (sp[2] - hx, sp[2] + hx, z - hz, z + hz)

    def over(a, b):
        fa, fb = foot(a), foot(b)
        return min(fa[1], fb[1]) - max(fa[0], fb[0]), min(fa[3], fb[3]) - max(fa[2], fb[2])
    vm, g = v2_vm(path)
    vm.F('cem_v2_frame')
    base = dict(vm.g)
    sticks = {'N': (0.0, 0.0), 'F': (1.0, 0.0), 'B': (-1.0, 0.0), 'U': (0.0, 1.0), 'D': (0.0, -1.0)}
    worst, broken, n, most = 0.0, [], 0, 0
    seqs = itertools.product('NFBUD', repeat=7 if every else 5)    # the full run (every=True) takes ~80 min
    for seq in seqs:
        for lr in (1.0, -1.0):
            for him in (False, True):
                vm.g.clear()
                vm.g.update(base)
                vm.steps = 0
                g.spawns = []
                g.lr = lr
                g.floor = True
                g.vars[0x0F000000] = 0.0
                vm.g[4] = 0x153
                vm.F('cem_b_begin')
                if him:
                    g.vars[0x0F000000] = lr * (x0 + w)     # him on the stage line, the next cell's
                for c in seq:
                    sx, sy = sticks[c]
                    g.vars[0x0F000260], g.vars[0x0F000111] = sx * lr, sy
                    vm.F('cem_b_grow')
                sp = g.spawns
                n += 1
                most = max(most, len(sp))
                for i, j in itertools.combinations(range(len(sp)), 2):
                    ox, oz = over(sp[i], sp[j])
                    if j == i + 1 and min(ox, oz) < 1.0:
                        broken.append((''.join(seq), lr, him, 'apart', i, round(ox, 2), round(oz, 2)))
                    if ox > lim and oz > lim:
                        worst = max(worst, min(ox, oz))
                        broken.append((''.join(seq), lr, him, 'inside', i, j, round(ox, 2), round(oz, 2)))
    check(not broken, 'v3.3.2 beta, every steering case (%d walls, up to %d sections): no section inside another (more '
          'than a join %.2f on both axes), consecutive ones meet: %d bad %s' % (n, most, lim - 0.1, len(broken),
                                                                              broken[:4]))


def wall_hit_tests(path, check):
    """v3.3.3.1 (the user: "Side special's wall doesn't hit opponents anymore"): an opponent standing on the stage line
    where beta's wall goes (in front of him, both facings): the sections his MSC places (cem_b_begin / cem_b_grow, the
    stick neutral) cover him, and each covering section's own MSC (cemwall cm_start / cm_run, on a floor) makes its
    hitbox every frame of its rise (9 frames, AttackModule 0x272C: damage 16.67, bone 0, a capsule from its base to
    its top, radius its half width) with the hit group key written after it (CEM_HITGROUP, 1 + slot + 8 x the use),
    and that capsule meets him every rising frame (1 - 8; on 9 it has risen: hitbox off, group left) whether he stays on the floor in it (cem10) or is carried on its top
    (cem11's cem_ground: feet at top + 0.05): his legs a capsule from 1.5 to 7 above his feet, radius 2 (Mario's
    size), at his x"""
    from cementoss_wallrun_test import World
    arts = os.path.dirname(path)
    src_dir = WSRC
    vm, g = v2_vm(path)
    vm.F('cem_v2_frame')
    base = dict(vm.g)

    class WGame(MoveGame):
        def __init__(self):
            MoveGame.__init__(self)
            self.world = World()
            self.world.lines.append((-300.0, 0.0, 300.0, 0.0, 0.0, 1.0, False))
            self.own = []

        def sys(self, sid, a):
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
                v = self.vars
                w = World()
                w.lines = self.world.lines
                hit = w.ray(v.get(0x0F0003D0, 0.0), v.get(0x0F0003D1, 0.0), v.get(0x0F0003D2, 0.0),
                            v.get(0x0F0003D3, 0.0), i2f(a[1]) < 2.5)
                if hit:
                    t, x, y, nx, ny = hit
                    ln = math.hypot(v.get(0x0F0003D2, 0.0) - v.get(0x0F0003D0, 0.0),
                                    v.get(0x0F0003D3, 0.0) - v.get(0x0F0003D1, 0.0))
                    v.update({0x0F0003D4: 1.0, 0x0F0003D5: t * ln, 0x0F0003D6: x, 0x0F0003D7: y, 0x0F0003D9: nx,
                              0x0F0003DA: ny, 0x0F0003D8: 1.0 if ny >= 0.6 else (3.0 if ny <= -0.6 else 2.0)})
                else:
                    v[0x0F0003D4] = 0.0
                return 0
            if sid == 0x2C and len(a) == 1:
                return f2i({0: -240.0, 1: 240.0, 2: 200.0, 3: -150.0}[a[0]])
            return MoveGame.sys(self, sid, a)

    def seg_d(p0, p1, q0, q1):
        best = 1e9
        for i in range(21):
            t = i / 20.0
            px, py = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            for j in range(21):
                u = j / 20.0
                qx, qy = q0[0] + (q1[0] - q0[0]) * u, q0[1] + (q1[1] - q0[1]) * u
                best = min(best, math.hypot(px - qx, py - qy))
        return best
    bad, rows = [], []
    for lr in (1.0, -1.0):
        for ox in (20.0, 40.0, 60.0, 95.0):
            vm.g.clear()
            vm.g.update(base)
            g.spawns = []
            g.lr = lr
            g.floor = True
            g.vars[0x0F000000] = 0.0
            g.vars[0x0F000001] = 0.0
            vm.g[4] = 0x153
            vm.F('cem_b_begin')
            for _ in range(7):
                g.vars[0x0F000260], g.vars[0x0F000111] = 0.0, 0.0
                vm.F('cem_b_grow')
            x = lr * ox
            cover = [sp for sp in g.spawns if abs(sp[2] - x) <= 330 * 0.13048 * 0.625 * 0.6 * 0.5]
            if not cover:
                bad.append((lr, ox, 'no section covers him'))
                continue
            for sp in cover:
                avm = TVM(os.path.join(arts, 'cemwall', 'cemwall.mscsb'))
                avm.game = ag = WGame()
                avm.changes = []
                fns, gls = names_of(os.path.join(src_dir, 'cemwall.c'))
                F = lambda n, *a_: avm.call(avm.func(fns[n]), list(a_))  # noqa: E731
                avm.g[gls['cm_type']] = 5
                avm.g[gls['cm_surf']] = int(sp[4])
                avm.g[gls['cm_x']] = f2i(sp[2])
                avm.g[gls['cm_y']] = f2i(sp[3])
                avm.g[gls['cm_seq']] = int(sp[1]) // 256
                F('cm_start')
                frames = 0
                for f in range(1, 10):
                    ag.attacks, ag.posture, ag.vars[0x0F0003E8] = [], [], -1.0
                    avm.g[gls['cm_t']] = avm.g.get(gls['cm_t'], 0) + 1
                    avm.g[gls['cm_pt']] = avm.g.get(gls['cm_pt'], 0) + 1
                    F('cm_run')
                    if f == 9:                          # its last rising frame: risen, the hitbox off and the group left
                        if not (ag.attacks and ag.attacks[-1][:1] == [0x2719] and ag.vars.get(0x0F0003E8) == 0.0):
                            bad.append((lr, ox, f, 'not left'))
                        continue
                    hb = [h for h in ag.attacks if h[0] == 0x272C and i2f(h[4]) > 1.0]
                    pos = [p for p in ag.posture if p[:1] == [3]]
                    if not hb or not pos:
                        bad.append((lr, ox, f, 'no hitbox / place'))
                        continue
                    h, p = hb[-1], pos[-1]
                    oy = i2f(p[2])
                    c0, c1, r = (i2f(p[1]), oy + i2f(h[11])), (i2f(p[1]), oy + i2f(h[42])), i2f(h[9])
                    top = c1[1]
                    key = ag.vars.get(0x0F0003E8)
                    ok_key = key == 1 + 0 + 8 * (int(sp[1]) // 256 % 64)
                    for feet in (0.01, top + 0.05):
                        d = seg_d(c0, c1, (x, feet + 1.5), (x, feet + 7.0))
                        if d > r + 2.0 or not ok_key:
                            bad.append((lr, ox, f, round(feet, 2), round(d, 2), key))
                    frames += 1
                rows.append((lr, ox, round(sp[2], 1), frames))
    check(bool(not bad and rows), 'v3.3.3.1 beta wall: an opponent in its path (20 / 40 / 60 / 95 ahead, both facings) '
          'is covered by a section whose hitbox (16.67, base to top, radius half its width, its hit group key after it) '
          'meets him on the floor in it and carried on its top, every frame of its rise: %s; bad %s' % (rows, bad[:4]))


def v33_tests(path, check):
    """v3.3: the forward air buffered out of a ground attack (its last 8 frames before the cancel / end) and hovering"""
    class G(V2Game):
        def __init__(self):
            V2Game.__init__(self)
            self.frame, self.press, self.aerial, self.jump, self.cancel, self.ended, self.mkind = 0.0, 0, 0, 0, 0, 0, 0
            self.poses = []

        def sys(self, sid, a):
            if sid == 0xE:
                if a[:2] == [0x2710, 0]:
                    return self.press
                if a[:1] == [0x10]:
                    return self.aerial
                if a[:2] == [0x2712, 2]:
                    return self.jump
                return 0
            if sid == 0x23 and a[:1] == [0x2713]:
                return self.cancel
            if sid == 0x13 and a == [0x1]:
                return f2i(self.frame)
            if sid == 0x12 and a == [0x2712]:
                return self.ended
            if sid == 0x16 and a[:2] == [0x6, 0x11000002]:
                return self.mkind
            if sid == 0x14 and a[:1] == [0x3]:
                self.poses.append(tuple(round(i2f(v), 3) for v in a[1:3]))
            return V2Game.sys(self, sid, a)

    def attack(press_at, cancel_at=30, length=40, jump=True, aerial=2):
        vm, _g = v2_vm(path)
        vm.game = g = G()
        vm.g[4], vm.g[18] = 0x28, 0
        g.vars[0x0F000000], g.vars[0x0F000001] = 5.0, 0.0
        for f in range(length + 1):
            g.frame = float(f)
            g.press = int(f == press_at)
            g.aerial, g.jump = aerial, int(jump)
            g.cancel = int(f >= cancel_at)
            g.ended = int(f >= length)
            vm.F('cem_jsq_frame')
            if vm.changes:
                return vm, g, f
        return vm, g, None
    for press, want in ((29, 30), (22, 30), (21, None), (10, None), (30, 30)):
        vm, g, fired = attack(press)
        ok = fired == want and (want is None or (vm.changes[-1][0] == 0x34 and vm.G('cem_fair_hov') == 1 and
                                                  vm.G('cem_fair_jsq') == 2 and g.poses[-1:] == [(5.0, 2.0)]))
        check(ok, 'v3.3 forward air pressed on frame %d of a ground attack (cancel at 30): %s (AttackAir %s, lifted 2: %s)'
              % (press, 'out at the cancel' if want else 'forgotten (more than 8 frames before it)', fired, g.poses[-1:]))
    vm, g, fired = attack(36, cancel_at=99, length=40)
    check(fired == 40, 'v3.3 a ground attack with no cancel window: out when its motion ends (%s)' % fired)
    vm, g, fired = attack(29, jump=False)
    check(fired is None, 'v3.3 the attack button forward without a jump: no forward air (the jab / tilt as usual)')
    vm, g, fired = attack(29, aerial=1)
    check(fired is None, 'v3.3 the aerial choice not forward: not kept')
    # hovering: a forward air started near the ground (the line test finds a floor within 6 under him)
    for floor, want in ((True, 1), (False, 0)):
        vm, g = v2_vm(path)
        vm.game = g2 = G()
        g2.floor = floor
        g2.mkind, g2.frame = 0x69, 0.0
        vm.g[4], vm.g[18] = 0x34, 2
        vm.F('cem_jsq_frame')
        check(vm.G('cem_fair_hov') == want, 'v3.3 forward air started %s the ground: hovering %d'
              % ('within 6 of' if floor else 'high above', vm.G('cem_fair_hov')))
    vm.SET('cem_fair_hov', 1)
    vm.game.energy[1] = [0.0, -1.2]
    vm.game.mkind = 0x69
    vm.F('cem_fair_stay')
    check(abs(vm.game.energy[1][1]) < 1e-6, 'v3.3 hovering forward air in the air: its fall held at 0 (%s)'
          % vm.game.energy[1])


def u333_tests(path, check):
    """his up special (status 0x154) as of v3.3.3 (the user's three stairs messages): the stance (the first step on
    frame SP, the start's motion slowed to fit, the ride from RIDE); before the first step the stick back turns him (his
    facing AND his model: PostureModule(2)) and up / down picks rising / descending; from it on the way is locked: in
    the ride forward = up, back = down, a diagonal by its horizontal part, never a turn; down makes new stairs in two
    steps (the old ones told to stop, the new ones spawned the next frame at his feet)"""
    SP, RIDE = 13, 37           # loop calls (its main runs the loop once: call f is the move's frame f + 1): the first
                                # step on the move's frame 14, the ride from its frame 38
    D = {'neutral': (0.0, 0.0), 'up': (0.0, 1.0), 'down': (0.0, -1.0), 'forward': (1.0, 0.0), 'back': (-1.0, 0.0),
         'forward-up': (0.71, 0.71), 'forward-down': (0.71, -0.71), 'back-up': (-0.71, 0.71),
         'back-down': (-0.71, -0.71)}
    WANT = {'neutral': None, 'up': 'up', 'down': 'down', 'forward': 'up', 'back': 'down', 'forward-up': 'up',
            'forward-down': 'up', 'back-up': 'down', 'back-down': 'down'}
    # the start: no stairs until frame SP, then the stairs (cemslab, code 6) at his feet his way; MHUR's special action
    # (0x221 ground / 0x225 air) at the start's rate (24 / 38)
    vm, g, tr = run_u(path, SP - 1)
    ch = [m for m in g.mlog if m[0] == 'change'][:1]
    check(not g.spawns and ch and ch[0][1] == 0x221 and abs(ch[0][3] - 24.0 / 38.0) < 1e-4,
          'v3.3.3 up special stance: no stairs through frame %d, motion 0x221 at rate 24 / 38 %s' % (SP, ch))
    vm, g, tr = run_u(path, SP)
    check(g.spawns[:1] == [(8, 6.0, 0.0, 0.0, 1.0)], 'v3.3.3 up special: the stairs spawned on frame %d (cemslab, code 6, '
          'at his feet, rising right): %s' % (SP + 1, g.spawns))
    check(len(g.sounds) == 1 and 0x5E004E <= g.sounds[0] <= 0x5E0052,
          'v3.3 up special start: one of his five low-level lines (labels 0x4E - 0x52) once: %s' % [hex(x) for x in g.sounds])
    vm_, g_ = v2_vm(path)
    picks, ok = [], True
    for k in range(40):
        g_.rolls = [k % 5, (k * 3) % 4]
        picks.append(vm_.F('cem_vc_u') - 0x5E0000)
        ok &= 0x4E <= picks[-1] <= 0x52 and (len(picks) < 2 or picks[-1] != picks[-2])
    check(ok and len(set(picks)) == 5, 'v3.3 up special lines: all five in 40 picks, never the same twice in a row %s'
          % [hex(p_) for p_ in picks[:10]])
    # up / down in the stance picks rising / descending (held from the start, or only late in the stance); after the
    # first step the stick no longer changes the stairs made
    for what, stick, param, v27 in (('held down from the start', {0: -1.0}, 5.0, 105.0),
                                    ('down at frame 10 of the stance', {10: -1.0}, 5.0, 105.0),
                                    ('down then up again in the stance', {4: -1.0, 12: 1.0}, 1.0, 103.0),
                                    # (v3.4.2: on the stairs from SP + 2, the stick neutral since: he stands, 107;
                                    # v3.4.4: neutral walks him up, 103)
                                    ('down only after the first step', {SP + 2: -1.0, SP + 3: 0.0}, 1.0, 103.0)):
        vm, g, tr = run_u(path, RIDE + 2, stick=stick)
        d = {f: v for f, v, _m, _e, _l in tr}
        check(g.spawns[:1] and g.spawns[0][4] == param and d.get(RIDE + 1) == v27,
              'v3.3.3 up special, %s: the stairs (parameter %s), ridden (VAR_27 %s): %s %s'
              % (what, param, v27, g.spawns[:1], d.get(RIDE + 1)))
    # the stick back before the first step: he turns round (facing and model) and the stairs go his new way; held back
    # from the start (a B-reverse) or at frame 8; ground and air, both facings. After the first step: no turn
    for air in (False, True):
        for lr in (1.0, -1.0):
            for what, sx in (('held back from the start', {0: -lr}), ('back at frame 8', {8: -lr, 9: 0.0}),
                             ('back after the first step', {SP + 3: -lr, SP + 4: 0.0})):
                vm, g, tr = run_u(path, SP + 6, stickx=sx, air=air, lr=lr)
                late = 'after' in what
                nlr = lr if late else -lr
                sp = g.spawns[0] if g.spawns else None
                # v3.4.2: their start at his feet in the air too (was 4 behind), 0.5 under them
                ok = sp is not None and sp[4] == (1.0 if nlr > 0 else 2.0) and abs(sp[2]) < 1e-3
                ok &= sp is not None and abs(sp[3] - (-0.5 if air else 0.0)) < 1e-3
                ok &= g.lr == nlr and g.turns == (0 if late else 1)
                ok &= late or ([0x2] in g.postures and g.postures.index([0x2]) > g.postures.index([0x2710]))
                check(ok, 'v3.3.3 up special %s, facing %+d, %s: %s (facing %+d, model turned %s), the stairs his way '
                      'from his feet: %s' % ('in the air' if air else 'on the ground', lr, what,
                                             'no turn' if late else 'turned round', g.lr, [0x2] in g.postures, sp))
    vm, g, tr = run_u(path, SP, air=True, lr=-1.0)
    sp = g.spawns[0] if g.spawns else None
    check(sp is not None and sp[0] == 8 and sp[1] == 6 and sp[4] == 2.0 and abs(sp[2]) < 1e-3 and
          abs(sp[3] + 0.5) < 1e-3 and [m[1] for m in g.mlog if m[0] == 'change'][:1] == [0x225],
          'v3.4.2 up special in the air, facing left: the stairs rising left, starting 0.5 under his feet (v3.4.1: 4 '
          'behind), motion 0x225: %s' % (sp,))
    # v3.4.2 (the user: "they often spawn away from him rather than attaching him to the start"): in the air he hangs
    # where he is from the move's start (fall and drift off, no speed) until he is on them
    vm, g, tr = run_u(path, SP - 2, air=True)
    check(g.enabled.get(1) is False and g.enabled.get(3) is False and g.energy[3] == [0.0, 0.0],
          'v3.4.2 up special in the air: no fall, no drift before he is on the stairs (energies 1 / 3 off): %s %s'
          % (g.enabled, g.energy[3]))
    # v3.4.2 (the user: "attaching him to the start where he walks up/down on command"; "Up special's walking should be
    # an animation that he's forced into based on input, not a state he transitions into"): held, the stick neutral:
    # building and held still from SP (VAR_27 107: no belt, not stopped); on the stairs 2 frames after the first step,
    # his feet 1.5 along them from their start (cem_u_attach); the start's motion played out to its frame 24 (RIDE), then
    # his wait (0), never his walk; the belt still
    vm, g, tr = run_u(path, RIDE + 4)
    d = {f: (v, m) for f, v, m, _e, _l in tr}
    at = (round(1.5 * 0.766044, 3), round(1.5 * 0.642788 + 0.05, 3))
    # v3.4.4 (the user: "Holding no direction is also supposed to make Cementoss walk up the stairs"): on them, neutral
    # walks him up (103, his walk) as up does (v3.4.2: he stood, 107, in his wait)
    check(d[SP][0] == 107.0 and d[SP + 1][0] == 107.0 and getattr(g, 'setpos', [])[:1] == [at] and d[RIDE + 1] == (103.0, 0xC),
          'v3.4.2 held, stick neutral: building from frame %d, held still (107); on the stairs at frame %d at %s (1.5 '
          'along from their start); v3.4.4: walking up them (103, his walk): %s / %s / %s / %s'
          % (SP + 1, SP + 3, at, d[SP], getattr(g, 'setpos', [])[:1], d[RIDE - 1], d[RIDE + 1]))
    # the stick up / forward: his walk at once (0xC) and up the stairs (103: the belt carries him); down / back on
    # descending stairs: his walk, down them (105). v3.4.4: the stick let go walks him up (v3.4.2: he stood, 107): up
    # the same stairs (103), or, on descending ones, new rising stairs from his feet (100 + 1 + 2 + 32: 135)
    for stick, stickx, v27, v27n in (({SP + 4: 1.0, SP + 9: 0.0}, None, 103.0, 103.0),
                                     (None, {SP + 4: 1.0, SP + 9: 0.0}, 103.0, 103.0),
                                     ({0: -1.0, SP + 4: -1.0, SP + 9: 0.0}, None, 105.0, 135.0)):
        vm, g, tr = run_u(path, SP + 12, stick=stick, stickx=stickx)
        d = {f: (v, m) for f, v, m, _e, _l in tr}
        check(d[SP + 4] == (v27, 0xC) and d[SP + 8] == (v27, 0xC) and d[SP + 9] == (v27n, 0xC) and g.turns == 0,
              'v3.4.2 on the stairs, stick %s: his walk and %s the stairs (%s) while held; v3.4.4: let go, walking up '
              '(%s, his walk): %s / %s / %s' % ('up' if stick and v27 == 103 else 'forward' if stickx else 'down',
                                               'up' if v27 == 103 else 'down', v27, v27n, d[SP + 4], d[SP + 8], d[SP + 9]))
    vm, g, tr = run_u(path, SP + 6, stick={SP + 4: 1.0}, track=True)
    check(abs(g.energy[3][0]) < 1e-6, 'v3.4.2 put on the stairs 1.5 along them: the belt carries him (no own walk at '
          'their foot): energy 3 x %.3f' % g.energy[3][0])
    # down in the ride: the hand-over in two steps
    P = RIDE + 2
    vm, g, tr = run_u(path, P, stick={P: -1.0})
    d = {t[0]: t for t in tr}
    first = list(g.spawns)
    vm, g, tr = run_u(path, P + 3, stick={P: -1.0})
    d.update({t[0]: t for t in tr if t[0] > P})
    new = [sp for sp in g.spawns if sp[0] == 8 and int(sp[1]) == 6 + 256]
    check(d[P][1] == 137.0 and len(first) == 1 and len(new) == 1 and new[0][4] == 13.0 and g.turns == 0 and
          d[P + 1][3] == 0.0,
          'v3.3.3 stick down in the ride on rising stairs: that frame VAR_27 100 + 1 + 4 + 32 x 1 = 137 (the old stairs '
          'stop), no stairs yet; the next frame the NEW descending stairs at his feet his way (cemslab 6 + 256, '
          'parameter 1 + 4 + 8); no turn, no own walk: %s, spawns %s' % (d[P], new))
    vm, g, tr = run_u(path, P + 6, stick={P: -1.0, P + 3: 1.0})
    t = [x for x in tr if x[0] == P + 4][0]
    # v3.4.4 (the coordinator: "Switching back to up turns the stairs up again"): up on the descending stairs makes new
    # rising stairs from his feet (generation 2: 100 + 1 + 2 + 64 = 167; v3.3.3: up the descending ones, 135)
    check(t[1] == 167.0 and g.turns == 0 and len([sp for sp in g.spawns if sp[0] == 8]) == 3,
          'v3.3.3 / v3.4.4 stick up again (on the new descending stairs): new rising stairs from his feet (167), no '
          'turn: %s, turns %d, stairs %d' % (t, g.turns, len([sp for sp in g.spawns if sp[0] == 8])))
    vm, g, tr = run_u(path, P + 8, stick={P: -1.0, P + 3: 1.0, P + 5: -1.0})
    t = [x for x in tr if x[0] == P + 6][0]
    check(t[1] == 201.0 and g.turns == 0 and len([sp for sp in g.spawns if sp[0] == 8]) == 4,
          'v3.3.3 / v3.4.4 down again (on the third, rising stairs): new descending stairs (generation 3: 201), no '
          'turn: %s, turns %d, stairs %d' % (t, g.turns, len([sp for sp in g.spawns if sp[0] == 8])))
    # every stick direction at several points of the ride, both facings: forward = up, back = down, a diagonal by its
    # horizontal part, never a turn, never a walk
    for lr in (1.0, -1.0):
        for at in (RIDE + 2, RIDE + 30, RIDE + 70):
            for name, (hx, vy) in D.items():
                vm, g, tr = run_u(path, at + 4, stick={at: vy}, stickx={at: hx * lr}, lr=lr)
                t = [x for x in tr if x[0] == at + 2][0]
                new = [sp for sp in g.spawns if int(sp[1]) == 6 + 256]
                want = WANT[name]
                if want == 'down':
                    ok = t[1] == 137.0 and len(new) == 1 and new[0][4] == (13.0 if lr > 0 else 14.0)
                else:                           # v3.4.2: neutral: he stands (107); v3.4.4: neutral walks up (103)
                    ok = t[1] == 103.0 and not new
                ok &= g.turns == 0 and g.lr == lr
                check(ok, 'v3.3.3 ride, facing %+d, frame %d, stick %s: %s (VAR_27 %s, new stairs %s, turns %d)'
                      % (lr, at, name, {'down': 'new descending stairs, down them', 'up': 'up (as it was)',
                                        None: 'nothing'}[want], t[1], new, g.turns))
        # on the new descending stairs: forward = up them, back = down: never a turn
        vm, g, tr = run_u(path, P + 6, stickx={P: -lr, P + 3: lr}, lr=lr)
        t = [x for x in tr if x[0] == P + 4][0]
        check(t[1] == 167.0 and g.turns == 0, 'v3.3.3 ride, facing %+d: on the new descending stairs the stick forward '
              '= up: v3.4.4 new rising stairs (167; v3.3.3 up the descending ones, 135), no turn: %s, turns %d'
              % (lr, t, g.turns))
        # the energy: once off the foot, forward held: energy 3 off every frame, its speed 0 (only the belt carries him)
        import types as _types
        ops = []
        vm, g = v2_vm(path)
        fns, _gl = names_of(SRC)
        vm.g[4], vm.g[18], vm.g[19] = 0x154, 0, 0
        g.lr, g.held = lr, True
        base_sys = g.sys
        far = []

        def sys_(self, sid, a, _b=base_sys, _o=ops, _far=far, _lr=lr):
            if sid == 0x10 and a[:2] in ([0xb, 3], [0xc, 3]):
                _o.append(a[0])
            if sid == 0x15 and a == [1] and _far:
                return f2i(30.0 * _lr)                  # his x: well up the stairs (off their foot)
            return _b(sid, a)
        g.sys = _types.MethodType(sys_, g)
        g.feet_y = 0.0                                  # v3.4.4: his feet moving (the ride ends when they stand still)
        vm.call(vm.func(fns['cem_u_main']), [])
        for f in range(1, RIDE + 17):
            if f == RIDE + 2:
                far.append(1)
            g.feet_y += 0.5
            g.vars[0x0F000260] = lr
            del ops[:]
            vm.call(vm.func(fns['cem_u_loop']), [])
        check(ops == [0xc] and abs(g.energy[3][0]) < 1e-6,
              'v3.3.2 ride, facing %+d, forward held on the stairs: his control energy off (%s), its speed 0: the belt '
              'alone carries him (the building\'s speed)' % (lr, ops))
    # 2 s of building at most from the first step
    vm, g, tr = run_u(path, SP + 130)
    built = [f for f, v, _m, _e, _l in tr if v is not None and int(v) % 2 == 1]
    check(len(built) == 119 and built[0] == SP, 'v3.3.3 building: 2 s from the first step (frames %d - %d)'
          % (built[0], built[-1]))
    # released in the ride (ground): the stairs stopped (100), 5 frames of end lag, then Wait
    vm, g, tr = run_u(path, RIDE + 40, held_until=RIDE + 11)
    check(vm.changes[-1:] == [[0, 0]] and tr[-1][0] == RIDE + 11 + 5 and g.vars.get(0x0F00031B) == 100.0,
          'released in the ride on the ground: stopped (100), Wait after 5 frames (frame %d): %s' % (tr[-1][0], vm.changes))
    vm, g, tr = run_u(path, RIDE + 20, air=True)
    check(vm.changes[-1:] == [[0xE, 0]] and tr[-1][0] == SP + 3 and getattr(g, 'situ', None) == [0],
          'v3.4.2 in the air, put on the stairs 2 frames after the first step (StatusModule 2, 0; was at the ride\'s '
          'start, %d); if the game finds no ground (still in the air): Fall (not special fall): %s at %d, situ %s'
          % (RIDE, vm.changes, tr[-1][0], getattr(g, 'situ', None)))
    vm, g, tr = run_u(path, RIDE + 40, held_until=RIDE + 11, air=True, land=True)
    check(vm.changes[-1:] == [[0, 0]] and tr[-1][0] == RIDE + 16, 'in the air, landed on the stairs: rides; released: '
          'the ground end (Wait after 5): %s at %d' % (vm.changes, tr[-1][0]))
    # released in the stance / the start: the stairs still made at SP, 15 frames of building, the end at the ride's
    # frame (+5 lag)
    for rel in (5, SP + 1):
        vm, g, tr = run_u(path, RIDE + 30, held_until=rel)
        built = [f for f, v, _m, _e, _l in tr if v is not None and int(v) % 2 == 1 and f >= rel]
        check(g.spawns[:1] == [(8, 6.0, 0.0, 0.0, 1.0)] and 13 <= len(built) <= 15 and tr[-1][0] == RIDE + 5,
              'v3.3.3 released at frame %d (before he is on them): the stairs still made at %d, %d frames of building '
              'after the release / the first step, the end at %d (+5 lag)' % (rel + 1, SP + 1, len(built), tr[-1][0] + 1))
    # v3.4.2: released once he is on them (from SP + 2): as in the ride, stopped (100), his wait 5 frames later
    vm, g, tr = run_u(path, RIDE + 30, held_until=SP + 6)
    check(vm.changes[-1:] == [[0, 0]] and tr[-1][0] == SP + 11 and g.vars.get(0x0F00031B) == 100.0,
          'v3.4.2 released at frame %d, on the stairs: stopped (100), Wait after 5 frames (frame %d)'
          % (SP + 7, tr[-1][0] + 1))


def v31_tests(path, check, arts_dir=None):
    fns, gls = names_of(SRC)
    u333_tests(path, check)
    # the cooldown: 840 frames from the move's end, the up special refused meanwhile, its HUD word
    vm, g = v2_vm(path)
    vm.g[4] = 0x154
    vm.call(vm.func(fns['cem_u_end']), [])
    vm.g[4] = 0
    can = vm.call(vm.func(fns['cem_can_u']), [])
    vm.call(vm.func(fns['cem_u_frame']), [])
    w0 = g.vars.get(0x0F0003E5)
    for _ in range(419):
        vm.call(vm.func(fns['cem_u_frame']), [])
    w1 = g.vars.get(0x0F0003E5)
    for _ in range(420):
        vm.call(vm.func(fns['cem_u_frame']), [])
    check(can == 0 and w0 == 64.0 * 100 and w1 == 64.0 * 50 and g.vars.get(0x0F0003E5) == 0 and
          vm.call(vm.func(fns['cem_can_u']), []) == 1,
          'cooldown: 840 frames (refused at once; HUD 6400 -> 3200 half way -> 0, ready): %s %s %s' % (can, w0, w1))
    vm, g = v2_vm(path)
    vm.call(vm.func(fns['cem_u_end']), [])
    vm.g[4] = 0x154
    for _ in range(100):
        vm.call(vm.func(fns['cem_u_frame']), [])
    check(vm.call(vm.func(fns['cem_u_cooldown']), []) == 840, 'cooldown: not counting during the move itself')
    vm.g[4] = 0xB1
    vm.call(vm.func(fns['cem_u_frame']), [])
    check(vm.call(vm.func(fns['cem_u_cooldown']), []) == 0, 'cooldown: a KO resets it')
    # the cooldown shares cem_v30 with v3.0's state: the pummel bit and the dair count survive it, and the reverse
    vm, g = v2_vm(path)
    vm.call(vm.func(fns['cem_u_end']), [])
    vm.call(vm.func(fns['cem_v30_setn']), [5])
    vm.call(vm.func(fns['cem_v30_set']), [1, 1])
    check(vm.call(vm.func(fns['cem_u_cooldown']), []) == 840 and vm.call(vm.func(fns['cem_v30_n']), []) == 5 and
          vm.call(vm.func(fns['cem_v30_get']), [1]) == 1, 'cem_v30 packing: cooldown 840, chop count 5, pummel bit kept')
    if arts_dir:
        stairs_tests(arts_dir, check)


class StairsGame(MoveGame):
    def __init__(self):
        MoveGame.__init__(self)
        self.removed = False
        self.floor = False                          # LINE_TEST: no wall / ceiling in the way

    def sys(self, sid, a):
        if sid == 0x21 and a == [0x9]:
            self.removed = True
            return 0
        r = MoveGame.sys(self, sid, a)
        if sid == 0x16 and a[:1] == [0] and len(a) == 3 and a[2] == 0x0F0003DF and i2f(a[1]) == 4.0:
            self.vars[0x0F0003DF] = 1.0             # the cave's answer to a ramp: live
        return r


def stairs_tests(arts_dir, check):
    src = os.path.join(WSRC, 'cemslab.c')
    fns, gls = names_of(src)

    def svm(surf=1, seq=0):
        vm = TVM(os.path.join(arts_dir, 'cemslab', 'cemslab.mscsb'))
        vm.game = g = StairsGame()
        vm.changes = []
        vm.SET = lambda n, v: vm.g.__setitem__(gls[n], v if isinstance(v, int) else f2i(v))
        vm.GF = lambda n: i2f(vm.g.get(gls[n], 0))
        vm.GI = lambda n: s32(vm.g.get(gls[n], 0))
        vm.SET('cm_type', 6)
        vm.SET('cm_surf', surf)
        vm.SET('cm_seq', seq)
        vm.SET('cm_x', 10.0)
        vm.SET('cm_y', 2.0)
        vm.SET('cm_slot', 0)
        g.vars[0x0F000020] = 10.0                               # his x (slot 0's position: the base at his feet)
        g.vars[0x0F000021] = 2.0
        g.vars[0x0F0000A0 + 8 * 3 + 2] = float(0x154)          # his status
        g.vars[0x0F0000A0 + 8 * 3 + 5] = float(0x48)           # a Cementoss
        vm.call(vm.func(fns['cm_start']), [])
        return vm, g

    def frame(vm, g, state=None):
        if state is not None:
            g.vars[0x0F000343] = float(state)
        vm.SET('cm_t', vm.GI('cm_t') + 1)
        vm.SET('cm_pt', vm.GI('cm_pt') + 1)
        vm.call(vm.func(fns['cm_run']), [])
        return (round(g.vars.get(0x0F0003DB, 0), 3), round(g.vars.get(0x0F0003DC, 0), 3),
                round(g.vars.get(0x0F0003DD, 0), 3), round(g.vars.get(0x0F0003DE, 0), 3),
                round(g.vars.get(0x0F0003E6, 0), 3), g.vars.get(0x0F0003DF))

    def shown(g):
        last = {}
        for m in g.model:
            if m[0] == 0 and 0x7D0 + 13 <= m[1] < 0x7D0 + 13 + 24:
                last[m[1]] = i2f(m[2])
        return sum(1 for v in last.values() if v > 0.5)
    def built(n, rate=1.1, along=0.0):
        """v3.4.4: its length after n building frames with his feet `along` it (cemslab st_lead 8 ahead of them,
        reached at st_catch_up 3.3 a frame at most; else `rate` a frame)"""
        ln = 0.0
        for _ in range(n):
            nl = ln + rate
            if nl < along + 8.0:
                nl = min(along + 8.0, ln + 3.3)
            ln = nl
        return ln
    vm, g = svm()
    check(g.motions[:1] == [1] and [0, f2i(1.0)] in g.posture,
          'stairs article: motion 1 (the steps), facing right: %s' % g.motions)
    r = frame(vm, g, 101)
    c, s_ = 0.76604444, 0.64278761
    check(r == (10.0, 2.0, round(10 + 3.3 * c, 3), round(2 + 3.3 * s_, 3), 0.0, 1.0),
          'first frame building (101): a ramp (CEM_OP 4) 40 degrees from the base, no belt; v3.4.4: 3.3 along (its head '
          'on its way to 8 ahead of his feet; v3.3: 1.1): %s' % (r,))
    for _ in range(9):
        r = frame(vm, g, 103)
    L = built(10)
    check(r[2:] == (round(10 + L * c, 3), round(2 + L * s_, 3), 1.1, 1.0) and shown(g) >= 2,
          'building + up (103): v3.4.4 %.1f along after 10 (8 ahead of his feet at 3.3 a frame, then 1.1 a frame; '
          'v3.3: 11), belt +1.1 (riders carried up), %d steps shown: %s' % (L, shown(g), (r,)))
    r = frame(vm, g, 105)
    check(r[4] == -1.1, 'down (105): belt -1.1 (carried down): %s' % (r,))
    for _ in range(200):
        r = frame(vm, g, 103)
    check(abs(r[2] - (10 + 132 * c)) < 0.01 and shown(g) == 24, 'built at most 132 along (24 steps): %s, %d' % (r, shown(g)))
    r = frame(vm, g, 100)
    r = frame(vm, g, 100)
    check(r[4] == 0.0 and vm.GI('cm_phase') == 1, 'stopped (100): no belt, it stands: %s' % (r,))
    for _ in range(328):
        frame(vm, g)
    st0 = vm.GI('cm_phase')
    frame(vm, g)
    st = vm.GI('cm_phase')
    for _ in range(25):
        frame(vm, g)
    check(st0 == 1 and st == 2 and g.removed and g.vars.get(0x0F0003DF) == 0.0,
          'v3.3.3 stands 330 frames (5.5 s: the user), then crumbles (collision off) and goes: phase %d -> %d, removed %s'
          % (st0, st, g.removed))
    vm, g = svm(surf=2)
    r = frame(vm, g, 103)
    check([0, f2i(-1.0)] in g.posture and r[2] < 10.0 and r[3] > 2.0, 'rising left (code 2): facing left, the ramp to '
          'the left: %s' % (r,))
    # v3.3: its steps' scales set every frame (the motion puts every bone's own back each frame)
    vm, g = svm()
    frame(vm, g, 103)
    n0 = len([m for m in g.model if m[0] == 0])
    frame(vm, g, 103)
    n1 = len([m for m in g.model if m[0] == 0]) - n0
    check(n1 == 24, 'v3.3 stairs: every step\'s scale set every frame (%d a frame): built step by step, not all at once' % n1)
    # v3.3: turned round in his start (VAR_27 + 16): the other way, from 0
    vm, g = svm()
    for _ in range(3):
        frame(vm, g, 101)
    r = frame(vm, g, 101 + 16)
    check([0, f2i(-1.0)] in g.posture and r[2] < 10.0 and abs(r[2] - (10 - 3.3 * c)) < 0.01,
          'v3.3 stairs turned in the start (117): facing left, built afresh to the left (v3.4.4: 3.3 its first frame): %s'
          % (r,))
    # v3.3.1 (the user: turned with the stick back, no stairs his new way): the turn taken any time in his start (v3.3:
    # only under 12 built), its base mirrored about his x (in the air it starts 4 behind him: 4 ahead once turned)
    for surf, lr in ((1, 1.0), (2, -1.0)):
        for at in (1, 12, 23):
            for air in (False, True):
                vm, g = svm(surf=surf)
                hx = 10.0 + (4.0 * c * lr if air else 0.0)          # in the air the base is 4 behind him
                g.vars[0x0F000020] = hx
                for _ in range(at):
                    frame(vm, g, 101)
                r = frame(vm, g, 101 + 16)
                for _ in range(3):
                    r = frame(vm, g, 117)
                base = 2 * hx - 10.0
                L = built(4, along=4.0 if air else 0.0)     # v3.4.4 (v3.3.1: 4 x 1.1)
                ok = abs(r[0] - base) < 0.01 and (r[2] - r[0]) * lr < 0 and abs(abs(r[2] - r[0]) - L * c) < 0.02
                ok &= abs(abs(base - hx) - (4.0 * c if air else 0.0)) < 0.01 and (base - hx) * lr >= -0.01
                check(ok, 'v3.3.1 stairs turned at frame %d of the start (%s, facing %+d): rebuilt from %.2f (%s) the new '
                      'way: %s' % (at, 'air' if air else 'ground', lr, base, 'his x' if not air else '4 behind him now',
                                   (r,)))
    # v3.3: descending (spawned 5: right, down): its top at his feet, built down / ahead, steps shown from the top
    vm, g = svm(surf=5)
    g.vars[0x0F0003D5] = 0.0
    for _ in range(10):
        r = frame(vm, g, 105)
    L = built(10)
    lo = (round(10 + L * c, 3), round(2 - L * s_, 3))
    check(vm.GI('st_down') == 1 and [0, f2i(-1.0)] in g.posture and (r[0], r[1]) == lo and (r[2], r[3]) == (10.0, 2.0)
          and r[4] == -1.1 and shown(g) >= 2,
          'v3.3 descending stairs (code 5, held down): the model rises back toward him, its line from %.1f down / ahead '
          '%s (v3.4.4: 8 ahead of his feet first; v3.3: 11) up to his feet %s, belt -1.1 (carried down), the top %d '
          'steps shown: %s' % (L, lo, (10.0, 2.0), shown(g), (r,)))
    # v3.3.1: new descending stairs made on his stairs (down in the ride: code 6 + 256, parameter 13): the free length
    # probed from under his feet, built twice as fast down / ahead, its steps from his feet down
    vm, g = svm(surf=13, seq=1)
    probe = (round(g.vars.get(0x0F0003D0, 0), 3), round(g.vars.get(0x0F0003D1, 0), 3))
    for _ in range(10):
        r = frame(vm, g, 137)
    L = built(10, rate=2.2)
    lo = (round(10 + L * c, 3), round(2 - L * s_, 3))
    check(probe == (round(10 + c, 3), round(1.5 - s_, 3)) and vm.GI('st_on_stairs') == 1 and (r[0], r[1]) == lo and (r[2], r[3]) == (10.0, 2.0)
          and r[4] == -1.1 and shown(g) >= 4 and vm.GI('cm_phase') == 0,
          'v3.3.1 new descending stairs (down in the ride): probed from 0.5 under his feet (its first point 1 along: %s), 2.2 a frame: its line from '
          '%.1f down / ahead %s (v3.4.4: 8 ahead of his feet first; v3.3.1: 22) up to his feet, belt -1.1, the top %d '
          'steps: %s' % (probe, L, lo, shown(g), (r,)))
    # v3.3.2 (the user's clip: down in the ride, the new stairs drawn far ahead at his height): where the model is drawn.
    # An article is made facing its owner (his facing: code 1 right, 2 left); a set_lr (PostureModule 0) turns the
    # model only with the game's update_rot_y_lr after it (PostureModule 2). The model rises along its drawn facing from
    # its foot (the last PostureModule 3): its top must be his feet (10, 2), both facings, at the start and in the ride
    for surf, seq, st, what in ((5, 0, 105, 'held down at the start, facing right'),
                                (6, 0, 105, 'held down at the start, facing left'),
                                (13, 1, 137, 'down in the ride (new stairs), facing right'),
                                (14, 1, 137, 'down in the ride (new stairs), facing left')):
        vm, g = svm(surf=surf, seq=seq)
        for _ in range(10):
            frame(vm, g, st)
        drawn = 1.0 if surf % 4 == 1 else -1.0       # made facing him
        pend = None
        for a_ in g.posture:
            if a_[0] == 0:
                pend = i2f(a_[1])
            elif a_[0] == 0x2 and pend is not None:
                drawn = pend
        foot = [(i2f(a_[1]), i2f(a_[2])) for a_ in g.posture if a_[0] == 0x3][-1]
        full = vm.GF('st_full')
        top = (foot[0] + drawn * full * c, foot[1] + full * s_)
        check(abs(top[0] - 10.0) < 1.0 and abs(top[1] - 2.0) < 1.0,
              'v3.3.2 descending stairs %s: the model drawn turned (facing %+d), its top at his feet: %s (foot %s, %.1f '
              'long)' % (what, drawn, tuple(round(v_, 2) for v_ in top), tuple(round(v_, 2) for v_ in foot), full))
    vm, g = svm(surf=13, seq=1)
    frame(vm, g, 137 + 16)
    r = frame(vm, g, 137 + 16)
    check((r[2], r[3]) == (10.0, 2.0) and r[0] > 10.0, 'v3.3.1 ... the start\'s turn (VAR_27 + 16) not taken by them: %s'
          % (r,))
    vm, g = svm()
    frame(vm, g, 103)
    frame(vm, g, 103)
    r = frame(vm, g, 137)
    r2 = frame(vm, g, 137)
    held = vm.GI('cm_phase')
    for _ in range(9):
        r3 = frame(vm, g, 137)
    # v3.4.4: their part ahead of his feet taken back at once (to his feet + 0.5), held (no belt, not stopped) while
    # his new stairs are made, stopped once his VAR_27 has carried the newer generation 9 frames
    check(held == 0 and r2[4] == 0.0 and r2[2:4] == r[2:4] == (round(10 + 0.5 * c, 3), round(2 + 0.5 * s_, 3)) and
          vm.GI('cm_phase') == 1 and r3[2:4] == r2[2:4],
          'v3.3.1 / v3.4.4 the old stairs read the newer generation (VAR_27 137): taken back to his feet + 0.5 at once, '
          'held (phase %d, belt 0), stopped after 9 frames (phase %d), the line kept: %s %s' % (held, vm.GI('cm_phase'),
                                                                                             (r2,), (r3,)))
    vm, g = svm()
    frame(vm, g, 103)
    frame(vm, g, 103)
    g.vars[0x0F0000A0 + 8 * 3 + 2] = float(0x0)                # his up special over (a hit, the ledge ...)
    frame(vm, g, 103)
    r = frame(vm, g, 103)
    check(vm.GI('cm_phase') == 1 and r[4] == 0.0, 'his up special over by any route: it stops (stands): %s' % (r,))
    vm, g = svm()
    frame(vm, g, 103)
    g.vars[0x0F000343] = 2.0                                   # a spawn parameter of another article of his
    r = frame(vm, g)
    check(r[4] == 1.1 and vm.GI('cm_phase') == 0, 'another spawn\'s VAR_27 (under 100): its state kept: %s' % (r,))
    vm, g = svm()
    g.floor = True                                              # a wall / ceiling 0 along: the free length 4 (min)
    g.vars[0x0F0003D5] = 2.0
    for _ in range(10):
        r = frame(vm, g, 103)
    check(abs(r[2] - (10 + 4.0 * c)) < 0.01, 'a wall in the way: it stops there (4 along): %s' % (r,))


class PyCave:
    """v3.3.4: tools/cementoss_cave.c's table as the articles' MSC sees it (cem14): boxes (CEM_OP 1 / 3 / 4, 0 frees),
    damage (CEM_DMG / CEM_DMG_OWN, put by the test as the executable's hit pass would), full sizes (CEM_FINAL), CEM_PLACE
    and CEM_SWEEP (the C code's own rules, line for line: cem_place / cem_sweep)"""
    DIR16 = [(-1.0, 0.0), (-0.9239, -0.3827), (-0.7071, -0.7071), (-0.3827, -0.9239), (0.0, -1.0), (0.3827, -0.9239),
             (0.7071, -0.7071), (0.9239, -0.3827), (1.0, 0.0), (0.9239, 0.3827), (0.7071, 0.7071), (0.3827, 0.9239),
             (0.0, 1.0), (-0.3827, 0.9239), (-0.7071, 0.7071), (-0.9239, 0.3827)]

    def __init__(self):
        self.ents = {}

    def ent(self, eid, make=True):
        if eid not in self.ents and make:
            self.ents[eid] = dict(req=[0.0] * 4, box=[0.0] * 4, kind=0, fin=None, fam=0, owner=0, dmg=0.0, own=0.0,
                                  res=0, status=0)
        return self.ents.get(eid)

    @staticmethod
    def norm(b):
        x0, x1 = sorted((b[0], b[2]))
        y0, y1 = sorted((b[1], b[3]))
        return [x0, y0, max(x1, x0 + 0.25), max(y1, y0 + 0.25)]

    def write(self, eid, vid, v):
        k = vid - 0x0F000000
        e = self.ent(eid, k not in (0x3EA, 0x3EB, 0x3EC))
        if e is None:
            return
        if 0x3DB <= k <= 0x3DE:
            e['req'][k - 0x3DB] = v
        elif k == 0x3DF:
            op = int(v)
            if op in (1, 2, 3, 4):
                e['kind'] = op
                e['box'] = list(e['req']) if op == 4 else self.norm(e['req'])
                e['status'] = 1
            else:
                del self.ents[eid]
        elif k == 0x3E9:
            e['owner'] = int(v + 0.5) + 1
        elif k == 0x3ED:
            e['fin'] = [round(x * 8) / 8 for x in self.norm(e['req'])]
            e['fam'] = int(v + 0.5) % 256 if v > 0.5 else 0
        elif k == 0x3EE:
            e['res'] = self.place(eid, int(v + 0.5) if v > 0.5 else 0)
        elif k == 0x3EF:
            e['res'] = self.sweep(eid, int(v + 0.5) if v > 0.5 else 0)

    def read(self, eid, vid):
        k = vid - 0x0F000000
        e = self.ent(eid, False)
        if e is None:
            return 0.0
        if 0x3DB <= k <= 0x3DE:
            return e['box'][k - 0x3DB]
        if k == 0x3DF:
            return float(e['status'])
        if k in (0x3E9, 0x3EA):
            n = 'dmg' if k == 0x3E9 else 'own'
            r, e[n] = e[n], 0.0
            return r
        if k == 0x3ED:
            return 1.0 if e['fin'] else 0.0
        if k in (0x3EE, 0x3EF):
            return float(e['res'])
        return 0.0

    def live(self):
        return [(i, e) for i, e in self.ents.items() if e['kind'] in (1, 3) and e['status']]

    def sweep(self, eid, mode):
        e0 = self.ents[eid]
        p0x, p0y = e0['req'][0], e0['req'][1]
        dx, dy = e0['req'][2] - p0x, e0['req'][3] - p0y
        if dx == 0 and dy == 0:
            return 0
        best = None
        BIG = 1e9
        for i, e in self.live():
            if i == eid:
                continue
            b = e['box']
            tx0, tx1, ty0, ty1 = -BIG, BIG, -BIG, BIG
            if dx != 0:
                t1, t2 = (b[0] - p0x) / dx, (b[2] - p0x) / dx
                tx0, tx1 = min(t1, t2), max(t1, t2)
            elif p0x <= b[0] or p0x >= b[2]:
                continue
            if dy != 0:
                t1, t2 = (b[1] - p0y) / dy, (b[3] - p0y) / dy
                ty0, ty1 = min(t1, t2), max(t1, t2)
            elif p0y <= b[1] or p0y >= b[3]:
                continue
            t, to = max(tx0, ty0), min(tx1, ty1)
            if t > to or t > 1 or to <= 0:
                continue
            fx = (0 if dx > 0 else 1) if tx0 > ty0 else (2 if dy > 0 else 3)
            if fx == 3 and e['kind'] == 3 and not mode & 2:
                continue
            tt = max(t, 0.0)
            if best is None or tt < best[0]:
                best = (tt, min(max(p0x + t * dx, b[0]), b[2]), min(max(p0y + t * dy, b[1]), b[3]),
                        -1.0 if fx == 0 else 1.0 if fx == 1 else 0.0, 1 if fx == 3 else 3 if fx == 2 else 2)
        if best is None:
            return 0
        e0['box'] = [best[1], best[2], best[3], best[0]]
        return 10 + best[4]

    def overlap(self, eid, n):
        fam = self.ents[eid]['fam']
        for i, e in self.ents.items():
            f = e['fin']
            if i == eid or not f or (fam and e['fam'] == fam):
                continue
            if n[0] < f[2] - 0.25 and n[2] > f[0] + 0.25 and n[1] < f[3] - 0.25 and n[3] > f[1] + 0.25:
                return f
        return None

    def place(self, eid, code):
        e0 = self.ents[eid]
        g, w = code % 8, code // 8
        n = self.norm(e0['req'])
        dx, dy = self.DIR16[w - 1] if 1 <= w <= 16 else (0.0, 0.0)
        moved = False
        BIG = 1e9
        for _ in range(6):
            f = self.overlap(eid, n)
            if f is None:
                break
            if dx or dy:
                px = n[0] if g == 1 else n[2] if g == 2 else (n[0] + n[2]) / 2
                py = n[1] if g == 3 else n[3] if g == 4 else (n[1] + n[3]) / 2
                sx = (px - f[0]) / dx if dx > 0 else (px - f[2]) / dx if dx < 0 else BIG
                sy = (py - f[1]) / dy if dy > 0 else (py - f[3]) / dy if dy < 0 else BIG
                face = (0 if dx > 0 else 1) if sx <= sy else (2 if dy > 0 else 3)
            else:
                face = 1 if g == 1 else 0 if g == 2 else 2 if g == 4 else 3
            if face == 0:
                sh = f[0] - n[2]; n[0] += sh; n[2] += sh          # noqa: E702
            elif face == 1:
                sh = f[2] - n[0]; n[0] += sh; n[2] += sh          # noqa: E702
            elif face == 2:
                sh = f[1] - n[3]; n[1] += sh; n[3] += sh          # noqa: E702
            else:
                sh = f[3] - n[1]; n[1] += sh; n[3] += sh          # noqa: E702
            moved = True
        if self.overlap(eid, n) is not None:
            return 3
        e0['fin'] = [round(x * 8) / 8 for x in n]
        if not e0['status']:
            e0['box'] = list(n)
        return 2 if moved else 1


class CaveGame(MoveGame):
    """v3.3.4: an article in a shared world: the stage's lines (tools/cementoss_wallrun_test.py World) and every live
    block's collision (the cave's boxes: a slab's top drop-through) for its line tests, the cave (PyCave) for 0x3DB -
    0x3EF; its blast lines, status (0: no hit) and removal"""
    def __init__(self, cave, eid, world):
        MoveGame.__init__(self)
        self.cave, self.eid, self.world = cave, eid, world
        self.status = 0
        self.removed = False

    def cave_read(self, vid):
        return self.cave.read(self.eid, vid)

    def cave_write(self, vid, v):
        self.cave.write(self.eid, vid, v)

    def sys(self, sid, a):
        from cementoss_wallrun_test import World
        if sid == 0x17 and len(a) == 2 and a[0] == 0 and 0x0F0003DB <= a[1] <= 0x0F0003DF:
            return f2i(self.cave.read(self.eid, a[1]))
        if sid == 0x16 and a[0] == 0 and len(a) == 3 and 0x0F0003DB <= a[2] <= 0x0F0003DF:
            self.cave.write(self.eid, a[2], i2f(a[1]))
            return 0
        if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
            v = self.vars
            w = World()
            w.lines = list(self.world.lines)
            for _i, e in self.cave.live():
                b = e['box']
                n0 = len(w.lines)
                w.add_box(*b)
                if e['kind'] == 3:
                    w.lines[n0 + 1] = w.lines[n0 + 1][:6] + (True,)
            hit = w.ray(v.get(0x0F0003D0, 0.0), v.get(0x0F0003D1, 0.0), v.get(0x0F0003D2, 0.0),
                        v.get(0x0F0003D3, 0.0), i2f(a[1]) < 2.5)
            if hit:
                t, x, y, nx, ny = hit
                ln = math.hypot(v.get(0x0F0003D2, 0.0) - v.get(0x0F0003D0, 0.0),
                                v.get(0x0F0003D3, 0.0) - v.get(0x0F0003D1, 0.0))
                v.update({0x0F0003D4: 1.0, 0x0F0003D5: t * ln, 0x0F0003D6: x, 0x0F0003D7: y, 0x0F0003D9: nx,
                          0x0F0003DA: ny, 0x0F0003D8: 1.0 if ny >= 0.6 else (3.0 if ny <= -0.6 else 2.0)})
            else:
                v[0x0F0003D4] = 0.0
            return 0
        if sid == 0x18 and a == [0]:
            return self.status
        if sid == 0x21 and a == [0x9]:
            self.removed = True
            return 0
        if sid == 0x2C and len(a) == 1:
            return f2i({0: -240.0, 1: 240.0, 2: 200.0, 3: -150.0}[a[0]])
        return MoveGame.sys(self, sid, a)


def v334_tests(arts, check):
    """v3.3.4 (cem14): the blocks' hits from the executable's pass (an opponent's jab, smash and projectile damage a
    pillar, a slab and the stairs; his own x 2), and a second ball into a growing pillar (frames 1 / 10 / 30 of its rise,
    from the side and from above, and a ball the pillar has grown over): its block never overlaps the first one's full
    size"""
    from cementoss_wallrun_test import World
    src_dir = WSRC
    names = {n: names_of(os.path.join(src_dir, n + '.c')) for n in ('cemball', 'cempillar', 'cemslab', 'cemwall')}

    class Art:
        def __init__(self, art, cave, world, eid, **gl):
            self.vm = TVM(os.path.join(arts, art, art + '.mscsb'))
            self.g = CaveGame(cave, eid, world)
            self.vm.game = self.g
            self.vm.changes = []
            self.fns, self.gls = names[art]
            for k, v in gl.items():
                if k in self.gls:           # (cm_blk: v3.4.5's; an older build has none)
                    self.vm.g[self.gls[k]] = v if isinstance(v, int) else f2i(v)
            self.F('cm_start')

        def F(self, n, *a):
            return self.vm.call(self.vm.func(self.fns[n]), list(a))

        def G(self, n):
            return self.vm.g.get(self.gls[n], 0)

        def GF(self, n):
            return i2f(self.G(n))

        def step(self):
            for n in ('cm_t', 'cm_pt'):
                self.vm.g[self.gls[n]] = self.G(n) + 1
            self.F('cm_run')

    def floor(w):
        w.lines.append((-200.0, 0.0, 200.0, 0.0, 0.0, 1.0, False))

    # ---- 1. hits: a pillar, a slab, the stairs; an opponent's jab (3), smash (15), projectile (6); his own jab (2.7 x 2)
    out = []
    for name, art, gl, after in (
            ('pillar', 'cempillar', dict(cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0), 70),
            ('slab', 'cemslab', dict(cm_type=4, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0), 60),
            ('stairs', 'cemslab', dict(cm_type=6, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0), 20)):
        cave, w = PyCave(), World()
        floor(w)
        a = Art(art, cave, w, 1, **gl)
        a.g.vars[0x0F0000A0 + 8 * 3 + 2] = float(0x154)        # his status (the stairs build while he is in 0x154)
        a.g.vars[0x0F0000A0 + 8 * 3 + 5] = float(0x48)
        for f in range(after):
            if art == 'cemslab' and gl['cm_type'] == 6:
                a.g.vars[0x0F000343] = 101.0                    # building
            a.step()
        hp0 = a.GF('cm_hp')
        hps, owners = [], set()
        for d, own in ((3.0, 0.0), (15.0, 0.0), (6.0, 0.0), (0.0, 2.7)):
            if 1 not in cave.ents:
                break                                           # broken: its entry (collision) gone
            cave.ents[1]['dmg'] += d
            cave.ents[1]['own'] += own
            a.step()
            hps.append(round(a.GF('cm_hp'), 3))
            owners.add(cave.ents[1]['owner'] if 1 in cave.ents else 1)
        want = [round(hp0 - 3, 3), round(hp0 - 18, 3), round(hp0 - 24, 3), round(hp0 - 29.4, 3)]
        broke = a.G('cm_phase') == 2 and a.G('cm_broken') == 1
        out.append((name, hp0, hps, want, owners, broke))
        check(hps == want[:len(hps)] and owners == {1} and (broke if hp0 <= 29.4 else hps == want),
              'v3.3.4 hits on the %s (health %.2f): an opponent\'s jab 3, smash 15, projectile 6, his own jab 2.7 (x 2): '
              '%s (want %s); its owner (slot 0 + 1) told; broken when its health runs out: %s'
              % (name, hp0, hps, want, broke))
    # cracked at 2/3: a wall section (26.67) after one smash (15: 11.67 left, under 17.78)
    cave, w = PyCave(), World()
    floor(w)
    wall = Art('cemwall', cave, w, 1, cm_type=5, cm_surf=1 + 8 + 512 * 200, cm_x=0.0, cm_y=0.0, cm_slot=0)
    for _ in range(12):
        wall.step()
    cave.ents[1]['dmg'] += 15.0
    wall.step()
    check(abs(wall.GF('cm_hp') - (26.6667 - 15)) < 0.01 and wall.GF('cm_hp') <= wall.GF('cm_crack_hp') and
          not wall.G('cm_broken'), 'v3.3.4 a wall section hit by a smash (15 of 26.67): cracked (2/3), standing')
    cave.ents[1]['dmg'] += 12.0
    wall.step()
    wall.step()
    check(wall.G('cm_broken') == 1 and 1 not in cave.ents, 'v3.3.4 ... and broken by a 12 after it: its collision gone')
    # a pillar hit while it grows (v3.3.4: its hits from its first frame)
    cave, w = PyCave(), World()
    floor(w)
    p = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
    for _ in range(5):
        p.step()
    cave.ents[1]['dmg'] += 25.0
    p.step()
    check(p.G('cm_phase') == 2 and p.G('cm_broken') == 1, 'v3.3.4 a pillar hit for 25 while it grows (health 20): broken')

    # ---- 2. a second ball into a growing pillar
    def apart(a, b):
        return a[2] <= b[0] + 0.3 or b[2] <= a[0] + 0.3 or a[3] <= b[1] + 0.3 or b[3] <= a[1] + 0.3

    def scenario(at, sx, sy, aim, label, frames=140):
        cave, w = PyCave(), World()
        floor(w)
        first = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
        fin1 = list(cave.ents[1]['fin'])
        arts_, ball, second, req = [first], None, None, None
        fin3, worst = None, None
        for f in range(1, frames):
            if f == at:
                ball = Art('cemball', cave, w, 2, cm_type=1, cm_surf=aim, cm_x=sx, cm_y=sy, cm_slot=0)
                arts_.append(ball)
            for a_ in list(arts_):
                if a_.g.removed:
                    continue
                a_.step()
            if ball is not None and req is None:
                c = int(ball.g.vars.get(0x0F000340 + 4, 0.0) + 0.5)
                if c > 0:
                    surf = c // 256
                    req = (ball.g.vars.get(0x0F000345, 0.0), ball.g.vars.get(0x0F000346, 0.0), surf)
                    second = Art('cempillar', cave, w, 3, cm_type=3, cm_surf=surf % 16, cm_way=(surf // 16) % 32,
                                 cm_blk=surf // 512, cm_x=req[0], cm_y=req[1], cm_slot=0)
                    arts_.append(second)
                    ball.g.removed = True
                    fin3 = cave.ents[3]['fin'] if 3 in cave.ents else None
            if 3 in cave.ents and cave.ents[3]['status']:        # its collision every frame it has one
                b = cave.ents[3]['box']
                if worst is None or not apart(b, fin1):
                    worst = list(b)
        return label, fin3, req, fin1, worst

    res = []
    for at in (1, 10, 30):
        for (sx, sy, aim, way) in ((0.0, 110.0, -90, 'above'), (-60.0, 12.0, 0, 'the side'),
                                   (-45.0, 8.0, -12, 'the side, low'), (-20.0, 12.0, -60, 'the side, steeply down')):
            label, fin, req, fin1, box = scenario(at, sx, sy, aim, '%s at frame %d' % (way, at))
            res.append((label, fin, req))
            ok = fin is not None and apart(fin, fin1) and box is not None and apart(box, fin1)
            if way == 'above':
                ok &= abs(fin[1] - fin1[3]) < 0.2                   # on its full top
            what = 'out of the first one\'s full size'
            if req is not None and (req[2] % 16) == 1 and not (fin1[0] - 0.25 < req[0] < fin1[2] + 0.25):
                # v3.4.5: its ball met the rising top's corner, its centre past the pillar's side (the request, the foot
                # of its centre on that top's line, is outside the pillar's full size): made where its ball met it, not
                # moved (the user: "if there isn't room for a block, it should still be made but not warp"); overlapping
                # the first one's full size as it is (the cave's safety pass pushes fighters out)
                what = 'where its ball met the rising top (its base\'s middle outside the first one\'s full size: not moved)'
                ok = fin is not None and abs((fin[0] + fin[2]) * 0.5 - req[0]) < 0.2 and abs(fin[1] - req[1]) < 0.2
            check(ok, 'v3.3.4 a ball from %s into a pillar at frame %d of its rise: its pillar made (asked at %s) %s '
                  '%s: %s (its collision, every frame: %s)' % (way, at, req, what, [round(x, 2) for x in fin1],
                                                                 fin and [round(x, 2) for x in fin],
                                                                 box and [round(x, 2) for x in box]))
    # a ball the pillar has grown over (its start inside the rising box): meets the face it came in through
    for at in (10, 30):
        cave, w = PyCave(), World()
        floor(w)
        first = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
        for _ in range(at):
            first.step()
        top = cave.ents[1]['box'][3]
        ball = Art('cemball', cave, w, 2, cm_type=1, cm_surf=-20, cm_x=-4.0, cm_y=top - 3.0, cm_slot=0)
        for _ in range(6):
            ball.step()
            if ball.G('cm_phase') == 1:
                break
        req = (ball.GF('cm_rx'), ball.GF('cm_ry'), s32(ball.G('cm_rsurf')))
        check(ball.G('cm_phase') == 1 and req[2] in (1, 3) and req[1] > 0.5,
              'v3.3.4 a ball inside a pillar rising over it (frame %d, top %.1f) meets its face it came in through (%s), '
              'not the floor under it' % (at, top, req))
    # cm_take: the request's surface + 16 x its ball's flight
    cave, w = PyCave(), World()
    p = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
    g = p.g
    g.vars[0x0F000020] = 0.0
    g.vars[0x0F0000A0 + 8 * 3 + 5] = float(0x48)
    g.vars[0x0F000340] = 1.0
    g.vars[0x0F000340 + 0] = float(3 + 256 * 5)
    g.vars[0x0F000340 + 3] = float(1 + 16 * 5)
    p.F('cm_take')
    check((p.G('cm_surf'), p.G('cm_way')) == (1, 5), 'v3.3.4 cm_take: a pillar\'s parameter = its surface + 16 x its '
          'ball\'s flight (1 floor, 5: straight down): %s' % ((p.G('cm_surf'), p.G('cm_way')),))



C40, S40 = 0.76604444, 0.64278761


class UpSim:
    """v3.4.4: his up special as played: his MSC (status 0x154's main and loop), every stairs article it makes (cemslab
    code 6, its own MSC) and the world between them, frame by frame:
    - the stage: a floor at y 0 (x -200 .. 200; none with ledge=x: it ends there) and the stairs' ramp lines (CEM_OP 4:
      from (X0, Y0) to (X1, Y1), the belt + toward (X1, Y1), the newer made later);
    - the cave's hand-over (cem_ground, cem11 / cem17): a grounded fighter whose feet are from `lo` (cem16 -3, cem17
      -8.5) to 1.5 over a ramp's line within its ends + 0.5 is put on it (a newer ramp's only; not from a floor at that
      height);
    - on a line: the belt along it, his walk energy (3) X on top; past an end: onto a floor at that point (the ramp's
      foot on the floor), else (NOT the game's code, a model of its ground step, unconfirmed) with the stick's X
      pushing that way he walks off it (airborne), without it he stops at the end;
    - in the air: gravity 0.09 a frame (energy 1 on), landing on a line crossed from above; StatusModule(2, 0) (his
      attach) puts him on a line within 1 under his feet.
    The article sees his VAR_27, his position, his status (0x154 while in the move) as the game passes them"""
    def __init__(self, path, arts_dir, src, wsrc, exe='cem17', air=False, lr=1.0, ledge=None, y0=0.0):
        self.vm, self.g = v2_vm(path)
        self.fns, self.gls = names_of(src)
        self.afns, self.agls = names_of(os.path.join(wsrc, 'cemslab.c'))
        self.arts_dir = arts_dir
        self.lo = -8.5 if exe in ('cem17', 'cem18') else -3.0      # (cem18: cem17's ramps)
        self.ledge = ledge
        vm, g = self.vm, self.g
        vm.g[4] = 0x154
        g.lr = lr
        g.held = True
        g.track_pos = True
        self.x, self.y = 0.0, y0
        self.air = air
        self.vy = 0.0
        self.on = None if air else 'floor'
        g.vars[0x0F000000], g.vars[0x0F000001] = self.x, self.y
        self.sit()
        self.arts = []          # [vm, game, born]
        self.nsp = 0
        self.f = 0
        self.ended = None
        self.trace = []

    def sit(self):
        a = 0 if self.on is not None else 2
        self.vm.g[18] = self.vm.g[19] = a
        self.g.sit = a

    def floor_y(self, x):
        if self.ledge is not None and x > self.ledge:
            return None
        return 0.0 if -200.0 <= x <= 200.0 else None

    def ramps(self):
        out = []
        for i, (avm, ag, born) in enumerate(self.arts):
            if ag.vars.get('_op') == 4:
                v = ag.vars
                out.append(dict(id=i, x0=v.get(0x0F0003DB, 0.0), y0=v.get(0x0F0003DC, 0.0), x1=v.get(0x0F0003DD, 0.0),
                                y1=v.get(0x0F0003DE, 0.0), belt=v.get(0x0F0003E6, 0.0), born=born))
        return out

    @staticmethod
    def ly(r, x):
        if abs(r['x1'] - r['x0']) < 1e-6:
            return None
        return r['y0'] + (r['y1'] - r['y0']) * (x - r['x0']) / (r['x1'] - r['x0'])

    @staticmethod
    def inside(r, x, m=0.0):
        return min(r['x0'], r['x1']) - m <= x <= max(r['x0'], r['x1']) + m

    def main(self, stick=(0.0, 0.0)):
        self.g.vars[0x0F000260], self.g.vars[0x0F000111] = stick
        self.vm.call(self.vm.func(self.fns['cem_u_main']), [])
        self.spawned()

    def spawned(self):
        g = self.g
        while self.nsp < len(g.spawns):
            sp = g.spawns[self.nsp]
            self.nsp += 1
            if sp[0] != 8 or int(sp[1]) % 256 != 6:
                continue
            avm = TVM(os.path.join(self.arts_dir, 'cemslab', 'cemslab.mscsb'))
            ag = LineGame(self)
            avm.game = ag
            avm.changes = []
            S = lambda n, v: avm.g.__setitem__(self.agls[n], v if isinstance(v, int) else f2i(v))   # noqa: E731
            S('cm_type', 6)
            S('cm_surf', int(sp[4] + 0.5))
            S('cm_seq', int(sp[1]) // 256)
            S('cm_x', sp[2])
            S('cm_y', sp[3])
            S('cm_slot', 0)
            self.share(ag)
            avm.call(avm.func(self.afns['cm_start']), [])
            self.arts.append([avm, ag, len(self.arts)])

    def share(self, ag):
        ag.vars[0x0F000343] = self.g.vars.get(0x0F00031B, 0.0)
        ag.vars[0x0F000020], ag.vars[0x0F000021] = self.x, self.y
        ag.vars[0x0F0000A0 + 8 * 3 + 2] = float(0x154 if self.ended is None else 0)
        ag.vars[0x0F0000A0 + 8 * 3 + 5] = float(0x48)

    def step(self, stick=(0.0, 0.0), held=True):
        vm, g = self.vm, self.g
        self.f += 1
        g.held = held
        g.vars[0x0F000260], g.vars[0x0F000111] = stick
        n = len(vm.changes)
        if self.ended is None:
            g.mframe = self.f * 24.0 / 38.0
            nsit = len(getattr(g, 'situ', []))
            vm.call(vm.func(self.fns['cem_u_loop']), [])
            if len(getattr(g, 'situ', [])) > nsit and g.situ[-1] == 0 and self.on is None:
                self.attach()
            if len(vm.changes) > n:
                self.ended = vm.changes[-1]
            self.x, self.y = g.vars[0x0F000000], g.vars[0x0F000001]
            self.spawned()
        for avm, ag, _b in self.arts:
            if ag.removed:
                continue
            self.share(ag)
            ag.vars['_op'] = ag.vars.get('_op', 0)
            for nm in ('cm_t', 'cm_pt'):
                avm.g[self.agls[nm]] = avm.g.get(self.agls[nm], 0) + 1
            avm.call(avm.func(self.afns['cm_run']), [])
        self.physics(stick)
        g.vars[0x0F000000], g.vars[0x0F000001] = self.x, self.y
        self.sit()
        rs = self.ramps()
        under = None
        if isinstance(self.on, int):
            under = 0.0
        else:
            hs = [self.y - self.ly(r, self.x) for r in rs if self.inside(r, self.x) and self.ly(r, self.x) is not None
                  and self.y - self.ly(r, self.x) >= -0.05]
            under = min(hs) if hs else None
        self.trace.append(dict(f=self.f, x=self.x, y=self.y, on=self.on, motion=g.motion, ramps=rs,
                               v27=g.vars.get(0x0F00031B), under=under, ended=self.ended))
        return self.trace[-1]

    def attach(self):
        best = None
        for r in self.ramps():
            if self.inside(r, self.x, 0.5):
                ly = self.ly(r, min(max(self.x, min(r['x0'], r['x1'])), max(r['x0'], r['x1'])))
                if ly is not None and -1.0 <= self.y - ly <= 1.0 and (best is None or r['born'] > best[0]['born']):
                    best = (r, ly)
        if best:
            self.on, self.y, self.vy = best[0]['id'], best[1], 0.0

    def physics(self, stick):
        g = self.g
        rs = {r['id']: r for r in self.ramps()}
        # the cave's hand-over (each ramp's op)
        for r in sorted(rs.values(), key=lambda r_: r_['born']):
            if self.on is None or self.on == r['id'] or not self.inside(r, self.x, 0.5):
                continue
            ly = self.ly(r, self.x)
            if ly is None or not (self.lo <= self.y - ly <= 1.5):
                continue
            if isinstance(self.on, int):
                if self.on in rs and rs[self.on]['born'] > r['born']:
                    continue
            elif self.on == 'floor' and abs(ly - 0.0) < 0.2:
                continue
            self.on, self.y = r['id'], ly
        if isinstance(self.on, int) and self.on not in rs:
            self.on = None                                  # its line gone: he falls
        e3 = g.energy[3][0] if g.enabled.get(3, True) else 0.0
        if self.on is not None:
            if self.on == 'floor':
                nx = self.x + e3
                fy = self.floor_y(nx)
                if fy is None:
                    self.on = None
                    self.x = nx
                else:
                    self.x, self.y = nx, fy
                return
            r = rs[self.on]
            L = math.hypot(r['x1'] - r['x0'], r['y1'] - r['y0'])
            ux, uy = (r['x1'] - r['x0']) / L, (r['y1'] - r['y0']) / L
            nx = self.x + ux * r['belt'] + e3
            lo_x, hi_x = min(r['x0'], r['x1']), max(r['x0'], r['x1'])
            if lo_x <= nx <= hi_x:
                self.x, self.y = nx, self.ly(r, nx)
                return
            ex = hi_x if nx > hi_x else lo_x
            ey = self.ly(r, ex)
            fy = self.floor_y(ex)
            if fy is not None and abs(fy - ey) < 0.3:
                self.on, self.x, self.y = 'floor', nx, 0.0      # off its foot onto the floor it stands on
                return
            push = stick[0] * (1.0 if nx > hi_x else -1.0)
            if push > 0.3:
                self.on, self.x, self.y, self.vy = None, nx, ey, 0.0   # walked off its end
            else:
                self.x, self.y = ex, ey                         # stopped at its end
            return
        # airborne
        px, py = self.x, self.y
        if g.enabled.get(1, True):
            self.vy = max(self.vy - 0.09, -2.0)
        else:
            self.vy = 0.0
        self.y += self.vy
        self.x += e3
        cands = []
        fy0, fy1 = self.floor_y(px), self.floor_y(self.x)
        if fy0 is not None and fy1 is not None and py >= fy0 - 0.01 and self.y <= fy1:
            cands.append(('floor', fy1))
        for r in rs.values():
            if self.inside(r, self.x):
                a, b = self.ly(r, px), self.ly(r, self.x)
                if a is not None and py >= a - 0.01 and self.y <= b:
                    cands.append((r['id'], b))
        if cands:
            self.on, self.y = max(cands, key=lambda c: c[1])
            self.vy = 0.0


class LineGame(StairsGame):
    """a stairs article in UpSim's world: its line tests against the floor, its CEM_OP kept (4 live, 0 off)"""
    def __init__(self, sim):
        StairsGame.__init__(self)
        self.sim = sim

    def sys(self, sid, a):
        if sid == 0x16 and a[:1] == [0] and len(a) == 3 and a[2] == 0x0F0003DF:
            self.vars['_op'] = int(i2f(a[1]) + 0.5)
        if sid == 0x16 and a[:1] == [0] and len(a) == 3 and a[2] == 0x0F0003D4:
            v = self.vars
            x0, y0, x1, y1 = (v.get(0x0F0003D0 + k, 0.0) for k in range(4))
            v[0x0F0003D4] = 0.0
            if y0 > 0.0 >= y1 or y0 >= 0.0 > y1:
                t = y0 / (y0 - y1)
                x = x0 + (x1 - x0) * t
                if self.sim.floor_y(x) is not None:
                    v.update({0x0F0003D4: 1.0, 0x0F0003D5: t * math.hypot(x1 - x0, y1 - y0), 0x0F0003D6: x,
                              0x0F0003D7: 0.0, 0x0F0003D8: 1.0, 0x0F0003D9: 0.0, 0x0F0003DA: 1.0})
            return 0
        return StairsGame.sys(self, sid, a)


def u344_tests(path, arts_dir, check, src=None, wsrc=None, exe='cem17'):
    """v3.4.4 up special as played (UpSim: his MSC, the stairs' MSC, the stage and the cave's hand-over). The user:
    "This is what happens when holding up + forward. They should both cause Cementoss to walk up the stairs", "Holding
    just up allows Cementoss to walk up the stairs", "Holding no direction is also supposed to make Cementoss walk up
    the stairs", "The stairs also don't move with Cementoss unless odd inputs are used", "When holding down, the stairs
    are supposed to start spawning downward", "Holding special+up then down immediately causes the downward stairs to
    spawn right below the current stairs which forces Cementoss to fall in place until the stairs disappears", "Holding
    up then pressing backwards seems to move the stairs down but not keep Cementoss in the walking animation or make
    the stairs start spawning downwards"."""
    src = src or SRC
    wsrc = wsrc or WSRC
    SP = 13
    D = {'up': (0.0, 1.0), 'forward': (1.0, 0.0), 'up + forward': (0.71, 0.71), 'neutral': (0.0, 0.0),
         'down': (0.0, -1.0), 'back': (-1.0, 0.0), 'back + down': (-0.71, -0.71)}

    def run(seq, frames, air=False, y0=0.0, ledge=None):
        sim = UpSim(path, arts_dir, src, wsrc, exe, air=air, ledge=ledge, y0=y0)
        sim.main(seq(0))
        for f in range(1, frames + 1):
            sim.step(seq(f))
        return sim

    # ---- up / forward / up + forward / neutral: he walks up, the stairs building ahead of him under his feet
    for air in (False, True):
        for name in ('up', 'forward', 'up + forward', 'neutral'):
            st = D[name]
            sim = run(lambda f: (0.0, 1.0) if f <= SP else st, 110, air=air, y0=30.0 if air else 0.0)
            tr = [t for t in sim.trace if t['f'] > SP + 3]
            off = [t['f'] for t in tr if t['ended'] is None and (t['on'] is None or t['on'] == 'floor')]
            ys = [t['y'] for t in tr]
            lead = []
            for t in tr[:80]:
                r = [r_ for r_ in t['ramps'] if r_['born'] == 0]
                if r and t['on'] == r[0]['id']:
                    lead.append(round((r[0]['x1'] - t['x']) / C40, 2))
            ok = sim.ended is None and not off and ys[-1] - ys[0] > 30.0 and all(
                b >= a - 1e-6 for a, b in zip(ys, ys[1:])) and lead and min(lead) >= 4.0
            check(ok, 'v3.4.4 up special (%s), %s held: he walks up the stairs (on them every frame from his attach: '
                  'off them at %s; his Y up %.1f over %d frames, never down), their head ahead of his feet while they '
                  'build (at least %s along; 4 wanted)%s'
                  % ('air' if air else 'ground', name, off[:3], ys[-1] - ys[0], len(ys), min(lead) if lead else None,
                     '' if sim.ended is None else ', the move ended: %s' % (sim.ended,)))
            check(all(t['motion'] == 0xC for t in tr[2:60]), 'v3.4.4 up special (%s), %s held: his walk motion (0xC) '
                  'while he walks: %s' % ('air' if air else 'ground', name, sorted({hex(t['motion']) for t in tr[2:60]})))
    # ---- down / back / back + down after up, at the first walk frame, after 1, 2, 3 steps and mid-flight: the stairs
    # turn downward from their head under his feet, he walks down them (Y down, X on his way), never left above a step
    for air in (False, True):
        for name in ('down', 'back', 'back + down'):
            for at, what in ((SP + 4, 'at his first walk frame'), (SP + 9, 'after 1 step'), (SP + 14, 'after 2 steps'),
                             (SP + 19, 'after 3 steps'), (SP + 50, 'mid-flight')):
                st = D[name]
                sim = run(lambda f: (0.0, 1.0) if f < at else st, at + (100 if at > SP + 30 else 60), air=air,
                          y0=60.0 if air else 0.0)
                pre = [t for t in sim.trace if t['f'] == at - 1][0]
                old = [r for r in pre['ramps'] if r['born'] == 0]
                news = [a for a in sim.arts if a[2] > 0]
                ok = bool(news) and bool(old)
                msg = []
                if ok:
                    top = (i2f(news[0][0].g.get(sim.agls['cm_x'], 0)), i2f(news[0][0].g.get(sim.agls['cm_y'], 0)))
                    later = [t for t in sim.trace if t['f'] >= at]
                    o_now = [r for r in sim.trace[-1]['ramps'] if r['born'] == 0]
                    head = old[0]['y1']
                    ok &= abs(top[0] - pre['x']) < 1.6 and top[1] <= head + 0.1 and abs(top[1] - pre['y']) < 1.0
                    # the old flight: its foot and slope unchanged (its part ahead of him taken back)
                    if o_now:
                        ok &= abs(o_now[0]['x0'] - old[0]['x0']) < 1e-3 and abs(o_now[0]['y0'] - old[0]['y0']) < 1e-3
                    walk = [t for t in later if t['ended'] is None and t['on'] != 'floor']
                    down = [t for t in walk if isinstance(t['on'], int) and t['on'] != 0]
                    floor = [t for t in later if t['on'] == 'floor']
                    ok &= (len(down) >= 3 or bool(floor) and len(down) >= 1) and all(
                        b['y'] < a['y'] - 0.3 and b['x'] > a['x'] for a, b in zip(down, down[1:]))
                    hover = [t['f'] for t in walk if t['under'] is not None and t['under'] > 0.3]
                    air_ = [t['f'] for t in walk if t['on'] is None]
                    ok &= not hover and not air_
                    # never inside the old stairs: their steps ahead of him (over the new ones' line) taken back
                    # (v3.4.3 left them: his feet walked down into their body, which the game's collision holds him on)
                    buried = [t['f'] for t in walk if any(
                        r['id'] != t['on'] and sim.inside(r, t['x'], -0.05) and sim.ly(r, t['x']) is not None and
                        0.3 < sim.ly(r, t['x']) - t['y'] < 6.0 for r in t['ramps'])]
                    ok &= not buried
                    ok &= all(t['motion'] == 0xC for t in walk)
                    # down to the floor: the ride over there (his wait), not walking in place in the move until let go
                    stuck = bool(floor) and (sim.ended is None or sim.ended and
                                             [t['f'] for t in sim.trace if t['ended']][0] - floor[0]['f'] > 20)
                    ok &= not stuck
                    msg = ['new top %s (his feet %s, old head %.2f)' % (tuple(round(v, 2) for v in top),
                                                                        (round(pre['x'], 2), round(pre['y'], 2)), head),
                           'walked down %d frames' % len(down), 'above a step at %s' % hover[:3],
                           'in the air at %s' % air_[:3],
                           'inside the old stairs at %s' % buried[:3], 'walk motion %s' % sorted({hex(t['motion']) for t in walk}),
                           'on the floor from %s' % (floor[0]['f'] if floor else None),
                           'left walking in place on the floor' if stuck else 'end %s' % (sim.ended,)]
                check(ok, 'v3.4.4 up special (%s), up then %s %s: new stairs down from the head under his feet, the old '
                      'ones\' foot kept, he walks down them (Y down, X his way), his walk, never above a step, in the air or '
                      'inside the old ones; reaching the floor, the move over (not walking in place): %s' % ('air' if air else 'ground', name, what,
                                                                    '; '.join(msg) or 'no new stairs'))
    # ---- down then up again: new stairs up from his feet, he walks up
    sim = run(lambda f: (0.0, 1.0) if f < SP + 40 else (0.0, -1.0) if f < SP + 55 else (0.0, 1.0), SP + 90, air=True,
              y0=60.0)
    t1 = [t for t in sim.trace if t['f'] == SP + 54][0]
    t2 = sim.trace[-1]
    gens = [a[2] for a in sim.arts]
    check(len(gens) >= 3 and t2['y'] > t1['y'] + 5.0 and isinstance(t2['on'], int) and sim.ended is None,
          'v3.4.4 up special: up, down, then up again: new stairs up from his feet (flights %d), he walks up them '
          '(Y %.1f -> %.1f)' % (len(gens), t1['y'], t2['y']))


def v344_place_tests(arts, check):
    """v3.4.4 (the user: "blocks that are thrown under each other teleport to the top rather than growing where it's
    thrown"; "The neutral special in the clip was thrown directly at the floor under Cementoss"; "The same bug applies to
    down special too"): a ball thrown at the floor beside a pillar (grown, or still growing) makes its pillar / slab on
    that floor (flush with the pillar's side), not on the pillar's top; a ball at the floor under a block grows up to it;
    a ball onto a pillar's top (or into a growing pillar's rise) still stacks on its full top"""
    from cementoss_wallrun_test import World
    src_dir = WSRC
    names = {n: names_of(os.path.join(src_dir, n + '.c')) for n in ('cemball', 'cempillar', 'cemslab')}

    class Art:
        def __init__(self, art, cave, world, eid, **gl):
            self.vm = TVM(os.path.join(arts, art, art + '.mscsb'))
            self.g = CaveGame(cave, eid, world)
            self.vm.game = self.g
            self.vm.changes = []
            self.fns, self.gls = names[art]
            for k, v in gl.items():
                if k in self.gls:           # (cm_blk: v3.4.5's; an older build has none)
                    self.vm.g[self.gls[k]] = v if isinstance(v, int) else f2i(v)
            self.F('cm_start')

        def F(self, n, *a):
            return self.vm.call(self.vm.func(self.fns[n]), list(a))

        def G(self, n):
            return self.vm.g.get(self.gls[n], 0)

        def step(self):
            for n in ('cm_t', 'cm_pt'):
                self.vm.g[self.gls[n]] = self.G(n) + 1
            self.F('cm_run')

    def throw(first_kw, grow, sx, sy, aim, art='cempillar', typ=3, ceiling=None):
        """the first block (grown `grow` frames), then a ball from (sx, sy) at `aim` degrees: the second block's full
        size (made from the ball's request), the first's, the request"""
        cave, w = PyCave(), World()
        w.lines.append((-200.0, 0.0, 200.0, 0.0, 0.0, 1.0, False))
        if ceiling is not None:
            w.lines.append((200.0, ceiling, -200.0, ceiling, 0.0, -1.0, False))
        first = Art('cempillar', cave, w, 1, **first_kw)
        for _ in range(grow):
            first.step()
        ball = Art('cemball', cave, w, 2, cm_type=1, cm_surf=aim, cm_x=sx, cm_y=sy, cm_slot=0)
        req = None
        for _ in range(120):
            first.step()
            ball.step()
            c = int(ball.g.vars.get(0x0F000340 + 4, 0.0) + 0.5)
            if c > 0:
                surf = c // 256
                req = (ball.g.vars.get(0x0F000345, 0.0), ball.g.vars.get(0x0F000346, 0.0), surf)
                break
        if req is None:
            return None, list(cave.ents[1]['fin']), None
        Art(art, cave, w, 3, cm_type=typ, cm_surf=req[2] % 16, cm_way=(req[2] // 16) % 32, cm_blk=req[2] // 512,
            cm_x=req[0], cm_y=req[1], cm_slot=0)
        fin = cave.ents[3]['fin'] if 3 in cave.ents and cave.ents[3]['fin'] and cave.ents[3]['fin'][0] > -9e4 else None
        return fin, list(cave.ents[1]['fin']), req

    def r(b):
        return b and [round(x, 2) for x in b]

    def apart(a, b):
        return a[2] <= b[0] + 0.3 or b[2] <= a[0] + 0.3 or a[3] <= b[1] + 0.3 or b[3] <= a[1] + 0.3

    floor_p = dict(cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
    for grow, what in ((140, 'grown'), (10, 'growing (frame 10)')):
        for side in (-1, 1):
            for off in (8.0, 14.0):
                # the ball straight down at the floor, its point `off` past the pillar's side (clear of its corner by
                # more than the ball's size: closer, the ball meets the pillar's top corner and stacks on it)
                cave = None
                # v3.4.5: at the spot, overlapping the pillar as it is (v3.4.4 slid it flush with the pillar's side)
                fin, fin1, req = throw(floor_p, grow, side * (fin_half(floor_p) + off), 30.0, -90)
                ok = fin is not None and abs(fin[1]) < 0.2 and fin[3] < fin1[3] + 0.5 and \
                    abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5
                check(ok, 'v3.4.4 / v3.4.5 a ball straight down at the floor %.0f %s of a %s pillar %s: its pillar on '
                      'that floor (bottom 0) where the ball met it (overlapping the pillar as it is: v3.4.5), not on its '
                      'top: %s (request %s)' % (off, 'left' if side < 0 else 'right', what, r(fin1), r(fin),
                                                req and r(req[:2])))
                fin, fin1, req = throw(floor_p, grow, side * (fin_half(floor_p) + off), 30.0, -90, 'cemslab', 4)
                ok = fin is not None and fin[1] < 0.5 and fin[3] < 10.0 and abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5
                check(ok, 'v3.4.4 / v3.4.5 ... the down special\'s slab from the same ball (%.0f %s of the %s pillar): on '
                      'that floor where the ball met it: %s' % (off, 'left' if side < 0 else 'right', what, r(fin)))
    # under a block: a pillar hanging from a ceiling 70 up (its bottom 23 up); a ball straight down at the floor under it
    for grow in (140, 5):
        cave_kw = dict(cm_type=3, cm_surf=4, cm_x=0.0, cm_y=70.0, cm_slot=0)
        fin, fin1, req = throw(cave_kw, grow, 1.0, 10.0, -90, ceiling=70.0)
        ok = fin is not None and fin1[1] > 10 and abs(fin[1]) < 0.2 and abs(fin[3] - fin1[1]) < 0.3 and \
            abs((fin[0] + fin[2]) / 2 - 1.0) < 0.5
        check(ok, 'v3.4.4 a ball at the floor under a pillar hanging from a ceiling (%s, %d frames): its pillar grows '
              'from that floor up to the hanging one\'s bottom: %s' % (r(fin1), grow, r(fin)))
    # kept: a ball straight down onto a pillar's top / into its rise stacks on its full top
    for grow in (140, 10, 1):
        fin, fin1, req = throw(floor_p, grow, 2.0, 120.0, -90)
        check(fin is not None and abs(fin[1] - fin1[3]) < 0.2 and apart(fin, fin1),
              'v3.4.4 kept: a ball straight down onto a pillar (%d frames grown) stacks on its full top %s: %s'
              % (grow, r(fin1), r(fin)))



def v345_place_tests(arts, check):
    """v3.4.5 (the user: "the Cement block fix didn't seem to work for them teleporting vertically"; "if there isn't room
    for a block, it should still be made but not warp"; "it's ok if it 'traps fighters' as long as they get pushed out of
    it"): every block is made where its ball met the surface it hit, never moved to another block's top unless the ball
    hit that top, never slid; with no room it is still made (overlapping); a pillar with a block straight ahead is limited
    to it. The user's clip (blockvid2) as a layout: a pillar P on the floor, a pillar out of P's right side at head height
    bridging over the floor beside it (the "slab"), him under it. Wall sections (side special) the same: made where they
    stand with their v3.4.2 hitbox, beside / over another block and on a stack"""
    from cementoss_wallrun_test import World
    names = {n: names_of(os.path.join(WSRC, n + '.c')) for n in ('cemball', 'cempillar', 'cemslab', 'cemwall')}

    class Art:
        def __init__(self, art, cave, world, eid, **gl):
            self.vm = TVM(os.path.join(arts, art, art + '.mscsb'))
            self.g = CaveGame(cave, eid, world)
            self.vm.game = self.g
            self.vm.changes = []
            self.fns, self.gls = names[art]
            for k, v in gl.items():
                if k in self.gls:
                    self.vm.g[self.gls[k]] = v if isinstance(v, int) else f2i(v)
            self.F('cm_start')

        def F(self, n, *a):
            return self.vm.call(self.vm.func(self.fns[n]), list(a))

        def G(self, n):
            return self.vm.g.get(self.gls[n], 0)

        def step(self):
            for n in ('cm_t', 'cm_pt'):
                self.vm.g[self.gls[n]] = self.G(n) + 1
            self.F('cm_run')

    def r(b):
        return b and [round(x, 2) for x in b]

    def world():
        w = World()
        w.lines.append((-300.0, 0.0, 300.0, 0.0, 0.0, 1.0, False))
        return w

    def grow(blocks, n=140):
        for _ in range(n):
            for b in blocks:
                b.step()

    def throw(cave, w, blocks, sx, sy, aim, art='cempillar', typ=3, eid=20):
        """a ball from (sx, sy) at `aim` degrees, the other blocks live: its block's full size and its request"""
        ball = Art('cemball', cave, w, eid, cm_type=1, cm_surf=aim, cm_x=sx, cm_y=sy, cm_slot=0)
        req = None
        for _ in range(120):
            for b in blocks:
                b.step()
            ball.step()
            c = int(ball.g.vars.get(0x0F000340 + 4, 0.0) + 0.5)
            if c > 0:
                surf = c // 256
                req = (ball.g.vars.get(0x0F000345, 0.0), ball.g.vars.get(0x0F000346, 0.0), surf)
                break
        if req is None:
            return None, None, None
        new = Art(art, cave, w, eid + 1, cm_type=typ, cm_surf=req[2] % 16, cm_way=(req[2] // 16) % 32,
                  cm_blk=req[2] // 512, cm_x=req[0], cm_y=req[1], cm_slot=0)
        e = cave.ents.get(eid + 1)
        fin = e['fin'] if e and e['fin'] and e['fin'][0] > -9e4 else None
        return fin, req, new

    def on_top_of(fin, others):         # its base on another block's top (that block's id), else None
        for i, f in others.items():
            if f and abs(fin[1] - f[3]) < 0.5 and fin[0] < f[2] - 0.3 and fin[2] > f[0] + 0.3:
                return i
        return None

    def at_spot(fin, req):              # its base on the surface its ball met, at the spot (a wall: lifted out of a floor
        surf = req[2] % 16              # by half its width at most)
        if surf == 1:
            return abs(fin[1] - req[1]) < 0.5 and abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5
        if surf == 4:
            return abs(fin[3] - req[1]) < 0.5 and abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5
        cy = (fin[1] + fin[3]) / 2
        return min(abs(fin[0] - req[0]), abs(fin[2] - req[0])) < 0.5 and req[1] - 0.5 <= cy <= \
            max(req[1], (fin[3] - fin[1]) / 2) + 0.6

    def fins(cave, ids):
        return {i: list(cave.ents[i]['fin']) for i in ids if i in cave.ents and cave.ents[i]['fin']}

    def layout():
        """P: a pillar on the floor (x -15.5 .. 15.5, 47 tall); S: a pillar out of P's right side at height 32, grown
        (its underside 16.5 up: head height), bridging over the floor right of P"""
        cave, w = PyCave(), world()
        p = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
        grow([p])
        sb = Art('cempillar', cave, w, 2, cm_type=3, cm_surf=2, cm_x=cave.ents[1]['fin'][2], cm_y=32.0, cm_slot=0)
        grow([p, sb])
        return cave, w, [p, sb]

    # ---- 1. the clip's layout
    cave, w, blocks = layout()
    P, SB = fins(cave, (1, 2))[1], fins(cave, (1, 2))[2]
    check(P[3] > 40 and SB[0] >= P[2] - 0.3 and 10 < SB[1] < 20 and SB[2] > 50,
          'v3.4.5 the clip\'s layout: a pillar P %s and a pillar out of its right side at head height %s' % (r(P), r(SB)))
    # a. a ball straight down at the floor under the bridge (him under it): on that floor, limited to the bridge
    for x in (30.0, 40.0):
        cave, w, blocks = layout()
        fin, req, _n = throw(cave, w, blocks, x, 12.0, -90)
        others = fins(cave, (1, 2))
        ok = fin is not None and abs(fin[1]) < 0.5 and abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5 and \
            on_top_of(fin, others) is None and abs(fin[3] - max(others[2][1], fin[1] + 4.0)) < 0.5
        check(ok, 'v3.4.5 clip: a ball straight down at the floor at x %.0f under the bridge %s: its pillar on that floor '
              'where the ball met it (request %s), limited to the bridge\'s underside, on no block\'s top: %s'
              % (x, r(others[2]), r(req[:2]), r(fin)))
    # b. at the floor touching P's side (the ball against its face as it lands): on that floor, at the spot, overlapping P
    for x in (P[2] + 6.0, P[2] + 10.0):
        cave, w, blocks = layout()
        fin, req, _n = throw(cave, w, blocks, x, 12.0, -90)
        others = fins(cave, (1, 2))
        ok = fin is not None and abs(fin[1]) < 0.5 and abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5 and \
            on_top_of(fin, others) is None and fin[3] < others[2][1] + 0.5
        check(ok, 'v3.4.5 clip: a ball straight down at the floor %.0f from P\'s side (its body overlaps P): on that '
              'floor at the spot (request %s), overlapping P as it is, not on P\'s or the bridge\'s top: %s'
              % (x - P[2], r(req[:2]), r(fin)))
    # c. against P's side under the bridge (the ball thrown left at it): out of P's side at that height, overlapping the
    # bridge as it is (v3.4.4 slid it up / down along P's side past the bridge: the vertical warp)
    for sx, y in ((45.0, 6.0), (30.0, 4.0)):
        cave, w, blocks = layout()
        fin, req, _n = throw(cave, w, blocks, sx, y, 180)
        others = fins(cave, (1, 2))
        ok = fin is not None and req[2] % 16 in (2, 3) and abs(fin[0] - P[2]) < 0.5 and \
            (fin[1] + fin[3]) / 2 >= req[1] - 0.5 and (fin[1] + fin[3]) / 2 <= max(req[1], (fin[3] - fin[1]) / 2) + 0.6
        check(ok, 'v3.4.5 clip: a ball thrown left at P\'s side %.0f up, under the bridge: its pillar out of P\'s side '
              'at the ball\'s height (request %s; lifted out of the floor only), overlapping the bridge %s as it is: %s'
              % (y, r(req[:2]), r(others[2]), r(fin)))
    # ---- 2. two blocks overlapping the landing spot (18 apart: no room for a 31-wide pillar), and a steep ball
    for kind_, art_, typ_ in (('pillar', 'cempillar', 3), ('slab', 'cemslab', 4)):
        cave, w = PyCave(), world()
        a = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=-24.5, cm_y=0.0, cm_slot=0)
        b = Art('cempillar', cave, w, 2, cm_type=3, cm_surf=1, cm_x=24.5, cm_y=0.0, cm_slot=0)
        grow([a, b])
        fin, req, _n = throw(cave, w, [a, b], 0.0, 30.0, -90, art_, typ_)
        others = fins(cave, (1, 2))
        ok = fin is not None and abs(fin[1]) < 0.5 and abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5 and \
            on_top_of(fin, others) is None
        check(ok, 'v3.4.5 no room: a ball straight down between two pillars 18 apart %s / %s: its %s made on the floor '
              'at the spot, overlapping both (not skipped, not moved): %s' % (r(others[1]), r(others[2]), kind_, r(fin)))
    for aim in (-70, -110, -80):
        cave, w = PyCave(), world()
        a = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
        grow([a])
        sx = 20.0 if aim < -90 else -20.0
        fin, req, _n = throw(cave, w, [a], sx + (8.0 if aim < -90 else -8.0), 75.0, aim)
        others = fins(cave, (1,))
        met = req and ('the pillar\'s top' if req[2] % 16 == 1 and req[1] > 1 else 'the floor' if req[2] % 16 == 1
                       else 'the pillar\'s side' if req[2] % 16 in (2, 3) else 'surface %d' % (req[2] % 16))
        ok = fin is not None and at_spot(fin, req) and (req[1] > 1 or on_top_of(fin, others) is None)
        check(ok, 'v3.4.5 a steep ball (%d degrees) at a pillar\'s top corner %s: made where it met its surface '
              '(request %s: %s), never moved across or onto the pillar: %s' % (aim, r(others[1]), req and r(req[:2]),
                                                                              met, r(fin)))
    # ---- 3. only what the ball hit is stacked on: onto a pillar's top (grown / growing), and a slab onto a slab
    for g_ in (140, 10):
        cave, w = PyCave(), world()
        a = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
        grow([a], g_)
        fin, req, _n = throw(cave, w, [a], 3.0, 120.0, -90)
        f1 = list(cave.ents[1]['fin'])
        check(fin is not None and abs(fin[1] - f1[3]) < 0.3 and req[2] // 512 == 1 and
              abs((fin[0] + fin[2]) / 2 - req[0]) < 0.5,
              'v3.4.5 kept: a ball onto a pillar\'s top (%d frames grown; the ball met it: request flag 512) stacks on its '
              'full top %s, straight up from the spot: %s' % (g_, r(f1), r(fin)))
    # ---- 4. wall sections (side special): made where they stand, their v3.4.2 hitbox (16.67, angle 40, KBG 76, BKB 34,
    # radius half the section, base to top) every rising frame, beside / over another block, after a ball's pillar, and on
    # a stack (on a pillar's top)
    def wall_at(cave, w, blocks, x, y, eid=30):
        sec = Art('cemwall', cave, w, eid, cm_type=5, cm_surf=1 + 8 + 512 * 200, cm_x=x, cm_y=y, cm_slot=0, cm_seq=1)
        hits = []
        for f in range(1, 9):
            for b in blocks:
                b.step()
            sec.g.attacks, sec.g.posture = [], []
            sec.step()
            hb = [h for h in sec.g.attacks if h[0] == 0x272C]
            pos = [p_ for p_ in sec.g.posture if p_[:1] == [3]]
            if hb and pos:
                h = hb[-1]
                hits.append((round(i2f(h[4]), 2), h[5], h[6], h[8], round(i2f(h[9]), 3), round(i2f(pos[-1][1]), 2),
                             round(i2f(pos[-1][2]) + i2f(h[11]), 2), round(i2f(pos[-1][2]) + i2f(h[42]), 2)))
            else:
                hits.append(None)
        return sec, hits

    half = 330.0 * 0.13048 * 0.625 * 0.6 * 0.5

    def wall_ok(hits, x, y):
        return len(hits) == 8 and all(h is not None and h[0] == 16.67 and h[1:4] == [40, 76, 34] or
                                      h is not None and h[:4] == (16.67, 40, 76, 34) for h in hits) and \
            all(abs(h[4] - half) < 0.05 and abs(h[5] - x) < 0.05 and abs(h[6] - y) < 1.0 and h[7] > h[6] for h in hits)

    cases = []
    cave, w = PyCave(), world()
    a = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
    grow([a])
    f1 = list(cave.ents[1]['fin'])
    cases.append(('beside a pillar, overlapping its side', cave, w, [a], f1[2] + half * 0.5, 0.0))
    cave, w = PyCave(), world()
    a = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
    grow([a])
    cases.append(('over a pillar (its middle)', cave, w, [a], 0.0, 0.0))
    cave, w = PyCave(), world()
    a = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
    grow([a])
    cases.append(('on a stack (on a pillar\'s top)', cave, w, [a], 0.0, cave.ents[1]['fin'][3]))
    cave, w = PyCave(), world()
    a = Art('cempillar', cave, w, 1, cm_type=3, cm_surf=1, cm_x=0.0, cm_y=0.0, cm_slot=0)
    grow([a])
    fin, req, nb = throw(cave, w, [a], 40.0, 30.0, -90)
    blocks = [a] + ([nb] if nb else [])
    grow(blocks, 20)
    cases.append(('after a ball\'s pillar (thrown at the floor beside one), overlapping it', cave, w, blocks,
                  (fin[0] if fin else 40.0) + 2.0, 0.0))
    cases.append(('on the open floor', PyCave(), world(), [], 100.0, 0.0))
    for what, cave, w, blocks, x, y in cases:
        sec, hits = wall_at(cave, w, blocks, x, y)
        check(wall_ok(hits, x, y), 'v3.4.5 a wall section %s at (%.1f, %.1f): made where it stands with its v3.4.2 '
              'hitbox every rising frame (16.67 %%, 40, KBG 76, BKB 34, radius %.3f, from its base up): %s'
              % (what, x, y, half, hits[:2] + ['...'] + hits[-1:] if hits else hits))


def fin_half(kw):
    return 30.99 * 0.5                  # half a pillar's width (its full size: 31 across)


def v335_tests(path, check, stage_root=None):
    """v3.3.5 (the user: "make cement formable over platforms and follow the platform", "If the platform disappears,
    the block should break as if it wasn't on the ground", "The gamma slabs should still be the exception to the ground
    rule"): the articles' MSC against a line-test world whose lines move (a moving platform) or go, with cem15's
    CEM_PLAT / CEM_PDX / CEM_PDY modelled as tools/cementoss_cave.c does them (the line at the block's base face, found
    from 0.3 inside it to 4 past it, drop-through lines in, its own box passed over; the point's move since the last
    read; 2 once the line is gone). Battlefield's left platform (its lvd) carried 0.5 right / 0.2 up a frame: a pillar,
    a slab and a wall section on it ride it, never break while it is there; it taken away: the pillar and the section
    break at once (no 6-frame wait), the slab stays; on the main floor (not moving) nothing moves. And his MSC's beta
    floor probe: a drop-through platform under his base is a floor (cem_b_floor), one over his feet is not"""
    from cementoss_wallrun_test import World
    arts = os.path.dirname(path)
    src_dir = WSRC

    def ray(lines, ax, ay, bx, by):         # the nearest line met from its front (drop-through in): (index, x, y)
        best = None
        for i, ln in enumerate(lines):
            if ln is None:
                continue
            x0, y0, x1, y1, nx, ny, _p = ln
            dx, dy = bx - ax, by - ay
            if dx * nx + dy * ny >= 0:
                continue
            ex, ey = x1 - x0, y1 - y0
            den = dx * ey - dy * ex
            if abs(den) < 1e-9:
                continue
            t = ((x0 - ax) * ey - (y0 - ay) * ex) / den
            u = ((x0 - ax) * dy - (y0 - ay) * dx) / den
            if 0 <= t <= 1 and 0 <= u <= 1 and (best is None or t < best[0]):
                best = (t, i, ax + dx * t, ay + dy * t)
        return best and best[1:]

    class PlatGame(MoveGame):
        def __init__(self, world):
            MoveGame.__init__(self)
            self.world = world              # .lines: a list (None: a line gone)
            self.own = []
            self.box = None
            self.fin = None
            self.pl = None                  # [way, line index, t, px, py] (index None: not found)

        def cave_write(self, vid, v):
            if vid == 0x0F0003F0:
                self.pl = [int(v + 0.5), None, 0.0, 0.0, 0.0] if v > 0.5 else None
            elif vid == 0x0F0003ED:
                self.fin = tuple(self.vars.get(0x0F0003DB + k, 0.0) for k in range(4))

        def cave_read(self, vid):
            if vid == 0x0F0003F0:
                self.vars[0x0F0003F1] = self.vars[0x0F0003F2] = 0.0
                p = self.pl
                if not p:
                    return 0.0
                if p[1] == 'gone':
                    return 2.0
                lines = self.world.lines
                if p[1] is None:
                    b = self.box or self.fin
                    if not b:
                        return 0.0
                    way = p[0]
                    fx = b[0] if way == 2 else b[2] if way == 3 else (b[0] + b[2]) / 2
                    fy = b[1] if way == 1 else b[3] if way == 4 else (b[1] + b[3]) / 2
                    d = {1: (0, -1), 2: (-1, 0), 3: (1, 0), 4: (0, 1)}[way]
                    hit = ray(lines, fx - d[0] * 1.5, fy - d[1] * 1.5, fx + d[0] * 4, fy + d[1] * 4)
                    if not hit:
                        return 0.0
                    i, hx, hy = hit
                    x0, y0, x1, y1 = lines[i][:4]
                    l2 = (x1 - x0) ** 2 + (y1 - y0) ** 2
                    t = min(1.0, max(0.0, ((hx - x0) * (x1 - x0) + (hy - y0) * (y1 - y0)) / l2)) if l2 else 0.0
                    p[1:] = [i, t, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t]
                    inset = 0.02 if self.box else 0.0       # the snap: its face back on the line (more than 0.1 off)
                    gap = {1: p[4] + inset - b[1], 4: p[4] - inset - b[3], 2: p[3] + inset - b[0],
                           3: p[3] - inset - b[2]}[way]
                    sunk = gap if way in (1, 2) else -gap       # v3.3.6 (cem16): sunk in its line at all: snapped
                    if sunk > 0.005 or sunk < -0.1:
                        self.vars[0x0F0003F1 if way in (2, 3) else 0x0F0003F2] = gap
                    return 1.0
                ln = lines[p[1]]
                if ln is None:
                    p[1] = 'gone'
                    return 2.0
                qx, qy = ln[0] + (ln[2] - ln[0]) * p[2], ln[1] + (ln[3] - ln[1]) * p[2]
                self.vars[0x0F0003F1], self.vars[0x0F0003F2] = qx - p[3], qy - p[4]
                p[3], p[4] = qx, qy
                return 1.0
            if vid in (0x0F0003F1, 0x0F0003F2):
                return self.vars.get(vid, 0.0)
            return _v2_cave_read(self, vid)

        def sys(self, sid, a):
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003DF:
                v = i2f(a[1])
                self.vars[0x0F0003DF] = v
                if v > 0.5:
                    self.box = tuple(self.vars.get(0x0F0003DB + k, 0.0) for k in range(4))
                    w = World()
                    w.add_box(*self.box)
                    self.own = w.lines
                else:
                    self.own, self.box = [], None
                return 0
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
                v = self.vars
                w = World()
                w.lines = [l_ for l_ in self.world.lines if l_ is not None] + self.own
                hit = w.ray(v.get(0x0F0003D0, 0.0), v.get(0x0F0003D1, 0.0), v.get(0x0F0003D2, 0.0),
                            v.get(0x0F0003D3, 0.0), i2f(a[1]) < 2.5)
                if hit:
                    t, x, y, nx, ny = hit
                    ln = math.hypot(v.get(0x0F0003D2, 0.0) - v.get(0x0F0003D0, 0.0),
                                    v.get(0x0F0003D3, 0.0) - v.get(0x0F0003D1, 0.0))
                    v.update({0x0F0003D4: 1.0, 0x0F0003D5: t * ln, 0x0F0003D6: x, 0x0F0003D7: y, 0x0F0003D9: nx,
                              0x0F0003DA: ny, 0x0F0003D8: 1.0 if ny >= 0.6 else (3.0 if ny <= -0.6 else 2.0)})
                else:
                    v[0x0F0003D4] = 0.0
                return 0
            return MoveGame.sys(self, sid, a)

    dumps = {}

    def block(art, typ, x, y, surf, world, frames, move=None, gone_at=None, dump=None):
        """move: (line indexes, vx, vy) each frame; gone_at: those lines taken away then. -> (frame broken, frame
        removed, its box's X0 / Y0 per frame)"""
        vm = TVM(os.path.join(arts, art, art + '.mscsb'))
        vm.game = g = PlatGame(world)
        vm.changes = []
        fns, gls = names_of(os.path.join(src_dir, art + '.c'))
        F = lambda n, *a_: vm.call(vm.func(fns[n]), list(a_))  # noqa: E731
        vm.g[gls['cm_type']] = typ
        vm.g[gls['cm_surf']] = surf
        vm.g[gls['cm_x']] = f2i(x)
        vm.g[gls['cm_y']] = f2i(y)
        vm.g[gls['cm_live']] = 0
        F('cm_start')
        broke = gone = None
        boxes = []
        for f in range(1, frames):
            if move and (gone_at is None or f < gone_at):
                for i in move[0]:
                    x0, y0, x1, y1, nx, ny, pas = world.lines[i]
                    world.lines[i] = (x0 + move[1], y0 + move[2], x1 + move[1], y1 + move[2], nx, ny, pas)
            if gone_at and f == gone_at:
                for i in move[0]:
                    world.lines[i] = None
            vm.g[gls['cm_t']] = vm.g.get(gls['cm_t'], 0) + 1
            vm.g[gls['cm_pt']] = vm.g.get(gls['cm_pt'], 0) + 1
            F('cm_run')
            if vm.g.get(gls['cm_broken'], 0) and broke is None:
                broke = f
            if g.vars.get(0x0F0003DF, 0.0) < 0.5 and gone is None and f > 2 and g.box is None:
                gone = f
            boxes.append((round(g.vars.get(0x0F0003DB, 0.0), 2), round(g.vars.get(0x0F0003DC, 0.0), 2)))
            if dump is not None:
                dump.append([f, [round(g.vars.get(0x0F0003DB + k, 0.0), 2) for k in range(4)],
                             [list(world.lines[i][:4]) if world.lines[i] else None for i in (move[0] if move else [])]])
        return broke, gone, boxes, vm, gls

    bf = os.path.join(stage_root or '', 'stage', 'melee', 'BattleField_f', 'param', 'BattleField_f00.lvd')
    if not (stage_root and os.path.exists(bf)):
        check(False, 'v3.3.5 platforms: Battlefield\'s lvd not found under %s' % stage_root)
        return

    def bfw():
        w = World()
        w.add_lvd(bf)
        plats = [i for i, l_ in enumerate(w.lines) if l_[6]]
        lx = min(min(w.lines[i][0], w.lines[i][2]) for i in plats)
        left = [i for i in plats if min(w.lines[i][0], w.lines[i][2]) < lx + 1.0]
        ln = w.lines[left[0]]
        return w, left, (ln[0] + ln[2]) / 2, ln[1]

    WALL = 1 + 8 + 512 * 200
    for art, typ, surf, what in (('cempillar', 3, 1, 'a pillar'), ('cemslab', 4, 1, 'a slab'),
                                 ('cemwall', 5, WALL, 'a wall section')):
        w, left, px, py = bfw()
        dumps[art] = {'lines': [list(l_[:4]) + [l_[6]] for l_ in w.lines], 'frames': []}
        r, gone, boxes, vm, gls = block(art, typ, px, py, surf, w, 150, (left, 0.5, 0.2), dump=dumps[art]['frames'])
        n = len(boxes) - 1 - 70                 # from frame 71 (grown; the slab pushed up) to the end
        d = (round(boxes[-1][0] - boxes[70][0], 2), round(boxes[-1][1] - boxes[70][1], 2))
        check(r is None and abs(d[0] - 0.5 * n) < 0.05 and abs(d[1] - 0.2 * n) < 0.05,
              'v3.3.5: %s on Battlefield\'s left platform moving 0.5 right / 0.2 up a frame rides it (its box moved %s '
              'over frames 71 - 149, the platform %s) and never breaks (%s)' % (what, d, (0.5 * n, round(0.2 * n, 2)), r))
        w, left, px, py = bfw()
        r, gone, boxes, vm, gls = block(art, typ, px, py, surf, w, 170, (left, 0.5, 0.2), gone_at=110)
        if typ == 4:
            check(r is None and boxes[-1] == boxes[115],
                  'v3.3.5: %s on it, the platform taken away at 110: it stays where it was (the slab: still ground), '
                  'broken %s, its box at 115 %s / at the end %s' % (what, r, boxes[115], boxes[-1]))
        else:
            check(r is not None and 110 <= r <= 111,
                  'v3.3.5: %s on it, the platform taken away at 110: broken at once (%s; v3.3.4 waited for its next '
                  'check, up to 6 frames)' % (what, r))
    if os.environ.get('CEM_DUMP'):          # (the preview's data: tools/cementoss_preview.py platforms)
        import json
        json.dump(dumps, open(os.environ['CEM_DUMP'], 'w'))
    # on a floor that doesn't move: nothing moves (its box as v3.3.4's)
    w = World()
    w.lines.append((-100.0, 0.0, 100.0, 0.0, 0.0, 1.0, False))
    r, gone, boxes, vm, gls = block('cempillar', 3, 0.0, 0.0, 1, w, 90)
    check(r is None and len(set(boxes[5:])) == 1 and vm.g.get(gls['cm_pl']) == 1,
          'v3.3.5: a pillar on a still floor: on its line (cm_pl 1), never moved (%s), stands' % (set(boxes[5:]),))
    # a pillar out of a wall that moves down (way 2): carried down with it
    w = World()
    w.lines.append((-20.0, -100.0, -20.0, 100.0, 1.0, 0.0, False))      # a wall facing right
    r, gone, boxes, vm, gls = block('cempillar', 3, -20.0, 30.0, 2, w, 90, ([0], 0.0, -0.3))
    live = [b_ for b_ in boxes if b_ != (0.0, 0.0)]
    check(abs((live[-1][1] - live[20][1]) - (-0.3 * (len(live) - 21))) < 0.05,
          'v3.3.5: a pillar out of a wall (way 2) sinking 0.3 a frame: carried down with it (%.2f over %d frames)' % (
              live[-1][1] - live[20][1], len(live) - 21))
    # his beta floor probe: a drop-through platform under his base is floor; one over his feet is not
    vm, g = v2_vm(path)
    fns, gls = names_of(os.path.join(os.path.dirname(HERE), 'fighters', 'cementoss', 'cementoss.c'))
    vm.g[gls['cem_wy']] = f2i(30.0)
    res = []
    for plat_y, solid_y in ((30.0, None), (40.0, None), (30.0, 0.0), (None, 0.0), (28.0, 31.0)):
        def lt(game, plat_y=plat_y, solid_y=solid_y):
            v = game.vars
            y0, y1, mode = v.get(0x0F0003D1), v.get(0x0F0003D3), v.get(0x0F0003D4)
            ys = [y for y, pas in ((plat_y, True), (solid_y, False)) if y is not None and (mode < 2.5 or not pas)
                  and y1 <= y <= y0]
            if ys:
                v.update({0x0F0003D4: 1.0, 0x0F0003D7: max(ys), 0x0F0003D8: 1.0})
            else:
                v[0x0F0003D4] = 0.0
        g.floor = True
        orig = g.sys

        def sys2(sid, a, orig=orig, lt=lt):
            r_ = orig(sid, a)
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
                g.vars[0x0F0003D4] = i2f(a[1])
                lt(g)
            return r_
        g.sys = sys2
        got = vm.call(vm.func(fns['cem_b_floor']), [f2i(0.0)])
        res.append((got, round(i2f(vm.g.get(gls['cem_wfy'], 0)), 2) if got else None))
        g.sys = orig
    check(res == [(1, 30.0), (0, None), (1, 30.0), (1, 0.0), (1, 31.0)],
          'v3.3.5: beta\'s floor probe (base 30): a platform at his base: floor 30 (v3.3.4: none); a platform 10 over '
          'his feet only: none; a platform at his base over a floor at 0: 30; only the floor: 0; a solid step at 31 over '
          'a platform at 28: 31: %s' % res)


def jab_hold_tests(path, check):
    """v3.3.6 (the user's list: "the jab holds airborne opponents like Supamario's sf_hold"): cem_jab_hold, every frame of
    the jab: the fighter it hit in airborne hitstun in front of him is kept in the jab's hit sphere (its feet 4 - 12 over
    his, 6 - 13 ahead: put there when out of the band, never moved inside it); left alone: no hitstun, grounded hitstun
    (0x45, the ground hold's), behind him, far away, from jab 3's launcher on.
    v3.4.4 (the user: "his forward tilt/jab forces opponents to stay in place even if the hit doesn't connect"): the
    fighter is the current attack's own hit record (target 12, ATKHIT_*: 0x0F0002C8 hitstun, 2D2 status, 2CD / 2CE its
    offsets), never target 2 (0x0F000050 -: the last fighter hit, which falls back to whoever he hit last with
    anything), and only once this jab chain has landed a hit (AttackModule 0x2727 kind 2, a hurtbox); let go when a
    jab's hitboxes end without one"""
    class JabGame(V2Game):
        def __init__(self):
            super().__init__()
            self.hit = False

        def sys(self, sid, a):
            if sid == 0x2E and a[:1] == [0x2727]:
                return int(self.hit and (a[1] if len(a) > 1 else 0x7F) & 2 != 0)
            return super().sys(sid, a)

    def run(n, f, hs, st, ox, oy, via_frame=False, hit=True, old=None, frames=None):
        vm, g0 = v2_vm(path)
        g = JabGame()
        g.__dict__.update({k: v for k, v in g0.__dict__.items() if k != 'hit'})
        vm.game = g
        g.hit = hit
        g.vars.update({0x0F0002C8: hs, 0x0F0002D2: float(st), 0x0F0002CD: ox, 0x0F0002CE: oy})
        if old:                         # target 2: the last fighter he hit with anything (the game's fallback)
            g.vars.update({0x0F000050: old[0], 0x0F0000B2: float(old[1]), 0x0F000055: old[2], 0x0F000056: old[3]})
        if via_frame:
            vm.g[4] = 0x25
            g.motion = {1: 0x50, 2: 0x51, 3: 0x52}[n]
            vm.F('cem_jab_frame')
        elif frames:
            for k, fr in enumerate(frames):
                g.hit = hit is True or (isinstance(hit, int) and not isinstance(hit, bool) and k == hit)
                vm.F('cem_jab_hold', n, f2i(fr))
        else:
            vm.F('cem_jab_hold', n, f2i(f))
        return (round(g.vars[0x0F0002CD], 2), round(g.vars[0x0F0002CE], 2)), g
    cases = [
        ((1, 15.0, 10.0, 0x46, 30.0, -3.0), (13.0, 4.0), 'jab 1, falling under the band and pushed past its reach: '
         'back into the sphere'),
        ((2, 12.0, 10.0, 0x46, 10.0, 7.5), (10.0, 7.5), 'jab 2, inside the band: untouched'),
        ((2, 12.0, 10.0, 0x47, 2.0, 20.0), (6.0, 12.0), 'jab 2, tumbling (0x47) above the band, too close: held at its '
         'top, 6 ahead'),
        ((3, 15.0, 10.0, 0x4C, 25.0, 1.0), (13.0, 4.0), 'jab 3\'s second hit (frame 15), DamageFall: held'),
        ((3, 22.0, 10.0, 0x46, 30.0, -3.0), (30.0, -3.0), 'jab 3 from its launcher (frame 22 on): let go'),
        ((1, 15.0, 0.0, 0x46, 30.0, -3.0), (30.0, -3.0), 'no hitstun left: let go'),
        ((1, 15.0, 10.0, 0x45, 30.0, -3.0), (30.0, -3.0), 'grounded hitstun (0x45): the ground hold\'s, untouched'),
        ((1, 15.0, 10.0, 0x46, -6.0, 5.0), (-6.0, 5.0), 'behind him (a cross-up): untouched'),
        ((1, 15.0, 10.0, 0x46, 80.0, 5.0), (80.0, 5.0), 'far out of the jab\'s reach: not his jab\'s'),
    ]
    for args, want, what in cases:
        got, _g = run(*args)
        check(got == want, 'jab hold (v3.3.6, v3.4.4\'s band 6 - 13 ahead): %s, the jab\'s hit landed: offsets (ahead, up) '
              '%s -> %s (want %s)' % (what, args[4:], got, want))
    got, _g = run(1, 0.0, 10.0, 0x46, 30.0, -3.0, via_frame=True)
    check(got == (13.0, 4.0), 'jab hold: run by the jab\'s per-frame hook (cem_jab_frame in Attack 0x25): %s' % (got,))
    # v3.4.4: no landed hit, nothing held
    for n, f in ((1, 8.0), (2, 6.0), (3, 10.0), (1, 25.0)):
        got, g = run(n, f, 10.0, 0x46, 30.0, -3.0, hit=False, old=(20.0, 0x46, 30.0, -3.0))
        check(got == (30.0, -3.0) and (round(g.vars[0x0F000055], 2), round(g.vars[0x0F000056], 2)) == (30.0, -3.0),
              'v3.4.4 jab hold: jab %d at frame %.0f hit nobody (0x2727 kind 2 off): no fighter moved, neither the '
              'attack\'s record (%s) nor the last fighter he hit with anything (target 2: %s)'
              % (n, f, got, (g.vars[0x0F000055], g.vars[0x0F000056])))
    got, g = run(1, 15.0, 0.0, 0x46, 30.0, -3.0, hit=True, old=(20.0, 0x46, 30.0, -3.0))
    check((round(g.vars[0x0F000055], 2), round(g.vars[0x0F000056], 2)) == (30.0, -3.0),
          'v3.4.4 jab hold: target 2 (an earlier victim still tumbling in front) is never the one held: %s'
          % ((g.vars[0x0F000055], g.vars[0x0F000056]),))
    # a hit on the jab's first active frame keeps the hold to the jab's end; a jab whose hitboxes end without one lets go
    got, g = run(1, 0.0, 10.0, 0x46, 30.0, -3.0, hit=0, frames=[float(k) for k in range(3, 18)])
    check(got == (13.0, 4.0), 'v3.4.4 jab hold: jab 1 hit on its first frame, then no new hit: held the rest of it '
          '(%s)' % (got,))
    vm, g0 = v2_vm(path)
    g = JabGame()
    g.__dict__.update({k: v for k, v in g0.__dict__.items() if k != 'hit'})
    vm.game = g
    g.hit = True
    vm.F('cem_jab_hold', 1, f2i(5.0))                       # jab 1 landed
    g.hit = False
    g.vars.update({0x0F0002C8: 10.0, 0x0F0002D2: float(0x46), 0x0F0002CD: 30.0, 0x0F0002CE: -3.0})
    for fr in (0.0, 4.0, 8.0, 14.0, 15.0):
        vm.F('cem_jab_hold', 2, f2i(fr))                    # jab 2 (the bit kept from jab 1: func_269 clears 0x2727 only)
    mid = (round(g.vars[0x0F0002CD], 2), round(g.vars[0x0F0002CE], 2))
    g.vars.update({0x0F0002CD: 30.0, 0x0F0002CE: -3.0})
    vm.F('cem_jab_hold', 2, f2i(16.0))
    after = (round(g.vars[0x0F0002CD], 2), round(g.vars[0x0F0002CE], 2))
    check(mid == (13.0, 4.0) and after == (30.0, -3.0), 'v3.4.4 jab hold: jab 1 landed, jab 2 missed: held through jab '
          '2\'s hitboxes (%s), let go from frame 15 (its hitboxes over without a hit: %s)' % (mid, after))


def throwb_hit_tests(path, check):
    """v3.3.6 (the user's list: "back throw's mid-throw hits from Incineroar's Ultimate ThrowB, on the held opponent only,
    with the release re-fitted to Ultimate's launch"): cem_throwb_hit, his per-frame hook in Throw (0x3E) with the back
    throw (motion 0x79): at Ultimate's frame 28 (its catch-only ATTACK: 14 %) the fighter in Thrown (0x44) nearest him
    (within 40) takes 14 % (its DAMAGE variable), once; a bystander (any other status, or Thrown far away) none; no other
    frame, throw or status. The throw itself is Ultimate's (0 %, KBG 340 / BKB 57: the borrow test)"""
    def run(status, motion, frames, slots):
        """slots: {s: (status, x, damage)}; frames: the motion frames run -> the damages after"""
        vm, g = v2_vm(path)
        vm.g[4] = status
        g.motion = motion
        g.vars[0x0F000000] = 0.0
        for s_, (st, x, dmg) in slots.items():
            g.vars[0x0F0000BA + 8 * s_] = float(st)
            g.vars[0x0F000020 + 4 * s_] = x
            g.vars[0x0F000021 + 4 * s_] = 0.0
            g.vars[0x0F000023 + 4 * s_] = 1.0
            g.vars[0x0F000177 + 0x20 * s_] = dmg
        for f in frames:
            vm.F('cem_throwb_hit', f2i(f))
        return {s_: round(g.vars[0x0F000177 + 0x20 * s_], 2) for s_ in slots}
    fr = [k * 1.0 for k in range(0, 52)]
    got = run(0x3E, 0x79, fr, {1: (0x44, -9.0, 30.0), 2: (0x0, -12.0, 50.0), 3: (0x46, 8.0, 10.0)})
    check(got == {1: 44.0, 2: 50.0, 3: 10.0}, 'v3.3.6 back throw: frame 28 gives the held fighter (Thrown, 9 behind him) '
          '14 %% once (30 -> 44); a bystander standing by and one in hitstun none: %s' % got)
    got = run(0x3E, 0x79, fr, {1: (0x44, 120.0, 30.0)})
    check(got == {1: 30.0}, 'v3.3.6 back throw: a fighter in Thrown 120 away (another\'s throw): none: %s' % got)
    got = run(0x3E, 0x78, fr, {1: (0x44, 9.0, 30.0)})
    check(got == {1: 30.0}, 'v3.3.6 back throw: the forward throw (0x78): no hit: %s' % got)
    got = run(0x3E, 0x79, [27.0, 29.0, 30.0], {1: (0x44, -9.0, 30.0)})
    check(got == {1: 30.0}, 'v3.3.6 back throw: frames 27 / 29 / 30 only: no hit (frame 28 alone): %s' % got)
    got = run(0x0, 0x79, fr, {1: (0x44, -9.0, 30.0)})
    check(got == {1: 30.0}, 'v3.3.6 back throw: not in Throw (0x3E): no hit: %s' % got)
    got = run(0x3E, 0x79, fr, {1: (0x44, -9.0, 30.0), 4: (0x44, -30.0, 0.0)})
    check(got == {1: 44.0, 4: 0.0}, 'v3.3.6 back throw: two in Thrown: only the nearest (his): %s' % got)


def v336_tests(path, check, stage_root=None):
    """v3.3.6 (the user: "Pillars, walls, and slabs should all follow the slope of whatever it is made on"): the
    articles' MSC on sloped lines, with cem16's CEM_TILT / CEM_PIVX / CEM_PIVY modelled as tools/cementoss_cave.c does
    them (its collision the upright box turned about its base: the line tests meet the turned lines; its platform found
    down its turned way, the snap along it). A pillar on 20- / 40-degree slopes (both ways) and a 50-degree one (45 at
    most) grows along the normal, its base flush, its model turned (PostureModule 4) and stands; a slab lies along a
    20-degree slope; two wall sections 14.43 apart on it stand square to it, stretched along it (their joins closed);
    a pillar on DxYorster's pipe (its lvd: the 45-degree line under the screenshot's pillar); a tilted pillar on a moving
    sloped line rides it and breaks at once when it goes; the v3.3.4 quirk: a sideways pillar out of a block's side low
    down is lifted out of the floor and stands, and one high up is held by the block it grew from"""
    from cementoss_wallrun_test import World
    arts = os.path.dirname(path)
    src_dir = WSRC

    def rot(deg, px, py, x, y):
        c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return px + c * (x - px) - s_ * (y - py), py + s_ * (x - px) + c * (y - py)

    def box_lines(b, tl, slab=False):
        """the cave's 4 lines of box b (left side up, top, right side down, bottom) turned by tl = (deg, px, py)"""
        x0, y0, x1, y1 = b
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)]
        nrm = [(-1.0, 0.0), (0.0, 1.0), (1.0, 0.0), (0.0, -1.0)]
        deg = tl[0] if tl else 0.0
        out = []
        for k in range(4):
            a = rot(deg, tl[1], tl[2], *pts[k]) if tl else pts[k]
            b_ = rot(deg, tl[1], tl[2], *pts[k + 1]) if tl else pts[k + 1]
            n = rot(deg, 0.0, 0.0, *nrm[k]) if tl else nrm[k]
            out.append((a[0], a[1], b_[0], b_[1], n[0], n[1], slab and k == 1))
        return out

    def ray(lines, ax, ay, bx, by):         # the nearest line met from its front (drop-through in): (index, x, y)
        best = None
        for i, ln in enumerate(lines):
            if ln is None:
                continue
            x0, y0, x1, y1, nx, ny, _p = ln
            dx, dy = bx - ax, by - ay
            if dx * nx + dy * ny >= 0:
                continue
            ex, ey = x1 - x0, y1 - y0
            den = dx * ey - dy * ex
            if abs(den) < 1e-9:
                continue
            t = ((x0 - ax) * ey - (y0 - ay) * ex) / den
            u = ((x0 - ax) * dy - (y0 - ay) * dx) / den
            if 0 <= t <= 1 and 0 <= u <= 1 and (best is None or t < best[0]):
                best = (t, i, ax + dx * t, ay + dy * t)
        return best and best[1:]

    class TiltGame(MoveGame):
        def __init__(self, world):
            MoveGame.__init__(self)
            self.world = world
            self.own, self.box, self.fin, self.pl = [], None, None, None
            self.tl = [0.0, 0.0, 0.0]
            self.kind = 0

        def tilt(self):
            return tuple(self.tl) if self.tl[0] else None

        def cave_write(self, vid, v):
            if 0x0F0003F3 <= vid <= 0x0F0003F5:
                self.tl[vid - 0x0F0003F3] = v
            elif vid == 0x0F0003F0:
                self.pl = [int(v + 0.5), None, 0.0, 0.0, 0.0] if v > 0.5 else None
            elif vid == 0x0F0003ED:
                self.fin = tuple(self.vars.get(0x0F0003DB + k, 0.0) for k in range(4))

        def cave_read(self, vid):
            if vid == 0x0F0003F0:
                self.vars[0x0F0003F1] = self.vars[0x0F0003F2] = 0.0
                p = self.pl
                if not p:
                    return 0.0
                if p[1] == 'gone':
                    return 2.0
                lines = self.world.lines
                if p[1] is None:
                    b = self.box or self.fin
                    if not b:
                        return 0.0
                    way = p[0]
                    fx = b[0] if way == 2 else b[2] if way == 3 else (b[0] + b[2]) / 2
                    fy = b[1] if way == 1 else b[3] if way == 4 else (b[1] + b[3]) / 2
                    d = {1: (0, -1), 2: (-1, 0), 3: (1, 0), 4: (0, 1)}[way]
                    tl = self.tilt()
                    if tl:
                        fx, fy = rot(tl[0], tl[1], tl[2], fx, fy)
                        d = rot(tl[0], 0.0, 0.0, *d)
                    hit = ray(lines, fx - d[0] * 1.5, fy - d[1] * 1.5, fx + d[0] * 4, fy + d[1] * 4)
                    if not hit:
                        return 0.0
                    i, hx, hy = hit
                    x0, y0, x1, y1 = lines[i][:4]
                    l2 = (x1 - x0) ** 2 + (y1 - y0) ** 2
                    t = min(1.0, max(0.0, ((hx - x0) * (x1 - x0) + (hy - y0) * (y1 - y0)) / l2)) if l2 else 0.0
                    p[1:] = [i, t, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t]
                    g = (p[3] - fx) * d[0] + (p[4] - fy) * d[1] - (0.02 if self.box else 0.0)
                    if g > 0.1 or g < -0.005:       # cem16: floating 0.1 over, or sunk at all
                        self.vars[0x0F0003F1], self.vars[0x0F0003F2] = d[0] * g, d[1] * g
                    return 1.0
                ln = lines[p[1]]
                if ln is None:
                    p[1] = 'gone'
                    return 2.0
                qx, qy = ln[0] + (ln[2] - ln[0]) * p[2], ln[1] + (ln[3] - ln[1]) * p[2]
                self.vars[0x0F0003F1], self.vars[0x0F0003F2] = qx - p[3], qy - p[4]
                p[3], p[4] = qx, qy
                return 1.0
            if vid in (0x0F0003F1, 0x0F0003F2):
                return self.vars.get(vid, 0.0)
            if 0x0F0003F3 <= vid <= 0x0F0003F5:
                return self.tl[vid - 0x0F0003F3]
            return _v2_cave_read(self, vid)

        def sys(self, sid, a):
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003DF:
                v = i2f(a[1])
                self.vars[0x0F0003DF] = v
                if v > 0.5:
                    self.kind = int(v + 0.5)
                    self.box = tuple(self.vars.get(0x0F0003DB + k, 0.0) for k in range(4))
                    self.own = box_lines(self.box, self.tilt(), self.kind == 3)
                else:
                    self.own, self.box = [], None
                return 0
            if sid == 0x16 and a[0] == 0 and len(a) == 3 and a[2] == 0x0F0003D4:
                v = self.vars
                w = World()
                w.lines = [l_ for l_ in self.world.lines if l_ is not None] + self.own
                hit = w.ray(v.get(0x0F0003D0, 0.0), v.get(0x0F0003D1, 0.0), v.get(0x0F0003D2, 0.0),
                            v.get(0x0F0003D3, 0.0), i2f(a[1]) < 2.5)
                if hit:
                    t, x, y, nx, ny = hit
                    ln = math.hypot(v.get(0x0F0003D2, 0.0) - v.get(0x0F0003D0, 0.0),
                                    v.get(0x0F0003D3, 0.0) - v.get(0x0F0003D1, 0.0))
                    v.update({0x0F0003D4: 1.0, 0x0F0003D5: t * ln, 0x0F0003D6: x, 0x0F0003D7: y, 0x0F0003D9: nx,
                              0x0F0003DA: ny, 0x0F0003D8: 1.0 if ny >= 0.6 else (3.0 if ny <= -0.6 else 2.0)})
                else:
                    v[0x0F0003D4] = 0.0
                return 0
            return MoveGame.sys(self, sid, a)

    def block(art, typ, x, y, surf, world, frames, move=None, gone_at=None):
        """-> dict: the frame broken, the game (its box / tilt / model and posture ops), the boxes per frame"""
        vm = TVM(os.path.join(arts, art, art + '.mscsb'))
        vm.game = g = TiltGame(world)
        vm.changes = []
        fns, gls = names_of(os.path.join(src_dir, art + '.c'))
        F = lambda n, *a_: vm.call(vm.func(fns[n]), list(a_))  # noqa: E731
        vm.g[gls['cm_type']] = typ
        vm.g[gls['cm_surf']] = surf
        vm.g[gls['cm_x']] = f2i(x)
        vm.g[gls['cm_y']] = f2i(y)
        vm.g[gls['cm_live']] = 0
        F('cm_start')
        out = dict(broke=None, boxes=[], g=g, vm=vm, gls=gls, start_box=g.box, start_fin=g.fin)
        for f in range(1, frames):
            if move and (gone_at is None or f < gone_at):
                for i in move[0]:
                    x0, y0, x1, y1, nx, ny, pas = world.lines[i]
                    world.lines[i] = (x0 + move[1], y0 + move[2], x1 + move[1], y1 + move[2], nx, ny, pas)
            if gone_at and f == gone_at:
                for i in move[0]:
                    world.lines[i] = None
            vm.g[gls['cm_t']] = vm.g.get(gls['cm_t'], 0) + 1
            vm.g[gls['cm_pt']] = vm.g.get(gls['cm_pt'], 0) + 1
            F('cm_run')
            if vm.g.get(gls['cm_broken'], 0) and out['broke'] is None:
                out['broke'] = f
            out['boxes'].append(g.box)
        out['tilt'] = i2f(vm.g.get(gls['cm_tilt'], 0))
        return out

    def slope(deg, x0=-100.0, x1=100.0, passable=False):
        """a straight line through (0, 0) at deg (+ rising to the right), its normal up"""
        t = math.tan(math.radians(deg))
        nx, ny = -math.sin(math.radians(deg)), math.cos(math.radians(deg))
        w = World()
        w.lines.append((x0, x0 * t, x1, x1 * t, nx, ny, passable))
        return w

    def dist(ln, x, y):                     # signed distance of (x, y) from line ln along its normal
        return (x - ln[0]) * ln[4] + (y - ln[1]) * ln[5]

    def posture4(g):
        return [round(i2f(a[1]), 2) for a in g.posture if a[:1] == [4]]

    # ---- pillars on slopes: tilt, base flush, top along the normal, the model turned, standing
    for deg in (20.0, -20.0, 40.0, -40.0, 50.0):
        w = slope(deg)
        r = block('cempillar', 3, 0.0, 0.0, 1, w, 150)
        g = r['g']
        want = max(-45.0, min(45.0, deg))
        tl = g.tilt() or (0.0, 0.0, 0.0)
        b = r['boxes'][-1]
        ln = w.lines[0]
        c0 = rot(tl[0], tl[1], tl[2], b[0], b[1])
        c1 = rot(tl[0], tl[1], tl[2], b[2], b[1])
        tm = rot(tl[0], tl[1], tl[2], (b[0] + b[2]) / 2, b[3])
        up = (-math.sin(math.radians(want)), math.cos(math.radians(want)))
        flush = (round(dist(ln, *c0), 3), round(dist(ln, *c1), 3))
        p4 = posture4(g)
        ok = (abs(r['tilt'] - want) < 0.05 and abs(tl[0] - want) < 0.05 and r['broke'] is None and
              (abs(deg) > 45 or all(abs(d_ - 0.02) < 0.01 for d_ in flush)) and
              abs(tm[0] - up[0] * (b[3] - tl[2])) < 0.05 and abs(tm[1] - up[1] * (b[3] - tl[2])) < 0.05 and
              p4 and all(abs(v_ + want) < 0.05 for v_ in p4))
        check(ok, 'v3.3.6: a pillar on a %+g-degree slope: tilted %.2f (cave %.2f; want %+g), its base corners on the '
                  'slope (%s off: the inset 0.02), its top\'s middle along the normal %s, the model turned '
                  'PostureModule(4, %s) (%d frames), standing (broken %s)' % (
                      deg, r['tilt'], tl[0], want, flush, (round(tm[0], 2), round(tm[1], 2)),
                      sorted(set(p4)) if p4 else None, len(p4), r['broke']))
    # its hitbox and collision on a level floor: as before (no tilt written, no posture rotation)
    w = slope(0.0)
    r = block('cempillar', 3, 0.0, 0.0, 1, w, 90)
    check(r['g'].tilt() is None and not posture4(r['g']) and r['broke'] is None,
          'v3.3.6: a pillar on a level floor: no tilt written (cem15\'s paths), no posture rotation, standing')
    # ---- a slab along a 20-degree slope
    w = slope(20.0)
    r = block('cemslab', 4, 0.0, 0.0, 1, w, 150)
    g = r['g']
    tl = g.tilt() or (0.0, 0.0, 0.0)
    b = r['boxes'][-1]
    ln = w.lines[0]
    flush = [round(dist(ln, *rot(tl[0], tl[1], tl[2], x_, b[1])), 3) for x_ in (b[0], b[2])]
    check(abs(tl[0] - 20.0) < 0.05 and b and abs(b[2] - b[0] - 65.3 + 0.04) < 0.05 and
          all(abs(d_ - 0.02) < 0.01 for d_ in flush) and g.kind == 3 and posture4(g) and
          abs(posture4(g)[-1] + 20.0) < 0.05,
          'v3.3.6: a slab on a 20-degree slope lies along it: tilted %.2f, its underside on the slope (%s off), '
          'its length 65.3 along it, drop-through top (op %d), its model turned %s' % (
              tl[0], flush, g.kind, posture4(g)[-1:] if posture4(g) else None))
    # ---- two wall sections 14.43 apart (cem_b_w) on a 20-degree slope: square to it, stretched, joined
    WALLC = 1 + 8 + 512 * 200
    w = slope(20.0)
    t20 = math.tan(math.radians(20.0))
    secs = [block('cemwall', 5, x_, x_ * t20, WALLC, w, 60) for x_ in (0.0, 14.434)]
    tls = [s_['g'].tilt() for s_ in secs]
    bs = [s_['boxes'][-1] for s_ in secs]
    along = []
    for (deg_, px_, py_), b in zip(tls, bs):
        c_, s2 = math.cos(math.radians(deg_)), math.sin(math.radians(deg_))
        s0 = px_ * c_ + py_ * s2                    # its base's place along the slope
        along.append((s0 + (b[0] - px_), s0 + (b[2] - px_)))
    overlap = along[0][1] - along[1][0]
    scl = [a for a in secs[0]['g'].model if a[:1] == [0] and a[1] in (0x7d1, 0x7d2) and abs(i2f(a[4]) - 1.0) > 0.01]
    check(all(abs(t_[0] - 20.0) < 0.05 for t_ in tls) and overlap > 1.7 and scl and
          abs(i2f(scl[-1][4]) - 1 / math.cos(math.radians(20))) < 0.001 and
          all(s_['broke'] is None for s_ in secs),
          'v3.3.6: two wall sections 14.43 apart on a 20-degree slope: square to it (%s), each %.2f long along it '
          '(16.15 / cos 20, its model\'s Z x %.4f), their join closed (overlap %.2f along the slope; level: 1.71), '
          'standing' % ([round(t_[0], 2) for t_ in tls], along[0][1] - along[0][0],
                        i2f(scl[-1][4]) if scl else 0.0, overlap))
    # ---- DxYorster's pipe (the screenshot): a pillar on its 45-degree line
    yi = os.path.join(stage_root or '', 'stage', 'melee', 'DxYorster', 'param', 'DxYorster_00.lvd')
    if stage_root and os.path.exists(yi):
        w = World()
        w.add_lvd(yi)
        k = [i for i, l_ in enumerate(w.lines) if 0.3 < l_[5] < 0.98 and abs(l_[0] - l_[2]) > 30.0 and l_[4] > 0][0]
        ln = w.lines[k]
        mx, my = (ln[0] + ln[2]) / 2, (ln[1] + ln[3]) / 2
        r = block('cempillar', 3, mx, my, 1, w, 150)
        tl = r['g'].tilt() or (0.0, 0.0, 0.0)
        b = r['boxes'][-1]
        flush = [round(dist(ln, *rot(tl[0], tl[1], tl[2], x_, b[1])), 3) for x_ in (b[0], b[2])]
        want = -math.degrees(math.atan2(ln[4], ln[5]))
        check(abs(tl[0] - want) < 0.1 and all(abs(d_ - 0.02) < 0.01 for d_ in flush) and r['broke'] is None,
              'v3.3.6: DxYorster\'s pipe (line %d, normal (%.2f, %.2f)): a pillar at its middle tilted %.2f (the '
              'normal\'s %.2f), both base corners on it (%s off; v3.3.5: upright, a corner %.1f off), standing' % (
                  k, ln[4], ln[5], tl[0], want, flush, 15.5 * abs(ln[4] / ln[5])))
    else:
        check(False, 'v3.3.6: DxYorster\'s lvd not found under %s' % stage_root)
    # ---- a tilted pillar on a moving 20-degree line (a moving sloped platform): carried, gone -> broken at once
    w = slope(20.0, -60.0, 60.0, passable=True)
    r = block('cempillar', 3, 0.0, 0.0, 1, w, 150, ([0], 0.5, 0.2))
    bs = [b_ for b_ in r['boxes'] if b_]
    if len(bs) < 72:
        print('   (the moving-slope pillar: %d boxes, broken %s, tilt %s, first boxes %s)' % (
            len(bs), r['broke'], r['g'].tilt(), r['boxes'][:3]))
        bs = bs + [(0.0, 0.0, 0.0, 0.0)] * (72 - len(bs))
    d = (round(bs[-1][0] - bs[70][0], 2), round(bs[-1][1] - bs[70][1], 2))
    n = len(bs) - 1 - 70
    tl = r['g'].tilt()
    check(r['broke'] is None and abs(d[0] - 0.5 * n) < 0.05 and abs(d[1] - 0.2 * n) < 0.05 and
          abs(tl[1] - bs[-1][0] - 15.47 - 0.02 + 0.0) < 0.1,
          'v3.3.6: a tilted pillar (%.1f) on a 20-degree platform moving 0.5 / 0.2 a frame: its box and base carried '
          '%s over %d frames (the platform %s), standing' % (tl[0], d, n, (0.5 * n, round(0.2 * n, 2))))
    w = slope(20.0, -60.0, 60.0, passable=True)
    r = block('cempillar', 3, 0.0, 0.0, 1, w, 170, ([0], 0.5, 0.2), gone_at=110)
    check(r['broke'] is not None and 110 <= r['broke'] <= 111,
          'v3.3.6: ... the sloped platform taken away at 110: the tilted pillar breaks at once (%s)' % r['broke'])
    # ---- the v3.3.4 quirk: a sideways pillar out of a block's side
    def blockworld():
        w = World()
        w.lines.append((-200.0, 0.0, 200.0, 0.0, 0.0, 1.0, False))     # the floor
        w.add_box(-31.0, 0.0, 0.0, 47.0)                                # a pillar standing on it (its right side x 0)
        return w
    r = block('cempillar', 3, 0.0, 5.0, 2, blockworld(), 160)          # out of its right side, 5 over the floor
    b0 = r['start_box']
    check(r['broke'] is None and b0 and b0[1] >= 0.0 and b0[1] < 0.2,
          'v3.3.6: a sideways pillar out of a block\'s side 5 over the floor (its half width 15.5: v3.3.5 sank it 10.5 '
          'into the floor and it broke when its growth ended): lifted, its bottom at %.2f, standing 160 frames (broken '
          '%s)' % (b0[1] if b0 else float('nan'), r['broke']))
    r = block('cempillar', 3, 0.0, 30.0, 2, blockworld(), 160)         # out of its right side 30 up (no floor near)
    check(r['broke'] is None and r['start_box'] and abs(r['start_box'][1] - (30.0 - 15.495 + 0.02)) < 0.05,
          'v3.3.6: a sideways pillar out of a block\'s side 30 up (nothing under it): held by the block it grew from '
          '(its base face), not lifted, standing (broken %s)' % r['broke'])
    w = World()
    w.lines.append((-200.0, -40.0, 200.0, -40.0, 0.0, 1.0, False))
    r = block('cempillar', 3, 0.0, 30.0, 1, w, 160)                    # floating (made on nothing): still breaks
    check(r['broke'] is not None, 'v3.3.6: a pillar with nothing under it or on its base still breaks (%s)' % r['broke'])


def v342_hitbox_tests(game_bin, body_pac, vbn, check):
    """v3.4.2 (the user: forward air and forward tilt / jab "much larger than the visual ... not so large that it extends
    as far as it used to no where near the visual"; "Hitboxes are fine reaching into the depth axis, just not missing
    opponents who may not be on the axis Cementoss is standing in"; down air "make Cementoss' legs larger and hitboxes
    larger"): the built game.bin's hitboxes, placed by his built motions (TransN's -20 yaw included) at every active
    frame: every centre on his plane (depth 0); the jabs' and forward air's reach on the plane short of v3.4.1's; the
    swinging hand inside a hitbox each frame; down air's on the scaled legs (sweetspot thighs / shins, sourspot ankles)"""
    import acmd
    import numpy as np
    import omo
    import cementoss_v342 as V
    g = acmd.ACMDFile.load(game_bin)
    bones = omo.vbn_read(vbn)
    old_reach = {'attack11': 21.0, 'attack12': 21.0, 'attack13': 22.4, 'attackairf': 30.4}   # v3.4.1's on his plane
    hand = {'attack11': 'RHandN', 'attack12': 'LHandN', 'attackairf': 'RHandN'}
    for label, script, mot in V.MOVES:
        o = V._motion(body_pac, mot)
        off, fwd, miss = 0.0, -1e9, []
        for f, hs in V.active(g, script):
            w = omo.world(o, bones, min(f, o.frames - 1))
            cs = []
            for h in hs:
                c = V.placed(o, bones, f, h)
                off = max(off, abs(c[0]))
                fwd = max(fwd, c[2] + math.sqrt(max(h[5] ** 2 - c[0] ** 2, 0.0)))     # its circle on the plane
                cs.append((c, h[5]))
            if script in hand:
                hp = np.array(w[hand[script]])[:3, 3]
                if not any(math.hypot(hp[1] - c[1], hp[2] - c[2]) <= r for c, r in cs):
                    miss.append(f)
        check(off < 0.02, 'v3.4.2 %s: every hitbox centre on his plane at every active frame (off it at most %.3f; '
              'v3.4.1: jab 3.57, forward air 10.04, down air 1.34)' % (label, off))
        if script in old_reach:
            check(fwd < old_reach[script] - 1.5, 'v3.4.2 %s: reach on his plane %.1f ahead, short of v3.4.1\'s %.1f'
                  % (label, fwd, old_reach[script]))
        if script in hand:
            check(not miss, 'v3.4.2 %s: his %s (its glow) inside a hitbox at every active frame (missed at %s)'
                  % (label, hand[script], miss))
    # down air: the legs scaled (the motion) and its hitboxes on them; its ids / angles as v3.4.1's
    o = V._motion(body_pac, 'C05AttackAirLw')
    bad = []
    for f, hs in V.active(g, 'attackairlw'):
        p = V.dair_points(omo.world(o, bones, f))
        by = {h[0]: (V.placed(o, bones, f, h), h[5]) for h in hs}
        want = ({0: 'Lthigh', 1: 'Rthigh', 2: 'Lshin', 3: 'Rshin', 4: 'Lfoot', 5: 'Rfoot'})
        for i, k in want.items():
            c, r = by[i]
            if math.hypot(c[1] - p[k][0], c[2] - p[k][1]) > 0.05:
                bad.append((f, i))
    sc = g.scripts[acmd.crc('attackairlw')]
    after, angles = False, {}
    for c in sc:
        if c.name == 'Hit_Reset':
            after = True
        if c.name in V.HIT:
            pp = dict(zip(c.info['syntax'], c.params))
            angles.setdefault('chop' if after else 'link', set()).add((int(pp['ID']), int(pp['Angle']),
                                                                       round(float(pp['Size']), 2)))
    chop = sorted(angles.get('chop', ()))
    check(not bad and chop == [(0, 85, 7.56), (1, 85, 7.56), (2, 85, 5.46), (3, 85, 5.46), (4, 280, 4.5), (5, 280, 4.5)]
          and {a for _i, a, _r in angles.get('link', ())} == {365},
          'v3.4.2 down air: its hitboxes on the scaled legs every active frame (off: %s); the chop\'s sweetspot IDs 0 - 3 '
          '(85 degrees, radii 7.56 / 5.46: v3.4.1\'s 5.04 / 3.64 x 1.5), sourspot 4 / 5 (280, 4.5: 3.0 x 1.5): %s'
          % (bad[:4], chop))


def main():
    path = sys.argv[1]
    if len(sys.argv) > 2:                   # the built fighter_param.bin: his 0x51 / 0x52
        import subprocess
        out = subprocess.run([sys.executable, os.path.join(HERE, 'fighter_param.py'), 'get', sys.argv[2], '0x48',
                              '0x51', '0x52'], capture_output=True, text=True, check=True).stdout.split()
        JAB_PARAM[0] = (float(out[2]), float(out[5]))
    fails = []

    def check(ok, what):
        print('%s %s' % ('ok  ' if ok else 'FAIL', what))
        if not ok:
            fails.append(what)

    if os.environ.get('CEM_ONLY') == 'u344':    # v3.4.4's up special as played alone
        u344_tests(path, os.path.dirname(path), check, exe=os.environ.get('CEM_EXE', 'cem17'))
        print('%d failures' % len(fails))
        sys.exit(1 if fails else 0)
    if os.environ.get('CEM_ONLY') == 'place':   # v3.4.4's / v3.4.5's block placement alone
        v344_place_tests(os.path.dirname(path), check)
        v345_place_tests(os.path.dirname(path), check)
        print('%d failures' % len(fails))
        sys.exit(1 if fails else 0)
    if os.environ.get('CEM_ONLY') == 'v335':    # v3.3.5's tests alone (the full run takes ~15 min)
        v335_tests(path, check, sys.argv[4] if len(sys.argv) > 4 else None)
        print('%d failures' % len(fails))
        sys.exit(1 if fails else 0)
    if os.environ.get('CEM_ONLY') == 'v336':    # v3.3.6's alone
        v336_tests(path, check, sys.argv[4] if len(sys.argv) > 4 else None)
        jab_hold_tests(path, check)
        throwb_hit_tests(path, check)
        print('%d failures' % len(fails))
        sys.exit(1 if fails else 0)
    fair_tests(path, check)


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
    v2_tests(path, check)
    crawl_tests(path, check)
    taunt_tests(path, check)
    timing_tests(path, check)
    self_damage_tests(path, check)
    jab_tests(path, check)
    lift_tests(path, check)
    ride_tests(path, check)
    jab_move_tests(path, check)
    jab_hitstun_tests(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(path))), 'script', 'animcmd', 'body', 'game.bin') if False else os.path.join(os.path.dirname(os.path.dirname(path)), 'animcmd', 'body', 'game.bin'), check)
    fair_land_tests(path, check)
    article_tests(os.path.join(os.path.dirname(path)), check)
    ball_tests(os.path.dirname(path), check, path, sys.argv[3] if len(sys.argv) > 3 else None)
    support_tests(os.path.dirname(path), check, sys.argv[4] if len(sys.argv) > 4 else None)
    v30_tests(path, check, os.path.join(os.path.dirname(os.path.dirname(path)), 'animcmd', 'body', 'game.bin'))
    if len(sys.argv) > 3:
        v342_hitbox_tests(os.path.join(os.path.dirname(os.path.dirname(path)), 'animcmd', 'body', 'game.bin'),
                          os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(path))), 'motion', 'body',
                                       'main.pac'), sys.argv[3], check)
    v31_tests(path, check, os.path.dirname(path))
    v33_tests(path, check)
    beta_tests(path, check)
    wall_hit_tests(path, check)
    v334_tests(os.path.dirname(path), check)
    v344_place_tests(os.path.dirname(path), check)
    v345_place_tests(os.path.dirname(path), check)
    u344_tests(path, os.path.dirname(path), check, exe=os.environ.get("CEM_EXE", "cem17"))
    fair_aim_tests(path, check)
    v335_tests(path, check, sys.argv[4] if len(sys.argv) > 4 else None)
    v336_tests(path, check, sys.argv[4] if len(sys.argv) > 4 else None)
    jab_hold_tests(path, check)
    throwb_hit_tests(path, check)
    print('%d failures' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
