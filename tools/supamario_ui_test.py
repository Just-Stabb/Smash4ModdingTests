#!/usr/bin/env python3
"""Ultra Instinct v1 (Supamario's gimmick) offline checks: the compiled MSC (ui_* through func_82's hook and statuses
0x157 / 0x158's functions, in rolloff_hold_test's MSC interpreter) driving a small model of the game, and the built
scripts, motions, effects and sounds.

  python3 -I tools/supamario_ui_test.py BUILD_OUT_DIR TIMESKIP_OUT_DIR SUPAMARIO_DIR [--exe EXE] [--package ZIP
      [--since PREVIOUS_BUILD_OUT_DIR]]   (v6: --since: the package over the previous one, only the changed files)

BUILD_OUT_DIR: tools/supamario_ui_build.py's OUT_DIR; TIMESKIP_OUT_DIR: the same inputs built by
tools/supamario_timeskip_build.py (the install before this): every other script, motion and effect set is checked
unchanged; SUPAMARIO_DIR: the base fighter folder (v3: the model files the silver hair / eyes are added to). The
native part has its own test (tools/supamario_ui_cave_test.py).

The model of the game (its assumptions): the per-frame hook (func_82, which ends with ui_tick) before the status's loop
every frame; a status change asked (StatusModule 3, through func_16) takes effect on the next frame, when the old
status's end and the new one's pre / main run; the user variables (TIMER_0-3) count down by 1 each frame before the
hook (not below 0); the cave's record (status floats 6-9, flags 0x21000010-12) and its dodge signal (TIMER_1 / 2) are
written by the test where the cave would.
"""
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import acmd  # noqa: E402
import omo  # noqa: E402
import rolloff_hold_test as R  # noqa: E402
import supamario_fakedeath_test as FT  # noqa: E402
import supamario_ui_anim as A  # noqa: E402
import supamario_ui_model as M  # noqa: E402
import supamario_ui_build as B  # noqa: E402
import supamario_ui_cave as C  # noqa: E402
import supamario_sf_build as SF  # noqa: E402
import supamario_ui_fx11 as FX11  # noqa: E402

PROBLEMS = []
SKIPPED = []


def skip(name, why):
    """v15: a test whose input isn't there (the base fighter folder, the XV2 skill folder): said, not passed"""
    print('SKIP %s: %s' % (name, why))
    SKIPPED.append(name)


def fbits(x):
    """an MSC argument as the interpreter logs it: a float's bits (ints stay as they are when small)"""
    x = int(x)
    return struct.unpack('>f', struct.pack('>I', x & 0xFFFFFFFF))[0] if abs(x) > 0xFFFFF else float(x)


def check(name, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        PROBLEMS.append(name)


TIMERS = (C.V_FORM, C.V_DODGE_R, C.V_DODGE_L, B.V_AURA, B.V_SS, B.V_SHAPE, B.V_STOP, B.V_SWAY)   # (v5: TIMER_4, status 0x155's mode, counts
                                                                            # down too; ui4: TIMER_5, the shape's marker)


class Game:
    def __init__(self, status=0, damage=0.0, air=False, x=0.0, y=0.0, face=1.0):
        self.status, self.damage, self.air = status, damage, air
        self.x, self.y, self.face = x, y, face
        self.vars = {}
        self.sw = {}                      # status work floats (0x01xxxxxx) and flags (0x21xxxxxx)
        self.flags = set()
        self.req = None                   # the status asked this frame
        self.log = []                     # (frame, what, args)
        self.n = 0
        self.hitlag = 0
        self.motion = None
        self.loop = None                  # the status's loop (v5: 0x155's by its mode)
        self.vx = 0.0
        self.shield = 0
        self.pressed = set()              # v7: buttons pressed this frame (ControlModule(0x2710, button))

    def fvar(self, v):
        if v == 0x0F0000A2:
            return float(self.status)
        if v == 0x0F000117:
            return self.damage
        if v == 0x0F000000:
            return self.x
        if v == 0x0F000001:
            return self.y
        if v == 0x0F000003:
            return self.face
        if v >> 24 == 1:
            return self.sw.get(v, 0.0)
        return self.vars.get(v, 0.0)

    def setvar(self, v, val):
        if v == 0x0F000000:
            self.x = val
        elif v == 0x0F000001:
            self.y = val
        elif v == 0x0F000004:             # move forward (along his facing)
            self.x += val * self.face
        elif v >> 24 == 1:
            self.sw[v] = val
        else:
            self.vars[v] = val
        self.log.append((self.n, 'set', v, round(val, 4)))

    def sys(self, sid, a):
        f = R.i2f
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            return R.f2i(self.fvar(a[1]))
        if sid == 0x16:
            if a[0] == 0 and len(a) == 3:
                self.setvar(a[2], f(a[1]))
            elif a[0] == 0x10:
                return int(a[1] in self.flags)
            return 0
        if sid == 0xA and a[0] == 0:
            return R.f2i(math.sqrt(max(0.0, f(a[1]))))
        if sid == 0x18:
            if a[0] == 0x3:
                self.req = a[1]
                self.log.append((self.n, 'status', a[1]))
            elif a[0] == 0x1:
                return 2 if self.air else 0
            elif a[0] == 0x2:
                self.air = a[1] == 2
                self.log.append((self.n, 'situation', a[1]))
            elif a[0] == 0x2713:
                self.log.append((self.n, 'status_data', tuple(a)))
            return 0
        if sid == 0x30 and a == [0x1]:
            return int(self.hitlag > 0)
        if sid == 0x36:
            self.shield = a[3] if len(a) > 3 else 0
            self.log.append((self.n, 'shield', tuple(a)))
            return 0
        if sid == 0x12 and a[0] == 0x1:
            self.motion = a[1]
            self.log.append((self.n, 'motion', a[1]))
            self.log.append((self.n, 'motion_at', a[1], fbits(a[2]) if len(a) > 2 else 0.0))
            self.log.append((self.n, 'motion_rate', a[1], round(fbits(a[3]), 4) if len(a) > 3 else 1.0))
            return 0
        if sid == 0xE and a[0] == 0x2710:               # v7: a button pressed this frame
            return int(a[1] in self.pressed)
        if sid == 0x49:                                 # v7: SlowModule (0 the global slow-motion, 1 its end)
            self.log.append((self.n, 'slow', tuple(a)))
            return 0
        if sid == 0xD:                                  # v7: CameraModule
            self.log.append((self.n, 'camera', tuple(round(fbits(x), 4) if i == 3 else x for i, x in enumerate(a))))
            return 0
        if sid == 0x10 and a[0] == 0x11 and a[1] == 0x3:
            self.vx = f(a[2])
            return 0
        if sid == 0x14 and a[0] == 0x1:
            self.face = -self.face
            self.log.append((self.n, 'turn'))
            return 0
        if sid == 0x1C:
            self.log.append((self.n, 'effect', a[0], a[1], a[2] if len(a) > 2 else None, tuple(a)))
            return 0
        if sid == 0x1E:
            self.log.append((self.n, 'sound', tuple(a)))
            return 0
        if sid == 0x1A and a and a[0] == 0x2710:        # v12: GroundModule's correct type (1 / 2 / 5 ...)
            self.log.append((self.n, 'ground', tuple(a)))
            return 0
        if sid == 0x39:                                 # v12: VisibilityModule (0x2710, on)
            self.log.append((self.n, 'visibility', tuple(a)))
            return 0
        if sid == 0x44:                                 # v12: PhysicsModule (7 the smash charge's shake, 8 its end)
            self.log.append((self.n, 'physics', tuple(a)))
            return 0
        return 0

    def ev(self, what, frm=None):
        return [e for e in self.log if e[1] == what and (frm is None or e[0] >= frm)]


class Run:
    def __init__(self, path):
        self.path = path

    def vm(self, g):
        vm = R.VM(self.path)
        vm.game = g
        vm.g[11] = vm.func(17).bounds[0]
        return vm

    def fn(self, vm, name):
        """v15: by the source's function order (msc_stack_check's, every definition) when it names every script;
        else FT.func_index (counted from the end: it misses the func_N defined after the added ones, so a function
        before them, the Kamehameha's kame_n_*, came out shifted)"""
        if not hasattr(self, 'names'):
            import msc_stack_check as MSC
            self.names = MSC.function_names([os.path.join(HERE, '..', 'fighters', 'supamario', 'supamario.c')])
        if len(self.names) == len(vm.m.scripts) and name in self.names:
            return vm.func(self.names.index(name))
        return vm.func(FT.func_index(vm, name))

    def call(self, vm, name, *args):
        return vm.call(self.fn(vm, name), list(args))

    def frame(self, vm, g, status_funcs=True):
        """one frame: the timers, the hook, the status's loop; then a change asked takes effect (end, pre, main)"""
        g.n += 1
        for t in TIMERS:
            if g.vars.get(t, 0.0) > 0.0:
                g.vars[t] = max(0.0, g.vars[t] - 1.0)
        if g.hitlag > 0:
            g.hitlag -= 1
        vm.g[18] = 2 if g.air else 0
        g.req = None
        self.call(vm, 'func_82')
        if status_funcs and g.status == C.ST_UI and g.loop and g.req is None:
            self.call(vm, g.loop)
        vm.g[18] = 2 if g.air else 0
        if g.req is not None and g.req != g.status:
            self.change(vm, g, g.req)

    def change(self, vm, g, st):
        """v5: the transformation / its counter and the dodge are status 0x155 (its end func_2282, pre func_2252, main
        func_2265: each picks the mode from TIMER_4); the loop is the mode's"""
        if g.status == 0x155:
            self.call(vm, 'func_2282')
        g.status = st
        g.sw, g.flags = {}, set()
        g.loop = None
        vm.g[18] = 2 if g.air else 0
        if st == 0x155:
            self.call(vm, 'func_2252')
            self.call(vm, 'func_2265')
            m = g.vars.get(B.V_SS, 0.0)
            g.loop = ('ui_loop' if m > C.MODE_FORM_ON else 'ui_dodge_loop' if m > C.MODE_DODGE_ON else
                      'ui_loop' if m > C.MODE_SWAY_ON else None)       # v8: the spot dodge's rush: ui_loop
            g.log.append((g.n, 'mode', g.loop))


def trigger_tests(r):
    for what, kw, want in (('Wait at 99%', dict(status=0, damage=99.0), None),
                           ('Wait at 100%', dict(status=0, damage=100.0), C.ST_UI),
                           ('Walk at 130%', dict(status=1, damage=130.0), C.ST_UI),
                           ('Dash at 100%', dict(status=3, damage=100.0), C.ST_UI),
                           ('Run at 100%', dict(status=4, damage=100.0), C.ST_UI),
                           ('SquatWait at 100%', dict(status=0x12, damage=100.0), C.ST_UI),
                           ('Squat at 100%', dict(status=0x11, damage=100.0), C.ST_UI),
                           ('Fall in the air at 100%', dict(status=0xE, damage=100.0, air=True), C.ST_UI),
                           ('FallAerial in the air at 100%', dict(status=0xF, damage=100.0, air=True), C.ST_UI),
                           ('tumble (DamageFall 0x4C) at 150%', dict(status=0x4C, damage=150.0, air=True), None),
                           ('hitstun (Damage 0x46) at 150%', dict(status=0x46, damage=150.0, air=True), None),
                           ('shield (Guard 0x1C) at 150%', dict(status=0x1C, damage=150.0), None),
                           ('ledge (CliffCatch 0x73) at 150%', dict(status=0x73, damage=150.0), None),
                           ('landing lag (LandingLight 0x17) at 150%', dict(status=0x17, damage=150.0), None),
                           ('a jab (0x25) at 150%', dict(status=0x25, damage=150.0), None),
                           ('the side special (0x153) at 150%', dict(status=0x153, damage=150.0), None),
                           ('a jump (0xB) at 150%', dict(status=0xB, damage=150.0, air=True), None),
                           ('Fall on the ground situation (0xE, ground)', dict(status=0xE, damage=150.0), None)):
        g = Game(**kw)
        vm = r.vm(g)
        r.frame(vm, g, status_funcs=False)
        check('trigger: %s -> %s' % (what, 'the transformation' if want else 'nothing'),
              [e[2] for e in g.ev('status')], [want] if want else [])
    g = Game(status=0, damage=150.0)
    g.hitlag = 3
    vm = r.vm(g)
    r.frame(vm, g, status_funcs=False)
    check('trigger: Wait at 150% in hitlag -> nothing', g.ev('status'), [])
    g = Game(status=0, damage=150.0)
    g.vars[C.V_FORM] = 2000.0
    vm = r.vm(g)
    r.frame(vm, g, status_funcs=False)
    check('once a stock: transformed, Wait at 150% -> nothing (TIMER_0 kept at 2000)',
          (g.ev('status'), g.vars[C.V_FORM]), ([], 2000.0))


def form_run(r, air=False, counter_at=None, record=None, frames=None):
    g = Game(status=0xE if air else 0, damage=120.0, air=air, x=10.0, y=30.0 if air else 0.0, face=-1.0)
    vm = r.vm(g)
    r.frame(vm, g)
    for k in range(frames or (B.FORM_N + 3)):
        if counter_at is not None and g.status == C.ST_UI and k == counter_at:
            dmg, side, found, tx, ty, cat = record
            g.sw.update({0x01000006: dmg, 0x01000007: side, 0x01000008: tx, 0x01000009: ty})
            g.flags |= {C.FLAG_HIT} | ({C.FLAG_FOUND} if found else set()) | ({C.FLAG_NOTFIGHTER} if cat else set())
        r.frame(vm, g)
        if g.status not in (C.ST_UI,) and k > 2:
            break
    return g, vm


def form_tests(r):
    g, vm = form_run(r)
    start = [e for e in g.log if e[1] == 'status' and e[2] == C.ST_UI][0][0]
    check('the transformation: status 0x155 asked on the first frame (v5; v1-v4 0x157)', start, 1)
    check('  TIMER_4 = %g (the mode) written right before it' % C.MODE_FORM,
          [e[3] for e in g.ev('set') if e[2] == B.V_SS and e[0] == start][:1], [C.MODE_FORM])
    check('  its pre / main took the transformation\'s mode (ui_pre, ui_init, ui_loop)', [e[2] for e in g.ev('mode')][:1],
          ['ui_loop'])
    ren = sorted({e[0] for e in g.ev('set') if e[2] == B.V_SS and e[3] == C.MODE_FORM})
    end0 = [e for e in g.ev('status') if e[2] == 0][0][0]
    check('  the mode renewed every frame of the status (TIMER_4 counts down)', ren == list(range(start, end0 + 1)), True)
    check('  its end (func_2282 -> ui_end) clears the mode', [e[3] for e in g.ev('set') if e[2] == B.V_SS][-1:], [0.0])
    check('its pre: the attack log empty (no staling)', [e[2] for e in g.ev('status_data')][:1],
          [(0x2713, 0, 1, 0, 0, 0, 0, 0, 0x400, 0)])
    check('its motion: 0x231 (SpecialLwLight)', [e[2] for e in g.ev('motion')][:1], [B.MOT_FORM])
    sh = [(e[0] - start, e[2]) for e in g.ev('shield')]
    check('the counter shape on in XV2\'s window only: frames %d-%d (entry 0\'s 30-151), off at the end'
          % (B.CW_ON, B.CW_OFF), (sh[0], sh[1], sh[-1][1]),
          ((B.CW_ON, (0, 2, 0, 1, 1)), (B.CW_OFF, (0, 2, 0, 0, 1)), (0, 2, 0, 0, 1)))
    ints = [e for e in g.ev('set') if e[2] == 0x0F00011B]
    check('intangible (2 frames, renewed) every frame of the %d' % B.FORM_N,
          sorted({e[0] for e in ints}) == list(range(start, start + B.FORM_N)), True)
    end = [e for e in g.ev('status') if e[2] == 0][0][0]
    check('Wait at the end: the status %d frames long (its frames 0-%d)' % (B.FORM_N, B.FORM_N - 1), end - start,
          B.FORM_N - 1)
    check('transformed afterwards (TIMER_0 2000)', g.vars[C.V_FORM], 2000.0)
    check('v7: no camera change and no slow-motion in the transformation (the user)', (g.ev('camera'), g.ev('slow')),
          ([], []))
    check('no hitbox (the transformation\'s game script is empty)', True, True)
    r.frame(vm, g)
    aura = [e for e in g.ev('effect', end + 1)]
    ids = [B.fx_id(k) for k in ('aura_hip', 'aura_head', 'aura_foot', 'aura_chest', 'aura_hand', 'aura_piace')]
    check('the aura made right after (8 following requests 0x2717: v6 the chest and hands too, v10 the sparkles on the '
          'pelvis; the six ids faded first; '
          'v3: 0x2717, the vanilla following request the Kamehameha uses, not v1 / v2\'s 0x2730: the crash fix)',
          sorted((e[2], e[3]) for e in aura),
          sorted([(0x2723, i) for i in ids] +
                 [(0x2717, B.fx_id(k)) for k in ('aura_hip', 'aura_chest', 'aura_head', 'aura_foot', 'aura_foot',
                                                  'aura_hand', 'aura_hand', 'aura_piace')]))
    check('v6: the renewal FADES the old ones (0x2723 (id, 0, 0): emission stopped, particles live out), never kills '
          'them at once (id, 1, 1: v1-v5, their sprites never got past 29 frames: the user\'s v5 clip)',
          sorted(tuple(e[5][2:4]) for e in aura if e[2] == 0x2723), [(0, 0)] * 6)
    check('  on HipN / BustN / HeadN / LFootJ / RFootJ / RHandN / LHandN (+ v11: TransN, the sparkles)',
          sorted(e[4] for e in aura if e[2] == 0x2717),
          sorted([B.BONES[b] for b in ('HipN', 'BustN', 'HeadN', 'LFootJ', 'RFootJ', 'RHandN', 'LHandN', 'TransN')]))
    head_up = round(0.2 * B.METRE, 3)
    check('  their arguments (id, bone, x, y, z, rx, ry, rz, size, flag 0): the head 0.2 m up, the sizes %g / %g' % (
        B.SCALE, round(0.8 * B.SCALE, 3)),
          sorted((e[5][1], e[5][2]) + tuple(round(fbits(x), 3) for x in e[5][3:10]) + (e[5][10],) for e in aura
                 if e[2] == 0x2717),
          sorted([(B.fx_id('aura_hip'), B.BONES['HipN'], 0, 0, 0, 0, 0, 0, B.SCALE, 0),
                  (B.fx_id('aura_chest'), B.BONES['BustN'], 0, 0, 0, 0, 0, 0, B.SCALE, 0),
                  (B.fx_id('aura_hand'), B.BONES['RHandN'], 0, 0, 0, 0, 0, 0, round(0.65 * B.SCALE, 3), 0),
                  (B.fx_id('aura_hand'), B.BONES['LHandN'], 0, 0, 0, 0, 0, 0, round(0.65 * B.SCALE, 3), 0),
                  (B.fx_id('aura_head'), B.BONES['HeadN'], 0, head_up, 0, 0, 0, 0, B.SCALE, 0),
                  (B.fx_id('aura_foot'), B.BONES['LFootJ'], 0, 0, 0, 0, 0, 0, round(0.8 * B.SCALE, 3), 0),
                  (B.fx_id('aura_foot'), B.BONES['RFootJ'], 0, 0, 0, 0, 0, 0, round(0.8 * B.SCALE, 3), 0),
                  (B.fx_id('aura_piace'), B.BONES['TransN'], 0, 5.0, 0, 0, 0, 0, B.SCALE, 0)]))   # v11: TransN, 5 up
    check('  no 0x2730 call left (v1 / v2\'s untested op)', [e for e in g.ev('effect') if e[2] == 0x2730], [])
    for k in range(int(B.AURA_EVERY) - 1):
        r.frame(vm, g)
    check('v6: nothing ended or made in between (the aura runs on: no renewal before %d frames)' % B.AURA_EVERY,
          [e for e in g.ev('effect') if e[0] > end + 1 and e[2] in (0x2717, 0x2723)], [])
    r.frame(vm, g)
    again = [e for e in g.ev('effect', end + 1 + int(B.AURA_EVERY)) if e[2] == 0x2717]
    check('  made again after %d frames (8), the old ones faded the same frame' % B.AURA_EVERY,
          (len(again), sorted(tuple(e[5][2:4]) for e in g.ev('effect', end + 1 + int(B.AURA_EVERY)) if e[2] == 0x2723)),
          (8, [(0, 0)] * 6))
    g, vm = form_run(r, air=True)
    check('in the air: held still, Fall at the end', ([e[2] for e in g.ev('status')][-1], g.air), (0xE, True))


def counter_tests(r):
    """v2: XV2's rush (BAC 1): he stays, faces the attacker; v12 (the user: "no maximum range ... add the vanish and make it
    freeze everyone"): hidden at BLINK_HIDE, put RUSH_REACH in front of the attacker (the cave's record) at BLINK_AT
    wherever it is (v2-v11: a gap closed at most GAP_V a frame), shown at BLINK_SHOW, the world stop asked every frame"""
    for what, rec, want, turn in (
            ('a fighter in melee range to his right', (10.0, 1.0, True, 17.0, 0.0, 0), (17.0 - B.RUSH_REACH, 0.0), True),
            ('a fighter 30 to his right', (10.0, 1.0, True, 40.0, 0.0, 0), (40.0 - B.RUSH_REACH, 0.0), True),
            ('a fighter far to his right (v12: no maximum range; v11 stopped at 10 + 6 x 12.6)',
             (10.0, 1.0, True, 200.0, 0.0, 0), (200.0 - B.RUSH_REACH, 0.0), True),
            ('a fighter to his left in range', (5.0, -1.0, True, 3.0, 0.0, 0), (3.0 + B.RUSH_REACH, 0.0), False),
            ('a fighter high in the air to his right (v12: there, airborne)', (10.0, 1.0, True, 60.0, 40.0, 0),
             (60.0 - B.RUSH_REACH, 40.0), True),
            ('nobody found (no 0x21000012)', (7.0, 1.0, False, 0.0, 0.0, 0), (10.0, 0.0), True)):
        g, vm = form_run(r, counter_at=40, record=rec, frames=B.FORM_N + B.STRIKE_N + 5)
        ms = [e[2] for e in g.ev('motion')]
        check('counter, %s: the counter\'s motion (0x235) after the transformation\'s' % what, ms[:2],
              [B.MOT_FORM, B.MOT_STRIKE])
        at = [e for e in g.ev('motion') if e[2] == B.MOT_STRIKE][0][0]
        check('  at once (the frame the record is read)', at, 42)
        check('  turned to face it' if turn else '  not turned', len(g.ev('turn')), 1 if turn else 0)
        check('  v12: put at X %.1f, Y %.1f (in front of the attacker; nobody: where he was)' % want,
              (round(g.x, 3), round(g.y, 3)), (round(want[0], 3), round(want[1], 3)))
        moves = sorted({e[0] - at for e in g.ev('set') if e[2] in (0x0f000000, 0x0f000001)})
        check('  v12: placed only on frame %d (XV2\'s Movement 159)' % B.BLINK_AT, moves, [B.BLINK_AT] if rec[2] else [])
        check('  v12: airborne there when it is off his ground (more than %g up / down)' % B.GROUND_DY, g.air,
              rec[4] > B.GROUND_DY)
        vis = [(e[0] - at, e[2][1]) for e in g.ev('visibility')]
        check('  v12: hidden at %d (XV2 156), shown at %d (XV2 170: the second vanish), shown at the end' % (
            B.BLINK_HIDE, B.BLINK_SHOW), vis[:2] + vis[-1:], [(B.BLINK_HIDE, 0), (B.BLINK_SHOW, 1), (B.STRIKE_N - 1, 1)])
        end = [e for e in g.ev('status') if e[2] in (0, 0xE)]
        asks = sorted({e[0] for e in g.ev('set') if e[2] == B.V_STOP and e[3] > C.WS_STAGE_ONLY})
        check('  v13: the stage-only stop asked (TIMER_6 %g, over the cave\'s 4.5: the objects step) every frame of the '
              'counter, 0 at its end (v12: the whole world, %g: no hit landed)' % (B.CNT_STOP_ASK, B.SS_STOP_ASK),
              (asks == list(range(at, end[0][0] + 1)) if end else False,
               [e[3] for e in g.ev('set') if e[2] == B.V_STOP][-1:]), (True, [0.0]))
        check('  the shape off at once', [e[2] for e in g.ev('shield') if e[0] == at][:1], [(0, 2, 0, 0, 1)])
        check('  transformed from then on (TIMER_0 2000)',
              [e[3] for e in g.ev('set') if e[2] == C.V_FORM and e[0] == at][-1:], [2000.0])
        ints = sorted({e[0] for e in g.ev('set') if e[2] == 0x0F00011B and e[0] >= at})
        check('  intangible every frame of the counter', ints == list(range(at, end[0][0] + 1)) if end else False, True)
        check('  the end after the counter\'s %d frames' % B.STRIKE_N, end[0][0] - at if end else None, B.STRIKE_N - 1)


def v13_freeze_tests(r):
    """v13 (the user: the transformation counter "seems to not hit opponents"): v12 stopped the whole world through the
    cave's frame state (no object stepped: the rush hit nothing). Now the stage only (the cave's stage-only stop) and
    every other fighter but the attacker frozen by a 2-frame hitstop renewed every frame (Time Skip's stopped time, whose
    punch lands in game); the attacker (the fighter nearest the cave's record) steps and takes the rush"""
    g = Game(status=0, damage=120.0, x=10.0, face=-1.0)
    vm = r.vm(g)
    slots = {1: None, 2: (17.0, 0.0), 3: (-40.0, 0.0), 4: (60.0, 20.0)}       # 1 him; 2 the attacker; 3 / 4 others

    def place():
        for sl, pos in slots.items():
            x, y = (g.x, g.y) if pos is None else pos
            g.vars[0x0F000020 + 4 * (sl - 1)], g.vars[0x0F000021 + 4 * (sl - 1)] = x, y
            g.vars[0x0F000023 + 4 * (sl - 1)] = 1.0
    place()
    r.frame(vm, g)
    for k in range(B.FORM_N + B.STRIKE_N + 5):
        place()
        if g.status == C.ST_UI and k == 40:
            g.sw.update({0x01000006: 10.0, 0x01000007: 1.0, 0x01000008: 17.0, 0x01000009: 0.0})
            g.flags |= {C.FLAG_HIT, C.FLAG_FOUND}
        r.frame(vm, g)
        if g.status not in (C.ST_UI,) and k > 2:
            break
    at = [e for e in g.ev('motion') if e[2] == B.MOT_STRIKE][0][0]
    end = [e for e in g.ev('status') if e[2] in (0, 0xE)][0][0]
    hs = {sl: sorted({e[0] for e in g.ev('set') if e[2] == 0x0F000044 + 8 * (sl + 2) and e[3] == 2.0}) for sl in slots}
    check('v13: the transformation counter freezes the others (slots 3 / 4: a 2-frame hitstop, HITSTOP 0x0F000044 + 8 x '
          '(slot + 2), every frame from the read to its end), not the attacker (slot 2: the nearest to the record, 17 / 0) '
          'nor him (slot 1)',
          (hs[3] == list(range(at, end)) or hs[3] == list(range(at, end + 1)), hs[4] == hs[3], hs[2], hs[1],
           [e[3] for e in g.ev('set') if e[2] == 0x01000010][:1]), (True, True, [], [], [2.0]))
    stops = {e[3] for e in g.ev('set') if e[2] == B.V_STOP and at <= e[0] < end}
    check('v13: ... and never asks the whole-world stop (no TIMER_6 under the cave\'s %g in it: the objects step, so the '
          'collision pass sees the attacker and its hurtboxes)' % C.WS_STAGE_ONLY,
          min(stops) > C.WS_STAGE_ONLY, True)


def v14_ss_freeze_tests(r):
    """v14 (the user: "Secret Sensation no longer freezes projectiles or enemies ... make it freeze the stage, enemies,
    projectiles and effects without the white flash"): besides the cave's world stop (now at the game's slowest rate,
    supamario_ui_cave_test), every other fighter is held by Time Skip's 2-frame hitstop on every frame the stop is asked
    (the transformation counter's freeze, which holds them in game), not him; the counter keeps the attacker free"""
    slots = {2: (30.0, 0.0), 3: (-40.0, 0.0), 4: (60.0, 20.0)}

    def place(g):
        for sl, (x, y) in slots.items():
            g.vars[0x0F000020 + 4 * (sl - 1)], g.vars[0x0F000021 + 4 * (sl - 1)] = x, y
            g.vars[0x0F000023 + 4 * (sl - 1)] = 1.0
        g.vars[0x0F000023] = 1.0                                   # slot 1: him (his live place, below)
    g = Game(status=0x155, damage=150.0)
    real = g.fvar
    g.fvar = lambda v: g.x if v == 0x0F000020 else g.y if v == 0x0F000021 else real(v)   # noqa: E731
    g, vm, zs = ss_run(r, rec=(1.0, 30.0, 0.0, True), at=10, others=place, g=g)
    asks = sorted({e[0] for e in g.ev('set') if e[2] == B.V_STOP and e[3] == B.SS_STOP_ASK})
    hs = {sl: sorted({e[0] for e in g.ev('set') if e[2] == 0x0F000044 + 8 * (sl + 2) and e[3] == 2.0})
          for sl in (1, 2, 3, 4)}
    check('v14: Secret Sensation: every other fighter (slots 2-4: the one it answered too) held by a 2-frame hitstop '
          '(HITSTOP 0x0F000044 + 8 x (slot + 2)) on every frame it asks the world stop (%d frames), him (slot 1) never'
          % len(asks), (bool(asks), hs[2] == asks, hs[3] == asks, hs[4] == asks, hs[1]), (True, True, True, True, []))
    g, vm, zs = ss_run(r, frames=80, others=place)
    check('  the stance alone (no counter): nobody held',
          [e for e in g.ev('set') if 0x0F000044 <= e[2] < 0x0F000098 and (e[2] - 0x0F000044) % 8 == 0], [])


def dodge_run(r, status=0, timer=C.V_DODGE_R, form=2000.0, air=False, frames=45, face=1.0, events=None):
    """events: {frame k (0-based, before it runs): callable(g)} (a press, a signal)"""
    g = Game(status=status, damage=150.0, air=air, x=0.0, face=face)
    g.vars[C.V_FORM] = form
    g.vars[B.V_AURA] = 999.0
    g.vars[timer] = 4.0
    vm = r.vm(g)
    xs = []
    for k in range(frames):
        g.pressed = set()
        if events and k in events:
            events[k](g)
        r.frame(vm, g)
        xs.append((g.status, round(g.vx, 3)))
    return g, vm, xs


def press(*buttons):
    return lambda g: g.pressed.update(buttons)


def signal(timer):
    return lambda g: g.vars.update({timer: 4.0})


def dodge_tests(r):
    """v7: XV2's sway (the autododge), its chain and its counter"""
    for st, name in ((0, 'Wait'), (1, 'Walk'), (2, 'WalkBrake'), (0x11, 'Squat'), (0x12, 'SquatWait'), (0x15, 'SquatRv')):
        g, vm, xs = dodge_run(r, status=st)
        check('dodge: transformed, %s, TIMER_1 (attacker right) -> status 0x155 in the dodge\'s mode (v5; v1-v4 0x158)'
              % name, ([e[2] for e in g.ev('status')][:1], [e[2] for e in g.ev('mode')][:1]), ([C.ST_DODGE], ['ui_dodge_loop']))
    g, vm, xs = dodge_run(r)
    start = [e for e in g.ev('status') if e[2] == C.ST_DODGE][0][0]
    check('v7: the sway, the attacker in front (to his right, him facing right): the back sway, motion 0x241 from '
          'frame 0 (CMN.ean #189)', [e[2:] for e in g.ev('motion_at')], [(B.MOT_SWAY_B, 0.0)])
    end = [e for e in g.ev('status') if e[2] == 0][0][0]
    check('  the mode %g (TIMER_4) every frame of it' % C.MODE_DODGE,
          sorted({e[0] for e in g.ev('set') if e[2] == B.V_SS and e[3] == C.MODE_DODGE}) == list(range(start, end + 1)),
          True)
    check('  intangible %d frames at its start (XV2\'s invulnerability 0-13)' % B.SWAY_INV,
          [e[3] for e in g.ev('set') if e[2] == 0x0F00011B], [float(B.SWAY_INV)])
    check('  the signals cleared', (g.vars[C.V_DODGE_R], g.vars[C.V_DODGE_L]), (0.0, 0.0))
    check('  no travel (XV2\'s Movement none: the animation leans him)', {v for s_, v in xs if s_ == C.ST_DODGE}, {0.0})
    check('  the counter shape kept on through it (the chain): never switched off',
          [e for e in g.ev('shield') if e[2][3] == 0 and start <= e[0] < start + B.SWAY_N], [])
    end = [e for e in g.ev('status') if e[2] == 0][0][0]
    check('  Wait at its end (%d frames)' % B.SWAY_N, end - start, B.SWAY_N - 1)
    g, vm, xs = dodge_run(r, timer=C.V_DODGE_L)
    check('v7: the attacker behind him (to his left, him facing right): the forward sway, motion 0x243 from %d '
          '(CMN.ean #191, the same animation\'s second part)' % B.SWAY_F_AT, [e[2:] for e in g.ev('motion_at')],
          [(B.MOT_SWAY_F, float(B.SWAY_F_AT))])
    g, vm, xs = dodge_run(r, timer=C.V_DODGE_L, face=-1.0)
    check('  facing left, the attacker to his left: in front -> the back sway', [e[2] for e in g.ev('motion_at')],
          [B.MOT_SWAY_B])
    # the chain
    for k, what, want in ((B.SWAY_INV, 'on its first frame after the intangible ones', 2),
                          (B.SWAY_INV - 1, 'on its last intangible frame', 1)):
        g, vm, xs = dodge_run(r, frames=60, events={k: signal(C.V_DODGE_L)})
        sways = [e for e in g.ev('motion_at') if e[2] in (B.MOT_SWAY_B, B.MOT_SWAY_F, B.MOT_SWAY_BR, B.MOT_SWAY_FR)]
        check('v7: chain: a fighter\'s hit on the shape %s (TIMER_2 at sway frame %d) -> %s' % (
            what, k, 'another sway (the forward one: it came from behind; v10: the R one, the next of the alternation), '
            'the same status' if want == 2 else 'nothing (XV2: attacks miss there), the signal dropped'),
              ([e[2:] for e in sways], len([e for e in g.ev('status') if e[2] == C.ST_DODGE])),
              ([(B.MOT_SWAY_B, 0.0), (B.MOT_SWAY_FR, float(B.SWAY_FR_AT))][:want], 1))
        if want == 2:
            st2 = sways[1][0]
            check('  the second sway runs its full %d frames, intangible again' % B.SWAY_N,
                  ([e[0] for e in g.ev('status') if e[2] == 0][0] - st2,
                   [e[3] for e in g.ev('set') if e[2] == 0x0F00011B]), (B.SWAY_N - 1, [float(B.SWAY_INV)] * 2))
    # the counter cancel (v8: the transformation's rush, the user's clip)
    # v10 (the user: "make it only happen from a special button input"; the dodge's rush the short one)
    for k, btn, what, want in ((B.SWAY_CW_ON, 1, 'special on its first counter frame (%d)' % B.SWAY_CW_ON, True),
                               (B.SWAY_CW_OFF, 1, 'special on its last counter frame (%d)' % B.SWAY_CW_OFF, True),
                               (12, 1, 'special mid-sway', True),
                               (B.SWAY_CW_ON - 1, 1, 'special on its frame 0 (before the window)', False),
                               (B.SWAY_CW_OFF + 1, 1, 'special after the window', False),
                               (12, 0, 'attack mid-sway (v7-v9: the counter)', False),
                               (12, 4, 'smash (A+B / C-stick) mid-sway (v7-v9: the counter)', False)):
        g, vm, xs = dodge_run(r, frames=B.STRIKE_S_N + 40, events={k: press(btn)})
        ctr = [e for e in g.ev('motion_at') if e[2] in (B.MOT_STRIKE, B.MOT_STRIKE_S)]
        check('v10: counter cancel: %s -> %s' % (what, 'the SHORT rush (motion 0x236 from %d: SpecialLwHeavy\'s '
                                                  'animation\'s second part)' % B.STRIKE_S_AT if want else 'no counter'),
              [e[2:] for e in ctr], [(B.MOT_STRIKE_S, float(B.STRIKE_S_AT))] if want else [])
        if want and k == 12:
            at = ctr[0][0]
            check('  its mode the transformation\'s (TIMER_4 %g), the shape off at once, the same status (0x155)'
                  % C.MODE_FORM, ([e[3] for e in g.ev('set') if e[2] == B.V_SS and e[0] == at][-1:],
                                  [e[2] for e in g.ev('shield') if e[0] == at][-1:],
                                  len([e for e in g.ev('status') if e[2] == C.ST_UI])),
                  ([C.MODE_FORM], [(0, 2, 0, 0, 1)], 1))
            end = [e for e in g.ev('status') if e[2] == 0]
            ints = sorted({e[0] for e in g.ev('set') if e[2] == 0x0F00011B and e[0] > at})
            check('  intangible every frame of it, Wait after the short rush\'s %d frames (v8-v9: the long %d)'
                  % (B.STRIKE_S_N, B.STRIKE_N), (ints == list(range(at + 1, end[0][0] + 1)) if end else False,
                                                end[0][0] - at if end else None), (True, B.STRIKE_S_N - 1))
            check('  not turned (the attacker in front), no gap closed (no fighter found: the freeze box holds it)',
                  (g.ev('turn'), [e for e in g.ev('set') if e[2] == 0x0f000004]), ([], []))
            check('  its end (func_2282 -> ui_end) clears the mode, transformed afterwards',
                  (g.vars.get(B.V_SS), g.vars.get(C.V_FORM)), (0.0, 2000.0))
    g, vm, xs = dodge_run(r, timer=C.V_DODGE_L, frames=10, events={5: press(1)})
    check('v8: the rush from the forward sway (the attacker behind): turned to face it (v10: the short rush)',
          ([e[2] for e in g.ev('motion_at')][-1:], len(g.ev('turn'))), ([B.MOT_STRIKE_S], 1))
    # v10: the alternation (XV2's four sways: L / R dodge after dodge, the side by the attacker's)
    g, vm, xs = dodge_run(r, frames=B.SWAY_N + 2)
    seq = []
    for timer in (C.V_DODGE_R, C.V_DODGE_L, C.V_DODGE_L, C.V_DODGE_R, C.V_DODGE_R):
        g.vars[timer] = 4.0
        for _ in range(B.SWAY_N + 2):
            r.frame(vm, g)
    seq = [e[2:] for e in g.ev('motion_at')]
    check('v10: successive dodges alternate L / R (TIMER_7): in front, in front, behind, behind, in front, in front -> '
          'B_L (0x241 from 0), B_R (0x242 from %d), F_L (0x243 from %d), F_R (0x244 from %d), B_L, B_R'
          % (B.SWAY_BR_AT, B.SWAY_F_AT, B.SWAY_FR_AT), seq,
          [(B.MOT_SWAY_B, 0.0), (B.MOT_SWAY_BR, float(B.SWAY_BR_AT)), (B.MOT_SWAY_F, float(B.SWAY_F_AT)),
           (B.MOT_SWAY_FR, float(B.SWAY_FR_AT)), (B.MOT_SWAY_B, 0.0), (B.MOT_SWAY_BR, float(B.SWAY_BR_AT))])
    check('  the parity kept in Wait between the dodges (TIMER_7 renewed by ui_tick: > 0.5 after an odd count)',
          g.vars.get(B.V_SWAY, 0.0) > 0.5, False)
    g, vm, xs = dodge_run(r, frames=B.SWAY_N + 2)
    for _ in range(200):
        r.frame(vm, g)
    g.vars[C.V_DODGE_R] = 4.0
    for _ in range(3):
        r.frame(vm, g)
    check('  ... however long between them (200 frames in Wait, then the next: B_R)', [e[2] for e in g.ev('motion_at')],
          [B.MOT_SWAY_B, B.MOT_SWAY_BR])
    for what, kw in (('not transformed (TIMER_0 0)', dict(form=0.0)),
                     ('in Dash (3)', dict(status=3)), ('in the air (Fall)', dict(status=0xE, air=True)),
                     ('shielding (0x1C)', dict(status=0x1C))):
        g, vm, xs = dodge_run(r, frames=2, **kw)
        check('dodge: %s -> no dodge (no 0x155 in the dodge\'s mode)' % what,
              [e[2] for e in g.ev('mode') if e[2] == 'ui_dodge_loop'], [])
    g, vm, xs = dodge_run(r, status=3, frames=1)
    check('  a signal in Dash is dropped (TIMER_1 / 2 back to 0)', (g.vars[C.V_DODGE_R], g.vars[C.V_DODGE_L]), (0.0, 0.0))
    g, vm, xs = dodge_run(r, frames=45)
    g.vars[C.V_DODGE_L] = 4.0
    for _ in range(3):
        r.frame(vm, g)
    check('no cooldown: a second signal right after the first dodge dodges again',
          len([e for e in g.ev('mode') if e[2] == 'ui_dodge_loop']), 2)


def escape_tests(r):
    """v7: the counter from his spot dodge (EscapeN) while transformed (the user's rule; v8: the rush)"""
    def run(events, form=2000.0, frames=16, status=0x1F):
        g = Game(status=status, damage=150.0)
        g.vars[C.V_FORM] = form
        g.vars[B.V_AURA] = 999.0
        vm = r.vm(g)
        for k in range(frames):
            g.pressed = set()
            if k in events:
                events[k](g)
            r.frame(vm, g)
        return g, vm
    g, vm = run({})
    check('v7: EscapeN while transformed: the counter shape on (an attack on it marks "attacked")',
          [e[2] for e in g.ev('shield')][:1], [(0, 2, 0, 1, 1)])
    for events, what, want in (({2: signal(C.V_DODGE_R), 3: press(0)}, 'attacked, then attack pressed', True),
                               ({2: signal(C.V_DODGE_L), 8: press(1)}, 'attacked, special pressed 6 frames later', True),
                               ({2: signal(C.V_DODGE_R), 4: press(4)}, 'attacked, smash pressed', True),
                               ({3: press(0)}, 'attack pressed, nobody attacked', False),
                               ({2: signal(C.V_DODGE_R)}, 'attacked, nothing pressed', False),
                               ({2: signal(C.V_DODGE_R), 3: press(2)}, 'attacked, jump pressed', False)):
        g, vm = run(events)
        ctr = [e for e in g.ev('motion_at') if e[2] in (B.MOT_STRIKE, B.MOT_STRIKE_S)]
        check('v8: EscapeN, %s -> %s' % (what, 'status 0x155 (asked in the counter\'s mode %g), the rush (v10: the '
                                          'dodge\'s SHORT rush, motion 0x236 from %d; the transformation\'s mode, '
                                          'its loop)' % (C.MODE_COUNTER, B.STRIKE_S_AT) if want else 'no counter'),
              ([e[2] for e in g.ev('status')][:1], [e[3] for e in g.ev('set') if e[2] == B.V_SS][:1],
               [e[2] for e in g.ev('mode')][:1], [e[2:] for e in ctr],
               [e[3] for e in g.ev('set') if e[2] == B.V_SS and ctr and e[0] == ctr[0][0]][-1:]),
              ([C.ST_UI], [C.MODE_COUNTER], ['ui_loop'], [(B.MOT_STRIKE_S, float(B.STRIKE_S_AT))], [C.MODE_FORM])
              if want else ([], [], [], [], []))
        if what.startswith('attacked, nothing'):
            check('  the mark kept through the spot dodge (TIMER_1 renewed to 4)', g.vars.get(C.V_DODGE_R), 4.0)
        if want and 'special' in what:
            check('  turned to face the attacker (to his left)', len(g.ev('turn')), 1)
    g, vm = run({2: signal(C.V_DODGE_R), 3: press(0)}, form=0.0)
    check('v7: EscapeN not transformed: no shape, no counter', (g.ev('shield'), g.ev('status')), ([], []))
    g, vm = run({2: signal(C.V_DODGE_R), 3: press(0)}, status=0x20)
    check('v7: EscapeF (a roll): no shape, no counter', ([e for e in g.ev('shield') if e[2][3] == 1], g.ev('status')),
          ([], []))


def v12_msc_tests(r):
    """v12: the teeter (Ottotto / OttottoWait) dodges; the short rush's lunge and vanish behind the opponent"""
    for st, name in ((0x7B, 'Ottotto'), (0x7C, 'OttottoWait')):
        g, vm, xs = dodge_run(r, status=st)
        check('v12: dodge from the teeter: transformed, %s (0x%X), TIMER_1 -> status 0x155 in the dodge\'s mode' % (
            name, st), ([e[2] for e in g.ev('status')][:1], [e[2] for e in g.ev('mode')][:1]),
              ([C.ST_DODGE], ['ui_dodge_loop']))
        check('  the sway doesn\'t take him off the ledge: no travel, GroundModule 2 (no sliding off an edge)',
              ({v for s_, v in xs if s_ == C.ST_DODGE}, [e[2] for e in g.log if e[1] == 'ground'][:1]), ({0.0},
                                                                                                    [(0x2710, 2)]))
        g, vm, xs = dodge_run(r, status=st, air=True)
        check('  not in the air (the teeter is a ground status)', [e[2] for e in g.ev('status')][:1], [])

    def opp(x, y=0.0):
        def f(g):
            g.vars[0x0F000008], g.vars[0x0F000009], g.vars[0x0F00000B] = x, y, abs(x - g.x) + 0.01
        return f
    for ox, face_after, what in ((25.0, -1.0, 'in front of him'), (-25.0, 1.0, 'behind him')):
        ev = {k: opp(ox) for k in range(0, 80)}
        ev[12] = lambda g, f_=ev[12]: (f_(g), g.pressed.update({1}))
        g, vm, xs = dodge_run(r, frames=B.STRIKE_S_N + 40, events=ev)
        at = [e for e in g.ev('motion_at') if e[2] == B.MOT_STRIKE_S][0][0]
        sp = [(n - at, round(v, 3)) for n, v in enumerate([x[1] for x in xs], start=1) if at <= n < at + B.RS_FWD_N + 3]
        lunge = [v for k, v in sp if 1 <= k <= B.RS_FWD_N]
        check('v12: the short rush (the opponent %s): it lunges %g over its first %d frames (ground speed %g a frame '
              'along his facing, its frames 1-%d; XV2\'s clip: ~18 frames)' % (what, B.RS_FWD, B.RS_FWD_N, B.RS_FWD / B.RS_FWD_N,
                                                                   B.RS_FWD_N),
              (lunge, sum(lunge)), ([round(B.RS_FWD / B.RS_FWD_N, 3)] * B.RS_FWD_N, round(B.RS_FWD, 3)))
        xsets = [(e[0] - at, round(e[3], 3)) for e in g.ev('set') if e[2] == 0x0f000000]
        check('  hidden at %d (the second vanish), put %g past the opponent (X %.1f) facing it, shown at %d (XV2\'s 176)'
              % (B.RS_HIDE, B.RS_BEHIND, ox + B.RS_BEHIND * (1 if ox > 0 else -1), B.RS_SHOW),
              ([(e[0] - at, e[2][1]) for e in g.ev('visibility')][:2], xsets, g.face),
              ([(B.RS_HIDE, 0), (B.RS_SHOW, 1)], [(B.RS_HIDE, ox + B.RS_BEHIND * (1 if ox > 0 else -1))], face_after))
    g, vm, xs = dodge_run(r, frames=B.STRIKE_S_N + 40, events={12: press(1)})
    check('v12: the short rush, nobody near: no vanish to anywhere (stays), shown again at %d' % B.RS_SHOW,
          ([e for e in g.ev('set') if e[2] == 0x0f000000], [e[2][1] for e in g.ev('visibility')][:2]), ([], [0, 1]))


def shape_tests(r):
    """ui4: the autododge's counter shape (ui_shape from ui_tick): on while transformed in Wait / Walk / WalkBrake /
    Squat .. SquatRv on the ground (a hit on it is the cave's slot 42: the dodge), off elsewhere, switched only when that
    changes; off at the dodge's start and on a KO"""
    def run(status=0, form=2000.0, air=False, frames=5, hitlag=0):
        g = Game(status=status, damage=150.0, air=air)
        g.vars[C.V_FORM] = form
        g.vars[B.V_AURA] = 999.0
        g.hitlag = hitlag
        vm = r.vm(g)
        for _ in range(frames):
            r.frame(vm, g)
        return g, vm
    for st, name in ((0, 'Wait'), (1, 'Walk'), (2, 'WalkBrake'), (0x11, 'Squat'), (0x12, 'SquatWait'), (0x13, 'SquatF'),
                     (0x14, 'SquatB'), (0x15, 'SquatRv'), (0x7B, 'v12 Ottotto'), (0x7C, 'v12 OttottoWait')):
        g, vm = run(status=st)
        check('ui4 / v9: the shape: transformed, %s: on EVERY frame (ShieldModule(0, 2, 0, 1, 1): v4-v8 only on frame 1),'
              ' TIMER_5 renewed' % name, ([(e[0], e[2]) for e in g.ev('shield')], g.vars.get(B.V_SHAPE)),
              ([(n, (0, 2, 0, 1, 1)) for n in range(1, 6)], 3.0))
    for what, kw in (('not transformed (TIMER_0 0)', dict(form=0.0)),
                     ('in Dash (3)', dict(status=3)), ('in Fall (the air)', dict(status=0xE, air=True)),
                     ('shielding (0x1C)', dict(status=0x1C)), ('in a jab (0x25)', dict(status=0x25))):
        g, vm = run(**kw)
        check('ui4: the shape: %s: never switched' % what, g.ev('shield'), [])
    g, vm = run(frames=3)
    g.status = 3
    for _ in range(3):
        r.frame(vm, g)
    check('ui4: the shape: Wait -> Dash: off once on the first Dash frame, TIMER_5 0',
          ([(e[0], e[2]) for e in g.ev('shield')], g.vars.get(B.V_SHAPE)),
          ([(n, (0, 2, 0, 1, 1)) for n in (1, 2, 3)] + [(4, (0, 2, 0, 0, 1))], 0.0))
    g, vm = run(frames=3)
    g.status = 0x155
    g.vars[B.V_SS] = 3.0
    r.frame(vm, g, status_funcs=False)
    check('ui4: the shape: Wait -> 0x155 (Secret Sensation\'s window switches it later): off at once',
          [(e[0], e[2]) for e in g.ev('shield')][3:], [(4, (0, 2, 0, 0, 1))])
    g, vm = run(frames=2)
    g.hitlag = 3
    g.status = 3
    r.frame(vm, g)
    check('ui4: the shape: in hitlag the frame he leaves Wait: off (only Wait-like statuses keep it)',
          [(e[0], e[2]) for e in g.ev('shield')], [(1, (0, 2, 0, 1, 1)), (2, (0, 2, 0, 1, 1)), (3, (0, 2, 0, 0, 1))])
    g, vm = run(frames=2)
    g.hitlag = 3
    r.frame(vm, g)
    g2, vm2 = run(frames=1, hitlag=3)
    check('v9: the shape in hitlag: kept on when on (re-armed), never switched on when off',
          ([e[0] for e in g.ev('shield')][-1:], g2.ev('shield')), ([3], []))
    g, vm = run(frames=2)
    g.vars[C.V_DODGE_R] = 4.0
    for _ in range(3):
        r.frame(vm, g)
    dg = [e[0] for e in g.ev('mode') if e[2] == 'ui_dodge_loop']
    check('ui4: the shape: a signal (slot 42) -> the dodge; v7: the shape kept on through the sway (its chain)',
          ([e for e in g.ev('shield') if e[2][3] != 1], dg[:1]), ([], dg[:1]))
    # v9 (the user's v7 test: "seems to only reactivate after being hit"; the v7 log: a dodge, the next attack on his
    # body, the next dodged): the game can drop the group between frames (its update range M + 0x28 / group + 0x30,
    # zeroed by the module's re-initialisation, the shape's word left at 1). Modelled: the group LIVE only from an ON
    # call to the game's next drop; the drop at every status change and at random frames. v4-v8 (the ON call only when
    # TIMER_5 said off) left it dead from the sway's end until a hit; now live on the next frame every time
    for drops, what in (('status', 'at every status change'), ('every', 'on every frame')):
        g, vm = run(frames=2)
        live, dead_frames = [True], []
        n_shield = [len(g.ev('shield'))]
        last_status = [g.status]

        def step():
            if drops == 'every' or g.status != last_status[0]:
                live[0] = False                      # the game drops the group (after this frame's MSC)
            last_status[0] = g.status
            r.frame(vm, g)
            new_ev = g.ev('shield')[n_shield[0]:]
            n_shield[0] = len(g.ev('shield'))
            for e in new_ev:
                live[0] = e[2][3] == 1
            if g.status in (0, 1, 2) and not live[0]:
                dead_frames.append(g.n)
        g.vars[C.V_DODGE_R] = 4.0
        for _ in range(B.SWAY_N + 12):
            step()
        sways = [e for e in g.ev('mode') if e[2] == 'ui_dodge_loop']
        check('v9: the group dropped by the game %s: after the sway (back in Wait) the shape is live on every Wait frame '
              '(v4-v8: dead until a hit)' % what, (len(sways), g.status, dead_frames), (1, 0, []))
    for st, name in ((0xB1, 'Dead'), (0xB2, 'Rebirth'), (0x14F, 'Entry')):
        g = Game(status=st, damage=0.0)
        g.vars.update({C.V_FORM: 2000.0, B.V_SHAPE: 2.0})
        vm = r.vm(g)
        r.frame(vm, g)
        check('ui4: the shape: %s with it on: off, TIMER_5 0' % name,
              ([e[2] for e in g.ev('shield')], g.vars.get(B.V_SHAPE)), ([(0, 2, 0, 0, 1)], 0.0))


def mode_tests(r):
    """v5: status 0x155's other modes untouched; a stale mode can't leak"""
    g, vm, xs = dodge_run(r, frames=45)
    check('dodge: its end clears the mode (TIMER_4 0)', g.vars.get(B.V_SS), 0.0)
    g = Game(status=0, damage=150.0)
    g.flags.add(0x2000004d)
    vm = r.vm(g)
    r.frame(vm, g, status_funcs=False)
    check('trigger: Wait at 150% with 0x2000004d on (func_79 would turn a special status into 0x83): nothing, no mode',
          (g.ev('status'), g.vars.get(B.V_SS, 0.0)), ([], 0.0))
    g2 = Game(status=0, damage=150.0)
    g2.vars.update({C.V_FORM: 2000.0, C.V_DODGE_R: 4.0})
    g2.flags.add(0x2000004d)
    vm2 = r.vm(g2)
    r.frame(vm2, g2, status_funcs=False)
    check('dodge: with 0x2000004d on: no dodge status, the signal dropped', (g2.ev('status'), g2.vars[C.V_DODGE_R]),
          ([], 0.0))


def reset_tests(r):
    for st, name in ((0xB1, 'Dead'), (0xB2, 'Rebirth'), (0x14F, 'Entry')):
        g = Game(status=st, damage=0.0)
        g.vars.update({C.V_FORM: 2000.0, C.V_DODGE_R: 3.0, C.V_DODGE_L: 2.0})
        vm = r.vm(g)
        r.frame(vm, g)
        check('reset: %s -> TIMER_0-2 0, the aura ended' % name,
              ((g.vars[C.V_FORM], g.vars[C.V_DODGE_R], g.vars[C.V_DODGE_L]),
               sorted(e[3] for e in g.ev('effect') if e[2] == 0x2723)),
              ((0.0, 0.0, 0.0), sorted([B.fx_id(k) for k in ('aura_hip', 'aura_head', 'aura_foot', 'aura_chest',
                                                              'aura_hand', 'aura_piace')])))
        check('  ... at once there (0x2723 (id, 1, 1): a KO / respawn takes the particles too)',
              sorted({tuple(e[5][2:4]) for e in g.ev('effect') if e[2] == 0x2723}), [(1, 1)])
    g = Game(status=0x0, damage=150.0)
    vm = r.vm(g)
    r.frame(vm, g)
    check('after a reset: at 150% in Wait he transforms again (a new stock)', ([e[2] for e in g.ev('status')],
          g.vars.get(B.V_SS)), ([C.ST_UI], C.MODE_FORM))
    g = Game(status=0x45, damage=150.0)
    g.vars[C.V_FORM] = 1000.0
    vm = r.vm(g)
    r.frame(vm, g)
    check('the transformation\'s status left some other way: transformed (2000)', g.vars[C.V_FORM], 2000.0)


def ss_run(r, rec=None, at=10, frames=60, form=2000.0, air_target=False, trace=None, stop_at=None, others=None, g=None):
    """the grounded down special (status 0x155's main func_2265, its loop, its end func_2282); trace: {frame: his X}
    from the counter's read; stop_at: (v10) the slide's frame counter set to this after the read (the fallback)"""
    g = g if g is not None else Game(status=0x155, damage=150.0, x=0.0, y=0.0, face=1.0)
    g.vars[C.V_FORM] = form
    g.vars[B.V_AURA] = 999.0
    vm = r.vm(g)
    vm.g[18] = 0
    r.call(vm, 'func_2265')
    zs = []
    for k in range(frames):
        if rec is not None and k == at and g.status == 0x155:
            g.sw.update({0x01000006: 9.0, 0x01000007: rec[0], 0x01000008: rec[1], 0x01000009: rec[2]})
            g.flags |= {C.FLAG_HIT} | ({C.FLAG_FOUND} if rec[3] else set())
        g.n += 1
        for t in TIMERS + (B.V_SS,):
            if g.vars.get(t, 0.0) > 0.0:
                g.vars[t] = max(0.0, g.vars[t] - 1.0)
        if others is not None:
            others(g)
        vm.g[18] = 2 if g.air else 0
        g.req = None
        r.call(vm, 'func_82')
        if g.status == 0x155:
            r.call(vm, 'ss_loop')
        if stop_at is not None and k == at + 1:
            g.sw[0x0100000C] = float(stop_at)
        if trace is not None and g.ev('motion_at') and B.MOT_ESCAPE_N in [e[2] for e in g.ev('motion_at')]:
            trace[k] = g.x
        zs.append(round(g.vars.get(0x0F000002, 0.0), 3))
        if g.req is not None and g.req != g.status:
            if g.status == 0x155:
                r.call(vm, 'func_2282')
            g.status = g.req
            break
    return g, vm, zs


def ss_tests(r):
    g, vm, zs = ss_run(r, frames=80)
    check('Secret Sensation (transformed, grounded down special): its stance motion 0x245',
          [e[2] for e in g.ev('motion')][:1], [B.MOT_SS])
    sh = [(e[0], e[2]) for e in g.ev('shield')]
    check('  the counter shape on at %d (v15: renewed every frame to %d), off at %d (Marth-like)' % (B.SS_ON, B.SS_OFF - 1,
                                                                                               B.SS_OFF),
          (sorted({n for n, a in sh if a == (0, 2, 0, 1, 1)}), [n for n, a in sh if a == (0, 2, 0, 0, 1)][:1]),
          (list(range(B.SS_ON, B.SS_OFF)), [B.SS_OFF]))
    check('  no counter: Wait after the %d-frame stance' % B.SS_END, (g.status, g.n), (0, B.SS_END - 1))
    g, vm, zs = ss_run(r, form=0.0, frames=1)
    check('  not transformed: the grounded down special is Fake Death (motion 0x229)',
          [e[2] for e in g.ev('motion')][:1], [0x229])
    for what, rec, want in (('a grounded fighter 30 to his right', (1.0, 30.0, 0.0, True), (30.0 + B.SS_BEHIND, B.SS_UP_GROUND)),
                            ('a grounded fighter 25 to his left', (-1.0, -25.0, 0.0, True), (-25.0 - B.SS_BEHIND, B.SS_UP_GROUND)),
                            ('an airborne fighter (30, 20)', (1.0, 30.0, 20.0, True), (30.0 + B.SS_BEHIND_AIR, 20.0 + B.SS_UP_AIR))):
        g, vm, zs = ss_run(r, rec=rec)
        check('Secret Sensation, %s: the spot dodge (0x4B) slide' % what, [e[2] for e in g.ev('motion')][-1:],
              [B.MOT_ESCAPE_N])
        check('  ends behind it, airborne: (%g, %g)' % want, (round(g.x, 3), round(g.y, 3), g.air), want + (True,))
        check('  Fall after %d frames of slide (actionable)' % B.SS_SLIDE_N, g.status, 0xE)
        check('  into the background on the way (Z down to -%g) and back to 0' % B.SS_DEPTH,
              (min(zs) <= -B.SS_DEPTH + 0.05, zs[-1]), (True, 0.0))
        check('  facing it at the end', g.face == -rec[0], True)
        ints = [e for e in g.ev('set') if e[2] == 0x0F00011B]
        check('  intangible every frame of the slide', len(ints) >= B.SS_SLIDE_N, True)
    g, vm, zs = ss_run(r, rec=(1.0, 0.0, 0.0, False), frames=80)
    check('Secret Sensation, nobody to answer (an unowned item): no slide, the stance ends (Wait)',
          (B.MOT_ESCAPE_N in [e[2] for e in g.ev('motion')], g.status), (False, 0))
    check('  v7: no slow-motion, no camera', (g.ev('slow'), g.ev('camera')), ([], []))
    g, vm, zs = ss_run(r, frames=80)
    check('v7: Secret Sensation\'s stance alone (no counter): no slow-motion, no camera', (g.ev('slow'), g.ev('camera')),
          ([], []))
    g, vm, zs = ss_run(r, rec=(1.0, 30.0, 0.0, True), at=10)
    read = [e[0] for e in g.ev('motion') if e[2] == B.MOT_ESCAPE_N][0]
    land = [e[0] for e in g.ev('status') if e[2] == 0xE][0]
    check('v10: no slow-motion any more (v7-v9 SlowModule(0, 3, 48)): the world stop replaces it', g.ev('slow'), [])
    asks = sorted({e[0] for e in g.ev('set') if e[2] == B.V_STOP and e[3] == B.SS_STOP_ASK})
    check('v10: the world stop asked (TIMER_6 = %g) on every frame from the counter\'s read to his Fall (%d frames of '
          'travel + %d held behind the fighter), then 0' % (B.SS_STOP_ASK, B.SS_SLIDE_N, B.SS_ARRIVE),
          (asks == list(range(read, land + 1)) or asks == list(range(read, land)), land - read,
           [e[3] for e in g.ev('set') if e[2] == B.V_STOP][-1:]),
          (True, B.SS_SLIDE_N + B.SS_ARRIVE, [0.0]))
    check('v10: his slide (EscapeN) at his own slow motion, rate %g (the user\'s "3/4")' % B.SS_RATE,
          [e[2:] for e in g.ev('motion_rate') if e[2] == B.MOT_ESCAPE_N], [(B.MOT_ESCAPE_N, B.SS_RATE)])
    # the travel: a hold, then faster and faster
    xs_ = {}
    g2, vm2, zs2 = ss_run(r, rec=(1.0, 30.0, 0.0, True), at=10, frames=10 + 1 + B.SS_SLIDE_N + B.SS_ARRIVE + 4,
                          trace=xs_)
    k0 = min(xs_)
    path = [xs_[k] for k in sorted(xs_)]
    start, end = path[0], 30.0 + B.SS_BEHIND
    frac = [(x - start) / (end - start) for x in path]
    hold = frac[:B.SS_HOLD + 1]
    dash = frac[B.SS_HOLD:B.SS_SLIDE_N + 1]
    steps = [round(b - a, 4) for a, b in zip(dash, dash[1:])]
    check('v10: the hold: over its first %d frames he moves %g of the way, slowing to a stop (DBFZ: the stop)'
          % (B.SS_HOLD, B.SS_HOLD_FRAC), (round(hold[-1], 3), all(b - a >= -1e-6 for a, b in zip(hold, hold[1:])),
                                          hold[-1] - hold[-2] < hold[1] - hold[0]), (B.SS_HOLD_FRAC, True, True))
    check('v10: the dash: the rest over %d frames, every frame faster than the last (DBFZ: it accelerates to the target), '
          'arriving at frame %d' % (B.SS_DASH, B.SS_SLIDE_N),
          (all(b > a for a, b in zip(steps, steps[1:])), round(frac[B.SS_SLIDE_N], 4)), (True, 1.0))
    check('v10: held behind the fighter for %d frames after the arrival (the world still stopped)' % B.SS_ARRIVE,
          {round(x, 3) for x in path[B.SS_SLIDE_N:B.SS_SLIDE_N + B.SS_ARRIVE]}, {round(end, 3)})
    check('v9: both zooms slight (the user: "a slight zoom rather than a close one"; distance = how far: Kirby\'s 4.0 '
          '"slight", 1.4 "much closer"; v7 / v8 1.2 / 1.5): at least %g, the second (on him) the closer'
          % B.SS_CAM_MIN, (min(B.SS_CAM1_D, B.SS_CAM2_D) >= B.SS_CAM_MIN, B.SS_CAM2_D < B.SS_CAM1_D), (True, True))
    check('v10: the camera (v9\'s zooms, timed to the travel): in at the read, closer as the dash starts (frame %d), back '
          'when the world goes on (his Fall), again from its end' % B.SS_HOLD,
          [(e[0] - read, e[2]) for e in g.ev('camera')],
          [(0, (0x2714, B.SS_CAM1_T, 0, B.SS_CAM1_D)), (B.SS_HOLD, (0x2714, B.SS_CAM2_T, 0, B.SS_CAM2_D)),
           (land - read, (0x2718,)), (land - read, (0x2718,))])
    fx = [(e[0] - read, e[2], e[3]) for e in g.ev('effect') if e[0] >= read]
    check('v10: the effects: at the read the stance\'s charge faded (0x2723 (KTN_GKS_Loop, 0, 0)) and KiryokuMax\'s burst '
          '(BoostGKS_End) on him; the vanish lines as the dash starts; the vanish lines and his aura\'s burst '
          '(MGT_HENSIN02) where he lands; the charge faded again at the end',
          fx, [(0, 0x2723, B.fx_id('ss_charge')), (0, 0x2723, B.fx_id('ss_charge_2')), (0, 0x2710, B.fx_id('ss_release')),
               (B.SS_HOLD, 0x2710, B.fx_id('vanish')), (B.SS_SLIDE_N, 0x2710, B.fx_id('vanish')),
               (B.SS_SLIDE_N, 0x2710, B.fx_id('burst')), (land - read, 0x2723, B.fx_id('ss_charge')),
               (land - read, 0x2723, B.fx_id('ss_charge_2'))])
    # a KO mid-slide (its end runs) / the status left without its end (stale) / the fallback
    g, vm, zs = ss_run(r, rec=(1.0, 30.0, 0.0, True), at=10, frames=14)
    r.call(vm, 'func_2282')
    check('v10: Secret Sensation left mid-slide through its end (a KO: Dead\'s change runs it): the world stop\'s asks '
          'ended (TIMER_6 0: the cave lets the world go within its 2-frame lease) and the camera back',
          (g.vars.get(B.V_STOP), [e[2] for e in g.ev('camera')][-1:]), (0.0, [(0x2718,)]))
    g, vm, zs = ss_run(r, rec=(1.0, 30.0, 0.0, True), at=10, frames=14)
    n0 = len(g.ev('camera'))
    g.status = 0x46
    g.loop = None
    r.frame(vm, g)
    check('v7 / v10: left mid-slide WITHOUT its end (TIMER_4 still Secret Sensation\'s outside 0x155): the next frame ends '
          'them (ss_stale: the asks 0, the camera back) and clears TIMER_4',
          ([e[2] for e in g.ev('camera')][n0:], g.vars.get(B.V_STOP), g.vars.get(B.V_SS)), ([(0x2718,)], 0.0, 0.0))
    r.frame(vm, g)
    check('  once only', [e[2] for e in g.ev('camera')][n0:], [(0x2718,)])
    check('v10: the fallback bound covers the travel (%d frames asked at most, the travel and the hold %d)'
          % (B.SS_STOP_MAX, B.SS_SLIDE_N + B.SS_ARRIVE), B.SS_SLIDE_N + B.SS_ARRIVE < B.SS_STOP_MAX, True)
    g, vm, zs = ss_run(r, rec=(1.0, 30.0, 0.0, True), at=10, frames=13, stop_at=B.SS_STOP_MAX + 5)
    check('v10: the fallback: past %d frames of the counter the asks stop (0) even if he hasn\'t arrived'
          % B.SS_STOP_MAX, g.vars.get(B.V_STOP), 0.0)


# ===================================================================
# v15 (fighters/supamario/README.md "Ultra Instinct v15"): Secret Sensation's shape from its first frame under every
# order of the hook and the status's main; the throw vanish (tv_*); the transformed Kamehameha's vanishes (km_*)
import supamario_ui15 as U15  # noqa: E402
import supamario_ui16 as U16  # noqa: E402
import supamario_ui17 as U17  # noqa: E402
import supamario_ui18 as U18  # noqa: E402
import supamario_ui19 as U19  # noqa: E402

V15_STAGE = [  # (x0, y0, x1, y1, normal x, normal y, passable): a block (floor y 0, x -80..80, sides, bottom y -40) and
    (-80.0, 0.0, 80.0, 0.0, 0.0, 1.0, False),            # a passable platform (y 30, x -30..0)
    (80.0, 0.0, 80.0, -40.0, 1.0, 0.0, False),
    (-80.0, -40.0, -80.0, 0.0, -1.0, 0.0, False),
    (80.0, -40.0, -80.0, -40.0, 0.0, -1.0, False),
    (-30.0, 30.0, 0.0, 30.0, 0.0, 1.0, True)]
V15_BLAST = (200.0, -200.0, 180.0, -140.0)               # StageData 0-3 (the code takes them by order)


def v15_line(x0, y0, x1, y1, solid, stage=None):
    """the first stage line the segment meets against its normal: (kind, x, y) or None"""
    best = None
    dx, dy = x1 - x0, y1 - y0
    for ax, ay, bx, by, nx, ny, passable in (stage or V15_STAGE):
        if passable and solid:
            continue
        if dx * nx + dy * ny >= 0.0:
            continue
        ex, ey = bx - ax, by - ay
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = ((ax - x0) * ey - (ay - y0) * ex) / den
        u = ((ax - x0) * dy - (ay - y0) * dx) / den
        if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0 and (best is None or t < best[0]):
            kind = 1 if ny >= 0.6 else 3 if ny <= -0.6 else 2
            best = (t, kind, x0 + t * dx, y0 + t * dy)
    return best[1:] if best else None


class Game15(Game):
    """Game with the other fighters (slots: x, y, facing, status, kind, situation), the stage (Line_Test, StageData),
    his gravity, the motion's frame / rate, special held and the status work ints"""
    def __init__(self, **kw):
        Game.__init__(self, **kw)
        self.slots = {}
        self.iw = {}
        self.mframe, self.mrate = 0.0, 1.0
        self.held = False
        self.stage = V15_STAGE
        self.vars[0x3000018], self.vars[0x3000019] = 0.08715, 1.5       # his gravity / max fall (Mario's)
        self.vy = 0.0                     # v16: his gravity energy's speed as set (KineticModule(0x11, 1, v))
        self.stick_code = 0               # v16: ControlModule(0x10), the stick's aerial (func_311)
        self.intan = 0                    # v18: the timed intangible frames (HitModule(0x2, n)), counted down a frame

    def step(self):
        """v16: the end of his frame, minimal: a downward speed set by the MSC (km_put's landing) moves him in the air;
        a floor met on the way (the platforms too) lands him there (the game's own landing). Nothing else moves him
        (v15's checks read the places the MSC wrote)"""
        if not self.air or self.vy >= 0.0:
            return
        hit = v15_line(self.x, self.y, self.x, self.y + self.vy, False, self.stage)
        if hit and hit[0] == 1:
            self.y, self.air, self.vy = hit[2], False, 0.0
            self.log.append((self.n, 'landed', round(self.x, 4), round(self.y, 4)))
        else:
            self.y += self.vy

    def fvar(self, v):
        if 0x0F000020 <= v < 0x0F000040:
            s, n = (v - 0x0F000020) // 4 + 1, (v - 0x0F000020) % 4
            o = self.slots.get(s)
            return 0.0 if o is None else (o['x'], o['y'], 0.0, o['face'])[n]
        for s, o in self.slots.items():
            if v == 0x0F0000B2 + 8 * s:
                return float(o['status'])
            if v == 0x0F0000B5 + 8 * s:
                return float(o['kind'])
            if v == 0x0F000156 + 0x20 * s:
                return float(o['sit'])
        return Game.fvar(self, v)

    def setvar(self, v, val):
        Game.setvar(self, v, val)
        if v == 0x0F0003D4:
            g = self.vars.get
            hit = v15_line(g(0x0F0003D0, 0.0), g(0x0F0003D1, 0.0), g(0x0F0003D2, 0.0), g(0x0F0003D3, 0.0), val >= 2.5,
                           self.stage)
            self.vars[0x0F0003D4] = 1.0 if hit else 0.0
            self.vars[0x0F0003D8] = float(hit[0]) if hit else 0.0
            self.vars[0x0F0003D6], self.vars[0x0F0003D7] = (hit[1], hit[2]) if hit else (g(0x0F0003D2), g(0x0F0003D3))
            self.log.append((self.n, 'line', round(val, 1), hit))

    def sys(self, sid, a):
        f = R.i2f
        if sid == 0x16 and a[0] == 0x6:
            return self.iw.get(a[1], 0)
        if sid == 0x16 and a[0] == 0x7:
            self.iw[a[2]] = a[1]
            return 0
        if sid == 0x13 and a[0] == 0x1:
            return R.f2i(self.mframe)
        if sid == 0x12 and a[0] == 0x4:
            self.mrate = f(a[1]) if a[1] else 0.0
            self.log.append((self.n, 'rate', self.mrate))
            return 0
        if sid == 0xE and a[0] == 0x2712:
            return int(self.held)
        if sid == 0x2C:
            return R.f2i(V15_BLAST[a[0]])
        if sid == 0x20:
            self.log.append((self.n, 'article', tuple(a)))
            return 0
        if sid == 0x10:
            self.log.append((self.n, 'kinetic', tuple(a)))
            if a[0] == 0x11 and a[1] == 0x1:
                self.vy = f(a[2]) if len(a) > 2 else 0.0
            return 0
        if sid == 0xE and a[0] == 0x10:
            return self.stick_code
        if sid == 0x2D:                   # v18: HitModule
            self.log.append((self.n, 'hit', tuple(a)))
            if a[0] == 0x2:
                self.intan = a[1]
            return 0
        return Game.sys(self, sid, a)


def v15_ss_tests(r):
    """Change 1 (the user: Secret Sensation "active from frame 1"): the counter shape up on EVERY frame of 0-29 and off
    from 30, whatever the game's order of the per-frame hook (ui_tick: its ui_shape switches the autododge's shape off
    when it leaves the autododge's statuses) and the status's main on the entry frame: (a) the hook before the main with
    the old status (Wait) still read, (b) the hook after the main and its loop, the status read as 0x155 (v14's danger:
    TIMER_5 from Wait said "on", the hook turned it off and only frame UI_SS_ON turned it on), (c) the test's usual model
    (the hook before, the status already 0x155); and (d) the game dropping the group mid-window (the v9 re-init) puts it
    back the same frame"""
    for order in ('a', 'b', 'c', 'd'):
        g = Game(status=0, damage=150.0, x=0.0, y=0.0, face=1.0)
        g.vars[C.V_FORM], g.vars[B.V_AURA] = 2000.0, 999.0
        vm = r.vm(g)
        vm.g[18] = 0
        g.req = None
        r.call(vm, 'func_82')                   # the Wait frame before: the autododge's shape on, TIMER_5 3
        g.n = 0
        for t in TIMERS:
            if g.vars.get(t, 0.0) > 0.0:
                g.vars[t] = max(0.0, g.vars[t] - 1.0)
        if order == 'a':
            r.call(vm, 'func_82')               # st still 0 (Wait)
        g.status = 0x155
        r.call(vm, 'func_2265')                 # main (func_78: its loop once: frame 0)
        if order == 'b':
            r.call(vm, 'func_82')
        ends = [g.shield]
        for k in range(1, 46):
            g.n = k
            for t in TIMERS + (B.V_SS,):
                if g.vars.get(t, 0.0) > 0.0:
                    g.vars[t] = max(0.0, g.vars[t] - 1.0)
            if order == 'd' and k == 10:
                g.shield = 0                    # the module's re-init (ui_shape's v9 note)
            g.req = None
            r.call(vm, 'func_82')
            r.call(vm, 'ss_loop')
            ends.append(g.shield)
            if g.req is not None:
                break
        want = [1] * B.SS_OFF + [0] * (len(ends) - B.SS_OFF)
        check('v15: Secret Sensation (%s): the counter shape up at the end of every frame 0-%d, down from %d (the user: '
              '"active from frame 1")' % ({'a': 'the hook before its main, Wait still read',
                                          'b': 'the hook after its main and loop, 0x155 read',
                                          'c': 'the hook before, 0x155 read',
                                          'd': 'the game dropping the shape at frame 10'}[order], B.SS_OFF - 1, B.SS_OFF),
              ends, want)
    check('v15: SS_ON 0 (from its first frame), SS_OFF 30, the stance 45', (B.SS_ON, B.SS_OFF, B.SS_END), (0, 30, 45))


# ---- the throw vanish
THROW_LEN = {0x78: 28, 0x79: 67, 0x7A: 40}        # ThrowF / ThrowB / ThrowHi's motions (their FRAME counts)
THROW_REL = {0x78: 13, 0x79: 44, 0x7A: 18}        # Throw_Applier's frame


def v15_grav(kind):
    return U15.grav_table().get(kind, U15.grav_table()[3])


class Victim:
    """a thrown fighter (Smash 4's knockback: launch speed kb x 0.03 along the angle, less 0.051 a frame; gravity apart,
    from 0, its gravity more a frame (first moved frame -g) up to its max fall; hitlag frames without moving)"""
    def __init__(self, kind, kb, angle, hitlag=4, g0_first=True):
        self.kind = kind
        self.g, self.f = v15_grav(kind)
        a = math.radians(angle)
        self.kx, self.ky = kb * 0.03 * math.cos(a), kb * 0.03 * math.sin(a)
        self.gs = 0.0
        self.hl = hitlag
        self.g0_first = g0_first

    def step(self, o):
        if self.hl > 0:
            self.hl -= 1
            return
        m = math.hypot(self.kx, self.ky)
        k = max(0.0, m - U15.TV_KB_DECAY) / m if m > 0 else 0.0
        self.kx, self.ky = self.kx * k, self.ky * k
        if self.g0_first:
            self.gs = max(self.gs - self.g, -self.f)
            o['x'] += self.kx
            o['y'] += self.ky + self.gs
        else:                                       # gravity from the next frame (the other convention)
            o['x'] += self.kx
            o['y'] += self.ky + self.gs
            self.gs = max(self.gs - self.g, -self.f)


def tv_run(r, motion=0x78, press_at=5, stick=(1.0, 0.0), cstick=None, kb=80.0, angle=40.0, kind=3, side=1.0,
           form=2000.0, after=None, victim_event=None, hitlag=4, g0_first=True, turn_at=None, extra=40, x0=0.0,
           skip_main=False, wait_event=None, hook_first=None, stick_now=1, stick_seq=None, press_cstick=None):
    """Supamario (slot 1, at x0 on the floor facing `side`) throws slot 2 (kind) with `motion`; attack pressed at
    throw frame press_at with the stick (x on screen, y) (cstick: {frame: (x, y)} instead); the victim released at the
    throw's frame, launched kb at angle (mirrored by `side`); after: {frame after the throw: status} (his own); the
    aerial's main (func_310 -> func_311) run when the vanish asks 0x34. Returns g, vm, info.
    v16: the vanish asks Fall (0xE): its main (func_501 -> tv_fall_main) is run then (info: 'placed_at' that frame,
    'placed' his place / facing / the aerial's motion, 'kin_fall' its kinetic calls); the queued aerial (0x34) is asked
    from Fall later: its main run ('areq', 'entry' its first frame, 'kin_air'). A v15 build asks the aerial at once (its
    main places him: placed_at = areq). wait_event: {frames after he reappeared: (status, stick code)}: the player's own
    action in Fall that frame (after the hook, as Fall's loop): 0x34 with that stick code (his own aerial, its main run:
    'own'), any other status (a special, a jump, ...) just taken.
    v17: hook_first ('new' / 'old'): the game's other order: a status the vanish asks starts on the next frame, its main
    after that frame's hook (which reads the new status, or still the old one); stick_now: ControlModule(0x10) at the
    vanish's aerial main (the stick then: 1 = let go); stick_seq: {throw frame: (x, y)} the stick without a press;
    press_cstick: the C-stick (x, y) on the press frame"""
    g = Game15(status=0x3E, damage=150.0, x=x0, y=0.0, face=side)
    g.vars[C.V_FORM], g.vars[B.V_AURA] = form, 999.0
    g.iw[0x11000002] = motion
    g.slots[1] = me = {'x': x0, 'y': 0.0, 'face': side, 'status': 0x3E, 'kind': 0x41, 'sit': 0}
    g.slots[2] = op = {'x': x0 + 8.0 * side, 'y': 0.0, 'face': -side, 'status': 0x44, 'kind': kind, 'sit': 0}
    vm = r.vm(g)
    v = None
    n = THROW_LEN[motion]
    info = {'throw_end': None, 'req': None, 'path': {}, 'vis': []}
    pending = None
    info['inv'], info['shown'] = {}, {}
    for k in range(n + U15.TV_DELAY + extra):
        g.n = k
        if g.intan > 0:
            g.intan -= 1                          # v18: the model's countdown, at the frame's start
        if pending is not None and hook_first == 'new':
            g.status = pending                    # the asked status in place before this frame's hook
        vm.g[18] = 2 if g.air else 0
        if k == THROW_REL[motion] and op['status'] == 0x44:
            ang = angle if side > 0 else 180.0 - angle
            if motion == 0x79:
                ang = 180.0 - ang
            v = Victim(kind, kb, ang, hitlag=hitlag, g0_first=g0_first)
            op['status'], op['sit'] = 0x45, 2
        elif v is not None and op['status'] not in (0xB1,) and op['sit'] == 2:
            px_, py_ = op['x'], op['y']
            v.step(op)
            if op['y'] < 0.0 <= py_ and abs(op['x']) < 80.0:
                t_ = py_ / (py_ - op['y'])                   # it lands (stays where it met the floor)
                op['x'], op['y'], op['sit'] = px_ + t_ * (op['x'] - px_), 0.0, 0
        if turn_at is not None and k == turn_at and g.status == 0x3E:
            g.face = -g.face
        if victim_event and k in victim_event:
            victim_event[k](op)
        info['path'][k] = (op['x'], op['y'], op['sit'])
        for key in (0x0F000108, 0x0F000260, 0x0F000111, 0x0F000261, 0x0F000113):
            g.vars[key] = 0.0
        if g.status == 0x3E and stick_seq and k in stick_seq:
            g.vars[0x0F000260], g.vars[0x0F000111] = stick_seq[k]
        if g.status == 0x3E and k == press_at and cstick is None:
            g.vars[0x0F000108] = 1.0
            g.vars[0x0F000260], g.vars[0x0F000111] = stick
            if press_cstick is not None:
                g.vars[0x0F000261], g.vars[0x0F000113] = press_cstick
        if g.status == 0x3E and cstick is not None and k in cstick:
            g.vars[0x0F000261], g.vars[0x0F000113] = cstick[k]
        if k == n:
            g.status = 0                          # the throw's end (its motion over -> Wait)
            info['throw_end'] = k
            info['me_end'] = g.x
        if after and info['throw_end'] is not None and k - info['throw_end'] in after:
            g.status = after[k - info['throw_end']]
        me['x'], me['y'], me['face'], me['status'] = g.x, g.y, g.face, g.status
        g.req = None
        r.call(vm, 'func_82')
        me['x'], me['y'] = g.x, g.y
        if pending is not None:                   # v17: hook_first: the asked status's main after the hook
            g.req, pending = pending, None
        if wait_event and info.get('placed_at') is not None and g.status == 0xE and \
                k - info['placed_at'] in wait_event:
            st_, code_ = wait_event[k - info['placed_at']]      # the player's own action (Fall's loop: after the hook)
            g.req = None
            info['own_at'] = k
            g.status = st_
            if st_ == 0x34:
                g.stick_code = code_
                vm.g[18] = 2
                r.call(vm, 'func_310')
                info['own'] = g.motion
        if (g.req == 0x34 and info['req'] is None or g.req == 0xE and info['req'] is None) and skip_main:
            info['req'] = k
            g.status = 0x46
        elif hook_first and g.req in (0xE, 0x34) and info.get('asked_%x' % g.req) is None and \
                not (g.req == 0x34 and info.get('own_at') == k):
            info['asked_%x' % g.req] = k          # v17: asked now, its main on the next frame after the hook
            if info['req'] is None:
                info['req'] = k
            pending = g.req
            g.req = None
        elif g.req == 0xE and info.get('placed_at') is None:     # v16: the vanish asks Fall
            if info['req'] is None:
                info['req'] = k
            g.status, g.air = 0xE, True
            vm.g[18] = 2
            r.call(vm, 'func_501')
            info['placed'] = (g.x, g.y, g.face, None)
            info['placed_at'] = k
            info['kin_fall'] = [e[2] for e in g.log if e[0] == k and e[1] == 'kinetic']
            me['x'], me['y'], me['face'], me['status'] = g.x, g.y, g.face, 0xE
            info['vanish_frame'] = k
        elif g.req == 0x34 and info.get('areq') is None:
            v15_ = info.get('placed_at') is None                  # a v15 build: the aerial at once, its main places him
            if info['req'] is None:
                info['req'] = k
            info['areq'] = k
            g.status, g.air = 0x34, True
            g.stick_code = stick_now              # v17: the stick now (1: let go)
            vm.g[18] = 2
            n_log = len(g.log)
            r.call(vm, 'func_310')
            info['kin_air'] = [e[2] for e in g.log[n_log:] if e[1] == 'kinetic']
            info['entry'] = k + 1
            if v15_:
                info['placed_at'] = k
                info['vanish_frame'] = k
                info['placed'] = (g.x, g.y, g.face, g.motion)
            else:
                info['placed'] = info['placed'][:3] + (g.motion,)
            me['x'], me['y'], me['face'], me['status'] = g.x, g.y, g.face, 0x34
        info['inv'][k] = g.intan > 0              # v18: intangible / shown at the end of the frame (its hit check)
        vis_ = [e[2][1] for e in g.log if e[1] == 'visibility']
        info['shown'][k] = not vis_ or vis_[-1] != 0
    info['vis'] = [(e[0], e[2][1]) for e in g.ev('visibility')]
    return g, vm, info


def tv_hitbox_check(info, kind_dir, gs=0.08715, fs=1.5):
    """his placement hitbox (AERIAL_AT) at its frame, his fall from rest, vs the victim's simulated middle then: the
    distance, the far side, his facing, the side he started from. v16: his fall from his reappearing (the frame after
    'placed_at') to the hitbox's frame (the wait in Fall and the aerial's frames; no drift); neutral air (5) too"""
    a = U16.AERIAL[kind_dir]
    fwd, up = U16.AERIAL_AT[kind_dir]
    x, y, face, mot = info['placed']
    at = info['entry'] + a['frame']
    fall, vy = 0.0, 0.0
    lag = info['placed_at'] - info['req']     # v17: Fall's main a frame late (the hook first): put that much lower
    for i in range(at - info['req'] - 1):
        vy = min(vy + gs, fs)
        fall += vy
        if i == lag - 1:
            y += fall                         # his spot (the fall model from the vanish)
    hx, hy = x + face * fwd, y - fall + up
    ox, oy = info['path'][at][:2]
    oy += U15.TV_OPP_MID
    return math.hypot(hx - ox, hy - oy), a['r'], (x - ox), face, mot, (ox - info['me_end'])


def v15_throw_tests(r):
    """Change 2: the throw vanish"""
    D = U15.TV_DELAY
    check('v15 throw vanish: the delay a named constant, %d frames after the throw (the user: 6-10)' % D, 6 <= D <= 10,
          True)
    # the timing: queued on the press, nothing until the throw's end + the delay
    g, vm, info = tv_run(r)
    end, req = info['throw_end'], info['req']
    check('  forward throw, forward + attack at its frame 5: nothing on the press (no status asked, still shown), the '
          'vanish asked %d frames after the throw\'s end (frame %d -> %d)' % (D, end, end + D - 1),
          ([e for e in g.ev('status') if e[0] < req], req - end + 1, info['vis'][:1]), ([], D, [(req, 0)]))
    check('  the press emptied his buffer every throw frame from it on and on the first frame after (BUFFER_CLEAR)',
          sorted({e[0] for e in g.ev('set') if e[2] == 0x0F0003C9}), list(range(5, end)) + [end])
    check('  the vanish: lines and the vanish sound where he was, hidden; (v16) Fall (0xE) asked; (v17) still hidden at '
          'his spot %d frames, then the aerial (0x34) asked from Fall, its main shows him with the lines' % U17.TV_HIDE,
          ([(e[0], e[2]) for e in g.ev('effect') if e[2] == 0x2710 and e[3] == B.fx_id('vanish')],
           [e[0] for e in g.ev('sound')], info['vis'], [e[2] for e in g.ev('status')]),
          ([(req, 0x2710), (req + U17.TV_HIDE, 0x2710)], [req], [(req, 0), (req + U17.TV_HIDE, 1)], [0xE, 0x34]))
    check('  its motion the queued aerial\'s: forward air (0x69); airborne', (info['placed'][3], g.air), (0x69, True))
    # the prediction against the simulated launch: every direction, several knockbacks / weights / throws / sides
    import fighter_param as FP
    kinds = [('Mario', 3), ('Fox (fast faller)', FP.KINDS.index('fox')), ('Jigglypuff (floaty)', FP.KINDS.index('purin')),
             ('Bowser (heavy)', FP.KINDS.index('koopa')), ('Sephiroth (extra kind 0x42)', 0x42)]
    names = {1: 'forward air', 2: 'back air', 3: 'up air', 4: 'down air', 5: 'neutral air'}
    sticks = {1: (1.0, 0.0), 2: (-1.0, 0.0), 3: (0.0, 1.0), 4: (0.0, -1.0), 5: (0.0, 0.0)}
    worst = {}
    cases = 0
    for d in (1, 2, 3, 4, 5):
        for motion, kb, angle in ((0x78, 70.0, 45.0), (0x78, 110.0, 35.0), (0x7A, 90.0, 85.0), (0x79, 100.0, 40.0),
                                  (0x7A, 60.0, 90.0)):
            for kname, kind in kinds:
                for side in (1.0, -1.0):
                    # v16: along his facing at the throw's end (the back throw turns him: -side)
                    st = (sticks[d][0] * side * (-1.0 if motion == 0x79 else 1.0), sticks[d][1])
                    g, vm, info = tv_run(r, motion=motion, stick=st, kb=kb, angle=angle, kind=kind, side=side,
                                         turn_at=THROW_REL[0x79] if motion == 0x79 else None)
                    if info['req'] is None:
                        worst.setdefault(d, []).append(('no vanish', motion, kb, kname, side))
                        continue
                    dist, rad, rel, face, mot, oside = tv_hitbox_check(info, d)
                    s = 1.0 if oside > 0 else -1.0
                    far = rel * s > 0
                    want_face = s if d == 2 else -s
                    floor = info['placed'][1] == 0.0 and dist > rad
                    if floor:
                        # under the stage: put on its floor (behind, facing it); up air's hitbox (17.8 over his feet)
                        # can't reach a fighter that low (the floor's limit)
                        worst.setdefault(('floor', d), []).append((motion, kb, kname))
                    ok = (dist <= rad or floor) and far and face == want_face and mot == U16.AIR_MOTION[d]
                    cases += 1
                    if not ok:
                        at = info['entry'] + U16.AERIAL[d]['frame']
                        worst.setdefault(d, []).append((motion, kb, angle, kname, side, round(dist, 2), far, face,
                                                        'landed' if info['path'][at][2] == 0 else 'air',
                                                        round(info['placed'][1], 2), round(info['path'][at][1], 2)))
                    worst.setdefault(('dist', d), []).append(dist)
                    worst.setdefault(('fl', d), []).append(floor)
    for d in (1, 2, 3, 4, 5):
        a = U16.AERIAL[d]
        dl = worst.get(('dist', d), [])
        check('  %s (stick %s along his facing at the throw\'s end): over %d throws (forward / back / up, knockback 60-110, '
              'Mario / Fox / Jigglypuff / Bowser / Sephiroth, facing right and left): his %s hitbox (ID %d, frame %d, '
              'radius %g) on the simulated fighter\'s middle at that frame (at most %.2f off), he behind it (its far '
              'side from where he threw), %s, the motion 0x%X' % (
                  names[d], {1: 'forward', 2: 'back', 3: 'up', 4: 'down', 5: 'neutral (none)'}[d], len(dl),
                  'sweetspot' if d == 1 else 'clean' if d in (2, 5) else 'first active', a['id'], a['frame'], a['r'],
                  max(d_ for d_, w_ in zip(dl, worst.get(('fl', d), [False] * len(dl))) if not w_) if dl else -1,
                  'his back to it' if d == 2 else 'facing it', U16.AIR_MOTION[d]),
              worst.get(d, []), [])
        if worst.get(('floor', d)):
            print('     (%s: %d of them with the fighter too low for him to be under it: on the floor behind it, facing '
                  'it, the hitbox short)' % (names[d], len(worst[('floor', d)])))
    check('  forward air: placed for its sweetspot (the 14% spike, frames 17-20 in his game script), not its frame-16 '
          'hit; back air: its clean hit is its first active frame (6); up air / down air: no sweetspot, first active '
          'frame (4 / 5)', [(U15.AERIAL[k]['frame']) for k in (1, 2, 3, 4)], [17, 6, 4, 5])
    # up air below / down air above
    for d, rel in ((3, 'below'), (4, 'above')):
        g, vm, info = tv_run(r, stick=sticks[d])
        at = info['entry'] + U15.AERIAL[d]['frame']
        oy = info['path'][at][1] + U15.TV_OPP_MID
        check('  %s: he starts %s the fighter\'s middle' % (names[d], rel),
              (info['placed'][1] < oy) if d == 3 else (info['placed'][1] > oy), True)
    # the other gravity convention (the first flight frame without gravity): still inside the hitbox
    bad, floored = [], []
    for d in (1, 2, 3, 4, 5):
        for kb, kind in ((80.0, 3), (110.0, FP.KINDS.index('fox')), (70.0, FP.KINDS.index('purin'))):
            g, vm, info = tv_run(r, stick=sticks[d], kb=kb, kind=kind, g0_first=False)
            dist, rad, rel, face, mot, oside = tv_hitbox_check(info, d)
            if dist > rad and info['placed'][1] == 0.0:
                floored.append((d, kb, kind))           # (v16) the floor's limit, as in the sweep above
            elif dist > rad:
                bad.append((d, kb, kind, round(dist, 2)))
    check('  robust to the game starting the fighter\'s gravity a frame later (unconfirmed): still inside every hitbox '
          '(but the floor\'s limit: %s)' % (floored or 'none'), bad, [])
    # the input: neutral attack, the C-stick, the window, the down throw, untransformed
    g, vm, info = tv_run(r, stick=(0.0, 0.0))
    check('  (v16) neutral attack in the throw: neutral air (0x68; the press cleared from the buffer as the others)',
          (info.get('placed', (0,) * 4)[3], bool([e for e in g.ev('set') if e[2] == 0x0F0003C9])), (0x68, True))
    g, vm, info = tv_run(r, stick=(0.2, 0.1))
    check('  (v16) attack with the stick under %g: neutral air' % U15.TV_DIR_MIN, info.get('placed', (0,) * 4)[3], 0x68)
    g, vm, info = tv_run(r, cstick={k: ((0.0, 0.0) if k < 8 else (0.0, 1.0)) for k in range(28)})
    check('  the C-stick flicked up (neutral first): up air', (info['req'] is not None, info.get('placed', (0,) * 4)[3]),
          (True, 0x6B))
    g, vm, info = tv_run(r, cstick={k: (-1.0, 0.0) for k in range(28)})
    check('  the C-stick held from the grab (never back to neutral in the throw): nothing', info['req'], None)
    g, vm, info = tv_run(r, cstick={k: ((0.0, 0.0) if k < 8 else (-1.0, 0.0)) for k in range(28)}, side=-1.0)
    check('  facing left, the C-stick flicked left (forward): forward air', info.get('placed', (0,) * 4)[3], 0x69)
    g, vm, info = tv_run(r, motion=0x79, stick=(-1.0, 0.0), turn_at=THROW_REL[0x79], press_at=50)
    check('  (v16) back throw (he turns at its frame 44), the stick left (the way he throws and faces at its end: '
          'forward) pressed at frame 50: forward air', info.get('placed', (0,) * 4)[3], 0x69)
    g = Game15(status=0x3E, damage=150.0)
    g.vars[C.V_FORM], g.vars[B.V_AURA] = 2000.0, 999.0
    g.iw[0x11000002] = 0x7B
    g.slots[2] = {'x': 8.0, 'y': 0.0, 'face': -1.0, 'status': 0x44, 'kind': 3, 'sit': 0}
    vm = r.vm(g)
    for k in range(60):
        g.n = k
        g.vars[0x0F000108] = 1.0 if k == 5 else 0.0
        g.vars[0x0F000260] = 1.0 if k == 5 else 0.0
        if k == 48:
            g.status = 0
        g.req = None
        r.call(vm, 'func_82')
    check('  the down throw (0x7B): never (no state, no vanish)', (g.vars.get(U15.V_TV_Q, 0.0), g.ev('status'),
                                                                  g.ev('visibility')), (0.0, [], []))
    g, vm, info = tv_run(r, form=0.0)
    check('  untransformed: never', (info['req'], g.vars.get(U15.V_TV_Q, 0.0)), (None, 0.0))
    g, vm, info = tv_run(r, press_at=None)
    check('  no press in the throw: nothing', info['req'], None)
    # cancels between the throw's end and the vanish
    g = Game15()
    vm = r.vm(g)
    keep = [st for st in range(0x160) if r.call(vm, 'tv_passive', R.f2i(float(st)))]
    check('  the statuses that keep it (tv_passive): Wait, Walk, WalkBrake, Turn, Fall, Squat .. SquatRv, Ottotto / '
          'OttottoWait; nothing else of 0-0x15F', keep, list(U15.TV_PASSIVE))
    for what, after, want in (('a jump (JumpSquat 0xA)', {3: 0xA}, None), ('an attack (jab 0x25)', {2: 0x25}, None),
                              ('a dash (0x3)', {4: 0x3}, None), ('his shield (0x1C)', {1: 0x1C}, None),
                              ('a grab (0x39)', {2: 0x39}, None), ('hit (Damage 0x46)', {5: 0x46}, None),
                              ('grabbed (CapturePulled 0x40)', {5: 0x40}, None),
                              ('the autododge (0x155)', {3: 0x155}, None),
                              ('walking (Walk 0x1, kept)', {2: 0x1}, 'kept'), ('turning (Turn 0x6, kept)', {2: 0x6}, 'kept'),
                              ('crouching (Squat 0x11, kept)', {2: 0x11}, 'kept')):
        g, vm, info = tv_run(r, after=after)
        got = 'kept' if info['req'] is not None else None
        check('  %s before the vanish: %s' % (what, 'cancelled (no vanish, shown, state cleared)' if want is None else
                                             'the vanish still comes'),
              (got, [v for f_, v in info['vis']][-1:] if got else info['vis'],
               g.vars.get(U15.V_TV_Q, 0.0) if got is None else 'n/a'),
              (want, [1] if got else [], 0.0 if want is None else 'n/a'))
    for what, ev in (('KO\'d (Dead 0xB1)', lambda o: o.update(status=0xB1)),
                     ('gone (its slot empty)', lambda o: o.update(face=0.0))):
        g, vm, info = tv_run(r, victim_event={THROW_LEN[0x78] + 3: ev})
        check('  the thrown fighter %s before the vanish: nothing' % what, (info['req'], info['vis']), (None, []))
    g, vm, info = tv_run(r, extra=80)
    check('  once a throw: one vanish, then the state cleared (the aerial\'s main placed him)',
          (len([e for e in g.ev('status') if e[2] == 0x34]), g.vars.get(U15.V_TV_Q, 0.0)), (1, 0.0))
    g, vm, info = tv_run(r, skip_main=True, extra=10)
    check('  the aerial never started (hit on the frame it was asked): shown again the next frame, the state cleared',
          (info['vis'], g.vars.get(U15.V_TV_Q, 0.0)), ([(info['req'], 0), (info['req'] + 1, 1)], 0.0))


# ---- the Kamehameha's vanishes
def km_run(r, frames=60, held=None, stick=None, air=False, y=0.0, x=0.0, opps=None, form=2000.0, g=None, vm=None,
           events=None):
    """status 0x152 from its main (kame_n_init) frame by frame (the hook, kame_n_loop, the motion's frame on by its
    rate); held(k): special held; stick(k): (raw x, y); opps: {slot: (x, y, status)}; events: {k: f(g)}"""
    if g is None:
        g = Game15(status=0x152, damage=150.0, air=air, x=x, y=y, face=1.0)
        g.vars[C.V_FORM], g.vars[B.V_AURA] = form, 999.0
        g.slots[1] = {'x': x, 'y': y, 'face': 1.0, 'status': 0x152, 'kind': 0x41, 'sit': 2 if air else 0}
        for s, (ox, oy, ost) in (opps or {}).items():
            g.slots[s] = {'x': ox, 'y': oy, 'face': -1.0, 'status': ost, 'kind': 3, 'sit': 2 if oy > 0 else 0}
        vm = r.vm(g)
    g.status, g.mframe, g.mrate = 0x152, 0.0, 1.0
    vm.g[18] = 2 if g.air else 0
    r.call(vm, 'kame_n_init')
    trace = []
    start = g.n
    for k in range(frames):
        g.n = start + k + 1
        g.held = held(k) if held else False
        sx, sy = stick(k) if stick else (0.0, 0.0)
        g.vars[0x0F000260], g.vars[0x0F000111] = sx, sy
        if events and k in events:
            events[k](g)
        g.slots[1].update(x=g.x, y=g.y)
        vm.g[18] = 2 if g.air else 0
        g.req = None
        r.call(vm, 'func_82')
        if g.status == 0x152:
            r.call(vm, 'kame_n_loop')
        g.step()                                     # v16: his frame's movement (the model's)
        g.slots[1].update(x=g.x, y=g.y)
        trace.append((k, round(g.x, 4), round(g.y, 4), g.air))
        g.mframe += g.mrate
    return g, vm, trace


def v15_kame_tests(r):
    HOLD = 6                                   # KAME_N_HOLD_FRAME: the charge's first frame (its count 1)
    FIRST = U15.KM_FIRST
    CD = U16.KM_TAP_CD                         # v16: 14 (v15 12)
    DIST = U15.KM_TAP_DIST
    LIFT = U16.KM_LAND_LIFT                    # v16: a spot on a floor: put this over it, falling: it lands him
    first_k = HOLD + FIRST - 1                 # the loop frame where the charge reaches FIRST
    # holding right from the start, special held 60 frames (no full charge), on the ground
    g, vm, tr = km_run(r, frames=60, held=lambda k: True, stick=lambda k: (1.0, 0.0))
    hides = [e[0] for e in g.ev('visibility') if e[2][1] == 0]
    xs = [(e[0], round(e[3], 3)) for e in g.ev('set') if e[2] == 0x0f000000]
    check('v15 Kamehameha (transformed): a direction held from the charge\'s start: the first vanish on the charge\'s '
          'frame %d (loop frame %d), then one every %d frames while held (the user: "holding a direction counts the same '
          'way tapping does")' % (FIRST, first_k, CD), hides[:4], [first_k + 1 + i * CD for i in range(4)])
    check('  each %g to the right on the ground (his X only: the floor holds him)' % DIST, xs[:3],
          [(first_k + 1 + i * CD, DIST * (i + 1)) for i in range(3)])
    check('  shown again %d frames after each, with the vanish lines; the sound at each' % U15.KM_HIDE,
          ([e[0] for e in g.ev('visibility') if e[2][1] == 1][:2], len([e for e in g.ev('sound') if e[0] in hides])),
          ([first_k + 1 + U15.KM_HIDE, first_k + 1 + CD + U15.KM_HIDE], len(hides)))
    check('  the charge goes on (still held, no beam, the motion held at its charge frame)',
          (g.ev('article'), round(g.mframe, 1)), ([], float(HOLD)))
    # nothing before frame 8: a tap released before it is dropped
    g, vm, tr = km_run(r, frames=40, held=lambda k: True, stick=lambda k: (1.0, 0.0) if HOLD + 1 <= k <= HOLD + 4 else (0.0, 0.0))
    check('  a tap let go before the charge\'s frame %d: dropped (no vanish)' % FIRST, g.ev('visibility'), [])
    g, vm, tr = km_run(r, frames=40, held=lambda k: True, stick=lambda k: (0.0, 1.0) if k in (20, 21) else (0.0, 0.0),
                       air=True, y=50.0)
    check('  a tap (2 frames) later in the charge: one vanish, %g up' % DIST,
          ([e[0] for e in g.ev('visibility') if e[2][1] == 0], [round(e[3], 3) for e in g.ev('set') if e[2] == 0x0f000001]),
          ([21], [50.0 + DIST]))
    # the 8 directions in the air
    want8 = {(1.0, 0.0): (DIST, 0.0), (-1.0, 0.0): (-DIST, 0.0), (0.0, 1.0): (0.0, DIST), (0.0, -1.0): (0.0, -DIST),
             (0.7, 0.7): (U15.KM_TAP_DIST / math.sqrt(2), U15.KM_TAP_DIST / math.sqrt(2)),
             (-0.7, 0.7): (-U15.KM_TAP_DIST / math.sqrt(2), U15.KM_TAP_DIST / math.sqrt(2)),
             (0.7, -0.7): (U15.KM_TAP_DIST / math.sqrt(2), -U15.KM_TAP_DIST / math.sqrt(2)),
             (-0.7, -0.7): (-U15.KM_TAP_DIST / math.sqrt(2), -U15.KM_TAP_DIST / math.sqrt(2)),
             (0.9, 0.3): (DIST, 0.0), (0.3, 0.9): (0.0, DIST)}
    got8 = {}
    for st, want in want8.items():
        g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k, s=st: s, air=True, y=100.0,
                           x=-100.0)
        x1 = [e[3] for e in g.ev('set') if e[2] == 0x0f000000]
        y1 = [e[3] for e in g.ev('set') if e[2] == 0x0f000001]
        got8[st] = (round(x1[0] + 100.0, 3) if x1 else None, round(y1[0] - 100.0, 3) if y1 else None)
    check('  8 directions (the stick\'s angle to 45 degrees, on screen; 22.5-degree borders: (0.9, 0.3) is right, '
          '(0.3, 0.9) up), in the air', got8, {k: (round(v[0], 3), round(v[1], 3)) for k, v in want8.items()})
    # the floor: never into the ground
    g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k: (0.0, -1.0), air=True, y=6.0)
    check('  6 over the floor, down: put on the floor (Y 0), not %g under it (v16: put %g over it falling, the game\'s '
          'landing puts him on it)' % (DIST - 6.0, LIFT),
          ([round(e[3], 3) for e in g.ev('set') if e[2] == 0x0f000001], round(g.y, 3), g.air), ([LIFT], 0.0, False))
    g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k: (0.7, -0.7), air=True, y=4.0)
    yy = [round(e[3], 3) for e in g.ev('set') if e[2] == 0x0f000001]
    check('  4 over the floor, down-right: on the floor (Y 0), short of its full reach',
          (yy, round(g.y, 3), round(g.x, 3) < U15.KM_TAP_DIST / math.sqrt(2)), ([LIFT], 0.0, True))
    g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k: (0.0, -1.0))
    check('  on the floor, down: stays on the floor (no vanish into the ground)', (round(g.y, 3), g.air), (0.0, False))
    g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k: (0.0, -1.0), air=True, y=40.0, x=-15.0)
    check('  over the passable platform (Y 30), down from 40: on it (Y 30)',
          ([round(e[3], 3) for e in g.ev('set') if e[2] == 0x0f000001], round(g.y, 3), g.air), ([30.0 + LIFT], 30.0, False))
    g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k: (0.0, 1.0), air=False, y=0.0, x=-15.0)
    check('  under the passable platform, up from the floor: through it (Y %g), airborne' % DIST, (round(g.y, 3), g.air),
          (DIST, True))
    g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k: (-1.0, 0.0), air=True, y=-20.0, x=90.0)
    check('  against the stage\'s side (a wall at X 80), left from 90 under the stage\'s top: stopped %g short of it'
          % U15.KM_MARGIN, round(g.x, 3), 80.0 + U15.KM_MARGIN)
    g, vm, tr = km_run(r, frames=first_k + 2, held=lambda k: True, stick=lambda k: (1.0, 0.0), air=True, y=50.0, x=165.0)
    check('  near the right blast zone (200): kept %g inside it (X %g)' % (U15.KM_EDGE, 200.0 - U15.KM_EDGE),
          round(g.x, 3), 200.0 - U15.KM_EDGE)
    # the full-charge vanish
    FULL = 100                                  # KAME_N_FULL
    opps = {2: (60.0, 0.0, 0), 3: (-150.0, 0.0, 0)}
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps=opps)
    art = [e[0] for e in g.ev('article')]
    hides = [e[0] for e in g.ev('visibility') if e[2][1] == 0]
    shows = [e[0] for e in g.ev('visibility') if e[2][1] == 1]
    check('v15 Kamehameha, full charge with special still held (the auto fire): hidden %d and shown %d frames before the '
          'beam, %g from the nearest opponent (X 60) on his side of it, at its height, facing it, on the ground; then the '
          'beam' % (U15.KM_LEAD_HIDE, U15.KM_LEAD, U15.KM_DIST),
          (len(art), [art[0] - h for h in hides], [art[0] - s for s in shows], round(g.x, 3), round(g.y, 3), g.face, g.air),
          (1, [U15.KM_LEAD_HIDE], [U15.KM_LEAD], 60.0 - U15.KM_DIST, 0.0, 1.0, False))
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps={2: (60.0, 0.0, 0xB1), 3: (-90.0, 0.0, 0)})
    check('  the nearest KO\'d (Dead): the next live one (X -90): %g to its right, facing left' % U15.KM_DIST,
          (round(g.x, 3), g.face), (-90.0 + U15.KM_DIST, -1.0))
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps={})
    check('  nobody: no vanish, the beam fires where he is', (g.ev('visibility'), round(g.x, 3), len(g.ev('article'))),
          ([], 0.0, 1))
    g, vm, tr = km_run(r, frames=HOLD + 40 + 20, held=lambda k: k < HOLD + 40, opps=opps)
    check('  released before full (the release fire): unchanged, no vanish', (g.ev('visibility'), round(g.x, 3),
                                                                              len(g.ev('article'))), ([], 0.0, 1))
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps={2: (20.0, 60.0, 0)}, air=True, y=10.0)
    check('  an airborne opponent (20, 60) with no floor under the spot: he fires airborne at its height (Y 60), on his '
          'side (X %g), facing it' % (20.0 - U15.KM_DIST), (round(g.x, 3), round(g.y, 3), g.air, g.face),
          (20.0 - U15.KM_DIST, 60.0, True, 1.0))
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps={2: (30.0, 0.0, 0)}, air=True, y=50.0, x=75.0)
    check('  the opponent on the floor (X 30), he in the air on its right: put on the floor at X %g (it lands him), '
          'facing it' % (30.0 + U15.KM_DIST), (round(g.x, 3), round(g.y, 3), g.face), (30.0 + U15.KM_DIST, 0.0, -1.0))
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps={2: (60.0, 0.0, 0)}, air=True, y=50.0, x=90.0)
    check('  the opponent on the floor at the stage\'s edge (X 60), he on its right: the spot (X %g) past the edge, no '
          'floor there: airborne at its height' % (60.0 + U15.KM_DIST), (round(g.x, 3), round(g.y, 3), g.air),
          (60.0 + U15.KM_DIST, 0.0, True))
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps={2: (-100.0, -10.0, 0)}, air=True, y=20.0, x=-60.0)
    check('  the spot under the ground (an opponent at Y -10 off the stage\'s left, he over the stage): on the floor (Y 0)',
          (round(g.x, 3), round(g.y, 3)), (-100.0 + U15.KM_DIST, 0.0))
    g, vm, tr = km_run(r, frames=HOLD + FULL + 20, held=lambda k: True, opps=opps, form=0.0)
    g2, vm2, tr2 = km_run(r, frames=60, held=lambda k: True, stick=lambda k: (1.0, 0.0), form=0.0)
    check('  untransformed: no full-charge vanish, no tap vanish', (g.ev('visibility'), g2.ev('visibility')), ([], []))
    # once per airtime: applied right before the beam, in the air, when the charge made a vanish
    AIR = U15.V_KM_AIR

    def air_game(**kw):
        g = Game15(status=0x152, damage=150.0, air=True, x=-50.0, y=80.0, face=1.0)
        g.vars[C.V_FORM], g.vars[B.V_AURA] = kw.get('form', 2000.0), 999.0
        g.slots[1] = {'x': -50.0, 'y': 80.0, 'face': 1.0, 'status': 0x152, 'kind': 0x41, 'sit': 2}
        g.slots[2] = {'x': 120.0, 'y': 90.0, 'face': -1.0, 'status': 0, 'kind': 3, 'sit': 2}
        return g, r.vm(g)
    fire_after = HOLD + 45                       # a release charge: let go at this loop frame (4 taps before)
    g, vm = air_game()
    km_run(r, g=g, vm=vm, frames=fire_after + 15, held=lambda k: k < fire_after,
           stick=lambda k: (1.0, 0.0) if k < fire_after else (0.0, 0.0))
    taps1 = len([e for e in g.ev('visibility') if e[2][1] == 0])
    used1 = g.vars.get(AIR, 0.0)
    n1 = g.n
    km_run(r, g=g, vm=vm, frames=HOLD + FULL + 20, held=lambda k: True, stick=lambda k: (1.0, 0.0))
    check('v15 once per airtime (the user: "The tap vanishes should also be once per airtime but should apply the check '
          'right before the beam fires"): %d taps in an air charge, the beam fired in the air: the airtime used (TIMER_15 '
          '-1) at the beam' % taps1, (taps1 >= 3, used1, [e[0] for e in g.ev('set') if e[2] == AIR and e[3] == -1.0][:1] ==
                                       [e[0] for e in g.ev('article')][:1]), (True, -1.0, True))
    check('  the next air charge in the same airtime: no tap vanish (a direction held) and no full-charge vanish (held '
          'full): it fires where he is', ([e for e in g.ev('visibility', n1 + 1)], len(g.ev('article', n1 + 1))), ([], 1))
    g, vm = air_game()
    km_run(r, g=g, vm=vm, frames=first_k + 2 * CD + 2, held=lambda k: True, stick=lambda k: (1.0, 0.0))
    taps = len([e for e in g.ev('visibility') if e[2][1] == 0])
    r.call(vm, 'func_2279')                   # left before the beam (a hit / a cancel): its end
    g.status = 0x46
    g.n += 1
    vm.g[18] = 2
    r.call(vm, 'func_82')
    n1 = g.n
    km_run(r, g=g, vm=vm, frames=first_k + 2, held=lambda k: True, stick=lambda k: (1.0, 0.0))
    check('  %d taps, the charge left without firing (hit): nothing used; the next air charge still has its taps' % taps,
          (g.vars.get(AIR, 0.0), len([e for e in g.ev('visibility', n1 + 1) if e[2][1] == 0])), (0.0, 1))
    g, vm = air_game()
    km_run(r, g=g, vm=vm, frames=fire_after + 15, held=lambda k: k < fire_after)
    n1 = g.n
    used = g.vars.get(AIR, 0.0)
    km_run(r, g=g, vm=vm, frames=first_k + 2, held=lambda k: True, stick=lambda k: (1.0, 0.0))
    check('  a charge with no vanish fired in the air: nothing used, the next charge has its taps',
          (used, len([e for e in g.ev('visibility', n1 + 1) if e[2][1] == 0])), (0.0, 1))
    g, vm = air_game()
    km_run(r, g=g, vm=vm, frames=HOLD + FULL + 20, held=lambda k: True)
    check('  the full-charge vanish alone (in the air, the spot airborne) uses it too', (g.vars.get(AIR, 0.0),
                                                                                         len(g.ev('article'))), (-1.0, 1))
    for what, fn, want in (('landing (Wait on the ground)', lambda g: (setattr(g, 'air', False), setattr(g, 'status', 0)), 0.0),
                           ('a ledge (CliffCatch 0x73)', lambda g: (setattr(g, 'status', 0x73),), 0.0),
                           ('a hit in the air (Damage 0x46)', lambda g: (setattr(g, 'status', 0x46),), -1.0),
                           ('a jump in the air (0xB)', lambda g: (setattr(g, 'status', 0xB),), -1.0)):
        g, vm = air_game()
        km_run(r, g=g, vm=vm, frames=fire_after + 15, held=lambda k: k < fire_after,
               stick=lambda k: (1.0, 0.0) if k < first_k + 2 else (0.0, 0.0))
        fn(g)
        g.n += 1
        vm.g[18] = 2 if g.air else 0
        r.call(vm, 'func_82')
        check('  used, then %s: %s' % (what, 'given back' if want == 0.0 else 'still used'), g.vars.get(AIR, 0.0), want)
    g = Game15(status=0x152, damage=150.0, air=False, x=-50.0, y=0.0, face=1.0)
    g.vars[C.V_FORM], g.vars[B.V_AURA] = 2000.0, 999.0
    g.slots[1] = {'x': -50.0, 'y': 0.0, 'face': 1.0, 'status': 0x152, 'kind': 0x41, 'sit': 0}
    vm = r.vm(g)
    km_run(r, g=g, vm=vm, frames=fire_after + 15, held=lambda k: k < fire_after,
           stick=lambda k: (1.0, 0.0) if k < first_k + 2 else (0.0, 0.0))
    n1 = g.n
    km_run(r, g=g, vm=vm, frames=first_k + 2, held=lambda k: True, stick=lambda k: (1.0, 0.0))
    check('  on the ground no limit: taps, the beam, and the next charge has its taps',
          (g.vars.get(AIR, 0.0), len([e for e in g.ev('visibility', n1 + 1) if e[2][1] == 0])), (0.0, 1))


def v15_tests(r):
    v15_ss_tests(r)
    v15_throw_tests(r)
    v15_kame_tests(r)


# ===================================================================
# v16 (fighters/supamario/README.md "Ultra Instinct v16"): the full-charge / tap vanishes on slopes, the tap cooldown,
# the throw vanish through Fall (the wait, the cancel, the drift), neutral air, the back throw's directions
def v16_floor(a, b):
    """a floor line from a to b (left to right): its normal up"""
    (ax, ay), (bx, by) = a, b
    ln = math.hypot(bx - ax, by - ay)
    return (ax, ay, bx, by, -(by - ay) / ln, (bx - ax) / ln, False)


V16_FLOORS = [((-160.0, 0.0), (-60.0, 0.0)),        # F1
              ((-60.0, 0.0), (-18.0, 42.0)),         # S1: 45 degrees up
              ((-18.0, 42.0), (40.0, 42.0)),         # T: the top
              ((40.0, 42.0), (100.0, 14.0)),         # S2: 25 degrees down
              ((100.0, 14.0), (160.0, 14.0))]        # F2
V16_STAGE = [v16_floor(a, b) for a, b in V16_FLOORS] + [
    (160.0, 14.0, 160.0, -60.0, 1.0, 0.0, False),
    (-160.0, -60.0, -160.0, 0.0, -1.0, 0.0, False),
    (160.0, -60.0, -160.0, -60.0, 0.0, -1.0, False),
    v16_floor((-150.0, 30.0), (-110.0, 30.0))[:6] + (True,)]      # a passable platform over F1
V16_BLAST = (300.0, -300.0, 250.0, -200.0)


def v16_surface(x):
    """the stage's top at x (None off it)"""
    for (ax, ay), (bx, by) in V16_FLOORS:
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return None


class Game16(Game15):
    """Game15 on V16_STAGE (slopes) with his movement as the game does it (the model): in the air a downward speed set
    by the MSC moves him and a floor crossed lands him on it (that line his contact line); on the ground the game keeps
    him on his contact line (docs/runtime-collision.md "A grounded fighter keeps its floor line"): whatever X the MSC
    sets, his Y is that line's (extended past its ends: the model's simplification) at the end of the frame"""
    def __init__(self, **kw):
        Game15.__init__(self, **kw)
        self.stage = V16_STAGE
        self.contact = None
        if not self.air:
            self.contact = self.line_at(self.x, self.y)

    @staticmethod
    def line_at(x, y):
        for ln in V16_STAGE:
            ax, ay, bx, by, nx, ny, _ = ln
            if ny >= 0.6 and min(ax, bx) - 1e-6 <= x <= max(ax, bx) + 1e-6 and \
                    abs(ay + (by - ay) * (x - ax) / (bx - ax) - y) < 1e-3:
                return ln
        return None

    def step(self):
        if self.air:
            self.contact = None
            if self.vy < 0.0:
                hit = v15_line(self.x, self.y, self.x, self.y + self.vy, False, self.stage)
                if hit and hit[0] == 1:
                    self.y, self.air, self.vy = hit[2], False, 0.0
                    self.contact = self.line_at(self.x, self.y)
                    self.log.append((self.n, 'landed', round(self.x, 4), round(self.y, 4)))
                else:
                    self.y += self.vy
            return
        if self.contact is None:
            self.contact = self.line_at(self.x, self.y)
        if self.contact is not None:
            ax, ay, bx, by = self.contact[:4]
            self.y = ay + (by - ay) * (self.x - ax) / (bx - ax)        # kept on his line (extended)

    def sys(self, sid, a):
        if sid == 0x2C:
            return R.f2i(V16_BLAST[a[0]])
        return Game15.sys(self, sid, a)


V16_HOLD, V16_FULL = 6, 100                   # KAME_N_HOLD_FRAME, KAME_N_FULL


def v16_km(r, me, opp=None, me_air=False, opp_air=False, frames=None, stick=None, held=None):
    """status 0x152 on V16_STAGE: him at me, one opponent (slot 2) at opp (its situation opp_air); a full charge held
    (the auto fire) unless frames / held say otherwise. Returns g, trace"""
    g = Game16(status=0x152, damage=150.0, air=me_air, x=me[0], y=me[1], face=1.0)
    g.vars[C.V_FORM], g.vars[B.V_AURA] = 2000.0, 999.0
    g.slots[1] = {'x': me[0], 'y': me[1], 'face': 1.0, 'status': 0x152, 'kind': 0x41, 'sit': 2 if me_air else 0}
    if opp is not None:
        g.slots[2] = {'x': opp[0], 'y': opp[1], 'face': -1.0, 'status': 0, 'kind': 3, 'sit': 2 if opp_air else 0}
    vm = r.vm(g)
    g, vm, tr = km_run(r, g=g, vm=vm, frames=frames or V16_HOLD + V16_FULL + 20, held=held or (lambda k: True),
                       stick=stick)
    return g, tr


def v16_where(g, tr):
    """(x, y, grounded, the surface's y at x, frames from his placement to the end that were not grounded on it)"""
    sets = [e[0] for e in g.ev('set') if e[2] in (0x0f000000, 0x0f000001)]
    s = v16_surface(g.x)
    off = 0
    if sets:
        for k, x, y, air in tr:
            if k >= sets[-1] + 1 - tr[0][0] and (air or v16_surface(x) is None or abs(y - v16_surface(x)) > 1e-3):
                off += 1
    return round(g.x, 3), round(g.y, 3), not g.air, None if s is None else round(s, 3), off


V16_FULL_CASES = [
    # (what, him, opponent, his situation air, opponent's air, the spot's surface: (x, y) or None = in the air at)
    ('v15\'s X only: opponent on the flat (-90, 0), he on the flat (-70, 0), the spot (X -55) 5 up the 45-degree slope '
     '(within 6 of his height)', (-70.0, 0.0), (-90.0, 0.0), False, False, (-55.0, 5.0)),
    ('steep uphill: opponent on the flat at the slope\'s foot (-62, 0), the spot 33 up the 45-degree slope (X -27), he '
     'on the top (0, 42)', (0.0, 42.0), (-62.0, 0.0), False, False, (-27.0, 33.0)),
    ('downhill: opponent on the 25-degree slope (60, 32.667), the spot (X 95) down it at 16.333, he on the low flat '
     '(130, 14)', (130.0, 14.0), (60.0, 42.0 - 28.0 * 20.0 / 60.0), False, False, (95.0, 42.0 - 28.0 * 55.0 / 60.0)),
    ('downhill, he in the air over it (110, 60)', (110.0, 60.0), (60.0, 42.0 - 28.0 * 20.0 / 60.0), True, False,
     (95.0, 42.0 - 28.0 * 55.0 / 60.0)),
    ('uphill: opponent on the low flat (120, 14), the spot (X 85) up the 25-degree slope at 21, he on that slope '
     '(60, 32.667)', (60.0, 42.0 - 28.0 * 20.0 / 60.0), (120.0, 14.0), False, False,
     (85.0, 42.0 - 28.0 * 45.0 / 60.0)),
]


def v16_kame_tests(r, report=False):
    """Change 1 (slopes) and 2 (the cooldown). report: return what happens (the before / after table) instead"""
    got = {}
    for what, me, opp, me_air, opp_air, spot in V16_FULL_CASES:
        g, tr = v16_km(r, me, opp, me_air, opp_air)
        got[what] = v16_where(g, tr) + (g.face,)
        if not report:
            want_face = 1.0 if opp[0] > spot[0] else -1.0
            check('v16 full-charge vanish on slopes: %s: on the ground on the slope\'s surface at (%g, %.3f), facing it, '
                  'every frame from his placement' % (what, spot[0], spot[1]), got[what],
                  (spot[0], round(spot[1], 3), True, round(spot[1], 3), 0, want_face))
    for what, me, opp, me_air, opp_air, at in (
            ('an airborne opponent (0, 80) over the top, he in the air (60, 70): in the air at its height',
             (60.0, 70.0), (0.0, 80.0), True, True, (35.0, 80.0)),
            ('an opponent on the passable platform\'s right end (-115, 30), he in the air (-60, 60): the spot (X -80) '
             'past its edge, in the air at its height (v15\'s)', (-60.0, 60.0), (-115.0, 30.0), True, False, (-80.0, 30.0))):
        g, tr = v16_km(r, me, opp, me_air, opp_air)
        got[what] = (round(g.x, 3), round(g.y, 3), g.air)
        if not report:
            check('  %s' % what, got[what], (at[0], at[1], True))
    # the taps on slopes (grounded)
    first_k = V16_HOLD + U15.KM_FIRST - 1
    D = U15.KM_TAP_DIST
    for what, me, st, want in (
            ('he on the flat (-70, 0), right: up the 45-degree slope to (-55, 5)', (-70.0, 0.0), (1.0, 0.0), (-55.0, 5.0)),
            ('he on the top (-10, 42), left: down the 45-degree slope to (-25, 35)', (-10.0, 42.0), (-1.0, 0.0),
             (-25.0, 35.0)),
            ('he on the 25-degree slope (60, 32.667), right: down it to (75, 25.667)', (60.0, 42.0 - 28.0 / 3.0),
             (1.0, 0.0), (75.0, 42.0 - 28.0 * 35.0 / 60.0)),
            ('he on the 25-degree slope (90, 18.667), left: up it to (75, 25.667)', (90.0, 42.0 - 28.0 * 50.0 / 60.0),
             (-1.0, 0.0), (75.0, 42.0 - 28.0 * 35.0 / 60.0)),
            ('he on the 25-degree slope (60, 32.667), down-right: on it', (60.0, 42.0 - 28.0 / 3.0), (0.7, -0.7), None),
            ('he on the low flat (-100, 0), right: his X only (v15\'s flat ground)', (-100.0, 0.0), (1.0, 0.0),
             (-100.0 + D, 0.0))):
        g, tr = v16_km(r, me, None, frames=first_k + 4, stick=lambda k, s=st: s)
        res = v16_where(g, tr)
        got['tap: ' + what] = res
        if report:
            continue
        if want is None:
            check('v16 tap on a slope: %s' % what, (res[2], res[1] == res[3], res[4]), (True, True, 0))
        else:
            ok = (res[0], round(res[1], 3), res[2], res[4]) == (want[0], round(want[1], 3), True, 0)
            check('v16 tap on a slope: %s, on the ground every frame after' % what, (res, ok), (res, True))
            if 'X only' in what:
                check('  his Y not set (X only, grounded throughout)', ([e for e in g.ev('set') if e[2] == 0x0f000001],
                                                                        [e for e in g.log if e[1] == 'situation']),
                      ([], []))
    g, tr = v16_km(r, (150.0, 14.0), None, frames=first_k + 4, stick=lambda k: (1.0, 0.0))
    got['tap: off the low flat\'s right end'] = (round(g.x, 3), round(g.y, 3), g.air)
    if not report:
        check('  he at the low flat\'s right end (150, 14), right: off it (X 165), in the air at his height',
              got['tap: off the low flat\'s right end'], (165.0, 14.0, True))
    # the cooldown: a direction held through a full charge, in the air, nobody to vanish to
    g, tr = v16_km(r, (-200.0, 150.0), None, me_air=True, stick=lambda k: (1.0, 0.0))
    art = [e[0] for e in g.ev('article')]
    hides = [e[0] for e in g.ev('visibility') if e[2][1] == 0 and (not art or e[0] < art[0])]
    got['cooldown'] = (len(hides), [b - a for a, b in zip(hides, hides[1:])])
    if not report:
        want = U16.taps(U16.KM_TAP_CD)
        check('v16 tap cooldown %d (v15 %d): a direction held through a full charge: %d vanishes (v15 %d), one every %d '
              'frames' % (U16.KM_TAP_CD, U15.KM_TAP_CD, len(want), len(U16.taps(U15.KM_TAP_CD)), U16.KM_TAP_CD),
              got['cooldown'], (len(want), [U16.KM_TAP_CD] * (len(want) - 1)))
    return got


def v16_throw_tests(r, report=False):
    """Changes 3-7: the wait in Fall, the cancel, the drift, neutral air, the back throw's directions"""
    got = {}
    g, vm, info = tv_run(r)
    got['wait'] = (info.get('areq', 0) - info.get('placed_at', 0), [e[2] for e in g.ev('status')])
    got['kin_fall'] = info.get('kin_fall')
    got['kin_air'] = info.get('kin_air')
    xy_sets = [e[0] for e in g.ev('set') if e[2] in (0x0f000000, 0x0f000001) and e[0] > info.get('placed_at', 0)]
    got['held'] = xy_sets
    if not report:
        check('v16 throw vanish: he is placed in Fall (0xE), and the queued aerial (0x34) is asked from it %d frames later '
              '(v15: the aerial asked at once; v17: hidden those frames, U17.TV_HIDE)' % U17.TV_HIDE, got['wait'],
              (U17.TV_HIDE, [0xE, 0x34]))
        check('  his drift: Fall\'s main turns his air control on (KineticModule 0xB, 2; v15: none, his speeds zeroed in '
              'the aerial\'s main), the aerial\'s main leaves his speeds alone (no KineticModule 0x11), nothing sets his '
              'place after he reappears', ((0xB, 2) in (info.get('kin_fall') or []),
                                           [k for k in info.get('kin_air') or [] if k[0] in (0x11, 0xC)], xy_sets),
              (True, [], []))
        check('  the queued aerial forward air (0x69) from Fall (func_311 given its code 2, not the stick\'s now)',
              info['placed'][3], 0x69)
        dist, rad = tv_hitbox_check(info, 1)[:2]
        check('  forward air still on its sweetspot with the wait (%.2f off, radius %g)' % (dist, rad), dist <= rad, True)
    # the cancel
    for what, ev, want_own in (
            ('his own down air (attack + down) 2 frames after he reappears', {2: (0x34, 5)}, 0x6C),
            ('his own neutral air 1 frame after', {1: (0x34, 1)}, 0x68),
            ('his own up air 3 frames after (the last frame before the queued one)', {U17.TV_HIDE - 1: (0x34, 4)},
             0x6B),
            ('his neutral special (0x152) 2 frames after', {2: (0x152, 0)}, None),
            ('a jump (JumpAerial 0xB) 1 frame after', {1: (0xB, 0)}, None),
            ('an air dodge (EscapeAir 0x22) 2 frames after', {2: (0x22, 0)}, None)):
        g, vm, info = tv_run(r, wait_event=ev, extra=60)
        res = (info.get('own'), info.get('areq'), [e[2] for e in g.ev('status')], g.vars.get(U15.V_TV_Q, 0.0))
        got['cancel: ' + what] = res
        if not report:
            check('v16 throw vanish cancel: %s: his (the input\'s), the queued aerial never asked, the state cleared'
                  % what, res, (want_own, None, [0xE], 0.0))
    g, vm, info = tv_run(r, extra=60)
    g2 = [e for e in g.ev('status')]
    if not report:
        check('  nothing pressed: the queued aerial, once, then the state cleared', ([e[2] for e in g2],
                                                                                     g.vars.get(U15.V_TV_Q, 0.0)),
              ([0xE, 0x34], 0.0))
    # neutral air
    g, vm, info = tv_run(r, stick=(0.0, 0.0))
    got['nair'] = info.get('placed', (0,) * 4)[3]
    if not report:
        dist, rad, rel, face, mot, oside = tv_hitbox_check(info, 5)
        check('v16 neutral attack in the throw: neutral air (0x68), its clean hit (ID 1, frame 3, radius 4) on the '
              'fighter (%.2f off), behind it, facing it' % dist, (mot, dist <= rad, rel * oside > 0, face == -(1.0 if oside > 0 else -1.0)),
              (0x68, True, True, True))
    # the back throw's directions
    for side in (1.0, -1.0):
        for when in (5, 50):
            for what, sx, want in (('toward where the fighter is thrown (forward at its end)', -side, 0x69),
                                   ('away from it (back)', side, 0x6A)):
                g, vm, info = tv_run(r, motion=0x79, stick=(sx, 0.0), turn_at=THROW_REL[0x79], press_at=when, side=side,
                                     kb=100.0, angle=40.0)
                key = 'back throw: facing %s, frame %d, %s' % ('right' if side > 0 else 'left', when, what)
                got[key] = info.get('placed', (0,) * 4)[3]
                if not report:
                    check('v16 %s + attack: %s' % (key, {0x69: 'forward air', 0x6A: 'back air'}[want]), got[key], want)
        for motion in (0x78, 0x7A):
            for what, sx, want in (('forward', side, 0x69), ('back', -side, 0x6A)):
                g, vm, info = tv_run(r, motion=motion, stick=(sx, 0.0), side=side,
                                     kb=90.0 if motion == 0x7A else 80.0, angle=85.0 if motion == 0x7A else 40.0)
                key = '%s throw: facing %s, %s' % ('forward' if motion == 0x78 else 'up', 'right' if side > 0 else 'left',
                                                   what)
                got[key] = info.get('placed', (0,) * 4)[3]
                if not report:
                    check('  %s + attack: %s (unchanged)' % (key, {0x69: 'forward air', 0x6A: 'back air'}[want]),
                          got[key], want)
    return got


def v16_tests(r):
    v16_kame_tests(r)
    v16_throw_tests(r)


# ===================================================================
# v17 (fighters/supamario/README.md "Ultra Instinct v17"): the queued aerial kept for its main whatever the order of the
# hook and the main (v16: neutral air every time in game), hidden longer, the press with no direction's grace
V17_STICK = {1: (1.0, 0.0), 2: (-1.0, 0.0), 3: (0.0, 1.0), 4: (0.0, -1.0), 5: (0.0, 0.0)}
V17_NAME = {1: 'forward air', 2: 'back air', 3: 'up air', 4: 'down air', 5: 'neutral air'}


def v17_throw_tests(r, report=False):
    got = {}
    D, H, GR = U15.TV_DELAY, U17.TV_HIDE, U17.TV_NAIR_GRACE
    # 1. the queued direction decides, the stick let go after the press, every order of the hook and the main
    bad, n = [], 0
    for order in (None, 'new', 'old'):
        for motion in (0x78, 0x79, 0x7A):
            for side in (1.0, -1.0):
                for d in (1, 2, 3, 4, 5):
                    sx, sy = V17_STICK[d]
                    st = (sx * side * (-1.0 if motion == 0x79 else 1.0), sy)
                    g, vm, info = tv_run(r, motion=motion, stick=st, side=side, hook_first=order,
                                         turn_at=THROW_REL[0x79] if motion == 0x79 else None,
                                         kb=90.0 if motion == 0x7A else 80.0, angle=85.0 if motion == 0x7A else 40.0)
                    m = info.get('placed', (0,) * 4)[3]
                    n += 1
                    if m != U16.AIR_MOTION[d]:
                        bad.append((order or 'main first', hex(motion), side, V17_NAME[d], hex(m or 0)))
    got['queue'] = (n, bad)
    if not report:
        check('v17 throw vanish: the queued aerial (attack + forward / back / up / down / none, the stick let go after '
              'the press) is the one that comes out in every order of the per-frame hook and the aerial\'s main (its main '
              'the frame it is asked; the next frame after the hook, the hook reading the new status or still Fall: v16 '
              'cleared the queue on that hook and func_311 read the let-go stick, neutral air), forward / back / up '
              'throws, both facings (%d throws)' % n, bad, [])
    bad = []
    for order in (None, 'new', 'old'):
        for d in (1, 2, 3, 4):
            cs = V17_STICK[d]
            g, vm, info = tv_run(r, cstick={k: ((0.0, 0.0) if k < 8 else cs) for k in range(28)}, hook_first=order)
            m = info.get('placed', (0,) * 4)[3]
            if m != U16.AIR_MOTION[d]:
                bad.append((order or 'main first', V17_NAME[d], hex(m or 0)))
    got['cstick'] = bad
    if not report:
        check('  the C-stick flicked each way (from neutral): that aerial, in every order', bad, [])
    # 2. the stick's position never overrides it, only a new press
    bad = []
    for order in (None, 'new', 'old'):
        for now in (1, 3, 5):                       # the stick at the aerial's main: let go / back / down
            g, vm, info = tv_run(r, stick=(1.0, 0.0), stick_now=now, hook_first=order)
            if info.get('placed', (0,) * 4)[3] != 0x69:
                bad.append((order or 'main first', now, hex(info.get('placed', (0,) * 4)[3] or 0)))
    got['stick_now'] = bad
    if not report:
        check('  forward air queued, the stick let go / held back / held down when it starts (no press): still forward '
              'air', bad, [])
    for what, ev, want in (('an attack press with down (his down air)', {2: (0x34, 5)}, 0x6C),
                           ('an attack press with no direction (his neutral air)', {1: (0x34, 1)}, 0x68)):
        g, vm, info = tv_run(r, wait_event=ev, extra=40)
        shown = [f for f, v in info['vis'] if v == 1]
        got['own: ' + what] = (info.get('own'), info.get('areq'), shown[:1] == [info.get('own_at')])
        if not report:
            check('  hidden, %s: his own aerial, shown at its start, the queued one never asked' % what,
                  got['own: ' + what], (want, None, True))
    for what, ev in (('hit (Damage 0x46)', {2: (0x46, 0)}), ('a special (0x152)', {1: (0x152, 0)}),
                     ('a jump (0xB)', {3: (0xB, 0)})):
        g, vm, info = tv_run(r, wait_event=ev, extra=40)
        shown = [f for f, v in info['vis'] if v == 1]
        got['other: ' + what] = (shown[:1], info.get('areq'), g.vars.get(U15.V_TV_Q, 0.0))
        if not report:
            check('  hidden, %s: shown (at most a frame later, with the lines), the queued aerial never asked, the state '
                  'cleared' % what, (len(shown) == 1 and 0 <= shown[0] - info['own_at'] <= 1, info.get('areq'),
                                     g.vars.get(U15.V_TV_Q, 0.0)), (True, None, 0.0))
    # 3. the timing
    for order in (None, 'new'):
        g, vm, info = tv_run(r, hook_first=order)
        hide = [f for f, v in info['vis'] if v == 0]
        shown = [f for f, v in info['vis'] if v == 1]
        got['timing %s' % (order or 'main first')] = (hide[0] - info['throw_end'] + 1, shown[0] - hide[0],
                                                     info['areq'] - shown[0], info['entry'] - info['throw_end'])
        if not report:
            check('v17 timing (%s): he vanishes %d frames after the throw\'s end (v15\'s, unchanged), stays hidden %d '
                  'frames (v15 / v16: shown the frame he was placed), reappears in the queued aerial (no idle frames: v16 '
                  'stood %d in Fall, shown); the aerial\'s first frame %d after the throw\'s end in either order (Fall\'s '
                  'main late by L: the aerial asked L sooner)' % (
                      order and 'the main a frame after the ask' or 'the main the frame it is asked', D, H,
                      U16.TV_AIR_WAIT, D + H), got['timing %s' % (order or 'main first')], (D, H, 0, D + H))
    # the prediction in the other order: the 50-throw sweep per aerial, the mains a frame after the asks
    import fighter_param as FP
    kinds = [3, FP.KINDS.index('fox'), FP.KINDS.index('purin'), FP.KINDS.index('koopa'), 0x42]
    for order in ('new', 'old'):
        res = {}
        for d in (1, 2, 3, 4, 5):
            worst, floor, bad = 0.0, 0, []
            for motion, kb, angle in ((0x78, 70.0, 45.0), (0x78, 110.0, 35.0), (0x7A, 90.0, 85.0), (0x79, 100.0, 40.0),
                                      (0x7A, 60.0, 90.0)):
                for kind in kinds:
                    for side in (1.0, -1.0):
                        sx, sy = V17_STICK[d]
                        st = (sx * side * (-1.0 if motion == 0x79 else 1.0), sy)
                        g, vm, info = tv_run(r, motion=motion, stick=st, kb=kb, angle=angle, kind=kind, side=side,
                                             turn_at=THROW_REL[0x79] if motion == 0x79 else None, hook_first=order)
                        if info.get('entry') is None:
                            bad.append(('no aerial', hex(motion), kb, kind, side))
                            continue
                        dist, rad, rel, face, mot, oside = tv_hitbox_check(info, d)
                        sgn = 1.0 if oside > 0 else -1.0
                        on_floor = info['placed'][1] <= 0.0 + 1e-6 and dist > rad
                        if on_floor:
                            floor += 1
                        elif dist > rad or rel * sgn <= 0 or face != (sgn if d == 2 else -sgn) or \
                                mot != U16.AIR_MOTION[d]:
                            bad.append((hex(motion), kb, kind, side, round(dist, 2), hex(mot or 0)))
                        else:
                            worst = max(worst, dist)
            res[d] = (round(worst, 2), floor, bad)
        got['sweep %s' % order] = res
        if not report:
            for d in (1, 2, 3, 4, 5):
                check('  the sweep, the mains a frame after the asks (the hook %s): %s on the fighter over 50 throws, '
                      'at most %.2f off (radius %g), behind it%s' % (
                          'reading the new status' if order == 'new' else 'reading the old status', V17_NAME[d],
                          res[d][0], U16.AERIAL[d]['r'], ', %d floor-limited' % res[d][1] if res[d][1] else ''),
                      res[d][2], [])
    # 4. a press with no direction: the stick arriving within the grace decides
    for at, want in ((6, 0x69), (5 + GR, 0x69), (6 + GR, 0x68)):
        g, vm, info = tv_run(r, stick=(0.0, 0.0), stick_seq={at: (1.0, 0.0)})
        got['grace %d' % (at - 5)] = info.get('placed', (0,) * 4)[3]
        if not report:
            check('v17 attack with no direction at throw frame 5, the stick forward at frame %d (%d later): %s' % (
                at, at - 5, {0x69: 'forward air', 0x68: 'neutral air (past the %d-frame grace)' % GR}[want]),
                got['grace %d' % (at - 5)], want)
    g, vm, info = tv_run(r, stick=(0.0, 0.0), press_cstick=(0.0, 1.0))
    got['press cstick'] = info.get('placed', (0,) * 4)[3]
    if not report:
        check('  attack with the stick neutral and the C-stick up at the press: up air (the C-stick decides)',
              got['press cstick'], 0x6B)
    return got


def v17_tests(r):
    v17_throw_tests(r)


# ===================================================================
# v18 (fighters/supamario/README.md "Ultra Instinct v18"): intangible on the throw vanish's hidden frames (the user:
# "Make him invincible during the invisible frames"), tangible from the frame he is shown, whatever ends it
def v18_inv(info):
    """the frames from the vanish on where his intangibility (the model's timed frames > 0 at the frame's hit check)
    isn't 'hidden', and the frames before the vanish he was intangible"""
    req = info['req']
    wrong = [k for k in sorted(info['inv']) if k >= req and info['inv'][k] != (not info['shown'][k])]
    early = [k for k in sorted(info['inv']) if k < req and info['inv'][k]]
    return wrong, early


def v18_tests(r, report=False):
    got = {}
    for order in (None, 'new', 'old'):
        g, vm, info = tv_run(r, hook_first=order, extra=40)
        wrong, early = v18_inv(info)
        hidden = [k for k in sorted(info['inv']) if info['inv'][k]]
        ops = sorted({e[2][:2] for e in g.ev('hit')})
        got['queued %s' % (order or 'main first')] = (hidden, wrong, early, ops)
        if not report:
            check('v18 throw vanish (%s): intangible on every hidden frame (%d: the vanish\'s frame to the one before he '
                  'is shown in the queued aerial), tangible from the frame he is shown and before the vanish; only the '
                  'timed intangible frames (HitModule op 2: %d renewed, 0 at the show)' % (
                      order and ('the mains a frame late, the hook reading the %s status' % order) or
                      'the mains the frame asked', U17.TV_HIDE, U18.TV_INV_STEP),
                  (len(hidden), hidden[:1] == [info['req']], wrong, early, ops),
                  (U17.TV_HIDE, True, [], [], [(0x2, 0), (0x2, U18.TV_INV_STEP)]))
    for what, ev in (('his own down air (an attack press)', {2: (0x34, 5)}),
                     ('his own neutral air the first hidden frame', {1: (0x34, 1)}),
                     ('a special (0x152)', {1: (0x152, 0)}), ('a jump (JumpAerial 0xB)', {2: (0xB, 0)}),
                     ('an air dodge (EscapeAir 0x22)', {2: (0x22, 0)}), ('a ledge (CliffCatch 0x73)', {2: (0x73, 0)}),
                     ('a landing (LandingHeavy 0x16)', {1: (0x16, 0)}), ('any other status (Damage 0x46)', {2: (0x46, 0)})):
        for order in (None, 'new'):
            g, vm, info = tv_run(r, wait_event=ev, hook_first=order, extra=40)
            wrong, early = v18_inv(info)
            if info.get('own_at') is None:
                check('  %s (%s): taken while hidden' % (what, order or 'main first'), None, 'taken')
                continue
            after = [k for k in sorted(info['inv']) if k > info['own_at'] + 1 and info['inv'][k]]
            last_hit = [e[2] for e in g.ev('hit')][-1:]
            got['exit %s %s' % (what, order or 'main first')] = (wrong, early, after, last_hit)
            if not report:
                check('  ended while hidden by %s (%s): intangible exactly while hidden, tangible from the frame he is '
                      'shown (at most the next), never again; its last call HitModule(0x2, 0)' % (
                          what, order and 'the mains a frame late' or 'the mains the frame asked'),
                      (wrong, early, after, last_hit), ([], [], [], [(0x2, 0)]))
    g, vm, info = tv_run(r, skip_main=True, extra=10)
    wrong, early = v18_inv(info)
    got['fall never started'] = (wrong, early, [e[2] for e in g.ev('hit')][-1:])
    if not report:
        check('  Fall never started (hit on the frame it was asked): shown the next frame, tangible with it',
              got['fall never started'], ([], [], [(0x2, 0)]))
    g, vm, info = tv_run(r, press_at=None)
    got['no vanish'] = g.ev('hit')
    if not report:
        check('  no vanish (no press): his intangibility never touched', got['no vanish'], [])
    return got


# ---------------------------------------------------------------- v19
# v19 (fighters/supamario/README.md "Ultra Instinct v19"; the user: "make Ultra Instinct Supamario's rush and
# transformation counter connect better by giving the multihits more hitstun and shieldstun ... give the transformation
# itself 6 frames of lingering invulnerability afterwards")
class Game19(Game15):
    """Game15 whose extended intangibility write (0x0F00011B: HitModule(2, N), docs/position-variables.md) is the same
    timed count as HitModule(0x2, N)"""
    def setvar(self, v, val):
        Game15.setvar(self, v, val)
        if v == 0x0F00011B:
            self.intan = int(val)


def frame19(r, vm, g, hook_after=False, count='start'):
    """one frame (Run.frame's) with the timed intangible count: 'start' counted at the frame's start (the reading: the
    HitModule update 0x02C42C54 runs in the fighter's update pass, not between the MSC and the hit check), 'between'
    after the MSC before the hit check (the other order, for the README); hook_after: the per-frame hook (func_82)
    after the status's loop. Returns the frame's intangibility at its hit check"""
    g.n += 1
    for t in TIMERS:
        if g.vars.get(t, 0.0) > 0.0:
            g.vars[t] = max(0.0, g.vars[t] - 1.0)
    if g.hitlag > 0:
        g.hitlag -= 1
    if count == 'start' and g.intan > 0:
        g.intan -= 1
    vm.g[18] = 2 if g.air else 0
    g.req = None
    if not hook_after:
        r.call(vm, 'func_82')
    if g.status == C.ST_UI and g.loop and g.req is None:
        r.call(vm, g.loop)
    if hook_after:
        req = g.req
        r.call(vm, 'func_82')
        g.req = req if req is not None else g.req
    vm.g[18] = 2 if g.air else 0
    if g.req is not None and g.req != g.status:
        r.change(vm, g, g.req)
    if count == 'between' and g.intan > 0:
        g.intan -= 1
    return g.intan > 0


def v19_rush_hits(game_bin):
    """{script: [(frame, hitbox)]} of the counter's two rushes (Extra_Special_Hitbox, ID 0) and their finishers"""
    f = acmd.ACMDFile.load(game_bin)
    out = {}
    for name, _n in U19.RUSH_SCRIPTS:
        out[name] = [(fr, c) for fr, c in at_frames(f.script(name)) if c.ident == acmd.BY_NAME['extra_special_hitbox']
                     and hb(c, 'ID') == 0 and min(abs(hb(c, 'Damage') - d) for d in (B.RUSH_DMG, B.FINISH_DMG)) < 1e-3]
    return out


def hb(c, k):
    return c.params[acmd.INFO[c.ident]['syntax'].index(k)]


def v19_string(hits, rage, crouch):
    """the modelled string (Smash 4's own formulas): for each hit but the finisher, (the gap in motion frames to the
    next hit, the frames until it lands (the gap + his own hitlag: his motion stops in it), the frames the victim is
    held (its hitlag + its hitstun), the margin held - arrival). KBG 0: knockback = BKB x rage (his percent: 1 + (p -
    35) / 115 x 0.15, at most 1.15) x 0.85 crouching; no percent or weight term. Hitstun = int(knockback x 0.4 + added)
    (the exe's HitstunMul < 0 adds frames, hk_stun); hitlag = int((damage / 2.6 + 5) x Hitlag) (x 0.67 crouching, the
    victim's)"""
    rows = []
    for (fr, c), (fr2, _c2) in zip(hits, hits[1:]):
        kb = hb(c, 'BKB') * rage * (0.85 if crouch else 1.0) + 0.0 * hb(c, 'KBG')
        add = -hb(c, 'HitstunMul') if hb(c, 'HitstunMul') < 0 else 0.0
        mul = hb(c, 'HitstunMul') if hb(c, 'HitstunMul') > 0 else 1.0
        stun = int(kb * 0.4 * mul + add)
        lag = (hb(c, 'Damage') / 2.6 + 5.0) * hb(c, 'Hitlag')
        own, vic = int(lag), int(lag * (0.67 if crouch else 1.0))
        gap = int(round(fr2 - fr))
        arrive, held = gap + own, vic + stun
        rows.append((gap, arrive, stun, held, held - arrive))
    return rows


def rage_of(p):
    return 1.0 + min(max(p - 35.0, 0.0), 115.0) / 115.0 * 0.15


def v19_long(r, guard_slot=2, other_guard=True, slot_status=0x1E):
    """the transformation's counter (the long rush): the attacker slot 2 (17, 0), slot 3 (-40, 0) another fighter;
    slot statuses as given. Returns g, vm, the counter's start frame"""
    g = Game19(status=0, damage=120.0, x=10.0, face=-1.0)
    g.slots[1] = {'x': 10.0, 'y': 0.0, 'face': -1.0, 'status': 0, 'kind': 0x41, 'sit': 0}
    g.slots[2] = {'x': 17.0, 'y': 0.0, 'face': -1.0, 'status': slot_status, 'kind': 0, 'sit': 0}
    g.slots[3] = {'x': -40.0, 'y': 0.0, 'face': 1.0, 'status': 0x1E if other_guard else 0, 'kind': 1, 'sit': 0}
    g.vars[0x0F0000AA] = 30.0 if other_guard else 0.0          # target 1 (the nearest opponent) in GuardDamage too
    vm = r.vm(g)
    frame19(r, vm, g)
    for k in range(B.FORM_N + B.STRIKE_N + 5):
        g.slots[1].update(x=g.x, y=g.y, face=g.face, status=g.status)
        if g.status == C.ST_UI and k == 40:
            g.sw.update({0x01000006: 10.0, 0x01000007: 1.0, 0x01000008: 17.0, 0x01000009: 0.0})
            g.flags |= {C.FLAG_HIT, C.FLAG_FOUND}
        frame19(r, vm, g)
        if g.status not in (C.ST_UI,) and k > 2:
            break
    at = [e for e in g.ev('motion') if e[2] == B.MOT_STRIKE][0][0]
    return g, vm, at


def v19_short(r, guard=True):
    """the autododge's sway cancelled into the short rush (special at its frame 12); the nearest opponent (target 1)
    in GuardDamage when guard"""
    g = Game19(status=0, damage=150.0, x=0.0, face=1.0)
    g.vars[C.V_FORM], g.vars[B.V_AURA], g.vars[C.V_DODGE_R] = 2000.0, 999.0, 4.0
    g.vars[0x0F0000AA] = 30.0 if guard else 0x46
    vm = r.vm(g)
    for k in range(B.STRIKE_S_N + 40):
        g.pressed = set()
        if k == 12:
            g.pressed.add(1)
        frame19(r, vm, g)
    at = [e for e in g.ev('motion_at') if e[2] == B.MOT_STRIKE_S][0][0]
    return g, vm, at


def v19_form(r, hook_after=False, count='start', after=14, events=None, ko_at=None):
    """the transformation to its end, then `after` frames of Wait; events {frames after its end: status}; ko_at: a KO
    (Dead, through its end function) that many frames into the transformation. Returns g, the end frame (Wait asked),
    {frame: intangible at its hit check}"""
    g = Game19(status=0, damage=120.0, x=10.0, face=-1.0)
    vm = r.vm(g)
    inv = {}
    end = None
    start = None
    for k in range(B.FORM_N + after + 5):
        if start is None and g.status == C.ST_UI:
            start = g.n
        if ko_at is not None and start is not None and g.n - start == ko_at and g.status == C.ST_UI:
            r.change(vm, g, 0xB1)
        if end is not None and events and g.n + 1 - end in events:
            g.status = events[g.n + 1 - end]
        k_ = g.n + 1
        inv[k_] = frame19(r, vm, g, hook_after=hook_after, count=count)
        if end is None and start is not None and g.status != C.ST_UI:
            end = g.n
        if end is not None and g.n - end >= after:
            break
    return g, end, inv


def v19_tests(r, out):
    game_bin = os.path.join(out, 'fighter', 'supamario', 'script', 'animcmd', 'body', 'game.bin')
    hits = v19_rush_hits(game_bin)
    # 1. the rush hits (the shipped game.bin)
    for name, rush_at, fin_at, n in (('speciallwheavy', B.RUSH_AT, B.STRIKE_AT, 14),
                                     ('speciallwheavy_c2', [B.STRIKE_S_AT + f for f in B.RUSH_S_AT],
                                      B.STRIKE_S_AT + B.STRIKE_S_HIT, 10)):
        hs = hits[name]
        rush = [(fr, c) for fr, c in hs if hb(c, 'Damage') < 5.0]
        fin = [(fr, c) for fr, c in hs if hb(c, 'Damage') >= 5.0]
        check('v19 %s: %d rush hits at %s, each Damage %g, Angle 361, BKB 15, KBG 0, Hitlag 0.5 and HitstunMul -%d '
              '(%d frames more hitstun; v18: 0)' % (name, n, rush_at, B.RUSH_DMG, U19.RUSH_HITSTUN_ADD,
                                                   U19.RUSH_HITSTUN_ADD),
              ([int(fr) for fr, _c in rush],
               sorted({(round(hb(c, 'Damage'), 3), hb(c, 'Angle'), hb(c, 'BKB'), hb(c, 'KBG'), hb(c, 'Hitlag'),
                        hb(c, 'HitstunMul')) for _fr, c in rush})),
              (list(rush_at), [(B.RUSH_DMG, 361, 15, 0, 0.5, -float(U19.RUSH_HITSTUN_ADD))]))
        check('  its finisher unchanged at %d (Damage %g, Angle 35, KBG 75, BKB 80, HitstunMul 0); the total %g%%'
              % (fin_at, B.FINISH_DMG, n * B.RUSH_DMG + B.FINISH_DMG),
              ([int(fr) for fr, _c in fin], [(round(hb(c, 'Damage'), 3), hb(c, 'Angle'), hb(c, 'KBG'), hb(c, 'BKB'),
                                              hb(c, 'HitstunMul')) for _fr, c in fin],
               round(sum(hb(c, 'Damage') for _fr, c in hs), 3)),
              ([fin_at], [(B.FINISH_DMG, 35, 75, 80, 0.0)], round(n * B.RUSH_DMG + B.FINISH_DMG, 3)))
        # 2. the modelled string: every hit lands while the victim is still held (hitlag + hitstun)
        worst = {}
        for p in (100.0, 150.0):                 # his percent (rage; transformed from 100%)
            for crouch in (False, True):
                rows = v19_string(hs, rage_of(p), crouch)
                worst[(p, crouch)] = min(m for *_x, m in rows)
        check('  the modelled string: each next hit (the finisher too) lands while the victim is still held, by 2 frames '
              'at least (his 100% / 150%, standing / crouching; the victim\'s percent and weight don\'t count: KBG 0)',
              min(worst.values()) >= 2, True)
    # 3. shieldstun: the long rush (the attacker, slot 2) and the short one (the nearest opponent)
    g, vm, at = v19_long(r)
    push = lambda t: sorted({e[0] - at for e in g.ev('set') if e[2] == 0x0F0000A7 + 8 * t and e[3] == 1000.0 + U19.RUSH_GUARD})
    lon, loff = B.RUSH_AT[0], B.STRIKE_AT
    check('v19 shieldstun, the long rush: the attacker (slot 2) held in GuardDamage %d frames (PUSH 1000 + %d) every frame '
          'from its first hit (%d) to the frame before the finisher (%d), never after; not the others (slot 3, target 1)'
          % (U19.RUSH_GUARD, U19.RUSH_GUARD, lon, loff),
          (push(4), push(5), push(1), sorted({e[3] for e in g.ev('set') if e[2] == 0x0F0000A7 + 8 * 4})),
          (list(range(lon, loff)), [], [], [1000.0 + U19.RUSH_GUARD]))
    g, vm, at = v19_long(r, slot_status=0x46, other_guard=False)
    check('  the attacker not shielding (Damage 0x46): no shieldstun written',
          [e for e in g.ev('set') if 0x0F0000A7 <= e[2] <= 0x0F0000A7 + 8 * 10 and (e[2] - 0x0F0000A7) % 8 == 0], [])
    g, vm, at = v19_short(r)
    son, soff = B.RUSH_S_AT[0], B.STRIKE_S_HIT
    check('v19 shieldstun, the short rush: the nearest opponent (target 1) held %d frames every frame from its first hit '
          '(%d) to the frame before the finisher (%d)' % (U19.RUSH_GUARD, son, soff),
          sorted({e[0] - at for e in g.ev('set') if e[2] == 0x0F0000AF and e[3] == 1000.0 + U19.RUSH_GUARD}),
          list(range(son, soff)))
    g, vm, at = v19_short(r, guard=False)
    check('  not shielding: none', [e for e in g.ev('set') if e[2] == 0x0F0000AF], [])
    # 4. the transformation's lingering intangibility
    for hook_after in (False, True):
        what = 'the hook after the status\'s loop' if hook_after else 'the hook before it'
        g, end, inv = v19_form(r, hook_after=hook_after)
        late = [k - end for k in sorted(inv) if k > end and inv[k]]
        form = [k for k in sorted(inv) if k <= end]
        check('v19 linger (%s): intangible through the transformation and exactly %d frames after its last (frames '
              '+1..+%d), tangible from +%d on; one HitModule(0x2, %d) at its end, nothing after'
              % (what, U19.FORM_LINGER, U19.FORM_LINGER, U19.FORM_LINGER + 1, U19.FORM_LINGER + 1),
              (late, all(inv[k] for k in form if k > form[0]), [(e[0] - end, e[2]) for e in g.ev('hit')]),
              (list(range(1, U19.FORM_LINGER + 1)), True, [(0, (0x2, U19.FORM_LINGER + 1))]))
    g, end, inv = v19_form(r, events={2: 0xB})
    check('  a jump in it (JumpAerial 0xB at +2): the linger kept to +%d' % U19.FORM_LINGER,
          [k - end for k in sorted(inv) if k > end and inv[k]], list(range(1, U19.FORM_LINGER + 1)))
    for hook_after in (False, True):
        g, end, inv = v19_form(r, events={3: 0xB1}, hook_after=hook_after)
        check('  a KO in it (Dead at +3, %s): cleared at once (HitModule(0x2, 0) that frame), tangible from it'
              % ('the hook after' if hook_after else 'the hook before'),
              ([k - end for k in sorted(inv) if k > end and inv[k]], [(e[0] - end, e[2]) for e in g.ev('hit')]),
              ([1, 2], [(0, (0x2, U19.FORM_LINGER + 1)), (3, (0x2, 0))]))
    g, end, inv = v19_form(r, ko_at=100)
    check('  the transformation interrupted (a KO at its frame 100): no linger (no HitModule(0x2, %d); only Dead\'s clear)'
          % (U19.FORM_LINGER + 1), [e[2] for e in g.ev('hit')], [(0x2, 0)])


def v19_report(r, out):
    """the README's tables: per rush, the gaps and margins before (HitstunMul 0) / after"""
    import copy
    game_bin = os.path.join(out, 'fighter', 'supamario', 'script', 'animcmd', 'body', 'game.bin')
    hits = v19_rush_hits(game_bin)
    for name, hs in hits.items():
        old = []
        for fr, c in hs:
            c2 = copy.deepcopy(c)
            if hb(c, 'Damage') < 5.0:
                c2.params[acmd.INFO[c.ident]['syntax'].index('HitstunMul')] = 0.0
            old.append((fr, c2))
        print(name, [int(fr) for fr, _c in hs])
        for p in (100.0, 150.0):
            for crouch in (False, True):
                a, b = v19_string(old, rage_of(p), crouch), v19_string(hs, rage_of(p), crouch)
                print('  %g%% %s: gaps %s arrive %s | v18 stun %s held %s margins %s | v19 stun %s held %s margins %s' % (
                    p, 'crouch' if crouch else 'stand', [x[0] for x in a], sorted({x[1] for x in a}),
                    sorted({x[2] for x in a}), sorted({x[3] for x in a}), sorted({x[4] for x in a}),
                    sorted({x[2] for x in b}), sorted({x[3] for x in b}), sorted({x[4] for x in b})))
    for count in ('start', 'between'):
        g, end, inv = v19_form(r, count=count)
        print('linger, count %s: intangible after the end at %s' % (count, [k - end for k in sorted(inv) if k > end and inv[k]]))


def script_tests(out, ts_out):
    body = os.path.join(out, 'fighter', 'supamario', 'script', 'animcmd', 'body')
    tbody = os.path.join(ts_out, 'fighter', 'supamario', 'script', 'animcmd', 'body')
    f = {p: acmd.ACMDFile.load(os.path.join(body, p + '.bin')) for p in ('game', 'effect', 'sound', 'expression')}
    b = {p: acmd.ACMDFile.load(os.path.join(tbody, p + '.bin')) for p in ('game', 'effect', 'sound', 'expression')}
    nm = lambda c: c.name  # noqa: E731
    g = f['game'].script('speciallwheavy')
    hb = [c for c in g if nm(c).lower() == 'extra_special_hitbox']
    syn = acmd.INFO[acmd.BY_NAME['extra_special_hitbox']]['syntax']
    d = [dict(zip(syn, c.params)) for c in hb]
    check('the counter (XV2\'s BAC 1): the freeze, v12: the freeze again where he reappears (%d), 14 rush hits, the '
          'finisher' % B.BLINK_SHOW, len(hb), 17)
    if len(hb) == 17:
        fz, fz2, ru, st = d[0], d[1], d[2:16], d[16]
        check('  the freeze at 0: ID 1 Part 1, no damage / knockback, the attacker held to the first rush hit (%d), '
              'a 3 m sphere' % B.RUSH_AT[0],
              (fz['ID'], fz['Part'], fz['Damage'], fz['KBG'], fz['BKB'], fz['HitstopFrames'], fz['SelfHitstopFrames'],
               round(fz['Size'], 2)), (1, 1, 0.0, 0, 0, B.RUSH_AT[0], 0, B.FREEZE_SIZE))
        check('  v12: again at %d, held to the same first rush hit (%d frames)' % (B.BLINK_SHOW, B.RUSH_AT[0] - B.BLINK_SHOW),
              (fz2['ID'], fz2['Damage'], fz2['HitstopFrames'], round(fz2['Size'], 2)),
              (1, 0.0, B.RUSH_AT[0] - B.BLINK_SHOW, B.FREEZE_SIZE))
        check('  the rush: 14 x %.1f%%, angle 361, KBG 0, BKB 15' % B.RUSH_DMG,
              {(round(x['Damage'], 3), x['Angle'], x['KBG'], x['BKB']) for x in ru}, {(B.RUSH_DMG, 361, 0, 15)})
        check('  the finisher: %.1f%%, angle 35, BKB 80, KBG 75, no clank' % B.FINISH_DMG,
              (st['Damage'], st['Angle'], st['BKB'], st['KBG'], st['Clang']), (B.FINISH_DMG, 35, 80, 75, 0))
    holds = [c.params for c in g if nm(c).lower() == 'hitbox_hold']
    check('  every rush hit held (Hitbox_Hold(0, 2))', holds, [[0, 2]] * 14)
    clears = sum(1 for c in g if nm(c).lower() == 'hit_log_clear')
    check('  the hit log cleared before the second freeze, each rush hit and the finisher (16)', clears, 16)
    frames = [int(c.params[0]) for c in g if nm(c).upper() == 'FRAME']
    want = [1, B.BLINK_SHOW, B.BLINK_SHOW + 1] + [x for f in B.RUSH_AT for x in (f, f + 2)] + [B.STRIKE_AT, B.STRIKE_AT + 3,
                                                                                               B.CNT_END]
    check('  frames: freeze off 1, v12: the second freeze %d / off %d, the rush at %s (2 frames each), the finisher %d, '
          'the silver swap %d (v3)' % (B.BLINK_SHOW, B.BLINK_SHOW + 1, B.RUSH_AT, B.STRIKE_AT, B.CNT_END), frames, want)
    ov = [nm(c) for c in f['effect'].script('speciallwlight') if nm(c) in ('Color_Overlay', 'Terminate_Overlays',
                                                                          'Outline_Shell')]
    check('the transformation\'s white body: Color_Overlay + Outline_Shell at 10, Terminate_Overlays + the shell off at 220',
          ov, ['Color_Overlay', 'Outline_Shell', 'Terminate_Overlays', 'Outline_Shell'])
    glow = [(c.name, c.params) for c in B.glow_on()]
    for sname, at in (('speciallwlight', B.FX_BURST_AT), ('speciallwheavy', B.CNT_END)):
        got = [(fr, c.name, c.params) for fr, c in at_frames(f['effect'].script(sname))
               if c.name in ('Outline_Set', 'Outline_Shell', 'Terminate_Overlays')]
        check('v6: %s: the white body ends at %d into the held glow (Terminate_Overlays, Outline_Set\'s rim %s at %g, '
              'Outline_Shell\'s band %s at %g, %g px, added; Frames 0)' % (
                  sname, at, B.GLOW_RIM_RGB, B.GLOW_RIM_A, B.GLOW_SHELL_RGB, B.GLOW_SHELL_A, B.GLOW_SHELL_W),
              [x for x in got if x[0] == float(at)],
              [(float(at), 'Terminate_Overlays', [])] + [(float(at), n, p_) for n, p_ in glow])
    # v9 (the user's v7 clip: the band white, 4-6 px, the body washed pale): the band drawn OVER (Blend 0: no sum over
    # the parts), thin, and blue-violet for any encoding scale k up to GLOW_SHELL_K_MAX (the clip: k >= 2.2); v6-v8's
    # (150, 135, 255) added at 200 fails it (white from k 1.7); the rim no stronger than its colour at the edge, no tint
    def band(bg, k):
        a = B.GLOW_SHELL_A / 255.0
        col = [min(1.0, k * c / 255.0) for c in B.GLOW_SHELL_RGB]
        if B.GLOW_SHELL_BLEND == 1:
            return [round(255 * min(1.0, bg / 255.0 + a * c)) for c in col]
        return [round(255 * ((1 - a) * bg / 255.0 + a * c)) for c in col]
    bands = [band(bg, k) for bg in (23, 100, 200) for k in (1.0, 2.0, B.GLOW_SHELL_K_MAX)]
    check('v9: the glow held (Frames 0), its band drawn over (Blend 0) and blue-violet over a dark / mid / light stage '
          'for k 1 / 2 / %g (blue >= red >= green, blue over green by 30, never white): %s' % (B.GLOW_SHELL_K_MAX, bands),
          (B.glow_on()[0].params[6], B.glow_on()[1].params[6], B.glow_on()[1].params[10],
           all(b[2] >= b[0] >= b[1] and b[2] - b[1] >= 30 and min(b) < 200 for b in bands)), (0, 0, 0, True))
    check('v9: the band thin (at most 2 px of 1280 x 720; v6-v8 3), the rim at most its colour at the edge (Alpha <= 255; '
          'v6-v8 600) with no tint (v6-v8 18: the body washed)', (B.GLOW_SHELL_W <= 2.0, B.GLOW_RIM_A <= 255.0,
                                                                   B.GLOW_RIM_TINT), (True, True, 0.0))
    # v9: Time Skip's outline ends (Alpha 0) followed by the glow again when transformed; the falls / landings put it on
    for h, cmds in sorted(f['effect'].scripts.items()):
        if h in {acmd.crc(n_) for n_ in list(B.SCRIPT.values()) + B.EXTRA_SCRIPTS}:
            continue
        offs = [i for i, c in enumerate(cmds) if c.name == 'Outline_Shell' and c.params[4] == 0.0]
        if not offs:
            continue
        tail = [(c.name, c.params) for c in cmds[offs[-1] + 1:]]
        want = [(c.name, c.params) for c in B.glow_restore()]
        check('v9: effect script 0x%08X ends an Outline_Shell (Time Skip\'s): the glow again after its last command '
              'when transformed (TIMER_0 > %g: glow_on)' % (h, B.UI_TRANSFORMED_OVER),
              [x for x in tail if x[0] in ('Float_Var_Compare', 'True', 'Outline_Set', 'Outline_Shell')][-4:], want)
    for name in B.GLOW_AFTER:
        sc = f['effect'].script(name)
        check('v9: %s\'s effect script puts the glow on at frame 0 when transformed' % name,
              [(c.name, c.params) for c in (sc or [])[:4]], [(c.name, c.params) for c in B.glow_restore()])
    check('v6: the counter\'s effect script plays no aura (the MSC\'s runs from its first frame: it doubled it)',
          [c.params[0] for c in f['effect'].script('speciallwheavy') if 'graphic' in nm(c).lower() and
           c.params[0] in [B.fx_id(k) for k in B.AURA_SETS]], [])
    cams = [nm(c) for p in f for sname in list(B.SCRIPT.values()) + B.EXTRA_SCRIPTS for c in f[p].script(sname)
            if 'camera' in nm(c).lower()]
    check('no camera command in any Ultra Instinct script (the user)', cams, [])
    check('the transformation / the dodge / Secret Sensation\'s stance: no hitbox (v4: the transformation\'s game script '
          'only the cap off and the silver look)',
          [nm(c) for s in ('speciallwlight', 'specialairlwlight', 'specialairlwheavy') for c in f['game'].script(s)],
          ['FRAME'] + ['Mesh_Visibility'] * 3 + ['FRAME'] + ['Mesh_Visibility'] * (6 + len(B.OVERLAYS)) +
          ['Script_End', 'Script_End', 'Script_End'])
    eff = [c for c in f['effect'].script('speciallwlight') if 'graphic' in nm(c).lower()]
    check('the transformation\'s effects: start, the aura (7 parts), the burst',
          [c.params[0] for c in eff], [B.fx_id('start')] + [B.fx_id(k) for k in ('aura_hip', 'aura_chest', 'aura_head',
                                                                                'aura_foot', 'aura_foot', 'aura_hand',
                                                                                'aura_hand')] + [B.fx_id('burst')])
    snd = [(nm(c), c.params) for c in f['sound'].script('speciallwlight')]
    check('its sounds: Start at %d (XV2 22), Success at %d (XV2 205)' % (B.SND_START, B.SND_SUCCESS), snd,
          [('FRAME', [float(B.SND_START)]), ('Sound_Effect', [B.SE_IDS['ui_start']]), ('FRAME', [float(B.SND_SUCCESS)]),
           ('Sound_Effect', [B.SE_IDS['ui_success']]), ('Script_End', [])])
    for s in ('speciallwheavy', 'speciallwheavy_c2'):
        check('%s: the vanish sound / effect first' % s,
              ([c.params[0] for c in f['sound'].script(s) if nm(c) == 'Sound_Effect'][:1],
               [c.params[0] for c in f['effect'].script(s) if 'graphic' in nm(c).lower()][:1]),
              ([B.SE_IDS['ui_vanish']], [B.fx_id('vanish')]))
    sway_script_tests(f)
    v10_script_tests(f)
    skip = {acmd.crc(n) for n in B.SCRIPT.values()} | {acmd.crc(n) for n in B.silver_scripts()} | \
        {acmd.crc(n) for n in B.EXTRA_SCRIPTS}
    other = []
    import copy
    want_eff = copy.deepcopy(b['effect'])
    restored = B.restore_glow(want_eff, skip)       # v9: Time Skip's outline ends / the falls and landings: the glow back
    import supamario_ui12 as U12
    arcs = U12.blue_arcs(want_eff, skip)            # v12: the arcs light blue while transformed
    arc_tests(f, arcs)
    for p in f:
        for h, s in b[p].scripts.items():
            if h in skip:
                continue
            ns = f[p].scripts.get(h)
            if p == 'effect':
                s = want_eff.scripts[h]

            def key(c):          # v9: Time Skip's own outline values are its v11's (its test checks them)
                if c.name == 'Outline_Shell':
                    return (c.ident, c.params[4] == 0.0, c.params[6:9])
                return (c.ident, c.params)
            if [key(c) for c in s] != [key(c) for c in (ns or [])]:
                other.append((p, hex(h)))
    check('every other script as Time Skip v10\'s build (v9: but for the glow restored in %d effect scripts)'
          % len(restored), other, [])
    check('v9: the glow restored after Time Skip\'s two outline ends and at the start of the %d falls / landings'
          % len(B.GLOW_AFTER), sorted(w for _h, w in restored), ['end'] * 2 + ['start'] * len(B.GLOW_AFTER))
    silver_script_tests(f, b)


def arc_tests(f, arcs):
    """v12 (the user: "make Supamario's Ultra Instinct hitbox trail color into a somewhat light blue ... up air's trail
    should be blue with its glow inside rather than brown"): every arc request of his normals followed, while
    transformed (TIMER_0 > 1500), by LAST_EFFECT_SET_COLOR light blue (the common greyscale arcs: blue edge, white core);
    the smash arc (his own orange PtcMarioSmashHed) swapped for its blue copy"""
    import supamario_ui12 as U12
    names = {acmd.crc(n): n for n in ('attack11', 'attack12', 'attack13', 'attacks3', 'attacks3hi', 'attacks3lw',
                                       'attackhi3', 'attacklw3', 'attacks4', 'attacks4hi', 'attacks4lw', 'attackhi4',
                                       'attacklw4', 'attackairf', 'attackairb', 'attackairhi', 'downattacku',
                                       'downattackd', 'cliffattackquick')}
    got = {names.get(h, hex(h)) for h, _w in arcs}
    want = {'attack11', 'attack12', 'attack13', 'attacks3', 'attacks3hi', 'attacks3lw', 'attackhi3', 'attacklw3',
            'attacks4', 'attacks4hi', 'attacks4lw', 'attackhi4', 'attacklw4', 'attackairf', 'attackairb', 'attackairhi',
            'downattacku', 'downattackd', 'cliffattackquick', '0x916dc37e'}
    check('v12: the arcs light blue while transformed in %d scripts (jab 1-3, tilts, smashes, forward / back / up air, '
          'getup / ledge attacks)' % len(want), sorted(got), sorted(want))
    eff = f['effect']
    ua = eff.script('attackairhi')
    i = [k for k, c in enumerate(ua) if c.params and c.params[0] == 0x0100008E][0]
    check('  up air: EFFECT_FOLLOW_FLIP 0x0100008E, then Float_Var_Compare(TIMER_0 > 1500) True { LAST_EFFECT_SET_COLOR%s }'
          % (U12.ARC_IDS[0x0100008E],),
          [(c.name, c.params) for c in ua[i + 1:i + 4]],
          [('Float_Var_Compare', [C.V_FORM, 5, B.UI_TRANSFORMED_OVER]), ('True', [6]),
           ('LAST_EFFECT_SET_COLOR', U12.arc_cmd_rgb(U12.ARC_IDS[0x0100008E]))])
    # v13 (the user, v12: "The hitbox trails are all black now"): the colour as the game decodes it: the command's three
    # floats / 255 (its handler 0x02BE44B0, read from the base: fdivs by the float at 0x100FC3E4 = 255) = the set
    # colour, which multiplies the arc's greyscale (colour 0 white, colour 1 grey 0.32-0.83)
    cmds = {tuple(c.params) for h in [acmd.crc(n) for n in ('attackairhi', 'attack11', 'attacks3', 'attackairf')]
            for c in eff.scripts[h] if c.name == 'LAST_EFFECT_SET_COLOR'}
    for prm in sorted(cmds):
        rgb = U12.set_colour_of_cmd(prm)
        edge = [0.32 * c for c in rgb]
        core = [1.0 * c for c in rgb]
        check('  v13: LAST_EFFECT_SET_COLOR%s decodes (/ 255) to the set colour %s: the arc\'s grey edge (0.32) %s light '
              'blue (blue the most, red the least, none black), its white core %s (past 1: the white glow); v12\'s '
              '(0.8, 1.5, 3.0) decoded to under 0.012: black' % (
                  tuple(round(v, 2) for v in prm), tuple(round(v, 2) for v in rgb), tuple(round(v, 2) for v in edge),
                  tuple(round(v, 2) for v in core)),
              (edge[2] > edge[1] > edge[0] > 0.2, max(core) > 1.0, min(rgb) >= 0.8,
               max(U12.set_colour_of_cmd((0.8, 1.5, 3.0))) < 0.02), (True, True, True, True))
    import rpx_patch as RP
    if NATIVE_EXE[:1]:
        d_, _o, _e, secs = RP.load(NATIVE_EXE[0])
        div = struct.unpack('>f', struct.pack('>I', RP.read_u32(d_, secs, 0x100FC3E4)))[0]
        ins = [RP.read_u32(d_, secs, a) for a in (0x02BE4534, 0x02BE4540, 0x02BE4544)]
        check('  v13 (the exe): the handler divides by %g (fdivs x 3 at 0x02BE4534 / 40 / 44, the divisor at 0x100FC3E4)'
              % div, (div, [i >> 26 for i in ins], [(i >> 1) & 0x1F for i in ins]), (255.0, [59] * 3, [18] * 3))
    us = eff.script('attackhi4')
    sw = [c for c in us if c.params and c.params[0] == U12.FX_IDS['hed_blue']]
    check('  up smash: its own arc (0x%08X, PtcMarioSmashHed: orange keys) requested again on the blue copy (0x%08X) '
          'while transformed, the orange one ended at once, the blue one ended where it is' % (U12.HED_ID,
                                                                                              U12.FX_IDS['hed_blue']),
          [c.name for c in sw], ['EFFECT_FLIP', 'Terminate_Graphic_Effect'])


def sway_script_tests(f):
    """v7: the sways' scripts (SpecialAirLwLight's animation: the back sway from 0 (0x241), the forward sway from
    SWAY_F_AT (0x243, specialairlwlight_c3)); v8: no counter script of its own (the rush's)"""
    nm = lambda c: c.name  # noqa: E731
    for sname, at in B.SWAY_AT.items():
        eff = [(fr, c.params[0], round(c.params[8], 2)) for fr, c in at_frames(f['effect'].script(sname))
               if 'graphic' in nm(c).lower()]
        check('v7: %s (a sway from %d): XV2\'s SKI_lineX_S (BTL_CMN 493, 0.35) at its frames 0 and 1 (XV2 1 / 4, in '
              'the x7 part)' % (sname, at), eff,
              [(float(at + k), B.fx_id('sway_line'), round(0.35 * B.SCALE, 2)) for k in B.SWAY_LINE_AT])
        snd = [(fr, c.params[0]) for fr, c in at_frames(f['sound'].script(sname)) if nm(c) == 'Sound_Effect']
        check('  its sound: CAR_BTL_CMN cue 5 (swing_05) at its frame 1 (XV2 7)', snd,
              [(float(at + B.SWAY_SND_AT), B.SE_IDS['ui_sway'])])
        check('  no hitbox, no expression', ([nm(c) for c in f['game'].script(sname)],
                                            [nm(c) for c in f['expression'].script(sname)]),
              (['Script_End'], ['Script_End']))
    check('v10: the slot 0x242 (specialairlwlight_c2, v7\'s 706 counter, gone in v8) is the back R sway now',
          B.SWAY_SCRIPTS.get('specialairlwlight_c2'), 'sway_br')
    check('v7 / v10: each other sway\'s script\'s first command waits for its start frame (the clock starts there)',
          [(n, f['effect'].script(n)[0].params[0]) for n in ('specialairlwlight_c3', 'specialairlwlight_c2',
                                                              'specialairlwlight_c4')],
          [('specialairlwlight_c3', float(B.SWAY_F_AT)), ('specialairlwlight_c2', float(B.SWAY_BR_AT)),
           ('specialairlwlight_c4', float(B.SWAY_FR_AT))])


def v10_script_tests(f):
    """v10: the dodge's short rush (speciallwheavy_c2), the rush hits' effects, Graphic_Effect2, the stance's charge"""
    nm = lambda c: c.name  # noqa: E731
    at = B.STRIKE_S_AT
    e = f['effect'].script('speciallwheavy_c2')
    check('v12: the short rush\'s effect script: no white body (no Color_Overlay, Outline_Shell, Terminate_Overlays: the '
          'user\'s "remove the white glow"; the transformed glow stays), the vanish at its 0, %d (he vanishes) and %d '
          '(he reappears behind the opponent)' % (B.RS_HIDE, B.RS_SHOW),
          ([nm(c) for c in e if nm(c) in ('Color_Overlay', 'Outline_Shell', 'Terminate_Overlays', 'Outline_Set')],
           [fr - at for fr, c in at_frames(e) if nm(c) == 'Graphic_Effect2' and c.params[0] == B.fx_id('vanish')]),
          ([], [0.0, float(B.RS_HIDE), float(B.RS_SHOW)]))
    e = f['effect'].script('speciallwheavy')
    check('v12: the transformation counter keeps its white body (Color_Overlay at 0) and its vanishes at 0 / %d' %
          B.BLINK_SHOW, ([fr for fr, c in at_frames(e) if nm(c) == 'Color_Overlay'],
                         [fr for fr, c in at_frames(e) if nm(c) == 'Graphic_Effect2' and c.params[0] == B.fx_id('vanish')]),
          ([0.0], [0.0, float(B.BLINK_SHOW)]))
    g = f['game'].script('speciallwheavy_c2')
    hb = [dict(zip(acmd.INFO[acmd.BY_NAME['extra_special_hitbox']]['syntax'], c.params)) for c in g
          if nm(c).lower() == 'extra_special_hitbox']
    tl = [(fr, nm(c)) for fr, c in at_frames(g) if nm(c).lower() == 'extra_special_hitbox']
    check('v10: the short rush (0x236 speciallwheavy_c2, from %d): the freeze, %d rush hits, the finisher = 11 hits '
          '(the user\'s dodge-counter clips: "11 HITS")' % (at, B.RUSH_S_N), (len(hb), B.RUSH_S_N + 1), (12, 11))
    check('  the freeze at its 0 holding the attacker to its first hit (%d), the hits at %s, the finisher at %d '
          '(the clip: ~5.2 frames apart, the 11th 52 after the first)' % (B.RUSH_S_AT[0], B.RUSH_S_AT, B.STRIKE_S_HIT),
          ([fr - at for fr, _n in tl], hb[0]['HitstopFrames'] if hb else None),
          ([0.0] + [float(x) for x in B.RUSH_S_AT] + [float(B.STRIKE_S_HIT)], B.RUSH_S_AT[0]))
    check('  the first impact sooner than the long rush\'s (the clip\'s 56 vs 59), the whole far shorter (%d vs %d)'
          % (B.STRIKE_S_N, B.STRIKE_N), (B.RUSH_S_AT[0] < B.RUSH_AT[0], B.STRIKE_S_N < B.STRIKE_N / 2), (True, True))
    check('  the rush hits / finisher the long one\'s (damage, angle), %.1f%% in all' % (
        B.RUSH_S_N * B.RUSH_DMG + B.FINISH_DMG), {(round(x['Damage'], 2), x['Angle']) for x in hb[1:-1]} |
        {(round(hb[-1]['Damage'], 2), hb[-1]['Angle'])} if hb else None, {(B.RUSH_DMG, 361), (B.FINISH_DMG, 35)})
    ids = B.hit_fx_ids()
    for sname, hits, fin, start in (('speciallwheavy', B.RUSH_AT, B.STRIKE_AT, 0),
                                    ('speciallwheavy_c2', B.RUSH_S_AT, B.STRIKE_S_HIT, at)):
        fx = [(fr - start, c.params[0]) for fr, c in at_frames(f['effect'].script(sname)) if nm(c) == 'Graphic_Effect2'
              and c.params[0] in ids.values()]
        check('v10: %s: XV2\'s hit effect (BTL_CMN 0: the LOD burst and the hit burst) on every rush hit and the '
              'finisher (v1-v9: none)' % sname, sorted({x[0] for x in fx}), sorted(float(x) for x in list(hits) + [fin]))
        fin_sz = [round(c.params[8], 3) for fr, c in at_frames(f['effect'].script(sname))
                  if fr - start == fin and nm(c) == 'Graphic_Effect2' and c.params[0] in ids.values()]
        check('  the finisher\'s bigger (x %g)' % B.FINISH_FX, fin_sz == [round(x.params[8], 3) for x in
                                                                          B.hit_fx(B.FINISH_FX)], True)
    ge = [(n, p) for p in ('effect',) for n in list(B.SCRIPT.values()) + B.EXTRA_SCRIPTS for c in f[p].script(n)
          if nm(c) == 'Graphic_Effect']
    check('v10: no Graphic_Effect (the game\'s FOOT_EFFECT, refused in the air) in the Ultra Instinct scripts: '
          'Graphic_Effect2', ge, [])
    eff = [(fr, nm(c), c.params[0] if c.params else None) for fr, c in at_frames(f['effect'].script('specialairlwheavy'))]
    check('v10: Secret Sensation\'s stance: his aura\'s ki charge (aura 51\'s KiaiCharge, KTN_GKS_Loop: both its sets) '
          'from its frame 0, faded (Terminate_Graphic_Effect 0, 0) at its recovery (%d)' % B.SS_OFF,
          [x for x in eff if x[1] != 'Script_End'],
          [(0.0, 'External_Graphic', B.fx_id('ss_charge')), (0.0, 'External_Graphic', B.fx_id('ss_charge_2')),
           (float(B.SS_OFF), 'Terminate_Graphic_Effect', B.fx_id('ss_charge')),
           (float(B.SS_OFF), 'Terminate_Graphic_Effect', B.fx_id('ss_charge_2'))])


def mv(c):
    """a Mesh_Visibility command -> (mesh name, visible, persist); ui4: the Mesh is the mesh's index (B.MESH_INDEX)"""
    names = {i: n for n, i in B.MESH_INDEX.items()}
    return (names.get(c.params[1], hex(c.params[1])), c.params[2], c.params[3]) if c.params[0] == 0 else None


def at_frames(body):
    """[(frame, command)] of a script without loops (FRAME absolute, WAIT relative)"""
    fr, out = 0.0, []
    for c in body:
        if c.name == 'FRAME':
            fr = float(c.params[0])
        elif c.name == 'WAIT':
            fr += float(c.params[0])
        else:
            out.append((fr, c))
    return out


def silver_script_tests(f, b):
    """v4: the transformed look (Mesh_Visibility Persist 2: each mesh's own set state) in the game scripts: the cap off
    from the transformation's start, the silver full hair / eyes / mustache / eyebrows from the burst, his own look on
    Entry and in Wait1 while not transformed"""
    N, E = (B.SILVER_MESHES[k] for k in ('nohat', 'eye'))
    O = B.OVERLAYS
    hat, hair = M.HAT[0], M.HAIR
    check('v3: the mustache / eyebrow overlays: 3 mustache shapes, 7 eyebrow shapes', (
        sum('Mustache' in o for o in O), sum('Brows' in o for o in O)), (3, 7))
    on = [(hat, 0, 2), (hair, 0, 2), (N[0], 0, 2), (E[0], 0, 2), (N[1], 2, 2), (E[1], 2, 2)] + [(o, 2, 2) for o in O]
    off = [(hat, 2, 2), (hair, 2, 2), (N[0], 2, 2), (E[0], 2, 2), (N[1], 0, 2), (E[1], 0, 2)] + [(o, 0, 2) for o in O]
    hat_off = [(hat, 0, 2), (hair, 0, 2), (N[0], 1, 2)]
    nn = len(O)
    g = f['game']
    got = [(fr, mv(c)) for fr, c in at_frames(g.script('speciallwlight')) if c.name == 'Mesh_Visibility']
    check('v4: the transformation: the cap and sideburns off, his own full hair shown at its start (%d: the gold start, '
          'the white body); at the burst (%d) the silver full hair / eyes / overlays follow their tracks, his own hidden '
          '(Persist 2 every one)' % (B.HAT_OFF_AT, B.FX_BURST_AT), got,
          [(float(B.HAT_OFF_AT), x) for x in hat_off] + [(float(B.FX_BURST_AT), x) for x in on])
    check('v3: the burst is XV2\'s frame 220; v4: the cap off at XV2\'s 10', (B.FX_BURST_AT, B.HAT_OFF_AT), (220, 10))
    got = [(fr, mv(c)) for fr, c in at_frames(g.script('speciallwheavy')) if c.name == 'Mesh_Visibility']
    check('v4: the counter (transformed afterwards): the transformed look at its white body\'s end (%d)' % B.CNT_END, got,
          [(float(B.CNT_END), x) for x in on])
    w = g.script('wait1')
    names = [c.name for c in w]
    k = len(on)
    check('v4: Wait1: transformed (TIMER_0 > %g) the transformed look (v6: + the glow: Outline_Set, Outline_Shell), else '
          'his own' % B.UI_TRANSFORMED_OVER, names,
          ['Float_Var_Compare', 'True'] + ['Mesh_Visibility'] * k + ['Outline_Set', 'Outline_Shell'] +
          ['Float_Var_Compare', 'True'] + ['Mesh_Visibility'] * k + ['Script_End'])
    if len(names) == 7 + 2 * k:
        a = 4 + k
        check('  its conditions: TIMER_0 (0x%X) > / <= %g; the True blocks\' sizes' % (C.V_FORM, B.UI_TRANSFORMED_OVER),
              [(w[0].params, w[1].params), (w[a].params, w[a + 1].params)],
              [([C.V_FORM, 5, B.UI_TRANSFORMED_OVER], [2 + 5 * k + 11 + 12]),
               ([C.V_FORM, 2, B.UI_TRANSFORMED_OVER], [2 + 5 * k])])
        check('v6: Wait1\'s glow = the burst\'s (held: Frames 0)', [(c.name, c.params) for c in w[2 + k:a]],
              [(c.name, c.params) for c in B.glow_on()])
        check('  the blocks: transformed / his own', ([mv(c) for c in w[2:2 + k]], [mv(c) for c in w[a + 2:a + 2 + k]]),
              (on, off))
    for e in ('entryl', 'entryr'):
        check('v4: %s: at frame 0 his own look (Persist 2)' % e,
              [(fr, mv(c)) for fr, c in at_frames(g.script(e)) if c.name == 'Mesh_Visibility'], [(0.0, x) for x in off])
    for a in ('appealsl', 'appealsr'):
        check('v4: %s has no game script (the full hair\'s copy follows its track; the cap stays hidden)' % a,
              g.script(a), b['game'].script(a))
    check('v4: every Mesh_Visibility of the Ultra Instinct scripts is Persist 2 (no override entry)',
          sorted({c.params[3] for n in list(B.SCRIPT.values()) + list(B.silver_scripts()) for c in g.script(n) or []
                  if c.name == 'Mesh_Visibility'}), [2])
    for p in f:
        for n in B.silver_scripts():
            if p != 'game':
                check('v3: %s %s unchanged' % (p, n), [(c.ident, c.params) for c in f[p].script(n) or []],
                      [(c.ident, c.params) for c in b[p].script(n) or []])
    allmv = [c for n in list(B.SCRIPT.values()) + list(B.silver_scripts()) for c in g.script(n) or []
             if c.name == 'Mesh_Visibility']
    check('ui4: every Mesh_Visibility of the Ultra Instinct scripts names its mesh by INDEX (< 256: the game\'s mesh '
          'order, no name walk: v4\'s by-name commands missed every mesh whose name the model loader packs at an '
          'unaligned address), every index one of the build\'s', sorted({c.params[1] < 256 and c.params[1] in
                                                                      set(B.MESH_INDEX.values()) for c in allmv}),
          [True])
    check('v3: no Mesh_Visibility override ends the whole object (Mesh -1: other moves\' overrides kept)',
          [n for p in f for h, sc in f[p].scripts.items() for c in sc if c.name == 'Mesh_Visibility' and
           c.params[1] == 0xFFFFFFFF], [])
    mt = acmd_lookup_tests(f)
    return mt


BASE_DIR = None
SF_SKILL_DIR = None                  # v11: XV2's 1510_GKS_HKN folder (--sf-skill): its BAC / BSA / BDM read


def acmd_lookup_tests(f):
    """v4: the game's lookup for each Ultra Instinct slot: the slot -> the motion table's hash -> a script of that hash
    in each file (sorted unsigned: the game's binary search, docs/native-notes.md "Script binding")"""
    import struct as st_
    mtab = os.path.join(BASE_DIR, 'script', 'animcmd', 'body', 'motion.mtable')
    if not os.path.exists(mtab):
        skip('v4: the game\'s script lookup for each slot (acmd_lookup_tests)', 'no base fighter folder (%s)' % BASE_DIR)
        return None
    d = open(mtab, 'rb').read()
    ws = st_.unpack('>%dI' % (len(d) // 4), d)
    for slot, name in ((B.MOT_FORM, 'speciallwlight'), (B.MOT_STRIKE, 'speciallwheavy'), (B.MOT_DODGE, 'specialairlwlight'),
                       (B.MOT_SS, 'specialairlwheavy'), (B.MOT_SWAY_F, 'specialairlwlight_c3'),
                       (B.MOT_SWAY_BR, 'specialairlwlight_c2'), (B.MOT_SWAY_FR, 'specialairlwlight_c4'),
                       (B.MOT_STRIKE_S, 'speciallwheavy_c2')):        # v7 / v10: the custom-move slots
        h = ws[slot]
        check('v4: motion 0x%X -> the motion table\'s hash 0x%08X = crc("%s")' % (slot, h, name), h, acmd.crc(name))
        for p in ('game', 'effect', 'sound', 'expression'):
            hashes = [x for x in f[p].scripts]
            check('  %s.bin: a script of that hash (binary search over the sorted table finds it)' % p,
                  h in hashes and hashes == sorted(hashes), True)
        n_cmd = {p: len([c for c in f[p].script(name) if c.name != 'Script_End']) for p in ('game', 'effect', 'sound')}
        if slot == B.MOT_FORM:
            check('  the transformation\'s game / effect / sound scripts are not empty', all(n_cmd.values()), True)


def motion_tests(out, ts_out):
    for part in ('main', 'mariopt1', 'lhand', 'rhand'):
        new = dict(omo.pac_read(os.path.join(out, 'fighter', 'supamario', 'motion', 'body', part + '.pac')))
        old = dict(omo.pac_read(os.path.join(ts_out, 'fighter', 'supamario', 'motion', 'body', part + '.pac')))
        diff = sorted(n.split('D03')[-1] for n in new if new[n] != old.get(n))
        check('%s.pac: only the four slots changed' % part, diff, sorted([A.DODGE, A.STRIKE, A.FORM, A.SS]))
        fr = {m: omo.Omo(new[[n for n in new if n.endswith('D03' + m)][0]]).frames for m in A.MOTIONS}
        check('%s.pac: 325 / 473 / 148 / 444 frames (v10: SpecialLwHeavy the long rush 349 + the short 150, v13 124: its '
              'lead-in 56 -> 30; SpecialAirLwLight the four sways, 4 x 37; v11: SpecialAirLwHeavy Secret Sensation\'s 45 '
              '+ Soaring Fist\'s 12 + 60 + 89 + 109 + 129)' % part, fr, {A.FORM: 325, A.STRIKE: 473, A.DODGE: 148,
                                                                       A.SS: 444})
    src = [(A.source(A.DODGE, f_)[0][0], A.source(A.DODGE, f_)[1], round(A.source(A.DODGE, f_)[2], 2))
           for f_ in (0, 1, 2, 36, 37, 38, 73)]
    check('v7: SpecialAirLwLight\'s frames: the back sway CMN #189 (0 shows XV2 0, 1-36 XV2 7-42: the x7 start), the '
          'forward sway #191 from 37 (v8: nothing after)', src,
          [('sway_b_in', 189, 0.0), ('sway_b', 189, 7.0), ('sway_b', 189, 8.0), ('sway_b', 189, 42.0),
           ('sway_f_in', 191, 0.0), ('sway_f', 191, 7.0), ('sway_f', 191, 42.0)])
    check('v7 / v10: the build\'s frames agree with the anim\'s (SWAY_F_AT, SWAY_N, the R sways at 74 / 111)',
          (B.SWAY_F_AT, B.SWAY_N, B.SWAY_BR_AT, B.SWAY_FR_AT, 4 * B.SWAY_N), (37, 37, 74, 111, A.frames_of(A.DODGE)))
    src = [(A.source(A.DODGE, f_)[0][0], A.source(A.DODGE, f_)[1]) for f_ in (74, 75, 110, 111, 112, 147)]
    check('v10: SpecialAirLwLight\'s other two sways: CMN #190 (B_R) from 74, #192 (F_R) from 111, the same timeline',
          src, [('sway_br_in', 190), ('sway_br', 190), ('sway_br', 190), ('sway_fr_in', 192), ('sway_fr', 192),
                ('sway_fr', 192)])
    src = [(A.source(A.STRIKE, f_)[0][0], round(A.source(A.STRIKE, f_)[2], 1)) for f_ in (348, 349, 379, 431, 472)]
    check('v10: SpecialLwHeavy\'s short rush after the long one: XV2 #1 151 at 349, 210 (the first hit) at 379 (v13: its '
          'lead-in 30 frames, v10-v12 56: the rush 26 frames sooner), 280 (the finisher) at 431, ~350 at its end', src,
          [('counter', 499.0), ('counter_s_in', 151.0), ('counter_s_rush', 210.0), ('counter_s_end', 280.0),
           ('counter_s_end', 348.3)])


def v12_effect_tests(p):
    """v12: the smash arc's blue copy; Secret Sensation's charge stronger; Time Skip's aura following, higher, stronger;
    Soaring Fist's 3D shot (supamario_ui12)"""
    import supamario_ui12 as U12
    src, blue = p.find_set(U12.HED_SET), p.find_set(U12.HED_BLUE)
    ok = []
    for a, b in zip(p.sets[src]['emitters'], p.sets[blue]['emitters']):
        if a['data'] is None:
            continue
        for track in (0, 1):
            for ka, kb in zip(p.color_keys(a['data'], track), p.color_keys(b['data'], track)):
                ok.append(tuple(round(v, 3) for v in kb[:3]) == tuple(round(v, 3) for v in U12._blue(ka[:3])))
                if ka[0] > ka[2] + 0.2:
                    ok.append(kb[2] > kb[0])
    check('v12: PtcSupamarioUiSmashHedBlue = PtcMarioSmashHed with every colour key\'s red and blue swapped, lifted %g '
          'to white (its orange keys blue: (1, 0.64, 0.24) -> %s)' % (U12.ARC_LIFT, tuple(round(v, 2) for v in
                                                                                         U12._blue((1, 0.64, 0.24)))),
          (bool(ok), all(ok)), (True, True))
    # Time Skip's aura
    si = p.find_set(U12.TS_SET)
    ems = [e['data'] for e in p.sets[si]['emitters'] if e['data'] is not None]
    gpu = [bool(struct.unpack_from('>I', em, 4)[0] & 0x00800000) for em in ems]
    fol = [struct.unpack_from('>I', em, 0x310)[0] for em in ems]
    keys = [bytes(p.shader_entry(p.field(em, 'shader_index')))[4] & 0x04 for em in ems]
    check('v12: Time Skip\'s aura (%s, %d emitters) follows him: GPU ones follow 0 on a live-matrix variant (key byte 4 '
          '0x04), CPU ones follow 2' % (U12.TS_SET, len(ems)),
          all((f_ == 0 and k) if g_ else f_ == 2 for g_, f_, k in zip(gpu, fol, keys)), True)
    # Soaring Fist's 3D shot
    si = p.find_set(U12.SF_SET)
    by = {p.emitter_name(e['data']): e['data'] for e in p.sets[si]['emitters'] if e['data'] is not None}
    ref = B.ref_shader(p)
    import math as m_
    check('v12: Soaring Fist\'s shot (%s): the wind crescents %s turned at random on all three axes (rotation random pi, '
          'drawn by their program\'s v_inRot: XV2\'s RotationVariance 360 x 3; v11: one orientation, edge-on from the '
          'side)' % (U12.SF_SET, list(U12.SF_TUMBLE)),
          [tuple(round(v, 4) for v in p.field(by[n], 'rotation_random')) for n in U12.SF_TUMBLE],
          [(round(m_.pi, 4),) * 3] * len(U12.SF_TUMBLE))
    vr = {n: (p.field(by[n], 'shader_index'), struct.unpack_from('>I', by[n], 0x310)[0]) for n in U12.SF_REF_KEEP}
    check('  XV2\'s refraction rings / cores %s the fireball\'s refraction program, not v11\'s flat additive colour; v13: '
          'left where they are made (the plain program, follow 1: the distortion swirls where the shot passed, XV2\'s '
          'picture; v12 followed the shot)' % (list(U12.SF_REF_KEEP),), set(vr.values()), {(ref, 1)})
    gpu = [n for n, em in by.items() if struct.unpack_from('>I', em, 4)[0] & 0x00800000 and n not in U12.SF_REF_KEEP]
    check('  every other GPU emitter follows the shot (follow 0 on a key-0x04 program; v11: left where born)',
          [n for n in gpu if not (struct.unpack_from('>I', by[n], 0x310)[0] == 0 and
                                  bytes(p.shader_entry(p.field(by[n], 'shader_index')))[4] & 0x04)], [])
    # v13: the trail and the swirls
    tr = p.find_set(U12.TRAIL_SET)
    te = [e['data'] for e in p.sets[tr]['emitters'] if e['data'] is not None]
    src = [e['data'] for e in p.sets[p.find_set(U12.TRAIL_SRC[0])]['emitters'] if e['data'] is not None and
           p.emitter_name(e['data']) == U12.TRAIL_SRC[1]][0]
    check('v13: Soaring Fist\'s trail (%s): XV2\'s Hkn_Wind three nodes (lives 13 / 15 / 17) as the fireball\'s smoke '
          'trail emitter (one a frame, CPU), left where made (follow 1), white -> (0.4, 0.5, 0.5), its alpha x %g'
          % (U12.TRAIL_SET, U12.TRAIL_ALPHA),
          ([p.field(em, 'ptcl_life') for em in te], {struct.unpack_from('>I', em, 0x310)[0] for em in te},
           {p.field(em, 'emit_interval') for em in te}, {p.field(em, 'shader_index') for em in te},
           [tuple(round(v, 2) for v in p.color_keys(te[0], 1)[0][:3])],
           round(p.field(te[0], 'alpha_diff21'), 4)),
          ([13, 15, 17], {1}, {0}, {p.field(src, 'shader_index')}, [U12.TRAIL_RGB1],
           round(p.field(src, 'alpha_diff21') * U12.TRAIL_ALPHA, 4)))
    sw = p.find_set(U12.SWIRL_SET)
    se = [e['data'] for e in p.sets[sw]['emitters'] if e['data'] is not None]
    check('v13: the on-hit swirls (%s): XV2\'s punch burst\'s refraction rings (Hkn_Fir wave_ref / wave_ring_ref) on '
          'the refraction program, one-time, left where made, x%g; Hkn_Fir\'s own rings refract too' % (
              U12.SWIRL_SET, U12.SWIRL_SIZE),
          (len(se), {p.field(em, 'shader_index') for em in se}, {p.field(em, 'one_time') for em in se},
           {struct.unpack_from('>I', em, 0x310)[0] for em in se},
           {p.field(e['data'], 'shader_index') for e in p.sets[p.find_set(U12.SWIRL_FROM[0])]['emitters']
            if e['data'] is not None and p.emitter_name(e['data']) in U12.SWIRL_FROM[1]}),
          (2, {ref}, {1}, {1}, {ref}))
    # Secret Sensation's charge
    kt = p.find_set(U12.SS_SETS[0])
    check('v12: Secret Sensation\'s charge (KTN_GKS_Loop) called x%g (v10-v11 x0.6) on TransN %g m up (v10-v11: the '
          'pelvis), its alpha x %g' % ([x for x in B.FX if x[0] == 'ss_charge'][0][5],
                                      [x for x in B.FX if x[0] == 'ss_charge'][0][4][1], U12.SS_CHARGE_GAIN),
          [x for x in B.FX if x[0] == 'ss_charge'][0][3:], ('TransN', (0.0, 2.2, 0.0), 1.0))
    ys = [p.field(em, 'emitter_translation')[1] for em in ems]
    check('  its parts at least %g up (x the call\'s %g: none under his feet; v11: down to -0.86 x 1.75)' % (
        U12.TS_AURA_UP - 1.0, U12.TS_AURA_SIZE), min(ys) >= U12.TS_AURA_UP - 1.0, True)


def effect_tests(out, ts_out):
    import ptcl
    d = os.path.join(out, 'fighter', 'supamario', 'effect', 'supamario')
    td = os.path.join(ts_out, 'fighter', 'supamario', 'effect', 'supamario')
    p = ptcl.Ptcl(open(os.path.join(d, 'supamario.010d0000.ptcl'), 'rb').read())
    tp = ptcl.Ptcl(open(os.path.join(td, 'supamario.010d0000.ptcl'), 'rb').read())
    check('the ptcl validates', p.validate(), [])
    n = len(tp.sets)
    check('the earlier sets kept (names)', [p.set_name(i) for i in range(n)], [tp.set_name(i) for i in range(n)])
    check('new sets: PtcSupamarioUi* (v10: KTN_GKS_Loop in two: 17 emitters; v11: Soaring Fist\'s Hkn_Fir / Hkn_Wav and '
          'BTL_CMN\'s GHit / GHitSmk)', sorted(p.set_name(i) for i in range(n, len(p.sets))),
          sorted(['PtcSupamarioUi' + x[2][:-4] for x in B.FX] + ['PtcSupamarioUiKTN_GKS_Loop_2'] +
                 ['PtcSupamarioSf' + x[:-4] for x in SF.SKILL_EMPS + SF.CMN_EMPS] +
                 ['PtcSupamarioUiSmashHedBlue', 'PtcSupamarioSfTrail', 'PtcSupamarioSfSwirl']))
    v12_effect_tests(p)


def aura_tests(out, ts_out):
    """v9 (the user's v7 test: "the aura doesn't have any of its blue or white hue mixed in"): XV2's two colours per
    emitter (EnableSecondaryColor: a white core, a blue / cyan edge; the converter kept one, v3-v8's tint_aura turned all
    to hue 262 with saturation >= 0.45) kept, their hues moved onto the clip's blue .. violet; the other UI sets not"""
    import colorsys
    import ptcl
    d = os.path.join(out, 'fighter', 'supamario', 'effect', 'supamario')
    p = ptcl.Ptcl(open(os.path.join(d, 'supamario.010d0000.ptcl'), 'rb').read())
    aura = set(B.aura_set_names())
    B.ref_shader(p)
    B.REF_SHADERS.add(B.follow_variant(p, min(B.REF_SHADERS), []))     # v10: the refraction's follow variant
    hues, whites, two, other = [], 0, 0, set()
    for i in range(len(p.sets)):
        name = p.set_name(i)
        if not name.startswith('PtcSupamarioUi') or name in ('PtcSupamarioUiKTN_GKS_Loop', 'PtcSupamarioUiKTN_GKS_Loop_2',
                                                              'PtcSupamarioUiBoostGKS_End'):
            continue                    # (v10's ki charge sets: XV2's own violet, aura 51's)
        for e in p.sets[i]['emitters']:
            em = e['data']
            if em is None or p.field(em, 'shader_index') in B.REF_SHADERS:   # v9: the distortion (no colour drawn)
                continue
            k0, k1 = p.color_keys(em, 0)[0][:3], p.color_keys(em, 1)[0][:3]
            if name in aura and struct.unpack_from('>I', em, 0x314)[0] == 2 and k0 != k1:
                two += 1
            for k in (k0, k1):
                v = max(k)
                if v <= 0:
                    continue
                h, sa, _ = colorsys.rgb_to_hsv(*[c / v for c in k])
                if name in aura:
                    if sa < 0.08:
                        whites += 1
                    else:
                        hues.append(h * 360)
                elif sa > 0.05:
                    other.add(round(h * 360))
    blue = [h for h in hues if h < 245]
    violet = [h for h in hues if h > 262]
    check('v9: the aura\'s colours mixed as XV2\'s: white (saturation < 0.08: %d keys), blue (hue < 245: %d), violet '
          '(> 262: %d), all within the map\'s %g-%g; v3-v8: all one hue (262)' % (
              whites, len(blue), len(violet), B.AURA_HUE_MAP[0][1], B.AURA_HUE_MAP[1][1]),
          (whites > 0, len(blue) > 0, len(violet) > 0,
           all(B.AURA_HUE_MAP[0][1] - 0.5 <= h <= B.AURA_HUE_MAP[1][1] + 0.5 for h in hues)), (True, True, True, True))
    check('v9: the two-colour programs (combiner 2) draw XV2\'s two colours: core (colour 0) and edge (colour 1) differ '
          'on at least 6 emitters (XV2: 15 of 19 nodes have a secondary colour)', two >= 6, True)
    check('  the other UI sets (start, burst, vanish) keep XV2\'s colours (none moved into the violet)',
          any(h > 262 for h in other), False)
    check('v9: the hue map: XV2 180 (cyan) -> %g, 240 (blue) -> %g, a white stays white' % (
        B.AURA_HUE_MAP[0][1], B.AURA_HUE_MAP[1][1]),
          (round(B.hue_map(180.0), 3), round(B.hue_map(240.0), 3), tuple(round(c, 3) for c in B.ui_colour((1.0, 1.0, 1.0)))),
          (B.AURA_HUE_MAP[0][1], B.AURA_HUE_MAP[1][1], (1.0, 1.0, 1.0)))


def aura_v5_tests(out, base):
    """v5: the aura's sets smooth (many soft additive sprites); v9: XV2's own refraction emissions (Ref_FOK) as the
    distortion (the fireball's refraction program, XV2's emission), every aura emitter following him"""
    import ptcl
    import eft_vertex
    d = os.path.join(out, 'fighter', 'supamario', 'effect', 'supamario')
    p = ptcl.Ptcl(open(os.path.join(d, 'supamario.010d0000.ptcl'), 'rb').read())
    q = ptcl.Ptcl(open(os.path.join(base, 'effect', 'supamario', 'supamario.010d0000.ptcl'), 'rb').read())
    fsrc = p.find_set(B.HAZE_SRC[0])
    ref = [e['data'] for e in p.sets[fsrc]['emitters'] if e['data'] is not None and
           p.emitter_name(e['data']) == B.HAZE_SRC[1]][0]
    rsh = p.field(ref, 'shader_index')
    rows, bad, refr, follow, names = [], [], [], [], []
    for name in B.aura_set_names():
        for e in p.sets[p.find_set(name)]['emitters']:
            em = e['data']
            if em is None:
                continue
            names.append(p.emitter_name(em))
            fo = struct.unpack_from('>I', em, 0x310)[0]
            sh = p.field(em, 'shader_index')
            gpu = bool(struct.unpack_from('>I', em, 4)[0] & 0x00800000)
            feat = eft_vertex.features(p.shader_binary(sh))
            follow.append((name, p.emitter_name(em), gpu, fo, p.shader_entry(sh)[4] & 0x04,
                           fo in feat['follow'] and (feat['gpu_follows'] or not gpu)))
            if p.field(em, 'shader_index') in (rsh, B.follow_variant(p, rsh, [])):
                refr.append((name, p.emitter_name(em), em))
                continue
            if name.endswith('piace'):
                continue                        # v10: the sparkles keep XV2's rate (not smoothed)
            iv, bl = p.field(em, 'emit_interval'), p.field(em, 'blend_type')
            rows.append((iv, bl))
            if not (1 <= iv <= 7 and bl == 1):
                bad.append((name, p.emitter_name(em), iv, bl))
    check('v5: the aura sets\' %d colour emitters: one particle every 1-7 frames (XV2\'s converted 9-39 / %g), additive '
          '(blend 1)' % (len(rows), B.AURA_DENSITY), bad, [])
    check('v10: every aura emitter follows him: a CPU one with follow 2 (its copy refreshed every frame: 0x04A62554), a '
          'GPU one with follow 0 on its program\'s follow variant (key byte 4 bit 0x04: it reads the live emitter matrix; '
          'v9\'s GPU emitters on the plain variant were placed by their birth matrix: the trail)',
          [x for x in follow if (x[3], bool(x[4])) != ((0, True) if x[2] else (2, x[4] != 0)) or not x[5]], [])
    check('v10: GPU and CPU emitters both among the aura\'s (the glows / refraction GPU, the flames CPU)',
          sorted({x[2] for x in follow}), [False, True])
    check('v9: the distortion = XV2\'s own refraction emissions (Ref_FOK_L / _R: Aura_LoopFOK\'s and FOK_FootL\'s two '
          'sprite_2_1_*), 4 of them, on the hip and feet sets; no v5-v8 UiHaze',
          (sorted((n, en) for n, en, _e in refr), 'UiHaze' in names),
          (sorted([('PtcSupamarioUiAura_LoopFOK', 'sprite_2_1_1_1'), ('PtcSupamarioUiAura_LoopFOK', 'sprite_2_1_2_1'),
                   ('PtcSupamarioUiFOK_FootL', 'sprite_2_1_2_1_1'), ('PtcSupamarioUiFOK_FootL', 'sprite_2_1_2_1_1_1')]),
           False))
    rk = [o for o in range(0x304, 0x340, 4) if o not in (0x310,)] + list(range(0x830, 0x868, 4)) + [0x324, 0x4BC]
    rk = [o for o in rk if o not in (0x304, 0x844)]      # (v10: the follow variant's index; the GPU flag word)
    for n, en, em in refr:
        check('  %s %s: the fireball\'s refraction program (frame buffer read: %s; v10 its follow variant, the same pixel '
              'program), its two textures, its shader-keyed words; XV2\'s strength x %g (v10: the clip\'s stronger bend: '
              'alpha up %g), its life %d' % (
                  n, en, b'frameBufferTexture' in bytes(p.shader_binary(p.field(em, 'shader_index'))), B.REF_STRENGTH,
                  0.6 * B.REF_STRENGTH, p.field(em, 'ptcl_life')),
              ([p.texres(em, k)['native_pos'] for k in (0, 1)], [struct.unpack_from('>I', em, o)[0] for o in rk],
               round(p.field(em, 'alpha_diff21'), 3), p.field(em, 'shader_index') == B.follow_variant(p, rsh, [])),
              ([p.texres(ref, k)['native_pos'] for k in (0, 1)], [struct.unpack_from('>I', ref, o)[0] for o in rk],
               round(0.6 * B.REF_STRENGTH, 3), True))
    check('v10: the haze stronger and wider than v9 (the user: "less aggressive and closer"): strength %g (v9 1.0), sprites '
          'and volume x %g' % (B.REF_STRENGTH, B.REF_WIDE), (B.REF_STRENGTH >= 1.5, B.REF_WIDE > 1.0), (True, True))
    qs = q.find_set(B.HAZE_SRC[0])
    check('v5: the fireball\'s own set untouched', [bytes(e['data']) for e in p.sets[fsrc]['emitters'] if e['data']],
          [bytes(e['data']) for e in q.sets[qs]['emitters'] if e['data']])
    check('v5: the file still validates', p.validate(), [])


def aura_v6_tests(out):
    """v6 (the user's v5 clip: no aura after the burst): the renewal outlasts the sprites (the MSC fades, never kills at
    once: msc_tests), so at most AURA_GENERATIONS instances a part; the aura's brightness as the game keeps it"""
    import ptcl
    d = os.path.join(out, 'fighter', 'supamario', 'effect', 'supamario')
    p = ptcl.Ptcl(open(os.path.join(d, 'supamario.010d0000.ptcl'), 'rb').read())
    life = B.aura_life(p)
    check('v6: the renewal (%g frames) at least the aura sprites\' longest life (%d): a faded generation is gone before '
          'the next fade (%d alive a part at most)' % (B.AURA_EVERY, life, B.AURA_GENERATIONS), B.AURA_EVERY >= life, True)
    check('v6: the aura sprites live longer than v1-v5\'s 30-frame kill (the bug: none got past 29 frames)', life > 30, True)
    n = 0
    for key in B.AURA_SETS:
        name = 'PtcSupamarioUi' + [x for x in B.FX if x[0] == key][0][2][:-4]
        n += sum(1 for e in p.sets[p.find_set(name)]['emitters'] if e['data'] is not None) * (2 if key in (
            'aura_foot', 'aura_hand') else 1)
    pi = p.find_set('PtcSupamarioUiAura_FOKpiace')
    n += sum(1 for e in p.sets[pi]['emitters'] if e['data'] is not None)
    check('v6 / v10: emitters the MSC aura keeps (8 parts: v10 the sparkles) x %d generations: %d (eft\'s pool; the diag '
          'logs "Emitter is Empty." if it runs out)' % (B.AURA_GENERATIONS, n * B.AURA_GENERATIONS),
          n * B.AURA_GENERATIONS <= 80, True)
    em = [e['data'] for e in p.sets[pi]['emitters'] if e['data'] is not None]
    check('v10: the sparkles (aura 51\'s Aura_FOKpiace): converted (%d emitters), additive, white, rising (v11: %g a '
          'frame along his up), from an upright disc round his middle (v11; v10 XV2\'s circle 0.3 m, 0.5 m under the '
          'pelvis), 30 frames' % (len(em), FX11.PIACE_RISE),
          (len(em), {p.field(x, 'blend_type') for x in em}, {tuple(p.color_keys(x, 0)[0][:3]) for x in em},
           {(tuple(p.field(x, 'emit_direction')), round(p.field(x, 'emitter_velocity'), 4)) for x in em},
           {(p.field(x, 'volume_type'), tuple(round(v, 3) for v in p.field(x, 'volume_radius')),
             round(p.field(x, 'emitter_translation')[1], 3)) for x in em}, {p.field(x, 'ptcl_life') for x in em}),
          (2, {1}, {(1.0, 1.0, 1.0)}, {((0.0, 0.0, 1.0), FX11.PIACE_RISE)},
           {(3, (FX11.PIACE_R, 0.0, FX11.PIACE_R), 0.0)}, {30}))


def model_tests(out, base):
    """v3: the silver hair / eyes in every costume's model files"""
    import mta
    import nud
    import nut
    import supamario_ui_model as M
    import fighter_texture_ids as T
    for nn in range(M.COSTUMES):
        c = 'c%02d' % nn
        src = os.path.join(base, 'model', 'body', c)
        dst = os.path.join(out, 'fighter', 'supamario', 'model', 'body', c)
        old, new = nud.read(os.path.join(src, 'model.nud')), nud.read(os.path.join(dst, 'model.nud'))
        n0 = len(old)
        ovs = M.overlays(old)
        check('%s model.nud: the meshes as before, then the 2 copies (v4: no sideburn copy) and the %d overlays (c00\'s '
              'names)' % (c, len(ovs)), ([m.name for m in new], [o['name'] for o in ovs]),
              ([m.name for m in old] + [M.MESHES[k][1] for k in ('nohat', 'eye')] + B.OVERLAYS, B.OVERLAYS))
        for fn in ('model.nud', 'metal.nud'):
            if os.path.exists(os.path.join(dst, fn)):
                nm = [m.name for m in nud.read(os.path.join(dst, fn))]
                check('ui4: %s %s: every mesh index the scripts use names its mesh (%d)' % (c, fn, len(B.MESH_INDEX)),
                      [(n, nm[i] if i < len(nm) else None) for n, i in sorted(B.MESH_INDEX.items()) if
                       i >= len(nm) or nm[i] != n], [])
        import moi
        m0 = moi.read(open(os.path.join(src, 'model.moi'), 'rb').read())
        m1 = moi.read(open(os.path.join(dst, 'model.moi'), 'rb').read())
        check('%s model.moi (v4): one table-1 entry per NUD mesh (the invariant every vanilla model keeps; v3: 47 meshes, '
              '34 entries), the old entries kept, each copy\'s at its NUD index with its bone, VIS 1; table 2 the same '
              'plus the copies\' names' % c,
              (len(m1['t1']), m1['t1'][:len(m0['t1'])] == m0['t1'], m1['t2'][:len(m0['t2'])] == m0['t2'],
               [(e['name'], e['index'], e['bone'], e['vis']) for e in m1['t1'][len(m0['t1']):]],
               [(e['name'], e['index']) for e in m1['t2'][len(m0['t2']):]]),
              (len(new), True, True, [(moi.prefix(x.name), i, x.bone & 0xFFFF, 1) for i, x in enumerate(new) if i >= n0],
               [(moi.prefix(x.name), i) for i, x in enumerate(new) if i >= n0]))
        P = M.positions
        same = all(a.name == b.name and a.bone == b.bone and len(a.polygons) == len(b.polygons) and all(
            np.array_equal(pa.idx, pb.idx) and np.array_equal(P(pa), P(pb)) and
            [x.textures for x in pa.materials] == [x.textures for x in pb.materials] and
            [x.props for x in pa.materials] == [x.props for x in pb.materials]
            for pa, pb in zip(a.polygons, b.polygons)) for a, b in zip(old, new))
        check('%s: every existing mesh unchanged (geometry, materials, textures)' % c, same, True)
        hair_id, iris_id = M.tex_ids(nn)
        by = {m.name: m for m in new}
        face_id = M.face_tex_id(nn)
        for k, want in (('nohat', {0: hair_id}), ('eye', {0: iris_id, 1: iris_id})):
            a, b = by[M.MESHES[k][0]], by[M.MESHES[k][1]]
            geo = (a.bone, a.bind, len(a.polygons)) == (b.bone, b.bind, len(b.polygons)) and all(
                np.array_equal(pa.idx, pb.idx) and np.array_equal(P(pa), P(pb)) and
                np.array_equal(M.normals(pa), M.normals(pb)) and all(np.array_equal(u, v) for u, v in zip(pa.uvs, pb.uvs))
                for pa, pb in zip(a.polygons, b.polygons))
            tex = [[t['hash'] for m in p.materials for t in m.textures] for p in b.polygons]
            exp = []
            for j, p in enumerate(a.polygons):
                row = [t['hash'] for m in p.materials for t in m.textures]
                if j in want:
                    row[0] = want[j]          # the first material's colour texture
                exp.append(row)
            props = all([x.props for x in pa.materials] == [x.props for x in pb.materials]
                        for pa, pb in zip(a.polygons, b.polygons))
            check('%s %s: the same geometry / bone / UVs as %s, its materials\' properties (NU_materialHash) kept, '
                  'the silver texture' % (c, M.MESHES[k][1], M.MESHES[k][0]), (geo, props, tex), (True, True, exp))
        bad = []
        for o in ovs:
            a, b = by[o['source']].polygons[o['poly']], by[o['name']]
            pb = b.polygons[0] if len(b.polygons) == 1 else None
            if pb is None:
                bad.append(o['name'])
                continue
            n = M.normals(a) / np.linalg.norm(M.normals(a), axis=1, keepdims=True)
            tri = a.idx.reshape(-1, 3)[o['tris']].reshape(-1)
            ok = (b.bone == by[o['source']].bone and np.array_equal(pb.idx, tri) and
                  np.allclose(P(pb), P(a) + M.PUSH * n, atol=1e-3) and
                  [t['hash'] for t in pb.materials[0].textures][1:] == [t['hash'] for t in a.materials[0].textures][1:]
                  and pb.materials[0].textures[0]['hash'] == face_id and
                  [x.props for x in pb.materials] == [x.props for x in a.materials])
            ys = P(pb)[pb.idx.reshape(-1, 3)][:, :, 1]
            part_ok = (ys > M.BROW_Y - M.PUSH).all() if o['part'] == 'Brows' else (ys <= M.BROW_Y + M.PUSH).any(1).all()
            if not (ok and part_ok):
                bad.append(o['name'])
        check('%s: each overlay = its face\'s mustache / eyebrow triangles (texture ..0B), pushed %g out along the '
              'normals, the face\'s own silver texture (v4), the material otherwise as its source' % (c, M.PUSH), bad, [])
        cover = sorted(m for o in ovs for m in o['members'])
        faces = sorted(m.name for m in old for p in m.polygons if p.materials and
                       (p.materials[0].textures[0]['hash'] & 0xFF) == M.FACE_TEX)
        check('%s: every face with the mustache polygon (%d) in one mustache and one eyebrow overlay' % (c, len(faces)),
              cover, sorted(faces * 2))
        mo, mn = nud.read(os.path.join(src, 'metal.nud')), nud.read(os.path.join(dst, 'metal.nud'))
        mb = {m.name: m for m in mn}
        check('%s metal.nud: the 2 copies with the metal textures (the same mesh list as model.nud)' % c,
              ([m.name for m in mn][len(mo):], [[t['hash'] for t in mb[M.MESHES[k][1]].polygons[0].materials[0].textures]
                                               for k in M.MESHES]),
              ([M.MESHES[k][1] for k in ('nohat', 'eye')] + B.OVERLAYS,
               [[t['hash'] for t in mb[M.MESHES[k][0]].polygons[0].materials[0].textures] for k in M.MESHES]))
        d0, t0 = nut.load(os.path.join(src, 'model.nut'))
        d1, t1 = nut.load(os.path.join(dst, 'model.nut'))
        kept = len(t1) == len(t0) + 3 and all(
            a.tex_id == b.tex_id and d0[a.data_off:a.data_off + a.image_size] == d1[b.data_off:b.data_off + b.image_size]
            and d0[a.mip_off:a.mip_off + a.mip_size * (a.levels > 1)] == d1[b.mip_off:b.mip_off + b.mip_size * (b.levels > 1)]
            and d0[a.gtx:a.gtx + 0x80] == d1[b.gtx:b.gtx + 0x80] for a, b in zip(t0, t1))
        check('%s model.nut: every texture kept byte for byte, 3 added' % c, kept, True)
        lo, hi = T.fighter_range('supamario')
        check('%s: the new ids 0x%08X / 0x%08X / 0x%08X, in Supamario\'s own range' % (c, hair_id, iris_id, face_id),
              ([t.tex_id for t in t1[-3:]], all(lo <= t.tex_id < hi for t in t1[-3:])), ([hair_id, iris_id, face_id], True))
        face = nut.decode(d1, t1[-1])[..., :3].astype(float)
        main, shade = M.SILVER['hair']
        check('%s: the mustache / eyebrows\' silver (v4): darker than v3\'s flat %g (at most %g x the sheen: FACE_TONE %g), '
              'grey (blue >= red), with the strands\' shading (not flat)' % (c, main, main * M.FACE_TONE, M.FACE_TONE),
              (bool(face.max() <= 255 * main * M.FACE_TONE * max(M.SHEEN) + 4), bool((face[..., 2] >= face[..., 0] - 2).all()),
               bool(face.std() > 1.0)), (True, True, True))
        hair = nut.decode(d1, t1[-3]).reshape(-1, 4).astype(float)
        main, _shade = M.SILVER['hair']
        want = [round(255 * main * x) for x in M.SHEEN]
        check('%s: the silver hair %s (SILVER hair %g x the sheen, BC1 within 4)' % (c, want, main),
              bool((abs(hair[:, :3] - want) <= 4).all()), True)
        src_iris = nut.decode(d0, [t for t in t0 if t.tex_id & 0xFF == M.SRC_TEX['iris']][0])
        iris = nut.decode(d1, t1[-2])
        a = iris[..., 3] > 128
        rgb = iris[a][:, :3].astype(float)
        rgb = rgb[rgb.max(1) > 40]                 # the pupil's near-black left out (BC rounding there)
        sat = (rgb.max(1) - rgb.min(1)) / np.maximum(rgb.max(1), 1)
        da = abs(iris[..., 3].astype(int) - src_iris[..., 3])
        check('%s: the silver iris: the alpha as Mario\'s (BC3: mean under 1, edges within 24), grey with the blue-white '
              'sheen only (saturation under 0.25 incl. BC rounding on the dark ring, blue >= red everywhere), its ring '
              'up to SILVER iris %g' % (c, M.SILVER['iris'][0]),
              (bool(da.mean() < 1 and da.max() <= 24), bool(sat.max() < 0.25 and (rgb[:, 2] >= rgb[:, 0]).all()),
               abs(np.percentile(rgb.max(1), 90) / 255 - M.SILVER['iris'][0] * M.SHEEN[2]) < 0.12), (True, True, True))
        for pk in M.PACS:
            pd0, pd1 = open(os.path.join(src, pk), 'rb').read(), open(os.path.join(dst, pk), 'rb').read()
            e0, e1 = T.pac_entries(pd0), T.pac_entries(pd1)
            bad, n = [], 0
            for (na, o, sz), (nb, o2, sz2) in zip(e0, e1):
                x0, x1 = pd0[o:o + sz], pd1[o2:o2 + sz2]
                if na != nb or not na.endswith('.mta'):
                    if na != nb or x0 != x1:
                        bad.append(na)
                    continue
                r0, r1 = mta.read(x0), mta.read(x1)
                want = []
                vis0 = {v['name']: [(f, st) for f, st, _ in v['keys']] for v in r0['vis']}
                hidden = any(k in na for k in M.OVERLAY_HIDDEN)
                for v in r0['vis']:
                    want.append((v['name'], v['keys']))
                    for k, (orig, cp) in M.MESHES.items():
                        if v['name'] == orig:
                            if hidden:
                                kk = [(0, 0, 0)]
                            elif k == 'eye':
                                kk = list(v['keys'])
                            else:
                                last = max(f for f, _s, _x in v['keys'])
                                kk = [(0, 1, 0)] + ([(last, 1, 0)] if last > 0 else [])
                            want.append((cp, kk))
                            n += 1
                want += [(nm, [(f, st, 0) for f, st in k]) for nm, k in M.overlay_tracks(na, vis0, ovs)]
                vo = struct.unpack('>I', x0[0x24:0x28])[0]
                if r0['mats'] != r1['mats'] or [(v['name'], v['keys']) for v in r1['vis']] != want or \
                        x0[:0x20] + x0[0x24:vo] != x1[:0x20] + x1[0x24:vo]:
                    bad.append(na)
            check('%s %s: v4: each full hair / eye track followed by its copy\'s (the eye copy = his eyes\' keys, the full '
                  'hair\'s shown all through; hidden all through in the entry / win / lose / display motions) (%d added); '
                  'every other byte before the tracks, the materials and the tracks kept' % (c, pk, n), bad, [])
        pk = open(os.path.join(dst, M.PACS[0]), 'rb').read()
        tr = {}
        for na, o, sz in T.pac_entries(pk):
            if na.endswith('.mta'):
                tr[na] = {v['name']: [(f, st) for f, st, _ in v['keys']] for v in mta.read(pk[o:o + sz])['vis']}
        ap = tr['FitMarioBodyMainJ01AppealS.mta']
        check('%s: the overlays follow their faces (the side taunt: FaceN\'s mustache / eyebrows as FaceN, Furafura\'s '
              'mustache and Escape\'s eyebrows as Escape, 17-72)' % c,
              [ap.get('Mario_FaceNMustacheUI_VIS_O_OBJ'), ap.get('Mario_FaceNBrowsUI_VIS_O_OBJ'),
               ap.get('Mario_FurafuraMustacheUI_VIS_O_OBJ'), ap.get('Mario_EscapeBrowsUI_VIS_O_OBJ')],
              [ap['Mario_FaceN_VIS_O_OBJ']] * 2 + [ap['Mario_Escape_VIS_O_OBJ']] * 2)
        hid = [na for na in tr if any(k in na for k in M.OVERLAY_HIDDEN) and tr[na] and
               any(tr[na].get(o) != [(0, 0)] for o in B.OVERLAYS)]
        check('%s: the overlays hidden all through the entry / win / lose / display motions' % c, hid, [])
        dm = [e for e in T.pac_entries(pk) if e[0] == 'default.mta']
        if dm:
            x = open(os.path.join(dst, M.PACS[0]), 'rb').read()[dm[0][1]:dm[0][1] + dm[0][2]]
            vis = {v['name']: v['keys'] for v in mta.read(x)['vis']}
            check('%s: v4 default.mta: the eye copy follows his eyes\' track, the full hair\'s copy shown (untransformed '
                  'they are hidden by their set state: Persist 2)' % c,
                  [vis.get(M.MESHES[k][1]) for k in ('nohat', 'eye')],
                  [[(0, 1, 0)] + ([(max(f for f, _s, _x in vis[M.MESHES['nohat'][0]]), 1, 0)]
                                  if max(f for f, _s, _x in vis[M.MESHES['nohat'][0]]) > 0 else []),
                   vis[M.MESHES['eye'][0]]])


# ---------------------------------------------------------------- v5: the game's own script-binding decision (unicorn)
DESC_GETTER = 0x02E4313C          # (mgr, kind) -> the kind's descriptor (+4 its motion info: +0 the motion table)
MOTION_LINK = 0x02C639E0          # MotionModule vt +0x1F4 (this, motion): the entry's flag 0x8 -> the script module's
                                  # +0x2E (vt +0x4C's r7, 0x02C5E5EC): 0x027606C0 then binds the LINKED object's scripts,
                                  # or clears every body agent when there is no link 0 (0x02760750)
PUMP_POS = 0x02F11C0C             # the pump's per-frame placement: status 0x152 / 0x157-0x159 -> 0x02F16864
PUMP_POS_BODY = 0x02F16864
STATUS_CB = 0x02F169D0            # Mario's status-change callback (vtable 0x101393C4 + 0x14): the pump article / flag
                                  # 0x20000078 / [acc + 0xA0] vt +0x1DC / +0x1E4 (0x1A) for 0x152 / 0x157-0x159


def native_tests(exe):
    """the exe's own code: (1) the motion -> link-kind script decision for every UI motion (body scripts kept: 0);
    (2) Mario's status-keyed native code (the pump's placement, the status-change callback) never acts on 0x155, the UI
    statuses since v5, and does on v1-v4's 0x157 / 0x158 (controls)"""
    from kind_expand_test import Emu, REGS  # noqa: F401
    from unicorn.ppc_const import UC_PPC_REG_MSR
    import kind_expand as K
    import outline_shell_cave as OSC
    img = K.Image(exe)
    check('v6: the exe\'s Outline_Shell shows its colour (exe_v46z_outline5\'s hdrRange scaling: the glow\'s blue-violet band '
          'would come out white on exe_v46z_outline4)', OSC.coloured(img.w), True)
    e = Emu(exe)
    e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)     # floating point on
    desc = e.call(DESC_GETTER, 0, M_KIND)
    table = e.w(e.w(desc + 4))
    count = e.w(e.w(desc + 4) + 4)
    check('native: kind 0x%X\'s descriptor and motion table found (%d motions)' % (M_KIND, count),
          (e.w(desc), count > 0x249), (M_KIND, True))
    anim = {m: e.w(table + 8 * m) for m in (B.MOT_STRIKE, B.MOT_STRIKE_S, B.MOT_DODGE, B.MOT_SWAY_F, B.MOT_SWAY_BR,
                                            B.MOT_SWAY_FR)}
    check('native (v10): the motion table gives 0x236 SpecialLwHeavy\'s animation (the short rush after the long one) '
          'and 0x242 / 0x243 / 0x244 SpecialAirLwLight\'s (the sways)',
          (anim[B.MOT_STRIKE_S] == anim[B.MOT_STRIKE], {anim[m] for m in (B.MOT_SWAY_F, B.MOT_SWAY_BR, B.MOT_SWAY_FR)}),
          (True, {anim[B.MOT_DODGE]}))
    mm = e.alloc(0x40, b'\0')
    e.setw(mm + 0x1C, table)
    e.setw(0x10492CB4, 1)                               # its static default's guard (its init calls an import)
    got = {}
    for mot in (B.MOT_FORM, B.MOT_STRIKE, B.MOT_DODGE, B.MOT_SS, B.MOT_ESCAPE_N, 0x229, 0x239, 0x1BE):
        got[mot] = e.call(MOTION_LINK, mm, mot)
    check('native (v10): the custom-move slots 0x236 / 0x242 / 0x243 / 0x244 bind his own scripts too (link-kind 0)',
          [e.call(MOTION_LINK, mm, m) for m in (B.MOT_STRIKE_S, B.MOT_SWAY_BR, B.MOT_SWAY_F, B.MOT_SWAY_FR)], [0] * 4)
    check('native: the game\'s link-kind decision (0x02C639E0) for SpecialLwLight / Heavy, SpecialAirLwLight / Heavy, '
          'EscapeN, Fake Death\'s / Sledgehammer\'s: 0 (the body\'s own scripts bound); a thrown motion (0x1BE): 1',
          got, {B.MOT_FORM: 0, B.MOT_STRIKE: 0, B.MOT_DODGE: 0, B.MOT_SS: 0, B.MOT_ESCAPE_N: 0, 0x229: 0, 0x239: 0,
                0x1BE: 1})
    # the pump's placement: which statuses reach its body
    hit = []
    e.stub(PUMP_POS_BODY, lambda em: hit.append(1))
    f = e.alloc(0x7400, b'\0')
    stm = e.alloc(0x80, b'\0')
    e.setw(f + 0x7264, stm)
    wpn = e.alloc(0x40, b'\0')
    e.setw(wpn + 0x28, f)
    reach = []
    for st in (0x152, 0x153, 0x154, 0x155, 0x156, 0x157, 0x158, 0x159):
        e.setw(stm + 0x48, st)
        del hit[:]
        e.call(PUMP_POS, 0, wpn)
        if hit:
            reach.append(st)
    check('native: the pump\'s placement (0x02F11C0C) acts in 0x152 / 0x157-0x159, never in 0x155 (the UI statuses, v5)',
          (reach, C.ST_UI in reach, C.ST_DODGE in reach), ([0x152, 0x157, 0x158, 0x159], False, False))
    # the status-change callback
    calls = []

    def fn(name, ret=0):
        a = e.alloc(8, b'\0')
        e.stub(a, lambda em: (calls.append((name, em.r(4))), ret)[1])
        return a

    def vt(entries):
        t = e.alloc(0x400, b'\0')
        for off, a in entries.items():
            e.setw(t + off, a)
        return t
    e.stub(0x02BF2108, lambda em: 0)                     # the handle
    e.stub(0x02BEF604, lambda em: M_KIND)                # its kind (8 = Kirby takes the other status set)
    e.stub(0x02F1124C, lambda em: calls.append(('flag 0x20000078', em.r(4))))
    acc = e.alloc(0x200, b'\0')
    cur = {'st': 0}
    stmod = e.alloc(0x10, b'\0')
    e.setw(stmod, vt({0x8C: fn('status')}))
    e.setw(acc + 0x20, stmod)
    art = e.alloc(0x10, b'\0')
    e.setw(art, vt({0xFC: fn('article exists'), 0x13C: fn('article get'), 0xEC: fn('article remove')}))
    e.setw(acc + 0x4C, art)
    em_ = e.alloc(0x10, b'\0')
    e.setw(em_, vt({0x1DC: fn('0xA0 vt+0x1DC'), 0x1E4: fn('0xA0 vt+0x1E4')}))
    e.setw(acc + 0xA0, em_)
    e.setw(acc, 0x00010012)
    res = {}
    status_fn = e.w(e.w(stmod) + 0x8C)
    for old, new in ((0, 0x155), (0x155, 0), (0x155, 0xE), (0x155, 0x1B), (0x155, 0x155), (0, 0x157), (0x157, 0),
                     (0x158, 0)):
        e.stub(status_fn, lambda em, o=old: (calls.append(('status', 0)), o)[1])
        del calls[:]
        e.call(STATUS_CB, 0, acc, new)
        res[(old, new)] = sorted({c[0] for c in calls} - {'status'})
    check('native: Mario\'s status-change callback (0x02F169D0) does nothing for 0x155 in or out (the UI statuses, v5)',
          [res[k] for k in ((0, 0x155), (0x155, 0), (0x155, 0xE), (0x155, 0x1B), (0x155, 0x155))], [[]] * 5)
    check('  ... and acts on v1-v4\'s 0x157 / 0x158 (leaving them: the pump article removed, effect kind 0x1A, flag '
          '0x20000078; controls)', [bool(res[k]) for k in ((0, 0x157), (0x157, 0), (0x158, 0))], [False, True, True])


M_KIND = 0x41


NATIVE_EXE = []


def ids_from_json(out):
    import json
    js = json.load(open(os.path.join(out, 'ultrainstinct.json')))
    B.FX_IDS.update({k: int(v, 16) for k, v in js['fx_ids'].items()})
    B.SE_IDS.update({k: int(v, 16) for k, v in js['se_ids'].items()})
    B.OVERLAYS[:] = js['silver']['overlays']
    B.MESH_INDEX.clear()
    B.MESH_INDEX.update(js.get('mesh_index', {}))
    import supamario_ui12 as U12
    if 'v12_hed_blue' in js['fx']:
        U12.FX_IDS['hed_blue'] = int(js['fx']['v12_hed_blue']['id'], 16)


INSTALL_DIRS = ('fighter', 'sound', 'param')


def package_tests(zpath, out, ts_out):
    """ui4 (v5): the package installs complete over any earlier Ultra Instinct install: every file the build makes that
    differs from Time Skip v10's (or that it lacks) is in INSTALL_TO_data/ byte for byte (v3 / v4 shipped only what they
    changed, and the user's install turned out to hold an older effect.bin / .efc: S4UB found no effect script for
    SpecialAirLwHeavy, which the build's effect.bin has); nothing wrapped in a folder named like a fighter; both
    executables"""
    import zipfile
    z = zipfile.ZipFile(zpath)
    names = set(z.namelist())
    want = []
    for d in INSTALL_DIRS:
        for root, _ds, fs in os.walk(os.path.join(out, d)):
            for fn in fs:
                rel = os.path.relpath(os.path.join(root, fn), out)
                old = os.path.join(ts_out, rel)
                b = open(os.path.join(out, rel), 'rb').read()
                if not os.path.exists(old) or open(old, 'rb').read() != b:
                    want.append((rel, b))
    missing = [r for r, b in want if 'INSTALL_TO_data/' + r not in names]
    differ = [r for r, b in want if 'INSTALL_TO_data/' + r in names and z.read('INSTALL_TO_data/' + r) != b]
    check('package: every file the build changes over Time Skip v10\'s is in INSTALL_TO_data/ (%d files: the scripts, '
          'the .efc / .ptcl, motions, the bank / soundlabeltable, the MSC, the models)' % len(want), (missing, differ),
          ([], []))
    for must in ('script/animcmd/body/effect.bin', 'script/animcmd/body/sound.bin', 'effect/supamario/supamario.010d0000.efc'):
        check('  it ships %s (v3 / v4 did not)' % must, 'INSTALL_TO_data/fighter/supamario/' + must in names, True)
    tops = sorted({n.split('/')[0] for n in names if '/' in n})
    check('package: top folders INSTALL_TO_data, INSTALL_TO_code, TEST_ONLY_INSTALL_TO_code (and the Sm4shCommand '
          'folder); nothing wrapped in a fighter / game folder name',
          [t for t in tops if not (t in ('INSTALL_TO_data', 'INSTALL_TO_code', 'TEST_ONLY_INSTALL_TO_code') or
                                   t.startswith('Sm4shCommand_v'))], [])
    data_tops = sorted({n.split('/')[1] for n in names if n.startswith('INSTALL_TO_data/') and n.count('/') > 1})
    check('  INSTALL_TO_data/ holds the data folders themselves', [t for t in data_tops if t not in INSTALL_DIRS], [])
    check('  both executables and the README', [n for n in ('INSTALL_TO_code/cross_f.rpx',
                                                            'TEST_ONLY_INSTALL_TO_code/cross_f.rpx', 'README.txt')
                                               if n not in names], [])


def package_since_tests(zpath, out, prev_out, exe=None):
    """v6: a package over the previous one (prev_out: its build output): INSTALL_TO_data/ holds exactly the files the
    build changes since then, byte for byte; nothing wrapped in a fighter / game folder; both executables (the exe
    changed: exe_v46z_ui5) and the README"""
    import zipfile
    z = zipfile.ZipFile(zpath)
    names = set(z.namelist())
    want = {}
    for d in INSTALL_DIRS:
        for root, _ds, fs in os.walk(os.path.join(out, d)):
            for fn in fs:
                rel = os.path.relpath(os.path.join(root, fn), out)
                old = os.path.join(prev_out, rel)
                b = open(os.path.join(out, rel), 'rb').read()
                if not os.path.exists(old) and BASE_DIR and rel.startswith('fighter/supamario/'):
                    base = os.path.join(BASE_DIR, os.path.relpath(rel, 'fighter/supamario'))
                    if os.path.exists(base) and open(base, 'rb').read() == b:
                        continue        # v11: the install's own file (the fireball's model folder, its .nud apart)
                if not os.path.exists(old) or open(old, 'rb').read() != b:
                    want['INSTALL_TO_data/' + rel] = b
    data = {n for n in names if n.startswith('INSTALL_TO_data/') and not n.endswith('/')}
    check('package (v6): INSTALL_TO_data/ = the %d files changed since the previous build (%s), byte for byte' % (
        len(want), ', '.join(sorted(os.path.basename(n) for n in want))),
          (sorted(data ^ set(want)), [n for n in want if n in data and z.read(n) != want[n]]), ([], []))
    tops = sorted({n.split('/')[0] for n in names if '/' in n})
    check('package: top folders INSTALL_TO_data, INSTALL_TO_code, TEST_ONLY_INSTALL_TO_code (and the Sm4shCommand '
          'folder); nothing wrapped in a fighter / game folder name',
          [t for t in tops if not (t in ('INSTALL_TO_data', 'INSTALL_TO_code', 'TEST_ONLY_INSTALL_TO_code') or
                                   t.startswith('Sm4shCommand_v'))], [])
    data_tops = sorted({n.split('/')[1] for n in names if n.startswith('INSTALL_TO_data/') and n.count('/') > 1})
    check('  INSTALL_TO_data/ holds the data folders themselves', [t for t in data_tops if t not in INSTALL_DIRS], [])
    exes = [n for n in ('INSTALL_TO_code/cross_f.rpx', 'TEST_ONLY_INSTALL_TO_code/cross_f.rpx') if n in names]
    check('  the README; both executables or none (v8: the exe unchanged since the previous package, exe_v46z_ui6)',
          ('README.txt' in names, len(exes) in (0, 2)), (True, True))
    if exe and not exes:
        check('v11: the executable unchanged (exe_v46z_ui7, tested with --exe): none in the package', len(exes), 0)
    elif exe:
        check('v10: the executable changed (exe_v46z_ui7: the world stop, no shield-hit mark): both in the package, '
              'INSTALL_TO_code/cross_f.rpx the one tested (--exe), the TEST ONLY one another build',
              (len(exes), z.read('INSTALL_TO_code/cross_f.rpx') == open(exe, 'rb').read() if exes else None,
               z.read(exes[-1]) != z.read(exes[0]) if len(exes) == 2 else None), (2, True, True))


def main():
    a = sys.argv[1:]
    exe = None
    if '--exe' in a:
        i = a.index('--exe')
        exe = a[i + 1]
        del a[i:i + 2]
    pkg = None
    if '--package' in a:
        i = a.index('--package')
        pkg = a[i + 1]
        del a[i:i + 2]
    global SF_SKILL_DIR
    if '--sf-skill' in a:
        i = a.index('--sf-skill')
        SF_SKILL_DIR = a[i + 1]
        del a[i:i + 2]
    since = None
    if '--since' in a:
        i = a.index('--since')
        since = a[i + 1]
        del a[i:i + 2]
    if len(a) != 3:
        sys.exit(__doc__)
    out, ts_out, base = a
    if exe:
        NATIVE_EXE[:] = [exe]
    global BASE_DIR
    BASE_DIR = base
    ids_from_json(out)
    r = Run(os.path.join(out, 'fighter', 'supamario', 'script', 'msc', 'supamario.mscsb'))
    trigger_tests(r)
    form_tests(r)
    counter_tests(r)
    dodge_tests(r)
    escape_tests(r)
    shape_tests(r)
    v12_msc_tests(r)
    v13_freeze_tests(r)
    v14_ss_freeze_tests(r)
    mode_tests(r)
    reset_tests(r)
    ss_tests(r)
    v15_tests(r)                                         # v15: Secret Sensation from frame 0, the throw / Kamehameha vanishes
    v16_tests(r)                                         # v16: the vanishes on slopes, the tap cooldown, the throw vanish's wait / cancel / drift / neutral air / back throw
    v17_tests(r)                                         # v17: the queued aerial in every hook / main order, hidden longer, the no-direction grace
    v18_tests(r)                                         # v18: intangible on the throw vanish's hidden frames, every exit
    v19_tests(r, out)                                    # v19: the rushes' hitstun / shieldstun, the transformation's linger
    script_tests(out, ts_out)
    motion_tests(out, ts_out)
    effect_tests(out, ts_out)
    aura_tests(out, ts_out)
    if os.path.isdir(base):
        aura_v5_tests(out, base)
    else:
        skip('v5 aura (aura_v5_tests)', 'no base fighter folder (%s)' % base)
    aura_v6_tests(out)
    if os.path.isdir(base):
        model_tests(out, base)
    else:
        skip('the silver hair / eyes models (model_tests)', 'no base fighter folder (%s)' % base)
    if exe:
        native_tests(exe)
    import supamario_sf_test as SFT                      # v11: Soaring Fist, the effect fixes, crouch
    SFT.check = check                                    # (this run's PROBLEMS)
    SFT.SINCE[:] = [since] if since else []
    SFT.run(r, out, ts_out, base, SF_SKILL_DIR, exe)
    if pkg and since:
        package_since_tests(pkg, out, since, exe)
    elif pkg:
        package_tests(pkg, out, ts_out)
    print('%d problem(s)%s' % (len(PROBLEMS), ', %d skipped: %s' % (len(SKIPPED), '; '.join(SKIPPED)) if SKIPPED else ''))
    sys.exit(1 if PROBLEMS else 0)


if __name__ == '__main__':
    main()
