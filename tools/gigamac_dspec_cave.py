#!/usr/bin/env python3
"""GigaMac v23: SLOT_FACE, a variable that turns another fighter (fighters/gigamac/README.md "GigaMac v23"). His down
special's stand pulls fighters toward it, and a pulled fighter is made to face him every frame of the pull; nothing
in MSC or ACMD could set another fighter's facing (the position variables read it only: docs/position-variables.md).

  SLOT_FACE = 0x0F0003CE (WorkModule float, user variable 0x3CE: hv_var's chain, docs/native-notes.md "User variables")
    write +n / -n (n = the player slot 1 - 8): the fighter in slot n faces right (+) / left (-): PostureModule(0, lr)
      (set_lr) then PostureModule(2) (its model turned to the facing, as the status trail's turn does: tools/
      acmd_ext_cave.py ts_face), through the MSC module wrapper (0x030B2AB8) on that fighter's accessor. An empty
      slot, a fighter not live (its entry byte +0x1E under 4), 0 or |n| > 8: nothing.
    read: 0.
  Any object may write it (fighters and articles, ACMD or MSC: Sm4shCommand's SLOT_FACE alias).

Prints rpx_patch.py arguments for an executable of the GigaMac chain (tools/gigamac_exe_build.py step 10, after
tools/weapon_expand_append.py's Giga Mac Platinum article); on an executable that has it, prints nothing.

  python3 tools/gigamac_dspec_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/gigamac_dspec_cave_test.py OUT.rpx IN.rpx      (unicorn: the variable through hv_var's chain, and
                                                               the Platinum weapon kind's data)

The hook: hv_var's last test (`hvv_zero`, a `b` to the next variable handler: Cementoss's cem_var_hook on this chain,
then Line_Test's lt_var, ...) is pointed at gf_var, which answers 0x3CE and hands every other index to the handler
the `b` went to. Its convention (tools/line_test_cave.py lt_var): r31 the WorkModule, r30 the index, r29 1 for a write,
the written float at 0x18(r1) of user_entry's frame (0x40, r27 - r31 saved at 0x1C), r27 / r28 free; out through
user_entry's ue_out (a read gets f1, a write its value back), or ue_zero (a read of 0).

Space: tools/exe_layout.py region 'gigamac_dspec' (0x04C19000 - 0x04C1A000; the text grows to it):
  +0x000 'GMD1', +0x010 the code.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402

try:
    import exe_layout as XL  # noqa: E402
    CAVE, LIMIT = XL.span('gigamac_dspec')
except (ImportError, KeyError):
    XL = None
    CAVE, LIMIT = 0x04C19000, 0x04C1A000
MAGIC = 0x474D4431               # 'GMD1'
CODE_AT = CAVE + 0x10
VAR = 0x3CE                      # SLOT_FACE (0x0F0003CE)
FIGHTERS = 0x1035184C            # [[FIGHTERS]]: +0 entries, +8 count (tools/acmd_ext_cave.py)
FIGHTER_ENTRY = 0x76B0           # entry: +0xC accessor, byte +0x1E >= 4 live
LIVE = 4
POSTURE_W = 0x030B2AB8           # MSC PostureModule wrapper (ctx {0, accessor}, args {array, count})
SET_LR, UPDATE_ROT = 0, 2        # PostureModule ops: set_lr(lr), update_rot_y_lr
ONE_HI, MONE_HI = 0x3F80, 0xBF80


def build(s):
    """(words from CODE_AT, labels) with the hv_var chain's sites s (line_test_cave.find)"""
    p = dict(var=VAR, nxt=s['hvv_next'], ue_out=s['ue_out'], ue_zero=s['ue_zero'], fh=(FIGHTERS + 0x8000) >> 16,
             fl=FIGHTERS & 0xFFFF, fl_s=FIGHTERS & 0xFFFF if FIGHTERS & 0xFFFF < 0x8000 else (FIGHTERS & 0xFFFF) - 0x10000,
             fe=FIGHTER_ENTRY, live=LIVE, pw=POSTURE_W, set_lr=SET_LR, upd=UPDATE_ROT, one=ONE_HI, mone=MONE_HI)
    a = Asm(CODE_AT)
    a.asm("""
# --- gf_var (from hvv_zero: r31 WorkModule, r30 index, r29 write, the written float at 0x18(r1)) --------------------
gf_var:
        cmplwi r30, %(var)d
        bne gf_next
        cmpwi r29, 0
        beq gf_zero                     # a read: 0
        lfs f1, 0x18(r1)
        fctiwz f1, f1
        stfd f1, 0x08(r1)
        lwz r28, 0x0C(r1)               # n (signed)
        mr r27, r28
        cmpwi r28, 0
        bge gf_abs
        li r0, 0
        subf r27, r28, r0               # |n|
gf_abs:
        addi r27, r27, -1               # its slot 0 - 7
        cmplwi r27, 7
        bgt gf_done                     # 0, or past slot 8
        lis r12, %(fh)d
        lwz r12, %(fl_s)d(r12)
        cmpwi r12, 0
        beq gf_done
        lwz r12, 0(r12)
        cmpwi r12, 0
        beq gf_done
        lwz r0, 8(r12)                  # the table's count
        cmplw r27, r0
        bge gf_done
        lwz r12, 0(r12)                 # its entries
        cmpwi r12, 0
        beq gf_done
        mulli r0, r27, %(fe)d
        add r12, r12, r0
        lbz r0, 0x1E(r12)
        cmplwi r0, %(live)d
        blt gf_done                     # not live (not loaded in yet)
        lwz r27, 0xC(r12)               # its module accessor
        cmpwi r27, 0
        beq gf_done
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        lis r0, %(one)d                 # lr: +1.0 / -1.0
        cmpwi r28, 0
        bgt gf_pos
        lis r0, %(mone)d
gf_pos:
        stw r0, 0x24(r1)
        li r0, %(set_lr)d
        stw r0, 0x20(r1)
        li r3, 2
        bl gf_call                      # PostureModule(0, lr)
        li r0, %(upd)d
        stw r0, 0x20(r1)
        li r3, 1
        bl gf_call                      # PostureModule(2): the model turned
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
gf_done:
        b 0x%(ue_out)08X
gf_zero:
        b 0x%(ue_zero)08X
gf_next:
        b 0x%(nxt)08X

# --- gf_call(r3 the word count; r27 the accessor; the words at 0x20(r1) of gf_var's frame): the MSC wrapper ---------
gf_call:
        stw r3, 0x1C(r1)                # args {0x20(r1), count} at 0x18; ctx {0, accessor} at 0x10
        addi r0, r1, 0x20
        stw r0, 0x18(r1)
        li r0, 0
        stw r0, 0x10(r1)
        stw r27, 0x14(r1)
        mflr r0
        stw r0, 0x30(r1)
        addi r3, r1, 0x10
        addi r4, r1, 0x18
        bl 0x%(pw)08X
        lwz r0, 0x30(r1)
        mtlr r0
        blr
""" % p)
    return a.words(), a.labels


def sites(w):
    import line_test_cave as LT
    s = LT.find(w)
    return s


def patches(w):
    s = sites(w)
    words, labels = build(s)
    out = {CAVE: MAGIC}
    out.update({CODE_AT + 4 * i: x for i, x in enumerate(words)})
    off = labels['gf_var'] - s['hvv_zero']
    assert -0x2000000 <= off < 0x2000000
    out[s['hvv_zero']] = (18 << 26) | (off & 0x3FFFFFC)
    return out, s, labels


def patched(w):
    try:
        return w(CAVE) == MAGIC
    except KeyError:
        return False


def words(w):
    """{address: (old, new)} (asserts the hook's word, a `b`, and the free region)"""
    assert not patched(w), 'already applied'
    pt, s, _l = patches(w)
    out = {}
    for a, x in sorted(pt.items()):
        try:
            o = w(a)
        except KeyError:            # past the text: the grown part reads zero
            o = 0
        if a == s['hvv_zero']:
            assert o >> 26 == 18 and o & 3 == 0, '0x%08X: 0x%08X, not hvv_zero\'s b' % (a, o)
        else:
            assert CAVE <= a < LIMIT and o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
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
    sys.stderr.write('gigamac down special (SLOT_FACE): %s\n' % ('%d words' % (len(out) - 2) if out else 'already applied'))


if __name__ == '__main__':
    main()
