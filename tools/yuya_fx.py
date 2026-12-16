#!/usr/bin/env python3
"""Yuya Fungami's effects (fighters/yuya/README.md "Effects (first build)"): ASBR's common Stand effects in his effect
bank, and his effect scripts cleaned of Rosalina's / Luma's effects and given Smash 4's common attack effects.

  python3 -I tools/yuya_fx.py bank IN_EFFECT_DIR ECMN_XFBIN OUT_EFFECT_DIR [FOOT_XFBIN]
  python3 -I tools/yuya_fx.py scripts --base BASE_ANIMCMD --out OUT_ANIMCMD --rpx RPX --model P2_MODEL \
      --motion MOTION_DIR --skeleton body_skeleton.json --tico-skeleton tico_skeleton.json

bank: IN_EFFECT_DIR is phase 1's fighter/yuya/effect/yuya (Rosalina's bank copied: yuya.010d0000.ptcl / .efc, 42
entries 0x34A0000 - 0x34A0029); ECMN_XFBIN is ASBR's launch_eff/ecmn.xfbin (read only, never executed: run -I).
OUT_EFFECT_DIR gets the new .ptcl / .efc and model/EffYuyaStandAura/. Appended (nothing renumbered):
  0x34A002A PtcYuyaStandOn    ecmn_stand_start00: ring, glow, shock, flame, black lines (the distortion left out)
  0x34A002B PtcYuyaStandOff   ecmn_stand_end00: the same pieces, the ring shrinking
  0x34A002C PtcYuyaStandRush  ecmn_stand_rush00: streaks, shock, wave ring, ring
  0x34A002D EffYuyaStandAura  ecmn_stand_aura00's two shells (effect model, model-only entry): the gold aura
With FOOT_XFBIN (ASBR's data/spc/4fgm01eff1.xfbin, Highway Star's effect file) also his Stand-off footprints
(README "Stand-off specials"), two effect models (model-only, one-shot):
  0x34A002E EffYuyaFootmark   4hws01_eff_footmark00: his three bare footprints, skin t_4hws01_eff_footmark00_d
  0x34A002F EffYuyaFootSole   4hws01_eff_l_sole00 / r_sole00: a left and a right footprint, 4hws01_eff_sole00
and Rosalina's 42 entries pointed at PtcYuyaNone (one emitter that draws nothing): whatever still asks for one of
them (Luma's native code: his twinkles, his attack glow; a script missed) gets nothing. No emitter brings a shader:
every new emitter is a copy of one already in the bank (TicoImpactLight/flare1, TicoDead2/DeadLine1), with ASBR's
textures (baked into the template's BC4 shape) and ASBR's colour keys.

scripts: BASE_ANIMCMD is the build's script/animcmd (yuya_specials_acmd.py's output); OUT_ANIMCMD gets every file,
body/effect.bin and weapon/tico/effect.bin changed:
  - every bank-0x34A effect id under 0x34A002A dropped (and the LAST_EFFECT_* / Terminate right after it);
  - Highway Star's: every effect command dropped (Luma's, timed and placed for Luma), then his own made;
  - the Stand Rush flash placeholder (0x1000010 on joint 12) -> 0x34A002C;
  - each attack script (a slot whose game script has hitboxes, no loop) without Smash's attack effects gets, per hit
    window, AttackLine (0x100008D) the frame before, along the hit's path, and AttackImpact (0x100008F) at the hit,
    from the hit's centre by forward kinematics of the slot's own animation (the hitbox's bone and offset);
  - Highway Star's footprint carriers (yuya_specials_acmd.py FOOT_N / FOOT_S: hidden, no body to draw a line from)
    get the footprints instead (foot_effects): EffYuyaFootmark at each footprint hit's centre (a capsule's two ends)
    when it comes on (not again within FOOT_REDRAW frames at the same place), along the move's aim, and the
    AttackImpact at the window's strongest; the side special's hits EffYuyaFootSole on the ground, the footmark where
    the hit starts high (the prints come down from there) and the impact. Every print lies flat, the ground plane
    turned FOOT_TILT toward the camera: the turn needs his facing, so its YRot / ZRot are his VAR_0 - VAR_2
    (acmd_vars: a variable in a number field), which tico.c yy_fp_turn writes.
"""
import argparse
import math
import os
import shutil
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import acmd  # noqa: E402

BANK = 0x34A
OLD_ENTRIES = 0x2A                       # Rosalina's 42 entries (0x34A0000 - 0x34A0029)
ID_ON, ID_OFF, ID_RUSH, ID_AURA = 0x34A002A, 0x34A002B, 0x34A002C, 0x34A002D
LINE, ARC, IMPACT, ARC_B, LINE_B = 0x100008D, 0x100008E, 0x100008F, 0x1000090, 0x1000092
ATTACK_FX = (LINE, ARC, IMPACT, ARC_B, LINE_B)
RUSH_FLASH, RUSH_BONE = 0x1000010, 0xC   # yuya_specials_acmd.py's placeholder
RUSH_SCRIPTS = ('standonspecials', 'standonspecialairs', 'standonspeciallw', 'standonspecialairlw')
EFFECT_CMDS = ('Graphic_Effect', 'Graphic_Effect2', 'Graphic_Effect3', 'Graphic_Effect4', 'Graphic_Effect5',
               'Graphic_Effect6', 'Graphic_Effect7', 'External_Graphic', 'External_Graphic_Effect2',
               'Terminate_Graphic_Effect', 'EFFECT_FOLLOW_FLIP', 'DOWN_EFFECT', 'Sword_Glow', 'AFTER_IMAGE4_ON',
               'AFTER_IMAGE_OFF')
TEMPLATE_GLOW = ('PtcRosettaTicoImpactLight', 'flare1')    # camera billboard, BC4 128, additive, combiner 2
TEMPLATE_LINE = ('PtcRosettaTicoDead2', 'DeadLine1')       # directional (type 3) BC4 32x128, combiner 2
FOREVER = 0x7FFFFFFF

# ---------------------------------------------------------------- the flashes (ASBR's particle records)
# Each piece: ASBR's record (ecmn.xfbin nuccChunkParticle, 0xD0 records from +0x2C: life u16 at +0x28 in 30 fps
# frames -> x 2 game frames; count +0x1C (min) / +0x20 (max); three scale keys (x, y, z) at +0x58 / +0x70 / +0x7C, the
# middle one's time at +0x6C (0.5); three RGBA colour keys at +0x8C / +0x9C / +0xAC, docs/asbr-stand-effects.md) and its
# billboard's UV track (nuccChunkBillboard: 14 tracks of N samples, UV offset and scale the 2nd / 3rd; a sample every
# 2 ASBR frames: ring20f's 11 samples are its 20 frames, ring10f's 6 its 10). Drawn here:
# - size: every billboard's header holds 50 (0x32: a half size in cm, the quad 1 m; ASBR's distortion disc mesh is
#   +-51.5 cm) -> BILL = 10 units x standAuraScale 0.8 (4hws01_constParam) at the call's size (his scale), x the keys.
#   That 50 is the same in all 125 billboards of ecmn, so its meaning is inferred, not proven (approximated);
# - the UV scroll (ring: V offset 0 -> -0.45 over the start ring's life, the end ring -0.75 -> -0.267; shock: V offset
#   0 -> 0.53, V scale 1 -> 3.6): eft emitters here have no texture animation, so a scrolled piece is SLICES emitters,
#   one after another (emit_start), each with the texture baked at its slice's middle UV and the keys of its part of
#   the life (the band thins / moves in steps of a third of the life: approximated);
# - the keys' times: scale's middle key at its +0x6C (0.5); colour's at 50 % (not found in the record: approximated).
# Left out: the distortion (record 5, ecmn_ptcl_hitsimble07: a refraction disc; the bank has no refraction shader).
RING, GLOW, SHOCK, FLAME, LINES, STREAK, WAVE = 'ring', 'glow', 'shock', 'flame', 'lines', 'streak', 'wave'
STAND_AURA = 0.8         # 4hws01_constParam standAuraScale (Highway Star's: the common Stand effects' size)
BILL = 10.0 * STAND_AURA  # a billboard's base (units): ASBR's 1 m quad at 0.1
SLICES = 3
# a billboard's UV track: (V offset, V scale) at its samples, a sample every 2 ASBR frames (4 game frames)
UV_RING20 = [(-0.075 * i, 1.0) for i in range(11)]                                 # ecmn_bd_hitsimblering20f_00
UV_RING10 = [(-0.75 + 0.0966 * i, 1.0) for i in range(6)]                          # ecmn_bd_hitsimblering10f_00
UV_SHOCK = [(0.0, 1.0), (0.133, 2.17), (0.267, 2.92), (0.4, 3.36), (0.533, 3.58), (0.667, 3.75), (0.8, 4.0)]  # shock00
STAND_ON = [
    dict(kind=RING, life=24, base=BILL, scale=(2.0, 2.2, 2.4), uv=UV_RING20,
         colour=((1, 1, 1), (0.918, 0.875, 0.705), (0.749, 0.728, 0.162)), alpha=(1.0, 1.0, 1.0)),
    dict(kind=GLOW, life=12, base=BILL, scale=(6.0, 8.0, 10.0),
         colour=((1, 1, 1), (0.851, 0.911, 1.0), (0.839, 0.902, 1.0)), alpha=(1.0, 0.518, 0.0)),
    dict(kind=SHOCK, life=16, base=BILL, scale=(2.0, 2.4, 2.8), uv=UV_SHOCK,
         colour=((0.792,) * 3, (0.8,) * 3, (0.8,) * 3), alpha=(1.0, 1.0, 1.0)),
    dict(kind=FLAME, life=10, base=BILL, scale=(0.5, 1.0, 1.5), count=4,
         colour=((0.988, 0.702, 0.09),) * 3, alpha=(0.432, 0.423, 0.0)),
    dict(kind=LINES, life=8, base=(BILL, BILL), scale=((0.2, 1.0), (0.25, 1.5), (0.3, 2.0)), count=50,
         colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 1.0)),
]
STAND_OFF = [
    dict(kind=RING, life=20, base=BILL, scale=(2.5, 1.5, 0.5), uv=UV_RING10,
         colour=((1, 1, 1), (0.918,) * 3, (1, 1, 1)), alpha=(1.0, 1.0, 1.0)),
    dict(kind=GLOW, life=16, base=BILL, scale=(10.0, 8.0, 1.0),
         colour=((1.0, 0.949, 0.369), (0.949, 1.0, 0.404), (0.973, 1.0, 0.847)), alpha=(0.06, 0.261, 0.074)),
    dict(kind=SHOCK, life=16, base=BILL, scale=(0.8, 1.0, 1.2), uv=UV_SHOCK,
         colour=((0.792,) * 3, (0.8,) * 3, (0.8,) * 3), alpha=(1.0, 1.0, 1.0)),
    dict(kind=FLAME, life=10, base=BILL, scale=(1.0, 0.6, 0.2), count=5,
         colour=((0.988, 0.702, 0.09),) * 3, alpha=(0.494, 0.486, 0.0)),
    dict(kind=LINES, life=8, base=(BILL, BILL), scale=((0.2, 1.0), (0.25, 1.5), (0.3, 2.0)), count=50,
         colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 1.0)),
]
STAND_RUSH = [
    dict(kind=STREAK, life=20, base=(20.0, 30.0), scale=((0.1, 1.0), (0.1, 0.5), (0.1, 0.1)), count=8,
         colour=((0.961,) * 3, (1, 1, 1), (1, 1, 1)), alpha=(1.0, 1.0, 0.0)),
    dict(kind=SHOCK, life=20, base=10.0, scale=(1.5, 2.0, 2.5),
         colour=((1, 1, 1),) * 3, alpha=(1.0, 1.0, 0.0)),
    dict(kind=WAVE, life=20, base=10.0, scale=(2.0, 2.5, 3.0),
         colour=((1, 1, 1),) * 3, alpha=(0.821, 0.8, 0.0)),
    dict(kind=RING, life=20, base=11.0, scale=(2.0, 2.2, 2.4),
         colour=((1, 1, 1), (0.918,) * 3, (0.749,) * 3), alpha=(1.0, 1.0, 1.0)),
]
FADE_TAIL = 0.7          # alpha held at its last key to 70 % of the life, then to 0 (ASBR's pieces cut at their life
                         # end; an added fade, approximated)

# ---------------------------------------------------------------- the aura (ecmn_stand_loop_aura00)
# Placed as ASBR places it (docs/asbr-stand-effects.md): the rig's mesh bones skin00 / skin01 sit at z -80 under trall
# (the vertices are in the mesh bone's frame, as xfbin_to_fbx reads every CC2 mesh), the loop's trall at (0, 0, -50)
# scale 0.6, the whole group x standAuraScale (Highway Star's 4hws01_constParam: 0.8), on the Stand's t0 bone; t0 is
# Highway Star's RotN (tico_skeleton.json: RotN's source 4hws01t0, frame change C = quaternion (0.5, 0.5, 0.5, 0.5)),
# so a point p in t0's frame (cm, Z up) is 0.1 C^T p in RotN's (C^T: (x, y, z) -> (y, z, x), up = +Y). The effect
# follows RotN (tico.c yy_fx_aura, joint 0x7D1). The first build followed HipN (0x7D2: its +Y points down and back
# in his stances: the shell upside down) and left out the mesh bone's -80 (the shells 4.8 units high).
AURA_UNIT = 0.1          # ASBR cm -> Smash units (his model's scale, xfbin_skeleton)
AURA_LOOP_SCALE = 0.6    # ecmn_stand_loop_aura00's trall scale
AURA_LOOP_POS = (0.0, 0.0, -50.0)    # its trall position (cm, t0's frame)
AURA_MESH_BONE = (0.0, 0.0, -80.0)   # skin00 / skin01 under trall
STAND_AURA_SCALE = 0.8   # 4hws01_constParam standAuraScale (0cmn01's default 1)
AURA_T0 = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])   # C^T: t0's frame -> RotN's
AURA_FRAMES = 401        # 200 ASBR frames = 400 game frames, frame 400 = frame 0 (one period of every scroll)
# aura04's U, V offset over one period (ASBR's curves 0, 1) and its UV scale (the float block [2, 3]), per shell
AURA_SCROLL = {'ecmn_stand_aura00_skin00': (1.0, 6.0), 'ecmn_stand_aura00_skin01': (1.0, 7.0)}
AURA_UV_SCALE = {'ecmn_stand_aura00_skin00': (2.0, 0.5), 'ecmn_stand_aura00_skin01': (3.0, 0.5)}
AURA_MASK_SCALE = {'ecmn_stand_aura00_skin00': (2.0, 1.0), 'ecmn_stand_aura00_skin01': (3.0, 1.0)}   # [6, 7]
AURA_GAIN = (2.0, 0.5)   # NU_effColorGain rgb (glare / bloom stand-in, approximated), alpha: the loop's opacity 0.5
AURA_TEX = (0x154AFA00, 0x154AFA01)
AURA_FLAGS = 0xB0201100  # effect shader: UV transform props, vertex colour
AURA_EFC_FLAGS = 0x200   # as Luma's EffRosettaTicoFlyrollAura (a long model effect)

# ---------------------------------------------------------------- the footprints (4fgm01eff1.xfbin)
ID_FOOTMARK, ID_FOOTSOLE = 0x34A002E, 0x34A002F
FOOT_CLUMPS = ('4hws01_eff_footmark00', '4hws01_eff_l_sole00', '4hws01_eff_r_sole00')
FOOT_TEXTURES = ('t_4hws01_eff_footmark00_d_#0', '4hws01_eff_sole00_#0')
# the footmark meshes ask for t_4hws01leg01_d (his leg's skin, in his model file, not here); the file's own
# t_4hws01_eff_footmark00_d is the same foot's skin on the same UV layout (toes at the left): used
FOOT_SCALE = 0.15        # cm -> units: 0.1 x 1.5 (his feet drawn larger than life to read at Smash's camera; approx.)
FOOT_TEX = (0x154AFA02, 0x154AFA03)
FOOT_FLAGS = AURA_FLAGS  # the effect shader, vertex colour
FOOT_EFC_FLAGS = 0x100   # one-shot model effect: gone when its animation ends
# life (frames), pop (scale 0.6 -> 1 over these frames), fade (alpha 1 -> 0 from this frame to the end)
FOOTMARK_LIFE, FOOTMARK_POP, FOOTMARK_FADE = 30, 3, 18
FOOTSOLE_LIFE, FOOTSOLE_POP, FOOTSOLE_FADE = 40, 2, 24
FOOTSOLE_ALPHA = 0.9
# the meshes lie flat (Y up, toes +Z: footmark00's bones and sole00 after ASBR's Z up -> Y up), as on the ground. The
# effect commands turn them to the ground plane tilted FOOT_TILT degrees about the screen's X toward the camera (the
# user: flat on the ground, tilted 20 - 30 toward the camera, so the camera sees their soles): XRot 90, YRot
# -FOOT_TILT x lr, ZRot (90 + aim) x lr (R = Rz Ry Rx, flag 0 adds 90 x lr to Y: docs/native-notes.md "EffectModule
# requests"). No single (XRot, YRot, ZRot) gives that facing both ways (the left turn is the right one's mirror, a 180
# turn about the tilted normal, which isn't one about an axis in the XY plane), so the per-facing numbers are his
# VAR_0 / VAR_1 / VAR_2 (tico.c yy_fp_turn: -FOOT_TILT x lr, 90 x lr, (90 + FOOT_UP) x lr)
FOOT_TILT = 25.0         # degrees (tico.c / yuya.c yy_fp_tilt)
FOOT_UP = 46.0           # the up kicks' prints along their way (tico.c yy_fp_up_aim)
FOOT_VAR_RY, FOOT_VAR_RZ, FOOT_VAR_RZ_UP = 0x0F000300, 0x0F000301, 0x0F000302    # his VAR_0 / VAR_1 / VAR_2
SOLE_Y = 0.5  # the sole prints' height over the ground (flat: 0.08 thick, +-0.3 tilted, at size 1)
SOLE_STEP = (-2.0, 13.0)  # EffYuyaFootSole: the right print this much (units at FOOT_SCALE: side (-X: his right), ahead)


def var_word(ident):
    """a variable in a float number field (acmd_vars: its ID's bits; docs/acmd-extra-commands.md "Variables in effect,
    speed and other commands")"""
    return struct.unpack('>f', struct.pack('>I', ident))[0]


# ================================================================ textures
def intensity(img):
    """RGBA uint8 -> 0..1: luminance x alpha (what an additive piece adds)"""
    a = np.asarray(img, np.float64) / 255.0
    return a[..., :3].mean(-1) * a[..., 3]


def bilinear(arr, u, v):
    """arr [h, w] (or [h, w, c]) sampled at u, v in 0..1 (u wraps, v clamps)"""
    h, w = arr.shape[:2]
    x = (np.asarray(u) % 1.0) * w - 0.5
    y = np.clip(np.asarray(v), 0.0, 1.0) * h - 0.5
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    xa, xb = x0 % w, (x0 + 1) % w
    ya, yb = np.clip(y0, 0, h - 1), np.clip(y0 + 1, 0, h - 1)
    if arr.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    return (arr[ya, xa] * (1 - fx) * (1 - fy) + arr[ya, xb] * fx * (1 - fy) + arr[yb, xa] * (1 - fx) * fy
            + arr[yb, xb] * fx * fy)


def polar(strip, r_in, r_out, repeats=1, size=128, soft=0.0, vmap=(0.0, 1.0)):
    """a strip texture (intensity [h, w]: U around, V across) wrapped round a ring: V 0 (the strip's top) at r_out,
    1 at r_in (r in half-sizes); 0 outside; soft: faded to 0 over that much radius inside r_out (no hard rim);
    vmap (offset, scale): the strip sampled at V x scale + offset (a billboard's UV track; clamped)"""
    c = (size - 1) / 2.0
    y, x = np.mgrid[0:size, 0:size]
    r = np.hypot(x - c, y - c) / (size / 2.0)
    ang = (np.arctan2(y - c, x - c) / (2 * math.pi)) % 1.0
    v = (r_out - r) / (r_out - r_in) * vmap[1] + vmap[0]
    out = bilinear(strip, ang * repeats, v)
    if soft:
        out = out * np.clip((r_out - r) / soft, 0.0, 1.0)
    return np.where((r >= r_in) & (r <= r_out), out, 0.0)


def mirror_quarter(q):
    """a quarter texture (ASBR draws it mirrored) as the whole: its brightest corner in the middle"""
    h, w = q.shape
    corners = {(0, 0): q[0, 0], (0, 1): q[0, -1], (1, 0): q[-1, 0], (1, 1): q[-1, -1]}
    cy, cx = max(corners, key=corners.get)
    tl = q[::-1 if cy == 0 else 1, ::-1 if cx == 0 else 1]        # the bright corner at the bottom right
    top = np.concatenate([tl, tl[:, ::-1]], 1)
    return np.concatenate([top, top[::-1]], 0)


def as_bc4(val):
    """0..1 intensity -> RGBA uint8 with R = G = B (the BC4 slot keeps R)"""
    g = np.clip(np.round(np.asarray(val) * 255.0), 0, 255).astype(np.uint8)
    return np.stack([g, g, g, np.full_like(g, 255)], -1)


def resize(arr, h, w):
    from PIL import Image
    return np.asarray(Image.fromarray(np.asarray(arr * 255.0, np.float32)).resize((w, h), Image.BILINEAR)) / 255.0


def asbr_textures(xfbin_path, names):
    import xfbin as X
    xf = X.load(xfbin_path)
    out = {}
    for c in xf.of_type('nuccChunkTexture'):
        if c.name in names and c.name not in out:
            t = X.parse_texture(c)
            out[c.name] = X.decode_ntp3(t['nut'])
    missing = set(names) - set(out)
    assert not missing, missing
    return out


def piece_textures(tex, vmap=(0.0, 1.0)):
    """the pieces' textures (intensity 0..1) from ASBR's; vmap: the ring's / shock's UV (offset, scale) at a moment"""
    t = {k: intensity(v) for k, v in tex.items()}
    return {
        RING: polar(t['ecmn_hitring00'], 0.55, 0.98, repeats=2, vmap=vmap),
        WAVE: polar(t['ecmn_wave01'], 0.45, 0.98, repeats=2),
        SHOCK: polar(t['ecmn_shock00'], 0.25, 0.98, repeats=1, soft=0.25, vmap=vmap),
        # ecmn_bd_stand_aura00 / 01: ecmn_stand_aura04 (the strands) x ecmn_stand_aura02 (the flame mask: the first
        # build took aura01, the aura's), UV scale (3, 0.25) from V 0.44 (the scroll over its 5 frames negligible)
        FLAME: polar(t['ecmn_stand_aura02'], 0.3, 0.98, repeats=3, vmap=(0.44, 0.25)) * (0.5 + 0.5 * resize(
            t['ecmn_stand_aura04'] / max(t['ecmn_stand_aura04'].max(), 1e-6), 128, 128)),
        GLOW: resize(mirror_quarter(t['ecmn_particle01']), 128, 128),
        LINES: resize(t['ecmn_line00'], 128, 32),
        STREAK: resize(mirror_quarter(t['ecmn_particle00']), 128, 32),
    }


ASBR_TEXTURES = ('ecmn_hitring00', 'ecmn_wave01', 'ecmn_shock00', 'ecmn_stand_aura01', 'ecmn_stand_aura02',
                 'ecmn_stand_aura04', 'ecmn_particle01', 'ecmn_particle00', 'ecmn_line00')


# ================================================================ emitters
def find_emitter(p, set_name, em_name):
    si = p.find_set(set_name)
    for k, e in enumerate(p.sets[si]['emitters']):
        if e['data'] is not None and p.emitter_name(e['data']) == em_name:
            return si, k
    raise KeyError((set_name, em_name))


def three_keys(p, em, prefix, keys, sections):
    """eft's 3-key ramp (init ratio, diff21, diff32, sections) for scale (2 floats a key)"""
    k0, k1, k2 = (np.array(k, float) for k in keys)
    p.set_field(em, prefix + '_init_ratio', [float(x) for x in k0])
    p.set_field(em, prefix + '_diff21', [float(x) for x in k1 - k0])
    p.set_field(em, prefix + '_diff32', [float(x) for x in k2 - k1])
    p.set_field(em, prefix + '_sections', list(sections))


def curve3(keys, t, s1=0.5, s2=0.5):
    """eft's three-key ramp at T (0 - 1 of the life): key 0 -> 1 by s1, held to s2, -> 2 by 1"""
    k0, k1, k2 = (np.asarray(k, float) for k in keys)
    if t <= s1:
        return k0 + (k1 - k0) * (t / s1 if s1 > 0 else 1.0)
    if t <= s2:
        return k1
    return k1 + (k2 - k1) * ((t - s2) / (1.0 - s2))


def alpha_ramp(piece):
    """(a0, a1, a2, section 1, section 2) as drawn: a held last key fades out from FADE_TAIL of the life"""
    a0, a1, a2 = piece['alpha']
    if a2 >= a1 - 1e-6 and a2 > 0:
        return a0, a1, 0.0, 0.5, FADE_TAIL
    return a0, a1, a2, 0.5, 0.5


def slices(piece):
    """[(t0, t1)] the parts of the life drawn by separate emitters (a scrolled billboard: SLICES; else one)"""
    if not piece.get('uv'):
        return [(0.0, 1.0)]
    return [(k / SLICES, (k + 1) / SLICES) for k in range(SLICES)]


def uv_at(piece, t):
    """the billboard's UV (V offset, V scale) at T of the piece's life (a sample every 4 game frames, held at the
    last)"""
    tr = piece['uv']
    x = min(t * piece['life'] / 4.0, len(tr) - 1.0)
    i = min(int(x), len(tr) - 2)
    f = x - i
    return tuple(a + (b - a) * f for a, b in zip(tr[i], tr[i + 1]))


def piece_emitter(p, tmpl, piece, texture, part=(0.0, 1.0)):
    """a copy of the template emitter (bytes) made into one piece (or its PART of the life: t0, t1)"""
    em = bytearray(tmpl)
    kind = piece['kind']
    t0, t1 = part
    start = int(round(t0 * piece['life']))
    life = int(round(t1 * piece['life'])) - start
    whole = part == (0.0, 1.0)
    p.set_field(em, 'ptcl_life', life)
    p.set_field(em, 'ptcl_life_random', 0)
    p.set_field(em, 'one_time', 1)
    p.set_field(em, 'emit_start', start)
    p.set_field(em, 'end_frame', start + 1)
    p.set_field(em, 'emit_rate', float(piece.get('count', 1)))
    p.set_field(em, 'emit_rate_random', 0)
    p.set_key_anims(em, [])
    p.set_field(em, 'gravity', [0.0, 0.0, 0.0])
    p.set_field(em, 'air_resistance', 1.0)
    p.set_field(em, 'init_velocity_random', 0.0)
    if kind in (LINES, STREAK):
        # directional particles out from the middle, in the screen's plane (the call's XY): a circle volume (XZ)
        # turned by X 90 degrees, all-direction speed outward
        bw, bl = piece['base']
        p.set_field(em, 'scale', [bw, bl])
        three_keys(p, em, 'scale', piece['scale'], (50, 50))
        p.set_field(em, 'volume_type', 3)
        p.set_field(em, 'volume_radius', [4.0, 0.0, 4.0])
        p.set_field(em, 'figure_velocity', 1.2 if kind == LINES else 0.8)
        p.set_field(em, 'emitter_velocity', 0.0)
        p.set_field(em, 'blend_type', 0 if kind == LINES else 1)      # black lines darken: alpha blend
        p.set_emitter_srt(em, (1, 1, 1), (math.pi / 2, 0, 0), (0, 0, 0))
        p.set_field(em, 'rotation_random', [0.0, 0.0, 0.0])
    else:
        b = piece['base']
        ks = [float(curve3(piece['scale'], t)) for t in (t0, (t0 + t1) / 2, t1)]
        r0 = ks[0]
        three_keys(p, em, 'scale', [(s / r0 * 1.0,) * 2 for s in ks], (50, 50))
        p.set_field(em, 'scale', [b * r0, b * r0])
        p.set_field(em, 'volume_type', 0)
        p.set_field(em, 'figure_velocity', 0.0)
        p.set_field(em, 'emitter_velocity', 0.0)
        p.set_field(em, 'blend_type', 1)
        p.set_emitter_srt(em, (1, 1, 1), (0, 0, 0), (0, 0, 0))
        # turned at random, but a sliced piece's parts alike (one piece: unturned)
        spin = kind in (RING, SHOCK, WAVE, FLAME) and whole
        p.set_field(em, 'rotation_random', [0.0, 0.0, 2 * math.pi if spin else 0.0])
    a0, a1, a2, s1, s2 = alpha_ramp(piece)
    if not whole:
        a0, a1, a2 = (float(curve3((a0, a1, a2), t, s1, s2)) for t in (t0, (t0 + t1) / 2, t1))
        s1 = s2 = 0.5
    p.set_field(em, 'alpha_init', float(a0))
    p.set_field(em, 'alpha_diff21', float(a1 - a0))
    p.set_field(em, 'alpha_diff32', float(a2 - a1))
    p.set_field(em, 'alpha_section1', float(s1))
    p.set_field(em, 'alpha_section2', float(max(s2, 0.5)))
    keys = [tuple(float(x) for x in curve3(piece['colour'], t)) + (1.0,) for t in (t0, (t0 + t1) / 2, t1)]
    p.set_color_keys(em, 0, keys, typ=2)
    p.set_color_keys(em, 1, [keys[0]], typ=0)          # combiner 2's colour 1 (the shape's falloff): the first key
    for n, s in ((1, 0), (2, 50), (3, 100)):
        p.set_field(em, 'color_section%d' % n, [s, s])
    p.set_field(em, 'color_scale', 1.0)
    p.set_texture(em, 0, as_bc4(texture))
    return em


def null_emitter(p, tmpl):
    """an emitter that draws nothing: no emission, scale and alpha 0"""
    em = bytearray(tmpl)
    p.set_field(em, 'emit_rate', 0.0)
    p.set_field(em, 'one_time', 1)
    p.set_field(em, 'end_frame', 1)
    p.set_field(em, 'ptcl_life', 1)
    p.set_field(em, 'alpha_init', 0.0)
    p.set_field(em, 'alpha_diff21', 0.0)
    p.set_field(em, 'alpha_diff32', 0.0)
    p.set_field(em, 'scale', [0.0, 0.0])
    p.set_key_anims(em, [])
    return em


# ================================================================ the aura model
def aura_place(p):
    """points [n, 3] in the aura rig's mesh-bone frame (ASBR cm) -> RotN's frame (Smash units, at size 1)"""
    t0 = np.asarray(AURA_LOOP_POS) + AURA_LOOP_SCALE * (np.asarray(p, float) + AURA_MESH_BONE)
    return (STAND_AURA_SCALE * AURA_UNIT * t0) @ AURA_T0.T


def aura_uv_trans(name, frame):
    """NU_effTransUV (u, v) at FRAME giving ASBR's uv x scale + offset: Smash's effect shader samples
    ((u + t.x) s.x, 1 - s.y (1 - (v + t.y))), so t.x = o.x / s.x, t.y = (o.y - 1 + s.y) / s.y"""
    su, sv = AURA_UV_SCALE[name]
    ou, ov = (k * frame / (AURA_FRAMES - 1) for k in AURA_SCROLL[name])
    return ou / su, (ov - 1.0 + sv) / sv


def aura_meshes(xfbin_path):
    """[(mesh name, pos [n, 3] in RotN's frame, uv0 [n, 2], uv1 [n, 2], alpha [n], faces [m, 3])] of the aura's
    shells"""
    import xfbin as X
    xf = X.load(xfbin_path)
    out = []
    for cl in xf.clumps():
        if cl['name'] != 'ecmn_stand_aura00':
            continue
        for m in X.all_models(cl):
            if m.type != 'nuccChunkModel' or not m.data:
                continue
            for g in m.parsed()['nud']['groups']:
                for me in g['meshes']:
                    pos = aura_place(np.asarray(me['pos'], float)[:, :3])
                    nrm = np.asarray(me['nrm'], float)[:, :3] @ AURA_T0.T if me.get('nrm') is not None else None
                    col = np.asarray(me['color'], float)
                    out.append(dict(name=m.name, pos=pos, nrm=nrm, uv0=np.asarray(me['uv'][0], float),
                                    uv1=np.asarray(me['uv'][1], float), alpha=col[:, 3],
                                    faces=np.asarray(me['faces']).reshape(-1, 3)))
    assert len(out) == 2, [o['name'] for o in out]
    return out


def write_aura(xfbin_path, tex, out_dir):
    """model/EffYuyaStandAura: the two shells, aura04 (gold) scrolled as ASBR's, aura01's mask in the vertex alpha"""
    import mta
    import nud
    import nut
    import xv2_to_nud as XV
    d = os.path.join(out_dir, 'model', 'EffYuyaStandAura')
    os.makedirs(d, exist_ok=True)
    mask = intensity(tex['ecmn_stand_aura01'])
    gold = np.asarray(tex['ecmn_stand_aura04'], np.uint8)
    meshes, mats = [], []
    for k, sh in enumerate(aura_meshes(xfbin_path)):
        poly = nud.Polygon()
        poly.pos = sh['pos']
        poly.nrm = sh['nrm'] if sh['nrm'] is not None else np.tile([0.0, 1.0, 0.0], (len(sh['pos']), 1))
        mu, mv = AURA_MASK_SCALE[sh['name']]
        a = sh['alpha'] * bilinear(mask, sh['uv1'][:, 0] * mu, sh['uv1'][:, 1] * mv)
        poly.col = np.stack([np.full(len(a), 127.0)] * 3 + [np.round(np.clip(a, 0, 1) * 127.0)], 1)
        poly.uvs = [sh['uv0']]
        poly.idx = sh['faces'].reshape(-1)
        name = 'EffYuyaStandAura_%s' % sh['name'][-6:]
        mat = nud.Material(AURA_FLAGS, 5, 2, 0, 0, 0, 0, 0)       # additive, both faces
        mat.textures.append(dict(hash=AURA_TEX[0], map_mode=0, wrap_s=1, wrap_t=1, min_f=3, mag_f=2, mip=6,
                                 unk=0, unk2=0))
        hbits, hval = XV.float_hash(name)
        trans = [list(aura_uv_trans(sh['name'], f)) + [0.0, 0.0] for f in range(AURA_FRAMES)]
        mat.props = [('NU_effRotUV', [0.0] * 4), ('NU_effScaleUV', list(AURA_UV_SCALE[sh['name']]) + [0.0, 0.0]),
                     ('NU_effTransUV', trans[0]), ('NU_effColorGain', [AURA_GAIN[0]] * 3 + [AURA_GAIN[1]]),
                     ('NU_materialHash', [hval, 0.0, 0.0, 0.0])]
        poly.materials = [mat]
        mesh = nud.Mesh(name, [poly], bone=0, bind=8)
        mesh.sphere = nud._sphere(sh['pos'])
        meshes.append(mesh)
        mats.append(dict(name=name, hash=hbits, props=[dict(name='NU_effTransUV', values=trans, u2=0)]))
    data = bytearray(nud.write(meshes))
    struct.pack_into('>4f', data, 0x20, *nud._sphere(np.concatenate([m.polygons[0].pos for m in meshes])))
    open(os.path.join(d, 'model.nud'), 'wb').write(bytes(data))
    open(os.path.join(d, 'model.nut'), 'wb').write(nut.write_ntwu([(AURA_TEX[0], 0x33, gold)]))
    h = zlib.crc32(b'TopN') & 0xFFFFFFFF
    open(os.path.join(d, 'model.vbn'), 'wb').write(XV.vbn_le([('TopN', -1, h)]))
    o = XV.omo_new(AURA_FRAMES)
    XV.omo_node(o, h, [(0, 0, 0)] * AURA_FRAMES, [(0, 0, 0, 1)] * AURA_FRAMES, [(1, 1, 1)] * AURA_FRAMES)
    open(os.path.join(d, 'model.omo'), 'wb').write(o.encode())
    open(os.path.join(d, 'model.mta'), 'wb').write(mta.write(AURA_FRAMES, mats, rate=60, unk=1))
    open(os.path.join(d, 'model.xmb'), 'wb').write(XV.effect_xmb())
    return d


# ================================================================ the footprint models
def _ry(deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, 0.0, s_], [0.0, 1.0, 0.0], [-s_, 0.0, c]])


def foot_meshes(xfbin_path):
    """{clump: [(mesh name, pos [n, 3] model space, nrm, uv [n, 2], faces [m, 3])]}: footmark00's three meshes placed
    by its bones (toe, leg: translation, the leg's Y turn), sole00's in ASBR's Z up turned Y up; FOOT_SCALE; flat"""
    import xfbin as X
    from xfbin_skeleton import A
    xf = X.load(xfbin_path)
    out = {}
    for cl in xf.clumps():
        if cl['name'] not in FOOT_CLUMPS:
            continue
        bones = {b['name']: b for b in cl['bones']}
        for m in X.all_models(cl):
            if m.type != 'nuccChunkModel' or not m.data:
                continue
            for g in m.parsed()['nud']['groups']:
                for me in g['meshes']:
                    pos = np.asarray(me['pos'], float)
                    nrm = np.asarray(me['nrm'], float)[:, :3] if me.get('nrm') is not None else np.zeros_like(pos)
                    if cl['name'] == FOOT_CLUMPS[0]:
                        leg = bones[m.name]
                        toe = cl['bones'][leg['parent']]
                        R = _ry(leg['rot'][1])
                        pos = pos @ R.T + np.asarray(toe['pos']) + np.asarray(leg['pos'])
                        nrm = nrm @ R.T
                    else:
                        pos, nrm = pos @ A.T, nrm @ A.T
                    pos = pos * FOOT_SCALE
                    out.setdefault(cl['name'], []).append(dict(
                        name=m.name, pos=pos, nrm=nrm, uv=np.asarray(me['uv'][0], float),
                        faces=np.asarray(me['faces']).reshape(-1, 3)))
    assert sorted(out) == sorted(FOOT_CLUMPS) and len(out[FOOT_CLUMPS[0]]) == 3, {k: len(v) for k, v in out.items()}
    return out


def toes_forward(meshes):
    """the prints' toes (their texture's low U: the toes sit at the textures' left) are at +Z: asserted"""
    for me in meshes:
        lo = me['uv'][:, 0] < np.percentile(me['uv'][:, 0], 5)
        hi = me['uv'][:, 0] > np.percentile(me['uv'][:, 0], 95)
        assert me['pos'][lo, 2].mean() > me['pos'][hi, 2].mean(), me['name']


def write_foot_model(name, meshes, tex_id, rgba, life, pop, fade, alpha, out_dir):
    """model/NAME: the meshes (centred on their bounds' middle), alpha blended, scaled up over POP frames, faded out
    from FADE (NU_effColorGain's alpha by the MTA), LIFE frames long"""
    import mta
    import nud
    import nut
    import xv2_to_nud as XV
    d = os.path.join(out_dir, 'model', name)
    os.makedirs(d, exist_ok=True)
    allp = np.concatenate([me['pos'] for me in meshes])
    mid = (allp.min(0) + allp.max(0)) / 2.0
    gain = [[1.0, 1.0, 1.0, alpha * (1.0 if f < fade else max(0.0, 1.0 - (f - fade) / float(life - 1 - fade)))]
            for f in range(life)]
    out, mats = [], []
    for k, me in enumerate(meshes):
        poly = nud.Polygon()
        poly.pos = me['pos'] - mid
        poly.nrm = me['nrm']
        poly.col = np.full((len(me['pos']), 4), 127.0)
        poly.uvs = [me['uv']]
        poly.idx = me['faces'].reshape(-1)
        mname = '%s_%d' % (name, k)
        mat = nud.Material(FOOT_FLAGS, 5, 1, 0, 0, 0, 0, 0)        # alpha blended, both faces
        mat.textures.append(dict(hash=tex_id, map_mode=0, wrap_s=1, wrap_t=1, min_f=3, mag_f=2, mip=6, unk=0, unk2=0))
        hbits, hval = XV.float_hash(mname)
        mat.props = [('NU_effRotUV', [0.0] * 4), ('NU_effScaleUV', [1.0, 1.0, 0.0, 0.0]),
                     ('NU_effTransUV', [0.0] * 4), ('NU_effColorGain', gain[0]),
                     ('NU_materialHash', [hval, 0.0, 0.0, 0.0])]
        poly.materials = [mat]
        mesh = nud.Mesh(mname, [poly], bone=0, bind=8)
        mesh.sphere = nud._sphere(poly.pos)
        out.append(mesh)
        mats.append(dict(name=mname, hash=hbits, props=[dict(name='NU_effColorGain', values=gain, u2=0)]))
    data = bytearray(nud.write(out))
    struct.pack_into('>4f', data, 0x20, *nud._sphere(np.concatenate([m.polygons[0].pos for m in out])))
    open(os.path.join(d, 'model.nud'), 'wb').write(bytes(data))
    open(os.path.join(d, 'model.nut'), 'wb').write(nut.write_ntwu([(tex_id, 0x33, rgba)]))
    h = zlib.crc32(b'TopN') & 0xFFFFFFFF
    open(os.path.join(d, 'model.vbn'), 'wb').write(XV.vbn_le([('TopN', -1, h)]))
    o = XV.omo_new(life)
    sc = [(v, v, v) for v in (0.6 + 0.4 * min(1.0, f / float(pop)) for f in range(life))]
    XV.omo_node(o, h, [(0, 0, 0)] * life, [(0, 0, 0, 1)] * life, sc)
    open(os.path.join(d, 'model.omo'), 'wb').write(o.encode())
    open(os.path.join(d, 'model.mta'), 'wb').write(mta.write(life, mats, rate=60, unk=1))
    open(os.path.join(d, 'model.xmb'), 'wb').write(XV.effect_xmb())
    return d


def write_feet(foot_xfbin, out_dir):
    fm = foot_meshes(foot_xfbin)
    tex = asbr_textures(foot_xfbin, FOOT_TEXTURES)
    mark = fm[FOOT_CLUMPS[0]]
    left, right = fm[FOOT_CLUMPS[1]][0], fm[FOOT_CLUMPS[2]][0]
    right = dict(right, pos=right['pos'] + [SOLE_STEP[0], 0.0, SOLE_STEP[1]])
    toes_forward(mark + [left, right])
    a = write_foot_model('EffYuyaFootmark', mark, FOOT_TEX[0], np.asarray(tex[FOOT_TEXTURES[0]], np.uint8),
                         FOOTMARK_LIFE, FOOTMARK_POP, FOOTMARK_FADE, 1.0, out_dir)
    b = write_foot_model('EffYuyaFootSole', [left, right], FOOT_TEX[1], np.asarray(tex[FOOT_TEXTURES[1]], np.uint8),
                         FOOTSOLE_LIFE, FOOTSOLE_POP, FOOTSOLE_FADE, FOOTSOLE_ALPHA, out_dir)
    return a, b


# ================================================================ bank
def build_bank(in_dir, xfbin_path, out_dir, log=print, foot_xfbin=None):
    import efc as EFC
    import ptcl as P
    stem = 'yuya.010d0000'
    p = P.Ptcl(open(os.path.join(in_dir, stem + '.ptcl'), 'rb').read())
    e = EFC.Efc(open(os.path.join(in_dir, stem + '.efc'), 'rb').read())
    assert len(e.entries) == OLD_ENTRIES, len(e.entries)
    shaders = p.shader_count()
    tex = asbr_textures(xfbin_path, ASBR_TEXTURES)
    pt = piece_textures(tex)
    glow = p.emitter_bytes(*find_emitter(p, *TEMPLATE_GLOW))
    line = p.emitter_bytes(*find_emitter(p, *TEMPLATE_LINE))
    none = p.new_set('PtcYuyaNone', [null_emitter(p, glow)], ['none'])
    sets = {}
    for name, pieces in (('PtcYuyaStandOn', STAND_ON), ('PtcYuyaStandOff', STAND_OFF),
                         ('PtcYuyaStandRush', STAND_RUSH)):
        ems, names = [], []
        for pc in pieces:
            for k, part in enumerate(slices(pc)):
                t = pt[pc['kind']] if part == (0.0, 1.0) else \
                    piece_textures(tex, uv_at(pc, (part[0] + part[1]) / 2))[pc['kind']]
                ems.append(piece_emitter(p, line if pc['kind'] in (LINES, STREAK) else glow, pc, t, part))
                names.append(pc['kind'] + ('' if part == (0.0, 1.0) else str(k)))
        sets[name] = p.new_set(name, ems, names)
    assert p.shader_count() == shaders, 'a new emitter brought a shader'
    for i in range(OLD_ENTRIES):
        e.entries[i] = [e.entries[i][0], none + 1, 0, 0, 0]
    ids = [e.add(sets['PtcYuyaStandOn'] + 1, None, 0x100), e.add(sets['PtcYuyaStandOff'] + 1, None, 0x100),
           e.add(sets['PtcYuyaStandRush'] + 1, None, 0x100), e.add(0, 'EffYuyaStandAura', AURA_EFC_FLAGS)]
    assert [BANK << 16 | i for i in ids] == [ID_ON, ID_OFF, ID_RUSH, ID_AURA], ids
    if foot_xfbin:
        feet = [e.add(0, 'EffYuyaFootmark', FOOT_EFC_FLAGS), e.add(0, 'EffYuyaFootSole', FOOT_EFC_FLAGS)]
        assert [BANK << 16 | i for i in feet] == [ID_FOOTMARK, ID_FOOTSOLE], feet
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, stem + '.ptcl'), 'wb').write(p.build())
    open(os.path.join(out_dir, stem + '.efc'), 'wb').write(e.build())
    write_aura(xfbin_path, tex, out_dir)
    if foot_xfbin:
        write_feet(foot_xfbin, out_dir)
    log('bank: %d sets (+%d), %d entries (0x34A0000 - 0x34A0029 -> PtcYuyaNone; 0x%X - 0x%X new), shaders %d (none '
        'added)' % (len(p.sets), len(sets) + 1, len(e.entries), ID_ON, ID_AURA, p.shader_count()))
    return p, e


# ================================================================ scripts
def C(name, *params):
    return acmd.Command(acmd.BY_NAME[name.lower()], list(params))


def is_effect(c):
    return c.name in EFFECT_CMDS


def own_old(c):
    """an effect command on one of Rosalina's bank entries"""
    return (is_effect(c) and c.params and isinstance(c.params[0], int)
            and BANK << 16 <= c.params[0] < (BANK << 16 | OLD_ENTRIES))


BLOCKS = (0x4C0DBE48, 0x895B9275, 0xC31DF569, 0x47810508, 0x870CF021, 0xA5BD4F32)   # thread, Else, Is_Not_Bool,
#   Is_Bool, False, True: params[0] the block's length in words from its own first word (SALT's ACMDScript)
GOTO = 0x38A3EC78                         # a loop's end (Goto): params[0] the jump back in words, to after Set_Loop


def words(c):
    return len(c.encode()) // 4


def clean(cmds, drop):
    """cmds without the effect commands drop(c) says, and the LAST_EFFECT_* right after a dropped one. The blocks
    (If / Else / thread lengths) and the loops' jumps back are shortened by the words dropped inside them (else the
    game, and Sm4shCommand, read past the block: a dropped Graphic_Effect2 inside Luma's Set_Loop left its Goto 17
    words too far back)"""
    keep, after = [], False
    for c in cmds:
        k = True
        if drop(c):
            after, k = c.name != 'Terminate_Graphic_Effect', False
        elif after and c.name.startswith('LAST_EFFECT'):
            k = False
        else:
            after = False
        keep.append(k)
    at, pos = 0, []
    for c in cmds:
        pos.append(at)
        at += words(c)
    gone = [0] * (at + 1)                 # gone[w]: words dropped before word w
    for c, w, k in zip(cmds, pos, keep):
        for x in range(w + 1, w + words(c) + 1):
            gone[x] = gone[x - 1] + (0 if k else 1)
    gone[0] = 0

    def dropped(a, b):
        return gone[min(b, at)] - gone[max(a, 0)]
    out = []
    for c, w, k in zip(cmds, pos, keep):
        if not k:
            continue
        if c.ident in BLOCKS and c.params:
            c = acmd.Command(c.ident, [c.params[0] - dropped(w, w + c.params[0])] + list(c.params[1:]))
        elif c.ident == GOTO and c.params:
            o = c.params[0] - (1 << 32) if c.params[0] >= 1 << 31 else c.params[0]
            if o < 0:
                o += dropped(w + o, w)
                c = acmd.Command(c.ident, [o & 0xFFFFFFFF] + list(c.params[1:]))
        out.append(c)
    return out


def timeline(cmds):
    """[(frame, cmd)] of a FRAME / WAIT script (None: loops, jumps or conditions: left alone)"""
    out, at = [], 0.0
    for c in cmds:
        if c.ident == acmd.END:
            continue
        if c.name in ('Set_Loop', 'Goto', 'JUMP', 'CALL', 'True', 'Else', 'If', 'Float_Compare', 'Float_Var_Compare',
                      'IS_FLAG', 'Compare', 'Bit_Compare'):
            return None
        if c.name == 'FRAME':
            at = max(at, float(c.params[0]))
        elif c.name == 'WAIT':
            at += float(c.params[0])
        else:
            out.append((at, c))
    return out


def from_timeline(items):
    out, at = [], 0.0
    for f, c in sorted(items, key=lambda t: t[0]):
        if f > at:
            out.append(C('FRAME', float(f)))
            at = f
        out.append(c)
    return out


HIT_CMDS = ('Hitbox', 'Special_Hitbox', 'Extended_Hitbox', 'Extended_Special_Hitbox')


def hit_windows(game_cmds):
    """[(frame, [hitbox cmds of that frame])]: a window starts where a hitbox is made while none is live"""
    tl = timeline(game_cmds)
    if tl is None:
        return None
    out, live, last = [], False, None
    for f, c in tl:
        if c.name in HIT_CMDS:
            if not live:
                out.append((f, []))
                live = True
            if out[-1][0] == f:
                out[-1][1].append(c)
            last = f
        elif c.name == 'Remove_All_Hitboxes':
            live = False
    return out


class Fk:
    """hit centres by forward kinematics: rig (yuya_acmd.Rig), joint id -> bone, slot -> animation"""
    def __init__(self, rig, slot_anims):
        import yuya_acmd as Y
        self.rig, self.slot_anims = rig, slot_anims
        self.by_joint = {Y.acmd_joint(j): n for n, j in rig.joints.items()}

    def centre(self, slot, frame, h):
        anim = self.slot_anims.get(slot)
        bone = self.by_joint.get(h.params[2])
        off = np.array([float(x) for x in h.params[9:12]])
        if anim is None:
            return None
        if bone is None:
            return off                     # bone 0 / unknown: the model's origin
        W = self.rig.world(anim, int(round(frame)))[bone]
        R = W[:3, :3] / np.linalg.norm(W[:3, :3], axis=0, keepdims=True)
        return W[:3, 3] + R @ off


def r2(x, n=2):
    """rounded, never -0.0 (Sm4shCommand shows it as -0 and compiles that back to +0: the script wouldn't round-trip)"""
    return round(float(x), n) + 0.0


BODY_CENTRE = (0.0, 9.5, 0.0)    # his chest, model space (his model stands 18.6 units; Highway Star's the same)


def attack_effects(fk, slot, windows, min_gap=4.0):
    """[(frame, cmd)]: per window the AttackLine (a frame before) from his chest toward the hit, ending at its centre,
    and the AttackImpact at the centre. The centre: the strongest hitbox's, by FK at its first frame. (The hit's own
    path over the frames before is no guide: a hitbox sits on the nearest bone with a joint id, its offset valid on
    its first frame only, yuya_acmd.py)"""
    out, last = [], -99.0
    for f, hits in windows:
        if f - last < min_gap:
            continue
        h = max(hits, key=lambda c: float(c.params[3]))
        p1 = fk.centre(slot, f, h)
        if p1 is None:
            continue
        last = f
        dmg = float(h.params[3])
        size = r2(min(1.3, 0.8 + 0.03 * dmg))
        d = np.array([0.0, p1[1] - BODY_CENTRE[1], p1[2] - BODY_CENTRE[2]])
        dist = float(np.linalg.norm(d))
        if dist > 4.0:
            xr = r2(-math.degrees(math.atan2(d[1], d[2])), 1)
            s = r2(min(1.2, max(0.6, dist / 14.0)))
            start = p1 - d / dist * 14.0 * s
            out.append((max(0.0, f - 1), C('Graphic_Effect2', LINE, 0, 0.0, r2(start[1]),
                                           r2(start[2]), xr, 0.0, 0.0, s,
                                           0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)))
        out.append((f, C('Graphic_Effect2', IMPACT, 0, 0.0, r2(p1[1]), r2(p1[2]),
                         0.0, 0.0, 0.0, size, 0.0, 0.0, 0.0, 0.0, 0.0, 360.0, 0)))
    return out


# the footprint carriers (yuya_specials_acmd.py FOOT_N / FOOT_S): script -> the footmarks' aim (degrees: toes from
# forward toward up, in the tilted plane) or 'stomp'
FOOT_AIM = {'attack12': FOOT_UP,    # up: SPA_05's boxes rise (35, 35) cm a box: 45 deg (46: the release direction)
            'attack13': 0.0, 'attack100': 0.0, 'attackairb': 'stomp'}


def foot_turn(aim):
    """(XRot, YRot, ZRot) of a flat print: 90, his VAR_0, his VAR_1 (flat) / VAR_2 (FOOT_UP)"""
    assert aim in (0.0, FOOT_UP), aim
    return 90.0, var_word(FOOT_VAR_RY), var_word(FOOT_VAR_RZ_UP if aim else FOOT_VAR_RZ)
FOOT_REDRAW = 8.0                   # a place's footmark is not drawn again within this many frames


def hit_points(h):
    """a hitbox's centre(s) on bone 0: a sphere's, a capsule's two ends"""
    pts = [tuple(float(x) for x in h.params[9:12])]
    if h.name.startswith('Extended') and len(h.params) >= 43:
        pts.append(tuple(float(x) for x in h.params[40:43]))
    return pts


def is_footprints(cmds):
    """the side special's stomps (yuya_specials_acmd.py), not Luma's back air: every hit on bone 0, a kick"""
    hits = [c for c in cmds if c.name in HIT_CMDS]
    return bool(hits) and all(c.params[2] == 0 and c.params[23] == 6 for c in hits)


def foot_effects(game_cmds, aim):
    """[(frame, cmd)] for a footprint carrier: no AttackLine (he is hidden, no body to draw it from)"""
    out, drawn = [], {}
    for f, hits in hit_windows(game_cmds) or []:
        h = max(hits, key=lambda c: (float(c.params[3]), float(np.hypot(*hit_points(c)[-1][1:]))))   # ties: farthest
        if aim == 'stomp':
            rx, ry, rz = foot_turn(0.0)
            x, y, z = hit_points(h)[0]                  # the hit's foot: the sole print on the ground under it
            out.append((f, C('Graphic_Effect2', ID_FOOTSOLE, 0, 0.0, SOLE_Y, r2(z), rx, ry, rz, 1.0,
                             0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)))
            x, y, z = hit_points(h)[-1]                 # its top: the footmark the prints come down from
            out.append((f, C('Graphic_Effect2', ID_FOOTMARK, 0, 0.0, r2(y), r2(z), rx, ry, rz, 1.0,
                             0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)))
        else:
            rx, ry, rz = foot_turn(aim)
            for c in hits:
                for p in hit_points(c):
                    key = (round(p[1] * 2), round(p[2] * 2))
                    if f - drawn.get(key, -99.0) < FOOT_REDRAW:
                        continue
                    drawn[key] = f
                    out.append((f, C('Graphic_Effect2', ID_FOOTMARK, 0, 0.0, r2(p[1]), r2(p[2]), rx, ry, rz, 1.0,
                                     0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)))
        p = hit_points(h)[-1]
        size = r2(min(1.3, 0.8 + 0.03 * float(h.params[3])))
        out.append((f, C('Graphic_Effect2', IMPACT, 0, 0.0, r2(p[1]), r2(p[2]), 0.0, 0.0, 0.0, size,
                         0.0, 0.0, 0.0, 0.0, 0.0, 360.0, 0)))
    return out


def rush_call(c, fk, slot, frame):
    """the Stand Rush flash in place of the placeholder: on bone 0 at his spine's (joint 12) place that frame (the
    set's streaks lie in the call's XY plane: Y 90 turns that to the screen, local YZ), else on joint 12 as it was"""
    bone = fk.by_joint.get(RUSH_BONE)
    anim = fk.slot_anims.get(slot) if slot is not None else None
    if bone is None or anim is None:
        return acmd.Command(c.ident, [ID_RUSH] + list(c.params[1:]))
    p = fk.rig.world(anim, int(round(frame)))[bone][:3, 3]
    return C('Graphic_Effect2', ID_RUSH, 0, 0.0, r2(p[1]), r2(p[2]), 0.0, 90.0, 0.0,
             1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)


def has_attack_fx(cmds):
    return any(is_effect(c) and c.params and c.params[0] in ATTACK_FX for c in cmds)


def resolve(f, h, seen=()):
    """the script a slot's script ends in through a leading JUMP"""
    sc = f.scripts.get(h)
    if sc and sc[0].name == 'JUMP' and sc[0].params[0] not in seen and sc[0].params[0] in f.scripts:
        return resolve(f, sc[0].params[0], seen + (h,))
    return h


def pass_file(game, eff, table, fk, drop, rush=False, names=None, log=print, foot=None):
    """eff changed in place: drop, rush flash, attack effects. table: slot -> script crc. foot: {script crc: aim}
    (the footprint carriers: foot_effects in place of the attack effects)"""
    done = set()
    foot = foot or {}
    for h in list(eff.scripts):
        sc = eff.scripts[h]
        new = clean(sc, drop)
        if rush and names and names.get(h) in RUSH_SCRIPTS:
            slot = table.index(h) if h in table else None
            at = 0.0
            for i, c in enumerate(new):
                if c.name == 'FRAME':
                    at = float(c.params[0])
                if c.name == 'Graphic_Effect2' and c.params[0] == RUSH_FLASH and c.params[1] == RUSH_BONE:
                    new[i] = rush_call(c, fk, slot, at)
        eff.scripts[h] = new
    added = []
    for slot, h in enumerate(table):
        if not h or h in done:
            continue
        done.add(h)
        gh = resolve(game, h)
        gsc = game.scripts.get(gh)
        if not gsc:
            continue
        esc = eff.scripts.get(h, [acmd.Command(acmd.END)])
        if esc and esc[0].name == 'JUMP':
            continue
        if h in foot:
            # his own script for the carrier (Luma's left-overs there, e.g. attack100's loop, timed for Luma)
            fx = foot_effects(gsc, foot[h])
            assert fx, hex(h)
            eff.scripts[h] = from_timeline(fx) + [acmd.Command(acmd.END)]
            added.append((slot, len(fx)))
            continue
        win = hit_windows(gsc)
        if not win or has_attack_fx(esc):
            continue
        tl = timeline(esc)
        if tl is None:
            log('  slot 0x%X: effect script has loops / conditions: left as it is' % slot)
            continue
        fx = attack_effects(fk, slot, win)
        if not fx:
            continue
        eff.scripts[h] = from_timeline(tl + fx) + [acmd.Command(acmd.END)]
        added.append((slot, len(fx)))
    for h, sc in eff.scripts.items():
        if not sc or sc[-1].ident != acmd.END:
            eff.scripts[h] = [c for c in sc if c.ident != acmd.END] + [acmd.Command(acmd.END)]
    return added


def slot_anims(table_hashes, rig):
    import mtable
    by_hash = {mtable.anim_hash(n + '.omo'): n for n in rig.omos}
    by_hash.update({mtable.anim_hash(n): n for n in rig.omos})
    return {i: by_hash.get(hh) for i, hh in enumerate(table_hashes)}


def build_scripts(a, log=print):
    import mtable
    import yuya_acmd as Y
    if os.path.abspath(a.base) != os.path.abspath(a.out):
        if os.path.isdir(a.out):
            raise SystemExit('%s exists: give a new folder' % a.out)
        shutil.copytree(a.base, a.out)
    mo = Y.Motions(a.rpx)
    rigs = {'body': Y.Rig(a.skeleton, os.path.join(a.model, 'body', 'c00', 'model.vbn'),
                          os.path.join(a.motion, 'body', 'main.pac')),
            'tico': Y.Rig(a.tico_skeleton, os.path.join(a.model, 'tico', 'c00', 'model.vbn'),
                          os.path.join(a.motion, 'tico', 'main.pac'))}
    voc = dict(mtable.vocabulary()[0])
    for kind, sub, drop in (('body', 'body', own_old), ('tico', os.path.join('weapon', 'tico'), is_effect)):
        d = os.path.join(a.out, sub)
        game = acmd.ACMDFile.load(os.path.join(d, 'game.bin'))
        eff = acmd.ACMDFile.load(os.path.join(d, 'effect.bin'))
        table = mtable.read(os.path.join(d, 'motion.mtable'))
        hashes = mo.body if kind == 'body' else mo.tico
        fk = Fk(rigs[kind], slot_anims(hashes, rigs[kind]))
        names = dict(voc)
        names.update({acmd.crc(n): n for n in RUSH_SCRIPTS})
        foot = None
        if kind == 'tico' and is_footprints(game.scripts.get(acmd.crc('attackairb'), [])):
            foot = {acmd.crc(n): aim for n, aim in FOOT_AIM.items()}      # the Stand-off footprints are built
        added = pass_file(game, eff, table, fk, drop, rush=kind == 'body', names=names, log=log, foot=foot)
        eff.save(os.path.join(d, 'effect.bin'))
        log('%s: attack effects added to %d scripts (%d commands)' % (kind, len(added), sum(n for _s, n in added)))
        left = [hex(c.params[0]) for sc in eff.scripts.values() for c in sc if own_old(c)]
        assert not left, left
    return a.out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('bank')
    b.add_argument('in_dir')
    b.add_argument('xfbin')
    b.add_argument('out_dir')
    b.add_argument('foot_xfbin', nargs='?', help="ASBR's 4fgm01eff1.xfbin: the Stand-off footprints too")
    s = sub.add_parser('scripts')
    for k in ('base', 'out', 'rpx', 'model', 'motion', 'skeleton', 'tico_skeleton'):
        s.add_argument('--' + k.replace('_', '-'), required=True)
    a = ap.parse_args()
    if a.cmd == 'bank':
        build_bank(a.in_dir, a.xfbin, a.out_dir, foot_xfbin=a.foot_xfbin)
    else:
        build_scripts(a)


if __name__ == '__main__':
    main()
