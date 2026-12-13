#!/usr/bin/env python3
"""Tests tools/kirby_copy_more_cave.py's patch in unicorn, with the executables' own code (the vanilla code around each
hook and every older cave's stub it meets on the way run as they are).

  python3 tools/kirby_copy_more_test.py PATCHED.rpx ORIGINAL.rpx

ORIGINAL is the executable the cave was laid on (Incineroar v3's 4edb0479, with or without caves built after it). Run
with ORIGINAL twice, it fails (the old executable refuses Incineroar); with the patched one it passes:
- the region free in ORIGINAL, the hooked words kirby_cem_copy_cave.py's bl (or vanilla), no branch into them;
- the only words that differ: the region, the two hooks, the copy list's new row and end mark (no word rewritten by a
  relocation); a second run of the builder on PATCHED prints nothing;
- copy_grant (0x02EFCDA4 - 0x02EFCDD0, then its store 0x02EFCEE0 - 0x02EFCEE8), kinds 0 - 0x50: Incineroar (0x43)
  granted as Bowser's copy (r28 = 0xF, int 0x100000A4 = 0xF, the marker 0x100000A0 = 0x43); every other kind exactly
  as in ORIGINAL (Giga Mac and Cementoss included);
- the copy-resource loader (0x030C46A8 - its bound), the names its slot reads (the motion folder, r10 its first byte;
  the hat), its other user and the release: 0x43 passes as 0xF with "gaogaen" / "gaogaencap"; every other kind's as
  in ORIGINAL (Cementoss's "cementoss" / "cementosscap" too);
- the Kirby-copy voice bank (0x030C0FF0 - ): 0x43's loads (snd_se_vc_Kirby_copy_Gaogaen); every other kind as in
  ORIGINAL.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kirby_cem_copy_test as T  # noqa: E402
import kirby_copy_more_cave as M  # noqa: E402
import gigamac_copy_cave as G  # noqa: E402
import kind_expand as K  # noqa: E402
from kirby_copy_new_test import Img, reloc_clashes, bl_target  # noqa: E402

FAIL = []


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAIL.append(what)


def voice(mu, k):
    return T.run(mu, 0x030C0FF0, {0x030C1000, 0x030C104C}, {29: k}) == 0x030C1000


def main():
    new, old = Img(sys.argv[1]), Img(sys.argv[2])

    def ow(a):
        try:
            return old.w(a)
        except KeyError:
            return 0
    # ---- the original
    for at, orig, text in M.HOOKS:
        w = old.w(at)
        check('original 0x%08X `%s` or kirby_cem_copy_cave.py\'s bl' % (at, text), w == orig or (w >> 26, w & 3) ==
              (18, 1), True)
    check('region 0x%08X - 0x%08X free in the original' % (M.CAVE, M.LIMIT),
          [hex(a) for a in range(M.CAVE, M.LIMIT, 4) if ow(a)][:1], [])
    into = []
    for at, _o, _t in M.HOOKS:
        for a in range(at - 0x8000, at + 0x8000, 4):
            try:
                w = old.w(a)
            except KeyError:
                continue
            op = w >> 26
            if op == 18 and not w & 2 and not w & 1 and bl_target(a, w) == at:
                into.append(hex(a))
            if op == 16 and not w & 2 and a + (((w & 0xFFFC) ^ 0x8000) - 0x8000) == at:
                into.append(hex(a))
    check('no branch into a hooked word', into, [])
    # ---- what changed
    changed = []
    for (b, d), (b2, d2) in zip(new.segs, old.segs):
        assert b == b2
        for o in range(0, min(len(d), len(d2)), 4):
            if d[o:o + 4] != d2[o:o + 4]:
                changed.append(b + o)
        for o in range(len(d2), len(d), 4):
            if d[o:o + 4] != b'\0\0\0\0':
                changed.append(b + o)
    rows0 = G.rows(old.w)
    end = G.LIST_AT + 16 * len(rows0)
    allowed = {at for at, _o, _t in M.HOOKS} | set(range(end, end + 20, 4))
    check('only the region, the two hooks and the copy list\'s new row / end mark changed',
          [hex(a) for a in changed if a not in allowed and not M.CAVE <= a < M.LIMIT], [])
    check('both hooks and the row changed', sorted(hex(a) for a in allowed if a not in changed and a != end + 16
                                                   and new.w(a) != 0), [])
    check('no word the build changed is rewritten by a relocation', reloc_clashes(new, old), [])
    check('the copy list: the original\'s rows, then Incineroar\'s (0x43 -> 0xF, marker 0x43, his voice), then the end',
          (G.rows(new.w), new.w(end + 16)), (rows0 + [M.ROW], 0xFFFFFFFF))
    check('a second run on the patched executable prints nothing', M.args(K.Image(sys.argv[1]).w), [])
    # ---- behaviour, new against old
    mn, mo = T.emu(new), T.emu(old)
    bad = []
    for k in range(0x51):
        gn, go = T.grant(mn, k), T.grant(mo, k)
        if k == M.KIND:
            check('copy_grant: Incineroar granted as Bowser\'s copy (r28 0xF, LR saved, marker 0x43, kind 0xF)', gn,
                  ('granted', 0xF, True, '0x43', '0xf'))
            print('     (original: %r)' % (go,))
        elif gn != go:
            bad.append((hex(k), gn, go))
    check('copy_grant: every other kind 0 - 0x50 as in the original', bad, [])
    bad = []
    for k in range(0x51):
        rn, ro = T.resources(mn, new, k), T.resources(mo, old, k)
        if k == M.KIND:
            check('copy resources: Incineroar\'s slot loads as 0xF, motion/gaogaenbody, model/gaogaencap; other user / '
                  'release 0xF', rn, [0x030C46D0, 0xF, 0x030C471C, 'gaogaen', ord('g'), 0x030C4840, 'gaogaencap',
                                      0x030C5274, 0xF, 0x030C5BE4, 0xF])
            print('     (original: %r)' % (ro,))
        elif rn != ro:
            bad.append((hex(k), rn, ro))
        if k == 0x48:
            check('Cementoss\'s slot: still "cementoss" / "cementosscap"', (rn[3], rn[6]),
                  ('cementoss', 'cementosscap'))
    check('copy resources: every other kind 0 - 0x50 as in the original', bad, [])
    vn = {k: voice(mn, k) for k in range(0x51)}
    vo = {k: voice(mo, k) for k in range(0x51)}
    check('Kirby-copy voice bank: kind 0x43\'s loads (snd_se_vc_Kirby_copy_Gaogaen); not before',
          (vn[M.KIND], vo[M.KIND]), (True, False))
    check('Kirby-copy voice bank: every other kind as in the original', [hex(k) for k in vn
                                                                       if k != M.KIND and vn[k] != vo[k]], [])
    print('%d failures' % len(FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
