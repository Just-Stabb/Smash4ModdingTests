#!/usr/bin/env python3
"""tools/world_stop_cave.py's tests, in unicorn on the executable's own code (the files are only read):

  python3 tools/world_stop_test.py OUT.rpx IN.rpx      (IN: the chain step before world_stop; OUT: world_stop over it)

1. The words: OUT is IN with the builder's words and nothing else; every hook (the five update hooks, the clear link,
   the command tables' four fallbacks) goes to its handler (through its trampoline when out of a `b`'s reach) and
   each replay goes where the hooked word went; a second build over OUT is refused.
2. The command tables, on the game's code: World_Stop's CRC -> index 3200 (the game's not-found path), an unknown CRC
   still -1, an earlier cave's command (Hitbox_Hold 2100) still found; its size 3 through both size fallbacks (back
   to the game's words); its handler from the game's fetch (0x02BEE84C), Hitbox_Hold's still its own.
3. The handler and the hooks with the game's state faked (the frame state, the effect instance list, the stage
   manager, the battle, the fighter table; the previous fill / step / post / weapon update are stubs that log the
   frame state they ran with): World_Stop(30, 4) from a fighter's accessor: the owner found, the effects paused but
   his own, the stage held; the fill forges exactly 30 stopped frames (+8 1, +0 1, +4 0.01, answer 0) and ends on the
   30th (effects let go, the stage on, the state cleared); Keep 1: the owner's step and second update on a normal
   frame (the frame state put back after), another fighter's on the stopped one; Keep 2: his weapon steps on a normal
   frame, another's doesn't; a second ask keeps the longer; Frames 0 ends it; a battle change drops it untouched;
   Supamario's stop running: the stage left held; the clear link zeroes it, lets the stage go and goes on to
   0x02FB349C with r3 / r10 kept.
"""
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import line_test_cave as LT  # noqa: E402
import world_stop_cave as W  # noqa: E402
import acmd_ext_test  # noqa: E402
from acmd_ext_test import check, r32, w32, run, RET, HANDLERS  # noqa: E402
from stage_slot_test import machine  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,  # noqa: E402
                               UC_PPC_REG_7, UC_PPC_REG_10, UC_PPC_REG_12, UC_PPC_REG_29, UC_PPC_REG_PC)

FAKE = 0x7F001000          # fake game state (the machine maps 0x7F000000 - 0x7F010000; the stack is at 0x7F00F000)
FS, STAGE, FLAGS, FT, ENT = FAKE, FAKE + 0x100, FAKE + 0x300, FAKE + 0x400, FAKE + 0x500
INST = FAKE + 0x2000        # 4 instances, 0x200 each
EM, ACC = FAKE + 0x4000, FAKE + 0x4100
BLK = 0x7F000000           # his module block (+0x72A8 his EffectModule)
LOG, STUBS = FAKE + 0x5000, 0x04C36000
STATE, EXEC, PARAMS = FAKE + 0x5800, FAKE + 0x5900, FAKE + 0x5A00
BATTLE_A, BATTLE_B = 0x11111110, 0x22222220


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def ensure(mu, addr):
    try:
        mu.mem_read(addr, 4)
    except Exception:          # noqa: BLE001  (a .bss page the loader didn't map)
        mu.mem_map(addr & ~0xFFF, 0x1000)


def exe_tests(out, inp):
    io, oo = K.Image(inp), K.Image(out)
    words, lab, s = W.build(io.w)
    bad = [hex(a) for a, w in words.items() if oo.w(a) != w]
    check('OUT holds every word of the build', bad, [])
    check('present() on OUT, not on IN', (W.present(oo.w), W.present(io.w)), (True, False))
    try:
        W.build(oo.w)
        refused = False
    except AssertionError:
        refused = True
    check('a second build over OUT is refused', refused, True)

    def goes(at):
        t = LT.bdecode(at, oo.w(at))
        if t in W.TRAMPS.values():
            t = LT.bdecode(t, oo.w(t))
        return t
    for at, l in ((W.FILL_AT, 'wst_fill'), (W.STEP_AT, 'wst_step'), (W.POST_AT, 'wst_post'),
                  (W.WSTEP_AT, 'wst_wstep'), (W.WPOST_AT, 'wst_wpost'), (s['clear_at'], 'wst_clear'),
                  (s['lk_none'], 'wst_lookup'), (s['s1'], 'wst_size1'), (s['s2'], 'wst_size2'), (s['f'], 'wst_fetch')):
        check('hook 0x%08X -> %s' % (at, l), goes(at), lab[l])
    for k, back in (('s1b', s['s1_back']), ('s2b', s['s2_back']), ('fb', s['f_back'])):
        check('trampoline %s -> 0x%08X' % (k, back), LT.bdecode(W.TRAMPS[k], oo.w(W.TRAMPS[k])), back)
    return lab, s


def table_tests(out, inp, lab, s):
    mu = machine(out)
    for crc, want in ((W.CMD_CRC, W.WS_INDEX), (zlib.crc32(b'Hitbox_Hold') & 0xFFFFFFFF, 2100), (0x12345678, -1)):
        run(mu, LT.LOOKUP_HOOK, RET, {UC_PPC_REG_3: crc})
        got = mu.reg_read(UC_PPC_REG_3)
        check('lookup 0x%08X -> %d' % (crc, want), got - (1 << 32) if got & 0x80000000 else got, want)
    run(mu, lab['wst_size1'], s['s1_back'], {UC_PPC_REG_3: W.WS_INDEX})
    check('size1: 3, back at the game\'s word', (mu.reg_read(UC_PPC_REG_0), mu.reg_read(UC_PPC_REG_PC)),
          (3, s['s1_back']))
    run(mu, lab['wst_size2'], s['s2_back'], {UC_PPC_REG_3: W.WS_INDEX})
    check('size2: 3, back at the game\'s word', (mu.reg_read(UC_PPC_REG_12), mu.reg_read(UC_PPC_REG_PC)),
          (3, s['s2_back']))
    for idx, want in ((W.WS_INDEX, lab['h_wstop']), (2100, None)):
        run(mu, LT.FETCH, LT.FETCH + 8, {UC_PPC_REG_7: idx, UC_PPC_REG_29: HANDLERS, UC_PPC_REG_12: 0x55})
        got = mu.reg_read(UC_PPC_REG_0)
        if want is None:
            check('fetch 2100 (Hitbox_Hold): not ours, a handler of its own', got not in (0, lab['h_wstop']), True)
        else:
            check('fetch %d -> h_wstop' % idx, got, want)


def stub(mu, at, logk, ret=7):
    """a previous update: logs the frame state it ran with (+8, +0, +4) and r3 at LOG + 0x10 k, returns ret"""
    from ppcasm import Asm
    a = Asm(at)
    a.asm("""
        lis r12, %d
        lwz r12, %d(r12)
        lis r11, %d
        ori r11, r11, %d
        lbz r0, 8(r12)
        stw r0, 0(r11)
        lwz r0, 0(r12)
        stw r0, 4(r11)
        lwz r0, 4(r12)
        stw r0, 8(r11)
        stw r3, 0xC(r11)
        li r3, %d
        blr
""" % (W.FRAME_STATE >> 16, W.FRAME_STATE & 0xFFFF, (LOG + 0x10 * logk) >> 16, (LOG + 0x10 * logk) & 0xFFFF, ret))
    for i, w in enumerate(a.words()):
        w32(mu, at + 4 * i, w)


def hook_tests(out, lab, s):
    mu = machine(out)
    ensure(mu, STUBS)
    for a in (W.FRAME_STATE, W.INST_LIST, W.STAGE_MGR, W.STAGE_FLAGS, W.BATTLE, W.FIGHTERS):
        ensure(mu, a)
    # the previous updates -> stubs (the replays' first word becomes a b to them)
    for k, l in enumerate(('wstfl_orig', 'wsts_orig', 'wstp_orig', 'wstw_orig', 'wstq_orig')):
        st = STUBS + 0x100 * k
        stub(mu, st, k)
        w32(mu, lab[l], LT.branch(lab[l], st))
    data = lab['wst_data']

    def reset(battle=BATTLE_A):
        mu.mem_write(FAKE, b'\0' * 0x6000)
        mu.mem_write(data, b'\0' * 4 * W.DATA_WORDS)
        w32(mu, W.FRAME_STATE, FS)
        w32(mu, FS + 4, fbits(1.0))
        w32(mu, W.STAGE_MGR, STAGE)
        w32(mu, STAGE, 1)                                   # a stage loaded
        w32(mu, W.STAGE_FLAGS, FLAGS)
        w32(mu, W.BATTLE, battle)
        w32(mu, W.FIGHTERS, FT)
        w32(mu, FT, ENT - 0x10)                             # [[FIGHTERS]] -> {entries, ?, count}
        w32(mu, ENT - 0x10, ENT)
        w32(mu, ENT - 0x10 + 8, 2)
        if s['ws_data']:
            w32(mu, s['ws_data'], 0)
        # fighter 0 (another), fighter 1 (the caller): +0 id, +0xC accessor, +0x1E live, +0x28 block
        for i, (oid, acc) in enumerate(((0x10, ACC + 0x40), (0x11, ACC))):
            e = ENT + W.FIGHTER_ENTRY * i
            ensure(mu, e + W.FIGHTER_ENTRY)
            mu.mem_write(e, b'\0' * 0x40)
            w32(mu, e, oid)
            w32(mu, e + 0xC, acc)
            mu.mem_write(e + 0x1E, b'\x04')
            w32(mu, e + 0x28, BLK if i == 1 else 0)
        w32(mu, BLK + W.EFFM, EM)                           # his module block's EffectModule
        w32(mu, EM + 0x10, 0x00000123)                      # his effects' key: 0x123 | 0x8000
        keys = [0x8123, 0x8456, 0x0789, 0x8999]             # his, another object's, the stage's, a kept one
        for i, k in enumerate(keys):
            a = INST + 0x200 * i
            w32(mu, a + 8, k)
            w32(mu, a + 0x18, INST + 0x200 * (i + 1) if i < 3 else 0)
        mu.mem_write(INST + 0x600 + 0x1A4, b'\x01')         # the fourth is kept out of pauses
        w32(mu, W.INST_LIST, INST)

    def ask(frames, keep, acc=ACC):
        w32(mu, PARAMS, frames & 0xFFFFFFFF)
        w32(mu, PARAMS + 4, keep)
        mu.mem_write(EXEC + 8, b'\x01')
        w32(mu, STATE + 8, 0xFFFFFFFF)
        w32(mu, STATE + 4, 0x100)
        run(mu, lab['h_wstop'], RET, {UC_PPC_REG_3: acc, UC_PPC_REG_5: STATE, UC_PPC_REG_6: EXEC, UC_PPC_REG_7: PARAMS})
        return mu.reg_read(UC_PPC_REG_3), r32(mu, STATE + 4)

    def paused():
        return [mu.mem_read(INST + 0x200 * i + 0x19E, 1)[0] for i in range(4)]

    def fill():
        run(mu, W.FILL_AT, RET, {UC_PPC_REG_3: FS})
        return mu.reg_read(UC_PPC_REG_3)

    def fs():
        return (mu.mem_read(FS + 8, 1)[0], r32(mu, FS), r32(mu, FS + 4))

    reset()
    ret = ask(30, 4)
    check('World_Stop(30, 4): the script stepped (2, +12)', ret, (2, 0x10C))
    check('the state: 30 frames, the owner (his entry), id 0x11, Keep 4, the battle',
          [r32(mu, data + 4 * i) for i in range(5)], [30, ENT + W.FIGHTER_ENTRY, 0x11, 4, BATTLE_A])
    check('effects paused: another object\'s only (his kept with Keep 4, the stage\'s and a kept-out one left)',
          paused(), [0, 1, 0, 0])
    check('the stage held (+0xD0 1)', mu.mem_read(STAGE + 0xD0, 1)[0], 1)
    stopped = 0
    for n in range(30):
        w32(mu, FS + 4, fbits(1.0))
        mu.mem_write(FS + 8, b'\0')
        w32(mu, FS, 0)
        r = fill()
        if fs() == (1, 1, fbits(0.01)) and r == 0:
            stopped += 1
        if n == 28:
            check('frame 29: still running (1 left), effects still paused', (r32(mu, data), paused()[1]), (1, 1))
    check('exactly 30 stopped frames (+8 1, +0 1, +4 0.01, answer 0)', stopped, 30)
    check('after the 30th: effects let go, the stage on, the state cleared',
          (paused(), mu.mem_read(STAGE + 0xD0, 1)[0], [r32(mu, data + 4 * i) for i in range(6)]),
          ([0, 0, 0, 0], 0, [0] * 6))
    w32(mu, FS + 4, fbits(1.0))
    mu.mem_write(FS + 8, b'\0')
    w32(mu, FS, 0)
    check('no stop: the fill as the game made it (the stub\'s answer, the frame untouched)', (fill(), fs()),
          (7, (0, 0, fbits(1.0))))

    # Keep 1: the owner steps on a normal frame; another fighter on the stopped one
    reset()
    ask(10, 1)
    check('Keep 1: his effects not paused', paused(), [0, 1, 0, 0])
    fill()
    me, other = ENT + W.FIGHTER_ENTRY, ENT
    for at, k, what in ((W.STEP_AT, 1, 'step'), (W.POST_AT, 2, 'second update')):
        run(mu, at, RET, {UC_PPC_REG_3: me})
        check('Keep 1: his %s ran on a normal frame (+8 0, +0 0, +4 1.0), with r3 his' % what,
              [r32(mu, LOG + 0x10 * k + 4 * i) for i in range(4)], [0, 0, fbits(1.0), me])
        check('Keep 1: the stopped frame put back after his %s' % what, fs(), (1, 1, fbits(0.01)))
        run(mu, at, RET, {UC_PPC_REG_3: other})
        check('Keep 1: another fighter\'s %s on the stopped frame' % what,
              [r32(mu, LOG + 0x10 * k + 4 * i) for i in range(3)], [1, 1, fbits(0.01)])
    # Keep 2: his weapon (owner id 0x11 at +0x1BF8)
    reset()
    ask(10, 2)
    fill()
    wpn = FAKE + 0x3000
    ensure(mu, wpn + W.WEAPON_OWNER)
    w32(mu, wpn + W.WEAPON_OWNER, 0x11)
    for at, k, what in ((W.WSTEP_AT, 3, 'update'), (W.WPOST_AT, 4, 'second update')):
        run(mu, at, RET, {UC_PPC_REG_3: wpn})
        check('Keep 2: his weapon\'s %s on a normal frame' % what,
              [r32(mu, LOG + 0x10 * k + 4 * i) for i in range(3)], [0, 0, fbits(1.0)])
    run(mu, W.STEP_AT, RET, {UC_PPC_REG_3: me})
    check('Keep 2: he himself stays stopped', [r32(mu, LOG + 0x10 + 4 * i) for i in range(3)], [1, 1, fbits(0.01)])
    # Keep 0: everything stopped, his effects too
    reset()
    ask(5, 0)
    check('Keep 0: his effects paused too', paused(), [1, 1, 0, 0])
    fill()
    run(mu, W.STEP_AT, RET, {UC_PPC_REG_3: me})
    check('Keep 0: he is stopped', [r32(mu, LOG + 0x10 + 4 * i) for i in range(3)], [1, 1, fbits(0.01)])
    # a second ask keeps the longer, the owner and Keep the first's
    reset()
    ask(10, 4)
    fill()
    ask(5, 1, acc=ACC + 0x40)
    check('a shorter second ask: 9 left, the owner / Keep the first\'s',
          [r32(mu, data + 4 * i) for i in range(4)], [9, me, 0x11, 4])
    ask(40, 1, acc=ACC + 0x40)
    check('a longer second ask: 40, the owner / Keep the first\'s', [r32(mu, data + 4 * i) for i in range(4)],
          [40, me, 0x11, 4])
    ask(0, 0)
    check('World_Stop(0, 0): ended now (effects let go, the stage on, cleared)',
          (paused(), mu.mem_read(STAGE + 0xD0, 1)[0], r32(mu, data)), ([0, 0, 0, 0], 0, 0))
    # not a fighter's accessor: no owner
    reset()
    ask(3, 7, acc=0x12345678)
    check('from an object not in the fighter table: no owner (0, id 0x50000000), every effect paused',
          ([r32(mu, data + 4 * i) for i in range(3)], paused()), ([3, 0, W.NO_OBJECT], [1, 1, 0, 0]))
    # a battle change: dropped, nothing touched
    reset()
    ask(10, 4)
    w32(mu, W.BATTLE, BATTLE_B)
    r = fill()
    check('another battle: the state dropped, the frame the game\'s, the instances / stage untouched',
          (r32(mu, data), r, paused(), mu.mem_read(STAGE + 0xD0, 1)[0]), (0, 7, [0, 1, 0, 0], 1))
    # Supamario's stop running at the end: the stage left held
    if s['ws_data']:
        reset()
        ask(1, 4)
        w32(mu, s['ws_data'], 2)
        fill()
        check('the end while Supamario\'s stop runs: the stage left held for his end', mu.mem_read(STAGE + 0xD0, 1)[0], 1)
    # the clear link
    reset()
    ask(10, 4)
    run(mu, s['clear_at'], W.CLEAR_BACK, {UC_PPC_REG_3: 0x3333, UC_PPC_REG_10: 0x1010})
    check('clear-all: on to 0x02FB349C with r3 / r10 kept, the state zeroed, the stage on',
          (mu.reg_read(UC_PPC_REG_PC), mu.reg_read(UC_PPC_REG_3), mu.reg_read(UC_PPC_REG_10),
           [r32(mu, data + 4 * i) for i in range(6)], mu.mem_read(STAGE + 0xD0, 1)[0]),
          (W.CLEAR_BACK, 0x3333, 0x1010, [0] * 6, 0))
    check('clear-all: the listed instances left alone (they may be gone)', paused(), [0, 1, 0, 0])


def main():
    out, inp = sys.argv[1], sys.argv[2]
    lab, s = exe_tests(out, inp)
    table_tests(out, inp, lab, s)
    hook_tests(out, lab, s)
    print('%d failures' % acmd_ext_test.fails)
    sys.exit(1 if acmd_ext_test.fails else 0)


if __name__ == '__main__':
    main()
