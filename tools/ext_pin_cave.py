#!/usr/bin/env python3
"""The Extra hitbox extras fix (exe_v46z_ui11 and every executable built on exe_v46z_ui10): prints rpx_patch.py
arguments that change only acmd_ext_cave.py's entry choice, for any executable of the release chain (exe_v46z_ui10, its
_diag, Greninja's gkbN, Cementoss's _cemN with Mewtwo's cave laid over); asserts every word it changes.

  python3 tools/ext_pin_cave.py --rpx IN.rpx --out ARGS.txt
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)

The bug (docs/acmd-extra-commands.md, "Extra hitboxes: how long the extras last"): the extras table is 128 entries in
one round robin for every Extra command in the match (acmd_ext_cave.py ext_record), so a hitbox left out without being
re-issued lost its extras once 128 other Extra commands had run, anyone's (another fighter's, a projectile's).

The fix (acmd_ext_cave.py PIN, ext_alloc): still a round robin from the same next_entry, but an entry a hitbox still
holds is skipped. An entry is held ("pinned") while the slot it names carries TAG | n at +0x66 and the entry's check
words (angle, KBG, FKB, BKB, bone): exactly what ext_find(slot) answers. A new hitbox in that slot (an Extra one or a
plain one: slot_set zeroes the tag) frees it, as before. So:
- a hitbox keeps its extras for as long as it is in its slot, whatever runs meanwhile, every fighter and article at
  once (keyed by the slot's address: one per object and ID, so 8 fighters, CPU copies and projectiles never share);
- re-issued IDs still get a fresh entry each time (a hit of the previous hitbox still being handled keeps its own);
- a plain hitbox on the same ID drops them (tag 0);
- 128 held at once (more Extra hitboxes alive than ever happen): the next in turn is taken, ui10's choice.
The executables (old -> new, each = old + these 63 words, nothing else; the CRC of the text section updated):
  exe_v46z_ui10 (+ _diag)              -> exe_v46z_ui11 (+ _diag)
  exe_v46z_gkb21 (+ A_release diag)    -> exe_v46z_gkb22 (+ diag)   (= gekkouga_clone_cave.py --no-mewtwo on ui11)
  Mewtwo v1's cem16 + Mewtwo           -> exe_v46z_gkb22_cem16
  exe_v46z_gkb21_cem18 (+ Mewtwo)      -> exe_v46z_gkb22_cem18      (= cementoss_cave.py --over cave15_args on cem15
                                                                     with this fix)
The chain's builders don't touch these words, so building on a fixed executable keeps the fix, and this tool on a
later build of the chain (built from an unfixed base) adds it; on a fixed one it prints nothing.
Words: ext_record's 11-word choice (0x04B9023C-0x04B90264) becomes a call; ext_alloc's 52 words go in acmd_ext's own
free tail of HV_CODE (0x04B97A0C-0x04B97ADC, zero in exe_v46z_ui10, before HV_TAB 0x04B97B00). No other word, no region
of tools/exe_layout.py, no hook moves.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd_ext_cave as C  # noqa: E402


def all_words(pin):
    """{address: word} of acmd_ext_cave.py's build with PIN = pin"""
    old = C.PIN
    C.PIN = pin
    try:
        a, w, hooks = C.build()
    finally:
        C.PIN = old
    d = {C.CAVE + 4 * i: x for i, x in enumerate(w)}
    for p in ('part2', 'part3', 'part4', 'part5', 'part6', 'part7', 'part8', 'part9'):
        base, ws = getattr(a, p)
        d.update({base + 4 * i: x for i, x in enumerate(ws)})
    d.update(hooks)
    return a, d


def words():
    """{address: (old, new)}: every word the fix changes"""
    _a0, w0 = all_words(False)
    _a1, w1 = all_words(True)
    return {k: (w0.get(k, 0), w1.get(k, 0)) for k in sorted(set(w0) | set(w1)) if w0.get(k, 0) != w1.get(k, 0)}


def args(orig):
    """orig(addr) -> word of the executable. The rpx_patch.py arguments; asserts it holds ui10's words there (or the
    fix's: then nothing to do, [] )"""
    ch = words()
    have_new = [k for k, (_o, n) in ch.items() if orig(k) == n]
    if len(have_new) == len(ch):
        return []
    for k, (o, _n) in ch.items():
        assert orig(k) == o, '0x%08X: 0x%08X, not ui10\'s 0x%08X (not an executable of the ui10 chain?)' % (k, orig(k), o)
    return ['0x%08X=0x%08X' % (k, n) for k, (_o, n) in ch.items()]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of the ui10 release chain')
    p.add_argument('--out', help='write the arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    out = args(img.w)
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    sys.stderr.write('ext pin: %d words%s\n' % (len(out), '' if out else ' (already applied)'))


if __name__ == '__main__':
    main()
