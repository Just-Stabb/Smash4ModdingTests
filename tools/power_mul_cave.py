#!/usr/bin/env python3
"""power_mul v1: attack-power multipliers for any fighter or article, Ultimate's AttackModule::set_power_mul family
(docs/acmd-extra-commands.md "Power multipliers"). Built on Incineroar v2's executable (bb57c70e: motion_trail v1.1's
6aedc74c + his jab-3 motion entry and kind words).

  python3 tools/power_mul_cave.py --rpx IN.rpx [--out ARGS.txt]          (prints nothing on an exe that has it)
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/power_mul_cave.py --rpx IN.rpx)
  python3 tools/power_mul_test.py OUT.rpx IN.rpx                         (unicorn, the game's own power code)

Smash 4's AttackModule (accessor +0x50, vtable 0x10103524) already has every multiplier Ultimate's has: its power
function (vt +0x104, 0x02C09278: the damage a hitbox deals, from the hurt pass 0x02C420F8 with r6 = 0, and the damage
the knockback formula reads, 0x02C243C8 with r6 = 1) is the hitbox damage (data +0x18) x +0x84 x +0x88 x +0x74 (+ +0x78)
x +0x8C x +0x90 x +0x94 (skipped when r6 = 1: damage only) x ... x the staling (vt +0x424), and its reaction (knockback)
multiplier (vt +0x14C, 0x02C095B8) +0x9C (unless the hitbox has a fixed knockback, vt +0x12C) x +0xAC x +0xA0 x the
owner's. Ultimate's get_power (main.bin AttackModule vtable 0x4f695b8 + 0x158, 0x3dd580) is the same product: power_mul
(Ult +0xF0) = +0x84, power_mul_2nd = +0x88, power_mul_status = +0x74, power_add_status = +0x78, 3rd / 4th / 5th = +0x8C /
+0x90 / +0x94 (the 5th skipped for the knockback's damage there too). The AttackModule's init (vt +0x2C 0x02C07F7C, from
every object's set-up 0x02BF5954: a fighter's entry and respawn after a KO, a projectile's next shot) sets them all back
to 1 (0x02C08048 - 0x02C08080), as Ultimate's init (vt +0x38, 0x3db3f0) does. The game itself never calls the setters of
+0x90 (vt +0x20C), +0x94 (vt +0x21C) or +0xA0 (vt +0x244); MSC reaches +0x84 (AttackModule(0x271F)), +0x74 (0x2728: the
charged smash), +0x78 (0x272D), +0x9C (0x272E) only.

This cave gives them to ACMD and MSC as user variables (hv_var's chain: SET_FLOAT / Float_Var_Compare in ACMD, MSC's
WorkModuleF(0, ID) / WorkModule(0, value, ID)), on the object that runs the script (fighter or article):
  0x0F0003F8 POWER_MUL          +0x84  Ultimate's set_power_mul: damage and knockback; kept until set again or the KO
  0x0F0003F9 POWER_MUL_STATUS   +0x90  Ultimate's set_power_mul_status: damage and knockback; back to 1 at the fighter's
                                       next status change (Ultimate's status change resets power_mul_status: vt +0x7E8
                                       0x3e3f90). Kept in the unused 4th field (not +0x74: the game's charged smashes
                                       use that one)
  0x0F0003FA POWER_MUL_5TH      +0x94  Ultimate's set_power_mul_5th (Incineroar's Revenge): the damage only, the
                                       knockback computed from the damage without it; kept until set again or the KO
  0x0F0003FB REACTION_MUL       +0x9C  knockback multiplier (MSC 0x272E's); not for a fixed-knockback hitbox
  0x0F0003FC REACTION_MUL_3RD   +0xA0  knockback multiplier, every hitbox (Ultimate's set_reaction_mul_3rd, Revenge's)
A write sets the field (values below 0, or not a number, store 0; above 1000 store 1000); a read gives the field's
value. An object whose AttackModule is not the game's (vtable 0x10103524) reads 0 and ignores writes.
Throws: the thrown fighter's hit (0x02C2292C, called only from the throw 0x02E32F0C) takes the throw data's damage as it
is (no power function); its knockback multiplier is the thrower's vt +0x14C already (REACTION_MUL / _3RD apply). This
cave multiplies the throw's damage by POWER_MUL_STATUS x POWER_MUL_5TH (the two fields nothing in the game sets: a
vanilla throw stays byte-for-byte what it was) and figures its knockback from the damage without the 5th (Ultimate's
Revenge scales throws: its THROW / SPECIAL_S revenge_data entries, and a throw ends the buff, main.bin 0xab9654).
POWER_MUL (+0x84, which the game sets on some objects itself) is left off throws.

Hooks (every word replaced asserted first):
- hv_var's `hvv_zero` (a `b` to the next variable handler: Lucario's lk_var_hook in bb57c70e) -> pm_var, which answers
  0x3F8 - 0x3FC (r31 WorkModule, r30 the index, r29 1 for a write, the written float at 0x18(r1); acc_of the
  accessor; out through ue_out) and hands every other index on.
- STATUS_AT 0x02E88D00 (a fighter's status change: `b gh_chg`, got_hit's, which goes on to var_reset's vr_chg) ->
  pm_chg: +0x90 of the fighter's AttackModule set to 1.0 (an integer store: no FPR touched), then `b gh_chg`. r0, r3,
  r4, r12 used (free there: r0 r3-r12 LR).
- THR_AT 0x02C229F0 (`lfs f28, 0x18(r24)`: the throw's damage; r19 the thrower's AttackModule) -> pm_thr: the load,
  then x +0x90 x +0x94 (the game's AttackModule only); back at 0x02C229F4. r0, r12, f0 (free: just after a call).
- THK_AT 0x02C22ACC (`fmr f1, f28`: the damage the knockback function 0x02C216D8 gets; f2 - f4 its other arguments,
  kept) -> pm_thk: f1 = f28 / +0x94 (f28 when +0x94 is 0); back at 0x02C22AD0. r0, r12, f0.
Space: tools/exe_layout.py region 'power_mul' (0x04C21000 - 0x04C22000; the text grows to it): 'PMU1', the hooked
words' old values, code, data.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('power_mul')
MAGIC = 0x504D5531               # 'PMU1'
H_HV, H_CHG = CAVE + 4, CAVE + 8  # the hooked words' old targets (the next variable handler, gh_chg)
CODE_AT = CAVE + 0x10
AM_VT = 0x10103524               # the game's AttackModule
STATUS_AT = 0x02E88D00
# the throw's hit (0x02C2292C, only from the throw 0x02E32F0C: the thrower's AttackModule in r19 from 0x02C229C4, its
# throw data in r24 from vt +0x194 with the abs flag): its damage `lfs f28, 0x18(r24)` and the knockback's `fmr f1, f28`
# before the knockback function 0x02C216D8 (the throw's knockback multiplier is already the thrower's vt +0x14C,
# 0x02C22AA8: REACTION_MUL / REACTION_MUL_3RD reach throws as they are)
THR_AT, THR_ORIG = 0x02C229F0, 0xC3980018
THK_AT, THK_ORIG = 0x02C22ACC, 0xFC20E090
THROW_WORDS = {0x02C229C4: 0x82630050, 0x02C22AA8: 0x80F2014C, 0x02C22AD0: 0x7F45D378, THR_AT + 4: 0x4BFCE045}
VAR_LO = 0x3F8
VARS = [                         # (index, name, AttackModule field, what)
    (0x3F8, 'POWER_MUL', 0x84, 'power_mul'),
    (0x3F9, 'POWER_MUL_STATUS', 0x90, 'status-scoped power multiplier'),
    (0x3FA, 'POWER_MUL_5TH', 0x94, 'power_mul_5th (damage only)'),
    (0x3FB, 'REACTION_MUL', 0x9C, 'reaction_mul (knockback)'),
    (0x3FC, 'REACTION_MUL_3RD', 0xA0, 'reaction_mul_3rd (knockback, every hitbox)'),
]
STATUS_FIELD = 0x90
_NEED = ' Needs the power_mul executable (tools/power_mul_cave.py); without it reads 0 and a write does nothing.'
ALIASES = [                      # index, name, note (Sm4shCommand's aliases: tools/Sm4shCommand/make_tooltips.py)
    (0x3F8, 'POWER_MUL', 'power_mul v1: this object\'s attack power x (damage and knockback); kept until set again or '
     'the KO (Ultimate\'s set_power_mul)'),
    (0x3F9, 'POWER_MUL_STATUS', 'power_mul v1: attack power x (damage and knockback) until this fighter\'s next status '
     'change (Ultimate\'s set_power_mul_status)'),
    (0x3FA, 'POWER_MUL_5TH', 'power_mul v1: damage x only (the knockback is figured from the damage without it); kept '
     'until set again or the KO (Ultimate\'s set_power_mul_5th: Revenge)'),
    (0x3FB, 'REACTION_MUL', 'power_mul v1: knockback x (not for set-knockback hitboxes); kept until set again or the KO'),
    (0x3FC, 'REACTION_MUL_3RD', 'power_mul v1: knockback x, every hitbox; kept until set again or the KO (Ultimate\'s '
     'set_reaction_mul_3rd: Revenge)'),
]
TIPS = [                         # index, title, tooltip (make_tooltips.py)
    (0x3F8, 'Power multiplier', 'Write: every hitbox of this fighter / article deals its damage x this (and the knockback '
     'grows with that damage, as a stronger hit\'s would). Kept until written again or the object is set up again (a KO '
     'and respawn, a projectile\'s next shot). 1 = normal. Ultimate\'s AttackModule::set_power_mul. Read: the value. MSC: '
     'WorkModule(0, value, 0x0F0003F8).' + _NEED),
    (0x3F9, 'Power multiplier (this status)', 'Write: every hitbox (and throw) deals x this (knockback grows with it) '
     'until this fighter\'s next status change, then back to 1 (Ultimate\'s set_power_mul_status). Write it after the status has '
     'started (its ACMD, its MSC loop). An article keeps it until its next shot. Read: the value.' + _NEED),
    (0x3FA, 'Damage multiplier (5th)', 'Write: every hitbox (and throw) deals its damage x this, but its knockback is '
     'figured from the damage without it (Ultimate\'s set_power_mul_5th, Incineroar\'s Revenge). Kept until written again or the KO. '
     'Read: the value.' + _NEED),
    (0x3FB, 'Knockback multiplier', 'Write: the knockback of every hitbox x this, except set-knockback (fixed) hitboxes '
     '(the game\'s reaction multiplier, MSC AttackModule(0x272E)). Kept until written again or the KO. Read: the value.'
     + _NEED),
    (0x3FC, 'Knockback multiplier (3rd)', 'Write: the knockback of every hitbox x this, set-knockback ones too (Ultimate\'s '
     'set_reaction_mul_3rd, Revenge\'s). Kept until written again or the KO. Read: the value.' + _NEED),
]
CAP = 1000.0
# the AttackModule's init (vt +0x2C 0x02C07F7C) stores f31 (1.0: 0x10103428) to every field (asserted: the default is 1)
INIT_STORES = {0x02C08048: 0xD3FB0084, 0x02C0807C: 0xD3FB0090, 0x02C08060: 0xD3FB0094, 0x02C08058: 0xD3FB009C,
               0x02C0805C: 0xD3FB00A0, 0x02C08068: 0xD3FB0074, 0x02C08080: 0xD3FB0088, 0x02C0806C: 0xD3FB008C}
INIT_ONE = (0x02C08020, 0xC3E73428)                 # lfs f31, 0x3428(r7) (r7 = 0x1010: 1.0)
# the power function's own words this relies on (Smash 4 = the description above)
POWER_FN = {0x02C092DC: 0xC01F0084, 0x02C09364: 0xC19F0090, 0x02C09370: 0x2C1D0001, 0x02C09378: 0x4182000C,
            0x02C0937C: 0xC1BF0094, 0x02C09634: 0xC01F009C, 0x02C09648: 0xC01F00A0}
SETTERS = {0x10103524 + 0x1DC: 0x02C0E5A4, 0x10103524 + 0x20C: 0x02C0E5CC, 0x10103524 + 0x21C: 0x02C0E5D4,
           0x10103524 + 0x23C: 0x02C0E5DC, 0x10103524 + 0x244: 0x02C0E5F4}


def find(orig):
    s = LT.find(orig)
    for name in ('hvv_zero', 'hvv_next', 'ue_out', 'ue_zero', 'acc_of'):
        assert name in s, name
    assert not CAVE <= s['hvv_next'] < LIMIT, 'hvv_zero already ours'
    w = orig(STATUS_AT)
    assert w >> 26 == 18 and not w & 3, 'STATUS_AT 0x%08X: 0x%08X (got_hit\'s b gh_chg)' % (STATUS_AT, w)
    s['chg_next'] = LT.bdecode(STATUS_AT, w)
    assert not CAVE <= s['chg_next'] < LIMIT, 'STATUS_AT already ours'
    w = orig(s['chg_next'])
    assert w == 0x9421FFE0, 'gh_chg 0x%08X: 0x%08X (stwu r1, -0x20(r1))' % (s['chg_next'], w)
    for a, v in (list(INIT_STORES.items()) + [INIT_ONE] + list(POWER_FN.items()) + list(SETTERS.items()) +
                 list(THROW_WORDS.items()) + [(THR_AT, THR_ORIG), (THK_AT, THK_ORIG)]):
        assert orig(a) == v, '0x%08X: 0x%08X, not the game\'s 0x%08X' % (a, orig(a), v)
    for x in range(CAVE, LIMIT, 4):
        try:
            v = orig(x)
        except KeyError:
            continue
        assert v == 0, 'cave word 0x%08X not free (0x%08X)' % (x, v)
    return s


def chk(reg, fail, tmp='r0'):
    """branch to fail unless reg is a word-aligned pointer in 0x10000000-0x8FFFFFFF"""
    return """
        addis %(t)s, %(r)s, -0x1000
        rlwinm. %(t)s, %(t)s, 0, 0, 0
        bne %(f)s
        andi. %(t)s, %(r)s, 3
        bne %(f)s
""" % dict(t=tmp, r=reg, f=fail)


def src(s):
    D = dict(lo=VAR_LO, hi=VARS[-1][0], acc_of=s['acc_of'], ue_out=s['ue_out'], ue_zero=s['ue_zero'],
             hv_next=s['hvv_next'], chg_next=s['chg_next'], amh=AM_VT >> 16, aml=AM_VT & 0xFFFF, sf=STATUS_FIELD,
             thr_back=THR_AT + 4, thk_back=THK_AT + 4)
    return """
# --- pm_var: hv_var's chain (r31 WorkModule, r30 index, r29 1 = write; the written float at 0x18(r1); r27 r28 free;
#     ue_out gives a read f1 and a write its value) ---------------------------------------------------------------
pm_var:
        cmplwi r30, %(lo)d
        blt pmv_next
        cmplwi r30, %(hi)d
        bgt pmv_next
        mr r3, r31
        bl 0x%(acc_of)08X                # its accessor (0: none)
        cmpwi r3, 0
        beq pmv_zero""" % D + chk('r3', 'pmv_zero') + """        lwz r28, 0x50(r3)               # AttackModule""" + chk('r28', 'pmv_zero') + """        lwz r0, 0(r28)
        lis r12, 0x%(amh)04X
        ori r12, r12, 0x%(aml)04X
        cmplw r0, r12
        bne pmv_zero                    # not the game's AttackModule: reads 0, a write ignored
        addi r27, r30, -%(lo)d
        slwi r27, r27, 2
        lis r12, pm_offs@ha
        addi r12, r12, pm_offs@l
        lwzx r27, r12, r27              # the field
        cmpwi r29, 0
        beq pmv_read
        lfs f1, 0x18(r1)
        lis r12, pm_consts@ha
        addi r12, r12, pm_consts@l
        lfs f0, 0(r12)                  # 0
        fcmpu cr0, f1, f1
        bne pmv_neg                     # not a number (unordered: not equal to itself) -> 0
        fcmpu cr0, f1, f0
        bge pmv_lo
pmv_neg:
        fmr f1, f0
pmv_lo:
        lfs f0, 4(r12)                  # the cap
        fcmpu cr0, f1, f0
        ble pmv_hi
        fmr f1, f0
pmv_hi:
        stfsx f1, r28, r27
        stfs f1, 0x18(r1)               # the value a write gives back
        b 0x%(ue_out)08X
pmv_read:
        lfsx f1, r28, r27
        b 0x%(ue_out)08X
pmv_zero:
        b 0x%(ue_zero)08X
pmv_next:
        b 0x%(hv_next)08X

# --- pm_chg: STATUS_AT (a fighter's status change: r28 the new kind, r30 the StatusModule; r0 r3-r12 LR free) ------
pm_chg:
        lwz r3, 0x9C(r30)""" % D + chk('r3', 'pmc_out') + """        lwz r3, 0x28(r3)""" + chk('r3', 'pmc_out') + """        lwz r0, 0x20(r3)
        cmplw r0, r30
        bne pmc_out                     # (got_hit's test: the accessor whose StatusModule this is)
        lwz r4, 0x50(r3)""" + chk('r4', 'pmc_out') + """        lwz r0, 0(r4)
        lis r12, 0x%(amh)04X
        ori r12, r12, 0x%(aml)04X
        cmplw r0, r12
        bne pmc_out
        lis r0, 0x3F80
        stw r0, %(sf)d(r4)              # POWER_MUL_STATUS = 1.0
pmc_out:
        b 0x%(chg_next)08X

# --- pm_thr: the throw's damage (THR_AT `lfs f28, 0x18(r24)`; r19 the thrower's AttackModule; r0 r12 f0 free: just
#     after a call) x POWER_MUL_STATUS x POWER_MUL_5TH ------------------------------------------------------------
pm_thr:
        lfs f28, 0x18(r24)
        lwz r0, 0(r19)
        lis r12, 0x%(amh)04X
        ori r12, r12, 0x%(aml)04X
        cmplw r0, r12
        bne pmt_back
        lfs f0, 0x90(r19)
        fmuls f28, f28, f0
        lfs f0, 0x94(r19)
        fmuls f28, f28, f0
pmt_back:
        b 0x%(thr_back)08X

# --- pm_thk: the throw's knockback damage (THK_AT `fmr f1, f28`; f2 - f4 the call's: kept; r0 r12 f0 free): the damage
#     without POWER_MUL_5TH (the 5th is damage only, as for hitboxes) ---------------------------------------------
pm_thk:
        fmr f1, f28
        lwz r0, 0(r19)
        lis r12, 0x%(amh)04X
        ori r12, r12, 0x%(aml)04X
        cmplw r0, r12
        bne pmk_back
        lfs f0, 0x94(r19)
        lis r12, pm_consts@ha
        addi r12, r12, pm_consts@l
        lfs f1, 0(r12)
        fcmpu cr0, f0, f1
        fmr f1, f28
        ble pmk_back                    # 0: the damage is 0 too (nothing to take out)
        fdivs f1, f28, f0
pmk_back:
        b 0x%(thk_back)08X

pm_offs:
""" % D + ''.join('        .word 0x%X\n' % f for _i, _n, f, _w in VARS) + """pm_consts:
        .float 0.0
        .float %r
""" % CAP


def build(orig):
    s = find(orig)
    a = Asm(CODE_AT)
    a.asm(src(s))
    words = a.words()
    assert CODE_AT + 4 * len(words) <= LIMIT, 'cave too big'
    out = {CAVE: MAGIC, H_HV: s['hvv_next'], H_CHG: s['chg_next']}
    out.update({CODE_AT + 4 * i: w for i, w in enumerate(words)})
    L = a.labels
    out[s['hvv_zero']] = LT.branch(s['hvv_zero'], L['pm_var'])
    out[STATUS_AT] = LT.branch(STATUS_AT, L['pm_chg'])
    out[THR_AT] = LT.branch(THR_AT, L['pm_thr'])
    out[THK_AT] = LT.branch(THK_AT, L['pm_thk'])
    return out, L, s


def present(w):
    try:
        return w(CAVE) == MAGIC
    except Exception:  # noqa: BLE001
        return False


def args(w):
    """the rpx_patch.py arguments ([] when the executable has the cave)"""
    if present(w):
        return []
    words, _L, _s = build(w)
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='Incineroar v2\'s executable (bb57c70e) or another of the chain')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    rel = img.relocs()
    out = args(img.w)
    if out:
        words, L, s = build(img.w)
        for at in (s['hvv_zero'], STATUS_AT, THR_AT, THK_AT):
            assert not any(at + i in rel for i in range(4)), 'hooked word 0x%08X has a relocation' % at
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    if out:
        sys.stderr.write('power_mul: %d words, code 0x%08X - 0x%08X, hvv_zero 0x%08X -> pm_var (on to 0x%08X), '
                         'STATUS_AT 0x%08X -> pm_chg (on to 0x%08X), throws 0x%08X / 0x%08X -> pm_thr / pm_thk\n' % (
                             len(out) - 2, CODE_AT, L['pm_consts'] + 8, s['hvv_zero'], s['hvv_next'], STATUS_AT,
                             s['chg_next'], THR_AT, THK_AT))
    else:
        sys.stderr.write('power_mul: already applied\n')


if __name__ == '__main__':
    main()
