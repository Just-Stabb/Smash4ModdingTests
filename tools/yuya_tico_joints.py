#!/usr/bin/env python3
"""Highway Star's (Yuya's `tico`) ACMD joints onto the game's numbering: 2000 + jtb entry (was 2000 + entry + 1).

The user (1219f): "Yuya's hitboxes being in the camera's back axis (and not hitting opponents)".

A weapon's ACMD / MSC joint id is 0x7D0 + its model.jtb entry: the exe's weapon joint converter 0x030B63A0 (stored for
the weapon's MotionModule at 0x02BCBB2C / 0x02BCBBC4) is `joint == 0 ? root : table[joint - 0x7D0]`, with no count
check. Luma's vanilla scripts use 2000 (TransN); Mario's pump asks ModelModule(1, 0x7D2) for jtb entry 2; Yuya's own
tico.c aura fix used 0x7D1 = RotN (README "Visual fixes"). The phase 2 hitbox builder (tools/yuya_acmd.py acmd_joint)
and the borrowed moves (tools/yuya_borrow.py TICO_ID0) wrote Highway Star's joints as a fighter body's (id n = entry
n - 1), i.e. 2000 + entry + 1, so every bone-attached Highway Star hitbox sat on the next bone of his jtb: TransN's on
RotN (whose axes are ASBR t0's, turned: forward / up offsets come out in depth, the forward smash's box 11.5 units into
the screen), WaistN's on EyeN, LLegJ's on LFootJ, LHandN's on RArmJ, RHandN's (2014) past his 14 entries (a bone
index read from whatever follows the table).

This tool moves each such joint one down (2001 - 2014 -> 2000 - 2013) in an ACMD file of Highway Star's, on every
command with a Bone parameter (hitboxes, grabs, bone intangibility; `--all-commands` also effects), except the
commands that are Luma's own, unchanged from Rosalina's vanilla tico scripts (same script, command and parameters:
those were always in the game's numbering). The generators now write 2000 + entry, so a rebuild gives the same.

Run once on a file in the old numbering. It shifts only a file it can tell is in it: a non-vanilla joint 2014 (RHandN,
past his 14 entries in the game's numbering) and no non-vanilla 2000 (TransN, which only the new numbering writes);
a file with a 2000 is refused (already shifted), one with neither needs --assume-old, so a second run can't shift
again (port_check S42 would also flag a joint under 2000 or past his jtb). Highway Star's effect.bin (1219f):
`--all-commands` (Graphic_Effect2's Bone, Sword_Glow's Bone1 - 3 ...).

    python3 -I tools/yuya_tico_joints.py IN_GAME_BIN VANILLA_TICO_GAME_BIN OUT [--all-commands] [--report]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmd  # noqa: E402

COUNT = 14                 # Highway Star's jtb: one table, 14 entries (Luma's), the identity
OLD_LO, OLD_HI = 2001, 2000 + COUNT       # the old numbering's ids (2000 + entry + 1)
BOX_WORDS = ('Hitbox', 'Grab_Collision', 'Bone_Intangibility', 'Search')


def bone_slots(c):
    syn = c.info.get('syntax') or []
    return [i for i, s in enumerate(syn) if s in ('Bone', 'Bone1', 'Bone2', 'Bone3') and i < len(c.params)]


def wanted(c, all_commands):
    return all_commands or any(w in c.name for w in BOX_WORDS)


def convert(f, van, all_commands=False):
    """[(script crc, command name, old id, new id)] after moving f's joints in place"""
    out = []
    for crc, sc in f.scripts.items():
        vset = [(x.ident, list(x.params)) for x in van.scripts.get(crc, [])]
        for c in sc:
            if not wanted(c, all_commands):
                continue
            slots = [i for i in bone_slots(c) if OLD_LO <= int(c.params[i]) <= OLD_HI]
            if not slots or (c.ident, list(c.params)) in vset:
                continue
            for i in slots:
                old = int(c.params[i])
                c.params[i] = old - 1
                out.append((crc, c.name, old, old - 1))
    return out


def own_ids(f, van, all_commands=False, ids=(2000,)):
    """[(script crc, command name, id)]: non-vanilla commands on one of `ids`"""
    hits = []
    for crc, sc in f.scripts.items():
        vset = [(x.ident, list(x.params)) for x in van.scripts.get(crc, [])]
        for c in sc:
            if not wanted(c, all_commands) or (c.ident, list(c.params)) in vset:
                continue
            for i in bone_slots(c):
                if int(c.params[i]) in ids:
                    hits.append((crc, c.name, int(c.params[i])))
    return hits


def already_new(f, van, all_commands=False):
    """non-vanilla commands on joint 2000 (TransN: only the new numbering can write it)"""
    return own_ids(f, van, all_commands, (2000,))


def numbering(f, van, all_commands=False):
    """'old' (a non-vanilla joint 2014: RHandN, only the old numbering's), 'new' (a non-vanilla 2000: TransN, only
    the new one's), 'mixed' (both) or None (neither: can't tell)"""
    new, old = bool(already_new(f, van, all_commands)), bool(own_ids(f, van, all_commands, (OLD_HI,)))
    return 'mixed' if new and old else 'new' if new else 'old' if old else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src', help="Highway Star's ACMD file in the old numbering (game.bin)")
    ap.add_argument('vanilla', help="Rosalina's vanilla tico file of the same kind (Luma's own commands kept)")
    ap.add_argument('out')
    ap.add_argument('--all-commands', action='store_true', help='every command with a Bone (effects too)')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--assume-old', action='store_true')
    ap.add_argument('--report', action='store_true')
    a = ap.parse_args()
    f = acmd.ACMDFile.load(a.src)
    van = acmd.ACMDFile.load(a.vanilla)
    kind = numbering(f, van, a.all_commands)
    if kind != 'old' and not (a.force or (kind is None and a.assume_old)):
        sys.exit('%s: %s; not shifted (--assume-old when it has neither 2000 nor 2014 and you know it is in the old '
                 'numbering, --force to shift anyway)' % (a.src, {
                     'new': 'already in the new numbering (a non-vanilla joint 2000, TransN)',
                     'mixed': 'both numberings in it (a non-vanilla 2000 and a 2014)',
                     None: 'can\'t tell its numbering (no non-vanilla 2000 or 2014)'}[kind]))
    moved = convert(f, van, a.all_commands)
    f.save(a.out)
    by = {}
    for _crc, _n, old, new in moved:
        by[(old, new)] = by.get((old, new), 0) + 1
    print('%s: %d joints moved (%s) -> %s' % (a.src, len(moved), ', '.join('%d->%d x%d' % (o, n, k) for (o, n), k
                                                                          in sorted(by.items())), a.out))
    if a.report:
        for crc, n, old, new in moved:
            print('  %08x %-26s %d -> %d' % (crc, n, old, new))


if __name__ == '__main__':
    main()
