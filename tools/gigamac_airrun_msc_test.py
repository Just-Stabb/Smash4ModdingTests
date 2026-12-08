#!/usr/bin/env python3
"""Giga Mac's air run (v5, its X speed v6's; fighters/gigamac/README.md "Air run") in his compiled MSC, run frame by frame in the MSC
interpreter of tools/rolloff_hold_test.py with the game's modules mocked:

  python3 tools/gigamac_airrun_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--param FIGHTER_PARAM.bin] \
      [--pac MAIN.pac]

The status flow is the game's: a request (func_16 -> func_79 -> StatusModule(3)) is shifted at the next frame (the
shift's gm_ar_shift as func_6 calls it, the status's pre, its main; func_78's loop registered, not run), then every
frame func_11 (global14 = func_82: the per-frame hook; global2 = the status's init once; global16), the status's
loop, its exec (sv_set_mem(1, 4, ..)), then the mock's kinetics (gravity energy: v += accel, clamped at -max fall;
the X speed of energy 3) and the motion's frame. What is the exe's and only mocked: the kinetics themselves, the
jump take-off speed (kinetic type 1: FULL / SHORT by the jump button), the motion lengths / cancel frames (LEN /
CANCEL below) and the ACMD flags of the smash charge (frame 8). Each check prints ok / FAIL; exit 1 on a failure.
v13 (README "GigaMac v13"): B / J the let-go grace (GRACE frames), K the forward tilt out of the air run by the stick's tilt
range and the C-stick's tilt setting (as the exe presses it: CSTICK_TILT), a press buffered into a move's cancel window.
v17 (README "GigaMac v17"): Q the jumpsquat (JS_FRAMES, kind 0x49's jump_squat_frame 14; v3 - v16: 5): out of Wait, Walk,
Dash, Run, RunBrake, the turns, Squat, the shield, the press on frame 0, off the ground on frame 14 (and on frame 5 with
v16's 5: the count is the param's), the JumpSquat motion's rate, the air run's ground jump; with --param, the file's
kind 0x49 row (jump_squat_frame 14, weight 170) and Little Mac's / littlemacg's unchanged. Every jump in the other
sections uses JS_FRAMES.
v21 (README "GigaMac v21"): R the JumpSquat motion frame by frame (--pac MAIN.pac: its JumpSquat omo; v21's 15 frames,
v3 - v20's 3; the end frame the game reads is the omo's frame count - 1): from every route of Q and the air run's (ledge
run's) ground jump, the motion frame each game frame (j x the rate from the squat's first frame), the pose (the omo frame
shown: the deep pose = the first frame equal to its last) reached on the take-off frame (frame 14) and not before; with
v20's omo the old behaviour (the crouch done on frame 8, still for 6).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as rh  # noqa: E402

f2i, i2f = rh.f2i, rh.i2f
FAILS = []
GRAV, MAXF = 0.12, 2.2          # his air_accel_y / air_speed_y_stable (kind 0x49's fighter_param)
FULL, SHORT = 3.0, 1.9          # mock take-off speeds of the jump kinetic (type 1)
DFLT_LEN, DFLT_CANCEL = 34, 30  # mock motion length / cancel frame
# v17: kind 0x49's jump_squat_frame (fighter_param 12; v3 - v16: 5, vanilla Giga Mac's / Little Mac's) and the JumpSquat
# motion's end frame (MotionModule(0, 0x18): main.pac's FitLittlemacBodyMainA03JumpSquat.omo's frame count - 1, exe
# 0x033101B0 (the omo's u16 count at +0x10, minus 1.0) under 0x02C5E808's fctiwz: v3 - v20 3 frames (end 2), v21 15 (end
# 14, tools/gigamac_jumpsquat.py); with --pac, the pack's; the count doesn't depend on it: func_584 plays it at
# end / jump_squat_frame)
JS_FRAMES, JS_FRAMES_OLD = 14, 5
JS_OMO = 'FitLittlemacBodyMainA03JumpSquat.omo'
LEN = {0x18: 14, 0x4e: 34, 0x12: 40}
CANCEL = {0x4e: 30}
LOOPED = (0x12,)                # the Run motion loops
GROUND_KINETICS = (0x6, 0x7, 0xE, 0xF, 0x1B, 0x46)   # (mock: no gravity in these)
ACC = 0.01                      # gm_dash_accel(): the build-up a frame (v6; v11: 0.03 -> 0.01)
# v13: gm_ar_letgo_grace(): the frames the air run goes on with the stick out of forward (v5 - v12: 3, ending on the 4th);
# the stick thresholds of A out of it, the game's fighter_param_common (Sm4sh_params.xlsx): 0x2000007 "Dash / Fsmash
# sensitivity" 0.83 (dash attack at or past it) and 0x2000031 "Ftilt sensitivity" 0.25 (forward tilt from it); the C-stick's
# tilt setting: attack pressed with the stick at 105 x 0.32 = 33 (fctiwz) / 118 (battle_object param 0) its way, on its
# press frame only (exe 0x030B6C54, the dead zone 0.2 only zeroes: 0x02C1B75C), and the command builder's S3 / HI3 / LW3
GRACE = 8
DASH_X, TILT_X = 0.83, 0.25
CSTICK_TILT = 33 / 118.0
# v11 (Sim.full): the air's other X energies, as the game sums them (kind 0x49's fighter_param): energy 2, the air control
# (the stick's drift: + (air_accel_x_add + air_accel_x_mul x |stick|) a frame toward stick x air_speed_x_stable, braked
# by air_brake_x toward 0 with the stick neutral; KineticModule(0xB / 0xC, 2) on / off, a kinetic type change turns it
# on), energy 3's air friction (air_brake_x a frame toward 0, after it moves him), the air X cap while flag 0x20000044
# is clear (energy 3's X held to air_speed_x_stable: the speed the cap applies to, docs/universal-mechanics.md 4)
# v24: the user's fighter_param base (fighters/gigamac/README.md "GigaMac v24") halves air_accel_x_mul, 0.04 -> 0.02 (v17's
# 0.04); with --param the four are read from the file (kind 0x49's fighter_param 21 / 20 / 22 / 23)
AIR_ACC_ADD, AIR_ACC_MUL, AIR_STABLE, AIR_BRAKE = 0.01, 0.02, 1.7, 0.015
# v12 (Sim.exe, the exe's kinetic set-up as read; fighters/gigamac/README.md "GigaMac v12"): a kinetic type change turns the
# energies off and resets (and turns on) the ones the type uses with the summed X (0x02E7A4DC; 0x02C5474C turns each reset
# energy on): FALL 0x13 (0x02E7B5D0) gravity, energy 2 = the summed X, energy 0 (the motion, type 4: moves him by the
# playing motion's TransN, 0x02E823F0); the jump 0x1 (0x02E7A41C) gravity and energy 2; Dash / Run's 0x6 (0x02E7AE40)
# energy 3 = the summed X; MOTION 0xF energy 0. His X a frame is the sum of the energies that are on (0x02C508EC).
# KineticModule(0xB / 0xC, id) on / off (+0x18), (0x11, id 0 - 3, x, y) an energy's speed. The Run motion's TransN:
# 160.6 over its 60 frames (main.pac's FitLittlemacBodyMainA02Run.omo) x his scale 1.09 = RUN_TR a frame at rate 1.
# Mocked: that the change turns the energies it doesn't reset off (inferred: kinetic 0x6 rolls don't move by their
# animation), the order of the energies' update against the MSC within a frame, energy 3's own update (none), energy
# 2's above the air cap (air friction only, with flag 0x20000044 on; at once to the cap with it off).
RUN_TR = 2.6767 * 1.09
NONE = 0xFFFFFFFF


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def names(cpath):
    src = open(cpath).read()
    fns, gls = [], []
    for m in re.finditer(r'^(?:(int|void|float)\s+(\w+)\s*\([^;{]*\)\s*\{|(int|float)\s+(\w+)\s*;)', src, re.M):
        if m.group(2):
            fns.append(m.group(2))
        else:
            gls.append(m.group(4))
    return fns, gls


class VM(rh.VM):
    """func_78 registers the loop (callFunc3) instead of running it; gm_ar_apply still runs"""
    def call(self, script, args=()):
        if script is self.f78:
            self.sim.loop = self.at.get(args[0]) if args and args[0] else None
            return rh.VM.call(self, self.apply)
        return rh.VM.call(self, script, args)


class Sim:
    def __init__(self, path, cpath, floor=-1e9):
        fns, gls = names(cpath)
        self.vm = vm = VM(path)
        if len(fns) != len(vm.m.scripts):
            raise SystemExit('%d functions in the source, %d scripts' % (len(fns), len(vm.m.scripts)))
        self.fn = {n: vm.m.scripts[i] for i, n in enumerate(fns)}
        self.gi = {n: i for i, n in enumerate(gls)}
        vm.f78, vm.apply, vm.sim, vm.game = self.fn['func_78'], self.fn['gm_ar_apply'], self, self
        self.reg = {}
        for s in vm.m.scripts:
            cmds = s.cmds
            for k, c in enumerate(cmds):
                if c.command == 0x2D and c.parameters[1] == 3 and c.parameters[0] == 4 and k >= 4:
                    v = [cmds[j].parameters[0] if cmds[j].command in (0xA, 0xD) else None for j in range(k - 4, k)]
                    if v[0] == 1:
                        self.reg.setdefault((v[1], v[2]), vm.at.get(v[3]))
        g = vm.g
        g[self.gi['global11']] = self.fn['func_79'].bounds[0]
        g[self.gi['global14']] = self.fn['func_82'].bounds[0]
        g[self.gi['global21']] = self.fn['func_107'].bounds[0]
        for n in ('global51', 'global52', 'global53', 'global54', 'global55'):
            g[self.gi[n]] = NONE
        g[self.gi['global4']] = NONE
        self.sit, self.kin, self.corr, self.cliff = 0, 0, 0, 0
        self.accel, self.maxf, self.vy, self.vx, self.grav_on = -GRAV, MAXF, 0.0, 0.0, True
        self.x, self.y, self.floor, self.lr = 0.0, 0.0, floor, 1.0
        self.motion, self.mframe, self.rate = None, 0.0, 1.0
        self.flags, self.groups_off, self.ints, self.floats = set(), set(), {}, {}
        self.requests, self.redirect, self.loop, self.exec_fn, self.first = [], None, None, None, False
        self.stick, self.held, self.pressed, self.cmd0, self.buttons, self.flick = (0.0, 0.0), set(), set(), 0, 0, 0xFE
        self.tapjump, self.trace, self.calls, self.status_log = 1, [], [], []
        self.full, self.e2x, self.e2_on = False, 0.0, True   # v11: energy 2 and the air friction / cap (see AIR_*)
        self.exe, self.e0x, self.e0_on, self.e3_on = False, 0.0, False, True   # v12: the exe's set-up (RUN_TR)
        self.ints[0x10000002] = 2          # jumps max
        self.ints[0x10000001] = 1          # one used once he's off the ground

    # ----- the game's modules
    def G(self, n):
        return self.vm.g.get(self.gi[n], 0)

    def gset(self, n, v):
        self.vm.g[self.gi[n]] = v

    def sys(self, sid, a):
        self.calls.append((sid, tuple(a)))
        f = i2f
        op = a[0] if a else None
        if sid == 0x17:                                                   # WorkModuleF
            # (0x2000289: the common param's value, 17, which his MSC reads only as func_762's bound; the game's
            # clamp to it is the exe's, lifted for kind 0x49 by v7: the mock has no ground cap)
            v = a[1]
            if v in self.floats:
                return f2i(self.floats[v])
            return f2i({0x3000018: GRAV, 0x3000019: MAXF, 0x1: 1.0, 0x0f000000: self.x, 0x0f000260: self.stick[0],
                        0x30000e1: 1.0, 0x2000289: 17.0, 0x300000b: 2.8, 0x5000016: 1.0,
                        0x2000007: DASH_X, 0x2000031: TILT_X}.get(v, 0.0))
        if sid == 0x16:                                                   # WorkModule
            if op == 0:
                self.floats[a[2]] = f(a[1])
            elif op == 0x6:
                return self.ints.get(a[1], {0x1300005b: 60, 0x1300005c: 60, 0x1300005d: 60, 0x15000001: 40,
                                            0x15000000: 6, 0x12000027: 3, 0x1300000c: JS_FRAMES}.get(a[1], 0))
            elif op == 0x7:
                self.ints[a[2]] = a[1]
            elif op == 0x9:
                self.ints[a[1]] = self.ints.get(a[1], 0) + 1
            elif op == 0xA:
                self.ints[a[1]] = self.ints.get(a[1], 0) - 1
            elif op in (0x10, 0x2712):
                return int(a[1] in self.flags)
            elif op in (0x11, 0x2710) or op == 0x13:
                self.flags.add(a[-1])
            elif op in (0x12, 0x2711, 0x14):
                self.flags.discard(a[-1])
            elif op == 0x15:
                return int(a[1] not in self.groups_off)
            elif op in (0x16, 0x19):
                self.groups_off.discard(a[1])
            elif op in (0x17, 0x1b):
                self.groups_off.add(a[1])
            return 0
        if sid == 0x18:                                                   # StatusModule
            if op == 0x1:
                return self.sit
            if op == 0x2:
                self.sit = a[1]
            elif op == 0x3:
                self.requests.append(a[1])
            elif op == 0x5:
                self.pre = tuple(a)
            elif op == 0x6:
                return int(self.first)
            elif op == 0x2711:
                self.redirect = a[1]
            elif op == 0x7:
                return self.redirect or 0
            elif op == 0xC:
                self.requests = []
            return 0
        if sid == 0x10:                                                   # KineticModule
            if op == 0:
                self.kinetic(a[1])
            elif op == 0xB and a[1] == 1:
                self.grav_on = True
            elif op == 0xC and a[1] == 1:
                self.grav_on = False
            elif op == 0xE and a[1] == 1:
                self.accel, self.maxf = -GRAV, MAXF
            elif op == 0xF and a[1] == 1:
                self.accel = f(a[2])
            elif op == 0x15 and a[1] == 1:
                self.maxf = f(a[2])
            elif op == 0x11 and a[1] == 1:
                self.vy = f(a[2])
            elif op == 0x11 and a[1] == 3:
                self.vx = f(a[2])
            elif op == 0x11 and a[1] == 2:
                self.e2x = f(a[2])
            elif op == 0xB and a[1] == 2:
                self.e2_on = True
            elif op == 0xC and a[1] == 2:
                self.e2_on = False
            elif op in (0xB, 0xC) and a[1] in (0, 3):
                setattr(self, 'e%d_on' % a[1], op == 0xB)
            elif op == 0x11 and a[1] == 0:
                self.e0x = f(a[2])
            elif op == 0x18:
                return self.kin
            elif op == 0x4:
                return int(self.grav_on)
            return 0
        if sid == 0x11:                                                   # KineticModuleF
            return f2i({(0, 1): self.sumx(), (1, 1): self.vy,
                        (0xA, 3): self.vx, (0xA, 2): self.e2x or 0.0, (0xA, 0): self.e0x}.get(tuple(a[:2]), 0.0))
        if sid == 0x12:                                                   # MotionModule
            if op == 0x1 or op == 0x26:
                self.motion, self.mframe, self.rate = a[1], f(a[2]), (f(a[3]) if op == 0x1 else 1.0)
            elif op in (0x3, 0x25):
                self.motion = a[1]
            elif op == 0x7:
                return self.motion or 0
            elif op == 0x2712:
                return int(self.motion not in LOOPED and self.mframe >= LEN.get(self.motion, DFLT_LEN) - 1)
            elif op == 0:
                return LEN.get(a[1], DFLT_LEN)
            elif op == 0x4:
                self.rate = f(a[1])
            return 0
        if sid == 0x13:                                                   # MotionModuleF
            if op == 0x1:
                return f2i(self.mframe)
            if op == 0xA:
                return f2i(self.rate)
            if op == 0:
                return f2i(float(LEN.get(a[1], DFLT_LEN)))
            return f2i(0.0)
        if sid == 0x26:                                                   # ComboModule: the first hit of a combo
            return 1 if op == 0 else 0
        if sid == 0x23 and op == 0x2713:                                  # CancelModule: the window open
            return int(self.mframe >= CANCEL.get(self.motion, DFLT_CANCEL))
        if sid == 0x15:                                                   # PostureModuleF
            return f2i(self.lr if op == 0 else 0.0)
        if sid == 0x14 and op == 0x2710:                                  # PostureModule: turn round
            self.lr = -self.lr
            return 0
        if sid == 0xE:                                                    # ControlModule
            if op == 0x2712:
                return int(a[1] in self.held)
            if op == 0x2710:
                return int(a[1] in self.pressed)
            if op == 0x271C:
                return self.tapjump
            if op == 0x9:
                return self.buttons
            if op == 0xA:
                return self.cmd0 if a[1] == 0 else 0
            if op == 0x3:
                return self.flick
            return 0
        if sid == 0xF:                                                    # ControlModuleF
            return f2i(self.stick[op] if op in (0, 1) else 0.0)
        if sid == 0x1A and op == 0x2710:                                  # GroundModule: correction
            self.corr = a[1]
            return 0
        return 0

    def sumx(self):
        if self.exe:
            return ((self.e0x if self.e0_on else 0.0) + ((self.e2x or 0.0) if self.e2_on else 0.0)
                    + (self.vx if self.e3_on else 0.0))
        return self.vx + ((self.e2x or 0.0) if self.e2_on and self.full else 0.0)

    def kinetic(self, t):
        if self.exe:                                     # v12: the exe's set-up (see RUN_TR)
            sx = self.sumx()
            self.kin = t
            self.e0_on = self.e2_on = self.e3_on = False
            self.accel, self.maxf = -GRAV, MAXF
            self.grav_on = t not in GROUND_KINETICS
            if t == 0x6:
                self.vx, self.e3_on = sx, True
            elif t in (0xE, 0xF):
                self.e0x, self.e0_on = 0.0, True
            else:                                        # FALL 0x13, the jump 0x1, the others: energy 2
                self.e2x, self.e2_on = sx, True
                if t == 0x13:
                    self.e0x, self.e0_on = 0.0, True
            if t == 0x1:
                self.vy = FULL if 'jump' in self.held else SHORT
            return
        if t == self.kin:
            return
        self.kin = t
        self.e2_on = True
        self.accel, self.maxf = -GRAV, MAXF
        self.grav_on = t not in GROUND_KINETICS
        if t == 0x1:                                     # the jump kinetic (exe): the ground jump's take-off
            self.vy = FULL if 'jump' in self.held else SHORT

    # ----- the status flow
    def shift(self, new):
        vm = self.vm
        old = self.G('global4')
        end = self.reg.get((2, old))
        if end is not None:
            self.gset('global6', new)
            vm.call(end)
        self.gset('global5', old)
        self.gset('global4', new)
        vm.call(self.fn['gm_ar_shift'])
        self.gset('global9', f2i(0.0))
        self.gset('global10', f2i(0.0))
        self.gset('global16', 0)
        self.loop, self.first, self.redirect, self.pre = None, True, None, None
        pre = self.reg.get((0, new))
        r = vm.call(pre) if pre is not None else 0
        if r and self.redirect is not None:
            new = self.redirect
            self.gset('global4', new)
            pre = self.reg.get((0, new))
            self.pre = None
            if pre is not None:
                vm.call(pre)
        if self.pre:
            sit, kin, corr, cliff = self.pre[1:5]
            if sit != NONE:
                self.sit = sit
            if kin != 0x32:
                self.kinetic(kin)
            self.corr, self.cliff = corr, cliff
        self.status_log.append(new)
        main = self.reg.get((1, new))
        if main is not None:
            vm.call(main)
        init = self.reg.get((3, new))
        self.gset('global2', init.bounds[0] if init is not None else 0)
        self.exec_fn = self.reg.get((4, new))

    def step(self, stick=None, cmd=0, buttons=0, held=None, pressed=(), flick=0xFE):
        if stick is not None:
            self.stick = stick
        if held is not None:
            self.held = set(held)
        self.cmd0, self.buttons, self.pressed, self.flick = cmd, buttons, set(pressed), flick
        for n, v in (('global24', cmd), ('global38', buttons), ('global31', 0), ('global29', 0), ('global45', 0),
                     ('global48', f2i(self.stick[0])), ('global32', f2i(self.stick[1])), ('global47', flick)):
            self.gset(n, v)
        self.gset('global19', self.G('global18'))
        self.vm.steps = 0           # the runaway guard per frame (v28.4: long runs, e.g. the dash test's 1700 frames,
        #                             passed the 2,000,000 counted over the whole run as the code grew)
        self.vm.call(self.fn['func_11'])
        if self.loop is not None:
            self.vm.call(self.loop)
        if self.exec_fn is not None:
            self.vm.call(self.exec_fn)
        self.first = False
        if self.sit == 0:
            self.vy = 0.0
        elif self.grav_on:
            if 0x21000001 in self.flags:
                self.vy = -3.52
            else:
                self.vy += self.accel
                if self.vy < -self.maxf:
                    self.vy = -self.maxf
        if self.exe:                                     # energy 0's update: the motion's TransN this frame
            self.e0x = RUN_TR * self.rate * self.lr if self.motion == 0x12 else 0.0
        tx = self.sumx()
        self.x += tx
        if self.exe and self.sit == 2:
            if self.e2_on:                               # energy 2, the air control (see RUN_TR)
                sx, v = self.stick[0], self.e2x or 0.0
                cap = 0x20000044 not in self.flags
                if abs(sx) > 0.2:
                    tgt, acc = sx * AIR_STABLE, AIR_ACC_ADD + AIR_ACC_MUL * abs(sx)
                    d = 1.0 if sx > 0 else -1.0
                    if v * d < abs(tgt):
                        v = min(v * d + acc, abs(tgt)) * d
                    elif cap:
                        v = AIR_STABLE * d if abs(v) > AIR_STABLE else v
                    else:
                        v = (abs(v) - AIR_BRAKE) * d
                else:
                    v = max(0.0, abs(v) - AIR_BRAKE) * (1 if v >= 0 else -1)
                    if cap and abs(v) > AIR_STABLE:
                        v = AIR_STABLE * (1 if v > 0 else -1)
                self.e2x = v
        elif self.full and self.sit == 2:
            if self.e2_on:
                sx = self.stick[0]
                if abs(sx) > 0.2:
                    tgt, acc = sx * AIR_STABLE, AIR_ACC_ADD + AIR_ACC_MUL * abs(sx)
                    self.e2x = min(self.e2x + acc, tgt) if self.e2x < tgt else max(self.e2x - acc, tgt)
                else:
                    self.e2x = max(0.0, abs(self.e2x) - AIR_BRAKE) * (1 if self.e2x >= 0 else -1)
            self.vx = max(0.0, abs(self.vx) - AIR_BRAKE) * (1 if self.vx >= 0 else -1)
            if 0x20000044 not in self.flags and abs(self.vx) > AIR_STABLE:
                self.vx = AIR_STABLE * (1 if self.vx > 0 else -1)
        self.y += self.vy
        if self.sit == 2 and self.y <= self.floor:
            self.y, self.vy, self.sit = self.floor, 0.0, 0
        mf = self.mframe                                  # the frame the status code saw (v21: R)
        self.mframe += self.rate
        if self.motion in LOOPED and self.mframe >= LEN[self.motion]:
            self.mframe -= LEN[self.motion]
        rec = dict(st=self.G('global4'), mf=mf, vy=self.vy, vx=self.vx, tx=tx, e2=(self.e2x or 0.0) if self.e2_on else 0.0,
                   e0=self.e0x if self.e0_on else 0.0, e3=self.vx if self.e3_on else 0.0,
                   y=self.y, x=self.x, t=self.G('gm_ar_t'),
                   on=self.G('gm_ar_on'), mot=self.motion, sit=self.sit, acc=self.accel)
        self.trace.append(rec)
        if self.requests:
            r, self.requests = self.requests[-1], []
            self.shift(r)
        return rec

    def run_off(self, stick=(1.0, 0.0), from_status=0x4):
        """Run on the ground, then the ground goes (off an edge or a platform's end)"""
        self.shift(from_status)
        self.kinetic(0xE)
        self.motion, self.mframe = 0x12, 11.0
        self.step(stick=stick)
        self.sit = 2
        self.step(stick=stick)          # Run's loop: global18 == 2 -> gm_ar_leave, Fall requested


def gpy(t):
    """gm_ar_g(): the ramp's gravity at frame t"""
    k = t - 20
    if k <= 0:
        return 0.004
    return GRAV if k >= 120 else 0.004 + (GRAV - 0.004) * k / 120.0


def frames(sim, n, **kw):
    return [sim.step(**kw) for _ in range(n)]


def fresh(c, floor=-1e9, **kw):
    s = Sim(MSC, c, floor=floor)
    s.run_off(**kw)
    return s


def vys(tr):
    return [round(r['vy'], 6) for r in tr]


def air_params(fp):
    """v24: the air X energies' params from the file (kind 0x49)"""
    global AIR_ACC_ADD, AIR_ACC_MUL, AIR_STABLE, AIR_BRAKE
    import fighter_param as FPM
    e = FPM.ParamFile(fp).entry(0x49)
    AIR_ACC_ADD, AIR_ACC_MUL, AIR_STABLE, AIR_BRAKE = (round(e[i].v, 6) for i in (21, 20, 22, 23))
    print('     (--param %s: kind 0x49 air_accel_x_add %g, air_accel_x_mul %g, air_speed_x_stable %g, air_brake_x %g; '
          'jump_speed_x_max %g, jump_aerial_speed_x_mul %g)' % (os.path.basename(fp), AIR_ACC_ADD, AIR_ACC_MUL, AIR_STABLE,
                                                              AIR_BRAKE, round(e[15].v, 6), round(e[16].v, 6)))


def main():
    global MSC
    argv = sys.argv[1:]
    fp = None
    if '--param' in argv:
        k = argv.index('--param')
        fp = argv[k + 1]
        argv = argv[:k] + argv[k + 2:]
    pac = None
    if '--pac' in argv:
        k = argv.index('--pac')
        pac = argv[k + 1]
        argv = argv[:k] + argv[k + 2:]
    if len(argv) not in (1, 2):
        sys.exit(__doc__)
    MSC = argv[0]
    c = argv[1] if len(argv) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    FWD = (1.0, 0.0)
    if fp:
        air_params(fp)
    N = 150

    # ---- A: uninterrupted air run
    s = fresh(c)
    check('A: Run off the ground with the stick forward -> Fall in the air run',
          s.G('global4') == 0xE and s.G('gm_ar_on') == 1)
    check('A: Fall plays the Run motion (0x12) from the Run frame', s.motion == 0x12, 'motion 0x%x' % (s.motion or 0))
    base = frames(s, N, stick=FWD)
    check('A: stays in the air run (Fall, on) for %d frames' % N, all(r['st'] == 0xE and r['on'] for r in base))
    v0 = base[0]['vx']
    check('A: X speed (v6): the speed he ran off with (%.2f), then %.2f more every Fall frame, no cap' % (v0, ACC),
          all(abs(r['vx'] - (v0 + ACC * i)) < 1e-4 for i, r in enumerate(base)),
          '%.3f, %.3f, ... %.3f' % (base[0]['vx'], base[1]['vx'], base[-1]['vx']))
    fall = [-r['vy'] for r in base]
    tmax = next((i for i, v in enumerate(fall) if v >= MAXF - 1e-6), None)
    print('     fall speed per frame (frame: speed), first 120 frames:')
    for i in range(0, 120, 10):
        print('       ' + '  '.join('%3d:%.3f' % (j + 1, fall[j]) for j in range(i, i + 10)))
    print('     max fall %.1f reached at frame %s' % (MAXF, tmax + 1 if tmax is not None else 'never'))
    y0, x0 = 0.0, 0.0
    d10 = next(r['x'] for r in base if r['y'] <= -10)
    d30 = next(r['x'] for r in base if r['y'] <= -30)
    print('     horizontal distance before falling 10 units: %.1f, 30 units: %.1f' % (d10, d30))
    check('A: barely sinks the first 20 frames (fall speed <= 0.1)', max(fall[:20]) <= 0.1, '%.3f' % max(fall[:20]))
    check('A: reaches max fall between frames 60 and 110', tmax is not None and 60 <= tmax + 1 <= 110)

    # ---- B: let go / pull back -> Fall with its speeds, own gravity, Fall motion
    for name, st in (('let go', (0.0, 0.0)), ('pulled back', (-1.0, 0.0))):
        s = fresh(c)
        frames(s, 40, stick=FWD)
        tr = frames(s, GRACE + 2, stick=st)
        ended = next((i for i, r in enumerate(tr) if not r['on']), None)
        check('B: %s -> plain Fall at the end of the grace (v13: its %dth frame), own gravity, Fall motion' % (
              name, GRACE), ended == GRACE - 1 and tr[-1]['st'] == 0xE and abs(s.accel + GRAV) < 1e-6
              and s.motion == 0x24, 'ended at frame %s, accel %.3f, motion 0x%x' % (
                  ended + 1 if ended is not None else None, s.accel, s.motion or 0))
    s = fresh(c)
    frames(s, 40, stick=FWD)
    tr = frames(s, GRACE - 1, stick=(0.0, 0.0)) + frames(s, 3, stick=FWD)
    check('B: a flick back to neutral (%d frames) keeps the air run' % (GRACE - 1), all(r['on'] for r in tr))

    # ---- not from Dash / Run (a drop through a platform: Squat's pass, a walk-off is Walk): no air run
    s = Sim(MSC, c)
    s.shift(0x1)
    s.sit = 2
    s.shift(0xE)
    frames(s, 3, stick=FWD)
    check('Fall entered from another status (a platform drop, a walk-off): no air run', s.G('gm_ar_on') == 0)
    s = Sim(MSC, c)
    s.run_off(stick=(0.2, 0.0))
    check('Run off with the stick not forward: plain Fall', s.G('gm_ar_on') == 0 and s.G('global4') == 0xE)
    s = Sim(MSC, c)
    s.run_off(from_status=0x3)
    check('Dash off the ground with the stick forward: the air run too', s.G('gm_ar_on') == 1)

    # ---- C: landing
    s = fresh(c, floor=-20.0)
    tr = frames(s, 90, stick=FWD)
    check('C: landing (a platform or the stage) with the stick forward -> Run', 0x4 in s.status_log[-3:] and
          s.G('gm_ar_on') == 0, str([hex(v) for v in s.status_log[-4:]]))
    s = fresh(c, floor=-20.0)
    frames(s, 50, stick=FWD)
    frames(s, 20, stick=(0.0, -0.4))
    check('C: stick slightly down: stays on (no pass-through in the MSC; GroundModule is the exe\'s)',
          s.trace[-1]['sit'] == 0 or s.G('gm_ar_on') == 1)
    s = fresh(c, floor=-20.0)
    frames(s, 30, stick=FWD)
    frames(s, 4, stick=(0.0, 0.0))
    frames(s, 60, stick=(0.0, 0.0))
    check('C: landing without the stick (air run ended) -> the normal landing (0x16 / 0x17)',
          any(v in (0x16, 0x17) for v in s.status_log), str([hex(v) for v in s.status_log[-3:]]))

    # ---- D: the input table, from the air run (frame 30)
    table = [
        ('A, stick up', dict(buttons=1, stick=(0.0, 0.8)), 0x29),
        ('A, stick down', dict(buttons=1, stick=(0.0, -0.8)), 0x2A),
        ('A, stick down flicked', dict(buttons=1, stick=(0.0, -0.8), flick=1), 0x2E),
        ('A, stick fully forward', dict(buttons=1, stick=(1.0, 0.0)), 0x27),
        ('A, stick half forward', dict(buttons=1, stick=(0.5, 0.0)), 0x28),
        ('A, stick neutral (in the release frames)', dict(buttons=1, stick=(0.0, 0.0)), 0x34),
        ('smash forward (flick + A / C-stick smash)', dict(cmd=0x10, buttons=1, stick=(1.0, 0.0)), 0x2B),
        ('smash up', dict(cmd=0x20, buttons=1, stick=(0.0, 1.0)), 0x31),
        ('smash down', dict(cmd=0x40, buttons=1, stick=(0.0, -1.0)), 0x2E),
        ('C-stick tilt setting: forward', dict(cmd=0x2, stick=(1.0, 0.0)), 0x28),
        ('C-stick tilt setting: up', dict(cmd=0x4, stick=(1.0, 0.0)), 0x29),
        ('C-stick tilt setting: down', dict(cmd=0x8, stick=(1.0, 0.0)), 0x2A),
        ('B neutral', dict(cmd=0x1000, stick=(1.0, 0.0)), 0x157),
        ('B side', dict(cmd=0x2000, stick=(1.0, 0.0)), 0x15E),
        ('B down', dict(cmd=0x8000, stick=(1.0, 0.0)), 0x155),
        ('B up', dict(cmd=0x4000, stick=(1.0, 0.0)), 0x162),
        ('jump button', dict(cmd=0x200000, stick=(1.0, 0.0), held=('jump',)), 0xA),
        ('tap jump (stick up flick)', dict(cmd=0x100000, stick=(1.0, 0.0)), 0xA),
        ('shield', dict(cmd=0x400000, stick=(1.0, 0.0)), 0x22),
    ]
    for name, inp, want in table:
        s = fresh(c)
        frames(s, 30, stick=FWD)
        s.step(**inp)
        s.step(stick=FWD, held=inp.get('held'))
        got = s.status_log[-2:]
        check('D: %-42s -> 0x%x' % (name, want), want in got, 'got %s' % [hex(v) for v in got])

    # ---- E: moves keep the ramp; return to the air run keeps the counter; landing mid-move
    def same_curve(label, inp, hold=None, hold_frames=0, then=FWD, total=80, cmp_from=None):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        tr = [s.step(**inp)]
        for k in range(hold_frames):
            tr.append(s.step(stick=then, held=hold))
        tr += frames(s, total, stick=then, held=())
        ref = base[30:30 + len(tr)]
        n = next((i for i, r in enumerate(tr) if r['st'] == 0xE and r['mot'] == 0x12 and i > 0), None)
        mid = [r for r in tr[:n]] if n else tr
        mismatch = [i for i, (a, b) in enumerate(zip(vys(tr), vys(ref))) if abs(a - b) > 1e-5]
        return s, tr, n, mismatch, mid

    moves = [('forward tilt', dict(buttons=1, stick=(0.5, 0.0))), ('up tilt', dict(buttons=1, stick=(0.0, 0.8))),
             ('down tilt', dict(buttons=1, stick=(0.0, -0.8))), ('dash attack', dict(buttons=1, stick=(1.0, 0.0)))]
    for name, inp in moves:
        s, tr, n, mm, mid = same_curve(name, inp)
        check('E: %s: same vertical speed every frame as the uninterrupted air run (through the move and back)' % name,
              not mm, 'first difference at +%s' % (mm[:1]))
        # (tr[0] is the press frame, still Fall: the run's speed then; the move holds the run's next one, v11's order:
        # this frame's speed set, then the build-up added)
        check('E: %s: back into the air run (counter kept; X during the move: the speed it started with, v6)' % name,
              n is not None and tr[n]['t'] == base[30 + n]['t'] and all(abs(r['vx'] - mid[1]['vx']) < 1e-5 for r in mid[1:])
              and abs(mid[0]['vx'] - base[30]['vx']) < 1e-5 and abs(mid[1]['vx'] - base[31]['vx']) < 1e-5
              and abs(tr[n + 1]['vx'] - tr[n]['vx'] - ACC) < 1e-5,
              'back at +%s, t %s / %s' % (n, tr[n]['t'] if n else '-', base[30 + n]['t'] if n else '-'))
        check('E: %s: played in the air (situation 2, FALL kinetics, air correction)' % name,
              all(r['sit'] == 2 for r in mid))
    for name, cmd, start, hold_st in (('forward smash', 0x10, 0x2B, 0x2C), ('up smash', 0x20, 0x31, 0x32),
                                      ('down smash', 0x40, 0x2E, 0x2F)):
        for charge in (0, 25):
            s = fresh(c)
            frames(s, 30, stick=FWD)
            tr = [s.step(cmd=cmd, buttons=1, stick=FWD, held=(0,))]
            k = 0
            while k < 120:
                k += 1
                if s.G('global4') == start and s.mframe >= 8:
                    s.flags.add(0x2100001B)                         # the ACMD's charge flag
                held = (0,) if (s.G('global4') in (start, hold_st) and k <= (charge + 9 if charge else 5)) else ()
                tr.append(s.step(stick=FWD, held=held))
                if s.G('global4') == 0xE:
                    break
            tr += frames(s, 10, stick=FWD)
            ref = base[30:30 + len(tr)]
            mm = [i for i, (a, b) in enumerate(zip(vys(tr), vys(ref))) if abs(a - b) > 1e-5]
            sts = sorted(set(r['st'] for r in tr))
            check('E: %s%s: same vertical speed as the air run (statuses %s)' % (
                name, ' charged %d frames' % charge if charge else '', ','.join('0x%x' % v for v in sts)),
                not mm and (hold_st in sts) == bool(charge), 'first difference at +%s' % mm[:1])
            check('E: %s%s: back into the air run with the counter' % (name, ' (charged)' if charge else ''),
                  tr[-1]['on'] and tr[-1]['t'] == base[30 + len(tr) - 1]['t'] and tr[-1]['mot'] == 0x12)

    # landing mid-move: the move goes on on the ground
    for name, inp, st, kin, corr in (('forward tilt', dict(buttons=1, stick=(0.5, 0.0)), 0x28, 0xF, 2),
                                     ('down tilt', dict(buttons=1, stick=(0.0, -0.8)), 0x2A, 0xF, 9),
                                     ('up smash', dict(cmd=0x20, buttons=1, stick=FWD), 0x31, 0x6, 2),
                                     ('dash attack', dict(buttons=1, stick=FWD), 0x27, 0xF, 2)):
        s = fresh(c, floor=-1.3)
        frames(s, 20, stick=FWD)
        s.step(**inp)
        tr = frames(s, 12, stick=FWD)
        landed = next((i for i, r in enumerate(tr) if r['sit'] == 0), None)
        after = tr[landed + 2:] if landed is not None else []
        check('E: landing mid-%s: the move goes on on the ground (status kept, kinetic 0x%x, correction %d)' % (
            name, kin, corr), landed is not None and all(r['st'] == st for r in after) and s.kin == kin and
            s.corr == corr and s.G('gm_ar_on') == 0, 'landed +%s, kin 0x%x corr %d' % (landed, s.kin, s.corr))
        s.flags.add(0x2100001B)                             # (the smash's start: on into the attack, no charge)
        frames(s, 60, stick=FWD)
        k = len(s.status_log) - 1 - s.status_log[::-1].index(st)
        nxt = s.status_log[k + 1:k + 2]
        check('E: landing mid-%s: then its own end on the ground (no Fall)' % name, nxt and nxt[0] != 0xE and
              s.sit == 0, 'then %s' % [hex(v) for v in nxt])

    # ---- F: specials
    # (v23: the down special in the air is the slam, its own movement, out of the air run's family: GigaMac v23;
    # before, Slip Counter kept the air run's vertical speed. Its own checks: tools/gigamac_dspecial_msc_test.py)
    s = fresh(c)
    frames(s, 30, stick=FWD)
    tr = [s.step(cmd=0x8000, stick=FWD)] + frames(s, 10, stick=FWD)
    check('F: down special (v23: the air slam, SpecialAirLw 0x28d): its own status 0x155 and movement, the air run off',
          s.G('global4') == 0x155 and all(r['mot'] == 0x28D for r in tr[1:]) and s.G('gm_ar_on') == 0,
          'st 0x%x motions %s' % (s.G('global4'), sorted(set('0x%x' % (r['mot'] or 0) for r in tr))))
    # neutral uncharged: released at frame 8
    for name, rel in (('uncharged', 8), ('charged', None)):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        tr = [s.step(cmd=0x1000, stick=FWD)]
        for k in range(110):
            pr = (1,) if rel is not None and k == rel else ()
            tr.append(s.step(stick=FWD, pressed=pr))
            if s.G('global4') == 0xE and s.motion == 0x12:
                break
        tr += frames(s, 5, stick=FWD)
        sts = [r['st'] for r in tr]
        ref = base[30:30 + len(tr)]
        own = [i for i, r in enumerate(tr) if r['st'] == 0x158]
        if own:   # after the lunge (its own movement), the ramp at the counter's frame
            mm = [i for i, (a, b) in enumerate(zip(vys(tr), vys(ref))) if abs(a - b) > 1e-5 and i < own[0]]
            mm += [i for i, r in enumerate(tr) if i > own[-1] and r['sit'] == 2 and abs(r['acc'] + gpy(r['t'])) > 1e-5]
        else:
            mm = [i for i, (a, b) in enumerate(zip(vys(tr), vys(ref))) if abs(a - b) > 1e-5]
        mots = sorted(set(r['mot'] for r in tr if r['mot'] is not None))
        check('F: neutral special %s (statuses %s, motions %s): same vertical speed%s, back into the air run' % (
            name, ','.join('0x%x' % v for v in sorted(set(sts))), ','.join('0x%x' % v for v in mots),
            '' if not own else ' (the full-charge lunge 0x158: its own movement, %d frames)' % len(own)),
            not mm and tr[-1]['on'] and tr[-1]['mot'] == 0x12 and 0x241 not in mots and 0x22D in mots,
            'diff at %s' % mm[:3])
        if own:
            print('     full lunge (0x158): the counter keeps counting: t %d -> %d over its %d frames' % (
                tr[own[0]]['t'], tr[own[-1]]['t'], len(own)))
    s = fresh(c)
    frames(s, 30, stick=FWD)
    tr = [s.step(cmd=0x2000, stick=FWD)] + frames(s, 40, stick=FWD)
    check('F: side special (Jolting Haymaker): ground motion 0x25d, its own movement (no X / ramp from the air run), '
          'the counter counting', any(r['mot'] == 0x25D for r in tr) and all(r['on'] for r in tr[:20]),
          str(sorted(set('0x%x' % r['st'] for r in tr))))
    s = fresh(c)
    frames(s, 30, stick=FWD)
    s.step(cmd=0x4000, stick=FWD)
    check('F: up special (v27: the leaping grab, tools/gigamac_uspecial_msc_test.py): 0x162, the air run off, its air '
          'squat (motion 0x279 from frame 6, gravity 0.04)',
          s.G('global4') == 0x162 and s.G('gm_ar_on') == 0 and abs(s.accel + 0.04) < 1e-6 and s.motion == 0x279,
          'st 0x%x motion 0x%x' % (s.G('global4'), s.motion or 0))
    tr = frames(s, 80, stick=FWD)
    check('F: up special (v27) ends in Fall, no special fall (0x10)', 0x10 not in s.status_log and 0xe in
          s.status_log[s.status_log.index(0x162):], str([hex(v) for v in s.status_log]))
    # v28.3 (the user: "make the shockwave only happen after he does the punch in midair"): a landing before the slam's
    # punch (move frame 20, gigamac.c gm_dl_start) is LandingFallSpecial (0x19, gm_dl_early_lag 40), no shockwave; from
    # the punch on, the slam's landing (SpecialLwHit 0x289) as v23 - v28.2
    s = fresh(c, floor=-1.3)
    frames(s, 20, stick=FWD)
    s.step(cmd=0x8000, stick=FWD)
    tr = frames(s, 30, stick=FWD)
    check('F: v28.3 landing mid down special before its punch (1.3 under him): LandingFallSpecial (0x19), not the slam\'s '
          'landing (no SpecialLwHit 0x289)',
          s.G('global4') == 0x19 and s.sit == 0 and 0x289 not in [r['mot'] for r in tr] and s.G('gm_ar_on') == 0,
          'st 0x%x sit %d motion 0x%x' % (s.G('global4'), s.sit, s.motion or 0))
    DEEP = 40.0
    s = fresh(c, floor=-DEEP)
    frames(s, 20, stick=FWD)
    s.step(cmd=0x8000, stick=FWD)
    tr = frames(s, 60, stick=FWD)
    check('F: landing mid down special after its punch (%g under him): the slam\'s landing on the ground (v23: '
          'SpecialLwHit 0x289, its own code)' % DEEP,
          0x289 in [r['mot'] for r in tr] and 0x19 not in [r["st"] for r in tr],
          'motions %s' % sorted(set('0x%x' % r['mot'] for r in tr if r['mot'] is not None)))

    # ---- G: ground jump
    for name, held, want in (('full hop', ('jump',), FULL), ('short hop', (), SHORT)):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        tr = [s.step(cmd=0x200000, stick=FWD, held=held)]
        tr += frames(s, JS_FRAMES + 5, stick=FWD, held=held)
        sq = [i for i, r in enumerate(tr) if r['st'] == 0xA]
        ref = base[30:30 + len(tr)]
        up = next(i for i, r in enumerate(tr) if r['vy'] > 0)                  # the take-off frame
        sq = [i for i in sq if i < up]
        mm = [i for i in sq if abs(tr[i]['vy'] - ref[i]['vy']) > 1e-5]
        j = next((i for i, r in enumerate(tr) if r['st'] == 0xB), None)
        check('G: %s: JumpSquat in the air (%d frames) with the ramp\'s vertical speed' % (name, len(sq)),
              sq and not mm and all(tr[i]['sit'] == 2 for i in sq))
        took = any(abs(r['vy'] - (want - GRAV)) < 1e-5 for r in tr)
        check('G: %s: the ground jump\'s take-off (the jump kinetic, mock %.1f) -> Jump, the air run over, jump '
              'count 1 (his double jump left)' % (name, want), j is not None and took and s.G('gm_ar_on') == 0 and
              s.ints.get(0x10000001) == 1, 'Jump at +%s, count %s' % (j, s.ints.get(0x10000001)))
        s.step(cmd=0x200000, stick=FWD)
        check('G: %s: the next jump is his double jump (0xc / 0xd), not a second ground jump' % name,
              s.G('global4') in (0xC, 0xD), 'st 0x%x' % s.G('global4'))

    # ---- H: air dodge: his normal one; chained; back into the air run continuous
    s = fresh(c)
    frames(s, 30, stick=FWD)
    tr = [s.step(cmd=0x400000, stick=FWD)] + frames(s, 45, stick=FWD)
    vy0, vx0 = tr[0]['vy'], tr[0]['vx']            # the speeds the dodge starts from
    dodge = [r for r in tr if r['st'] == 0x22]
    r2 = Sim(MSC, c)
    r2.shift(0x2)
    r2.sit, r2.vy, r2.vx = 2, vy0 + GRAV, vx0     # plain Fall: its input frame (own gravity) leaves vy0
    r2.shift(0xE)
    r2.calls = []
    ref = [r2.step(cmd=0x400000, stick=FWD)] + frames(r2, 45, stick=FWD)
    rdodge = [r for r in ref if r['st'] == 0x22]
    check('H: the dodge from the air run: the same vertical speed every frame as one from plain Fall (own gravity)',
          vys(dodge) == vys(rdodge) and dodge and abs(dodge[0]['acc'] + GRAV) < 1e-6,
          '%d / %d frames' % (len(dodge), len(rdodge)))
    s2 = fresh(c)
    frames(s2, 30, stick=FWD)
    s2.step(cmd=0x400000, stick=FWD)
    s2.calls = []
    frames(s2, 33, stick=FWD)
    a1 = [cl for cl in s2.calls if cl[0] in (0x2D, 0x29, 0x24)]
    r3 = Sim(MSC, c)
    r3.shift(0x2)
    r3.sit, r3.vy, r3.vx = 2, vy0, vx0
    r3.shift(0xE)
    r3.step(cmd=0x400000, stick=FWD)
    r3.calls = []
    frames(r3, 33, stick=FWD)
    a2 = [cl for cl in r3.calls if cl[0] in (0x2D, 0x29, 0x24)]
    check('H: the dodge\'s intangibility / hurtbox / damage calls are the same as a dodge from plain Fall '
          '(its motion 0x4e\'s ACMD gives the frames)', a1 == a2, '%d / %d calls' % (len(a1), len(a2)))
    back = next((i for i, r in enumerate(tr) if r['st'] == 0xE and r['mot'] == 0x12 and i > 2), None)
    if back is not None:
        jump = abs(tr[back]['vy'] - tr[back - 1]['vy'])
        check('H: back into the air run after it, continuous (fall speed step %.4f, the ramp at t %d: %.4f)' % (
            jump, tr[back]['t'], -tr[back]['acc']), jump <= -tr[back]['acc'] + 1e-6 and tr[back]['on'])
    else:
        check('H: back into the air run after it', False)
    # chained dodges
    s = fresh(c)
    frames(s, 20, stick=FWD)
    n_dodges, ok = 0, True
    for k in range(3):
        s.step(cmd=0x400000, stick=FWD)
        n_dodges += s.G('global4') == 0x22
        tr = frames(s, 36, stick=FWD)
        ok = ok and tr[-1]['on'] and tr[-1]['mot'] == 0x12
    check('H: three dodges chained from the air run: each a normal EscapeAir (no limit), each back into the run',
          n_dodges == 3 and ok, '%d dodges' % n_dodges)
    s = fresh(c, floor=-1.5)
    frames(s, 20, stick=FWD)
    s.step(cmd=0x400000, stick=FWD)
    frames(s, 10, stick=FWD)
    check('H: landing mid-dodge: the game\'s own landing (0x16 / 0x17), the air run off',
          any(v in (0x16, 0x17) for v in s.status_log[-3:]) and s.G('gm_ar_on') == 0,
          str([hex(v) for v in s.status_log[-3:]]))

    # ---- I: interrupts end it / ledge
    s = fresh(c)
    frames(s, 20, stick=FWD)
    s.shift(0x72)                                    # the exe's ledge catch (a status outside the air run)
    check('I: ledge grab (a status outside the air run): the air run off, own gravity',
          s.G('gm_ar_on') == 0 and abs(s.accel + GRAV) < 1e-6)
    s = fresh(c)
    check('I: the air run\'s Fall keeps Fall\'s ledge check (pre cliff kind 4)', s.cliff == 4, str(s.cliff))
    s = fresh(c)
    frames(s, 20, stick=FWD)
    s.flags.add(0x21000001)
    s.step(stick=(1.0, -1.0))
    check('I: a fast fall ends the air run (plain Fall)', s.G('gm_ar_on') == 0)

    grace_checks(c, FWD)
    tilt_checks(c, FWD)
    jumpsquat_checks(c, FWD, fp)
    js_motion_checks(c, FWD, pac)
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


def grace_checks(c, FWD):
    # ---- J (v13): the let-go grace, gm_ar_letgo_grace() frames: the run and all its inputs go on with the stick out of
    # forward; the user: "a slight delay making the dash stop so that it's easier to do jumps and tilts out of the ledge dash"
    NEU = (0.0, 0.0)
    for k in (1, GRACE - 1, GRACE, GRACE + 1):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        tr = frames(s, k - 1, stick=NEU)
        r = s.step(cmd=0x200000, stick=NEU, held=('jump',))
        s.step(stick=NEU, held=('jump',))
        got = s.status_log[-2:]
        want = k <= GRACE
        check('J: jump on let-go frame %d: %s' % (k, 'the air run\'s ground jump (JumpSquat 0xa)' if want else
              'the run is over (ended on frame %d): his double jump, plain Fall\'s' % GRACE),
              (0xA in got) == want and (want or any(v in (0xC, 0xD) for v in got)),
              'got %s, on %s before the press' % ([hex(v) for v in got], tr[-1]['on'] if tr else 1))
    for k in (GRACE - 1, GRACE + 1):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        frames(s, k - 1, stick=NEU)
        s.step(buttons=1, cmd=0x5, stick=(0.0, 0.8), pressed=(0,))    # attack + HI3, as the game's builder sets them
        s.step(stick=NEU)
        got = s.status_log[-2:]
        want = k <= GRACE
        check('J: A + stick up on let-go frame %d: %s' % (k, 'up tilt out of the air run (0x29)' if want else
              'plain Fall\'s aerial (0x34): the run is over'),
              (0x29 in got) == want and (want or 0x34 in got), 'got %s' % [hex(v) for v in got])
    # the run goes on through the grace: X speed still building (+ACC a frame), the Run motion, the slow fall
    s = fresh(c)
    a = frames(s, 30, stick=FWD)
    g = frames(s, GRACE, stick=NEU)
    ref = fresh(c)
    rr = frames(ref, 30 + GRACE, stick=FWD)[30:]
    check('J: through the %d grace frames the air run goes on as with the stick held (X +%.2f a frame, the ramp, the '
          'Run motion), ending on the last' % (GRACE, ACC),
          all(abs(x['vx'] - y['vx']) < 1e-6 and abs(x['vy'] - y['vy']) < 1e-6 for x, y in zip(g[:-1], rr))
          and all(r['on'] and r['mot'] == 0x12 for r in g[:-1]) and not g[-1]['on'],
          'X %s' % ' '.join('%.2f' % r['vx'] for r in g))
    # re-pressing forward within the grace keeps it going, any number of times
    s = fresh(c)
    frames(s, 30, stick=FWD)
    tr = []
    for _ in range(3):
        tr += frames(s, GRACE - 1, stick=NEU) + frames(s, 2, stick=FWD)
    tr += frames(s, 20, stick=FWD)
    check('J: forward again within the grace (%d neutral frames, 3 times) keeps the run going' % (GRACE - 1),
          all(r['on'] and r['st'] == 0xE and r['mot'] == 0x12 for r in tr))
    # the jump's carried momentum (v11 / v12: gm_ar_carry) is the speed at that moment, the same as without letting go
    cv = []
    for st in (NEU, FWD):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        frames(s, GRACE - 2, stick=st)
        s.step(cmd=0x200000, stick=st, held=('jump',))
        for _ in range(JS_FRAMES + 6):
            s.step(stick=st, held=('jump',))
            if s.G('global4') == 0xB:
                break
        cv.append(i2f(s.G('gm_ar_cv')) if s.G('global4') == 0xB else 0.0)
    check('J: a jump on let-go frame %d carries the air run\'s speed at that moment (%.3f; the same frame with the stick '
          'held: %.3f)' % (GRACE - 1, cv[0], cv[1]), abs(cv[0] - cv[1]) < 1e-6 and cv[0] > 0)


class JSim(Sim):
    """the Sim with no item held (ItemModule(0x11): none, so Wait's pre doesn't hand over to an item status)"""
    def sys(self, sid, a):
        if sid == 0x3E and a and a[0] == 0x11:
            return NONE
        return Sim.sys(self, sid, a)


def jump_from(c, st, n_js, stick=(0.0, 0.0), warm=0, n=None):
    """status st on the ground (warm frames before), the jump button on frame 0: the records from frame 0 on (the
    press on the status's first frame: the mock's stick thresholds are 0, so a neutral stick held turns some of them
    to Squat)"""
    s = JSim(MSC, c, floor=0.0)
    s.ints[0x1300000c] = n_js
    s.shift(st)
    s.kinetic(0xE)
    for _ in range(warm):
        s.step(stick=stick)
    return s, [s.step(stick=stick, cmd=0x200000 if i == 0 else 0, held=('jump',)) for i in range(n or n_js + 8)]


def js_count(tr):
    """(the first JumpSquat record, its records on the ground, the record he leaves the ground on, the first Jump)"""
    k = next((i for i, r in enumerate(tr) if r['st'] == 0xA), None)
    air = next((i for i, r in enumerate(tr) if r['sit'] == 2), None)
    j = next((i for i, r in enumerate(tr) if r['st'] == 0xB), None)
    return k, sum(1 for r in tr if r['st'] == 0xA and r['sit'] == 0), air, j


def jumpsquat_checks(c, FWD, fp=None):
    # ---- Q (v17): the jumpsquat: kind 0x49's jump_squat_frame (fighter_param 12) 14 (v3 - v16: 5, Little Mac's /
    # vanilla Giga Mac's). JumpSquat (0xA) is Little Mac's: its motion init (func_584) plays the JumpSquat motion at
    # length / jump_squat_frame (+ 0.001 when under 1), its exec (func_489) takes off (the air, the jump kinetic, flag
    # 0x1e000099) on the frame the motion's next step reaches its end, its main goes on to Jump (0xB) the frame after.
    # Every way into it plays the same status, so the count is the param's whatever he jumps out of.
    if fp:
        import fighter_param as FPM
        pf = FPM.ParamFile(fp)
        row = {k: (pf.entry(k)[12].v, pf.entry(k)[33].v) for k in (0x49, 0x29, 0x3C)}
        check('Q: %s: kind 0x49 (Giga Mac) jump_squat_frame %d (v17: 14; v3 - v16: 5), weight %g (v17: 170; v3 - v16: '
              '140); Little Mac (0x29) %d / %g, littlemacg (0x3C) %d / %g unchanged (5 / 82, 5 / 140)' % (
                  os.path.basename(fp), row[0x49][0], row[0x49][1], row[0x29][0], row[0x29][1], row[0x3C][0],
                  row[0x3C][1]),
              row[0x49] == (JS_FRAMES, 170.0) and row[0x29] == (5, 82.0) and row[0x3C] == (5, 140.0))
    srcs = ((0x0, 'Wait', (0.0, 0.0)), (0x1, 'Walk (its first frame, before the stride lock)', (0.6, 0.0)),
            (0x3, 'Dash', FWD), (0x4, 'Run', FWD), (0x5, 'RunBrake', (0.0, 0.0)), (0x6, 'Turn', (0.0, 0.0)),
            (0x7, 'TurnDash', (0.0, 0.0)), (0x8, 'TurnRun', FWD), (0x11, 'Squat', (0.0, 0.0)),
            (0x12, 'SquatWait', (0.0, 0.0)), (0x1B, 'GuardOn (out of shield)', (0.0, 0.0)),
            (0x1C, 'Guard (out of shield)', (0.0, 0.0)), (0x1E, 'GuardOff (3 frames in)', (0.0, 0.0)))
    for n_js, label in ((JS_FRAMES, 'v17'), (JS_FRAMES_OLD, 'v16\'s 5: the same code counts the param')):
        bad = []
        for st, name, stick in srcs:
            s, tr = jump_from(c, st, n_js, stick=stick, warm=3 if st == 0x1E else 0)
            k, ng, air, j = js_count(tr)
            if not (k == 1 and ng == n_js - 1 and air == n_js and tr[air]['y'] > 0 and tr[air]['st'] == 0xA
                    and j == n_js + 2 and all(r['st'] == 0xA for r in tr[1:n_js + 2])):
                bad.append('%s: JumpSquat from %s, %s on the ground, air at %s, Jump at %s' % (name, k, ng, air, j))
        check('Q: %s: jump_squat_frame %d: from each of %s: the press on frame 0, JumpSquat from frame 1, on the ground '
              'through frame %d, off the ground (the take-off: the air, rising) on frame %d (the press + %d), Jump (0xB) '
              'from frame %d' % (label, n_js, ', '.join(n for _s, n, _t in srcs), n_js - 1, n_js, n_js, n_js + 2),
              not bad, '; '.join(bad))
    # the JumpSquat motion's rate: length / 14 (+ 0.001), the motion's end reached on the take-off frame
    s, tr = jump_from(c, 0x3, JS_FRAMES, stick=FWD)
    r_js = [r for r in tr if r['st'] == 0xA]
    want = LEN[0x18] / float(JS_FRAMES)
    want += 0.001 if want < 1.0 else 0.0
    rates = [i2f(a[3]) for sid, a in s.calls if sid == 0x12 and a and a[0] == 0x1 and a[1] == 0x18]
    check('Q: the JumpSquat motion (0x18, end frame %d) at %d / %d (+ 0.001 under 1) = %.4f (func_584); still on the '
          'ground before the take-off frame' % (LEN[0x18], LEN[0x18], JS_FRAMES, want),
          r_js and r_js[0]['mot'] == 0x18 and len(rates) == 1 and abs(rates[0] - want) < 1e-6 and
          all(abs(tr[i]['y']) < 1e-9 and tr[i]['sit'] == 0 for i in range(1, JS_FRAMES)), str(rates))
    # the air run's (ledge run's) ground jump: his JumpSquat in the air, the same count
    for held, name in ((('jump',), 'full hop'), ((), 'short hop')):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        tr = [s.step(cmd=0x200000, stick=FWD, held=held)] + frames(s, JS_FRAMES + 6, stick=FWD, held=held)
        sq = [i for i, r in enumerate(tr) if r['st'] == 0xA]
        up = next((i for i, r in enumerate(tr) if r['vy'] > 0), None)
        j = next((i for i, r in enumerate(tr) if r['st'] == 0xB), None)
        check('Q: the air run\'s ground jump (%s): JumpSquat in the air from frame 1, the take-off on frame %d (the press '
              '+ %d), Jump from frame %d' % (name, JS_FRAMES, JS_FRAMES, JS_FRAMES + 2),
              sq[:1] == [1] and up == JS_FRAMES and j == JS_FRAMES + 2, 'JumpSquat %s, up %s, Jump %s' % (
                  sq[:1] + sq[-1:], up, j))


def js_omo(pac):
    """(frame count, the deep frame: the first equal to the last on every bone) of the pack's JumpSquat omo"""
    import omo as O
    om = O.Omo(dict(O.pac_read(pac))[JS_OMO])
    last = [n[3][-1] for n in om.nodes]
    deep = next(k for k in range(om.frames) if [n[3][k] for n in om.nodes] == last)
    return om.frames, deep, om


def js_motion_checks(c, FWD, pac=None):
    # ---- R (v21): the JumpSquat motion over the 14-frame squat. The user: "make his jumpsquat animation slower to match
    # his startup". func_584 plays motion 0x18 at its end frame (the omo's frame count - 1) / 14 (+ 0.001 under 1); the
    # omo's pose is shown at the motion frame (min(frame, count - 1)); the deep pose is its first frame equal to its last.
    # v21's omo is 15 frames (end 14: rate 1.0 exactly): 0 -> 13 the crouch (slerped from the vanilla omo's frame 0 to its
    # frame 1), 13 and 14 the deep pose: one omo frame a game frame, the deep pose first on the take-off frame, on every
    # route. (An end of 15 would be rate 15 / 14 > 1, no + 0.001, and float steps that reach 15 a frame late: 15 frames.)
    if pac:
        n_omo, deep, om = js_omo(pac)
    else:
        n_omo, deep, om = 15, 13, None
    if om is not None and n_omo > 3:
        import math

        def ang(a, b):
            return math.degrees(2 * math.acos(min(1.0, abs(sum(x * y for x, y in zip(a, b))))))
        steps = [max(ang(om.sample(n[1], k)[1], om.sample(n[1], k + 1)[1]) for n in om.nodes) for k in range(n_omo - 1)]
        check('R: %s: %s %d frames, the deep pose from frame %d (frames %d - %d the same), the crouch an even step '
              'a frame before it (the most any bone turns a frame: %s)' % (
                  os.path.basename(pac), JS_OMO, n_omo, deep, deep, n_omo - 1, ', '.join('%.1f' % x for x in steps)),
              n_omo == 15 and deep == 13 and max(steps[:deep]) - min(steps[:deep]) < 0.2 and min(steps[:deep]) > 0.5
              and max(steps[deep:]) < 0.05)
    srcs = ((0x0, 'Wait', (0.0, 0.0)), (0x1, 'Walk', (0.6, 0.0)), (0x3, 'Dash', FWD), (0x4, 'Run', FWD),
            (0x5, 'RunBrake', (0.0, 0.0)), (0x7, 'TurnDash', (0.0, 0.0)), (0x8, 'TurnRun', FWD),
            (0x12, 'SquatWait', (0.0, 0.0)), (0x1B, 'GuardOn (shield)', (0.0, 0.0)), (0x1C, 'Guard (shield)', (0.0, 0.0)))
    old = LEN[0x18]
    try:
        for end in (n_omo - 1,):
            LEN[0x18] = end
            rate = end / float(JS_FRAMES) + (0.001 if end < JS_FRAMES else 0.0)
            bad, rows = [], {}
            runs = [(name, jump_from(c, st, JS_FRAMES, stick=stick, warm=0)[1]) for st, name, stick in srcs]
            s = fresh(c)
            frames(s, 30, stick=FWD)
            runs.append(('the air run\'s ground jump (the ledge run\'s)',
                         [s.step(cmd=0x200000, stick=FWD, held=('jump',))] +
                         frames(s, JS_FRAMES + 6, stick=FWD, held=('jump',))))
            for name, tr in runs:
                sq = [i for i, r in enumerate(tr) if r['st'] == 0xA]
                off = next((i for i, r in enumerate(tr) if r['sit'] == 2 and r['st'] == 0xA and
                            (r['y'] > 0 or r['vy'] > 0)), None)
                if name.startswith('the air run'):
                    off = next((i for i, r in enumerate(tr) if r['vy'] > 0), None)
                shown = [min(tr[i]['mf'], n_omo - 1) for i in sq]
                mfs = [round(tr[i]['mf'], 4) for i in sq]
                first_deep = next((i for i in sq if min(tr[i]['mf'], n_omo - 1) >= deep), None)
                rows[name] = (mfs, first_deep, off)
                if not (sq[:1] == [1] and off == JS_FRAMES and first_deep == JS_FRAMES and
                        all(abs(tr[i]['mf'] - (i - 1) * rate) < 1e-4 for i in sq if i <= JS_FRAMES) and
                        all(b > a for a, b in zip(shown, shown[1:]) if b < deep)):
                    bad.append('%s: motion frames %s, the deep pose on %s, take-off %s' % (name, mfs, first_deep, off))
            w = rows['Wait'][0]
            check('R: the motion frame a game frame (the game\'s end frame %d: %s), from each of %s: JumpSquat from '
                  'frame 1 at rate %.4f, motion frames %s ... %s on frames 1 - %d, the deep pose (omo frame %d) first '
                  'shown on the take-off frame %d and not before' % (
                      end, 'the omo\'s frame count - 1', ', '.join(rows), rate,
                      w[:4], w[JS_FRAMES - 1], JS_FRAMES, deep, JS_FRAMES),
                  not bad, '; '.join(bad))
        # v3 - v20's omo (3 frames, end 2, its frame 2 a copy of 1: the deep pose from frame 1) at 2 / 14 + 0.001
        LEN[0x18] = 2
        s, tr = jump_from(c, 0x0, JS_FRAMES, stick=(0.0, 0.0))
        fd = next(i for i, r in enumerate(tr) if r['st'] == 0xA and r['mf'] >= 1)
        check('R: before (v3 - v20: the 3-frame omo, end 2, deep from its frame 1, rate %.4f): the deep pose first on '
              'frame %d, then still for %d frames to the take-off (%d): why it did not look slowed' % (
                  2 / 14.0 + 0.001, fd, JS_FRAMES - fd, JS_FRAMES), fd == 8)
    finally:
        LEN[0x18] = old


def tilt_checks(c, FWD):
    # ---- K (v13): forward tilt out of the air run by a tilt input; dash attack only with the stick full forward
    NEU = (0.0, 0.0)
    table = [
        ('A, stick full forward (1.0, as running)', dict(buttons=1, stick=(1.0, 0.0), pressed=(0,)), 0x27),
        ('A, stick at the dash threshold (%.2f)' % DASH_X, dict(buttons=1, stick=(DASH_X, 0.0), pressed=(0,)), 0x27),
        ('A, stick forward 0.80 (tilt range)', dict(buttons=1, stick=(0.80, 0.0), pressed=(0,)), 0x28),
        ('A, stick forward 0.50 (tilt range)', dict(buttons=1, stick=(0.50, 0.0), pressed=(0,)), 0x28),
        ('A, stick forward 0.26 (tilt range)', dict(buttons=1, stick=(0.26, 0.0), pressed=(0,)), 0x28),
        ('A, stick forward 0.20 (under the tilt one)', dict(buttons=1, stick=(0.20, 0.0), pressed=(0,)), 0x34),
        ('A, stick neutral (an aerial, as v5 - v12)', dict(buttons=1, stick=NEU, pressed=(0,)), 0x34),
        ('C-stick tilt setting forward (A + stick %.3f, S3)' % CSTICK_TILT,
         dict(buttons=1, cmd=0x3, stick=(CSTICK_TILT, 0.0), pressed=(0,)), 0x28),
        ('C-stick tilt setting up (A + stick up %.3f, HI3)' % CSTICK_TILT,
         dict(buttons=1, cmd=0x5, stick=(0.0, CSTICK_TILT), pressed=(0,)), 0x29),
        ('C-stick tilt setting down (A + stick down %.3f, LW3)' % CSTICK_TILT,
         dict(buttons=1, cmd=0x9, stick=(0.0, -CSTICK_TILT), pressed=(0,)), 0x2A),
        ('flick forward + A (S4): forward smash', dict(buttons=1, cmd=0x11, stick=(1.0, 0.0), pressed=(0,)), 0x2B),
    ]
    for name, inp, want in table:
        s = fresh(c)
        frames(s, 30, stick=FWD)
        s.step(**inp)
        s.step(stick=FWD)
        got = s.status_log[-2:]
        check('K: %-50s -> 0x%x' % (name, want), want in got, 'got %s' % [hex(v) for v in got])
    # facing left
    s = Sim(MSC, c)
    s.lr = -1.0
    s.run_off(stick=(-1.0, 0.0))
    frames(s, 30, stick=(-1.0, 0.0))
    s.step(buttons=1, cmd=0x3, stick=(-CSTICK_TILT, 0.0), pressed=(0,))
    s.step(stick=(-1.0, 0.0))
    got1 = s.status_log[-2:]
    s = Sim(MSC, c)
    s.lr = -1.0
    s.run_off(stick=(-1.0, 0.0))
    frames(s, 30, stick=(-1.0, 0.0))
    s.step(buttons=1, stick=(-1.0, 0.0), pressed=(0,))
    s.step(stick=(-1.0, 0.0))
    got2 = s.status_log[-2:]
    check('K: running left: the C-stick tilt left -> forward tilt, A with the stick full left -> dash attack',
          0x28 in got1 and 0x27 in got2, '%s / %s' % ([hex(v) for v in got1], [hex(v) for v in got2]))
    # in the let-go grace (stick under the run's 0.3 hold: the C-stick's 0.28 itself is)
    s = fresh(c)
    frames(s, 30, stick=FWD)
    frames(s, 4, stick=NEU)
    s.step(buttons=1, cmd=0x3, stick=(CSTICK_TILT, 0.0), pressed=(0,))
    s.step(stick=NEU)
    check('K: the C-stick\'s forward tilt on let-go frame 5 -> forward tilt', 0x28 in s.status_log[-2:],
          str([hex(v) for v in s.status_log[-2:]]))
    # the forward tilt out of the air run: in the air, the air run's X held, the ramp, back into the run (as E's tilts)
    s = fresh(c)
    frames(s, 30, stick=FWD)
    tr = [s.step(buttons=1, cmd=0x3, stick=(CSTICK_TILT, 0.0), pressed=(0,))] + frames(s, 60, stick=FWD)
    base = frames(fresh(c), 30 + len(tr), stick=FWD)[30:]
    n = next((i for i, r in enumerate(tr) if r['st'] == 0xE and r['mot'] == 0x12 and i > 0), None)
    mid = tr[1:n] if n else []
    check('K: the C-stick\'s forward tilt: Attack S3 (0x28) in the air (situation 2), the air run\'s X held (%.3f), the '
          'same fall as the uninterrupted run, back into the air run with the counter' % (mid[0]['vx'] if mid else 0),
          n is not None and mid and all(r['st'] == 0x28 and r['sit'] == 2 for r in mid)
          and all(abs(r['vx'] - base[1]['vx']) < 1e-6 for r in mid)
          and all(abs(a['vy'] - b['vy']) < 1e-5 for a, b in zip(tr, base)) and tr[n]['t'] == base[n]['t'],
          'back at +%s' % n)
    # a press buffered during a move's lag (global38 / the commands keep it 10 frames): read with its own stick at the
    # cancel window, where the main stick is full forward again (the C-stick's tilt replaced it on its press frame only)
    for name, press, want in (('C-stick tilt forward', dict(cmd=0x3, stick=(CSTICK_TILT, 0.0)), 0x28),
                              ('A, stick full forward', dict(cmd=0x3, stick=(1.0, 0.0)), 0x27)):
        s = fresh(c)
        frames(s, 30, stick=FWD)
        s.step(buttons=1, stick=(0.0, -0.8), pressed=(0,))                 # down tilt
        s.step(stick=FWD)
        while s.mframe < DFLT_CANCEL - 5:
            s.step(stick=FWD)
        s.step(buttons=1, pressed=(0,), **press)
        for _ in range(8):
            s.step(buttons=1, cmd=press['cmd'], stick=FWD)                  # still buffered
            if s.G('global4') != 0x2A:
                break
        got = s.status_log[-3:]
        check('K: %s pressed in the down tilt\'s lag, buffered to its cancel window -> 0x%x' % (name, want),
              want in got, 'got %s' % [hex(v) for v in got])


if __name__ == '__main__':
    sys.exit(main())
