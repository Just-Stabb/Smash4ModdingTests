#!/usr/bin/env python3
"""motion_trail v1: Motion_Get's new targets (an article's / the owner's animation, from either side) and Trail_Start /
Trail_Stop (a sword trail that stays up across moves until turned off by its ID). docs/acmd-extra-commands.md
"Motion_Get" / "Trail_Start". Built on got_hit's executable (be400445: GigaMac v27's 7ff4603c + tools/got_hit_cave.py).

  python3 tools/motion_trail_cave.py --rpx IN.rpx [--out ARGS.txt]          (prints nothing on an exe that has it)
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/motion_trail_cave.py --rpx IN.rpx)
  python3 tools/motion_trail_cave.py --labels tools/Sm4shCommand/param_labels.json     (Sm4shCommand's entries)
  python3 tools/motion_trail_test.py OUT.rpx IN.rpx                                  (unicorn, the game's code)

1. Motion_Get(Target, What, Variable) (acmd_ext's h_mget; What 0 kind, 1 frame, 2 rate): its handler-table word
   (acmd_ext's cmd_handlers) points at mg_wrap. Targets 0-12 and every other value go on to h_mget untouched (byte for
   byte as before: a missing target there writes nothing). New targets:
     13       the owner: a fighter itself; an article (weapon / item) the object of its LinkModule ([acc +0x68]) link 0
              (vt +0x5C(L, 0) exists, vt +0x6C(L, 0, 1) its object id; the object by id 0x02BF205C, +0 the id,
              byte +0x1E >= 4 live, +0xC its accessor): a projectile's original owner (also after a reflect: the
              reflector is the owner module's [acc +0x6C] +0x34, not read here), a nested article's parent article.
     100 + N  this object's article N (its id in the fighter's article list), the newest live one: the ArticleModule
              ([acc +0x4C], vtable 0x10102D08: the dummy one of an object without articles, 0x100FEEC4, reads 0) keeps
              its live articles in a ring (+8 capacity, +0xC count, +0x10 head, +0x18 the records; an article record
              +0 its accessor, +4 its id: 0x02C071FC mode 2 reads it the same way), scanned from the newest
              (head + count - 1) down; the first record of id N.
     200 + N  the owner's (13's) article N, the same way (from a fighter: its own, as 100 + N).
   A new target that is missing (no such article, no owner, not live) or has no MotionModule the MSC wrappers can call
   ([acc +0x44]'s vtable +0x2D4 / +0x2DC 0: the dummy MotionModule 0x1010D494 of a weapon without animation) gives
   Variable = 0. What > 2: nothing is written (as h_mget). The value is h_mget's: the MSC MotionModule wrappers
   (MOTION_W op 7 the kind, MOTION_FW op 1 the frame / 9 the rate) on the target's accessor, stored as a float in the
   running object's variable (acmd_ext nc_set). Threads: a thread (Thread_Start) runs its block with its own object's
   accessor (acmd_ext thread_run), so every target resolves from the thread's object, as in its scripts; nothing here
   is per script.

2. Trail_Start(ID, Texture1, ..., Shader) (28 words: ID + Sword_Glow's 26 parameters) / Trail_Stop(ID, FadeTime)
   (3 words). Trail_Start runs the game's Sword_Glow handler (0x02BDE20C) with a copy of the parameters in which
   Terminate (index 11) is 0 (so the action's end, EffectModule vt +0x33C -> vt +0x10C(0x4000, 0), which ends trails of
   key bit 0x4000, never matches it), and records the trail the EffectModule's trail create (vt +0xEC 0x02C2BE54)
   returns: CAP_AT 0x02C2BF5C (`mr r3, r31`, r31 the trail handle, r30 the EffectModule) -> mt_cap, armed only inside
   Trail_Start for that EffectModule. A table (N_TR entries) keys it by (accessor, ID); a trail is identified by the
   trail manager's handle ([0x10423DC8]: the global trail manager; a trail object +0 its handle, +0x38 its key,
   +0xA8 next) and its object pointer, checked together (find 0x032F90D4) before anything is done to it: a handle or
   trail it did not record is never touched, a record whose trail is gone (or whose manager / battle changed: a
   rollback restore, a new battle) is dropped without a call.
   - Kept up: the manager's by-key loops, through which every EffectModule trail end goes (vt +0x10C 0x02C2C0A4 ->
     0x0334CC7C: terminate-by-key 0x032F93C0's `bl 0x032F5DF8` at TERM_AT 0x032F93F8 -> mt_term, kill-by-key
     0x032F9450's `bl 0x032F8F08` at KILL_AT 0x032F949C -> mt_kill), skip a recorded trail (its handle and pointer
     match an entry) when the mask covers the object bits (0x3FFF: every EffectModule end): Terminate_Sword_Glow,
     a status's / move's ends, Effect_Loop's stop. Rate changes (hitlag: 0x0334CCD0 by key) still reach it.
   - Ended: the object's end-all (EffectModule vt +0x1C 0x02C28550, the modules' end pass 0x02BF5C50: a weapon's
     set-up again, ...; it ends the object's trails by key, vt +0x10C(0, 0)): EMEND_AT 0x02C28550 (`mflr r0`) ->
     mt_emend notes the EffectModule (the previous note kept and put back: nested end-alls) around the original
     function; a trail recorded for the noted EffectModule is not skipped (a kill frees its entry, a terminate marks it
     fading). The object's set-up (WM_RESET 0x02BF5864 `b WMR_TRAMP` -> got_hit's gh_wmr chain: now `b MT_TRAMP`
     0x037EE518 -> mt_wmr, which kills its recorded trails, then `b 0x037EE514`). The frame tick (TICK_AT 0x04BD4A0C,
     status_trail's `bl sh_tick` -> `bl mt_tick`, on to sh_tick): a fighter in Dead (0xB1) / Rebirth (0xB2), an object
     no longer live (its battle object's +0 id / +0xC accessor / +0x1E) -> killed; a trail gone -> dropped.
   - Trail_Stop(ID, FadeTime): this object's entries of that ID (-1: all of them), not already fading: FadeTime > 0
     terminate-by-handle 0x032F938C(mgr, handle, FadeTime, 0) (it fades out over FadeTime frames, then the manager
     frees it: the entry is dropped once it is gone); else kill-by-handle 0x032F9418.
   - Trail_Start with an ID this object already has up (not fading): that trail is killed first (no stacking). Table
     full, or no trail made (Effect_Loop Mode 2's held trail blocks every trail create of the object while it is up;
     the manager full): nothing is recorded, nothing else happens.
   No per-object trail limit was found: the manager keeps one linked list of heap trails (0xD0 bytes each).

Space: tools/exe_layout.py region 'motion_trail' (0x04C1F000 - 0x04C21000; the text grows to it): 'MTR1', the code,
the data words, the table at the end; MT_TRAMP 0x037EE518 (zero in be400445: the Havok cave's zero run, next to
got_hit's 0x037EE510 / 0x037EE514). Commands by CRC (zlib.crc32 of the name), indices INDEX.. through the command
tables' fallbacks, chained in front of got_hit's (line_test_cave.find).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('motion_trail')
MAGIC = 0x4D545231               # 'MTR1'
CODE_AT = CAVE + 0x10
N_TR, TENT = 16, 0x30
TABLE_AT = LIMIT - N_TR * TENT
# entry: +0 accessor (0 free), +4 EffectModule, +8 ID, +0xC handle, +0x10 trail, +0x14 key, +0x18 battle object,
# +0x1C its id, +0x20 trail manager, +0x24 battle, +0x28 flags (1 fading)
E_ACC, E_EM, E_ID, E_H, E_T, E_KEY, E_OBJ, E_OID, E_MGR, E_BAT, E_FL = range(0, 0x2C, 4)
INDEX = 3100                     # (got_hit 3000 - 3002)
NAMES = ['Trail_Start', 'Trail_Stop']
SIZES = {'Trail_Start': 28, 'Trail_Stop': 3}
HANDLERS = {'Trail_Start': 'h_tst', 'Trail_Stop': 'h_tsp'}
GLOW_N, GLOW_TERM = 26, 11       # Sword_Glow's parameters, Terminate's index

SWORD_GLOW = 0x02BDE20C
CAP_AT, CAP_BACK = 0x02C2BF5C, 0x02C2BF60
TERM_AT, TERM_FN = 0x032F93F8, 0x032F5DF8
KILL_AT, KILL_FN = 0x032F949C, 0x032F8F08
EMEND_AT = 0x02C28550
TICK_AT = 0x04BD4A0C             # status_trail's bl sh_tick
WM_RESET, GH_TRAMP, MT_TRAMP = 0x02BF5864, 0x037EE514, 0x037EE518
FIND, TERM_H, KILL_H = 0x032F90D4, 0x032F938C, 0x032F9418
ID2OBJ, OBJMGR = 0x02BF205C, 0x102F6C30
TMGR, BATTLE, TABLES = 0x10423DC8, 0x102F732C, 0x1035184C
AM_VT = 0x10102D08
CATS = [(0, 0x76B0, 0x02BF4A98), (1, 0x1E20, 0x02BF4B34), (2, 0x34D8, 0x02BF4BD0), (4, 0x3B88, 0x02BF4D08)]
DEAD, REBIRTH = 0xB1, 0xB2
ORIGINAL = {
    CAP_AT: 0x7FE3FB78, CAP_AT - 4: 0x38000001, CAP_BACK: 0x981E001F, 0x02C2BF3C: 0x7C7F1B79,     # r31 = the handle
    TERM_AT: LT.branch(TERM_AT, TERM_FN) | 1, KILL_AT: LT.branch(KILL_AT, KILL_FN) | 1,
    0x032F93E8: 0x81030038, 0x032F93EC: 0x7D005038,       # term loop: r8 = key, & r10 the mask (r9 the key)
    0x032F9484: 0x80040038, 0x032F9488: 0x7C0CF838,       # kill loop: r4 the trail, & r31 the mask
    EMEND_AT: 0x7C0802A6, EMEND_AT + 4: 0x9421FFF0,
    SWORD_GLOW: 0x7C0802A6, SWORD_GLOW + 0x14: 0x88A60008, SWORD_GLOW + 0xC4: 0x8127002C,    # (+0x2C: Terminate)
    FIND: 0x80630010, FIND + 0xC: 0x80030000, TERM_H + 0x20: 0x4BFFCA4D, KILL_H + 0x24: 0x4BFFFACD,
    ID2OBJ: 0x7C0802A6,
}


def crc(name):
    return LT.crc(name)


_TID = ('Which persistent trail (any number you choose, e.g. 1): Trail_Stop turns it off by it. A Trail_Start with an ID '
        'this fighter / article already has up replaces that trail (no stacking).')
_GLOW_TERM_DESC = ('Ignored (always 0): a persistent trail never ends with the move. It ends at Trail_Stop, the object\'s '
                   'KO (fighters) or set-up (respawn, a projectile\'s next shot) or removal.')
_FMT = [0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0]     # Sword_Glow's (Events.cfg)
GLOW_NAMES = ['Texture1', 'Texture2', 'BlurLength', 'Bone1', 'X1', 'Y1', 'Z1', 'Bone2', 'X2', 'Y2', 'Z2', 'Terminate',
              'Graphic', 'Bone3', 'X', 'Y', 'Z', 'RotX', 'RotY', 'RotZ', 'Size', 'TrailMode', 'Axis', 'Unused',
              'BlendMode', 'Shader']
NEW_CMDS = [
    ('Trail_Start', [('ID', 0, _TID)] + [(n, t, None) for n, t in zip(GLOW_NAMES, _FMT)],
     'Turns on a sword trail that stays up across moves and status changes until Trail_Stop with the same ID '
     '(Sword_Glow\'s parameters; fighter or article). New command: needs the patched cross_f.rpx '
     '(tools/motion_trail_cave.py).'),
    ('Trail_Stop', [
        ('ID', 0, 'The ID given to Trail_Start; -1 = every persistent trail of this fighter / article.'),
        ('FadeTime', 0, 'Frames the trail fades out over (like Terminate_Sword_Glow\'s); 0 = gone at once.')],
     'Turns off a persistent trail Trail_Start turned on (this fighter\'s / article\'s, by its ID), fading it out. New '
     'command: needs the patched cross_f.rpx (tools/motion_trail_cave.py).'),
]
MOTION_TARGET = ('Whose: 0 this object (fighter or article), 1 the nearest opponent, 2 the last fighter this one hit, '
                 '3-10 player slots 1-8, 11 the last fighter that hit this one, 12 the fighter this attack hit; '
                 'motion_trail v1 and later: 13 the owner (an article\'s fighter, a nested article\'s parent article; a '
                 'fighter: itself), 100 + N this object\'s article N (the newest live one; e.g. 104 = article 4), 200 + N '
                 'the owner\'s article N. 1, 2, 11 and 12 are found from a fighter\'s own script. A 13 / 100+ / 200+ '
                 'target that is missing gives 0.')


def _acmd():
    import hitbox_kb_cave as KB
    labels, built, C = KB._acmd()
    return labels, built, C


def far(addr, reg='r12', link=False):
    return '        lis %s, 0x%04X\n        ori %s, %s, 0x%04X\n        mtctr %s\n        %s\n' % (
        reg, addr >> 16, reg, reg, addr & 0xFFFF, reg, 'bctrl' if link else 'bctr')


def chk(reg, fail, tmp='r0'):
    """branch to fail unless reg is a word-aligned pointer in 0x10000000-0x8FFFFFFF"""
    return """
        addis %(t)s, %(r)s, -0x1000
        rlwinm. %(t)s, %(t)s, 0, 0, 0
        bne %(f)s
        andi. %(t)s, %(r)s, 3
        bne %(f)s
""" % dict(t=tmp, r=reg, f=fail)


def code_ptr(reg, fail, tmp='r0'):
    """branch to fail unless reg is in 0x02000000-0x04FFFFFF (a function of the text)"""
    return """
        rlwinm %(t)s, %(r)s, 8, 24, 31
        cmplwi %(t)s, 2
        blt %(f)s
        cmplwi %(t)s, 4
        bgt %(f)s
""" % dict(t=tmp, r=reg, f=fail)


def find(orig):
    s = LT.find(orig)
    for k in ('lk_none', 's1', 's2', 'f'):
        if s[k + '_word'] >> 26 == 18:
            assert not CAVE <= LT.bdecode(s[k], s[k + '_word']) < LIMIT, 'already patched (%s)' % k
    for a, w in sorted(ORIGINAL.items()):
        assert orig(a) == w, '0x%08X: 0x%08X, not the game\'s 0x%08X (already patched?)' % (a, orig(a), w)
    for _cat, stride, at in CATS:
        assert orig(at) == 0x1D6A0000 | stride, 'object table stride at 0x%08X: 0x%08X' % (at, orig(at))
    w = orig(TICK_AT)
    assert w >> 26 == 18 and w & 3 == 1, 'tsu_frame\'s bl at 0x%08X: 0x%08X (status_trail\'s bl sh_tick)' % (TICK_AT, w)
    s['sh_tick'] = LT.bdecode(TICK_AT, w & ~1)
    assert not CAVE <= s['sh_tick'] < LIMIT, 'TICK_AT already ours'
    assert orig(WM_RESET) == LT.branch(WM_RESET, GH_TRAMP), 'WM_RESET 0x%08X: 0x%08X, not got_hit\'s b 0x%08X' % (
        WM_RESET, orig(WM_RESET), GH_TRAMP)
    assert orig(GH_TRAMP) >> 26 == 18, 'got_hit\'s trampoline 0x%08X: 0x%08X' % (GH_TRAMP, orig(GH_TRAMP))
    assert orig(MT_TRAMP) == 0, 'trampoline 0x%08X not free (0x%08X)' % (MT_TRAMP, orig(MT_TRAMP))
    labels, built, C = _acmd()
    for name in ('h_mget', 'nc_msc', 'nc_set', 'i2f', 'nc_slot', 'cmd_handlers'):
        at = labels[name]
        bad = [hex(at + 4 * i) for i in range(4) if built.get(at + 4 * i) is not None and orig(at + 4 * i) != built[at + 4 * i]]
        assert not bad, 'acmd_ext\'s %s differs in this executable at %s' % (name, bad)
        s[name] = at
    s['nc_args'] = labels['nc_args']
    slots = [k for k in range(len(C.NEW_CMDS)) if orig(labels['cmd_handlers'] + 4 * k) == labels['h_mget']]
    assert len(slots) == 1, 'Motion_Get\'s handler-table word: %r' % slots
    s['mg_slot'] = labels['cmd_handlers'] + 4 * slots[0]
    s['motion_w'], s['motion_fw'] = C.MOTION_W, C.MOTION_FW
    for x in range(CAVE, LIMIT, 4):
        try:
            v = orig(x)
        except KeyError:
            continue
        assert v == 0, 'cave word 0x%08X not free (0x%08X)' % (x, v)
    return s


def src(s, hands):
    D = dict(base=INDEX, n=len(NAMES), ntr=N_TR, tent=TENT, h_mget=s['h_mget'], nc_msc=s['nc_msc'],
             nc_set=s['nc_set'], i2f=s['i2f'], nc_slot=s['nc_slot'], nc_args=s['nc_args'],
             mwh=s['motion_w'] >> 16, mwl=s['motion_w'] & 0xFFFF, mfh=s['motion_fw'] >> 16, mfl=s['motion_fw'] & 0xFFFF,
             cap_back=CAP_BACK, term_fn=TERM_FN, kill_fn=KILL_FN, emend_back=EMEND_AT + 4, find=FIND, term_h=TERM_H,
             kill_h=KILL_H, sh_tick=s['sh_tick'], gh_tramp=GH_TRAMP, amh=AM_VT >> 16, aml=AM_VT & 0xFFFF,
             tmgr=TMGR, battle=BATTLE, tables=TABLES, objmgr=OBJMGR, dead=DEAD, rebirth=REBIRTH,
             acc=E_ACC, em=E_EM, id=E_ID, h=E_H, t=E_T, key=E_KEY, obj=E_OBJ, oid=E_OID, mgr=E_MGR, bat=E_BAT, fl=E_FL,
             glow_term=4 * GLOW_TERM, glow_n=GLOW_N)
    out = '# --- the command tables\' fallbacks ' + '-' * 60 + '\nmt_lookup:\n'
    for k, name in enumerate(NAMES):
        c = crc(name)
        out += """        lis r12, 0x%04X
        ori r12, r12, 0x%04X
        cmplw r3, r12
        bne mtl_%d
        li r3, %d
        blr
mtl_%d:
""" % (c >> 16, c & 0xFFFF, k, INDEX + k, k)

    def replay(at, word, back, label, reg):
        if word >> 26 == 18:
            return LT.replay(at, word, back, label)
        return '%s:\n        .word 0x%08X\n' % (label, word) + far(back, reg)
    out += LT.replay(s['lk_none'], s['lk_none_word'], s['lk_none'] + 4, 'mtl_none') + """
mt_size1:                               # r3 index -> r0 its size (r12 free)
        addi r12, r3, -%(base)d
        cmplwi r12, %(n)d
        bge mts1_orig
        slwi r12, r12, 2
        addis r12, r12, mt_sizes@ha
        lwz r0, mt_sizes@l(r12)
""" + far(s['s1_back'], 'r12') + replay(s['s1'], s['s1_word'], s['s1_back'], 'mts1_orig', 'r12') + """
mt_size2:                               # r3 index -> r12 its size (r0 free, r11 live)
        addi r0, r3, -%(base)d
        cmplwi r0, %(n)d
        bge mts2_orig
        slwi r12, r0, 2
        addis r12, r12, mt_sizes@ha
        lwz r12, mt_sizes@l(r12)
""" + far(s['s2_back'], 'r0') + replay(s['s2'], s['s2_word'], s['s2_back'], 'mts2_orig', 'r0') + """
mt_fetch:                               # r7 index -> r0 its handler (r6 free, r12 live)
        addi r6, r7, -%(base)d
        cmplwi r6, %(n)d
        bge mtf_orig
        slwi r6, r6, 2
        addis r6, r6, mt_hands@ha
        lwz r0, mt_hands@l(r6)
""" + far(s['f_back'], 'r6') + ("""
mtf_orig:
        b 0x%08X
""" % LT.bdecode(s['f'], s['f_word']) if s['f_word'] >> 26 == 18 else """
mtf_orig:
        slwi r6, r7, 2
        lwzx r0, r6, r29
""" + far(s['f_back'], 'r6'))

    # ==== 1. Motion_Get ==============================================================================================
    out += """
# --- mg_wrap: Motion_Get's handler (its handler-table word). Targets 13 / 100-299 here, every other one on to
#     acmd_ext's h_mget as it was --------------------------------------------------------------------------------
mg_wrap:
        lwz r12, 0(r7)
        cmpwi r12, 13
        beq mg_go
        addi r12, r12, -100
        cmplwi r12, 199
        ble mg_go
        b 0x%(h_mget)08X
mg_go:
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        stmw r26, 0x28(r1)
        mr r31, r5                      # script state
        mr r30, r7                      # parameters: Target, What, Variable
        mr r29, r3                      # this object's accessor
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq mg_out""" + chk('r29', 'mg_out') + """        lwz r26, 4(r30)
        cmplwi r26, 2
        bgt mg_out                      # What > 2: nothing (as h_mget)
        mr r3, r29
        lwz r4, 0(r30)
        bl mt_target
        mr. r27, r3
        beq mg_zero
        lwz r3, 0x44(r27)               # its MotionModule: the MSC wrappers call vt +0x2D4 / +0x2DC""" + chk('r3', 'mg_zero') + """        lwz r4, 0(r3)""" + chk('r4', 'mg_zero') + """        lwz r3, 0x2D4(r4)""" + code_ptr('r3', 'mg_zero') + """        lwz r3, 0x2DC(r4)""" + code_ptr('r3', 'mg_zero') + """        lis r12, %(nc_args)d@ha
        addi r12, r12, %(nc_args)d@l
        cmpwi r26, 0
        bne mg_f
        li r0, 7                        # MotionModule(7): the kind
        stw r0, 0(r12)
        mr r3, r27
        lis r4, 0x%(mwh)04X
        ori r4, r4, 0x%(mwl)04X
        li r5, 1
        bl 0x%(nc_msc)08X
        bl 0x%(i2f)08X
        b mg_st
mg_f:
        li r0, 1                        # MotionModuleF(1): the frame, (9): the rate
        cmpwi r26, 1
        beq mg_ff
        li r0, 9
mg_ff:
        stw r0, 0(r12)
        mr r3, r27
        lis r4, 0x%(mfh)04X
        ori r4, r4, 0x%(mfl)04X
        li r5, 1
        bl 0x%(nc_msc)08X
        stw r3, 8(r1)
        lfs f1, 8(r1)
        b mg_st
mg_zero:
        li r0, 0
        stw r0, 8(r1)
        lfs f1, 8(r1)
mg_st:
        mr r3, r29
        lwz r4, 8(r30)
        bl 0x%(nc_set)08X
mg_out:
        lwz r3, 8(r31)
        cmpwi r3, -1
        bne mg_ret
        lwz r11, 4(r31)
        addi r11, r11, 16
        stw r11, 4(r31)
        li r3, 2
mg_ret:
        lmw r26, 0x28(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        blr

# --- mt_target(r3 accessor, r4 target 13 / 100 + N / 200 + N) -> r3 its accessor, or 0 ----------------------------
mt_target:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        stw r30, 0x18(r1)
        mr r30, r4
        cmpwi r4, 13
        bne mtg_art
        bl mt_owner
        b mtg_out
mtg_art:
        addi r4, r4, -100
        cmplwi r4, 99
        bgt mtg_own
        bl mt_art
        b mtg_out
mtg_own:
        addi r30, r30, -200
        cmplwi r30, 99
        bgt mtg_none
        bl mt_owner
        cmpwi r3, 0
        beq mtg_out
        mr r4, r30
        bl mt_art
        b mtg_out
mtg_none:
        li r3, 0
mtg_out:
        lwz r30, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- mt_owner(r3 accessor) -> r3 the owner's accessor (a fighter: itself; else LinkModule link 0's object), or 0 ---
mt_owner:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        stw r30, 0x18(r1)
        mr r31, r3""" + chk('r31', 'mto_none') + """        bl 0x%(nc_slot)08X
        cmpwi r3, 0
        beq mto_link
        mr r3, r31                      # a fighter: itself
        b mto_out
mto_link:
        lwz r30, 0x68(r31)              # LinkModule""" + chk('r30', 'mto_none') + """        lwz r12, 0(r30)""" + chk('r12', 'mto_none') + """        lwz r0, 0x5C(r12)""" + code_ptr('r0', 'mto_none', 'r11') + """        lwz r0, 0x6C(r12)""" + code_ptr('r0', 'mto_none', 'r11') + """        mr r3, r30
        li r4, 0
        lwz r12, 0(r3)
        lwz r12, 0x5C(r12)
        mtctr r12
        bctrl                           # link 0 there?
        cmpwi r3, 0
        beq mto_none
        mr r3, r30
        li r4, 0
        li r5, 1
        lwz r12, 0(r3)
        lwz r12, 0x6C(r12)
        mtctr r12
        bctrl                           # its object id
        mr r30, r3
        mr r4, r3
        lis r3, %(objmgr)d@ha
        lwz r3, %(objmgr)d@l(r3)
""" + far(ID2OBJ, link=True) + """        cmpwi r3, 0
        beq mto_none""" + chk('r3', 'mto_none') + """        lwz r0, 0(r3)
        cmplw r0, r30
        bne mto_none
        lbz r0, 0x1E(r3)
        cmplwi r0, 4
        blt mto_none
        lwz r3, 0xC(r3)""" + chk('r3', 'mto_none') + """        b mto_out
mto_none:
        li r3, 0
mto_out:
        lwz r30, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- mt_art(r3 accessor, r4 article id) -> r3 the newest live article of that id's accessor, or 0. Leaf ------------
mt_art:""" + chk('r3', 'mta_none') + """        lwz r5, 0x4C(r3)                # ArticleModule""" + chk('r5', 'mta_none') + """        lwz r0, 0(r5)
        lis r12, 0x%(amh)04X
        ori r12, r12, 0x%(aml)04X
        cmplw r0, r12
        bne mta_none                    # (the dummy one: no articles)
        lwz r6, 8(r5)                   # capacity
        cmpwi r6, 0
        ble mta_none
        cmplwi r6, 256
        bgt mta_none
        lwz r7, 0xC(r5)                 # count
        cmpwi r7, 0
        ble mta_none
        cmplw r7, r6
        bgt mta_none
        lwz r8, 0x10(r5)                # head
        lwz r9, 0x18(r5)                # records""" + chk('r9', 'mta_none') + """        addi r7, r7, -1                 # from the newest
mta_loop:
        add r10, r8, r7
        divwu r11, r10, r6
        mullw r11, r11, r6
        subf r10, r11, r10
        slwi r10, r10, 2
        lwzx r10, r9, r10""" + chk('r10', 'mta_next') + """        lwz r0, 4(r10)
        cmplw r0, r4
        bne mta_next
        lwz r3, 0(r10)                  # its accessor""" + chk('r3', 'mta_none') + """        blr
mta_next:
        addi r7, r7, -1
        cmpwi r7, 0
        bge mta_loop
mta_none:
        li r3, 0
        blr
"""

    # ==== 2. persistent trails =======================================================================================
    def tab(reg):
        return """
        lis %(r)s, mt_tab@ha
        addi %(r)s, %(r)s, mt_tab@l""" % dict(r=reg)
    out += """
# --- mt_cap: the trail create's end (CAP_AT, `mr r3, r31`: r31 the handle, r30 the EffectModule, r0 live). Armed by
#     Trail_Start for its EffectModule: takes the handle, disarms. r11 r12 only -----------------------------------------
mt_cap:
        lis r12, mt_arm@ha
        addi r12, r12, mt_arm@l
        lwz r11, 0(r12)
        cmpwi r11, 0
        beq mc_out
        cmplw r11, r30
        bne mc_out
        stw r31, 4(r12)                 # mt_caph
        li r11, 0
        stw r11, 0(r12)
mc_out:
        mr r3, r31
        b 0x%(cap_back)08X

# --- mt_term: terminate-by-key's call of the trail terminate (r3 the trail, r10 the mask; r3-r5 r9 r10 live) and
#     mt_kill: kill-by-key's call of the kill (r3 the manager, r4 the trail, r31 the mask). A recorded trail is
#     skipped, unless its EffectModule is the one being ended (mt_note): then a kill frees its entry, a terminate marks
#     it fading. r0 r11 r12 ctr only -------------------------------------------------------------------------------
mt_term:
        andi. r0, r10, 0x3FFF
        cmplwi r0, 0x3FFF
        bne mtt_go""" + tab('r12') + """
        li r0, %(ntr)d
        mtctr r0
mtt_loop:
        lwz r0, %(t)d(r12)
        cmplw r0, r3
        bne mtt_next
        lwz r0, %(acc)d(r12)
        cmpwi r0, 0
        beq mtt_next
        lwz r0, %(h)d(r12)
        lwz r11, 0(r3)
        cmplw r0, r11
        bne mtt_next
        lwz r0, %(em)d(r12)
        lis r11, mt_note@ha
        lwz r11, mt_note@l(r11)
        cmplw r0, r11
        beq mtt_end
        blr                             # ours: kept up
mtt_end:
        li r0, 1
        stw r0, %(fl)d(r12)             # the object's end: it fades as asked
        b mtt_go
mtt_next:
        addi r12, r12, %(tent)d
        bdnz mtt_loop
mtt_go:
        b 0x%(term_fn)08X

mt_kill:
        andi. r0, r31, 0x3FFF
        cmplwi r0, 0x3FFF
        bne mtk_go""" + tab('r12') + """
        li r0, %(ntr)d
        mtctr r0
mtk_loop:
        lwz r0, %(t)d(r12)
        cmplw r0, r4
        bne mtk_next
        lwz r0, %(acc)d(r12)
        cmpwi r0, 0
        beq mtk_next
        lwz r0, %(h)d(r12)
        lwz r11, 0(r4)
        cmplw r0, r11
        bne mtk_next
        lwz r0, %(em)d(r12)
        lis r11, mt_note@ha
        lwz r11, mt_note@l(r11)
        cmplw r0, r11
        beq mtk_end
        blr                             # ours: kept up
mtk_end:
        li r0, 0
        stw r0, %(acc)d(r12)            # the object's end: killed, its entry freed
        b mtk_go
mtk_next:
        addi r12, r12, %(tent)d
        bdnz mtk_loop
mtk_go:
        b 0x%(kill_fn)08X

# --- mt_emend: EffectModule vt +0x1C (the object's end-all, EMEND_AT): the EffectModule noted around the original
#     (the previous note put back after). r3-r10 untouched into it, r3 / f1 back unchanged -------------------------
mt_emend:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        lis r12, mt_note@ha
        lwz r11, mt_note@l(r12)
        stw r11, 0x10(r1)
        stw r3, mt_note@l(r12)
        bl mte_orig
        lis r12, mt_note@ha
        lwz r11, 0x10(r1)
        stw r11, mt_note@l(r12)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr
mte_orig:
        mflr r0
        b 0x%(emend_back)08X

# --- mt_ver(r3 entry) -> r3 its trail if it is still the one recorded (same manager and battle, the handle finds the
#     same trail, its key the same), else 0. r0 r3 r4 r11 r12 -----------------------------------------------------
mt_ver:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        mr r31, r3
        lis r12, %(tmgr)d@ha
        lwz r3, %(tmgr)d@l(r12)""" + chk('r3', 'mtv_none') + """        lwz r0, %(mgr)d(r31)
        cmplw r0, r3
        bne mtv_none
        lis r12, %(battle)d@ha
        lwz r12, %(battle)d@l(r12)
        lwz r0, %(bat)d(r31)
        cmplw r0, r12
        bne mtv_none
        lwz r4, %(h)d(r31)
        cmpwi r4, 0
        beq mtv_none
        bl 0x%(find)08X
        cmpwi r3, 0
        beq mtv_out
        lwz r0, %(t)d(r31)
        cmplw r0, r3
        bne mtv_none
        lwz r0, 0x38(r3)
        lwz r11, %(key)d(r31)
        cmplw r0, r11
        beq mtv_out
mtv_none:
        li r3, 0
mtv_out:
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- mt_free(r3 entry): emptied. Leaf: r0 r11 ------------------------------------------------------------------
mt_free:
        li r0, 0
        li r11, %(tent)d
mf_loop:
        addi r11, r11, -4
        stwx r0, r3, r11
        cmpwi r11, 0
        bgt mf_loop
        blr

# --- mt_end(r3 entry, r4 frames): its trail, if still the one recorded: frames > 0 fades it (the entry kept, fading;
#     dropped once the manager frees it), else killed and the entry freed. Not ours any more: the entry freed, no
#     call ------------------------------------------------------------------------------------------------------------
mt_end:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        stw r30, 0x18(r1)
        mr r31, r3
        mr r30, r4
        bl mt_ver
        cmpwi r3, 0
        beq me_free
        lwz r3, %(mgr)d(r31)
        lwz r4, %(h)d(r31)
        cmpwi r30, 0
        ble me_kill
        mr r5, r30
        li r6, 0
        bl 0x%(term_h)08X
        li r0, 1
        stw r0, %(fl)d(r31)
        b me_out
me_kill:
        bl 0x%(kill_h)08X
me_free:
        mr r3, r31
        bl mt_free
me_out:
        lwz r30, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- mt_obj(r3 accessor) -> r3 its live battle object (categories 0 1 2 4: fighters, weapons, 2, items), or 0. Leaf
mt_obj:
        lis r12, %(tables)d@ha
        lwz r12, %(tables)d@l(r12)""" + chk('r12', 'mo_none')
    for cat, stride, _at in CATS:
        out += """        lwz r11, %(o)d(r12)""" % dict(o=4 * cat) + chk('r11', 'mo_c%d' % cat) + """        lwz r10, 8(r11)
        lwz r11, 0(r11)""" + chk('r11', 'mo_c%d' % cat) + """        cmplwi r10, 0x400
        bgt mo_c%(c)d
        cmpwi r10, 0
        ble mo_c%(c)d
        mtctr r10
mo_l%(c)d:
        lwz r0, 0xC(r11)
        cmplw r0, r3
        bne mo_n%(c)d
        lbz r0, 0x1E(r11)
        cmplwi r0, 4
        blt mo_n%(c)d
        mr r3, r11
        blr
mo_n%(c)d:
        addis r11, r11, %(sh)d
        addi r11, r11, %(sl)d
        bdnz mo_l%(c)d
mo_c%(c)d:
""" % dict(c=cat, sh=(stride + 0x8000) >> 16, sl=stride - (((stride + 0x8000) >> 16) << 16))
    out += """mo_none:
        li r3, 0
        blr

# --- h_tst: Trail_Start(ID, Sword_Glow's 26). Frame 0x60, r20-r31 (r20 / r21 used: saved) --------------------------------------------------
h_tst:
        stwu r1, -0x60(r1)
        mflr r0
        stw r0, 0x64(r1)
        stmw r20, 0x30(r1)
        mr r31, r5
        mr r30, r7
        mr r29, r3
        mr r24, r4
        mr r23, r6
        li r28, %(tsz)d
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq mt_out""" + chk('r29', 'mt_out') + """        lwz r27, 0xA0(r29)              # EffectModule""" + chk('r27', 'mt_out') + tab('r26') + """
        li r25, %(ntr)d
ts_same:                                # this object's trail of this ID (not fading): replaced
        lwz r0, %(acc)d(r26)
        cmplw r0, r29
        bne ts_snext
        lwz r0, %(id)d(r26)
        lwz r11, 0(r30)
        cmpw r0, r11
        bne ts_snext
        lwz r0, %(fl)d(r26)
        andi. r0, r0, 1
        bne ts_snext
        mr r3, r26
        li r4, 0
        bl mt_end
ts_snext:
        addi r26, r26, %(tent)d
        addi r25, r25, -1
        cmpwi r25, 0
        bne ts_same""" + tab('r26') + """
        li r25, %(ntr)d
ts_free:
        lwz r0, %(acc)d(r26)
        cmpwi r0, 0
        beq ts_have
        addi r26, r26, %(tent)d
        addi r25, r25, -1
        cmpwi r25, 0
        bne ts_free
        b mt_out                        # table full: nothing
ts_have:
        mr r3, r29
        bl mt_obj
        mr. r25, r3
        beq mt_out
        lis r12, mt_prm@ha
        addi r12, r12, mt_prm@l
        li r11, 0
ts_copy:
        addi r10, r11, 4
        lwzx r0, r30, r10
        stwx r0, r12, r11
        addi r11, r11, 4
        cmpwi r11, %(glow4)d
        blt ts_copy
        li r0, 0
        stw r0, %(glow_term)d(r12)      # Terminate 0: never the action's end
        lis r12, mt_arm@ha
        addi r12, r12, mt_arm@l
        stw r27, 0(r12)                 # armed for this EffectModule
        stw r0, 4(r12)
        lis r5, mt_fst@ha
        addi r5, r5, mt_fst@l
        stw r0, 4(r5)
        stw r0, 8(r5)                   # (not -1: Sword_Glow doesn't step)
        stw r0, 0xC(r5)
        mr r3, r29
        mr r4, r24
        mr r6, r23
        lis r7, mt_prm@ha
        addi r7, r7, mt_prm@l
""" + far(SWORD_GLOW, link=True) + """        lis r12, mt_arm@ha
        addi r12, r12, mt_arm@l
        lwz r22, 4(r12)                 # the handle (0: none made)
        li r0, 0
        stw r0, 0(r12)
        stw r0, 4(r12)
        cmpwi r22, 0
        beq mt_out
        lis r12, %(tmgr)d@ha
        lwz r3, %(tmgr)d@l(r12)""" + chk('r3', 'mt_out') + """        mr r21, r3
        mr r4, r22
        bl 0x%(find)08X
        mr. r20, r3
        beq mt_out
        stw r27, %(em)d(r26)
        lwz r0, 0(r30)
        stw r0, %(id)d(r26)
        stw r22, %(h)d(r26)
        stw r20, %(t)d(r26)
        lwz r0, 0x38(r20)
        stw r0, %(key)d(r26)
        stw r25, %(obj)d(r26)
        lwz r0, 0(r25)
        stw r0, %(oid)d(r26)
        stw r21, %(mgr)d(r26)
        lis r12, %(battle)d@ha
        lwz r0, %(battle)d@l(r12)
        stw r0, %(bat)d(r26)
        li r0, 0
        stw r0, %(fl)d(r26)
        stw r29, %(acc)d(r26)           # (last: in use)
        b mt_out

# --- h_tsp: Trail_Stop(ID, FadeTime) ---------------------------------------------------------------------------
h_tsp:
        stwu r1, -0x60(r1)
        mflr r0
        stw r0, 0x64(r1)
        stmw r20, 0x30(r1)
        mr r31, r5
        mr r30, r7
        mr r29, r3
        li r28, %(tpz)d
        lbz r0, 8(r6)
        cmpwi r0, 0
        beq mt_out""" + chk('r29', 'mt_out') + tab('r26') + """
        li r25, %(ntr)d
tp_loop:
        lwz r0, %(acc)d(r26)
        cmplw r0, r29
        bne tp_next
        lwz r0, %(fl)d(r26)
        andi. r0, r0, 1
        bne tp_next
        lwz r11, 0(r30)
        cmpwi r11, -1
        beq tp_this
        lwz r0, %(id)d(r26)
        cmpw r0, r11
        bne tp_next
tp_this:
        mr r3, r26
        lwz r4, 4(r30)
        bl mt_end
tp_next:
        addi r26, r26, %(tent)d
        addi r25, r25, -1
        cmpwi r25, 0
        bne tp_loop

# --- the handlers' epilogue: step over the command (r28 bytes) when running ---------------------------------------
mt_out:
        lwz r3, 8(r31)
        cmpwi r3, -1
        bne mt_ret
        lwz r11, 4(r31)
        add r11, r11, r28
        stw r11, 4(r31)
        li r3, 2
mt_ret:
        lmw r20, 0x30(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        blr

# --- mt_sweep(r3 kind): every entry in use. kind 0 the tick (gone -> dropped; fading -> kept; the object not live,
#     a fighter Dead / Rebirth -> killed), else the set-up of accessor r3 (its trails killed). r26-r31 saved -------
mt_sweep:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r26, 0x10(r1)
        mr r29, r3""" + tab('r31') + """
        li r30, %(ntr)d
mw_loop:
        lwz r28, %(acc)d(r31)
        cmpwi r28, 0
        beq mw_next
        cmpwi r29, 0
        beq mw_tick
        cmplw r28, r29
        bne mw_next
        b mw_kill
mw_tick:
        mr r3, r31
        bl mt_ver
        cmpwi r3, 0
        beq mw_drop
        lwz r0, %(fl)d(r31)
        andi. r0, r0, 1
        bne mw_next                     # fading: the manager ends it
        lwz r27, %(obj)d(r31)""" + chk('r27', 'mw_kill') + """        lwz r0, 0(r27)
        lwz r11, %(oid)d(r31)
        cmplw r0, r11
        bne mw_kill
        lwz r0, 0xC(r27)
        cmplw r0, r28
        bne mw_kill
        lbz r0, 0x1E(r27)
        cmplwi r0, 4
        blt mw_kill
        rlwinm. r0, r11, 4, 28, 31      # category 0: a fighter
        bne mw_next
        lwz r12, 0x20(r28)              # its StatusModule""" + chk('r12', 'mw_next') + """        lwz r0, 0x48(r12)
        cmpwi r0, %(dead)d
        beq mw_kill
        cmpwi r0, %(rebirth)d
        bne mw_next
mw_kill:
        mr r3, r31
        li r4, 0
        bl mt_end
        b mw_next
mw_drop:
        mr r3, r31
        bl mt_free
mw_next:
        addi r31, r31, %(tent)d
        addi r30, r30, -1
        cmpwi r30, 0
        bne mw_loop
        lmw r26, 0x10(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# --- mt_tick: tsu_frame's bl (TICK_AT), once a battle object world step: the sweep, then on to status_trail's sh_tick
#     (r3 its argument kept; r0, r3-r31 and cr back) -------------------------------------------------------
mt_tick:
        stwu r1, -0x90(r1)
        stw r0, 0x8C(r1)
        mflr r0
        stw r0, 0x94(r1)
        stmw r3, 0x10(r1)
        mfcr r0
        stw r0, 0x88(r1)
        li r3, 0
        bl mt_sweep
        lwz r0, 0x88(r1)
        mtcrf 0xFF, r0
        lmw r3, 0x10(r1)
        lwz r0, 0x94(r1)
        mtlr r0
        lwz r0, 0x8C(r1)
        addi r1, r1, 0x90
        b 0x%(sh_tick)08X

# --- mt_wmr: the object's set-up (WM_RESET -> MT_TRAMP; r31 its accessor): its trails killed, then got_hit's chain
#     (r0, r3-r31 and cr back, as got_hit's gh_wmr keeps them)
mt_wmr:
        stwu r1, -0x90(r1)
        stw r0, 0x8C(r1)
        mflr r0
        stw r0, 0x94(r1)
        stmw r3, 0x10(r1)
        mfcr r0
        stw r0, 0x88(r1)
        mr r3, r31""" + chk('r3', 'mw_skip') + """        bl mt_sweep
mw_skip:
        lwz r0, 0x88(r1)
        mtcrf 0xFF, r0
        lmw r3, 0x10(r1)
        lwz r0, 0x94(r1)
        mtlr r0
        lwz r0, 0x8C(r1)
        addi r1, r1, 0x90
        b 0x%(gh_tramp)08X

# --- data -------------------------------------------------------------------------------------------------------
mt_arm:                                 # the EffectModule Trail_Start armed (0 none), then the handle taken
        .word 0
mt_caph:
        .word 0
mt_note:                                # the EffectModule whose end-all runs (0 none)
        .word 0
mt_fst:                                 # Sword_Glow's script state (+8 0: not stepped)
        .word 0
        .word 0
        .word 0
        .word 0
mt_prm:                                 # Sword_Glow's parameters (Terminate 0)
""" + ''.join('        .word 0\n' for _ in range(GLOW_N)) + """mt_sizes:
""" + ''.join('        .word %d\n' % SIZES[n] for n in NAMES) + """mt_hands:
""" + ''.join('        .word 0x%08X\n' % h for h in hands)
    D.update(tsz=4 * SIZES['Trail_Start'], tpz=4 * SIZES['Trail_Stop'], glow4=4 * GLOW_N)
    return out % D


def build(orig):
    s = find(orig)
    hands = [0] * len(NAMES)
    for _p in range(2):
        a = Asm(CODE_AT)
        a.labels.update(mt_tab=TABLE_AT)
        a.asm(src(s, hands))
        a.labels.update(mt_tab=TABLE_AT)
        hands = [a.addr(HANDLERS[n]) for n in NAMES]
    words = a.words()
    assert CODE_AT + 4 * len(words) <= TABLE_AT, 'cave too big: 0x%08X' % (CODE_AT + 4 * len(words))
    out = {CAVE: MAGIC}
    out.update({CODE_AT + 4 * i: w for i, w in enumerate(words)})
    L = a.labels
    out[s['lk_none']] = LT.branch(s['lk_none'], L['mt_lookup'])
    out[s['s1']] = LT.branch(s['s1'], L['mt_size1'])
    out[s['s2']] = LT.branch(s['s2'], L['mt_size2'])
    out[s['f']] = LT.branch(s['f'], L['mt_fetch'])
    out[s['mg_slot']] = L['mg_wrap']
    out[CAP_AT] = LT.branch(CAP_AT, L['mt_cap'])
    out[TERM_AT] = LT.branch(TERM_AT, L['mt_term']) | 1
    out[KILL_AT] = LT.branch(KILL_AT, L['mt_kill']) | 1
    out[EMEND_AT] = LT.branch(EMEND_AT, L['mt_emend'])
    out[TICK_AT] = LT.branch(TICK_AT, L['mt_tick']) | 1
    out[WM_RESET] = LT.branch(WM_RESET, MT_TRAMP)
    out[MT_TRAMP] = LT.branch(MT_TRAMP, L['mt_wmr'])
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
    """Trail_Start / Trail_Stop's entries and Motion_Get's new Target text in tools/Sm4shCommand/param_labels.json
    (apply_param_labels.py then puts them in Events.cfg and tools/acmd_info.json; group, help and examples from
    acmd_ext_help.py)"""
    import json
    from acmd_ext_help import GROUP, HELP, EXAMPLES
    d = json.load(open(path))
    glow = d['D7F6CBCD']                     # Sword_Glow (a game command: its hash isn't the name's CRC)
    for name, params, desc in NEW_CMDS:
        e = {'_command': name, '_new': True, '_name': name, '_size': 1 + len(params), '_desc': desc,
             '_format': [t for _n, t, _d in params]}
        for k, (pname, _t, pdesc) in enumerate(params):
            if pdesc is None:
                g = GLOW_NAMES.index(pname)
                pdesc = _GLOW_TERM_DESC if g == GLOW_TERM else 'As Sword_Glow\'s %s: %s' % (pname, glow[str(g)]['desc'])
            e[str(k)] = {'name': pname, 'desc': pdesc, 'confidence': 'high'}
        e['_example'] = EXAMPLES.get(name, [])
        e['_group'], e['_help'] = GROUP.get(name), HELP.get(name, [])
        d['%08X' % crc(name)] = e
    mg = d['%08X' % crc('Motion_Get')]
    mg['0']['desc'] = MOTION_TARGET
    mg['_example'] = EXAMPLES.get('Motion_Get', [])
    mg['_group'], mg['_help'] = GROUP.get('Motion_Get'), HELP.get('Motion_Get', [])
    json.dump(dict(sorted(d.items())), open(path, 'w'), indent=1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', help='got_hit\'s executable (be400445)')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    p.add_argument('--labels', help='update this param_labels.json')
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
        sys.stderr.write('motion_trail: %d words, indices %d-%d (%s), code end 0x%08X, TABLE 0x%08X\n' % (
            len(out) - 2, INDEX, INDEX + len(NAMES) - 1, ' '.join('0x%08X' % crc(n) for n in NAMES),
            L['mt_hands'] + 4 * len(NAMES), TABLE_AT))
    else:
        sys.stderr.write('motion_trail: already applied\n')


if __name__ == '__main__':
    main()
