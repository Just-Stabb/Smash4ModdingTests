#!/usr/bin/env python3
"""Duck Hunt's float (fighters/duckhunt/duckhunt.c, the dhf_ block at the end; fighters/duckhunt/README.md) run in
tools/rolloff_hold_test.py's small MSC interpreter, the game's modules stubbed and the frame driven as func_11 does
(the per-frame hook func_82, then global16, then the status loop; a status change runs its pre's kinetic set-up and
its main).

  python3 tools/duckhunt_float_test.py duckhunt.mscsb [fighters/duckhunt/duckhunt.c]

Checks: the first float of an airtime holds his height (vertical speed 0, gravity acceleration 0) for
dhf_hold_frames() frames, then falls at dhf_fall_speed() a frame; it ends at dhf_time() frames or when jump is let go
(gravity and max fall back to his own); several floats in one airtime, the hold only on the first; no new float
while jump is still held after one timed out; the hold back after landing, a hit, a ledge, a KO and the respawn
platform (not after a special); the down + jump start (before the double jump) and the tap-jump start; an aerial in
a float keeps the float (vertical speed and timer), returns to the hover at its cancel frame or end, chains while A
is held, and goes on as a normal aerial (gravity back, fast fall back) when jump is let go; landing in a float
aerial; the double jump motion looped, the feathers every 21 frames, the air jump ring killed; no air control
(energy 2) or other energies written (his drift is Fall's / AttackAir's air control, as Peach's float's is hers);
Fall's and AttackAir's pres set kinetic type 0x13. Exits 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as R  # noqa: E402
from cementoss_msc_test import names_of  # noqa: E402

f2i, i2f, s32 = R.f2i, R.i2f, R.s32
SRC = os.path.join(os.path.dirname(HERE), 'fighters', 'duckhunt', 'duckhunt.c')

GRAV, MAXF, FFALL = 0.076, 1.65, 2.64            # his fighter_param gravity / max fall / fast fall
PARAMS = {0x200001A: -0.66, 0x200001F: 0.6625, 0x3000018: GRAV, 0x3000019: MAXF, 0x300001B: FFALL}
JUMP, ATTACK = 2, 0
FALL, AIR, DJUMP, LANDING, LANDING_AIR = 0xE, 0x34, 0xD, 0x16, 0x18
FF_FLAG = 0x21000001
FEATHER, RING, MOTION, MOTION_LEN = 0x32D000A, 0x100001D, 0x1D, 52

fails = []


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        fails.append(what)


class Game:
    def __init__(self):
        self.sit = 2
        self.y, self.vy, self.acc, self.maxf = 100.0, 0.0, -GRAV, MAXF
        self.stick = 0.0
        self.held = set()
        self.ff = False
        self.wm15 = {0x1E00003F, 0x1E00003E, 0x1E00001B, 0x1E000044}   # transitions on (the air statuses')
        self.jumps = 2                                  # 0x10000001: jumps used (2 = no double jump left)
        self.motion, self.mframe, self.mlen = 0, 0, MOTION_LEN
        self.cancel = False
        self.fx = []                                    # (frame, args) of every EffectModule call
        self.kin = []                                   # (frame, op, energy) of every KineticModule write
        self.pre = []
        self.mem = {}
        self.t = 0

    def sys(self, sid, a):
        if sid == 0x3:                                  # sv_set_mem(0x1, kind, status, function)
            self.mem[(a[1], a[2])] = a[3]
            return 0
        if sid == 0xE:                                  # ControlModule
            if a[0] == 0x2712:
                return int(a[1] in self.held)
            if a[0] == 0x2713:
                return int(a[1] not in self.held)
            if a[0] == 0x271C:                          # tap jump on
                return 1
            return 0
        if sid == 0xF and a == [1]:
            return f2i(self.stick)
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            return f2i(PARAMS.get(a[1], 0.0))
        if sid == 0x16:                                 # WorkModule
            if a[0] == 0x15:
                return int(a[1] in self.wm15)
            if a[-1] == FF_FLAG:
                if a[0] in (0x2710, 0x13):
                    self.ff = True
                elif a[0] in (0x2711, 0x14):
                    self.ff = False
                elif a[0] == 0x10:
                    return int(self.ff)
                return 0
            if a[0] == 0x6 and a[1] == 0x10000001:
                return self.jumps
            if a[0] == 0x6 and a[1] == 0x10000002:
                return 2
            return 0
        if sid == 0x18:
            if a == [1]:
                return self.sit
            if a[0] == 0x5:
                self.pre.append(a)
            return 0
        if sid == 0x11 and a == [1, 1]:                 # KineticModuleF(0x1, 1): vertical speed
            return f2i(self.vy)
        if sid == 0x10:                                 # KineticModule
            if len(a) >= 2:
                self.kin.append((self.t, a[0], a[1]))
            if a[0] == 0xF and a[1] == 1:
                self.acc = i2f(a[2])
            elif a[0] == 0x11 and a[1] == 1:
                self.vy = i2f(a[2])
            elif a[0] == 0x15 and a[1] == 1:
                self.maxf = i2f(a[2])
            return 0
        if sid == 0x12:                                 # MotionModule
            if a[0] == 0x1:
                self.motion, self.mframe = a[1], 0
            elif a[0] == 0x2712:                        # the motion ended
                return int(self.mframe >= self.mlen - 1)
            return 0
        if sid == 0x13 and a == [1]:
            return f2i(float(self.mframe))
        if sid == 0x23 and a == [0x2713]:
            return int(self.cancel)
        if sid == 0x1C:
            self.fx.append((self.t, list(a)))
            return 0
        return 0


class Sim(R.VM):
    """the frame (func_11's order) and the vanilla statuses around the float, in Python"""
    def __init__(self, path, src):
        super().__init__(path)
        fn, gl = names_of(src)
        self.fn, self.gl = fn, gl
        self.game = Game()
        self.at[0xDEAD0000] = 'STATUS'
        self.g[11] = 0xDEAD0000
        self.g[3] = 0
        self.hookfn = self.hook()
        self.addr = {n: self.m.scripts[i].bounds[0] for n, i in fn.items()}
        self.py = {}
        for n in ('func_78', 'func_501', 'func_315', 'func_314', 'func_316', 'func_319', 'func_317', 'func_341',
                  'func_56', 'func_58', 'func_2345', 'func_40', 'func_103', 'func_104', 'func_105', 'func_548'):
            self.py[id(self.m.scripts[fn[n]])] = n
        self.loop = None
        self.pending = []
        self.calls = []
        self.ledge = False
        self.special = False
        self.status_log = []
        self.call(self.m.scripts[fn['dhf_init']])
        self.g[4] = FALL
        self.g[18] = 2
        self.loop = ('py', self.vanilla_fall_loop)

    # ---- the VM: Python stand-ins for the vanilla functions around the float
    def call(self, script, args=()):
        if script == 'STATUS':
            self.pending.append(s32(args[0]))
            return 0
        n = self.py.get(id(script))
        if n is None:
            return super().call(script, args)
        self.calls.append((self.game.t, n))
        g = self.game
        if n == 'func_78':
            self.loop = self.at[args[0]]
        elif n == 'func_501':
            self.loop = ('py', self.vanilla_fall_loop)
        elif n == 'func_315':
            self.call(self.m.scripts[self.fn['func_314']])
            self.loop = ('py', self.vanilla_air_loop)
        elif n == 'func_314':                           # func_312(1): global16 = func_316, the aerial (func_310)
            self.g[16] = self.addr['func_316']
            g.motion, g.mframe = 0x68, 0
        elif n == 'func_319':
            if g.sit == 0:
                self.pending.append(LANDING_AIR)
            elif g.mframe >= g.mlen - 1:
                self.pending.append(FALL)
        elif n == 'func_317':
            self.pending.append(LANDING_AIR)
        elif n == 'func_56':
            if self.ledge:
                self.pending.append(0x72)
                return 1
            return 0
        elif n == 'func_58':
            if self.special:
                self.pending.append(0x155)
                return 1
            return 0
        return 0

    def vanilla_fall_loop(self):
        if self.call(self.m.scripts[self.fn['func_55']]):
            return
        self.call(self.m.scripts[self.fn['func_67']])

    def vanilla_air_loop(self):
        self.call(self.m.scripts[self.fn['func_319']])

    def gl_(self, name):
        return s32(self.g.get(self.gl[name], 0))

    # ---- a frame
    def change(self, st):
        g = self.game
        self.g[5], self.g[4], self.g[16] = self.g.get(4, 0), st, 0
        self.status_log.append((g.t, st))
        self.loop = None
        if st in (FALL, AIR):
            g.acc, g.maxf = -GRAV, MAXF                  # kinetic type 0x13: energy 1 reset (his gravity)
        if st == DJUMP:
            g.acc, g.maxf, g.vy = -GRAV, MAXF, 1.8
            g.jumps = 2
        if st in (LANDING, LANDING_AIR, 0x17):
            g.sit, g.vy = 0, 0.0
        main = g.mem.get((1, st))
        if main:
            self.call(self.at[main])
        elif st == DJUMP:
            self.loop = ('py', self.vanilla_fall_loop)

    def frame(self, held=(), stick=0.0, press=(), cancel=False):
        g = self.game
        g.held = set(held)
        g.stick = stick
        g.cancel = cancel
        self.g[32] = f2i(stick)
        self.g[38] = 1 if ATTACK in press else 0
        self.g[24] = 0x200000 if JUMP in press else 0
        self.call(self.hookfn)
        self.g[18] = g.sit
        if self.g.get(16):
            self.call(self.at[self.g[16]])
        if self.loop is not None:
            if isinstance(self.loop, tuple):
                self.loop[1]()
            else:
                self.call(self.loop)
        n = 0
        while self.pending:
            n += 1
            assert n < 8, 'status loop'
            st = self.pending.pop(0)
            self.change(st)
        if g.sit == 2:
            g.vy = max(g.vy + g.acc, -(FFALL if g.ff else g.maxf))
            g.y += g.vy
        g.mframe += 1
        g.t += 1

    # ---- the state
    def on(self):
        return self.gl_('dhf_on')

    def status(self):
        return s32(self.g[4])


def new(path, src):
    s = Sim(path, src)
    s.game.vy = -0.5                                     # past the jump's peak, falling
    return s


def float_frames(s, n, **kw):
    """n frames; the (y, vy, acc, status, on) after each"""
    out = []
    for _ in range(n):
        s.frame(**kw)
        g = s.game
        out.append((g.y, g.vy, g.acc, s.status(), s.on()))
    return out


def start(s, **kw):
    """jump held while falling: the float on the first frame (Peach's func_2311 path)"""
    kw.setdefault('held', {JUMP})
    s.frame(**kw)
    return s.on() and s.status() == FALL


def run(path, src):
    hold_n = 10
    speed = 0.3
    time = 150

    # ------------------------------------------------------------ the first float: hold, descent, time out
    s = new(path, src)
    check(s.game.mem.get((1, FALL)) == s.addr['dhf_fall_main'] and s.game.mem.get((1, AIR)) == s.addr['dhf_air_main'],
          "dhf_init registers the wrapped Fall / AttackAir mains")
    check(s.g.get(43) == s.addr['dhf_enter_down'] and s.g.get(44) == s.addr['dhf_enter_hold'],
          "dhf_init sets Peach's hooks global43 / global44")
    s.frame()
    check(not s.on(), "falling with jump not held: no float")
    y0 = s.game.y
    check(start(s), "jump held while falling: the float starts (Fall, on)")
    check(s.game.motion == MOTION, "the hover plays JumpAerialFront (0x1D)")
    check(s.gl_('dhf_hold') == 1 and s.gl_('dhf_count') == 1, "the first float of the airtime has the hold")
    # the start frame (the main undoes its pre's gravity), then dhf_hold_frames() frames of the loop
    ys = [s.game.y] + [r[0] for r in float_frames(s, 40, held={JUMP})]
    hold_ys = ys[:hold_n + 1]
    check(all(abs(y - y0) < 1e-4 for y in hold_ys) and abs(ys[hold_n + 1] - y0 + speed) < 1e-4,
          "the hold: no fall on the start frame and its %d loop frames (y %s), the descent after" % (
              hold_n, ', '.join('%.2f' % y for y in ys[:hold_n + 2])))
    d = [round(ys[i] - ys[i + 1], 4) for i in range(hold_n, 40)]
    check(all(abs(x - speed) < 1e-4 for x in d), "then a constant %.1f a frame (got %s)" % (speed, sorted(set(d))))
    check(abs(s.game.acc) < 1e-6, "gravity acceleration 0 in the float")
    # the fast fall is off during the float
    s.game.ff = True
    s.frame(held={JUMP}, stick=-1.0)
    check(not s.game.ff and abs(s.game.vy + speed) < 1e-4, "fast fall cleared in the float (stick down)")
    # to the time limit
    n_on = 0
    while s.on() and n_on < 400:
        s.frame(held={JUMP})
        n_on += 1
    loop_frames = 40 + 1 + n_on - 1                     # 40, the fast-fall frame, on to the end (not the end frame)
    check(loop_frames == time, "the float lasts %d frames of its loop (Peach's count), after its start frame (got %d)"
          % (time, loop_frames))
    check(s.status() == FALL and not s.on(), "time out: Fall")
    check(abs(s.game.acc + GRAV) < 1e-6 and abs(s.game.maxf - MAXF) < 1e-6, "gravity / max fall back to his own")
    check(s.gl_('dhf_rel') == 1, "it ended with jump held: dhf_rel set")
    float_frames(s, 5, held={JUMP})
    check(not s.on(), "no new float while jump is still held after a time out")
    s.frame()
    check(s.gl_('dhf_rel') == 0, "jump let go: dhf_rel cleared")

    # ------------------------------------------------------------ several floats in one airtime, no hold after the first
    y1 = s.game.y
    check(start(s), "the second float of the airtime starts (jump held again)")
    check(s.gl_('dhf_hold') == 0 and s.gl_('dhf_count') == 2, "the second float has no hold")
    r = float_frames(s, 12, held={JUMP})
    check(all(abs(x[1] + speed) < 1e-4 for x in r), "the second float descends at once (vy -%.1f from its first frame)"
          % speed)
    s.frame()                                            # let go
    check(not s.on() and s.status() == FALL, "jump let go: the float ends (Fall)")
    check(abs(s.game.acc + GRAV) < 1e-6, "gravity back after the let go")
    check(s.gl_('dhf_rel') == 0, "ended by the let go: no dhf_rel")
    s.frame()
    check(start(s), "a third float straight after")
    check(s.gl_('dhf_hold') == 0 and s.gl_('dhf_count') == 3, "the third float has no hold")
    s.frame(held={JUMP})
    check(abs(s.game.vy + speed) < 1e-4, "the third float descends at once")
    s.frame(held={JUMP}, stick=0.9)
    check(s.on(), "jump let go with the stick held up (tap jump): the float goes on (Peach's end check)")
    s.frame(stick=0.0)
    check(not s.on(), "stick back: it ends")

    # ------------------------------------------------------------ the resets
    def reset_case(name, enter_status, sit, back_air=True):
        s = new(path, src)
        start(s)
        float_frames(s, 3, held={JUMP})
        s.frame()
        check(s.gl_('dhf_used') == 1, "%s: a float used" % name)
        s.game.sit = sit
        s.pending.append(enter_status)
        s.frame()
        s.frame()
        if back_air:
            s.game.sit = 2
            s.game.vy = -0.5
            s.change(FALL)
            s.frame()
        check(s.gl_('dhf_used') == 0, "%s (status 0x%X): the next float's hold is back" % (name, enter_status))
        check(start(s) and s.gl_('dhf_hold') == 1, "%s: the next float has the hold" % name)
        r = float_frames(s, hold_n - 1, held={JUMP})
        check(all(abs(x[1]) < 1e-6 for x in r), "%s: the hold holds" % name)
    reset_case('landing', LANDING, 0)
    reset_case('hit (damage fly)', 0x46, 2)
    reset_case('grabbed (capture)', 0x3F, 2)
    reset_case('ledge (cliff catch)', 0x73, 1)
    reset_case('KO (dead)', 0xB1, 2)
    reset_case('respawn platform (rebirth)', 0xB2, 2)

    # a special in the float: the float ends, no reset
    s = new(path, src)
    start(s)
    float_frames(s, 3, held={JUMP})
    s.special = True
    s.frame(held={JUMP})
    s.special = False
    check(s.status() == 0x155, "a special from the hover")
    s.frame(held={JUMP})
    check(not s.on(), "the special ends the float (dhf_frame)")
    s.game.vy = -0.5
    s.change(FALL)
    s.frame()
    check(start(s) and s.gl_('dhf_hold') == 0, "after a special the next float has no hold (no reset)")
    # landing from the hover
    s.game.sit = 0
    s.frame(held={JUMP})
    check(s.status() == LANDING, "landing from the hover: Landing")
    s.frame(held={JUMP})
    check(not s.on() and s.gl_('dhf_used') == 0, "... the float off (dhf_frame), the hold back")

    # a double jump does not reset the hold (the same airtime)
    s = new(path, src)
    s.game.jumps = 1
    start(s)
    s.frame()
    s.frame(press={JUMP}, held={JUMP})
    check(s.status() == DJUMP, "jump pressed (stick neutral) with a double jump left: the double jump")
    s.frame(held={JUMP})
    check(not s.on(), "rising after the double jump: no float")
    s.game.vy = -0.2
    s.change(FALL)
    check(start(s) and s.gl_('dhf_hold') == 0, "after the double jump, falling: a float without the hold")

    # ------------------------------------------------------------ the starts
    s = new(path, src)
    s.game.jumps = 1
    s.game.vy = 1.0                                       # still rising
    s.frame(held={JUMP}, press={JUMP}, stick=-1.0)
    check(s.on() and s.status() == FALL, "jump with the stick down (rising, a double jump left): the float, "
          "not the double jump (Peach's func_2310 first)")
    check(s.gl_('dhf_hold') == 1, "... with the hold")
    s = new(path, src)
    s.game.vy = 1.0
    s.frame(held={JUMP})
    check(not s.on(), "jump held while rising (stick neutral): no float yet")
    s.game.vy = -0.1
    s.frame(held={JUMP})
    check(s.on(), "... it starts once he falls")
    s = new(path, src)
    s.frame(stick=0.8)
    check(s.on(), "tap jump: the stick held up while falling starts it (Peach's 0x1E00003E branch)")
    s = new(path, src)
    s.game.wm15.discard(0x1E00003F)
    s.game.wm15.discard(0x1E00003E)
    s.frame(held={JUMP})
    check(not s.on(), "the transitions off (a status without them): no float")

    # ------------------------------------------------------------ aerials in the float
    s = new(path, src)
    start(s)
    float_frames(s, 4, held={JUMP})
    left0 = s.gl_('dhf_left')
    ya = s.game.y
    s.frame(held={JUMP}, press={ATTACK})
    check(s.status() == AIR and s.on(), "A in the hover: AttackAir, the float on")
    check(abs(s.game.y - ya) < 1e-6 and abs(s.game.acc) < 1e-6,
          "no drop on the aerial's first frame (its pre's gravity undone by the main)")
    check(s.game.motion == 0x68, "the aerial's motion is picked (func_314)")
    check(s.g.get(16) == s.addr['dhf_air_g16'], "the float aerial's per-frame script (no fast fall)")
    ff_calls = sum(1 for _, n in s.calls if n == 'func_316')
    r = float_frames(s, 8, held={JUMP})
    check(all(x[3] == AIR and x[4] for x in r), "the aerial goes on in the float")
    check(all(abs(x[1] + 0) < 1e-6 for x in r[:hold_n - 6]) and abs(r[-1][1] + speed) < 1e-4,
          "the aerial keeps the float's vertical (the hold, then the descent)")
    check(s.gl_('dhf_left') == left0 - 9, "the timer runs on through the aerial (%d -> %d)" % (left0, s.gl_('dhf_left')))
    check(sum(1 for _, n in s.calls if n == 'func_316') == ff_calls, "no vanilla AttackAir per-frame (fast fall) in it")
    s.frame(held={JUMP}, cancel=True)
    check(s.status() == FALL and s.on(), "its cancel frame: back to the hover")
    check(s.game.motion == MOTION, "... the double jump motion again")
    s.frame(held={JUMP}, press={ATTACK})
    check(s.status() == AIR, "another aerial")
    s.game.mframe = s.game.mlen
    s.frame(held={JUMP, ATTACK})
    check(s.status() == AIR and s.on(), "its end with A held: the next aerial (chained)")
    float_frames(s, 2, held={JUMP})
    s.frame(held=set())
    check(s.status() == AIR and not s.on(), "jump let go in the aerial: the aerial goes on, the float ends")
    check(abs(s.game.acc + GRAV) < 1e-6 and abs(s.game.maxf - MAXF) < 1e-6, "... gravity back")
    n316 = sum(1 for _, n in s.calls if n == 'func_316')
    s.frame()
    check(sum(1 for _, n in s.calls if n == 'func_316') == n316 + 1, "... the vanilla per-frame (fast fall) back")
    s.game.mframe = s.game.mlen
    s.frame()
    check(s.status() == FALL and not s.on(), "the aerial's end: Fall (no float)")
    # landing in a float aerial
    s = new(path, src)
    start(s)
    s.frame(held={JUMP}, press={ATTACK})
    s.frame(held={JUMP})
    s.game.sit = 0
    s.frame(held={JUMP})
    check(s.status() == LANDING_AIR, "landing in a float aerial: LandingAir (its landing lag)")
    s.frame(held={JUMP})
    check(not s.on() and s.gl_('dhf_used') == 0, "... the float off, the hold back")
    # the time limit in an aerial
    s = new(path, src)
    start(s)
    float_frames(s, time - 3, held={JUMP})
    s.frame(held={JUMP}, press={ATTACK})
    float_frames(s, 3, held={JUMP})
    check(s.status() == AIR and not s.on() and abs(s.game.acc + GRAV) < 1e-6,
          "the time limit in an aerial: the aerial goes on as a normal one, gravity back")

    # ------------------------------------------------------------ the look
    s = new(path, src)
    start(s)
    t0 = s.game.t - 1
    float_frames(s, 120, held={JUMP})
    feathers = [t - t0 for t, a in s.game.fx if a[0] == 0x2712 and a[1] == FEATHER]
    check(feathers == list(range(1, 121, 21)), "feathers every 21 frames of the hover (%s)" % feathers)
    fa = next(a for t, a in s.game.fx if a[0] == 0x2712 and a[1] == FEATHER)
    check(fa[2] == 0x3EB and i2f(fa[4]) == 4.0 and i2f(fa[6]) == 20.0 and abs(i2f(fa[9]) - 0.9) < 1e-6,
          "the feathers as his up special's (bone 0x3EB, Y 4, X rot 20, size 0.9)")
    restarts = [t - t0 for t, a in s.game.fx if a[:2] == [0x2723, RING]]
    check(restarts[:3] == [1, 2, 3] and len(restarts) >= 6, "the air jump ring killed after each motion start (%s)"
          % restarts)
    motions = sum(1 for t, n in s.calls if n == 'func_78')
    check(s.game.motion == MOTION and s.game.mframe < MOTION_LEN, "JumpAerialFront looped (frame %d)" % s.game.mframe)
    other = sorted({(op, e) for t, op, e in s.game.kin if t >= t0 and e != 1})
    check(not other, "no energy but gravity (1) written in the float: his drift is the statuses' air control %s" % other)

    # ------------------------------------------------------------ the pres' kinetic type
    for name, st in (('func_476', 'Fall'), ('func_261', 'AttackAir')):
        s = new(path, src)
        s.game.pre = []
        R.VM.call(s, s.m.scripts[s.fn[name]]) if name != 'func_476' else s.call(s.m.scripts[s.fn[name]])
        check(s.game.pre and s.game.pre[0][1:3] == [2, 0x13], "%s's pre (%s): air, kinetic type 0x13 %s" % (
            st, name, s.game.pre[0][:3] if s.game.pre else None))
    return motions


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    src = sys.argv[2] if len(sys.argv) > 2 else SRC
    run(sys.argv[1], src)
    print('%d failure(s)' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
