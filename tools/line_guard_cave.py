#!/usr/bin/env python3
"""line_guard v1: the stage line test (tools/line_test_cave.py) made safe on any object, and acmd_ext's accessor cache
cleared of a dead object's entry when a new object is set up: prints rpx_patch.py arguments for an executable of
tools/exe_chain.py's chain.

  python3 tools/line_guard_cave.py --rpx IN.rpx [--out ARGS.txt]

The crash (2026-12-14, the host of a netplay room match, Donkey Kong vs Cementoss, session 29 frame 8566; the minidump
smash4_crash_s29_f8566.dmp): reading guest 0x00000244 at 0x02C39FEC, the game's GroundModule ray check `lwz r5,
0x244(r9)` after `lwz r9, 0x18(r3)` (the host instruction `movbe esi, [r13 + rdi + 0x244]`, rdi 0 loaded from [r13 +
r8 + 0x18], r8 = guest r3 0x135C2FC0), called from line_test_cave's lt_core (lr 0x04BCA1A8) for a LINE_TEST variable
write (back chain 0x04BCA468): a world-space ray from (58.60, 2.88) to (58.60, -3.12), every line (the dump's FPRs and
r8 = 1), a cement block's base check at its start (fighters/cementoss/weapons, cm_start -> cm_tilt_of(0, 1)). The
GroundModule 0x135C2FC0 was the 0x10-byte placeholder class (vtable 0x100F87C4: {vtable, owner, 1, 0.0}; the weapon
kinds whose module row slot 5 is 0x02BCC788: Mario's pump 2, 0x5E, 0x86, 0x8A, 0xD4, 0x15A, 0x15C, 0x173 and Greninja's
own rows), whose ray check (vt +0x474) is `li r3, 0` (0x02BCE168): lt_core calls the full one (0x02C39FB4) directly,
which reads +0x18 past the object's end (heap bytes nobody wrote: 0 on the host, something else on the guest, which went
on with the weapons and the stage collision different from frame 8560).

Why a block had that GroundModule: the cement kinds use Mario's fireball's row (the full 0xEC-byte class), so lt_core
was given another object's accessor. lt_var takes it from acmd_ext's cache (acc_of: 64 {WorkModule, accessor} pairs,
filled by the per-frame hook after an object's ACMD, never cleared, kept across battles). A new block's first status
runs before its first per-frame hook, so its WorkModule is looked up before it is in the cache; when an earlier object
(this battle's or an earlier one's: the pools are at the same addresses every battle) had a WorkModule at the same
address, acc_of returns that object's accessor (r11 0x04B970B0 in the dump: entry 22 hit). The pool accessor 0x12EFF978
(the placeholder's owner) held a pump-like weapon at some point; its module pointers outlive it.

The words (all read from the input and asserted):
- lt_core's ray call (the `bctrl` after `lis r12, 0x02C3 / ori r12, r12, 0x9FB4 / mtctr r12`, found in line_test's
  region) -> `bl lg_ray`: the call goes on (`bctr`, ctr still the ray check, back to the word after) only for a
  GroundModule in MEM2 whose vtable is in the executable's data and has the game's full ray check at +0x474 (the six
  GroundModule classes that have one) and whose +0x18 object is in MEM2; otherwise r3 0 (nothing met: the end, the
  whole length, as a ray that meets no line). The game's own callers reach the ray check through that vtable slot.
- WM_RESET 0x02BF5864 (the object's set-up, every class: r31 the accessor, r0 r10 ctr free; a `b` to the reset chain)
  -> `b TRAMP` 0x037EE50C (zero in the chain: the Havok cave's zero run, a `b` from 0x02BF5864 can't reach the cave) ->
  lg_wmr: every cache entry keyed by the object's WorkModule ([r31 + 0x28]) whose accessor isn't r31 is cleared (both
  words), then the chain the hook had. A new object's WorkModule is then never answered with a dead object's
  accessor: until its first per-frame hook it isn't in the cache (acc_of 0: LINE_* read 0, as a fresh object's always
  did), then it is its own. An entry with r31 itself (an object set up again, a pooled accessor reused with its own
  WorkModule) is kept: that mapping is right, and a live object's LINE_* go on as before.

No writable data (the cache is acmd_ext's, in the snapshot's cave range). Region line_guard in tools/exe_layout.py
(0x04C29000 - 0x04C2A000; the text grows to it): 'LGD1', the hooked words' old values, the code.
Test: tools/line_guard_test.py OUT IN (unicorn, on the executable's own code).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('line_guard')
MAGIC = 0x4C474431               # 'LGD1'
CODE_AT = CAVE + 0x10
RAY_N = LT.RAY_N                 # 0x02C39FB4: GroundModule ray check with the normal (GM, from, dir, out, normal, all)
RAY_VT = 0x474                   # its slot in the GroundModule vtables (0x100D35EC - 0x100D3178, 0x101071E8 - 0x10106D74)
RAY_CALL = (0x3D800000 | (RAY_N >> 16), 0x618C0000 | (RAY_N & 0xFFFF), 0x7D8903A6, 0x4E800421)
#                                lis r12, hi / ori r12, r12, lo / mtctr r12 / bctrl (lt_core's call)
CMPWI_R3_0 = 0x2C030000
LWZ_GM = 0x807F002C              # lt_core: lwz r3, 0x2C(r31) (the GroundModule), then cmpwi / beq ltc_none
WM_RESET = 0x02BF5864            # the object's set-up (a `b` to the reset chain)
TRAMP = 0x037EE50C               # zero in c5f30431 and the chain (0x037EE500 - 0x037EE508 acmd_vars', 0x037EE510 got_hit's)
MEM2_LO, MEM2_HI = 0x10000000, 0x80000000
DATA_LO, DATA_HI = 0x10000000, 0x10D00000    # the executable's data sections (vtables)
NULL_GM_VT, NULL_GM_RAY = 0x100F87C4, 0x02BCE168   # the placeholder class and its ray check (li r3, 0; blr)


def find(w):
    """the sites, from the input's words"""
    s = {}
    hits = [a for a in range(LT.CAVE, LT.LIMIT - 12, 4) if all(w(a + 4 * i) == x for i, x in enumerate(RAY_CALL))]
    assert len(hits) == 1, 'lt_core\'s ray call: %d found in 0x%08X - 0x%08X' % (len(hits), LT.CAVE, LT.LIMIT)
    s['ray_bctrl'] = hits[0] + 12
    assert w(hits[0] + 16) == CMPWI_R3_0, 'lt_core: no cmpwi r3, 0 after the ray call'
    assert w(hits[0] - 0x28) == LWZ_GM and w(hits[0] - 0x24) == CMPWI_R3_0, 'lt_core: the GroundModule load moved'
    lab = LT.find(w)
    acc_of = lab['acc_of']
    a1, a2, a3 = w(acc_of), w(acc_of + 4), w(acc_of + 8)
    assert a1 >> 16 == 0x3D60 and a2 >> 16 == 0x396B and a3 >> 16 == 0x3980, 'acc_of 0x%08X: not lis r11 / addi / li r12' % acc_of
    s['acc_of'] = acc_of
    s['cache'] = ((a1 & 0xFFFF) << 16) + (a2 & 0xFFFF) - (0x10000 if a2 & 0x8000 else 0)
    s['cache_n'] = a3 & 0xFFFF
    assert [w(acc_of + 12 + 4 * i) for i in range(2)] == [0x800B0000, 0x7C001840], 'acc_of: its loop (key at +0)'
    assert w(acc_of + 0x30) == 0x806B0004, 'acc_of: its hit (accessor at +4)'
    s['wm_prev'] = LT.bdecode(WM_RESET, w(WM_RESET))
    return s


def src(s):
    D = dict(s, ray=RAY_N, vt=RAY_VT, m2lo=MEM2_LO >> 16, m2hi=MEM2_HI >> 16, dlo=DATA_LO >> 16, dhi=DATA_HI >> 16,
             ray_h=RAY_N >> 16, ray_l=RAY_N & 0xFFFF, back=s['ray_bctrl'] + 4,
             cache_ha=(s['cache'] + 0x8000) >> 16, cache_lo=(s['cache'] & 0xFFFF) - (0x10000 if s['cache'] & 0x8000 else 0))
    return """
# --- lt_core's ray call (its bctrl -> bl here; r3 the GroundModule (not 0), r4 - r8 the arguments, ctr / r12 the ray
#     check, lr the word after the bctrl; r0 r11 r12 free, cr0 free): on only for a GroundModule of a class with the
#     game's own ray check, else r3 0 (nothing met)
lg_ray:
        lis r11, 0x%(m2lo)04X
        cmplw r3, r11
        blt lgr_no
        lis r11, 0x%(m2hi)04X
        cmplw r3, r11
        bge lgr_no
        andi. r0, r3, 3
        bne lgr_no
        lwz r11, 0(r3)                  # its vtable: in the executable's data
        lis r0, 0x%(dlo)04X
        cmplw r11, r0
        blt lgr_no
        lis r0, 0x%(dhi)04X
        cmplw r11, r0
        bge lgr_no
        andi. r0, r11, 3
        bne lgr_no
        lwz r11, 0x%(vt)X(r11)          # its ray check: the game's full one (the placeholder class's is li r3, 0)
        lis r0, 0x%(ray_h)04X
        ori r0, r0, 0x%(ray_l)04X
        cmplw r11, r0
        bne lgr_no
        lwz r11, 0x18(r3)               # the object the ray check reads +0x244 of
        lis r0, 0x%(m2lo)04X
        cmplw r11, r0
        blt lgr_no
        lis r0, 0x%(m2hi)04X
        cmplw r11, r0
        bge lgr_no
        bctr                            # the ray check, back to 0x%(back)08X
lgr_no:
        li r3, 0
        blr

# --- WM_RESET -> TRAMP -> here (the object's set-up: r31 the accessor; r0 r10 ctr free): acmd_ext's cache entries
#     keyed by its WorkModule with another accessor cleared (a dead object's, whose WorkModule address it has now;
#     an entry with its own accessor is kept), then the chain
lg_wmr:
        stwu r1, -0x10(r1)
        stw r11, 8(r1)
        lwz r10, 0x28(r31)              # its WorkModule
        lis r11, 0x%(cache_ha)04X
        addi r11, r11, %(cache_lo)d
        li r0, %(cache_n)d
        mtctr r0
lgw_loop:
        lwz r0, 0(r11)
        cmplw r0, r10
        bne lgw_next
        lwz r0, 4(r11)
        cmplw r0, r31                   # its own (the same object set up again): kept
        beq lgw_next
        li r0, 0
        stw r0, 0(r11)
        stw r0, 4(r11)
lgw_next:
        addi r11, r11, 8
        bdnz lgw_loop
        lwz r11, 8(r1)
        addi r1, r1, 0x10
        b 0x%(wm_prev)08X
lg_end:
""" % D


def build(w):
    """{address: word}, the labels, the sites: over an executable of the chain without this cave"""
    assert not present(w), 'line_guard is already in this executable'
    s = find(w)
    assert w(TRAMP) == 0, 'the trampoline 0x%08X is taken (0x%08X)' % (TRAMP, w(TRAMP))
    assert w(NULL_GM_VT + RAY_VT) == NULL_GM_RAY and w(NULL_GM_RAY) == 0x38600000, 'the placeholder GroundModule moved'
    for a in range(CAVE, LIMIT, 4):
        try:
            v = w(a)
        except Exception:  # noqa: BLE001
            break
        assert v == 0, 'the region 0x%08X is not empty (0x%08X)' % (a, v)
    a = Asm(CODE_AT)
    a.asm(src(s))
    code = a.words()
    L = dict(a.labels)
    assert CODE_AT + 4 * len(code) <= LIMIT, 'line_guard: the cave is full'
    out = {CAVE: MAGIC, CAVE + 4: w(s['ray_bctrl']), CAVE + 8: w(WM_RESET)}
    out.update({CODE_AT + 4 * i: x for i, x in enumerate(code)})
    out[s['ray_bctrl']] = LT.branch(s['ray_bctrl'], L['lg_ray']) | 1        # bl
    out[WM_RESET] = LT.branch(WM_RESET, TRAMP)
    out[TRAMP] = LT.branch(TRAMP, L['lg_wmr'])
    return out, L, s


def hooks(s):
    return (s['ray_bctrl'], WM_RESET, TRAMP)


def present(w):
    try:
        return w(CAVE) == MAGIC
    except Exception:  # noqa: BLE001
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of tools/exe_chain.py\'s chain')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    if present(img.w):
        text = ''
    else:
        words, L, s = build(img.w)
        rel = img.relocs()
        for at in hooks(s):
            assert not any(at + i in rel for i in range(4)), 'hooked word 0x%08X has a relocation' % at
        text = ' '.join(XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())])
        sys.stderr.write('line_guard: code 0x%08X - 0x%08X; lt_core\'s ray call 0x%08X -> lg_ray; WM_RESET 0x%08X -> '
                         '0x%08X -> lg_wmr (cache 0x%08X x %d, on to 0x%08X)\n' % (
                             CODE_AT, L['lg_end'], s['ray_bctrl'], WM_RESET, TRAMP, s['cache'], s['cache_n'],
                             s['wm_prev']))
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)


if __name__ == '__main__':
    main()
