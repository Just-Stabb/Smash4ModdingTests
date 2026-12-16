#!/usr/bin/env python3
"""Test tools/diag_yuya_reset_cave.py: each hook run in unicorn on the diagnostic executable and on the one it was
built on, from the hook to the word after it: every register as the original leaves it (gx2's fast path may change
only r11 / r12 / cr0, dead there), OSReport called with the line's format and values only when wanted (a bad offset;
banks 0x34A / 0x327 / not registered; a 0x34A kill), the return addresses up the back chain (stopping at a null or
misaligned frame), the per-tag caps and MAX_LINES.

  python3 tools/diag_yuya_reset_test.py DIAG.rpx BASE.rpx
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diag_yuya_reset_cave as D  # noqa: E402
from diag_crumbs_test import M, setup, check, FPRS  # noqa: E402
import diag_crumbs_test as T  # noqa: E402
from diag_stomp_test import run  # noqa: E402
from kind_expand_test import STACK  # noqa: E402
import unicorn.ppc_const as PC  # noqa: E402

GXDEAD = ('r11', 'r12', 'cr0')
SP = STACK + 0xF0000            # setup()'s r1
PRE, PRE_END = 0x04BAE200, 0x04BAEE00   # zeros in the release text (diag_stomp_cave's old space past sound_alias's)


def main():
    diag, base = sys.argv[1], sys.argv[2]
    E1, E0 = M(diag, False), M(base, False)
    F = E0.alloc(0x4000, b'\0')
    assert E1.alloc(0x4000, b'\0') == F
    for e in (E0, E1):
        e.pre = PRE                 # preludes: in `b` reach of every hook (heap memory is not)
        assert all(e.w(x) == 0 for x in range(PRE, PRE_END, 4)), 'the prelude space is in use'
    labels = D.build(E0.w)[1]
    hook = {t: at for t, at, _w, _b in D.HOOKS}
    fmts = {t: D.fmt_bytes(t)[:-1].decode() for t, _a, _w, _b in D.HOOKS}

    def case(tag, regs, mem, dead=()):
        res = []
        for e in (E0, E1):
            e.calls = []
            setup(e, regs, mem)
            run(e, hook[tag], hook[tag] + 4)
            res.append(e.state())
        for st in res:
            st['fpscr'] &= ~0x1F000
            for r in dead:
                st.pop(r, None)
            if 'cr' in dead or 'cr0' in dead:
                st['cr'] &= 0x0FFFFFFF
        s0, s1 = res
        return {r: (hex(s0[r]), hex(s1[r])) for r in s0 if s0[r] != s1[r]}, E1.calls

    def fake_report(e):
        e.calls.append((e.cstr(e.r(3)),) + tuple(e.r(i) for i in range(4, 11)))
        for i in [0] + list(range(3, 13)):
            e.mu.reg_write(T.REGS[i], 0xBAD00000 + i)
        for i in range(14):
            e.mu.reg_write(FPRS[i], 0x7FF8DEAD00000000 + i)
        e.mu.reg_write(PC.UC_PPC_REG_CTR, 0xBADC7)
        e.mu.reg_write(PC.UC_PPC_REG_CR, 0x12345678)
    E1.stub(E1.imports['OSReport'], lambda e: fake_report(e))

    def zero():
        for e in (E0, E1):
            for lb in ('lines', 'gxn', 'rsn'):
                e.setw(labels[lb], 0)
    zero()

    # a stack: r1 -> C1 -> C2 -> C3 -> 0, return addresses at +4
    C1, C2, C3 = SP + 0x100, SP + 0x200, SP + 0x300
    stack = {SP: C1, C1: C2, C1 + 4: 0x02AAAA10, C2: C3, C2 + 4: 0x02BBBB20, C3: 0, C3 + 4: 0x02CCCC30}

    # gx2: r3 the GX2RBuffer (r11 / r12 / cr0 dead before the `bl GX2RSetAttributeBuffer`: the fast check's, every
    # other register as the original leaves it) (+4 element size, +8 count), r5 stride, r6 offset, r23 stream
    buf = F + 0x100
    mem = dict(stack)
    mem.update({buf + 4: 0x30, buf + 8: 0x10})               # 0x300 bytes
    for off, bad in ((0, False), (0x2D0, False), (0x300, True), (0xFFFFFF00, True)):
        diff, calls = case('gx2', {3: buf, 5: 0x30, 6: off, 23: 1}, mem, dead=GXDEAD)
        want = [(fmts['gx2'], off, 0x300, buf, 0x10030, 0x02AAAA10, 0x02BBBB20, 0x02CCCC30)] if bad else []
        check('gx2 offset 0x%X of 0x300: %s' % (off, 'a line (off, size, buf, is, ra0-ra2)' if bad
                                                 else 'no line'),
              (diff, [c[:8] for c in calls]), ({}, want))
    mem2 = dict(mem)
    mem2[C2] = C3 + 2                                        # a misaligned frame: ra2 0
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem2, dead=GXDEAD)
    check('gx2 a misaligned frame: the chain stops (ra2 0)', (diff, [c[:8] for c in calls]),
          ({}, [(fmts['gx2'], 0x400, 0x300, buf, 0x30, 0x02AAAA10, 0x02BBBB20, 0)]))
    for e in (E0, E1):
        e.setw(labels['gxn'], D.GX2_MAX)
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem, dead=GXDEAD)
    check('gx2 at GX2_MAX lines: no more', (diff, calls), ({}, []))
    zero()

    # req: r29 id, r3 slot (the replayed cmplwi sets cr0), r28 the manager; in 0x032F00A0's frame
    for idx, slot, want in ((0x34A002D, 0x40, True), (0x3270010, 0x7F, True), (0x3030004, 0x7F, True),
                            (0x3030004, 0x20, False), (0x1000026, 0x2, False)):
        diff, calls = case('req', {3: slot, 29: idx, 28: F}, stack)
        exp = [(fmts['req'], idx, slot, 0x02AAAA10, 0x02BBBB20, 0x02CCCC30, 0)] if want else []
        check('req 0x%X slot 0x%X: registers kept, %s' % (idx, slot, 'a line' if want else 'no line'),
              (diff, [c[:7] for c in calls]), ({}, exp))

    # made: r29 id, r3 handle (replayed: lmw r20, 0x18(r1))
    for idx, want in ((0x34A002D, True), (0x3270003, True), (0x3030004, False)):
        diff, calls = case('made', {29: idx, 3: 0x1234}, {})
        check('made 0x%X: registers kept (r20 - r31 from the replayed lmw), %s' % (idx, 'a line' if want else 'no line'),
              (diff, [c[:3] for c in calls]), ({}, [(fmts['made'], idx, 0x1234)] if want else []))

    # kill (entry, replayed stwu r1, -0x30(r1)): r4 id, r5 mask, r6-r8; LR the caller
    for idx, want in ((0x34A002D, True), (0x3270002, False)):
        diff, calls = case('kill', {4: idx, 5: 0xFFFFFFFF, 6: 6, 7: 7, 8: 8, 'lr': 0x02DDDD40}, stack)
        exp = [(fmts['kill'], idx, 0xFFFFFFFF, 6, 7, 8, 0x02DDDD40, 0x02AAAA10)] if want else []
        check('kill 0x%X: registers kept (r1 from the replayed stwu), %s' % (idx, 'a line' if want else 'no line'),
              (diff, [c[:8] for c in calls]), ({}, exp))

    # rst (entry, replayed stwu r1, -0x28(r1)): r3 this, r4; capped at RST_MAX
    diff, calls = case('rst', {3: 0x10AB0000, 4: 3, 'lr': 0x02FBEEE0}, stack)
    check('rst: registers kept, a line (this, r4, LR, then the chain)', (diff, [c[:6] for c in calls]),
          ({}, [(fmts['rst'], 0x10AB0000, 3, 0x02FBEEE0, 0x02AAAA10, 0x02BBBB20)]))
    for e in (E0, E1):
        e.setw(labels['rsn'], D.RST_MAX)
    diff, calls = case('rst', {3: 0x10AB0000, 4: 3, 'lr': 0x02FBEEE0}, stack)
    check('rst at RST_MAX lines: no more', (diff, calls), ({}, []))
    zero()
    for e in (E0, E1):
        e.setw(labels['lines'], D.MAX_LINES)
    diff, calls = case('made', {29: 0x34A002A, 3: 0}, {})
    check('at MAX_LINES lines: no more', (diff, calls), ({}, []))
    check('formats', [fmts[t] for t in ('gx2', 'req', 'made', 'kill', 'rst')],
          ['S4YR gx2 off=%X size=%X buf=%X is=%X ra0=%X ra1=%X ra2=%X\n',
           'S4YR req id=%X slot=%X ra0=%X ra1=%X ra2=%X ra3=%X\n', 'S4YR made id=%X h=%X\n',
           'S4YR kill id=%X mask=%X r6=%X r7=%X r8=%X ra0=%X ra1=%X\n',
           'S4YR rst this=%X r4=%X ra0=%X ra1=%X ra2=%X\n'])
    print('%d failed' % T.fails)
    sys.exit(1 if T.fails else 0)


if __name__ == '__main__':
    main()
