#!/usr/bin/env python3
"""Variables in the number fields of effect, speed, motion-rate, position / rotation and the mod's own ACMD commands
(acmd_vars v1): prints rpx_patch.py arguments for an executable of tools/exe_chain.py's chain.

  python3 tools/acmd_vars_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/acmd_vars_cave.py --list            the covered commands and fields (docs / Sm4shCommand)
  python3 tools/acmd_vars_cave.py --cs FILE.cs      Sm4shCommand's table of them (ACMDVarFields.cs)

The encoding is the Extra hitboxes' (exe_v43, docs/acmd-extra-commands.md "Variables in Extra hitboxes"): a covered
field's parameter word in 0x01000000 - 0x1FFFFFFF is a variable (VAR_n, a New_Var, the mod's variables, the game's
floats / ints), bits 20 - 23 its flags (0x00100000 FOLLOW, 0x00200000 WORLD, 0x00400000 NEG); the rest is the ID. No
real value of a covered field is such a word (as a float 2.4e-38 - 1e-19, as an int 16M or more), and the fields that
hold IDs, hashes, bones or enums are not covered, so a script written with numbers reads exactly as before.

One mechanism for every command (no handler is changed):
- FETCH_AT 0x02BEE854 (the interpreter's `mtctr r0` after it has the handler in r0, the command's index in r7; every
  path of the command-table fetch chain comes back here) -> `b TRAMP_F` (0x037EE504, the Havok cave's zero run: the
  region is out of a `b`'s reach; back through TRAMP_B 0x037EE500 `b 0x02BEE858`) -> av_fetch: a covered index
  (AV_IDX bytes for indices < 640, AV_BIG pairs above) makes ctr av_wrap, with r0 the handler and r11 the command's
  descriptor (both untouched up to the interpreter's bctrl); anything else goes on as before.
- av_wrap (the handler's call, r3 accessor, r4, r5 state, r6 exec, r7 parameters): not executed, or no covered field
  holds a variable (and no FOLLOW entry could need ending): a tail call of the handler, nothing else. Otherwise each
  variable field's value is read (WorkModule get_float vt +0x44, get_int vt +0x84 + int->float for 0x1xxxxxxx), |NEG
  negated, |WORLD (horizontal fields only) times the facing (PostureModuleF(0)), an int field rounded (halves away
  from 0), and written into the command's own parameter word; the handler runs; the words are put back.
- FOLLOW (the commands whose descriptor allows it): the command is recorded (AV_TAB, 24 entries: the accessor, the
  index, the handler, the words with the FOLLOW fields' variables and the other fields' values, the motion kind, for
  the LAST_EFFECT setters the effect's handle) and run again every frame by FRAME_AT 0x02C5F430 (`b` to the chain
  there, now `b av_fhook` first; every object, every frame it moves, after its ACMD: not in hitlag) with its FOLLOW
  fields read again, on a script state of its own (it never steps a script). Mode 2 (the LAST_EFFECT setters) runs it
  with the EffectModule's last-effect handle (+0x14, vt +0x2FC's getter checked) set to the recorded effect's for the
  call. It ends when the object's motion (animation) kind changes, when the same command runs again on the object (for
  the setters: on the same effect), when the effect is gone (mode 2: the manager's record no longer holds the handle),
  when the object is set up again (WM_RESET 0x02BF5864 -> `b TRAMP_W` 0x037EE508 -> av_wmr, then the chain the hook
  had), or, with the table full, the oldest goes.

Space: tools/exe_layout.py region 'acmd_vars' (0x04C25000 - 0x04C28000; the text grows to it): 'AVR1', the replaced
words' old targets, code, the descriptors, then AV_TAB at the end (writable: inside the rollback snapshot's cave range,
which runs to the text's end).
"""
import argparse
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402

CAVE, LIMIT = XL.span('acmd_vars')
MAGIC = 0x41565231               # 'AVR1'
CODE_AT = CAVE + 0x10
FETCH_AT, FETCH_WORD, FETCH_BACK = 0x02BEE854, 0x7C0903A6, 0x02BEE858
FRAME_AT = 0x02C5F430            # the motion step after the frame's ACMD (a `b` to the per-frame chain)
WM_RESET = 0x02BF5864            # the object's set-up (a `b` to the reset chain's trampoline)
TRAMP_B, TRAMP_F, TRAMP_W = 0x037EE500, 0x037EE504, 0x037EE508   # zero in c5f30431 (the Havok cave's zero run
                                 # 0x037EE4DC - 0x037EE510): back to FETCH_BACK, to av_fetch, to av_wmr
CMD_HANDLERS, CMD_SIZES, CRC_TABLE, N_VANILLA = 0x10350ED8, 0x100FA198, 0x100FAAB8, 584
LOOKUP = 0x02BEE154              # (r3 CRC) -> r3 index (the game's search, then the mod's fallbacks)
POSTURE_FW = 0x030B2AF0          # MSC PostureModuleF wrapper (op 0: the facing; r3 the float's bits)
MOTION_W = 0x030B2A48            # MSC MotionModule wrapper (op 7: the current motion kind)
EFFECT_MGR = 0x10353CA4          # [EFFECT_MGR] the effect manager: record i (handle >> 24, < 100) at +0x4040 + 0x1C0 i
EM_LAST_GETTER = (0x80630014, 0x4E800020)      # EffectModule vt +0x2FC: lwz r3, 0x14(r3); blr
NIDX = 640                       # indices below it: AV_IDX bytes; others: AV_BIG {u16 index, u16 descriptor}
N_TAB, TENT = 24, 0xA0           # FOLLOW entries
MAXP = 32                        # parameters a descriptor covers
DSZ = 0x14                       # descriptor: +0 parameters, +1 FOLLOW mode, +4 the kinds (a nibble each, 8 a word)
FOLLOW, WORLD, NEG = 0x00100000, 0x00200000, 0x00400000
FLAG_MASK = 0x00F00000
# field kinds
K_FLOAT, K_HORIZ, K_INT = 1, 2, 3
# FOLLOW modes: 0 read once (|FOLLOW is ignored), 1 the command again every frame, 2 again on the recorded effect
F_NONE, F_REPLAY, F_EFFECT = 0, 1, 2
HORIZ = {'X', 'X1', 'X2', 'X3', 'Ex', 'SpeedX', 'Fwd', 'SourceX'}

# --- the covered commands: (name, the fields that take a variable, FOLLOW mode). Vanilla fields: every field the
# game's handler reads as a float (lfs; checked by tools/acmd_vars_test.py), less the unused ones; horizontal
# offsets / speeds (HORIZ) also take |WORLD. Ints (K_INT): the fields named in INTS.
EFFECTS = [
    ('Graphic_Effect', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('Graphic_Effect2', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('Graphic_Effect3', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('Graphic_Effect4', 'X Y Z XRot YRot ZRot Size'),
    ('Graphic_Effect5', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('Graphic_Effect6', 'X Y Z XRot YRot ZRot Size Alpha'),
    ('Graphic_Effect7', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot Alpha'),
    ('External_Graphic', 'X Y Z XRot YRot ZRot Size'),
    ('External_Graphic_Effect2', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_ATTR', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_COLOR', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot Red Green '
                     'Blue'),
    ('EFFECT_COLOR_WORK', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_CONTINUAL', 'Size'),
    ('EFFECT_FLIP', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_FLIP_ALPHA', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot Alpha'),
    ('EFFECT_FLIP_COLOR', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot Red '
                          'Green Blue'),
    ('EFFECT_FLW_POS_NO_STOP', 'X Y Z RotX RotY RotZ Scale'),
    ('EFFECT_FLW_POS_STR', 'X Y Z RotX RotY RotZ Scale'),
    ('EFFECT_FLW_POS_STRENGTH', 'X Y Z RotX RotY RotZ Scale Strength Rate'),
    ('EFFECT_FLW_POS_UNSYNC_VIS', 'X Y Z RotX RotY RotZ Scale'),
    ('EFFECT_FLW_UNSYNC_VIS', 'X Y Z RotX RotY RotZ Scale'),
    ('EFFECT_FOLLOW_COLOR', 'X Y Z XRot YRot ZRot Size Red Green Blue'),
    ('EFFECT_FOLLOW_FLIP', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_FLIP_ALPHA', 'X Y Z XRot YRot ZRot Size Alpha'),
    ('EFFECT_FOLLOW_FLIP_COLOR', 'X Y Z XRot YRot ZRot Size Red Green Blue'),
    ('EFFECT_FOLLOW_FLIP_RND', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_FOLLOW_FLIP_work_form', 'X Y Z RotX RotY RotZ Scale'),
    ('EFFECT_FOLLOW_LIGHT', 'X Y Z XRot YRot ZRot Size Red Green Blue LightIntensity LightX LightY LightZ'),
    ('EFFECT_FOLLOW_NO_STOP_FLIP', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_NO_STOP_SLOW_ALL', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_NO_STOP_WITH_HANDLE', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_NO_STOP_work_form', 'X Y Z RotX RotY RotZ Scale'),
    ('EFFECT_FOLLOW_RND_WORK', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_FOLLOW_STR', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_STRENGTH', 'X Y Z XRot YRot ZRot Size Strength SizePerStrength'),
    ('EFFECT_FOLLOW_SYNC_PARENT', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_UNSYNC_VIS_WHOLE', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_WITH_HANDLE', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_WORK', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_FOLLOW_VARIATION', 'X Y Z RotX RotY RotZ Size'),
    ('EFFECT_FOLLOW_value_form', 'X Y Z RotX RotY RotZ Scale'),
    ('EFFECT_GLOBAL', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_GLOBAL_FOLLOW', 'X Y Z XRot YRot ZRot Size'),
    ('EFFECT_LIGHT', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot Red Green '
                     'Blue LightIntensity LightX LightY LightZ'),
    ('EFFECT_STRENGTH', 'X Y Z XRot YRot ZRot Size Strength RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot '
                        'SizePerStrength'),
    ('EFFECT_WITH_HANDLE', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_WORK', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_WORK_PR', 'Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EFFECT_WORK_R', 'X Y Z Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EM_EFFECT_CENTER', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('EM_EFFECT_DAMAGE_CENTER', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('DOWN_EFFECT', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('DOWN_EFFECT_FLIP', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('FOOT_EFFECT_FLIP', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('LANDING_EFFECT_FLIP', 'X Y Z XRot YRot ZRot Size RandomX RandomY RandomZ RandomXRot RandomYRot RandomZRot'),
    ('Sword_Glow', 'BlurLength X1 Y1 Z1 X2 Y2 Z2 X Y Z RotX RotY RotZ Size'),
    ('Sword_Glow2', 'BlurLength X Y Z X2 Y2 Z2 X3 Y3 Z3 RotX RotY RotZ Size'),
    ('AFTER_IMAGE2_ON', 'BlurLength X1 Y1 Z1 X2 Y2 Z2 X Y Z RotX RotY RotZ Size'),
    ('AFTER_IMAGE2_ON_WORK', 'BlurLength X1 Y1 Z1 X2 Y2 Z2 X Y Z RotX RotY RotZ Size'),
    ('AFTER_IMAGE3_ON_WORK', 'BlurLength X1 Y1 Z1 X2 Y2 Z2 X Y Z RotX RotY RotZ Size'),
    ('AFTER_IMAGE3_ON_ATTACH_WORK', 'BlurLength X1 Y1 Z1 X2 Y2 Z2 X Y Z RotX RotY RotZ Size'),
    ('AFTER_IMAGE_27_arg_sword_trail_form', 'BlurLength X1 Y1 Z1 X2 Y2 Z2 Ex Ey Ez Erx Ery Erz Size'),
    ('AFTER_IMAGE_ON_WORK', 'BlurLength X1 Y1 Z1 X2 Y2 Z2 X Y Z RotX RotY RotZ Size'),
    ('Change_Overlay', 'Transition Red Green Blue Alpha'),
    ('Flash_Light_Effect', 'Red Blue Green Alpha SourceX SourceY'),
    ('Change_Flash_Light_Color', 'TransitionFrames Red Blue Green Alpha'),
    ('AREA_WIND_2ND', 'Speed Angle X Y Width Height'),
    ('AREA_WIND_2ND_RAD', 'Speed Decay X Y Radius'),
    ('MATERIAL_ANIM_SET_FRAME', 'Frame'),
    ('SET_FRAME_ARTICLE', 'Frame'),
    ('SET_POS_ARTICLE', 'X Y'),
    ('SET_ROT_ARTICLE', 'RotA RotB'),
]
SETTERS = [                      # FOLLOW mode 2: again every frame on the effect they set
    ('LAST_EFFECT_SET_ALPHA', 'Alpha'),
    ('LAST_EFFECT_SET_COLOR', 'Red Green Blue'),
    ('LAST_EFFECT_SET_OFFSET_TO_CAMERA_FLAT', 'Offset'),
    ('LAST_EFFECT_SET_RATE', 'Rate'),
    ('LAST_EFFECT_SET_SCALE', 'ScaleX ScaleY ScaleZ'),
    ('LAST_PARTICLE_SET_COLOR', 'R G B'),
]
REPLAYS = [                      # FOLLOW mode 1: the command again every frame
    ('Color_Overlay', 'Red Green Blue Alpha'),
    ('FLASH_NO_STOP', 'Red Green Blue Alpha'),
    ('MATERIAL_ANIM_SET_RATE', 'Rate'),
    ('Set_Frame_Speed', 'Multiplier'),
    ('Set_Frame_Duration', 'Speed'),
    ('SET_RATE_ARTICLE', 'Rate'),
    ('ADD_SPEED_NO_LIMIT', 'SpeedX SpeedY'),
    ('Add/Set_Momentum', 'Horizontal Vertical'),
    ('Add/Set_Momentum2', 'Horizontal Vertical'),
    ('Add/Subtract_Momentum', 'Horizontal Vertical'),
    ('Add_Momentum', 'Horizontal Vertical'),
    ('SET_SPEED_EX_2_arg_form', 'SpeedX SpeedY'),
    ('SET_LIMIT_SPEED_EX', 'Horizontal Vertical'),
    ('SET_POS2', 'X Y Z'),
    ('ADD_POS', 'X Y Z'),
    ('SET_ROT', 'RotX RotY RotZ'),
    ('SET_FLOAT', 'Value'),
]
HORIZ_VANILLA = {'Add/Set_Momentum': {'Horizontal'}, 'Add/Set_Momentum2': {'Horizontal'},
                 'Add/Subtract_Momentum': {'Horizontal'}, 'Add_Momentum': {'Horizontal'}}
# the mod's own commands (tools/Sm4shCommand/param_labels.json's names): (name, floats, ints, FOLLOW mode)
MOD = [
    ('Position_Set', 'X Y Z', '', F_REPLAY),
    ('Rotation_Set', 'X Y Z', '', F_REPLAY),
    ('Position_Place', 'Fwd Up Depth', 'Frames', F_NONE),
    ('Motion_Set', 'Frame Rate', '', F_NONE),
    ('Animation_Rate_Set', 'Rate', '', F_REPLAY),
    ('Gravity_Set', 'Accel MaxFall', '', F_REPLAY),
    ('Damage_Set', 'Percent', '', F_NONE),
    ('Armor_Set', 'Threshold', '', F_NONE),
    ('Hitstun_Set', '', 'Frames', F_NONE),
    ('Hitstop_Set', '', 'Frames', F_NONE),
    ('Body_State_Set', '', 'Frames', F_NONE),
    ('Status_Set_Hold', '', 'Frames', F_NONE),
    ('Buffer_Clear', '', 'Frames', F_NONE),
    ('Buffer_Set', '', 'Frames', F_NONE),
    ('Input_Set', 'Value', '', F_NONE),
    ('Input_Compare', 'Value', '', F_NONE),
    ('Track_Target', 'Speed TurnRate Range', 'Frames', F_NONE),
    ('Var_Reset_Set', 'Value', '', F_NONE),
    ('Line_Test', 'X0 Y0 X1 Y1', '', F_NONE),
    ('Time_Scale', 'Rate', 'Frames', F_NONE),
    ('Target_Time_Scale', 'Rate', 'Frames', F_NONE),
    ('Stage_Freeze', '', 'Frames', F_NONE),
    ('Effect_Loop', '', 'FadeTime', F_NONE),
    ('Effect_Camera', 'X Y Z XRot YRot ZRot Size', 'Frames', F_NONE),
    ('Screen_Invert', 'Strength Saturation Brightness Red Green Blue', 'Frames FadeIn FadeOut', F_NONE),
    ('Outline_Set', 'Red Green Blue Alpha Tint', 'Frames FadeIn FadeOut', F_NONE),
    ('Outline_Shell', 'Red Green Blue Alpha Width', 'Frames FadeIn FadeOut', F_NONE),
    ('Trail_Start', 'X1 Y1 Z1 X2 Y2 Z2 X Y Z RotX RotY RotZ Size', 'BlurLength', F_NONE),
    ('Trail_Stop', '', 'FadeTime', F_NONE),
]
INTS = {'BlurLength'}            # vanilla int fields covered (the Sword_Glow family's trail length)
HORIZ_MOD = {'Position_Set': {'X'}, 'Position_Place': {'Fwd'}}


def _info():
    return json.load(open(os.path.join(HERE, 'acmd_info.json')))['commands']


def _labels():
    return json.load(open(os.path.join(HERE, 'Sm4shCommand', 'param_labels.json')))


def commands():
    """[(name, CRC, parameter names, {param index: kind}, FOLLOW mode, vanilla?)] in a fixed order"""
    info, labels = _info(), _labels()
    by_name = {}
    for crc, c in info.items():
        by_name.setdefault(c['name'], (int(crc, 16), c['syntax']))
    out = []
    for group, mode in ((EFFECTS, F_NONE), (SETTERS, F_EFFECT), (REPLAYS, F_REPLAY)):
        for name, fields in group:
            crc, syn = by_name[name]
            kinds = {}
            for f in fields.split():
                k = syn.index(f)
                if f in INTS:
                    kinds[k] = K_INT
                elif (f in HORIZ and name not in ('SET_LIMIT_SPEED_EX',)) or f in HORIZ_VANILLA.get(name, ()):
                    kinds[k] = K_HORIZ
                else:
                    kinds[k] = K_FLOAT
            out.append((name, crc, syn, kinds, mode, True))
    mod = {}
    for crc, c in labels.items():
        if '_group' in c:
            names = [c[k]['name'] for k in sorted([k for k in c if k.isdigit()], key=int)]
            mod.setdefault(c['_command'], (int(crc, 16), names))
    for name, floats, ints, mode in MOD:
        crc, syn = mod[name]
        assert crc == zlib.crc32(name.encode()), name
        kinds = {}
        for f in floats.split():
            kinds[syn.index(f)] = K_HORIZ if f in HORIZ_MOD.get(name, ()) else K_FLOAT
        for f in ints.split():
            kinds[syn.index(f)] = K_INT
        out.append((name, crc, syn, kinds, mode, False))
    for _n, _c, syn, kinds, _m, _v in out:
        assert len(syn) <= MAXP and max(kinds) < MAXP
    return out


def resolve(path, cmds):
    """{name: (index, handler, size words)} through the executable's own lookup and fetch (unicorn)"""
    from stage_slot_test import machine, RET
    from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_7, UC_PPC_REG_29, UC_PPC_REG_LR
    mu = machine(path)
    out = {}
    for name, crc, syn, _k, _m, _v in cmds:
        mu.reg_write(UC_PPC_REG_3, crc)
        mu.reg_write(UC_PPC_REG_1, 0x7F00F000)
        mu.reg_write(UC_PPC_REG_LR, RET)
        mu.emu_start(LOOKUP, RET, count=50000)
        idx = mu.reg_read(UC_PPC_REG_3)
        assert idx != 0xFFFFFFFF, '%s (0x%08X) is not a command of this executable' % (name, crc)
        mu.reg_write(UC_PPC_REG_7, idx)
        mu.reg_write(UC_PPC_REG_29, CMD_HANDLERS)
        mu.emu_start(0x02BEE84C, FETCH_AT, count=50000)
        out[name] = (idx, mu.reg_read(UC_PPC_REG_0))
    return out


def descriptor(syn, kinds, mode):
    ws = [0, 0, 0, 0]
    for k, kind in kinds.items():
        ws[k >> 3] |= kind << (4 * (k & 7))
    return struct.pack('>BBH4I', len(syn), mode, 0, *ws)


def src(prev_frame, prev_wm):
    D = dict(n=N_TAB, te=TENT, nidx=NIDX, dsz=DSZ, fback=TRAMP_B, prevf=prev_frame, prevw=prev_wm,
             pfh=POSTURE_FW >> 16, pfl=POSTURE_FW & 0xFFFF, mwh=MOTION_W >> 16, mwl=MOTION_W & 0xFFFF,
             emh=(EFFECT_MGR + 0x8000) >> 16, eml=EFFECT_MGR & 0xFFFF, egh=EM_LAST_GETTER[0] >> 16, egl=EM_LAST_GETTER[0] & 0xFFFF)
    def chk(reg, fail):
        """reg a pointer (4-aligned, 0x10000000 - 0x8FFFFFFF), else to fail; r0 its scratch (so never r0)"""
        assert reg != 'r0'
        return """
        rlwinm. r0, %(r)s, 0, 30, 31
        bne %(f)s
        lis r0, 0x1000
        cmplw %(r)s, r0
        blt %(f)s
        lis r0, 0x9000
        cmplw %(r)s, r0
        bge %(f)s""" % dict(r=reg, f=fail)
    return ("""
# --- constants (first: CODE_AT is 16-aligned, the lfd one 8-aligned) ----------------------------------------------
av_magic:
        .word 0x43300000
        .word 0x80000000
av_k:
        .float 0.0
av_half:
        .float 0.5
av_args:
        .word 0
        .word 0

# --- av_fetch (FETCH_AT -> TRAMP_F -> here; r0 the handler, r7 the index; r9 r11 free, cr0 free) --------------------
av_fetch:
        mtctr r0
        cmplwi r7, %(nidx)d
        bge afe_big
        lis r11, av_idx@ha
        addi r11, r11, av_idx@l
        lbzx r11, r11, r7
afe_have:
        cmpwi r11, 0
        beq afe_back
        mulli r11, r11, %(dsz)d
        lis r9, av_desc0@ha
        addi r9, r9, av_desc0@l
        add r11, r11, r9                # the descriptor (number n >= 1: av_desc0 + n x DSZ)
        lis r9, av_wrap@ha
        addi r9, r9, av_wrap@l
        mtctr r9
afe_back:
        b 0x%(fback)08X
afe_big:
        lis r9, av_big@ha
        addi r9, r9, av_big@l
afe_bl:
        lhz r11, 0(r9)
        cmplwi r11, 0xFFFF
        beq afe_back
        cmplw r11, r7
        beq afe_bf
        addi r9, r9, 4
        b afe_bl
afe_bf:
        lhz r11, 2(r9)
        b afe_have

# --- av_wrap (the handler's call: r3 accessor, r4, r5 state, r6 exec, r7 parameters; r0 the handler, r11 the
#     descriptor) ----------------------------------------------------------------------------------------------------
av_wrap:
        lbz r12, 8(r6)
        cmpwi r12, 0
        beq aw_tail                     # not executed: as before
        lbz r10, 0(r11)
        li r9, 0
aw_q:
        cmpw r9, r10
        bge aw_qdone
        srwi r12, r9, 3
        slwi r12, r12, 2
        addi r12, r12, 4
        lwzx r12, r11, r12
        rlwinm r8, r9, 2, 27, 29
        srw r12, r12, r8
        andi. r12, r12, 0xF
        beq aw_qn
        slwi r12, r9, 2
        lwzx r12, r7, r12
        rlwinm r12, r12, 8, 24, 31      # a variable: 0x01000000 <= word < 0x20000000
        cmplwi r12, 1
        blt aw_qn
        cmplwi r12, 0x20
        blt aw_full
aw_qn:
        addi r9, r9, 1
        b aw_q
aw_qdone:
        lbz r12, 1(r11)                 # no variable: a FOLLOW command still ends its entry (when there may be one)
        cmpwi r12, 0
        beq aw_tail
        lis r12, av_live@ha
        lwz r12, av_live@l(r12)
        cmpwi r12, 0
        bne aw_full
aw_tail:
        mtctr r0
        bctr

# frame 0x160: 0x10 + 4k the words as written, 0x90 + 4k the values put in their place, r19-r31 at 0x12C
aw_full:
        stwu r1, -0x160(r1)
        mflr r12
        stw r12, 0x164(r1)
        stmw r19, 0x12C(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        mr r28, r6
        mr r27, r7
        mr r26, r0                      # the handler
        mr r25, r11                     # the descriptor
        li r24, 0                       # the fields replaced (bit k)
        li r23, 0                       # those that FOLLOW
        li r22, 0
aw_sub:
        lbz r0, 0(r25)
        cmpw r22, r0
        bge aw_call
        mr r3, r25
        mr r4, r22
        bl av_kind
        mr. r21, r3
        beq aw_snext
        slwi r20, r22, 2
        lwzx r4, r27, r20
        addi r11, r1, 0x10
        stwx r4, r11, r20
        rlwinm r0, r4, 8, 24, 31
        cmplwi r0, 1
        blt aw_snext
        cmplwi r0, 0x20
        bge aw_snext
        mr r19, r4
        mr r3, r31
        mr r5, r21
        bl av_value
        stwx r3, r27, r20               # the value, in the command's own word for the handler
        addi r11, r1, 0x90
        stwx r3, r11, r20
        li r0, 1
        slw r0, r0, r22
        or r24, r24, r0
        rlwinm. r12, r19, 0, 11, 11     # FOLLOW
        beq aw_snext
        or r23, r23, r0
aw_snext:
        addi r22, r22, 1
        b aw_sub
aw_call:
        mtctr r26
        mr r3, r31
        mr r4, r30
        mr r5, r29
        mr r6, r28
        mr r7, r27
        bctrl
        mr r21, r3                      # what the handler returns
        li r22, 0                       # the words put back
aw_back:
        lbz r0, 0(r25)
        cmpw r22, r0
        bge aw_fol
        srw r0, r24, r22
        andi. r0, r0, 1
        beq aw_bnext
        slwi r20, r22, 2
        addi r11, r1, 0x10
        lwzx r0, r11, r20
        stwx r0, r27, r20
aw_bnext:
        addi r22, r22, 1
        b aw_back
aw_fol:
        lbz r20, 1(r25)                 # the FOLLOW mode
        cmpwi r20, 0
        beq aw_ret
        li r22, 0                       # the key's handle (mode 2: the last effect's)
        cmpwi r20, 2
        bne aw_key
        mr r3, r31
        bl av_handle
        mr. r22, r3
        beq aw_ret                      # no effect (or another EffectModule): nothing to follow
aw_key:
        lwz r19, -4(r27)                # the command's index
        mr r3, r31
        mr r4, r19
        mr r5, r22
        bl av_drop                      # an earlier FOLLOW of this command (on this effect) ends
        cmpwi r23, 0
        beq aw_ret
        bl av_take                      # -> r3 the entry
        mr r20, r3
        stw r31, 0(r20)
        stw r19, 4(r20)
        stw r26, 8(r20)
        stw r25, 0xC(r20)
        stw r22, 0x10(r20)
        mr r3, r31
        bl av_mkind
        stw r3, 0x14(r20)
        stw r30, 0x18(r20)
        li r22, 0
aw_rec:
        lbz r0, 0(r25)
        cmpw r22, r0
        bge aw_live
        slwi r12, r22, 2
        lwzx r0, r27, r12               # as written (FOLLOW fields: their variable; numbers as they are)
        srw r11, r24, r22
        andi. r11, r11, 1
        beq aw_rst
        srw r11, r23, r22
        andi. r11, r11, 1
        bne aw_rst
        addi r11, r1, 0x90              # a variable read once: its value
        lwzx r0, r11, r12
aw_rst:
        addi r11, r20, 0x20
        stwx r0, r11, r12
        addi r22, r22, 1
        b aw_rec
aw_live:
        lis r12, av_live@ha
        li r0, 1
        stw r0, av_live@l(r12)
aw_ret:
        mr r3, r21
        lmw r19, 0x12C(r1)
        lwz r0, 0x164(r1)
        mtlr r0
        addi r1, r1, 0x160
        blr

# --- av_kind(r3 descriptor, r4 k) -> r3 field k's kind (0: not covered); r0 r12 ------------------------------------
av_kind:
        srwi r12, r4, 3
        slwi r12, r12, 2
        addi r12, r12, 4
        lwzx r12, r3, r12
        rlwinm r0, r4, 2, 27, 29
        srw r12, r12, r0
        andi. r3, r12, 0xF
        blr

# --- av_value(r3 accessor, r4 word, r5 kind) -> r3 the word the handler gets ------------------------------------
av_value:
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        stmw r29, 0x34(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        rlwinm r4, r30, 0, 12, 7        # the ID: the flags (bits 20-23) off
        lwz r3, 0x28(r31)               # WorkModule""" + chk('r3', 'avv_zero') + """
        lwz r12, 0(r3)""" + chk('r12', 'avv_zero') + """
        rlwinm r0, r4, 4, 28, 31
        cmpwi r0, 1
        beq avv_int
        lwz r12, 0x44(r12)              # get_float (the mod's 0x0F000xxx through position_vars' hooks)
        mtctr r12
        bctrl
        b avv_have
avv_int:
        lwz r12, 0x84(r12)              # get_int (New_Var's int IDs 0x1F00038x included)
        mtctr r12
        bctrl
        xoris r3, r3, 0x8000            # int -> float
        stw r3, 0xC(r1)
        lis r0, 0x4330
        stw r0, 8(r1)
        lfd f1, 8(r1)
        lis r12, av_magic@ha
        lfd f0, av_magic@l(r12)
        fsub f1, f1, f0
        frsp f1, f1
avv_have:
        rlwinm. r0, r30, 0, 9, 9        # NEG
        beq avv_world
        fneg f1, f1
avv_world:
        cmpwi r29, 2                    # WORLD: a horizontal field times the facing
        bne avv_conv
        rlwinm. r0, r30, 0, 10, 10
        beq avv_conv
        stfs f1, 0x18(r1)
        lis r12, av_args@ha
        addi r12, r12, av_args@l
        li r0, 0                        # PostureModuleF(0): the facing
        stw r0, 0(r12)
        mr r3, r31
        lis r4, 0x%(pfh)X
        ori r4, r4, 0x%(pfl)X
        bl av_msc
        stw r3, 0x1C(r1)
        lfs f2, 0x1C(r1)
        lfs f1, 0x18(r1)
        fmuls f1, f1, f2
avv_conv:
        cmpwi r29, 3
        beq avv_round
        stfs f1, 8(r1)
        lwz r3, 8(r1)
        b avv_ret
avv_round:                              # ints: to the nearest (halves away from 0)
        lis r12, av_k@ha
        lfs f0, av_k@l(r12)             # 0.0
        lis r12, av_half@ha
        lfs f2, av_half@l(r12)
        fcmpu cr0, f1, f0
        bge avv_rpos
        fneg f2, f2
avv_rpos:
        fadds f1, f1, f2
        fctiwz f1, f1
        stfd f1, 8(r1)
        lwz r3, 0xC(r1)
        b avv_ret
avv_zero:
        li r3, 0
        cmpwi r29, 3
        beq avv_ret
        lis r3, 0                       # (0.0's bits)
avv_ret:
        lmw r29, 0x34(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        blr

# --- av_msc(r3 accessor, r4 the MSC wrapper; av_args the op): a fake MSC context (+4 the accessor), 1 argument ------
av_msc:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        mtctr r4
        li r0, 0
        stw r0, 0x10(r1)
        stw r3, 0x14(r1)
        lis r12, av_args@ha
        addi r12, r12, av_args@l
        stw r12, 0x18(r1)
        li r0, 1
        stw r0, 0x1C(r1)
        addi r3, r1, 0x10
        addi r4, r1, 0x18
        bctrl
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# --- av_mkind(r3 accessor) -> r3 the motion kind playing (MotionModule(7)) ----------------------------------------
av_mkind:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        lwz r12, 0x44(r3)               # MotionModule""" + chk('r12', 'amk_none') + """
        lis r12, av_args@ha
        li r0, 7
        stw r0, av_args@l(r12)
        lis r4, 0x%(mwh)X
        ori r4, r4, 0x%(mwl)X
        bl av_msc
        b amk_out
amk_none:
        li r3, -1
amk_out:
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- av_handle(r3 accessor) -> r3 the EffectModule's last-effect handle, 0 if none / not the known getter ----------
av_handle:
        lwz r3, 0xA0(r3)""" + chk('r3', 'ah_none') + """
        lwz r12, 0(r3)""" + chk('r12', 'ah_none') + """
        lwz r12, 0x2FC(r12)
        lwz r0, 0(r12)
        lis r11, 0x%(egh)X
        ori r11, r11, 0x%(egl)X
        cmplw r0, r11
        bne ah_none
        lwz r0, 4(r12)
        lis r11, 0x4E80
        ori r11, r11, 0x0020
        cmplw r0, r11
        bne ah_none
        lwz r3, 0x14(r3)
        blr
ah_none:
        li r3, 0
        blr

# --- av_alive(r3 handle) -> r3 1 while the effect manager's record still holds it ----------------------------------
av_alive:
        srwi r12, r3, 24
        cmplwi r12, 100
        bge al_no
        lis r11, 0x%(emh)X
        lwz r11, %(eml)d(r11)""" + chk('r11', 'al_no') + """
        mulli r12, r12, 0x1C0
        add r11, r11, r12
        lis r12, 0
        ori r12, r12, 0x4040
        lwzx r0, r11, r12
        cmplw r0, r3
        bne al_no
        li r3, 1
        blr
al_no:
        li r3, 0
        blr

# --- av_drop(r3 accessor, r4 index, r5 handle): the entries with this key freed -----------------------------------
av_drop:
        lis r12, av_tab@ha
        addi r12, r12, av_tab@l
        li r11, %(n)d
ad_loop:
        lwz r0, 0(r12)
        cmplw r0, r3
        bne ad_next
        lwz r0, 4(r12)
        cmplw r0, r4
        bne ad_next
        lwz r0, 0x10(r12)
        cmplw r0, r5
        bne ad_next
        li r0, 0
        stw r0, 0(r12)
ad_next:
        addi r12, r12, %(te)d
        addi r11, r11, -1
        cmpwi r11, 0
        bne ad_loop
        blr

# --- av_take -> r3 a free entry, else the next in turn (the oldest) ----------------------------------------------
av_take:
        lis r3, av_tab@ha
        addi r3, r3, av_tab@l
        li r11, %(n)d
at_loop:
        lwz r0, 0(r3)
        cmpwi r0, 0
        beqlr
        addi r3, r3, %(te)d
        addi r11, r11, -1
        cmpwi r11, 0
        bne at_loop
        lis r11, av_rr@ha
        lwz r12, av_rr@l(r11)
        addi r0, r12, 1
        cmplwi r0, %(n)d
        blt at_wrap
        li r0, 0
at_wrap:
        stw r0, av_rr@l(r11)
        mulli r12, r12, %(te)d
        lis r3, av_tab@ha
        addi r3, r3, av_tab@l
        add r3, r3, r12
        blr

# --- FRAME_AT (every object, every frame it moves, after its ACMD; r31 MotionModule; volatile registers free) --------
av_fhook:
        lis r12, av_live@ha
        lwz r12, av_live@l(r12)
        cmpwi r12, 0
        beq afh_out
        lwz r3, 4(r31)                  # accessor
        bl av_frame
afh_out:
        b 0x%(prevf)08X

# --- av_frame(r3 accessor): its FOLLOW entries again; av_live = whether any entry is left --------------------------
# frame 0x120: 0xC the index, 0x10 the parameters (32 words), 0x90 the state (0x38), 0xD0 the exec block, r24-r31 at 0x100
av_frame:""" + chk('r3', 'af_none') + """
        stwu r1, -0x120(r1)
        mflr r0
        stw r0, 0x124(r1)
        stmw r24, 0x100(r1)
        mr r31, r3
        lis r30, av_tab@ha
        addi r30, r30, av_tab@l
        li r29, %(n)d
        li r25, 0                       # entries left
af_loop:
        lwz r0, 0(r30)
        cmpwi r0, 0
        beq af_next
        cmplw r0, r31
        bne af_count
        mr r3, r31
        bl av_mkind
        lwz r0, 0x14(r30)
        cmplw r3, r0
        bne af_free                     # the motion changed
        lwz r28, 0xC(r30)               # the descriptor
        lbz r0, 1(r28)
        cmpwi r0, 2
        bne af_run
        lwz r3, 0x10(r30)
        bl av_alive
        cmpwi r3, 0
        beq af_free                     # the effect is gone
af_run:
        li r27, 0
af_sub:
        lbz r0, 0(r28)
        cmpw r27, r0
        bge af_call
        slwi r26, r27, 2
        addi r11, r30, 0x20
        lwzx r4, r11, r26
        addi r11, r1, 0x10
        stwx r4, r11, r26
        rlwinm r0, r4, 8, 24, 31
        cmplwi r0, 1
        blt af_snext
        cmplwi r0, 0x20
        bge af_snext
        mr r3, r28
        mr r24, r4
        mr r4, r27
        bl av_kind
        mr. r5, r3
        beq af_snext
        mr r3, r31
        mr r4, r24
        bl av_value
        addi r11, r1, 0x10
        stwx r3, r11, r26
af_snext:
        addi r27, r27, 1
        b af_sub
af_call:
        li r0, 0                        # the state (0x90) and the exec block (0xD0) zeroed: state +4 a place of
        li r12, 0x90                    # its own, +8 0 (not -1: it never steps a script)
afc_z:
        stwx r0, r1, r12
        addi r12, r12, 4
        cmplwi r12, 0x100
        blt afc_z
        lwz r0, 4(r30)                  # the command word before the parameters: its index, as the interpreter's
        stw r0, 0xC(r1)
        li r0, 1
        stb r0, 0xD8(r1)                # exec +8: executed
        li r26, 0                       # mode 2: the module and its last-effect handle as they were
        lbz r0, 1(r28)
        cmpwi r0, 2
        bne af_go
        lwz r26, 0xA0(r31)
        lwz r24, 0x14(r26)
        lwz r0, 0x10(r30)
        stw r0, 0x14(r26)
af_go:
        lwz r0, 8(r30)
        mtctr r0
        mr r3, r31
        lwz r4, 0x18(r30)
        addi r5, r1, 0x90
        addi r6, r1, 0xD0
        addi r7, r1, 0x10
        bctrl
        cmpwi r26, 0
        beq af_count
        stw r24, 0x14(r26)
        b af_count
af_free:
        li r0, 0
        stw r0, 0(r30)
        b af_next
af_count:
        lwz r0, 0(r30)
        cmpwi r0, 0
        beq af_next
        addi r25, r25, 1
af_next:
        addi r30, r30, %(te)d
        addi r29, r29, -1
        cmpwi r29, 0
        bne af_loop
        lis r12, av_live@ha
        stw r25, av_live@l(r12)
        lmw r24, 0x100(r1)
        lwz r0, 0x124(r1)
        mtlr r0
        addi r1, r1, 0x120
af_none:
        blr

# --- WM_RESET -> TRAMP_W -> here (r31 the accessor; r0 r10 ctr free): its entries freed, then the chain ------------
av_wmr:
        lis r10, av_tab@ha
        addi r10, r10, av_tab@l
        li r0, %(n)d
        mtctr r0
awm_loop:
        lwz r0, 0(r10)
        cmplw r0, r31
        bne awm_next
        li r0, 0
        stw r0, 0(r10)
awm_next:
        addi r10, r10, %(te)d
        bdnz awm_loop
        b 0x%(prevw)08X
av_end:
""") % D


def build(img, path):
    """{address: word} (the cave, the hooks), the labels, the resolved commands"""
    from line_test_cave import bdecode, branch
    cmds = commands()
    res = resolve(path, cmds)
    w = img.w
    assert w(FETCH_AT) == FETCH_WORD, 'FETCH_AT 0x%08X: 0x%08X' % (FETCH_AT, w(FETCH_AT))
    assert w(TRAMP_B) == 0 and w(TRAMP_F) == 0 and w(TRAMP_W) == 0, 'the trampolines are taken'
    prev_frame = bdecode(FRAME_AT, w(FRAME_AT))
    prev_wm = bdecode(WM_RESET, w(WM_RESET))
    a = Asm(CODE_AT)
    for k in ('av_desc0', 'av_idx', 'av_big', 'av_tab', 'av_live', 'av_rr'):
        a.labels[k] = CAVE              # (the first pass only sizes the code)
    a.asm(src(prev_frame, prev_wm))
    code = a.words()
    data_at = (CODE_AT + 4 * len(code) + 0xF) & ~0xF
    # descriptors (number n at av_desc0 + n x DSZ, n from 1), the index bytes, the big list
    descs, idx_bytes, big = [], bytearray(NIDX), []
    for name, crc, syn, kinds, mode, _v in cmds:
        idx, _h = res[name]
        descs.append(descriptor(syn, kinds, mode))
        n = len(descs)
        assert n < 256
        if idx < NIDX:
            assert not idx_bytes[idx], name
            idx_bytes[idx] = n
        else:
            assert idx < 0xFFFF
            big.append((idx, n))
    desc_at = data_at
    idx_at = desc_at + DSZ * (len(descs) + 1)
    big_at = (idx_at + NIDX + 3) & ~3
    tab_at = LIMIT - N_TAB * TENT
    live_at, rr_at = tab_at - 8, tab_at - 4
    blob = bytearray(b'\0' * DSZ) + b''.join(descs)
    blob = blob.ljust(idx_at - desc_at, b'\0') + idx_bytes
    blob = blob.ljust(big_at - desc_at, b'\0') + b''.join(struct.pack('>HH', i, n) for i, n in sorted(big)) + \
        struct.pack('>HH', 0xFFFF, 0)
    assert desc_at + len(blob) <= live_at, 'acmd_vars: the cave is full'
    # the labels the code takes from the data (assembled again with them)
    sym = {'av_desc0': desc_at, 'av_idx': idx_at, 'av_big': big_at, 'av_tab': tab_at, 'av_live': live_at,
           'av_rr': rr_at}
    a = Asm(CODE_AT)
    for k, v in sym.items():
        a.labels[k] = v
    a.asm(src(prev_frame, prev_wm))
    code = a.words()
    L = dict(a.labels)
    assert CODE_AT + 4 * len(code) <= data_at
    out = {CAVE: MAGIC, CAVE + 4: prev_frame, CAVE + 8: prev_wm}
    out.update({CODE_AT + 4 * i: x for i, x in enumerate(code)})
    blob = bytes(blob).ljust((len(blob) + 3) & ~3, b'\0')
    for i in range(0, len(blob), 4):
        out[desc_at + i] = struct.unpack('>I', blob[i:i + 4])[0]
    out[FETCH_AT] = branch(FETCH_AT, TRAMP_F)
    out[TRAMP_B] = branch(TRAMP_B, FETCH_BACK)
    out[TRAMP_F] = branch(TRAMP_F, L['av_fetch'])
    out[FRAME_AT] = branch(FRAME_AT, L['av_fhook'])
    out[WM_RESET] = branch(WM_RESET, TRAMP_W)
    out[TRAMP_W] = branch(TRAMP_W, L['av_wmr'])
    return out, L, cmds, res


def present(w):
    try:
        return w(CAVE) == MAGIC
    except Exception:  # noqa: BLE001
        return False


def listing(cmds=None):
    names = {K_FLOAT: '', K_HORIZ: ' (|WORLD)', K_INT: ' (int)'}
    modes = {F_NONE: 'read once', F_REPLAY: '|FOLLOW: again every frame', F_EFFECT: '|FOLLOW: again every frame on its effect'}
    lines = []
    for name, crc, syn, kinds, mode, van in cmds or commands():
        lines.append('%s%s (0x%08X): %s; %s' % (name, '' if van else ' [mod]', crc,
                                               ', '.join(syn[k] + names[kinds[k]] for k in sorted(kinds)), modes[mode]))
    return '\n'.join(lines)


def cs_table(cmds):
    """Sm4shCommand's table: ident -> (field mask, WORLD mask, int mask, FOLLOW mode)"""
    rows = []
    for name, crc, syn, kinds, mode, _v in cmds:
        m = sum(1 << k for k in kinds)
        wm = sum(1 << k for k, v in kinds.items() if v == K_HORIZ)
        im = sum(1 << k for k, v in kinds.items() if v == K_INT)
        rows.append('            { 0x%08Xu, new VarCommand(0x%08Xu, 0x%08Xu, 0x%08Xu, %d) },   // %s' % (
            crc, m, wm, im, mode, name))
    return """// Generated by tools/acmd_vars_cave.py --cs (acmd_vars v1): the commands whose number fields take a variable
// (docs/acmd-extra-commands.md "Variables in effect, speed and other commands"). Do not edit: change the tool.
using System.Collections.Generic;

namespace SALT.Moveset.AnimCMD
{
    public struct VarCommand
    {
        public readonly uint Fields, World, Ints;   // bit k: parameter k takes a variable / |WORLD / is an int
        public readonly int Follow;                 // 0 read once, 1 |FOLLOW: again every frame, 2 again on its effect
        public VarCommand(uint fields, uint world, uint ints, int follow)
        { Fields = fields; World = world; Ints = ints; Follow = follow; }
    }

    public static class ACMDVarFields
    {
        public static readonly Dictionary<uint, VarCommand> Commands = new Dictionary<uint, VarCommand>
        {
%s
        };
    }
}
""" % '\n'.join(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', help='an executable of tools/exe_chain.py\'s chain (c5f30431 and its steps)')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    p.add_argument('--list', action='store_true')
    p.add_argument('--cs')
    a = p.parse_args()
    if a.list:
        print(listing())
        return
    if a.cs:
        open(a.cs, 'w').write(cs_table(commands()))
        return
    import kind_expand as K
    img = K.Image(a.rpx)
    if present(img.w):
        text = ''
    else:
        words, L, cmds, res = build(img, a.rpx)
        rel = img.relocs()
        for at in (FETCH_AT, FRAME_AT, WM_RESET, TRAMP_B, TRAMP_F, TRAMP_W):
            assert not any(at + i in rel for i in range(4)), 'hooked word 0x%08X has a relocation' % at
        text = ' '.join(XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())])
        sys.stderr.write('acmd_vars: %d commands, code 0x%08X - 0x%08X, data to 0x%08X, FOLLOW table 0x%08X; '
                         'FETCH_AT 0x%08X -> 0x%08X -> av_fetch; FRAME_AT -> av_fhook (on to 0x%08X); WM_RESET -> '
                         '0x%08X -> av_wmr (on to 0x%08X)\n' % (
                             len(cmds), CODE_AT, L['av_end'], max(words) + 4, L['av_tab'], FETCH_AT, TRAMP_F,
                             words[CAVE + 4], TRAMP_W, words[CAVE + 8]))
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)


if __name__ == '__main__':
    main()
