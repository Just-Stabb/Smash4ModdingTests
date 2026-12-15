#!/usr/bin/env python3
"""yuya_stats v1: Yuya's Stand-on movement stats, read from his own vl file while his Stand is on (exe_chain.py step
yuya_stats, after world_stop). Prints rpx_patch.py arguments.

  python3 tools/yuya_stats_cave.py --rpx IN.rpx

Why an executable hook: fighter stats (fighter_param, WorkModule category 3: 0x030000xx) are one shared row per kind;
MSC can read them (WorkModuleF(0, 0x030000xx)) but not change them for one fighter, and the game's movement code reads
them through the fighter WorkModule's get_float (0x02F1DBE4, the copy every fighter's WorkModule uses; the Kirby trait
caves scale them the same way: tools/kirby_stat_cave.py). So this hook answers them:

  get_float(WM, 0x030000xx) for a stat in STATS, on the WorkModule of a kind-0x4A fighter (Yuya) whose VAR_24
  (0x0F000318, his Stand) > 0.5: his vl special_n float 0x050000kk (fighter_param_vl_yuya.bin m12, WorkModule
  category 5: the entry of his custom slot; all four entries hold the same values) when it is >= 0; a negative vl
  value keeps the fighter_param value. Stand off (VAR_24 <= 0.5), another kind, another stat: fighter_param, as before.

So the Stand-off set stays his fighter_param.bin row (kind 0x4A) and the Stand-on set is m12 of his vl file, which
fighter_param_vl.py / tools/yuya_stats.py (and any vl editor showing group 13) edit by name; no MSC change is needed when
a value changes, and switching the Stand off gives the fighter_param values back at once (nothing is written: the
answer depends on VAR_24 each read). m12 slot 4 (0x05000004) is left out: Rosalina's neutral special status, which
his Stand-off neutral special still runs, reads it (its max charge).

Hook (read and asserted): 0x02F1DBE4 (`b 0x037EDC78` on the chain: the get_float chain's head) -> ys_get, which calls
the previous head and then decides. No writable data (stateless: rollback-safe by construction). Region yuya_stats
(tools/exe_layout.py 0x04C34000 - 0x04C35000; the text grows to it). Test: tools/yuya_stats_test.py OUT IN.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('yuya_stats')
MAGIC = 0x59535431               # 'YST1'
HOOK = 0x02F1DBE4                # the fighters' WorkModule get_float (r3 the WorkModule, r4 the ID -> f1)
FIGHTERS = 0x1035184C
FIGHTER_ENTRY = 0x76B0
MAX_FIGHTERS = 16
KIND = 0x4A
STAND_VAR = 0x0F000318           # Yuya's VAR_24: his Stand (fighters/yuya/yuya.c)
VL_CAT = 0x05000000              # vl special_n (m12), WorkModule category 5

# (vl special_n float slot k, fighter_param index, name in tools/fighter_param.py's labels, what)
STATS = [
    (0, 0x03, 'walk_speed_max', 'walk speed'),
    (1, 0x08, 'dash_speed', 'initial dash speed'),
    (2, 0x09, 'run_accel_mul', 'run acceleration (multiplier)'),
    (3, 0x0A, 'run_accel_add', 'run acceleration (added)'),
    (5, 0x0B, 'run_speed_max', 'run speed'),
    (6, 0x0D, 'jump_speed_x', 'jump horizontal speed'),
    (7, 0x0F, 'jump_speed_x_max', 'jump horizontal speed max'),
    (8, 0x11, 'jump_height', 'jump height'),
    (9, 0x12, 'mini_jump_height', 'short hop height'),
    (10, 0x13, 'jump_aerial_height', 'double jump height'),
    (11, 0x14, 'air_accel_x_mul', 'air acceleration (multiplier)'),
    (12, 0x15, 'air_accel_x_add', 'air acceleration (added)'),
    (13, 0x16, 'air_speed_x_stable', 'air speed'),
    (14, 0x18, 'air_accel_y', 'gravity'),
    (16, 0x19, 'air_speed_y_stable', 'fall speed'),
    (17, 0x1B, 'dive_speed_y', 'fast fall speed'),
    (18, 0x21, 'weight', 'weight'),
]
KEPT_SLOT = 4                    # 0x05000004: the Stand-off neutral special's max charge (Rosalina's status reads it)


def ha(v):
    return ((v + 0x8000) >> 16) & 0xFFFF


def lo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def find(orig):
    w = orig(HOOK)
    assert w >> 26 == 18 and not w & 3, 'get_float 0x%08X: 0x%08X (want the chain\'s b)' % (HOOK, w)
    prev = LT.bdecode(HOOK, w)
    assert not CAVE <= prev < LIMIT, 'already patched'
    return prev


def table():
    m = [0xFF] * 64
    for k, idx, _n, _d in STATS:
        assert k != KEPT_SLOT and k != 15 and idx < 64
        m[idx] = k
    return m


def src(prev):
    tb = table()
    D = dict(magic=MAGIC, prev=prev, ft_ha=ha(FIGHTERS), ft_lo=lo(FIGHTERS), entry=FIGHTER_ENTRY, maxf=MAX_FIGHTERS,
             kind=KIND, sv_hi=STAND_VAR >> 16, sv_lo=STAND_VAR & 0xFFFF, vl_hi=VL_CAT >> 16)
    return """
        .word 0x%(magic)08X
# ys_get (r3 the WorkModule, r4 the ID -> f1): the previous get_float, then a Stand-on stat of Yuya's from his vl
ys_get:
        rlwinm r11, r4, 8, 28, 31       # the category
        cmpwi r11, 3
        bne ys_prev
        rlwinm r12, r4, 0, 8, 31        # the index
        cmplwi r12, 64
        bge ys_prev
        lis r11, ys_map@ha
        addi r11, r11, ys_map@l
        lbzx r11, r11, r12
        cmplwi r11, 0xFF
        beq ys_prev
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r28, 0x18(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r11                     # the vl slot
        bl ys_prev
        stfs f1, 0x10(r1)               # the fighter_param value
        lis r12, %(ft_ha)d              # a kind-0x4A fighter's WorkModule?
        lwz r12, %(ft_lo)d(r12)
        cmpwi r12, 0
        beq ys_out
        lwz r12, 0(r12)
        cmpwi r12, 0
        beq ys_out
        lwz r28, 8(r12)
        lwz r12, 0(r12)
        cmpwi r12, 0
        beq ys_out
        cmplwi r28, %(maxf)d
        ble ys_loop
        li r28, %(maxf)d
ys_loop:
        cmpwi r28, 0
        beq ys_out
        lbz r0, 0x1E(r12)
        cmplwi r0, 4
        blt ys_next
        lwz r0, 4(r12)
        cmpwi r0, %(kind)d
        bne ys_next
        lwz r11, 0xC(r12)
        cmpwi r11, 0
        beq ys_next
        lwz r0, 0x28(r11)
        cmplw r0, r31
        beq ys_him
ys_next:
        addi r12, r12, %(entry)d
        addi r28, r28, -1
        b ys_loop
ys_him:
        mr r3, r31                      # his Stand (VAR_24 > 0.5)
        lis r4, %(sv_hi)d
        ori r4, r4, %(sv_lo)d
        bl ys_prev
        lis r12, ys_half@ha
        lfs f0, ys_half@l(r12)
        fcmpu cr0, f1, f0
        ble ys_out
        mr r3, r31                      # his vl value
        lis r4, %(vl_hi)d
        or r4, r4, r29
        bl ys_prev
        lis r12, ys_zero@ha
        lfs f0, ys_zero@l(r12)
        fcmpu cr0, f1, f0
        blt ys_out                      # negative: keep fighter_param
        stfs f1, 0x10(r1)
ys_out:
        lfs f1, 0x10(r1)
        mr r3, r31
        mr r4, r30
        lmw r28, 0x18(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr
ys_prev:
        b 0x%(prev)08X
ys_half:
        .float 0.5
ys_zero:
        .float 0.0
ys_map:
""" % D + ''.join('        .word 0x%08X\n' % int.from_bytes(bytes(tb[i:i + 4]), 'big') for i in range(0, 64, 4))


def build(orig):
    prev = find(orig)
    a = Asm(CAVE)
    a.asm(src(prev))
    words = a.words()
    assert CAVE + 4 * len(words) <= LIMIT
    for x in range(CAVE, LIMIT, 4):
        try:
            v = orig(x)
        except Exception:          # noqa: BLE001  (past the text: free, it grows over it)
            v = 0
        assert v == 0, 'cave word 0x%08X not free' % x
    out = {CAVE + 4 * i: w for i, w in enumerate(words)}
    out[HOOK] = LT.branch(HOOK, a.addr('ys_get'))
    return out, a.labels, prev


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
    assert not present(img.w), 'yuya_stats is already in this executable'
    words, lab, prev = build(img.w)
    print(' '.join(XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]))
    sys.stderr.write('yuya_stats: %d words, ys_get 0x%08X, previous get_float head 0x%08X\n' % (
        len(words), lab['ys_get'], prev))


if __name__ == '__main__':
    main()
