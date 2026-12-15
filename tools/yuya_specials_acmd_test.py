#!/usr/bin/env python3
"""tools/yuya_specials_acmd.py over a tools/yuya_acmd.py output:

  python3 tools/yuya_specials_acmd_test.py BASE/fighter/yuya/script/animcmd

Builds it twice into temporary folders and checks: the same bytes both times; every script of game / effect.bin but
the changed ones BASE's; each changed script ends in one Script_End; the Stand Rush cue on every frame of each window
(yuya.c's frames inside it) in the ground and air side / down game scripts, answered once (World_Stop(30, 4), VAR_30
1); the effect script's flash on VAR_30 1 (and VAR_30 2) on the same frames, the base's own early frames kept; the
command grab's box on the ground only, FRAME(28) - FRAME(30), its radius x --scale; sound / expression / tico untouched.
"""
import filecmp
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import yuya_specials_acmd as Y  # noqa: E402

FAILS = []


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def enc(cmds):
    return b''.join(c.encode() for c in cmds)


def blocks(cmds):
    """{frame: [commands after it]}"""
    out, at = {}, None
    for c in cmds:
        if c.name == 'FRAME':
            at = c.params[0]
            out.setdefault(at, [])
        elif at is not None and c.ident != acmd.END:
            out[at].append(c)
    return out


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    base = sys.argv[1]
    tmp = tempfile.mkdtemp()
    a, b = os.path.join(tmp, 'a'), os.path.join(tmp, 'b')
    Y.build(base, a, 1.15)
    Y.build(base, b, 1.15)
    same = all(filecmp.cmp(os.path.join(a, 'body', f), os.path.join(b, 'body', f), shallow=False)
               for f in ('game.bin', 'effect.bin'))
    check('deterministic: two builds, the same bytes', same)
    changed = {'game': {'standonspecials', 'standonspecialairs', 'standonspeciallw', 'standonspecialairlw',
                        'standonspecialn', 'standonspecialairn'},
               'effect': {'standonspecials', 'standonspecialairs', 'standonspeciallw', 'standonspecialairlw'}}
    files = {}
    for tag in ('game', 'effect'):
        old = acmd.ACMDFile.load(os.path.join(base, 'body', tag + '.bin'))
        new = acmd.ACMDFile.load(os.path.join(a, 'body', tag + '.bin'))
        files[tag] = new
        crcs = {acmd.crc(n) for n in changed[tag]}
        other = [hex(k) for k in old.scripts if k not in crcs and enc(old.scripts[k]) != enc(new.scripts.get(k, []))]
        check('%s.bin: every other script the base\'s (%d)' % (tag, len(old.scripts) - len(crcs)),
              not other and set(new.scripts) == set(old.scripts), ' '.join(other[:5]))
        ends = [n for n in changed[tag] if [c.ident == acmd.END for c in new.scripts[acmd.crc(n)]].count(True) != 1 or
                new.scripts[acmd.crc(n)][-1].ident != acmd.END]
        check('%s.bin: each changed script ends in one Script_End' % tag, not ends, ' '.join(ends))
    for f in ('sound.bin', 'expression.bin', 'motion.mtable'):
        check('body %s untouched' % f, filecmp.cmp(os.path.join(base, 'body', f), os.path.join(a, 'body', f),
                                                     shallow=False))
    tb, ta = os.path.join(base, 'weapon', 'tico'), os.path.join(a, 'weapon', 'tico')
    check('weapon/tico untouched', all(filecmp.cmp(os.path.join(tb, f), os.path.join(ta, f), shallow=False)
                                         for f in os.listdir(tb)))
    eff_base = acmd.ACMDFile.load(os.path.join(base, 'body', 'effect.bin'))
    for names, (lo, hi), ylo, yhi in ((('standonspecials', 'standonspecialairs'), Y.SIDE, 18.0, 44.285),
                                      (('standonspeciallw', 'standonspecialairlw'), Y.DOWN, 26.5, 53.189)):
        for n in names:
            g = blocks(files['game'].scripts[acmd.crc(n)])
            want = [str(c) for c in Y.when(Y.VAR_30, -1.0, [Y.C('World_Stop', 30, 4), Y.C('SET_FLOAT', 1.0, Y.VAR_30)])]
            frames = sorted(g)
            good = frames == [float(x) for x in range(lo, hi + 1)] and all([str(c) for c in g[f]] == want for f in frames)
            check('game %s: the cue (VAR_30 -1 -> World_Stop(30, 4), VAR_30 1) on frames %d - %d' % (n, lo, hi), good,
                  str(frames[:3]))
            check('game %s: the window covers yuya.c\'s %g - %g and the frame after' % (n, ylo, yhi),
                  lo <= int(ylo + 0.999) and hi >= int(yhi) + 2)
            e = files['effect'].scripts[acmd.crc(n)]
            eb = blocks(e)
            flash = all(len(eb[float(f)]) == 4 and eb[float(f)][0].name == 'Float_Var_Compare' and
                        eb[float(f)][0].params[2] == 1.0 and eb[float(f)][2].params[0] == Y.FLASH and
                        eb[float(f)][2].params[1] == Y.FLASH_BONE and eb[float(f)][3].params[0] == 2.0
                        for f in range(lo, hi + 1))
            check('effect %s: the flash (0x%X on joint %d) and VAR_30 2 on VAR_30 1, every window frame' %
                  (n, Y.FLASH, Y.FLASH_BONE), flash)
            early = [str(c) for c in Y.frames_before(eff_base.scripts.get(acmd.crc(n), []), lo)]
            check('effect %s: the base\'s early frames kept in front (%d commands)' % (n, len(early)),
                  [str(c) for c in e[:len(early)]] == early)
    gn = files['game'].scripts[acmd.crc('standonspecialn')]
    ga = files['game'].scripts[acmd.crc('standonspecialairn')]
    grab = [c for c in gn if c.name == 'Grab_Collision2']
    bn = blocks(gn)
    check('game standonspecialn: one Grab_Collision2 at FRAME(28), removed at FRAME(30)',
          len(grab) == 1 and grab[0] in bn[28.0] and [c.name for c in bn[30.0]] == ['Remove_All_Grab_Collisions'])
    g = grab[0].params if grab else [0] * 9
    check('the grab box: bone 0, radius 4.64 x 1.15 = 5.34, (0, 10.19, 18.62), capture 0x3F, ground and air mask 3',
          g[:2] == [0, 0] and all(abs(u - v) < 1e-4 for u, v in zip(g[2:6], (5.34, 0.0, 10.19, 18.62))) and
          g[6:8] == [0x3F, 3], str(g))
    check('game standonspecialn: Rosalina\'s frame flags kept (7, 10)', [c.name for c in bn[7.0]] == ['ON_FLAG'] and
          [c.name for c in bn[10.0]] == ['ON_FLAG'])
    check('game standonspecialairn: its own script, no grab box', not any(c.name in ('Grab_Collision2', 'JUMP')
                                                                        for c in ga))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
