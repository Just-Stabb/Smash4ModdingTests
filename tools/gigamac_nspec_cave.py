#!/usr/bin/env python3
"""GigaMac v18: his neutral special's line and body boxes in the collision code (fighters/gigamac/README.md "GigaMac v18").
For kind 0x49 ONLY, in his neutral special (0x157 SpecialNStart's status, 0x15B the punch): the line (Part 0 / hitbox id 0
in 0x15B) wins every clank and meets every projectile; the body boxes (Part 2 / ids 3 - 7, in 0x157 and 0x15B: HitBits 0,
Clang 1, made by his MSC, gigamac.c gm_ns_body_boxes) meet projectiles only, always win, and show the guard mark there.
Prints rpx_patch.py arguments for an executable of the GigaMac chain (tools/gigamac_exe_build.py step 9); on an
executable that has it, prints nothing.

  python3 tools/gigamac_nspec_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/gigamac_nspec_cave_test.py OUT.rpx IN.rpx      (unicorn: both hooks at their places in the game's code)

The game's clank (docs/native-notes.md "Clanks", "The collision pair pass"):
- DETECTION: the collision manager runs the pair pass 0x02C0F6F0(A, B, flag) for every container of list type A
  against every one of type B; (0, 0) is attack / attack (the clank). r30 / r31 are A's / B's container (+0xC its
  entries: one 0x174 entry per Part, +0x14 the type, +0x1C the owner's category: 0 fighter, 1 weapon, 4 item),
  r23 / r24 the A / B entry; per node pair the bounding boxes, then the node masks 0x02D42C44(A node, B node) (0: no
  meeting; a Clang 0 hitbox meets no hitbox, HitBits 0 hits nothing but other hitboxes), then the shapes and a record
  on both sides. An attack container is its AttackModule + 8; AttackModule +4 the owner's module accessor (the
  fighter's: fighter + 0x230, fighter +0x28 = it, fighter +4 = the kind; accessor +0x7264 the StatusModule: +0x48 the
  status; +0x72A8 the EffectModule).
- RESOLUTION (0x02C0A708, each side on its own record r25: +8 the contact point, +0x1C the other's category, +0x26 the
  other's hitbox id, +0x27 its own): r31 its own AttackModule, r26 the other's, f28 its damage, f29 the other's (x its
  owner's multipliers); f12 = f28 - battle_object param 55 (9.0); 0x02C0A7CC `fcmpu cr0, f12, f29`, bge -> the record
  is dropped (it goes on), else it loses (Rebound 1: a rebound; 0: its AttackModule +0x120, the attack cancelled; a
  projectile that loses a clank is removed by its own code: inferred, the weapons' hit / clank callbacks).

1. PAIR (0x02C0F8EC - 0x02C0F8F8: the pass's mask test 0x02D42C44(r26, r21) and its `cmpwi r3, 0`): the game's test first; then, for a side that is HIS (a fighter's
   attack container, kind 0x49) on his line (its entry Part 0 in 0x15B) or his body boxes (Part 2 in 0x157 / 0x15B):
   in the clank pass (both containers type 0) against a projectile (the other container's category 1): 1 (they meet,
   whatever the masks: a projectile's Clang 0 / transcendent hitbox too); the body boxes against anything else, or in
   any other pass: 0 (never a fighter's attack, a shield, a reflector, a hurtbox); the line otherwise: the game's.
2. RESOLVE (0x02C0A7C0 - 0x02C0A7CC: f29 = its damage x the multipliers, f12 = f28 - param 55, the compare, all done
   in the cave): his line (own id 0 in 0x15B) or a body box (own id 3 - 7 in 0x157 /
   0x15B): f12 = f29 (it goes on: bge); a body box's record against a projectile: the guard mark (common 0x0100001F,
   PtcCommonGuardMark: the mark the game puts on a hit that meets a shield or an invincible body: "nothing taken") at
   the contact point at size MARK_SIZE (EffectModule vt +0x44, the call the shield-hit listener 0x02C2CD28 makes). The
   other side his line / body box: f12 = f29 - 1 (it loses, whatever the damages). Anything else: the game's compare.
   The flags are compared after (cr0 from the replaced fcmpu).

Space: tools/exe_layout.py region 'gigamac_nspec' (0x04C18000 - 0x04C19000; the text grows to it):
  +0x000 'GMN1', +0x010 the code, then its constants.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402

try:
    import exe_layout as XL  # noqa: E402
    CAVE, LIMIT = XL.span('gigamac_nspec')
except (ImportError, KeyError):
    XL = None
    CAVE, LIMIT = 0x04C18000, 0x04C19000
MAGIC = 0x474D4E31               # 'GMN1'
CODE_AT = CAVE + 0x10
KIND = 0x49
ST_START, ST_PUNCH = 0x157, 0x15B
PART_LINE, PART_BODY = 0, 2      # gigamac.c: the line Part 0, the pull Part 1, the body boxes Part 2
ID_LINE, ID_BODY_LO, ID_BODY_HI = 0, 3, 7
ENTRY = 0x174                    # a Part's collision entry
WEAPON = 1                       # container / record category of a weapon (a projectile)
MARK = 0x0100001F                # common PtcCommonGuardMark
MARK_SIZE = 2.0
FIGHTER_TO_ACC = 0x230
ACC, KIND_AT = 0x28, 4
STATUS_MOD, EFFECT_MOD = 0x7264, 0x72A8
ZERO_VEC = 0x10575A30            # the shield-hit listener's r6 (rotation: zero)

# The cave is past a `bl`'s reach (32 MB) from both sites, so each hook is a far call over four of the game's words
# (no branch lands inside them), which the cave does first / last:
PAIR_HOOK = 0x02C0F8EC           # mr r3, r26 / mr r4, r21 / bl 0x02D42C44 / cmpwi r3, 0  ->  lis / ori / mtctr / bctrl r12
MASKS = 0x02D42C44
RESOLVE_HOOK = 0x02C0A7C0        # fmuls f29, f30, f1 / lfs f13, 0xDC(r12) / fsubs f12, f28, f13 / fcmpu cr0, f12, f29
#                                  ->  lis / ori / mtctr / bctrl r11 (r12 holds the param table the lfs reads)
ORIGINAL = {PAIR_HOOK: 0x7F43D378, PAIR_HOOK + 4: 0x7EA4AB78, PAIR_HOOK + 8: 0x48133351, PAIR_HOOK + 12: 0x2C030000,
            RESOLVE_HOOK: 0xEFBE0072, RESOLVE_HOOK + 4: 0xC1AC00DC, RESOLVE_HOOK + 8: 0xED9C6828,
            RESOLVE_HOOK + 12: 0xFC0CE800}


def build():
    """(words from CODE_AT, labels)"""
    p = dict(kind=KIND, start=ST_START, punch=ST_PUNCH, body_off=PART_BODY * ENTRY, idl=ID_LINE, idb0=ID_BODY_LO,
             idb1=ID_BODY_HI, weapon=WEAPON, f2a=FIGHTER_TO_ACC, acc=ACC, kind_at=KIND_AT, st=STATUS_MOD,
             em=EFFECT_MOD, masks=MASKS, mark_hi=MARK >> 16, mark_lo=MARK & 0xFFFF, zv_hi=ZERO_VEC >> 16,
             zv_lo=ZERO_VEC & 0xFFFF)
    a = Asm(CODE_AT)
    a.asm("""
# owner_st(r3 = an AttackModule) -> r3 = his status (kind 0x49, a fighter's), else -1. Leaf: r0, r3, r7 - r9
owner_st:
        lwz r7, 4(r3)                   # the module accessor
        cmpwi r7, 0
        beq own_no
        addi r8, r7, -%(f2a)d           # the fighter
        lwz r0, %(acc)d(r8)
        cmpw r0, r7
        bne own_no
        lwz r0, %(kind_at)d(r8)
        cmpwi r0, %(kind)d
        bne own_no
        lwz r9, %(st)d(r7)
        cmpwi r9, 0
        beq own_no
        lwz r3, 0x48(r9)
        blr
own_no: li r3, -1
        blr

# mark_part(r3 = a container, r4 = its entry) -> r3 = 1 his line, 2 his body boxes, 0 neither. Leaf: r0, r3 - r10, LR
# kept in r10
mark_part:
        mflr r10
        lwz r0, 0x14(r3)                # an attack container
        cmpwi r0, 0
        bne mp_no
        lbz r0, 0x1C(r3)                # a fighter's (the container's category: a BYTE, id >> 28; +0x1D - 0x1F not ours)
        cmpwi r0, 0
        bne mp_no
        lwz r5, 0xC(r3)
        subf r6, r5, r4                 # the entry's offset: Part x 0x174
        addi r3, r3, -8                 # its AttackModule
        bl owner_st
        mtlr r10
        cmpwi r6, 0
        bne mp_body
        cmpwi r3, %(punch)d
        bne mp_no
        li r3, 1
        blr
mp_body:
        cmpwi r6, %(body_off)d
        bne mp_no
        cmpwi r3, %(start)d
        beq mp_b
        cmpwi r3, %(punch)d
        bne mp_no
mp_b:   li r3, 2
        blr
mp_no:  mtlr r10
        li r3, 0
        blr

# mark_id(r3 = an AttackModule, r4 = a hitbox id) -> r3 = 1 line, 2 body, 0. Leaf: r0, r3 - r10
mark_id:
        mflr r10
        lbz r0, 0x24(r3)                # its container's category (AttackModule + 8 + 0x1C: a byte): a fighter's
        cmpwi r0, 0
        bne mi_no
        bl owner_st
        mtlr r10
        cmpwi r4, %(idl)d
        bne mi_body
        cmpwi r3, %(punch)d
        bne mi_no
        li r3, 1
        blr
mi_body:
        cmplwi r4, %(idb0)d
        blt mi_no
        cmplwi r4, %(idb1)d
        bgt mi_no
        cmpwi r3, %(start)d
        beq mi_b
        cmpwi r3, %(punch)d
        bne mi_no
mi_b:   li r3, 2
        blr
mi_no:  mtlr r10
        li r3, 0
        blr

# 1. PAIR: from 0x02C0F8EC (bctrl); the pass's r26 / r21 nodes, r30 / r31 containers, r23 / r24 entries. Returns
# r3 (0: no meeting) and cr0 = cmpwi r3, 0
pair:   stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r29, 0x1C(r1)
        stw r28, 0x18(r1)
        mr r3, r26                      # the replaced words
        mr r4, r21
        bl 0x%(masks)08X                # the game's mask test
        mr r29, r3
        mr r3, r30
        mr r4, r23
        bl mark_part
        mr r28, r3                      # A's mark
        mr r3, r31
        mr r4, r24
        bl mark_part                    # B's
        or. r0, r3, r28
        beq pr_game
        cmpwi r28, 0
        beq pr_b
        mr r5, r28
        lbz r6, 0x1C(r31)               # the other side's category (a byte)
        b pr_dec
pr_b:   mr r5, r3
        lbz r6, 0x1C(r30)
pr_dec: lwz r7, 0x14(r30)
        lwz r8, 0x14(r31)
        or. r7, r7, r8                  # 0: the clank pass (attack / attack)
        li r3, 0
        bne pr_other
        cmpwi r6, %(weapon)d
        bne pr_other
        li r3, 1                        # against a projectile: they meet
        b pr_ret
pr_other:
        cmpwi r5, 2
        beq pr_ret                      # the body boxes: no meeting
pr_game:
        mr r3, r29
pr_ret: lwz r28, 0x18(r1)
        lwz r29, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        cmpwi r3, 0                     # the replaced compare
        blr

# 2. RESOLVE: from 0x02C0A7C0 (bctrl); r31 own AttackModule, r26 the other's, r25 the record, f28 its damage, f30 x f1
# the other's, r12 the battle_object param table. Returns with cr0 = fcmpu(f12', f29)
resolve:
        fmuls f29, f30, f1              # the replaced words: the other's damage, f12 = own - param 55
        lfs f13, 0xDC(r12)
        fsubs f12, f28, f13
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        mr r3, r31
        lbz r4, 0x27(r25)               # its own hitbox id
        bl mark_id
        cmpwi r3, 0
        beq rs_other
        cmpwi r3, 2
        bne rs_win
        lbz r0, 0x1C(r25)               # a body box against a projectile: the mark (the record's category: a byte)
        cmpwi r0, %(weapon)d
        bne rs_win
        lwz r3, 4(r31)
        lwz r3, %(em)d(r3)              # his EffectModule
        cmpwi r3, 0
        beq rs_win
        lwz r11, 0(r3)
        lwz r0, 0x44(r11)
        mtctr r0
        lis r4, 0x%(mark_hi)X
        ori r4, r4, 0x%(mark_lo)X
        addi r5, r25, 8                 # the contact point
        lis r6, 0x%(zv_hi)X
        ori r6, r6, 0x%(zv_lo)X
        li r7, 0
        li r8, -1
        li r9, 0
        li r10, 0
        lis r12, mark_size@ha
        lfs f1, mark_size@l(r12)
        bctrl
rs_win: fmr f12, f29                    # it goes on
        b rs_cmp
rs_other:
        mr r3, r26
        lbz r4, 0x26(r25)               # the other's hitbox id
        bl mark_id
        cmpwi r3, 0
        beq rs_cmp
        lis r12, one@ha
        lfs f0, one@l(r12)
        fsubs f12, f29, f0              # it loses
rs_cmp: fcmpu cr0, f12, f29
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

one:        .float 1.0
mark_size:  .float %(size)r
""" % dict(p, size=float(MARK_SIZE)))
    words = a.words()
    assert CODE_AT + 4 * len(words) <= LIMIT, 'cave too long'
    return words, dict(a.labels)


def far_call(fn, r):
    """lis rR, hi / ori rR, rR, lo / mtctr rR / bctrl"""
    return [(15 << 26) | (r << 21) | (fn >> 16), (24 << 26) | (r << 21) | (r << 16) | (fn & 0xFFFF),
            0x7C0903A6 | (r << 21), 0x4E800421]


def patches():
    words, labels = build()
    out = {CAVE: MAGIC}
    out.update({CODE_AT + 4 * i: w for i, w in enumerate(words)})
    for i, x in enumerate(far_call(labels['pair'], 12)):
        out[PAIR_HOOK + 4 * i] = x
    for i, x in enumerate(far_call(labels['resolve'], 11)):
        out[RESOLVE_HOOK + 4 * i] = x
    return out


def patched(w):
    try:
        return w(CAVE) == MAGIC
    except KeyError:
        return False


def words(w):
    """{address: (old, new)} (asserts the hooks' words and the free region)"""
    assert not patched(w), 'already applied'
    out = {}
    for a, x in sorted(patches().items()):
        try:
            o = w(a)
        except KeyError:            # past the text: the grown part reads zero
            o = 0
        if a in ORIGINAL:
            assert o == ORIGINAL[a], '0x%08X: 0x%08X, not the game\'s (0x%08X)' % (a, o, ORIGINAL[a])
        elif CAVE <= a < LIMIT:
            assert o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
        out[a] = (o, x)
    return out


def grow_args(end):
    if XL is not None:
        return XL.grow_args(end)
    return ['textregion:0x%X' % (end - 0x02000000), 'grow:0x%08X' % end]


def args(w):
    """the rpx_patch.py arguments ([] when the executable has the cave)"""
    if patched(w):
        return []
    return grow_args(LIMIT) + ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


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
    sys.stderr.write('gigamac neutral special: %s\n' % ('%d words' % (len(out) - 2) if out else 'already applied'))


if __name__ == '__main__':
    main()
