#!/usr/bin/env python3
"""Yuya's drain HUD cave (tools/yuya_drain_hud_cave.py, tools/yuya_drain_hud_cave.c) run in unicorn over the patched
executable.

  python3 tools/yuya_drain_hud_cave_test.py PATCHED.rpx MASTER.rpx

MASTER: the executable it is built over (exe_chain.py's team_vars step); PATCHED: rpx_patch.py's output with
yuya_drain_hud_cave.py's args.
- the words: the panel chain mewtwo -> yuya_drain_hud -> the master's chain under Mewtwo (lucario -> cementoss ->
  greninja -> trait badge -> game); the header holds the update it chained; a rebuild over the patched one gives the
  same args; every other word as in MASTER but the region, Mewtwo's header word (the update he chains) and the panel
  word (Mewtwo's hook, as before).
- the panel (the game's flx calls, the chained update and the WorkModule's get_float stubbed): the chained update first,
  its result returned; with Yuya (slot 1) draining Mario (slot 0, the fighter table's entry 0: VAR_17 1): the victim's
  panel the leaving half on the mirrored clip (Yuya's panel right of it: the plain one; here the other way round
  too), frame 1 + k (k = (VAR_16 + 1) / 2), "+0.8%" in the absorb glyphs (16 + index), right-aligned; Yuya's the
  arriving half, 26 + k, and "-2.4%" in the gray glyphs (2 + index); the numbers' fade over the effect's last 10
  frames; a victim on Yuya's left (mirrored clips swapped); VAR_16 0: no effect, the gray stays; VAR_19 0: no numbers;
  "-123.4%"; a victim not live in the fighter table / a slot no panel shows: Yuya's numbers only; the other panels
  alpha 0, both effect clips frame 1, glyphs blank; a slot in state 2 untouched; the panel fade x 100; the VAR IDs
  read are 0x0F000310 - 313 on Yuya's current form's WorkModule only.
Exits 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import kind_expand_test as KT  # noqa: E402
import exe_layout as R  # noqa: E402
import mewtwo_cave as M  # noqa: E402
import yuya_drain_hud_cave as C  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_MSR, UC_PPC_REG_FPR1  # noqa: E402

FAILS = []
FM_PTR = 0x102F7024
FIGHTERS = 0x1035184C
GLYPHS = '0123456789.-+%'


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAILS.append(what)


def f2d(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def word_checks(mimg, img):
    words, info = C.build_all(img)
    a = C.args(words)
    syms = info['syms']
    chain = [n for n, _a in R.panel_chain(img)]
    mchain = [n for n, _a in R.panel_chain(mimg)]
    check('words: the panel chain mewtwo -> yuya_drain_hud -> the master\'s under Mewtwo', chain,
          ['mewtwo', 'yuya_drain_hud'] + mchain[1:])
    check('words: the header (magic, version, the update it chains: the master\'s under Mewtwo)',
          tuple(img.w(C.CAVE + o) for o in (0, 4, 8)), (C.MAGIC, 1, M.without(mimg).w(R.PANEL_VT)))
    words2, _i = C.build_all(K.Image(sys.argv[1]))
    check('words: rebuilt over itself, the same args', C.args(words2), a)
    home = M.find(img)
    check('words: Mewtwo\'s hook still the panel word, his header chaining yd_panel_hook',
          (img.w(R.PANEL_VT) == mimg.w(R.PANEL_VT), img.w(home[0] + 8)), (True, syms['yd_panel_hook']))
    diff = []
    for x in range(0x04B70000, C.CAVE, 4):
        try:
            o = mimg.w(x)
        except KeyError:
            o = 0
        if img.w(x) != o and x != home[0] + 8:
            diff.append('0x%08X' % x)
    check('words: nothing else differs in the caves\' text (0x04B70000 on)', diff[:5], [])
    rel = img.relocs()
    check('words: no relocation on the panel word or in the region',
          [x for x in list(range(R.PANEL_VT, R.PANEL_VT + 4)) + list(range(C.CAVE, C.GROW)) if x in rel], [])
    return syms


class Run(KT.Emu):
    pass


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

    def prev(e_):
        calls.append(('prev', e_.r(3), e_.r(4), e_.r(5), e_.r(6)))
        return 0x1234
    e.stub(syms['yd_prev'], prev)
    vals, reads = {}, []
    get_float = e.alloc(0x10, b'\0')

    def gf(e_):
        reads.append((e_.r(3), e_.r(4)))
        e_.mu.reg_write(UC_PPC_REG_FPR1, f2d(vals.get((e_.r(3), e_.r(4)), 0.0)))
    e.stub(get_float, gf)
    clip = lambda: e.alloc(0x100, b'\0')                  # noqa: E731
    panel = e.alloc(0xC0 + 0x30C0 * 8, b'\0')
    fm = e.alloc(0x100, b'\0')
    e.setw(FM_PTR, fm)
    e.setw(fm + 0x18, 6)
    tab = e.alloc(0x20, b'\0')
    ents = e.alloc(0x76B0 * 8, b'\0')
    e.setw(tab, ents)
    e.setw(tab + 8, 6)
    holder = e.alloc(0x10, b'\0')
    e.setw(holder, tab)
    e.setw(FIGHTERS, holder)
    named = {}
    # panel slots (= fighter entries = fighter-table entries here): 0 Mario, 1 Yuya, 2 Luigi, 3 Yuya in state 2,
    # 4 Kirby, 5 Fox (not live in the fighter table)
    for i, (kind, state, live) in enumerate(((0x01, 0, 4), (0x4A, 0, 4), (0x05, 0, 4), (0x4A, 2, 4), (0x04, 0, 4),
                                             (0x07, 0, 0))):
        slot = panel + 0xC0 + 0x30C0 * i
        e.mu.mem_write(slot, struct.pack('>h', i))
        e.mu.mem_write(slot + 8, struct.pack('>h', state))
        e.mu.mem_write(slot + 0xA, bytes([kind]))
        e.mu.mem_write(slot + 0x250, struct.pack('>f', 1.0))
        root = clip()
        e.setw(slot + 0x5C, root)
        fe = e.alloc(0x2000, b'\0')
        e.setw(fm + 0x24 + 4 * i, fe)
        e.setw(fe + 0xDB4, 1)
        obj = e.alloc(0x40, b'\0')
        e.setw(fe + 0xDC0, obj)
        e.setw(obj + 4, kind)
        acc = e.alloc(0x40, b'\0')
        e.setw(obj + 0xC, acc)
        wm = e.alloc(0x40, b'\0')
        vt = e.alloc(0x200, b'\0')
        e.setw(wm, vt)
        e.setw(vt + 0x44, get_float)
        e.setw(acc + 0x28, wm)
        ent = ents + 0x76B0 * i
        e.setw(ent + 0xC, acc)
        e.mu.mem_write(ent + 0x1E, bytes([live]))
        dh, fx, fxm, row = clip(), clip(), clip(), clip()
        children[(root, 'yydh_mc')] = dh
        children[(dh, 'yydhfx_mc')] = fx
        children[(dh, 'yydhfxm_mc')] = fxm
        children[(dh, 'yydhnum_mc')] = row
        gs = []
        for g in range(7):
            gs.append(clip())
            children[(row, 'yydhg%d_mc' % g)] = gs[-1]
        named[i] = dict(slot=slot, wm=wm, dh=dh, fx=fx, fxm=fxm, row=row, g=gs)
    hook = syms['yd_panel_hook']
    Y = named[1]['wm']

    def frame(f=0, v=0, t=0, gray=0, fade=1.0):
        vals.clear()
        for k, x in enumerate((f, v, t, gray)):
            vals[(Y, 0x0F000310 + k)] = float(x)
        e.mu.mem_write(named[1]['slot'] + 0x250, struct.pack('>f', fade))
        e.mu.mem_write(named[0]['slot'] + 0x250, struct.pack('>f', fade))
        del calls[:]
        del reads[:]
        r = e.call(hook, panel, 0x22, 0x33, 0x44, count=4000000)
        out = {}
        for i, n in named.items():
            go = {c[1]: c[2] for c in calls if c[0] == 'goto'}
            col = {c[1]: c[2][0] for c in calls if c[0] == 'colour'}
            text = ''.join(('' if go.get(g, 1) == 1 else
                            ('g' if go[g] < 16 else 'p') + GLYPHS[(go[g] - 2) % 14]) for g in n['g'])
            out[i] = dict(alpha=col.get(n['dh']), fx=go.get(n['fx']), fxm=go.get(n['fxm']), text=text,
                          text_alpha=col.get(n['row']), touched=any(c[1] in (n['dh'], n['fx'], n['row']) for c in calls
                                                                    if c[0] != 'prev'))
        return r, out

    r, o = frame(f=1, v=1, t=8, gray=8)
    check('hook: the chained update first, with the hook\'s arguments', calls[0], ('prev', panel, 0x22, 0x33, 0x44))
    check('hook: the chained update\'s result returned', r, 0x1234)
    check('hook: VAR_16 - VAR_19 (0x0F000310 - 313) read from Yuya\'s WorkModule only (the state-2 Yuya skipped)',
          sorted(set(reads)), [(Y, 0x0F000310 + k) for k in range(4)])
    check('tick (VAR_16 1, victim slot 0 + 1): the victim (left of Yuya) the leaving half, plain clip frame 2 '
          '(1 + k, k 1), the mirrored one 1; alpha 100',
          (o[0]['fx'], o[0]['fxm'], o[0]['alpha']), (2, 1, 100))
    check('tick: the victim\'s "+0.8%" in the absorb glyphs, right-aligned, alpha 100',
          (o[0]['text'], o[0]['text_alpha']), ('p+p0p.p8p%', 100))
    check('tick: Yuya the arriving half from the victim\'s side (left: plain), frame 27 (26 + k), and "-0.8%" gray',
          (o[1]['fx'], o[1]['fxm'], o[1]['text'], o[1]['text_alpha'], o[1]['alpha']),
          (27, 1, 'g-g0g.g8g%', 100, 100))
    check('tick: the other panels alpha 0, effects frame 1, glyphs blank; the state-2 slot untouched',
          [(o[i]['alpha'], o[i]['fx'], o[i]['fxm'], o[i]['text']) for i in (2, 4, 5)] + [o[3]['touched']],
          [(0, 1, 1, '')] * 3 + [False])
    for f, k in ((2, 1), (3, 2), (25, 13), (49, 25), (50, 25)):
        r, o = frame(f=f, v=1, t=8, gray=24)
        check('VAR_16 %d -> anm frame %d: victim %d, Yuya %d' % (f, k, 1 + k, 26 + k), (o[0]['fx'], o[1]['fx']),
              (1 + k, 26 + k))
    check('Yuya\'s gray 24 -> "-2.4%"', o[1]['text'], 'g-g2g.g4g%')
    alphas = [frame(f=f, v=1, t=8, gray=24)[1][0]['text_alpha'] for f in (40, 41, 45, 49, 50)]
    check('the victim\'s numbers fade over the effect\'s last 10 frames (40 41 45 49 50 -> 100 90 50 10 0)', alphas,
          [100, 90, 50, 10, 0])
    # the victim right of Yuya: Yuya (slot 1) drains Luigi (slot 2)
    r, o = frame(f=7, v=3, t=8, gray=0)
    check('victim right of Yuya: its leaving half mirrored (frame 5), Yuya\'s arriving half mirrored (frame 30)',
          (o[2]['fx'], o[2]['fxm'], o[1]['fx'], o[1]['fxm']), (1, 5, 1, 30))
    check('no gray: Yuya\'s numbers blank (alpha 0), the effect shown (alpha 100)',
          (o[1]['text'], o[1]['text_alpha'], o[1]['alpha']), ('', 0, 100))
    check('the old victim (Mario) cleared', (o[0]['alpha'], o[0]['fx'], o[0]['fxm'], o[0]['text']), (0, 1, 1, ''))
    r, o = frame(f=0, v=0, t=0, gray=1234)
    check('the effect over (VAR_16 0): no effect anywhere, Yuya\'s "-123.4%" stays',
          (o[0]['fx'], o[0]['fxm'], o[1]['fx'], o[1]['fxm'], o[1]['text'], o[0]['alpha']),
          (1, 1, 1, 1, 'g-g1g2g3g.g4g%', 0))
    r, o = frame(f=0, v=0, t=0, gray=0)
    check('nothing (all 0): every panel alpha 0', [o[i]['alpha'] for i in (0, 1, 2, 4, 5)], [0] * 5)
    r, o = frame(f=5, v=6, t=8, gray=8)
    check('a victim not live in the fighter table (slot 5, VAR_17 6): no effect, Yuya\'s gray only',
          (o[5]['fx'], o[5]['fxm'], o[5]['alpha'], o[1]['fx'], o[1]['text']), (1, 1, 0, 1, 'g-g0g.g8g%'))
    r, o = frame(f=5, v=8, t=8, gray=0)
    check('a victim slot past the table (VAR_17 8): nothing', [o[i]['alpha'] for i in (0, 1, 2)], [0, 0, 0])
    r, o = frame(f=5, v=2, t=8, gray=0)
    check('VAR_17 his own slot: no effect on his panel', (o[1]['fx'], o[1]['fxm'], o[1]['alpha']), (1, 1, 0))
    r, o = frame(f=3, v=1, t=8, gray=8, fade=0.4)
    check('the panels faded to 0.4 -> alpha 40', (o[0]['alpha'], o[1]['alpha']), (40, 40))
    r, o = frame(f=3, v=1, t=8, gray=8, fade=float('nan'))
    check('a fade that is no number -> 100', (o[0]['alpha'], o[1]['alpha']), (100, 100))
    check('the clips stopped after their goto (+0x9C = 1)',
          [e.mu.mem_read(named[1][k] + 0x9C, 2) == b'\0\1' for k in ('fx', 'fxm')] +
          [e.mu.mem_read(g + 0x9C, 2) == b'\0\1' for g in named[1]['g']], [True] * 9)
    check('the next frame sends it again', frame(f=3, v=1, t=8, gray=8)[1][0]['fx'], 3)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    img, mimg = K.Image(sys.argv[1]), K.Image(sys.argv[2])
    syms = word_checks(mimg, img)
    panel_checks(sys.argv[1], syms)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
