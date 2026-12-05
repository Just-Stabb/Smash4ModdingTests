#!/usr/bin/env python3
"""Giga Mac's (littlemacg) scripts for the motions tools/gigamac_motions.py gives him.

For every motion slot whose animation gigamac_motions.py adds (Giga Mac's motion table in the executable names
an animation his packs didn't have: damage, capture, down, passive, dizzy, sleep, slip, items, steps, entry),
each of game / effect / sound / expression gets Little Mac's script for that slot when Giga Mac's file has
none (the script hash is Giga Mac's motion.mtable entry for the slot, as the game looks it up). Changes:
  - game: hitbox X / Y / Z / size (and an extended hitbox's X2 / Y2 / Z2) times k (1.278, the skeletons' hip-height ratio: the animation is k bigger);
  - sound: commands playing a sound from a bank Giga Mac's own sound.bin never uses (Little Mac's voice,
    0x76E....: the dizzy / sleep-wake / heavy-lift voices) are left out; his own sound banks stay;
  - expression: Little Mac's entry hides his body for an entry article and puts his hoodie on (Model_Changer);
    Giga Mac has neither, so his entry keeps only the cursor / name tag hiding and the frames.
Scripts Giga Mac already has are never touched.

usage: gigamac_acmd.py LITTLEMAC_DIR LITTLEMACG_DIR ACMD_DIR RPX OUT_DIR
  LITTLEMAC_DIR / LITTLEMACG_DIR: fighter folders (vanilla: model/, motion/, script/animcmd/body/)
  ACMD_DIR: the Giga Mac animcmd/body folder to add to (the user's; vanilla = the user's for littlemacg)
  RPX: the executable (Giga Mac's motion table: kind 0x3C)
  OUT_DIR: game.bin, effect.bin, sound.bin, expression.bin (copies of ACMD_DIR's with the scripts added)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmd  # noqa: E402
import mtable  # noqa: E402
import omo  # noqa: E402
from gigamac_motions import DST, SRC, PARTS, Retarget  # noqa: E402

KIND_GM = 0x3C
FILES = ('game', 'effect', 'sound', 'expression')
HITBOX = ('Extended_Hitbox', 'Hitbox', 'Special_Hitbox', 'Extended_Special_Hitbox')
ENTRY_KEEP = ('SET_CURSOR', 'Tag_Visibility', 'FRAME', 'Slope_Full')


def added_animations(lm_dir, gm_dir):
    """the animation names (no .omo) gigamac_motions.py adds to Giga Mac"""
    out = set()
    for part in PARTS:
        have = {n for n, _ in omo.pac_read(os.path.join(gm_dir, 'motion/body/%s.pac' % part))}
        for n, _ in omo.pac_read(os.path.join(lm_dir, 'motion/body/%s.pac' % part)):
            if DST + n[len(SRC):] not in have:
                out.add((DST + n[len(SRC):])[:-4])
    for n, _ in omo.pac_read(os.path.join(lm_dir, 'motion/bodyentry/main.pac')):
        out.add((DST + n[len(SRC):])[:-4])
    return out


def banks(f):
    """the sound banks (id >> 16) a sound.bin's own scripts play"""
    out = set()
    for cmds in f.scripts.values():
        for c in cmds:
            if c.name.startswith('Sound_Effect') or c.name.startswith('Stop_Sound'):
                out.add(c.params[0] >> 16)
    return out


def param(c, name):
    return c.info['syntax'].index(name)


def convert(kind, cmds, k, gm_banks, entry):
    """Little Mac's script -> Giga Mac's; (commands, notes)"""
    out, notes = [], []
    if kind == 'expression' and entry and any(c.name == 'Model_Changer' for c in cmds):
        kept = [acmd.Command(c.ident, c.params) for c in cmds if c.name in ENTRY_KEEP or c.ident == acmd.END]
        return kept, ['entry article / hoodie commands left out']
    for c in cmds:
        c = acmd.Command(c.ident, c.params)
        if kind == 'sound' and c.name.startswith('Sound_Effect') and c.params[0] >> 16 not in gm_banks | {0}:
            notes.append('left out %s' % c)
            continue
        if kind == 'game' and c.name in HITBOX:
            for p in ('X', 'Y', 'Z', 'Size', 'X2', 'Y2', 'Z2'):
                if p in c.info['syntax']:
                    i = param(c, p)
                    c.params[i] = round(c.params[i] * k, 2)
            notes.append('hitbox x%.3f' % k)
        for bad in ('Article', 'Model_Changer'):
            if bad in c.name:
                notes.append('CHECK: %s' % c)
        out.append(c)
    return out, notes


def build(lm_dir, gm_dir, acmd_dir, rpx, out_dir):
    k = Retarget(lm_dir, gm_dir).k
    anims = {mtable.anim_hash(n): n for n in added_animations(lm_dir, gm_dir)}
    table = mtable.motion_table(rpx, KIND_GM)['main']
    slots = [(i, anims[h]) for i, (h, _f) in enumerate(table) if h in anims]
    gmt = mtable.read(os.path.join(acmd_dir, 'motion.mtable'))
    lm = {f: acmd.ACMDFile.load(os.path.join(lm_dir, 'script/animcmd/body/%s.bin' % f)) for f in FILES}
    gm = {f: acmd.ACMDFile.load(os.path.join(acmd_dir, '%s.bin' % f)) for f in FILES}
    gm_banks = banks(gm['sound'])
    report, done = [], set()
    for slot, anim in slots:
        h = gmt[slot] if slot < len(gmt) else 0
        if not h:
            continue
        for f in FILES:
            if (f, h) in done or h in gm[f].scripts or h not in lm[f].scripts:
                continue
            cmds, notes = convert(f, lm[f].scripts[h], k, gm_banks, 'Entry' in anim)
            gm[f].scripts[h] = cmds
            done.add((f, h))
            report.append('0x%03X %-34s %-10s 0x%08X %s' % (slot, anim[len(DST) + 4:], f, h, '; '.join(dict.fromkeys(notes))))
    os.makedirs(out_dir, exist_ok=True)
    for f in FILES:
        gm[f].save(os.path.join(out_dir, '%s.bin' % f))
    return report


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    rep = build(*sys.argv[1:])
    print('\n'.join(rep))
    print('%d scripts added' % len(rep))


if __name__ == '__main__':
    main()
