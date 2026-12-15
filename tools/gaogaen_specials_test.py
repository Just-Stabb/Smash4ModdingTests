#!/usr/bin/env python3
"""Incineroar (gaogaen) v3 MSC checks: his compiled gaogaen.mscsb run in rolloff_hold_test's MSC interpreter against a
small model of the game (fighters/gaogaen/README.md "v2", "v3").

  python3 -I tools/gaogaen_specials_test.py [GAOGAEN.mscsb]   (default: compiled now from fighters/gaogaen/gaogaen.c)

The model: the status functions are called as the game does (main, then the loop each frame, the end at the change); a
status change is func_16 -> global11 (func_79: StatusModule(3, status)), recorded; the motion frame / end, the
special button, the stick, his vertical speed, the situation, the float work variables (his percent 0x0F000117, the
nearest opponent's side 0x0F000010, "a hit landed this frame" 0x0F0000A1, SELF_HITSTOP 0x0F000044; written ones kept:
POWER_MUL_5TH 0x0F0003FA, REACTION_MUL_3RD 0x0F0003FC, work float 0) are the test's. Every other call answers 0. Checked:
 1. Revenge: super armor (DamageModule 0xB, 1) only on the stance's frames 8 - 27; a hit there costs him 0.4 of its
    damage (special_lw_hit_damage_mul), his hitstop x 1.5, turns him (reverse_lr, then the model: PostureModule 1 / 2)
    to an opponent behind (not one in front), plays the counter (0x251 ground, 0x231 air), starts Revenge (Ultimate's
    rate, the aura on five joints); the counter itself unboosted and its damage not counted; then each of
    revenge_data's statuses gets damage x rate / knockback x 1 + (rate - 1) / 2 x (reaction_mul - 1), the x1 ones x1,
    the others leave them; spent at the end of a status a hit landed in (but the exceptions; Cross Chop's dive at the
    bound's end), after a throw, 36 % taken, a KO, 3600 frames; a whiffed attack costs its sub_sec; stacking with the
    correction; no hit, no power;
 2. Cross Chop: ground start 0x241 (air at 6), the air start keeping 0.3 of his vertical speed, the hover 0x225 at the
    start's end, the dive 0x211 at the hover's 10 at Ultimate's vector (4.7 at 302 degrees; from the air 5.3 at 307;
    the stick back at the hover: fall_2's 285 / 294), the bound 0x219 on landing back in the air (1.3 up, 1.0 forward,
    brake 0.02), its landing LandingFallSpecial 35 frames, its end in the air SpecialFall; the stick back turns him at
    the start; the start's armor (DamageModule 0xB, 3, 11.99) on frames 4 - 15 only;
 3. Alolan Whip (v8, tools/gaogaen_rope.py's Timeline from Ultimate's vl.prc / ExeFS): the toss (0x15E) goes to the
    hit status 0x161 (not Bowser's jump 0x15F); special pressed before the lariat area (GAO_S_AREA_START) -> the
    Shoulder (0x235) at the area, in it (up to GAO_S_AREA_END) -> the Lariat (0x239) at once at motion rate 1 - 2 by
    how far in, none (or a press after the area) -> the failure at GAO_S_FAIL: the Shoulder from GAO_S_FAIL_FRAME;
    the toss's exit keeps the catch; alolan_ropes: the toss makes his rope article (the spawn vars VAR_24 - 29, the
    retries, a new seq each time), the bend command at GAO_S_BEND, the end on the release / any other status;
 4. Darkest Lariat: the stick moves him 0.075 a frame up to 0.5 (world X), brakes 0.01 without it;
 5. the sweep: the entry's belt fire killed outside the entry motions only; the chop's effects outside the dive;
 6. with GAO_EFF (effect.bin) / GAO_FX (the bank's folder): the bound's sys_bomb_b on its three sets, no effects
    where Ultimate has no effect script, every id inside the efc and every efc entry on a ptcl set (effects());
 8. v6, the down tilt's end (the user, v4 / v5: "leaves him crouching unless he does another action"): AttackLw3
    (0x2A) at its motion's end with the stick above the common squat threshold (-0.66, 0x200001A) -> SquatRv (0x15)
    at once -> Wait (0) at its end; held down -> SquatWait (0x12, as Ultimate's status_AttackLw3_Main 0x7200087550),
    where he stays while it is held, and SquatWait still stands him up once it is let go;
 7. v5, the follow-through poses: jab 3 / dash attack / forward, up, down smash that hit a hurtbox
    (AttackModule(0x2726, 0x2): the test's hit kinds) change to their hit motion (0x53 / 0x54 / 0x60 / 0x55 / 0x66) at
    Ultimate's FOLLOW_THROUGH frame (14 / 20 / 24 / 24 / 30), once; not on a whiff, a shield hit, a hit in an earlier
    jab, another status; never from the tilts (Ultimate has no hit pose for them).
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
PCT, SIDE, HIT_NOW, HITSTOP = 0x0F000117, 0x0F000010, 0x0F0000A1, 0x0F000044
POWER_5TH, REACTION_3RD = 0x0F0003FA, 0x0F0003FC   # tools/power_mul_cave.py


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
        self.lr, self.rot, self.stick_x, self.vy = 1.0, 1.0, 0.0, 0.0
        self.f = {PCT: 30.0, SIDE: 0.0, HIT_NOW: 0.0, HITSTOP: 10.0}
        self.calls, self.status, self.ints = [], [], {}
        self.terms = set()
        self.hit_kinds = 0                                    # AttackModule +0xC4: 1 << kind (1 hurtbox, 2 shield)
        self.flags = set()                                    # v8: WorkModule(0x10, flag) is on

    pct = property(lambda self: self.f[PCT], lambda self, v: self.f.__setitem__(PCT, v))
    side = property(lambda self: self.f[SIDE], lambda self, v: self.f.__setitem__(SIDE, v))
    hit_now = property(lambda self: self.f[HIT_NOW], lambda self, v: self.f.__setitem__(HIT_NOW, v))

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
        if sid == 0x2E and a and a[0] == 0x2726:              # AttackModule(0x2726, mask): connected this frame
            return int(bool(self.hit_kinds & (a[1] if len(a) > 1 else 0x7F)))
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
        if sid == 0x11 and a == [1, 0xFFFFFFFF]:             # KineticModuleF(1, -1): his vertical speed
            return f2i(self.vy)
        if sid == 0xF and a == [0]:
            return f2i(self.stick_x)
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            return f2i(self.f.get(a[1], 0.0))
        if sid == 0x16 and len(a) == 3 and a[0] == 0:          # WorkModule(0, value, float)
            self.f[a[2]] = i2f(a[1])
            return 0
        if sid == 0x16 and len(a) == 2 and a[0] == 0x16:       # WorkModule(0x16 / 0x15, term): enable / is enabled
            self.terms.add(a[1])
            return 0
        if sid == 0x16 and len(a) == 2 and a[0] == 0x15:
            return int(a[1] in self.terms)
        if sid == 0x16 and len(a) == 2 and a[0] == 0x10:
            return int(a[1] in self.flags)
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


def rv_ready(path, d=10.0):
    """a Gao with Revenge from a d % counter (rate 1 + 0.5 + 0.075 d), standing (Wait, status 0)"""
    b = Gao(path)
    b.situation(0)
    b.g('global4', 0)
    b.call('gao_frame')
    b.call('gao_rv_add', f2i(d))
    return b


def rv_status(b, s, hit=False, **g):
    """one frame in his status s (globals g: the move's phase), hit: one of his attacks lands"""
    for k, v in g.items():
        b.g(k, v)
    b.g('global4', s)
    b.gm.hit_now = 1.0 if hit else 0.0
    b.call('gao_frame')
    b.gm.hit_now = 0.0


def rv_muls(b):
    return b.gm.f.get(POWER_5TH), b.gm.f.get(REACTION_3RD)


# revenge_data's reaction_mul by his status (fighter/gaogaen/param/vl.prc; the statuses as Ultimate's: gao_rv_ukind)
RV_BOOST = [('jab', 0x25, {}, 1.2), ('dash attack', 0x27, {}, 1.15), ('forward tilt', 0x28, {}, 1.15),
            ('up tilt', 0x29, {}, 1.15), ('down tilt', 0x2A, {}, 1.15), ('forward smash', 0x2D, {}, 1.2),
            ('down smash', 0x30, {}, 1.2), ('up smash', 0x33, {}, 1.2), ('aerial', 0x34, {}, 1.15),
            ('throw', 0x3E, {}, 1.1), ('item throw', 0x8C, {}, 1.0), ('item swing', 0x92, {}, 1.0),
            ('Darkest Lariat', 0x152, {}, 1.1), ('Alolan Whip start', 0x153, {}, 1.2), ('Alolan Whip toss', 0x15E, {}, 1.2),
            ('the Lariat', 0x161, {'gao_s_lariat': 1}, 1.2), ('the Shoulder', 0x161, {'gao_s_lariat': 0}, 1.2),
            ('Cross Chop hover', 0x154, {'gao_hi_phase': 1}, 1.0), ('Cross Chop dive', 0x154, {'gao_hi_phase': 2}, 1.0),
            ('Cross Chop landing', 0x154, {'gao_hi_phase': 3}, 1.0)]
RV_ONE = [('run', 0x4, {}), ('pummel', 0x3B, {}), ('getup attack', 0x56, {}), ('ledge attack', 0x75, {}),
          ('trip attack', 0x85, {}), ('Cross Chop start', 0x154, {'gao_hi_phase': 0})]
RV_LEFT = [('Wait', 0, {}), ('a jump', 0xB, {}), ('Revenge', 0x155, {'gao_lw_phase': 0}),
           ('forward smash charge', 0x2B, {})]


def revenge(path):
    for air, behind, hit, pct in ((0, True, 12.0, 30.0), (0, False, 12.0, 30.0), (2, True, 30.0, 30.0),
                                  (0, False, 2.0, 30.0), (0, False, 1.0, 0.0)):
        b = Gao(path)
        gm = b.gm
        b.situation(air)
        gm.side = 5.0 if behind else -5.0
        gm.pct = pct
        b.g('global4', 0x155)
        b.call('gao_frame')
        b.call('gao_lw_main')
        armored, counter_at, aura, hitstop = [], None, [], None
        for f in range(1, 40):
            gm.frame = float(f)
            if f == 12:
                gm.pct += hit
            n0 = len(gm.calls)
            b.call('gao_lw_loop')
            b.call('gao_frame')
            arm = [a for s, a in gm.calls[n0:] if s == 0x24 and a[:2] == [0xB, 1]]
            if arm:
                armored.append(f)
            aura += [a for s, a in gm.calls[n0:] if s == 0x1C and a[:2] == [0x2717, AURA]]
            if gm.motion in (0x251, 0x231) and counter_at is None:
                counter_at = f
                hitstop = gm.f[HITSTOP]
                break
        tag = '%s, opponent %s, %g %% at %g %%' % ('air' if air else 'ground', 'behind' if behind else 'in front', hit,
                                                   pct)
        check('Revenge (%s): super armor on the stance frames 8 - 12 (the hit seen at 12)' % tag,
              armored == list(range(8, 13)), '%s' % armored)
        check('Revenge (%s): he keeps 0.4 of the hit (special_lw_hit_damage_mul)' % tag,
              abs(gm.pct - (pct + 0.4 * hit)) < 1e-3, '%g' % gm.pct)
        check('Revenge (%s): his hitstop x 1.5 (special_lw_hit_stop_mul)' % tag, hitstop == 15.0, '%s' % hitstop)
        check('Revenge (%s): the counter %s at the next frame' % (tag, '0x231' if air else '0x251'),
              counter_at == 12 and gm.motion == (0x231 if air else 0x251), '%s %s' % (counter_at, hex(gm.motion)))
        check('Revenge (%s): %s' % (tag, 'turned to him, model too' if behind else 'not turned'),
              (gm.lr, gm.rot) == ((-1.0, -1.0) if behind else (1.0, 1.0)), '%s' % ((gm.lr, gm.rot),))
        r = min(1.5 + 0.075 * hit, 3.0)
        check('Revenge (%s): Revenge on, rate %.3f, the aura on 5 joints' % (tag, r),
              b.g('gao_rv_on') == 1 and abs(i2f(b.g('gao_rv_rate')) - r) < 1e-4
              and sorted(a[2] for a in aura) == [3, 5, 9, 15, 21],
              '%s %g %s' % (b.g('gao_rv_on'), i2f(b.g('gao_rv_rate')), [a[2] for a in aura]))
        check('Revenge (%s): the counter itself not boosted, its damage not counted' % tag,
              rv_muls(b) == (None, None) and i2f(b.g('gao_rv_taken')) == 0.0,
              '%s %g' % (rv_muls(b), i2f(b.g('gao_rv_taken'))))
        b.call('gao_lw_end')
        rv_status(b, 0)
        rv_status(b, 0x2D)
        p5, p3 = rv_muls(b)
        check('Revenge (%s): then his forward smash x %.3f damage, x %.4f knockback' % (tag, r, 1 + (r - 1) / 2 * 0.2),
              p5 is not None and abs(p5 - r) < 1e-4 and abs(p3 - (1 + (r - 1) / 2 * 0.2)) < 1e-4, '%s %s' % (p5, p3))
    # the power by status (the ExeFS's 0xab9800): x rate damage, 1 + (rate - 1) / 2 x (reaction_mul - 1) knockback
    r = 2.25
    for name, s, g, react in RV_BOOST:
        b = rv_ready(path)
        rv_status(b, s, **g)
        p5, p3 = rv_muls(b)
        want = 1 + (r - 1) / 2 * (react - 1)
        check('Revenge: %s (0x%X) x %.2f damage, x %.4f knockback' % (name, s, r, want),
              p5 is not None and abs(p5 - r) < 1e-4 and abs(p3 - want) < 1e-4, '%s %s' % (p5, p3))
    for name, s, g in RV_ONE:
        b = rv_ready(path)
        rv_status(b, 0x2D)
        rv_status(b, s, **g)
        check('Revenge: %s (0x%X) not boosted (x 1, Revenge kept)' % (name, s),
              rv_muls(b) == (1.0, 1.0) and b.g('gao_rv_on') == 1, '%s' % (rv_muls(b),))
    for name, s, g in RV_LEFT:
        b = rv_ready(path)
        rv_status(b, 0x25)
        rv_status(b, s, **g)
        check('Revenge: %s (0x%X) leaves the multipliers as they were' % (name, s),
              rv_muls(b) == (r, 1 + (r - 1) / 2 * 0.2), '%s' % (rv_muls(b),))
    # spent: the status a boosted hit landed in ends
    for name, s, g, s2, g2, kept in (('jab', 0x25, {}, 0, {}, False), ('aerial', 0x34, {}, 0, {}, False),
                                     ('the Lariat', 0x161, {'gao_s_lariat': 1}, 0, {}, False),
                                     ('Darkest Lariat', 0x152, {}, 0, {}, False),
                                     ('run', 0x4, {}, 0, {}, True), ('getup attack', 0x56, {}, 0, {}, True),
                                     ('pummel', 0x3B, {}, 0x3E, {}, True),
                                     ('Alolan Whip start', 0x153, {}, 0x15E, {}, True),
                                     ('Cross Chop start', 0x154, {'gao_hi_phase': 0}, 0x154, {'gao_hi_phase': 1}, True),
                                     ('Cross Chop dive (to its landing)', 0x154, {'gao_hi_phase': 2}, 0x154,
                                      {'gao_hi_phase': 3}, True)):
        b = rv_ready(path)
        rv_status(b, s, hit=True, **g)
        n0 = len(b.gm.calls)
        rv_status(b, s2, **g2)
        off = [a for sid, a in b.gm.calls[n0:] if sid == 0x1C and a[:2] == [0x2723, AURA]]
        if kept:
            check('Revenge: a hit landing in %s keeps it' % name, b.g('gao_rv_on') == 1)
        else:
            check('Revenge: a hit landing in %s spends it at its end (x 1, aura off)' % name,
                  b.g('gao_rv_on') == 0 and rv_muls(b) == (1.0, 1.0) and off and abs(i2f(b.g('gao_rv_rate')) - 1) < 1e-6,
                  '%s %s' % (b.g('gao_rv_on'), rv_muls(b)))
    b = rv_ready(path)
    rv_status(b, 0x154, hit=True, gao_hi_phase=2)
    rv_status(b, 0x154, gao_hi_phase=3)
    rv_status(b, 0)
    check('Revenge: the dive\'s hit spent at the landing\'s end', b.g('gao_rv_on') == 0)
    b = rv_ready(path)
    rv_status(b, 0x3E)
    rv_status(b, 0)
    check('Revenge: any throw ends it (no hit needed)', b.g('gao_rv_on') == 0 and rv_muls(b) == (1.0, 1.0))
    # a whiffed attack: revenge_data[n].sub_sec x 60 frames of the timer
    for name, s, g, s2, sub in (('jab', 0x25, {}, 0, 120), ('dash attack', 0x27, {}, 0, 240), ('up tilt', 0x29, {}, 0, 240),
                                ('forward smash', 0x2D, {}, 0, 300), ('aerial', 0x34, {}, 0, 180),
                                ('item swing', 0x92, {}, 0, 180), ('Darkest Lariat', 0x152, {}, 0, 300),
                                ('Alolan Whip start (to Wait)', 0x153, {}, 0, 300),
                                ('Alolan Whip start (to the toss)', 0x153, {}, 0x15E, 0),
                                ('the Shoulder', 0x161, {'gao_s_lariat': 0}, 0, 300),
                                ('Cross Chop dive (to the landing)', 0x154, {'gao_hi_phase': 2}, 0x154, 0),
                                ('pummel', 0x3B, {}, 0, 0), ('run', 0x4, {}, 0, 0)):
        b = rv_ready(path)
        t0 = b.g('gao_rv_timer')
        rv_status(b, s, **g)
        rv_status(b, s2, gao_hi_phase=3) if s2 == 0x154 else rv_status(b, s2)
        t = b.g('gao_rv_timer')
        check('Revenge: a whiffed %s costs %d frames' % (name, sub), t0 == 3600 and t == t0 - 2 - sub, '%d -> %d' % (t0, t))
    # 36 % taken (not by the counters), a KO, the timer
    for what, s, pct, on in (('35.9 % taken: kept', 0, 30.0 + 35.9, 1), ('36 % taken ends it', 0, 30.0 + 36.0, 0),
                             ('40 % taken in the stance: not counted', 0x155, 70.0, 1),
                             ('a KO (percent back to 0) ends it', 0, 0.0, 0)):
        b = rv_ready(path)
        b.gm.pct = pct
        rv_status(b, s)
        check('Revenge: %s' % what, b.g('gao_rv_on') == on, '%s' % b.g('gao_rv_on'))
    # a second counter stacks with the ExeFS's correction (main.bin 0xaba1b4): 10 % then 10 % -> 2.25, then
    # 2.25 + (1 - 0.5 x 1.25 / 2) x 1.25 = 3.11, capped at 3.0; the timer back to 3600
    b = rv_ready(path)
    check('Revenge: one 10 % counter, rate 2.25', abs(i2f(b.g('gao_rv_rate')) - 2.25) < 1e-5, '%g' % i2f(b.g('gao_rv_rate')))
    for f in range(100):
        rv_status(b, 0)
    b.call('gao_rv_add', f2i(10.0))
    check('Revenge: a second 10 % counter stacks to 3.0 (capped), the timer back to 3600',
          abs(i2f(b.g('gao_rv_rate')) - 3.0) < 1e-5 and b.g('gao_rv_timer') == 3600, '%g' % i2f(b.g('gao_rv_rate')))
    b = rv_ready(path)
    b.call('gao_rv_add', f2i(2.0))
    want = 2.25 + (1 - 0.5 * 1.25 / 2) * (0.5 + 0.075 * 2)
    check('Revenge: 10 %% then 2 %% -> %.4f' % want, abs(i2f(b.g('gao_rv_rate')) - want) < 1e-4, '%g' % i2f(b.g('gao_rv_rate')))
    # the timer: special_lw_revenge_time 60 x 60 frames
    for f in range(3599):
        rv_status(b, 0)
    kept = b.g('gao_rv_on') == 1
    rv_status(b, 0)
    check('Revenge: kept 3599 frames, ends at 3600 (60 s)', kept and b.g('gao_rv_on') == 0)
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.g('global4', 0x155)
    b.call('gao_lw_main')
    for f in range(1, 60):
        gm.frame = float(f)
        b.call('gao_lw_loop')
        b.call('gao_frame')
    b.call('gao_lw_end')
    rv_status(b, 0x2D)
    check('Revenge: no hit, no power', b.g('gao_rv_on') == 0 and rv_muls(b) == (None, None), '%s' % (rv_muls(b),))


def resets(gm, n0, energy):
    """KineticModule(0xE, energy, type, x, y, ...) calls since n0: [(type, x, y)]"""
    return [(a[2], round(i2f(a[3]), 4), round(i2f(a[4]), 4)) for s, a in gm.calls[n0:]
            if s == 0x10 and len(a) >= 5 and a[:2] == [0xE, energy]]


def kops(gm, n0, op, energy):
    return [round(i2f(a[2]), 4) for s, a in gm.calls[n0:] if s == 0x10 and len(a) >= 3 and a[:2] == [op, energy]]


def ktype(gm, n0):
    return [a[1] for s, a in gm.calls[n0:] if s == 0x10 and len(a) == 2 and a[0] == 0]


def loop_sets(gm, n0):
    """speed sets (op 0x11 on energies 1 / 3, op 0xE) since n0: none may come from a loop (S21: in game they didn't move)"""
    return [a[:2] for s, a in gm.calls[n0:] if s == 0x10 and len(a) >= 2 and a[0] in (0x11, 0xE) and a[1] in (1, 3)]


def hi_enter(b):
    """the status change the loop asked for: Cross Chop again (its next part: gao_hi_main), anything else recorded"""
    gm = b.gm
    if gm.status[-1:] == [0x154]:
        gm.status.pop()
        gm.frame, gm.end = 0.0, False
        n0 = len(gm.calls)
        b.call('gao_hi_end')
        b.call('gao_hi_main')
        return n0
    return None


def cross_chop(path):
    import math
    for air, back, bound_end in ((0, False, 'land'), (2, False, 'land'), (0, True, 'air'), (2, True, 'land')):
        tag = '%s%s' % ('air' if air else 'ground', ', stick back at the hover' if back else '')
        b = Gao(path)
        gm = b.gm
        gm.f[0x3000016] = 1.0                   # his air speed
        b.situation(air)
        gm.stick_x = -0.6
        gm.vy = -1.0
        n0 = len(gm.calls)
        b.call('gao_hi_main')
        check('Cross Chop (%s): the stick back turns him' % tag, (gm.lr, gm.rot) == (-1.0, -1.0))
        gm.stick_x = 0.6
        gm.frame = 1.0
        b.call('gao_hi_loop')
        check('Cross Chop (%s): once only (FLAG C[46556]): the stick forward again doesn\'t turn him back' % tag,
              (gm.lr, gm.rot) == (-1.0, -1.0))
        gm.frame = 0.0
        check('Cross Chop (%s): the start %s' % (tag, '0x245' if air else '0x241'),
              gm.motion == (0x245 if air else 0x241), hex(gm.motion))
        if air:
            r = resets(gm, n0, 1)
            check('Cross Chop (air): the start keeps 0.3 of his vertical speed (special_air_hi_start_y_mul), set in the '
                  'main (gravity reset)', r and abs(r[0][2] + 0.3) < 1e-4, '%s' % r)
        else:
            # v6: 0xF (FIGHTER_KINETIC_TYPE_MOTION: the motion energy); v4 / v5's 0x6 (GROUND_STOP) had none
            check('Cross Chop (ground): the start on the motion kinetic type 0xF (its root rises 50: motion flag 0x4)',
                  ktype(gm, n0)[-1:] == [0xF], '%s' % ktype(gm, n0))
        gm.stick_x = 0.0
        arm, moved, sets = [], None, []
        for f in range(1, 31):
            gm.frame = float(f)
            gm.end = f == 30
            n0 = len(gm.calls)
            b.call('gao_hi_loop')
            sets += loop_sets(gm, n0)
            d = [a for s, a in gm.calls[n0:] if s == 0x24 and a[:2] == [0xB, 3]]
            if d and abs(i2f(d[-1][2]) - 11.99) < 1e-3:
                arm.append(f)
            if moved is None and 0x11 in ktype(gm, n0):
                moved = f
            if not air and f == 6:
                check('Cross Chop (ground): in the air at 6 (func_20(2): its situation set) on the air motion type 0x11',
                      bool([a for s, a in gm.calls[n0:] if s == 0x1A and a == [0x2710, 0x5]])
                      and ktype(gm, n0) == [0x11], '%s' % ktype(gm, n0))
                b.situation(2, 0)
        check('Cross Chop (%s): the armor (11.99) on 4 - 15 only' % tag, arm == list(range(4, 16)), '%s' % arm)
        if air:
            check('Cross Chop (%s): the motion alone moves him from frame 9 (FLAG_MOVE_TRANS: kinetic type 0x11)' % tag,
                  moved == 9, '%s' % moved)
        check('Cross Chop (%s): the start\'s loop sets no speed' % tag, not sets, '%s' % sets)
        check('Cross Chop (%s): Cross Chop again at the start\'s end (its next part)' % tag, gm.status == [0x154],
              '%s' % gm.status)
        b.situation(2)
        gm.vy = 0.0
        n0 = hi_enter(b)
        check('Cross Chop (%s): the hover 0x225, set up in its main (gravity from 0, -0.01 to 0.3; brake 0.12)' % tag,
              gm.motion == 0x225 and resets(gm, n0, 1)[:1] == [(0, 0.0, 0.0)] and kops(gm, n0, 0xF, 1) == [-0.01]
              and 0.3 in kops(gm, n0, 0x14, 1) and kops(gm, n0, 0x10, 3) == [0.12],
              '%s %s %s' % (hex(gm.motion), resets(gm, n0, 1), kops(gm, n0, 0x10, 3)))
        sets = []
        for f in range(1, 12):
            gm.frame = float(f)
            gm.stick_x = -0.7 * gm.lr if back else 0.5 * gm.lr     # back past 0.6 / forward
            n0 = len(gm.calls)
            b.call('gao_hi_loop')
            sets += loop_sets(gm, n0)
            if gm.status:
                break
        gm.stick_x = 0.0
        check('Cross Chop (%s): the hover\'s loop sets no speed, the dive at its 10' % tag,
              not sets and gm.status == [0x154] and f == 10, '%s %s %d' % (sets, gm.status, f))
        n0 = hi_enter(b)
        sp, ang = {(0, False): (4.7, 302.0), (2, False): (5.3, 307.0), (0, True): (4.7, 285.0),
                   (2, True): (5.3, 294.0)}[(air, back)]
        want = (round(sp * math.cos(math.radians(ang)) * gm.lr, 4), round(sp * math.sin(math.radians(ang)), 4))
        r1, r3 = resets(gm, n0, 1), resets(gm, n0, 3)
        check('Cross Chop (%s): the dive 0x211 at %g / %g degrees (%.2f, %.2f), set in its main' % (tag, sp, ang, *want),
              gm.motion == 0x211 and r1 and r3 and abs(r3[0][1] - want[0]) < 0.01 and abs(r1[0][2] - want[1]) < 0.01,
              '%s %s %s' % (hex(gm.motion), r1, r3))
        for f in range(1, 4):
            gm.frame = float(f)
            n0 = len(gm.calls)
            b.call('gao_hi_loop')
            check('Cross Chop (%s): the dive\'s loop frame %d sets no speed' % (tag, f), not loop_sets(gm, n0))
        b.situation(0, prev=2)
        gm.frame = 5.0
        b.call('gao_hi_loop')
        check('Cross Chop (%s): landing from the dive: Cross Chop again (the bound)' % tag, gm.status == [0x154],
              '%s' % gm.status)
        n0 = hi_enter(b)
        r1, r3 = resets(gm, n0, 1), resets(gm, n0, 3)
        check('Cross Chop (%s): the bound 0x219 back in the air, in its main: motion type 0x11 (its root\'s 12.9 hop), '
              'gravity from 1.3 up falling at most 2.3, 1.0 forward braking 0.02 (HI_BOUND 0x72058181c4)' % tag,
              gm.motion == 0x219 and 0x11 in ktype(gm, n0) and r1 and r1[0][2] == 1.3 and 2.3 in kops(gm, n0, 0x14, 1)
              and r3 and r3[0][1] == round(1.0 * gm.lr, 4) and kops(gm, n0, 0x10, 3) == [0.02]
              and [a for s, a in gm.calls[n0:] if s == 0x1A and a == [0x2710, 0x5]] and b.g('global18') == 2,
              '%s %s %s %s' % (hex(gm.motion), ktype(gm, n0), r1, r3))
        check('Cross Chop (%s): the bound drifts (the control energy, 0.5 of his air speed: HI_BOUND 0x720580a6c0)'
              % tag, controls(gm, n0) == [(0.5, 100.0)], '%s' % controls(gm, n0))
        b.situation(2, prev=0)
        gm.frame = 1.0
        b.call('gao_hi_loop')
        b.situation(2)
        for f in range(2, 8):
            gm.frame = float(f)
            b.call('gao_hi_loop')
        check('Cross Chop (%s): the bound goes on in the air' % tag, gm.status == [], '%s' % gm.status)
        if bound_end == 'land':
            b.situation(0, prev=2)
            gm.frame = 8.0
            b.call('gao_hi_loop')
            check('Cross Chop (%s): its landing: LandingFallSpecial (0x19), 35 frames' % tag,
                  gm.status[-1:] == [0x19] and gm.f.get(0) == 35.0, '%s %s' % (gm.status, gm.f.get(0)))
        else:
            gm.end = True
            b.call('gao_hi_loop')
            check('Cross Chop (%s): its end in the air: SpecialFall (0x10), 35 frames of landing' % tag,
                  gm.status[-1:] == [0x10] and gm.f.get(0) == 35.0, '%s %s' % (gm.status, gm.f.get(0)))
    bounce()


def cross_chop_turn(path):
    """v7 (user, v6: "can't turn up special's leap before it happens"): Ultimate's SPECIAL_HI loop (0x720581cfa0)
    turns him toward the stick past 0.3 once, on any of frames 0 - 9; not from 10"""
    for at, stick, want in ((5, -0.5, -1.0), (9, -0.4, -1.0), (10, -0.9, 1.0), (3, 0.5, 1.0), (3, -0.2, 1.0)):
        for air in (0, 2):
            b = Gao(path)
            gm = b.gm
            b.situation(air)
            b.call('gao_hi_main')
            for f in range(1, 14):
                gm.frame = float(f)
                gm.stick_x = stick if f == at else 0.0
                b.call('gao_hi_loop')
                if air == 0 and f == 6:
                    b.situation(2, 0)
            check('Cross Chop (%s): the stick at %g on frame %d: facing %g' % ('air' if air else 'ground', stick, at,
                                                                                want),
                  (gm.lr, gm.rot) == (want, want), '%s' % ((gm.lr, gm.rot),))


def bounce():
    """the bound's height and air time as Ultimate's: gravity (his air_accel_y 0.126) from 1.3, at most 2.3 down, plus
    the motion's root (SpecialHiBound's TransN, from GAO_PAC: a main.pac) on the motion energy. Ultimate: 14.8 high,
    26 frames (v3's game: gravity alone, the root drawn then snapped back: 6.1 high, 20 frames)"""
    pac = os.environ.get('GAO_PAC')
    if not pac:
        print('note bounce: GAO_PAC (his main.pac) not set: the bound\'s height not measured')
        return
    import omo
    vbn = os.environ.get('GAO_VBN')
    anims = dict(omo.pac_read(pac))
    t = [h for n, _p, h in omo.vbn_read(vbn) if n == 'TransN'][0]
    o = omo.Omo(anims['FitKoopaBodyMainD00SpecialNEnd.omo'])
    m = [o.sample(t, f)[0][1] for f in range(o.frames)]
    vy, y, peak, land = 1.3, 0.0, 0.0, None
    for f in range(1, 80):
        vy = max(vy - 0.126, -2.3)
        y += vy
        tot = y + m[min(f, len(m) - 1)]
        peak = max(peak, tot)
        if tot <= 0 and land is None:
            land = f
    check('Cross Chop: the bound %.1f high, landing at %s (Ultimate 14.8, 26)' % (peak, land),
          abs(peak - 14.8) < 0.5 and land == 26)


def motion_flags():
    """the slots' motion table flags (tools/gaogaen_motion_flags.py) are Ultimate's motion_list move / loop bits, and
    the vl byte 0 of the de-looped slots 1 (tools/gaogaen_build.py), as ultimate_acmd.py's rule"""
    import gaogaen_motion_flags as MF
    want = {0x215: 0x0, 0x221: 0x0, 0x219: 0x4, 0x229: 0x4, 0x22D: 0x4, 0x231: 0x4, 0x241: 0x4, 0x245: 0x4, 0x251: 0x4,
            0x255: 0x4, 0x257: 0x4}
    got = {i: MF.FLAGS[i][1] for i in want if i in MF.FLAGS}
    check('motion flags: Cross Chop\'s start / bound, Alolan Whip\'s start, Revenge\'s counters move him (0x4); '
          'Darkest Lariat doesn\'t loop', got == want, '%s' % {hex(k): hex(v) for k, v in got.items()})
    rpx = os.environ.get('GAO_RPX')
    if rpx:
        import mtable
        t = mtable.motion_table(rpx, 0x43)['main']
        bad = ['0x%X' % i for i, (o, n, _a, _u) in MF.FLAGS.items() if t[i][1] != n]
        check('motion flags in %s' % os.path.basename(rpx), not bad, ', '.join(bad))
    vl = os.environ.get('GAO_VL')
    if vl:
        import fighter_param_vl as V
        vf = V.load(vl, 'koopa')
        loop = [i for i, (_o, n, _a, _u) in MF.FLAGS.items() if not n & 2 and 0x211 <= i < 0x255
                and V.find(vf, 'm0[%d].0' % i, '0', {})[0][1].value != 1]
        check('vl byte 0 = 1 (played once) on every de-looped special slot in %s' % os.path.basename(vl), not loop,
              ', '.join('0x%X' % i for i in loop))


def effects():
    """the effect scripts (GAO_EFF: effect.bin) against the bank (GAO_FX: the folder with gaogaen.010d0000.efc /
    .ptcl): Cross Chop's bound plays Ultimate's sys_bomb_b, all three of ef_common's members (P_CmnBombGround1 /
    Main2 / Start2, one set each: 16 emitters a set at most), not Smash 4's common explosion (v1 - v3: 0x1000022);
    every id of the bank's inside the efc's entries and its entry on a set of the ptcl (v4 added three sets: an
    efc left from an earlier package points past them); Win2 / CatchDash, no effect script in Ultimate, draw none
    (v1 - v3: Bowser's win flashes, his dash-grab dust)"""
    eff, fx = os.environ.get('GAO_EFF'), os.environ.get('GAO_FX')
    if not eff:
        return
    import json
    import acmd
    import efc
    ids = json.load(open(os.path.join(ROOT, 'fighters', 'gaogaen', 'gaogaen_effects.json')))
    f = acmd.ACMDFile.load(eff)
    gfx = lambda sc: [p for c in sc for p in (c.params or [])[:1]   # noqa: E731
                      if ('Graphic' in c.name or 'EFFECT' in c.name) and isinstance(p, int)]
    bound = gfx(f.scripts.get(0x179E4623, []))    # slot 0x219 (FitKoopaSpecialHiBound)
    want = [int(ids[k], 16) for k in ('sys_bomb_b', 'sys_bomb_b#2', 'sys_bomb_b#3')]
    check('Cross Chop\'s bound plays sys_bomb_b\'s three sets', bound == want,
          ' '.join('0x%X' % i for i in bound))
    quiet = [n for n in ('win2', 'catchdash') if gfx(f.scripts.get(acmd.crc(n), []))]
    check('no effects where Ultimate has no effect script', not quiet, ', '.join(quiet))
    if fx:
        import ptcl
        e = efc.Efc(open(os.path.join(fx, 'gaogaen.010d0000.efc'), 'rb').read())
        bank = want[0] >> 16
        past = sorted({'0x%X' % p for sc in f.scripts.values() for c in sc for p in (c.params or [])
                       if isinstance(p, int) and p >> 16 == bank and (p & 0xFFFF) >= len(e.entries)})
        check('every id inside the efc\'s %d entries' % len(e.entries), not past, ' '.join(past))
        n = sum(ln.startswith('set ') for ln in
                ptcl.Ptcl(open(os.path.join(fx, 'gaogaen.010d0000.ptcl'), 'rb').read()).info().splitlines())
        off = [i for i, ent in enumerate(e.entries) if ent[1] > n]
        check('every efc entry on one of the ptcl\'s %d sets' % n, not off, ' '.join('0x%X' % i for i in off))


def air_momentum(path):
    """the air specials start with Ultimate's momentum, set in their mains (v3, user: "down special and side special
    keep his falling momentum")"""
    b = Gao(path)
    gm = b.gm
    b.situation(2)
    gm.vy = -1.5
    n0 = len(gm.calls)
    b.call('gao_lw_main')
    r1, r3 = resets(gm, n0, 1), resets(gm, n0, 3)
    check('Revenge (air): gravity reset to 0.7 of his fall (-1.05), the stop energy reset (x 0.6) braking 0.015, on the '
          'air motion type 0x11 (no air drift)',
          r1 and r1[0][2] == -1.05 and r3 and kops(gm, n0, 0x10, 3) == [0.015] and ktype(gm, n0) == [0x11],
          '%s %s %s' % (r1, r3, ktype(gm, n0)))
    # v6: Ultimate's stall rule (0x7205813e50, FLAG 0xb608): the first air stance of an airtime only
    b.call('gao_frame')
    b.call('gao_lw_end')
    n0 = len(gm.calls)
    b.call('gao_lw_main')
    r1 = resets(gm, n0, 1)
    check('Revenge (air, again before landing): no stall (his fall -1.5 kept)', r1 and r1[0][2] == -1.5, '%s' % r1)
    b.situation(0)
    b.call('gao_frame')
    b.situation(2, 0)
    b.call('gao_frame')
    n0 = len(gm.calls)
    b.call('gao_lw_main')
    r1 = resets(gm, n0, 1)
    check('Revenge (air, after landing): the stall again (-1.05)', r1 and r1[0][2] == -1.05, '%s' % r1)
    b = Gao(path)
    gm = b.gm
    b.g('gao_lw_air_used', 1)
    b.situation(1)
    b.call('gao_frame')
    b.situation(2, 1)
    gm.vy = -1.5
    b.call('gao_frame')
    n0 = len(gm.calls)
    b.call('gao_lw_main')
    r1 = resets(gm, n0, 1)
    check('Revenge (air): a ledge resets the stall', r1 and r1[0][2] == -1.05, '%s' % r1)
    # the counter (Ultimate's SPECIAL_LW_HIT): from 0 falling special_air_lw_hit_accel_y, no stop energy, its rate 1
    gm.pct += 10.0
    n0 = len(gm.calls)
    b.call('gao_lw_counter', f2i(10.0))
    r1, r3 = resets(gm, n0, 1), resets(gm, n0, 3)
    mm = [a for s, a in gm.calls[n0:] if s == 0x12 and a and a[0] in (0x35, 1)]
    check('Revenge (air counter): gravity from 0 at 0.02, no stop energy, on type 0x11',
          r1 == [(0, 0.0, 0.0)] and kops(gm, n0, 0xF, 1) == [-0.02] and not r3 and ktype(gm, n0) == [0x11],
          '%s %s %s %s' % (r1, kops(gm, n0, 0xF, 1), r3, ktype(gm, n0)))
    check('Revenge (counter): its motion at rate 1 (MotionModule 0x35, 1.0 before the motion: the stance\'s '
          'Set_Frame_Duration 0.5 / 1.5 not kept; user v5: "acting out of a successful counter takes much longer")',
          len(mm) >= 2 and mm[0][0] == 0x35 and abs(i2f(mm[0][1]) - 1.0) < 1e-6 and mm[1][:2] == [1, 0x231],
          '%s' % mm)
    alolan_whip_air(path)
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    n0 = len(gm.calls)
    b.call('func_2315')
    check('Alolan Whip (ground start): the motion type 0xF (the root\'s dash; not Bowser\'s 0x6)',
          ktype(gm, n0)[-1:] == [0xF], '%s' % ktype(gm, n0))
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    n0 = len(gm.calls)
    b.call('gao_n_main')
    b.call('gao_n_kinetic')
    check('Darkest Lariat (ground): the stick\'s energy 3 on under the motion type',
          [a for s, a in gm.calls[n0:] if s == 0x10 and a == [0xB, 3]])


def controls(gm, n0):
    """the control energy's set-ups since n0: [(its limit x, y)] when reset (op 0xE, 2), limited (0x15, 2), enabled"""
    if not resets(gm, n0, 2) or not [a for s, a in gm.calls[n0:] if s == 0x10 and a == [0xB, 2]]:
        return []
    return [(round(i2f(a[2]), 4), round(i2f(a[3]), 4)) for s, a in gm.calls[n0:]
            if s == 0x10 and len(a) == 4 and a[:2] == [0x15, 2]]


def alolan_whip_air(path):
    """v7 (user, v6: "his side special air stalls but never begins falling and he has infinite in the air"; "floats in
    place after finishing his attack"): Ultimate's air Alolan Whip kinetics (SPECIAL_S main 0x7205804070, sub
    0x7205823970; S_THROW 0x72058048c0; S_LARIAT / S_SHOULDER 0x7205805c50 / 0x7205805550) and its once-an-airtime
    flag (INVALID_SPECIAL_AIR_S, reset by FighterSpecializer_Gaogaen main.bin 0xab88e0)"""
    b = Gao(path)
    gm = b.gm
    gm.f[0x3000016] = 1.0                       # his air speed
    b.situation(2)
    gm.vy = -1.5
    n0 = len(gm.calls)
    b.call('func_2317')
    r1, r3 = resets(gm, n0, 1), resets(gm, n0, 3)
    check('Alolan Whip (air start, frame 0): his fall kept (gravity from -1.5), his speed braking 0.015, on the air '
          'motion type 0x11 with the motion energy off',
          ktype(gm, n0)[-1:] == [0x11] and r1 == [(0, 0.0, -1.5)] and r3 and kops(gm, n0, 0x10, 3) == [0.015]
          and [a for s, a in gm.calls[n0:] if s == 0x10 and a == [0xC, 0]], '%s %s %s' % (ktype(gm, n0), r1, r3))
    check('Alolan Whip (air start): no second one this airtime (gao_s_ok)', b.call('gao_s_ok') == 0)
    seen = {}
    for f in range(1, 80):
        gm.frame = float(f)
        n0 = len(gm.calls)
        b.call('func_2318')
        seen[f] = (ktype(gm, n0), resets(gm, n0, 1), resets(gm, n0, 3), controls(gm, n0))
    moves = {f: v for f, v in seen.items() if v != ([], [], [], [])}
    check('Alolan Whip (air start): the motion energy alone from MOVE_START (1): type 0x11, no gravity / stop',
          moves.get(1) == ([0x11], [], [], []), '%s' % (moves.get(1),))
    check('Alolan Whip (air start): MOVE_END (39): gravity from 0 (his fall begins), his speed braking',
          moves.get(39, ([],))[1:3] == ([(0, 0.0, 0.0)], [(9, 0.0, 0.0)]), '%s' % (moves.get(39),))
    check('Alolan Whip (air start): AIR_CONTROL (67): the drift, 0.7 of his air speed',
          moves.get(67) == ([], [], [], [(0.7, 100.0)]), '%s' % (moves.get(67),))
    check('Alolan Whip (air start): nothing set on the other frames', sorted(moves) == [1, 39, 67], '%s' % sorted(moves))
    b.call('gao_frame')
    check('Alolan Whip: still none in the same airtime', b.call('gao_s_ok') == 0)
    for st, what in ((0x46, 'a hit (Damage 0x46)'), (0x47, 'DamageFly'), (0x3C, 'CatchCut'), (0x43, 'CaptureJump'),
                     (0xB2, 'the rebirth')):
        b.g('gao_s_air_used', 1)
        b.g('global4', st)
        b.call('gao_frame')
        check('Alolan Whip: one air use again after %s' % what, b.call('gao_s_ok') == 1)
    b.g('global4', 0xE)
    for sit, what in ((0, 'landing'), (1, 'a ledge')):
        b.g('gao_s_air_used', 1)
        b.situation(sit)
        b.call('gao_frame')
        b.situation(2, sit)
        b.call('gao_frame')
        check('Alolan Whip: one air use again after %s' % what, b.call('gao_s_ok') == 1)
    b.g('gao_s_air_used', 1)
    b.g('global4', 0x10)
    b.call('gao_frame')
    check('Alolan Whip: not after an air move (SpecialFall 0x10)', b.call('gao_s_ok') == 0)
    b.situation(0)
    check('Alolan Whip: on the ground always', b.call('gao_s_ok') == 1)
    # the toss: Ultimate's S_THROW, no gravity, no drift: the stop energy alone
    b = Gao(path)
    gm = b.gm
    b.situation(2)
    n0 = len(gm.calls)
    b.call('func_2319')
    r1, r3 = resets(gm, n0, 1), resets(gm, n0, 3)
    check('Alolan Whip (air toss): no gravity (S_THROW clears it), x 0.2 braking 0.25, type 0x11 with the motion '
          'energy off',
          not r1 and r3 and kops(gm, n0, 0x10, 3) == [0.25] and ktype(gm, n0)[-1:] == [0x11]
          and [a for s, a in gm.calls[n0:] if s == 0x10 and a == [0xC, 0]], '%s %s %s' % (r1, r3, ktype(gm, n0)))
    # the hit: hangs on the motion, gravity from FLAG_ENABLE_GRAVITY, the drift from AIR_CONTROL
    for lariat, g, c in ((0, 42, 52), (1, 50, 58)):
        b = Gao(path)
        gm = b.gm
        gm.f[0x3000016] = 1.0
        b.situation(2)
        b.g('gao_s_lariat', lariat)
        b.g('gao_s_rate', 1.0)
        n0 = len(gm.calls)
        b.call('func_2325')
        tag = 'Lariat' if lariat else 'Shoulder'
        check('Alolan Whip (air %s): the motion energy alone at first (type 0x11, no gravity)' % tag,
              ktype(gm, n0)[-1:] == [0x11] and not resets(gm, n0, 1), '%s %s' % (ktype(gm, n0), resets(gm, n0, 1)))
        moves = {}
        for f in range(1, 70):
            gm.frame = float(f)
            gm.end = f == 69
            n0 = len(gm.calls)
            b.call('func_2326')
            v = (resets(gm, n0, 1), controls(gm, n0))
            if v != ([], []):
                moves[f] = v
        check('Alolan Whip (air %s): gravity from 0 at %d (FLAG_ENABLE_GRAVITY), the drift at %d (AIR_CONTROL), '
              'Fall at its end' % (tag, g, c),
              moves == {g: ([(0, 0.0, 0.0)], []), c: ([], [(0.7, 100.0)])} and gm.status[-1:] == [0xE],
              '%s %s' % (moves, gm.status))


def darkest_lariat_end(path):
    """Darkest Lariat ends at its motion's end (Ultimate's special_n main loop 0x7205825e60: MotionModule::is_end ->
    Wait / Fall), with nothing pressed"""
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.call('gao_n_main')
    for f in range(1, 90):
        gm.frame = float(f)
        gm.end = f == 85
        b.call('gao_n_loop')
        if gm.status:
            break
    check('Darkest Lariat: ends with no input at the motion\'s end (Wait)', gm.status[:1] == [0] and f == 85,
          '%s at %d' % (gm.status, f))


def _cf(name):
    import gaogaen_build as B
    return float(B.CONSTS[name].rstrip('f'))


def alolan_whip(path):
    """v8: the area / failure on the opponent's run back from the ropes (tools/gaogaen_rope.py Timeline, the toss
    motion's frames): pressed before the area -> the Shoulder from 0 as he enters it; in it -> the Lariat at once at
    rate 1 - 2 by how far in; after its end or never -> the failure (the Shoulder from GAO_S_FAIL_FRAME) at -6"""
    import math
    area, area_end, fail, ff = _cf('GAO_S_AREA_START'), _cf('GAO_S_AREA_END'), _cf('GAO_S_FAIL'), _cf('GAO_S_FAIL_FRAME')
    a1, f1 = math.ceil(area), math.ceil(fail)
    cases = [(None, f1, 'fail'), (40, a1, 'early'), (int(area) - 1, a1, 'early'), (a1, a1, 'lariat'),
             (a1 + 2, a1 + 2, 'lariat'), (int(area_end), int(area_end), 'lariat'), (int(area_end) + 1, f1, 'fail')]
    assert int(area_end) + 1 < fail
    for press, want_f, kind in cases:
        b = Gao(path)
        gm = b.gm
        b.situation(0)
        b.call('func_2319')
        at = None
        for f in range(1, 96):
            gm.frame = float(f)
            gm.special_pressed = press is not None and f == press
            gm.end = f == 95
            b.call('func_2320')
            if gm.status:
                at = f
                break
        tag = 'special %s' % ('not pressed' if press is None else 'pressed at %d' % press)
        check('Alolan Whip (%s): the toss goes to the hit status 0x161 (not the jump 0x15F) at %d' % (tag, want_f),
              gm.status == [0x161] and at == want_f, '%s at %s' % ([hex(x) for x in gm.status], at))
        b.g('global6', 0x161)
        n0 = len(gm.calls)
        b.call('func_2349')
        check('Alolan Whip (%s): the toss\'s exit keeps the catch for the hit' % tag,
              not [a for s, a in gm.calls[n0:] if s == 0x3B])
        n0 = len(gm.calls)
        b.call('func_2325')
        want = 0x239 if kind == 'lariat' else 0x235
        rate = 1.0 + min(1.0, (press - area) / (area_end - area)) if kind == 'lariat' else 1.0
        start = ff if kind == 'fail' else 0.0
        mm = [a for s, a in gm.calls[n0:] if s == 0x12 and a[:2] == [1, want]]
        check('Alolan Whip (%s): %s from %.3f at motion rate %.3f' % (
              tag, 'the Lariat 0x239' if kind == 'lariat' else 'the Shoulder 0x235', start, rate),
              gm.motion == want and mm and abs(i2f(mm[-1][3]) - rate) < 1e-3 and abs(i2f(mm[-1][2]) - start) < 1e-3,
              '%s %s' % (hex(gm.motion), mm and (i2f(mm[-1][2]), i2f(mm[-1][3]))))


VAR = lambda n: 0x0F000300 + n     # noqa: E731  his VAR_n (WorkModule float)


def alolan_ropes(path):
    """v8: the ropes: made at the toss's start (his VAR_24 - 29, ArticleModule(0x2710, 1)) 40 behind him facing away,
    asked for again every other frame while the code waits, given up after GAO_ROPE_TRY frames; bent at GAO_S_BEND;
    ended when the hit lets go (flag 0x2100000D) or the side special is over"""
    bend, tries = _cf('GAO_S_BEND'), int(__import__('gaogaen_build').CONSTS['GAO_ROPE_TRY'])
    for lr in (1.0, -1.0):
        b = Gao(path)
        gm = b.gm
        gm.lr = lr
        b.situation(0)
        b.call('func_2319')
        made = [a for s, a in gm.calls if s == 0x20 and a == [0x2710, 1]]
        check('ropes (lr %+d): made at the toss start, 40 behind him, facing away, code / command / number set' % lr,
              len(made) == 1 and gm.f.get(VAR(24)) == 1.0 and gm.f.get(VAR(25)) == -40.0 * lr
              and gm.f.get(VAR(27)) == -lr and gm.f.get(VAR(28)) == 1.0 and gm.f.get(VAR(29)) == 1.0,
              '%s %s' % (made, {k: gm.f.get(VAR(k)) for k in range(24, 30)}))
        # the code not taken: asked again every other frame, then given up
        b.g('global4', 0x15E)
        n0 = len(gm.calls)
        for _f in range(tries + 2):
            b.call('gao_frame')
        again = [a for s, a in gm.calls[n0:] if s == 0x20 and a == [0x2710, 1]]
        check('ropes (lr %+d): asked for again while the code waits (%d times), then given up (VAR_24 0)' % (
              lr, (tries - 1) // 2), len(again) == (tries - 1) // 2 and gm.f.get(VAR(24)) == 0.0,
              '%d %s' % (len(again), gm.f.get(VAR(24))))
        # the bend at GAO_S_BEND
        sent = None
        for f in range(1, 60):
            gm.frame = float(f)
            b.call('func_2320')
            if gm.f.get(VAR(28)) == 2.0 and sent is None:
                sent = f
        check('ropes (lr %+d): bent at toss frame %d (GAO_S_BEND %.2f)' % (lr, int(bend) + 1, bend),
              sent == int(bend) + 1, '%s' % sent)
        # the hit lets go -> end
        b.g('global4', 0x161)
        gm.frame = 5.0
        b.call('func_2326')
        check('ropes (lr %+d): still standing in the hit before it lets go' % lr, gm.f.get(VAR(28)) == 2.0)
        gm.flags.add(0x2100000D)
        b.call('func_2326')
        check('ropes (lr %+d): ended when the hit lets go (flag 0x2100000D: command 3)' % lr, gm.f.get(VAR(28)) == 3.0,
              '%s' % gm.f.get(VAR(28)))
    # the side special over (another status) -> end
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.call('func_2319')
    b.g('global4', 0x15E)
    b.call('gao_frame')
    check('ropes: kept while he tosses', gm.f.get(VAR(28)) == 1.0)
    b.g('global4', 0x0)
    b.call('gao_frame')
    check('ropes: ended once the side special is over (command 3)', gm.f.get(VAR(28)) == 3.0, '%s' % gm.f.get(VAR(28)))
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.call('func_2319')
    b.call('func_2319')
    check('ropes: a second toss numbers its rope 2 (the first one makes room)', gm.f.get(VAR(29)) == 2.0,
          '%s' % gm.f.get(VAR(29)))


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


# (name, status, motion, FOLLOW_THROUGH frame, hit slot): fighters/gaogaen/README.md "v5"
FOLLOW = [('jab 3', 0x25, 0x52, 14, 0x53), ('dash attack', 0x27, 0x56, 20, 0x54), ('forward smash', 0x2D, 0x5F, 24, 0x60),
          ('up smash', 0x33, 0x63, 24, 0x55), ('down smash', 0x30, 0x65, 30, 0x66)]


def follow_run(path, status, motion, hit_at, kinds=0x2, frames=40, motion_at=None):
    """frames of his status / motion; the attack connects (kinds) at hit_at (None: never); motion_at: (frame, motion)
    the status's own change of motion (a jab's next hit). Returns (the frame the motion changed, the MotionModule(1)
    calls to another motion)"""
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.g('global4', 0)
    b.call('gao_frame')
    b.g('global4', status)
    gm.motion = motion
    changed, calls = None, []
    for f in range(0, frames):
        if motion_at and f == motion_at[0]:
            gm.motion = motion_at[1]
            gm.frame = 0.0
        gm.frame = float(f) if not motion_at or f < motion_at[0] else float(f - motion_at[0])
        gm.hit_kinds = kinds if f == hit_at else 0
        m0, n0 = gm.motion, len(gm.calls)
        b.call('gao_frame')
        calls += [a[1] for s, a in gm.calls[n0:] if s == 0x12 and a[:1] == [1]]
        if gm.motion != m0 and changed is None:
            changed = gm.frame
    return changed, calls


def follow_through(path):
    for name, status, motion, at, slot in FOLLOW:
        changed, calls = follow_run(path, status, motion, 8)
        check('follow-through (%s): a hit -> motion 0x%X at frame %d, once' % (name, slot, at),
              changed == at and calls == [slot], '%s %s' % (changed, [hex(c) for c in calls]))
        late, calls = follow_run(path, status, motion, at + 3)
        check('follow-through (%s): a hit after frame %d -> at that hit' % (name, at),
              late == at + 3 and calls == [slot], '%s %s' % (late, [hex(c) for c in calls]))
        for why, hit_at, kinds in (('a whiff', None, 0x2), ('a shield hit', 8, 0x4)):
            changed, calls = follow_run(path, status, motion, hit_at, kinds)
            check('follow-through (%s): %s -> no hit pose' % (name, why), changed is None and not calls,
                  '%s %s' % (changed, [hex(c) for c in calls]))
        changed, calls = follow_run(path, 0x28, motion, 8)
        check('follow-through (%s\'s motion in the forward tilt\'s status): no hit pose' % name,
              changed is None and not calls, '%s %s' % (changed, [hex(c) for c in calls]))
    # jab 1 hits, jab 3 (the status's own motion change at 10) whiffs
    changed, calls = follow_run(path, 0x25, 0x50, 4, motion_at=(10, 0x52))
    check('follow-through: a hit in jab 1, a whiffed jab 3 -> no hit pose', not calls, '%s' % [hex(c) for c in calls])
    for name, status, motion in (('forward tilt', 0x28, 0x58), ('up tilt', 0x29, 0x5C), ('down tilt', 0x2A, 0x5D)):
        changed, calls = follow_run(path, status, motion, 8)
        check('follow-through (%s): a hit, no hit pose (Ultimate has none)' % name, not calls, '%s' % calls)


def down_tilt_end(path):
    # v6: the stick where it is at AttackLw3's end decides: above the squat threshold (neutral, -0.3) straight to
    # SquatRv (user v5: "leaves him crouching unless he does another action"), held down SquatWait and he stays there
    for stick, want in ((0.0, [0x15]), (-0.3, [0x15]), (-1.0, [0x12])):
        b = Gao(path)
        gm = b.gm
        b.situation(0)
        gm.f[0x200001A] = -0.66
        b.g('global4', 0x2A)
        b.g('global32', stick)
        gm.motion, gm.end = 0x5D, True
        b.call('func_282')
        ok = gm.status == want
        squat = None
        if want == [0x12]:
            b.g('global4', 0x12)
            gm.end = False
            gm.status = gm.status[:1]
            b.call('func_601')              # (its func_78 runs the loop once: the first frame)
            squat = gm.motion
            for f in range(1, 4):
                gm.frame = float(f)
                b.call('func_602')
            ok = ok and gm.status == [0x12] and squat == 0x34
        check('down tilt (stick %g): its end -> %s' % (
            stick, 'SquatRv at once' if want == [0x15] else 'SquatWait (motion 0x34), stays crouched'),
              ok, '%s %s' % ([hex(x) for x in gm.status], squat))
    # SquatWait's own release (Ultimate's status_SquatWait_Main) still stands him up from a held-down end
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    gm.f[0x200001A] = -0.66
    b.g('global4', 0x12)
    b.g('global32', -1.0)
    b.call('func_601')
    b.g('global32', 0.0)
    gm.frame = 1.0
    b.call('func_602')
    check('SquatWait: the stick let go -> SquatRv', gm.status == [0x15], str([hex(x) for x in gm.status]))
    b = Gao(path)
    gm = b.gm
    b.situation(0)
    b.g('global4', 0x15)
    b.call('func_609')
    m = gm.motion
    gm.end = True
    b.call('func_610')
    check('SquatRv: motion 0x39, Wait at its end', m == 0x39 and gm.status == [0], '0x%X %s' % (m, gm.status))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else compiled()
    follow_through(path)
    down_tilt_end(path)
    revenge(path)
    cross_chop(path)
    cross_chop_turn(path)
    alolan_whip(path)
    alolan_ropes(path)
    darkest_lariat(path)
    darkest_lariat_end(path)
    air_momentum(path)
    motion_flags()
    effects()
    sweep(path)
    print('%d problem(s)' % len(PROBLEMS))
    return 1 if PROBLEMS else 0


if __name__ == '__main__':
    sys.exit(main())
