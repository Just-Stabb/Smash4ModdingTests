#!/usr/bin/env python3
"""GigaMac v24: the side special's guard point through the catch hold and the command throw (fighters/gigamac/README.md
"GigaMac v24", "Side special: the guard point through the hold"). tools/gigamac_exe_build.py step 10c, on an
executable with v15's guard cave (tools/gigamac_guard_cave.py, 'GMG2').

  python3 tools/gigamac_guard_hold_cave.py --rpx IN.rpx [--out ARGS.txt]     (prints nothing on an exe that has it)
  python3 tools/gigamac_guard_hold_cave_test.py OUT.rpx IN.rpx               (unicorn)

Why the exe: a hit on a shield shape is two events. Event 0x10 (0x02E35794) asks slot 42: the guard cave's slot 42
records a group-2 hit for kind 0x49 in ANY status (float 6 / 7, flag 0x21000010). Event 0x12 (0x02E35EE4, the shield
DAMAGE) then asks slot 43: 0 skips it. v15's slot 43 answers 0 only in 0x160 (the punch) and 0x15E (the leap); in any
other status it falls through to Little Mac's own slot 43 (0x02F0C538), which handles only his counter (0x155 with the
flag: status 0x164) and returns 1 everywhere else (0x02F0C9A0 `li r3, 1`). With 1, event 0x12 runs the game's shield
damage: it takes the hit's shield damage off his shield (0x02E36050 - 0x02E3628C) and changes his status, to
GuardDamage (0x1E: 0x02E36328 `li r5, 0x1E; stw r5, 0x54(r31)`) or, when the shield breaks, 0x59 (0x02E360B4). In the
command throw (0x15F) that would end the throw and let the victim go: so the MSC alone can't keep the guard point on
there; slot 43 has to answer 0 in 0x15F too.

The change: v15's slot 43 tests `cmpwi r11, 0x160; beq s43_st; cmpwi r11, 0x15E; bne s43_lm`. That last word
(0x04C171B0, `bne s43_lm`) becomes `bne hold`; `hold` (EXT, in the gigamac_guard region past v15's cave and data):
`cmpwi r11, 0x15F; beq s43_st; b s43_lm`. So in 0x15F with flag 0x21000010 on (a group-2 hit this frame): 0 and the
message's handled bit, as in the punch; without the flag, or in any other status, as before. Nothing else changes:
slot 42 already reports the hit in 0x15F, the MSC (gm_ss_throw_*) turns the shapes on and reads the flag.
Space: 'GMH1' at EXT - 0x10 (the magic), the code at EXT.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_guard_cave as G  # noqa: E402

MAGIC = 0x474D4831             # 'GMH1'
EXT = G.CAVE + 0x800           # 0x04C17800: the gigamac_guard region (0x04C17000 - 0x04C18000), past v15's 0x04C172D0
MAGIC_AT = EXT - 0x10
HOLD = 0x15F                   # SpecialSJumpEnd: the command throw (the catch hold, the throw)


def labels():
    words, lab = G.build()
    assert G.CODE_AT + 4 * len(words) <= MAGIC_AT, 'v15\'s cave reaches EXT'
    return words, lab


def hook_at():
    """v15's `bne s43_lm` after `cmpwi r11, 0x15E` (the word before s43_st)"""
    return labels()[1]['s43_st'] - 4


def bc(at, to, bo, bi):
    off = to - at
    assert -0x8000 <= off < 0x8000 and off % 4 == 0
    return (16 << 26) | (bo << 21) | (bi << 16) | (off & 0xFFFC)


def patches():
    """{address: (v15's word, the new word)}"""
    words, lab = labels()
    hook = hook_at()
    old = words[(hook - G.CODE_AT) // 4]
    assert old == bc(hook, lab['s43_lm'], 4, 2), 'v15\'s word at 0x%08X is not `bne s43_lm`' % hook
    assert words[(hook - 4 - G.CODE_AT) // 4] == 0x2C0B0000 | G.LEAP, 'not `cmpwi r11, 0x15E` before it'
    ext = [0x2C0B0000 | HOLD,                                   # cmpwi r11, 0x15F
           bc(EXT + 4, lab['s43_st'], 12, 2),                   # beq s43_st: the flag test, 0 + handled
           G.branch(EXT + 8, lab['s43_lm'])]                    # b s43_lm: Little Mac's slot 43, as before
    out = {hook: (old, bc(hook, EXT, 4, 2)),                    # bne hold
           MAGIC_AT: (0, MAGIC)}
    out.update({EXT + 4 * i: (0, x) for i, x in enumerate(ext)})
    return out


def patched(w):
    try:
        return w(MAGIC_AT) == MAGIC
    except KeyError:
        return False


def words(w):
    """{address: (old, new)}: asserts v15's cave is there and the words are free"""
    assert G.patched(w), 'no v15 guard cave (GMG2) in this executable: build step 8 first'
    assert not patched(w), 'already applied'
    out = patches()
    for a, (o, _x) in out.items():
        assert w(a) == o, '0x%08X: 0x%08X, not 0x%08X' % (a, w(a), o)
    return out


def args(w):
    """the rpx_patch.py arguments ([] when the executable has it)"""
    if patched(w):
        return []
    return ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of the GigaMac chain (with step 8)')
    p.add_argument('--out', help='write the arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    out = args(K.Image(a.rpx).w)
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    sys.stderr.write('gigamac guard hold: %s\n' % ('%d words' % len(out) if out else 'already applied'))


if __name__ == '__main__':
    main()
