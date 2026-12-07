#!/usr/bin/env python3
"""Status_Set / Hitstun_Set that stick on the hit, and Effect_Loop (exe_v46z_ui12, gkb23, gkb23_cem16, gkb23_cem18):
prints rpx_patch.py arguments for any executable of the release chain built on exe_v46z_ui11 (its _diag, Greninja's
gkbN, Cementoss's _cemN with Mewtwo's cave laid over); asserts every word it replaces.

  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/status_trail_cave.py --rpx IN.rpx)
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/status_trail_cave.py --v2 --rpx IN.rpx)   (v2 in place)
  python3 tools/status_trail_cave.py --labels tools/Sm4shCommand/param_labels.json     (Sm4shCommand's entries)

A fresh build (--rpx on a ui11-chain executable) lays v1 and v2; --v2 lays v2 over an executable that has v1 already
(ui12, gkb23, gkb23_cem16 / 18, the Giga Mac chain: tools/gigamac_exe_build.py).

User: "Can you make it so that Status_Set and Hitstun_Set aren't overwritten and add a new command that allows sword
trails/glows to be looped?"

1. Status_Set / Hitstun_Set hold (docs/acmd-extra-commands.md "Status_Set / Hitstun_Set on the opponent a hit lands
on"). Both write the target at once (StatusModule(3, kind) / WorkModule int 0x1000003E), as before. But a hit lands
in the collision phase after every script of the frame, and the victim takes the hit's own damage status on its next
status update (the fighter step's queued status change, before its script), whose MSC sets its hitstun
(set_int(0x1000003E, (int)DamageModuleF(1))): so a Status_Set / Hitstun_Set issued from the hit frame's script (or the
one after, once the hit is known) was overwritten, and the docs said to wait out the hitlag. Now each request is also
held for the target, stamped with the battle frame:
  - the frame counter: tsu_frame's call of the frame state fill (0x04BD4A0C, tools/ts_tick_cave.py: once a battle
    object world step, 0x02BF2544's first phase) -> sh_tick: counter + 1, then the fill;
  - the requests: position_vars_cave.py's ext_status_set (after the value is read: `mr r22, r3`) and ext_hitstun_set
    (`mr r5, r3`), which every route reaches (the commands, Target 2 / 12, the MSC / ACMD variables), record
    {accessor, its StatusModule [+0x20], its WorkModule [+0x28], kind / frames, frame} before writing (so the write
    itself can't be held back by an older request). One entry per target: several requests in a frame, the last wins.
    A request on this object itself (Target 0, or a slot that is this fighter) isn't held (its own move: as before);
  - the status: the fighter StatusModule's change (vt +0x16C, 0x02E88B28, at `mr r28, r4`): a change of a held
    target, while the hold is on (the frame of the request and the 2 after it), into a status the game gives a hit
    (SH_HIT: guard damage, the damage / fly / roll statuses, capture / down damage, shield break, sleep, stun, trip,
    bury, freeze, plunge, Ryu's focus crumples) and not into the requested kind is made the requested kind instead
    (at most SH_MAXSUB times a request), and a pending request (+0x54) for that same kind is dropped (one entry,
    not two). So the hit's damage status, wherever it comes in the window (before, on or after the request), becomes
    the requested status: it runs its own status code from the hit on; no damage status runs, so no damage hitstun;
  - the hitstun: seti_hook (position_vars_cave.py, every WorkModule class's set_int): a set_int(0x1000003E) on a held
    target's WorkModule in the window writes the held frames instead, and skips the LASTHIT_HITSTUN_MUL multiplier
    (Hitstun_Set's frames win over the hit's computed hitstun and over the move's multiplier). The countdown isn't a
    set_int (MSC never writes it but at the hit / its rescales), so the hitstun runs down from the held frames.
  Outside the window (and for a target that isn't hit), nothing changes: the write stands as before.

2. Effect_Loop(ID, Mode, FadeTime) (index EL_INDEX, 4 words; docs/acmd-extra-commands.md "Effect_Loop"): loops a
thread (Thread_Start's ID, this object's) as an effect loop:
  - Mode 1 re-arm: when its block ends (its Script_End) it starts again the next frame, from its first command, so a
    sword trail / glow in the block is put up again each time (a WAIT at its end sets the period). It ends when this
    object's effects end with its move (EffectModule vt +0x33C, 0x02C3163C: the game's own "end of the action", where
    effects and trails made with Terminate = 1 are ended: a status change, unless into one that keeps effects), at
    Effect_Loop(ID, 0), Thread_Stop(ID), or the object's set-up (KO);
  - Mode 2 re-arm + hold the trail: as 1, and a trail its block starts (Sword_Glow, Sword_Glow2, Sword_Trace, the
    AFTER_IMAGE forms: EffectModule vt +0xEC / +0xF4, 0x02C2BE54 / 0x02C2BF78) is held: while it's up, this object's
    trail commands (the block's next runs, its scripts') start no other one (no restart, no seam), and a
    Terminate_Sword_Glow (EffectModule vt +0x10C, 0x02C2C0A4, r4 0) is ignored; the action's end (vt +0x10C with
    0x4000, from vt +0x33C) still ends it;
  - Mode 0 stop: the loop(s) end now (their threads too; -1: every loop of this object), and a trail one held fades
    over FadeTime frames (-1: left on, for a later Terminate_Sword_Glow or the move's end).
  The thread runner (acmd_ext_cave.py thread_run) is hooked at three words: tr_run (the loop's side entry becomes
  el_cur while its block runs; a loop whose effects ended goes to tr_end), after the interpreter call (el_cur = 0),
  tr_end (a loop that ended its block is reset and restarted at its block instead of freed). A looping thread carries
  bit 0x40000000 in its flags word (+0xC; Thread_Start takes only bit 1 from its Flags), and a side entry per thread
  slot (EL_TAB: accessor, block start, mode, EffectModule, trail up, effects ended, slot, ID) valid while the slot is
  still that object's, at that block, with the bit (a plain Thread_Start in the slot clears it).

3. v2 (user: "make the exe change so there's no delay"; then "Do you think you could add a setting to Status Set with
the hold?"; docs/acmd-extra-commands.md "Status_Set into a damage reaction is no longer held", "Status_Set_Hold"):
  - a Status_Set into a damage reaction (SH_DMG: 0x45 / 0x46 / 0x47 / 0x48 / 0x13A, the statuses that take a hit's
    knockback) isn't held: written at once, a hit's own status in the window stands (the pre-ui12 behaviour for those
    kinds). A user's Dedede move frees a frozen fighter with Status_Set 0x46 and launches it with a 12% hit the same
    frame: with the v1 hold, the launch's DamageFly became the held 0x46. Every other kind is held as in v1;
  - Status_Set_Hold(Target, Status, Hold, Frames) (index SH_INDEX, 5 words): Status_Set's own handler with the hold
    chosen for its one request: Hold 0 auto (the rule above), 1 always (v1), 2 never; Frames the window (0: 2);
  - in place over v1 (find_v1 / build_v2): new code past v1's tables (sh_rst2, sh_rhs2, sh_chg2, sh_entry2: v1's
    with the mode and a per-request window in the entry's byte +0x1F), the three hooks re-pointed, and the bne in each
    of v1's command-table fallbacks re-pointed to Status_Set_Hold's test first. Hitstun_Set's hold is unchanged.

Hooks (each word asserted):
  TICK_AT   0x04BD4A0C  bl 0x02BFB97C (tsu_frame)         -> bl sh_tick
  ST_AT     ext_status_set + 4 (mr r22, r3)                -> sh_rst
  HS_AT     ext_hitstun_set + 4 (mr r5, r3)                -> sh_rhs
  CHG_AT    0x02E88B38 mr r28, r4                          -> sh_chg
  SETI_AT   seti_hook + 0xC (bne seti_other)               -> sh_seti
  RUN_AT / INT_AT / END_AT  thread_run's tr_run, its word after the interpreter call, tr_end
  EM_TRAIL / EM_TRAIL2 0x02C2BE54 / 0x02C2BF78 (stwu)      -> el_trail / el_trail2
  EM_TERM   0x02C2C0A4 lis r12, 0x100                     -> el_term
  EM_END    0x02C3163C mflr r0                             -> el_actend
  LOOKUP / SIZE1 / SIZE2 / FETCH: as tools/line_test_cave.py (chained in front of the earlier caves' fallbacks).
Space: tools/exe_layout.py region 'status_trail' (0x04C11000-0x04C13000, after Mewtwo's: the text grows to it).
Test: tools/status_trail_test.py (unicorn, the executable's own code: the old executables fail, the new pass).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('status_trail')
TICK_AT, FILL = 0x04BD4A0C, 0x02BFB97C
CHG_AT, CHG_WORD = 0x02E88B38, 0x7C9C2378               # mr r28, r4 (the status change, r3 StatusModule, r4 kind)
SETI_WORD = 0x40820010                                  # bne seti_other (seti_hook + 0xC)
EM_TRAIL, EM_TRAIL_WORD = 0x02C2BE54, 0x9421FF70        # EffectModule vt +0xEC: stwu r1, -0x90(r1)
EM_TRAIL2, EM_TRAIL2_WORD = 0x02C2BF78, 0x9421FF78      # vt +0xF4: stwu r1, -0x88(r1)
EM_TERM, EM_TERM_WORD = 0x02C2C0A4, 0x3D800100          # vt +0x10C: lis r12, 0x100
EM_END, EM_END_WORD = 0x02C3163C, 0x7C0802A6            # vt +0x33C: mflr r0
EM_VTABLES = (0x10105FE8, 0x101228F8, 0x101542B4)       # the EffectModule classes' vtables (+0xEC / +0xF4 / +0x10C / +0x33C)
STATE_RESET = 0x02BEE9B8
RUN_WORD, INT_WORD, END_WORD = 0x807D0004, 0x801D0014, 0x387D0010   # lwz r3, 4(r29) / lwz r0, 0x14(r29) / addi r3, r29, 0x10
SH_N = 16                       # held requests (one per target)
SH_WINDOW = 2                   # held for the request's frame and the next SH_WINDOW
SH_MAXSUB = 4                   # substitutions a status request can make (a loop guard)
SH_HIT = (0x1E, 0x41, 0x45, 0x46, 0x47, 0x48, 0x57, 0x59, 0x5F, 0x61, 0x63, 0x84, 0xC2, 0xC5, 0xDB, 0x139, 0x13A)
# v2: the damage-reaction statuses (the ones that take a hit's knockback): a Status_Set into one isn't held by default.
# The common status table (every fighter's MSC, e.g. fighters/kirby/kirby.c sv_set_mem(1, 0, kind, pre)): their pre
# scripts' init settings StatusModule(5, situation, kinetic, ...) take the damage kinetic types (Kinetic_Types.csv:
# 0x20 DAMAGE_GROUND for 0x45, 0x21 DAMAGE_AIR for 0x46, 0x22 DAMAGE_FLY for 0x47 / 0x48) with the same 0x80 flag;
# 0x13A (Ryu's down special in the air) is DamageFly under another number (all seven of its status functions are
# 0x47's). Not: 0x59 (DAMAGE_AIR_S_BREAK, shield break), 0x84 SlipDown (DAMAGE_GROUND but a trip, no 0x80), 0x1E /
# 0x41 / 0x57 / 0x5F / 0x61 / 0x63 / 0xC2 / 0xC5 / 0xDB / 0x139 (guard / capture / down damage, sleep, stun, bury,
# freeze, plunge, Ryu's ground crumple: their own kinetic types). Smash 4 has no separate meteor status.
SH_DMG = (0x45, 0x46, 0x47, 0x48, 0x13A)
SH_INDEX = 2701                 # Status_Set_Hold (Effect_Loop 2700)
SH_NAME = 'Status_Set_Hold'
SH_CRC = LT.crc(SH_NAME)
SH_PARAMS = [
    ('Target', 0, 'Who (as Status_Set): 0 this object, 1 the nearest opponent, 2 the last fighter hit, 3-10 player '
                  'slots 1-8, 11 the last attacker, 12 the fighter this attack hit.'),
    ('Status', 0, 'The status kind (as Status_Set: reference/msc-note-sheet/Actions_Fighters.csv).'),
    ('Hold', 0, 'Whether the request is held against the hit\'s own status (the frame of the request and the next '
                'Frames): 0 auto (as Status_Set: held unless Status is a damage reaction, 0x45 / 0x46 / 0x47 / 0x48 '
                '/ 0x13A), 1 always held (any kind, the damage reactions too: a hurt / tumble forced from a weak hit), '
                '2 never held (written at once: a hit in the window gives its own status).'),
    ('Frames', 0, 'How long the hold lasts: the request\'s frame and this many after it (1-255); 0 = the default, '
                  '2. Not used with Hold 2 (or Hold 0 on a damage reaction).')]
LOOP_BIT = 0x40000000
EL_INDEX = 2700                 # (acmd_ext 584 + k, Line_Test 1096, Var_Reset_Set 2000, Hitbox_Hold 2100, Effect_Camera 2200,
                                #  Screen_Invert 2300, Outline_Set 2400, Mesh_Visibility 2500, Outline_Shell 2600)
CMD_NAME = 'Effect_Loop'
CMD_CRC = LT.crc(CMD_NAME)

NEW_CMDS = [
    (CMD_NAME, 'h_eloop', [
        ('ID', 0, 'The thread to loop: this object\'s Thread_Start ID (issue it after the Thread_Start, the same frame '
                  'or later). -1: every thread of this object (Mode 1 / 2), every loop of it (Mode 0).'),
        ('Mode', 0, '1: re-arm: when the thread\'s block ends it starts again (the next frame), until the move\'s '
                    'effects end (a status change), Mode 0 or Thread_Stop. 2: re-arm and hold the trail: as 1, and a '
                    'trail its block starts runs on unbroken: while it is up, Terminate_Sword_Glow is ignored and '
                    'trail commands (the block\'s next runs, this object\'s scripts) start no other one. 0: stop: the '
                    'loop and its thread end now; a trail it held fades over FadeTime.'),
        ('FadeTime', 0, 'Mode 0: frames the held trail fades over (as Terminate_Sword_Glow\'s); -1 leaves it on (a '
                        'later Terminate_Sword_Glow or the move\'s end takes it). Modes 1 / 2: not used (0).')],
     'Makes a thread an effect loop: its block (sword trails, glows: Sword_Glow, EFFECT_FOLLOW, ...) runs again each '
     'time it ends, until the move\'s effects end, Effect_Loop(ID, 0) or Thread_Stop; Mode 2 also holds the trail its '
     'block starts unbroken. New command: needs the patched cross_f.rpx (tools/status_trail_cave.py, exe_v46z_ui12).'),
    (SH_NAME, 'h_sthold', SH_PARAMS,
     'Status_Set with a choice of hold: whether the requested status is held against the status the target\'s hit '
     'gives it (auto / always / never) and for how many frames. New command: needs the patched cross_f.rpx '
     '(tools/status_trail_cave.py v2, StatusSet_damage_fix and later).'),
]


def _pv():
    import position_vars_cave as P
    return P.assemble()[0].labels


def _acmd():
    import acmd_ext_cave as C
    a, _w, _h = C.build()
    out = {}
    for p in [a] + [getattr(a, 'part%d' % i) for i in range(2, 10) if hasattr(a, 'part%d' % i)]:
        try:
            out.update(p.labels)
        except Exception:      # noqa: BLE001
            pass
    return out, C


def find(orig):
    s = LT.find(orig)
    for k in ('lk_none', 's1', 's2', 'f'):
        if s[k + '_word'] >> 26 == 18:
            assert not CAVE <= LT.bdecode(s[k], s[k + '_word']) < LIMIT, 'already patched (%s)' % k
    pv = _pv()
    s['st_at'], s['hs_at'] = pv['ext_status_set'] + 4, pv['ext_hitstun_set'] + 4
    s['value_int'], s['set_hitstun'] = pv['ext_value_int'], pv['ext_set_hitstun']
    s['seti_at'] = pv['seti_hook'] + 0xC
    s['seti_other'], s['seti_cmp'] = pv['seti_hook'] + 0x1C, pv['seti_hook'] + 0x10
    want = {
        TICK_AT: LT.branch(TICK_AT, FILL) | 1,
        s['st_at'] - 4: LT.branch(s['st_at'] - 4, s['value_int']) | 1, s['st_at']: 0x7C761B78,
        s['hs_at'] - 4: LT.branch(s['hs_at'] - 4, s['value_int']) | 1, s['hs_at']: 0x7C651B78,
        s['hs_at'] + 4: LT.branch(s['hs_at'] + 4, s['set_hitstun']) | 1,
        CHG_AT: CHG_WORD, s['seti_at']: SETI_WORD, s['seti_at'] - 4: 0x7C056040,       # cmplw r5, r12
        s['seti_other']: 0x54AB473E,
        EM_TRAIL: EM_TRAIL_WORD, EM_TRAIL2: EM_TRAIL2_WORD, EM_TERM: EM_TERM_WORD, EM_END: EM_END_WORD,
    }
    al, C = _acmd()
    s['threads'], s['thread_n'], s['thread_size'] = C.THREADS, C.THREAD_N, C.THREAD_SIZE
    s['tr_run'], s['tr_end'], s['tr_next'] = al['tr_run'], al['tr_end'], al['tr_next']
    s['int_at'] = al['tr_run'] + 0x20
    s['thread_drop'] = al['thread_drop']
    want.update({s['tr_run']: RUN_WORD, s['int_at']: INT_WORD, s['int_at'] - 4: LT.branch(s['int_at'] - 4, C.INTERP) | 1,
                 s['tr_end']: END_WORD, s['tr_next']: 0x3BBD0048})                           # addi r29, r29, 0x48
    for at, w in sorted(want.items()):
        assert orig(at) == w, '0x%08X: 0x%08X, not 0x%08X (not an executable of the ui11 chain, or already patched)' % (
            at, orig(at), w)
    for vt in EM_VTABLES:
        for off, fn in ((0xEC, EM_TRAIL), (0xF4, EM_TRAIL2), (0x10C, EM_TERM), (0x33C, EM_END)):
            assert orig(vt + off) == fn, 'EffectModule vtable 0x%08X + 0x%X: 0x%08X' % (vt, off, orig(vt + off))
    for x in range(CAVE, LIMIT, 4):
        try:
            w = orig(x)
        except KeyError:            # past the text: grown (zero)
            continue
        assert w == 0, 'cave word 0x%08X not free (0x%08X)' % (x, w)
    return s


def em_scan(found, tag):
    """r3 = an EffectModule: branch to `found` with r11 = a valid Mode 2 loop entry of it whose trail is up; falls
    through otherwise. r0 r11 r12 only (EffectModule entries: every other register is an argument)"""
    return """
        lis r11, el_tab@ha
        addi r11, r11, el_tab@l
%(t)s_loop:
        lwz r0, 0xC(r11)                # its EffectModule
        cmplw r0, r3
        bne %(t)s_next
        lwz r0, 0x10(r11)               # trail up
        cmpwi r0, 0
        beq %(t)s_next
        lwz r0, 8(r11)                  # Mode 2
        cmpwi r0, 2
        bne %(t)s_next
        lwz r12, 0x18(r11)              # its thread slot: still this loop?
        lwz r0, 0xC(r12)
        rlwinm. r0, r0, 0, 1, 1
        beq %(t)s_next
        lwz r0, 0(r12)
        lwz r12, 0(r11)
        cmplw r0, r12
        bne %(t)s_next
        lwz r12, 0x18(r11)
        lwz r0, 0x10(r12)
        lwz r12, 4(r11)
        cmplw r0, r12
        beq %(f)s
%(t)s_next:
        addi r11, r11, 0x20
        lis r12, el_tab_end@ha
        addi r12, r12, el_tab_end@l
        cmplw r11, r12
        blt %(t)s_loop
""" % dict(t=tag, f=found)


def sh_scan(tag, field, flag, found):
    """r3 = a StatusModule (field 4) / WorkModule (8): branch to `found` with r11 = its held entry (flag byte set, still in
    the window); falls through otherwise. r9 r10 r11 r12 (not r0)"""
    return """
        lis r11, sh_tab@ha
        addi r11, r11, sh_tab@l
        li r10, %(n)d
        lis r9, sh_fcount@ha
        lwz r9, sh_fcount@l(r9)
%(t)s_loop:
        lwz r12, %(field)d(r11)
        cmplw r12, r3
        bne %(t)s_next
        lbz r12, %(flag)d(r11)
        cmpwi r12, 0
        beq %(t)s_next
        lwz r12, %(stamp)d(r11)
        subf r12, r12, r9
        cmplwi r12, %(w)d
        ble %(f)s
%(t)s_next:
        addi r11, r11, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne %(t)s_loop
""" % dict(t=tag, field=field, flag=flag, f=found, n=SH_N, w=SH_WINDOW, stamp=0x10 if flag == 0x1C else 0x18)


def src(s, hand):
    D = dict(base=EL_INDEX, crc_h=CMD_CRC >> 16, crc_l=CMD_CRC & 0xFFFF, s1b=s['s1_back'], s2b=s['s2_back'],
             fb=s['f_back'], hand_h=hand >> 16, hand_l=hand & 0xFFFF, fill_h=FILL >> 16, fill_l=FILL & 0xFFFF,
             st_back=s['st_at'] + 4, hs_back=s['hs_at'] + 4, chg_back=CHG_AT + 4, seti_other=s['seti_other'],
             seti_cmp=s['seti_cmp'], maxsub=SH_MAXSUB, n=SH_N, threads_h=s['threads'] >> 16,
             threads_l=s['threads'] & 0xFFFF, tsize=s['thread_size'], tn=s['thread_n'], tr_run=s['tr_run'],
             tr_end=s['tr_end'], tr_next=s['tr_next'], tr_run4=s['tr_run'] + 4, tr_end4=s['tr_end'] + 4, int_back=s['int_at'] + 4, reset_h=STATE_RESET >> 16,
             reset_l=STATE_RESET & 0xFFFF, drop=s['thread_drop'], trail_back=EM_TRAIL + 4, trail2_back=EM_TRAIL2 + 4,
             term_back=EM_TERM + 4, end_back=EM_END + 4, loop_h=LOOP_BIT >> 16)
    out = """
# --- the command tables' fallbacks --------------------------------------------------------------------------------
el_lookup:                              # r3 = a CRC no table before has
        lis r12, %(crc_h)d
        ori r12, r12, %(crc_l)d
        cmplw r3, r12
        bne ell_none
        li r3, %(base)d
        blr
""" % D + LT.replay(s['lk_none'], s['lk_none_word'], s['lk_none'] + 4, 'ell_none') + """
el_size1:                               # r3 index -> r0 its size
        cmplwi r3, %(base)d
        bne els1_orig
        li r0, 4
""" % D + far(s['s1_back'], 'r12') + replay(s['s1'], s['s1_word'], s['s1_back'], 'els1_orig', 'r12') + """
el_size2:                               # r3 index -> r12 its size
        cmplwi r3, %(base)d
        bne els2_orig
        li r12, 4
""" % D + far(s['s2_back'], 'r0') + replay(s['s2'], s['s2_word'], s['s2_back'], 'els2_orig', 'r0') + """
el_fetch:                               # r7 index -> r0 its handler (r6 free)
        cmplwi r7, %(base)d
        bne elf_orig
        lis r6, %(hand_h)d
        ori r0, r6, %(hand_l)d
""" % D + far(s['f_back'], 'r6') + ("""
elf_orig:
        b 0x%08X
""" % LT.bdecode(s['f'], s['f_word']) if s['f_word'] >> 26 == 18 else """
elf_orig:
        slwi r6, r7, 2
        lwzx r0, r6, r29
""" + far(s['f_back'], 'r6'))
    out += """
# === 1. Status_Set / Hitstun_Set hold ==============================================================================
# --- sh_tick: bl from tsu_frame (once a battle object world step), instead of its bl of the frame state fill
sh_tick:
        lis r11, sh_fcount@ha
        lwz r12, sh_fcount@l(r11)
        addi r12, r12, 1
        stw r12, sh_fcount@l(r11)
        lis r12, %(fill_h)d
        ori r12, r12, %(fill_l)d
        mtctr r12
        bctr                            # the fill (r3 kept), back to tsu_frame

# --- sh_entry(r4 accessor) -> r12 its entry (a new one: free, else expired, else round robin); r0 r5-r11
sh_entry:
        lis r11, sh_tab@ha
        addi r11, r11, sh_tab@l
        mr r12, r11
        li r10, %(n)d
she_find:
        lwz r0, 0(r12)
        cmplw r0, r4
        beq she_have
        addi r12, r12, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne she_find
        lis r9, sh_fcount@ha
        lwz r9, sh_fcount@l(r9)
        mr r12, r11
        li r10, %(n)d
she_free:
        lwz r0, 0(r12)
        cmpwi r0, 0
        beq she_take
        lbz r0, 0x1C(r12)
        cmpwi r0, 0
        beq she_st_done
        lwz r0, 0x10(r12)
        subf r0, r0, r9
        cmplwi r0, %(w)d
        ble she_next
she_st_done:
        lbz r0, 0x1D(r12)
        cmpwi r0, 0
        beq she_take
        lwz r0, 0x18(r12)
        subf r0, r0, r9
        cmplwi r0, %(w)d
        bgt she_take
she_next:
        addi r12, r12, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne she_free
        lis r10, sh_rr@ha
        lwz r0, sh_rr@l(r10)
        clrlwi r8, r0, 28
        addi r0, r0, 1
        stw r0, sh_rr@l(r10)
        slwi r8, r8, 5
        add r12, r11, r8
she_take:
        li r0, 0
        stw r0, 0x1C(r12)               # nothing held yet
        stw r4, 0(r12)
she_have:
        lwz r0, 0x20(r4)                # its StatusModule
        stw r0, 4(r12)
        lwz r0, 0x28(r4)                # its WorkModule
        stw r0, 8(r12)
        blr

# --- sh_rst: ext_status_set, the kind read (r3), r24 the target's accessor, r27 this fighter's (0: not a fighter)
sh_rst:
        cmplw r24, r27
        beq shr_out                     # this object itself: not held
        mr r4, r24
        bl sh_entry
        stw r3, 0xC(r12)
        lis r11, sh_fcount@ha
        lwz r0, sh_fcount@l(r11)
        stw r0, 0x10(r12)
        li r0, 1
        stb r0, 0x1C(r12)
        li r0, 0
        stb r0, 0x1E(r12)               # no substitution yet
shr_out:
        mr r22, r3
        b 0x%(st_back)08X

# --- sh_rhs: ext_hitstun_set, the frames read (r3)
sh_rhs:
        cmplw r24, r27
        beq shh_out
        mr r4, r24
        bl sh_entry
        stw r3, 0x14(r12)
        lis r11, sh_fcount@ha
        lwz r0, sh_fcount@l(r11)
        stw r0, 0x18(r12)
        li r0, 1
        stb r0, 0x1D(r12)
shh_out:
        mr r5, r3
        b 0x%(hs_back)08X

# --- sh_chg: the status change (r3 StatusModule, r4 the new kind; r0 = its LR, kept); r5-r12 free
sh_chg:""" % dict(D, w=SH_WINDOW) + sh_scan('shc', 4, 0x1C, 'shc_have') + """
        b shc_out
shc_have:
        lwz r12, 0xC(r11)               # the requested kind
        cmpw r12, r4
        beq shc_out
        lis r8, sh_hit@ha
        addi r8, r8, sh_hit@l
shc_hl:
        lhz r7, 0(r8)
        cmpwi r7, 0
        beq shc_out                     # not a hit's status: as asked
        cmpw r7, r4
        beq shc_sub
        addi r8, r8, 2
        b shc_hl
shc_sub:
        lbz r7, 0x1E(r11)
        cmplwi r7, %(maxsub)d
        bge shc_out
        addi r7, r7, 1
        stb r7, 0x1E(r11)
        lwz r7, 0x54(r3)                # that kind pending too: dropped (entered once)
        cmpw r7, r12
        bne shc_set
        li r7, -1
        stw r7, 0x54(r3)
shc_set:
        mr r4, r12
shc_out:
        mr r28, r4
        b 0x%(chg_back)08X

# --- sh_seti: seti_hook after cmplw r5, 0x1000003E (r3 WorkModule, r4 value); r0 r6-r12 free
sh_seti:
        beq shs_hs
        b 0x%(seti_other)08X
shs_hs:""" % D + sh_scan('shs', 8, 0x1D, 'shs_have') + """
        b 0x%(seti_cmp)08X              # not held: seti_hook as before (the multiplier)
shs_have:
        lwz r4, 0x14(r11)               # the held frames, no multiplier
        b 0x%(seti_other)08X

# === 2. Effect_Loop ================================================================================================
# --- el_side(r3 thread slot) -> r12 its loop entry, 0 when the slot isn't a loop (any more); r0 r11
el_side:
        lis r11, %(threads_h)d
        ori r11, r11, %(threads_l)d
        subf r12, r11, r3
        li r0, %(tsize)d
        divwu r12, r12, r0
        cmplwi r12, %(tn)d
        bge els_none
        slwi r12, r12, 5
        lis r11, el_tab@ha
        addi r11, r11, el_tab@l
        add r12, r12, r11
        lwz r0, 0(r12)
        cmpwi r0, 0
        beq els_none
        lwz r11, 0(r3)
        cmplw r0, r11
        bne els_none
        lwz r0, 4(r12)
        lwz r11, 0x10(r3)
        cmplw r0, r11
        bne els_none
        lwz r0, 0xC(r3)
        rlwinm. r0, r0, 0, 1, 1
        beq els_none
        blr
els_none:
        li r12, 0
        blr

# --- el_run: thread_run's tr_run (r29 the slot, r31 the accessor; r0 r3-r12 free)
el_run:
        mr r3, r29
        bl el_side
        lis r11, el_cur@ha
        stw r12, el_cur@l(r11)          # the loop whose block runs now (0: a plain thread)
        cmpwi r12, 0
        beq elr_go
        lwz r0, 0x14(r12)
        cmpwi r0, 0
        beq elr_go
        li r0, 0                        # its effects ended (the move's end): it ends
        stw r0, el_cur@l(r11)
        b 0x%(tr_end)08X
elr_go:
        lwz r3, 4(r29)
        b 0x%(tr_run4)08X

# --- el_int: after the interpreter call (r3 its result, kept)
el_int:
        lis r11, el_cur@ha
        li r0, 0
        stw r0, el_cur@l(r11)
        lwz r0, 0x14(r29)
        b 0x%(int_back)08X

# --- el_end: tr_end (r29 the slot that ends; r27 free: thread_run saves it and doesn't use it)
el_end:
        mr r3, r29
        bl el_side
        cmpwi r12, 0
        beq ele_free
        lwz r0, 0x14(r12)               # effects ended
        cmpwi r0, 0
        bne ele_drop
        lwz r0, 0xC(r29)                # stopped (Thread_Stop / Effect_Loop 0 from inside it)
        rlwinm. r0, r0, 0, 0, 0
        bne ele_drop
        mr r27, r12                     # its block ended: start it again (next frame)
        addi r3, r29, 0x10
        lis r12, %(reset_h)d
        ori r12, r12, %(reset_l)d
        mtctr r12
        bctrl
        li r0, 0
        li r11, 0x34
        addi r12, r29, 0x10
ele_zero:
        stwx r0, r12, r11
        addi r11, r11, -4
        cmpwi r11, 0
        bge ele_zero
        li r0, -1
        stw r0, 0x18(r29)               # state +8: running
        lwz r0, 4(r27)
        stw r0, 0x10(r29)               # state +0 / +4: the block's first command
        stw r0, 0x14(r29)
        b 0x%(tr_next)08X
ele_drop:
        li r0, 0
        stw r0, 0(r12)
        stw r0, 0x10(r12)
ele_free:
        addi r3, r29, 0x10
        b 0x%(tr_end4)08X

# --- el_trail / el_trail2: EffectModule vt +0xEC / +0xF4 (a trail; r3 EffectModule, r0 r11 r12 free)
""" % D
    for tag, back, first in (('el_trail', D['trail_back'], EM_TRAIL_WORD), ('el_trail2', D['trail2_back'], EM_TRAIL2_WORD)):
        out += "%s:" % tag + em_scan(tag + '_held', tag + 's') + """
        lis r11, el_cur@ha
        lwz r11, el_cur@l(r11)
        cmpwi r11, 0
        beq %(t)s_orig
        lwz r0, 0xC(r11)                # a Mode 2 loop of this object running its block: its trail
        cmplw r0, r3
        bne %(t)s_orig
        lwz r0, 8(r11)
        cmpwi r0, 2
        bne %(t)s_orig
        li r0, 1
        stw r0, 0x10(r11)
%(t)s_orig:
        .word 0x%(first)08X
        b 0x%(back)08X
%(t)s_held:                             # a held trail is up: no other one
        li r3, 0
        blr
""" % dict(t=tag, back=back, first=first)
    out += """
# --- el_term: EffectModule vt +0x10C (end trails: r3 EffectModule, r4 0 a script's Terminate_Sword_Glow / 0x4000 the
#     action's end, r5 frames); r0 r6-r12 free
el_term:
        cmpwi r4, 0
        bne elt_orig""" + em_scan('elt_held', 'elts') + """
        lis r11, el_tab@ha              # not held: this object's trails end, so no loop of it holds one any more
        addi r11, r11, el_tab@l
        li r10, %(tn)d
        li r9, 0
eltc_loop:
        lwz r0, 0xC(r11)
        cmplw r0, r3
        bne eltc_next
        stw r9, 0x10(r11)
eltc_next:
        addi r11, r11, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne eltc_loop
elt_orig:
        lis r12, 0x100
        b 0x%(term_back)08X
elt_held:
        blr                             # a held trail: the script's terminate is ignored

# --- el_actend: EffectModule vt +0x33C (the action's effects end; r3 EffectModule, r0 r4-r12 free)
el_actend:
        lbz r0, 0xA2(r3)                # the game ends this action's effects (as vt +0x33C itself checks)?
        cmpwi r0, 0
        beq ela_out
        lis r11, el_tab@ha
        addi r11, r11, el_tab@l
        li r10, %(tn)d
        li r9, 1
        li r8, 0
ela_loop:
        lwz r0, 0xC(r11)
        cmplw r0, r3
        bne ela_next
        stw r9, 0x14(r11)               # its loops end (at their next run)
        stw r8, 0x10(r11)               # and hold nothing (the trails end now)
ela_next:
        addi r11, r11, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne ela_loop
ela_out:
        mflr r0
        b 0x%(end_back)08X

# --- Effect_Loop(ID, Mode, FadeTime): r3 accessor, r4 table, r5 state, r6 ctx, r7 params
h_eloop:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r24, 0x10(r1)
        mr r31, r3
        mr r30, r5
        mr r29, r7
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq el_step""" % D + LT_chk('r31', 'el_step') + """
        lwz r28, 0(r29)                 # ID
        lwz r27, 4(r29)                 # Mode
        cmpwi r27, 0
        beq el_stop
        lis r26, %(threads_h)d
        ori r26, r26, %(threads_l)d
        li r25, %(tn)d
elm_loop:
        lwz r0, 0(r26)
        cmplw r0, r31
        bne elm_next
        cmpwi r28, -1
        beq elm_hit
        lwz r0, 8(r26)
        cmpw r0, r28
        bne elm_next
elm_hit:
        mr r3, r26
        bl el_side_any
        lwz r0, 0(r12)                  # the same loop again (its block restarted): keeps its trail
        cmplw r0, r31
        bne elm_new
        lwz r0, 4(r12)
        lwz r11, 0x10(r26)
        cmplw r0, r11
        bne elm_new
        lwz r0, 0x14(r12)
        cmpwi r0, 0
        beq elm_keep
elm_new:
        li r0, 0
        stw r0, 0x10(r12)
elm_keep:
        stw r31, 0(r12)
        lwz r0, 0x10(r26)
        stw r0, 4(r12)
        stw r27, 8(r12)
        lwz r0, 0xA0(r31)
        stw r0, 0xC(r12)
        li r0, 0
        stw r0, 0x14(r12)
        stw r26, 0x18(r12)
        lwz r0, 8(r26)
        stw r0, 0x1C(r12)
        lwz r0, 0xC(r26)
        oris r0, r0, %(loop_h)d
        stw r0, 0xC(r26)
elm_next:
        addi r26, r26, %(tsize)d
        addi r25, r25, -1
        cmpwi r25, 0
        bne elm_loop
        b el_step
el_stop:                                # Mode 0: each loop of this object with this ID (-1: all)
        lis r26, el_tab@ha
        addi r26, r26, el_tab@l
        li r25, %(tn)d
els_loop:
        lwz r0, 0(r26)
        cmplw r0, r31
        bne els_next
        lwz r24, 0x18(r26)
        lwz r0, 0(r24)
        cmplw r0, r31
        bne els_next
        lwz r0, 0x10(r24)
        lwz r11, 4(r26)
        cmplw r0, r11
        bne els_next
        lwz r0, 0xC(r24)
        rlwinm. r0, r0, 0, 1, 1
        beq els_next
        cmpwi r28, -1
        beq els_hit
        lwz r0, 8(r24)
        cmpw r0, r28
        bne els_next
els_hit:
        lwz r27, 0x10(r26)              # its trail was up
        li r0, 0
        stw r0, 0(r26)                  # the hold ends first (so the fade below isn't ignored)
        stw r0, 0x10(r26)
        lwz r0, 0xC(r24)
        rlwinm r0, r0, 0, 2, 0          # not a loop any more
        stw r0, 0xC(r24)
        mr r3, r31
        lwz r4, 8(r24)
        mr r5, r30
        bl 0x%(drop)08X                 # its thread ends (marked to stop, if it is the one running this)
        cmpwi r27, 0
        beq els_next
        lwz r24, 8(r29)                 # FadeTime
        cmpwi r24, 0
        blt els_next
        lwz r3, 0xC(r26)""" % D + LT_chk('r3', 'els_next') + """
        lwz r12, 0(r3)
        lwz r12, 0x10C(r12)
        mtctr r12
        li r4, 0
        mr r5, r24
        bctrl                           # Terminate_Sword_Glow(FadeTime)'s own call
els_next:
        addi r26, r26, 0x20
        addi r25, r25, -1
        cmpwi r25, 0
        bne els_loop
el_step:
        lwz r3, 8(r30)
        cmpwi r3, -1
        bne el_ret
        lwz r11, 4(r30)
        addi r11, r11, 16
        stw r11, 4(r30)
        li r3, 2
el_ret:
        lmw r24, 0x10(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# --- el_side_any(r3 slot) -> r12 its entry (whatever it holds); r0 r11
el_side_any:
        lis r11, %(threads_h)d
        ori r11, r11, %(threads_l)d
        subf r12, r11, r3
        li r0, %(tsize)d
        divwu r12, r12, r0
        slwi r12, r12, 5
        lis r11, el_tab@ha
        addi r11, r11, el_tab@l
        add r12, r12, r11
        blr

# === data (zero in the executable) =================================================================================
        .word 0
sh_hit:                                 # the statuses a hit gives (halfwords, 0 ends)
""" % D
    hits = list(SH_HIT) + [0]
    if len(hits) % 2:
        hits.append(0)
    for i in range(0, len(hits), 2):
        out += '        .word 0x%04X%04X\n' % (hits[i], hits[i + 1])
    out += """sh_fcount:                              # battle object world steps
        .word 0
sh_rr:
        .word 0
el_cur:
        .word 0
"""
    return out


def LT_chk(reg, fail):
    """branch to fail unless reg is a plausible heap pointer (0x10000000-0x8FFFFFFF, 4-aligned); r0"""
    return """
        addis r0, %(r)s, -0x1000
        rlwinm. r0, r0, 0, 0, 0
        bne %(f)s
        andi. r0, %(r)s, 3
        bne %(f)s""" % dict(r=reg, f=fail)


def far(back, reg):
    """a branch back to the game's command-table loaders, which are out of b's reach from this cave: through ctr
    (unused at all three sites) with a register that is dead there (s1: r12 after the bl, the size is in r0;
    s2: r0, the size is in r12 and r11 is live; fetch: r6, rewritten at 0x02BEE860 and r12 is live)"""
    return ('        lis %s, 0x%04X\n        ori %s, %s, 0x%04X\n        mtctr %s\n        bctr\n'
            % (reg, back >> 16, reg, reg, back & 0xFFFF, reg))


def replay(at, word, back, label, reg):
    """LT.replay, with a far branch back when the word is not itself a later cave's b"""
    if word >> 26 == 18:
        return LT.replay(at, word, back, label)
    return '%s:\n        .word 0x%08X\n' % (label, word) + far(back, reg)


def build(orig):
    s = find(orig)
    hand = 0
    for _p in range(2):
        a = Asm(CAVE)
        a.labels.update(sh_tab=CAVE, el_tab=CAVE, el_tab_end=CAVE)       # sized here, placed below
        a.asm(src(s, hand))
        hand = a.addr('h_eloop')
    words = a.words()
    end = (CAVE + 4 * len(words) + 0x1F) & ~0x1F
    sh_tab = end
    el_tab = sh_tab + 0x20 * SH_N
    el_tab_end = el_tab + 0x20 * s['thread_n']
    assert el_tab_end <= LIMIT, 'cave too big: 0x%08X' % el_tab_end
    for _p in range(2):                 # the tables' addresses (after the code) into the code
        a = Asm(CAVE)
        a.labels.update(sh_tab=sh_tab, el_tab=el_tab, el_tab_end=el_tab_end)
        a.asm(src(s, hand))
        a.labels.update(sh_tab=sh_tab, el_tab=el_tab, el_tab_end=el_tab_end)
    words = a.words()
    assert len(words) * 4 <= sh_tab - CAVE
    out = {CAVE + 4 * i: w for i, w in enumerate(words)}
    L = a.labels
    out[s['lk_none']] = LT.branch(s['lk_none'], L['el_lookup'])
    out[s['s1']] = LT.branch(s['s1'], L['el_size1'])
    out[s['s2']] = LT.branch(s['s2'], L['el_size2'])
    out[s['f']] = LT.branch(s['f'], L['el_fetch'])
    out[TICK_AT] = LT.branch(TICK_AT, L['sh_tick']) | 1
    out[s['st_at']] = LT.branch(s['st_at'], L['sh_rst'])
    out[s['hs_at']] = LT.branch(s['hs_at'], L['sh_rhs'])
    out[CHG_AT] = LT.branch(CHG_AT, L['sh_chg'])
    out[s['seti_at']] = LT.branch(s['seti_at'], L['sh_seti'])
    out[s['tr_run']] = LT.branch(s['tr_run'], L['el_run'])
    out[s['int_at']] = LT.branch(s['int_at'], L['el_int'])
    out[s['tr_end']] = LT.branch(s['tr_end'], L['el_end'])
    out[EM_TRAIL] = LT.branch(EM_TRAIL, L['el_trail'])
    out[EM_TRAIL2] = LT.branch(EM_TRAIL2, L['el_trail2'])
    out[EM_TERM] = LT.branch(EM_TERM, L['el_term'])
    out[EM_END] = LT.branch(EM_END, L['el_actend'])
    return out, L, s


# === v2: damage-reaction kinds not held by default, Status_Set_Hold ===============================================
def _bc(at, word, to):
    """the conditional branch `word` (its BO / BI kept) at `at`, retargeted to `to`"""
    off = to - at
    assert -0x8000 <= off < 0x8000 and not off & 3, 'bc 0x%08X -> 0x%08X out of reach' % (at, to)
    return (word & 0xFFFF0003) | (off & 0xFFFC)


def _hal(orig, at, hi_word, lo_word):
    """the address an `lis rX, ha` / `addi|lwz|ori ..., lo` pair at `at` builds (opcodes asserted)"""
    a, b = orig(at), orig(at + 4)
    assert a & 0xFFFF0000 == hi_word, '0x%08X: 0x%08X, not lis 0x%08X' % (at, a, hi_word)
    assert b & 0xFFFF0000 == lo_word, '0x%08X: 0x%08X, not 0x%08X' % (at + 4, b, lo_word)
    lo = b & 0xFFFF
    if lo_word >> 26 == 24:                              # ori: unsigned
        return ((a & 0xFFFF) << 16) | lo
    return (((a & 0xFFFF) << 16) + (lo - 0x10000 if lo & 0x8000 else lo)) & 0xFFFFFFFF


def find_v1(orig):
    """the v1 cave's places in an executable that has it (a shipped one, or a fresh build seen through XL.View), each
    word asserted; -> dict"""
    assert present(orig), 'no status_trail cave (Effect_Loop\'s CRC not at 0x%08X)' % CAVE
    assert not present_v2(orig), 'status_trail v2 already in (Status_Set\'s hook goes to sh_rst2)'
    pv = _pv()
    s = {'st_at': pv['ext_status_set'] + 4, 'hs_at': pv['ext_hitstun_set'] + 4}
    for k, at in (('sh_rst', s['st_at']), ('sh_rhs', s['hs_at']), ('sh_chg', CHG_AT)):
        w = orig(at)
        assert w >> 26 == 18 and not w & 3, '0x%08X: 0x%08X is not the cave\'s b' % (at, w)
        s[k] = LT.bdecode(at, w)
        assert CAVE <= s[k] < LIMIT, '0x%08X -> 0x%08X: not into the status_trail cave' % (at, s[k])
    w = orig(TICK_AT)
    assert w >> 26 == 18 and w & 3 == 1, 'tsu_frame\'s bl 0x%08X: 0x%08X' % (TICK_AT, w)
    sh_tick = LT.bdecode(TICK_AT, w & ~1)
    s['sh_fcount'] = _hal(orig, sh_tick, 0x3D600000, 0x818B0000)             # lis r11 / lwz r12, x(r11)
    assert orig(s['sh_rst']) == 0x7C18D840 and orig(s['sh_rhs']) == 0x7C18D840, 'sh_rst / sh_rhs: cmplw r24, r27'
    w = orig(s['sh_rst'] + 12)
    assert w >> 26 == 18 and w & 3 == 1, 'sh_rst: no bl sh_entry'
    sh_entry = LT.bdecode(s['sh_rst'] + 12, w & ~1)
    s['sh_tab'] = _hal(orig, sh_entry, 0x3D600000, 0x396B0000)               # lis r11 / addi r11, r11, x
    s['v2'] = (s['sh_tab'] + 0x20 * SH_N + 0x20 * _acmd()[1].THREAD_N + 0xFF) & ~0xFF
    assert s['sh_rst'] < s['sh_tab'], 'sh_rst 0x%08X past the tables (v2 in?)' % s['sh_rst']
    # the command tables' fallbacks: el_lookup at CAVE (its bne ell_none at +12), el_size1 / el_size2 / el_fetch by
    # their words (cmplwi r3|r7, EL_INDEX; bne; li r0 | li r12, 4 | lis r6)
    s['lk_bne'] = CAVE + 12
    s['ell_none'] = LT.bcdecode(CAVE + 12, orig(CAVE + 12))
    found = {}
    for x in range(CAVE, s['sh_tab'], 4):
        w0 = orig(x)
        if w0 not in (0x28030000 | EL_INDEX, 0x28070000 | EL_INDEX) or orig(x + 4) >> 16 != 0x4082:
            continue
        w2 = orig(x + 8)
        key = {0x38000004: 's1', 0x39800004: 's2'}.get(w2) if w0 >> 16 == 0x2803 else ('f' if w2 >> 16 == 0x3CC0 else None)
        if key:
            assert key not in found, 'el_%s twice' % key
            found[key] = x
    assert sorted(found) == ['f', 's1', 's2'], 'el_size1 / el_size2 / el_fetch not found: %r' % found
    for k, x in found.items():
        s[k + '_bne'] = x + 4
        s[k + '_orig'] = LT.bcdecode(x + 4, orig(x + 4))
    s['s1_back'] = _hal(orig, found['s1'] + 12, 0x3D800000, 0x618C0000)      # lis r12 / ori r12, r12
    s['s2_back'] = _hal(orig, found['s2'] + 12, 0x3C000000, 0x60000000)      # lis r0 / ori r0, r0
    s['f_back'] = _hal(orig, found['f'] + 16, 0x3CC00000, 0x60C60000)        # lis r6 / ori r6, r6
    al, _C = _acmd()
    s['h_stset'] = al['h_stset']
    assert orig(s['h_stset']) == 0x9421FFC0 and orig(s['h_stset'] + 0x1C) == 0x3B80000C, \
        'Status_Set\'s handler 0x%08X: not acmd_ext\'s (stwu r1, -0x40 / li r28, 12)' % s['h_stset']
    for x in range(s['sh_tab'], LIMIT, 4):
        try:
            w = orig(x)
        except KeyError:
            continue
        assert w == 0, 'status_trail tables / v2 space 0x%08X not free (0x%08X): v2 already in?' % (x, w)
    return s


def src_v2(s, hand):
    D = dict(s, crc_h=SH_CRC >> 16, crc_l=SH_CRC & 0xFFFF, idx=SH_INDEX, size=1 + len(SH_PARAMS), hand_h=hand >> 16,
             hand_l=hand & 0xFFFF, n=SH_N, w=SH_WINDOW, maxsub=SH_MAXSUB, st_back=s['st_at'] + 4,
             hs_back=s['hs_at'] + 4, chg_back=CHG_AT + 4, more=4 * (len(SH_PARAMS) - 2))
    out = """
# === status_trail v2 ===============================================================================================
# --- Status_Set_Hold in the command tables (each in front of the v1 fallback's own test)
sh2_lookup:                             # el_lookup: not Effect_Loop's CRC
        lis r12, %(crc_h)d
        ori r12, r12, %(crc_l)d
        cmplw r3, r12
        bne sh2l_none
        li r3, %(idx)d
        blr
sh2l_none:
        b 0x%(ell_none)08X
sh2_size1:                              # el_size1: r3 not Effect_Loop's index
        cmplwi r3, %(idx)d
        bne sh2s1_orig
        li r0, %(size)d
""" % D + far(s['s1_back'], 'r12') + """
sh2s1_orig:
        b 0x%(s1_orig)08X
sh2_size2:
        cmplwi r3, %(idx)d
        bne sh2s2_orig
        li r12, %(size)d
""" % D + far(s['s2_back'], 'r0') + """
sh2s2_orig:
        b 0x%(s2_orig)08X
sh2_fetch:
        cmplwi r7, %(idx)d
        bne sh2f_orig
        lis r6, %(hand_h)d
        ori r0, r6, %(hand_l)d
""" % D + far(s['f_back'], 'r6') + """
sh2f_orig:
        b 0x%(f_orig)08X

# --- Status_Set_Hold(Target, Status, Hold, Frames): r3 accessor, r4 table, r5 state, r6 ctx, r7 params. The mode for
#     the one request Status_Set's own handler makes (its path, every target), then Hold / Frames stepped over too
h_sthold:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        stw r30, 0x18(r1)
        mr r31, r5
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq shd_call
        lwz r8, 8(r7)                   # Hold: 0 auto, 1 always, 2 never (else auto)
        cmplwi r8, 2
        ble shd_mode
        li r8, 0
shd_mode:
        lwz r9, 0xC(r7)                 # Frames: 0 / negative the default; at most 255
        cmpwi r9, 0
        bgt shd_fmax
        li r9, 0
shd_fmax:
        cmplwi r9, 255
        ble shd_set
        li r9, 255
shd_set:
        lis r11, sh_nmode@ha
        addi r11, r11, sh_nmode@l
        stw r8, 0(r11)
        stw r9, 4(r11)
shd_call:
        bl 0x%(h_stset)08X
        mr r30, r3
        lis r11, sh_nmode@ha
        addi r11, r11, sh_nmode@l
        li r0, 0
        stw r0, 0(r11)
        stw r0, 4(r11)
        lwz r0, 8(r31)
        cmpwi r0, -1
        bne shd_ret                     # Status_Set's handler stepped over 3 words: and Hold, Frames
        lwz r11, 4(r31)
        addi r11, r11, %(more)d
        stw r11, 4(r31)
shd_ret:
        mr r3, r30
        lwz r30, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- sh_rst2: ext_status_set, the kind read (r3), r24 the target's accessor, r27 this fighter's; r22 free (the
#     replaced mr r22, r3 sets it last), r0 r4-r12 free
sh_rst2:
        cmplw r24, r27
        beq sr2_out                     # this object itself: not held, as before
        lis r11, sh_nmode@ha
        addi r11, r11, sh_nmode@l
        lwz r10, 0(r11)                 # the mode (Status_Set_Hold's; 0 auto for everything else), used once
        lwz r22, 4(r11)                 # the window (0: SH_WINDOW)
        li r0, 0
        stw r0, 0(r11)
        stw r0, 4(r11)
        cmpwi r10, 1
        beq sr2_hold
        cmpwi r10, 2
        beq sr2_now
        lis r8, sh_dmg@ha               # auto: a damage-reaction kind isn't held
        addi r8, r8, sh_dmg@l
sr2_dl:
        lhz r7, 0(r8)
        cmpwi r7, 0
        beq sr2_hold
        cmpw r7, r3
        beq sr2_now
        addi r8, r8, 2
        b sr2_dl
sr2_now:                                # written at once, not held: an earlier held one for it ends (the last wins)
        lis r12, %(sh_tab)d@ha
        addi r12, r12, %(sh_tab)d@l
        li r10, %(n)d
        li r0, 0
sr2_nl:
        lwz r11, 0(r12)
        cmplw r11, r24
        bne sr2_nn
        stb r0, 0x1C(r12)
sr2_nn:
        addi r12, r12, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne sr2_nl
        b sr2_out
sr2_hold:
        cmpwi r22, 0
        bne sr2_win
        li r22, %(w)d
sr2_win:
        mr r4, r24
        bl sh_entry2
        stw r3, 0xC(r12)
        lis r11, %(sh_fcount)d@ha
        lwz r0, %(sh_fcount)d@l(r11)
        stw r0, 0x10(r12)
        li r0, 1
        stb r0, 0x1C(r12)
        li r0, 0
        stb r0, 0x1E(r12)               # no substitution yet
        stb r22, 0x1F(r12)              # its window
sr2_out:
        mr r22, r3
        b 0x%(st_back)08X

# --- sh_rhs2: ext_hitstun_set, the frames read (r3): v1's sh_rhs, with sh_entry2
sh_rhs2:
        cmplw r24, r27
        beq shh2_out
        mr r4, r24
        bl sh_entry2
        stw r3, 0x14(r12)
        lis r11, %(sh_fcount)d@ha
        lwz r0, %(sh_fcount)d@l(r11)
        stw r0, 0x18(r12)
        li r0, 1
        stb r0, 0x1D(r12)
shh2_out:
        mr r5, r3
        b 0x%(hs_back)08X

# --- sh_entry2(r4 accessor) -> r12 its entry: v1's sh_entry, a status hold expiring after its own window (+0x1F)
sh_entry2:
        lis r11, %(sh_tab)d@ha
        addi r11, r11, %(sh_tab)d@l
        mr r12, r11
        li r10, %(n)d
se2_find:
        lwz r0, 0(r12)
        cmplw r0, r4
        beq se2_have
        addi r12, r12, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne se2_find
        lis r9, %(sh_fcount)d@ha
        lwz r9, %(sh_fcount)d@l(r9)
        mr r12, r11
        li r10, %(n)d
se2_free:
        lwz r0, 0(r12)
        cmpwi r0, 0
        beq se2_take
        lbz r0, 0x1C(r12)
        cmpwi r0, 0
        beq se2_st_done
        lbz r8, 0x1F(r12)
        cmpwi r8, 0
        bne se2_w
        li r8, %(w)d
se2_w:
        lwz r0, 0x10(r12)
        subf r0, r0, r9
        cmplw r0, r8
        ble se2_next
se2_st_done:
        lbz r0, 0x1D(r12)
        cmpwi r0, 0
        beq se2_take
        lwz r0, 0x18(r12)
        subf r0, r0, r9
        cmplwi r0, %(w)d
        bgt se2_take
se2_next:
        addi r12, r12, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne se2_free
        lis r10, sh2_rr@ha
        lwz r0, sh2_rr@l(r10)
        clrlwi r8, r0, 28
        addi r0, r0, 1
        stw r0, sh2_rr@l(r10)
        slwi r8, r8, 5
        add r12, r11, r8
se2_take:
        li r0, 0
        stw r0, 0x1C(r12)               # nothing held yet
        stw r4, 0(r12)
se2_have:
        lwz r0, 0x20(r4)                # its StatusModule
        stw r0, 4(r12)
        lwz r0, 0x28(r4)                # its WorkModule
        stw r0, 8(r12)
        blr

# --- sh_chg2: the status change (r3 StatusModule, r4 the new kind; r0 = its LR, kept): v1's sh_chg, each request
#     held for its own window (+0x1F)
sh_chg2:
        lis r11, %(sh_tab)d@ha
        addi r11, r11, %(sh_tab)d@l
        li r10, %(n)d
        lis r9, %(sh_fcount)d@ha
        lwz r9, %(sh_fcount)d@l(r9)
sc2_loop:
        lwz r12, 4(r11)
        cmplw r12, r3
        bne sc2_next
        lbz r12, 0x1C(r11)
        cmpwi r12, 0
        beq sc2_next
        lbz r8, 0x1F(r11)
        cmpwi r8, 0
        bne sc2_w
        li r8, %(w)d
sc2_w:
        lwz r12, 0x10(r11)
        subf r12, r12, r9
        cmplw r12, r8
        ble sc2_have
sc2_next:
        addi r11, r11, 0x20
        addi r10, r10, -1
        cmpwi r10, 0
        bne sc2_loop
        b sc2_out
sc2_have:
        lwz r12, 0xC(r11)               # the requested kind
        cmpw r12, r4
        beq sc2_out
        lis r8, sh_hit2@ha
        addi r8, r8, sh_hit2@l
sc2_hl:
        lhz r7, 0(r8)
        cmpwi r7, 0
        beq sc2_out                     # not a hit's status: as asked
        cmpw r7, r4
        beq sc2_sub
        addi r8, r8, 2
        b sc2_hl
sc2_sub:
        lbz r7, 0x1E(r11)
        cmplwi r7, %(maxsub)d
        bge sc2_out
        addi r7, r7, 1
        stb r7, 0x1E(r11)
        lwz r7, 0x54(r3)                # that kind pending too: dropped (entered once)
        cmpw r7, r12
        bne sc2_set
        li r7, -1
        stw r7, 0x54(r3)
sc2_set:
        mr r4, r12
sc2_out:
        mr r28, r4
        b 0x%(chg_back)08X

# --- data (zero but the lists)
        .word 0
sh_nmode:                               # Status_Set_Hold's mode / window for the request it makes (then 0)
        .word 0
sh_nwin:
        .word 0
sh2_rr:
        .word 0
""" % D
    for lab, kinds in (('sh_dmg', SH_DMG), ('sh_hit2', SH_HIT)):
        hs = list(kinds) + [0]
        if len(hs) % 2:
            hs.append(0)
        out += '%s:\n' % lab + ''.join('        .word 0x%04X%04X\n' % (hs[i], hs[i + 1]) for i in range(0, len(hs), 2))
    return out


def build_v2(orig):
    """v2 over an executable with the v1 cave: -> (words, labels, s)"""
    s = find_v1(orig)
    hand = 0
    for _p in range(2):
        a = Asm(s['v2'])
        a.asm(src_v2(s, hand))
        hand = a.addr('h_sthold')
    words = a.words()
    assert s['v2'] + 4 * len(words) <= LIMIT, 'v2 too big: 0x%08X' % (s['v2'] + 4 * len(words))
    out = {s['v2'] + 4 * i: w for i, w in enumerate(words)}
    L = a.labels
    out[s['st_at']] = LT.branch(s['st_at'], L['sh_rst2'])
    out[s['hs_at']] = LT.branch(s['hs_at'], L['sh_rhs2'])
    out[CHG_AT] = LT.branch(CHG_AT, L['sh_chg2'])
    for k, to in (('lk', 'sh2_lookup'), ('s1', 'sh2_size1'), ('s2', 'sh2_size2'), ('f', 'sh2_fetch')):
        at = s[k + '_bne']
        out[at] = _bc(at, orig(at), L[to])
    return out, L, s


def present_v2(img_w):
    """the executable has v2 (Status_Set_Hold's CRC at the start of v2's code, which Status_Set's hook reaches)"""
    try:
        pv = _pv()
        at = pv['ext_status_set'] + 4
        w = img_w(at)
        if w >> 26 != 18:
            return False
        to = LT.bdecode(at, w)
        return any(img_w(x) == 0x3D800000 | (SH_CRC >> 16) and img_w(x + 4) == 0x618C0000 | (SH_CRC & 0xFFFF)
                   for x in range(CAVE, to, 4))
    except Exception:              # noqa: BLE001
        return False


def args(orig):
    """a fresh build: v1, then v2 over it"""
    words, _L, _s = build(orig)
    v2, _L2, _s2 = build_v2(XL.View(_Img(orig), words, zero=[(CAVE, LIMIT)]).w)
    words.update(v2)
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def args_v2(orig):
    """the upgrade of an executable that already has v1 (ui12, gkb23, gkb23_cem16 / 18, the Giga Mac chain)"""
    words, _L, _s = build_v2(orig)
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


class _Img:
    """orig(addr) as the object XL.View reads (w, and KeyError past the text)"""

    def __init__(self, orig):
        self.w = orig

    def blob(self, a, n):
        import struct
        return b''.join(struct.pack('>I', self.w(x)) for x in range(a & ~3, a + n, 4))[a & 3:(a & 3) + n]


def labels(path):
    """Effect_Loop's entry in tools/Sm4shCommand/param_labels.json (apply_param_labels.py then puts it in Events.cfg and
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


def present(img_w):
    """the executable has this cave (Effect_Loop's CRC in el_lookup)"""
    hi, lo = 0x3D800000 | (CMD_CRC >> 16), 0x618C0000 | (CMD_CRC & 0xFFFF)
    try:
        return img_w(CAVE) == hi and img_w(CAVE + 4) == lo
    except Exception:              # noqa: BLE001
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', help='an executable of the ui11 release chain (exe_v46z_ui11, gkb22, gkb22_cem16 / 18): v1 '
                                 'and v2; with --v2, one that has v1 (ui12, gkb23, gkb23_cem16 / 18, the Giga Mac chain)')
    p.add_argument('--v2', action='store_true', help='only v2, over the v1 cave already in --rpx (in place)')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    p.add_argument('--labels', help='update this param_labels.json with Effect_Loop and Status_Set_Hold')
    a = p.parse_args()
    if a.labels:
        labels(a.labels)
        return
    if not a.rpx:
        p.error('--rpx or --labels')
    import kind_expand as K
    img = K.Image(a.rpx)
    text = ' '.join((args_v2 if a.v2 else args)(img.w))
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    if not a.v2:
        words, L, _s = build(img.w)
        sys.stderr.write('status trail: %d words, Effect_Loop index %d (0x%08X), h_eloop 0x%08X, sh_tab 0x%08X, '
                         'el_tab 0x%08X-0x%08X\n' % (len(words), EL_INDEX, CMD_CRC, L['h_eloop'], L['sh_tab'],
                                                     L['el_tab'], L['el_tab_end']))
        orig = XL.View(_Img(img.w), words, zero=[(CAVE, LIMIT)]).w
    else:
        orig = img.w
    w2, L2, s2 = build_v2(orig)
    sys.stderr.write('status trail v2: %d words at 0x%08X-0x%08X, Status_Set_Hold index %d (0x%08X), h_sthold 0x%08X, '
                     'sh_rst2 0x%08X, sh_chg2 0x%08X\n' % (len(w2), s2['v2'], max(w2) + 4 if max(w2) > s2['v2'] else 0,
                                                         SH_INDEX, SH_CRC, L2['h_sthold'], L2['sh_rst2'],
                                                         L2['sh_chg2']))


if __name__ == '__main__':
    main()
