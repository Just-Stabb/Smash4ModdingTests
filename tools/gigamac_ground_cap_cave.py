#!/usr/bin/env python3
"""GigaMac v7: no ground H speed cap for Giga Mac (kind 0x49). Prints rpx_patch.py arguments for an executable of the
GigaMac chain (v3's be919098..., tools/gigamac_exe_build.py step 6); on an executable that has the cave, prints nothing.

  python3 tools/gigamac_ground_cap_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/gigamac_ground_cap_test.py OUT.rpx IN.rpx      (unicorn: the game's own function, both executables)

The cap: 0x0275FF54(accessor r3, energy r4), called after the update of every fighter kinetic energy (20 `bl`s, all
in the fighter kinetic energy classes 0x02E80224 - 0x02E853C0: the control energy's 0x02E7FD00 tail, the gravity
energy's 0x02E8159C, ...; nothing takes its address), clamps the energy's speed: a status flag (StatusModule vt +0x174,
its +8 & 0x20000) skips it; on the ground (StatusModule vt +0xDC situation 0, at 0x02760010) |X| is held to
WorkModule float 0x2000289 (common param "Ground H speed cap", 17); in the air (situation 2) |X| to 0x200028A (100)
and Y to 0x200028B / 0x200028C (10 up / 100 down). Its `addi r29, r29, 0x289` (0x0275FFC8) is the only read of
0x2000289 in the executable (no other instruction has the immediate, no data word holds the id); Giga Mac's MSC reads
it as a ratio bound only (func_762 / func_774, not used in his Run since v6).

The hook: the ground case's first four words, 0x02760010 - 0x0276001C (`lwz r3, 0x28(r31)` / `lwz r9, 0(r3)` /
`lwz r0, 0x44(r9)` / `mtctr r0`: the WorkModule's get_float for the param read), become a far jump to the cave
(`lis r12 / addi r12 / mtctr r12 / bctr`: the region is 0x24B5000 away, past a branch's 32 MB). The cave skips the
clamp (to the function's end, 0x02760084: the energy untouched) when the accessor is a fighter's (its StatusModule's
vtable is the fighters' 0x1012D42C, as acmd_ext_cave.py / var_reset_cave.py check) and its kind (WorkModule +0x18, as
copy_fx_cave.py / kirby_robin_book_cave.py read it) is in KINDS; else it runs the four replaced words and goes back
to 0x02760020 (`mr r4, r29`, then the `bctrl`) through LR, which holds nothing there (saved in the prologue, and the
`bctrl` two words on sets it). r12 is free in the function (never read). The air case is untouched (100). Kind 0x3C (Little Mac's Final Smash Giga
Mac), Kirby (a Kirby copying Giga Mac is kind 1) and every other fighter keep 17.

Space: tools/exe_layout.py region 'gigamac_ground_cap' (0x04C15000 - 0x04C16000; the text grows to it):
  +0x000 'GMGC', +0x010 the code.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as XL  # noqa: E402
from ppcasm import Asm, ha  # noqa: E402

CAVE, LIMIT = XL.span('gigamac_ground_cap')
MAGIC = 0x474D4743               # 'GMGC'
CODE_AT = CAVE + 0x10
KINDS = (0x49,)                  # fighters with no ground H speed cap
CAP_FN = 0x0275FF54
HOOK = 0x02760010                # the ground case (r31 = the accessor): its first four words
HOOK_WORDS = (0x807F0028, 0x81230000, 0x80090044, 0x7C0903A6)   # lwz r3, 0x28(r31) / lwz r9, 0(r3) /
#                                                                 lwz r0, 0x44(r9) / mtctr r0
BACK = 0x02760020                # mr r4, r29 (then bctrl: get_float(0x2000289))
SKIP = 0x02760084                # the function's end (lwz r29, 0xc(r1) ...): the energy's speed untouched
FIGHTER_SM_VT = 0x1012D42C       # the fighters' StatusModule vtable (accessor +0x20)
EXPECT = {0x0275FFC4: 0x3FA00200, 0x0275FFC8: 0x3BBD0289, 0x0275FFD0: 0x28030000, 0x0275FFD4: 0x4182003C,
          0x02760024: 0x4E800421, SKIP: 0x83A1000C, BACK: 0x7FA4EB78}


def slo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def one(text, at=0):
    a = Asm(at)
    a.asm(text)
    w = a.words()
    assert len(w) == 1
    return w[0]


def patched(w):
    try:
        return w(CAVE) == MAGIC
    except KeyError:
        return False


def source():
    src = ['cap:',                                   # r3 / r12 / cr0 free (r3 is reloaded below)
           'lwz r3, 0x20(r31)', 'lwz r3, 0(r3)',     # the StatusModule's vtable
           'lis r12, 0x%X' % ha(FIGHTER_SM_VT), 'addi r12, r12, %d' % slo(FIGHTER_SM_VT),
           'cmplw r3, r12', 'bne keep',
           'lwz r3, 0x28(r31)', 'lwz r3, 0x18(r3)']  # the fighter kind
    for k in KINDS:
        src += ['cmpwi r3, 0x%X' % k, 'beq skip']
    src += ['keep:', 'lwz r3, 0x28(r31)', 'lwz r9, 0(r3)', 'lwz r0, 0x44(r9)', 'mtctr r0',
            'lis r12, 0x%X' % ha(BACK), 'addi r12, r12, %d' % slo(BACK), 'mtlr r12', 'blr',
            'skip:', 'lis r12, 0x%X' % ha(SKIP), 'addi r12, r12, %d' % slo(SKIP), 'mtctr r12', 'bctr']
    return '\n'.join(src)


def new_words(w):
    for i, x in enumerate(HOOK_WORDS):
        assert w(HOOK + 4 * i) == x, '0x%08X: 0x%08X, not the ground cap\'s (0x%08X)' % (HOOK + 4 * i, w(HOOK + 4 * i), x)
    for a, x in EXPECT.items():
        assert w(a) == x, '0x%08X: 0x%08X (want 0x%08X): not the ground cap function' % (a, w(a), x)
    a = Asm(CODE_AT)
    a.asm(source())
    code = a.words()
    assert CODE_AT + 4 * len(code) <= LIMIT
    new = {CAVE: MAGIC}
    new.update({CODE_AT + 4 * i: x for i, x in enumerate(code)})
    for i, t in enumerate(('lis r12, 0x%X' % ha(CODE_AT), 'addi r12, r12, %d' % slo(CODE_AT), 'mtctr r12', 'bctr')):
        new[HOOK + 4 * i] = one(t, HOOK + 4 * i)
    return new


def words(w):
    """{address: (old, new)}"""
    assert not patched(w), 'already applied'
    out = {}
    for a, x in sorted(new_words(w).items()):
        try:
            o = w(a)
        except KeyError:            # past the text: the grown part reads zero
            o = 0
        if CAVE <= a < LIMIT:
            assert o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
        out[a] = (o, x)
    return out


def args(w):
    """the rpx_patch.py arguments ([] when the executable has the cave)"""
    if patched(w):
        return []
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of the GigaMac chain')
    p.add_argument('--out', help='write the arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    out = args(K.Image(a.rpx).w)
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    sys.stderr.write('gigamac ground cap: %s\n' % ('%d words' % (len(out) - 2) if out else 'already applied'))


if __name__ == '__main__':
    main()
