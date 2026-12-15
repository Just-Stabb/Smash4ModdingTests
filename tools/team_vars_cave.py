#!/usr/bin/env python3
"""team_vars v1: another fighter's team as a read-only variable, for MSC and ACMD (exe_chain.py step team_vars, after
yuya_stats). Prints rpx_patch.py arguments.

  python3 tools/team_vars_cave.py --rpx IN.rpx
  python3 tools/team_vars_test.py OUT.rpx IN.rpx                     (unicorn, the real code paths)

Why: TEAM / HURT_TEAM / ATTACK_TEAM (0x0F000334 - 336, tools/acmd_ext_cave.py) read the object's own TeamModule only,
and TeamModule's MSC ops only set teams, so nothing told one fighter (or its article: Yuya's Highway Star) another
fighter's team. This adds

  0x0F000510 + t  TEAM_OF  (read only) the TeamModule team id of target t, as a float: t = 0 self, 1 nearest opponent,
                  2 last fighter hit, 3 - 10 player slots 1 - 8 (the targets of docs/position-variables.md), and
                  0x0F00051C target 12 (the fighter this attack hit, exe_v46k); -1 when the target is no fighter (an
                  empty slot, a slot whose entry isn't live, no opponent, "self" read by an article). 0x0F00051B
                  (t = 11) is not one of them (it goes on, as any other ID).

The team id is the word TEAM reads for self: the target's module accessor +0x6C (TeamModule) +8 (docs/native-notes.md
"Teams"). Where it comes from (static reading of the v288 executable, not traced in game):
  - the select's player record PLAYERINFO +0xC (0x03012EA0, from 0x028E208C(SEL, rules, slot, PSEL +0x9B)): with the
    rules' team byte (rules +0) on, the team colour 0x100B0290[SEL +5] (0 red, 1 blue, 2 green); in free-for-all the
    player colour PSEL +0x9B (the player number's own: a different one for each player);
  - the battle's set-up copies it into the FighterEntry (0x02FCCBA0 lwz r30, 0xc(r5) -> the create parameter +0x1C,
    then entry +0x18 / +0x48 at 0x02FCCF5C / 0x02FCCF64; other modes give 0x2710 there, 0x02FCCB24);
  - the fighter set-up 0x02E53E98 copies entry +0x18 into the module set-up's +0x94 / +0x98 (0x02E53ED4 / 0x02E53EE0),
    which the fighter keeps at accessor +0x14's module +0xAC;
  - the fighter's entry / rebirth sets TeamModule +8 (and the attack team +0x28, the hurt team +0x18) from that +0xAC,
    the TeamModule set-team pattern (+8 / +0x28 stored, then event 0x1A to the listeners at +0x3C): 0x026D8E30 -
    0x026D8F20, 0x02DB5478 - 0x02DB5490 (0x02DB52A0 / 0x02DB539C give 0x2712 / 0x2711 in a mode of their own).
  So in free-for-all every fighter's team id differs from every other's, and in a team battle teammates share it.
  Some modes' statuses set a captured fighter's team for a while (0x026D9384 / 0x026E47A8 / 0x02DDC704, game modes 9
  and 0x27 only, 0x026D9324); a fighter's articles get its team at their spawn (0x02B64740). Team Attack: not found in
  the code; the team id is the select's team either way (the hit filter compares the hurt / attack teams, not this).

How: the hook is position_vars_cave.py's get_float exit for category-F IDs of 0x400 or more (get_other, 0x037EDC94,
`b 0x04BADAF0`: costume_group's variables, then kirby_stat's 0x037EE160), read and asserted: tv_get answers ours and
goes on to what was there for every other ID. The target is found by position_vars itself: tv_get reads the target's
ACC variable (0x0F0002BC + t, target 12's 0x0F0002FB: the module accessor's bits as the float, read only) through the
get_float chain's common head (position_vars' get_hook, 0x037EDC78, as every WorkModule class's get_float reaches it),
so "self", "nearest opponent", "last fighter hit" and the slots are exactly the ones every other position variable
uses. Then [accessor +0x6C] +8. Nothing is written: a pure read of the game's state, deterministic (rollback-safe).

Writes: position_vars' set_float exit for IDs of 0x400 or more (0x037EDCB4, `b 0x0200F64C`: the game's own set_float
body, which would store into a category-F table nothing allocated) is hooked too (read and asserted): a write to one of
these IDs is dropped; every other ID goes on as before.

No writable data. Region team_vars (tools/exe_layout.py 0x04C35000 - 0x04C36000; the text grows to it).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('team_vars')
MAGIC = 0x54564131               # 'TVA1'
VAR = 0x0F000510                 # TEAM_OF + target
TARGETS = list(range(11)) + [12]
ACC = 0x0F0002BC                 # position_vars' ACC + target (0 - 10)
ACC12 = 0x0F0002FB               # target 12's ACC
GET_BASE = 0x0200F628            # WorkModuleImpl::get_float: its first word is `b` the chain's common head
GET_OTHER = 0x037EDC94           # position_vars get_hook's exit for IDs it doesn't serve (category F >= 0x400 too)
SET_OTHER = 0x037EDCB4           # position_vars set_hook's exit for them: `b 0x0200F64C`
SET_GAME = 0x0200F64C            # the game's set_float after its first instruction
# position_vars' get_hook, the words it starts with (category F and index < 0x400 -> posvar with r5 = 0)
HEAD_WORDS = (0x548B473E, 0x2C0B000F, 0x40820014, 0x548C022B, 0x4082000C, 0x38A00000)


def names():
    """{target: (name, ID)}"""
    nm = {0: 'SELF', 1: 'OPP', 2: 'LASTHIT', 12: 'ATKHIT'}
    nm.update({3 + s: 'SLOT%d' % (s + 1) for s in range(8)})
    return {t: ('%s_TEAM' % nm[t], VAR + t) for t in TARGETS}


def find(orig):
    """(head, get_prev, set_prev): the chain's common get_float head and the words the hooks replace"""
    w = orig(GET_BASE)
    head = LT.bdecode(GET_BASE, w)
    got = tuple(orig(head + 4 * i) for i in range(len(HEAD_WORDS)))
    assert got == HEAD_WORDS, 'get_float head 0x%08X is not position_vars\' get_hook: %s' % (
        head, ' '.join('%08X' % x for x in got))
    assert head + 4 * 7 == GET_OTHER, 'position_vars\' get_other is not at 0x%08X' % GET_OTHER
    get_prev = LT.bdecode(GET_OTHER, orig(GET_OTHER))
    assert not CAVE <= get_prev < LIMIT, 'already patched (get)'
    set_prev = LT.bdecode(SET_OTHER, orig(SET_OTHER))
    assert not CAVE <= set_prev < LIMIT, 'already patched (set)'
    assert set_prev == SET_GAME, 'set_float exit 0x%08X: b 0x%08X (want the game\'s 0x%08X)' % (SET_OTHER, set_prev,
                                                                                                   SET_GAME)
    return head, get_prev, set_prev


def src(head, get_prev, set_prev):
    D = dict(magic=MAGIC, v_hi=VAR >> 16, v_lo=VAR & 0xFFFF, acc=ACC & 0xFFFF, acc12=ACC12 & 0xFFFF, a_hi=ACC >> 16,
             head=head, get_prev=get_prev, sp_hi=set_prev >> 16, sp_lo=set_prev & 0xFFFF)
    return """
        .word 0x%(magic)08X
# tv_get (r3 the WorkModule, r4 the ID -> f1; reached by a `b` from get_float's path, so it returns to get_float's
# caller): TEAM_OF + t, the target's TeamModule team id (-1 none); every other ID goes on to what the exit held
tv_get:
        lis r11, %(v_hi)d
        ori r11, r11, %(v_lo)d
        subf r12, r11, r4               # t
        cmplwi r12, 12
        bgt tv_get_prev
        cmplwi r12, 11
        beq tv_get_prev
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r30, 0x28(r1)
        mr r31, r3
        mr r30, r4
        lis r4, %(a_hi)d
        ori r4, r4, %(acc12)d           # target 12: its own ACC
        cmplwi r12, 12
        beq tv_acc
        addi r4, r12, %(acc)d           # ACC + t
        oris r4, r4, %(a_hi)d
tv_acc:
        bl tv_head                      # f1: the target's module accessor's bits (0: no such fighter)
        stfs f1, 0x10(r1)
        lwz r12, 0x10(r1)
        li r3, -1
        cmpwi r12, 0
        beq tv_int
        lwz r12, 0x6C(r12)              # its TeamModule
        cmpwi r12, 0
        beq tv_int
        lwz r3, 8(r12)                  # its team id (the word TEAM reads)
tv_int:
        xoris r3, r3, 0x8000            # the int as a float
        stw r3, 0x1C(r1)
        lis r0, 0x4330
        stw r0, 0x18(r1)
        stw r0, 0x20(r1)
        lis r0, 0x8000
        stw r0, 0x24(r1)
        lfd f1, 0x18(r1)
        lfd f0, 0x20(r1)
        fsub f1, f1, f0
        frsp f1, f1
        mr r3, r31
        mr r4, r30
        lmw r30, 0x28(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr
tv_head:
        b 0x%(head)08X
tv_get_prev:
        b 0x%(get_prev)08X
# tv_set (set_float's path for category-F IDs of 0x400 or more; r11 the category, kept for the game's body): a write
# to TEAM_OF + t is dropped
tv_set:
        lis r12, %(v_hi)d
        ori r12, r12, %(v_lo)d
        subf r12, r12, r4
        cmplwi r12, 12
        bgt tv_set_prev
        cmplwi r12, 11
        beq tv_set_prev
        blr
tv_set_prev:                            # the game's body is past a b's reach from here: through ctr (r11 kept; the
        lis r12, %(sp_hi)d               # body sets r12 / r0 itself)
        ori r12, r12, %(sp_lo)d
        mtctr r12
        bctr
""" % D


def build(orig):
    head, get_prev, set_prev = find(orig)
    a = Asm(CAVE)
    a.asm(src(head, get_prev, set_prev))
    words = a.words()
    assert CAVE + 4 * len(words) <= LIMIT
    for x in range(CAVE, LIMIT, 4):
        try:
            v = orig(x)
        except Exception:          # noqa: BLE001  (past the text: free, it grows over it)
            v = 0
        assert v == 0, 'cave word 0x%08X not free' % x
    out = {CAVE + 4 * i: w for i, w in enumerate(words)}
    out[GET_OTHER] = LT.branch(GET_OTHER, a.addr('tv_get'))
    out[SET_OTHER] = LT.branch(SET_OTHER, a.addr('tv_set'))
    return out, a.labels, (head, get_prev, set_prev)


def present(w):
    try:
        return w(CAVE) == MAGIC
    except Exception:              # noqa: BLE001
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True)
    args = p.parse_args()
    import kind_expand as K
    img = K.Image(args.rpx)
    assert not present(img.w), 'team_vars is already in this executable'
    words, lab, (head, get_prev, set_prev) = build(img.w)
    print(' '.join(XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]))
    sys.stderr.write('team_vars: %d words, tv_get 0x%08X (get exit was b 0x%08X), tv_set 0x%08X (set exit was b 0x%08X), '
                     'head 0x%08X\n' % (len(words), lab['tv_get'], get_prev, lab['tv_set'], set_prev, head))


if __name__ == '__main__':
    main()
