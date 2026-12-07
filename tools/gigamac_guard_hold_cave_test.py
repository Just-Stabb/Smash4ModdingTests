#!/usr/bin/env python3
"""GigaMac v24's guard point through the hold (tools/gigamac_guard_hold_cave.py, exe step 10c) in unicorn, on fake
fighters in the patched executable (the harness of tools/gigamac_guard_cave_test.py: Little Mac's code past each hook is
a stub that records it was reached).

  python3 tools/gigamac_guard_hold_cave_test.py PATCHED.rpx [BEFORE.rpx]

Checked:
- words: the patched file has the five words (v15's `bne s43_lm` now `bne hold`, the magic, `cmpwi r11, 0x15F`,
  `beq s43_st`, `b s43_lm`); in BEFORE the hooked word is v15's and the new words are free;
- slot 43 (0x02F0C534), kind 0x49 with flag 0x21000010 on (a group-2 hit this frame): 0x15F (the command throw), 0x160
  (the punch) and 0x15E (the leap): 0, the message's handled bit, Little Mac's code not reached, registers / stack
  kept; 0x15F without the flag, 0x153 / 0x155 (Little Mac's counter status: his own slot 43 decides there) / 0 with it,
  Little Mac (0x29) and his Final Smash Giga Mac (0x3C) in 0x15F with it: Little Mac's code (r1 - 0x70), the message
  untouched;
- slot 42 (0x02F0C274) in 0x15F: a group-2 hit sets the flag and the damage (v15's slot 42 has no status test).
Exit 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_guard_cave as C  # noqa: E402
import gigamac_guard_cave_test as T  # noqa: E402
import gigamac_guard_hold_cave as H  # noqa: E402
import kind_expand as K  # noqa: E402

check = T.check


def words_checks(patched, before):
    p = H.patches()
    img = K.Image(patched)
    check('the patched executable has the five words', [hex(a) for a, (_o, n) in sorted(p.items()) if img.w(a) != n],
          [])
    check('the magic GMH1 at 0x%08X' % H.MAGIC_AT, H.patched(img.w), True)
    if before:
        b = K.Image(before)
        check('BEFORE has v15\'s words there (the `bne s43_lm`, the free words)',
              [hex(a) for a, (o, _n) in sorted(p.items()) if b.w(a) != o], [])
        check('BEFORE has v15\'s cave (GMG2), not this one', (C.patched(b.w), H.patched(b.w)), (True, False))


def handled(e, status, kind=C.KIND, flag=0x0001C00F):
    fk = e.fighter(kind, status=status)
    e.setw(fk['flags'], flag)
    msg = e.message()
    b8 = bytes(e.mu.mem_read(msg + 8, 1))[0]
    word = e.w(msg + 8)
    r, kept, sp = e.run(C.SLOT43_HOOK, 0, fk['f'], msg)
    return dict(r=r, b8=b8, after=bytes(e.mu.mem_read(msg + 8, 1))[0], untouched=e.w(msg + 8) == word,
                calls=[c[0] for c in e.calls], lm_sp=e.calls[0][1] - T.SP0 if e.calls else None, kept=kept, sp=sp)


def slot43_checks(e):
    for status, what in ((H.HOLD, '0x15F (the command throw, v24)'), (C.STATUS, '0x160 (the punch)'),
                         (C.LEAP, '0x15E (the leap)')):
        x = handled(e, status)
        check('slot 43, 0x49 in %s with the flag: 0, the handled bit, not Little Mac\'s code' % what,
              (x['r'], x['after'], x['calls'], x['kept'], x['sp']), (0, x['b8'] | 1, [], True, 0))
    for kind, status, flag, what in ((C.KIND, H.HOLD, 0x0000C00F, '0x15F without the flag'),
                                     (C.KIND, 0x153, 0x0001C00F, '0x153 with the flag'),
                                     (C.KIND, 0x155, 0x0001C00F, '0x155 with the flag (Little Mac\'s counter status)'),
                                     (C.KIND, 0, 0x0001C00F, 'Wait with the flag'),
                                     (0x29, H.HOLD, 0x0001C00F, 'Little Mac in 0x15F with the flag'),
                                     (0x3C, H.HOLD, 0x0001C00F, 'Giga Mac (Final Smash, 0x3C) in 0x15F with the flag')):
        x = handled(e, status, kind, flag)
        check('slot 43, %s: Little Mac\'s code (r1 - 0x70), the message untouched' % what,
              (x['calls'], x['lm_sp'], x['untouched'], x['r']), (['lm43'], -0x70, True, 0x77))


def slot42_checks(e):
    fk = e.fighter(C.KIND, status=H.HOLD)
    msg = e.message(damage=9.0)
    e.hitdata = 0
    r, kept, sp = e.run(C.SLOT42_HOOK, 0, fk['f'], msg)
    check('slot 42, 0x49 in 0x15F, group 2: flag 0x21000010 on, float 6 = the damage, Little Mac\'s code not reached',
          (e.flagw(fk)[0], e.floats(fk)[C.F_DAMAGE], 'lm42' in [c[0] for c in e.calls], kept, sp),
          (0x0001C00F, 9.0, False, True, 0))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    words_checks(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    e = T.Run(sys.argv[1])
    slot43_checks(e)
    slot42_checks(e)
    print('%d failure(s)' % len(T.FAILS))
    sys.exit(1 if T.FAILS else 0)


if __name__ == '__main__':
    main()
