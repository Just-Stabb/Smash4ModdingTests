#!/usr/bin/env python3
"""Yuya's game-script changes for the autocombo request (2026-12-19; fighters/yuya/README.md "Autocombo, shield
chains, Mario's jab, the dash"):

- **Jab 1 like Mario's** (Smash 4's vanilla mario body game.bin, attack11: 2.5 % x 3 boxes, angle 361 / 361 / 80, KBG
  100, FKB 15 / 10 / 15, BKB 0): Yuya's (body attack11, Stand off) and Highway Star's (tico attack11, Stand on) one
  box each takes Mario's main box's knockback: angle 361, KBG 100, FKB 15, BKB 0 (set knockback, the same at every
  %); their own damage kept (8.5 % / 6 %).
- **Up air** (body attackairhi, Captain Falcon's down air flipped): no sideways sourspot. Its box 1 (bone 9, angle
  361 BKB 40) takes box 0's values (angle 90, BKB 10; both 14 %, KBG 100): the move sends up wherever it hits; both
  boxes keep their places and sizes (the reach). tools/yuya_borrow.py MOVES body_uair `retune` holds the same.
- **Back air** (body attackairb, Donkey Kong's): slightly weaker. The clean hit (frame 7, three boxes) 13 % KBG 97 ->
  12 % KBG 92, the late hit (frame 9) 8 % KBG 100 -> 7 % KBG 95; BKB, angles, sizes kept (MOVES body_bair `retune`).
- **The autocombo's hitstun** (body attacks3 / attacks4, the Stand-off steps 2 and 3): right after each hit frame's
  boxes, `Float_Var_Compare(VAR_20 == AC_KB) True { SET_FLOAT(AC_STUN, LASTHIT_HITSTUN_MUL) }`. Yuya's MSC
  (yuya.c yy_chain_shift) sets VAR_20 = yy_ac_kb() 0.5 on an autocombo tilt / smash only (the chain's 0.6, or 0, on any
  other), and the chain prologue already sets REACTION_MUL from it: half the knockback, and with this x 2.4 hitstun,
  so the step's hitstun is 1.2 x the move's own (the next step still connects: the uncharged neutral special's first
  hit is 24 frames after the smash). LASTHIT_HITSTUN_MUL (0x0F000052, tools/position_vars_cave.py) is remembered for
  the rest of the move (every hit landing after it); writing it also multiplies the last fighter hit's hitstun left
  (the previous step's victim, whose hitstun the new hit replaces on the same frame). It counts Yuya's own hits only
  (the hook looks for the attacker among the fighters' attack records): Highway Star's Stand-on steps take a smaller
  knockback cut instead (tico.c yy_ac_kb 0.75).
  1219p (request 2026-12-19, "make Yuya's autocombo forward smash have 1.5x hitstun from normal and even deal less
  knockback"): the smash's own values: VAR_20 == 0.4 (yuya.c yy_ac_kb_smash) -> x 3.75 (yy_ac_stun_smash): 0.4 x 3.75 =
  1.5 x the smash's own hitstun. The tilt (attacks3) keeps 0.5 / x 2.4 (STUN). A script with the old values is
  brought to its own (the tool can run over 1219n's output).

  python3 -I tools/yuya_autocombo_acmd.py BODY_GAME TICO_GAME OUT_BODY_GAME OUT_TICO_GAME
  python3 -I tools/yuya_autocombo_acmd.py --check BODY_GAME TICO_GAME     (exit 1 unless every change is there)

A script already changed is left as it is (the tool can run over its own output).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402

COMPARE = acmd.BY_NAME['float_var_compare']
TRUE = acmd.BY_NAME_SIZE[('true', 2)]
SET_FLOAT = acmd.BY_NAME['set_float']
BODY_VAR = 0x0F000314            # Yuya's VAR_20: the chain / autocombo knockback multiplier
LASTHIT_HITSTUN_MUL = 0x0F000052
AC_KB = 0.5                      # yuya.c yy_ac_kb()
AC_STUN = 2.4                    # x the halved knockback's hitstun: 1.2 x the move's own
# each autocombo step's (VAR_20 value it tests, hitstun multiplier): the tilt yy_ac_kb() x 2.4 (1.2 x its own), the
# smash yy_ac_kb_smash() 0.4 x 3.75 (1.5 x its own; 1219p, was 0.5 x 2.4)
STUN = {'attacks3': (AC_KB, AC_STUN), 'attacks4': (0.4, 3.75)}

MARIO_JAB1 = dict(angle=361, kbg=100, fkb=15, bkb=0)      # vanilla mario attack11 box 0 (2.5 %, bone 0xF)
# Special_Hitbox params: 3 Damage, 4 Angle, 5 KBG, 6 FKB, 7 BKB
JAB = {('body', 'attack11'): 8.5, ('tico', 'attack11'): 6.0}
UAIR = 'attackairhi'
BAIR = 'attackairb'
BAIR_RETUNE = {13.0: (12.0, 92), 8.0: (7.0, 95)}          # damage -> (damage, KBG)
BAIR_DONE = {v[0]: v for v in BAIR_RETUNE.values()}
STUN_SCRIPTS = ('attacks3', 'attacks4')


HIT_NAMES = ('Special_Hitbox', 'Extended_Special_Hitbox', 'Extra_Special_Hitbox')


def boxes(sc):
    return [c for c in sc if c.name in HIT_NAMES]


def stun_block(kb=AC_KB, mul=AC_STUN):
    yes = acmd.Command(SET_FLOAT, [mul, LASTHIT_HITSTUN_MUL])
    return [acmd.Command(COMPARE, [BODY_VAR, 0, kb]), acmd.Command(TRUE, [2 + yes.info['size']]), yes]


def has_stun(sc):
    return any(c.ident == SET_FLOAT and c.params[1] == LASTHIT_HITSTUN_MUL for c in sc)


def stun_values(sc, kb, mul):
    """every stun block's compare value / multiplier set to (kb, mul)"""
    for i, c in enumerate(sc):
        if c.ident == SET_FLOAT and c.params[1] == LASTHIT_HITSTUN_MUL and i >= 2 and sc[i - 2].ident == COMPARE and \
                sc[i - 2].params[0] == BODY_VAR:
            c.params[0] = mul
            sc[i - 2].params[2] = kb


def jab(sc, dmg):
    bs = boxes(sc)
    assert len(bs) == 1 and float(bs[0].params[3]) == dmg, [str(c) for c in bs]
    p = bs[0].params
    p[4], p[5], p[6], p[7] = MARIO_JAB1['angle'], MARIO_JAB1['kbg'], MARIO_JAB1['fkb'], MARIO_JAB1['bkb']


def jab_ok(sc, dmg):
    bs = boxes(sc)
    return len(bs) == 1 and float(bs[0].params[3]) == dmg and \
        tuple(int(bs[0].params[i]) for i in (4, 5, 6, 7)) == (361, 100, 15, 0)


def uair(sc):
    bs = {int(c.params[0]): c for c in boxes(sc)}
    assert sorted(bs) == [0, 1] and int(bs[0].params[4]) == 90, [str(c) for c in bs.values()]
    bs[1].params[4] = bs[0].params[4]
    bs[1].params[7] = bs[0].params[7]


def uair_ok(sc):
    bs = boxes(sc)
    return len(bs) == 2 and all(int(c.params[4]) == 90 and int(c.params[7]) == 10 for c in bs)


def bair(sc):
    for c in boxes(sc):
        d = float(c.params[3])
        if d in BAIR_RETUNE:
            c.params[3], c.params[5] = BAIR_RETUNE[d]
        else:
            assert d in BAIR_DONE and int(c.params[5]) == BAIR_DONE[d][1], str(c)


def bair_ok(sc):
    got = sorted((float(c.params[3]), int(c.params[5])) for c in boxes(sc))
    return got == [(7.0, 95)] * 3 + [(12.0, 92)] * 3


def stun(sc, name='attacks3'):
    """after every hit frame's boxes: the autocombo's hitstun (the step's own values: STUN[name])"""
    kb, mul = STUN[name]
    if has_stun(sc):
        stun_values(sc, kb, mul)
        return
    out, i = [], 0
    while i < len(sc):
        out.append(sc[i])
        if sc[i].name in HIT_NAMES and (i + 1 == len(sc) or sc[i + 1].name not in HIT_NAMES):
            out.extend(stun_block(kb, mul))
        i += 1
    sc[:] = out


def stun_ok(sc, name='attacks3'):
    kb, mul = STUN[name]
    n = sum(1 for i, c in enumerate(sc) if c.ident == SET_FLOAT and c.params[1] == LASTHIT_HITSTUN_MUL and
            abs(float(c.params[0]) - mul) < 1e-5 and sc[i - 2].ident == COMPARE and
            list(sc[i - 2].params[:2]) == [BODY_VAR, 0] and abs(float(sc[i - 2].params[2]) - kb) < 1e-6 and
            sc[i - 3].name in HIT_NAMES)
    groups = sum(1 for i, c in enumerate(sc) if c.name in HIT_NAMES and
                 (i + 1 == len(sc) or sc[i + 1].name not in HIT_NAMES))
    return n >= 1 and n == groups


def get(f, n):
    return f.scripts[acmd.crc(n)]


def check(body, tico):
    rows = [('body attack11: Mario\'s jab 1 knockback', jab_ok(get(body, 'attack11'), JAB[('body', 'attack11')])),
            ('tico attack11: Mario\'s jab 1 knockback', jab_ok(get(tico, 'attack11'), JAB[('tico', 'attack11')])),
            ('body attackairhi: both boxes angle 90 BKB 10', uair_ok(get(body, UAIR))),
            ('body attackairb: 12 % KBG 92 / 7 % KBG 95', bair_ok(get(body, BAIR)))]
    rows += [('body %s: the autocombo\'s hitstun after each hit frame (VAR_20 == %g -> x %g)' % ((n,) + STUN[n]),
              stun_ok(get(body, n), n)) for n in STUN_SCRIPTS]
    return rows


def main():
    a = sys.argv[1:]
    if a and a[0] == '--check':
        rows = check(acmd.ACMDFile.load(a[1]), acmd.ACMDFile.load(a[2]))
        for what, good in rows:
            print('%s %s' % ('ok  ' if good else 'FAIL', what))
        return 0 if all(g for _w, g in rows) else 1
    if len(a) != 4:
        print(__doc__)
        return 1
    body, tico = acmd.ACMDFile.load(a[0]), acmd.ACMDFile.load(a[1])
    if not jab_ok(get(body, 'attack11'), 8.5):
        jab(get(body, 'attack11'), 8.5)
    if not jab_ok(get(tico, 'attack11'), 6.0):
        jab(get(tico, 'attack11'), 6.0)
    if not uair_ok(get(body, UAIR)):
        uair(get(body, UAIR))
    if not bair_ok(get(body, BAIR)):
        bair(get(body, BAIR))
    for n in STUN_SCRIPTS:
        stun(get(body, n), n)
    body.save(a[2])
    tico.save(a[3])
    bad = [w for w, g in check(acmd.ACMDFile.load(a[2]), acmd.ACMDFile.load(a[3])) if not g]
    assert not bad, bad
    print('written %s, %s' % (a[2], a[3]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
