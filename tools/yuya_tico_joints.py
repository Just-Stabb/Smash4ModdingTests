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

Run once on a file in the old numbering: it refuses a file that already has a non-vanilla joint 2000 (TransN: only the
new numbering can write it) unless --force, so a second run can't shift the boxes again (port_check S42 would also
flag a joint under 2000).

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


def already_new(f, van, all_commands=False):
    """non-vanilla commands on joint 2000 (the new numbering's TransN)"""
    hits = []
    for crc, sc in f.scripts.items():
        vset = [(x.ident, list(x.params)) for x in van.scripts.get(crc, [])]
        for c in sc:
            if wanted(c, all_commands) and (c.ident, list(c.params)) not in vset and \
                    any(int(c.params[i]) == 2000 for i in bone_slots(c)):
                hits.append((crc, c.name))
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src', help="Highway Star's ACMD file in the old numbering (game.bin)")
    ap.add_argument('vanilla', help="Rosalina's vanilla tico file of the same kind (Luma's own commands kept)")
    ap.add_argument('out')
    ap.add_argument('--all-commands', action='store_true', help='every command with a Bone (effects too)')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--report', action='store_true')
    a = ap.parse_args()
    f = acmd.ACMDFile.load(a.src)
    van = acmd.ACMDFile.load(a.vanilla)
    done = already_new(f, van, a.all_commands)
    if done and not a.force:
        sys.exit('%s: already in the new numbering (non-vanilla joint 2000 in %d commands, e.g. %08x %s); not '
                 'shifted again (--force to)' % (a.src, len(done), done[0][0], done[0][1]))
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
