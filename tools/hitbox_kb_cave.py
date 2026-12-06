#!/usr/bin/env python3
"""Knockback limits (kb_limit v1: exe_v46z_ui13, gkb24, gkb24_cem16, gkb24_cem18 and the GigaMac chain built on them):
a knockback minimum and cap for a hitbox. Prints rpx_patch.py arguments for any executable of the release chain built
on exe_v46z_ui12 (gkb23, gkb23_cem16 / 18, GigaMac v3 / v7's: acmd_ext_cave.py's ui11 extras with PIN, hitbox_hold_cave.py,
status_trail_cave.py); asserts every word it replaces.

  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/hitbox_kb_cave.py --rpx IN.rpx)
  python3 tools/hitbox_kb_cave.py --labels tools/Sm4shCommand/param_labels.json     (Sm4shCommand's entries)
  python3 tools/hitbox_kb_test.py OUT.rpx IN.rpx                                     (unicorn, the game's own code)

User: "add a new parameter to the Extra_Hitbox family of commands, and its own command that allows a knockback minimum
and cap to be set for a hitbox".

Where the game works out knockback (read in cross_f.rpx, docs/native-notes.md "Knockback limits"): every hit's
knockback comes from one function, the victim DamageModule's 0x02C216D8 (r3 the DamageModule, r4 the hitbox data: the
0x68 bytes, the attacker's slot or a copy of it, f1 / f2 damage, f3 / f4 the attacker's multipliers): Smash 4's
formula, the weight-based set knockback (FKB, data +0x28) taken by the same code (its branch at 0x02C217D8), times the
damage module's and the victim's multipliers (0x02C21894 - 0x02C218D8: vt +0x114 / +0x11C / +0x104, the Metal Box's
resistance, common 0x241), then the victim's vt +0x12C (0x02C218E4); the result goes into f31 at 0x02C218EC, and
0x02C218F0 - 0x02C21914 hold it to 0 .. common params +0x20 (2500). Its callers store it as the hit's knockback: the
hit info's +0x10 (0x02C22AF0, from 0x02C22ADC: the collision's hit list), the damage record's +0x10 (add_damage,
0x02C21BAC), and 0x02C24638 / 0x02C24690 (from 0x02C24470 / 0x02C2454C). The victim handler (0x02C25318) reads the hit
info's +0x10 (vt +0x19C = 0x02C274E0: `lfs f1, 0x10(r5)`) into f27 and works out from it the hitstun (x common +0x2C,
0.4: f28, acmd_ext's HIT_STUN hook then applies HitstunMul), the tumble / reaction (vt +0x1A4, +0x1AC) and the launch
speed (0x02C25208: x 0.03). So the limit is applied there, once, on the final value: after the damage (stale moves,
charge), weight, rage and the victim's multipliers (crouch cancel, Metal Box, its own), and before the game's
0 .. 2500 hold; hitstun, tumble and launch speed all follow the limited knockback.

Commands (each CRC = zlib.crc32 of the name as written):
- Hitbox_KB_Limit(ID, KBMin, KBMax) (index KB_INDEX, 4 words): sets / changes the limits of this object's hitbox ID
  (any hitbox: plain or Extra; -1: every hitbox ID of the object). KBMin: a hit of it gives at least that much
  knockback; KBMax: at most that much; 0 (or less) = no limit; both 0 = no limits (the hitbox is the game's again).
  Min first, then the cap (KBMin > KBMax: KBMax). Floats; or a variable (hv_*: VAR_0, a New_Var, any variable ID
  0x01000000 - 0x1FFFFFFF, |NEG), read when the command runs.
- Extra_Special_Hitbox / Extra_Extended_Special_Hitbox with KBMin, KBMax at the end (indices KB_INDEX + 1 / + 2,
  50 / 52 words): the same commands with two more parameters. The script loader steps each command by its index's
  size, so a command's parameter count is part of it: the longer form is its own command (its own CRC, internally
  "Extra_Special_Hitbox_KB" / "Extra_Extended_Special_Hitbox_KB"), shown by Sm4shCommand under the same name and
  picked by the parameter count when compiling (47 / 49 parameters: the old command, byte for byte as before; 49 / 51:
  this one). Its handler runs the old command's handler (acmd_ext's hv_extra / hv_extra_ext: the variables, the game's
  hitbox handler, the six extras), steps over the two words, then applies the limits as Hitbox_KB_Limit does.

Where the limits live: acmd_ext's extras entry of the hitbox (the slot's tag 0xEC00 | n, data +0x66) has a KBX[n]
entry here ({slot, KBMin, KBMax}). A plain hitbox (tag 0, or Hitbox_Hold's 0xED00 | mode) given a limit is first made
an Extra hitbox with neutral extras (acmd_ext's own ext_record with six zeros: every extra x1 / computed, so its hits
are the plain hitbox's), so it gets an entry and the same tag; a Hitbox_Hold mode it had moves to hitbox_hold's
HH_EXT[n] (what Hitbox_Hold does for an Extra hitbox). The limits go with the entry: the alloc in ext_record (its
free word after `bl ext_alloc`) clears KBX[n] whenever entry n is handed out again (a new Extra command, a limit on
another plain hitbox), and a new hitbox in the slot has its tag cleared by acmd_ext's slot_set; at hit time the
hitbox data's tag, its check words (acmd_ext's find_copy: angle, KBG, FKB, BKB, bone) and the entry's slot must all
match. So, as Hitbox_Hold: the limits belong to that hitbox (the next hitbox command with the ID starts without them;
Change_Hitbox_Damage / _Size keep them), for as long as it stays out (pinned as the extras are: ext_pin_cave.py).

Hooks (each word asserted):
  KB_AT     0x02C218EC  fmr f31, f1      the knockback function, its result before the 0 .. 2500 hold -> kb_hook
                                         (back at 0x02C218F0 with r12 = 0x10100000, the `lis` the hooked code
                                         relies on)
  ALLOC     ext_record + 0x64 / + 0x68   `mtlr r7` / `nop` after `bl ext_alloc` -> `bl kb_clr` / `mtlr r7`
  LOOKUP / SIZE1 / SIZE2 / FETCH: as tools/line_test_cave.py (chained in front of the earlier caves' fallbacks).
Space: tools/exe_layout.py region 'kb_limit' (0x04C16000 - 0x04C17000: the text grows to it): the code, kb_dbg,
then KBX (128 x 0x10) at 0x04C16800.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('kb_limit')
KBX = LIMIT - 0x800                       # KBX[128] of {slot (0: none), KBMin, KBMax, 0}
KB_INDEX = 2800                           # (acmd_ext 584 + k, Line_Test 1096, Var_Reset_Set 2000, Hitbox_Hold 2100,
                                          #  Effect_Camera 2200, Screen_Invert 2300, Outline_Set 2400,
                                          #  Mesh_Visibility 2500, Outline_Shell 2600, Effect_Loop 2700)
KB_AT = 0x02C218EC
KB_WORDS = {0x02C218E4: 0x4E800421, 0x02C218E8: 0x3D801010, KB_AT: 0xFFE00890, 0x02C218F0: 0xC18C5A68,
            0x02C218F4: 0xFC1F6000, 0x02C21918: 0xFC20F890, 0x02C21760: 0xFEC00890, 0x02C21764: 0x7C9D2378}
KB_BACK = KB_AT + 4
KB_FN = 0x02C216D8                        # the knockback function (stwu r1, -0xc8(r1))
ALLOC_OFF = 0x5C                          # ext_record + 0x5C: mflr r7 / bl ext_alloc / mtlr r7 / nop x 8
TAG_EXTRA, TAG_HOLD = 0xEC00, 0xED00
ENTRIES, ENTRY, TAG_OFF = 128, 0x30, 0x66
SIZES = {'Hitbox_KB_Limit': 4, 'Extra_Special_Hitbox_KB': 50, 'Extra_Extended_Special_Hitbox_KB': 52}
NAMES = list(SIZES)                       # index KB_INDEX + k
KB_PARAM = {'Extra_Special_Hitbox_KB': 47, 'Extra_Extended_Special_Hitbox_KB': 49}   # KBMin's parameter index
CMD_NAME = 'Hitbox_KB_Limit'
CMD_CRC = LT.crc(CMD_NAME)
SHOWN = {'Hitbox_KB_Limit': 'Hitbox_KB_Limit', 'Extra_Special_Hitbox_KB': 'Extra_Special_Hitbox',
         'Extra_Extended_Special_Hitbox_KB': 'Extra_Extended_Special_Hitbox'}   # the name Sm4shCommand shows
HV_FLAG_MASK = 0x00F00000

_MIN = ('Knockback minimum: a hit of this hitbox gives at least this much knockback (the game\'s knockback units: '
        'hitstun = knockback x 0.4, launch speed = knockback x 0.03). 0 = no minimum. Or a variable (VAR_0, a New_Var, '
        '|NEG): its value when the command runs. Applied on the final knockback (after weight, rage, stale moves, '
        'crouch cancel and the victim\'s multipliers), so hitstun and the launch follow it.')
_MAX = ('Knockback cap: a hit of this hitbox gives at most this much knockback. 0 = no cap. Applied after KBMin (a '
        'KBMin above KBMax gives KBMax). Or a variable, read when the command runs.')
NEW_CMDS = [
    (CMD_NAME, 'h_kblimit', [
        ('ID', 0, 'The hitbox ID to limit (the ID of the Hitbox / Special_Hitbox / Extra_... command that made it, '
                  'issued before this one, the same frame). -1: every hitbox ID of this object.'),
        ('KBMin', 1, _MIN), ('KBMax', 1, _MAX)],
     'Sets a knockback minimum and cap for an existing hitbox (any hitbox command\'s, Extra or not): its hits give '
     'between KBMin and KBMax knockback (0 = no limit; 0, 0 clears them). Hitstun and the launch follow. Lasts while '
     'that hitbox is out. New command: needs the patched cross_f.rpx (tools/hitbox_kb_cave.py, exe_v46z_ui13 / gkb24).'),
]
EXTRA_KB_PARAMS = [('KBMin', 1, _MIN), ('KBMax', 1, _MAX)]


def crc(name):
    return LT.crc(name)


def _acmd():
    """acmd_ext_cave.py's labels and words, as it builds them (the executable's copy is checked against them)"""
    import acmd_ext_cave as C
    a, words, _h = C.build()
    parts = [(C.CAVE, words)] + [getattr(a, 'part%d' % i) for i in range(2, 10) if hasattr(a, 'part%d' % i)]
    built = {}
    for base, ws in parts:
        for i, w in enumerate(ws):
            built[base + 4 * i] = w
    return a.labels, built, C


def _hh_ext(orig):
    """hitbox_hold_cave.py's HH_EXT (8 x 128 bytes), from hh_mark's `lis r12 / addi r12` after its n x 8 bound"""
    import hitbox_hold_cave as H
    a = Asm(0)
    a.asm('rlwinm r9, r9, 3, 21, 28\ncmplwi r9, %d\nbgelr' % (8 * ENTRIES))
    sig = a.words()
    for x in range(H.CAVE, H.LIMIT - 0x20, 4):
        if all(orig(x + 4 * i) == w for i, w in enumerate(sig)):
            hi, lo = orig(x + 12), orig(x + 16)
            assert hi >> 16 == 0x3D80 and lo >> 16 == 0x398C, 'hh_mark: no lis / addi r12 after its bound'
            return ((hi & 0xFFFF) << 16) + ((lo & 0xFFFF) - 0x10000 if lo & 0x8000 else lo & 0xFFFF)
    raise AssertionError('hitbox_hold_cave.py\'s hh_mark not found (an executable before exe_v46y_hold?)')


def find(orig):
    s = LT.find(orig)
    for k in ('lk_none', 's1', 's2', 'f'):
        if s[k + '_word'] >> 26 == 18:
            assert not CAVE <= LT.bdecode(s[k], s[k + '_word']) < LIMIT, 'already patched (%s)' % k
    labels, built, C = _acmd()
    assert C.PIN and C.TABLE == 0x04B92000 and C.ENTRIES == ENTRIES and C.ENTRY == ENTRY and C.TAG_OFF == TAG_OFF
    # acmd_ext's functions this cave calls: the executable's words must be acmd_ext_cave.py's (ui11, PIN)
    for name, n in (('ext_record', 0x90), ('find_copy', 0x80), ('ext_alloc', 0x40), ('hv_extra', 0x20),
                    ('hv_value', 0x40)):
        at = labels[name]
        for x in range(at, at + n, 4):
            if x == labels['ext_record'] + ALLOC_OFF + 8 or x == labels['ext_record'] + ALLOC_OFF + 12:
                continue
            assert orig(x) == built[x], '%s 0x%08X: 0x%08X, not acmd_ext_cave.py\'s 0x%08X' % (name, x, orig(x), built[x])
    for k in ('ext_record', 'find_copy', 'hv_extra', 'hv_extra_ext', 'hv_value'):
        s[k] = labels[k]
    s['table'] = C.TABLE
    al = labels['ext_record'] + ALLOC_OFF
    want = (0x7CE802A6, LT.branch(al + 4, labels['ext_alloc']) | 1, 0x7CE803A6, 0x60000000, 0x60000000)
    got = tuple(orig(al + 4 * i) for i in range(5))
    assert got == want, 'ext_record\'s alloc words 0x%08X: %s (not ui11\'s, or already patched)' % (
        al, ' '.join('%08X' % w for w in got))
    s['alloc'] = al
    # the Extra commands' handlers in acmd_ext's handler table (indices 584 / 585)
    for k, name in enumerate(('hv_extra', 'hv_extra_ext')):
        h = orig(labels['cmd_handlers'] + 4 * k)
        assert h == labels[name], 'handler of index %d: 0x%08X, not %s 0x%08X' % (C.NEW_BASE + k, h, name, labels[name])
    for at, w in sorted(KB_WORDS.items()):
        assert orig(at) == w, 'knockback function 0x%08X: 0x%08X, not 0x%08X (not the game\'s, or already patched)' % (
            at, orig(at), w)
    s['hh_ext'] = _hh_ext(orig)
    for x in range(CAVE, LIMIT, 4):
        try:
            w = orig(x)
        except KeyError:            # past the text: grown (zero)
            continue
        assert w == 0, 'cave word 0x%08X not free (0x%08X)' % (x, w)
    return s


def far(back, reg):
    """a branch back to the game's command-table loaders (out of b's reach): through ctr with a dead register"""
    return ('        lis %s, 0x%04X\n        ori %s, %s, 0x%04X\n        mtctr %s\n        bctr\n'
            % (reg, back >> 16, reg, reg, back & 0xFFFF, reg))


def replay(at, word, back, label, reg):
    if word >> 26 == 18:
        return LT.replay(at, word, back, label)
    return '%s:\n        .word 0x%08X\n' % (label, word) + far(back, reg)


def src(s, hands):
    D = dict(base=KB_INDEX, n=len(NAMES), tag=TAG_OFF, TAGX=TAG_EXTRA, TAGH=TAG_HOLD, entries=ENTRIES, entry=ENTRY,
             table_h=s['table'] >> 16, table_l=s['table'] & 0xFFFF, back=KB_BACK, ext_record=s['ext_record'],
             find_copy=s['find_copy'], hv_extra=s['hv_extra'], hv_extra_ext=s['hv_extra_ext'],
             hv_value=s['hv_value'], kp0=4 * KB_PARAM['Extra_Special_Hitbox_KB'],
             kp1=4 * KB_PARAM['Extra_Extended_Special_Hitbox_KB'])
    out = '# --- the command tables\' fallbacks ' + '-' * 80 + '\nkb_lookup:                              # r3 = a CRC no table before has\n'
    for k, name in enumerate(NAMES):
        c = crc(name)
        out += """        lis r12, 0x%04X
        ori r12, r12, 0x%04X
        cmplw r3, r12
        bne kbl_%d
        li r3, %d
        blr
kbl_%d:
""" % (c >> 16, c & 0xFFFF, k, KB_INDEX + k, k)
    out += LT.replay(s['lk_none'], s['lk_none_word'], s['lk_none'] + 4, 'kbl_none') + """
kb_size1:                               # r3 index -> r0 its size (r12 free)
        addi r12, r3, -%(base)d
        cmplwi r12, %(n)d
        bge kbs1_orig
        slwi r12, r12, 2
        addis r12, r12, kb_sizes@ha
        lwz r0, kb_sizes@l(r12)
""" % D + far(s['s1_back'], 'r12') + replay(s['s1'], s['s1_word'], s['s1_back'], 'kbs1_orig', 'r12') + """
kb_size2:                               # r3 index -> r12 its size (r0 free, r11 live)
        addi r0, r3, -%(base)d
        cmplwi r0, %(n)d
        bge kbs2_orig
        slwi r0, r0, 2
        lis r12, kb_sizes@ha
        addi r12, r12, kb_sizes@l
        lwzx r12, r12, r0
""" % D + far(s['s2_back'], 'r0') + replay(s['s2'], s['s2_word'], s['s2_back'], 'kbs2_orig', 'r0') + """
kb_fetch:                               # r7 index -> r0 its handler (r6 free, r12 live)
        addi r6, r7, -%(base)d
        cmplwi r6, %(n)d
        bge kbf_orig
        slwi r6, r6, 2
        addis r6, r6, kb_hands@ha
        lwz r0, kb_hands@l(r6)
""" % D + far(s['f_back'], 'r6') + ("""
kbf_orig:
        b 0x%08X
""" % LT.bdecode(s['f'], s['f_word']) if s['f_word'] >> 26 == 18 else """
kbf_orig:
        slwi r6, r7, 2
        lwzx r0, r6, r29
""" + far(s['f_back'], 'r6'))
    out += """
# --- Hitbox_KB_Limit(ID, KBMin, KBMax): (r3 accessor, r5 script state, r6 (+8 execute), r7 parameters) -------------
h_kblimit:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        mr r31, r5
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq kl_step
        lwz r4, 0(r7)
        lwz r5, 4(r7)
        lwz r6, 8(r7)
        bl kb_apply
kl_step:
        lwz r3, 8(r31)
        cmpwi r3, -1
        bne kl_ret
        lwz r11, 4(r31)
        addi r11, r11, 16
        stw r11, 4(r31)
        li r3, 2
kl_ret:
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- Extra_Special_Hitbox / Extra_Extended_Special_Hitbox with KBMin, KBMax: the old command's handler (acmd_ext's
#     hv_extra: variables, the game's hitbox, the extras, its own step), the two words stepped, then the limits ------
h_kbx:
        li r12, 0
        b kbx_go
h_kbx_ext:
        li r12, 1
kbx_go:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r26, 0x18(r1)
        mr r31, r3                      # accessor
        mr r30, r5                      # script state
        mr r29, r6
        mr r28, r7                      # parameters
        mr r27, r12
        cmpwi r12, 0
        bne kx_ext
        bl 0x%(hv_extra)08X
        b kx_done
kx_ext:
        bl 0x%(hv_extra_ext)08X
kx_done:
        mr r26, r3
        lwz r0, 8(r30)
        cmpwi r0, -1
        bne kx_exec
        lwz r11, 4(r30)
        addi r11, r11, 8                # KBMin, KBMax
        stw r11, 4(r30)
kx_exec:
        lbz r0, 8(r29)
        cmpwi r0, 0
        beq kx_ret
        li r11, %(kp0)d
        cmpwi r27, 0
        beq kx_p
        li r11, %(kp1)d
kx_p:
        mr r3, r31
        lwz r4, 0(r28)                  # ID
        lwzx r5, r28, r11               # KBMin
        addi r11, r11, 4
        lwzx r6, r28, r11               # KBMax
        bl kb_apply
kx_ret:
        mr r3, r26
        lmw r26, 0x18(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# --- kb_apply(r3 accessor, r4 ID (-1 every one), r5 KBMin word, r6 KBMax word) ------------------------------------
kb_apply:
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        stmw r24, 0x20(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r6
        mr r4, r5
        bl kb_value
        mr r28, r3                      # KBMin (float bits; <= 0: none)
        mr r4, r29
        bl kb_value
        mr r27, r3                      # KBMax
        mr r3, r31
        bl kb_ptr
        cmpwi r0, 0
        bne ka_out
        lwz r26, 0x50(r31)              # AttackModule
        mr r3, r26
        bl kb_ptr
        cmpwi r0, 0
        bne ka_out
        lwz r25, 0x3C(r26)              # its slot count (fighters 10)
        lwz r24, 0x40(r26)              # slots (0x84 each, the data first)
        mr r3, r24
        bl kb_ptr
        cmpwi r0, 0
        bne ka_out
        cmpwi r30, -1
        beq ka_all
        cmplw r30, r25
        bge ka_out
        mulli r29, r30, 0x84
        add r29, r24, r29
        bl kb_slot
        b ka_count
ka_all:
        cmplwi r25, 64
        bgt ka_out
        li r30, 0
ka_loop:
        cmplw r30, r25
        bge ka_count
        mulli r29, r30, 0x84
        add r29, r24, r29
        bl kb_slot
        addi r30, r30, 1
        b ka_loop
ka_count:
        lis r12, kb_dbg@ha
        lwz r11, kb_dbg@l(r12)
        addi r11, r11, 1
        stw r11, kb_dbg@l(r12)
ka_out:
        lmw r24, 0x20(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        blr

# kb_value(r31 accessor, r4 a parameter word) -> r3: the word, or a variable's value (acmd_ext's hv_value, field 0:
# a float >= 0, |NEG applied) when it is a variable ID (0x01000000 - 0x1FFFFFFF with bits 20-23 for the flags)
kb_value:
        rlwinm r0, r4, 8, 24, 31
        cmplwi r0, 1
        blt kv_num
        cmplwi r0, 0x20
        bge kv_num
        stwu r1, -0x10(r1)
        mflr r0
        stw r0, 0x14(r1)
        mr r3, r31
        li r5, 0
        bl 0x%(hv_value)08X
        lwz r0, 0x14(r1)
        mtlr r0
        addi r1, r1, 0x10
        blr
kv_num:
        mr r3, r4
        blr

# kb_ptr(r3) -> r0 0 when r3 is a word-aligned pointer in 0x10000000-0x8FFFFFFF, else 1. r12
kb_ptr:
        li r0, 1
        andi. r12, r3, 3
        bnelr
        addis r12, r3, -0x1000
        srwi r12, r12, 28
        cmplwi r12, 8
        bgelr
        li r0, 0
        blr

# kb_slot(r29 slot, r30 its ID, r31 accessor, r28 KBMin, r27 KBMax): a plain hitbox with a limit becomes an Extra one
# (ext_record, neutral extras; a Hitbox_Hold mode moves to HH_EXT[n]); then KBX[n] = {slot or 0, KBMin, KBMax}. A slot
# no hitbox was ever set in (size 0) is left alone (ID -1 doesn't take entries for them)
kb_slot:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        lhz r9, %(tag)d(r29)
        rlwinm r10, r9, 0, 16, 23
        cmplwi r10, %(TAGX)d
        beq ks_have
        cmpwi r28, 0                    # plain: only for a limit
        bgt ks_conv
        cmpwi r27, 0
        ble ks_out
ks_conv:
        lwz r0, 0x1C(r29)               # its size: 0 = no hitbox ever set in the slot (nothing to convert)
        cmpwi r0, 0
        beq ks_out
        li r11, 0
        cmplwi r10, %(TAGH)d
        bne ks_nh
        rlwinm r11, r9, 0, 24, 31       # its Hitbox_Hold mode
ks_nh:
        stw r11, 0x2C(r1)
        stw r30, 8(r1)                  # ext_record's parameters: the ID
        li r0, 0
        stw r0, 0xC(r1)                 # its six extras: 0 (x1 / computed)
        stw r0, 0x10(r1)
        stw r0, 0x14(r1)
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        stw r0, 0x20(r1)
        mr r3, r31
        addi r4, r1, 8
        addi r5, r1, 0xC
        bl 0x%(ext_record)08X
        lhz r9, %(tag)d(r29)
        rlwinm r10, r9, 0, 16, 23
        cmplwi r10, %(TAGX)d
        bne ks_out
        lis r12, kb_dbg@ha
        addi r12, r12, kb_dbg@l
        lwz r11, 4(r12)
        addi r11, r11, 1
        stw r11, 4(r12)
        lwz r11, 0x2C(r1)
        cmpwi r11, 0
        beq ks_have
        rlwinm r10, r9, 3, 21, 28       # HH_EXT[n] = {slot, mode}
        lis r12, hh_ext@ha
        addi r12, r12, hh_ext@l
        add r12, r12, r10
        stw r29, 0(r12)
        stw r11, 4(r12)
ks_have:
        rlwinm r10, r9, 0, 24, 31       # n
        cmplwi r10, %(entries)d
        bge ks_out
        mulli r11, r10, %(entry)d
        lis r12, %(table_h)d
        ori r12, r12, %(table_l)d
        lwzx r0, r12, r11               # acmd_ext's entry n: this slot's
        cmplw r0, r29
        bne ks_out
        slwi r10, r10, 4
        lis r12, kbx@ha
        addi r12, r12, kbx@l
        add r12, r12, r10
        stw r28, 4(r12)
        stw r27, 8(r12)
        li r0, 0
        cmpwi r28, 0
        bgt ks_on
        cmpwi r27, 0
        ble ks_set
ks_on:
        mr r0, r29
ks_set:
        stw r0, 0(r12)
ks_out:
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# --- ext_record's alloc (r10 = the entry handed out): its KBX entry cleared. r0 r12 only -------------------------
kb_clr:
        slwi r0, r10, 4
        lis r12, kbx@ha
        addi r12, r12, kbx@l
        add r12, r12, r0
        li r0, 0
        stw r0, 0(r12)
        blr

# --- the knockback function (0x02C216D8) at 0x02C218EC: f1 = the knockback (every multiplier done), r29 the hitbox
#     data. f31 = it, held to KBX's KBMin / KBMax; back before the game's 0 .. 2500 hold with r12 = 0x10100000.
#     Free: r0 r3-r12 f0-f13 (lr: saved by the function) ----------------------------------------------------------------
kb_hook:
        fmr f31, f1
        mr r5, r29
        bl 0x%(find_copy)08X            # r5 = its extras entry (tag, check words) or 0; r8 r10 r12
        cmpwi r5, 0
        beq kh_out
        lhz r10, %(tag)d(r29)
        rlwinm r10, r10, 4, 20, 27      # n x 16
        lis r11, kbx@ha
        addi r11, r11, kbx@l
        add r11, r11, r10
        lwz r0, 0(r11)
        cmpwi r0, 0
        beq kh_out
        lwz r12, 0(r5)                  # the entry's slot
        cmplw r0, r12
        bne kh_out
        lis r12, kb_zero@ha
        lfs f13, kb_zero@l(r12)
        lfs f0, 4(r11)                  # KBMin (> 0; NaN: none)
        fcmpu cr0, f0, f13
        bgt kh_min
        b kh_max
kh_min:
        fcmpu cr0, f31, f0
        bge kh_max
        fmr f31, f0
        lis r12, kb_dbg@ha
        addi r12, r12, kb_dbg@l
        lwz r10, 8(r12)
        addi r10, r10, 1
        stw r10, 8(r12)
kh_max:
        lfs f0, 8(r11)                  # KBMax
        fcmpu cr0, f0, f13
        bgt kh_cap
        b kh_out
kh_cap:
        fcmpu cr0, f31, f0
        ble kh_out
        fmr f31, f0
        lis r12, kb_dbg@ha
        addi r12, r12, kb_dbg@l
        lwz r10, 0xC(r12)
        addi r10, r10, 1
        stw r10, 0xC(r12)
kh_out:
        lis r12, 0x1010
        b 0x%(back)08X

kb_zero:
        .float 0.0
kb_dbg:                                 # Hitbox_KB_Limit / KB-form commands run, plain hitboxes given an entry, hits
        .word 0                         # raised to KBMin, hits held to KBMax
        .word 0
        .word 0
        .word 0
kb_sizes:
""" % D
    out += ''.join('        .word %d\n' % SIZES[n] for n in NAMES)
    out += 'kb_hands:\n' + ''.join('        .word 0x%08X\n' % h for h in hands)
    return out


def build(orig):
    s = find(orig)
    hands = [0] * len(NAMES)
    for _p in range(2):
        a = Asm(CAVE)
        a.labels.update(kbx=KBX, hh_ext=s['hh_ext'])
        a.asm(src(s, hands))
        a.labels.update(kbx=KBX, hh_ext=s['hh_ext'])
        hands = [a.addr(x) for x in ('h_kblimit', 'h_kbx', 'h_kbx_ext')]
    words = a.words()
    end = CAVE + 4 * len(words)
    assert end <= KBX, 'cave too big: 0x%08X' % end
    assert KB_AT + 0x1FFFFFC >= a.addr('kb_hook'), 'kb_hook out of the hook\'s branch reach'
    out = {CAVE + 4 * i: w for i, w in enumerate(words)}
    L = a.labels
    out[s['lk_none']] = LT.branch(s['lk_none'], L['kb_lookup'])
    out[s['s1']] = LT.branch(s['s1'], L['kb_size1'])
    out[s['s2']] = LT.branch(s['s2'], L['kb_size2'])
    out[s['f']] = LT.branch(s['f'], L['kb_fetch'])
    out[KB_AT] = LT.branch(KB_AT, L['kb_hook'])
    out[s['alloc'] + 8] = LT.branch(s['alloc'] + 8, L['kb_clr']) | 1
    out[s['alloc'] + 12] = 0x7CE803A6                   # mtlr r7
    return out, L, s


def args(orig):
    words, _L, _s = build(orig)
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def labels(path):
    """Hitbox_KB_Limit's and the two KB forms' entries in tools/Sm4shCommand/param_labels.json (apply_param_labels.py
    then puts them in Events.cfg and tools/acmd_info.json; group, help and examples from acmd_ext_help.py)"""
    import json
    from acmd_ext_help import GROUP, HELP, EXAMPLES
    d = json.load(open(path))
    for name, _h, params, desc in NEW_CMDS:
        e = {'_command': name, '_new': True, '_name': name, '_size': 1 + len(params), '_desc': desc,
             '_format': [t for _n, t, _d in params]}
        for k, (pname, _t, pdesc) in enumerate(params):
            e[str(k)] = {'name': pname, 'desc': pdesc, 'confidence': 'high'}
        e['_example'] = EXAMPLES.get(name, [])
        e['_group'], e['_help'] = GROUP.get(name), HELP.get(name, [])
        d['%08X' % crc(name)] = e
    for name in ('Extra_Special_Hitbox_KB', 'Extra_Extended_Special_Hitbox_KB'):
        short = SHOWN[name]
        base = d['%08X' % crc(short)]                      # the old form's entry (acmd_ext_cave.py --labels)
        assert base['_size'] + 2 == SIZES[name], (name, base['_size'])
        e = {k: v for k, v in base.items() if not k[0].isdigit()}
        n = base['_size'] - 1
        for k in range(n):
            e[str(k)] = base[str(k)]
        for k, (pname, _t, pdesc) in enumerate(EXTRA_KB_PARAMS):
            e[str(n + k)] = {'name': pname, 'desc': pdesc, 'confidence': 'high'}
        e.update({'_command': name, '_name': short, '_size': SIZES[name], '_format': base['_format'] + [1, 1],
                  '_desc': DESC[name], '_example': EXAMPLES.get(name, []), '_group': GROUP.get(name),
                  '_help': HELP.get(name, [])})
        d['%08X' % crc(name)] = e
    json.dump(dict(sorted(d.items())), open(path, 'w'), indent=1)


DESC = {
    'Extra_Special_Hitbox_KB': 'Extra_Special_Hitbox with KBMin, KBMax at the end (49 parameters): its hits\' knockback '
                               'held between KBMin and KBMax (0 = no limit). Needs exe_v46z_ui13 / gkb24 or later '
                               '(tools/hitbox_kb_cave.py); the 47-parameter form is unchanged.',
    'Extra_Extended_Special_Hitbox_KB': 'Extra_Extended_Special_Hitbox with KBMin, KBMax at the end (51 parameters): '
                                        'its hits\' knockback held between KBMin and KBMax (0 = no limit). Needs '
                                        'exe_v46z_ui13 / gkb24 or later (tools/hitbox_kb_cave.py); the 49-parameter '
                                        'form is unchanged.',
}


def present(img_w):
    """the executable has this cave (Hitbox_KB_Limit's CRC at kb_lookup's start)"""
    hi, lo = 0x3D800000 | (CMD_CRC >> 16), 0x618C0000 | (CMD_CRC & 0xFFFF)
    try:
        return img_w(CAVE) == hi and img_w(CAVE + 4) == lo
    except Exception:              # noqa: BLE001
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', help='an executable of the ui12 release chain (exe_v46z_ui12, gkb23, gkb23_cem16 / 18, '
                                 'GigaMac v3 / v7\'s)')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    p.add_argument('--labels', help='update this param_labels.json with Hitbox_KB_Limit and the KB forms')
    a = p.parse_args()
    if a.labels:
        labels(a.labels)
        return
    if not a.rpx:
        p.error('--rpx or --labels')
    import kind_expand as K
    img = K.Image(a.rpx)
    words, L, _s = build(img.w)
    text = ' '.join(XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())])
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    sys.stderr.write('kb limits: %d words, indices %d-%d (%s), h_kblimit 0x%08X, kb_hook 0x%08X, kb_dbg 0x%08X, '
                     'KBX 0x%08X\n' % (len(words), KB_INDEX, KB_INDEX + len(NAMES) - 1,
                                       ' '.join('0x%08X' % crc(n) for n in NAMES), L['h_kblimit'], L['kb_hook'],
                                       L['kb_dbg'], KBX))


if __name__ == '__main__':
    main()
