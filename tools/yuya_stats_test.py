#!/usr/bin/env python3
"""tools/yuya_stats_cave.py's tests, in unicorn on the executable's own code (the files are only read):

  python3 tools/yuya_stats_test.py OUT.rpx IN.rpx      (IN: the chain step before yuya_stats; OUT: yuya_stats over it)

1. The words: OUT holds the build; the hook goes to ys_get, which goes on to the get_float head IN had; a second build is
   refused; IN's get_float at the hook is OUT's for anything else.
2. get_float through the real chain (0x02F1DBE4 -> ys_get -> the earlier caves -> the game's read) on a fake fighter
   WorkModule (categories 3 fighter_param, 5 vl special_n, 0xF the variables) in a fake fighter table:
   - Yuya (kind 0x4A), VAR_24 1 (Stand on): every stat in STATS answers his vl value; a negative vl value keeps
     fighter_param; a stat not in STATS (e.g. 0x2C scale, 0x07 traction) and category 5 itself are as before;
   - VAR_24 0 (Stand off): fighter_param for every stat (the switch restores them: nothing was written);
   - the same WorkModule as another kind's (0x27 Rosalina) or a WorkModule in no fighter entry: fighter_param;
   - r3 / r4 kept for the caller as the game's get_float keeps them (it is a leaf there: the callers rely on nothing
     else).
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import line_test_cave as LT  # noqa: E402
import yuya_stats_cave as Y  # noqa: E402
import acmd_ext_test  # noqa: E402
from acmd_ext_test import check, w32, run, RET  # noqa: E402
from stage_slot_test import machine  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_FPR1  # noqa: E402

FAKE = 0x7F001000
WM, CATS, FT, ENT, ACC = FAKE, FAKE + 0x100, FAKE + 0x200, FAKE + 0x300, FAKE + 0x8000 - 0x1000
C3, C5, CF = FAKE + 0x400, FAKE + 0x800, FAKE + 0xC00


SET_FLOAT = 0x037EDC98          # the set_float chain's head (the hooks of every WorkModule set_float copy)


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def ensure(mu, addr):
    try:
        mu.mem_read(addr, 4)
    except Exception:          # noqa: BLE001
        mu.mem_map(addr & ~0xFFF, 0x1000)


def main():
    out, inp = sys.argv[1], sys.argv[2]
    io, oo = K.Image(inp), K.Image(out)
    words, lab, prev = Y.build(io.w)
    check('OUT holds every word of the build', [hex(a) for a, w in words.items() if oo.w(a) != w], [])
    check('the hook -> ys_get', LT.bdecode(Y.HOOK, oo.w(Y.HOOK)), lab['ys_get'])
    check('ys_get goes on to IN\'s head (0x%08X)' % prev, LT.bdecode(lab['ys_prev'], oo.w(lab['ys_prev'])),
          LT.bdecode(Y.HOOK, io.w(Y.HOOK)))
    try:
        Y.build(oo.w)
        ref = False
    except AssertionError:
        ref = True
    check('a second build over OUT is refused', ref, True)

    mu = machine(out)
    ensure(mu, Y.FIGHTERS)
    fp = {k[1]: 1.0 + 0.01 * k[1] for k in Y.STATS}
    fp[0x2C], fp[0x07] = 1.0, 0.068
    vl = {k[0]: 10.0 + k[0] for k in Y.STATS}

    def setup(kind=0x4A, stand=1.0, in_table=True, neg=()):
        mu.mem_write(FAKE, b'\0' * 0x7000)
        w32(mu, WM + 8, CATS)
        for c, a in ((3, C3), (5, C5), (0xF, CF)):
            w32(mu, CATS + 4 * c, a)
            w32(mu, a, 0x400)
            w32(mu, a + 4, a + 0x10)
        for i, v in fp.items():
            w32(mu, C3 + 0x10 + 4 * i, fbits(v))
        for k, v in vl.items():
            w32(mu, C5 + 0x10 + 4 * k, fbits(-1.0 if k in neg else v))
        w32(mu, C5 + 0x10 + 4 * 4, fbits(70.0))
        w32(mu, CF + 0x10 + 4 * 0x318, fbits(stand))
        # VAR_24 as MSC writes it: the variables' set path (the WorkModule's set_float chain, 0x037EDC98)
        run(mu, SET_FLOAT, RET, {UC_PPC_REG_3: WM, UC_PPC_REG_4: Y.STAND_VAR, UC_PPC_REG_FPR1: f2d(stand)})
        w32(mu, Y.FIGHTERS, FT)
        w32(mu, FT, FT + 0x20)
        w32(mu, FT + 0x20, ENT)
        w32(mu, FT + 0x28, 1)
        w32(mu, ENT + 4, kind)
        w32(mu, ENT + 0xC, ACC)
        mu.mem_write(ENT + 0x1E, b'\x04')
        w32(mu, ACC + 0x28, WM if in_table else WM + 0x40)

    def get(ident):
        run(mu, Y.HOOK, RET, {UC_PPC_REG_3: WM, UC_PPC_REG_4: ident})
        v = struct.unpack('>d', struct.pack('>Q', mu.reg_read(UC_PPC_REG_FPR1)))[0]
        return round(v, 5), mu.reg_read(UC_PPC_REG_3), mu.reg_read(UC_PPC_REG_4)

    setup()
    check('VAR_24 reads back 1 after the set (the variables\' own storage)', get(Y.STAND_VAR)[0], 1.0)
    bad = [(hex(i), get(0x03000000 | i)) for k, i, _n, _d in Y.STATS
           if get(0x03000000 | i) != (round(10.0 + k, 5), WM, 0x03000000 | i)]
    check('Stand on: every Stand-on stat answers his vl value (r3 / r4 kept)', bad, [])
    check('Stand on: scale (0x2C), not a Stand-on stat, is fighter_param', get(0x0300002C)[0], 1.0)
    check('Stand on: traction (0x07), not a Stand-on stat, is fighter_param', get(0x03000007)[0], 0.068)
    check('Stand on: the vl value itself (0x05000004) as before', get(0x05000004)[0], 70.0)
    setup(neg=(5, 18))
    check('a negative vl value keeps fighter_param (run speed, weight)', (get(0x0300000B)[0], get(0x03000021)[0]),
          (round(fp[0x0B], 5), round(fp[0x21], 5)))
    setup(stand=0.0)
    bad = [hex(i) for k, i, _n, _d in Y.STATS if get(0x03000000 | i)[0] != round(fp[i], 5)]
    check('Stand off: every stat is fighter_param again', bad, [])
    setup(kind=0x27)
    check('another kind (Rosalina) with the same values: fighter_param', get(0x03000003)[0], round(fp[3], 5))
    setup(in_table=False)
    check('a WorkModule no fighter has (an article\'s): fighter_param', get(0x03000003)[0], round(fp[3], 5))
    print('%d failures' % acmd_ext_test.fails)
    sys.exit(1 if acmd_ext_test.fails else 0)


if __name__ == '__main__':
    main()
