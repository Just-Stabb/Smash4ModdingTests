#!/usr/bin/env python3
"""Giga Mac (littlemacg, kind 0x3C) as a normal fighter: no armor, grabbable. Runs the executable's armor check and
the transformation grab caves in unicorn, and Giga Mac's compiled MSC per-frame hook in the MSC interpreter.

  python3 tools/gigamac_native_test.py RPX [LITTLEMACG.mscsb]

Executable (any exe in the chain: they all carry patch A and tools/transform_grab_cave.py, docs/native-notes.md):
  - armor: the no-reaction check 0x02C24C88 (container = DamageModule +0x10) with the byte the transformation sets
    (+0x25 = DamageModule +0x35, Mega Lucario's armor) on and everything else off: patch A (0x02C24CA8 = nop)
    reacts (0), kind-independent (the check never reads the kind); the original word (bne to `return 1`) is put
    back to show the old behaviour (1: no reaction). The other ways to 1 (byte +0x24, word +0 == 1, slot modes)
    are generic (Bowser's Tough Guy, smash-charge armor, MSC DamageModule(0xB)): checked off;
  - grab, fighter update (0x02E2528C -> cave): kind 0x3C with the forced not-catchable bit 0x08000000 in a normal
    status (Wait 0, DamageN 0x46...) comes out 0 (catchable); in the special statuses 0x139-0x151 (entry, rebirth,
    final, dead) it keeps the bit; Little Mac (0x29) keeps it (nobody else changes); the original word (rlwinm) is
    run to show the old result (bit kept: never catchable);
  - grab, status change (0x02E28D50 -> cave): kind 0x3C in a normal status goes straight to the catch test
    (0x02E28D78: catch = !(status data & 0x800)), skipping the bit and the post-respawn +4 bit 0x20000 check;
    in a special status / another kind it runs the original test (0x02E28D54).
MSC (the shipped littlemacg.mscsb, gigamac_update from func_74, the per-frame line-system hook): every frame
DamageModule(0xB, 0, 0) (MSC armor slot 0 off), DamageModule(0x11, 0) (damage armor threshold 0),
DamageModule(0xA, 1.0) (knockback taken x1) and BattleObject(0x26) (Final Smash state off); while a smash attack
charges with smash-charge armor (status 0x2B-0x33 / 0x94-0x96 and WorkModuleF(0, 0x25) > 0) the armor calls are
skipped (the charge's own armor).
Exit 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from unicorn import UC_HOOK_CODE  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_6, UC_PPC_REG_8, UC_PPC_REG_30,  # noqa: E402
                               UC_PPC_REG_31, UC_PPC_REG_5, UC_PPC_REG_1, UC_PPC_REG_FPR1, UC_PPC_REG_FPR2,
                               UC_PPC_REG_MSR)
from kind_expand_test import Emu, STACK  # noqa: E402
import transform_grab_cave as tg  # noqa: E402

CHECK = 0x02C24C88
PATCH_A = 0x02C24CA8
ORIG_A = 0x40820024          # bne 0x02C24CCC (the `return 1`)
SITE1, SITE1_RET = 0x02E2528C, 0x02E25290
SITE2, SITE2_ORIG, SITE2_OPEN = 0x02E28D50, 0x02E28D54, 0x02E28D78
ORIG_SITE1 = 0x54000109      # rlwinm r0, r0, 0, 4, 4
NOT_CATCHABLE = 0x08000000
GIGAMAC, LITTLEMAC, LUCARIOM = 0x3C, 0x29, 0x3D
FAILS = []


def check(what, got, want):
    ok = got == want
    print('%s %s: %s%s' % ('ok  ' if ok else 'FAIL', what, got, '' if ok else ' (want %s)' % (want,)))
    if not ok:
        FAILS.append(what)


def dbl(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def native(rpx):
    e = Emu(rpx)
    e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
    print('== %s' % os.path.basename(rpx))
    # ---- armor
    check('patch A in the exe (0x02C24CA8)', '0x%08X' % e.w(PATCH_A), '0x60000000')
    def code(a, word):
        e.setw(a, word)
        e.mu.ctl_flush_tb()                             # a word already run: drop its translated block

    cont = e.alloc(0x40, b'\0')
    for s in range(2):
        e.setw(cont + 4 + 0x10 * s, 0xFFFFFFFF)        # empty slots
    e.mu.mem_write(cont + 0x25, b'\1')                  # the transformation's no-reaction byte (DamageModule +0x35)

    def no_reaction():
        e.mu.reg_write(UC_PPC_REG_FPR1, dbl(80.0))
        e.mu.reg_write(UC_PPC_REG_FPR2, dbl(12.0))
        return e.call(CHECK, cont, 0)
    check('armor byte on, patched: a 12% hit (knockback 80) reacts (no-reaction = 0)', no_reaction(), 0)
    code(PATCH_A, ORIG_A)
    check('armor byte on, original word: no reaction (the old super armor)', no_reaction(), 1)
    code(PATCH_A, 0x60000000)
    e.mu.mem_write(cont + 0x25, b'\0')
    check('armor byte off: reacts', no_reaction(), 0)

    # ---- grab caves
    check('site 1 hooked (0x02E2528C -> cave 0x%08X)' % tg.CAVE, e.w(SITE1) >> 26 == 18 and
          ((e.w(SITE1) & 0x3FFFFFC) + SITE1) & 0xFFFFFFFF == tg.CAVE, True)
    check('cave first word', '0x%08X' % e.w(tg.CAVE), '0x54000109')
    reached = []

    def stop_at(addrs):
        def cb(mu, a, size, ud):
            reached.append(a)
            mu.emu_stop()
        return [e.mu.hook_add(UC_HOOK_CODE, cb, None, a, a) for a in addrs]

    def fighter(kind, status):
        f = e.alloc(0x7600, b'\0')
        sm = e.alloc(0x100, b'\0')
        e.setw(f + 4, kind)
        e.setw(f + 0x7494, sm)
        e.setw(sm + 0x48, status)
        e.setw(f + 0x74B8, 0xCAFE0000)                  # HitModule (site 2's open path loads it into r3)
        return f

    def site1(kind, status, word=None):
        f = fighter(kind, status)
        if word is not None:
            code(SITE1, word)
        e.mu.reg_write(UC_PPC_REG_31, f)
        e.mu.reg_write(UC_PPC_REG_0, NOT_CATCHABLE | 0x1234)
        e.mu.reg_write(UC_PPC_REG_1, STACK + 0xF0000)
        del reached[:]
        hs = stop_at([SITE1_RET])
        e.mu.emu_start(SITE1, SITE1_RET + 4, count=200)
        for h in hs:
            e.mu.hook_del(h)
        return e.mu.reg_read(UC_PPC_REG_0) & NOT_CATCHABLE

    patched = e.w(SITE1)
    for st, name in ((0x0, 'Wait'), (0x46, 'a damage status'), (0x3F, 'CapturePulled')):
        check('kind 0x3C, %s (0x%X): forced not-catchable bit cleared (catchable)' % (name, st),
              hex(site1(GIGAMAC, st)), hex(0))
    for st in (0x139, 0x13A, 0x151):
        check('kind 0x3C, special status 0x%X: bit kept (the transformation stays ungrabbable)' % st,
              hex(site1(GIGAMAC, st)), hex(NOT_CATCHABLE))
    check('kind 0x29 (Little Mac), Wait: bit kept (other fighters unchanged)', hex(site1(LITTLEMAC, 0)),
          hex(NOT_CATCHABLE))
    check('kind 0x3D (Mega Lucario), Wait: cleared (the confirmed case)', hex(site1(LUCARIOM, 0)), hex(0))
    check('kind 0x3C, Wait, original word: bit kept (the old: never catchable)', hex(site1(GIGAMAC, 0, ORIG_SITE1)),
          hex(NOT_CATCHABLE))
    code(SITE1, patched)

    def site2(kind, status):
        f = fighter(kind, status)
        e.mu.reg_write(UC_PPC_REG_30, f)
        e.mu.reg_write(UC_PPC_REG_8, NOT_CATCHABLE)
        e.mu.reg_write(UC_PPC_REG_6, 0)
        e.mu.reg_write(UC_PPC_REG_5, 0)
        del reached[:]
        hs = stop_at([SITE2_ORIG, SITE2_OPEN])
        e.mu.emu_start(SITE2, 0x02E28E00, count=200)
        for h in hs:
            e.mu.hook_del(h)
        return {SITE2_ORIG: 'original test', SITE2_OPEN: 'catch test only'}.get(reached[0] if reached else None)

    check('site 2 hooked (0x02E28D50)', e.w(SITE2) >> 26, 18)
    check('kind 0x3C, Wait: status change goes to the catch test (0x02E28D78)', site2(GIGAMAC, 0), 'catch test only')
    check('kind 0x3C, DamageFlyN (0x4A): catch test', site2(GIGAMAC, 0x4A), 'catch test only')
    check('kind 0x3C, status 0x13A: original test', site2(GIGAMAC, 0x13A), 'original test')
    check('kind 0x29, Wait: original test', site2(LITTLEMAC, 0), 'original test')


def line_system(vm):
    """the per-frame hook that calls gigamac_update: a function registered with callFunc3 (sys_line_system_init's
    callFunc3(func_74): the game calls it every frame) that calls the function holding BattleObject(0x26)"""
    upd = set()
    for sc in vm.m.scripts:
        cs = sc.cmds
        if any(cs[j].command == 0x2D and cs[j].parameters[1] == 0x21 and cs[j - 1].command in (0xA, 0xD)
               and cs[j - 1].parameters[0] == 0x26 for j in range(1, len(cs))):
            upd.add(sc.bounds[0])
    for sc in vm.m.scripts:
        cs = sc.cmds
        for j in range(1, len(cs)):
            if cs[j].command == 0x31 and cs[j - 1].command in (0xA, 0xD) and cs[j - 1].parameters[0] in vm.at:
                f = vm.at[cs[j - 1].parameters[0]]
                if any(c.command in (0xA, 0xD) and c.parameters[0] in upd for c in f.cmds):
                    print('     the line-system hook calling it: func_%d' % vm.idx[id(f)])
                    return f
    raise RuntimeError('no callFunc3 hook calls a function with BattleObject(0x26)')


def msc_test(path):
    import rolloff_hold_test as rh
    print('== %s' % path)

    class G:
        def __init__(self, charge=0.0):
            self.calls = []
            self.charge = charge

        def sys(self, sid, a):
            if sid == 0x24:
                self.calls.append(('DamageModule', tuple(a[:1]) + tuple(
                    round(rh.i2f(v), 3) if a[0] == 0xA and i == 1 else v for i, v in enumerate(a) if i)))
            elif sid == 0x21:
                self.calls.append(('BattleObject', tuple(a)))
            elif sid == 0x17 and len(a) == 2 and a[0] == 0 and a[1] == 0x25:
                return rh.f2i(self.charge)
            return 0

    want = [('DamageModule', (0xB, 0, 0)), ('DamageModule', (0x11, 0)), ('DamageModule', (0xA, 1.0)),
            ('BattleObject', (0x26,))]
    for status, charge, exp in ((0x0, 0.0, want), (0x46, 0.0, want), (0x2C, 0.0, want), (0x2C, 12.0, want[3:]),
                                (0x0, 12.0, want)):
        vm = rh.VM(path)
        vm.game = g = G(charge)
        vm.g[4] = status                                # global4: the status kind
        vm.call(line_system(vm))
        got = [c for c in g.calls if c[0] == 'BattleObject' or c[1][0] in (0xA, 0xB, 0x11)]
        check('per-frame hook, status 0x%X, smash-charge armor %g: %s' % (status, charge, ' '.join(
            '%s%s' % c for c in exp)), got, exp)


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    native(sys.argv[1])
    if len(sys.argv) == 3:
        msc_test(sys.argv[2])
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
