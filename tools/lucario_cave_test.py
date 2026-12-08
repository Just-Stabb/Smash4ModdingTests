#!/usr/bin/env python3
"""Lucario's executable cave (tools/lucario_cave.py, tools/lucario_cave.c) run in unicorn over the patched executable.

  python3 tools/lucario_cave_test.py MASTER.rpx [PATCHED.rpx]

MASTER: the executable it is built over (GigaMac v24's d23e83f5); PATCHED: tools/rpx_patch.py's output with
lucario_cave.py's args (made in a temporary directory when not given).
- the words: hvv_zero -> lk_var_hook, whose other indices go where hvv_zero went (Giga Mac's gf_var); the clear-all
  chain's last word -> lk_clear, which ends on 0x02FB349C (outline_cave.clear_tail follows it); the panel chain
  mewtwo -> lucario -> the master's chain under Mewtwo (cementoss -> greninja -> trait badge -> game); the header holds
  the three words as they were; a rebuild over the patched one gives the same args; every other word as in MASTER
  (but the region, Mewtwo's header word, the three hooks; and on a PATCHED with GigaMac v27's gigamac_uspec cave
  over Lucario's, exactly that builder's words over MASTER + Lucario's).
- PLAYER_KEEP through the real user_entry (the acmd_ext cave's, as every WorkModule float get / set reaches it): a
  write then a read gives the value back, per fighter entry; every form object of one entry (Lucario's, Mega
  Lucario's) the same value; another entry its own; a WorkModule no fighter has (an article's): 0, nothing kept;
  another index on the chain still answered as before (0x3CE SLOT_FACE's read 0, 0x3D0 Line_Test's); r1 kept.
- the clear: run from the chain's word, PLAYER_KEEP all 0, out at 0x02FB349C with r3 / r10 / LR kept.
- the panel (the game's flx calls and the chained update stubbed): the chained update first, its result returned;
  a Lucario slot's `lkaura_mc` shown, `lknum_mc` sent to frame 1 + level (0x100000AC / 10: 0 -> 1, 5 -> 6, 10 -> 11),
  12 "MAX" at 110 (and past it), 1 below 0, stopped (+0x9C = 1); Mega Lucario (the entry's current object kind 0x3D)
  the same; alpha 100 x the fade, 55 % at level 0. Never touched: another fighter's slot, a slot whose kind byte says
  Lucario but whose fighter is Kirby, a slot in state 2, a Lucario panel without the clip.
Exits 1 on a failure.
"""
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import kind_expand_test as KT  # noqa: E402
import exe_layout as R  # noqa: E402
import line_test_cave as LT  # noqa: E402
import lucario_cave as C  # noqa: E402
import mewtwo_cave as M  # noqa: E402
import outline_cave as OL  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_MSR, UC_PPC_REG_FPR1, UC_PPC_REG_1, UC_PPC_REG_LR  # noqa: E402

FAILS = []
FM_PTR = 0x102F7024


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAILS.append(what)


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def d2f(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


def find_user_entry(img):
    sig = (0x9421FFC0, 0x7C0802A6, 0x90010044, 0xBF61001C, 0xD0210018, 0x7C7F1B78)
    for a in range(0x04B90000, 0x04BA0000, 4):
        if all(img.w(a + 4 * i) == w for i, w in enumerate(sig)):
            return a
    raise SystemExit('user_entry not found')


def patched(master, out):
    words, _info = C.build_all(K.Image(master))
    a = C.args(words)
    subprocess.run([sys.executable, os.path.join(HERE, 'rpx_patch.py'), master, out] + a, check=True,
                   capture_output=True)
    return a


def word_checks(mimg, img, a, limg=None):
    words, info = C.build_all(img)
    syms = info['syms']
    ms = LT.find(M.without(mimg).w)
    s = LT.find(img.w)
    check('words: hvv_zero -> lk_var_hook', s['hvv_next'], syms['lk_var_hook'])
    check('words: lk_var_hook\'s other indices go where hvv_zero went (gf_var)', info['next'], ms['hvv_next'])
    ct = OL.clear_tail(M.without(mimg).w)
    check('words: the clear-all chain\'s last word -> lk_clear', LT.bdecode(ct, img.w(ct)), syms['lk_clear'])
    tail = OL.clear_tail(img.w)
    check('words: the chain now ends in lk_clear (its b 0x02FB349C)', (syms['lk_clear'] <= tail < syms['lk_panel_hook'],
                                                                    LT.bdecode(tail, img.w(tail))), (True, C.CLEAR_BACK))
    chain = [n for n, _a in R.panel_chain(img)]
    mchain = [n for n, _a in R.panel_chain(mimg)]
    check('words: the panel chain mewtwo -> lucario -> the master\'s under Mewtwo', chain,
          ['mewtwo', 'lucario'] + mchain[1:])
    check('words: the header (magic, the panel update, the next handler, the clear word)',
          tuple(img.w(C.CAVE + o) for o in (0, 8, 12, 16)),
          (C.MAGIC, M.without(mimg).w(R.PANEL_VT), ms['hvv_next'], ct))
    check('words: rebuilt over itself, the same args', C.args(words), a)
    allowed = {s['hvv_zero'], ct, R.PANEL_VT}
    import gigamac_uspec_cave as U
    if limg is not None and U.present(img.w):     # a later cave over this one (GigaMac v27): exactly its builder's words
        uw, _L, _s = U.build(limg.w)
        import got_hit_cave as G
        gw = {}
        if G.present(img.w):                      # and got_hit over GigaMac v27 (it re-points uspec's chain words)
            gw, _GL, _gs = G.build(lambda x: uw[x] if x in uw else limg.w(x))
            check('words: got_hit over GigaMac v27: its builder\'s words',
                  ['0x%08X' % x for x, w in sorted(gw.items()) if img.w(x) != w][:5], [])
        check('words: GigaMac v27\'s gigamac_uspec over it: its builder\'s words',
              ['0x%08X' % x for x, w in sorted(uw.items()) if img.w(x) != w and x not in gw][:5], [])
        allowed |= set(uw) | set(gw)
    diff = []
    for lo, hi in ((0x04B70000, C.CAVE),):
        for x in range(lo, hi, 4):
            try:
                o = mimg.w(x)
            except KeyError:
                o = 0
            if img.w(x) != o and x not in allowed and not (M.CAVE <= x < M.GROW):
                diff.append('0x%08X' % x)
    check('words: nothing else differs in the caves\' text (0x04B70000 on)', diff[:5], [])
    return syms, s


class Run(KT.Emu):
    def fcall(self, fn, *args, f=None):
        if f is not None:
            self.mu.reg_write(UC_PPC_REG_FPR1, f2d(f))
        r = self.call(fn, *args, count=2000000)
        return r, d2f(self.mu.reg_read(UC_PPC_REG_FPR1))


def fighters(e, entries):
    """the fighter manager: entries [[kinds of its form objects], current index]; -> [[the forms' WorkModules]]"""
    fm = e.alloc(0x100, b'\0')
    e.setw(FM_PTR, fm)
    e.setw(fm + 0x18, len(entries))
    wms = []
    for i, (kinds, cur) in enumerate(entries):
        fe = e.alloc(0x2000, b'\0')
        e.setw(fm + 0x24 + 4 * i, fe)
        e.setw(fe + 0xDB4, len(kinds))
        e.mu.mem_write(fe + 0x14E9, bytes([cur]))
        row = []
        for k, kind in enumerate(kinds):
            obj = e.alloc(0x40, b'\0')
            e.setw(fe + 0xDC0 + 4 * k, obj)
            e.setw(obj + 4, kind)
            acc = e.alloc(0x40, b'\0')
            e.setw(obj + 0xC, acc)
            wm = e.alloc(0x40, b'\0')
            e.setw(acc + 0x28, wm)
            row.append(wm)
        wms.append(row)
    return fm, wms


def var_checks(path, img, syms):
    e = Run(path)
    e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
    ue = find_user_entry(img)
    _fm, wms = fighters(e, [([0x1E, 0x3D], 0), ([0x01], 0), ([0x1E, 0x3D], 1)])
    luc, mega = wms[0]
    other = wms[1][0]
    luc2, mega2 = wms[2]
    stray = e.alloc(0x40, b'\0')
    ID = 0x0F000000 | C.VAR

    def rd(wm, ident=ID):
        return round(e.fcall(ue, wm, ident, 0, f=0.0)[1], 4)

    def wr(wm, v, ident=ID):
        return round(e.fcall(ue, wm, ident, 1, f=float(v))[1], 4)
    check('PLAYER_KEEP: 0 before anything is written', rd(luc), 0.0)
    check('PLAYER_KEEP: a write returns its value', wr(luc, 118.0), 118.0)
    check('PLAYER_KEEP: Lucario reads it back', rd(luc), 118.0)
    check('PLAYER_KEEP: Mega Lucario (the same entry\'s other form) reads the same', rd(mega), 118.0)
    wr(mega, 70.0)
    check('PLAYER_KEEP: Mega Lucario\'s write is Lucario\'s value too', rd(luc), 70.0)
    check('PLAYER_KEEP: another entry its own (0)', (rd(other), rd(luc2)), (0.0, 0.0))
    wr(mega2, 5.0)
    check('PLAYER_KEEP: entry 2 (his current form the 2nd) keeps its own', (rd(luc2), rd(luc)), (5.0, 70.0))
    check('PLAYER_KEEP: a WorkModule no fighter has: a write ignored, reads 0', (wr(stray, 9.0), rd(stray)), (9.0, 0.0))
    check('PLAYER_KEEP: the table (entry 0, 1, 2)', [round(struct.unpack('>f', bytes(e.mu.mem_read(
        syms['lk_keep'] + 4 * i, 4)))[0], 4) for i in range(3)], [70.0, 0.0, 5.0])
    check('another index on the chain: SLOT_FACE (0x3CE) read still 0', rd(luc, 0x0F0003CE), 0.0)
    sp = KT.STACK + 0xF0000
    rd(luc)
    check('r1 back after the call', e.mu.reg_read(UC_PPC_REG_1), sp)
    # the clear, from the chain's word
    for r, v in ((3, 0x3333), (10, 0x1010)):
        e.mu.reg_write(KT.REGS[r], v)
    e.mu.reg_write(UC_PPC_REG_LR, 0x0BADBEEF & ~3)
    at = img.w(C.H_CLEAR)
    e.mu.reg_write(UC_PPC_REG_1, sp)
    e.mu.emu_start(at, C.CLEAR_BACK, count=10000)
    check('clear: out at 0x02FB349C with r3 / r10 / LR / r1 kept',
          (e.mu.reg_read(KT.REGS[3]), e.mu.reg_read(KT.REGS[10]), e.mu.reg_read(UC_PPC_REG_LR),
           e.mu.reg_read(UC_PPC_REG_1)), (0x3333, 0x1010, 0x0BADBEEF & ~3, sp))
    check('clear: PLAYER_KEEP all 0', (rd(luc), rd(mega), rd(luc2)), (0.0, 0.0, 0.0))
    # v1.2 (his real level starts at 1): the MSC's values through the real user_entry: level 1 = 1 + 1 (2.0); a KO
    # round trip (Lucario's write in his Dead, Mega's / the next object's read); every level / count / countdown
    check('v1.2: match start: 0, then the MSC\'s level-1 test write (2.0) read back', (rd(luc), wr(luc, 2.0), rd(luc)),
          (0.0, 2.0, 2.0))
    wr(luc, float(1 + 3 + 64 * 10))                 # his Dead: level 3 (6 halved), KO countdown 10
    check('v1.2: KO round trip: Lucario\'s Dead writes level 3 + countdown 10, the other form reads it exactly',
          rd(mega), float(1 + 3 + 64 * 10))
    vals = [float(1 + lv + 16 * t + 64 * k) for lv in (1, 5, 11) for t in (0, 2) for k in (0, 10)]
    check('v1.2: every encoding (levels 1 / 5 / 11, tumbles 0 / 2, countdown 0 / 10) kept exactly as a float',
          [wr(luc, v) == v and rd(mega) == v for v in vals], [True] * len(vals))
    wr(luc, 0.0)


def panel_checks(path, syms):
    e = Run(path)
    e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
    atoms, children, calls = {}, {}, []

    def intern(e_):
        n = bytes(e_.mu.mem_read(e_.r(4), e_.r(5))).decode()
        atoms.setdefault(n, 0x7000 + len(atoms))
        return atoms[n]

    def find(e_):
        atom = e_.w(e_.r(4))
        name = [k for k, v in atoms.items() if v == atom][0]
        return children.get((e_.r(3), name), 0)
    e.stub(0x032CB1B8, intern)
    e.stub(0x032CCAA0, find)
    e.stub(0x032CDFFC, lambda e_: calls.append(('visible', e_.r(3), e_.r(4))))
    e.stub(0x032CCC44, lambda e_: calls.append(('goto', e_.r(3), e_.r(4))))
    e.stub(0x032CDF80, lambda e_: calls.append(('colour', e_.r(3), tuple(e_.mu.mem_read(e_.r(4), 12)))))
    e.setw(0x102FCAA4, e.alloc(0x40, b'\0'))
    prev_at = syms['lk_prev']

    def prev(e_):
        calls.append(('prev', e_.r(3), e_.r(4), e_.r(5), e_.r(6)))
        return 0x1234
    e.stub(prev_at, prev)
    vals, reads = {}, []
    get_int = e.alloc(0x10, b'\0')

    def gi(e_):
        reads.append((e_.r(3), e_.r(4)))
        return vals.get(e_.r(3), 0)
    e.stub(get_int, gi)
    clip = lambda: e.alloc(0x100, b'\0')                  # noqa: E731
    panel = e.alloc(0xC0 + 0x30C0 * 8, b'\0')
    fm = e.alloc(0x100, b'\0')
    e.setw(FM_PTR, fm)
    e.setw(fm + 0x18, 6)
    named = {}
    # slot 0 Lucario (forms Lucario / Mega, Lucario now), 1 Mario, 2 the kind byte Lucario's but the fighter Kirby,
    # 3 Lucario in state 2, 4 Lucario with no clip, 5 Lucario as Mega Lucario now
    for i, (kind, kinds, cur, state, has_clip) in enumerate((
            (0x1E, (0x1E, 0x3D), 0, 0, True), (0x01, (0x01,), 0, 0, True), (0x1E, (0x05,), 0, 0, True),
            (0x1E, (0x1E, 0x3D), 0, 2, True), (0x1E, (0x1E, 0x3D), 0, 0, False), (0x1E, (0x1E, 0x3D), 1, 0, True))):
        slot = panel + 0xC0 + 0x30C0 * i
        e.mu.mem_write(slot, struct.pack('>h', i))
        e.mu.mem_write(slot + 8, struct.pack('>h', state))
        e.mu.mem_write(slot + 0xA, bytes([kind]))
        e.mu.mem_write(slot + 0x250, struct.pack('>f', 1.0))
        root = clip()
        e.setw(slot + 0x5C, root)
        fe = e.alloc(0x2000, b'\0')
        e.setw(fm + 0x24 + 4 * i, fe)
        e.setw(fe + 0xDB4, len(kinds))
        e.mu.mem_write(fe + 0x14E9, bytes([cur]))
        for k, ok in enumerate(kinds):
            obj = e.alloc(0x40, b'\0')
            e.setw(fe + 0xDC0 + 4 * k, obj)
            e.setw(obj + 4, ok)
            acc = e.alloc(0x40, b'\0')
            e.setw(obj + 0xC, acc)
            wm = e.alloc(0x40, b'\0')
            vt = e.alloc(0x200, b'\0')
            e.setw(wm, vt)
            e.setw(vt + 0x84, get_int)
            e.setw(acc + 0x28, wm)
            named[(i, k, 'wm')] = wm
        named[(i, 'slot')] = slot
        if has_clip:
            ic, num = clip(), clip()
            children[(root, 'lkaura_mc')] = ic
            children[(ic, 'lknum_mc')] = num
            named[(i, 'icon')], named[(i, 'num')] = ic, num
    hook = syms['lk_panel_hook']

    def frame(i, v, fade=1.0, form=0):
        wm, slot, ic, num = named[(i, form, 'wm')], named[(i, 'slot')], named[(i, 'icon')], named[(i, 'num')]
        vals.clear()
        vals[wm] = v & 0xFFFFFFFF
        e.mu.mem_write(slot + 0x250, struct.pack('>f', fade))
        e.setw(num + 0x9C, 0)
        del calls[:]
        del reads[:]
        r = e.call(hook, panel, 0x22, 0x33, 0x44, count=2000000)
        gotos = [c[2] for c in calls if c[0] == 'goto' and c[1] == num]
        alpha = [c[2][0] for c in calls if c[0] == 'colour' and c[1] == ic]
        stopped = e.mu.mem_read(num + 0x9C, 2) == b'\0\1'
        return r, gotos, alpha, stopped

    r, gotos, alpha, stopped = frame(0, 50)
    mine = {named[(0, 'icon')], named[(0, 'num')], named[(5, 'icon')], named[(5, 'num')]}
    check('hook: the chained update first, with the hook\'s arguments', calls[0], ('prev', panel, 0x22, 0x33, 0x44))
    check('hook: the chained update\'s result returned', r, 0x1234)
    check('hook: lkaura_mc shown on the Lucario slot', ('visible', named[(0, 'icon')], 1) in calls, True)
    check('hook: 0x100000AC read from the current form\'s WorkModule, the Lucario slots only (0, 5)',
          sorted(reads), sorted([(named[(0, 0, 'wm')], 0x100000AC), (named[(5, 1, 'wm')], 0x100000AC)]))
    check('hook: level 5 (50) -> lknum_mc frame 6, stopped', (gotos, stopped), ([6], True))
    check('hook: alpha 100', alpha, [100])
    others = [c for c in calls if c[0] != 'prev' and c[1] not in mine]
    check('hook: the other slots untouched (Mario, a Kirby with the Lucario byte, state 2, no clip)', others, [])
    for v, want in ((0, 1), (10, 2), (99, 10), (100, 11), (110, 12), (130, 12), (-10, 1)):
        check('hook: 0x100000AC %d -> frame %d' % (v, want), frame(0, v)[1], [want])
    check('hook: Mega Lucario (the entry\'s 2nd form now) at 110 -> MAX (12)', frame(5, 110, form=1)[1], [12])
    check('hook: Mega Lucario at 100 (a tumble\'s -1) -> 11', frame(5, 100, form=1)[1], [11])
    check('hook: level 0 dimmed (55; v1.2: no level 0 any more, only a stale 0 before his MSC writes)', frame(0, 0)[2],
          [55])
    check('v1.2: level 1 (10) -> frame 2 ("1"), full alpha (as level 1 was in v1)', frame(0, 10)[1:3], ([2], [100]))
    check('v1.2: level 1 after a KO halving (Lucario at 10) and on Mega Lucario (his tumbles\' floor) -> frame 2',
          (frame(0, 10)[1], frame(5, 10, form=1)[1]), ([2], [2]))
    check('hook: the panel faded to 0.2 -> alpha 20', frame(0, 40, 0.2)[2], [20])
    check('hook: a fade that is no number -> shown', frame(0, 20, float('nan'))[2], [100])
    check('hook: the next frame sends it again', (frame(0, 30)[1], frame(0, 30)[1]), ([4], [4]))


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    master = sys.argv[1]
    mimg = K.Image(master)
    with tempfile.TemporaryDirectory() as td:
        out = sys.argv[2] if len(sys.argv) == 3 else os.path.join(td, 'cross_f.rpx')
        a = patched(master, os.path.join(td, 'check.rpx'))
        if len(sys.argv) == 2:
            os.rename(os.path.join(td, 'check.rpx'), out)
        img = K.Image(out)
        syms, _s = word_checks(mimg, img, a, K.Image(out if len(sys.argv) == 2 else os.path.join(td, 'check.rpx')))
        var_checks(out, img, syms)
        panel_checks(out, syms)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
