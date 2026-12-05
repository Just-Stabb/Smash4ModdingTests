#!/usr/bin/env python3
"""Mewtwo's cave as a step of the Cementoss and Greninja executable builds (tools/exe_layout.py, tools/mewtwo_cave.py
`without` / `layer`): every build carries it, its hook once, outermost, in any order and however often they run.

  python3 tools/mewtwo_chain_test.py CEM15.rpx CAVE15_ARGS.txt [--v1 MEWTWO_V1.rpx] [--ui10 UI10.rpx]

CEM15: exe_v46z_gkb21_cem15, CAVE15_ARGS its cave's args (cem16 is built over them: tools/cementoss_cave.py --over);
MEWTWO_V1: mewtwo_v1.zip's cross_f.rpx (cem16 + tools/mewtwo_cave.py); UI10: exe_v46z_ui10 (Greninja's base).
Every executable is made with tools/rpx_patch.py in a temporary directory. Checks:
- Cementoss: cem16 rebuilt over cem15 (--over) carries Mewtwo's cave: its args are cem16's own (--no-mewtwo, the update
  word aside) + Mewtwo's over that; the panel chain Mewtwo -> cem_panel_hook -> Greninja's -> the trait badge -> the
  game's; the file is MEWTWO_V1 byte for byte (and the same file as cem16 --no-mewtwo + mewtwo_cave.py, and as Mewtwo's
  cave first on cem15 then Cementoss's over it);
- re-runs: Cementoss's builder over its own output (--over its own args, or cem16's args without Mewtwo's words) and
  Mewtwo's over it give the same args and the same file (his hook never twice);
- the region moving (tools/exe_layout.py: the table edited as a Cementoss growth would make it, Mewtwo's region moved
  past the last region, the old one RETIRED): his cave rebuilt over the shipped one is at the new place, the old region all zero, his
  hook once, chaining cem_panel_hook; built again: no change;
- Greninja (with UI10): his build carries Mewtwo's cave (chain Mewtwo -> gk_panel -> the trait badge -> the game's), the
  same file as --no-mewtwo + mewtwo_cave.py, and Mewtwo's builder over it changes nothing.
Exits 1 on a failure.
"""
import hashlib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cementoss_cave as C  # noqa: E402
import exe_layout as R  # noqa: E402
import kind_expand as K  # noqa: E402
import mewtwo_cave as M  # noqa: E402

FAILS = []
TD = None


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAILS.append(what)


def sha(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def patch(src, name, args):
    out = os.path.join(TD, name)
    subprocess.run([sys.executable, os.path.join(HERE, 'rpx_patch.py'), src, out] + args, check=True,
                   capture_output=True)
    return out


def write(name, args):
    p = os.path.join(TD, name)
    open(p, 'w').write(' '.join(args) + '\n')
    return p


def wordmap(args):
    return {int(a, 16): int(v, 16) for a, v in (t.split('=') for t in args if '=' in t)}


def cem(rpx, over, mewtwo=True):
    words, info = C.build_all(rpx, over, mewtwo)
    return C.args(info['view'], words, mewtwo), info


def mw(rpx):
    words, info = M.build(K.Image(rpx))
    return M.args(words), info


def chain(rpx):
    return [n for n, _a in R.panel_chain(K.Image(rpx))]


def cementoss_checks(cem15, cave15, v1):
    full, info = cem(cem15, cave15)
    own, _i = cem(cem15, cave15, mewtwo=False)
    new = patch(cem15, 'new16.rpx', full)
    old16 = patch(cem15, 'old16.rpx', own)
    mwa, mwinfo = mw(old16)
    fw, ow, mww = wordmap(full), wordmap(own), wordmap(mwa)
    check('cementoss: the args grow the text to Mewtwo\'s region\'s end', full[:2], R.grow_args(M.GROW))
    check('cementoss: its args = its own (--no-mewtwo) + Mewtwo\'s over them (the update word his)',
          fw, {**ow, **mww})
    check('cementoss: the update word is mw_panel_hook, his header chains cem_panel_hook',
          (fw[R.PANEL_VT], fw[M.HEAD_PREV]), (mwinfo['syms']['mw_panel_hook'], info['syms']['cem_panel_hook']))
    check('cementoss: the panel chain', chain(new), ['mewtwo', 'cementoss', 'greninja', 'trait_badge', 'game'])
    two = patch(old16, 'two.rpx', mwa)
    check('cementoss: one step = cem16 (--no-mewtwo) then mewtwo_cave.py, byte for byte', sha(new), sha(two))
    if v1:
        check('cementoss: cem16 rebuilt with Mewtwo laid over = mewtwo_v1\'s cross_f.rpx byte for byte (%s)'
              % sha(v1)[:8], sha(new), sha(v1))
    # Mewtwo first, then Cementoss
    m15a, _m = mw(cem15)
    m15 = patch(cem15, 'm15.rpx', m15a)
    check('order: Mewtwo\'s cave on cem15 first: the chain', chain(m15),
          ['mewtwo', 'cementoss', 'greninja', 'trait_badge', 'game'])
    o2a, _i = cem(m15, cave15)
    check('order: then Cementoss\'s over it (--over cem15\'s args): the same args', wordmap(o2a), fw)
    o2 = patch(m15, 'o2.rpx', o2a)
    check('order: the same file', sha(o2), sha(new))
    # re-runs
    p_full = write('full.txt', full)
    cur = new
    for i in (1, 2):
        again, _i = cem(cur, p_full)
        check('re-run %d: Cementoss over its own output (--over its own args): the same args' % i, again, full)
        cur = patch(cur, 'again%d.rpx' % i, again)
        check('re-run %d: the same file, the chain unchanged' % i, (sha(cur), chain(cur)),
              (sha(new), ['mewtwo', 'cementoss', 'greninja', 'trait_badge', 'game']))
        m2, m2info = mw(cur)
        check('re-run %d: Mewtwo over it: rebuilt in place, chaining cem_panel_hook' % i,
              (m2info['again'], m2info['prev'], wordmap(m2) == {a: w for a, w in fw.items() if a in wordmap(m2)}),
              (True, info['syms']['cem_panel_hook'], True))
        cur = patch(cur, 'mw%d.rpx' % i, m2)
        check('re-run %d: the same file' % i, sha(cur), sha(new))
    old_over, _i = cem(new, write('own.txt', own))
    check('re-run: Cementoss over its output given its args without Mewtwo\'s words (cem16\'s cave16_args): the '
          'same args', wordmap(old_over), fw)
    return new, info, p_full


def move_checks(new, info, p_full):
    """the region table edited as a Cementoss growth would: Mewtwo's region moved up past the last region (one page
    up while it was the last; past status_trail's since exe_v46z_ui12), the old one retired"""
    saved = (list(R.REGIONS), list(R.RETIRED), M.CAVE, M.GROW, M.HEAD_PREV)
    lo, hi = M.CAVE, M.GROW
    top = R.text_end()
    try:
        R.REGIONS[:] = [r for r in R.REGIONS if r[0] != 'mewtwo'] + [('mewtwo', top, top + 0x1000, 'tools/mewtwo_cave.py',
                                                                      'moved (test)')]
        R.RETIRED[:] = [('mewtwo', lo, hi)]
        R.check()
        M.CAVE, M.GROW = R.span('mewtwo')
        M.HEAD_PREV = M.CAVE + 8
        a, minfo = mw(new)
        moved = patch(new, 'moved.rpx', a)
        img = K.Image(moved)
        check('moved region: the old copy found and rebuilt (again)', minfo['again'], True)
        check('moved region: the header at the new place, chaining cem_panel_hook',
              (img.w(M.CAVE), img.w(M.CAVE + 8), M.home_of(img, img.w(R.PANEL_VT))),
              (M.MAGIC, info['syms']['cem_panel_hook'], (M.CAVE, M.GROW)))
        check('moved region: the old region all zero', [x for x in range(lo, hi, 4) if img.w(x)][:4], [])
        check('moved region: the chain has his hook once', chain(moved),
              ['mewtwo', 'cementoss', 'greninja', 'trait_badge', 'game'])
        b, _b = mw(moved)
        check('moved region: built again, no word changes', {x: w for x, w in wordmap(b).items() if img.w(x) != w}, {})
        c, _ci = cem(moved, p_full)
        check('moved region: Cementoss rebuilt over it (--over the args with his old place): his cave at the new '
              'place, the same file', (sha(patch(moved, 'moved_cem.rpx', c)), chain(moved)),
              (sha(moved), ['mewtwo', 'cementoss', 'greninja', 'trait_badge', 'game']))
    finally:
        R.REGIONS[:], R.RETIRED[:] = saved[0], saved[1]
        M.CAVE, M.GROW, M.HEAD_PREV = saved[2], saved[3], saved[4]


def gk_cli(ui10, *extra):
    """tools/gekkouga_clone_cave.py's output, in its own process (its build monkeypatches weapon_expand's switch parser,
    and the Cementoss builds above leave state its layout asserts against)"""
    r = subprocess.run([sys.executable, os.path.join(HERE, 'gekkouga_clone_cave.py'), '--rpx', ui10] + list(extra),
                       check=True, capture_output=True, text=True)
    return r.stdout


def greninja_checks(ui10):
    full = gk_cli(ui10).split()
    own = gk_cli(ui10, '--no-mewtwo').split()
    gk_panel = int([ln.split()[1] for ln in gk_cli(ui10, '--info').splitlines() if ln.startswith('gk_panel ')][0], 16)
    gk = patch(ui10, 'gk.rpx', full)
    gko = patch(ui10, 'gk_own.rpx', own)
    check('greninja: the args grow the text to Mewtwo\'s region\'s end', full[:2], R.grow_args(M.GROW))
    check('greninja: the panel chain', chain(gk), ['mewtwo', 'greninja', 'trait_badge', 'game'])
    check('greninja: --no-mewtwo: no Mewtwo cave', chain(gko), ['greninja', 'trait_badge', 'game'])
    mwa, _m = mw(gko)
    two = patch(gko, 'gk_two.rpx', mwa)
    check('greninja: one step = --no-mewtwo then mewtwo_cave.py, byte for byte', sha(gk), sha(two))
    again, ainfo = mw(gk)
    check('greninja: Mewtwo over it: rebuilt in place, chaining gk_panel', (ainfo['again'], ainfo['prev']),
          (True, gk_panel))
    check('greninja: and the same file', sha(patch(gk, 'gk_again.rpx', again)), sha(gk))


def main():
    global TD
    args = [a for a in sys.argv[1:]]
    opt = {}
    for k in ('--v1', '--ui10'):
        if k in args:
            i = args.index(k)
            opt[k] = args[i + 1]
            del args[i:i + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    cem15, cave15 = args
    with tempfile.TemporaryDirectory() as td:
        TD = td
        new, info, p_full = cementoss_checks(cem15, cave15, opt.get('--v1'))
        move_checks(new, info, p_full)
        if '--ui10' in opt:
            greninja_checks(opt['--ui10'])
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
