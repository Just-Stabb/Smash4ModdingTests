#!/usr/bin/env python3
"""Yuya's ACMD changes for package 1219p (requests 2026-12-19; fighters/yuya/README.md "1219p"):

Body game.bin
- **Jab hitstun** (attack11, Stand off; the Stand-off dash attack plays it too): its box becomes Extra_Special_Hitbox
  (the same 41 parameters) with HitstunMul JAB_STUN 1.5: about 12 -> 18 frames (set knockback 29.9 at weight 100);
  the knockback is kept.
- **The autocombo's smash** (attacks4): its stun block tests VAR_20 == 0.4 (yuya.c yy_ac_kb_smash) and sets x 3.75
  (yy_ac_stun_smash): 0.4 x the knockback, 1.5 x the smash's own hitstun (tools/yuya_autocombo_acmd.py STUN).
- **Stand-on neutral special's final hit** (standonspecialnhit, the throw: Throw_Specifier 0): KBG 100 -> 130
  (tools/yuya_followups_acmd.py G1_THROW_KBG).

Highway Star's game.bin
- **Jab hitstun** (attack11, Stand on): Extra_Special_Hitbox, HitstunMul 1.5 (Extra hitboxes' extras work on articles:
  tools/yuya_upb_cap.py's launchers).
- **Down tilt** (attacklw3, Stand on, the autocombo's step 2): both boxes 9 % -> 5 %, angle 77 -> 85, KBG 95 -> 30,
  BKB 62 -> 50: knockback 56 at 0 %, 71 at 100 %, 78 at 150 % (weight 100; it was 86 / 159 / 194), never tumbling
  below 80 until past 150 %, up every time.
- **Stand-on up special** (specialhi / hsspecialairhi): the hit (FRAME 19) inside Float_Var_Compare(VAR_4 > 0.5):
  only after the launch (tico.c yy_hi_live), so the charge can hold the pair on frame 20 (tico.c yy_hi_pre_last).

Highway Star's effect.bin
- specialhi / hsspecialairhi: the sword trail from FRAME 21 (20 before): the charge's pose on 20 doesn't start it,
  the launch (a change to frame 20 playing on) does a frame later.

Both effect.bin files
- **The onomatopoeia and the Stand Rush flash** (Graphic_Effect2 0x34A002C / 0x34A003B / 0x34A003C / 0x34A003D on bone
  0 with Terminate 0): Terminate 0 places on the world axes (X along the facing, Y up, Z the depth: README 1219o
  "Cause"), and their forward offset was in Z: it goes to X (X = the old Z, Z = 0; tools/yuya_fx.py now writes them
  so).

  python3 -I tools/yuya_1219p_acmd.py BODY_GAME BODY_EFFECT TICO_GAME TICO_EFFECT OUT_DIR
  python3 -I tools/yuya_1219p_acmd.py --check BODY_GAME BODY_EFFECT TICO_GAME TICO_EFFECT   (exit 1 unless all there)
  python3 -I tools/yuya_1219p_acmd.py --table       (the knockback numbers)

OUT_DIR gets body/game.bin, body/effect.bin, tico/game.bin, tico/effect.bin. A change already made is left as it is
(the tool can run over its own output).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import yuya_autocombo_acmd as AC  # noqa: E402
import yuya_followups_acmd as FU  # noqa: E402

COMPARE = acmd.BY_NAME['float_var_compare']
TRUE = acmd.BY_NAME_SIZE[('true', 2)]
FRAME = acmd.BY_NAME['frame']
HIT = acmd.BY_NAME_SIZE[('special_hitbox', 42)]
EXTRA_HIT = acmd.BY_NAME_SIZE[('extra_special_hitbox', 48)]
JAB_STUN = 1.5
JAB_SCRIPTS = ('attack11',)
DTILT = 'attacklw3'
DTILT_OLD = dict(dmg=9.0, angle=77, kbg=95, bkb=62)
DTILT_NEW = dict(dmg=5.0, angle=85, kbg=30, bkb=50)
THROW = 'standonspecialnhit'
THROW_KBG_OLD, THROW_KBG = 100, FU.G1_THROW_KBG
UPB = ('specialhi', 'hsspecialairhi')
UPB_VAR = 0x0F000304             # Highway Star's VAR_4: 1 from the launch (tico.c yy_hi_live)
UPB_HIT_F = 19.0
UPB_GLOW_OLD, UPB_GLOW_F = 20.0, 21.0
PLACE_IDS = (0x34A002C, 0x34A003B, 0x34A003C, 0x34A003D)   # the Stand Rush flash, the onomatopoeia (yuya_fx.py)


def get(f, n):
    return f.scripts[acmd.crc(n)]


# ---------------------------------------------------------------- the knockback (Smash 4's formula)
def kb(dmg, kbg, bkb, pct, weight=100.0, rm=1.0, pre=0.0):
    """knockback of a dmg % hit with kbg / bkb at pct % before it (pre: more % dealt before the hit, a grab's pummels)"""
    p = pct + pre + dmg
    return (((p / 10.0 + p * dmg / 20.0) * 200.0 / (weight + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb) * rm


def set_kb(fkb, kbg, bkb, weight=100.0):
    return ((fkb * 10.0 / 20.0 + 1.0) * 200.0 / (weight + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def table():
    o, n = DTILT_OLD, DTILT_NEW
    rows = ['Highway Star down tilt (weight 100): %% before -> knockback (%g %%, KBG %d, BKB %d -> %g %%, KBG %d, BKB %d; '
            'tumble at 80; the autocombo x 0.75 knockback, x 0.4 damage)' % (o['dmg'], o['kbg'], o['bkb'], n['dmg'],
                                                                           n['kbg'], n['bkb'])]
    for pct in (0.0, 50.0, 100.0, 150.0):
        a, b = kb(o['dmg'], o['kbg'], o['bkb'], pct), kb(n['dmg'], n['kbg'], n['bkb'], pct)
        rows.append('  %5.0f %%: %6.1f -> %6.1f (hitstun %2.0f -> %2.0f frames; autocombo %5.1f)' % (
            pct, a, b, a * 0.4, b * 0.4, kb(n['dmg'], n['kbg'], n['bkb'], pct) * 0.75))
    rows.append('Stand-on neutral special throw (3 %%, BKB 70, the pre-hits\' 23.5 %% first): KBG %d -> %d' % (
        THROW_KBG_OLD, THROW_KBG))
    for pct in (0.0, 50.0, 100.0, 150.0):
        rows.append('  %5.0f %%: %6.1f -> %6.1f' % (pct, kb(3.0, THROW_KBG_OLD, 70, pct, pre=23.5),
                                                   kb(3.0, THROW_KBG, 70, pct, pre=23.5)))
    j = set_kb(15, 100, 0)
    rows.append('Jab (set knockback FKB 15, KBG 100, BKB 0): knockback %.1f, hitstun %.1f -> %.1f frames (x %g)' % (
        j, j * 0.4, j * 0.4 * JAB_STUN, JAB_STUN))
    rows.append('Stand-off autocombo forward smash (13 %, KBG 105, BKB 30; x 0.5 / x 2.4 -> x 0.4 / x 3.75):')
    for pct in (0.0, 50.0, 100.0):
        full = kb(13.0, 105, 30, pct)
        rows.append('  %5.0f %%: own %5.1f (hitstun %4.1f); knockback %5.1f -> %5.1f, hitstun %4.1f -> %4.1f' % (
            pct, full, full * 0.4, full * 0.5, full * 0.4, full * 0.5 * 0.4 * 2.4, full * 0.4 * 0.4 * 3.75))
    return rows


# ---------------------------------------------------------------- the changes
def boxes(sc):
    return [c for c in sc if c.name in AC.HIT_NAMES]


def jab_stun(sc):
    out = []
    for c in sc:
        if c.ident == HIT:
            c = acmd.Command(EXTRA_HIT, list(c.params) + [JAB_STUN, 0.0, 0, 0.0, 0, 0.0])
        out.append(c)
    sc[:] = out


def jab_stun_ok(sc):
    bs = boxes(sc)
    return len(bs) == 1 and bs[0].ident == EXTRA_HIT and abs(float(bs[0].params[41]) - JAB_STUN) < 1e-6 and \
        all(float(x) == 0 for x in bs[0].params[42:47])


def dtilt(sc):
    for c in boxes(sc):
        p = c.params
        if float(p[3]) == DTILT_OLD['dmg'] and int(p[4]) == DTILT_OLD['angle']:
            p[3], p[4], p[5], p[7] = DTILT_NEW['dmg'], DTILT_NEW['angle'], DTILT_NEW['kbg'], DTILT_NEW['bkb']


def dtilt_ok(sc):
    bs = boxes(sc)
    return len(bs) == 2 and all((float(c.params[3]), int(c.params[4]), int(c.params[5]), int(c.params[7])) ==
                                (DTILT_NEW['dmg'], DTILT_NEW['angle'], DTILT_NEW['kbg'], DTILT_NEW['bkb'])
                                for c in bs)


def throws(sc):
    return [c for c in sc if c.name == 'Throw_Specifier' and int(c.params[0]) == 0]


def throw(sc):
    t, = throws(sc)
    if int(t.params[4]) == THROW_KBG_OLD:
        t.params[4] = THROW_KBG


def throw_ok(sc):
    t = throws(sc)
    return len(t) == 1 and int(t[0].params[4]) == THROW_KBG and float(t[0].params[2]) == 3.0 and \
        int(t[0].params[6]) == 70


def upb_gate(sc):
    """FRAME(19) Special_Hitbox -> FRAME(19) Float_Var_Compare(VAR_4 > 0.5) True{Special_Hitbox}"""
    if upb_gate_ok(sc):
        return
    out, i = [], 0
    while i < len(sc):
        c = sc[i]
        out.append(c)
        if c.ident == FRAME and float(c.params[0]) == UPB_HIT_F and i + 1 < len(sc) and sc[i + 1].ident == HIT:
            hit = sc[i + 1]
            out += [acmd.Command(COMPARE, [UPB_VAR, 5, 0.5]), acmd.Command(TRUE, [2 + hit.info['size']]), hit]
            i += 2
            continue
        i += 1
    sc[:] = out


def upb_gate_ok(sc):
    for i, c in enumerate(sc):
        if c.ident == HIT:
            return i >= 3 and sc[i - 1].ident == TRUE and int(sc[i - 1].params[0]) == 2 + c.info['size'] and \
                sc[i - 2].ident == COMPARE and list(sc[i - 2].params) == [UPB_VAR, 5, 0.5] and \
                sc[i - 3].ident == FRAME and float(sc[i - 3].params[0]) == UPB_HIT_F
    return False


def glow_frames(sc):
    return [float(sc[i - 1].params[0]) for i, c in enumerate(sc) if c.name == 'Sword_Glow' and i and
            sc[i - 1].ident == FRAME]


def upb_glow(sc):
    for i, c in enumerate(sc):
        if c.name == 'Sword_Glow' and i and sc[i - 1].ident == FRAME and float(sc[i - 1].params[0]) == UPB_GLOW_OLD:
            sc[i - 1].params[0] = UPB_GLOW_F


def upb_glow_ok(sc):
    return glow_frames(sc) == [UPB_GLOW_F]


def place_calls(f):
    return [(h, c) for h, sc in f.scripts.items() for c in sc if c.name == 'Graphic_Effect2' and
            c.params[0] in PLACE_IDS and int(c.params[1]) == 0 and int(c.params[15]) == 0]


def place(f):
    n = 0
    for _h, c in place_calls(f):
        p = c.params
        if float(p[2]) == 0 and float(p[4]) != 0:
            p[2], p[4] = p[4], 0.0
            n += 1
    return n


def place_ok(f):
    cs = place_calls(f)
    return bool(cs) and all(float(c.params[4]) == 0 for _h, c in cs)


def check(bg, be, tg, te):
    rows = [('body attack11: Extra_Special_Hitbox HitstunMul %g' % JAB_STUN, jab_stun_ok(get(bg, 'attack11'))),
            ('tico attack11: Extra_Special_Hitbox HitstunMul %g' % JAB_STUN, jab_stun_ok(get(tg, 'attack11'))),
            ('body attacks4: the autocombo smash VAR_20 == %g -> x %g' % AC.STUN['attacks4'],
             AC.stun_ok(get(bg, 'attacks4'), 'attacks4')),
            ('body attacks3: the autocombo tilt VAR_20 == %g -> x %g (kept)' % AC.STUN['attacks3'],
             AC.stun_ok(get(bg, 'attacks3'), 'attacks3')),
            ('body %s: the throw KBG %d' % (THROW, THROW_KBG), throw_ok(get(bg, THROW))),
            ('tico %s: both boxes %g %%, angle %d, KBG %d, BKB %d' % ((DTILT,) + tuple(DTILT_NEW.values())),
             dtilt_ok(get(tg, DTILT)))]
    rows += [('tico game %s: the hit only from the launch (VAR_4 > 0.5)' % n, upb_gate_ok(get(tg, n))) for n in UPB]
    rows += [('tico effect %s: the sword trail from FRAME %g' % (n, UPB_GLOW_F), upb_glow_ok(get(te, n)))
             for n in UPB]
    rows += [('%s effect: %d onomatopoeia / Rush flash calls (bone 0, Terminate 0), the forward offset in X' % (
        k, len(place_calls(f))), place_ok(f)) for k, f in (('body', be), ('tico', te))]
    return rows


def main():
    a = sys.argv[1:]
    if a and a[0] == '--table':
        print('\n'.join(table()))
        return 0
    if a and a[0] == '--check':
        rows = check(*[acmd.ACMDFile.load(x) for x in a[1:5]])
        for what, good in rows:
            print('%s %s' % ('ok  ' if good else 'FAIL', what))
        return 0 if all(g for _w, g in rows) else 1
    if len(a) != 5:
        print(__doc__)
        return 1
    bg, be, tg, te = [acmd.ACMDFile.load(x) for x in a[:4]]
    for f in (bg, tg):
        if not jab_stun_ok(get(f, 'attack11')):
            jab_stun(get(f, 'attack11'))
    AC.stun(get(bg, 'attacks4'), 'attacks4')
    throw(get(bg, THROW))
    dtilt(get(tg, DTILT))
    for n in UPB:
        upb_gate(get(tg, n))
        upb_glow(get(te, n))
    moved = place(be), place(te)
    out = a[4]
    for d in ('body', 'tico'):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    paths = [os.path.join(out, 'body', 'game.bin'), os.path.join(out, 'body', 'effect.bin'),
             os.path.join(out, 'tico', 'game.bin'), os.path.join(out, 'tico', 'effect.bin')]
    for f, p in zip((bg, be, tg, te), paths):
        f.save(p)
    bad = [w for w, g in check(*[acmd.ACMDFile.load(p) for p in paths]) if not g]
    assert not bad, bad
    print('written %s (effect calls moved: body %d, tico %d)' % (', '.join(paths), moved[0], moved[1]))
    print('\n'.join(table()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
