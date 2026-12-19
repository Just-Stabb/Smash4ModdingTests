#!/usr/bin/env python3
"""Yuya's Stand-off up special (Highway Star's HsOffSpecialHi / HsOffSpecialAirHi): its launcher's knockback cap
(1219l). The user: "Please make up special's knockback cap lower (max kb should send DK to where he'd go at 20%
currently) and make the growth reach the new cap at 80%."

  python3 -I tools/yuya_upb_cap.py TICO_GAME_BIN OUT_GAME_BIN     (the two scripts' launcher changed, the rest kept)
  python3 -I tools/yuya_upb_cap.py --check TICO_GAME_BIN          (exit 1 unless its launchers hold these values)

The launcher is the third hit (motion frame 54: Extra_Special_Hitbox, 8 %, angle 86; hits 1 and 2 on 34 / 44 are
6 % set-knockback links, unchanged). It already uses the mod's knockback limits (the Extra hitbox's KBMin / KBMax:
exe_v46z_ui13 / gkb24, tools/hitbox_kb_cave.py; KBMax was 140). Smash 4's knockback ((p / 10 + p x d / 20) x 200 /
(w + 100) x 1.4 + 18) x KBG / 100 + BKB, p the % after the hit, d its damage) on Donkey Kong (weight 122,
reference/fighter_param_attributes.csv), "at N %" his % before the move, so the launcher meets him at N + 12 (hits 1
and 2): today (KBG 105, BKB 70) 20 % gives KB_CAP. That is the new KBMax; the growth is set so the knockback reaches it
at 80 % while 0 % keeps today's knockback (the two together fix BKB and KBG: the low end unchanged, the growth lower so
it rises to the cap by 80 % instead of passing it at 20 %). KBG / BKB are whole numbers (solve()): KBG 26 / BKB 94
reach 115.1 at 80 % and the cap (115.4) at about 82 %. No rage (Yuya at 0 %), no stale moves.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402

SCRIPTS = ('hsoffspecialhi', 'hsoffspecialairhi')
DK_WEIGHT = 122.0
PRE = 12.0                       # hits 1 and 2's damage before the launcher
DMG, KBG0, BKB0, KBMAX0 = 8.0, 105, 70, 140.0
AT_CAP, REACH, LOW = 20.0, 80.0, 0.0


def kb(dmg, kbg, bkb, pct, w=DK_WEIGHT):
    p = pct + PRE + dmg
    return ((p / 10.0 + p * dmg / 20.0) * 200.0 / (w + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def base(pct, w=DK_WEIGHT):
    return kb(DMG, 100, 0, pct, w)


KB_CAP = round(kb(DMG, KBG0, BKB0, AT_CAP), 1)


def solve():
    """whole KBG / BKB (the game rounds them): of the pairs whose knockback at REACH % is within 0.5 of the cap without
    passing it, the one whose 0 % knockback is closest to today's (so only the top end is cut)"""
    want0 = kb(DMG, KBG0, BKB0, LOW)
    best = None
    for k in range(1, KBG0 + 1):
        for b in range(0, 200):
            at = kb(DMG, k, b, REACH)
            if not KB_CAP - 0.5 <= at <= KB_CAP:
                continue
            key = abs(kb(DMG, k, b, LOW) - want0)
            if best is None or key < best[0]:
                best = (key, k, b)
    return best[1], best[2]


KBG, BKB = solve()


def table():
    rows = ['DK (weight %g), his %% before the move -> the launcher\'s knockback (KBG %d -> %d, BKB %d -> %d, KBMax %g '
            '-> %g)' % (DK_WEIGHT, KBG0, KBG, BKB0, BKB, KBMAX0, KB_CAP)]
    for pct in (0.0, 20.0, 50.0, 80.0, 150.0):
        a = min(kb(DMG, KBG0, BKB0, pct), KBMAX0)
        b = min(kb(DMG, KBG, BKB, pct), KB_CAP)
        rows.append('  %5.0f %%: %6.1f -> %6.1f%s' % (pct, a, b, ' (capped)' if kb(DMG, KBG, BKB, pct) > KB_CAP else ''))
    return rows


def launchers(f):
    out = []
    for n in SCRIPTS:
        hb = [c for c in f.scripts[acmd.crc(n)] if c.name == 'Extra_Special_Hitbox']
        assert len(hb) == 3 and len(hb[-1].params) == 49 and hb[-1].params[3] == DMG, (n, [len(c.params) for c in hb])
        out.append(hb[-1])
    return out


def main():
    a = sys.argv[1:]
    if a and a[0] == '--check':
        f = acmd.ACMDFile.load(a[1])
        ok = all(c.params[5] == KBG and c.params[7] == BKB and abs(c.params[48] - KB_CAP) < 1e-3 for c in launchers(f))
        print('%s: the up special\'s launchers %s' % (a[1], 'match' if ok else 'DIFFER'))
        print('\n'.join(table()))
        return 0 if ok else 1
    f = acmd.ACMDFile.load(a[0])
    for c in launchers(f):
        c.params[5], c.params[7], c.params[48] = KBG, BKB, KB_CAP
    f.save(a[1])
    print('\n'.join(table()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
