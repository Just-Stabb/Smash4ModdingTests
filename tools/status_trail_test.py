#!/usr/bin/env python3
"""Unicorn test of tools/status_trail_cave.py (Status_Set / Hitstun_Set held for the hit, Effect_Loop) on an
executable of the ui11 release chain, as it is (nothing is patched in here): the old executable fails, the new passes.

  python3 tools/status_trail_test.py EXE.rpx

Run with the executable's own code: the frame counter's call in tsu_frame (0x04BD4A0C), position_vars_cave.py's
ext_status_set / ext_hitstun_set paths (the value read, the hold recorded, the module call), the fighter StatusModule's
change (vt +0x16C from its entry to 0x02E88B3C: the kind it goes on with, r28), every WorkModule set_int (0x02F1DDCC
-> seti_hook) on a WorkModule int table; the command tables (the game's CRC search, both script loaders, the handler
fetch); acmd_ext's Thread_Start / Thread_Stop handlers and thread runner with the game's interpreter (index-form
scripts), the game's Sword_Glow / Terminate_Sword_Glow handlers, the EffectModule entries vt +0xEC / +0xF4 / +0x10C /
+0x33C (their first words; what the hooks replay).
v2 (status_trail_cave.py --v2): the auto rule (a damage reaction 0x45 / 0x46 / 0x47 / 0x48 / 0x13A not held, others
held; the variable route), the user's Dedede sequence (freeze; Status_Set(Target=2, 0x46) through Status_Set's own
handler; the same frame's launcher: its DamageFly must stand; v1 executables give 0x46 there), and Status_Set_Hold
(the command tables, its handler running Status_Set's handler and ext_status_set; Hold 0 / 1 / 2 with damage and other
kinds, Targets 0 / 2 / 3 / 12, Frames, the entry table, the mode used once). The handler route's set_float (WorkModule
vt +0x4C, nc_set's call) is a stand-in that goes on into ext_status_set as the variable hook does.
Stand-ins (test scaffolding, outside the hooks): the MSC StatusModule wrapper (0x030B2B98, logs its call), the MSC
WorkModule wrapper (0x030B2B28: its set_int, as the game's handler, goes to the fighter set_int 0x02F1DDCC), the frame
state fill (0x02BFB97C: blr), the EffectModule entries' bodies after their first word (trail made / trails ended /
action end: logged), the EffectModule's MSC dispatcher vt +0x2EC (Sword_Glow's call: on to vt +0xEC, as its case 0x271B
does), the interpreter's paired-single saves (nop, as acmd_ext_test.py).
"""
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd_ext_cave as C  # noqa: E402
import kind_expand as K  # noqa: E402
import position_vars_cave as P  # noqa: E402
import status_trail_cave as S  # noqa: E402
from ppcasm import Asm  # noqa: E402
from stage_slot_test import machine  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,  # noqa: E402
                               UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_12, UC_PPC_REG_28, UC_PPC_REG_29,
                               UC_PPC_REG_30, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_FPR1,
                               UC_PPC_REG_PC)

REG = lambda n: UC_PPC_REG_0 + n          # noqa: E731
RET = 0x01000000
CRC_TABLE, COUNT, SIZES, HANDLERS = 0x100FAAB8, 584, 0x100FA198, 0x10350ED8
HEAP = 0x10600000                         # test objects (bss: not mapped by machine())
STACK = 0x7F00F000
FILL = 0x02BFB97C
STATUS_WRAP, WORK_WRAP, FSETI = 0x030B2B98, 0x030B2B28, 0x02F1DDCC
CHANGE = 0x02E88B28
HS_ID = 0x1000003E
INTERP_RANGES = ((0x02BEE63C, 0x02BEE9B8), (0x02BE5500, 0x02BE5B00))
fails = 0


def check(what, got, want):
    global fails
    ok = got == want
    fails += not ok
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))


def r32(mu, a):
    return struct.unpack('>I', mu.mem_read(a, 4))[0]


def w32(mu, a, v):
    mu.mem_write(a, struct.pack('>I', v & 0xFFFFFFFF))


def i32(mu, a):
    return struct.unpack('>i', mu.mem_read(a, 4))[0]


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def run(mu, start, stop, regs, count=400000, sp=STACK):
    mu.reg_write(UC_PPC_REG_1, sp)
    for r, v in regs.items():
        mu.reg_write(r, v if r == UC_PPC_REG_FPR1 else v & 0xFFFFFFFF)
    mu.reg_write(UC_PPC_REG_LR, RET)
    mu.reg_write(UC_PPC_REG_MSR, mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
    mu.emu_start(start, stop, count=count)


def code(mu, at, src):
    a = Asm(at)
    a.asm(src)
    for i, w in enumerate(a.words()):
        w32(mu, at + 4 * i, w)
    return a


def branch(at, to):
    return (18 << 26) | ((to - at) & 0x3FFFFFC)


# ---- the objects -------------------------------------------------------------------------------------------------
ME, FOE, FOE2 = HEAP, HEAP + 0x1000, HEAP + 0x2000          # accessors: +0x20 StatusModule, +0x28 WorkModule
SM = lambda acc: acc + 0x200                                 # noqa: E731
WM = lambda acc: acc + 0x400                                 # noqa: E731
EM, EVT = HEAP + 0x8000, HEAP + 0x9000                       # an EffectModule, its vtable (a copy of a real one)
LOG = HEAP + 0xA000                                          # +0 status calls (+4 n: kind), +0x100 trails made,
STUBS = 0x04C26000              # (in b's reach of the game's code (< 0x04C2BE58); past a text grown to 0x04C21000 + the test's 0x4000)  # +0x104 trails ended (+0x108 n: r4, r5), +0x200 action ends
SCRIPT, STATE, CTX, TABLE, PARAMS = HEAP + 0x10000, HEAP + 0x11000, HEAP + 0x11100, HEAP + 0x11200, HEAP + 0x11300


def int_table(mu, acc):
    """a WorkModule int table (category 0) for set_int's own code; -> the address of int 0x3E"""
    wm, tbl = WM(acc), acc + 0x600
    w32(mu, wm + 8, tbl)
    w32(mu, tbl, tbl + 0x100)
    w32(mu, tbl + 0x100 + 0xC, tbl + 0x200)
    return tbl + 0x200 + 4 * (HS_ID & 0xFF)


def setup(exe):
    mu = machine(exe)
    mu.mem_map(HEAP, 0x40000)
    mu.mem_map(STUBS, 0x1000)
    for acc in (ME, FOE, FOE2):
        w32(mu, acc + 0x20, SM(acc))
        w32(mu, acc + 0x28, WM(acc))
        w32(mu, SM(acc) + 0x54, -1)
        int_table(mu, acc)
    w32(mu, ME + 0xA0, EM)
    w32(mu, ME + 0x48, 0)                                    # no StopModule: not in hitlag
    w32(mu, 0x1035184C, 0)                                   # no fighter table (seti_adjust finds no attacker)
    mu.mem_write(FILL, struct.pack('>I', 0x4E800020))
    L = code(mu, STUBS, """
status_wrap:                    # MSC StatusModule(words...): log words[1] (the kind)
        lis r12, %(log)d@ha
        addi r12, r12, %(log)d@l
        lwz r5, 0(r4)
        lwz r6, 0(r12)
        addi r6, r6, 1
        stw r6, 0(r12)
        lwz r7, 4(r5)
        stw r7, 4(r12)
        li r3, 0
        blr
work_wrap:                      # MSC WorkModule(7, value, id): set_int on the context's accessor's WorkModule
        lwz r12, 4(r3)
        lwz r5, 0(r4)
        lwz r6, 0(r5)
        cmpwi r6, 7
        bne ww_out
        lwz r4, 4(r5)
        lwz r5, 8(r5)
        lwz r3, 0x28(r12)
        lis r12, 0x%(seti_h)04X
        ori r12, r12, 0x%(seti_l)04X
        mtctr r12
        bctr
ww_out:
        li r3, 0
        blr
trail_body:                     # vt +0xEC after its stwu: one more trail
        lis r12, %(log)d@ha
        addi r12, r12, %(log)d@l
        lwz r11, 0x100(r12)
        addi r11, r11, 1
        stw r11, 0x100(r12)
        addi r1, r1, 0x90
        li r3, 1
        blr
trail2_body:
        lis r12, %(log)d@ha
        addi r12, r12, %(log)d@l
        lwz r11, 0x100(r12)
        addi r11, r11, 1
        stw r11, 0x100(r12)
        addi r1, r1, 0x88
        li r3, 1
        blr
term_body:                      # vt +0x10C after its lis: log (r4, r5)
        lis r12, %(log)d@ha
        addi r12, r12, %(log)d@l
        lwz r11, 0x104(r12)
        addi r11, r11, 1
        stw r11, 0x104(r12)
        slwi r11, r11, 3
        add r11, r11, r12
        stw r4, 0x100(r11)
        stw r5, 0x104(r11)
        blr
end_body:                       # vt +0x33C after its mflr: count
        lis r12, %(log)d@ha
        addi r12, r12, %(log)d@l
        lwz r11, 0x200(r12)
        addi r11, r11, 1
        stw r11, 0x200(r12)
        blr
glow_msc:                       # vt +0x2EC: Sword_Glow's MSC call -> vt +0xEC (its trail)
        lwz r12, 0(r3)
        lwz r12, 0xEC(r12)
        mtctr r12
        bctr
""" % dict(log=LOG, seti_h=FSETI >> 16, seti_l=FSETI & 0xFFFF))
    L = L.labels
    w32(mu, STATUS_WRAP, branch(STATUS_WRAP, L['status_wrap']))
    w32(mu, WORK_WRAP, branch(WORK_WRAP, L['work_wrap']))
    w32(mu, S.EM_TRAIL + 4, branch(S.EM_TRAIL + 4, L['trail_body']))
    w32(mu, S.EM_TRAIL2 + 4, branch(S.EM_TRAIL2 + 4, L['trail2_body']))
    w32(mu, S.EM_TERM + 4, branch(S.EM_TERM + 4, L['term_body']))
    w32(mu, S.EM_END + 4, branch(S.EM_END + 4, L['end_body']))
    mu.mem_write(EVT, bytes(mu.mem_read(S.EM_VTABLES[0], 0x400)))
    w32(mu, EVT + 0x2EC, L['glow_msc'])
    w32(mu, EM, EVT)
    mu.mem_write(EM + 0xA2, b'\1')                           # the action's end ends its effects
    for lo, hi in INTERP_RANGES:                             # Gekko psq_st / psq_l: unicorn can't run them
        for at in range(lo, hi, 4):
            if r32(mu, at) >> 26 in (4, 56, 57, 60, 61):
                w32(mu, at, 0x60000000)
    return mu


# ---- 1. Status_Set / Hitstun_Set ---------------------------------------------------------------------------------
def status_tests(mu, pv):
    def tick(n=1):
        for _ in range(n):
            run(mu, S.TICK_AT, S.TICK_AT + 4, {})

    def status_set(target, kind, me=ME):
        frame = STACK - 0x200
        mu.mem_write(frame + 0x10, struct.pack('>f', float(kind)))
        run(mu, pv['ext_status_set'], pv['ext_zero'], {REG(24): target, REG(27): me, REG(23): WM(target)}, sp=frame)
        return r32(mu, LOG), i32(mu, LOG + 4)

    def hitstun_set(target, frames, me=ME):
        frame = STACK - 0x200
        mu.mem_write(frame + 0x10, struct.pack('>f', float(frames)))
        run(mu, pv['ext_hitstun_set'], pv['ext_zero'], {REG(24): target, REG(27): me, REG(23): WM(target)}, sp=frame)

    def change(acc, kind, pending=None):
        """the StatusModule's change (vt +0x16C) into kind: the kind it goes on with (r28), and +0x54"""
        if pending is not None:
            w32(mu, SM(acc) + 0x54, pending)
        run(mu, CHANGE, CHANGE + 0x14, {UC_PPC_REG_3: SM(acc), UC_PPC_REG_4: kind})
        return mu.reg_read(UC_PPC_REG_28), i32(mu, SM(acc) + 0x54)

    def seti(acc, value, ident=HS_ID):
        run(mu, FSETI, RET, {UC_PPC_REG_3: WM(acc), UC_PPC_REG_4: value, UC_PPC_REG_5: ident})
        return i32(mu, int_table(mu, acc) - 4 * (HS_ID & 0xFF) + 4 * (ident & 0xFF))

    DAMAGE, FLY, SLEEP, WAIT_ST, LANDING = 0x45, 0x47, 0x61, 0x0, 0x17
    KIND = 0x1B
    tick()
    n0 = r32(mu, LOG)
    check('Status_Set(target, 0x1B): the StatusModule call goes out at once, as before', status_set(FOE, KIND),
          (n0 + 1, KIND))
    check('... its own change into 0x1B goes through', change(FOE, KIND), (KIND, -1))
    check('Status_Set on the hit frame: the hit\'s damage status (0x45) the next frame becomes 0x1B',
          (tick(), change(FOE, DAMAGE))[1], (KIND, -1))
    check('... the fly status (0x47) too, 2 frames on (the window)', (tick(), change(FOE, FLY))[1], (KIND, -1))
    tick()
    check('... 3 frames on: the window is over, the hit\'s status stands (as before)', change(FOE, DAMAGE),
          (DAMAGE, -1))
    tick()
    status_set(FOE, KIND)
    check('a status that isn\'t a hit\'s (Wait 0) in the window: as asked', change(FOE, WAIT_ST), (WAIT_ST, -1))
    check('a landing (0x17): as asked', change(FOE, LANDING), (LANDING, -1))
    check('during hitlag (still the frame after): sleep (0x61) -> 0x1B', (tick(), change(FOE, SLEEP))[1], (KIND, -1))
    tick(5)
    status_set(FOE, KIND)
    check('a pending request (+0x54) of the same kind is dropped (entered once)', change(FOE, DAMAGE, pending=KIND),
          (KIND, -1))
    check('... another pending one is kept', change(FOE, DAMAGE, pending=0x22), (KIND, 0x22))
    w32(mu, SM(FOE) + 0x54, -1)
    change(FOE, DAMAGE)
    change(FOE, DAMAGE)
    check('loop guard: after %d substitutions a request makes no more' % S.SH_MAXSUB, change(FOE, DAMAGE),
          (DAMAGE, -1))
    tick(5)
    status_set(FOE, 0x20)
    status_set(FOE, KIND)
    check('two requests the same frame: the last wins', change(FOE, DAMAGE), (KIND, -1))
    check('another fighter (no request) is left alone', change(FOE2, DAMAGE), (DAMAGE, -1))
    tick(5)
    status_set(ME, KIND)
    check('Status_Set on this fighter itself: not held (its own move, as before)', change(ME, DAMAGE), (DAMAGE, -1))
    tick(5)
    check('a target with no request: as before', change(FOE, DAMAGE), (DAMAGE, -1))
    # ---- Hitstun_Set
    tick(5)
    hs = int_table(mu, FOE)
    hitstun_set(FOE, 40)
    check('Hitstun_Set(target, 40): written at once, as before', i32(mu, hs), 40)
    tick()
    check('the hit\'s damage status sets the hitstun (set_int 25) the next frame: 40 kept', seti(FOE, 25), 40)
    check('... a rescale in the window (set_int 33): 40', seti(FOE, 33), 40)
    check('... other int IDs are written as asked', seti(FOE, 7, 0x10000040), 7)
    check('... another fighter\'s hitstun as asked', seti(FOE2, 25), 25)
    tick(2)
    check('the window over: the hit\'s hitstun stands (as before)', seti(FOE, 25), 25)
    tick()
    hitstun_set(ME, 40)
    tick()
    check('Hitstun_Set on this fighter itself: not held', seti(ME, 25), 25)
    tick(5)
    status_set(FOE, KIND)
    hitstun_set(FOE, 60)
    tick()
    check('Status_Set and Hitstun_Set on the hit frame: the status and the hitstun both stick',
          (change(FOE, DAMAGE)[0], seti(FOE, 25)), (KIND, 60))


# ---- 1b. v2: damage-reaction kinds not held by default; Status_Set_Hold ------------------------------------------
VSET = STUBS + 0x800            # WM(ME)'s set_float (vt +0x4C, nc_set's call): on into ext_status_set, as the variable
VTW = HEAP + 0xB000             # route does (the target from the ID), with ext's own frame (ext_zero returns to nc_set's caller)
_MU = [None]


def v2_tests(mu, pv):
    _MU[0] = mu
    v2 = S.present_v2(lambda x: r32(mu, x))
    check('status_trail v2 (Status_Set_Hold) present', v2, True)      # without it: the auto / Dedede checks (which fail)
    ids = {0x0F0000B2: FOE, 0x0F0002D2: FOE, 0x0F0000BA: FOE2, 0x0F0000A2: ME}     # Status of target 2 / 12 / 3 / 0
    src = """
vset:
        lis r12, %(log)d@ha
        addi r12, r12, %(log)d@l
        lwz r11, 0x300(r12)             # log the ID
        addi r11, r11, 1
        stw r11, 0x300(r12)
        slwi r11, r11, 2
        add r11, r11, r12
        stw r4, 0x300(r11)
        mflr r0
        stwu r1, -0x80(r1)
        stw r0, 0x84(r1)
        stmw r22, 0x50(r1)
        stfs f1, 0x10(r1)
        lis r27, %(me_h)d
        ori r27, r27, %(me_l)d
""" % dict(log=LOG, me_h=ME >> 16, me_l=ME & 0xFFFF)
    for k, (i, acc) in enumerate(ids.items()):
        src += """
        lis r12, %d
        ori r12, r12, %d
        cmplw r4, r12
        bne vs_%d
        lis r24, %d
        ori r24, r24, %d
        b vs_go
vs_%d:""" % (i >> 16, i & 0xFFFF, k, acc >> 16, acc & 0xFFFF, k)
    src += """
        lis r12, 0x%04X
        ori r12, r12, 0x%04X
        mtctr r12
        bctr                            # (not a Status ID: ext_zero, nothing)
vs_go:
        addi r23, r24, 0x400            # its WorkModule
        lis r12, 0x%04X
        ori r12, r12, 0x%04X
        mtctr r12
        bctr
""" % (pv['ext_zero'] >> 16, pv['ext_zero'] & 0xFFFF, pv['ext_status_set'] >> 16, pv['ext_status_set'] & 0xFFFF)
    code(mu, VSET, src)
    w32(mu, WM(ME), VTW)
    w32(mu, VTW + 0x4C, VSET)

    def tick(n=1):
        for _ in range(n):
            run(mu, S.TICK_AT, S.TICK_AT + 4, {})

    def ext_write(at, target, value, me):
        """ext's path from `at` with its own frame, through its epilogue (ext_zero) back to RET: once vset has run
        ext_zero, unicorn's cached block there no longer stops at it"""
        frame = STACK - 0x200
        mu.mem_write(frame + 0x10, struct.pack('>f', float(value)))
        w32(mu, frame + 0x84, RET)
        run(mu, at, RET, {REG(24): target, REG(27): me, REG(23): WM(target)}, sp=frame)

    def status_set(target, kind, me=ME):
        """the variable / MSC route: a write of the target's STATUS variable (ext_status_set)"""
        ext_write(pv['ext_status_set'], target, kind, me)
        return r32(mu, LOG), i32(mu, LOG + 4)

    def hitstun_set(target, frames, me=ME):
        ext_write(pv['ext_hitstun_set'], target, frames, me)

    def change(acc, kind, pending=None):
        if pending is not None:
            w32(mu, SM(acc) + 0x54, pending)
        run(mu, CHANGE, CHANGE + 0x14, {UC_PPC_REG_3: SM(acc), UC_PPC_REG_4: kind})
        return mu.reg_read(UC_PPC_REG_28), i32(mu, SM(acc) + 0x54)

    def seti(acc, value, ident=HS_ID):
        run(mu, FSETI, RET, {UC_PPC_REG_3: WM(acc), UC_PPC_REG_4: value, UC_PPC_REG_5: ident})
        return i32(mu, int_table(mu, acc) - 4 * (HS_ID & 0xFF) + 4 * (ident & 0xFF))

    def lookup(crc):
        run(mu, 0x02BEE154, RET, {UC_PPC_REG_3: crc})
        return mu.reg_read(UC_PPC_REG_3)

    def fetch(i):
        run(mu, 0x02BEE84C, 0x02BEE854, {UC_PPC_REG_7: i, UC_PPC_REG_29: HANDLERS, UC_PPC_REG_12: 0x55})
        return mu.reg_read(UC_PPC_REG_0)

    def command(fn, params, exe=1):
        """a command handler as the interpreter calls it: (r3, words stepped, callee-saved changed, IDs set)"""
        at = PARAMS
        for i, v in enumerate(params):
            w32(mu, at + 4 * i, v)
        w32(mu, STATE + 4, at - 4)
        w32(mu, STATE + 8, -1)
        mu.mem_write(CTX + 8, bytes([exe]))
        w32(mu, LOG + 0x300, 0)
        regs = {REG(r): 0x1000 + r for r in range(14, 32)}
        regs.update({UC_PPC_REG_3: ME, UC_PPC_REG_4: TABLE, UC_PPC_REG_5: STATE, UC_PPC_REG_6: CTX, UC_PPC_REG_7: at})
        run(mu, fn, RET, regs)
        kept = [r for r in range(14, 32) if mu.reg_read(REG(r)) != 0x1000 + r]
        return (mu.reg_read(UC_PPC_REG_3), (r32(mu, STATE + 4) - (at - 4)) // 4, kept,
                [r32(mu, LOG + 0x304 + 4 * k) for k in range(r32(mu, LOG + 0x300))])

    DMG, DMG_GROUND, FLY, SHIELD_BREAK, FREEZE = 0x46, 0x45, 0x47, 0x59, 0xC5
    hand = None
    if v2:
        hand = tables(lookup, fetch)
    auto_tests(tick, status_set, hitstun_set, change, seti, command, DMG, DMG_GROUND, FLY, SHIELD_BREAK, FREEZE)
    if v2:
        hold_tests(hand, tick, status_set, hitstun_set, change, seti, command, DMG, DMG_GROUND, FLY, SHIELD_BREAK)


def tables(lookup, fetch):
    """the command tables: Status_Set_Hold's CRC, sizes, handler -> its handler"""
    mu = _MU[0]
    # ---- the command tables
    check('Status_Set_Hold\'s CRC -> its index %d; Effect_Loop\'s keeps %d' % (S.SH_INDEX, S.EL_INDEX),
          (lookup(S.SH_CRC), lookup(S.CMD_CRC)), (S.SH_INDEX, S.EL_INDEX))
    check('a game command keeps its index; an unknown CRC -> -1', (lookup(0xD7F6CBCD) < 1000, lookup(0x12345678)),
          (True, 0xFFFFFFFF))
    sizes = []
    for start, stop, regs, out in (
            (0x02BEE2B4, 0x02BEE2D8, {UC_PPC_REG_29: 0, UC_PPC_REG_4: 0x100FA198}, UC_PPC_REG_29),
            (0x02BEE3B4, 0x02BEE3D8, {UC_PPC_REG_4: 0, UC_PPC_REG_30: 0x100FA198}, UC_PPC_REG_4)):
        BUF = HEAP + 0x14000
        mu.mem_write(BUF, b'\0' * 0x100)
        w32(mu, BUF, S.SH_CRC)
        w32(mu, BUF + 4 * 5, S.CMD_CRC)
        regs = dict(regs)
        regs.update({UC_PPC_REG_28: BUF, (UC_PPC_REG_30 if out == UC_PPC_REG_29 else UC_PPC_REG_29): 2})
        run(mu, start, stop, regs)
        sizes.append(([r32(mu, BUF), r32(mu, BUF + 20)], mu.reg_read(out)))
    check('both script loaders: Status_Set_Hold is 5 words (then Effect_Loop, 4)', sizes,
          [([S.SH_INDEX, S.EL_INDEX], 9)] * 2)
    hand = fetch(S.SH_INDEX)
    check('the handler fetch: Status_Set_Hold\'s handler in the cave; Effect_Loop\'s too',
          (S.CAVE <= hand < S.LIMIT, S.CAVE <= fetch(S.EL_INDEX) < S.LIMIT, hand != fetch(S.EL_INDEX)),
          (True, True, True))
    return hand


def auto_tests(tick, status_set, hitstun_set, change, seti, command, DMG, DMG_GROUND, FLY, SHIELD_BREAK, FREEZE):
    mu = _MU[0]
    # ---- auto (every Status_Set, the variables, MSC): a damage reaction isn't held
    tick(5)
    n0 = r32(mu, LOG)
    check('auto: Status_Set(target, 0x46) still goes out at once', status_set(FOE, DMG), (n0 + 1, DMG))
    tick()
    check('auto: request 0x46, then the hit\'s 0x47 in the window: 0x47 stands (not held, as before ui12)',
          change(FOE, FLY), (FLY, -1))
    tick(5)
    status_set(FOE, DMG)
    check('auto: request 0x46, then a change into 0x46 (pending 0x46 too): 0x46, the pending one the game\'s (no '
          'substitution, nothing dropped)', change(FOE, DMG, pending=DMG), (DMG, DMG))
    w32(mu, SM(FOE) + 0x54, -1)
    check('... and the hit\'s 0x47 after it: 0x47 (no second substitution)', change(FOE, FLY), (FLY, -1))
    for k in S.SH_DMG:
        tick(5)
        status_set(FOE, k)
        tick()
        hit = FLY if k != FLY else DMG_GROUND
        check('auto: request 0x%X: the hit\'s 0x%X stands' % (k, hit), change(FOE, hit), (hit, -1))
    tick(5)
    status_set(FOE, SHIELD_BREAK)
    tick()
    check('auto: request 0x59 (shield break), then the hit\'s 0x46: 0x59 (held, as ui12)', change(FOE, DMG),
          (SHIELD_BREAK, -1))
    for k in (0x5D, 0x61, 0xC5, 0xC2, 0x84, 0x1B):
        tick(5)
        status_set(FOE, k)
        tick()
        check('auto: request 0x%X: held (the hit\'s 0x47 becomes it)' % k, change(FOE, FLY), (k, -1))
    tick(5)
    status_set(FOE, SHIELD_BREAK)
    status_set(FOE, DMG)
    check('auto: 0x59 then 0x46 the same frame: the last wins, so nothing held (the hit\'s 0x47 stands)',
          change(FOE, FLY), (FLY, -1))
    tick(5)
    status_set(FOE, DMG)
    hitstun_set(FOE, 60)
    tick()
    check('auto 0x46 + Hitstun_Set(60): the hit\'s 0x47 stands, the hitstun is still held (60)',
          (change(FOE, FLY)[0], seti(FOE, 25)), (FLY, 60))
    tick(3)
    check('... the Hitstun_Set window over: the hit\'s hitstun stands', seti(FOE, 25), 25)
    # ---- the Dedede script: freeze, then Status_Set(Target=2, 0x46) and the 12% hit the same frame
    tick(5)
    check('Dedede f15: the freeze hit (no request): Frozen 0xC5', change(FOE, FREEZE), (FREEZE, -1))
    tick(3)
    r, step, kept, idl = command(_h_stset(), [2, DMG])
    check('Dedede f18: Status_Set(Target=2, 0x46) through its handler: returns 2, 3 words, STATUS of target 2, the '
          'StatusModule call at once', (r, step, kept, idl, i32(mu, LOG + 4)), (2, 3, [], [0x0F0000B2], DMG))
    tick()
    check('Dedede f19: the 0x46 enters (frees the frozen target)', change(FOE, DMG), (DMG, -1))
    check('Dedede f19: the 12% hit\'s DamageFly 0x47 stands: a normal launch (ui12 - v23: 0x46)', change(FOE, FLY),
          (FLY, -1))
    check('... and its own hitstun (set_int 33)', seti(FOE, 33), 33)


def hold_tests(hand, tick, status_set, hitstun_set, change, seti, command, DMG, DMG_GROUND, FLY, SHIELD_BREAK):
    mu = _MU[0]
    # ---- Status_Set_Hold
    tick(5)
    check('Status_Set_Hold not executing: steps 5 words, no request', command(hand, [2, DMG, 1, 0], exe=0),
          (2, 5, [], []))
    tick(5)
    r = command(hand, [2, FLY, 1, 0])
    check('Status_Set_Hold(Target=2, 0x47, Hold=1): returns 2, steps 5 words, callee-saved kept, STATUS of target 2',
          r, (2, 5, [], [0x0F0000B2]))
    tick()
    check('Hold 1 (always): a weak hit\'s 0x45 becomes 0x47 (tumble forced)', change(FOE, DMG_GROUND), (FLY, -1))
    tick(5)
    command(hand, [12, DMG, 1, 0])
    tick()
    check('Hold 1, Target 12, 0x46: the hit\'s 0x47 becomes 0x46 (the ui12 hold)', change(FOE, FLY), (DMG, -1))
    tick(5)
    command(hand, [12, SHIELD_BREAK, 2, 0])
    check('Hold 2 (never), Target 12, 0x59: written at once', i32(mu, LOG + 4), SHIELD_BREAK)
    tick()
    check('... the hit\'s 0x46 stands (pre-ui12)', change(FOE, DMG), (DMG, -1))
    tick(5)
    command(hand, [2, SHIELD_BREAK, 0, 0])
    tick()
    check('Hold 0 (auto), 0x59: held', change(FOE, DMG), (SHIELD_BREAK, -1))
    tick(5)
    command(hand, [2, DMG, 0, 0])
    tick()
    check('Hold 0 (auto), 0x46: not held', change(FOE, FLY), (FLY, -1))
    tick(5)
    command(hand, [2, SHIELD_BREAK, 7, 0])
    tick()
    check('Hold 7 (not 0-2): auto (0x59 held)', change(FOE, DMG), (SHIELD_BREAK, -1))
    tick(5)
    command(hand, [3, SHIELD_BREAK, 1, 0])
    tick()
    check('Hold 1, Target 3 (slot 1): that fighter\'s hit becomes 0x59; the other is left alone',
          (change(FOE2, DMG)[0], change(FOE, DMG)[0]), (SHIELD_BREAK, DMG))
    tick(5)
    command(hand, [0, FLY, 1, 0])
    tick()
    check('Hold 1 on this fighter itself (Target 0): not held, as Status_Set', change(ME, DMG), (DMG, -1))
    # windows
    tick(5)
    command(hand, [2, SHIELD_BREAK, 1, 6])
    tick(6)
    check('Frames 6: 6 frames on, still held', change(FOE, DMG), (SHIELD_BREAK, -1))
    tick()
    check('... 7 frames on: over, the hit\'s 0x46 stands', change(FOE, DMG), (DMG, -1))
    tick(5)
    command(hand, [2, SHIELD_BREAK, 1, 0])
    tick(2)
    check('Frames 0: the default, 2 frames on held', change(FOE, DMG), (SHIELD_BREAK, -1))
    tick()
    check('... 3 frames on: over', change(FOE, DMG), (DMG, -1))
    tick(5)
    command(hand, [2, SHIELD_BREAK, 1, 1000])
    tick(200)
    check('Frames 1000: 255 at most (200 frames on: held)', change(FOE, DMG), (SHIELD_BREAK, -1))
    tick(56)
    check('... 256 frames on: over', change(FOE, DMG), (DMG, -1))
    tick(5)
    command(hand, [2, SHIELD_BREAK, 1, -4])
    tick(3)
    check('Frames -4: the default (3 frames on: over)', change(FOE, DMG), (DMG, -1))
    tick(5)
    command(hand, [2, SHIELD_BREAK, 1, 10])
    tick(4)
    for k in range(S.SH_N - 1):                        # other targets' Hitstun_Set: the long hold keeps its entry
        acc = HEAP + 0x20000 + 0x1000 * k
        w32(mu, acc + 0x20, SM(acc))
        w32(mu, acc + 0x28, WM(acc))
        int_table(mu, acc)
        hitstun_set(acc, 30)
    tick()
    check('a long hold (Frames 10) keeps its entry while %d other targets (the rest of the table) get Hitstun_Set 5 '
          'frames on' % (S.SH_N - 1),
          change(FOE, DMG), (SHIELD_BREAK, -1))
    tick(10)
    command(hand, [2, DMG, 1, 0])
    status_set(FOE, DMG)
    tick()
    check('the mode is for its one request: a plain Status_Set(0x46) after Status_Set_Hold(Hold 1): not held',
          change(FOE, FLY), (FLY, -1))
    tick(5)
    command(hand, [2, DMG, 2, 0])
    command(hand, [2, DMG, 1, 0])
    tick()
    check('two Status_Set_Hold the same frame: the last wins (Hold 1)', change(FOE, FLY), (DMG, -1))
    tick(5)
    command(hand, [2, SHIELD_BREAK, 1, 0])
    hitstun_set(FOE, 50)
    tick()
    check('Hold 1 0x59 + Hitstun_Set(50): the status and the hitstun both stick', (change(FOE, DMG)[0],
                                                                                    seti(FOE, 25)), (SHIELD_BREAK, 50))


def _h_stset():
    _a, _w, _h = C.build()
    for p in [_a] + [getattr(_a, 'part%d' % i) for i in range(2, 10) if hasattr(_a, 'part%d' % i)]:
        try:
            if 'h_stset' in p.labels:
                return p.labels['h_stset']
        except Exception:                       # noqa: BLE001
            pass
    raise KeyError('h_stset')


# ---- 2. Effect_Loop --------------------------------------------------------------------------------------------
def effect_tests(mu, a):
    idx = {r32(mu, CRC_TABLE + 8 * i): r32(mu, CRC_TABLE + 8 * i + 4) for i in range(COUNT)}
    new = {c[0]: C.NEW_BASE + k for k, c in enumerate(C.COMMANDS)}

    def lookup(crc):
        run(mu, 0x02BEE154, RET, {UC_PPC_REG_3: crc})
        return mu.reg_read(UC_PPC_REG_3)

    def fetch(i):
        run(mu, 0x02BEE84C, 0x02BEE854, {UC_PPC_REG_7: i, UC_PPC_REG_29: HANDLERS, UC_PPC_REG_12: 0x55})
        return mu.reg_read(UC_PPC_REG_0)
    el = lookup(S.CMD_CRC)
    check('Effect_Loop\'s CRC -> its index %d' % S.EL_INDEX, el, S.EL_INDEX)
    others = {n: zlib.crc32(n.encode()) & 0xFFFFFFFF for n in ('Line_Test', 'Var_Reset_Set', 'Hitbox_Hold',
                                                                'Outline_Shell')}
    check('the earlier caves\' commands keep theirs', [lookup(c) for c in others.values()], [1096, 2000, 2100, 2600])
    check('a game command keeps its index (Sword_Glow)', lookup(0xD7F6CBCD), idx[0xD7F6CBCD])
    check('unknown CRC -> -1', lookup(0x12345678), 0xFFFFFFFF)
    BUF = HEAP + 0x14000
    script = [0xD7F6CBCD, S.CMD_CRC, 0x42ACFE7D, others['Outline_Shell']]
    size = {i: r32(mu, SIZES + 4 * i) for i in idx.values()}
    want_idx = [idx[0xD7F6CBCD], S.EL_INDEX, idx[0x42ACFE7D], 2600]
    want_size = [27, 4, size[idx[0x42ACFE7D]], 12]
    for loop, (start, stop, regs) in enumerate([
            (0x02BEE2B4, 0x02BEE2D8, {UC_PPC_REG_28: BUF, UC_PPC_REG_29: 0, UC_PPC_REG_30: len(script),
                                      UC_PPC_REG_4: SIZES}),
            (0x02BEE3B4, 0x02BEE3D8, {UC_PPC_REG_28: BUF, UC_PPC_REG_4: 0, UC_PPC_REG_29: len(script),
                                      UC_PPC_REG_30: SIZES})]):
        mu.mem_write(BUF, b'\0' * 0x400)
        o, offs = 0, []
        for c, sz in zip(script, want_size):
            w32(mu, BUF + 4 * o, c)
            offs.append(o)
            o += sz
        try:
            run(mu, start, stop, regs)
            got = ([r32(mu, BUF + 4 * x) for x in offs], mu.reg_read(UC_PPC_REG_29 if loop == 0 else UC_PPC_REG_4))
        except Exception as e:                  # noqa: BLE001
            got = repr(e)
        check('loader %d: indices (Sword_Glow, Effect_Loop, FRAME, Outline_Shell), words stepped' % (loop + 1), got,
              (want_idx, sum(want_size)))
    hand = fetch(S.EL_INDEX)
    check('the handler fetch: Effect_Loop\'s handler in the cave', S.CAVE <= hand < S.LIMIT, True)
    check('the handler fetch: Outline_Shell\'s kept (out of the cave)', S.CAVE <= fetch(2600) < S.LIMIT, False)
    if not S.CAVE <= hand < S.LIMIT:
        check('Effect_Loop tests (no handler)', False, True)
        return

    def tslots():
        return [(k, i32(mu, C.THREADS + C.THREAD_SIZE * k + 8)) for k in range(C.THREAD_N)
                if r32(mu, C.THREADS + C.THREAD_SIZE * k) == ME]

    def flags(tid):
        for k, i in tslots():
            if i == tid:
                return r32(mu, C.THREADS + C.THREAD_SIZE * k + 0xC)
        return None

    def put(words, at=SCRIPT):
        for i, w in enumerate(words):
            w32(mu, at + 4 * i, w)

    def handler(fn, params, exe=1, at=PARAMS):
        put(params, at)
        w32(mu, STATE + 4, at - 4)
        w32(mu, STATE + 8, -1)
        mu.mem_write(CTX + 8, bytes([exe]))
        regs = {REG(r): 0x1000 + r for r in range(14, 32)}
        regs.update({UC_PPC_REG_3: ME, UC_PPC_REG_4: TABLE, UC_PPC_REG_5: STATE, UC_PPC_REG_6: CTX, UC_PPC_REG_7: at})
        run(mu, fn, RET, regs)
        kept = [r for r in range(14, 32) if mu.reg_read(REG(r)) != 0x1000 + r]
        return mu.reg_read(UC_PPC_REG_3), r32(mu, STATE + 4) - (at - 4), kept

    def thread_start(tid, block, flags_=0):
        """Thread_Start(len, tid, flags){ block } at SCRIPT"""
        put([new['Thread_Start'], 4 + len(block), tid, flags_] + block)
        return handler(a.addr('h_thread'), [4 + len(block), tid, flags_], at=SCRIPT + 4)

    def eloop(tid, mode, fade=0, exe=1):
        return handler(hand, [tid, mode, fade], exe)

    def frame(n=1):
        for _ in range(n):
            run(mu, a.addr('thread_run'), RET, {UC_PPC_REG_3: ME})

    def trails():
        return r32(mu, LOG + 0x100)

    def terms():
        n = r32(mu, LOG + 0x104)
        return [(i32(mu, LOG + 0x100 + 8 * k), i32(mu, LOG + 0x104 + 8 * k)) for k in range(1, n + 1)]

    def em_call(off, r4=0, r5=0):
        run(mu, r32(mu, EVT + off), RET, {UC_PPC_REG_3: EM, UC_PPC_REG_4: r4, UC_PPC_REG_5: r5})
        return mu.reg_read(UC_PPC_REG_3)

    def clear_log():
        mu.mem_write(LOG + 0x100, b'\0' * 0x200)
    glow = [idx[0xD7F6CBCD]] + [0] * 26
    wait = lambda n: [idx[0x4B7B6E51], fbits(float(n))]      # noqa: E731
    end = [idx[0x5766F889]]
    term = lambda n: [idx[0x6539137D], n]                     # noqa: E731
    block = glow + wait(3) + end

    check('Thread_Start(5){ Sword_Glow; WAIT(3) }: returns 2, jumps over the block', thread_start(5, block),
          (2, (4 + len(block)) * 4, []))
    check('Effect_Loop not executing: nothing, steps 4 words', (eloop(5, 1, exe=0)[:2], flags(5)), ((2, 16), 0))
    frame()
    check('a plain thread: its block once (one trail), then it ends', (frame(4), trails(), tslots())[1:], (1, []))
    clear_log()
    # ---- Mode 1: re-arm
    thread_start(5, block)
    check('Effect_Loop(5, 1): returns 2, steps 4 words, callee-saved kept', eloop(5, 1), (2, 16, []))
    check('... the thread carries the loop bit', flags(5), S.LOOP_BIT)
    frame()
    check('frame 1: the block runs (a trail)', trails(), 1)
    frame(3)
    check('its Script_End: the thread isn\'t freed', [i for _, i in tslots()], [5])
    frame(4)
    check('... it starts again from its first command: another trail each cycle', trails() >= 2, True)
    t = trails()
    frame(8)
    check('... and again', trails() > t, True)
    em_call(0x33C)
    check('the action\'s end (EffectModule vt +0x33C) still runs its own code', r32(mu, LOG + 0x200), 1)
    frame(5)
    t = trails()
    frame(8)
    check('... and the loop ends with it: the thread is freed, no more trails', (tslots(), trails()), ([], t))
    clear_log()
    mu.mem_write(EM + 0xA2, b'\0')
    thread_start(5, block)
    eloop(5, 1)
    frame(2)
    em_call(0x33C)
    frame(8)
    check('an action end that keeps the effects (+0xA2 0): the loop goes on', [i for _, i in tslots()], [5])
    mu.mem_write(EM + 0xA2, b'\1')
    # ---- Mode 0 / Thread_Stop
    check('Effect_Loop(5, 0): the loop and its thread end now', (eloop(5, 0, -1)[0], tslots()), (2, []))
    thread_start(6, block)
    eloop(6, 1)
    frame(2)
    put([6], HEAP + 0x13000)
    w32(mu, STATE + 8, -1)
    run(mu, a.addr('h_thread_stop'), RET, {UC_PPC_REG_3: ME, UC_PPC_REG_5: STATE, UC_PPC_REG_6: CTX,
                                           UC_PPC_REG_7: HEAP + 0x13000})
    check('Thread_Stop(6) ends a loop', tslots(), [])
    thread_start(6, block)
    eloop(6, 1)
    frame(2)
    thread_start(6, block)
    check('a plain Thread_Start again in its place: not a loop any more', flags(6), 0)
    frame(8)
    check('... it runs its block once and ends', tslots(), [])
    clear_log()
    # ---- Mode 2: hold the trail
    block2 = glow + wait(3) + term(4) + wait(1) + end
    thread_start(7, block2)
    eloop(7, 2)
    frame(12)
    check('Mode 2: the block runs on (its thread is still there)', [i for _, i in tslots()], [7])
    check('... one trail made: the block\'s next Sword_Glows start no other one', trails(), 1)
    check('... its Terminate_Sword_Glow is ignored', terms(), [])
    check('... a trail made by this object\'s scripts (vt +0xEC) is skipped too, returns 0', (em_call(0xEC), trails()),
          (0, 1))
    check('... and through vt +0xF4', (em_call(0xF4), trails()), (0, 1))
    check('... a script\'s Terminate_Sword_Glow (vt +0x10C, 0, 5) ignored', (em_call(0x10C, 0, 5), terms()), (EM, []))
    em_call(0x10C, 0x4000, 0)
    check('... the action\'s own end of trails (0x4000) goes through', terms(), [(0x4000, 0)])
    clear_log()
    check('Effect_Loop(7, 0, 6): ends it, its trail fades over 6 frames (vt +0x10C(0, 6))', (eloop(7, 0, 6)[0],
                                                                                            tslots(), terms()),
          (2, [], [(0, 6)]))
    check('... after that trails are made again', (em_call(0xEC), trails()), (1, 1))
    clear_log()
    thread_start(7, block2)
    eloop(7, 2)
    frame(3)
    em_call(0x33C)
    frame(2)
    check('Mode 2 and the action\'s end: the hold ends, the loop ends', (tslots(), em_call(0xEC), trails()),
          ([], 1, 2))
    clear_log()
    thread_start(7, block2)
    eloop(7, 2)
    frame(2)
    check('Effect_Loop(7, 0, -1): the trail is left on (no terminate)', (eloop(7, 0, -1)[0], terms()), (2, []))
    clear_log()
    # ---- ID -1, a missing ID
    thread_start(8, block)
    put([new['Thread_Start'], 4 + len(block), 9, 0] + block, SCRIPT + 0x400)
    handler(a.addr('h_thread'), [4 + len(block), 9, 0], at=SCRIPT + 0x404)
    eloop(-1, 1)
    check('Effect_Loop(-1, 1): every thread of this object loops', (flags(8), flags(9)), (S.LOOP_BIT, S.LOOP_BIT))
    eloop(-1, 0, -1)
    check('Effect_Loop(-1, 0): every loop ends', tslots(), [])
    eloop(3, 1)
    check('Effect_Loop on an ID with no thread: nothing', tslots(), [])


def main():
    exe = sys.argv[1]
    img = K.Image(exe)
    check('status_trail_cave present in %s' % os.path.basename(exe), S.present(img.w), True)
    mu = setup(exe)
    pv = P.assemble()[0].labels
    a, _w, _h = C.build()
    try:
        status_tests(mu, pv)
    except Exception as e:                      # noqa: BLE001
        check('status tests ran', '%r at 0x%08X' % (e, mu.reg_read(UC_PPC_REG_PC)), None)
    try:
        v2_tests(mu, pv)
    except Exception as e:                      # noqa: BLE001
        check('v2 tests ran', '%r at 0x%08X' % (e, mu.reg_read(UC_PPC_REG_PC)), None)
    try:
        effect_tests(mu, a)
    except Exception as e:                      # noqa: BLE001
        check('Effect_Loop tests ran', '%r at 0x%08X' % (e, mu.reg_read(UC_PPC_REG_PC)), None)
    print('%d failure(s)' % fails)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
