#!/usr/bin/env python3
"""world_stop v1: the ACMD command World_Stop(Frames, Keep): the whole game stops for Frames screen frames (no
fighter, article, item or enemy steps, their motions hold still, their effects pause, the stage stands still), while
what Keep names goes on. Built for Yuya's Stand Rush start (ASBR's 0.5 s global hit-stop, docs/stand-rush-pause.md):
prints rpx_patch.py arguments for an executable of tools/exe_chain.py's chain (step world_stop, after yuya_motions).

  python3 tools/world_stop_cave.py --rpx IN.rpx                      the words
  python3 tools/world_stop_cave.py --labels tools/Sm4shCommand/param_labels.json     (Sm4shCommand's entry)

It is Supamario's world stop (tools/supamario_ui_cave.py ws_*, exe_v46z_ui10, tested in game: Secret Sensation v12 -
v14) made general: the same forged frame state, chained IN FRONT of his hooks (his cave is not edited).

Command: World_Stop(Frames, Keep) (index WS_INDEX 3200, CRC of the name), 3 words.
  Frames  screen frames the rest of the game stops for (1 - FRAMES_MAX); 0 ends a running stop now. A second ask
          while one runs keeps the longer (frames = max(left, Frames), as ASBR's setter); the first asker stays the
          owner.
  Keep    bits: 1 the calling fighter steps (his steps and second update on a normal frame); 2 his articles step
          (weapons whose owner id is his: Luma / Highway Star, projectiles); 4 his effects keep playing while he is
          stopped. 1 and 2 keep his effects playing too. 0: everyone frozen, him included (ASBR). Other bits ignored.

wst_data (in the cave: writable, inside the rollback snapshot's cave range, which runs to the text end):
  +0 frames left, +4 the owner (his fighter: the fighter table entry, 0 none), +8 his object id (0x50000000 none),
  +0xC Keep, +0x10 the battle it began in ([BATTLE]), +0x14 the paused instances' count, +0x18 their list (WST_MAX).

Hooks (each word read from the input, replayed in the cave; no word moves):
  FILL  0x02BFB97C  the frame state fill (r3 the frame state; once a battle step, before the objects: `b ws_fill` on
                    the chain) -> wst_fill: the previous fill, then while frames > 0 the stopped frame (+8 1, +0 1,
                    +4 0.01, answer 0: the slowed frame between two steps, in which no object steps), the stage held
                    (+0xD0 1), frames - 1; the Nth stopped frame ends the stop (wst_end): exactly Frames frames stopped.
                    A battle other than the stop's drops the state (nothing touched).
  STEP  0x02E40B90  the fighter's step wrapper (`b ws_step`) -> wst_step: the owner with Keep 1 on a normal frame (+8 0,
                    +0 0, +4 1.0, put back after), everyone else as the frame state says.
  POST  0x02E22454  the fighter's second update (`b ws_post`) -> wst_post: the same (r0 / r12 / f0 only before the call).
  WSTEP 0x02B73A68  the weapon update entry (`mflr r0`; inferred, docs/stand-rush-pause.md B.3 4) -> wst_wstep: a
                    weapon whose owner id ([weapon + 0x1BF8]) is the stop's, with Keep 2, on a normal frame.
  WPOST 0x02B6B790  the weapon's second update (`mflr r0`; inferred from its vtable slot) -> wst_wpost: the same.
  CLEAR the clear-all chain's last `b 0x02FB349C` (outline_cave.clear_tail: match start / end, quit, restart, training
        reset) -> wst_clear: the stage on if a stop ran, wst_data zeroed (the listed instances left alone), then
        0x02FB349C.
  LOOKUP / SIZE1 / SIZE2 / FETCH: the command tables' fallbacks, as tools/line_test_cave.py (chained in front).
wst_begin pauses every object effect instance (key bit 0x8000) not paused and not kept out of pauses (+0x19E = 1,
listed), but the owner's (his EffectModule's key, [EM + 0x10] | 0x8000) when Keep is not 0; it holds the stage
(+0xD0 1: no white screen, nothing called; skipped while [[STAGE_FLAGS] + 0xB3], as the Final Smashes skip it).
wst_end lets the listed instances go, the stage on (unless Supamario's stop, ws_data + 0, still runs) and clears the
state. Rollback: frames are counted by the fill (one per simulated battle step), no clock, no input; the state lives
in the snapshot; the instances' +0x19E are in the effect heap (rewound with it); the stage byte in the stage object.
Region world_stop (tools/exe_layout.py, 0x04C2D000 - 0x04C2E000). Test: tools/world_stop_test.py OUT IN (unicorn).
"""
import argparse
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402
import outline_cave as OL  # noqa: E402

CAVE, LIMIT = XL.span('world_stop')
MAGIC = 0x57535431               # 'WST1'
FILL_AT = 0x02BFB97C
STEP_AT = 0x02E40B90
POST_AT = 0x02E22454
WSTEP_AT = 0x02B73A68
WPOST_AT = 0x02B6B790
CLEAR_BACK = 0x02FB349C
MFLR = 0x7C0802A6
STWU_528 = 0x9421FAD8
ORIGINAL = {FILL_AT: MFLR, STEP_AT: MFLR, POST_AT: STWU_528, WSTEP_AT: MFLR, WPOST_AT: MFLR}
WS_FILL = 0x04BE8820             # Supamario's ws_fill (tools/supamario_ui_cave.py): its `lis r12 / addi r12` = ws_data
FRAME_STATE = 0x102F6C04
INST_LIST = 0x10439088
PAUSE_MASK = 0x0100BFFF
STAGE_MGR = 0x102F7020
STAGE_FLAGS = 0x102F7024
BATTLE = 0x102F732C
FIGHTERS = 0x1035184C
FIGHTER_ENTRY = 0x76B0
MAX_FIGHTERS = 16
FIGHTER_BLOCK = 0x28             # the fighter's module block ([F + 0x28]; + EFFM its EffectModule)
EFFM = 0x72A8
WEAPON_OWNER = 0x1BF8            # a weapon's owner object id
NO_OBJECT = 0x50000000
STOP_RATE = 0.01                 # the stopped frame's rate (+4): the game's slowest, as ws_fill v14
WST_MAX = 100                    # instances paused at most (the effect manager's pool holds 100)
FRAMES_MAX = 3600
WS_INDEX = 3200                  # (got_hit 3000 - 3002, motion_trail 3100)
CMD_NAME = 'World_Stop'
CMD_CRC = zlib.crc32(CMD_NAME.encode()) & 0xFFFFFFFF
KEEP_SELF, KEEP_ARTICLES, KEEP_EFFECTS = 1, 2, 4
# the region is out of a `b`'s reach of the game's code below 0x02C2D000: the hooks there and the command tables' way
# back go through trampolines in the Havok cave's zero run (0x037EE4DC - 0x037EE510; 0x037EE400 - 0x037EE4DC is the
# debug-only stage_select_debug_cave's, 0x037EE500 - 0x037EE518 acmd_vars / line_guard / got_hit's): one `b` each
TRAMPS = {'fill': 0x037EE4E0, 'wstep': 0x037EE4E4, 'wpost': 0x037EE4E8, 's1b': 0x037EE4EC, 's2b': 0x037EE4F0,
          'fb': 0x037EE4F4}

NEW_CMDS = [
    (CMD_NAME, 'h_wstop', [
        ('Frames', 0, 'Screen frames the rest of the game stops for. 0 ends a running stop.'),
        ('Keep', 0, 'What keeps moving: 0 nothing, 1 this fighter, 2 his articles, 4 his effects. Add them.')],
     'Stops the whole game for a few frames (every fighter, article, item and enemy, their effects and the stage) '
     'while what Keep names goes on: ASBR\'s Stand Rush start pause. New command: needs the patched cross_f.rpx '
     '(tools/world_stop_cave.py, world_stop v1).'),
]


def ha(v):
    return ((v + 0x8000) >> 16) & 0xFFFF


def lo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def ws_data_of(orig, fill_word):
    """Supamario's ws_data, from his ws_fill's `lis r12, H / addi r12, r12, L` (None: no ws_fill under the hook)"""
    if fill_word >> 26 != 18:
        return None
    to = LT.bdecode(FILL_AT, fill_word)
    for x in range(to, to + 0x40, 4):
        w, n = orig(x), orig(x + 4)
        if w >> 16 == 0x3D80 and n >> 16 == 0x398C:
            return ((w & 0xFFFF) << 16) + (n & 0xFFFF if not n & 0x8000 else (n & 0xFFFF) - 0x10000)
    raise AssertionError('fill hook -> 0x%08X: no ws_data (lis r12 / addi r12) in its first words' % to)


def find(orig):
    s = LT.find(orig)
    for k in ('lk_none', 's1', 's2', 'f'):
        if s[k + '_word'] >> 26 == 18:
            assert not CAVE <= LT.bdecode(s[k], s[k + '_word']) < LIMIT, 'already patched (%s)' % k
    for at, w in ORIGINAL.items():
        got = orig(at)
        assert got == w or got >> 26 == 18 and not got & 3, 'hook 0x%08X: 0x%08X (want 0x%08X or a b)' % (at, got, w)
        if got >> 26 == 18:
            assert not CAVE <= LT.bdecode(at, got) < LIMIT, 'already patched (0x%08X)' % at
        s[at] = got
    s['ws_data'] = ws_data_of(orig, s[FILL_AT])
    s['clear_at'] = OL.clear_tail(orig)
    for k, t in TRAMPS.items():
        assert orig(t) == 0, 'trampoline 0x%08X (%s) not free: 0x%08X' % (t, k, orig(t))
    assert LT.bdecode(s['clear_at'], orig(s['clear_at'])) == CLEAR_BACK
    return s


def near(a, b):
    return -0x2000000 <= b - a < 0x2000000


def replay_far(at, word, back, label):
    """the hooked function-entry word (or a later cave's b) replayed: a `b` in reach, else through ctr (r12 / ctr are
    free at a function's entry)"""
    to = LT.bdecode(at, word) if word >> 26 == 18 else back
    head = '' if word >> 26 == 18 else '        .word 0x%08X\n' % word
    if near(CAVE, to) and near(LIMIT, to):
        return '%s:\n%s        b 0x%08X\n' % (label, head, to)
    return '%s:\n%s        lis r12, %d\n        ori r12, r12, %d\n        mtctr r12\n        bctr\n' % (
        label, head, to >> 16, to & 0xFFFF)


def src(s, hand):
    D = dict(base=WS_INDEX, crc_h=CMD_CRC >> 16, crc_l=CMD_CRC & 0xFFFF, s1b=TRAMPS['s1b'], s2b=TRAMPS['s2b'],
             fb=TRAMPS['fb'], hand_h=hand >> 16, hand_l=hand & 0xFFFF, fs_ha=ha(FRAME_STATE), fs_lo=lo(FRAME_STATE),
             inst_ha=ha(INST_LIST), inst_lo=lo(INST_LIST), mask_hi=PAUSE_MASK >> 16, mask_lo=PAUSE_MASK & 0xFFFF,
             stg_ha=ha(STAGE_MGR), stg_lo=lo(STAGE_MGR), stgf_ha=ha(STAGE_FLAGS), stgf_lo=lo(STAGE_FLAGS),
             bt_ha=ha(BATTLE), bt_lo=lo(BATTLE), ft_ha=ha(FIGHTERS), ft_lo=lo(FIGHTERS), entry=FIGHTER_ENTRY,
             maxf=MAX_FIGHTERS, blk=FIGHTER_BLOCK, effm=EFFM, wown=WEAPON_OWNER, noobj_hi=NO_OBJECT >> 16,
             wmax=WST_MAX, fmax=FRAMES_MAX, clear_back=CLEAR_BACK)
    out = """
        .word 0x%(magic)08X
# --- the command tables' fallbacks --------------------------------------------------------------------------------
wst_lookup:                             # r3 = a CRC no table before has
        lis r12, %(crc_h)d
        ori r12, r12, %(crc_l)d
        cmplw r3, r12
        bne wstl_none
        li r3, %(base)d
        blr
""" % dict(D, magic=MAGIC) + LT.replay(s['lk_none'], s['lk_none_word'], s['lk_none'] + 4, 'wstl_none') + """
wst_size1:                              # r3 index -> r0 its size
        cmplwi r3, %(base)d
        bne wsts1_orig
        li r0, 3
        b 0x%(s1b)08X
""" % D + LT.replay(s['s1'], s['s1_word'], TRAMPS['s1b'], 'wsts1_orig') + """
wst_size2:                              # r3 index -> r12 its size
        cmplwi r3, %(base)d
        bne wsts2_orig
        li r12, 3
        b 0x%(s2b)08X
""" % D + LT.replay(s['s2'], s['s2_word'], TRAMPS['s2b'], 'wsts2_orig') + """
wst_fetch:                              # r7 index -> r0 its handler (r6 free)
        cmplwi r7, %(base)d
        bne wstf_orig
        lis r6, %(hand_h)d
        ori r0, r6, %(hand_l)d
        b 0x%(fb)08X
""" % D + ("""
wstf_orig:
        b 0x%08X
""" % LT.bdecode(s['f'], s['f_word']) if s['f_word'] >> 26 == 18 else """
wstf_orig:
        slwi r6, r7, 2
        lwzx r0, r6, r29
        b 0x%08X
""" % TRAMPS['fb'])
    out += """
# --- the clear-all chain's link (a leaf: r3, r10 and LR kept; r0, r4 - r9, r11, r12 free): the stage on when a stop
#     ran, the state zeroed (the listed instances left alone: they may be gone), then the rest of the chain ----------
wst_clear:
        lis r4, wst_data@ha
        addi r4, r4, wst_data@l
        lwz r0, 0(r4)
        cmpwi r0, 0
        beq wstc_zero
        lis r5, %(stg_ha)d
        lwz r5, %(stg_lo)d(r5)
        cmpwi r5, 0
        beq wstc_zero
        lwz r0, 0(r5)
        cmpwi r0, 0
        beq wstc_zero
        li r0, 0
        stb r0, 0xD0(r5)
wstc_zero:
        li r0, 0
        li r5, 6
wstc_loop:
        stw r0, 0(r4)
        addi r4, r4, 4
        addi r5, r5, -1
        cmpwi r5, 0
        bne wstc_loop
        b 0x%(clear_back)08X

# --- wst_fill (FILL: r3 the frame state): the previous fill, then while frames > 0 the stopped frame; the Nth ends it
wst_fill:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r30, 0x18(r1)
        stw r31, 0x1C(r1)
        mr r31, r3
        bl wstfl_orig
        mr r30, r3
        lis r12, wst_data@ha
        addi r12, r12, wst_data@l
        lwz r11, 0(r12)
        cmpwi r11, 0
        beq wstfl_out
        lis r10, %(bt_ha)d
        lwz r10, %(bt_lo)d(r10)
        lwz r0, 0x10(r12)
        cmpw r0, r10
        beq wstfl_same
        bl wst_drop                     # another battle: the state dropped, nothing touched
        b wstfl_out
wstfl_same:
        li r0, 1
        stb r0, 8(r31)                  # the slowed frame between two steps: no object steps
        stw r0, 0(r31)
        lis r10, wst_rate@ha
        lfs f0, wst_rate@l(r10)
        stfs f0, 4(r31)
        li r30, 0
        li r4, 1
        bl wst_stage                    # the stage held (again: another stop's end may have let it go)
        lis r12, wst_data@ha
        addi r12, r12, wst_data@l
        lwz r11, 0(r12)
        addi r11, r11, -1
        stw r11, 0(r12)
        cmpwi r11, 0
        bne wstfl_out
        bl wst_end                      # the Nth stopped frame: the stop ends (effects / stage on for the next)
wstfl_out:
        mr r3, r30
        lwz r30, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr
""" % D + replay_far(FILL_AT, s[FILL_AT], FILL_AT + 4, 'wstfl_orig') + """
# --- wst_step (STEP: r3 the fighter, r4 its module block) / wst_post (POST: r3 the fighter; r0 / r12 / f0 only):
#     the owner with Keep 1 on a normal frame, everyone else as before -------------------------------------------
wst_step:
        lis r12, wst_data@ha
        lwz r0, wst_data@l(r12)
        cmpwi r0, 0
        beq wsts_orig
        addi r12, r12, wst_data@l
        lwz r0, 0xC(r12)
        andi. r0, r0, 1
        beq wsts_orig
        lwz r0, 4(r12)
        cmplw r0, r3
        bne wsts_orig
        lis r12, wsts_orig@ha
        addi r12, r12, wsts_orig@l
        b wst_norm
""" + replay_far(STEP_AT, s[STEP_AT], STEP_AT + 4, 'wsts_orig') + """
wst_post:
        lis r12, wst_data@ha
        lwz r0, wst_data@l(r12)
        cmpwi r0, 0
        beq wstp_orig
        addi r12, r12, wst_data@l
        lwz r0, 0xC(r12)
        andi. r0, r0, 1
        beq wstp_orig
        lwz r0, 4(r12)
        cmplw r0, r3
        bne wstp_orig
        lis r12, wstp_orig@ha
        addi r12, r12, wstp_orig@l
        b wst_norm
""" + replay_far(POST_AT, s[POST_AT], POST_AT + 4, 'wstp_orig') + """
# --- wst_wstep / wst_wpost (WSTEP / WPOST: r3 the weapon; r0 / r12 / f0 only): his articles with Keep 2 -----------
wst_wstep:
        lis r12, wst_data@ha
        lwz r0, wst_data@l(r12)
        cmpwi r0, 0
        beq wstw_orig
        addi r12, r12, wst_data@l
        lwz r0, 0xC(r12)
        andi. r0, r0, 2
        beq wstw_orig
        lwz r0, 8(r12)
        lwz r12, %(wown)d(r3)
        cmplw r0, r12
        bne wstw_orig
        lis r12, wstw_orig@ha
        addi r12, r12, wstw_orig@l
        b wst_norm
""" % D + replay_far(WSTEP_AT, s[WSTEP_AT], WSTEP_AT + 4, 'wstw_orig') + """
wst_wpost:
        lis r12, wst_data@ha
        lwz r0, wst_data@l(r12)
        cmpwi r0, 0
        beq wstq_orig
        addi r12, r12, wst_data@l
        lwz r0, 0xC(r12)
        andi. r0, r0, 2
        beq wstq_orig
        lwz r0, 8(r12)
        lwz r12, %(wown)d(r3)
        cmplw r0, r12
        bne wstq_orig
        lis r12, wstq_orig@ha
        addi r12, r12, wstq_orig@l
        b wst_norm
""" % D + replay_far(WPOST_AT, s[WPOST_AT], WPOST_AT + 4, 'wstq_orig') + """
# --- wst_norm (r12 the function, its arguments untouched): the call on a normal frame (+8 0, +0 0, +4 1.0), the
#     frame state put back after. r0 / r12 / f0 / ctr used ------------------------------------------------------
wst_norm:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r30, 0x18(r1)
        stw r31, 0x1C(r1)
        mr r30, r12
        lis r12, %(fs_ha)d
        lwz r31, %(fs_lo)d(r12)
        lwz r0, 0(r31)
        stw r0, 8(r1)
        lwz r0, 4(r31)
        stw r0, 0xC(r1)
        lbz r0, 8(r31)
        stw r0, 0x10(r1)
        li r0, 0
        stw r0, 0(r31)
        stb r0, 8(r31)
        lis r12, wst_one@ha
        lfs f0, wst_one@l(r12)
        stfs f0, 4(r31)
        mtctr r30
        bctrl
        lwz r0, 8(r1)
        stw r0, 0(r31)
        lwz r0, 0xC(r1)
        stw r0, 4(r31)
        lwz r0, 0x10(r1)
        stb r0, 8(r31)
        lwz r30, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- wst_stage (r4 on; a leaf: r3, r12 used): the stage manager's +0xD0, skipped without a loaded stage and while
#     [[STAGE_FLAGS] + 0xB3] (as the Final Smashes' stop) --------------------------------------------------------
wst_stage:
        lis r3, %(stg_ha)d
        lwz r3, %(stg_lo)d(r3)
        cmpwi r3, 0
        beqlr
        lis r12, %(stgf_ha)d
        lwz r12, %(stgf_lo)d(r12)
        cmpwi r12, 0
        beq wstg_go
        lbz r0, 0xB3(r12)
        cmpwi r0, 0
        bnelr
wstg_go:
        lwz r0, 0(r3)
        cmpwi r0, 0
        beqlr
        stb r4, 0xD0(r3)
        blr

# --- wst_drop (a leaf: r0, r11, r12): the state zeroed, nothing else ---------------------------------------------
wst_drop:
        lis r12, wst_data@ha
        addi r12, r12, wst_data@l
        li r0, 0
        li r11, 6
wstd_loop:
        stw r0, 0(r12)
        addi r12, r12, 4
        addi r11, r11, -1
        cmpwi r11, 0
        bne wstd_loop
        blr

# --- wst_end: the listed instances let go, the stage on (unless Supamario's stop still runs), the state zeroed.
#     r0, r3, r4, r9 - r12 -------------------------------------------------------------------------------------
wst_end:
        mflr r9
        lis r12, wst_data@ha
        addi r12, r12, wst_data@l
        lwz r11, 0x14(r12)
        cmplwi r11, %(wmax)d
        ble wste_n
        li r11, %(wmax)d
wste_n: addi r10, r12, 0x18
        li r0, 0
wste_loop:
        cmpwi r11, 0
        beq wste_stage
        lwz r3, 0(r10)
        stb r0, 0x19E(r3)
        addi r10, r10, 4
        addi r11, r11, -1
        b wste_loop
wste_stage:
""" % D
    if s['ws_data'] is not None:
        out += """        lis r12, %d
        lwz r0, %d(r12)                 # Supamario's stop (ws_data + 0, its lease) holds the stage: his end lets it go
        cmpwi r0, 0
        bne wste_zero
""" % (ha(s['ws_data']), lo(s['ws_data']))
    out += """        li r4, 0
        bl wst_stage
wste_zero:
        bl wst_drop
        mtlr r9
        blr

# --- wst_begin (r3 the owner, 0 none; r4 Keep; a leaf but for nothing: r0, r3 - r12): every object instance
#     (key bit 0x8000) not paused, not kept out and not the owner's (when Keep isn't 0) paused and listed; the stage
#     held ----------------------------------------------------------------------------------------------------
wst_begin:
        mflr r9
        li r8, -1                       # the owner's key (-1: none)
        cmpwi r4, 0
        beq wstb_key
        cmpwi r3, 0
        beq wstb_key
        lwz r12, %(blk)d(r3)
        cmpwi r12, 0
        beq wstb_key
        lwz r12, %(effm)d(r12)
        cmpwi r12, 0
        beq wstb_key
        lwz r8, 0x10(r12)
        ori r8, r8, 0x8000
wstb_key:
        lis r7, wst_data@ha
        addi r7, r7, wst_data@l
        li r0, 0
        stw r0, 0x14(r7)
        lis r6, %(mask_hi)d
        ori r6, r6, %(mask_lo)d
        lis r12, %(inst_ha)d
        lwz r12, %(inst_lo)d(r12)
        li r10, 512                     # (a guard on the walk)
wstb_loop:
        cmpwi r12, 0
        beq wstb_stage
        addi r10, r10, -1
        cmpwi r10, 0
        blt wstb_stage
        lbz r0, 0x1A4(r12)
        cmpwi r0, 0
        bne wstb_next
        lbz r0, 0x19E(r12)
        cmpwi r0, 0
        bne wstb_next
        lwz r0, 8(r12)
        andi. r11, r0, 0x8000
        beq wstb_next                   # not an object's
        and r0, r0, r6
        cmpw r0, r8
        beq wstb_next                   # the owner's
        lwz r11, 0x14(r7)
        cmplwi r11, %(wmax)d
        bge wstb_next
        li r0, 1
        stb r0, 0x19E(r12)
        slwi r0, r11, 2
        add r5, r0, r7
        stw r12, 0x18(r5)
        addi r11, r11, 1
        stw r11, 0x14(r7)
wstb_next:
        lwz r12, 0x18(r12)
        b wstb_loop
wstb_stage:
        li r4, 1
        bl wst_stage
        mtlr r9
        blr

# --- World_Stop(Frames, Keep): (r3 accessor, r5 script state, r6 (+8 execute), r7 parameters) -------------------
h_wstop:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stmw r28, 0x10(r1)
        mr r31, r5
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq hw_step
        mr r30, r3                      # the accessor
        lwz r29, 0(r7)                  # Frames
        lwz r28, 4(r7)                  # Keep
        andi. r28, r28, 7
        lis r12, wst_dbg@ha
        lwz r11, wst_dbg@l(r12)
        addi r11, r11, 1
        stw r11, wst_dbg@l(r12)
        cmpwi r29, 0
        bgt hw_ask
        lis r12, wst_data@ha
        lwz r0, wst_data@l(r12)
        cmpwi r0, 0
        beq hw_step
        bl wst_end                      # Frames 0: a running stop ends now
        b hw_step
hw_ask:
        cmpwi r29, %(fmax)d
        ble hw_n
        li r29, %(fmax)d
hw_n:
        lis r12, wst_data@ha
        addi r12, r12, wst_data@l
        lwz r0, 0(r12)
        cmpwi r0, 0
        beq hw_new
        cmpw r0, r29                    # a stop runs: the longer (the owner and Keep stay the first ask's)
        bge hw_step
        stw r29, 0(r12)
        b hw_step
hw_new:
        bl hw_self                      # r3 the calling fighter (0: not a fighter), r4 its object id
        lis r12, wst_data@ha
        addi r12, r12, wst_data@l
        stw r29, 0(r12)
        stw r3, 4(r12)
        stw r4, 8(r12)
        stw r28, 0xC(r12)
        lis r11, %(bt_ha)d
        lwz r11, %(bt_lo)d(r11)
        stw r11, 0x10(r12)
        mr r4, r28
        bl wst_begin
hw_step:
        lwz r3, 8(r31)
        cmpwi r3, -1
        bne hw_ret
        lwz r11, 4(r31)
        addi r11, r11, 12
        stw r11, 4(r31)
        li r3, 2
hw_ret:
        lmw r28, 0x10(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# hw_self (r30 the accessor) -> r3 the live fighter table entry whose accessor (+0xC) it is (0: none), r4 its object
# id (0x50000000 none). A leaf: r0, r3, r4, r11, r12
hw_self:
        li r3, 0
        lis r4, %(noobj_hi)d
        lis r12, %(ft_ha)d
        lwz r12, %(ft_lo)d(r12)
        cmpwi r12, 0
        beqlr
        lwz r12, 0(r12)
        cmpwi r12, 0
        beqlr
        lwz r11, 8(r12)
        lwz r12, 0(r12)
        cmpwi r12, 0
        beqlr
        cmplwi r11, %(maxf)d
        ble hws_loop
        li r11, %(maxf)d
hws_loop:
        cmpwi r11, 0
        beqlr
        lbz r0, 0x1E(r12)
        cmplwi r0, 4
        blt hws_next
        lwz r0, 0xC(r12)
        cmplw r0, r30
        bne hws_next
        mr r3, r12
        lwz r4, 0(r12)
        blr
hws_next:
        addi r12, r12, %(entry)d
        addi r11, r11, -1
        b hws_loop

wst_one:
        .float 1.0
wst_rate:
        .float %(rate)r
wst_dbg:                                # World_Stop runs (diagnostics)
        .word 0
wst_data:
""" % dict(D, rate=STOP_RATE)
    return out


DATA_WORDS = 6 + WST_MAX


def build(orig):
    s = find(orig)
    hand = 0
    for _p in range(2):
        a = Asm(CAVE)
        a.asm(src(s, hand))
        hand = a.addr('h_wstop')
    words = a.words()
    end = a.addr('wst_data') + 4 * DATA_WORDS
    assert end <= LIMIT, 'cave too big: 0x%08X' % end
    for x in range(CAVE, LIMIT, 4):
        try:
            v = orig(x)
        except Exception:          # noqa: BLE001  (past the text: free)
            v = 0
        assert v == 0, 'cave word 0x%08X not free' % x
    out = {CAVE + 4 * i: w for i, w in enumerate(words)}
    for x in range(CAVE + 4 * len(words), end, 4):
        out[x] = 0
    out[s['lk_none']] = LT.branch(s['lk_none'], a.addr('wst_lookup'))
    out[s['s1']] = LT.branch(s['s1'], a.addr('wst_size1'))
    out[s['s2']] = LT.branch(s['s2'], a.addr('wst_size2'))
    out[s['f']] = LT.branch(s['f'], a.addr('wst_fetch'))
    for at, lab, t in ((FILL_AT, 'wst_fill', 'fill'), (STEP_AT, 'wst_step', None), (POST_AT, 'wst_post', None),
                       (WSTEP_AT, 'wst_wstep', 'wstep'), (WPOST_AT, 'wst_wpost', 'wpost')):
        if near(at, a.addr(lab)):
            out[at] = LT.branch(at, a.addr(lab))
        else:
            out[at] = LT.branch(at, TRAMPS[t])
            out[TRAMPS[t]] = LT.branch(TRAMPS[t], a.addr(lab))
    for k, back in (('s1b', s['s1_back']), ('s2b', s['s2_back']), ('fb', s['f_back'])):
        out[TRAMPS[k]] = LT.branch(TRAMPS[k], back)
    out[s['clear_at']] = LT.branch(s['clear_at'], a.addr('wst_clear'))
    return out, a.labels, s


def present(w):
    try:
        return w(CAVE) == MAGIC
    except Exception:              # noqa: BLE001
        return False


def labels(path):
    """World_Stop's entry in tools/Sm4shCommand/param_labels.json (apply_param_labels.py then puts it in Events.cfg and
    tools/acmd_info.json; its group, help and examples come from acmd_ext_help.py)"""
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
        d['%08X' % LT.crc(name)] = e
    json.dump(dict(sorted(d.items())), open(path, 'w'), indent=1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', help='the executable to patch (exe_chain.py\'s, through yuya_motions)')
    p.add_argument('--labels', help='update this param_labels.json with World_Stop')
    args = p.parse_args()
    if args.labels:
        labels(args.labels)
        return
    import kind_expand as K
    img = K.Image(args.rpx)
    assert not present(img.w), 'world_stop is already in this executable'
    words, lab, s = build(img.w)
    print(' '.join('0x%08X=0x%08X' % kv for kv in sorted(words.items())))
    sys.stderr.write('world_stop: %d words, World_Stop index %d (0x%08X), h_wstop 0x%08X, wst_data 0x%08X, '
                     'ws_data %s, clear link 0x%08X\n' % (len(words), WS_INDEX, CMD_CRC, lab['h_wstop'],
                                                          lab['wst_data'], s['ws_data'] and '0x%08X' % s['ws_data'],
                                                          s['clear_at']))


if __name__ == '__main__':
    main()
