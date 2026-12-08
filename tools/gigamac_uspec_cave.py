#!/usr/bin/env python3
"""GigaMac v27 (fighters/gigamac/README.md "GigaMac v27"): the knockback weight commands (Hitbox_KB_Weight,
Throw_KB_Weight: a hitbox / a throw whose knockback treats every target as one of the given weight; 100 = ignore
weight) and the up special's catch (his specializer's slot 38 answers the capture event in 0x162 too).
tools/gigamac_exe_build.py step 12, on an executable of the GigaMac chain with the guard cave (step 8, 'GMG2') and
the knockback limits (step 7): built on Lucario's 87ba777c (GigaMac v24's d23e83f5 + tools/lucario_cave.py).

  python3 tools/gigamac_uspec_cave.py --rpx IN.rpx [--out ARGS.txt]            (prints nothing on an exe that has it)
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/gigamac_uspec_cave.py --rpx IN.rpx)
  python3 tools/gigamac_uspec_cave.py --labels tools/Sm4shCommand/param_labels.json     (Sm4shCommand's entries)
  python3 tools/gigamac_uspec_cave_test.py OUT.rpx IN.rpx                                 (unicorn, the game's code)

1. The weight (docs/native-notes.md "Knockback limits": the knockback function 0x02C216D8, r29 the hitbox data, r28
   the victim's DamageModule). Its formula's weight term is f1 at 0x02C2185C: 1.0 (f30, common 0x10105A6C) unless the
   data's +0x63 is 0 and the element table (0x10105800, by +0x43) says the element takes weight, when 0x02C217CC -
   0x02C217D4 (`mr r3, r28; mr r4, r29; bl 0x02C21668`) asks the victim's vt +0x11C: 200 / (weight + 100). The
   hook at 0x02C217CC (`mr r3, r28`) looks the data up in WT (below): found -> f1 = 200 / (W + 100) and on at
   0x02C217D8 (the FKB test), as the vt call would have left it; not found -> the replaced `mr r3, r28`, back to
   0x02C217D0. So only hits the game would weigh are changed (sleep / bury / stun elements and +0x63 keep 1.0), the
   rest of the formula, set knockback (FKB) included, the multipliers after it (rage, crouch cancel, Metal Box, the
   victim's) and the knockback limits (kb_limit's hook at 0x02C218EC) are the game's. W = 100 gives 1.0: every target
   is knocked back as a 100-weight fighter (the formula with the weight term gone: "ignores weight").
   WT: WT_N entries of {object, W, its check words}: object = the hitbox's AttackModule slot ([AM +0x40] + ID x
   0x84) or the throw's absolute-attack entry ([AM +0x48] + Kind x 0x98: AttackModule set_absolute 0x02C08A3C, what
   Throw_Specifier writes); the check words = its damage, angle, KBG, FKB and BKB (+0x18, +0x20 - +0x2C) when the
   command ran. The lookup: an entry is live while its object still holds those five words (a new hitbox / throw in
   that place with other numbers ends it: no hook in set_attack / set_absolute, both out of a branch's reach from the
   cave); it matches the data when the data is the object (the collision's hit passes the slot) or a copy with the same
   five words (add_damage's own copy, the throw's). So the command goes after the hitbox / Throw_Specifier it is for
   (as Hitbox_KB_Limit), and a hitbox made again with the same numbers in the same slot (the same move again) is the
   same hitbox to it: the scripts give the command each time anyway. Full: the oldest replaced (wt_next).
   Commands (CRC = zlib.crc32 of the name; through the command tables' fallbacks, chained as line_test_cave.py's):
   - Hitbox_KB_Weight(ID, Weight) (index W_INDEX, 3 words): this object's hitbox ID (-1: every hitbox ID it has
     made) knocks back as if every target weighed Weight; 0 (or less) clears it. A float or a variable (acmd_ext's
     hv_value, as Hitbox_KB_Limit's).
   - Throw_KB_Weight(Kind, Weight) (W_INDEX + 1, 3 words): the same for the throw data of Throw_Specifier's Kind (0:
     the throw itself, Throw_Applier's).
2. The catch (tools/gigamac_guard_cave.py SLOT38): v15's slot 38 accepts the capture event (8, TargetStatus 0x3F)
   for kind 0x49 in status 0x160 only (`cmpwi r11, 0x160; bne s38_one`). That `bne` becomes `bne uh_s38`:
   `cmpwi r11, 0x162; beq` the acceptance (v15's words after the `bne`: flag 0x21000011, ThrowN, accepted); `b
   s38_one`. So his up special's grab boxes (status 0x162, the user's "a real grab") capture as the side special's
   punch does, and his MSC sees the flag.
Space: tools/exe_layout.py region 'gigamac_uspec' (0x04C1B000 - 0x04C1C000; the text grows to it): 'GMU1', the code,
then WT at WT_AT.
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

CAVE, LIMIT = XL.span('gigamac_uspec')
MAGIC = 0x474D5531               # 'GMU1'
CODE_AT = CAVE + 0x10
WT_N = 32
WT_ENTRY = 0x20                  # {object, W, its 5 check words as registered, 0}
WT_AT = LIMIT - WT_N * WT_ENTRY
W_INDEX = 2900                   # (KB 2800 - 2802)
NAMES = ['Hitbox_KB_Weight', 'Throw_KB_Weight']
SIZES = {'Hitbox_KB_Weight': 3, 'Throw_KB_Weight': 3}
KB_HOOK = 0x02C217CC             # mr r3, r28 (before mr r4, r29; bl 0x02C21668: the victim's weight term)
KB_BACK, KB_SKIP = 0x02C217D0, 0x02C217D8
ORIGINAL = {KB_HOOK: 0x7F83E378, 0x02C217D0: 0x7FA4EB78, 0x02C217D4: 0x4BFFFE95}
SLOT_SIZE, ABS_SIZE, ABS_MAX = 0x84, 0x98, 8
UH_STATUS = 0x162                # his up special (SpecialHiStart: the leap and the grab)
CHECK_WORDS = (0x18, 0x20, 0x24, 0x28, 0x2C)   # damage, angle, KBG, FKB, BKB


def crc(name):
    return LT.crc(name)


_W = ('The weight every target is knocked back as (fighter_param weight: Mario 100, Bowser 135, Jigglypuff 60). 100 = '
      'ignore weight (the formula\'s 200 / (weight + 100) term is 1.0 for everyone: a light and a heavy fighter take the '
      'same knockback). 0 (or less) = the target\'s own weight again (the command cleared). Or a variable (VAR_0, a '
      'New_Var, |NEG): its value when the command runs.')
NEW_CMDS = [
    ('Hitbox_KB_Weight', [
        ('ID', 0, 'The hitbox ID (the ID of the Hitbox / Special_Hitbox / Extra_... command that made it, issued before '
                  'this one). -1: every hitbox ID this object has made.'),
        ('Weight', 1, _W)],
     'Makes an existing hitbox knock back every target as if it weighed Weight (100: ignores weight). Only the weight '
     'term changes: damage, KBG, BKB, set knockback, rage, crouch cancel and Hitbox_KB_Limit apply as before. Lasts while '
     'the hitbox is out (a new hitbox command with the ID and other numbers ends it), so issue it after the hitbox. '
     'New command: needs the patched cross_f.rpx (tools/gigamac_uspec_cave.py, GigaMac v27).'),
    ('Throw_KB_Weight', [
        ('Kind', 0, 'The Throw_Specifier Kind it is for (0: the throw Throw_Applier uses; 1: the second data).'),
        ('Weight', 1, _W)],
     'Makes a throw (the data Throw_Specifier set for Kind) knock back the thrown fighter as if it weighed Weight '
     '(100: ignores weight). Issue it after the Throw_Specifier, before the Throw_Applier; the next Throw_Specifier of '
     'the Kind with other numbers ends it. New command: needs the patched cross_f.rpx (tools/gigamac_uspec_cave.py, GigaMac v27).'),
]


def _kb():
    """acmd_ext's hv_value (the variables) and kb_limit's presence"""
    import hitbox_kb_cave as KB
    labels, _built, _C = KB._acmd()
    return labels['hv_value'], KB


def _guard():
    """v15's slot 38: the `bne s38_one` after `cmpwi r11, 0x160` and the acceptance after it"""
    import gigamac_guard_cave as G
    words, lab = G.build()
    s38 = lab['slot38']
    at = s38 + 13 * 4
    return at, lab['s38_one'], words, G


def find(orig):
    s = LT.find(orig)
    for k in ('lk_none', 's1', 's2', 'f'):
        if s[k + '_word'] >> 26 == 18:
            assert not CAVE <= LT.bdecode(s[k], s[k + '_word']) < LIMIT, 'already patched (%s)' % k
    hv, KB = _kb()
    assert KB.present(orig), 'no knockback limits (tools/hitbox_kb_cave.py) in this executable'
    s['hv_value'] = hv
    for a, w in sorted(ORIGINAL.items()):
        assert orig(a) == w, '0x%08X: 0x%08X, not the game\'s 0x%08X (already patched?)' % (a, orig(a), w)
    at, one, words, G = _guard()
    assert orig(G.CAVE) == G.MAGIC, 'no v15 guard cave (GMG2): build on step 8 or later'
    import gigamac_guard_hold_cave as GH
    held = GH.hook_at()                           # v24's slot 43 hook (its bne re-pointed)
    for i, w in enumerate(words):
        assert G.CODE_AT + 4 * i == held or orig(G.CODE_AT + 4 * i) == w, 'the guard cave at 0x%08X differs from gigamac_guard_cave.py\'s' % (
            G.CODE_AT + 4 * i)
    assert orig(at - 4) == 0x2C0B0000 | G.STATUS, 'slot 38: no cmpwi r11, 0x160 at 0x%08X' % (at - 4)
    assert orig(at) >> 26 == 16 and LT.bcdecode(at, orig(at)) == one, 'slot 38: no bne s38_one at 0x%08X' % at
    s['s38_bne'], s['s38_one'], s['s38_ok'] = at, one, at + 4
    for x in range(CAVE, LIMIT, 4):
        try:
            w = orig(x)
        except KeyError:
            continue
        assert w == 0, 'cave word 0x%08X not free (0x%08X)' % (x, w)
    return s


def src(s, hands):
    D = dict(base=W_INDEX, n=len(NAMES), hv_value=s['hv_value'], wt_n=WT_N, slot=SLOT_SIZE, absz=ABS_SIZE,
             absmax=ABS_MAX, kb_back=KB_BACK, kb_skip=KB_SKIP, uh=UH_STATUS, ent=WT_ENTRY,
             ok=s['s38_ok'], one=s['s38_one'])
    out = '# --- the command tables\' fallbacks ' + '-' * 60 + '\nwt_lookup:\n'
    for k, name in enumerate(NAMES):
        c = crc(name)
        out += """        lis r12, 0x%04X
        ori r12, r12, 0x%04X
        cmplw r3, r12
        bne wtl_%d
        li r3, %d
        blr
wtl_%d:
""" % (c >> 16, c & 0xFFFF, k, W_INDEX + k, k)
    far = lambda back, reg: ('        lis %s, 0x%04X\n        ori %s, %s, 0x%04X\n        mtctr %s\n        bctr\n'  # noqa: E731
                             % (reg, back >> 16, reg, reg, back & 0xFFFF, reg))

    def replay(at, word, back, label, reg):
        if word >> 26 == 18:
            return LT.replay(at, word, back, label)
        return '%s:\n        .word 0x%08X\n' % (label, word) + far(back, reg)
    out += LT.replay(s['lk_none'], s['lk_none_word'], s['lk_none'] + 4, 'wtl_none') + """
wt_size1:                               # r3 index -> r0 its size (r12 free)
        addi r12, r3, -%(base)d
        cmplwi r12, %(n)d
        bge wts1_orig
        li r0, 3
""" % D + far(s['s1_back'], 'r12') + replay(s['s1'], s['s1_word'], s['s1_back'], 'wts1_orig', 'r12') + """
wt_size2:                               # r3 index -> r12 its size (r0 free, r11 live)
        addi r0, r3, -%(base)d
        cmplwi r0, %(n)d
        bge wts2_orig
        li r12, 3
""" % D + far(s['s2_back'], 'r0') + replay(s['s2'], s['s2_word'], s['s2_back'], 'wts2_orig', 'r0') + """
wt_fetch:                               # r7 index -> r0 its handler (r6 free, r12 live)
        addi r6, r7, -%(base)d
        cmplwi r6, %(n)d
        bge wtf_orig
        slwi r6, r6, 2
        addis r6, r6, wt_hands@ha
        lwz r0, wt_hands@l(r6)
""" % D + far(s['f_back'], 'r6') + ("""
wtf_orig:
        b 0x%08X
""" % LT.bdecode(s['f'], s['f_word']) if s['f_word'] >> 26 == 18 else """
wtf_orig:
        slwi r6, r7, 2
        lwzx r0, r6, r29
""" + far(s['f_back'], 'r6'))
    out += """
# --- Hitbox_KB_Weight(ID, Weight) / Throw_KB_Weight(Kind, Weight): (r3 accessor, r5 script state, r6 (+8 execute),
#     r7 parameters) ------------------------------------------------------------------------------------------------
h_hkw:
        li r12, 0
        b hkw_go
h_tkw:
        li r12, 1
hkw_go:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r25, 0x14(r1)
        mr r31, r5
        mr r30, r3
        mr r29, r12
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq kw_step
        lwz r28, 0(r7)                  # ID / Kind
        lwz r4, 4(r7)                   # Weight (a float, or a variable)
        rlwinm r0, r4, 8, 24, 31
        cmplwi r0, 1
        blt kw_num
        cmplwi r0, 0x20
        bge kw_num
        mr r3, r30
        li r5, 0
        bl 0x%(hv_value)08X
        mr r4, r3
kw_num:
        mr r27, r4                      # W (float bits)
        mr r3, r30
        bl wt_ptr
        cmpwi r0, 0
        bne kw_step
        lwz r26, 0x50(r30)              # AttackModule
        mr r3, r26
        bl wt_ptr
        cmpwi r0, 0
        bne kw_step
        cmpwi r29, 0
        bne kw_throw
        lwz r25, 0x40(r26)              # slots
        mr r3, r25
        bl wt_ptr
        cmpwi r0, 0
        bne kw_step
        lwz r29, 0x3C(r26)              # slot count
        cmpwi r28, -1
        beq kw_all
        cmplw r28, r29
        bge kw_step
        mulli r3, r28, %(slot)d
        add r3, r3, r25
        mr r4, r27
        bl wt_set
        b kw_step
kw_all:
        cmplwi r29, 64
        bgt kw_step
        li r28, 0
kw_loop:
        cmplw r28, r29
        bge kw_step
        mulli r3, r28, %(slot)d
        add r3, r3, r25
        lwz r0, 0x1C(r3)                # its size: 0 = never a hitbox in it
        cmpwi r0, 0
        beq kw_next
        mr r4, r27
        bl wt_set
kw_next:
        addi r28, r28, 1
        b kw_loop
kw_throw:
        cmplwi r28, %(absmax)d
        bge kw_step
        lwz r25, 0x48(r26)              # the absolute-attack entries
        mr r3, r25
        bl wt_ptr
        cmpwi r0, 0
        bne kw_step
        mulli r3, r28, %(absz)d
        add r3, r3, r25
        mr r4, r27
        bl wt_set
kw_step:
        lwz r3, 8(r31)
        cmpwi r3, -1
        bne kw_ret
        lwz r11, 4(r31)
        addi r11, r11, 12
        stw r11, 4(r31)
        li r3, 2
kw_ret:
        lmw r25, 0x14(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# wt_ptr(r3) -> r0 0 when r3 is a word-aligned pointer in 0x10000000 - 0x8FFFFFFF, else 1. r12
wt_ptr:
        li r0, 1
        andi. r12, r3, 3
        bnelr
        addis r12, r3, -0x1000
        srwi r12, r12, 28
        cmplwi r12, 8
        bgelr
        li r0, 0
        blr

# wt_set(r3 object, r4 W bits): W > 0: its entry (found, else a free one, else the oldest: wt_next) = {object, W,
# the object's check words now}; W <= 0 (or NaN): its entry cleared. r0 r8 - r12
wt_set:
        lis r12, wt@ha
        addi r12, r12, wt@l
        li r11, %(wt_n)d
        li r10, 0                       # a free entry seen
ws_find:
        lwz r0, 0(r12)
        cmplw r0, r3
        beq ws_have
        cmpwi r10, 0
        bne ws_skip
        cmpwi r0, 0
        bne ws_skip
        mr r10, r12
ws_skip:
        addi r12, r12, %(ent)d
        addi r11, r11, -1
        cmpwi r11, 0
        bne ws_find
        cmpwi r4, 0                     # not there: W <= 0 is nothing to clear
        blelr
        cmpwi r10, 0
        bne ws_new
        lis r9, wt_dbg@ha
        addi r9, r9, wt_dbg@l
        lwz r11, 0xC(r9)                # the oldest: wt_next (0 .. WT_N - 1)
        mulli r10, r11, %(ent)d
        lis r12, wt@ha
        addi r12, r12, wt@l
        add r10, r10, r12
        addi r11, r11, 1
        cmplwi r11, %(wt_n)d
        blt ws_wrap
        li r11, 0
ws_wrap:
        stw r11, 0xC(r9)
ws_new:
        mr r12, r10
ws_have:
        cmpwi r4, 0                     # (a float's bits: <= 0 as an int is 0, -x or a negative NaN)
        ble ws_clear
        stw r3, 0(r12)
        stw r4, 4(r12)
        lwz r0, 0x18(r3)
        stw r0, 8(r12)
        lwz r0, 0x20(r3)
        stw r0, 12(r12)
        lwz r0, 0x24(r3)
        stw r0, 16(r12)
        lwz r0, 0x28(r3)
        stw r0, 20(r12)
        lwz r0, 0x2C(r3)
        stw r0, 24(r12)
        lis r9, wt_dbg@ha
        lwz r11, wt_dbg@l(r9)
        addi r11, r11, 1
        stw r11, wt_dbg@l(r9)
        blr
ws_clear:
        li r0, 0
        stw r0, 0(r12)
        stw r0, 4(r12)
        blr

# --- the knockback function at 0x02C217CC (the weight term about to be asked for): r28 the victim's DamageModule,
#     r29 the hitbox data. Found in WT: f1 = 200 / (W + 100), on at 0x02C217D8. Free: r3 - r12, f0, f13, lr
kb_hook:
        lis r12, wt@ha
        addi r12, r12, wt@l
        li r11, %(wt_n)d
kh_loop:
        lwz r10, 0(r12)
        cmpwi r10, 0
        beq kh_next
""" % D
    for k, off in enumerate(CHECK_WORDS):       # the object still holds the hitbox / throw it was given for
        out += """        lwz r9, 0x%X(r10)
        lwz r8, %d(r12)
        cmplw r9, r8
        bne kh_next
""" % (off, 8 + 4 * k)
    out += """        cmplw r10, r29
        beq kh_found
"""
    for k, off in enumerate(CHECK_WORDS):       # the data is it, or a copy of it
        out += """        lwz r9, 0x%X(r29)
        lwz r8, %d(r12)
        cmplw r9, r8
        bne kh_next
""" % (off, 8 + 4 * k)
    out += """        b kh_found
kh_next:
        addi r12, r12, %(ent)d
        addi r11, r11, -1
        cmpwi r11, 0
        bne kh_loop
        mr r3, r28                      # the replaced instruction: the game's weight term
        b 0x%(kb_back)08X
kh_found:
        lfs f0, 4(r12)
        lis r9, wt_100@ha
        lfs f13, wt_100@l(r9)
        fadds f0, f0, f13
        lis r9, wt_200@ha
        lfs f13, wt_200@l(r9)
        fdivs f1, f13, f0
        lis r9, wt_dbg@ha
        addi r9, r9, wt_dbg@l
        lwz r10, 4(r9)
        addi r10, r10, 1
        stw r10, 4(r9)
        b 0x%(kb_skip)08X

# --- slot 38 (v15's guard cave) in a status other than 0x160: 0x162 accepted as the punch is
uh_s38:
        cmpwi r11, %(uh)d
        beq 0x%(ok)08X
        b 0x%(one)08X

wt_100:
        .float 100.0
wt_200:
        .float 200.0
wt_dbg:                                 # weights set, hits weighed by WT, (unused), wt_next
        .word 0
        .word 0
        .word 0
        .word 0
wt_hands:
""" % D
    out += ''.join('        .word 0x%08X\n' % h for h in hands)
    return out


def build(orig):
    s = find(orig)
    hands = [0] * len(NAMES)
    for _p in range(2):
        a = Asm(CODE_AT)
        a.labels.update(wt=WT_AT)
        a.asm(src(s, hands))
        a.labels.update(wt=WT_AT)
        hands = [a.addr(x) for x in ('h_hkw', 'h_tkw')]
    words = a.words()
    assert CODE_AT + 4 * len(words) <= WT_AT, 'cave too big: 0x%08X' % (CODE_AT + 4 * len(words))
    out = {CAVE: MAGIC}
    out.update({CODE_AT + 4 * i: w for i, w in enumerate(words)})
    L = a.labels
    out[s['lk_none']] = LT.branch(s['lk_none'], L['wt_lookup'])
    out[s['s1']] = LT.branch(s['s1'], L['wt_size1'])
    out[s['s2']] = LT.branch(s['s2'], L['wt_size2'])
    out[s['f']] = LT.branch(s['f'], L['wt_fetch'])
    out[KB_HOOK] = LT.branch(KB_HOOK, L['kb_hook'])
    bne = s['s38_bne']
    off = L['uh_s38'] - bne
    assert -0x8000 <= off < 0x8000, 'uh_s38 out of the bne\'s reach (0x%08X)' % L['uh_s38']
    out[bne] = (orig(bne) & 0xFFFF0003) | (off & 0xFFFC)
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


def labels(path):
    """the two commands' entries in tools/Sm4shCommand/param_labels.json (apply_param_labels.py then puts them in
    Events.cfg and tools/acmd_info.json; group, help and examples from acmd_ext_help.py)"""
    import json
    from acmd_ext_help import GROUP, HELP, EXAMPLES
    d = json.load(open(path))
    for name, params, desc in NEW_CMDS:
        e = {'_command': name, '_new': True, '_name': name, '_size': 1 + len(params), '_desc': desc,
             '_format': [t for _n, t, _d in params]}
        for k, (pname, _t, pdesc) in enumerate(params):
            e[str(k)] = {'name': pname, 'desc': pdesc, 'confidence': 'high'}
        e['_example'] = EXAMPLES.get(name, [])
        e['_group'], e['_help'] = GROUP.get(name), HELP.get(name, [])
        d['%08X' % crc(name)] = e
    json.dump(dict(sorted(d.items())), open(path, 'w'), indent=1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', help='an executable of the GigaMac chain (87ba777c: v24\'s d23e83f5 + Lucario\'s cave)')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    p.add_argument('--labels', help='update this param_labels.json with the two commands')
    a = p.parse_args()
    if a.labels:
        labels(a.labels)
        return
    if not a.rpx:
        p.error('--rpx or --labels')
    import kind_expand as K
    img = K.Image(a.rpx)
    out = args(img.w)
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    if out:
        _w, L, _s = build(img.w)
        sys.stderr.write('gigamac uspec: %d words, indices %d-%d (%s), kb_hook 0x%08X, WT 0x%08X, wt_dbg 0x%08X\n' % (
            len(out) - 2, W_INDEX, W_INDEX + len(NAMES) - 1, ' '.join('0x%08X' % crc(n) for n in NAMES),
            L['kb_hook'], WT_AT, L['wt_dbg']))
    else:
        sys.stderr.write('gigamac uspec: already applied\n')


if __name__ == '__main__':
    main()
