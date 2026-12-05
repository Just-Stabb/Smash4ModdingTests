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
STUBS = 0x04C20000              # (in b's reach of the game's code; past a text grown to 0x04C1C000 + the test's 0x4000)  # +0x104 trails ended (+0x108 n: r4, r5), +0x200 action ends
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
        effect_tests(mu, a)
    except Exception as e:                      # noqa: BLE001
        check('Effect_Loop tests ran', '%r at 0x%08X' % (e, mu.reg_read(UC_PPC_REG_PC)), None)
    print('%d failure(s)' % fails)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
