#!/usr/bin/env python3
"""Behaviour test of Kirby's Cementoss copy (fighters/kirby/kirby.c "Copy: Cementoss"): runs the compiled MSC in
tools/rolloff_hold_test.py's interpreter with kirby_newcopy_test.py's stubbed modules, frame by frame.

  python3 tools/kirby_cem_copy_msc_test.py KIRBY.mscsb [fighters/kirby/kirby.c]

- which copy it is: Mario's copy kind (3) with the marker 0x48 (tools/kirby_cem_copy_cave.py) is Cementoss's; the
  marker 1 (Supamario) or a plain Mario copy is not; without the marker, Cementoss's when the match has a Cementoss and
  no Mario / Supamario; newcopy_real_kind 0x48 (the Shooter trait);
- alpha: the hold (slot 0x331 on the ground, 0x332 in the air, rate 0, the frame = the aim index: 6 level, 12 the
  stick up), the copy motion's scripts silenced every frame, no ball while held; let go: the throw strip (13 + 13 t +
  aim), the ball (article 6) on its frame 1 with VAR_24 = 1 (alpha ball), VAR_25 / 26 Kirby's hand, VAR_27 the aim on
  screen (0 facing right level, 180 facing left, 90 up), Kirby's swing sound 0xA006E; the wait status at frame 43
  (fall in the air);
- the magazine: 5 shots, then no neutral special (func_2349 0) until the penalty (2 + 8.5 s) is over; one shot back
  2.5 s after a 1 s delay;
- the ball's pillar request (VAR_28 = 3 + 256 x surface): the pillar (article 7) with code 3 + 256 x its count, the
  point / surface passed on, Kirby's Stone sound 0xA005A, VAR_28 cleared; VAR_24 still taken: the spawn waits (and a
  VAR_24 never taken is freed after 30 frames);
- the owner marker: VAR_31 = 8388608 + 8192 x the pillar count while he has the copy; the copy lost: VAR_31 / 24 / 28
  cleared (his cement goes: cm_owner_gone), a new copy fills the magazine again;
- another copy: Mario's (marker 0, a Mario in the match) still runs Mario's code (no VAR written, no article 6).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as R  # noqa: E402
import kirby_newcopy_test as N  # noqa: E402

FAIL = []
V = 0x0F000300
SLOT_KIND = 0x0F0000BD          # + 8 x slot: the fighters' kinds (position variables)
CEM, MARIO, SUPA = 0x48, 3, 0x41
SILENCE = (0x11, 0, 0x8)


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAIL.append(what)


def near(a, b, eps=1e-3):
    return abs(a - b) < eps


class Game(N.Game):
    def __init__(self, marker, kinds):
        super().__init__(marker)
        self.ints[0x100000A4] = MARIO
        for s in range(8):
            self.fvars[SLOT_KIND + 8 * s] = float(kinds[s]) if s < len(kinds) else -1.0
        self.lr = 1.0
        self.fvars[0x0F000000], self.fvars[0x0F000001] = 20.0, 0.0
        self.gen = []                   # (article, VAR_24 .. 27 at the generate)

    def sys(self, sid, a):
        if sid == 0xA and a and a[0] == 0x1 and len(a) == 3:            # MathF(1, y, x): atan2
            return R.f2i(math.atan2(R.i2f(a[1]), R.i2f(a[2])))
        if sid == 0x20 and a and a[0] == 0x2710:
            self.gen.append((a[1],) + tuple(self.nv.get(0x318 + k, 0.0) for k in range(4)))
        return super().sys(sid, a)


class Run:
    def __init__(self, path, src, marker=CEM, kinds=(8, CEM), situation=0):
        self.vm = R.VM(path)
        funcs, glob = N.R_names(src)
        self.fn = {n: self.vm.func(i) for i, n in enumerate(funcs)}
        self.gi = {n: i for i, n in enumerate(glob)}
        self.game = Game(marker, kinds)
        self.vm.game = self.game
        self.situation(situation)
        f16, call = self.fn['func_16'], self.vm.call

        def spy(script, args=()):
            if script is f16:
                self.game.statuses.append(args[0])
                return None
            return call(script, args)
        self.vm.call = spy

    def situation(self, s):
        self.game.situation = s
        self.vm.g[self.gi['global18']] = s
        self.vm.g[self.gi['global19']] = s

    def call(self, name, *args):
        return self.vm.call(self.fn[name], list(args))

    def var(self, n):
        return self.game.nv.get(0x300 + n, 0.0)

    def setvar(self, n, v):
        self.game.nv[0x300 + n] = float(v)

    def frame(self):
        self.vm.g[self.gi['global4']] = 0x19A
        self.call('cemk_frame')

    def special(self, held_frames, stick=(0.0, 0.0), take=True, until=60):
        """the neutral special: held for held_frames, then let go; returns the frames run"""
        g = self.game
        g.fvars[0x0F000260], g.fvars[0x0F000111] = stick
        g.statuses, g.motions, g.frame_sets, g.animcmd = [], [], [], []
        g.held = {1}
        self.frame()
        self.call('func_2593')
        n = 0
        while not g.statuses and n < until + held_frames:
            n += 1
            if n >= held_frames:
                g.held = set()
            self.frame()
            k = len(g.gen)
            self.call('cemk_loop')
            if take and len(g.gen) > k:
                self.setvar(24, 0)              # the article takes its code (cm_take)
        return n


def main():
    path = sys.argv[1]
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), 'fighters', 'kirby', 'kirby.c')
    # ---- which copy
    for marker, kinds, want, what in ((CEM, (8, CEM), 1, 'marker 0x48'), (1, (8, SUPA), 0, 'marker 1 (Supamario)'),
                                      (0, (8, MARIO), 0, 'Mario\'s copy (a Mario in the match)'),
                                      (0, (8, CEM), 1, 'no marker, a Cementoss and no Mario (the guess)'),
                                      (0, (8, CEM, MARIO), 0, 'no marker, a Cementoss and a Mario')):
        r = Run(path, src, marker, kinds)
        r.frame()
        check('cemk_copy: %s' % what, r.call('cemk_copy'), want)
    r = Run(path, src)
    r.frame()
    check('newcopy_real_kind: 0x48 (kirby_copy_trait: Shooter)', r.call('newcopy_real_kind'), CEM)
    check('a new copy: the magazine full (5), VAR_31 the owner marker 8388608', (r.var(4), r.var(31)), (5.0, 8388608.0))
    check('neutral special allowed (func_2349)', r.call('func_2349'), 1)
    # ---- alpha on the ground, facing right, the stick neutral
    g = r.game
    n = r.special(10)
    held = [fs for fs in g.frame_sets if fs[2] < 13]
    check('hold: slot 0x331 at rate 0, frame 6 (the level aim)', (g.motions[:1], sorted({fs[2] for fs in held})),
          ([0x331], [6.0]))
    check('the ball (article 6) once, after the hold', [x[0] for x in g.gen], [6])
    a = g.gen[0]
    hx = r.call('cemk_hand_k', 0, 6, 0)
    check('its code 1 (alpha ball), Kirby\'s hand (x 20 + forward, y up), aim 0 on screen',
          (a[1], near(a[2], 20.0 + R.i2f(hx)), a[3] > 5.0, a[4]), (1.0, True, True, 0.0))
    shot = sorted({fs[2] for fs in g.frame_sets if fs[2] >= 13})
    check('the throw strip: 13 + 13 t + 6, t 1 - 43 (the let-go frame turns to it: cem_a_loop\'s order)', shot,
          [13.0 + 13 * t + 6 for t in range(1, 44)])
    check('the swing sound 0xA006E, no other', [s for s in g.sounds if s[0] == 0x2710], [(0x2710, 0xA006E)])
    check('the copy motion\'s scripts silenced every frame (from the first)', len([x for x in g.animcmd
                                                                                    if x[1:] == SILENCE]) >= n, True)
    check('the wait status (0) at the end, frame %d' % n, (g.statuses, n), ([0], 10 + 43))
    check('a shot spent: 4 left, its reload delay running', (r.var(4), r.var(6)), (4.0, 1.0))
    # ---- facing left, the stick up; in the air
    r2 = Run(path, src, situation=2)
    r2.game.lr = -1.0
    r2.frame()
    r2.special(5, stick=(0.0, 1.0))
    g2 = r2.game
    check('air: slot 0x332, the hold at frame 12 (straight up)', (g2.motions[:1], g2.frame_sets[0][2]), ([0x332], 12.0))
    check('air, facing left, up: the ball\'s aim 90 on screen', round(g2.gen[0][4], 3), 90.0)
    check('air: the fall status (0xE) at the end', g2.statuses, [0xE])
    r3 = Run(path, src)
    r3.game.lr = -1.0
    r3.frame()
    r3.special(3)
    check('facing left, level: aim 180 on screen', round(r3.game.gen[0][4], 3), 180.0)
    # ---- the magazine
    for i in range(4):
        r.special(2)
    check('5 thrown: no shot, no neutral special; the 2 s delay 42 frames in (the throw\'s rest)',
          (r.var(4), r.call('func_2349'), r.var(6), r.var(5)), (0.0, 0, 3.0, 120.0 - 42))
    for _ in range(120 - 42 + 510 - 1):
        r.frame()
    check('the penalty: still empty at 2 + 8.5 s - 1 frame after the throw', (r.var(4), r.var(6)), (0.0, 4.0))
    r.frame()
    check('... full at 2 + 8.5 s', (r.var(4), r.call('func_2349')), (5.0, 1))
    r.special(2)
    for _ in range(60 + 150):
        r.frame()
    check('one shot back 1 + 2.5 s after the throw', r.var(4), 5.0)
    # ---- the ball's pillar request
    g.gen, g.sounds = [], []
    r.setvar(28, 3 + 256 * 1)
    r.setvar(29, 33.0)
    r.setvar(30, 4.0)
    r.frame()
    check('the pillar (article 7): code 3 + 256 x 1, at the ball\'s point, on the floor (1)', g.gen,
          [(7, 3.0 + 256, 33.0, 4.0, 1.0)])
    check('Stone sound 0xA005A; VAR_28 cleared; VAR_31 8388608 + 8192', ([s for s in g.sounds if s[0] == 0x2710],
                                                                        r.var(28), r.var(31)),
          ([(0x2710, 0xA005A)], 0.0, 8388608.0 + 8192))
    g.gen = []
    r.setvar(28, 3 + 256 * 2)
    r.frame()
    check('VAR_24 still taken: the next pillar waits', (g.gen, r.var(8)), ([], 3.0 + 256 * 2))
    for _ in range(31):
        r.frame()
    check('a VAR_24 never taken is freed (30 frames): the waiting pillar made', [x[:2] for x in g.gen], [(7, 3.0 + 512)])
    # ---- the copy lost
    r.setvar(28, 0)
    g.flags.discard(0x2000009A)
    r.frame()
    check('lost: cemk_copy 0; VAR_31 / 24 / 28 cleared (his cement goes)', (r.call('cemk_copy'), r.var(31), r.var(24),
                                                                         r.var(28)), (0, 0.0, 0.0, 0.0))
    r.setvar(4, 2)
    g.flags.add(0x2000009A)
    r.frame()
    check('a new copy: full again, the marker back', (r.var(4), r.var(31) >= 8388608), (5.0, True))
    # ---- Mario's copy: Mario's code
    rm = Run(path, src, 0, (8, MARIO))
    rm.frame()
    rm.game.held = {1}
    rm.call('func_2593')
    check('Mario\'s copy: no Cementoss variable written (but the guess, VAR_14), no article 6',
          (sorted(k for k in rm.game.nv if k < 0x320 and k != 0x30E),
                                                                        rm.game.gen), ([], []))
    print('%d failures' % len(FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
