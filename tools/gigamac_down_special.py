#!/usr/bin/env python3
"""GigaMac v23's down special (fighters/gigamac/README.md "GigaMac v23"; the MSC: fighters/gigamac/gigamac.c "GigaMac
v23", the article's: fighters/gigamac/weapons/platinum.c, written by this tool).

  python3 tools/gigamac_down_special.py --acmd ACMD_IN --pac MAIN.pac --model BODY_C00 --fireball MARIO_FIREBALL_C00 \
      --out OUT_FIGHTER [--msc]

  ACMD_IN     his body animcmd (game / effect / sound / expression.bin + motion.mtable: the latest of each, v22's effect)
  MAIN.pac    his motion/body/main.pac (v21's)
  BODY_C00    his model/body/c00 (model.nud / nut / vbn / jtb)
  MARIO_FIREBALL_C00  Mario's model/fireball/c00 (the article base's model.sb / nhb / xmb: no swing bones)
  OUT_FIGHTER the fighter/gigamac folder to write:
    script/animcmd/body/{game, effect, sound, expression}.bin  the down special's body scripts (below)
    motion/body/main.pac       SpecialAirLw: the slam; SpecialLwHit: the slam's landing (both new, from his own)
    model/platinum/c00/        Giga Mac Platinum: his body model, semi-transparent (every material alpha-blended, the
                               colour textures recoloured to the user's palette at STAND_ALPHA), the face / blink /
                               talk meshes hidden (an article shows every mesh), his skeleton
    motion/platinum/main.pac   its 4 motions (TapR / HoldR / TapL / HoldL: AppealHiR retimed, turned YAW off the camera)
    script/animcmd/weapon/platinum/  its scripts (motion.mtable; game: the hit, effect: the summon and the breath)
    script/msc/platinum/platinum.mscsb  (--msc: compiled from fighters/gigamac/weapons/platinum.c)

The stand (weapon kind 0x1A9 "platinum", Mario's fireball as base: tools/extra_kinds.json, step 10 of
tools/gigamac_exe_build.py) is made by his MSC (ArticleModule(0x2710, 4)); its MSC finds him (the nearest Giga Mac with
its spawn code in VAR_24), plays TapR / TapL by its facing, the Hold one at the same frame when his VAR_25 turns 2, puts
itself at his VAR_26 / 27 (STAND_Z deep) every frame and removes itself at its motion's end or when he is gone.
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
SRC_STAND = 'FitLittlemacBodyMainJ01AppealHiR.omo'          # the arms-spread up taunt: the breath

# the slam: (new frame, source frame) keys, linear between: the wind-up overhead (LwHit 0 - 14) over the startup (the
# MSC's gm_dl_start() 18: the body hit on move frame 18 = this motion's frame 17), the swing down (15 - 24) in 4, its
# last pose held (the MSC holds frame SLAM_LEN - 1 for the fall: gm_dl_slam_end())
SLAM_KEYS = [(0, 0.0), (17, 14.0), (21, 24.0), (26, 26.0)]
SLAM_LEN = 27
# the landing: LandingHeavy (36 frames) over LAND_LEN (high end lag: the status ends at its end)
LAND_LEN = 40
LAND_KEYS = [(0, 0.0), (LAND_LEN - 1, 35.0)]

# ---------------------------------------------------------------- the stand
# its motions: TAP_LEN / HOLD_LEN frames (the MSC: gm_pl_len 42 / 66 = these + 2), the breath at TAP_HIT / HOLD_HIT
# (gm_pl_hit). Frames 0 - 9 are the same in both (the switch to the hold keeps the frame: no pop)
TAP_LEN, HOLD_LEN = 40, 64
TAP_HIT, HOLD_HIT = 10, 30
TAP_KEYS = [(0, 0.0), (10, 12.0), (TAP_LEN - 1, 16.0)]
HOLD_KEYS = [(0, 0.0), (10, 12.0), (HOLD_HIT, 16.0), (HOLD_LEN - 1, 14.0)]
# its yaw off the camera (RotN, about Y), per facing: its back to the camera (the user's picture: Star Platinum seen
# from behind, ahead of Jotaro); the game turns a fighter's model about Y for the left facing, not a mirror, so the
# left motions turn the other way
YAW = 60.0
STAND_Z = -6.0                  # its depth (the MSC: behind him, PostureModule(3) z)
STAND_ALPHA = 0.55
MOTIONS = ['TapR', 'HoldR', 'TapL', 'HoldL']        # motion slots 0 - 3 (tools/extra_kinds.json "anims")


def anim_name(m):
    return 'FitGigamacPlatinum' + m


def script_name(m):
    return 'Platinum' + m           # ModAnimNames.txt


# the hit (the stand's game script, on its hit frame): a capsule along its facing (bone 0's Z) from HB_Z0 to HB_Z1,
# HB_Y up, radius HB_R (bottom 2 under the feet); 2 %, set knockback 10 (Hitbox_KB_Limit 10 / 10: the same at every %),
# 28 frames of stun (10 x 0.4 = 4, HitstunMul -24 adds 24), no shield damage, no hitlag on the stand (DisableHitlag);
# Hitbox_Hold mode 2: nobody moved by the hold (the MSC pulls)
HB_Y, HB_Z0, HB_Z1, HB_R = 24.0, -12.0, 64.0, 26.0
HB_DMG, HB_BKB, HB_KB, HB_STUN_ADD = 2.0, 10, 10, 24
HB_FRAMES = 2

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
HAIR_COLOUR = PURPLE_DARK
NORMAL_SIZE = 512               # his 1024 normal maps at half size (the stand is semi-transparent)
HIDDEN_MESHES = ('openblink', 'Blink', 'Halfblink1', 'Halfblink2', 'TalkA', 'TalkB', 'TalkC')

FLASH, WIND, WHIRL_L, WHIRL_R, LANDING_SMOKE, QUAKE_FX, SHOCKWAVE = \
    0x100001C, 0x10000B0, 0x100000D, 0x100000E, 0x1000006, 0x1000038, 0x1000001


# ================================================================ motions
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


def stand_motions(pac, model):
    src = dict(pac)[SRC_STAND]
    rot = bone_hash(model, 'RotN')
    out = []
    for m in MOTIONS:
        keys, n = (TAP_KEYS, TAP_LEN) if m.startswith('Tap') else (HOLD_KEYS, HOLD_LEN)
        out.append((anim_name(m) + '.omo', retime(src, keys, n, rot, YAW if m.endswith('R') else -YAW)))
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


def stand_nud(path):
    """his model.nud: every material alpha-blended (src 1 / dst 1, as tools/ultimate_fighter.py's blend template) but
    the eyes', the face / blink / talk meshes hidden (indices zeroed: an article shows every mesh), the texture ids the
    article's"""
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
    return TX.nud_set_ids(bytes(d), ids)


def stand_model(body, fireball, out):
    import nut
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'model.nud'), 'wb').write(stand_nud(os.path.join(body, 'model.nud')))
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


def stand_hit():
    return ('Extra_Extended_Special_Hitbox(ID=0, Part=0, Bone=0, Damage=%g, Angle=361, KBG=0, FKB=0, BKB=%d, Size=%g, '
            'X=0, Y=%g, Z=%g, Effect=0, Trip=0, Hitlag=0.5, SDI=0, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=0, '
            'SFXType=1, Ground/Air=3, Direct/Indirect=0, Type=4, HitBits=0x3F, Unk41=0, CollisionPart=0xF, NoScale=0, '
            'Shieldable=1, Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3, '
            'NoGrabRelease=0, TeamDamage=0, DisableHitlag=1, NoGFX=0, Flinchless=0, X2=0, Y2=%g, Z2=%g, HitstunMul=%d, '
            'HitstopMul=0, HitstopFrames=0, SelfHitstopMul=0, SelfHitstopFrames=0, DIMul=0)' %
            (HB_DMG, HB_BKB, HB_R, HB_Y, HB_Z0, HB_Y, HB_Z1, -HB_STUN_ADD))


def stand_scripts(m):
    """the stand's game / effect / sound / expression for motion m"""
    hit = TAP_HIT if m.startswith('Tap') else HOLD_HIT
    game = ['FRAME(Frames=%d)' % hit, stand_hit(), 'Hitbox_KB_Limit(ID=0, KBMin=%d, KBMax=%d)' % (HB_KB, HB_KB),
            'Hitbox_Hold(ID=0, Mode=2)', 'WAIT(Frames=%d)' % HB_FRAMES, 'Remove_All_Hitboxes()']
    mid = (HB_Z0 + HB_Z1) / 2
    effect = [ge(FLASH, 0, 0, 14, 0, 2.0), color(FX_PURPLE),
              'FRAME(Frames=%d)' % (hit - 2),
              ge(WIND, 0, 0, HB_Y, mid, 3.0), color(FX_PURPLE),
              ge(WHIRL_R if m.endswith('R') else WHIRL_L, 0, 0, HB_Y, HB_Z1 - 10, 2.0), color(FX_PURPLE),
              'FRAME(Frames=%d)' % (hit + 12),
              'Terminate_Graphic_Effect(Graphic=0x%X, KillParticles=0, KillImmediately=0)' % WIND]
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


def build_body_acmd(acmd_in, out):
    d = open(os.path.join(acmd_in, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    files = {k: acmd.ACMDFile.load(os.path.join(acmd_in, k + '.bin')) for k in ('game', 'effect', 'sound', 'expression')}
    for (kind, slot), lines in body_scripts().items():
        files[kind].scripts[mt[slot]] = [cmd(t) for t in lines] + [acmd.Command(acmd.END)]
    os.makedirs(out, exist_ok=True)
    for k, f in files.items():
        f.save(os.path.join(out, k + '.bin'))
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

int pl_wait_max() { return 10; }
float pl_z() { return %(z)s; }
int pl_tap_len() { return %(tap_len)d; }
int pl_hold_len() { return %(hold_len)d; }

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

// its owner: the nearest Giga Mac (kind 0x49) with its spawn code (his VAR_24) waiting: the article is made at his body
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
        if (pl_slot_kind(s) == 0x49 && WorkModuleF(0, 0x0f000340 + 8 * s) > 0.5f)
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

int pl_owner_gone()
{
    int st;
    st = pl_slot_status(pl_slot);
    return pl_slot_kind(pl_slot) != 0x49 || st == 0xb1 || st == 0xb2;
}

void pl_remove()
{
    AttackModule(0x2719);
    BattleObject(0x9);
}

void pl_still()
{
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xf, 0, 0, 0);
    WorkModule(0x7, 9999, 0x10000004);  // the fireball's life count (its base's): never runs out
}

void pl_place()
{
    PostureModule(0x3, pl_shared(2), pl_shared(3), pl_z());
}

void pl_frame()
{
    pl_still();
    if (pl_on == 0)
    {
        pl_slot = pl_find_owner();
        if (pl_slot < 0)
        {
            VisibilityModule(0x2710, 0);
            pl_wait += 1;
            if (pl_wait > pl_wait_max())
            {
                pl_remove();
            }
            return;
        }
        WorkModule(0, 0.0f, 0x0f000340 + 8 * pl_slot);     // the code taken
        pl_on = 1;
        pl_t = 0;
        pl_mot = 0;
        if (PostureModuleF(0) < 0)
        {
            pl_mot = 2;
        }
        pl_len = pl_tap_len();
        MotionModule(0x1, pl_mot, 0, 1.0f);
        VisibilityModule(0x2710, 1);
        pl_place();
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
            + head + PLATINUM_C % dict(z='%.1ff' % STAND_Z, tap_len=TAP_LEN, hold_len=HOLD_LEN))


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
    ap.add_argument('--out', required=True)
    ap.add_argument('--msc', action='store_true')
    a = ap.parse_args()
    o = a.out
    build_body_acmd(a.acmd, os.path.join(o, 'script', 'animcmd', 'body'))
    pac = omo.pac_read(a.pac)
    os.makedirs(os.path.join(o, 'motion', 'body'), exist_ok=True)
    omo.pac_write(os.path.join(o, 'motion', 'body', 'main.pac'), body_pac(pac))
    os.makedirs(os.path.join(o, 'motion', ART), exist_ok=True)
    omo.pac_write(os.path.join(o, 'motion', ART, 'main.pac'), stand_motions(pac, a.model))
    stand_model(a.model, a.fireball, os.path.join(o, 'model', ART, 'c00'))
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
