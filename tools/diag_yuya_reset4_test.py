#!/usr/bin/env python3
"""Test tools/diag_yuya_reset4_cave.py: each hook run in unicorn on the diagnostic executable and on the one it was
built on, from the hook to the word after it: every register as the original leaves it (gx2's fast path may change
only r11 / r12 / cr0, dead there), OSReport called with the line's format and values only when wanted, the return
addresses up the back chain, the arming (rst / rsv), the fighters' dump (yv / yw / yp through a WorkModule's get_float,
vtable +0x44; not-live and null entries skipped), the per-tag caps (before and after the first reset) and MAX_LINES; diag 3's heartbeat (hbo / hba / hbc: the frame
count, the windows a reset and a Stand flash request open, the sparse lines between them, the late fighters' dump and
its countdown, HB_MAX), gx2's second cap after a reset, req's / made's last id / handle; diag 4's fra (the frame
function's start and skip flag) and drw (each part drawn: its window from a reset / a flash request, counted down at hba,
its two caps).

  python3 tools/diag_yuya_reset4_test.py DIAG.rpx BASE.rpx
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diag_yuya_reset4_cave as D  # noqa: E402
from diag_crumbs_test import M, setup, check, FPRS  # noqa: E402
import diag_crumbs_test as T  # noqa: E402
from kind_expand_test import STACK  # noqa: E402
import unicorn.ppc_const as PC  # noqa: E402
from unicorn import UC_HOOK_CODE  # noqa: E402

GXDEAD = ('r11', 'r12', 'cr0')
SP = STACK + 0xF0000            # setup()'s r1
PRE, PRE_END = 0x04BAE200, 0x04BAEE00   # zeros in the release text (diag_stomp_cave's old space past sound_alias's)


def f2w(x):
    return struct.unpack('>I', struct.pack('>f', x))[0]


def run(e, at, stop):
    """diag_stomp_test.run's prelude (XER's carry through r12), with room for the fighters' dump"""
    pre = e.pre
    e.pre += 20
    assert e.pre <= PRE_END
    e.mu.mem_write(pre, struct.pack('>5I', 0x3980FFFF, 0x318C0001, 0x3D805A5A, 0x618C000C,
                                    (18 << 26) | ((at - (pre + 16)) & 0x3FFFFFC)))
    h = e.mu.hook_add(UC_HOOK_CODE, lambda mu, a, size, ud: mu.emu_stop(), None, stop, stop)
    try:
        e.mu.emu_start(pre, stop, count=60000)
    finally:
        e.mu.hook_del(h)
    pc = e.mu.reg_read(PC.UC_PPC_REG_PC)
    assert pc == stop, 'stopped at 0x%08X, not 0x%08X' % (pc, stop)


def main():
    diag, base = sys.argv[1], sys.argv[2]
    E1, E0 = M(diag, False), M(base, False)
    F = E0.alloc(0x40000, b'\0')
    assert E1.alloc(0x40000, b'\0') == F
    for e in (E0, E1):
        e.pre = PRE                 # preludes: in `b` reach of every hook (heap memory is not)
        assert all(e.w(x) == 0 for x in range(PRE, PRE_END, 4)), 'the prelude space is in use'
    words, labels, _br, hooks = D.build(E0.w)
    hook = {t: at for t, at, _w, _b, _p in hooks}
    fmts = {t: D.fmt_bytes(t)[:-1].decode() for t in D.NAMES}
    table = E0.w(D.WMINFO)

    def case(tag, regs, mem, dead=(), fregs=None):
        res = []
        for e in (E0, E1):
            e.calls = []
            setup(e, regs, mem)
            for i, v in (fregs or {}).items():
                e.mu.reg_write(FPRS[i], struct.unpack('>Q', struct.pack('>d', v))[0])
            run(e, hook[tag], hook[tag] + 4)
            res.append(e.state())
        for st in res:
            st['fpscr'] &= ~0x1F000
            for r in dead:
                st.pop(r, None)
            if 'cr' in dead or 'cr0' in dead:
                st['cr'] &= 0x0FFFFFFF
        s0, s1 = res
        calls = [c[:6] if c[0] in (fmts['rst'], fmts['rsv']) else c for c in E1.calls]
        return {r: (hex(s0[r]), hex(s1[r])) for r in s0 if s0[r] != s1[r]}, calls

    def fake_report(e):
        e.calls.append((e.cstr(e.r(3)),) + tuple(e.r(i) for i in range(4, 11)))
        for i in [0] + list(range(3, 13)):
            e.mu.reg_write(T.REGS[i], 0xBAD00000 + i)
        for i in range(14):
            e.mu.reg_write(FPRS[i], 0x7FF8DEAD00000000 + i)
        e.mu.reg_write(PC.UC_PPC_REG_CTR, 0xBADC7)
        e.mu.reg_write(PC.UC_PPC_REG_CR, 0x12345678)
    E1.stub(E1.imports['OSReport'], lambda e: fake_report(e))

    # the fighters: [0x1035184C] -> holder -> table {+0 entries, +8 count}; entry s: +0x1E live, +0xC accessor,
    # accessor +0x28 its WorkModule (vtable +0x44 get_float: a stub, value (id - 0x0F000000) + 1000 s + 0.5)
    GETF = F + 0x100
    holder, tab, ents = F + 0x200, F + 0x240, F + 0x1000
    wm_of = {}

    def getf(e):
        wm, idv = e.r(3), e.r(4)
        e.getf_calls.append((wm, idv))
        v = (idv - 0x0F000000) + 1000.0 * wm_of.get(wm, 99) + 0.5
        e.mu.reg_write(FPRS[1], struct.unpack('>Q', struct.pack('>d', v))[0])
        for i in [0] + list(range(3, 13)):
            e.mu.reg_write(T.REGS[i], 0xBAD10000 + i)
        e.mu.reg_write(PC.UC_PPC_REG_CTR, 0xBADC8)
    E1.stub(GETF, getf)
    E1.getf_calls = []

    def fighters(live):
        """mem for the fighter table: live {slot: kind of entry ('ok', 'notlive', 'noacc', 'nowm')}"""
        m = {D.FIGHTERS: holder, holder: tab, tab: ents, tab + 8: 4}
        vt = F + 0x300
        m[vt + 0x44] = GETF
        for s in range(4):
            ent = ents + D.ENTRY * s
            acc, wm = F + 0x400 + 0x100 * s, F + 0x480 + 0x100 * s
            st = live.get(s)
            m[ent + 0x1C] = (4 if st in ('ok', 'noacc', 'nowm') else 2 if st == 'notlive' else 0) << 8   # byte +0x1E
            m[ent + 0xC] = 0 if st == 'noacc' else acc
            m[acc + 0x28] = 0 if st == 'nowm' else wm
            m[wm] = vt
            wm_of[wm] = s
        return m

    def zero():
        for e in (E0, E1):
            for lb in ('armed', 'lines', 'gxn', 'rsn', 'rvn', 'motu', 'mota', 'sndu', 'snda', 'frn', 'yvn', 'kln', 'fsn', 'cln',
                       'gxa', 'hbw', 'hbf', 'hbn', 'ddl', 'ddue', 'lreq', 'lmade', 'efw', 'dwf', 'dwn', 'dwq', 'dwm'):
                e.setw(labels[lb], 0)
    zero()

    # a stack: r1 -> C1 -> ... -> C10 -> 0, return addresses at +4
    Cs = [SP + 0x100 * (k + 1) for k in range(10)]
    stack = {SP: Cs[0]}
    for k, c in enumerate(Cs):
        stack[c] = Cs[k + 1] if k + 1 < len(Cs) else 0
        stack[c + 4] = 0x02A00000 + 0x10 * k
    RA = [0x02A00000 + 0x10 * k for k in range(10)]

    # gx2
    buf = F + 0x2000
    mem = dict(stack)
    mem.update({buf + 4: 0x30, buf + 8: 0x10})               # 0x300 bytes
    for off, bad in ((0, False), (0x2D0, False), (0x300, True), (0xFFFFFF00, True)):
        diff, calls = case('gx2', {3: buf, 5: 0x30, 6: off, 23: 1}, mem, dead=GXDEAD)
        want = [(fmts['gx2'], off, 0x300, buf, 0x10030) + tuple(RA[:3]), (fmts['gxc'],) + tuple(RA[3:10])] if bad \
            else []
        check('gx2 offset 0x%X of 0x300: %s' % (off, 'the gx2 line and the deep chain (gxc: ra3 - ra9)' if bad
                                                 else 'no line'), (diff, calls), ({}, want))
    for e in (E0, E1):
        e.setw(labels['gxn'], D.GX2_DEEP)
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem, dead=GXDEAD)
    check('gx2 past GX2_DEEP lines: the gx2 line only', (diff, calls),
          ({}, [(fmts['gx2'], 0x400, 0x300, buf, 0x30) + tuple(RA[:3])]))
    mem2 = dict(mem)
    mem2[Cs[1]] = Cs[2] + 2                                   # a misaligned frame: ra2 0
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem2, dead=GXDEAD)
    check('gx2 a misaligned frame: the chain stops (ra2 0)', (diff, calls),
          ({}, [(fmts['gx2'], 0x400, 0x300, buf, 0x30, RA[0], RA[1], 0)]))
    for e in (E0, E1):
        e.setw(labels['gxn'], D.GX2_MAX)
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem, dead=GXDEAD)
    check('gx2 at GX2_MAX lines: no more', (diff, calls), ({}, []))
    for e in (E0, E1):                                        # after a reset: GX2_A, its own GX2_DEEP
        e.setw(labels['armed'], 1)
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem, dead=GXDEAD)
    check('gx2 after a reset, gxn full: a line and its deep chain again (gxa)', (diff, calls, E1.w(labels['gxa'])),
          ({}, [(fmts['gx2'], 0x400, 0x300, buf, 0x30) + tuple(RA[:3]), (fmts['gxc'],) + tuple(RA[3:10])], 1))
    for e in (E0, E1):
        e.setw(labels['gxa'], D.GX2_DEEP)
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem, dead=GXDEAD)
    check('gx2 after a reset past GX2_DEEP: the gx2 line only', (diff, [c[0] for c in calls]), ({}, [fmts['gx2']]))
    for e in (E0, E1):
        e.setw(labels['gxa'], D.GX2_A)
    diff, calls = case('gx2', {3: buf, 5: 0x30, 6: 0x400, 23: 0}, mem, dead=GXDEAD)
    check('gx2 at GX2_A lines: no more', (diff, calls), ({}, []))
    zero()

    # req / made / kill: as the first build
    for idx, slot, want in ((0x34A002F, 0x40, True), (0x3270010, 0x7F, True), (0x3030004, 0x7F, True),
                            (0x3030004, 0x20, False)):
        diff, calls = case('req', {3: slot, 29: idx, 28: F}, stack)
        exp = [(fmts['req'], idx, slot) + tuple(RA[:4])] if want else []
        check('req 0x%X slot 0x%X: registers kept, %s' % (idx, slot, 'a line' if want else 'no line'),
              (diff, [c[:7] for c in calls]), ({}, exp))
        check('req 0x%X: lreq %s, no window' % (idx, 'kept' if want else 'as it was'),
              (E1.w(labels['lreq']), E1.w(labels['hbw']), E1.w(labels['ddl'])), (idx if want else 0x3030004, 0, 0))
    for idx in (0x34A002A, 0x34A002B):
        zero()
        diff, calls = case('req', {3: 0x40, 29: idx, 28: F}, stack)
        check('req 0x%X (the Stand flash): its line, lreq, the window opened (HB_WIN), the dump due next frame, EFR_N '
              'efr lines' % idx,
              (diff, [c[:3] for c in calls], E1.w(labels['lreq']), E1.w(labels['hbw']), E1.w(labels['ddl']),
               E1.w(labels['efw'])), ({}, [(fmts['req'], idx, 0x40)], idx, D.HB_WIN, 1, D.EFR_N))
        check('req 0x%X: drw for DRW_FL frames, mode 2 (a flash)' % idx, (E1.w(labels['dwf']), E1.w(labels['dwm'])),
              (D.DRW_FL, 2))
    zero()
    for e in (E0, E1):
        e.setw(labels['dwf'], 6)
        e.setw(labels['dwm'], 1)
    case('req', {3: 0x40, 29: 0x34A002A, 28: F}, stack)
    check('req 0x34A002A in a reset\'s drw window: the window kept (mode 1, its frames)',
          (E1.w(labels['dwf']), E1.w(labels['dwm'])), (6, 1))
    zero()
    diff, calls = case('req', {3: 0x40, 29: 0x34A012A, 28: F}, stack)
    check('req 0x34A012A: no window', (E1.w(labels['hbw']), E1.w(labels['ddl'])), (0, 0))
    zero()
    for idx, want in ((0x34A002F, True), (0x3030004, False)):
        diff, calls = case('made', {29: idx, 3: 0x1234}, {})
        check('made 0x%X: %s' % (idx, 'a line' if want else 'no line'), (diff, [c[:3] for c in calls]),
              ({}, [(fmts['made'], idx, 0x1234)] if want else []))
        check('made 0x%X: lmade %s' % (idx, 'kept' if want else 'as it was'), E1.w(labels['lmade']),
              0x1234)
    for idx, want in ((0x34A002F, True), (0x3270002, False)):
        diff, calls = case('kill', {4: idx, 5: 0xFFFFFFFF, 6: 6, 7: 7, 8: 8, 'lr': 0x02DDDD40}, stack)
        exp = [(fmts['kill'], idx, 0xFFFFFFFF, 6, 7, 8, 0x02DDDD40, RA[0])] if want else []
        check('kill 0x%X: %s' % (idx, 'a line' if want else 'no line'), (diff, [c[:8] for c in calls]), ({}, exp))

    # mot / snd / free before the first reset
    tmod, omod = F + 0x3000, F + 0x3100                       # a 0x1AB MotionModule, another weapon's
    tacc, tst, tsm = F + 0x3200, F + 0x3300, F + 0x3400
    mm = dict(stack)
    mm.update({tmod + 0x1C: table, tmod + 0x38: 0x3D, tmod + 4: tacc, tacc + 0x20: tst, tst + 0x4C: 0x12,
               tacc + 0xA4: tsm, omod + 0x1C: table + 8, omod + 0x38: 5, omod + 4: tacc})
    diff, calls = case('mot', {3: tmod, 4: 0x24, 'lr': 0x02EEEE10}, mm)
    check('mot Highway Star\'s module: a line (motion, the one before, status, SoundModule, LR, chain)',
          (diff, calls), ({}, [(fmts['mot'], 0x24, 0x3D, 0x12, tsm, 0x02EEEE10, RA[0], RA[1])]))
    diff, calls = case('mot', {3: omod, 4: 0x24, 'lr': 0x02EEEE10}, mm)
    check('mot another table: no line', (diff, calls), ({}, []))
    mm2 = dict(mm)
    mm2[tacc + 0x20] = 0
    diff, calls = case('mot', {3: tmod, 4: 0x3D, 'lr': 0x02EEEE10}, mm2)
    check('mot no StatusModule: status -1', (diff, calls),
          ({}, [(fmts['mot'], 0x3D, 0x3D, 0xFFFFFFFF, tsm, 0x02EEEE10, RA[0], RA[1])]))
    for e in (E0, E1):
        e.setw(labels['motu'], D.MOT_U)
    diff, calls = case('mot', {3: tmod, 4: 0x24, 'lr': 0x02EEEE10}, mm)
    check('mot at MOT_U lines before a reset: no more', (diff, calls), ({}, []))

    req = F + 0x3500
    for idv, want in ((0x4A4005A, True), (0x4A50060, True), (0x4A30001, False), (0x3030004, False)):
        ms = dict(stack)
        ms[req] = idv
        diff, calls = case('snd', {3: tsm, 4: req, 'lr': 0x02C722B0}, ms)
        exp = [(fmts['snd'], idv, tsm, 0x02C722B0, RA[0], RA[1], RA[2], 0)] if want else []
        check('snd 0x%X before a reset: %s' % (idv, 'a line (armed 0)' if want else 'no line'), (diff, calls),
              ({}, exp))
    diff, calls = case('snd', {3: tsm, 4: 0, 'lr': 0x02C722B0}, stack)
    check('snd a null request: no line', (diff, calls), ({}, []))
    for e in (E0, E1):
        e.setw(labels['sndu'], D.SND_U)
    ms = dict(stack)
    ms[req] = 0x4A4005A
    diff, calls = case('snd', {3: tsm, 4: req, 'lr': 0x02C722B0}, ms)
    check('snd at SND_U lines before a reset: no more', (diff, calls), ({}, []))

    node = F + 0x3600
    mf = dict(stack)
    mf.update({SP + 8: 0x29B, node: 0})
    diff, calls = case('free', {29: F + 0x3700, 30: node, 31: F + 0x3800}, mf)
    check('free before a reset: no line', (diff, calls), ({}, []))

    # rst: arms, its line, then the fighters
    fm = dict(stack)
    fm.update(fighters({0: 'ok', 1: 'notlive', 2: 'ok', 3: 'noacc'}))
    E1.getf_calls = []
    diff, calls = case('rst', {3: 0x10AB0000, 4: 3, 'lr': 0x02FBEEE0}, fm)
    dump = []
    for s in (0, 2):
        acc = F + 0x400 + 0x100 * s

        def v(i):
            return f2w((i - 0x0F000000) + 1000.0 * s + 0.5)
        dump += [(fmts['yv'], s, v(0x0F0000BD + 8 * s), v(D.VARS), v(D.VARS + 1), v(D.VARS + 2), v(D.VARS + 6),
                  v(D.VARS + 7)),
                 (fmts['yw'], s, v(D.VARS + 3), v(D.VARS + 4), v(D.VARS + 5), v(D.VAR_HUD), v(D.VAR_HUD + 1),
                  v(D.VAR_HUD + 3)),
                 (fmts['yp'], s, v(0x0F0000BA + 8 * s), v(0x0F000020 + 4 * s), v(0x0F000021 + 4 * s),
                  v(0x0F000022 + 4 * s), v(0x0F000023 + 4 * s), acc)]
    check('rst: registers kept, its line, then yv / yw / yp for the live entries 0 and 2 (1 not live, 3 no accessor)',
          (diff, calls), ({}, [(fmts['rst'], 0x10AB0000, 3, 0x02FBEEE0, RA[0], RA[1])] + dump))
    check('rst: the window opened (HB_WIN), the late dump HB_DUMP frames on, EFR_N efr lines',
          (E1.w(labels['hbw']), E1.w(labels['ddl']), E1.w(labels['efw'])), (D.HB_WIN, D.HB_DUMP, D.EFR_N))
    check('rst: drw for DRW_R frames, mode 1 (a reset)', (E1.w(labels['dwf']), E1.w(labels['dwm'])), (D.DRW_R, 1))
    check('rst: armed 1, every get_float on the entry\'s own WorkModule', (E1.w(labels['armed']),
          sorted(set(w for w, _i in E1.getf_calls))), (1, [F + 0x480, F + 0x680]))
    fm2 = dict(stack)
    fm2.update(fighters({0: 'nowm'}))
    fm2[tab + 8] = 1
    diff, calls = case('rsv', {3: 0x10CD0000, 4: 7, 'lr': 0x02FF6000}, fm2)
    check('rsv: registers kept (mflr r0 replayed), its line, no dump for an entry without a WorkModule, armed 2',
          (diff, calls, E1.w(labels['armed'])),
          ({}, [(fmts['rsv'], 0x10CD0000, 7, 0x02FF6000, RA[0], RA[1])], 2))
    fm3 = dict(stack)
    fm3[D.FIGHTERS] = 0
    diff, calls = case('rsv', {3: 0x10CD0000, 4: 7, 'lr': 0x02FF6000}, fm3)
    check('rsv no fighter table: its line only', (diff, calls),
          ({}, [(fmts['rsv'], 0x10CD0000, 7, 0x02FF6000, RA[0], RA[1])]))
    for e in (E0, E1):
        e.setw(labels['yvn'], D.DUMP_MAX)
    diff, calls = case('rst', {3: 0x10AB0000, 4: 3, 'lr': 0x02FBEEE0}, fm)
    check('rst past DUMP_MAX dumps: its line only', (diff, calls),
          ({}, [(fmts['rst'], 0x10AB0000, 3, 0x02FBEEE0, RA[0], RA[1])]))
    for e in (E0, E1):
        e.setw(labels['rsn'], D.RST_MAX)
    diff, calls = case('rst', {3: 0x10AB0000, 4: 3, 'lr': 0x02FBEEE0}, fm)
    check('rst at RST_MAX lines: no more', (diff, calls), ({}, []))

    # after a reset: mot / snd use the armed caps, free logs
    diff, calls = case('mot', {3: tmod, 4: 0x3D, 'lr': 0x02EEEE10}, mm)
    check('mot after a reset: a line again (MOT_A)', (diff, [c[:2] for c in calls]), ({}, [(fmts['mot'], 0x3D)]))
    ms = dict(stack)
    ms[req] = 0x4A40054
    diff, calls = case('snd', {3: tsm, 4: req, 'lr': 0x02C7242C}, ms)
    check('snd after a reset: a line, armed 5 (every rst / rsv counts, capped or not)', (diff, calls),
          ({}, [(fmts['snd'], 0x4A40054, tsm, 0x02C7242C, RA[0], RA[1], RA[2], 5)]))
    for e in (E0, E1):
        e.setw(labels['snda'], D.SND_A)
    diff, calls = case('snd', {3: tsm, 4: req, 'lr': 0x02C7242C}, ms)
    check('snd at SND_A lines: no more', (diff, calls), ({}, []))
    diff, calls = case('free', {29: F + 0x3700, 30: node, 31: F + 0x3800}, mf)
    check('free after a reset: a line (id at the frame\'s +8, holder, node, count, chain)', (diff, calls),
          ({}, [(fmts['free'], 0x29B, F + 0x3700, node, 0) + tuple(RA[:3])]))
    for e in (E0, E1):
        e.setw(labels['frn'], D.FREE_MAX)
    diff, calls = case('free', {29: F + 0x3700, 30: node, 31: F + 0x3800}, mf)
    check('free at FREE_MAX lines: no more', (diff, calls), ({}, []))
    # kal (entry, replayed mflr r0): this, armed, LR, the chain; capped at KAL_MAX
    diff, calls = case('kal', {3: 0x10EF0000, 'lr': 0x02FB34F0}, stack)
    check('kal: registers kept (mflr r0 replayed), a line (this, armed 5, LR, the chain)',
          (diff, [c[:7] for c in calls]), ({}, [(fmts['kal'], 0x10EF0000, 5, 0x02FB34F0, RA[0], RA[1], RA[2])]))
    for e in (E0, E1):
        e.setw(labels['kln'], D.KAL_MAX)
    diff, calls = case('kal', {3: 0x10EF0000, 'lr': 0x02FB34F0}, stack)
    check('kal at KAL_MAX lines: no more', (diff, calls), ({}, []))

    # col (entry, replayed mr r4, r3): the handle, r / g / b as float bits, LR, the chain; capped at COL_MAX
    fb = lambda v: struct.unpack('>I', struct.pack('>f', v))[0]
    diff, calls = case('col', {3: 0x2A000013, 'lr': 0x02C2CB48}, stack, fregs={1: 1.0, 2: 0.25, 3: 0.75})
    check('col: registers kept (mr r4, r3 replayed; f0 restored), a line (handle, r g b bits, LR, the chain)',
          (diff, [c[:7] for c in calls]),
          ({}, [(fmts['col'], 0x2A000013, fb(1.0), fb(0.25), fb(0.75), 0x02C2CB48, RA[0])]))
    for e in (E0, E1):
        e.setw(labels['cln'], D.COL_MAX)
    diff, calls = case('col', {3: 0x2A000013, 'lr': 0x02C2CB48}, stack, fregs={1: 1.0, 2: 0.25, 3: 0.75})
    check('col at COL_MAX lines: no more', (diff, calls), ({}, []))
    # fst (entry, replayed stwu r1, -0x60(r1)): r3 the fighter's StatusModule, r4 the new status; after a reset only
    fmod, facc = F + 0x3900, F + 0x3A00
    mfs = dict(stack)
    mfs.update({fmod + 0x4C: 0x14F, fmod + 0x9C: facc})
    diff, calls = case('fst', {3: fmod, 4: 0x0, 'lr': 0x02E88A10}, mfs)
    check('fst after a reset: a line (new, current, accessor, LR, the chain, armed)', (diff, calls),
          ({}, [(fmts['fst'], 0, 0x14F, facc, 0x02E88A10, RA[0], RA[1], 5)]))
    for e in (E0, E1):
        e.setw(labels['fsn'], D.FST_MAX)
    diff, calls = case('fst', {3: fmod, 4: 0x0, 'lr': 0x02E88A10}, mfs)
    check('fst at FST_MAX lines: no more', (diff, calls), ({}, []))
    zero()
    diff, calls = case('fst', {3: fmod, 4: 0x0, 'lr': 0x02E88A10}, mfs)
    check('fst before a reset: no line', (diff, calls), ({}, []))

    # the heartbeat: hbo (li r3, 8 replayed) counts the frames; a line every frame in a window, else every 0x200th
    def setl(**kw):
        for e in (E0, E1):
            for k, v in kw.items():
                e.setw(labels[k], v)

    def hb(tag, mem=stack):
        diff, calls = case(tag, {3: 0x77, 29: 0x1D, 'lr': 0x02FF4000}, mem)
        nf = {f: len(D.NAMES[t]) for t, f in fmts.items()}
        return diff, [c[:1 + nf[c[0]]] for c in calls]
    zero()
    setl(hbf=0x1FE, lreq=0x34A002A, lmade=0x11C, armed=1)
    check('hbo out of a window, frame 0x1FF: no line, the frame counted', hb('hbo') + (E1.w(labels['hbf']),),
          ({}, [], 0x1FF))
    check('hbo out of a window, frame 0x200: a sparse line (f, w 0, lreq, lmade, armed, dump 0)', hb('hbo'),
          ({}, [(fmts['hbo'], 0x200, 0, 0x34A002A, 0x11C, 1, 0)]))
    check('hba / hbc out of a window: no line', [hb('hba'), hb('hbc')], [({}, []), ({}, [])])
    setl(hbw=2)
    check('hbo in a window: a line every frame, w the frames left', [hb('hbo'), hb('hbo'), hb('hbo')],
          [({}, [(fmts['hbo'], 0x201, 1, 0x34A002A, 0x11C, 1, 0)]), ({}, [(fmts['hbo'], 0x202, 0, 0x34A002A, 0x11C, 1, 0)]),
           ({}, [])])
    setl(hbw=1)
    check('hba / hbc in a window: f', [hb('hba'), hb('hbc')],
          [({}, [(fmts['hba'], 0x203)]), ({}, [(fmts['hbc'], 0x203)])])
    setl(hbw=5, hbn=D.HB_MAX)
    check('hbo / hba / hbc at HB_MAX lines: no more', [hb('hbo'), hb('hba'), hb('hbc')], [({}, [])] * 3)
    # the late dump: ddl counts down in hbo; at 0 the line says dump 1 and the fighters' dump follows
    fm = dict(stack)
    fm.update(fighters({0: 'ok', 1: 'notlive', 2: 'ok', 3: 'noacc'}))
    zero()
    setl(hbf=0x10, ddl=2, armed=1)
    check('hbo ddl 2: counted down to 1, no line (sparse frame)', hb('hbo', fm) + (E1.w(labels['ddl']),),
          ({}, [], 1))
    setl(hbn=D.HB_MAX)
    d, c = hb('hbo', fm)
    check('hbo ddl 1: a line (dump 1, past HB_MAX too), then yv / yw / yp for the live entries; ddl / ddue 0',
          (d, c, E1.w(labels['ddl']), E1.w(labels['ddue'])),
          ({}, [(fmts['hbo'], 0x12, 0, 0, 0, 1, 1)] + dump, 0, 0))
    check('hbo after the dump: no line, no dump', hb('hbo', fm), ({}, []))
    setl(ddl=1, yvn=D.DUMP_MAX, hbn=0)
    check('hbo dump due past DUMP_MAX: its line only', hb('hbo', fm), ({}, [(fmts['hbo'], 0x14, 0, 0, 0, 1, 1)]))
    # efr (stw r3, 8(r1) replayed): an MSC EffectModule call's return, efw lines left
    zero()

    def efr(ret):
        diff, calls = case('efr', {3: ret, 29: 0x1D}, stack)
        return diff, [c[:5] for c in calls]
    check('efr none left: no line', efr(0x300011E), ({}, []))
    setl(efw=2, lreq=0x34A002D, lmade=0x300011E)
    check('efr: a line each (ret, lreq, lmade, left), then none', [efr(0x300011E), efr(1), efr(0)],
          [({}, [(fmts['efr'], 0x300011E, 0x34A002D, 0x300011E, 1)]), ({}, [(fmts['efr'], 1, 0x34A002D, 0x300011E, 0)]),
           ({}, [])])
    setl(efw=2, hbn=D.HB_MAX)
    check('efr at HB_MAX lines: no more', efr(1), ({}, []))
    zero()

    # fra (mflr r0 replayed): the frame function's start, r4 its skip flag, in a window
    def fra(flag):
        diff, calls = case('fra', {3: 0x12340000, 4: flag, 'lr': 0x02FF0B90}, stack)
        return diff, [c[:4] for c in calls]
    check('fra out of a window: no line', fra(1), ({}, []))
    setl(hbw=3, hbf=0x77, armed=1)
    check('fra in a window: f, the flag, armed', [fra(1), fra(0)],
          [({}, [(fmts['fra'], 0x77, 1, 1)]), ({}, [(fmts['fra'], 0x77, 0, 1)])])
    zero()

    # drw (stwu replayed): a part drawn, r3 the command
    cmd = F + 0x5000
    mc = dict(stack)
    mc.update({cmd + 8: 0xDEC1, cmd + 0xC: 0x0A3E, cmd + 0x1C: 1, cmd + 0x24: F + 0x5100})

    def drw():
        diff, calls = case('drw', {3: cmd, 4: 0x44, 'lr': 0x03717F00}, mc)
        return diff, [c[:8] for c in calls]
    check('drw out of its window: no line', drw(), ({}, []))
    setl(dwf=2, dwm=1)
    want = (fmts['drw'], cmd, 0xDEC1, 0x0A3E, 1, F + 0x5100, 0x03717F00, 2)
    check('drw in a reset\'s window: cmd, decl, name, inst, sub, LR, frames left; counted in dwn', drw() +
          (E1.w(labels['dwn']), E1.w(labels['dwq'])), ({}, [want], 1, 0))
    setl(dwm=2)
    check('drw in a flash\'s window: counted in dwq', drw() + (E1.w(labels['dwn']), E1.w(labels['dwq'])),
          ({}, [want], 1, 1))
    setl(dwq=D.DRW_FMAX)
    check('drw at DRW_FMAX (a flash\'s): no more', drw(), ({}, []))
    setl(dwm=1, dwn=D.DRW_MAX)
    check('drw at DRW_MAX (a reset\'s): no more', drw(), ({}, []))
    zero()
    setl(dwf=2)
    hb('hba')
    check('hba: drw\'s frames counted down (in a heartbeat window or not)', E1.w(labels['dwf']), 1)
    hb('hbc')
    check('hbc: drw\'s frames left as they are', E1.w(labels['dwf']), 1)
    zero()

    for e in (E0, E1):
        e.setw(labels['lines'], D.MAX_LINES)
    diff, calls = case('made', {29: 0x34A002A, 3: 0}, {})
    check('at MAX_LINES lines: no more', (diff, calls), ({}, []))
    check('formats', [fmts[t] for t in ('gx2', 'gxc', 'rst', 'yv', 'mot', 'snd', 'free', 'hbo', 'hba', 'hbc',
                                          'efr', 'fra', 'drw')],
          ['S4YR4 gx2 off=%X size=%X buf=%X is=%X ra0=%X ra1=%X ra2=%X\n',
           'S4YR4 gxc ra3=%X ra4=%X ra5=%X ra6=%X ra7=%X ra8=%X ra9=%X\n',
           'S4YR4 rst this=%X r4=%X ra0=%X ra1=%X ra2=%X\n',
           'S4YR4 yv s=%X kind=%X v24=%X v25=%X v26=%X v30=%X v31=%X\n',
           'S4YR4 mot mot=%X old=%X st=%X sm=%X ra0=%X ra1=%X ra2=%X\n',
           'S4YR4 snd id=%X sm=%X ra0=%X ra1=%X ra2=%X ra3=%X armed=%X\n',
           'S4YR4 free id=%X holder=%X node=%X n=%X ra0=%X ra1=%X ra2=%X\n',
           'S4YR4 hbo f=%X w=%X lreq=%X lmade=%X armed=%X dump=%X\n',
           'S4YR4 hba f=%X\n', 'S4YR4 hbc f=%X\n', 'S4YR4 efr ret=%X lreq=%X lmade=%X left=%X\n',
           'S4YR4 fra f=%X flag=%X armed=%X\n',
           'S4YR4 drw cmd=%X decl=%X name=%X inst=%X sub=%X ra0=%X left=%X\n'])
    check('the cave fits', D.CAVE + 4 * len(words) <= D.LIMIT, True)
    print('%d failed' % T.fails)
    sys.exit(1 if T.fails else 0)


if __name__ == '__main__':
    main()
