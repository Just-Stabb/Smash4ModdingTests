#!/usr/bin/env python3
"""Behaviour test of kirby_copies_v1's MSC (fighters/kirby/kirby.c "Copy: Incineroar", "Copy: Giga Mac's Flash Fist",
"Copy: Lucario's Spirit Bomb", the traits): runs the compiled MSC in tools/rolloff_hold_test.py's interpreter with
kirby_newcopy_test.py's stubbed modules, frame by frame (the motion frame moved on by its rate each frame).

  python3 tools/kirby_copies_msc_test.py KIRBY.mscsb BASE_KIRBY.mscsb [fighters/kirby/kirby.c BASE_kirby.c]

BASE_KIRBY.mscsb / BASE_kirby.c: the kirby.mscsb and kirby.c before kirby_copies_v1 (git show 21db551:...), for the
traits: every kind's kirby_copy_trait is the base's but Wario's (0x16: Juggernaut, 5) and Incineroar's (0x43: the
base already gave it Juggernaut).

- Incineroar (Bowser's copy 0xF with the marker 0x43; without it, an Incineroar and no Bowser in the match): Bowser's
  copy status runs the Darkest Lariat (gaok_*): the motion, the opening hit at 5 (17 / 13 / 13 %), the turns, the
  shrink (AttackModule 0x271B), all gone at 58, the ground's invincibility 5 - 7, the sounds (0x6E0000 + 0x6E0004 at 1,
  0x6E0005 - 08 at 19 / 33 / 45 / 58), the lariat effects tinted by the costume (0x2730), actionable at 85, over at
  117; newcopy_real_kind 0x43; a plain Bowser copy runs Bowser's code.
- Giga Mac (Little Mac's copy 0x29 with the marker 0x49): 0x213 at rate 1 goes on to 0x217 at motion frame 19 with no
  release; 0x217: the pull at 1, the line at 2 (half) / 3 (to 1010), Clang 0, gone at 6, the rate 0.729, over at 49;
  the quake 4 at the release, on a hit the quake 6 and rumble 0x12 and the white redraw; the line / beam / slash
  effects half then whole; a plain Little Mac copy still charges.
- Lucario (Spirit Bomb): VAR_30 1 in the move (Start's main, before the ball), 0 out of it; Start at 18 frames, the
  Hold's rate and charge 1.25 x slower, VAR_29 the charge + 1, the Charge sound at the start and each stage up and
  every 36 frames in Max; Aura Sphere's full-charge ball and charge loops stopped; no cancel window in Start / Hold /
  Max; the B-reverse; the hand aura out in Start, ended out of the move; Shoot's 61 frames after the release.
- Cementoss: no cooldown (kirby_cem_copy_msc_test.py tests the rest).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as R  # noqa: E402
import kirby_newcopy_test as N  # noqa: E402

FAIL = []
SLOT_KIND = 0x0F0000BD
KIRBY, BOWSER, GAO, LM, GM, LUCARIO, WARIO = 8, 0xF, 0x43, 0x29, 0x49, 0x1E, 0x16


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAIL.append(what)


def near(a, b, eps=1e-3):
    return abs(a - b) < eps


class Game(N.Game):
    def __init__(self, kind, marker, kinds, lengths=None):
        super().__init__(marker)
        self.ints[0x100000A4] = kind
        for s in range(8):
            self.fvars[SLOT_KIND + 8 * s] = float(kinds[s]) if s < len(kinds) else -1.0
        self.lr = 1.0
        self.rate = 1.0
        self.lengths = {} if lengths is None else lengths
        self.hitmask = 0
        self.t = 0
        self.log = []               # (t, what, args)
        self.tag = lambda: self.t

    def length(self):
        return self.lengths.get(self.motion, 100)

    def sys(self, sid, a):
        f = R.i2f
        if sid == 0x12 and a and a[0] == 0x2B:                  # func_28: MotionModule(0x2B, motion, frame, rate)
            self.motion, self.frame, self.rate = a[1], f(a[2]), f(a[3]) if len(a) > 3 else 1.0
            self.motions.append(a[1])
            return 0
        if sid == 0x12 and a and a[0] == 0x1 and len(a) >= 4:
            self.rate = f(a[3])
        if sid == 0x12 and a and a[0] == 0x4:                   # the rate
            self.rate = f(a[1])
            self.log.append((self.t, 'rate', round(f(a[1]), 4)))
            return 0
        if sid == 0x12 and a == [0]:                            # the motion's length
            return self.length()
        if sid == 0x12 and a == [0x2712]:                       # the motion over
            return int(self.frame >= self.length() - 1)
        if sid == 0x13 and a == [0x9]:
            return R.f2i(self.rate)
        if sid == 0x2E and a and a[0] == 0x2727:                # AttackModule: hit since (mask)
            return self.hitmask & a[1]
        if sid == 0x2E and a and a[0] in (0x271B, 0x2719, 0x2724):
            self.log.append((self.t, {0x271B: 'size', 0x2719: 'clear', 0x2724: 'reset'}[a[0]],
                             [a[1], round(f(a[2]), 3)] if a[0] == 0x271B else []))
            return 0
        if sid == 0x1C and a and a[0] in (0x272C, 0x2730):      # EffectModule: a bone request with a colour
            self.log.append((self.t, 'fxc' if a[0] == 0x272C else 'fxcf', [a[1], a[2]] + [round(f(x), 3)
                                                                                        for x in a[3:]]))
            return 0
        if sid == 0x1C and a and a[0] == 0x2717:
            self.log.append((self.t, 'fxf', [a[1], a[2]] + [round(f(x), 3) for x in a[3:10]]))
        if sid == 0xD and a and a[0] == 0x3:                    # CameraModule: quake
            self.log.append((self.t, 'quake', [a[1]]))
            return 0
        if sid == 0xE and a and a[0] == 0x2714:                 # ControlModule: rumble
            self.log.append((self.t, 'rumble', [a[1]]))
            return 0
        if sid == 0x2D and a and a[0] == 0x2710:                # HitModule: whole body
            self.log.append((self.t, 'hit', [a[1]]))
            return 0
        if sid == 0x16 and len(a) == 2 and a[0] == 0x2711:      # WorkModule: a flag off
            self.flags.discard(a[1])
            return 0
        if sid == 0x23:                                         # CancelModule
            self.log.append((self.t, 'cancel', list(a)))
            return 0
        if sid == 0x14 and a and a[0] in (0x1, 0x2):           # PostureModule: turn
            self.log.append((self.t, 'turn', [a[0]]))
        return super().sys(sid, a)

    def ev(self, what):
        return [(t, x) for t, w, x in self.log if w == what]


class Run:
    def __init__(self, path, src, kind, marker, kinds, situation=0, lengths=None):
        self.vm = R.VM(path)
        funcs, glob = N.R_names(src)
        self.fn = {n: self.vm.func(i) for i, n in enumerate(funcs)}
        self.gi = {n: i for i, n in enumerate(glob)}
        self.game = Game(kind, marker, kinds, lengths)
        self.vm.game = self.game
        self.situation(situation)
        f16, call = self.fn['func_16'], self.vm.call

        def spy(script, args=()):
            if script is f16:
                self.game.statuses.append(args[0])
                self.game.log.append((self.game.t, 'status', [args[0]]))
                return None
            return call(script, args)
        self.vm.call = spy

    def situation(self, s):
        self.game.situation = s
        self.vm.g[self.gi['global18']] = s
        self.vm.g[self.gi['global19']] = s

    def status(self, st):
        self.vm.g[self.gi['global4']] = st

    def call(self, name, *args):
        return self.vm.call(self.fn[name], [a if isinstance(a, int) else R.f2i(a) for a in args])

    def nv(self, i):
        return self.game.nv.get(i, 0.0)

    def step(self, loop, n=1):
        """n frames: the motion moves on by its rate, then the loop"""
        g = self.game
        for _ in range(n):
            g.t += 1
            g.frame += g.rate
            self.call(loop)


def traits(path, base, src, base_src):
    print('--- the traits')
    r = Run(path, src, 0x2C, 0, (8,))
    b = Run(base, base_src, 0x2C, 0, (8,))
    now = {k: r.call('kirby_copy_trait', k) for k in range(0x50)}
    was = {k: b.call('kirby_copy_trait', k) for k in range(0x50)}
    check('Wario (0x16): Juggernaut (5); before: %r' % was[WARIO], now[WARIO], 5)
    check('Giga Mac (0x49) and Incineroar (0x43): Juggernaut (5), as before', (now[GM], now[GAO], was[GM], was[GAO]),
          (5, 5, 5, 5))
    check('every other kind 0 - 0x4F: the trait it had', {k: v for k, v in now.items() if k != WARIO and v != was[k]},
          {})


def incineroar(path, src):
    print('--- Incineroar copy (Darkest Lariat)')
    for marker, kinds, want, what in ((GAO, (8, GAO), 1, 'marker 0x43'), (0, (8, GAO), 1, 'no marker, an Incineroar '
                                      'and no Bowser (the guess)'), (0, (8, BOWSER), 0, 'Bowser\'s copy'),
                                      (0, (8, GAO, BOWSER), 0, 'no marker, both in the match')):
        r = Run(path, src, BOWSER, marker, kinds)
        check('gaok_copy: %s' % what, r.call('gaok_copy'), want)
    r = Run(path, src, BOWSER, GAO, (8, GAO), lengths={})
    check('newcopy_real_kind 0x43', r.call('newcopy_real_kind'), GAO)
    g = r.game
    g.ints[0x0F000500] = 3
    want_motion = r.call('func_2862', 0x215)
    r.call('func_2869')
    g.lengths[g.motion] = 118
    check('Bowser\'s copy status main: the lariat motion (func_2862(0x215)), from frame 0 at rate 1',
          (g.motion, g.frame, g.rate), (want_motion, 0.0, 1.0))
    g.frame = 0.0
    r.call('gaok_loop')
    while not g.statuses and g.t < 200:
        r.step('gaok_loop')
    hb = [(c[0], c[2][0], round(R.i2f(c[2][3]), 1)) for c in g.calls if c[1] == 'hitbox']
    first = sorted((i, d) for t, i, d in hb if t == 5)
    check('frame 5: the opening hit, ids 0 / 1 / 2 at 17 / 13 / 13 %', first, [(0, 17.0), (1, 13.0), (2, 13.0)])
    turns = sorted({t for t, i, d in hb if t > 5})
    check('the turns at 9, 15, 23, 29, 37, 42, 50, 56', turns, [9, 15, 23, 29, 37, 42, 50, 56])
    shrink = sorted({t for t, x in g.ev('size')})
    check('shrunk to 0.1 (AttackModule 0x271B) at 7, 11, 17, 25, 31, 39, 45, 52', (shrink, {x[1] for _t, x in
                                                                                         g.ev('size')}),
          ([7, 11, 17, 25, 31, 39, 45, 52], {0.1}))
    check('all gone at 58 (and at the end)', [t for t, _x in g.ev('clear')][:1], [58])
    check('ground: invincible at 5, again hittable at 8', g.ev('hit')[:2], [(5, [1]), (8, [0])])
    check('sounds: 0x6E0000 + 0x6E0004 at 1, 0x6E0005 - 08 at 19 / 33 / 45 / 58',
          [(c[0], c[2][0]) for c in g.calls if c[1] == 'sound'],
          [(1, 0x6E0000), (1, 0x6E0004), (19, 0x6E0005), (33, 0x6E0006), (45, 0x6E0007), (58, 0x6E0008)])
    lar = [(t, x) for t, x in g.ev('fxcf') if x[0] == 0x343002A]
    col = lar[0][1][-3:] if lar else None
    check('the lariat (0x343002A) 12 times from 8, every 4 frames, tinted by the costume (3: 0.2 / 0.4 / 1.0 x 255)',
          ([t for t, _x in lar], col and [round(c, 1) for c in col]),
          ([8 + 4 * k for k in range(12)], [51.0, 102.0, 255.0]))
    check('rumble 0x11 at 5, 17, 29, 41, 53; 0xC at 60', g.ev('rumble'), [(5, [0x11]), (17, [0x11]), (29, [0x11]),
                                                                     (41, [0x11]), (53, [0x11]), (60, [0xC])])
    check('over at 117: the wait status', [(t, x) for t, x in g.ev('status')], [(117, [0])])
    check('the copy motion\'s scripts silenced every frame', len([x for x in g.animcmd if x[1:] == (0x11, 0, 0x8)])
          >= g.t, True)
    # actionable from 85: func_39 tried (CancelModule is not the lariat's: its frame)
    r2 = Run(path, src, BOWSER, GAO, (8, GAO))
    r2.call('func_2869')
    r2.game.lengths[r2.game.motion] = 118
    seen = []
    f39 = r2.fn['func_39']
    call = r2.vm.call

    def spy(script, args=()):
        if script is f39:
            seen.append(r2.game.t)
            return 0
        return call(script, args)
    r2.vm.call = spy
    r2.step('gaok_loop', 90)
    check('actionable from frame 85 (func_39 tried from then on)', seen[:1], [85])
    rb = Run(path, src, BOWSER, 0, (8, BOWSER))
    rb.call('func_2869')
    check('Bowser\'s copy: not the lariat (no gaok motion, no Incineroar sound)',
          [c for c in rb.game.calls if c[1] == 'sound' and c[2][0] >> 16 == 0x6E], [])


def gigamac(path, src):
    print('--- Giga Mac copy (Flash Fist)')
    lengths = {}
    r = Run(path, src, LM, GM, (8, GM), lengths=lengths)
    g = r.game
    check('gmcopy (marker 0x49)', r.call('gmcopy'), 1)
    r.call('func_3656')
    check('0x212: the KO meter empty: 0x213', g.statuses, [0x213])
    g.statuses = []
    start = r.call('func_3652', 0x22D)
    lengths[start] = 120
    r.call('func_3660')
    check('0x213: SpecialNStart (func_3652(0x22D)) at rate 1 (Giga Mac\'s startup), not the charge\'s',
          (g.motion, g.rate), (start, 1.0))
    while not g.statuses and g.t < 40:
        r.step('func_3662')
    check('the punch (0x217) on its own at motion frame 19, no release', (g.statuses, g.t), ([0x217], 19))
    blue = [x for t, x in g.ev('fxcf') if x[0] == 0x3290002]
    check('the startup\'s fist glow drawn again blue (60 / 140 / 330), its first two loops', len(blue), 2)
    g.statuses, g.calls, g.log = [], [], []
    r.call('func_3663')
    dash = r.call('func_3652', 0x239)
    lengths[dash] = 50
    g.t = 0
    r.call('func_3673')
    check('0x217: SpecialNDash (func_3652(0x239)) at rate 1', (g.motion, g.rate), (dash, 1.0))
    g.frame = 0.0
    r.call('gmk_punch_loop')
    hits = []
    while not g.statuses and g.t < 120:
        if g.t == 3:
            g.hitmask = 0x6                 # the line hits a fighter on its full-length frame (read the next loop)
        r.step('gmk_punch_loop')
        g.hitmask = 0
    hb = [(c[0], c[2]) for c in g.calls if c[1] == 'hitbox']
    pull = [(t, x[0], x[4]) for t, x in hb if x[1] == 1]
    line = [(t, x[0], round(R.i2f(x[3]), 1), x[4], x[16], round(R.i2f(x[42]), 1)) for t, x in hb if x[1] == 0]
    check('motion frame 1: the pull box (id 1, 270 on the ground)', pull, [(1, 1, 270)])
    check('frames 2 / 3: the line (id 0, 17 %, 48 degrees, Clang 0) to Z 507 then 1010', line,
          [(2, 0, 17.0, 48, 0, 507.0), (3, 0, 17.0, 48, 0, 1010.0)])
    check('gone at 6 (removed: id 0), then the rate 0.729', ([t for t in [c[0] for c in g.calls if c[1] == 'hitbox']
                                                              ][-1:], 0 in g.removed, g.ev('rate')[:1]),
          ([3], True, [(6, 0.729)]))
    check('the release\'s quake (4), the hit\'s (6) and rumble 0x12', (g.ev('quake'), g.ev('rumble')),
          ([(2, [4]), (4, [6])], [(4, [0x12])]))
    fx = [(t, x[0]) for t, x in g.ev('fxc')]

    def count(t, i):
        return len([1 for tt, ii in fx if tt == t and ii == i])
    check('frame 2: the near half (line 8, beam 4, slash 7); frame 3: the rest (8, 4, 6)',
          [(count(t, 0x3290001), count(t, 0x1000070), count(t, 0x1000092)) for t in (2, 3)], [(8, 4, 7), (8, 4, 6)])
    white = [x[-3:] for t, x in g.ev('fxc') if t == 4 and x[0] == 0x3290001]
    check('the hit\'s flash: all 16 redrawn white (280 / 280 / 340)', (len(white), white[:1]),
          (16, [[280.0, 280.0, 340.0]]))
    check('the fist\'s flash blue twice (the script\'s own ended: whichever ran first)',
          [t for t, x in g.ev('fxcf') if x[0] == 0x3290000], [2, 3])
    check('over at motion frame 49: the wait status', g.statuses, [0])
    # a Little Mac copy: the charge as before
    rl = Run(path, src, LM, 0, (8, LM), lengths={})
    rl.call('func_3660')
    rl.game.lengths[rl.game.motion] = 120
    rl.step('func_3662', 30)
    check('Little Mac\'s copy: still the charge (no 0x217 on its own)', 0x217 in rl.game.statuses, False)


def lucario(path, src):
    print('--- Lucario copy (Spirit Bomb)')
    lengths = {}
    r = Run(path, src, LUCARIO, 0, (8, LUCARIO), lengths=lengths)
    g = r.game
    g.fvars[0x5000000] = 90.0
    r.status(0x1EB)
    for m in range(0x211, 0x22E):
        lengths[r.call('func_3385', m)] = {0x211: 14, 0x215: 14, 0x219: 85, 0x21D: 85, 0x221: 81, 0x225: 81,
                                           0x229: 65, 0x22D: 58}.get(m, 100)
    g.fvars[0x0F000110] = -0.8              # the stick held back (along his facing)
    r.call('func_3394')
    check('Start\'s main: VAR_30 1 (the ball\'s owner flag) before the ball', r.nv(0x31E), 1.0)
    check('Start: 18 frames (Kirby\'s 14 at 14 / 18)', round(g.rate, 4), round(14 / 18, 4))
    aura = sorted(x[0] for t, x in g.ev('fxf') if x[1] == 0x14)
    check('the hand aura (0x31E0020) and fire (0x31E0026) on RHandN (0x14)', aura, [0x31E0020, 0x31E0026])
    check('the Charge sound (0x230060) at the start', [c[2][0] for c in g.calls if c[1] == 'sound'], [0x230060])
    r.step('func_3395', 3)
    check('the B-reverse: turned once (PostureModule 1 / 2)', [x for _t, x in g.ev('turn')], [[1], [2]])
    check('no cancel window in Start (no CancelModule 0x2713 read)', [x for _t, x in g.ev('cancel') if x[:1] ==
                                                                      [0x2713]], [])
    r.call('lsbk_frame')
    check('every frame in the move: VAR_30 1', r.nv(0x31E), 1.0)
    # the Hold
    r.status(0x1EC)
    g.ints[0x10000083] = 0
    g.calls, g.log = [], []
    g.t = 0
    r.call('func_3404')
    check('Hold: the rate 85 / (90 x 1.25)', round(g.rate, 4), round(85 / 112.5, 4))
    for _ in range(120):
        g.t += 1
        g.frame += g.rate
        if g.frame >= 84:
            g.frame = 0.0
        r.call('func_3405')
    check('the charge: 90 after 112.5 frames (int 0x10000083), VAR_29 its + 1', (g.ints.get(0x10000083),
                                                                                r.nv(0x31D)), (90, 91.0))
    se = [c[0] for c in g.calls if c[1] == 'sound' and c[2][0] == 0x230060]
    check('the Charge sound at each stage up (1/4 23, 1/2 45, 3/4 68, full 90: its loops 29, 57, 85, 113, the main\'s '
          'own the first)', se, [28, 56, 84, 112])
    stops = {c[2][0] for c in g.calls if c[1] == 'stop'}
    check('Aura Sphere\'s charge loops stopped (0x2300A1 - A3)', stops >= {0x2300A1, 0x2300A2, 0x2300A3}, True)
    check('no cancel window in Hold', [x for _t, x in g.ev('cancel') if x[:1] == [0x2713]], [])
    # Max
    r.status(0x1ED)
    g.calls, g.log = [], []
    g.t = 0
    r.call('func_3409')
    r.step('func_3410', 72)
    check('Max: the Charge sound every 36 loops (the main\'s own the first)', [c[0] for c in g.calls
                                                                              if c[1] == 'sound'], [35, 71])
    check('Max: Aura Sphere\'s full-charge ball (0x31E0016) ended, its loop (0x23005F) stopped',
          (any(c[1] == 'kill' and c[2][0] == 0x31E0016 for c in g.calls),
           any(c[1] == 'stop' and c[2][0] == 0x23005F for c in g.calls)), (True, True))
    check('no cancel window in Max', [x for _t, x in g.ev('cancel') if x[:1] == [0x2713]], [])
    # Shoot
    r.status(0x1EE)
    g.calls, g.log = [], []
    g.t = 0
    r.call('func_3414')
    g.frame = 0.0
    r.step('func_3415', 12)
    check('Shoot: from frame 0, thrown at 9, then 61 frames: (65 - 9) / 61', g.ev('rate'), [(9, round(56 / 61, 4))])
    g.calls = []
    r.call('lsbk_frame')
    check('in Shoot: VAR_30 still 1; the hand aura and fire ended (out of Start / Hold / Max)', (r.nv(0x31E), sorted(
        c[2][0] for c in g.calls if c[1] == 'kill')), (1.0, [0x31E0020, 0x31E0026]))
    g.calls = []
    r.call('lsbk_frame')
    check('... once', [c for c in g.calls if c[1] == 'kill'], [])
    r.status(0)
    r.call('lsbk_frame')
    check('out of the move: VAR_30 0', r.nv(0x31E), 0.0)


def cementoss(path, src):
    print('--- Cementoss copy: no cooldown')
    r = Run(path, src, 3, 0x48, (8, 0x48))
    r.status(0x19A)
    check('cemk_no_cooldown 1', r.call('cemk_no_cooldown'), 1)
    r.call('cemk_frame')
    for _ in range(8):
        r.call('cemk_use')
        r.call('cemk_frame')
    check('8 throws in a row: the magazine still full (5), the special allowed (func_2349)',
          (r.nv(0x304), r.call('func_2349')), (5.0, 1))


def main():
    path, base = sys.argv[1], sys.argv[2]
    root = os.path.dirname(HERE)
    src = sys.argv[3] if len(sys.argv) > 3 else os.path.join(root, 'fighters', 'kirby', 'kirby.c')
    if len(sys.argv) > 4:
        base_src = sys.argv[4]
    else:
        base_src = os.path.join(os.path.dirname(os.path.abspath(base)), 'kirby_base.c')
        if not os.path.exists(base_src):
            open(base_src, 'w').write(subprocess.check_output(['git', '-C', root, 'show',
                                                               '21db551:fighters/kirby/kirby.c']).decode())
    traits(path, base, src, base_src)
    incineroar(path, src)
    gigamac(path, src)
    lucario(path, src)
    cementoss(path, src)
    print('%d failures' % len(FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
