#!/usr/bin/env python3
"""Highway Star's magenta glow (fighters/yuya/README.md "Highway Star's magenta glow"): Luma's twinkle request flag
out of his effect scripts.

  python3 -I tools/yuya_hs_twinkle.py IN/weapon/tico/effect.bin OUT/effect.bin [--report]
  python3 -I tools/yuya_hs_twinkle.py --check effect.bin        exit 1 if any script still sets the flag

Luma's native per-frame code (vtable +0x7C, 0x031E5EA0) runs her twinkle state machine (0x031E5C80) whenever her
WorkModule flag 0x20000011 is on, then clears it. With the flag set: a twinkle state other than 1 (free) goes to 1;
state 1 goes to the state Luma's status table (0x101830B8, 12 bytes a status: byte 0; 4 = 2, or 3 with flag
0x20000004) gives, for most statuses 2 (attack). Each state keeps one effect on joint 0x7D2 (0x1018334C:
1 TwinkleFree 0x3270016, 2 TwinkleAttack 0x3270003, 3 Warp 0x3270015), the old one killed first. Her effect scripts
set the flag twice per attack (its start and its end), so the attack twinkle is on in between. Rosalina's bank 0x327 is
loaded with Yuya (base_effects), so Highway Star drew her TwinkleAttack: a magenta flare re-emitted every 8 frames
(flare1, colour (1, 0, 0.52)). A move cut between its two flags (a landing, a chain, a hit cutting the script short,
the Stand going off, a 0x5A script's single flag) left it on until another cut one flipped it back.

Every ON_FLAG(0x20000011) becomes OFF_FLAG(0x20000011): the same size (no block offset changes), and the flag stays
off, so the native machine never runs for him. Nothing else changes. tico.c yy_twinkle_off kills what the native
code may still request (its first state, a status change).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402

FLAG = 0x20000011
ON = acmd.BY_NAME['on_flag']
OFF = acmd.BY_NAME['off_flag']


def setters(f):
    """[(script crc, command index)] of every ON_FLAG(0x20000011)"""
    return [(h, i) for h, cmds in sorted(f.scripts.items()) for i, c in enumerate(cmds)
            if c.ident == ON and c.params and c.params[0] == FLAG]


def fix(f):
    """ON_FLAG(0x20000011) -> OFF_FLAG(0x20000011) in place; returns the places changed"""
    done = setters(f)
    for h, i in done:
        f.scripts[h][i].ident = OFF
    return done


def main():
    a = sys.argv[1:]
    if a and a[0] == '--check':
        left = setters(acmd.ACMDFile.load(a[1]))
        print('%d ON_FLAG(0x20000011) left%s' % (len(left), (': ' + ', '.join('0x%08X' % h for h, _ in left[:8]))
                                                 if left else ''))
        sys.exit(1 if left else 0)
    if len(a) < 2:
        sys.exit(__doc__)
    f = acmd.ACMDFile.load(a[0])
    done = fix(f)
    if not done:
        sys.exit('%s: no ON_FLAG(0x20000011): already done?' % a[0])
    f.save(a[1])
    if '--report' in a:
        for h, i in done:
            print('0x%08X command %d: ON_FLAG -> OFF_FLAG(0x20000011)' % (h, i))
    print('%d flag sets in %d scripts -> OFF_FLAG: %s' % (len(done), len({h for h, _ in done}), a[1]))


if __name__ == '__main__':
    main()
