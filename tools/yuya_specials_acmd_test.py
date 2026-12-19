#!/usr/bin/env python3
"""tools/yuya_specials_acmd.py over a tools/yuya_acmd.py output:

  python3 tools/yuya_specials_acmd_test.py BASE/fighter/yuya/script/animcmd [P220DEC yuya_motions.json]

Builds it twice into temporary folders and checks: the same bytes both times; every script of game / effect.bin but
the changed ones BASE's; each changed script ends in one Script_End; the Stand Rush cue on every frame of each window
(yuya.c's frames inside it) in the ground and air side / down game scripts, answered once (World_Stop(30, 4), VAR_30
1); the effect script's flash on VAR_30 1 (and VAR_30 2) on the same frames, the base's own early frames kept; the
command grab's box on the ground only, FRAME(28) - FRAME(30), its radius x --scale; sound / expression / tico untouched.
With ASBR's data folder and yuya_motions.json (the Stand-off footprints): the body files the same bytes as without them
(Stand on unchanged); Highway Star's game.bin changed in the four carrier scripts only, his other files untouched; every
footprint hit on his bone 0, shield damage 0, not reflectable / absorbable, kick type and sound; the neutral's carrier
hits on the frames of ASBR's ATKHITs (the table) and inside Yuya's release motion; the neutral's hits never reflectable /
absorbable (the user); the side special's five hits as 4fgm_skl_spa02_bullet gives them (SPA02_HITS: frames, damage,
knockback, the OBBs' sphere / capsule turned by RotPitch).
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


def standoff(base, a, tmp, asbr, motions):
    c, d = os.path.join(tmp, 'c'), os.path.join(tmp, 'd')
    Y.build(base, c, 1.15, asbr, motions)
    Y.build(base, d, 1.15, asbr, motions)
    check('Stand off: deterministic (Highway Star\'s game.bin, two builds)',
          filecmp.cmp(os.path.join(c, 'weapon', 'tico', 'game.bin'), os.path.join(d, 'weapon', 'tico', 'game.bin'),
                      shallow=False))
    check('Stand off: every body file the same bytes as without the footprints (Stand on unchanged)',
          all(filecmp.cmp(os.path.join(a, 'body', f), os.path.join(c, 'body', f), shallow=False)
              for f in os.listdir(os.path.join(a, 'body'))))
    tb, tc = os.path.join(base, 'weapon', 'tico'), os.path.join(c, 'weapon', 'tico')
    check('Stand off: Highway Star\'s other files untouched', all(
        filecmp.cmp(os.path.join(tb, f), os.path.join(tc, f), shallow=False) for f in os.listdir(tb) if f != 'game.bin'))
    old = acmd.ACMDFile.load(os.path.join(tb, 'game.bin'))
    new = acmd.ACMDFile.load(os.path.join(tc, 'game.bin'))
    names = [n for n, _r, _a in Y.FOOT_N] + [Y.FOOT_S]
    crcs = {acmd.crc(n) for n in names}
    other = [hex(k) for k in old.scripts if k not in crcs and enc(old.scripts[k]) != enc(new.scripts[k])]
    check('Stand off: tico game.bin changed in %s only' % ' / '.join(names),
          not other and set(new.scripts) == set(old.scripts) and all(enc(old.scripts[k]) != enc(new.scripts[k])
                                                                    for k in crcs), ' '.join(other[:5]))
    _f, rows = Y.foot_scripts(asbr, motions)
    import yuya_acmd as YA
    _d, body, _t = YA.records(motions)
    for name, rec, _angle in Y.FOOT_N:
        sc = new.scripts[acmd.crc(name)]
        hits = [c for c in sc if c.name in ('Special_Hitbox', 'Extended_Special_Hitbox')]
        good = hits and all(h.params[2] == 0 and h.params[18] == 0 and h.params[29] == 0 and h.params[30] == 0 and
                            h.params[23] == Y.KICK_REGION and h.params[20] == Y.KICK_SFX for h in hits)
        check('%s: %d footprint hits on bone 0, shield 0, not reflectable / absorbable, kick' % (name, len(hits)),
              bool(good))
        check('%s: the neutral stays unreflectable and unabsorbable (the user): Reflectable 0, Absorbable 0 on all %d '
              'hits, Highway Star\'s article attacks (no projectile)' % (name, len(hits)),
              bool(hits) and all(h.params[29] == 0 and h.params[30] == 0 for h in hits))
        bl = blocks(sc)
        want = sorted({float(int(r['frames'].split('-')[0]) - 1) for r in rows if r['script'] == name})
        on = sorted(f for f, cs in bl.items() if any('Hitbox' in c.name and 'Remove' not in c.name for c in cs))
        check('%s: hits come on at the frames of ASBR\'s ATKHITs (%s)' % (name, ' '.join('%g' % (f + 1) for f in on)),
              on == want and max(bl) < body[rec]['frames'])
    sc = new.scripts[acmd.crc(Y.FOOT_S)]
    st = blocks(sc)
    kinds = ('Special_Hitbox', 'Extended_Special_Hitbox')
    on = sorted(f + 1 for f, cs in st.items() if any(c.name in kinds for c in cs))
    off = sorted(f + 1 for f, cs in st.items() if any(c.name == 'Remove_All_Hitboxes' for c in cs))
    hits = [c for c in sc if c.name in kinds]
    frames = Y.spa02_frames()
    check('%s: five hits on %s (spa02: 5 ticks to appear, 2 a hit, a tick 2 frames), each live %d frames (to %g), '
          'lasting %d (tico.c yy_fs_life 30)' % (Y.FOOT_S, frames, Y.spa02_live(), off[-1] - 1 if off else -1,
                                                  Y.spa02_life()),
          frames == [10, 14, 18, 22, 26] and on == [float(f) for f in frames] and
          off == [float(f + Y.spa02_live()) for f in frames] and Y.spa02_life() == 30, str((on, off)))
    v = [(h.params[3], h.params[4], h.params[5], h.params[6], h.params[7], h.params[19]) for h in hits]
    check('%s: Amount 8 x 0.4 = 3%% each; RUSH 361 KBG 100 set 25 four times, SMASH (1.2, 1.5) 51 deg BKB 55 KBG 105 '
          'last (Strength High: KBG 105, sound level 2)' % Y.FOOT_S,
          v == [(3.0, 361, 100, 25, 0, 2)] * 4 + [(3.0, 51, 105, 0, 55, 2)], str(v))
    g = [(h.name, h.params[8], tuple(h.params[9:12]), tuple(h.params[40:43]) if len(h.params) > 41 else None)
         for h in hits]
    want = [('Special_Hitbox', 3.68, (0.0, 14.1, -5.13), None)] + \
        [('Extended_Special_Hitbox', 3.16, (0.0, 2.97, -1.08), (0.0, 15.82, -5.76))] * 4
    check('%s: hit 1 a sphere r 3.68 (OBB half 40 / 25 / 50 at Z 150), 14.1 up 5.13 back; 2 - 5 a capsule r 3.16 '
          '(half 40 / 25 / 100 at Z 100) from 2.97 up to 15.82 up, leaning back 20 (RotPitch -20)' % Y.FOOT_S,
          len(g) == 5 and all(a[0] == b[0] and abs(a[1] - b[1]) < 1e-3 and
                              all(abs(x - y) < 1e-3 for x, y in zip(a[2], b[2])) and
                              (a[3] is None) == (b[3] is None) and
                              (a[3] is None or all(abs(x - y) < 1e-3 for x, y in zip(a[3], b[3])))
                              for a, b in zip(g, want)), str(g))
    check('%s: bone 0, shield 0, not reflectable / absorbable, kick' % Y.FOOT_S,
          all(h.params[2] == 0 and h.params[18] == 0 and h.params[29] == 0 and h.params[30] == 0 and
              h.params[23] == Y.KICK_REGION for h in hits))


def main():
    if len(sys.argv) not in (2, 4):
        raise SystemExit(__doc__)
    base = sys.argv[1]
    tmp = tempfile.mkdtemp()
    a, b = os.path.join(tmp, 'a'), os.path.join(tmp, 'b')
    Y.build(base, a, 1.15)
    Y.build(base, b, 1.15)
    if len(sys.argv) == 4:
        standoff(base, a, tmp, *sys.argv[2:])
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
                                      (('standonspeciallw', 'standonspecialairlw'), Y.DOWN, 17.5, 53.189)):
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
    check('the grab box: bone 0, radius 4.64 x 1.5 (GRAB_R_MUL) x 1.15 = 8.0, (0, 10.19, 18.62), capture 0x3F, ground and air mask 3',
          g[:2] == [0, 0] and all(abs(u - v) < 1e-4 for u, v in zip(g[2:6], (8.0, 0.0, 10.19, 18.62))) and
          g[6:8] == [0x3F, 3], str(g))
    check('game standonspecialn: Rosalina\'s frame flags kept (7, 10)', [c.name for c in bn[7.0]] == ['ON_FLAG'] and
          [c.name for c in bn[10.0]] == ['ON_FLAG'])
    check('game standonspecialairn: its own script, no grab box', not any(c.name in ('Grab_Collision2', 'JUMP')
                                                                        for c in ga))
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
