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
    motion/platinum/main.pac   its 4 motions (TapR / HoldR / TapL / HoldL, v24: an upright float blended from his own
                               motions, float_motion; L = R)
    script/animcmd/weapon/platinum/  its scripts (motion.mtable; game: the hit; effect: empty since v26, its summon
                               flash and wind (gusts pulling in toward it, white / light / mid gray, WIND_COLOURS,
                               spanning the hitbox: gust_pieces) are made by its MSC, pl_gust)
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
TAP_HIT, HOLD_HIT = 26, 58
TAP_PULL, HOLD_PULL = 8, 10                     # the MSC's pull frames (gm_pl_tap_n / gm_pl_hold_n)
HOLD_LINGER = 90
TAP_LEN = TAP_HIT + 30
HOLD_LEN = HOLD_HIT + HOLD_PULL + HOLD_LINGER - 2
# v24 (the user's picture 86: Star Platinum floating upright beside Jotaro, legs hanging, facing his way): an upright
# float built from his own motions, bone by bone: the upper body (HipN, WaistN and up) blends from UP_IDLE (upright,
# fists up) to UP_BREATH (chest out, arms spread: the inhale) by the breath weight; the legs hang as in LEGS (the
# aerial fall: knees bent, toes down), kept in model space whatever the hip does; the whole body turned so its chest
# faces FRONT degrees off its facing toward the camera (his Wait: 33), the same way he faces (v23's YAW turn gone: the
# R and L motions are the same, the MSC turns the model by its facing); the head tilted back HEAD_BACK at the full
# breath; a bob of BOB (model units, x the article's scale) every BOB_PERIOD frames (from frame 0 in both motions)
UP_IDLE = ('FitLittlemacBodyMainJ01AppealLwR.omo', 64.0)
UP_BREATH = ('FitLittlemacBodyMainD04FinalEnd.omo', 30.0)
LEGS = ('FitLittlemacBodyMainA04FallAerial.omo', 8.0)
LEG_ROOTS = ('LLegJ', 'RLegJ')                  # HipN's leg children (their subtrees: LEGS' own local poses)
LEG_BONES = ('LKneeJ', 'LFootJ', 'LToeN', 'RKneeJ', 'RFootJ', 'RToeN')
FRONT = -30.0
# the spine's lean (HipN to NeckN) off vertical, forward +: upright, a little back
LEAN_IDLE, LEAN_BREATH = -6.0, -14.0
HEAD_BACK = 16.0
BOB, BOB_PERIOD = 0.35, 32
# the breath weight (0 idle, 1 the inhale) keys (frame, weight), smoothstep between: v25: both build up from frame 9
# (after the decision) to the hit (the tap's in 16 frames, the hold's in 48), hold the inhale through the pull and let
# go; the hold then idles to its end, breathing IDLE_BREATH slowly (v24: the tap in by 13, the hold by 30)
BREATH = 0.8                    # the inhale's weight at its height (UP_BREATH in full leans back too far)
IDLE_BREATH = 0.2
TAP_BREATH = [(0, 0.0), (9, 0.0), (TAP_HIT - 1, BREATH), (TAP_HIT + TAP_PULL - 2, BREATH),
              (TAP_HIT + TAP_PULL + 10, 0.0), (TAP_LEN - 1, 0.0)]
_HB = HOLD_HIT + HOLD_PULL + 12
HOLD_BREATH = [(0, 0.0), (9, 0.0), (HOLD_HIT - 1, BREATH), (HOLD_HIT + HOLD_PULL - 2, BREATH), (_HB, 0.0),
               (_HB + 18, IDLE_BREATH), (_HB + 36, 0.0), (_HB + 54, IDLE_BREATH), (HOLD_LEN - 1, 0.0)]
# the article (the MSC, platinum.c: PostureModule 0x2713 / 3): its scale (his model scale 1.09 x STAND_GROW: the user's
# "bigger"), lifted LIFT over his floor (its lowest boot, -2.4 to -3.2 model units under its origin as it bobs and
# breathes, x STAND_SCALE: 4.6 - 5.7 over his floor, at his knees: 3.9 - 5.3 in his Wait), its depth
STAND_GROW = 1.25
MODEL_SCALE = 1.09
STAND_SCALE = round(MODEL_SCALE * STAND_GROW, 3)
LIFT = 9.0
STAND_Z = -6.0                  # its depth (the MSC: behind him, PostureModule(3) z)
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
HB_Y, HB_Z0, HB_Z1, HB_R = 24.0, -12.0, 64.0, 26.0
HB_Z1_TAP = 96.0                # v25: the tap's reach 1.5 x (the user's "make the tap down special range further")
HB_DMG, HB_BKB, HB_KB = 2.0, 10, 10
HB_STUN = 21
HB_STUN_ADD = HB_STUN - int(HB_KB * 0.4)
HB_FRAMES = 2


def local(v, up=0.0):
    """a world length / offset over his floor -> the stand's bone 0 frame (LIFT up, x STAND_SCALE)"""
    return round((v - up) / STAND_SCALE, 3)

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

# v25: the stand's wind (the user: "change the effect on Giga Mac Platinum to a gust of wind pulling towards him
# inwards"; v24's thin streaks, common 0x100008D PtcCommonAttackLine, gone): gusts of the common PtcCommonMagicpotWind
# (WIND, v23's mesh gust: its three emitters' rings travel along the effect's +Z, about WIND_TRAVEL x its size in the
# 24 frames they live (7 frames of births, life 22: fx_render), growing as they go; README "The gust: not rotated"),
# each set out ahead of or behind the stand and aimed at its chest (WIND_AIM over his floor, at the stand; YRot 180 for
# one ahead, 0 behind, XRot the pitch). In WIND_COLOURS (white, light gray, mid gray; 0-255) by gust.
# v26 (the user: "Held down special's pull effect sometimes doesn't happen and seems smaller than the pull hitbox"):
# - made by the stand's MSC (platinum.c pl_gust, EffectModule 0x272C: Graphic_Effect's request with its colour), by
#   its own frame count, no longer by its effect scripts (now empty): v25's hold gusts were in HoldR's effect script,
#   a motion the stand only switches to mid-move (TapR -> HoldR on the decision frame, MotionModule from the same
#   frame); the game binds a new motion's effect script in the motion module's late update and syncs it to the frame
#   with the change's flags (docs/native-notes.md "First test: still Kirby's effects"), and whether that runs, skips or
#   re-runs the earlier events on an article is unconfirmed: the gusts no longer depend on it, nor on which frame the
#   switch lands;
# - they span the hitbox: each side's reach (ahead: the hit's Z1 + its radius, 122 tapped / 90 held; behind: its radius
#   - Z0, 38) cut into pieces of at most GUST_SEG, each set out at its far end and sized to blow in over its own piece
#   (its rings travel WIND_TRAVEL x the size: the size the piece's length / WIND_TRAVEL; fx_render: 1.0 grows from
#   +-10 to +-24 across as it goes), the heights alternating GUST_Y by round (the capsule 24 +- 26);
# - from frame GUST_FROM (after the decision) through the pull's last frame (tap 33, hold 67; v25's last hold gust was
#   on 57, before the pull), one piece every GUST_GAP frames in turn (far ahead, behind, then nearer ahead): every
#   piece renewed before its last one is gone, about 10 out at once (the shared pool of 100)
WIND_AIM = (0.0, 28.0)
WIND_COLOURS = [(255, 255, 255), (200, 200, 206), (140, 140, 148)]
WIND_TRAVEL = 30.0
GUST_FROM, GUST_GAP, GUST_SEG = 9, 3, 40.0
GUST_Y = (16.0, 32.0)


def gust_to(hold):
    """the last frame a gust starts: the pull's last (tap 33, hold 67)"""
    return HOLD_HIT + HOLD_PULL - 1 if hold else TAP_HIT + TAP_PULL - 1


def gust_reach(hold):
    """(ahead, behind): how far the hitbox reaches either side of the stand (world, its capsule's ends + radius)"""
    return (HB_Z1 if hold else HB_Z1_TAP) + HB_R, HB_R - HB_Z0


def gust_pieces(hold):
    """[(side, far, near)]: each side's reach in pieces of at most GUST_SEG (world |Z|), in emission order: far ahead,
    behind, then ahead nearer and nearer"""
    ahead, behind = gust_reach(hold)
    out = []
    for side, d in ((1, ahead), (-1, behind)):
        n = int(math.ceil(d / GUST_SEG - 1e-9))
        out.append([(side, d - i * d / n, d - (i + 1) * d / n) for i in range(n)])
    front, back = out
    return front[:1] + back + front[1:]


def gust_piece(hold, i, c):
    """piece i at height GUST_Y[c] -> ((z, y) start over his floor at the stand, XRot, YRot, world size, (z, y) end):
    aimed at the chest, travelling until its |Z| is the piece's near end"""
    side, far, near_ = gust_pieces(hold)[i]
    z0, y = side * far, GUST_Y[c]
    dz, dy = WIND_AIM[0] - z0, WIND_AIM[1] - y
    n = math.hypot(dz, dy)
    L = (far - near_) * n / abs(dz)
    xrot = math.degrees(math.atan2(-dy, abs(dz)))
    end = (z0 + dz * L / n, y + dy * L / n)
    return (z0, y), xrot, 0.0 if dz > 0 else 180.0, L / WIND_TRAVEL, end


def gust_schedule(hold):
    """[(stand frame, piece, height index, colour index)]: what pl_gust starts, frame by frame"""
    n = len(gust_pieces(hold))
    out = []
    for f in range(GUST_FROM, gust_to(hold) + 1, GUST_GAP):
        k = (f - GUST_FROM) // GUST_GAP
        out.append((f, k % n, (k // n) % 2, k % 3))
    return out


def gust_calls(hold):
    """[(stand frame, (z, y), XRot, YRot, world size, colour)] for every gust of the tap (hold False) or the hold"""
    out = []
    for f, i, c, col in gust_schedule(hold):
        st, xr, yr, size, _e = gust_piece(hold, i, c)
        out.append((f, st, xr, yr, round(size, 3), WIND_COLOURS[col]))
    return out


def gust_c():
    """platinum.c's pl_gust_put (each piece's request, by mode / piece / height) and its numbers"""
    lines = ['void pl_gust_put(int hold, int i, int c, int col)', '{']
    for hold in (0, 1):
        for i in range(len(gust_pieces(hold))):
            for c in range(len(GUST_Y)):
                (z, y), xr, yr, size, _e = gust_piece(hold, i, c)
                lines += ['    if (hold == %d && i == %d && c == %d)' % (hold, i, c), '    {',
                          '        EffectModule(0x272c, 0x%x, 0, 0.0f, %.3ff, %.3ff, %.2ff, %.1ff, 0.0f, %.3ff, 0.0f, 0.0f, '
                          '0.0f, 0.0f, 0.0f, 0.0f, 0x1,' % (WIND, local(y, LIFT), local(z), xr, yr, local(size)),
                          '                     pl_gust_col(col, 0), pl_gust_col(col, 1), pl_gust_col(col, 2));',
                          '        return;', '    }']
    lines.append('}')
    cols = ['float pl_gust_col(int k, int ch)', '{']
    for k, rgb in enumerate(WIND_COLOURS):
        for ch, v in enumerate(rgb):
            cols.append('    if (k == %d && ch == %d) return %.1ff;' % (k, ch, v))
    cols += ['    return 255.0f;', '}']
    return dict(gust_put='\n'.join(lines), gust_col='\n'.join(cols), gust_from=GUST_FROM, gust_gap=GUST_GAP,
                tap_to=gust_to(False), hold_to=gust_to(True), tap_n=len(gust_pieces(False)),
                hold_n=len(gust_pieces(True)), flash='0x%x' % FLASH, flash_y='%.3ff' % local(WIND_AIM[1], LIFT),
                flash_size='%.3ff' % local(2.0), flash_rgb='%.1ff, %.1ff, %.1ff' % FX_PURPLE)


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


def float_motion(pac, bones, n, breath, hands=None):
    """the stand's upright float (above), n frames, breath weight keys. v25: hands ({main name: [hand omo bytes]},
    hand_motions) adds the finger bones, blended as the upper body is (UP_IDLE's hands to UP_BREATH's); the tracks in
    the model's bone order"""
    d = dict(pac)
    srcs = {k: (omo.Omo(d[name]), fr) for k, (name, fr) in (('idle', UP_IDLE), ('breath', UP_BREATH), ('legs', LEGS))}
    h = {name: hh for name, _p, hh in bones}
    turn = {k: _qyaw(FRONT - front_angle(o, bones, fr)) for k, (o, fr) in srcs.items()}
    for k, lean in (('idle', LEAN_IDLE), ('breath', LEAN_BREATH)):
        turn[k] = _qmul(pitch_to(srcs[k][0], bones, srcs[k][1], turn[k], lean), turn[k])

    def pose(k):
        o, fr = srcs[k]
        return {nd[1]: _sample(o, nd[1], fr) for nd in o.nodes}
    P = {k: pose(k) for k in srcs}
    hip = h['HipN']
    hipq = {k: _qmul(turn[k], P[k][hip][1]) for k in srcs}      # HipN's turned rotation (its parents: no rotation)
    out = omo.Omo(d[UP_IDLE[0]])
    out.frames = n
    ws = smooth_keys(breath, n)
    legs = {h[b] for b in LEG_BONES}
    roots = {h[b] for b in LEG_ROOTS}
    tracks = {}
    for nd in srcs['idle'][0].nodes:
        hh = nd[1]
        pos, rot = [], []
        for f in range(n):
            w = ws[f]
            pi, qi, _s = P['idle'][hh]
            pb, qb, _s = P['breath'][hh]
            p = np.array(pi) * (1 - w) + np.array(pb) * w
            if hh == hip:
                q = _qslerp(hipq['idle'], hipq['breath'], w)
            elif hh in legs:
                q = _q(P['legs'][hh][1])
            elif hh in roots:
                # the leg hangs as in LEGS in model space: its local rotation under this frame's hip
                q = _qmul(_qmul(_qinv(_qslerp(hipq['idle'], hipq['breath'], w)), hipq['legs']), P['legs'][hh][1])
            else:
                q = _qslerp(_q(qi), _q(qb), w)
            if hh == h['TransN']:
                p = np.zeros(3)
            if hh == h['RotN']:
                p = p + np.array([0.0, BOB * math.sin(2 * math.pi * f / BOB_PERIOD), 0.0])
            pos.append(tuple(p))
            rot.append(tuple(q if q[3] >= 0 else -q))
        tracks[hh] = (pos, rot)
    for hh, (pos, rot) in tracks.items():
        tr = omo.tracks(srcs['idle'][0], hh)
        omo.set_node(out, hh, pos if 'pos' in tr else None, rot if 'rot' in tr else None, None)
    # the head back: about the shoulder line (its world left-to-right), in HeadN's own frame
    o1 = omo.Omo(out.encode())
    head = h['HeadN']
    rot = []
    for f in range(n):
        w = omo.world(o1, bones, f)
        lat = np.array(w['RShoulderJ'])[:3, 3] - np.array(w['LShoulderJ'])[:3, 3]
        hw = np.array(w['HeadN'])[:3, :3]
        axis = np.linalg.inv(hw / np.cbrt(np.linalg.det(hw))) @ lat
        q = _qmul(_q(o1.sample(head, f)[1]), _qaxis(axis, -HEAD_BACK * ws[f]))
        rot.append(tuple(q if q[3] >= 0 else -q))
    omo.set_node(o1, head, [o1.sample(head, f)[0] for f in range(n)], rot, None)
    if hands is not None:
        # v25: the fingers: an article only plays its main.pac (no hand packs), so a bone left out of it stays at the
        # origin and its vertices stretch to the stage's centre (tools/article_skin.py); keyed here like the rest
        hi, hb = [[omo.Omo(x) for x in hands[nm]] for nm in (UP_IDLE[0], UP_BREATH[0])]
        fi, fb = UP_IDLE[1], UP_BREATH[1]
        for oi, ob in zip(hi, hb):
            for nd in oi.nodes:
                hh = nd[1]
                if o1.node(hh) is not None:
                    continue
                pi, qi, _s = oi.sample(hh, int(fi))
                pb, qb, _s = ob.sample(hh, int(fb))
                pos, rot = [], []
                for f in range(n):
                    w = ws[f]
                    pos.append(tuple(np.array(pi) * (1 - w) + np.array(pb) * w))
                    q = _qslerp(_q(qi), _q(qb), w)
                    rot.append(tuple(q if q[3] >= 0 else -q))
                tr = omo.tracks(oi, hh)
                omo.set_node(o1, hh, pos if 'pos' in tr else None, rot if 'rot' in tr else None, None)
        order = {hh: i for i, (_nm, _p, hh) in enumerate(bones)}
        o1.nodes.sort(key=lambda nd: order.get(nd[1], len(order)))
    return o1.encode()


def stand_motions(pac, model, hands=None):
    bones = omo.vbn_read(os.path.join(model, 'model.vbn'))
    tap = float_motion(pac, bones, TAP_LEN, TAP_BREATH, hands)
    hold = float_motion(pac, bones, HOLD_LEN, HOLD_BREATH, hands)
    return [(anim_name(m) + '.omo', tap if m.startswith('Tap') else hold) for m in MOTIONS]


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
            'Hitbox_Hold(ID=0, Mode=2)', 'WAIT(Frames=%d)' % HB_FRAMES, 'Remove_All_Hitboxes()']
    effect = []          # v26: its effects (the summon flash, the wind) are its MSC's (platinum.c pl_gust)
    sound = ['FRAME(Frames=%d)' % (hit - 3), 'Sound_Effect(SFX=0x82B001D)']
    return {'game': game, 'effect': effect, 'sound': sound, 'expression': []}


def body_scripts():
    """{(kind, slot): lines}: the summon (0x285), the slam (0x28D), its landing (0x289); 0x291 unused"""
    land_fx = [ge(LANDING_SMOKE, 0, 0, 0, 0, 2.2, 0), ge(SHOCKWAVE, 0, 0, 1, 0, 1.6, 0), color(FX_PURPLE),
               ge(QUAKE_FX, 0, 0, 0, 0, 1.6, 0)]
    return {
        ('game', SPECIAL_LW): [], ('game', SPECIAL_LW_HIT): [], ('game', SPECIAL_AIR_LW): [],
        ('game', SPECIAL_AIR_LW_HIT): [],
        ('effect', SPECIAL_LW): [ge(FLASH, 0, 0, 14, 14, 1.6), color(FX_PURPLE),
                                 'Color_Overlay(Red=200, Green=110, Blue=235, Alpha=90)', 'WAIT(Frames=4)',
                                 'Terminate_Overlays()'],
        ('effect', SPECIAL_AIR_LW): ['FRAME(Frames=17)', ge(WIND, 0, 0, 8, 0, 1.4), color(FX_PURPLE)],
        ('effect', SPECIAL_LW_HIT): land_fx,
        ('effect', SPECIAL_AIR_LW_HIT): [],
        ('sound', SPECIAL_LW): ['Sound_Effect(SFX=0x82B001B)'],
        ('sound', SPECIAL_AIR_LW): ['FRAME(Frames=17)', 'Sound_Effect(SFX=0x82B0029)', 'Sound_Effect(SFX=0x82B0010)'],
        ('sound', SPECIAL_LW_HIT): ['Sound_Effect(SFX=0x120)', 'Sound_Effect(SFX=0x82B003B)'],
        ('sound', SPECIAL_AIR_LW_HIT): [],
        ('expression', SPECIAL_LW): [], ('expression', SPECIAL_AIR_LW): [],
        ('expression', SPECIAL_LW_HIT): ['Rumble(Kind=0x13, StartFrame=0)', 'QUAKE(Kind=4)',
                                         'FRAME(Frames=%d)' % (LAND_LEN - 6), 'Slope_Full(SlopeStatus=6, Frames=6)'],
        ('expression', SPECIAL_AIR_LW_HIT): [],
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

int pl_wait_max() { return 120; }    // v24: a stand that can't find him stays 2 s, still and seen (v23: 10, hidden)
float pl_code() { return 73.0f; }    // v24: his spawn code (his VAR_24; v23: 1.0 with a KIND test)
float pl_check() { return 7349.0f; } // v24: and its check (his VAR_29): another object's VAR_24 can't match both
float pl_z() { return %(z)s; }
int pl_tap_len() { return %(tap_len)d; }
int pl_hold_len() { return %(hold_len)d; }
float pl_scale() { return %(scale)s; }   // v24: his model scale x %(grow)s (PostureModule 0x2713)
float pl_lift() { return %(lift)s; }     // v24: over his floor (its boots at his knees)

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
    if (pl_on)
    {
        WorkModule(0, 0.0f, 0x0f000340 + 8 * pl_slot + 4);  // v25: his VAR_28 0: gone (his grabs / shield back: gm_hold_blocked)
    }
    AttackModule(0x2719);
    BattleObject(0x9);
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
// summon flash on frame 1 (its bone 0 placed by then), the wind's gusts from frame %(gust_from)d through the pull's last
// (tap %(tap_to)d, hold %(hold_to)d), one every %(gust_gap)d frames in turn over the pieces of the hitbox's reach (tap %(tap_n)d, hold %(hold_n)d),
// the heights alternating by round (tools/gigamac_down_special.py gust_pieces / gust_piece; v25: its effect scripts')
%(gust_col)s

%(gust_put)s

int pl_gust_to(int hold)
{
    if (hold)
    {
        return %(hold_to)d;
    }
    return %(tap_to)d;
}

int pl_gust_n(int hold)
{
    if (hold)
    {
        return %(hold_n)d;
    }
    return %(tap_n)d;
}

void pl_gust()
{
    int hold;
    int k;
    int n;
    hold = pl_mot %% 2;
    if (pl_t == 1)
    {
        EffectModule(0x272c, %(flash)s, 0, 0.0f, %(flash_y)s, 0.0f, 0.0f, 0.0f, 0.0f, %(flash_size)s, 0.0f, 0.0f, 0.0f,
                     0.0f, 0.0f, 0.0f, 0x1, %(flash_rgb)s);
    }
    if (pl_t < %(gust_from)d || pl_t > pl_gust_to(hold))
    {
        return;
    }
    k = pl_t - %(gust_from)d;
    if (k %% %(gust_gap)d != 0)
    {
        return;
    }
    k = k / %(gust_gap)d;
    n = pl_gust_n(hold);
    pl_gust_put(hold, k %% n, (k / n) %% 2, k %% 3);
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
        WorkModule(0, 3.0f, 0x0f000340 + 8 * pl_slot + 4);  // v24: tell him (his VAR_28): found, motion set
    }
    if (pl_owner_gone())
    {
        pl_remove();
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
                                                    scale='%gf' % STAND_SCALE, grow='%g' % STAND_GROW,
                                                    lift='%.1ff' % LIFT, **gust_c()))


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
