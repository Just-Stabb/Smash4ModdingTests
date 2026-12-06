#!/usr/bin/env python3
"""GigaMac v7's ground speed cap cave (tools/gigamac_ground_cap_cave.py) in unicorn: the game's own cap function
0x0275FF54(accessor, energy) run on fake objects in the patched executable and in the one before it.

  python3 tools/gigamac_ground_cap_test.py PATCHED.rpx [BEFORE.rpx]

The accessor: +0x20 StatusModule (its vtable the fighters' 0x1012D42C, or a copy of it at another address for a
non-fighter; vt +0x174 -> a flags object whose +8 & 0x20000 skips the clamp, vt +0xDC -> the situation: both stubbed),
+0x28 WorkModule (+0x18 the kind; vt +0x44 get_float stubbed with the common params 0x2000289 17, 0x200028A 100,
0x200028B 10, 0x200028C 100). The energy: +0 X, +4 Y.
Checked, at X 10 / 17 / 30 / 60 and -30: on the ground, kind 0x49 keeps its speed (patched) and is held to 17 (before);
kinds 0x29 (Little Mac), 0x3C (Little Mac's Final Smash Giga Mac), 0x01 (Kirby) and 0x48 are held to 17 in both; a
non-fighter with 0x18 = 0x49 is held to 17; in the air kind 0x49 is still held to 100 (X) / 10 up (Y); the status
flag still skips the clamp for everyone; the hook's words, the cave's region and no relocation on the hooked words.
Exit 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from unicorn.ppc_const import UC_PPC_REG_4, UC_PPC_REG_FPR1, UC_PPC_REG_MSR  # noqa: E402
from kind_expand_test import Emu, BLR, stale_relocs  # noqa: E402
import gigamac_ground_cap_cave as G  # noqa: E402

FAILS = []
CAP_END = 0x027601C0             # the cap function's end (its blr at 0x027601BC)
PARAMS = {0x2000289: 17.0, 0x200028A: 100.0, 0x200028B: 10.0, 0x200028C: 100.0}


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def dbl(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def f32(b):
    return struct.unpack('>f', b)[0]


class Cap:
    def __init__(self, rpx):
        self.e = e = Emu(rpx)
        e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)       # FP on
        for at in range(G.CAP_FN, CAP_END, 4):           # paired-single saves / loads (unicorn can't run them): nops
            if e.w(at) >> 26 in (4, 56, 57, 60, 61):
                e.setw(at, 0x60000000)
        self.sit, self.skipflag = 0, 0
        self.flags = e.alloc(0x20, b'\0')
        vt = G.FIGHTER_SM_VT
        e.stub(e.w(vt + 0x174), self._flags)
        e.stub(e.w(vt + 0xDC), lambda _e: self.sit)
        self.vt_other = e.alloc(0x200, b'\0')                                         # a non-fighter's: same entries
        e.mu.mem_write(self.vt_other, bytes(e.mu.mem_read(vt, 0x200)))
        self.wm_vt = e.alloc(0x100, b'\0')
        getf = e.alloc(0x10, b'\0')
        e.mu.mem_write(getf, struct.pack('>I', BLR))
        e.setw(self.wm_vt + 0x44, getf)
        e.stub(getf, self._getf)

    def _flags(self, _e):
        self.e.setw(self.flags + 8, 0x20000 if self.skipflag else 0)
        return self.flags

    def _getf(self, e):
        e.mu.reg_write(UC_PPC_REG_FPR1, dbl(PARAMS.get(e.mu.reg_read(UC_PPC_REG_4), 0.0)))

    def run(self, kind, x, y=0.0, sit=0, fighter=True, skipflag=0):
        e = self.e
        self.sit, self.skipflag = sit, skipflag
        acc, sm, wm, en = (e.alloc(0x100, b'\0') for _ in range(4))
        e.setw(acc + 0x20, sm)
        e.setw(acc + 0x28, wm)
        e.setw(sm, G.FIGHTER_SM_VT if fighter else self.vt_other)
        e.setw(wm, self.wm_vt)
        e.setw(wm + 0x18, kind)
        e.mu.mem_write(en, struct.pack('>ff', x, y))
        e.call(G.CAP_FN, acc, en)
        b = bytes(e.mu.mem_read(en, 8))
        return f32(b[:4]), f32(b[4:])


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    new = sys.argv[1]
    old = sys.argv[2] if len(sys.argv) == 3 else None
    import kind_expand as K
    img = K.Image(new)
    check('the cave is in (magic at 0x%08X)' % G.CAVE, G.patched(img.w))
    check('the hook: a far jump to the cave at 0x%08X' % G.HOOK,
          [img.w(G.HOOK + 4 * i) for i in range(4)] == [G.one(t, G.HOOK) for t in (
              'lis r12, 0x%X' % G.ha(G.CODE_AT), 'addi r12, r12, %d' % G.slo(G.CODE_AT), 'mtctr r12', 'bctr')])
    st = stale_relocs(img, [G.HOOK + 4 * i for i in range(4)] + [G.CAVE + 4 * i for i in range(0x20)])
    check('no relocation rewrites the hooked words or the cave', not st, str(st))

    speeds = (10.0, 17.0, 30.0, 60.0, -30.0)
    for path, label, patched in ((new, 'patched', True), (old, 'before', False)):
        if path is None:
            continue
        c = Cap(path)
        print('== %s (%s)' % (os.path.basename(path), label))
        for kind, name in ((0x49, 'Giga Mac'), (0x29, 'Little Mac'), (0x3C, 'Little Mac\'s Final Smash Giga Mac'),
                           (0x01, 'Kirby'), (0x48, 'Cementoss')):
            got = [c.run(kind, x)[0] for x in speeds]
            if kind == 0x49 and patched:
                want = list(speeds)
            else:
                want = [max(-17.0, min(17.0, x)) for x in speeds]
            check('%s: ground, kind 0x%X (%s): X %s -> %s' % (label, kind, name, '/'.join('%g' % x for x in speeds),
                                                            '/'.join('%g' % v for v in got)),
                  all(abs(a - b) < 1e-4 for a, b in zip(got, want)))
        got = [c.run(0x49, x, fighter=False)[0] for x in speeds]
        check('%s: ground, not a fighter (StatusModule vtable not 0x1012D42C) with 0x18 = 0x49: held to 17' % label,
              all(abs(a - max(-17.0, min(17.0, x))) < 1e-4 for a, x in zip(got, speeds)),
              '/'.join('%g' % v for v in got))
        for kind in (0x49, 0x29):
            got = [c.run(kind, x, 15.0, sit=2) for x in (60.0, 150.0, -150.0)]
            check('%s: air, kind 0x%X: X held to 100, Y to 10 up (the air caps untouched): %s' % (
                label, kind, ', '.join('(%g, %g)' % v for v in got)),
                [tuple(round(v, 3) for v in p) for p in got] == [(60.0, 10.0), (100.0, 10.0), (-100.0, 10.0)])
        got = [c.run(k, 60.0, skipflag=1)[0] for k in (0x49, 0x29)]
        check('%s: the status flag (+8 & 0x20000) still skips the clamp for everyone' % label, got == [60.0, 60.0],
              str(got))
        got = c.run(0x49, 30.0, sit=1)[0]
        check('%s: another situation (1): untouched, as the game' % label, got == 30.0, str(got))

    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
