#!/usr/bin/env python3
"""Incineroar (gaogaen) v2 MSC checks: his compiled gaogaen.mscsb run in rolloff_hold_test's MSC interpreter against a
small model of the game (fighters/gaogaen/README.md "v2").

  python3 -I tools/gaogaen_specials_test.py [GAOGAEN.mscsb]   (default: compiled now from fighters/gaogaen/gaogaen.c)

The model: the status functions are called as the game does (main, then the loop each frame, the end at the change); a
status change is func_16 -> global11 (func_79: StatusModule(3, status)), recorded; the motion frame / end, the
special button, the stick, the situation, his percent (0x0F000117), the nearest opponent's side (0x0F000010) and "a
hit landed this frame" (0x0F0000A1) are the test's. Every other call answers 0. Checked:
 1. Revenge: super armor (DamageModule 0xB, 1) only on the stance's frames 8 - 27; a hit there puts his percent back,
    turns him (reverse_lr, then the model: PostureModule 1 / 2) to an opponent behind (not one in front) and plays the
    counter (0x251 ground, 0x231 air); its end gives the power: the trait marker 0x1000008E = 0x4B49xxxx with the
    damage bits by the rate (x1.6 / x2 / x3.2) and the aura on five joints; the next hit that lands, 36 % taken or a
    KO end it (marker 0, aura off); no hit, no power;
 2. Cross Chop: ground start 0x241 (air at 6), the hover 0x225 at the start's end, the dive 0x211 at the hover's 10 at
    Ultimate's vector (4.7 at 302 degrees; from the air 5.3 at 307, start 0x245), the bound 0x219 on landing, Wait at its
    end; the stick back turns him at the start; the start's armor (DamageModule 0xB, 3, 11.99) on frames 4 - 15 only;
 3. Alolan Whip: the toss (0x15E) goes to the hit status 0x161 (not Bowser's jump 0x15F) at its end; special pressed
    during it plays SpecialSLariat (0x239), else SpecialSShoulder (0x235); the toss's exit keeps the catch for 0x161;
 4. Darkest Lariat: the stick moves him 0.075 a frame up to 0.5 (world X), brakes 0.01 without it;
 5. the sweep: the entry's belt fire killed outside the entry motions only; the chop's effects outside the dive.
"""
import os
import re
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.append(HERE)
sys.path.append(os.path.join(HERE, 'mscdec'))
import rolloff_hold_test as R  # noqa: E402

SRC = os.path.join(ROOT, 'fighters', 'gaogaen', 'gaogaen.c')
PROBLEMS = []
AURA, FIRE3, CHOP = 0x343002C, 0x3430017, (0x343001A, 0x343001B, 0x343001C)
PCT, SIDE, HIT_NOW, MARKER = 0x0F000117, 0x0F000010, 0x0F0000A1, 0x1000008E


def check(name, ok, detail=''):
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, (': ' + detail) if detail and not ok else ''))
    if not ok:
        PROBLEMS.append(name)


def f2i(x):
    return struct.unpack('<I', struct.pack('<f', x))[0]


def i2f(v):
    return struct.unpack('<f', struct.pack('<I', v & 0xFFFFFFFF))[0]


class Game:
    def __init__(self):
        self.frame, self.end, self.motion = 0.0, False, 0
        self.special_pressed = False
        self.situation = 0
        self.lr, self.rot, self.stick_x = 1.0, 1.0, 0.0
        self.pct, self.side, self.hit_now = 30.0, 0.0, 0.0
        self.calls, self.status, self.ints = [], [], {}

    def sys(self, sid, a):
        self.calls.append((sid, list(a)))
        if sid == 0x13 and a == [1]:
            return f2i(self.frame)
        if sid == 0x12 and a == [0x2712]:
            return int(self.end)
        if sid == 0x12 and a == [7]:
            return self.motion
        if sid == 0x12 and a and a[0] in (1, 3):            # MotionModule(1 / 3, motion ...): it plays
            self.motion = a[1]
            return 0
        if sid == 0xE and a == [0x2710, 1]:                   # special pressed
            return int(self.special_pressed)
        if sid == 0x18 and a == [1]:
            return self.situation
        if sid == 0x18 and a and a[0] == 3:
            self.status.append(a[1])
            return 0
        if sid == 0x15:
            return f2i({0: self.lr}.get(a[0], 0.0))
        if sid == 0x14 and a in ([1], [2]):
            if a == [1]:
                self.lr = -self.lr
            else:
                self.rot = self.lr
            return 0
        if sid == 0xF and a == [0]:
            return f2i(self.stick_x)
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            return f2i({PCT: self.pct, SIDE: self.side, HIT_NOW: self.hit_now}.get(a[1], 0.0))
        if sid == 0x16 and len(a) == 3 and a[0] == 0 and a[2] == PCT:
            self.pct = i2f(a[1])
            return 0
        if sid == 0x16 and len(a) == 3 and a[0] == 7:          # WorkModule(7, value, int)
            self.ints[a[2]] = a[1]
            return 0
        return 0

    def find(self, sid, head):
        return [a for s, a in self.calls if s == sid and a[:len(head)] == head]

    def armor(self):
        """the last DamageModule(0xB, kind, value) of the frame: (kind, value)"""
        d = self.find(0x24, [0xB])
        return (d[-1][1], i2f(d[-1][2])) if d else None


class Gao:
    def __init__(self, path):
        self.vm = R.VM(path)
        src = open(SRC).read()
        self.names = [m.group(2) for m in re.finditer(
            r'^(int|void|float|bool)\s+(\w+)\s*\([^;\n]*\)\s*(\{.*\})?\s*(//.*)?$', src, re.M)]
        assert len(self.names) == len(self.vm.m.scripts), (len(self.names), len(self.vm.m.scripts))
        gl = [m.group(2) for m in re.finditer(r'^(int|float)\s+(\w+)\s*(=[^;]*)?;', src, re.M)]
        self.gidx = {n: i for i, n in enumerate(gl)}
        self.vm.g[11] = self.vm.func(self.names.index('func_79')).bounds[0]
        self.gm = Game()
        self.vm.game = self.gm

    def g(self, name, value=None):
        i = self.gidx[name]
        if value is not None:
            self.vm.g[i] = value & 0xFFFFFFFF if isinstance(value, int) else f2i(value)
        return self.vm.g.get(i, 0)

    def call(self, name, *args):
        return self.vm.call(self.vm.func(self.names.index(name)), args)

    def situation(self, s, prev=None):
        self.gm.situation = s
        self.g('global18', s)
        self.g('global19', s if prev is None else prev)


def compiled():
    import gaogaen_build as B
    out = os.path.join(tempfile.mkdtemp(), 'gaogaen.mscsb')
    model = os.environ.get('GAO_MODEL')
    consts = B.consts(model) if model else dict(B.CONSTS, **{k: '0x%X' % v for k, v in
                                                            zip(B.AURA_JOINTS, (21, 15, 9, 5, 3))})
    B.compile_msc(SRC, out, consts)
    return out


def revenge(path):
    for air, behind, hit in ((0, True, 12.0), (0, False, 12.0), (2, True, 30.0), (0, False, 2.0)):
        b = Gao(path)
        gm = b.gm
        b.situation(air)
        gm.side = 5.0 if behind else -5.0
        b.call('gao_lw_main')
        armored, counter_at = [], None
        for f in range(1, 40):
            gm.frame = float(f)
            if f == 12:
                gm.pct += hit
            n0 = len(gm.calls)
            b.call('gao_lw_loop')
            arm = [a for s, a in gm.calls[n0:] if s == 0x24 and a[:2] == [0xB, 1]]
            if arm:
                armored.append(f)
            if gm.motion in (0x251, 0x231) and counter_at is None:
                counter_at = f
                break
        tag = '%s, opponent %s, %g %%' % ('air' if air else 'ground', 'behind' if behind else 'in front', hit)
        check('Revenge (%s): super armor on the stance frames 8 - 12 (the hit seen at 12)' % tag, armored == list(range(8, 13)),
              '%s' % armored)
        check('Revenge (%s): the hit costs nothing (percent back to 30)' % tag, abs(gm.pct - 30.0) < 1e-3, '%g' % gm.pct)
        check('Revenge (%s): the counter %s at the next frame' % (tag, '0x231' if air else '0x251'),
              counter_at == 12 and gm.motion == (0x231 if air else 0x251), '%s %s' % (counter_at, hex(gm.motion)))
        check('Revenge (%s): %s' % (tag, 'turned to him, model too' if behind else 'not turned'),
              (gm.lr, gm.rot) == ((-1.0, -1.0) if behind else (1.0, 1.0)), '%s' % ((gm.lr, gm.rot),))
        n0 = len(gm.calls)
        b.call('gao_lw_end')
        r = min(1.5 + 0.075 * hit, 3.0)
        bits = 0x20 if r < 1.8 else 0x10 if r < 2.6 else 0x30
        check('Revenge (%s): the power, rate %.2f -> marker 0x%X' % (tag, r, 0x4B490000 + bits),
              gm.ints.get(MARKER) == 0x4B490000 + bits, hex(gm.ints.get(MARKER, 0)))
        aura = [a for s, a in gm.calls[n0:] if s == 0x1C and a[:2] == [0x2717, AURA]]
        check('Revenge (%s): the aura on 5 joints' % tag, sorted(a[2] for a in aura) == [3, 5, 9, 15, 21],
              '%s' % [a[2] for a in aura])
        # spent: a hit that lands outside Revenge's status
        b.g('global4', 0x2A)
        b.call('gao_frame')
        check('Revenge (%s): kept while nothing lands' % tag, gm.ints.get(MARKER) == 0x4B490000 + bits)
        gm.hit_now = 1.0
        n0 = len(gm.calls)
        b.call('gao_frame')
        off = [a for s, a in gm.calls[n0:] if s == 0x1C and a[:2] == [0x2723, AURA]]
        check('Revenge (%s): the next hit that lands spends it (marker 0, aura off)' % tag,
              gm.ints.get(MARKER) == 0 and off, hex(gm.ints.get(MARKER, 0)))
    # lost to 36 % and to a KO
    for what, pct in (('36 % taken', 30.0 + 36.0), ('a KO (percent back to 0)', 0.0)):
        b = Gao(path)
        gm = b.gm
        b.situation(0)
        b.call('gao_rv_on', f2i(10.0))
        b.g('global4', 0)
        gm.pct = pct
        b.call('gao_frame')
        check('Revenge: %s ends the power' % what, gm.ints.get(MARKER) == 0, hex(gm.ints.get(MARKER, 0)))
    # a second counter stacks with the ExeFS's correction (main.bin 0xaba1b4): 10 % then 10 % -> 2.25, then
    # 2.25 + (1 - 0.5 x 1.25 / 2) x 1.25 = 3.11, capped at 3.0
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.g('global4', 0)
    b.call('gao_rv_on', f2i(10.0))
    check('Revenge: one 10 % counter, rate 2.25 -> x2 (0x10)', gm.ints.get(MARKER) == 0x4B490010,
          hex(gm.ints.get(MARKER, 0)))
    b.call('gao_rv_on', f2i(10.0))
    check('Revenge: a second 10 % counter stacks to 3.0 -> x3.2 (0x30)', gm.ints.get(MARKER) == 0x4B490030,
          hex(gm.ints.get(MARKER, 0)))
    # the timer: special_lw_revenge_time 60 x 60 frames
    for f in range(3599):
        b.call('gao_frame')
    kept = gm.ints.get(MARKER) == 0x4B490030
    b.call('gao_frame')
    check('Revenge: kept 3599 frames, ends at 3600 (60 s)', kept and gm.ints.get(MARKER) == 0,
          '%s %s' % (kept, hex(gm.ints.get(MARKER, 0))))
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.call('gao_lw_main')
    for f in range(1, 60):
        gm.frame = float(f)
        b.call('gao_lw_loop')
    b.call('gao_lw_end')
    check('Revenge: no hit, no power', MARKER not in gm.ints)


def cross_chop(path):
    for air in (0, 2):
        b = Gao(path)
        gm = b.gm
        b.situation(air)
        gm.stick_x = -0.6
        b.call('gao_hi_main')
        check('Cross Chop (%s): the stick back turns him' % ('air' if air else 'ground'), (gm.lr, gm.rot) == (-1.0, -1.0))
        check('Cross Chop (%s): the start %s' % ('air' if air else 'ground', '0x245' if air else '0x241'),
              gm.motion == (0x245 if air else 0x241), hex(gm.motion))
        gm.stick_x = 0.0
        arm, rose = [], None
        for f in range(1, 31):
            gm.frame = float(f)
            gm.end = f == 30
            n0 = len(gm.calls)
            b.call('gao_hi_loop')
            d = [a for s, a in gm.calls[n0:] if s == 0x24 and a[:2] == [0xB, 3]]
            if d and abs(i2f(d[-1][2]) - 11.99) < 1e-3:
                arm.append(f)
            if rose is None and [a for s, a in gm.calls[n0:] if s == 0x10 and a[:2] == [0x11, 1] and i2f(a[2]) > 1.0]:
                rose = f
            if not air and f == 6:
                check('Cross Chop (ground): in the air at 6 (func_20(2): its situation set)',
                      bool([a for s, a in gm.calls[n0:] if s == 0x1A and a == [0x2710, 0x5]]))
        check('Cross Chop (%s): the armor (11.99) on 4 - 15 only' % ('air' if air else 'ground'), arm == list(range(4, 16)),
              '%s' % arm)
        if air:
            check('Cross Chop (air): the rise at frame 9', rose == 9, '%s' % rose)
        check('Cross Chop (%s): the hover 0x225 at the start\'s end' % ('air' if air else 'ground'), gm.motion == 0x225,
              hex(gm.motion))
        gm.end = False
        b.situation(2)
        for f in range(1, 12):
            gm.frame = float(f)
            n0 = len(gm.calls)
            b.call('gao_hi_loop')
            if gm.motion == 0x211:
                break
        check('Cross Chop (%s): the dive 0x211 at the hover\'s 10' % ('air' if air else 'ground'),
              gm.motion == 0x211 and f == 10, '%s %d' % (hex(gm.motion), f))
        sp, ang = (5.3, 307.0) if air else (4.7, 302.0)
        import math
        want = (sp * math.cos(math.radians(ang)) * gm.lr, sp * math.sin(math.radians(ang)))
        vx = [i2f(a[2]) for s, a in gm.calls[n0:] if s == 0x10 and a[:2] == [0x11, 3]]
        vy = [i2f(a[2]) for s, a in gm.calls[n0:] if s == 0x10 and a[:2] == [0x11, 1]]
        check('Cross Chop (%s): the dive at %g / %g degrees (%.2f, %.2f)' % ('air' if air else 'ground', sp, ang, *want),
              vx and vy and abs(vx[-1] - want[0]) < 0.01 and abs(vy[-1] - want[1]) < 0.01, '%s %s' % (vx, vy))
        b.situation(0, prev=2)
        gm.frame = 5.0
        b.call('gao_hi_loop')
        check('Cross Chop (%s): the bound 0x219 on landing' % ('air' if air else 'ground'), gm.motion == 0x219,
              hex(gm.motion))
        b.situation(0)
        gm.end = True
        b.call('gao_hi_loop')
        check('Cross Chop (%s): Wait at the bound\'s end' % ('air' if air else 'ground'), gm.status[-1:] == [0],
              '%s' % gm.status)


def alolan_whip(path):
    for press in (True, False):
        b = Gao(path)
        gm = b.gm
        b.situation(0)
        b.call('func_2319')
        for f in range(1, 96):
            gm.frame = float(f)
            gm.special_pressed = press and f == 40
            gm.end = f == 95
            b.call('func_2320')
            if gm.status:
                break
        check('Alolan Whip: the toss goes to the hit status 0x161 (not the jump 0x15F)', gm.status == [0x161],
              '%s' % [hex(x) for x in gm.status])
        b.g('global6', 0x161)
        n0 = len(gm.calls)
        b.call('func_2349')
        check('Alolan Whip: the toss\'s exit keeps the catch for the hit',
              not [a for s, a in gm.calls[n0:] if s == 0x3B])
        b.call('func_2325')
        want = 0x239 if press else 0x235
        check('Alolan Whip: special %s -> %s' % ('pressed' if press else 'not pressed', hex(want)), gm.motion == want,
              hex(gm.motion))


def darkest_lariat(path):
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.call('gao_n_main')
    gm.stick_x = 1.0
    xs = []
    for f in range(1, 12):
        gm.frame = float(f)
        n0 = len(gm.calls)
        b.call('gao_n_loop')
        xs += [round(i2f(a[2]), 4) for s, a in gm.calls[n0:] if s == 0x10 and a[:2] == [0x11, 3]]
    check('Darkest Lariat: the stick 0.075 a frame up to 0.5', xs[:7] == [0.075, 0.15, 0.225, 0.3, 0.375, 0.45, 0.5]
          and xs[-1] == 0.5, '%s' % xs)
    gm.stick_x = 0.0
    b.call('gao_n_loop')
    v = [round(i2f(a[2]), 4) for s, a in gm.calls if s == 0x10 and a[:2] == [0x11, 3]][-1]
    check('Darkest Lariat: braking 0.01 without the stick', v == 0.49, '%s' % v)


def sweep(path):
    for motion, fire3, chop in ((0x1A5, False, True), (0x1A6, False, True), (0x211, True, False), (0x50, True, True)):
        b = Gao(path)
        gm = b.gm
        gm.motion = motion
        b.g('global4', 0x154)
        b.call('gao_frame')
        k = {a[1] for s, a in gm.calls if s == 0x1C and a[0] == 0x2723}
        check('sweep (motion 0x%X): belt fire %s, chop effects %s' % (motion, 'off' if fire3 else 'kept',
              'off' if chop else 'kept'), (FIRE3 in k) == fire3 and (set(CHOP) <= k) == chop and not (set(CHOP) & k and not chop),
              '%s' % sorted(hex(x) for x in k))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else compiled()
    revenge(path)
    cross_chop(path)
    alolan_whip(path)
    darkest_lariat(path)
    sweep(path)
    print('%d problem(s)' % len(PROBLEMS))
    return 1 if PROBLEMS else 0


if __name__ == '__main__':
    sys.exit(main())
