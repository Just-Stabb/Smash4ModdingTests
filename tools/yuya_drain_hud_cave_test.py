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
- the span frames: yd_span_frame(n, v, y) for every player count 2 - 8 and (victim, Yuya) pair is
  tools/yuya_drain_hud.py's span_frame and the builder's order (n, then v, then y; 2 - 169, each once).
- the panel (the game's flx calls, the chained update and the WorkModule's get_float stubbed): the chained update first,
  its result returned; with Yuya (slot 1) draining Mario (slot 0, the fighter table's entry 0: VAR_17 1), 6 players:
  the ribbon on the later panel of the two (the host, max: Yuya's here), its span clip `yydhrib_mc` at span_frame(6, 0,
  1), its `yydhribfx_mc` at 1 + k (k = (VAR_16 + 1) / 2), alpha 100; every other panel's span frame 1, ribbon frame
  1, alpha 0; "+0.8%" on the victim's in the absorb glyphs (16 + index), right-aligned, "-2.4%" on Yuya's in the
  gray (2 + index); the numbers' fade over the effect's last 10 frames; a victim right of Yuya (host the victim's,
  span_frame(6, 2, 1)); a Yuya far right of his victim (slot 4 draining slot 0, slot 3 in state 2 before it: host 4,
  its panel the 4th, span_frame(6, 0, 3)); the layout the game shows (version 3): the players from the panel's
  layout count (+0xA0: a 1v1 in dmg_4 -> span_frame(4, 0, 1), not dmg_2's; 8 -> the 8-player frames; 1 or 12 -> no
  ribbon; a victim's panel past it: no ribbon, the numbers stay), mode (+0x186C8) 2 - 8 or sub (+0x186CC) 6 / 0xF ->
  no ribbon, sub 0xC keeps it; VAR_16 0: no ribbon, the gray stays; VAR_19 0: no numbers; "-123.4%"; a victim not live in the fighter
  table: Yuya's numbers only; a slot in state 2 untouched; the panel fade x 100 on the ribbon and the numbers; the
  clips stopped; the VAR IDs read are 0x0F000310 - 313 on Yuya's current form's WorkModule only.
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
import yuya_drain_hud as H  # noqa: E402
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
          tuple(img.w(C.CAVE + o) for o in (0, 4, 8)), (C.MAGIC, 3, M.without(mimg).w(R.PANEL_VT)))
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
    panel = e.alloc(0x186D0, b'\0')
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
        dh, sp, fx, row = clip(), clip(), clip(), clip()
        children[(root, 'yydh_mc')] = dh
        children[(root, 'yydhrib_mc')] = sp
        children[(sp, 'yydhribfx_mc')] = fx
        children[(dh, 'yydhnum_mc')] = row
        gs = []
        for g in range(7):
            gs.append(clip())
            children[(row, 'yydhg%d_mc' % g)] = gs[-1]
        named[i] = dict(slot=slot, wm=wm, dh=dh, sp=sp, fx=fx, row=row, g=gs, obj=obj, kind=kind)
    hook = syms['yd_panel_hook']

    # the span frames, against the builder's order
    want, nxt = {}, 2
    for n in range(2, 9):
        for v in range(n):
            for y in range(n):
                if v != y:
                    want[(n, v, y)] = nxt
                    nxt += 1
    got = {k: e.call(syms['yd_span_frame'], *k) for k in want}
    check('span frames: yd_span_frame = the builder\'s order for every (players 2 - 8, victim, Yuya), 2 - 169',
          [k for k in want if got[k] != want[k] or H.span_frame(*k) != want[k]], [])
    check('span frames: each once, 168 of them', (len(set(got.values())), min(got.values()), max(got.values())),
          (168, 2, 169))

    def frame(f=0, v=0, t=0, gray=0, fade=1.0, yuya=1, players=6, mode=0, sub=0):
        for i, n in named.items():
            e.setw(n['obj'] + 4, 0x4A if i in (yuya, 3) else n['kind'] if n['kind'] != 0x4A else 0x01)
        e.setw(panel + 0xA0, players)
        e.setw(panel + 0x186C8, mode)
        e.setw(panel + 0x186CC, sub)
        Y = named[yuya]['wm']
        vals.clear()
        for k, x in enumerate((f, v, t, gray)):
            vals[(Y, 0x0F000310 + k)] = float(x)
        for i in named:
            e.mu.mem_write(named[i]['slot'] + 0x250, struct.pack('>f', fade))
        del calls[:]
        del reads[:]
        r = e.call(hook, panel, 0x22, 0x33, 0x44, count=4000000)
        out = {}
        go = {c[1]: c[2] for c in calls if c[0] == 'goto'}
        col = {c[1]: c[2][0] for c in calls if c[0] == 'colour'}
        for i, n in named.items():
            text = ''.join(('' if go.get(g, 1) == 1 else
                            ('g' if go[g] < 16 else 'p') + GLYPHS[(go[g] - 2) % 14]) for g in n['g'])
            out[i] = dict(alpha=col.get(n['dh']), span=go.get(n['sp']), fx=go.get(n['fx']), rib=col.get(n['sp']),
                          text=text, text_alpha=col.get(n['row']),
                          touched=any(c[1] in (n['dh'], n['sp'], n['fx'], n['row']) for c in calls if c[0] != 'prev'))
        return r, out

    def rib(o):
        return {i: (x['span'], x['fx'], x['rib']) for i, x in o.items()
                if x['touched'] and (x['span'] != 1 or x['fx'] != 1 or x['rib'])}

    r, o = frame(f=1, v=1, t=8, gray=8)
    Y = named[1]['wm']
    check('hook: the chained update first, with the hook\'s arguments', calls[0], ('prev', panel, 0x22, 0x33, 0x44))
    check('hook: the chained update\'s result returned', r, 0x1234)
    check('hook: VAR_16 - VAR_19 (0x0F000310 - 313) read from Yuya\'s WorkModule only (the state-2 Yuya skipped)',
          sorted(set(reads)), [(Y, 0x0F000310 + k) for k in range(4)])
    check('hook: the players from the panel\'s layout count (+0xA0)', e.w(syms['yd_players']), 6)
    check('hook: each slot\'s panel, its ordinal among the slots not in state 2 (slot 3 none)',
          [e.w(syms['yd_panel_of'] + 4 * i) for i in range(8)], [0, 1, 2, 8, 3, 4, 5, 6])
    check('tick (VAR_16 1, Yuya slot 1 drains slot 0): one ribbon, on Yuya\'s panel (the later), span frame '
          'span_frame(6, 0, 1) = %d, ribbon frame 2 (1 + k, k 1), alpha 100' % H.span_frame(6, 0, 1),
          rib(o), {1: (H.span_frame(6, 0, 1), 2, 100)})
    check('tick: the victim\'s "+0.8%" in the absorb glyphs, right-aligned, alpha 100',
          (o[0]['text'], o[0]['text_alpha'], o[0]['alpha']), ('p+p0p.p8p%', 100, 100))
    check('tick: Yuya\'s "-0.8%" gray', (o[1]['text'], o[1]['text_alpha'], o[1]['alpha']), ('g-g0g.g8g%', 100, 100))
    check('tick: the other panels: span frame 1, ribbon 1, alpha 0, glyphs blank; the state-2 slot untouched',
          [(o[i]['alpha'], o[i]['span'], o[i]['fx'], o[i]['rib'], o[i]['text']) for i in (2, 4, 5)] +
          [o[3]['touched']], [(0, 1, 1, 0, '')] * 3 + [False])
    for f, k in ((2, 1), (3, 2), (25, 13), (49, 25), (50, 25)):
        r, o = frame(f=f, v=1, t=8, gray=24)
        check('VAR_16 %d -> anm frame %d: the ribbon\'s frame %d' % (f, k, 1 + k), rib(o),
              {1: (H.span_frame(6, 0, 1), 1 + k, 100)})
    check('Yuya\'s gray 24 -> "-2.4%"', o[1]['text'], 'g-g2g.g4g%')
    alphas = [frame(f=f, v=1, t=8, gray=24)[1][0]['text_alpha'] for f in (40, 41, 45, 49, 50)]
    check('the victim\'s numbers fade over the effect\'s last 10 frames (40 41 45 49 50 -> 100 90 50 10 0)', alphas,
          [100, 90, 50, 10, 0])
    # the victim right of Yuya: Yuya (slot 1) drains Luigi (slot 2)
    r, o = frame(f=7, v=3, t=8, gray=0)
    check('victim right of Yuya (slot 1 drains slot 2): the ribbon on the victim\'s panel (the later), '
          'span_frame(6, 2, 1), frame 5', rib(o), {2: (H.span_frame(6, 2, 1), 5, 100)})
    check('no gray: Yuya\'s numbers blank (alpha 0)', (o[1]['text'], o[1]['text_alpha'], o[1]['alpha']), ('', 0, 0))
    check('the old victim (Mario) cleared', (o[0]['alpha'], o[0]['text']), (0, ''))
    # far: Yuya in slot 4 drains slot 0
    r, o = frame(f=9, v=1, t=8, gray=0, yuya=4)
    check('far (Yuya slot 4, the 4th panel, drains slot 0): host 4, span_frame(6, 0, 3) = %d, frame 6'
          % H.span_frame(6, 0, 3), rib(o), {4: (H.span_frame(6, 0, 3), 6, 100)})
    check('far: the victim\'s "+0.8%"', o[0]['text'], 'p+p0p.p8p%')
    r, o = frame(f=9, v=1, t=8, gray=0, yuya=4, players=8)
    check('dmg_8: span_frame(8, 0, 3) = %d' % H.span_frame(8, 0, 3), (rib(o), e.w(syms['yd_players'])),
          ({4: (H.span_frame(8, 0, 3), 6, 100)}, 8))
    r, o = frame(f=9, v=1, t=8, gray=0, players=4)
    check('a 1v1 shown in dmg_4 (layout count 4): span_frame(4, 0, 1) = %d (version 2: dmg_2\'s)'
          % H.span_frame(4, 0, 1), rib(o), {1: (H.span_frame(4, 0, 1), 6, 100)})
    for pl in (12, 1, 0):
        r, o = frame(f=9, v=1, t=8, gray=8, players=pl)
        check('layout count %d: no span frames, no ribbon; the numbers stay' % pl,
              (rib(o), e.w(syms['yd_players']), o[0]['text'], o[1]['text']), ({}, 0, 'p+p0p.p8p%', 'g-g0g.g8g%'))
    r, o = frame(f=9, v=3, t=8, gray=8, players=2)
    check('a victim\'s panel past the layout (the 3rd of dmg_2): no ribbon; the numbers stay',
          (rib(o), o[2]['text'], o[1]['text']), ({}, 'p+p0p.p8p%', 'g-g0g.g8g%'))
    for md, sb in ((2, 0), (5, 0), (6, 0), (8, 0), (0, 6), (1, 0xF), (9, 6)):
        r, o = frame(f=9, v=1, t=8, gray=8, mode=md, sub=sb)
        check('mode %d sub %d (another layout): no ribbon; the numbers stay' % (md, sb),
              (rib(o), o[0]['text'], o[1]['text']), ({}, 'p+p0p.p8p%', 'g-g0g.g8g%'))
    for md, sb in ((1, 0xC), (9, 0), (0, 3)):
        r, o = frame(f=9, v=1, t=8, gray=8, mode=md, sub=sb)
        check('mode %d sub %d (dmg_n): the ribbon' % (md, sb), rib(o), {1: (H.span_frame(6, 0, 1), 6, 100)})
    r, o = frame(f=0, v=0, t=0, gray=1234)
    check('the effect over (VAR_16 0): no ribbon anywhere, Yuya\'s "-123.4%" stays',
          (rib(o), o[1]['text'], o[0]['alpha']), ({}, 'g-g1g2g3g.g4g%', 0))
    r, o = frame(f=0, v=0, t=0, gray=0)
    check('nothing (all 0): every panel alpha 0, no ribbon', ([o[i]['alpha'] for i in (0, 1, 2, 4, 5)], rib(o)),
          ([0] * 5, {}))
    r, o = frame(f=5, v=6, t=8, gray=8)
    check('a victim not live in the fighter table (slot 5, VAR_17 6): no ribbon, Yuya\'s gray only',
          (rib(o), o[5]['alpha'], o[1]['text']), ({}, 0, 'g-g0g.g8g%'))
    r, o = frame(f=5, v=8, t=8, gray=0)
    check('a victim slot past the table (VAR_17 8): nothing', ([o[i]['alpha'] for i in (0, 1, 2)], rib(o)),
          ([0, 0, 0], {}))
    r, o = frame(f=5, v=2, t=8, gray=0)
    check('VAR_17 his own slot: no ribbon', (rib(o), o[1]['alpha']), ({}, 0))
    r, o = frame(f=3, v=1, t=8, gray=8, fade=0.4)
    check('the panels faded to 0.4 -> alpha 40 (ribbon, numbers)', (rib(o), o[0]['alpha'], o[1]['alpha']),
          ({1: (H.span_frame(6, 0, 1), 3, 40)}, 40, 40))
    r, o = frame(f=3, v=1, t=8, gray=8, fade=float('nan'))
    check('a fade that is no number -> 100', (rib(o), o[0]['alpha']), ({1: (H.span_frame(6, 0, 1), 3, 100)}, 100))
    check('the clips stopped after their goto (+0x9C = 1)',
          [e.mu.mem_read(named[1][k] + 0x9C, 2) == b'\0\1' for k in ('sp', 'fx')] +
          [e.mu.mem_read(g + 0x9C, 2) == b'\0\1' for g in named[1]['g']], [True] * 9)
    check('the next frame sends it again', rib(frame(f=3, v=1, t=8, gray=8)[1]), {1: (H.span_frame(6, 0, 1), 3, 100)})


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
