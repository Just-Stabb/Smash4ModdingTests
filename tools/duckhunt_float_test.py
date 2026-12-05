#!/usr/bin/env python3
"""Duck Hunt's float (fighters/duckhunt/duckhunt.c, the dhf_ block at the end; fighters/duckhunt/README.md) run in
tools/rolloff_hold_test.py's small MSC interpreter, the game's modules stubbed and the frame driven as func_11 does
(the per-frame hook func_82, then global16, then the status loop; a status change runs its pre's kinetic set-up and
its main).

  python3 tools/duckhunt_float_test.py duckhunt.mscsb [fighters/duckhunt/duckhunt.c] [--data FIGHTER_DIR]

Checks (v2): the first float of an airtime holds his height (vertical speed 0, gravity acceleration 0) for
dhf_hold_frames() frames, then falls at dhf_fall_speed() a frame; no time-out (only letting go of jump ends it, then
gravity and max fall are back); the float clock (dhf_elapsed) carries across floats in one airtime, and past
dhf_ramp_start() the descent ramps evenly over dhf_ramp_frames() to dhf_cap_ratio() x his max fall and holds it; a
float started past 150 starts at the ramp's speed; several floats in one airtime, the hold only on the first; the hold
and the clock reset after landing, a hit, a grab, a ledge, a KO, the respawn platform and limbo (not after a special or
a double jump); the down + jump start (before the double jump) and the tap-jump start; aerials in a float keep it
(vertical speed and clock), return to the hover at their cancel frame or end, chain while A is held, go on as normal
aerials when jump is let go; the float motion (0x13) whatever the stick does, feathers every 7 frames, no other effect
call, the double jump sound once a float (not from the double jump); no air control (energy 2) or other energies
written; Fall's and AttackAir's pres set kinetic type 0x13. --data (the install's fighter/duckhunt): motion.mtable
0x13 is DuckhuntFloat with no ACMD script, JumpAerialFront and its effect unchanged.

Checks (v3; the frame also runs the status' per-frame exec (kind 4, func_74) and Fall's init func_581 / exit
func_583): Fall's exec is dhf_fall_exec; outside a float Fall still leans (func_582: FallF toward his facing, FallB
away); in the hover, the stick back / forward / up / down / diagonals, both facings: no 2nd motion (FallF / FallB)
ever added, the float motion at full weight, facing unchanged (no PostureModule call), the same height and kinetic
writes as at neutral; a lean on before the float is gone on its first frame and back after it; float aerials picked
by func_311 from the stick (bair for back), facing unchanged, no lean. Exits 1 on a failure.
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
PARAMS = {0x200001A: -0.66, 0x200001F: 0.6625, 0x3000018: GRAV, 0x3000019: MAXF, 0x300001B: FFALL,
          0x2000029: 0.1, 0x200002A: 0.05}             # common: FallF / FallB blend speed, its minimum (spreadsheet)
LEAN = (0x11000002, 0x11000003, 0x11000004)      # Fall's status work: FallF, FallB, the 2nd motion on (func_581/582)
FALLF, FALLB = 0x25, 0x26
AIR_KIND = {1: 0x68, 2: 0x69, 3: 0x6A, 4: 0x6B, 5: 0x6C}  # ControlModule(0x10) -> func_311's aerial (n f b hi lw)
JUMP, ATTACK = 2, 0
FALL, AIR, DJUMP, LANDING, LANDING_AIR = 0xE, 0x34, 0xD, 0x16, 0x18
FF_FLAG = 0x21000001
FEATHER, MOTION, MOTION_LEN = 0x32D000A, 0x13, 52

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
        self.stick_x = 0.0
        self.lr = 1.0                                   # facing (PostureModuleF(0))
        self.wf = {0x1: 1.0}                            # work floats (0x1000006: Fall's smoothed stick X)
        self.wi = {}                                    # Fall's status work ints LEAN (cleared at a status change)
        self.motion2, self.mweight = None, 1.0          # the 2nd (blended) motion and the main motion's weight
        self.m8 = []                                    # (frame, motion) of every MotionModule(0x8): a 2nd motion added
        self.posture = []                               # (frame, args) of every PostureModule call (none read / set)
        self.held = set()
        self.ff = False
        self.wm15 = {0x1E00003F, 0x1E00003E, 0x1E00001B, 0x1E000044}   # transitions on (the air statuses')
        self.jumps = 2                                  # 0x10000001: jumps used (2 = no double jump left)
        self.motion, self.mframe, self.mlen = 0, 0, MOTION_LEN
        self.cancel = False
        self.fx = []                                    # (frame, args) of every EffectModule call
        self.kin = []                                   # (frame, op, energy) of every KineticModule write
        self.pre = []
        self.sounds = []
        self.mem = {}
        self.t = 0

    def sys(self, sid, a):
        if sid == 0x3:                                  # sv_set_mem(0x1, kind, status, function)
            self.mem[(a[1], a[2])] = a[3]
            return 0
        if sid == 0xE and a == [0x10]:
            return self.air_kind()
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
        if sid == 0xF and a == [0]:
            return f2i(self.stick_x)
        if sid == 0x15 and a == [0]:
            return f2i(self.lr)
        if sid == 0x14:
            self.posture.append((self.t, list(a)))
            return 0
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            if a[1] in self.wf:
                return f2i(self.wf[a[1]])
            return f2i(PARAMS.get(a[1], 0.0))
        if sid == 0x16:                                 # WorkModule
            if a[0] == 0 and len(a) == 3:
                self.wf[a[2]] = i2f(a[1])
                return 0
            if a[0] == 0x7 and len(a) == 3 and a[2] in LEAN:
                self.wi[a[2]] = s32(a[1])
                return 0
            if a[0] == 0x6 and a[1] in LEAN:
                return self.wi.get(a[1], 0)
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
            elif a[0] == 0x8:                           # a 2nd motion blended over the main one
                self.motion2 = a[1]
                self.m8.append((self.t, a[1]))
            elif a[0] == 0x9:                           # the 2nd motion removed
                self.motion2 = None
            elif a[0] == 0xA:                           # the main motion's weight
                self.mweight = i2f(a[1])
            return 0
        if sid == 0x13 and a == [1]:
            return f2i(float(self.mframe))
        if sid == 0x23 and a == [0x2713]:
            return int(self.cancel)
        if sid == 0x1C:
            self.fx.append((self.t, list(a)))
            return 0
        if sid == 0x1E and a[:1] == [0x2710]:          # SoundModule(0x2710, id): played
            self.sounds.append(a[1])
            return 0
        return 0

    def air_kind(self):
        """ControlModule(0x10): the aerial's kind from the stick against his facing (1 n, 2 f, 3 b, 4 hi, 5 lw)"""
        x, y = self.stick_x * self.lr, self.stick
        if abs(x) < 0.25 and abs(y) < 0.25:
            return 1
        if abs(x) >= abs(y):
            return 2 if x > 0 else 3
        return 4 if y > 0 else 5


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
        self.game.mem.setdefault((4, AIR), self.addr['func_340'])   # the vanilla per-frame execs (line 3393 / 3422)
        self.game.mem.setdefault((4, FALL), self.addr['func_582'])  # (kept when dhf_init replaced them)
        self.g[4] = FALL
        self.g[18] = 2
        self.call(self.m.scripts[fn['func_581']])     # Fall's init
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
        elif n == 'func_314':                           # func_312(1): global16 = func_316, the aerial (func_310:
            self.g[16] = self.addr['func_316']          # func_311's pick, the real one)
            g.motion, g.mframe = s32(super().call(self.m.scripts[self.fn['func_311']])), 0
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
        if self.g.get(4) == FALL:
            self.call(self.m.scripts[self.fn['func_583']])     # Fall's exit: the 2nd motion off
        g.wi = {}                                       # status work cleared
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
        if st == FALL:
            self.call(self.m.scripts[self.fn['func_581']])     # its init (global2)

    def frame(self, held=(), stick=0.0, press=(), cancel=False, stick_x=0.0):
        g = self.game
        g.held = set(held)
        g.stick = stick
        g.stick_x = stick_x
        self.g[48] = f2i(stick_x)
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
        ex = g.mem.get((4, self.status()))             # the status' per-frame exec (func_74, the system line)
        if ex:
            self.call(self.at[ex])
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


CAP_RATIO, RAMP_START, RAMP_FRAMES, SPEED, HOLD_N, FX_PERIOD = 0.6, 150, 75, 0.3, 10, 7
CAP = CAP_RATIO * MAXF
SOUND = 0x7650015


def descent(e):
    """the descent at float clock e (frames of float this airtime before this frame's tick)"""
    t = e - RAMP_START
    if t <= 0:
        return SPEED
    return min(CAP, SPEED + (CAP - SPEED) * t / RAMP_FRAMES)


def run(path, src, data=None):
    # ------------------------------------------------------------ the first float: hold, descent, no time limit, ramp
    s = new(path, src)
    check(s.game.mem.get((1, FALL)) == s.addr['dhf_fall_main'] and s.game.mem.get((1, AIR)) == s.addr['dhf_air_main'],
          "dhf_init registers the wrapped Fall / AttackAir mains")
    check(s.g.get(43) == s.addr['dhf_enter_down'] and s.g.get(44) == s.addr['dhf_enter_hold'],
          "dhf_init sets Peach's hooks global43 / global44")
    s.frame()
    check(not s.on(), "falling with jump not held: no float")
    y0 = s.game.y
    check(start(s), "jump held while falling: the float starts (Fall, on)")
    check(s.game.motion == MOTION, "the hover plays the float motion (0x13 DuckhuntFloat, not JumpAerialFront 0x1D)")
    check(s.gl_('dhf_hold') == 1 and s.gl_('dhf_count') == 1, "the first float of the airtime has the hold")
    check(s.game.sounds == [SOUND], "the double jump's sound once at the float's start (%s)" % s.game.sounds)
    ys = [s.game.y] + [r[0] for r in float_frames(s, 40, held={JUMP})]
    hold_ys = ys[:HOLD_N + 1]
    check(all(abs(y - y0) < 1e-4 for y in hold_ys) and abs(ys[HOLD_N + 1] - y0 + SPEED) < 1e-4,
          "the hold: no fall on the start frame and its %d loop frames (y %s), the descent after" % (
              HOLD_N, ', '.join('%.2f' % y for y in ys[:HOLD_N + 2])))
    d = [round(ys[i] - ys[i + 1], 4) for i in range(HOLD_N, 40)]
    check(all(abs(x - SPEED) < 1e-4 for x in d), "then a constant %.1f a frame (got %s)" % (SPEED, sorted(set(d))))
    check(abs(s.game.acc) < 1e-6, "gravity acceleration 0 in the float")
    check(s.gl_('dhf_elapsed') == 40, "the float clock counts the hold frames too (40 loop frames: %d)"
          % s.gl_('dhf_elapsed'))
    s.game.ff = True
    s.frame(held={JUMP}, stick=-1.0)
    check(not s.game.ff and abs(s.game.vy + SPEED) < 1e-4, "fast fall cleared in the float (stick down)")
    # no time limit: on through the ramp to the cap
    vys, model, ons, es = [], [], [], []
    for _ in range(400):
        e = s.gl_('dhf_elapsed')
        s.frame(held={JUMP}, stick=(-1.0 if _ % 50 < 25 else 1.0) * 0.5)
        vys.append(-s.game.vy)
        model.append(descent(e))
        ons.append(s.on() and s.status() == FALL)
        es.append(e)
    check(all(ons), "no time-out: on for 441 frames with jump held (v1 ended at 150)")
    check(all(abs(a - b) < 1e-4 for a, b in zip(vys, model)), "the descent follows the ramp frame by frame")
    first = next(i for i, v in enumerate(vys) if v > SPEED + 1e-6)
    check(es[first] == RAMP_START + 1, "the ramp starts once the clock passes %d (clock %d)" % (RAMP_START, es[first]))
    check(all(abs(v - SPEED) < 1e-4 for v, e in zip(vys, es) if e <= RAMP_START), "0.3 up to it")
    full = next(i for i, v in enumerate(vys) if abs(v - CAP) < 1e-4)
    check(es[full] == RAMP_START + RAMP_FRAMES, "the cap is reached %d frames into the ramp" % (es[full] - RAMP_START))
    check(max(vys) <= CAP + 1e-4 and all(abs(v - CAP) < 1e-4 for v in vys[full:]),
          "capped at %.3f (= %.2f x his max fall %.2f), below his max fall" % (CAP, CAP_RATIO, MAXF))
    check(CAP < MAXF * 0.66 and CAP > MAXF * 0.54, "the cap is 55-65%% of his max fall (%.0f%%)" % (100 * CAP / MAXF))
    steps = [round(vys[i + 1] - vys[i], 5) for i in range(first, full)]
    check(max(steps) < 0.0095, "slow: the descent grows %.4f a frame at most" % max(steps))
    check(s.game.motion == MOTION, "the stick back / forward does not change the motion")
    check(s.game.sounds == [SOUND], "no sound on the motion's loops (%d sounds)" % len(s.game.sounds))
    s.frame()
    check(not s.on() and s.status() == FALL, "jump let go: the float ends (Fall)")
    check(abs(s.game.acc + GRAV) < 1e-6 and abs(s.game.maxf - MAXF) < 1e-6, "gravity / max fall back to his own")

    # ------------------------------------------------------------ the float clock carries over between floats
    s = new(path, src)
    start(s)
    float_frames(s, 100, held={JUMP})
    check(s.gl_('dhf_elapsed') == 100, "100 float frames")
    s.frame()
    s.frame()
    check(not s.on() and s.gl_('dhf_elapsed') == 100, "let go: the clock keeps its 100")
    check(start(s) and s.gl_('dhf_hold') == 0 and s.gl_('dhf_count') == 2, "the second float: no hold")
    check(len(s.game.sounds) == 2, "its own start sound")
    r, es = [], []
    for _ in range(60):
        es.append(s.gl_('dhf_elapsed'))
        s.frame(held={JUMP})
        r.append(-s.game.vy)
    check(abs(r[0] - SPEED) < 1e-4, "it descends at once at 0.3")
    n03 = sum(1 for v in r if abs(v - SPEED) < 1e-4)
    check(n03 == 51, "50 more frames at 0.3 (clock 100 -> 150), then the ramp (%d frames at 0.3)" % n03)
    check(all(abs(a - descent(e)) < 1e-4 for a, e in zip(r, es)), "the ramp from the carried clock")
    s.frame()
    check(start(s), "a third float")
    e = s.gl_('dhf_elapsed')
    s.frame(held={JUMP})
    check(e > RAMP_START and abs(-s.game.vy - descent(e)) < 1e-4 and -s.game.vy > SPEED + 0.05,
          "past %d: a new float starts at the ramp's speed for its clock (%d: %.3f)" % (RAMP_START, e, -s.game.vy))
    # past the cap
    float_frames(s, 100, held={JUMP})
    s.frame()
    s.frame()
    start(s)
    s.frame(held={JUMP})
    check(abs(-s.game.vy - CAP) < 1e-4, "past the ramp: a new float starts at the cap")

    # ------------------------------------------------------------ the resets (the hold and the clock)
    def reset_case(name, enter_status, sit, back_air=True):
        s = new(path, src)
        start(s)
        float_frames(s, 160, held={JUMP})
        s.frame()
        check(s.gl_('dhf_used') == 1 and s.gl_('dhf_elapsed') == 160, "%s: a float used, clock 160" % name)
        s.game.sit = sit
        s.pending.append(enter_status)
        s.frame()
        s.frame()
        if back_air:
            s.game.sit = 2
            s.game.vy = -0.5
            s.change(FALL)
            s.frame()
        check(s.gl_('dhf_used') == 0 and s.gl_('dhf_elapsed') == 0,
              "%s (status 0x%X): the hold and the clock are reset" % (name, enter_status))
        check(start(s) and s.gl_('dhf_hold') == 1, "%s: the next float has the hold" % name)
        r = float_frames(s, HOLD_N - 1, held={JUMP})
        check(all(abs(x[1]) < 1e-6 for x in r), "%s: the hold holds" % name)
        r = float_frames(s, 5, held={JUMP})
        check(abs(r[-1][1] + SPEED) < 1e-4, "%s: then 0.3 (the clock from 0)" % name)
    reset_case('landing', LANDING, 0)
    reset_case('hit (damage fly)', 0x46, 2)
    reset_case('grabbed (capture)', 0x3F, 2)
    reset_case('ledge (cliff catch)', 0x73, 1)
    reset_case('KO (dead)', 0xB1, 2)
    reset_case('respawn platform (rebirth)', 0xB2, 2)
    reset_case('limbo', 0x14C, 2)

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
    check(start(s) and s.gl_('dhf_hold') == 0 and s.gl_('dhf_elapsed') == 4,
          "after a special the next float has no hold and the clock carries on (no reset)")
    s.game.sit = 0
    s.frame(held={JUMP})
    check(s.status() == LANDING, "landing from the hover: Landing")
    s.frame(held={JUMP})
    check(not s.on() and s.gl_('dhf_used') == 0, "... the float off (dhf_frame), the hold back")

    # a double jump does not reset; a float started from the double jump has no sound of its own
    s = new(path, src)
    s.game.jumps = 1
    start(s)
    s.frame()
    s.frame(press={JUMP}, held={JUMP})
    check(s.status() == DJUMP, "jump pressed (stick neutral) with a double jump left: the double jump")
    s.frame(held={JUMP})
    check(not s.on(), "rising after the double jump: no float")
    n = len(s.game.sounds)
    s.game.vy = -0.2
    s.frame(held={JUMP})
    check(s.on() and s.gl_('dhf_hold') == 0, "falling in the double jump: a float without the hold")
    check(len(s.game.sounds) == n, "started from the double jump: no second double jump sound")

    # ------------------------------------------------------------ the starts
    s = new(path, src)
    s.game.jumps = 1
    s.game.vy = 1.0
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
    s.frame(held={JUMP}, stick=0.9)
    s.frame(stick=0.9)
    check(s.on(), "jump let go with the stick held up: the float goes on (Peach's end check)")
    s.frame(stick=0.0)
    check(not s.on(), "stick back: it ends")
    s = new(path, src)
    s.game.wm15.discard(0x1E00003F)
    s.game.wm15.discard(0x1E00003E)
    s.frame(held={JUMP})
    check(not s.on(), "the transitions off (a status without them): no float")

    # ------------------------------------------------------------ aerials in the float
    s = new(path, src)
    start(s)
    float_frames(s, 4, held={JUMP})
    e0 = s.gl_('dhf_elapsed')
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
    check(all(abs(x[1]) < 1e-6 for x in r[:HOLD_N - 6]) and abs(r[-1][1] + SPEED) < 1e-4,
          "the aerial keeps the float's vertical (the hold, then the descent)")
    check(s.gl_('dhf_elapsed') == e0 + 9, "the float clock runs on through the aerial (%d -> %d)"
          % (e0, s.gl_('dhf_elapsed')))
    check(sum(1 for _, n in s.calls if n == 'func_316') == ff_calls, "no vanilla AttackAir per-frame (fast fall) in it")
    s.frame(held={JUMP}, cancel=True)
    check(s.status() == FALL and s.on(), "its cancel frame: back to the hover")
    check(s.game.motion == MOTION, "... the float motion again")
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
    s = new(path, src)
    start(s)
    s.frame(held={JUMP}, press={ATTACK})
    s.frame(held={JUMP})
    s.game.sit = 0
    s.frame(held={JUMP})
    check(s.status() == LANDING_AIR, "landing in a float aerial: LandingAir (its landing lag)")
    s.frame(held={JUMP})
    check(not s.on() and s.gl_('dhf_used') == 0, "... the float off, the hold back")
    # the ramp in an aerial
    s = new(path, src)
    start(s)
    float_frames(s, RAMP_START + 20, held={JUMP})
    s.frame(held={JUMP}, press={ATTACK})
    e = s.gl_('dhf_elapsed')
    s.frame(held={JUMP})
    check(s.status() == AIR and s.on() and abs(-s.game.vy - descent(e)) < 1e-4,
          "the ramp goes on in an aerial (%.3f)" % -s.game.vy)

    # ------------------------------------------------------------ the look: the motion, feathers, no double jump effect
    s = new(path, src)
    start(s)
    t0 = s.game.t - 1
    float_frames(s, 120, held={JUMP})
    feathers = [t - t0 for t, a in s.game.fx if a[0] == 0x2712 and a[1] == FEATHER]
    check(feathers == list(range(1, 121, FX_PERIOD)), "feathers every %d frames of the hover (%s)" % (FX_PERIOD, feathers))
    fa = next(a for t, a in s.game.fx if a[0] == 0x2712 and a[1] == FEATHER)
    check(fa[2] == 0x3EB and i2f(fa[4]) == 4.0 and i2f(fa[6]) == 20.0 and abs(i2f(fa[9]) - 0.9) < 1e-6,
          "the feathers as his up special's (bone 0x3EB, Y 4, X rot 20, size 0.9)")
    other = [a for t, a in s.game.fx if t >= t0 and a[1] != FEATHER]
    check(not other, "no other effect call in the float (no air jump ring or its kill: %s)" % other[:3])
    check(s.game.motion == MOTION and s.game.mframe < MOTION_LEN, "the float motion looped (frame %d)" % s.game.mframe)
    other = sorted({(op, e) for t, op, e in s.game.kin if t >= t0 and e != 1})
    check(not other, "no energy but gravity (1) written in the float: his drift is the statuses' air control %s" % other)
    # in an aerial too
    n = len(s.game.fx)
    s.frame(held={JUMP}, press={ATTACK})
    float_frames(s, 14, held={JUMP})
    check(sum(1 for t, a in s.game.fx[n:] if a[1] == FEATHER) == 2, "feathers in a float aerial too")

    # ------------------------------------------------------------ v3: the stick does not lean / turn him in a float
    s = new(path, src)
    check(s.game.mem.get((4, FALL)) == s.addr.get('dhf_fall_exec'),
          "dhf_init registers Fall's per-frame exec (kind 4): dhf_fall_exec over func_582")
    # outside a float the lean is vanilla's (func_582): FallF toward his facing, FallB away, none at neutral
    for lr in (1.0, -1.0):
        for x, want in ((1.0, FALLF if lr > 0 else FALLB), (-1.0, FALLB if lr > 0 else FALLF), (0.0, None)):
            s = new(path, src)
            s.game.lr = lr
            for _ in range(30):
                s.frame(stick_x=x)
            check(not s.on() and s.game.motion2 == want and (want is None or s.game.mweight < 0.99),
                  "Fall, no float, facing %+d, stick X %+.0f: the lean %s (2nd motion %s, main weight %.2f)" % (
                      lr, x, {FALLF: 'FallF', FALLB: 'FallB', None: 'none'}[want],
                      hex(s.game.motion2) if s.game.motion2 else None, s.game.mweight))

    def hover(x, y, lr=1.0, n=120, lean_first=False):
        s = new(path, src)
        s.game.lr = lr
        if lean_first:                                  # leaning in Fall when the float starts
            for _ in range(30):
                s.frame(stick_x=x)
        n8 = len(s.game.m8)
        t0 = s.game.t
        start(s, stick_x=x, stick=y)
        r = []
        for _ in range(n):
            s.frame(held={JUMP}, stick_x=x, stick=y)
            r.append((round(s.game.y, 6), round(s.game.vy, 6), s.game.motion, s.game.motion2, s.game.mweight))
        return s, r, s.game.m8[n8:], [k for k in s.game.kin if k[0] >= t0], [p for p in s.game.posture if p[0] >= t0]

    base = hover(0.0, 0.0)
    for name, x, y in (('back', -1.0, 0.0), ('forward', 1.0, 0.0), ('up', 0.0, 1.0), ('down', 0.0, -1.0),
                       ('back + down', -0.8, -0.8), ('forward + up', 0.8, 0.8), ('back half', -0.5, 0.0)):
        for lr in (1.0, -1.0):
            s, r, m8, kin, post = hover(x, y, lr)
            tag = "the hover, stick %s, facing %+d" % (name, lr)
            check(s.on() and s.status() == FALL and not m8 and all(q[3] is None for q in r),
                  "%s: no FallF / FallB (no 2nd motion added on any of 120 frames: %s)" % (tag, m8[:2]))
            check(all(abs(q[4] - 1.0) < 1e-6 and q[2] == MOTION for q in r),
                  "%s: DuckhuntFloat alone at full weight" % tag)
            check(s.game.lr == lr and not post, "%s: facing unchanged, no PostureModule call" % tag)
            check(abs(i2f(f2i(s.game.wf.get(0x1000006, 0.0)))) < 1e-9, "%s: the smoothed stick held at 0" % tag)
            check([q[:2] for q in r] == [q[:2] for q in base[1]] and
                  [k[1:] for k in kin] == [k[1:] for k in base[3]] and all(k[2] == 1 for k in kin),
                  "%s: the same height / vertical speed and kinetic writes as stick neutral (gravity only, "
                  "no air control (energy 2) written: his drift is the exe's, as before)" % tag)
    s, r, m8, kin, post = hover(-1.0, 0.0, lean_first=True)
    check(s.game.m8[:1] == [(s.game.m8[0][0], FALLB)] and not m8 and all(q[3] is None for q in r),
          "leaning back (FallB) in Fall when the float starts: the lean is gone from the float's first frame")
    # let go: the lean is back in Fall, from 0 (eased in, as vanilla's)
    for _ in range(3):
        s.frame(stick_x=-1.0)
    check(not s.on() and s.game.motion2 == FALLB, "jump let go (stick back): Fall leans back again (vanilla)")

    # aerials in a float: the stick picks the aerial as always, but nothing turns or leans him
    for name, x, y, want in (('neutral', 0.0, 0.0, 0x68), ('forward', 1.0, 0.0, 0x69), ('back', -1.0, 0.0, 0x6A),
                             ('up', 0.0, 1.0, 0x6B), ('down', 0.0, -1.0, 0x6C)):
        for lr in (1.0, -1.0):
            s = new(path, src)
            s.game.lr = lr
            start(s)
            float_frames(s, 3, held={JUMP})
            n8, t0 = len(s.game.m8), s.game.t
            s.frame(held={JUMP}, press={ATTACK}, stick_x=x * lr, stick=y)
            mot = s.game.motion
            aer = []
            for _ in range(12):
                s.frame(held={JUMP}, stick_x=-x * lr, stick=-y)    # then the stick the other way
                aer.append((s.status(), s.game.motion2, s.game.motion))
            s.frame(held={JUMP}, cancel=True, stick_x=x * lr, stick=y)
            for _ in range(20):
                s.frame(held={JUMP}, stick_x=x * lr, stick=y)
                aer.append((s.status(), s.game.motion2, s.game.motion))
            tag = "float aerial, stick %s, facing %+d" % (name, lr)
            check(mot == want, "%s: %s (0x%X) as func_311 picks it, his facing kept" % (
                tag, {0x68: 'nair', 0x69: 'fair', 0x6A: 'bair', 0x6B: 'uair', 0x6C: 'dair'}[want], mot))
            check(s.game.lr == lr and not [p for p in s.game.posture if p[0] >= t0],
                  "%s: facing unchanged through it and back to the hover (no PostureModule call)" % tag)
            check(s.on() and not s.game.m8[n8:] and all(q[1] is None for q in aer),
                  "%s: no FallF / FallB in the aerial or the hover after it" % tag)
            check(all(k[2] == 1 for k in s.game.kin if k[0] >= t0), "%s: gravity only written (drift untouched)" % tag)

    # ------------------------------------------------------------ the pres' kinetic type
    for name, st in (('func_476', 'Fall'), ('func_261', 'AttackAir')):
        s = new(path, src)
        s.game.pre = []
        s.call(s.m.scripts[s.fn[name]])
        check(s.game.pre and s.game.pre[0][1:3] == [2, 0x13], "%s's pre (%s): air, kinetic type 0x13 %s" % (
            st, name, s.game.pre[0][:3] if s.game.pre else None))

    # ------------------------------------------------------------ the data: the slot's scripts
    if data:
        import zlib
        import acmd
        mt = open(os.path.join(data, 'script', 'animcmd', 'body', 'motion.mtable'), 'rb').read()
        h = int.from_bytes(mt[4 * MOTION:4 * MOTION + 4], 'big')
        check(h == zlib.crc32(b'duckhuntfloat'), "motion.mtable 0x13 = DuckhuntFloat (%08X)" % h)
        check(int.from_bytes(mt[4 * 0x1D:4 * 0x1D + 4], 'big') == zlib.crc32(b'jumpaerialfront'),
              "JumpAerialFront (0x1D) unchanged: the real double jump keeps its effect and sound")
        for f in ('game', 'effect', 'sound', 'expression'):
            a = acmd.ACMDFile.load(os.path.join(data, 'script', 'animcmd', 'body', f + '.bin'))
            check(a.script(h) is None, "%s.bin: no DuckhuntFloat script (no effect / sound / ring in the float)" % f)
        check(acmd.ACMDFile.load(os.path.join(data, 'script', 'animcmd', 'body', 'effect.bin')).script(
            'jumpaerialfront') is not None, "effect.bin: the double jump's own effect script is still there")


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(2)
    data = a[a.index('--data') + 1] if '--data' in a else None
    rest = [x for i, x in enumerate(a) if x != '--data' and (i == 0 or a[i - 1] != '--data')]
    src = rest[1] if len(rest) > 1 else SRC
    run(rest[0], src, data)
    print('%d failure(s)' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
