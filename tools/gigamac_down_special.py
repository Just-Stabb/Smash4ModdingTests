#!/usr/bin/env python3
"""GigaMac v23's down special, v24's stand (fighters/gigamac/README.md "GigaMac v23" / "GigaMac v24"; the MSC:
fighters/gigamac/gigamac.c "GigaMac v23", the article's: fighters/gigamac/weapons/platinum.c, written by this tool).

  python3 tools/gigamac_down_special.py --acmd ACMD_IN --pac MAIN.pac --model BODY_C00 --fireball MARIO_FIREBALL_C00 \
      --hands BODY_MOTION_DIR --out OUT_FIGHTER [--msc] [--game-base GAME.bin]

  ACMD_IN     his body animcmd (game / effect / sound / expression.bin + motion.mtable: the latest of each, v22's effect)
  MAIN.pac    his motion/body/main.pac (v21's)
  BODY_MOTION_DIR  (v25) his motion/body folder with lhand.pac / rhand.pac (v3's): the stand's finger bones
  BODY_C00    his model/body/c00 (model.nud / nut / vbn / jtb)
  MARIO_FIREBALL_C00  Mario's model/fireball/c00 (the article base's model.sb / nhb / xmb: no swing bones)
  GAME.bin    (v24) the body game.bin to start from instead of ACMD_IN's: the user's hand-edited one keeps their
              hitbox stats (tools/gigamac_acmd_base.py; the output is checked to differ from it only in the down
              special's 4 scripts)
  OUT_FIGHTER the fighter/gigamac folder to write:
    script/animcmd/body/{game, effect, sound, expression}.bin  the down special's body scripts (below)
    motion/body/main.pac       SpecialAirLw: the slam; SpecialLwHit: the slam's landing (both new, from his own)
    model/platinum/c00/        Giga Mac Platinum: his body model, semi-transparent (every material alpha-blended, the
                               colour textures recoloured to the user's palette at STAND_ALPHA), the face / blink /
                               talk meshes hidden (an article shows every mesh), his skeleton
    motion/platinum/main.pac   its 4 motions (TapR / HoldR / TapL / HoldL, v24: an upright float from his own
                               motions, float_motion; v28: the upper body his Down Taunt's last pump; L = R)
    script/animcmd/weapon/platinum/  its scripts (motion.mtable; game: the hit; effect: empty since v26, its summon
                               flash and wind (v28: one big white gust blowing in over the hitbox's whole reach,
                               stretched to it: gust) are made by its MSC, pl_gust)
    script/msc/platinum/platinum.mscsb  (--msc: compiled from fighters/gigamac/weapons/platinum.c)

The stand (weapon kind 0x1A9 "platinum", Mario's fireball as base: tools/extra_kinds.json, step 10 of
tools/gigamac_exe_build.py) is made by his MSC (ArticleModule(0x2710, 4)); its MSC finds him (the nearest slot with
its spawn code in VAR_24; v24: 73 and its check 7349 in VAR_29, no KIND test; shown from its first frame, 120 frames
still if it can't find him), faces his way (v24: set_lr + update_rot_y_lr), plays TapR / TapL by it, the Hold one at the
same frame when his VAR_25 turns 2, puts itself at his VAR_26 / 27 + LIFT (STAND_Z deep, v24: scaled STAND_SCALE) every
frame and removes itself at its motion's end or when he is gone.
"""
import argparse
import math
import os
import shutil
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import omo  # noqa: E402
from gigamac_side_special import cmd  # noqa: E402

ART = 'platinum'
WEAPON_KIND = 0x1A9
SRC_C = os.path.join(ROOT, 'fighters', 'gigamac', 'weapons', ART + '.c')

# ---------------------------------------------------------------- body motion slots (Little Mac's motion table)
SPECIAL_LW, SPECIAL_LW_HIT, SPECIAL_AIR_LW, SPECIAL_AIR_LW_HIT = 0x285, 0x289, 0x28D, 0x291
PAC_SLAM = 'FitLittlemacBodyMainD03SpecialAirLw.omo'        # 0x28D: the slam
PAC_LAND = 'FitLittlemacBodyMainD03SpecialLwHit.omo'        # 0x289: the slam's landing
SRC_SWING = 'FitLittlemacBodyMainD03SpecialLwHit.omo'       # the counter punch's overhead swing (read before replaced)
SRC_LANDING = 'FitLittlemacBodyMainA05LandingHeavy.omo'

# the slam: (new frame, source frame) keys, linear between: the wind-up overhead (LwHit 0 - 14) over the startup (the
# MSC's gm_dl_start() 18: the body hit on move frame 18 = this motion's frame 17), the swing down (15 - 24) in 4, its
# last pose held (the MSC holds frame SLAM_LEN - 1 for the fall: gm_dl_slam_end())
SLAM_KEYS = [(0, 0.0), (17, 14.0), (21, 24.0), (26, 26.0)]
SLAM_LEN = 27
# the landing: LandingHeavy (36 frames) over LAND_LEN (high end lag: the status ends at its end)
LAND_LEN = 40
LAND_KEYS = [(0, 0.0), (LAND_LEN - 1, 35.0)]

# ---------------------------------------------------------------- the stand
# its motions: TAP_LEN / HOLD_LEN frames (the MSC: gm_pl_len = these + 2), the hit on TAP_HIT / HOLD_HIT (its game
# script's FRAME; the MSC's gm_pl_hit: the project's model, ACMD frame N on the game frame the motion frame reaches
# N - 1, README v18, and the stand made on his move frame 1 with its motion from frame 0 there: script frame N = his
# move frame N). Frames 0 - 9 are the same in both (the switch to the hold keeps the frame: no pop).
# v25: the hit and the pull's first frame on his frames 26 (the user's "the pull on frame 26 for the tap") / 58 (the
# hold's, after he is actionable on 31; the pull: tap 8 frames to 33, hold 10 to 67); the tap leaves 30 frames after
# its hit as v24's did (v24: 40 / 64, hit 10 / 30); the hold stays HOLD_LINGER frames (1.5 s, the user's "leave Giga
# Mac Platinum out for about 1.5s after the pull is finished") after its pull's last frame, idling (the bob and a slow
# breath), then goes
# v28.2 (the user: "make Platinum's hold version have less time before pulling"): HOLD_HIT 58 -> 39 (his move frame
# from the press; the stand's own frame from its spawn on his frame 1: 57 -> 38, a third less; 31 frames after the
# decision on 8, was 50): still after he is actionable (31) and slower than the tap (26). Everything tied to it follows:
# the pump (HOLD_KEYS: lands on 38), the wind (gust_at / the waves from 38), the pull 39 - 48, HOLD_LEN 137 (was 156),
# the MSC's gm_pl_hold_hit() (fighters/gigamac/gigamac.c: must match)
TAP_HIT = 26
HOLD_HIT = 39
TAP_PULL, HOLD_PULL = 8, 10                     # the MSC's pull frames (gm_pl_tap_n / gm_pl_hold_n)
HOLD_LINGER = 90
# v28.3: the tap's motion 34 frames past the hit (v25 - v28.2: 30): its fade out (FADE_*) ends on its frame 58
TAP_LEN = TAP_HIT + 34
HOLD_LEN = HOLD_HIT + HOLD_PULL + HOLD_LINGER - 2
# v24 (the user's picture 86: Star Platinum floating upright beside Jotaro, legs hanging, facing his way): an upright
# float built from his own motions, bone by bone; the legs hang as in LEGS (the aerial fall: knees bent, toes down),
# kept in model space whatever the hip does; the whole body turned so its chest faces FRONT degrees off its facing
# toward the camera (his Wait: 33) and its spine leans LEAN off vertical, the same way he faces (the R and L motions
# are the same, the MSC turns the model by its facing); a bob of BOB (model units, x the article's scale) every
# BOB_PERIOD frames (from frame 0 in both motions).
# v28 (the user: "Can you make Giga Mac Platinum do the end pump of Down Taunt for its animation"): the upper body
# (HipN, WaistN and up, the fingers) is his Down Taunt's (PUMP, AppealLwR, 130 frames) last pump, frame by frame:
# from PUMP_FROM (46: turning back to the front out of the two-handed flex, which he does facing away, 34 - 45) his
# last punch (48), the fist raised (50) and pulled down to his chin (the pump: PUMP_LAND, 54), then the taunt's own held guard after it (56 - 108: the fist at the chin, a slow
# bob; PUMP_HOLD). Timed so the pump lands on the stand's hit / the pull's first frame (TAP_HIT / HOLD_HIT: its motion
# frame hit - 1, ACMD frame N on motion frame N - 1): the punch and pump take PUMP_RUN frames (the taunt's speed)
# before it, the guard before held still (frames 0 - 9 the same in both: the switch to the hold keeps the frame); after
# it the taunt's held guard plays on at its speed (tap: to 84 by its end) or slowed to the hold's linger (hold: to 108
# by its end): the pose held, not looped (v24 - v27: an idle blended to a chest-out inhale, D04FinalEnd 30)
PUMP = 'FitLittlemacBodyMainJ01AppealLwR.omo'
PUMP_FROM, PUMP_LAND, PUMP_HOLD = 46.0, 54.0, 108.0
PUMP_REF = 84.0                 # the held guard's frame the stand's facing is set on (FRONT)
PUMP_RUN = int(PUMP_LAND - PUMP_FROM)
LEGS = ('FitLittlemacBodyMainA04FallAerial.omo', 8.0)
LEG_ROOTS = ('LLegJ', 'RLegJ')                  # HipN's leg children (their subtrees: LEGS' own local poses)
LEG_BONES = ('LKneeJ', 'LFootJ', 'LToeN', 'RKneeJ', 'RFootJ', 'RToeN')
FRONT = -30.0
LEAN = -6.0                     # the spine's lean (HipN to NeckN) off vertical, forward +: upright, a little back
BOB, BOB_PERIOD = 0.35, 32
TAP_KEYS = [(0, PUMP_FROM), (TAP_HIT - 1 - PUMP_RUN, PUMP_FROM), (TAP_HIT - 1, PUMP_LAND),
            (TAP_LEN - 1, PUMP_LAND + TAP_LEN - TAP_HIT)]
HOLD_KEYS = [(0, PUMP_FROM), (HOLD_HIT - 1 - PUMP_RUN, PUMP_FROM), (HOLD_HIT - 1, PUMP_LAND), (HOLD_LEN - 1, PUMP_HOLD)]
# the article (the MSC, platinum.c: PostureModule 0x2713 / 3): its scale (his model scale 1.09 x STAND_GROW: the user's
# "bigger"), lifted LIFT over his floor (its lowest boot, -2.4 to -3.2 model units under its origin as it bobs and
# breathes, x STAND_SCALE: 4.6 - 5.7 over his floor, at his knees: 3.9 - 5.3 in his Wait), its depth
STAND_GROW = 1.25
MODEL_SCALE = 1.09
STAND_SCALE_V28 = round(MODEL_SCALE * STAND_GROW, 3)      # 1.363 (v24 - v28.1)
LIFT_V28 = 9.0
# v28.2 (the user: "make it smaller by a bit"): the stand's model x STAND_SHRINK (the article's own scale, PostureModule
# 0x2713: its motions untouched); its boots kept where they were by him: LIFT lowered by its lowest boot's depth under
# its origin (BOOT_LOW model units) x the scale's drop. Its hit and wind are given in the world (local() divides by the
# scale in effect) so their reach doesn't shrink; the summon / vanish flash is the model's (model_local(): at its chest,
# its size, shrunk with it)
STAND_SHRINK = 0.85
BOOT_LOW = 3.2
STAND_SCALE = round(STAND_SCALE_V28 * STAND_SHRINK, 3)    # 1.159
LIFT = round(LIFT_V28 - BOOT_LOW * (STAND_SCALE_V28 - STAND_SCALE), 2)   # 8.35
# v28.3 (the user: "make Platinum moved further into the back layer of the camera, more behind Giga Mac"): the article
# at Z 0 (PostureModule(3) z; v24 - v28.2: -6), so its bone 0, hit and wind are on the fighters' plane; only its model
# goes back, STAND_DEPTH world units behind him: its RotN (every bone but TransN hangs from it) moved in its motions
# (depth_offset: the R motions along model +X, the L ones -X, through TransN's own turn: the facing's 90-degree turn
# puts model +X at world -Z facing right); the summon / vanish flash (bone 0) offset the same (flash_x)
STAND_Z = 0.0
STAND_DEPTH = 16.0
STAND_ALPHA = 0.55
MOTIONS = ['TapR', 'HoldR', 'TapL', 'HoldL']        # motion slots 0 - 3 (tools/extra_kinds.json "anims")


def anim_name(m):
    return 'FitGigamacPlatinum' + m


def script_name(m):
    return 'Platinum' + m           # ModAnimNames.txt


# the hit (the stand's game script, on its hit frame): a capsule along its facing (bone 0's Z) from HB_Z0 to HB_Z1,
# HB_Y up, radius HB_R (bottom 2 under his feet); 2 %, set knockback 10 (Hitbox_KB_Limit 10 / 10: the same at every %),
# HB_STUN frames of stun (10 x 0.4 = 4, HitstunMul -HB_STUN_ADD adds the rest; v24: 28. v25, the user: "slightly more
# stun than Giga Mac's recovery from doing the move but not enough to combo off of", the hold the same: the tap's hit
# on his frame 26 (no hitlag: DisableHitlag), the count from 27, the target actionable on 48, one frame after him (47);
# his fastest hit is the up special's (SpecialHi FRAME 3: 1.4 %, on his frame 49 at the earliest; the jab on 4, the
# dash attack's frame-1 box is a 0 % windbox, its hit on 8; the user's game.bin d39f8948): it can't land first), no shield damage, no hitlag on the stand (DisableHitlag);
# Hitbox_Hold mode 2: nobody moved by the hold (the MSC pulls). These are the world numbers over his floor (the MSC's
# pull area, gm_pl_in); v24: the script's are them in the stand's own frame (bone 0: LIFT up, STAND_SCALE: an object's
# hitbox offsets and sizes are x its posture scale, NoScale 0), local()
HB_Y, HB_Z0, HB_Z1, HB_R = 24.0, -12.0, 110.0, 26.0
# v28 (the user: "please make the hold version have more range"): the hold's Z1 64 -> 110, its reach ahead of the stand
# (Z1 + the radius) 90 -> 136 (1.5 x; past the tap's 122); the pull takes a target in it to the point whatever the
# distance, as before
HB_Z1_TAP = 96.0                # v25: the tap's reach 1.5 x (the user's "make the tap down special range further")
HB_DMG, HB_BKB, HB_KB = 2.0, 10, 10
HB_STUN = 21
HB_STUN_ADD = HB_STUN - int(HB_KB * 0.4)
HB_FRAMES = 2
# v28.2 (the hold takes anyone ahead of him at any distance: gigamac.c gm_pl_ahead_of): the hold's hit stays out through
# the pull (to its last frame + 2; the stand's MSC removes it then: its frames in his VAR_31, gm_ds_pull_max() 40 at
# most), so a fighter pulled in from beyond its reach takes the same hit (the flinch, the stun) once it is pulled into
# it; one hit each (a hitbox kept out keeps its hit record)
HOLD_PULL_MAX = 40
HB_FRAMES_HOLD = HOLD_PULL_MAX + 2


def local(v, up=0.0):
    """a world length / offset over his floor -> the stand's bone 0 frame (LIFT up, x STAND_SCALE)"""
    return round((v - up) / STAND_SCALE, 3)


def model_local(v, up=0.0):
    """v28.2: a length / offset on the stand's model as v28 had it in the world (v28's scale and lift: its chest, ...)
    -> its bone 0 frame (so it scales with the model)"""
    return round((v - up) / STAND_SCALE_V28, 3)

# ---------------------------------------------------------------- the palette (the user's second picture: 87.png)
PURPLE = (182, 100, 199)
PURPLE_LIGHT = (228, 125, 226)
PURPLE_DARK = (108, 44, 119)
GOLD = (239, 193, 72)
GOLD_DARK = (209, 139, 25)
GOLD_LIGHT = (255, 247, 101)
LAVENDER = (245, 242, 247)
DARK = (36, 3, 63)
FX_PURPLE = (200, 110, 235)     # the effects' tint (0-255, LAST_EFFECT_SET_COLOR)

# his textures (model.nut ids, Little Mac's Giga ones): which are recoloured and how (source colour -> palette colour,
# the shading kept as the luminance ratio to the source)
BODY_TEX = 0x40330000
ATLAS_MAP = [((60, 160, 50), PURPLE),          # the gloves: his fists purple
             ((57, 122, 58), LAVENDER), ((42, 103, 36), LAVENDER),    # the shorts
             ((145, 140, 180), GOLD),          # the waistband / trims
             ((170, 50, 50), GOLD_DARK),       # the stripe
             ((36, 36, 36), DARK), ((10, 10, 10), DARK),              # the shoes
             ((205, 205, 210), LAVENDER),      # the socks / wraps
             ((225, 222, 235), GOLD_LIGHT)]    # the laces / tags
SKIN_MAP = [((147, 123, 98), PURPLE),          # the skin
            ((90, 60, 65), DARK),              # the mouth
            ((245, 245, 245), (245, 245, 245))]   # the teeth
# v24: the hair black (the user: "make Giga Mac Platinum's hair Black"; v23's was a flat PURPLE_DARK). Near-black with
# a touch of the palette's violet: his own hair texture is flat too (57, 64, 57) and gets its shading from the hair's
# normal map (texture 1, kept), the lighting and its specular, so a near-black (not 0) still shows them
HAIR_COLOUR = (30, 26, 36)
NORMAL_SIZE = 512               # his 1024 normal maps at half size (the stand is semi-transparent)
HIDDEN_MESHES = ('openblink', 'Blink', 'Halfblink1', 'Halfblink2', 'TalkA', 'TalkB', 'TalkC')

FLASH, WIND, LANDING_SMOKE, QUAKE_FX, SHOCKWAVE = 0x100001C, 0x10000B0, 0x1000006, 0x1000038, 0x1000001
DSMASH_VOICE = 0x82C0006         # v28.4: his AttackLw4 sound script's voice (snd_vc_Gigamac label 6)

# v25: the stand's wind (the user: "change the effect on Giga Mac Platinum to a gust of wind pulling towards him
# inwards"): the common PtcCommonMagicpotWind (WIND: its three emitters' rings (type-4 directional mesh particles)
# travel along the effect's +Z, about WIND_TRAVEL x its size in the 24 frames they live (7 frames of births, life 22:
# fx_render), growing as they go: a size-1 gust is +-10 across where it starts and +-24 by its end).
# v26: made by the stand's MSC (platinum.c pl_gust, EffectModule 0x272C), by its own frame count, no longer by its
# effect scripts (now empty): pieces of at most 40 every 3 frames over the hitbox's reach.
# v28 (the user: "make the wind gust one full big gust that extends far and is large"): ONE gust per use, made on the
# hit's frame (the pump's landing, the pull's first: stand frame hit - 1, gust_at), set out at the hitbox's far end ahead
# at its height (the capsule's axis, HB_Y) and blowing in along it, through the stand to the hitbox's far end behind:
# its rings travel the whole reach (gust_reach: ahead the hit's Z1 + its radius, 122 tapped / 136 held; behind its
# radius - Z0, 38). One effect can't do that at a uniform size (its length and its width grow together: 160 long is
# size 5.3, rings +-53 to +-128 across), so it is stretched: EffectModule 0x19 (the request's handle, read with 0x30:
# the game's own set_scale 0x02C2C120 -> 0x032F0A48, which stores the scale vector the request itself keeps (+0xB0 -
# +0xB8; a non-uniform one flagged 0x2000) and the vanilla MSC uses (Captain's charge effect: EffectModule(0x19, h, s,
# s, s))): GUST_W across (its X / Y: the rings +-16 to +-38, the capsule +-26) and the reach / WIND_TRAVEL along its Z.
# Made at size GUST_W, so a game that ignores the stretch still shows the gust (48 long) at the far end. Colour
# WIND_COLOURS[0] (v25's first, white)
WIND_COLOURS = [(255, 255, 255), (200, 200, 206), (140, 140, 148)]
WIND_TRAVEL = 30.0
GUST_W = 1.6


def gust_at(hold):
    """the stand frame (its MSC's pl_t) the gust is made on: the hit's (move frame hit = stand frame hit - 1)"""
    return (HOLD_HIT if hold else TAP_HIT) - 1


def gust_reach(hold):
    """(ahead, behind): how far the hitbox reaches either side of the stand (world, its capsule's ends + radius)"""
    return (HB_Z1 if hold else HB_Z1_TAP) + HB_R, HB_R - HB_Z0


def gust(hold):
    """the gust: ((z, y) start over his floor at the stand, XRot, YRot, request size, (sx, sy, sz) its stretch) in the
    world (x the stand's scale: local()); it travels -Z from z to -behind"""
    ahead, behind = gust_reach(hold)
    return (ahead, HB_Y), 0.0, 180.0, GUST_W, (GUST_W, GUST_W, (ahead + behind) / WIND_TRAVEL)


def gust_calls(hold):
    """[(stand frame, (z, y), XRot, YRot, world size, colour, (sx, sy, sz) world)] for the tap (hold False) or the
    hold"""
    st, xr, yr, size, sc = gust(hold)
    return [(gust_at(hold), st, xr, yr, size, WIND_COLOURS[0], sc)]


def gust_c():
    """platinum.c's pl_gust_put (the request and its stretch, by mode) and its numbers"""
    lines = ['void pl_gust_put(int hold)', '{', '    int h;']
    for hold in (0, 1):
        (z, y), xr, yr, size, sc = gust(hold)
        lines += ['    if (hold == %d)' % hold, '    {',
                  '        EffectModule(0x272c, 0x%x, 0, 0.0f, %.3ff, %.3ff, %.2ff, %.1ff, 0.0f, %.3ff, 0.0f, 0.0f, '
                  '0.0f, 0.0f, 0.0f, 0.0f, 0x1, %.1ff, %.1ff, %.1ff);'
                  % ((WIND, local(y, LIFT), local(z), xr, yr, local(size)) + tuple(float(v) for v in WIND_COLOURS[0])),
                  '        h = EffectModule(0x30);',
                  '        EffectModule(0x19, h, %.3ff, %.3ff, %.3ff);' % tuple(local(v) for v in sc),
                  '        return;', '    }']
    lines.append('}')
    return dict(gust_put='\n'.join(lines), tap_at=gust_at(False), hold_at=gust_at(True),
                flash='0x%x' % FLASH, flash_y='%.3ff' % local(WIND_AIM[1], LIFT),
                flash_size='%.3ff' % local(2.0), flash_rgb='%.1ff, %.1ff, %.1ff' % FX_PURPLE)


WIND_AIM = (0.0, 28.0)          # the summon flash's height (at its chest)

# v28.2 (the user: "make Platinum's pull have more and larger wind on the same axis as fighters that covers a large
# area"): waves of wind pieces instead of v28's one stretched gust. Each piece is the same common wind (WIND, white) at
# WIND_SIZE (v28: 1.6), set out WIND_Z ahead of the stand at WIND_ROWS heights over his floor and blowing back toward it
# (YRot 180) over WIND_TRAVEL x its size (66): together the tap's reach (122 ahead) or, held, from the stand out to
# WIND_Z's last (292: about the camera's width ahead of him; the hold takes anyone ahead of him). Its particles are
# rings round their travel (ptcl: type 4, directional, the ring mesh's plane across it), each tilted 20 degrees by its
# own emitter (rot_init X 0.349): blowing along X they read as rings leaning into the depth (v28's look); WIND_ZROT 90
# about the travel turns that tilt into the depth so the rings stand upright on the fighters' plane and sweep in side-on
# along the stage. A wave on the hit's frame (gust_at) and every WIND_EVERY frames to the pull's last (the tap's 8
# frames; the hold's his VAR_31: 10 - 40), each where the stand is then (the wind follows it wave by wave); its hit gone
# or he hit: killed with it (EffectModule 0x2723, 1, 1). Its rings grow to +-24 x its size as they go: 2.2 (not more)
# and a wave every 13 frames (two live at most) keep the fighters seen through it (2.6 every 9 frames, drawn in the
# previews, put a white wall over the whole camera)
WIND_SIZE = 2.2
WIND_ZROT = 90.0
WIND_ROWS = (10.0, 40.0)
WIND_Z = {False: (68.0, 125.0), True: (68.0, 124.0, 180.0, 236.0, 292.0)}
WIND_EVERY = 13
WIND_LIFE = 26                  # a piece's life (its emitters: 7 frames of births, life 22 + 4 random)


def wind_pieces(hold):
    """[((z, y) world over his floor at the stand, XRot, YRot, ZRot, world size)] for one wave"""
    return [((z, y), 0.0, 180.0, WIND_ZROT, WIND_SIZE) for z in WIND_Z[hold] for y in WIND_ROWS]


def wind_waves(hold, n):
    """the stand frames (its MSC's pl_t) a wave is made on, for a pull of n frames"""
    at = gust_at(hold)
    return [f for f in range(at, at + n + 1) if (f - at) % WIND_EVERY == 0]


def wind_live(hold, n):
    """the most pieces out at once over a use (WIND_LIFE frames each)"""
    w = wind_waves(hold, n)
    k = len(wind_pieces(hold))
    return max(sum(1 for f in w if f <= t < f + WIND_LIFE) for t in range(w[0], w[-1] + WIND_LIFE)) * k


# v28.4 (the user: "use a dust effect towards Platinum and a gray cone instead of the current effects for the pull"):
# each wave (the same frames: wind_waves) is now
# - DUST: the common dash smoke (0x1000009 PtcCommonDashSmoke, its .efc model EffCommonDashSmoke: three puffs that
#   travel along the effect's -Z as they fade, behind a dasher: Z -5 .. +6 at its age 0, -47 .. -6 at age 6 (alpha
#   0.5), gone at age 9 by -71; its particles start up to 13 ahead and drift 25 back at this size) on his floor at
#   DUST_Z ahead of the stand, YRot 0 (its -Z toward the stand): dust blowing in toward Platinum over the pull's
#   area, DUST_SIZE 1.2 (at 1.2 a puff is seen to 56 behind its origin: the nearest, 44 ahead, reaches the stand's
#   front; 39 / 50 apart, each overlapping the next), the farthest at the pull's reach (the tap's hit capsule's end 122,
#   the hold's far pull 292, as v28.2's wind);
# - CONE: the common hit shockwave (0x1000001 PtcCommonHitNormalShockWave, the v20 cone the user saw white; its .efc
#   model EffCommonHitNormalShockWave: impact2 a cone from its apex at the origin along +Z, radius 17 at its open end
#   67 out; impact1 a flat card +-44 to 58 out (shrinking from its age 8); wind1 a wave arc travelling out to 127,
#   +-24) with its apex CONE_Z ahead of the stand at the hitbox's height (HB_Y), YRot 0: it opens away from Platinum
#   along the pull axis, impact1 in the fighters' plane; CONE_SIZE world: its wave out to the pull's hit capsule's end
#   (tap 0.9: 12 + 114 = 126 over 122; hold 1.0: 139 over 136; one cone: its height grows with its length, so not the
#   hold's far pull), coloured CONE_RGB, the request's grey (the call's colour multiplies its model's and particles'
#   colours: its cards' own tints (material gains: impact2 1.58 / 1.4 / 0.59, impact1 1.09 / 0.82 / 1.6) stay in it,
#   darker; its blue-tipped sparks come out dark teal).
#   v28.5 (the user wanted a GREY cone; v28.4's drew muted yellow / violet): the cone is 0x3490000, Giga Mac's own bank
#   (0x349: fighter/gigamac/effect/gigamac/, which kind 0x49 already loads; tools/gigamac_grey_cone.py builds it): a
#   copy of 0x1000001 (its model and its three spark emitters) with every material gain and colour key turned to its
#   luminance (R = G = B), so the same call colour 150 draws it neutral grey. Common 0x1000001 (Little Mac's and
#   everyone's) is untouched. Its shape, size, timing and place as v28.4's.
# The v25 - v28.3 wind (WIND, PtcCommonMagicpotWind) is gone from the pull. Both are killed with the stand (its end,
# his hit, his KO: pl_remove / pl_vanish, EffectModule 0x2723)
DASH_SMOKE, CONE = 0x1000009, 0x3490000          # v28.5: the cone his own grey copy (v28.4 common 0x1000001)
CONE_V284 = 0x1000001
DUST_SIZE = 1.2
DUST_Z = {False: (44.0, 83.0, 122.0), True: (44.0, 94.0, 144.0, 193.0, 243.0, 292.0)}
CONE_Z = 12.0
CONE_SIZE = {False: 0.9, True: 1.0}
CONE_RGB = (150, 150, 150)
DUST_RGB = (255, 255, 255)
PULL_FX = (DASH_SMOKE, CONE)


def pull_pieces(hold):
    """[(gid, (z, y) world over his floor at the stand, XRot, YRot, ZRot, world size, rgb)] for one wave"""
    out = [(DASH_SMOKE, (z, 0.0), 0.0, 0.0, 0.0, DUST_SIZE, DUST_RGB) for z in DUST_Z[hold]]
    out.append((CONE, (CONE_Z, HB_Y), 0.0, 0.0, 0.0, CONE_SIZE[hold], CONE_RGB))
    return out


def pull_live(hold, n, life=26):
    """the most pieces out at once over a use (life frames each)"""
    w = wind_waves(hold, n)
    k = len(pull_pieces(hold))
    return max(sum(1 for f in w if f <= t < f + life) for t in range(w[0], w[-1] + life)) * k


def wind_c():
    """platinum.c's pl_wave (one wave's requests, by mode) and the numbers the template takes"""
    lines = ['void pl_wave(int hold)', '{']
    for hold in (0, 1):
        lines += ['    if (hold == %d)' % hold, '    {']
        for gid, (z, y), xr, yr, zr, size, rgb in pull_pieces(bool(hold)):     # v28.4: dust + the grey cone
            lines.append('        EffectModule(0x272c, 0x%x, 0, 0.0f, %.3ff, %.3ff, %.1ff, %.1ff, %.1ff, %.3ff, 0.0f, '
                         '0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0x1, %.1ff, %.1ff, %.1ff);'
                         % ((gid, local(y, LIFT), local(z), xr, yr, zr, local(size)) + tuple(float(v) for v in rgb)))
        lines += ['        return;', '    }']
    lines.append('}')
    kills = '\n    '.join('EffectModule(0x2723, 0x%x, 1, 1);' % g for g in PULL_FX)
    return dict(wave='\n'.join(lines), tap_at=gust_at(False), hold_at=gust_at(True), kills=kills,
                every=WIND_EVERY, flash='0x%x' % FLASH, flash_y='%.3ff' % model_local(WIND_AIM[1], LIFT_V28),
                flash_size='%.3ff' % model_local(2.0), flash_rgb='%.1ff, %.1ff, %.1ff' % FX_PURPLE,
                fade_n=PL_FADE_N, fade_to=PL_FADE_TO)


# v28.2 (the user: "make Platinum disappear when Giga Mac is hit"): its vanish: its hit and wind gone at once, the
# summon flash at its chest, its scale down to PL_FADE_TO of it over PL_FADE_N frames, then removed
PL_FADE_N = 6
PL_FADE_TO = 0.2
# v28.3 (the user: "make Platinum fade away shortly after down special finishes the pull"): FADE_AFTER frames after
# the pull's last frame (its own frame count: the hit's frame - 1 + the pull's frames - 1; tap 32, hold 47 - 77) it
# fades over FADE_FRAMES frames, then is removed (tap: its frames 42 - 57, removed on 58; hold with the 10-frame pull
# 57 - 72, removed on 73). No alpha it can set: a fighter / article material's alpha is its texture's x its vertex
# colour (fighter shaders; NU_finalColorGain is read by the unlit stage shaders only), ColorBlendModule's overlay
# changes the colour not the alpha, a model.mta plays on its own clock: so a dither in time, VisibilityModule on / off
# with error diffusion, the share of shown frames falling from FADE_FRAMES / (FADE_FRAMES + 1) to 1 / (FADE_FRAMES +
# 1) (fade_shown)
FADE_AFTER = 10
FADE_FRAMES = 16


def fade_shown(n=FADE_FRAMES):
    """[shown?] for the fade's frames 0 .. n - 1 (platinum.c pl_fade_out): error diffusion from 0.5"""
    acc, out = 0.5, []
    for i in range(n):
        acc += 1.0 - (i + 1.0) / (n + 1.0)
        out.append(acc >= 1.0)
        if acc >= 1.0:
            acc -= 1.0
    return out


def removal_frame(hold, n):
    """the stand frame (pl_t) it is removed on for a pull of n frames"""
    return gust_at(hold) + n - 1 + FADE_AFTER + FADE_FRAMES


def flash_x(lr):
    """the summon / vanish flash's offsets on bone 0 (x, z) with the model STAND_DEPTH behind (depth_offset's, for
    the motions' TransN turn: _TRANS_YAW)"""
    m = np.array(omo.qmat(_TRANS_Q))
    v = m.T @ np.array([lr * STAND_DEPTH / STAND_SCALE, 0.0, 0.0])
    return float(v[0]), float(v[2])


_TRANS_Q = (0.0, 0.0685182735323906, 0.0, 0.9976498615206342)   # the stand motions' TransN (checked in build)


def lerp_frames(keys, n):
    out = []
    for f in range(n):
        for (f0, s0), (f1, s1) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                out.append(s0 + (s1 - s0) * (f - f0) / float(f1 - f0) if f1 > f0 else s0)
                break
        else:
            out.append(keys[-1][1])
    return out


def _sample(src, h, fr):
    a = int(math.floor(fr))
    b = min(a + 1, src.frames - 1)
    a = min(a, src.frames - 1)
    t = fr - a
    pa, qa, sa = src.sample(h, a)
    pb, qb, sb = src.sample(h, b)
    qa, qb = np.array(qa), np.array(qb)
    if np.dot(qa, qb) < 0:
        qb = -qb
    q = qa * (1 - t) + qb * t
    q = q / (np.linalg.norm(q) or 1.0)
    if q[3] < 0:
        q = -q
    p = tuple(np.array(pa) * (1 - t) + np.array(pb) * t)
    s = tuple(np.array(sa) * (1 - t) + np.array(sb) * t)
    return p, tuple(q), s


def retime(data, keys, n, yaw_node=None, yaw=0.0):
    """an .omo with n frames: frame f shows the source at lerp_frames(keys)[f] (interpolated); yaw_node (a bone hash)
    turned yaw degrees about Y on every frame"""
    src = omo.Omo(data)
    out = omo.Omo(data)
    out.frames = n
    fr = lerp_frames(keys, n)
    for node in src.nodes:
        h = node[1]
        tr = omo.tracks(src, h)
        smp = [_sample(src, h, x) for x in fr]
        rot = [s[1] for s in smp] if 'rot' in tr else None
        if h == yaw_node:
            c, s = math.cos(math.radians(yaw) / 2), math.sin(math.radians(yaw) / 2)
            rot = [tuple(quat_mul((0.0, s, 0.0, c), q)) for q in (rot or [(0.0, 0.0, 0.0, 1.0)] * n)]
        omo.set_node(out, h, [s[0] for s in smp] if 'pos' in tr else None, rot,
                     [s[2] for s in smp] if 'scl' in tr else None)
    return out.encode()


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    q = (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
         aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
    return q if q[3] >= 0 else tuple(-x for x in q)


def bone_hash(model, name):
    """a bone's hash as the .omo tracks name it: the model.vbn's own hash field (not a CRC of the name)"""
    return next(h for n, _p, h in omo.vbn_read(os.path.join(model, 'model.vbn')) if n == name)


def smooth_keys(keys, n):
    """keys [(frame, value)] -> n values, smoothstep between keys"""
    out = []
    for f in range(n):
        for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                t = (f - f0) / float(f1 - f0) if f1 > f0 else 0.0
                out.append(v0 + (v1 - v0) * t * t * (3 - 2 * t))
                break
        else:
            out.append(keys[-1][1])
    return out


def _q(q):
    return np.array(q, float)


def _qmul(a, b):
    return _q(quat_mul(tuple(a), tuple(b)))


def _qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def _qyaw(deg):
    return np.array([0.0, math.sin(math.radians(deg) / 2), 0.0, math.cos(math.radians(deg) / 2)])


def _qaxis(axis, deg):
    a = np.array(axis, float) / np.linalg.norm(axis)
    return np.r_[a * math.sin(math.radians(deg) / 2), math.cos(math.radians(deg) / 2)]


def _qslerp(a, b, t):
    if np.dot(a, b) < 0:
        b = -b
    q = a * (1 - t) + b * t
    return q / np.linalg.norm(q)


def _rotv(q, v):
    return np.array(omo.qmat(tuple(q))) @ np.asarray(v, float)


def front_angle(o, bones, fr):
    """the pose's chest direction (up x the left-to-right shoulder line), degrees from +Z (its facing) toward +X"""
    w = omo.world(o, bones, int(fr))
    lft, rgt = np.array(w['LShoulderJ'])[:3, 3], np.array(w['RShoulderJ'])[:3, 3]
    f = np.cross([0.0, 1.0, 0.0], rgt - lft)
    return math.degrees(math.atan2(f[0], f[2]))


def pitch_to(o, bones, fr, q_turn, lean):
    """the rotation about the pose's shoulder line (once turned by q_turn) that leans its spine (HipN to NeckN) lean
    degrees off vertical (forward +)"""
    w = omo.world(o, bones, int(fr))
    p = {b: _rotv(q_turn, np.array(w[b])[:3, 3]) for b in ('HipN', 'NeckN', 'LShoulderJ', 'RShoulderJ')}
    lat = p['RShoulderJ'] - p['LShoulderJ']
    lat = lat - lat[1] * np.array([0.0, 1.0, 0.0])
    lat /= np.linalg.norm(lat)
    front = np.cross([0.0, 1.0, 0.0], lat)
    v = p['NeckN'] - p['HipN']
    now = math.degrees(math.atan2(np.dot(v, front), v[1]))
    best = None
    for sgn in (1.0, -1.0):
        q = _qaxis(lat, sgn * (now - lean))
        u = _rotv(q, v)
        err = abs(math.degrees(math.atan2(np.dot(u, front), u[1])) - lean)
        if best is None or err < best[0]:
            best = (err, q)
    return best[1]


HAND_PACS = (('lhand.pac', 'Lhand'), ('rhand.pac', 'Rhand'))


def hand_motions(hands_dir):
    """{body motion name (FitLittlemacBodyMain...): [hand omo bytes]} from his motion/body lhand / rhand.pac: the
    finger bones (LFingerBaseN, L/RThumb1-3N, L/RIndex1-3N: a fighter poses them from these packs)"""
    out = {}
    for f, tok in HAND_PACS:
        for name, data in omo.pac_read(os.path.join(hands_dir, f)):
            out.setdefault(name.replace(tok, 'Main', 1), []).append(data)
    return out


def float_motion(pac, bones, n, keys, hands=None):
    """the stand's upright float (above), n frames: v28 the upper body PUMP's at the source frame lerp_frames(keys)
    gives each frame (interpolated), turned / leaned as its pose at PUMP_LAND; hands ({main name: [hand omo bytes]},
    hand_motions: the finger bones, sampled the same way); the tracks in the model's bone order"""
    d = dict(pac)
    src = omo.Omo(d[PUMP])
    legs_o, legs_fr = omo.Omo(d[LEGS[0]]), LEGS[1]
    h = {name: hh for name, _p, hh in bones}
    turn0 = _qyaw(FRONT - front_angle(src, bones, PUMP_LAND))
    turn0 = _qmul(pitch_to(src, bones, PUMP_LAND, turn0, LEAN), turn0)
    turn_l = _qyaw(FRONT - front_angle(legs_o, bones, legs_fr))
    sf = lerp_frames(keys, n)
    hip = h['HipN']
    P_legs = {nd[1]: _sample(legs_o, nd[1], legs_fr) for nd in legs_o.nodes}
    hipq_legs = _qmul(turn_l, P_legs[hip][1])
    legs = {h[b] for b in LEG_BONES}
    roots = {h[b] for b in LEG_ROOTS}

    def build(turn, sf, n):
        out = omo.Omo(d[PUMP])
        out.frames = n
        tracks = {}
        for nd in src.nodes:
            hh = nd[1]
            pos, rot = [], []
            for f in range(n):
                p, q, _s = _sample(src, hh, sf[f])
                p = np.array(p)
                hipq = _qmul(turn, _sample(src, hip, sf[f])[1])
                if hh == hip:
                    q = hipq
                elif hh in legs:
                    q = _q(P_legs[hh][1])
                elif hh in roots:
                    # the leg hangs as in LEGS in model space: its local rotation under this frame's hip
                    q = _qmul(_qmul(_qinv(hipq), hipq_legs), P_legs[hh][1])
                else:
                    q = _q(q)
                if hh == h['TransN']:
                    p = np.zeros(3)
                if hh == h['RotN']:
                    p = p + np.array([0.0, BOB * math.sin(2 * math.pi * f / BOB_PERIOD), 0.0])
                pos.append(tuple(p))
                rot.append(tuple(q if q[3] >= 0 else -q))
            tracks[hh] = (pos, rot)
        for hh, (pos, rot) in tracks.items():
            tr = omo.tracks(src, hh)
            omo.set_node(out, hh, pos if 'pos' in tr else None, rot if 'rot' in tr else None, None)
        return out
    # the turn about the vertical that puts the chest FRONT off its facing in the held guard after the pump (PUMP_REF;
    # the body still turning through the landing), measured on the stand's own pose (the lean's tilt about the shoulder
    # line moves it: a second pass); the same turn for every motion (frames 0 - 9 the same in both)
    ref = build(turn0, [PUMP_REF], 1)
    out = build(_qmul(_qyaw(FRONT - front_angle(omo.Omo(ref.encode()), bones, 0)), turn0), sf, n)
    o1 = omo.Omo(out.encode())
    if hands is not None:
        # v25: the fingers: an article only plays its main.pac (no hand packs), so a bone left out of it stays at the
        # origin and its vertices stretch to the stage's centre (tools/article_skin.py); keyed here like the rest
        for x in hands[PUMP]:
            oh = omo.Omo(x)
            for nd in oh.nodes:
                hh = nd[1]
                if o1.node(hh) is not None:
                    continue
                pos, rot = [], []
                for f in range(n):
                    p, q, _s = _sample(oh, hh, sf[f])
                    pos.append(tuple(p))
                    q = _q(q)
                    rot.append(tuple(q if q[3] >= 0 else -q))
                tr = omo.tracks(oh, hh)
                omo.set_node(o1, hh, pos if 'pos' in tr else None, rot if 'rot' in tr else None, None)
        order = {hh: i for i, (_nm, _p, hh) in enumerate(bones)}
        o1.nodes.sort(key=lambda nd: order.get(nd[1], len(order)))
    return o1.encode()


def depth_offset(motion, bones, lr):
    """v28.3: the RotN offset (model units, TransN's frame) that puts the model STAND_DEPTH world units behind the
    article (world -Z) facing lr: (lr x d, 0, 0) in the article's frame, d = STAND_DEPTH / STAND_SCALE, turned into
    TransN's frame (its motion's own yaw, the same on every frame)"""
    o = omo.Omo(motion)
    q = o.sample(bones[0][2], 0)[1]
    assert all(max(abs(a - b) for a, b in zip(o.sample(bones[0][2], f)[1], q)) < 1e-6 for f in range(o.frames))
    m = np.array(omo.qmat(q))[:3, :3]
    return tuple(float(v) for v in m.T @ np.array([lr * STAND_DEPTH / STAND_SCALE, 0.0, 0.0]))


def with_depth(motion, bones, lr):
    """v28.3: the motion with RotN moved by depth_offset (every frame)"""
    o = omo.Omo(motion)
    assert max(abs(a - b) for a, b in zip(o.sample(bones[0][2], 0)[1], _TRANS_Q)) < 1e-6   # flash_x's
    h = bones[1][2]
    assert bones[1][0] == 'RotN' and [n for n, p, _h in bones if p == 0] == ['RotN']
    dx, dy, dz = depth_offset(motion, bones, lr)
    pos = [tuple(a + b for a, b in zip(o.sample(h, f)[0], (dx, dy, dz))) for f in range(o.frames)]
    omo.set_node(o, h, pos, None, None)
    return o.encode()


def stand_motions(pac, model, hands=None):
    bones = omo.vbn_read(os.path.join(model, 'model.vbn'))
    tap = float_motion(pac, bones, TAP_LEN, TAP_KEYS, hands)
    hold = float_motion(pac, bones, HOLD_LEN, HOLD_KEYS, hands)
    out = []
    for m in MOTIONS:
        x = tap if m.startswith('Tap') else hold
        out.append((anim_name(m) + '.omo', with_depth(x, bones, 1.0 if m.endswith('R') else -1.0)))
    return out


def body_pac(pac):
    d = dict(pac)
    new = {PAC_SLAM: retime(d[SRC_SWING], SLAM_KEYS, SLAM_LEN), PAC_LAND: retime(d[SRC_LANDING], LAND_KEYS, LAND_LEN)}
    return [(n, new.get(n, x)) for n, x in pac]


# ================================================================ textures and model
def recolour(rgb, table, alpha):
    """each texel to the palette colour of its nearest source colour, its shading kept (luminance ratio)"""
    px = rgb[..., :3].astype(np.float64)
    src = np.array([s for s, _t in table], np.float64)
    dst = np.array([t for _s, t in table], np.float64)
    d = ((px[..., None, :] - src) ** 2).sum(-1)
    k = d.argmin(-1)
    lum = lambda c: c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114  # noqa: E731
    ratio = (lum(px) + 8.0) / (lum(src[k]) + 8.0)
    out = np.clip(dst[k] * ratio[..., None], 0, 255)
    a = np.full(out.shape[:2] + (1,), 255.0 * alpha)
    return np.concatenate([out, a], -1).round().astype(np.uint8)


def resize(img, size):
    from PIL import Image
    if img.shape[0] <= size:
        return img
    ch = [np.asarray(Image.fromarray(img[..., c]).resize((size, size), Image.BILINEAR)) for c in range(4)]
    return np.stack(ch, -1)


def tex_id(k):
    import fighter_texture_ids as TX
    return TX.article_id('gigamac', ART) + k


def stand_textures(nut_path):
    """[(new id, GX2 format, RGBA)] for his model.nut's textures (0x4033000k -> the article's id + k)"""
    import nut
    d, texs = nut.load(nut_path)
    out = []
    for t in texs:
        k = t.tex_id - BODY_TEX
        assert 0 <= k < 0x10, hex(t.tex_id)
        img = nut.decode(d, t)
        if k == 0:                                  # the hair
            img = np.concatenate([np.tile(np.array(HAIR_COLOUR, np.uint8), img.shape[:2] + (1,)),
                                  np.full(img.shape[:2] + (1,), round(255 * STAND_ALPHA), np.uint8)], -1)
            fmt = 0x33
        elif k == 2:                                # the clothes / gloves / shoes atlas
            img = recolour(resize(img, 512), ATLAS_MAP, STAND_ALPHA)
            fmt = 0x33
        elif k == 8:                                # the skin (face, body, mouth)
            img = recolour(img, SKIN_MAP, STAND_ALPHA)
            fmt = 0x33
        elif k in (1, 3, 9):                        # normal maps (AO in alpha)
            img = resize(img, NORMAL_SIZE)
            fmt = 0x33
        else:                                       # the eyes, the ramps: as they are
            fmt = {0x31: 0x31, 0x32: 0x33, 0x33: 0x33, 0x1A: 0x1A}.get(t.fmt, 0x1A)
        out.append((tex_id(k), fmt, img))
    return out


def stand_nud(path, bones=None, posed=None):
    """his model.nud: every material alpha-blended (src 1 / dst 1, as tools/ultimate_fighter.py's blend template) but
    the eyes', the face / blink / talk meshes hidden (indices zeroed: an article shows every mesh), the texture ids the
    article's. v25 (posed: the bone hashes the stand's motions key): the vertices on any other bone (his HLP_ helper
    bones: a fighter computes them, an article never does) on their nearest keyed ancestor (article_skin.rebind,
    Greninja's clones' fix), so none is left at the stage's origin"""
    import fighter_texture_ids as TX
    d = bytearray(open(path, 'rb').read())
    assert d[:4] == b'NDP3'
    nmesh, = struct.unpack('>h', d[0xA:0xC])
    pstart, psize, vsize, vasize = struct.unpack('>iiii', d[0x10:0x20])
    str_base = 0x30 + pstart + psize + vsize + vasize
    for i in range(nmesh):
        o = 0x30 + i * 0x30
        name_off, = struct.unpack('>i', d[o + 32:o + 36])
        name = d[str_base + name_off:d.index(b'\0', str_base + name_off)].decode()
        npoly, obj = struct.unpack('>hi', d[o + 42:o + 48])
        hide = any('_%s_' % h in name for h in HIDDEN_MESHES)
        eye = '_Eye_' in name
        for j in range(npoly):
            q = obj + j * 0x30
            poff, = struct.unpack('>i', d[q:q + 4])
            nidx, = struct.unpack('>H', d[q + 32:q + 34])
            if hide:
                a = 0x30 + pstart + poff
                d[a:a + 2 * nidx] = bytes(2 * nidx)
            for to in struct.unpack('>4i', d[q + 16:q + 32]):
                if to and not eye:
                    struct.pack_into('>H', d, to + 8, 1)
                    struct.pack_into('>H', d, to + 12, 1)
    ids = {BODY_TEX + k: tex_id(k) for k in range(0x10)}
    out = TX.nud_set_ids(bytes(d), ids)
    if posed is not None:
        import article_skin
        out, moved = article_skin.rebind(out, bones, posed)
        print('stand: rebound %s' % ', '.join('%s -> %s' % kv for kv in sorted(moved.items())))
    return out


def stand_model(body, fireball, out, posed=None):
    import nut
    os.makedirs(out, exist_ok=True)
    bones = omo.vbn_read(os.path.join(body, 'model.vbn'))
    open(os.path.join(out, 'model.nud'), 'wb').write(stand_nud(os.path.join(body, 'model.nud'), bones, posed))
    open(os.path.join(out, 'model.nut'), 'wb').write(nut.write_ntwu(stand_textures(os.path.join(body, 'model.nut'))))
    for f in ('model.vbn', 'model.jtb'):
        shutil.copy(os.path.join(body, f), os.path.join(out, f))
    for f in ('model.sb', 'model.nhb', 'model.xmb'):
        shutil.copy(os.path.join(fireball, f), os.path.join(out, f))
    open(os.path.join(out, 'model.mta'), 'wb').close()


# ================================================================ ACMD
def color(rgb):
    return 'LAST_EFFECT_SET_COLOR(Red=%g, Green=%g, Blue=%g)' % rgb


def ge(graphic, bone, x, y, z, size, terminate=1, xrot=0, yrot=0, zrot=0):
    return ('Graphic_Effect(Graphic=0x%X, Bone=0x%X, X=%g, Y=%g, Z=%g, XRot=%g, YRot=%g, ZRot=%g, Size=%g, RandomX=0, '
            'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=%d)' %
            (graphic, bone, x, y, z, xrot, yrot, zrot, size, terminate))


def stand_hit(z1=HB_Z1):
    return ('Extra_Extended_Special_Hitbox(ID=0, Part=0, Bone=0, Damage=%g, Angle=361, KBG=0, FKB=0, BKB=%d, Size=%g, '
            'X=0, Y=%g, Z=%g, Effect=0, Trip=0, Hitlag=0.5, SDI=0, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=0, '
            'SFXType=1, Ground/Air=3, Direct/Indirect=0, Type=4, HitBits=0x3F, Unk41=0, CollisionPart=0xF, NoScale=0, '
            'Shieldable=1, Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3, '
            'NoGrabRelease=0, TeamDamage=0, DisableHitlag=1, NoGFX=0, Flinchless=0, X2=0, Y2=%g, Z2=%g, HitstunMul=%d, '
            'HitstopMul=0, HitstopFrames=0, SelfHitstopMul=0, SelfHitstopFrames=0, DIMul=0)' %
            (HB_DMG, HB_BKB, local(HB_R), local(HB_Y, LIFT), local(HB_Z0), local(HB_Y, LIFT), local(z1),
             -HB_STUN_ADD))


def stand_scripts(m):
    """the stand's game / effect / sound / expression for motion m"""
    hit = TAP_HIT if m.startswith('Tap') else HOLD_HIT
    game = ['FRAME(Frames=%d)' % hit, stand_hit(HB_Z1_TAP if m.startswith('Tap') else HB_Z1), 'Hitbox_KB_Limit(ID=0, KBMin=%d, KBMax=%d)' % (HB_KB, HB_KB),
            'Hitbox_Hold(ID=0, Mode=2)', 'WAIT(Frames=%d)' % (HB_FRAMES if m.startswith('Tap') else HB_FRAMES_HOLD),
            'Remove_All_Hitboxes()']
    effect = []          # v26: its effects (the summon flash, the wind) are its MSC's (platinum.c pl_gust)
    sound = []           # v28.4: none (v25 - v28.3 its wind 0x82B001D): his MSC plays the pull's wind (gigamac.c)
    return {'game': game, 'effect': effect, 'sound': sound, 'expression': []}


def body_scripts():
    """{(kind, slot): lines}: the summon (0x285), the slam (0x28D), its landing (0x289). v28: 0x291 (SpecialAirLwHit,
    unused by the down special) left as its base has it: v27's up special uses it for the weak throw
    (tools/gigamac_up_special.py); v23 - v27 wrote it empty, wiping that throw when run on v27's game.bin"""
    land_fx = [ge(LANDING_SMOKE, 0, 0, 0, 0, 2.2, 0), ge(SHOCKWAVE, 0, 0, 1, 0, 1.6, 0), color(FX_PURPLE),
               ge(QUAKE_FX, 0, 0, 0, 0, 1.6, 0)]
    return {
        ('game', SPECIAL_LW): [], ('game', SPECIAL_LW_HIT): [], ('game', SPECIAL_AIR_LW): [],
        ('effect', SPECIAL_LW): [ge(FLASH, 0, 0, 14, 14, 1.6), color(FX_PURPLE),
                                 'Color_Overlay(Red=200, Green=110, Blue=235, Alpha=90)', 'WAIT(Frames=4)',
                                 'Terminate_Overlays()'],
        ('effect', SPECIAL_AIR_LW): ['FRAME(Frames=17)', ge(WIND, 0, 0, 8, 0, 1.4), color(FX_PURPLE)],
        ('effect', SPECIAL_LW_HIT): land_fx,
        # v28.3 (the user: "remove all sounds except for the wind sound from grounded down special"): his summon's
        # 0x82B001B (Special_L01, Little Mac's counter's 0.28 s chime) gone; the wind (the stand's 0x82B001D,
        # Special_N01: a 2.25 s rushing whoosh, on its pull) kept
        # v28.4 (the user: "remove the sound effects from grounded down special ... just make it his down smash
        # voiceline and a common wind sound effect"): the summon plays his down smash's voice (AttackLw4's own
        # Sound_Effect 0x82C0006, snd_vc_Gigamac label 6); the wind is the common bank's, played by his MSC over the
        # pull (gigamac.c gm_pl_wind_se)
        ('sound', SPECIAL_LW): ['Sound_Effect(SFX=0x%X)' % DSMASH_VOICE],
        ('sound', SPECIAL_AIR_LW): ['FRAME(Frames=17)', 'Sound_Effect(SFX=0x82B0029)', 'Sound_Effect(SFX=0x82B0010)'],
        ('sound', SPECIAL_LW_HIT): ['Sound_Effect(SFX=0x120)', 'Sound_Effect(SFX=0x82B003B)'],
        ('expression', SPECIAL_LW): [], ('expression', SPECIAL_AIR_LW): [],
        ('expression', SPECIAL_LW_HIT): ['Rumble(Kind=0x13, StartFrame=0)', 'QUAKE(Kind=4)',
                                         'FRAME(Frames=%d)' % (LAND_LEN - 6), 'Slope_Full(SlopeStatus=6, Frames=6)'],
    }


def build_body_acmd(acmd_in, out, game_base=None):
    """the body's 4 files: ACMD_IN's (game.bin: game_base when given, tools/gigamac_acmd_base.py) with the down
    special's scripts written; each checked to differ from its base only in those"""
    import gigamac_acmd_base as AB
    d = open(os.path.join(acmd_in, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    files = {k: acmd.ACMDFile.load(AB.path(acmd_in, k, game_base)) for k in AB.KINDS}
    for (kind, slot), lines in body_scripts().items():
        files[kind].scripts[mt[slot]] = [cmd(t) for t in lines] + [acmd.Command(acmd.END)]
    os.makedirs(out, exist_ok=True)
    for k, f in files.items():
        f.save(os.path.join(out, k + '.bin'))
        AB.check_only(AB.path(acmd_in, k, game_base), os.path.join(out, k + '.bin'),
                      {mt[sl] for kk, sl in body_scripts() if kk == k}, 'gigamac_down_special')
    return files, mt


def build_stand_acmd(out):
    os.makedirs(out, exist_ok=True)
    names = [script_name(m) for m in MOTIONS]
    open(os.path.join(out, 'motion.mtable'), 'wb').write(b''.join(struct.pack('>I', acmd.crc(n)) for n in names))
    files = {}
    for k in ('game', 'effect', 'sound', 'expression'):
        files[k] = acmd.ACMDFile({acmd.crc(script_name(m)): [cmd(t) for t in stand_scripts(m)[k]] +
                                  [acmd.Command(acmd.END)] for m in MOTIONS})
        files[k].save(os.path.join(out, k + '.bin'))
    return files


# ================================================================ the article's MSC
PLATINUM_C = r'''
// ===================================================================
// Giga Mac Platinum (tools/gigamac_down_special.py)
// ===================================================================
int pl_on;        // 1 once it has its owner
int pl_wait;      // frames waited for him
int pl_slot;      // his player slot (0 - 7)
int pl_mot;       // its motion: 0 TapR, 1 HoldR, 2 TapL, 3 HoldL
int pl_t;         // frames out
int pl_len;       // its motion's length
float pl_lr;      // v24: its facing (his, as it is made)
int pl_fade;      // v28.2: its vanish's frames (0: none)
float pl_dither;  // v28.3: its fade's error diffusion

int pl_wait_max() { return 120; }    // v24: a stand that can't find him stays 2 s, still and seen (v23: 10, hidden)
float pl_code() { return 73.0f; }    // v24: his spawn code (his VAR_24; v23: 1.0 with a KIND test)
float pl_check() { return 7349.0f; } // v24: and its check (his VAR_29): another object's VAR_24 can't match both
float pl_z() { return %(z)s; }
int pl_tap_len() { return %(tap_len)d; }
int pl_hold_len() { return %(hold_len)d; }
float pl_scale() { return %(scale)s; }   // v24: his model scale x %(grow)s (PostureModule 0x2713); v28.2 x %(shrink)s
float pl_lift() { return %(lift)s; }     // v24: over his floor (its boots at his knees; v28.2: kept there, smaller)
int pl_fade_n() { return %(fade_n)d; }      // v28.2: its vanish's frames
int pl_fade_after() { return %(fade_after)d; }  // v28.3: its fade: this many frames after the pull's last
int pl_fade_frames() { return %(fade_frames)d; }  // ... over this many, then removed

float pl_shared(int k)
{
    return WorkModuleF(0, 0x0f000340 + 8 * pl_slot + k);
}

float pl_slot_pos(int s, int n)
{
    return WorkModuleF(0, 0x0f000020 + 4 * s + n);
}

int pl_slot_kind(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 5);
}

int pl_slot_status(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 2);
}

// v24: whether slot s holds a value within 0.25 of v in its shared variable k (SLOTn_SHARED_k: its VAR_24 + k)
int pl_has(int s, int k, float v)
{
    float d;
    d = WorkModuleF(0, 0x0f000340 + 8 * s + k) - v;
    return d < 0.25f && d > -0.25f;
}

// its owner: the nearest slot with his spawn code waiting (his VAR_24 73, VAR_29 7349): the article is made at his body.
// v24: no KIND test (v23: kind 0x49 and VAR_24 > 0.5): the stand never appeared in the user's v23 game, and a KIND read
// that doesn't give 0x49 would hide it and remove it after 10 frames; the code alone can't come from anyone else
// (Cementoss's are type 1 - 5 + 256 x seq, never 73; Mewtwo's / Greninja's / Sephiroth's VAR_24 can hold any float but
// not 73 and 7349 in VAR_29 together)
int pl_find_owner()
{
    int s;
    int best;
    float bd;
    float d;
    float dx;
    float dy;
    best = -1;
    bd = 0;
    s = 0;
    while (s < 8)
    {
        if (pl_has(s, 0, pl_code()) && pl_has(s, 5, pl_check()))
        {
            dx = pl_slot_pos(s, 0) - PostureModuleF(0x1);
            dy = pl_slot_pos(s, 1) - PostureModuleF(0x2);
            d = dx * dx + dy * dy;
            if (best < 0 || d < bd)
            {
                best = s;
                bd = d;
            }
        }
        s += 1;
    }
    return best;
}

// gone: KO'd (his status 0xB1 / 0xB2). v24: no KIND test (v23: also gone when his slot's kind isn't 0x49, which with
// a bad KIND read would remove it the frame it found him); a player who leaves: its motion's end removes it
int pl_owner_gone()
{
    int st;
    st = pl_slot_status(pl_slot);
    return st == 0xb1 || st == 0xb2;
}

void pl_remove()
{
    if (pl_on == 1)
    {
        WorkModule(0, 0.0f, 0x0f000340 + 8 * pl_slot + 4);  // v25: his VAR_28 0: gone (his grabs / shield back: gm_hold_blocked)
    }
    AttackModule(0x2719);
    %(kills)s    // v28.4: its pull's dust / cone gone with it
    BattleObject(0x9);
}

// v28.2 (the user: "make Platinum disappear when Giga Mac is hit"; his MSC writes 9 into his VAR_28, gigamac.c
// gm_pl_vanish; or he is KO'd): its hit and its wind gone at once, his VAR_28 0 (it no longer reads his variables: a
// new stand of his can use them), the summon flash at its chest, then pl_fade_n() frames shrinking (pl_frame), removed
// v28.3: the summon / vanish flash at its chest, where the model is (STAND_DEPTH behind the article: flash_x)
void pl_flash()
{
    if (pl_lr < 0)
    {
        EffectModule(0x272c, %(flash)s, 0, %(fxl)s, %(flash_y)s, %(fzl)s, 0.0f, 0.0f, 0.0f, %(flash_size)s, 0.0f, 0.0f,
                     0.0f, 0.0f, 0.0f, 0.0f, 0x1, %(flash_rgb)s);
        return;
    }
    EffectModule(0x272c, %(flash)s, 0, %(fxr)s, %(flash_y)s, %(fzr)s, 0.0f, 0.0f, 0.0f, %(flash_size)s, 0.0f, 0.0f,
                 0.0f, 0.0f, 0.0f, 0.0f, 0x1, %(flash_rgb)s);
}

void pl_vanish()
{
    AttackModule(0x2719);
    %(kills)s
    pl_flash();
    VisibilityModule(0x2710, 1);                 // v28.3: seen while it shrinks (a hit mid-fade)
    if (pl_on == 1)
    {
        WorkModule(0, 0.0f, 0x0f000340 + 8 * pl_slot + 4);
    }
    pl_on = 2;
    pl_fade = 1;
}

void pl_still()
{
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xf, 0, 0, 0);
    WorkModule(0x7, 9999, 0x10000004);  // the fireball's life count (its base's): never runs out
}

// v24: facing his way as it is made (his slot's facing: the one his MSC keeps for the pull area, his VAR_4; kept if he
// turns later, as the area is): set_lr, then update_rot_y_lr (PostureModule 2: an article's facing set here doesn't
// turn the model by itself). Its motions face +Z (no turn of their own), so the model faces the way he does; its hit
// and effects (bone 0's +Z) turn with it
void pl_face()
{
    pl_lr = 1.0f;
    if (pl_slot_pos(pl_slot, 3) < 0)
    {
        pl_lr = -1.0f;
    }
    PostureModule(0, pl_lr);
    PostureModule(0x2);
}

void pl_place()
{
    PostureModule(0x2713, pl_scale());
    PostureModule(0x3, pl_shared(2), pl_shared(3) + pl_lift(), pl_z());
}

// v26: its effects, by its own frame count (pl_t: its motion's frame; the hold's from the frame it switches): the
// summon flash on frame 1 (its bone 0 placed by then). v28.2 the wind in waves (tools/gigamac_down_special.py
// wind_pieces / wind_waves): one on the hit's frame (tap %(tap_at)d, hold %(hold_at)d: the pump's landing, the pull's first)
// and every %(every)d frames to the pull's last (its frames: his VAR_31), each piece set out ahead of the stand where it is
// then, blowing in toward it, its rings upright on the fighters' plane (v26 - v28: one gust stretched over the reach)
%(wave)s

int pl_gust_at(int hold)
{
    if (hold)
    {
        return %(hold_at)d;
    }
    return %(tap_at)d;
}

// v28.2: the pull's frames (his VAR_31: the tap's 8, the hold's 10 - 40)
int pl_pull_n()
{
    return (int)(pl_shared(7) + 0.5f);
}

void pl_gust()
{
    int hold;
    int at;
    hold = pl_mot %% 2;
    at = pl_gust_at(hold);
    if (pl_t == 1)
    {
        pl_flash();
    }
    if (pl_t >= at && pl_t <= at + pl_pull_n() && (pl_t - at) %% %(every)d == 0)
    {
        pl_wave(hold);
    }
    if (hold && pl_t == at + pl_pull_n() + 2)
    {
        AttackModule(0x2719);                    // v28.2: the hold's hit out through its pull, then gone
    }
}

// v28.3: the pull's last frame (its own frames: tap 32, hold 47 with its 10-frame pull)
int pl_pull_last()
{
    return pl_gust_at(pl_mot %% 2) + pl_pull_n() - 1;
}

// v28.3 (the user: "make Platinum fade away shortly after down special finishes the pull"): from pl_fade_after()
// frames after the pull's last, pl_fade_frames() frames of fade, then removed (1). No alpha to set (its materials'
// alpha is its textures'): shown on a falling share of the frames (error diffusion: 16 / 17 of a frame shown on the
// first, 1 / 17 on the last), a dither in time
int pl_fade_out()
{
    int i;
    i = pl_t - pl_pull_last() - pl_fade_after();
    if (i < 0)
    {
        return 0;
    }
    if (i >= pl_fade_frames())
    {
        pl_remove();
        return 0x1;
    }
    if (i == 0)
    {
        pl_dither = 0.5f;
    }
    pl_dither += 1.0f - (float)(i + 1) / (float)(pl_fade_frames() + 1);
    if (pl_dither >= 1.0f)
    {
        pl_dither -= 1.0f;
        VisibilityModule(0x2710, 1);
        return 0;
    }
    VisibilityModule(0x2710, 0);
    return 0;
}

void pl_frame()
{
    pl_still();
    if (pl_on == 0)
    {
        if (pl_wait == 0)
        {
            // v24 (a diagnosis in game): shown from its first frame, before the owner search, where it is made (his
            // hand), in TapR's first pose held (rate 0). Found: as designed below, the same frame. Not found: it stays
            // so for pl_wait_max() frames (about 2 s), then goes: nothing at all in game = no stand object; a still
            // stand = the search failed; normal play = fixed
            VisibilityModule(0x2710, 1);
            MotionModule(0x1, 0, 0, 0.0f);
        }
        pl_slot = pl_find_owner();
        if (pl_slot < 0)
        {
            pl_wait += 1;
            if (pl_wait > pl_wait_max())
            {
                pl_remove();
            }
            return;
        }
        WorkModule(0, 0.0f, 0x0f000340 + 8 * pl_slot);     // the code taken
        WorkModule(0, 0.0f, 0x0f000340 + 8 * pl_slot + 5); // v24: and its check
        pl_on = 1;
        pl_t = 0;
        pl_face();
        pl_mot = 0;
        if (pl_lr < 0)
        {
            pl_mot = 2;
        }
        pl_len = pl_tap_len();
        MotionModule(0x1, pl_mot, 0, 1.0f);
        VisibilityModule(0x2710, 1);
        pl_place();
        if (pl_shared(4) < 8.5f)                             // v28.2: not when he was hit before it found him (9)
        {
            WorkModule(0, 3.0f, 0x0f000340 + 8 * pl_slot + 4);  // v24: tell him (his VAR_28): found, motion set
        }
    }
    if (pl_on == 2)
    {
        pl_fade += 1;                                        // v28.2: its vanish: shrinking where it is, then gone
        PostureModule(0x2713, pl_scale() * (1.0f - (1.0f - %(fade_to)sf) * (float)pl_fade / (float)pl_fade_n()));
        if (pl_fade >= pl_fade_n())
        {
            pl_remove();
        }
        return;
    }
    if (pl_owner_gone() || pl_shared(4) > 8.5f)
    {
        pl_vanish();                                         // v28.2: he is hit or KO'd (v28: KO'd: removed at once)
        return;
    }
    if (pl_shared(1) > 1.5f && pl_mot %% 2 == 0)
    {
        pl_mot += 1;                                         // held: the hold motion from the same frame
        pl_len = pl_hold_len();
        MotionModule(0x1, pl_mot, MotionModuleF(0x1), 1.0f);
    }
    pl_place();
    pl_gust();
    if (pl_fade_out())
    {
        return;
    }
    pl_t += 1;
    if (pl_t >= pl_len)
    {
        pl_remove();
    }
}
'''


def platinum_c():
    import cementoss_articles_msc as CA
    head = CA.framework(1).replace('cem_frame', 'pl_frame')
    return ('// Giga Mac: Giga Mac Platinum, his down special\'s stand (weapon kind 0x%X, a copy of Mario\'s fireball: '
            'tools/extra_kinds.json). Generated by tools/gigamac_down_special.py: edit it there.\n' % WEAPON_KIND
            + head + PLATINUM_C % dict(z='%.1ff' % STAND_Z, tap_len=TAP_LEN, hold_len=HOLD_LEN,
                                                    fade_after=FADE_AFTER, fade_frames=FADE_FRAMES,
                                                    fxr='%.3ff' % flash_x(1.0)[0], fzr='%.3ff' % flash_x(1.0)[1],
                                                    fxl='%.3ff' % flash_x(-1.0)[0], fzl='%.3ff' % flash_x(-1.0)[1],
                                                    scale='%gf' % STAND_SCALE, grow='%g' % STAND_GROW,
                                                    shrink='%g' % STAND_SHRINK, lift='%.2ff' % LIFT, **wind_c()))


def compile_msc(src, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x', os.path.join(HERE, 'mscinfo.xml'),
                    src, '-o', out], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--acmd', required=True)
    ap.add_argument('--pac', required=True)
    ap.add_argument('--model', required=True)
    ap.add_argument('--fireball', required=True)
    ap.add_argument('--hands', required=True, help='(v25) his motion/body folder\'s lhand.pac / rhand.pac (v3\'s): the '
                    'stand\'s finger bones')
    ap.add_argument('--out', required=True)
    ap.add_argument('--msc', action='store_true')
    ap.add_argument('--game-base', help='the body game.bin to start from instead of ACMD_IN/game.bin (v24: the '
                    'user\'s hand-edited one, tools/gigamac_acmd_base.py)')
    a = ap.parse_args()
    o = a.out
    build_body_acmd(a.acmd, os.path.join(o, 'script', 'animcmd', 'body'), a.game_base)
    pac = omo.pac_read(a.pac)
    os.makedirs(os.path.join(o, 'motion', 'body'), exist_ok=True)
    omo.pac_write(os.path.join(o, 'motion', 'body', 'main.pac'), body_pac(pac))
    os.makedirs(os.path.join(o, 'motion', ART), exist_ok=True)
    sm = stand_motions(pac, a.model, hand_motions(a.hands))
    omo.pac_write(os.path.join(o, 'motion', ART, 'main.pac'), sm)
    import article_skin
    stand_model(a.model, a.fireball, os.path.join(o, 'model', ART, 'c00'), article_skin.posed_bones(sm))
    build_stand_acmd(os.path.join(o, 'script', 'animcmd', 'weapon', ART))
    os.makedirs(os.path.dirname(SRC_C), exist_ok=True)
    open(SRC_C, 'w').write(platinum_c())
    if a.msc:
        compile_msc(SRC_C, os.path.join(o, 'script', 'msc', ART, ART + '.mscsb'))
    for root, _d, fs in os.walk(o):
        for f in sorted(fs):
            p = os.path.join(root, f)
            print('%8d %s' % (os.path.getsize(p), os.path.relpath(p, o)))


if __name__ == '__main__':
    main()
