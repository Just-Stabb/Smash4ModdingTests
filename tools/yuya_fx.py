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
  0x34A002E EffYuyaFootmark   the neutral's kick volley: footmark00's three bare feet (skin t_4hws01_eff_footmark00_d)
                              layered as ASBR's 4hws01_eff_foot03, each in aura03's purple rings, with a streak
  0x34A002F EffYuyaFootSole   a left and a right bare foot flat on the ground, each in its purple glow (the down
                              special's prints; report 2026-12-19)
(report 2026-12-19: EffYuyaFootmark is the neutral's kick volley, three feet with their glow rings and streaks; the
full bank adds 0x34A003E EffYuyaFootStomp, the side's stomp volley)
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
    get only the AttackImpact at each window's strongest hit (foot_effects). Their prints (EffYuyaFootmark /
    EffYuyaFootSole) are drawn by tico.c (yy_pm_*: world effects moved every frame by handle, report 2026-12-18): a
    script's Graphic_Effect2 is placed once and never travels. Every print lies flat, the ground plane turned FOOT_TILT
    toward the camera (tico.c yy_fp_tilt, the same).

  python3 -I tools/yuya_fx.py msc-feet IN_TICO_EFFECT_BIN OUT_TICO_EFFECT_BIN
  python3 -I tools/yuya_fx.py feet BUILT_EFC FOOT_XFBIN OUT_EFFECT_DIR   (the feet's models and the stomp's entry
      only, onto a built bank: report 2026-12-19)

msc-feet: the same change on a built tico effect.bin (one with the old ACMD prints): the carriers' prints dropped,
their impacts kept on their frames (what `scripts` makes now). Run it on the pre-hitfx effect.bin, then hitfx.

  python3 -I tools/yuya_fx.py hits-redo IN_EFFECT_DIR ECMN_XFBIN OUT_EFFECT_DIR
  python3 -I tools/yuya_fx.py fx-redo IN_EFFECT_DIR ECMN_XFBIN OUT_EFFECT_DIR   (the hits and the Stand flashes)
  python3 -I tools/yuya_fx.py drop-lines IN_EFFECT_BIN OUT_EFFECT_BIN

hits-redo (report 2026-12-19): a built bank's seven hit sets (PtcYuyaHit* / PtcYuyaInk*) made again in place from
hit_pieces (the heavy ring as ASBR's thin line: the "yellow dial" fix), the textures nobody uses then dropped; only the
.ptcl is written (the efc, the set indices and the shaders unchanged). drop-lines: every Smash AttackLine (0x100008D)
taken out of an effect.bin (hitfx does it too now; ASBR draws no swing line).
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
TEMPLATE_ALPHA = ('PtcRosettaAttackFlash1', 'flare1_apha1')  # camera billboard, BC4, alpha blend (shader 3)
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
# Report 2026-12-19 (docs/asbr-particle-code.md, the records read from ASBR's code): the old reading's sizes, times and
# fades were wrong. Now, per piece: `scale` = its HALF size in Smash units at ASBR's scale 1 (cm / 10; the flashes
# measure at 0.95 - 1.0 in the clips, not standAuraScale's 0.8), drawn at FLASH_CALL (tico.c calls them at his size
# 1.15: divided out, so they keep ASBR's size against Yuya); eft's quad is +-0.5 (cross_f 0x04A66B9C), so its scale is
# the full width: 2 x the half size. `smid` / `cmid` / `asec`: the scale / colour / alpha keys' middle times (curves
# piecewise linear through them); `delay`: the spawn frame (ASBR's 33 ms = 2 frames); alpha keys are the records' with
# their own fades folded in, ring / shock / lines cut at the life's end at alpha 1 (no FADE_TAIL); `blend` 1 additive,
# 0 alpha blend, 'cut' no blend cut by the texture's alpha (eft: alpha blend over a 0 / 1 texture)
STAND_AURA = 0.8         # 4hws01_constParam standAuraScale: NOT applied (the clips measure 0.95 - 1.0: doc section 4)
FLASH_CALL = 1.15        # the size tico.c / yuya.c call the flashes at (his size)
BILL = 2.0 / FLASH_CALL  # full width per unit of half size, at that call
RING_OUT = 0.98          # the ring's outer radius in its texture (of the half size)
RING_LINE = 0.9918       # its inner radius, of the outer (doc section 5: a line about 1 cm wide, not a band)
RING_TEX_FLASH = 512     # a line that thin needs the texels
SLICES = 3
# a billboard's UV track: (V offset, V scale) at its samples, one every 2 game frames (the doc: one an ASBR frame;
# the first build took 4), held at the last
UV_RING20 = [(-0.075 * i, 1.0) for i in range(11)]                                 # ecmn_bd_hitsimblering20f_00
UV_RING10 = [(-0.75 + 0.0966 * i, 1.0) for i in range(6)]                          # ecmn_bd_hitsimblering10f_00
UV_SHOCK = [(0.0, 1.0), (0.133, 2.17), (0.267, 2.92), (0.4, 3.36), (0.533, 3.58), (0.667, 3.75), (0.8, 4.0)]  # shock00
FLAME_FAN = 9.13 * 1.5   # the flame fan's reach (mesh y 0.26 - 9.13 units) x its size factor's mean (1 + rand[0, 1))
LINE_K = 1.5             # the black lines' size factor's mean (1 + rand[0, 1))
STAND_ON = [
    dict(kind=RING, life=24, delay=2, base=BILL, scale=tuple(r / RING_OUT for r in (12.86, 14.14, 15.43)), smid=0.477,
         uv=UV_RING20, slices=6, colour=((1, 1, 1), (0.918, 0.875, 0.705), (0.749, 0.728, 0.162)), cmid=0.545,
         alpha=(1.0, 1.0, 1.0), asec=(0.5, 1.0), blend='cut'),
    dict(kind=GLOW, life=12, delay=2, base=BILL, scale=(9.0, 12.0, 15.0), smid=0.477,
         colour=((0.851, 0.911, 1.0), (0.851, 0.911, 1.0), (0.839, 0.902, 1.0)), cmid=0.5,
         alpha=(0.518, 0.155, 0.0), asec=(0.7, 0.7), blend=1),     # 0.518 -> 0 x the fade over the last 30 %
    dict(kind=SHOCK, life=16, delay=2, base=BILL, scale=((10.6, 12.3), (12.8, 14.8), (14.9, 17.2)), smid=0.477,
         uv=UV_SHOCK, colour=((0.792,) * 3, (0.8,) * 3, (0.8,) * 3), cmid=0.545, alpha=(1.0, 1.0, 1.0), asec=(0.5, 1.0),
         blend=0),
    dict(kind=FLAME, life=15, delay=2, base=BILL, scale=tuple(FLAME_FAN * k for k in (0.5, 1.0, 1.5)), smid=0.456,
         count=4, colour=((0.988, 0.702, 0.09),) * 3, cmid=0.6, alpha=(0.432, 0.423, 0.0), asec=(0.6, 0.6), blend=1),
    dict(kind=LINES, life=8, delay=2, emit=11, base=BILL,
         scale=tuple((x * LINE_K, y * LINE_K) for x, y in ((0.71, 3.82), (0.89, 5.73), (1.07, 7.65))), smid=0.477,
         count=8, colour=((0, 0, 0),) * 3, cmid=0.5, alpha=(1.0, 1.0, 1.0), asec=(0.5, 1.0), blend=0, radius=5.6),
]
STAND_OFF = [
    dict(kind=RING, life=20, delay=3, base=BILL, scale=tuple(r / RING_OUT for r in (16.07, 9.64, 3.21)), smid=0.408,
         uv=UV_RING10, slices=6, colour=((1, 1, 1), (0.918,) * 3, (1, 1, 1)), cmid=0.545, alpha=(1.0, 1.0, 1.0),
         asec=(0.5, 1.0), blend='cut'),
    dict(kind=GLOW, life=16, delay=2, base=BILL, scale=(15.0, 12.0, 1.5), smid=0.477,
         colour=((1.0, 0.949, 0.369), (0.949, 1.0, 0.404), (0.973, 1.0, 0.847)), cmid=0.755,
         alpha=(0.06, 0.261, 0.0), asec=(0.755, 0.755), blend=1),
    dict(kind=SHOCK, life=16, delay=14, base=BILL, scale=((4.25, 4.92), (5.31, 6.15), (6.38, 7.38)), smid=0.477,
         uv=UV_SHOCK, colour=((0.792,) * 3, (0.8,) * 3, (0.8,) * 3), cmid=0.545, alpha=(1.0, 1.0, 1.0), asec=(0.5, 1.0),
         blend=0),
    dict(kind=FLAME, life=15, delay=2, base=BILL, scale=tuple(FLAME_FAN * k for k in (1.0, 0.6, 0.2)), smid=0.459,
         count=5, colour=((0.988, 0.702, 0.09),) * 3, cmid=0.218, alpha=(0.494, 0.486, 0.0), asec=(0.218, 0.218),
         blend=1),
    dict(kind=LINES, life=8, delay=5, emit=12, base=BILL,
         scale=tuple((x * LINE_K, y * LINE_K) for x, y in ((0.71, 3.82), (0.89, 5.73), (1.07, 7.65))), smid=0.477,
         count=8, colour=((0, 0, 0),) * 3, cmid=0.5, alpha=(1.0, 1.0, 1.0), asec=(0.5, 1.0), blend=0, radius=5.6),
]
# ecmn_stand_rush00 (spawned on the player, trall / spine1, without standAuraScale: base 10). Its billboards' UV
# tracks (11 samples, one every 2 ASBR frames): bd_shock00 the shock's (UV_SHOCK); bd_hitsimble08 wave01 at U scale 3,
# V offset 0 -> -1; bd_add_ring00 hitring00, V offset 0 -> -0.75. The first build drew all three unscrolled.
UV_RUSH_WAVE = [(-0.1 * i, 1.0) for i in range(11)]
UV_RUSH_RING = [(-0.075 * i, 1.0) for i in range(11)]
STAND_RUSH = [
    dict(kind=STREAK, life=20, base=(20.0, 30.0), scale=((0.1, 1.0), (0.1, 0.5), (0.1, 0.1)), count=8,
         colour=((0.961,) * 3, (1, 1, 1), (1, 1, 1)), alpha=(1.0, 1.0, 0.0)),
    # doc section 5 (report 2026-12-19): half sizes at scale 1, life 20 - 30 (25), alpha 1 -> 0 from 0.625
    dict(kind=SHOCK, life=25, base=2.0, scale=((8.0, 9.2), (10.6, 12.3), (13.3, 15.4)), smid=0.407, uv=UV_SHOCK,
         colour=((1, 1, 1),) * 3, alpha=(1.0, 1.0, 0.0), asec=(0.625, 0.625), blend=0),
    dict(kind=WAVE, life=25, base=2.0, scale=(11.9, 14.8, 17.8), smid=0.407, uv=UV_RUSH_WAVE,
         colour=((1, 1, 1),) * 3, alpha=(0.821, 0.8, 0.0), asec=(0.625, 0.625), blend=0),
    dict(kind=RING, life=20, base=2.0, scale=tuple(r / RING_OUT for r in (12.86, 14.14, 15.43)), smid=0.477,
         uv=UV_RUSH_RING, colour=((1, 1, 1), (0.918,) * 3, (0.749,) * 3), cmid=0.545, alpha=(1.0, 1.0, 1.0),
         asec=(0.5, 1.0), blend=1),
]

# ---------------------------------------------------------------- the hit effects (ecmn_common_hit00 - 03)
# ASBR's hit effect by the attack's damage block (4fgm01prm / 4hws01prm, +0x5C: 6 hit00 light, 7 hit01 medium, 8
# hit02 heavy, 9 hit03 the rushes' hits). Here by the hitbox: SFXLevel 0 / 1 / 2 -> L / M / H, a set-knockback hit
# (FKB > 0: the rapid hits ASBR plays hit03 on) -> RUSH. Each strength is two sets (an eft set holds 16 emitters at
# most): PtcYuyaHit* (the glow, the star, sparks, spikes) and PtcYuyaInk* (the black ink and splash flipbooks, the
# grey shock). Every value is the record's (ecmn.xfbin nuccChunkParticle: its node table gives each record's
# billboard / model; fighters/yuya/README.md "Effects from ASBR's data"): life x 2 (30 fps), scale keys (x, y), colour keys
# x the texture's own colour (its alpha-weighted mean: the template draws a BC4 shape in the particle's colour), alpha
# keys. A billboard's UV track picks a flipbook cell (splash00 / splash04 / ink03: 4 x 4 cells over the life,
# smoke_line00 4 x 2, hit_effect00's 2 x 2 star atlas white / yellow / orange / red) or scrolls a ring: drawn as
# slices (emitters one after another, each with its cell baked). The model pieces (ptcl_hitsimble12: the 3D spike
# star hitsimble13 with spark05 sliding along it; ptcl_line01: the line fan) are baked to front-view textures.
HIT_L, HIT_M, HIT_H, HIT_RUSH = 'L', 'M', 'H', 'R'
HIT_SIZE = 0.5           # the scripts' call size (Graphic_Effect2 Size), kept so no script changes
HIT_CALL = 1.1           # ASBR's hit call scale as measured (doc section 4: about 1.1 - 1.2 in 4744c405; not in the data)
HIT_BILL = 2.0 * HIT_CALL / HIT_SIZE  # report 2026-12-19: a default piece's scale keys are its HALF sizes in units at
#                          ASBR's scale 1 (doc section 6: the +-15 cm pieces 1.5 x the key); eft's quad is +-0.5, so the
#                          full width is 2 x that, x HIT_CALL, / the call's HIT_SIZE. (The first build's 10 x 0.5 drew
#                          5 x the key wide: 1.5 x too big.) Pieces with their own base (the models baked to textures:
#                          star13, the sparks, line01) keep it: their sizes are open (doc "Still open")
HIT_SLICES = 3           # a flipbook drawn as this many cells
HIT_STAR_BASE = 40.0     # the spike star (hitsimble13 baked: its texture's half is 135 cm): 27 fitted to clip e3 before;
#                          1.5x that for the clips' bigger yellow stars (the data's 135 cm x key x 1.1 would be ~59)
HIT_YELLOW = (1.0, 0.85, 0.3)   # the sparks / line fan (spark05: orange as its mean; the clips' streaks yellow)
TEX_TINT = {'ecmn_spark05': (0.914, 0.533, 0.165), 'ecmn_spark06': (0.882, 0.412, 0.043),
            'ecmn_smoke_line00': (0.855, 0.855, 0.855)}         # alpha-weighted means (textures: #E9882A etc.)
STAR05_CELLS = 4         # bd_hitsimble05: hit_effect00's 2 x 2 cells, one a sample (4 samples over the life)
# The heavy hit's ring (bd_hitsimblering40f_00, report 2026-12-19). ASBR draws it as a thin line, white -> gold ->
# orange, about 1.5 x a fighter's height across at its start and 1.8 x at its end, broken into arcs over its last third
# (clip e3 2.87 - 3.24 s). The first build wrapped hitring00 (a strip of spikes over white) round a band from 0.55 to
# 0.98 of the half size: a thick ring of teeth, at about half that size, held 40 frames (the "yellow dial" of the
# report). The band and the base are fitted to the clip (ASBR's ring width and call scale are not in the data read):
# Report 2026-12-19 (doc sections 5 / 6): the record's radius is 6.43 x the key (12.86 -> 16.07 @0.47 -> 19.29 at keys
# 2 -> 2.5 -> 3) x HIT_CALL; a line (RING_LINE of RING_OUT), cut by the texture's alpha (no blend)
RING_BASE = 6.43 * HIT_CALL * 2.0 / RING_OUT / HIT_SIZE   # full width per key at the call
RING_TEX = 512             # its texture (the line is under 1 % of the radius)
RING_SLICES = 3            # its V scroll in three steps (the heavy flash set is then 16 emitters, eft's most)
RING_V = -0.756            # the billboard's V offset at its life's end (21 samples of -0.0378: ecmn.xfbin's track)


def _k(a, b, c):
    return (a, b, c)


def hit_pieces(level):
    """(flash pieces, ink pieces) for a strength: the records of ecmn_common_hit00 (L) / 01 (M) / 02 (H) / 03 (R).
    A piece: kind 'bb' (a camera billboard) or 'dir' (directional), tex (a hit_texture key; a list: one a slice),
    life (game frames), scale keys ((x, y) x 3), colour (rgb x 3), alpha (x 3), blend (1 add, 0 alpha), count,
    radius (an emission circle, units), speed (units a frame, outward), spin (a random turn)"""
    g = {HIT_L: 1, HIT_M: 2, HIT_H: 3, HIT_RUSH: 1}[level]
    # report 2026-12-19 (the coordinator's review of the compare): ASBR's hits read as bright yellow / white stars with
    # long yellow streaks (clips e3, 4744c405), brighter and bigger than the records drawn as eft draws them (ASBR adds
    # glare / bloom; its spark textures' orange means came out orange here). The clips win: the glow's colour keys
    # whitened toward its core, the star, sparks, spikes and line fan yellow (HIT_YELLOW) and additive (the spikes'
    # material is dst 177, alpha blend: drawn additive as the clips show), the star 1.5x, the long spikes half
    y_star = ((1.0, 0.95, 0.55), (1.0, 0.8, 0.2), (1.0, 0.6, 0.08))
    # report 2026-12-19: half sizes in units (doc section 6), middle times from the records
    glow_s = {1: _k(1.5, 3.75, 6), 2: _k(3, 6, 9), 3: _k(4.5, 7.5, 10.5)}[g]
    glow_a = {HIT_L: 0.66, HIT_M: 0.562, HIT_H: 0.546, HIT_RUSH: 0.66}[level]
    glow_t = {HIT_L: 0.27, HIT_M: 0.34, HIT_H: 0.26, HIT_RUSH: 0.27}[level]
    flash = [
        # bd_add_particle00: particle01's falloff (UV scale 2, mirrored), the orange glow; its fade-out over the last 30 %
        # folded into the last key's ramp
        dict(kind='bb', tex='glow', life=16, scale=[(v, v) for v in glow_s], smid=0.48,
             colour=((1, .9, .55), (1, .75, .25), (1, .8, .15)), cmid=glow_t, alpha=(1.0, glow_a, 0.0),
             asec=(glow_t, glow_t), blend=1),
        # ptcl_hitsimble12: hitsimble13's spikes, spark05 sliding out along them (7 frames: 14), x 0.7 (L / R) or 1
        dict(kind='bb', tex=['star13_%d' % k for k in range(HIT_SLICES)], life=14, base=HIT_STAR_BASE,
             scale=[(0.7 if level in (HIT_L, HIT_RUSH) else 1.0,) * 2] * 3, colour=y_star,
             alpha=(1.0, 1.0, 1.0), blend=1, count=2 if level == HIT_H else 1),
        # particle03: spark05 streaks (the 5.4 x 30 cm model), speed 20 cm an ASBR frame
        dict(kind='dir', tex='spark05', life={1: 20, 2: 16, 3: 16}[g], base=(0.54, 3.0), delay=2,
             scale={1: ((0.7, 4), (0.4, 2), (0, 0)), 2: ((1.5, 4), (0.75, 2), (0, 0)),
                    3: ((2, 5), (1, 5), (0, 0))}[g],
             colour=(HIT_YELLOW,) * 3, alpha=(1.0, 1.0, 0.0), blend=1, speed=1.0,
             count={HIT_L: 2, HIT_M: 2, HIT_H: 3, HIT_RUSH: 1}[level]),
        # bd_hitsimble06: spark06's spikes, yellow, additive (above); x (1 + rand) as its mean 1.5 across, its least
        # (1) along: at 1.5 the heavy spikes reached ~26 units, the clips' streaks 13 - 17
        dict(kind='bb', tex='spark06', life=12, smid=0.47,
             scale=[(1.5 * k[0], k[1]) for k in {1: ((.75, 3.37), (1.0, 6.74), (1.25, 10.1)),
                                                         2: ((.75, 5.06), (1.0, 8.43), (1.25, 11.8)),
                                                         3: ((1.0, 8.4), (1.25, 15.2), (1.5, 21.9))}[g]],
             colour=y_star, alpha=(1.0, 1.0, 0.0), blend=1, count=1 if level == HIT_RUSH else 2),
        # bd_hitsimble05: hit_effect00's star, a cell a sample (white, yellow, orange, red), 3 ASBR frames: its first
        # key on the spawn frame only (middle time 0), then 1.2 -> 1.35 (L / R) or 3.75 -> 4.5
        dict(kind='bb', tex=['star05_%d' % k for k in range(STAR05_CELLS)], life=6, delay=2, smid=0.1,
             scale=[(v, v) for v in {1: (4.5, 1.2, 1.35), 2: (7.5, 3.75, 4.5), 3: (10.5, 3.75, 4.5)}[g]],
             colour=('cell',) * 3, alpha=(1.0, 1.0, 0.76), blend=0),
    ]
    ink = [
        # bd_splash00: the black splash flipbook (4 x 4 over 15 ASBR frames)
        dict(kind='bb', tex=['splash00_%d' % k for k in range(HIT_SLICES)], life=30, delay=4,
             scale=[(v, v) for v in ((3, 3.3, 3.6) if g == 1 else (3.75, 4.05, 4.35))],
             colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 1.0), blend=0),
    ]
    if level == HIT_RUSH:
        return ink + flash, []          # one set: the ink's emitters first, the flash drawn over them (as hit_effect_cmds)
    if g >= 2:
        flash += [
            # hitsimble13 (the record with x 0.2 - 0.4, y 3 - 5): long thin spikes, spark06
            # (the data's 25.3 -> 42.1 halves reach past the clips' streaks, about a fighter's height: halved)
            dict(kind='bb', tex='spark06', life=12, smid=0.47, scale=((.5, 12.6), (.75, 16.9), (1.0, 21.0)),
                 colour=y_star, alpha=(1.0, 1.0, 0.0), blend=1, count=3 if g == 3 else 2),
            # bd_hitsimble07: the smoke as a soft white puff (smoke_puff: the flat quad showed the cell's edges as a
            # square), half 8 -> 10 units as the clips' burst (the data's 17.7 -> 20.1 is the quad's, not the smoke's)
            dict(kind='bb', tex='smoke', life=16, delay=2, scale=[(v, v) for v in (8.0, 9.0, 10.0)],
                 colour=((0.95, 0.95, 0.95),) * 3, alpha=(0.75, 0.6, 0.0), asec=(0.5, 0.7), blend=0),
        ]
    if g == 3:
        flash += [
            # bd_hitsimblering40f_00: hitring00 scrolled (V -0.038 a sample), white -> gold -> orange: a thin ring
            # (RING_BAND) that breaks into arcs as the scroll leaves only the texture's spikes (report 2026-12-19:
            # the thick toothed band drawn before was the "yellow dial")
            dict(kind='bb', tex=['ring40_%d' % k for k in range(RING_SLICES)], life=40, base=RING_BASE,
                 scale=[(v, v) for v in (2, 2.5, 3)], smid=0.47,
                 colour=((1, 1, 1), (1, .851, .157), (.906, .467, 0)), cmid=0.18, alpha=(1.0, 1.0, 1.0),
                 asec=(0.5, 1.0), blend=0),
            # ptcl_line01: the line fan (spark05), 6 turned at random, x 3 -> 2.5 -> 3
            dict(kind='bb', tex='line01', life=20, base=8.7, scale=[(v, v) for v in (3, 2.5, 3)],
                 colour=(HIT_YELLOW,) * 3, alpha=(1.0, 1.0, 1.0), blend=1, count=6),
        ]
    n_ink = {1: 1, 2: 2, 3: 3}[g]
    ink += [
        # bd_ink00 - 03: ink00's four splats (two drawn), black, scattered (+0x24: 0.5 m)
        dict(kind='bb', tex='ink00_0', life=7 if g == 1 else 8, delay=4, scale=[(v, v) for v in (.94, 1.01, 1.13)],
             colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 0.0), blend=0, count=n_ink, radius={1: 3.0, 2: 5.0, 3: 8.0}[g]),
        dict(kind='bb', tex='ink00_3', life=7 if g == 1 else 8, delay=4, scale=[(v, v) for v in (.94, 1.01, 1.13)],
             colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 0.0), blend=0, count=n_ink, radius={1: 3.0, 2: 5.0, 3: 8.0}[g]),
        # bd_ink06: ink03's black flipbook x wave01 (its second texture, scrolled U 0 -> 1)
        dict(kind='bb', tex=['ink06_%d' % k for k in range(HIT_SLICES)], life=32, delay=4,
             scale=[(1.5 * v * (1 if g == 1 else 1.5), 5.0 * v * (1 if g == 1 else 1.5)) for v in (1, 1.2, 1.4)],
             colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 0.0), blend=0),
        # bd_splash04: the black splash flipbook
        dict(kind='bb', tex=['splash04_%d' % k for k in range(HIT_SLICES)], life=32, delay=4,
             scale=[(1.14 * 1.75 * v, 2.15 * 1.75 * v) for v in ((1, 1.2, 1.4) if g == 1 else (1.5, 1.8, 2.1))],
             colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 0.0), blend=0),
    ]
    if g >= 2:
        ink += [
            # bd_ink04: ink01's thin splatter, black
            dict(kind='bb', tex='ink01', life=15, delay=4, scale=[(v, v) for v in (2.25, 1.8, 2.1)],
                 colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 0.0), blend=0, count=2, radius=8.0),
            # bd_shock00 (grey .937 -> .8): the shock's UV track; x (1 + 0.5 rand): its mean 1.25
            dict(kind='bb', tex=['hshock_%d' % k for k in range(2)], life=16, delay=2,
                 scale=[tuple(1.25 * v for v in k) for k in ((8.5, 9.8), (9.55, 11.05), (10.6, 12.3))],
                 colour=((.937,) * 3, (.918,) * 3, (.8,) * 3), alpha=(1.0, 1.0, 1.0), asec=(0.5, 1.0), blend=0),
        ]
    if g == 3:
        # bd_splash01: a black splash thrown out (speed 6 cm an ASBR frame)
        ink.append(dict(kind='bb', tex='splash01', life=12, scale=[(v, v) for v in (1, 1.2, 1.4)],
                        colour=((0, 0, 0),) * 3, alpha=(1.0, 1.0, 0.0), blend=0, speed=0.3))
    return flash, ink


HIT_TEXTURES = ('ecmn_particle01', 'ecmn_spark05', 'ecmn_spark06', 'ecmn_hit_effect00', 'ecmn_splash00',
                'ecmn_splash01', 'ecmn_splash04', 'ecmn_ink00', 'ecmn_ink01', 'ecmn_ink03', 'ecmn_wave01',
                'ecmn_shock00', 'ecmn_smoke_line00', 'ecmn_hitring00')


def cell(arr, cols, rows, k):
    """flipbook cell k (row-major from the top left) of arr [h, w(, c)]"""
    h, w = arr.shape[:2]
    ch, cw = h // rows, w // cols
    r, c = divmod(k, cols)
    return arr[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]


def alpha_of(img):
    return np.asarray(img, np.float64)[..., 3] / 255.0


def mean_tint(img):
    a = np.asarray(img, np.float64)
    w = a[..., 3:4] / 255.0
    return tuple(float(x) for x in (a[..., :3] * w).sum((0, 1)) / max(w.sum(), 1e-6) / 255.0)


def raster(pos, uv, faces, tex, uvo=(0.0, 0.0), uvs=(1.0, 1.0), size=128, extent=None, wrap=True):
    """a model's front view (x, y; its own units) as intensity: each triangle filled with the texture at its pixels' UV
    (x uvs + uvo, wrapped; wrap False: clamped to the texture's edge), the layers added (an additive model) and
    clipped to 1. extent: the half size drawn"""
    pos = np.asarray(pos, float)
    ext = extent or float(np.abs(pos[:, :2]).max())
    xy = (pos[:, :2] / ext * 0.5 + 0.5) * (size - 1)
    xy[:, 1] = (size - 1) - xy[:, 1]
    out = np.zeros((size, size))
    for f in np.asarray(faces).reshape(-1, 3):
        a, b, c = xy[f]
        x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0])))), int(min(size - 1, np.ceil(max(a[0], b[0], c[0]))))
        y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1])))), int(min(size - 1, np.ceil(max(a[1], b[1], c[1]))))
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9:
            continue
        l1 = ((b[1] - c[1]) * (xx - c[0]) + (c[0] - b[0]) * (yy - c[1])) / d
        l2 = ((c[1] - a[1]) * (xx - c[0]) + (a[0] - c[0]) * (yy - c[1])) / d
        l3 = 1 - l1 - l2
        m = (l1 >= -0.01) & (l2 >= -0.01) & (l3 >= -0.01)
        if not m.any():
            continue
        u = (l1 * uv[f[0], 0] + l2 * uv[f[1], 0] + l3 * uv[f[2], 0]) * uvs[0] + uvo[0]
        v = (l1 * uv[f[0], 1] + l2 * uv[f[1], 1] + l3 * uv[f[2], 1]) * uvs[1] + uvo[1]
        if wrap:
            val = bilinear(tex, u % 1.0, v % 1.0)
        else:
            val = bilinear(tex, np.clip(u, 0.0, 1.0 - 0.5 / tex.shape[1]), np.clip(v, 0.0, 1.0))
        out[yy[m], xx[m]] += val[m]
    return np.clip(out, 0.0, 1.0)


def ecmn_mesh(xf, clump):
    import xfbin as X
    for cl in xf.clumps():
        if cl['name'] == clump:
            for m in X.all_models(cl):
                if m.type == 'nuccChunkModel' and m.data:
                    me = m.parsed()['nud']['groups'][0]['meshes'][0]
                    return (np.asarray(me['pos'], float)[:, :3], np.asarray(me['uv'][0], float),
                            np.asarray(me['faces']).reshape(-1, 3))
    raise KeyError(clump)


def hit_textures(xfbin_path):
    """{key: intensity [h, w]} the hit pieces' textures, {key: rgb} the star cells' colours"""
    import xfbin as X
    tex = asbr_textures(xfbin_path, HIT_TEXTURES)
    xf = X.load(xfbin_path)
    out, tint = {}, {}
    out['glow'] = resize(mirror_quarter(intensity(tex['ecmn_particle01'])), 128, 128)
    out['spark05'] = resize(intensity(tex['ecmn_spark05']) / 0.85, 128, 32).clip(0, 1)
    out['spark06'] = resize(alpha_of(tex['ecmn_spark06']), 128, 64)
    for k in range(STAR05_CELLS):              # uvo (0, 0) (0.5, 0) (0, 0.5) (0.5, 0.5): row-major cells
        c = cell(np.asarray(tex['ecmn_hit_effect00']), 2, 2, k)
        out['star05_%d' % k] = resize(alpha_of(c), 128, 128)
        tint['star05_%d' % k] = mean_tint(c)
    for name, key in (('ecmn_splash00', 'splash00'), ('ecmn_splash04', 'splash04')):
        for k in range(HIT_SLICES):
            n = int((k + 0.5) * 16 / HIT_SLICES)
            out['%s_%d' % (key, k)] = resize(alpha_of(cell(np.asarray(tex[name]), 4, 4, n)), 128, 128)
    wave = alpha_of(tex['ecmn_wave01'])
    for k in range(HIT_SLICES):
        n = int((k + 0.5) * 16 / HIT_SLICES)
        ink = resize(alpha_of(cell(np.asarray(tex['ecmn_ink03']), 4, 4, n)), 64, 128)
        h, w = ink.shape
        yy, xx = np.mgrid[0:h, 0:w]
        # its second texture: wave01 at UV scale (1, 0.5), U offset n / 15 (the track's p)
        w2 = bilinear(wave, xx / float(w) + n / 15.0, yy / float(h) * 0.5 + 0.5)
        out['ink06_%d' % k] = resize(ink * w2, 128, 128)
    for q in (0, 3):
        out['ink00_%d' % q] = resize(alpha_of(cell(np.asarray(tex['ecmn_ink00']), 2, 2, q)), 64, 64)
    out['ink01'] = resize(alpha_of(tex['ecmn_ink01']), 128, 128)
    out['splash01'] = resize(alpha_of(tex['ecmn_splash01']), 64, 64)
    out['smoke'] = smoke_puff(intensity(cell(np.asarray(tex['ecmn_smoke_line00']), 4, 2, 4)) / 0.86)
    t = {k: intensity(v) for k, v in tex.items()}
    for k in range(2):
        out['hshock_%d' % k] = polar(t['ecmn_shock00'], 0.25, 0.98, soft=0.25,
                                     vmap=uv_at(dict(uv=UV_SHOCK, life=16), (k + 0.5) / 2))
    for k in range(RING_SLICES):
        out['ring40_%d' % k] = ring_line(t['ecmn_hitring00'], (RING_V * (k + 0.5) / RING_SLICES, 1.0), size=RING_TEX)
    # ptcl_hitsimble12 (7 ASBR frames): hitsimble13 with spark05 at UV offset (0 -> -1, -0.92 -> 0), UV scale
    # (1 -> 2, 1.8 -> 5) (its material curves 0, 1, 8, 9), the spikes' far half (z > 0) and near half together
    sp = intensity(tex['ecmn_spark05'])
    pos, uv, faces = ecmn_mesh(xf, 'ecmn_hitsimble13')
    for k in range(HIT_SLICES):
        f = (k + 0.5) / HIT_SLICES
        out['star13_%d' % k] = raster(pos, uv, faces, sp, uvo=(-f, -0.92 + 0.92 * f), uvs=(1 + f, 1.8 + 3.2 * f),
                                      extent=135.0)
    pos, uv, faces = ecmn_mesh(xf, 'ecmn_line01')
    out['line01'] = raster(pos, uv, faces, sp, uvo=(0.0, 0.0), uvs=(2.0, 1.0), extent=43.6)   # V offset's middle
    return out, tint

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
SOLE_Y = 0.5  # the sole prints' height over the ground (flat: 0.08 thick, +-0.3 tilted, at size 1; tico.c's side soles)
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


def smoke_puff(strip, size=128):
    """the heavy hits' smoke (bd_hitsimble07) as a soft round puff. ASBR draws smoke_line00's cell on that billboard's
    own +-59.2 cm mesh, whose UV layout isn't decoded; on eft's flat quad the cell (a streak along its left edge, cut
    at the cell's borders) showed as a grey smeared square (report 2026-12-19, the coordinator's review of the
    compare). Fitted to clips e3 / 4744c405 (a soft white burst): the streak wrapped round the centre (its bright
    side in, polar), over a soft disc, faded out well inside the quad (no edge)"""
    c = (size - 1) / 2.0
    y, x = np.mgrid[0:size, 0:size]
    r = np.hypot(x - c, y - c) / (size / 2.0)
    s = np.clip(strip / max(float(strip.max()), 1e-6), 0.0, 1.0)
    streaks = polar(s.T[:, ::-1], 0.0, 0.92, repeats=2, size=size)
    disc = np.exp(-(r / 0.45) ** 2)
    edge = np.clip((0.92 - r) / 0.35, 0.0, 1.0) ** 2
    out = (0.6 * disc + 0.8 * streaks) * edge
    return np.clip(out / max(float(out.max()), 1e-6), 0.0, 1.0)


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


def ring_line(strip, vmap=(0.0, 1.0), size=RING_TEX_FLASH, cut=0.5):
    """hitring00 as ASBR's ring draws it: a line from RING_LINE x RING_OUT to RING_OUT, its rows 0.958 - 1.0 shifted by
    the V offset, 0 / 1 at CUT (the alpha cut)"""
    line = polar(strip, RING_OUT * RING_LINE, RING_OUT, repeats=2, size=size, vmap=(0.958 + vmap[0], 0.042))
    return (line >= cut).astype(float)


def flame_fan(mask, strands, size=128):
    """the Stand flame's fan (ecmn_bd_stand_aura00 / 01's mesh) on a square texture centred on its pivot (y up)"""
    c = (size - 1) / 2.0
    y, x = np.mgrid[0:size, 0:size]
    fx, fy = (x - c) / (size / 2.0), (c - y) / (size / 2.0)
    w = 0.866 * np.clip(fy, 1e-3, 1.0)
    u = 0.5 + fx / (2.0 * w)
    v = np.clip((fy - 0.028) / (1.0 - 0.028), 0.0, 1.0)
    inside = (fy >= 0.028) & (fy <= 1.0) & (np.abs(fx) <= w)
    st = strands / max(strands.max(), 1e-6)
    val = bilinear(mask, u, 1.0 - v) * (0.5 + 0.5 * bilinear(st, 3.0 * u, 0.44 + 0.25 * v))
    edge = np.clip((1.0 - np.abs(2.0 * u - 1.0)) / 0.3, 0.0, 1.0)      # soft sides
    return np.where(inside, val * edge, 0.0)


def piece_textures(tex, vmap=(0.0, 1.0)):
    """the pieces' textures (intensity 0..1) from ASBR's; vmap: the ring's / shock's UV (offset, scale) at a moment"""
    t = {k: intensity(v) for k, v in tex.items()}
    return {
        # report 2026-12-19 (doc section 5): a line, inner radius 0.9918 of the outer, hitring00's rows v 0.958 - 1.0
        # (+ the V offset) across it, cut by the texture's alpha (no blend): 0 / 1
        RING: ring_line(t['ecmn_hitring00'], vmap),
        WAVE: polar(t['ecmn_wave01'], 0.45, 0.98, repeats=3, vmap=vmap),      # bd_hitsimble08: U scale 3
        SHOCK: polar(t['ecmn_shock00'], 0.25, 0.98, repeats=1, soft=0.25, vmap=vmap),
        # ecmn_bd_stand_aura00 / 01: ecmn_stand_aura04 (the strands) x ecmn_stand_aura02 (the flame mask: the first
        # build took aura01, the aura's), UV scale (3, 0.25) from V 0.44 (the scroll over its 5 frames negligible)
        # report 2026-12-19 (doc section 5): a fan from the centre up (mesh x +-7.91, y 0.26 - 9.13 units: x +-0.866,
        # y 0.028 - 1 of the half size), turned at random about the view axis; the mask aura02 over it, the strands
        # aura04 at UV scale (3, 0.25) from V 0.44 (was: a whole disc, three lobes)
        FLAME: flame_fan(t['ecmn_stand_aura02'], t['ecmn_stand_aura04']),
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
    """(a0, a1, a2, section 1, section 2) as drawn: the record's keys and middle time (asec), its own fades folded in
    (report 2026-12-19: no added fade; a piece without asec: 0.5)"""
    a0, a1, a2 = piece['alpha']
    s1, s2 = piece.get('asec', (0.5, 0.5))
    return a0, a1, a2, s1, s2


def slices(piece):
    """[(t0, t1)] the parts of the life drawn by separate emitters (a scrolled billboard: SLICES; else one)"""
    if not piece.get('uv'):
        return [(0.0, 1.0)]
    n = piece.get('slices', SLICES)
    return [(k / float(n), (k + 1) / float(n)) for k in range(n)]


def uv_at(piece, t):
    """the billboard's UV (V offset, V scale) at T of the piece's life (a sample every 2 game frames: one an ASBR
    frame, report 2026-12-19; held at the last)"""
    tr = piece['uv']
    x = min(t * piece['life'] / 2.0, len(tr) - 1.0)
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
    start += piece.get('delay', 0)
    span = piece.get('emit', 1)          # frames it emits over (the black lines: 40 a second), count spread over them
    p.set_field(em, 'ptcl_life', life)
    p.set_field(em, 'ptcl_life_random', 0)
    p.set_field(em, 'one_time', 1)
    p.set_field(em, 'emit_start', start)
    p.set_field(em, 'end_frame', start + span)
    p.set_field(em, 'emit_rate', float(piece.get('count', 1)) / span)
    p.set_field(em, 'emit_rate_random', 0)
    p.set_key_anims(em, [])
    p.set_field(em, 'gravity', [0.0, 0.0, 0.0])
    p.set_field(em, 'air_resistance', 1.0)
    p.set_field(em, 'init_velocity_random', 0.0)
    smid = piece.get('smid', 0.5)
    if kind == STREAK:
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
        # half sizes (x, y) at the keys -> eft's full width (base x the half size); the record's middle time: whole,
        # its keys and sections; a slice, the curve sampled at its start / middle / end
        b = piece['base']
        sk = [np.broadcast_to(np.asarray(k, float), (2,)) for k in piece['scale']]
        if whole:
            ks, sec = sk, (int(round(smid * 100)),) * 2
        else:
            ks = [np.asarray(curve3(sk, t, smid, smid), float) for t in (t0, (t0 + t1) / 2, t1)]
            sec = (50, 50)
        r0 = np.maximum(ks[0], 1e-3)
        three_keys(p, em, 'scale', [k / r0 for k in ks], sec)
        p.set_field(em, 'scale', [float(b * r0[0]), float(b * r0[1])])
        r = piece.get('radius', 0.0)
        if r:
            # scattered in the screen's plane (the call's XY): a circle volume (XZ) turned by X 90 degrees, unmoving
            p.set_field(em, 'volume_type', 3)
            p.set_field(em, 'volume_radius', [r, 0.0, r])
            p.set_emitter_srt(em, (1, 1, 1), (math.pi / 2, 0, 0), (0, 0, 0))
        else:
            p.set_field(em, 'volume_type', 0)
            p.set_emitter_srt(em, (1, 1, 1), (0, 0, 0), (0, 0, 0))
        p.set_field(em, 'figure_velocity', 0.0)
        p.set_field(em, 'emitter_velocity', 0.0)
        bl = piece.get('blend', 1)
        p.set_field(em, 'blend_type', 1 if bl == 1 else 0)      # 'cut': alpha blend over a 0 / 1 texture
        # turned at random (ASBR: every axis), but a sliced piece's parts alike (one piece: unturned); the lines
        # upright (no rotation)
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
    p.set_field(em, 'alpha_section2', float(max(s2, s1)))
    cmid = piece.get('cmid', 0.5)
    if whole:
        keys = [tuple(float(x) for x in c) + (1.0,) for c in piece['colour']]
        csec = int(round(cmid * 100))
    else:
        keys = [tuple(float(x) for x in curve3(piece['colour'], t, cmid, cmid)) + (1.0,)
                for t in (t0, (t0 + t1) / 2, t1)]
        csec = 50
    p.set_color_keys(em, 0, keys, typ=2)
    p.set_color_keys(em, 1, [keys[0]], typ=0)          # combiner 2's colour 1 (the shape's falloff): the first key
    for n, s in ((1, 0), (2, csec), (3, 100)):
        p.set_field(em, 'color_section%d' % n, [s, s])
    p.set_field(em, 'color_scale', 1.0)
    p.set_texture(em, 0, as_bc4(texture))
    return em


def hit_emitter(p, tmpl, pc, texture, k=0, n=1, tint=None):
    """a copy of the template made into hit piece PC (hit_pieces), or its slice k of n (an equal part of the life,
    emitted when the one before ends)"""
    em = bytearray(tmpl)
    life = pc['life']
    start, end = int(round(k * life / float(n))), int(round((k + 1) * life / float(n)))
    t0, t1 = k / float(n), (k + 1) / float(n)
    smid, cmid = pc.get('smid', 0.5), pc.get('cmid', 0.5)
    p.set_field(em, 'ptcl_life', max(1, end - start))
    p.set_field(em, 'ptcl_life_random', 0)
    p.set_field(em, 'one_time', 1)
    p.set_field(em, 'emit_start', start + pc.get('delay', 0))      # its spawn time: the records' 66 / 100 ms after the
    #                                                                glow's 33 ms (2 / 4 frames after the hit frame)
    p.set_field(em, 'end_frame', start + pc.get('delay', 0) + 1)
    p.set_field(em, 'emit_rate', float(pc.get('count', 1)))
    p.set_field(em, 'emit_rate_random', 0)
    p.set_key_anims(em, [])
    p.set_field(em, 'gravity', [0.0, 0.0, 0.0])
    p.set_field(em, 'air_resistance', 1.0)
    p.set_field(em, 'init_velocity_random', 0.0)
    p.set_field(em, 'emitter_velocity', 0.0)
    p.set_field(em, 'blend_type', pc['blend'])
    if n == 1:
        keys = [np.asarray(kk, float) for kk in pc['scale']]
        sec = (int(round(smid * 100)),) * 2
    else:
        keys = [np.asarray(curve3(pc['scale'], t, smid, smid), float) for t in (t0, (t0 + t1) / 2, t1)]
        sec = (50, 50)
    if pc['kind'] == 'dir':
        bw, bl = pc['base']
        p.set_field(em, 'scale', [bw, bl])
        three_keys(p, em, 'scale', keys, sec)
    else:
        b = pc.get('base', HIT_BILL)
        r0 = np.maximum(keys[0], 1e-3)
        three_keys(p, em, 'scale', [kk / r0 for kk in keys], sec)
        p.set_field(em, 'scale', [float(b * r0[0]), float(b * r0[1])])
    r = pc.get('radius', 0.0)
    if pc['kind'] == 'dir' or r or pc.get('speed'):
        # out from the middle in the screen's plane (the call's XY): a circle volume (XZ) turned by X 90 degrees
        p.set_field(em, 'volume_type', 3)
        p.set_field(em, 'volume_radius', [max(r, 0.5), 0.0, max(r, 0.5)])
        p.set_emitter_srt(em, (1, 1, 1), (math.pi / 2, 0, 0), (0, 0, 0))
    else:
        p.set_field(em, 'volume_type', 0)
        p.set_emitter_srt(em, (1, 1, 1), (0, 0, 0), (0, 0, 0))
    p.set_field(em, 'figure_velocity', float(pc.get('speed', 0.0)))
    spin = pc['kind'] == 'bb' and (n == 1 or str(pc['tex'][0]).startswith('star05'))
    p.set_field(em, 'rotation_random', [0.0, 0.0, 2 * math.pi if spin else 0.0])
    a0, a1, a2, s1, s2 = alpha_ramp(pc)
    if n > 1:
        a0, a1, a2 = (float(curve3((a0, a1, a2), t, s1, s2)) for t in (t0, (t0 + t1) / 2, t1))
        s1 = s2 = 0.5
    p.set_field(em, 'alpha_init', float(a0))
    p.set_field(em, 'alpha_diff21', float(a1 - a0))
    p.set_field(em, 'alpha_diff32', float(a2 - a1))
    p.set_field(em, 'alpha_section1', float(s1))
    p.set_field(em, 'alpha_section2', float(max(s2, s1)))
    csec = 50
    if pc['colour'][0] == 'cell':
        ck = [tuple(tint) + (1.0,)] * 3
    elif n == 1:
        ck = [tuple(float(x) for x in c) + (1.0,) for c in pc['colour']]
        csec = int(round(cmid * 100))
    else:
        ck = [tuple(float(x) for x in curve3(pc['colour'], t, cmid, cmid)) + (1.0,) for t in (t0, (t0 + t1) / 2, t1)]
    p.set_color_keys(em, 0, ck, typ=2)
    p.set_color_keys(em, 1, [ck[0]], typ=0)
    for m, s in ((1, 0), (2, csec), (3, 100)):
        p.set_field(em, 'color_section%d' % m, [s, s])
    p.set_field(em, 'color_scale', 1.0)
    p.set_texture(em, 0, as_bc4(texture))
    return em


ID_HITS = tuple(range(0x34A0030, 0x34A0037))      # HIT_SETS' entries, in order
HIT_SETS = ('PtcYuyaHitL', 'PtcYuyaHitM', 'PtcYuyaHitH', 'PtcYuyaHitRush', 'PtcYuyaInkL', 'PtcYuyaInkM',
            'PtcYuyaInkH')


def hit_set_emitters(p, ecmn, tmpl):
    """{set name: (emitters, emitter names)} the hit sets' emitters; tmpl: {'add', 'alpha', 'dir'} template emitters"""
    tex, tint = hit_textures(ecmn)
    out = {}
    for level in (HIT_L, HIT_M, HIT_H, HIT_RUSH):
        flash, ink = hit_pieces(level)
        for name, pieces in (('PtcYuyaHit' + {'R': 'Rush'}.get(level, level), flash), ('PtcYuyaInk' + level, ink)):
            if not pieces:
                continue
            ems, names = [], []
            for pc in pieces:
                texs = pc['tex'] if isinstance(pc['tex'], list) else [pc['tex']]
                t = tmpl['dir' if pc['kind'] == 'dir' else ('add' if pc['blend'] else 'alpha')]
                for k, key in enumerate(texs):
                    ems.append(hit_emitter(p, t, pc, tex[key], k, len(texs), tint.get(key)))
                    names.append(key)
            assert len(ems) <= 16, (name, len(ems))
            out[name] = (ems, names)
    assert sorted(out) == sorted(HIT_SETS), sorted(out)
    return out


def hit_sets(p, ecmn, tmpl):
    """the hit sets: {name: set index}; tmpl: {'add', 'alpha', 'dir'} template emitters"""
    return {name: p.new_set(name, ems, names) for name, (ems, names) in hit_set_emitters(p, ecmn, tmpl).items()}


def flash_set_emitters(p, ecmn, tmpl, keep):
    """{set name: (emitters, names)} the Stand on / off / rush flashes from STAND_ON / STAND_OFF / STAND_RUSH; keep:
    {set name: [(emitter bytes, name)]} emitters kept from the built set (the distortion)"""
    tex = asbr_textures(ecmn, ASBR_TEXTURES)
    pt = piece_textures(tex)
    out = {}
    for name, pieces in (('PtcYuyaStandOn', STAND_ON), ('PtcYuyaStandOff', STAND_OFF),
                         ('PtcYuyaStandRush', STAND_RUSH)):
        ems, names = [], []
        for pc in pieces:
            for k, part in enumerate(slices(pc)):
                t = pt[pc['kind']] if part == (0.0, 1.0) else \
                    piece_textures(tex, uv_at(pc, (part[0] + part[1]) / 2))[pc['kind']]
                ems.append(piece_emitter(p, tmpl['dir'] if pc['kind'] == STREAK else tmpl['add'], pc, t, part))
                names.append(pc['kind'] + ('' if part == (0.0, 1.0) else str(k)))
        for em, nm in keep.get(name, []):
            ems.append(bytearray(em))
            names.append(nm)
        assert len(ems) <= 16, (name, len(ems))
        out[name] = (ems, names)
    return out


def redo_flashes(in_dir, ecmn, out_dir, log=print):
    """a built bank with its hit sets AND its three Stand flashes made again in place (report 2026-12-19:
    docs/asbr-particle-code.md); the flashes keep their distortion emitter; the .efc and every other set unchanged"""
    return redo_hits(in_dir, ecmn, out_dir, log, flashes=True)


def redo_hits(in_dir, ecmn, out_dir, log=print, flashes=False):
    """a built bank (yuya.010d0000.ptcl in IN_DIR) with its seven hit sets' emitters made again from hit_pieces, in
    place: the sets keep their index and name, so the .efc and every other set are unchanged (report 2026-12-19: the
    heavy ring). The textures nothing points at any more are dropped. Only the .ptcl is written to OUT_DIR"""
    import ptcl as P
    stem = 'yuya.010d0000.ptcl'
    p = P.Ptcl(open(os.path.join(in_dir, stem), 'rb').read())
    shaders = p.shader_count()
    tmpl = {'add': p.emitter_bytes(*find_emitter(p, *TEMPLATE_GLOW)),
            'alpha': p.emitter_bytes(*find_emitter(p, *TEMPLATE_ALPHA)),
            'dir': p.emitter_bytes(*find_emitter(p, *TEMPLATE_LINE))}
    todo = dict(hit_set_emitters(p, ecmn, tmpl))
    if flashes:
        keep = {}
        for name in ('PtcYuyaStandOn', 'PtcYuyaStandOff'):
            si = p.find_set(name)
            keep[name] = [(p.emitter_bytes(si, k), 'distortion') for k, e in enumerate(p.sets[si]['emitters'])
                          if e['data'] is not None and p.emitter_name(e['data']) == 'distortion']
        todo.update(flash_set_emitters(p, ecmn, tmpl, keep))
    for name, (ems, names) in todo.items():
        si = p.find_set(name)
        new = []
        for k, em in enumerate(ems):
            em = bytearray(em)
            struct.pack_into('>I', em, 0x38, p.add_name(names[k]))
            new.append({'pos': 0, 'rt': (0, 0, 0), 'data': em})
        log('%s (set %d): %d -> %d emitters' % (name, si, len(p.sets[si]['emitters']), len(new)))
        p.sets[si]['emitters'] = new
    p.dirty_layout = True
    saved = p.drop_unused_textures()
    assert p.shader_count() == shaders and not p.validate(), p.validate()[:3]
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, stem), 'wb').write(p.build())
    log('hits-redo: %d sets, %d shaders, %d texture bytes dropped' % (len(p.sets), p.shader_count(), saved))
    return p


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
    """the Stand-off feet as ASBR draws them (report 2026-12-19, write_volley / write_soles): EffYuyaFootmark the
    neutral's kick volley, EffYuyaFootStomp the side's stomp volley, EffYuyaFootSole the down special's (and the
    side's landing) prints, glowing"""
    fm = foot_meshes(foot_xfbin)
    toes_forward(fm[FOOT_CLUMPS[0]] + [fm[FOOT_CLUMPS[1]][0], fm[FOOT_CLUMPS[2]][0]])
    return (write_volley('EffYuyaFootmark', VOLLEY_KICK, foot_xfbin, out_dir),
            write_soles(foot_xfbin, out_dir),
            write_volley('EffYuyaFootStomp', VOLLEY_STOMP, foot_xfbin, out_dir),
            write_drain_mark(foot_xfbin, out_dir))


# ---- the feet as ASBR draws them (report 2026-12-19: "the footprints for down special don't have a purple outline
# and glow, side special releases feet sideways like unangled neutral special rather than a group of diagonally
# descending feet. All of the footprints from neutral special and side special don't move as a group with layers of
# footprints, they just slide")
# ASBR's footprint bullets (4fgm_skl_spa03_bullet_l / m / h: the neutral; spa02_bullet: the side) play
# 4hws01_eff_foot03(_st) / foot02(_st) of 4fgm01eff1.xfbin: three bare feet (clump 4hws01leg1_l), each in a purple
# glow (clump 4hws01_eff_aura03: three crossed rings, vertex alpha 0 at 12.5 cm, 0.25 / 0.5 - 1 / 0.62 - 0.75 /
# 0.25 - 0.5 out to 50 cm, 0 there; material aura03 #7566E0 x aura04 #4947BC .. #4ACAFF, additive, glare 0.2) and a
# streak (clump 4hws01_eff_l_legline00, texture legline00, vertex colour mean (0.52, 0.41, 0.30), additive), flying
# together along the bullet's axis from 250 / 300 / 270 cm out (x, y 0 0 / 15 -5 / -15 20 cm aside: three layers) to
# 7 / 57 / 27 cm, 44 cm an ASBR frame over its last six frames (12 game frames). The feet's turn about that axis:
# 50 / 50 / 10 degrees (foot03's trall quaternions; foot02's are the same turns after a -90 turn about X: the side's
# feet come down sole first). Every bullet a volley; the clips show volleys one after another.
# Here: a volley is one model (its feet, rings and streaks laid out as ASBR's, in the volley's frame: +Z its way, +Y
# up off its way, the effect commands' turn as the prints': tico.c yy_pm_new), moved by tico.c along the way (op 0x17)
# while its model pops in, holds and fades. The feet are footmark00's three (ASBR's own footprint feet: the same
# foot, flattened, on its skin texture t_4hws01_eff_footmark00_d) at FOOT_SCALE. From the clips, approximated: the kick
# volley's soles toward the camera, toes up (leaning ahead by the turns), the stomp's soles down its way, toes
# ahead; the ring's size (ASBR's scale 0.13, 0.13, 0.32 of a 50 cm ring would sit inside the foot; drawn round each
# foot as the clips show, its 0.32 / 0.13 stretch along the way kept); the streaks (quads behind each foot, the
# legline texture and colour: ASBR's legline mesh stands across the way, the clips' streaks trail along it)
ID_FOOTSTOMP = 0x34A003E
VOLLEY_FLY = 10           # frames a volley flies (tico.c yy_fv_fly(); ASBR 12, shortened so the side's last volley
#                           lands within its 30 frames)
VOLLEY_LIFE, VOLLEY_POP, VOLLEY_FADE = 13, 2, 10   # one-shot: popped in over 2 frames, faded from frame 10 (ASBR's
#                                                     feet are hidden on its last two frames: the visibility track)
VOLLEY_LAYERS = ((0.0, 0.0, 250.0), (15.0, -5.0, 300.0), (-15.0, 20.0, 270.0))   # foot03 / foot02 trall starts (cm)
VOLLEY_TURNS = (49.6, 49.6, 10.3)                  # degrees about the way (the trall quaternions)
VOLLEY_MESH = (0, 1, 2)   # footmark00's meshes l_leg01, r_leg01, r_leg02 for the three feet
VOLLEY_TEX = (0x154AFA10, 0x154AFA11, 0x154AFA12)  # skin, glow, streak
GLOW_STRETCH = 0.32 / 0.13                         # aura03's scale along the way / across (foot0x's aura instances)
GLOW_PEAK = 28.0          # cm: the aura03 rings' brightest radius (alpha 1 at 25, 0.75 at 31.25)
GLOW_ACROSS = 0.35        # the ring's brightest radius across the way, x the foot's length (clips; approximated)
GLOW_GAIN = (1.5, 1.0)    # rgb, alpha: before 1219l (additive x 1.5: white over Smash's bright floors)
# 1219l ("Our footprint moves have a white aura and glow rather than a purple one"): ASBR draws these glows additive
# over its dark, teal stages, where they read violet; Smash's stages are bright (Smashville's floor: the user's clip),
# and violet added at 1.5x over them saturates to white. Every footprint glow (the rings: the volleys, the soles, the
# drain mark) and the foot flames are now ALPHA BLENDED (dst 1) in ASBR's own footprint glow colour, footprints01's
# record 1 (ecmn_bd_particle01: (0.353, 0.353, 1) -> (0.294, 0.196, 0.784) @0.219 -> (0.118, 0.039, 0.588), alpha
# 0.86 -> 0.82): its middle key, at its first alpha. Each material's NU_effColorGain takes its texture's alpha-weighted
# mean colour to it (violet_gain), so what is drawn is that violet whatever the stage (the user's / ASBR's clips: ASBR's
# drained fighter's glow median (52, 36, 110) over a dark coat, its prints' glow violet)
GLOW_RGB = (0.294, 0.196, 0.784)
GLOW_ALPHA = 0.86
GLOW_DST = 1              # alpha blended (was 2, additive)
# the rings' and flames' alpha gain: ASBR draws them additive with glare (bloom), which alpha blending lacks; at the
# record's 0.86 the rings (aura03's alpha, mean 0.26) read faint over a bright floor (the before / after render):
# fitted, approximated
GLOW_RING_ALPHA = 1.6
GLOW_V = 0.99             # the rings' V (ASBR's 1.0 on every vertex) kept inside the texture's last row
STREAK_LEN, STREAK_W = 2.5, 0.4    # a streak: x the foot's length behind it, half as wide (clips; approximated)
STREAK_RGB = (0.52, 0.41, 0.30)    # legline00's vertex colour (mean)
STREAK_ALPHA = 0.8
# the kick (neutral): the mesh (sole normal Y, toes Z) to the volley's frame: sole -X (toward the camera after the
# prints' turn), toes +Y; then turned about X (toes lean ahead). The stomp (side): sole +Z (down its way), toes +Y,
# turned about Z (its way), then tipped STOMP_TIP about Y toward the camera (a sole straight down its way is edge-on
# to it: a sliver; the clip's falling feet show their soles' shape). 1219l: 0, as the 1219 package shipped it (its
# EffYuyaFootStomp model.nud, sha1 ee3d4190, is this build with 0; the tree's -45 never shipped and fails
# yuya_fx_test's thin-along-Z check), so a rebuild changes only what a fix means to
STOMP_TIP = 0.0
VOLLEY_KICK = dict(base=np.array([[0.0, -1.0, 0.0], [0.0, 0.0, 1.0], [-1.0, 0.0, 0.0]]), axis='x', tip=0.0)
VOLLEY_STOMP = dict(base=np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]]), axis='z', tip=STOMP_TIP)
# EffYuyaFootSole at ASBR's own sizes (report 2026-12-19, docs/asbr-particle-code.md; tools/asbr_eff_info.py on
# 4fgm01eff1's 4hws01_eff_footprints01): its feet are footmark00's meshes in cm (26.4 cm long), drawn at cm / 10 x the
# group's 1.0 (the flashes measure at 0.95 - 1.0: section 4), not FOOT_SCALE's 1.5x; and the purple glow round them is
# the record 1 billboard ecmn_bd_particle01 (a +-15 cm soft disc) at scale keys 0.05 -> 2.0 @0.169 -> 3.0: a half size
# of 3 -> 4.5 units for most of its 16 - 32 frame life, colour (0.353, 0.353, 1) -> (0.294, 0.196, 0.784) @0.219 ->
# (0.118, 0.039, 0.588), alpha 0.86 -> 0.82, 10 a second within 1 unit of the trail. Here it stays aura03's rings
# round each foot (a model effect has no emitter), scaled round so the rings' outer edge (50 cm: alpha 0 there and
# inside 12.5 cm) is that disc's half size, 3.75 units (the keys' 2 -> 3 middle); approximated: one ring per foot
# rather than a soft disc over the trail, aura03's violet #7566E0 rather than the record's (0.294, 0.196, 0.784)
SOLE_SCALE = 0.1 / FOOT_SCALE   # the down special's prints x this (FOOT_SCALE stays the volleys': clip-fitted)
SOLE_GLOW_HALF = 1.5 * 2.5      # units: the glow disc's half size (+-15 cm mesh / 10 x the middle of keys 2 -> 3)
AURA03_OUTER = 50.0             # cm: aura03's rings' outer radius (alpha 0)


def _rx(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


def _rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def glow_rings(foot_xfbin):
    """aura03's mesh: (pos [n, 3] cm, uv, faces, vertex alpha)"""
    me = eff_meshes(foot_xfbin, '4hws01_eff_aura03')
    assert len(me) == 1, len(me)
    me = me[0]
    uv = me['uv'].copy()
    uv[:, 1] = np.minimum(uv[:, 1], GLOW_V)   # ASBR's V 1.0: the texture's last row, not the wrap onto its first
    return me['pos'], uv, me['faces'], me['col'][:, 3]


def glow_texture(foot_xfbin):
    """the rings' texture: aura03's colour (#7566E0: the clips' glow is that violet, median (92, 65, 148) over
    ASBR's stage, not aura04's blue; aura03 x aura04's product is a dark blue), its alpha times aura04's brightness
    (the second map read as the ring's mottling; how ASBR's shader mixes them is not decoded)"""
    tex = asbr_textures(foot_xfbin, ('4hws01_eff_aura03', '4hws01_eff_aura04'))
    a3 = np.asarray(tex['4hws01_eff_aura03'], np.float64)
    a4 = intensity(tex['4hws01_eff_aura04'])
    a4 = a4 / max(float(a4.max()), 1e-6)
    h, w = a4.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    m = bilinear(a3 / 255.0, (xx + 0.5) / w, (yy + 0.5) / h)
    a = m[..., 3] * (0.5 + 0.5 * a4)
    return np.clip(np.concatenate([m[..., :3], a[..., None]], -1) * 255, 0, 255).astype(np.uint8)


def streak_texture(foot_xfbin):
    t = np.asarray(asbr_textures(foot_xfbin, ('4hws01_eff_legline00',))['4hws01_eff_legline00'], np.float64)
    rgb = t[..., :3] * np.asarray(STREAK_RGB)
    return np.clip(np.concatenate([rgb, t[..., 3:4]], -1), 0, 255).astype(np.uint8)


def _centred(me):
    p = me['pos']
    return p - (p.min(0) + p.max(0)) / 2.0


def _gain_track(life, pop, fade, alpha, rgb=1.0):
    rgb = list(rgb) if isinstance(rgb, (tuple, list)) else [rgb] * 3
    return [rgb + [alpha * (1.0 if f < fade else max(0.0, 1.0 - (f - fade) / float(life - 1 - fade)))]
            for f in range(life)]


def violet_gain(tex, rgb=GLOW_RGB):
    """NU_effColorGain's rgb taking tex's (rgba uint8) alpha-weighted mean colour to rgb (1219l)"""
    t = np.asarray(tex, np.float64)
    a = t[..., 3] / 255.0
    mean = (t[..., :3] / 255.0 * a[..., None]).sum((0, 1)) / max(float(a.sum()), 1e-6)
    return [round(float(c / max(m, 1e-3)), 4) for c, m in zip(rgb, mean)]


def _volley_parts(foot_xfbin, kind):
    """[(part, mesh name, pos, nrm, uv, faces, alpha)] of a volley in its frame (units)"""
    marks = foot_meshes(foot_xfbin)[FOOT_CLUMPS[0]]
    rp, ruv, rf, ra = glow_rings(foot_xfbin)
    out = []
    for k, (lay, turn, mi) in enumerate(zip(VOLLEY_LAYERS, VOLLEY_TURNS, VOLLEY_MESH)):
        me = marks[mi]
        R = _ry(kind['tip']) @ (_rx(turn) if kind['axis'] == 'x' else _rz(turn)) @ kind['base']
        at = np.array([lay[1], lay[0], -(lay[2] - VOLLEY_LAYERS[0][2])]) * FOOT_SCALE
        length = float(np.ptp(me['pos'][:, 2]))
        out.append(('skin', 'foot%d' % k, _centred(me) @ R.T + at, me['nrm'] @ R.T, me['uv'], me['faces'], None))
        across = GLOW_ACROSS * length / GLOW_PEAK
        scale = np.array([across, across, across * GLOW_STRETCH])
        out.append(('glow', 'glow%d' % k, rp * scale + at, np.zeros_like(rp), ruv, rf, ra))
        w, ln = STREAK_W * length, STREAK_LEN * length
        q = np.array([[0.0, -w, 0.0], [0.0, w, 0.0], [0.0, w, -ln], [0.0, -w, -ln]]) + at
        out.append(('streak', 'streak%d' % k, q, np.tile([1.0, 0.0, 0.0], (4, 1)),
                    np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 1.0], [1.0, 0.0]]), np.array([[0, 1, 2], [0, 2, 3]]),
                    np.array([1.0, 1.0, 0.0, 0.0])))
    return out


def _write_parts(name, parts, textures, life, pop, fade, alpha, out_dir):
    import nud
    meshes, mats = [], []
    glow = violet_gain(dict(textures)[VOLLEY_TEX[1]])
    tex_of = {'skin': (VOLLEY_TEX[0], 1, [1.0, 1.0, 1.0, alpha]),
              'glow': (VOLLEY_TEX[1], GLOW_DST, glow + [GLOW_RING_ALPHA]),
              'streak': (VOLLEY_TEX[2], 2, [1.0, 1.0, 1.0, STREAK_ALPHA])}
    for part, mname, pos, nrm, uv, faces, va in parts:
        tid, dst, g = tex_of[part]
        poly = mesh_poly(pos, nrm, uv, faces, va)
        mname = '%s_%s' % (name, mname)
        mat, hbits = effect_material(mname, FOOT_FLAGS, dst, tid, g)
        poly.materials = [mat]
        mesh = nud.Mesh(mname, [poly], bone=0, bind=8)
        mesh.sphere = nud._sphere(poly.pos)
        meshes.append(mesh)
        gain = _gain_track(life, pop, fade, g[3], g[:3])
        mats.append(dict(name=mname, hash=hbits, props=[dict(name='NU_effColorGain', values=gain, u2=0)]))
    # the rings first (1219l: alpha blended, under the feet), then the skin, the streaks last (additive)
    order = sorted(range(len(meshes)), key=lambda i: ('glow', 'skin', 'streak').index(parts[i][0]))
    sc = [(v, v, v) for v in (0.6 + 0.4 * min(1.0, f / float(pop)) for f in range(life))]
    return model_files(os.path.join(out_dir, 'model', name), [meshes[i] for i in order], [mats[i] for i in order],
                       textures, [('TopN', -1)], life, {'TopN': ([(0, 0, 0)] * life, sc)})


def foot_textures(foot_xfbin):
    tex = asbr_textures(foot_xfbin, FOOT_TEXTURES[:1])
    return [(VOLLEY_TEX[0], np.asarray(tex[FOOT_TEXTURES[0]], np.uint8)),
            (VOLLEY_TEX[1], glow_texture(foot_xfbin)), (VOLLEY_TEX[2], streak_texture(foot_xfbin))]


def write_volley(name, kind, foot_xfbin, out_dir):
    """model/NAME: a volley (three feet, their rings and streaks), VOLLEY_LIFE frames, one-shot"""
    return _write_parts(name, _volley_parts(foot_xfbin, kind), foot_textures(foot_xfbin)[:3], VOLLEY_LIFE,
                        VOLLEY_POP, VOLLEY_FADE, 1.0, out_dir)


def write_soles(foot_xfbin, out_dir):
    """model/EffYuyaFootSole: a left and a right bare foot flat on the ground (footmark00's l_leg01 / r_leg01, toes
    +Z, the right one SOLE_STEP on), each in its glow (aura03's rings, stretched along the foot): ASBR's down special
    leaves its running feet, purple-ringed (the clip; ASBR's runner, 4hws01_eff_spa_bullet00_lp, is leg1_l / leg1_r in
    aura02 flames: the flames are EffYuyaFootFlame), FOOTSOLE_LIFE frames"""
    marks = foot_meshes(foot_xfbin)[FOOT_CLUMPS[0]]
    rp, ruv, rf, ra = glow_rings(foot_xfbin)
    parts = []
    for k, (mi, at) in enumerate(((0, (0.0, 0.0, 0.0)), (1, (SOLE_STEP[0], 0.0, SOLE_STEP[1])))):
        me = marks[mi]
        pos = _centred(me) * SOLE_SCALE + at
        parts.append(('skin', 'foot%d' % k, pos, me['nrm'], me['uv'], me['faces'], None))
        g = SOLE_GLOW_HALF / AURA03_OUTER
        s = np.array([g, g * 0.6, g])
        parts.append(('glow', 'glow%d' % k, rp * s + at, np.zeros_like(rp), ruv, rf, ra))
    return _write_parts('EffYuyaFootSole', parts, foot_textures(foot_xfbin)[:2], FOOTSOLE_LIFE, FOOTSOLE_POP,
                        FOOTSOLE_FADE, FOOTSOLE_ALPHA, out_dir)


# ---- the drain mark (1219l: the footprints attached to the drained fighter)
# ASBR's drained fighter (hlthId 78, "養分吸収") carries Highway Star's footprints on his chest in a purple glow for the
# whole drain (asbr_ref de1636f6, Jotaro after "I got you!": three bare feet over his chest, the glow round them; its
# median (52, 36, 110) over his dark coat). hlthId 78's own effect is not in 4fgm01eff1 (not decoded): built from the
# footprint parts ASBR's prints use, approximated: footmark00's three feet (l_leg01, r_leg01, r_leg02, cm / 10 as the
# soles) laid on the chest facing the camera (soles +Z, toes up, fanned as the clip's), over a soft disc (MARK_RADIUS:
# footprints01's glow half size, SOLE_GLOW_HALF) in GLOW_RGB, alpha blended; MARK_FRONT units toward the camera so the
# fighter's body doesn't hide it. One model, MARK_LIFE frames (a drain tick: yuya.c makes it again every tick, its pop
# showing the tick), long (0x200, as the Stand aura: yuya.c ends it by handle); requested in the world (EffectModule
# 0x3) and moved onto the victim's chest every frame (0x17)
ID_DRAINMARK = 0x34A003F
MARK_TEX = 0x154AFA13      # the disc's texture (its own: the rings' 0x154AFA11 is a ring)
MARK_LIFE, MARK_POP = 20, 4
MARK_RADIUS = SOLE_GLOW_HALF
MARK_FRONT = 3.0
MARK_FEET = ((0, (-1.25, 0.7), 18.0), (1, (1.2, 1.0), -16.0), (2, (0.05, -1.3), 4.0))   # (mesh, (x, y), turn deg)
MARK_SEGS = 32


def mark_texture(size=64):
    """the disc: GLOW_RGB, alpha a soft falloff from the middle (1 inside 0.35 of the radius, 0 at the edge)"""
    yy, xx = np.mgrid[0:size, 0:size]
    r = np.hypot((xx + 0.5) / size * 2 - 1, (yy + 0.5) / size * 2 - 1)
    a = np.clip((1.0 - r) / 0.65, 0.0, 1.0) ** 1.5
    rgb = np.ones((size, size, 3)) * np.asarray(GLOW_RGB)
    return np.clip(np.concatenate([rgb, a[..., None]], -1) * 255, 0, 255).astype(np.uint8)


def write_drain_mark(foot_xfbin, out_dir):
    """model/EffYuyaDrainMark: three feet facing the camera on a violet disc (above)"""
    import nud
    marks = foot_meshes(foot_xfbin)[FOOT_CLUMPS[0]]
    meshes, mats = [], []
    # the disc: a fan in the XY plane (facing the camera), UV over the texture
    ang = np.linspace(0.0, 2 * math.pi, MARK_SEGS, endpoint=False)
    pos = np.concatenate([[[0.0, 0.0, MARK_FRONT - 0.2]],
                          np.stack([np.cos(ang), np.sin(ang), np.zeros_like(ang)], 1) * MARK_RADIUS +
                          [0.0, 0.0, MARK_FRONT - 0.2]])
    uv = (pos[:, :2] / MARK_RADIUS + 1.0) / 2.0
    faces = np.array([[0, 1 + i, 1 + (i + 1) % MARK_SEGS] for i in range(MARK_SEGS)])
    disc_gain = _gain_track(MARK_LIFE, MARK_POP, MARK_LIFE, GLOW_ALPHA)
    for f in range(MARK_POP):
        disc_gain[f][3] = min(1.0, GLOW_ALPHA + (1.0 - GLOW_ALPHA) * (1.0 - f / float(MARK_POP)))
    parts = [('disc', 'disc', pos, np.tile([0.0, 0.0, 1.0], (len(pos), 1)), uv, faces, MARK_TEX, GLOW_DST, disc_gain)]
    R0 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])   # sole normal Y -> +Z, toes Z -> +Y
    for k, (mi, (x, y), turn) in enumerate(MARK_FEET):
        me = marks[mi]
        R = _rz(turn) @ R0
        p = _centred(me) * SOLE_SCALE @ R.T + [x, y, MARK_FRONT]
        parts.append(('foot', 'foot%d' % k, p, me['nrm'] @ R.T, me['uv'], me['faces'], VOLLEY_TEX[0], 1,
                      _gain_track(MARK_LIFE, MARK_POP, MARK_LIFE, 1.0)))
    for part, mname, p, nrm, uv_, fc, tid, dst, gain in parts:
        poly = mesh_poly(p, nrm, uv_, fc)
        mname = 'EffYuyaDrainMark_%s' % mname
        mat, hbits = effect_material(mname, FOOT_FLAGS, dst, tid, gain[-1])
        poly.materials = [mat]
        mesh = nud.Mesh(mname, [poly], bone=0, bind=8)
        mesh.sphere = nud._sphere(poly.pos)
        meshes.append(mesh)
        mats.append(dict(name=mname, hash=hbits, props=[dict(name='NU_effColorGain', values=gain, u2=0)]))
    sc = [(v, v, v) for v in (1.0 + 0.3 * max(0.0, 1.0 - f / float(MARK_POP)) for f in range(MARK_LIFE))]
    return model_files(os.path.join(out_dir, 'model', 'EffYuyaDrainMark'), meshes, mats,
                       [(VOLLEY_TEX[0], foot_textures(foot_xfbin)[0][1]), (MARK_TEX, mark_texture())],
                       [('TopN', -1)], MARK_LIFE, {'TopN': ([(0, 0, 0)] * MARK_LIFE, sc)})


# ================================================================ Highway Star's effect models (4fgm01eff1.xfbin)
def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def eff_meshes(xfbin_path, clump):
    """[{name, pos [n, 3] (ASBR cm, the mesh bone's frame), nrm, uv, uv1, col, faces}] of a clump's models"""
    import xfbin as X
    xf = X.load(xfbin_path)
    out = []
    for cl in xf.clumps():
        if cl['name'] != clump:
            continue
        for m in X.all_models(cl):
            if m.type != 'nuccChunkModel' or not m.data:
                continue
            for g in m.parsed()['nud']['groups']:
                for me in g['meshes']:
                    pos = np.asarray(me['pos'], float)[:, :3]
                    nrm = np.asarray(me['nrm'], float)[:, :3] if me.get('nrm') is not None else np.zeros_like(pos)
                    out.append(dict(name=m.name, pos=pos, nrm=nrm, uv=np.asarray(me['uv'][0], float),
                                    uv1=np.asarray(me['uv'][1], float) if len(me['uv']) > 1 else None,
                                    col=np.asarray(me['color'], float) if me.get('color') is not None else None,
                                    faces=np.asarray(me['faces']).reshape(-1, 3)))
    assert out, clump
    return out


def model_files(d, meshes, mats, textures, bones, frames, anim_nodes):
    """an effect model folder: nud (meshes), nut (textures: [(id, rgba)]), vbn (bones: [(name, parent)]), omo
    (anim_nodes: {bone name: (pos a frame, scale a frame)}; the others still), mta (mats), xmb"""
    import mta
    import nud
    import nut
    import xv2_to_nud as XV
    os.makedirs(d, exist_ok=True)
    data = bytearray(nud.write(meshes))
    struct.pack_into('>4f', data, 0x20, *nud._sphere(np.concatenate([m.polygons[0].pos for m in meshes])))
    open(os.path.join(d, 'model.nud'), 'wb').write(bytes(data))
    open(os.path.join(d, 'model.nut'), 'wb').write(nut.write_ntwu([(i, 0x33, rgba) for i, rgba in textures]))
    hs = [zlib.crc32(n.encode()) & 0xFFFFFFFF for n, _p in bones]
    open(os.path.join(d, 'model.vbn'), 'wb').write(XV.vbn_le([(n, p, h) for (n, p), h in zip(bones, hs)]))
    o = XV.omo_new(frames)
    for (n, _p), h in zip(bones, hs):
        pos, scl = anim_nodes.get(n, ([(0, 0, 0)] * frames, [(1, 1, 1)] * frames))
        XV.omo_node(o, h, pos, [(0, 0, 0, 1)] * frames, scl)
    open(os.path.join(d, 'model.omo'), 'wb').write(o.encode())
    open(os.path.join(d, 'model.mta'), 'wb').write(mta.write(frames, mats, rate=60, unk=1))
    open(os.path.join(d, 'model.xmb'), 'wb').write(XV.effect_xmb())
    return d


def effect_material(name, flags, dst, tex_id, gain, scale_uv=(1.0, 1.0), trans=(0.0, 0.0), cull=0):
    """an effect-shader material: dst 1 alpha blended, 2 additive (cull 0 both faces, 1029 back faces culled)"""
    import nud
    import xv2_to_nud as XV
    mat = nud.Material(flags, 5, dst, 0, 0, cull, 0, 0)
    mat.textures.append(dict(hash=tex_id, map_mode=0, wrap_s=1, wrap_t=1, min_f=3, mag_f=2, mip=6, unk=0, unk2=0))
    hbits, hval = XV.float_hash(name)
    mat.props = [('NU_effRotUV', [0.0] * 4), ('NU_effScaleUV', list(scale_uv) + [0.0, 0.0]),
                 ('NU_effTransUV', list(trans) + [0.0, 0.0]), ('NU_effColorGain', list(gain)),
                 ('NU_materialHash', [hval, 0.0, 0.0, 0.0])]
    return mat, hbits


def mesh_poly(pos, nrm, uv, faces, alpha=None):
    import nud
    poly = nud.Polygon()
    poly.pos, poly.nrm = pos, nrm
    a = np.ones(len(pos)) if alpha is None else alpha
    poly.col = np.stack([np.full(len(a), 127.0)] * 3 + [np.round(np.clip(a, 0, 1) * 127.0)], 1)
    poly.uvs = [uv]
    poly.idx = faces.reshape(-1)
    return poly


# ---- the side special's arm after-images (4hws01_eff_l_arm01 / r_arm01)
# ASBR's side special (Highway Star's 4hws01_spa_05) leaves copies of his arm (the arm01 meshes: his forearm and hand,
# materials 4hws01bod1_skin / _metal on his body texture t_4hws01_body01_d, alpha byte 205) along the punches. The
# meshes are in their own frame: where they sit on his hand comes from a rigid fit of the mesh onto his body's forearm
# and hand (4hws01bod1.xfbin, the vertices weighted to "l / r forearm" and below; ICP, median distance 1.0 / 1.4 cm):
# ARM_TO_HAND takes an arm-mesh point to the ASBR hand bone's frame (cm). His Smash hand's frame is A R C
# (tico_skeleton.json, frame change C), so a hand-frame point p is 0.1 C^T p in LHandN's / RHandN's.
ID_ARM_L, ID_ARM_R = 0x34A0037, 0x34A0038
ARM_CLUMPS = {'l': '4hws01_eff_l_arm01', 'r': '4hws01_eff_r_arm01'}
ARM_TO_HAND = {
    'l': [[-0.0637, -0.9943, -0.0853, -5.245], [-0.1063, 0.0917, -0.9901, -0.3948], [0.9923, -0.054, -0.1116, -0.1961]],
    'r': [[0.0511, -0.9949, -0.087, -5.3305], [0.0932, 0.0915, -0.9914, -0.3565], [0.9943, 0.0426, 0.0974, 0.3034]]}
HAND_C = {'l': (-0.664519, -0.01263, -0.014882, 0.747016), 'r': (0.664526, 0.012631, -0.014883, 0.74701)}
ARM_TEX = 0x154AFA04
ARM_ALPHA = 205 / 255.0          # the materials' alpha byte
ARM_LIFE, ARM_HOLD = 6, 2        # a copy lives 6 frames (ASBR's record: 2 ASBR frames, a copy an ASBR frame; the
#                                  clip shows three behind the arm), held ARM_HOLD frames, then faded out
ARM_EVERY = 2                    # a copy every 2 frames (one an ASBR frame)
ARM_TEXTURE = 't_4hws01_body01_d_#0'   # 4hws01col0.xfbin (costume 0's colour textures)


def arm_meshes(foot_xfbin, side):
    M = np.asarray(ARM_TO_HAND[side])
    Ct = quat_mat(HAND_C[side]).T
    out = []
    for me in eff_meshes(foot_xfbin, ARM_CLUMPS[side]):
        out.append(dict(me, pos=(me['pos'] @ M[:, :3].T + M[:, 3]) @ Ct.T * 0.1, nrm=me['nrm'] @ M[:, :3].T @ Ct.T))
    return out


def write_arms(foot_xfbin, body_xfbin, out_dir):
    import nud
    from PIL import Image
    tex = asbr_textures(body_xfbin, (ARM_TEXTURE,))[ARM_TEXTURE]
    rgba = np.asarray(Image.fromarray(np.asarray(tex, np.uint8)).resize((512, 512), Image.BILINEAR))
    gain = [[1.0, 1.0, 1.0, ARM_ALPHA * (1.0 if f < ARM_HOLD else max(
        0.0, 1.0 - (f - ARM_HOLD) / float(ARM_LIFE - 1 - ARM_HOLD)))] for f in range(ARM_LIFE)]
    dirs = []
    for side, name in (('l', 'EffYuyaArmL'), ('r', 'EffYuyaArmR')):
        meshes, mats = [], []
        for k, me in enumerate(arm_meshes(foot_xfbin, side)):
            poly = mesh_poly(me['pos'], me['nrm'], me['uv'], me['faces'])
            mname = '%s_%d' % (name, k)
            mat, hbits = effect_material(mname, FOOT_FLAGS, 1, ARM_TEX, gain[0])
            poly.materials = [mat]
            mesh = nud.Mesh(mname, [poly], bone=0, bind=8)
            mesh.sphere = nud._sphere(poly.pos)
            meshes.append(mesh)
            mats.append(dict(name=mname, hash=hbits, props=[dict(name='NU_effColorGain', values=gain, u2=0)]))
        dirs.append(model_files(os.path.join(out_dir, 'model', name), meshes, mats, [(ARM_TEX, rgba)],
                                [('TopN', -1)], ARM_LIFE, {}))
    return dirs


# ---- the foot flames (4hws01_eff_aura02, moved by 4hws01_eff_spa_bullet00_lp)
# Two flames (the clump's mesh, instances aura02_r000 / l000) on his running feet: the loop's 14 frames (28 here) move
# them (x +-10 cm to the side, y -22 .. 18 along the run, z 1.7 .. 10 up: the feet's stride; its small turns about X left
# out). The material: aura03 (64 x 64, #7566E0, UV x 2) x aura04 (#4947BC .. #4ACAFF), additive (glare 0.01): baked to
# one texture (aura03 at UV x 2 times aura04). Bones TopN, FlameR, FlameL (each flame's mesh bound to its bone), the
# model one loop long and one-shot (efc 0x100: gone when its animation ends), made again every loop by tico.c yy_ff
# while it is wanted: when the calls stop (a mode that skips yy_vis, e.g. the wait after a hit) the flames are gone
# within a loop, with no kill needed.
ID_FOOTFLAME, ID_MOVEAURA = 0x34A0039, 0x34A003A
FLAME_CLUMP, FLAME_ANIM = '4hws01_eff_aura02', '4hws01_eff_spa_bullet00_lp'
FLAME_TEX = 0x154AFA05
FLAME_LOOP = 28                  # game frames (14 ASBR)
FLAME_FRAMES = FLAME_LOOP + 1   # frame 28 = frame 0: made again at 28 (yy_ff), no gap
FLAME_GAIN = (1.5, 1.0)          # NU_effColorGain rgb, alpha: before 1219l (additive: white on bright floors)
# 1219l: alpha blended in ASBR's footprint glow violet as the rings (GLOW_RGB, violet_gain), the flames' own alpha
FLAME_DST = GLOW_DST
FLAME_A = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])   # ASBR (Z up, -Y ahead) -> Smash (Y up, +Z)


def flame_tracks(foot_xfbin):
    """{'r', 'l': [FLAME_LOOP + 1, 3] the flames' places (Smash units, TransN's frame) a game frame}"""
    import xfbin as X
    import xfbin_to_fbx as XF
    xf = X.load(foot_xfbin)
    for c in xf.chunks:
        if c.type == 'nuccChunkAnm' and c.name == FLAME_ANIM:
            a = X.parse_anm(c)
            out = {}
            for e in a['entries']:
                if e['kind'] != 'bone':
                    continue
                nm = a['clumps'][e['clump']]['bones'][e['index']]
                if nm.endswith('_r000') or nm.endswith('_l000'):
                    fr, v = X.curve_keys(XF.entry_channels(e)['location'], a['frame_size'])
                    at = np.arange(FLAME_LOOP + 1) / 2.0
                    xyz = np.stack([np.interp(at, fr, v[:, k]) for k in range(3)], 1)
                    out[nm[-4]] = xyz @ FLAME_A.T * 0.1
            assert sorted(out) == ['l', 'r'], out
            return out
    raise KeyError(FLAME_ANIM)


def flame_texture(foot_xfbin, uv=2.0):
    """aura03 (at UV x uv: aura02's material 2, aura03's 1) times aura04, baked"""
    tex = asbr_textures(foot_xfbin, ('4hws01_eff_aura03', '4hws01_eff_aura04'))
    a3 = np.asarray(tex['4hws01_eff_aura03'], np.float64) / 255.0
    a4 = np.asarray(tex['4hws01_eff_aura04'], np.float64) / 255.0
    h, w = a4.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    m = bilinear(a3, (xx + 0.5) / w * uv, ((yy + 0.5) / h * uv) % 1.0)            # aura03 at UV scale uv
    return np.clip(np.concatenate([a4[..., :3] * m[..., :3], (a4[..., 3] * m[..., 3])[..., None]], -1) * 255,
                   0, 255).astype(np.uint8)


def write_foot_flames(foot_xfbin, out_dir):
    import nud
    tr = flame_tracks(foot_xfbin)
    tex = flame_texture(foot_xfbin)
    gain = violet_gain(tex) + [GLOW_RING_ALPHA]
    meshes, mats = [], []
    for b, side in ((1, 'r'), (2, 'l')):
        for k, me in enumerate(eff_meshes(foot_xfbin, FLAME_CLUMP)):
            poly = mesh_poly((me['pos'] @ FLAME_A.T) * 0.1, me['nrm'] @ FLAME_A.T, me['uv'], me['faces'],
                             me['col'][:, 3] if me['col'] is not None else None)
            mname = 'EffYuyaFootFlame_%s%d' % (side, k)
            mat, hbits = effect_material(mname, AURA_FLAGS, FLAME_DST, FLAME_TEX, gain)
            poly.materials = [mat]
            mesh = nud.Mesh(mname, [poly], bone=b, bind=8)
            mesh.sphere = nud._sphere(poly.pos + tr[side].mean(0))
            meshes.append(mesh)
            mats.append(dict(name=mname, hash=hbits, props=[dict(name='NU_effColorGain', values=[gain] * FLAME_FRAMES,
                                                                 u2=0)]))
    nodes = {'Flame' + s.upper(): ([tuple(tr[s][f % FLAME_LOOP]) for f in range(FLAME_FRAMES)],
                                   [(1, 1, 1)] * FLAME_FRAMES) for s in 'rl'}
    return model_files(os.path.join(out_dir, 'model', 'EffYuyaFootFlame'), meshes, mats,
                       [(FLAME_TEX, tex)], [('TopN', -1), ('FlameR', 0), ('FlameL', 0)],
                       FLAME_FRAMES, nodes)


# ---- the move aura (4hws01_eff_aura01, its loop 4hws01_eff_ptcl_aura01)
# The Stand aura's two shells (skin00 / skin01: the same rig, mesh bone z -80) in Highway Star's blue aura01 (256 x 256,
# #2E1AC8, brightest #BDBEFF), scrolled as ASBR's material curves 0 / 1 (U 0 -> 1, V 0 -> 6 / 7 over 200 ASBR frames,
# as the Stand aura), its mask aura02 (UV x 2 / 3) baked into the vertex alpha (curve 2's mask scroll left out, as the
# Stand aura's), opacity 0.5 (curve 9), additive. ASBR plays it at 0.25 on his leg locators in 4fgm01_atk_6nage_hit (the
# forward throw) and his 4hws01_spa_08_hit (the command grab's hit): tico.c yy_ma puts one on each of his LLegJ /
# RLegJ (position only: the shells stand upright).
MOVE_CLUMP = '4hws01_eff_aura01'
MOVE_TEX = 0x154AFA06
MOVE_AURA_SCALE = 0.25


def write_move_aura(foot_xfbin, out_dir):
    import nud
    tex = asbr_textures(foot_xfbin, ('4hws01_eff_aura01', '4hws01_eff_aura02'))
    mask = intensity(tex['4hws01_eff_aura02'])
    blue = np.asarray(tex['4hws01_eff_aura01'], np.uint8)
    meshes, mats = [], []
    for sh in eff_meshes(foot_xfbin, MOVE_CLUMP):
        key = 'ecmn_stand_aura00_' + sh['name'][-6:]            # skin00 / skin01: the Stand aura's UV numbers
        mu, mv = AURA_MASK_SCALE[key]
        a = (sh['col'][:, 3] if sh['col'] is not None else 1.0) * bilinear(mask, sh['uv1'][:, 0] * mu,
                                                                            sh['uv1'][:, 1] * mv)
        poly = mesh_poly(((sh['pos'] + AURA_MESH_BONE) @ FLAME_A.T) * AURA_UNIT * MOVE_AURA_SCALE,
                         sh['nrm'] @ FLAME_A.T, sh['uv'], sh['faces'], a)
        name = 'EffYuyaMoveAura_%s' % sh['name'][-6:]
        trans = [list(aura_uv_trans(key, f)) + [0.0, 0.0] for f in range(AURA_FRAMES)]
        mat, hbits = effect_material(name, AURA_FLAGS, 2, MOVE_TEX, [AURA_GAIN[0]] * 3 + [AURA_GAIN[1]],
                                     AURA_UV_SCALE[key], trans[0][:2])
        poly.materials = [mat]
        mesh = nud.Mesh(name, [poly], bone=0, bind=8)
        mesh.sphere = nud._sphere(poly.pos)
        meshes.append(mesh)
        mats.append(dict(name=name, hash=hbits, props=[dict(name='NU_effTransUV', values=trans, u2=0)]))
    return model_files(os.path.join(out_dir, 'model', 'EffYuyaMoveAura'), meshes, mats, [(MOVE_TEX, blue)],
                       [('TopN', -1)], AURA_FRAMES, {})


# ---- the Stand on / off distortion (ecmn_ptcl_hitsimble07)
# ASBR's stand_start00 / stand_end00 bend the picture behind with ecmn_hitsimble07: an annulus (radii 4.4 / 11.5 /
# 39.1 / 51.5 cm, its vertex colour the mask: black, white, white, black) mapped polar (V inward -> outward) with
# ecmn_normal01 (256 x 256 DXT1), the record: life 10 game frames, scale 2 -> 2.2 -> 2.4 (x standAuraScale 0.8), alpha
# .734 -> .6 -> 0 (x the material's 205). Rosalina's bank has no distortion-pass shader (its ring1_riflaction1 is
# mode 0: a colour draw), so the template is Bayonetta's vanilla PtcBayonettaEntry `ciecle1_rif` (shader mode 5, a
# camera-facing mesh billboard, particle type 0, life 10 like ASBR's), imported with its shader (ptcl.import_emitter:
# one shader added). Its pixel program (shader 34, disassembled): offset = (clamp(vc.rgb x (c1 + (c0 - c1) t0.rgb)) -
# 0.5) x clamp(c0.a x vc.a x t0.a) x CB4[0].x / (960, 540). So: c0 white, c1 black (offset = t0 - 0.5, the normal map
# as ASBR's), vertex rgb 1 and the mask in the vertex alpha, ASBR's mesh and UVs as the primitive (XY, a billboard).
DIST_TEMPLATE = ('PtcBayonettaEntry', 'ciecle1_rif')
DIST_LIFE = 10
DIST_SCALE = (2.0, 2.2, 2.4)
DIST_ALPHA = (0.734, 0.6, 0.0)
DIST_MAT_ALPHA = 205 / 255.0


def distortion_emitter(p, bayo, ecmn):
    si, k = find_emitter(bayo, *DIST_TEMPLATE)
    em = p.import_emitter(bayo, si, k, skip_slots=(0,))
    me = eff_meshes(ecmn, 'ecmn_hitsimble07')[0]
    pos = np.asarray(me['pos'], float).copy()
    pos[:, 2] = 0.0
    pos *= 0.1                                     # cm -> units (the scale keys and standAuraScale on the emitter)
    n = len(pos)
    col = np.ones((n, 4))
    col[:, 3] = me['col'][:, 0]                    # the mask (grey: r = g = b) in the vertex alpha
    nrm = np.tile([0.0, 0.0, 1.0], (n, 1))
    prim = p.add_primitive(pos, nrm, col, me['uv'], me['faces'].reshape(-1))
    struct.pack_into('>i', em, 0x2DC, prim)
    p.set_field(em, 'ptcl_life', DIST_LIFE)
    p.set_field(em, 'ptcl_life_random', 0)
    p.set_field(em, 'one_time', 1)
    p.set_field(em, 'emit_start', 0)
    p.set_field(em, 'end_frame', 1)
    p.set_field(em, 'emit_rate', 1.0)
    p.set_field(em, 'emit_rate_random', 0)
    p.set_field(em, 'emitter_velocity', 0.0)
    p.set_field(em, 'figure_velocity', 0.0)
    p.set_field(em, 'gravity', [0.0, 0.0, 0.0])
    p.set_field(em, 'volume_type', 0)
    p.set_emitter_srt(em, (1, 1, 1), (0, 0, 0), (0, 0, 0))
    s0 = DIST_SCALE[0] * STAND_AURA
    p.set_field(em, 'scale', [s0, s0])
    p.set_field(em, 'scale_random', [0.0, 0.0])
    three_keys(p, em, 'scale', [(v / DIST_SCALE[0],) * 2 for v in DIST_SCALE], (50, 50))
    a0, a1, a2 = (a * DIST_MAT_ALPHA for a in DIST_ALPHA)
    p.set_field(em, 'alpha_init', float(a0))
    p.set_field(em, 'alpha_diff21', float(a1 - a0))
    p.set_field(em, 'alpha_diff32', float(a2 - a1))
    p.set_field(em, 'alpha_section1', 0.5)
    p.set_field(em, 'alpha_section2', 0.5)
    p.set_color_keys(em, 0, [(1.0, 1.0, 1.0, 1.0)], typ=0)
    p.set_color_keys(em, 1, [(0.0, 0.0, 0.0, 1.0)], typ=0)
    tex = asbr_textures(ecmn, ('ecmn_normal01',))['ecmn_normal01']
    rgba = np.asarray(tex, np.uint8).copy()
    rgba[..., 3] = 255
    p.set_texture(em, 0, rgba, gx2fmt=0x31)        # DXT1 as ASBR's, the channels R G B A (the program reads rgb)
    return em


# ---- the onomatopoeia (gion: ASBR's data/ui/duel/gion/gion.xfbin, launch data)
# A gion is a flat mesh of letters (pixels, y down, z 0) coloured by its UVs into gion_cmn (64 x 64: light grey
# #D1D2D1, black), the material's alpha 205, with a 15-frame (30 fps) animation of its one bone: scale 0 -> 1 -> 1.2,
# a drift upward, hidden at frame 15. ME_GION_BEGIN (prm opcode 0xA1) plays one at a bone, a screen offset (px) and a
# scale. Yuya's (4fgm01) and Highway Star's (4hws01) commands name the common CMN_ATK_M_CURVE (gion_cmn_swing02),
# CMN_ATK_H_STRAIGHT (gion_cmn_attack01) and STAND_ON (gion_stand_on01), and their own 4FGM_* ids (spa_dokyuuuun,
# spa_gaon, spa_guii, hha_dohhyaa ...) whose glyphs are only in patch 2.2.0's gion_4fgm01.xfbin, which is encrypted
# (no NUCC header): those can't be ported. Here an effect model each (one-shot): the glyph at GION_UNIT units a pixel
# (Yuya stands about 322 px in ASBR's 1280-wide frame, 18.6 units: 0.058), its animation baked a game frame. The
# letters read the right way from either side: the front faces as drawn, a mirrored copy wound the other way, and the
# back faces culled (cull 1029), so a call needs no facing branch.
GION_UNIT = 0.058
GION_LIFE = 30                       # 15 ASBR frames
GION_ALPHA = 205 / 255.0
GION_TEX = 0x154AFA07
GION_MODELS = (('EffYuyaGionSwing02', 'gion_cmn_swing02'), ('EffYuyaGionAttack01', 'gion_cmn_attack01'),
               ('EffYuyaGionStandOn', 'gion_stand_on01'))
ID_GION_SWING, ID_GION_ATTACK, ID_GION_STANDON = 0x34A003B, 0x34A003C, 0x34A003D


def gion_track(gion_xfbin, clump):
    """[(pos (px, y down), scale, shown)] a game frame, GION_LIFE of them"""
    import xfbin as X
    import xfbin_to_fbx as XF
    xf = X.load(gion_xfbin)
    for c in xf.chunks:
        if c.type == 'nuccChunkAnm' and c.name == clump:
            a = X.parse_anm(c)
            e = [e for e in a['entries'] if e['kind'] == 'bone'][0]
            ch = XF.entry_channels(e)
            fl, loc = X.curve_keys(ch['location'], a['frame_size'])
            fs, scl = X.curve_keys(ch['scale'], a['frame_size'])
            fv, vis = X.curve_keys(ch['toggled'], a['frame_size'])
            out = []
            for g in range(GION_LIFE):
                t = g / 2.0
                p = [float(np.interp(t, fl, loc[:, k])) for k in range(3)]
                s = float(np.interp(t, fs, scl[:, 0]))
                shown = float(vis[np.searchsorted(fv, t, side='right') - 1, 0]) > 0.5
                out.append((p, s, shown))
            return out
    raise KeyError(clump)


def gion_poly(me, mirror=False):
    """the glyph in Smash units (x right, y up, facing +Z), wound counter-clockwise toward +Z; mirror: x mirrored,
    wound toward -Z (the copy that reads right from behind)"""
    pos = np.asarray(me['pos'], float)[:, :3] * GION_UNIT
    pos = np.stack([pos[:, 0], -pos[:, 1], np.zeros(len(pos))], 1)
    if mirror:
        pos[:, 0] = -pos[:, 0]
    f = np.asarray(me['faces']).reshape(-1, 3).copy()
    a, b, c = pos[f[:, 0]], pos[f[:, 1]], pos[f[:, 2]]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    flip = area < 0 if not mirror else area > 0
    f[flip] = f[flip][:, [0, 2, 1]]
    nrm = np.tile([0.0, 0.0, -1.0 if mirror else 1.0], (len(pos), 1))
    return pos, nrm, f


def write_gion(gion_xfbin, out_dir):
    import nud
    tex = np.asarray(asbr_textures(gion_xfbin, ('gion_cmn',))['gion_cmn'], np.uint8)
    dirs = []
    for name, clump in GION_MODELS:
        tr = gion_track(gion_xfbin, clump)
        meshes, mats = [], []
        for k, me in enumerate(eff_meshes(gion_xfbin, clump)):
            for side, mirror in (('f', False), ('b', True)):
                pos, nrm, f = gion_poly(me, mirror)
                poly = mesh_poly(pos, nrm, me['uv'], f)
                mname = '%s_%d%s' % (name, k, side)
                mat, hbits = effect_material(mname, FOOT_FLAGS, 1, GION_TEX, [1.0, 1.0, 1.0, GION_ALPHA], cull=1029)
                poly.materials = [mat]
                mesh = nud.Mesh(mname, [poly], bone=1, bind=8)
                mesh.sphere = nud._sphere(poly.pos)
                meshes.append(mesh)
                mats.append(dict(name=mname, hash=hbits, props=[dict(
                    name='NU_effColorGain', values=[[1.0, 1.0, 1.0, GION_ALPHA if sh else 0.0] for _p, _s, sh in tr],
                    u2=0)]))
        nodes = {'Gion': ([(p[0] * GION_UNIT, -p[1] * GION_UNIT, 0.0) for p, _s, _sh in tr],
                          [(s, s, s) if sh else (0.0, 0.0, 0.0) for _p, s, sh in tr])}
        dirs.append(model_files(os.path.join(out_dir, 'model', name), meshes, mats, [(GION_TEX, tex)],
                                [('TopN', -1), ('Gion', 0)], GION_LIFE, nodes))
    return dirs


# ---- the swing smears (ASBR's nuccChunkTrail: two bones, a billboard texture, on / off times)
# Smash's trail (Sword_Glow) draws a texture named by id from the executable's name table, looked up among the
# fighters' effect/<bank>/trail/*.nut. No new name without an executable change: ids 53 - 55 name
# eff_enem_MI_porky_zanzo01 - 03, textures no vanilla folder ships (the trail folders: common, enemy/mczakostalfos,
# enemy/mcblade and the fighters' own Tex<Fighter>... names) and no mod here uses, so ASBR's trail textures go there
# (effect/yuya/trail/). ASBR's run V along the trail (V 0 the newest, fading to the tail) and U across; Smash's U along
# the trail (the blade at U 1) and V across: transposed, U = 1 - V. White, as ASBR's (its colour words 0xff = 1.0 and
# up, an HDR gain a bloom draws brighter; Smash's trail shader 1 has no colour: rgb = t0.rgb t0.a, alpha t0.a).
TRAIL_IDS = {'ecmn_trail00': 53, 'ecmn_trail02': 54, 'ecmn_sword_trail00': 55}
TRAIL_NAMES = {53: 'eff_enem_MI_porky_zanzo01', 54: 'eff_enem_MI_porky_zanzo02', 55: 'eff_enem_MI_porky_zanzo03'}


def trail_texture(img):
    from PIL import Image
    a = np.asarray(img, np.float64)[..., 3] / 255.0
    a = a[::-1, :].T                                # [U_asbr, V_asbr] -> rows V_smash = U_asbr, cols U_smash = 1 - V
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((128, 128), Image.BICUBIC), np.uint8)
    rgba = np.full((128, 128, 4), 255, np.uint8)
    rgba[..., 3] = a
    return rgba


def write_trails(ecmn, out_dir):
    import nut
    tex = asbr_textures(ecmn, tuple(TRAIL_IDS))
    d = os.path.join(out_dir, 'trail')
    os.makedirs(d, exist_ok=True)
    out = []
    for name, tid in TRAIL_IDS.items():
        path = os.path.join(d, TRAIL_NAMES[tid] + '.nut')
        open(path, 'wb').write(nut.write_ntp3([(0, nut.NTP3_FORMATS['dxt5'], [trail_texture(tex[name])])]))
        out.append(path)
    return out


# ================================================================ bank
def add_mark(e):
    """the drain mark (0x34A003F, 1219l): model-only, long (yuya.c ends it by handle); onto a built bank (feet)"""
    i = e.add(0, 'EffYuyaDrainMark', AURA_EFC_FLAGS)
    assert BANK << 16 | i == ID_DRAINMARK, hex(BANK << 16 | i)
    return i


def add_stomp(e):
    """the side's stomp volley (0x34A003E, report 2026-12-19): model-only, one-shot; also on its own onto a built bank
    (yuya_fx.py stomp-entry)"""
    i = e.add(0, 'EffYuyaFootStomp', FOOT_EFC_FLAGS)
    assert BANK << 16 | i == ID_FOOTSTOMP, hex(BANK << 16 | i)
    return i


def build_bank(in_dir, xfbin_path, out_dir, log=print, foot_xfbin=None, body_xfbin=None, bayo=None, gion=None):
    """the bank: Rosalina's 42 entries emptied, then (in this order, each id asserted) the Stand on / off / rush flashes
    and the aura (0x2A - 0x2D), the Stand-off footprints (0x2E / 0x2F: foot_xfbin), and with the full set of inputs
    (foot_xfbin 4fgm01eff1, body_xfbin 4hws01col0, bayo: Bayonetta's vanilla ptcl, gion: gion.xfbin) the hit effects
    (0x30 - 0x36), the arm after-images (0x37 / 0x38), the foot flames (0x39), the move aura (0x3A), the onomatopoeia
    (0x3B - 0x3D), the distortion in the on / off flashes and the trail textures"""
    import efc as EFC
    import ptcl as P
    stem = 'yuya.010d0000'
    p = P.Ptcl(open(os.path.join(in_dir, stem + '.ptcl'), 'rb').read())
    e = EFC.Efc(open(os.path.join(in_dir, stem + '.efc'), 'rb').read())
    assert len(e.entries) == OLD_ENTRIES, len(e.entries)
    full = all((foot_xfbin, body_xfbin, bayo, gion))
    shaders = p.shader_count()
    tex = asbr_textures(xfbin_path, ASBR_TEXTURES)
    pt = piece_textures(tex)
    glow = p.emitter_bytes(*find_emitter(p, *TEMPLATE_GLOW))
    line = p.emitter_bytes(*find_emitter(p, *TEMPLATE_LINE))
    alpha = p.emitter_bytes(*find_emitter(p, *TEMPLATE_ALPHA))
    none = p.new_set('PtcYuyaNone', [null_emitter(p, glow)], ['none'])
    sets = {}
    dist = None
    if full:
        b = P.Ptcl(open(bayo, 'rb').read())
        dist = distortion_emitter(p, b, xfbin_path)
        assert p.shader_count() == shaders + 1, 'the distortion brought %d shaders' % (p.shader_count() - shaders)
    for name, pieces in (('PtcYuyaStandOn', STAND_ON), ('PtcYuyaStandOff', STAND_OFF),
                         ('PtcYuyaStandRush', STAND_RUSH)):
        ems, names = [], []
        for pc in pieces:
            for k, part in enumerate(slices(pc)):
                t = pt[pc['kind']] if part == (0.0, 1.0) else \
                    piece_textures(tex, uv_at(pc, (part[0] + part[1]) / 2))[pc['kind']]
                ems.append(piece_emitter(p, line if pc['kind'] == STREAK else glow, pc, t, part))
                names.append(pc['kind'] + ('' if part == (0.0, 1.0) else str(k)))
        if dist is not None and name != 'PtcYuyaStandRush':
            ems.append(bytearray(dist))
            names.append('distortion')
        sets[name] = p.new_set(name, ems, names)
    if full:
        sets.update(hit_sets(p, xfbin_path, {'add': glow, 'alpha': alpha, 'dir': line}))
    assert p.shader_count() == shaders + (1 if full else 0), 'a new emitter brought a shader'
    for i in range(OLD_ENTRIES):
        e.entries[i] = [e.entries[i][0], none + 1, 0, 0, 0]
    ids = [e.add(sets['PtcYuyaStandOn'] + 1, None, 0x100), e.add(sets['PtcYuyaStandOff'] + 1, None, 0x100),
           e.add(sets['PtcYuyaStandRush'] + 1, None, 0x100), e.add(0, 'EffYuyaStandAura', AURA_EFC_FLAGS)]
    assert [BANK << 16 | i for i in ids] == [ID_ON, ID_OFF, ID_RUSH, ID_AURA], ids
    if foot_xfbin:
        feet = [e.add(0, 'EffYuyaFootmark', FOOT_EFC_FLAGS), e.add(0, 'EffYuyaFootSole', FOOT_EFC_FLAGS)]
        assert [BANK << 16 | i for i in feet] == [ID_FOOTMARK, ID_FOOTSOLE], feet
    if full:
        more = [e.add(sets[n] + 1, None, 0x100) for n in HIT_SETS]
        more += [e.add(0, 'EffYuyaArmL', FOOT_EFC_FLAGS), e.add(0, 'EffYuyaArmR', FOOT_EFC_FLAGS),
                 e.add(0, 'EffYuyaFootFlame', FOOT_EFC_FLAGS), e.add(0, 'EffYuyaMoveAura', AURA_EFC_FLAGS)]
        more += [e.add(0, n, FOOT_EFC_FLAGS) for n, _c in GION_MODELS]
        more += [add_stomp(e), add_mark(e)]
        want = list(ID_HITS) + [ID_ARM_L, ID_ARM_R, ID_FOOTFLAME, ID_MOVEAURA, ID_GION_SWING, ID_GION_ATTACK,
                                ID_GION_STANDON, ID_FOOTSTOMP, ID_DRAINMARK]
        assert [BANK << 16 | i for i in more] == want, [hex(BANK << 16 | i) for i in more]
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, stem + '.ptcl'), 'wb').write(p.build())
    open(os.path.join(out_dir, stem + '.efc'), 'wb').write(e.build())
    write_aura(xfbin_path, tex, out_dir)
    if foot_xfbin:
        write_feet(foot_xfbin, out_dir)
    if full:
        write_arms(foot_xfbin, body_xfbin, out_dir)
        write_foot_flames(foot_xfbin, out_dir)
        write_move_aura(foot_xfbin, out_dir)
        write_gion(gion, out_dir)
        write_trails(xfbin_path, out_dir)
    log('bank: %d sets, %d entries (0x34A0000 - 0x34A0029 -> PtcYuyaNone; 0x%X - 0x%X new), shaders %d (%s)'
        % (len(p.sets), len(e.entries), ID_ON, (BANK << 16) + len(e.entries) - 1, p.shader_count(),
           'one added: the distortion' if full else 'none added'))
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


# the Extra_ ones (tools/acmd_ext_cave.py): Special_Hitbox's / Extended_Special_Hitbox's 41 / 43 params in the same order
# (bone, size, offsets, SFX level at the same indices), then the extras
HIT_CMDS = ('Hitbox', 'Special_Hitbox', 'Extended_Hitbox', 'Extended_Special_Hitbox', 'Extra_Special_Hitbox',
            'Extra_Extended_Special_Hitbox')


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
    """[(frame, cmd)] for a footprint carrier: the AttackImpact at each hit window's strongest hit (its farthest end), no
    AttackLine (he is hidden, no body to draw it from). The prints themselves are not here any more (report 2026-12-18,
    fighters/yuya/README.md "The feet move"): a Graphic_Effect2 is a one-shot effect placed once, on his bone at the
    request, so a print never travelled with him. tico.c draws them as world effects it moves every frame by handle
    (yy_pm_*: the neutral's footmarks on the kicks' line, the side's footmark over its walk and its steps' soles, the
    runner's newest sole). aim: FOOT_AIM's (kept for the carriers' names; the MSC has its own)"""
    out = []
    for f, hits in hit_windows(game_cmds) or []:
        h = max(hits, key=lambda c: (float(c.params[3]), float(np.hypot(*hit_points(c)[-1][1:]))))   # ties: farthest
        p = hit_points(h)[-1]
        size = r2(min(1.3, 0.8 + 0.03 * float(h.params[3])))
        out.append((f, C('Graphic_Effect2', IMPACT, 0, 0.0, r2(p[1]), r2(p[2]), 0.0, 0.0, 0.0, size,
                         0.0, 0.0, 0.0, 0.0, 0.0, 360.0, 0)))
    return out


def strip_feet(eff, log=print):
    """eff (Highway Star's effect.bin, an ACMDFile) changed in place: the footprint prints (EffYuyaFootmark /
    EffYuyaFootSole) dropped from the four carriers' scripts, what foot_effects makes now from a build that had them
    (each carrier keeps its impacts on their frames). Any other script with a print, or a carrier that can't be read
    as a timeline: an error. Returns {script name: prints dropped}"""
    carriers = {acmd.crc(n): n for n in FOOT_AIM}
    stray = [hex(h) for h, sc in eff.scripts.items() if h not in carriers and
             any(is_effect(c) and c.params and c.params[0] in (ID_FOOTMARK, ID_FOOTSOLE) for c in sc)]
    if stray:
        raise SystemExit('footprints outside the carriers: %s' % stray)
    done = {}
    for h, n in carriers.items():
        sc = eff.scripts.get(h)
        if sc is None:
            raise SystemExit('no %s script' % n)
        tl = timeline(sc)
        if tl is None:
            raise SystemExit('%s: not a FRAME / WAIT script' % n)
        keep = [(f, c) for f, c in tl if not (is_effect(c) and c.params and c.params[0] in (ID_FOOTMARK, ID_FOOTSOLE))]
        done[n] = len(tl) - len(keep)
        eff.scripts[h] = from_timeline(keep) + [acmd.Command(acmd.END)]
        log('  %s: %d prints dropped, %d commands kept' % (n, done[n], len(keep)))
    return done


def rush_call(c, fk, slot, frame):
    """the Stand Rush flash in place of the placeholder: on bone 0 at his spine's (joint 12) place that frame (the
    set's streaks lie in the call's XY plane: Y 90 turns that to the screen, local YZ), else on joint 12 as it was"""
    bone = fk.by_joint.get(RUSH_BONE)
    anim = fk.slot_anims.get(slot) if slot is not None else None
    if bone is None or anim is None:
        return acmd.Command(c.ident, [ID_RUSH] + list(c.params[1:]))
    p = fk.rig.world(anim, int(round(frame)))[bone][:3, 3]
    # 1219p: Terminate 0 places on the world axes (X along the facing, Y up, Z depth: README "Hit effects on the
    # victim"), so the spine's forward offset (the model's Z) goes in X
    return C('Graphic_Effect2', ID_RUSH, 0, r2(p[2]), r2(p[1]), 0.0, 0.0, 90.0, 0.0,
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


# ================================================================ hitfx: hit effects, shake, smears, onomatopoeia
# `yuya_fx.py hitfx` reworks the installed effect scripts (the chain's, g1g7's) in place of the first build's attack
# effects:
# - hit effects by ASBR's strength: a hitbox's SFXLevel is ASBR's strength (yuya_acmd.convert: level_raw L / M / H ->
#   0 / 1 / 2) and a set knockback (FKB > 0) is ASBR's DAMAGE_ID_RUSH (the rushes' hits, hit03). Per hit window the
#   strongest level among its boxes (any rush box: RUSH) picks the sets: PtcYuyaHit* + PtcYuyaInk* (ecmn_common_hit00 L,
#   01 M, 02 H, 03 rush). ACMD does not run in hitlag, so the effect is played on the frame after the hit (when the
#   victim's hitlag ends): from the window's frame to its end, every frame, `Float_Var_Compare(VAR_13, ==, 0) True{
#   Hit_Check(0, since the move started, a hurtbox) True{ the two effects, QUAKE(3) on a heavy hit, VAR_13 = 1 } }`,
#   VAR_13 set to 0 at the window's start (VAR_13: free in his scripts and MSC, a per-object cave variable). Hit_Check
#   since the move started: a later window plays on its first frame once anything has hit (Hit_Reset would cut the
#   hit-cancels that read the same log). Placed on the victim hit, at the point of his body nearest the box's centre
#   that frame (forward kinematics of the slot's own animation; VAR_PY below), at HIT_SIZE. The shake: QUAKE kind 3 (M) on heavy (H) hits only (clip e3: the light and medium hits
#   don't shake the camera, the heavy one does); none on rush hits. No RNG, no knockback / damage / hitlag change.
# - the swing smears: ASBR's nuccChunkTrail windows (TRAILS) as Sword_Glow between the two bones (each a joint and an
#   offset by FK at the window's middle), Terminate_Sword_Glow at the off time; the AttackLine dropped where a smear
#   is drawn.
# - the onomatopoeia: ASBR's ME_GION_BEGIN commands with a common glyph (GIONS): the glyph at the bone's place (FK)
#   plus its screen offset (forward, up) at the PRM scale, turned to the camera (Y 90: either side reads right).
# - the side special's arm after-images (Highway Star's specials / hsspecialairs).
# - the Stand Rush: the flash at his spine1 and his body greyed (Color_Overlay) and faded back over 36 frames
#   (Change_Overlay to alpha 0), ended with Terminate_Overlays at the script's end. See-through is not possible from
#   ACMD (no command sets a fighter's model alpha): the grey overlay alone.
VAR_HIT = 0x0F00030D                     # VAR_13
VAR_VX = 0x0F00030E                      # VAR_14: the effect's forward offset (in: the box's; out: the victim's place)
# The hit effect at the victim (report 2026-12-19: "many of Yuya and Highway Star's hit effects still happen on their
# bodies rather than the opponent being hit"; README "Hit effects on the victim"). Two causes:
# 1. The axes. Graphic_Effect2's last word (Terminate) is EffectModule's place flag (its handler 0x02BDEBAC passes
#    `Terminate != 0` as vt +0x4C's flag): 0 = the bone's world position plus the offsets on the WORLD axes, X x the
#    owner's facing (PostureModule vt +0x74), Z the world depth (0x02C2A514: no bone turn, no model scale); 1 = the
#    bone's full matrix. Vanilla bone-0 calls agree (Rosalina / the borrowed fighters: Terminate 0 puts the forward
#    offset in X, Terminate 1 in Z). Every hit poll had Terminate 0 with the forward offset in Z: drawn in the
#    camera's depth, horizontally at his (or Highway Star's) own origin, so on his body whatever the box's reach.
# 2. The place. Even forward, the strongest box's centre is often on or near him (a big box, a box on his arm), and a
#    Stand-on hit polled in his own script, or Highway Star's offset from him, has no victim in it.
# Now the effects (Terminate 0, so world units along his facing) go at the victim hit: the point of the victim's body
# nearest the box's centre. His body is taken as a box VICTIM_R either side of his position (the PostureModule's, his
# feet) and VICTIM_LO - VICTIM_HI above it; the box's centre (FK of the slot's animation that frame, x BOX_SCALE: the
# model's size) is clamped into it: forward Vf + clamp(Bf - Vf, -R, R), up Vy + clamp(By - Vy, LO, HI). The box inside
# him: the box's centre; the box beside him: his near side at the box's height. Worked out at the hit by a script of
# its own each file CALLs (VICTIM_SCRIPT) with the box in VAR_14 / VAR_15; it leaves the place in VAR_14 / VAR_15:
# - body (a fighter): the victim is Target 2 (the newest hit record of his attack, else the fighter whose last attacker
#   he is: the poll runs after the hitlag, when the hit's record can already be gone), Position_Offset_Get
#   RelativeTo 1 (forward along his facing, up); Target_Slot_Get 0: nobody, the box's centre kept.
# - Highway Star (an article: Targets 1 / 2 / 12 find nobody from an article's script, position_vars_cave.py find_self
#   matches fighters' WorkModules only): per player slot, Got_Hit_Check(slot, When, 513 = his body hit by a
#   projectile, From 13 = by Yuya's slot: an article's hit counts as its owner's) and that slot's offset from Highway
#   Star (slot targets do work from an article: position_vars ext_t_slot, acmd_ext h_poget's own posture). When 0
#   first (hit since his status started), then When 1 (hit this frame) over it: a fighter hit this frame wins over one
#   still in an earlier hit's status; highest slot last. None: the box's centre kept.
# VAR_11 / VAR_12 / VAR_15 are free in both objects (their scripts and MSC: body VAR_16 - 31, VAR_20 / VAR_30 in his
# game script; Highway Star VAR_0 - 3), as VAR_13 / VAR_14 were; each is set and read in the one frame of the hit.
VAR_PY = 0x0F00030F                      # VAR_15: the effect's up offset (in: the box's; out: the victim's place)
VAR_VF = 0x0F00030C                      # VAR_12: the victim's forward offset (and the body's slot / the not-found mark)
VAR_VY = 0x0F00030B                      # VAR_11: the victim's up offset
VAR_NEG = 0x00400000                     # acmd_vars: |NEG on a variable in a number field
VICTIM_R = 3.5                           # half his width (Mario's / Marth's torso about 3 - 4 units)
VICTIM_LO, VICTIM_HI = 2.0, 13.0         # his body's height range over his feet (Kirby's top 7, Mario's 11, Marth's 16)
BOX_SCALE = 1.15                         # the boxes' FK (model units) -> world: fighter_param 44 (README "scale"); Highway
#                                          Star's posture scale is Yuya's size (tico.c yy_scale: 1.15 without mushrooms)
NOT_FOUND = 9999.0                       # Highway Star's search: VAR_12 untouched = no slot matched
GOT_HIT_KINDS, GOT_HIT_FROM_OWNER = 513, 13   # body hit (1) + by a projectile (512); From 13: the owner's slot
VICTIM_SCRIPT = {'body': 'YuyaHitFxVictim', 'tico': 'HsHitFxVictim'}   # new scripts (ModAnimNames.txt), CALLed
TRUE_ID, ELSE_ID = 0xA5BD4F32, 0x895B9275
HIT_ID = {HIT_L: (0x34A0030, 0x34A0034), HIT_M: (0x34A0031, 0x34A0035), HIT_H: (0x34A0032, 0x34A0036),
          HIT_RUSH: (0x34A0033, None)}
HIT_QUAKE = {HIT_H: 3}
HIT_POLL_MAX = 24                        # frames a window is polled at most
RUSH_OVERLAY = (160.0, 160.0, 170.0, 200.0)   # Color_Overlay: grey (ASBR: the user grey and see-through, clip d2)
RUSH_FADE = 36.0                         # Change_Overlay's transition: back over 0.6 s (clip d2: 0.5 - 0.8 s)
SPINE1 = {'body': '4fgm01t0 spine1', 'tico': '4hws01t0 spine1'}

# ASBR's trails (4fgm01mot1 / 4hws01mot1.xfbin nuccChunkTrail, decoded: two bones, the billboard, samples, the on / off
# times in anm frames): anm -> [(bone 1, bone 2, texture, samples, [(on, off)])]. Left out: atk_4nage_hit / 6nage_hit
# (5 trails each on 4hws01leg1, the leg model Highway Star's throws swap in: not in his Smash rig).
TRAILS = {
    '4fgm01_atk_2h': [('4fgm01t0 r foot', '4fgm01t0 r calf', 'ecmn_trail00', 4, [(5, 10)])],
    '4fgm01_atk_5m': [('ecmn_dmy001', 'ecmn_dmy002', 'ecmn_trail00', 4, [(3, 7)])],
    '4fgm01_atk_8h': [('ecmn_dmy002', 'ecmn_dmy003', 'ecmn_trail00', 4, [(4, 5)])],
    '4fgm01_bas_recovery': [('4fgm01t0 r foot', '4fgm01t0 r toe0', 'ecmn_trail00', 4, [(1, 4)]),
                            ('4fgm01t0 l foot', '4fgm01t0 l toe0', 'ecmn_trail00', 4, [(1, 4)])],
    '4fgm01_bas_air_recovery': [('4fgm01t0 r foot', '4fgm01t0 r toe0', 'ecmn_trail00', 4, [(2, 6)]),
                                ('4fgm01t0 l foot', '4fgm01t0 l toe0', 'ecmn_trail00', 4, [(2, 5)])],
    '4hws01_atk_s_2m': [('4hws01t0 l finger2', '4hws01t0 l arm bone06', 'ecmn_trail00', 4, [(4, 7)])],
    '4hws01_atk_s_5h': [('4hws01t0 r finger1', '4hws01t0 r finger4', 'ecmn_trail00', 5, [(7, 10)])],
    '4hws01_atk_s_8m': [('4hws01t0 r finger1', '4hws01t0 r finger4', 'ecmn_trail00', 8, [(3, 5)]),
                        ('4hws01t0 l finger1', '4hws01t0 l finger4', 'ecmn_trail00', 8, [(8, 9)])],
    '4hws01_bas_s_air_recovery': [('4hws01t0 r foot', '4hws01t0 r toe0', 'ecmn_trail00', 4, [(1, 4)]),
                                  ('4hws01t0 l foot', '4hws01t0 l toe0', 'ecmn_trail00', 2, [(1, 4)])],
    '4hws01_spa_04': [('4hws01t0 r finger22', '4hws01t0 r hand', 'ecmn_sword_trail00', 8, [(7, 10), (16, 19)]),
                      ('4hws01t0 l finger22', '4hws01t0 l hand', 'ecmn_sword_trail00', 8, [(12, 15)])],
    '4hws01_spa_06': [('ecmn_dmy001', 'ecmn_dmy002', 'ecmn_trail02', 15, [(16, 24)])],
    '4hws01_spa_07': [('4hws01t0 r finger2', '4hws01t0 r arm bone06', 'ecmn_trail00', 4, [(8, 11)])],
    '4hws01_spa_08_hit': [('4hws01t0 l finger1', '4hws01t0 l finger4', 'ecmn_trail00', 5, [(5, 8)])],
}
TRAIL_FADE = 2

# ASBR's ME_GION_BEGIN with a common glyph (4fgm01prm / 4hws01prm: the anm, its frame, the bone, the gion id -> our
# model, the screen offset (px: x forward, y down), the scale). Left out: the 4FGM_* glyphs (encrypted, above), the walk /
# run / crouch / down steps (CMN_WALK at toe0 frames 16 / 33, CMN_RUN_LOOP, CMN_CROUCH, CMN_DMG_DOWN_01 / 02).
GIONS = [
    ('4fgm01_atk_2h', 8, '4fgm01t0 r foot', ID_GION_SWING, (-50, -70), 0.8),             # ATK_2H CMN_ATK_M_CURVE
    ('4fgm01_spa_03', 5, '4fgm01t0 r hand', ID_GION_ATTACK, (50, 10), 0.7),              # SPA_03 CMN_ATK_H_STRAIGHT
    ('4fgm01_spa_03_01', 5, '4fgm01t0 r hand', ID_GION_ATTACK, (300, 80), 0.7),          # SPA_05
    ('4fgm01_spa_03_02', 5, '4fgm01t0 r hand', ID_GION_ATTACK, (275, -120), 0.7),        # SPA_06
    ('4fgm01_spa_03_03', 5, '4fgm01t0 r hand', ID_GION_ATTACK, (275, -130), 0.7),        # SPA_07
    ('4hws01_atk_s_5h', 8, '4hws01t0 r hand', ID_GION_SWING, (-75, 0), 0.8),             # HS ATK_S_5H CMN_ATK_M_CURVE
]
ARM_CLIP = '4hws01_spa_05'
ARM_FRAMES = range(16, 39, ARM_EVERY)    # the punches' frames (ACMD), a copy of each arm every ASBR frame
ARM_BONES = {'l': 0x7DB, 'r': 0x7DD}     # his LHandN / RHandN (0x7D0 + jtb entry; 0x7DC / 0x7DE up to 1219e)
BULLET_SLOT = 0x266                      # body 0x266 (StandOnAttackDashHit): its effect script empty (1219l, below)


def block(cond, body, else_body=None):
    """cond + True{body} [Else{else_body}]: the block lengths in words (True's own 2, its body, Else's 2)"""
    bw = sum(words(c) for c in body)
    if else_body is None:
        return list(cond) + [acmd.Command(TRUE_ID, [2 + bw])] + list(body)
    ew = sum(words(c) for c in else_body)
    return (list(cond) + [acmd.Command(TRUE_ID, [2 + bw + 2])] + list(body) + [acmd.Command(ELSE_ID, [2 + ew])]
            + list(else_body))


def extents(cmds):
    """[(start, end)] command index ranges of every block's body"""
    pos, at = [], 0
    for c in cmds:
        pos.append(at)
        at += words(c)
    out = []
    for i, c in enumerate(cmds):
        if c.ident in BLOCKS and c.params:
            end_w = pos[i] + int(c.params[0])
            j = i + 1
            while j < len(cmds) and pos[j] < end_w:
                j += 1
            out.append((i + 1, j))
    return out


def segments(cmds):
    """[(frame, [cmds])] a script cut at its top-level FRAME / WAIT (a block kept whole with the frame it starts in),
    or None when a FRAME / WAIT or a loop is inside a block"""
    inner = set()
    for a, b in extents(cmds):
        inner.update(range(a, b))
    out, at = [(0.0, [])], 0.0
    for i, c in enumerate(cmds):
        if c.ident == acmd.END:
            continue
        if c.name in ('Set_Loop', 'Goto', 'JUMP', 'CALL'):
            return None
        if c.name in ('FRAME', 'WAIT'):
            if i in inner:
                return None
            at = max(at, float(c.params[0])) if c.name == 'FRAME' else at + float(c.params[0])
            out.append((at, []))
            continue
        out[-1][1].append(c)
    return out


def merge(segs, items):
    """segments + [(frame, [cmds])] -> one FRAME-only script (items after a frame's own commands)"""
    at = {}
    for f, cs in segs:
        at.setdefault(f, []).extend(cs)
    for f, cs in items:
        at.setdefault(float(f), []).extend(cs)
    out = []
    for f in sorted(at):
        if not at[f]:
            continue
        if f > 0:
            out.append(C('FRAME', float(f)))
        out.extend(at[f])
    return out + [acmd.Command(acmd.END)]


def flat_windows(cmds):
    """hit windows [(start, end, [boxes])] of a game script whose blocks hold no FRAME / WAIT (both branches of an If
    counted: his Stand branches only set flags); None for loops / timing inside a block"""
    segs = segments(cmds)
    if segs is None:
        return None
    out, live = [], False
    for f, cs in segs:
        for c in cs:
            if c.name in HIT_CMDS:
                if not live:
                    out.append([f, None, []])
                    live = True
                if out[-1][0] == f:
                    out[-1][2].append(c)
            elif c.name == 'Remove_All_Hitboxes' and live:
                out[-1][1] = f
                live = False
    for w in out:
        if w[1] is None:
            w[1] = w[0] + HIT_POLL_MAX
    return [tuple(w) for w in out]


def window_level(boxes):
    if any(float(h.params[6]) > 0 for h in boxes):
        return HIT_RUSH
    return (HIT_L, HIT_M, HIT_H)[max(0, min(2, max(int(h.params[19]) for h in boxes)))]


def hit_effect_cmds(level, pos=None, z_var=None, ink=True):
    """the hit's two effects (+ the shake) at the place the victim script left in VAR_14 (forward) / VAR_15 (up), on
    bone 0 with Terminate 0: world axes, X along the facing (the game's x facing), Z the depth 0. (pos / z_var: kept for
    the callers; the place is always the variables'.) The ink (black, alpha blended) is made first and the flash
    (additive) after it, so the flash draws over it as in ASBR (clip e3: the hit's middle bright on its first frames;
    eft draws a manager's sets in the order they were made: not checked in game). ink False: the flash set alone
    (Highway Star's own hit, 4hws01_eff_hit01, never emits its splash / ink records: docs/asbr-particle-code.md
    section 6)"""
    flash, ink = HIT_ID[level][0], HIT_ID[level][1] if ink else None
    out = []
    for gid in (ink, flash):
        if gid:
            out.append(C('Graphic_Effect2', gid, 0, var_word(VAR_VX), var_word(VAR_PY), 0.0, 0.0, 0.0, 0.0, HIT_SIZE,
                         0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0))
    if level in HIT_QUAKE:
        out.append(C('QUAKE', HIT_QUAKE[level]))
    return out


def box_world(pos):
    """a box centre (model space: depth, up, forward) -> (forward, up) in world units from his origin"""
    return r2(float(pos[2]) * BOX_SCALE), r2(float(pos[1]) * BOX_SCALE)


def victim_call(pos, kind='body'):
    """the box's centre into VAR_14 / VAR_15 and the victim script CALLed: the place in VAR_14 / VAR_15 after it"""
    f, u = box_world(pos)
    return [C('SET_FLOAT', f, VAR_VX), C('SET_FLOAT', u, VAR_PY), C('CALL', acmd.crc(VICTIM_SCRIPT[kind].lower()))]


def hit_poll(level, pos, z_var=None, pre=(), ink=True, kind='body'):
    """VAR_13 == 0 True{ Hit_Check(0, 0, 2) True{ the box into VAR_14 / 15, CALL the victim script, the effects there,
    the shake, VAR_13 = 1 } }"""
    inner = list(pre) + victim_call(pos, kind) + hit_effect_cmds(level, ink=ink) + [C('SET_FLOAT', 1.0, VAR_HIT)]
    return block([C('Float_Var_Compare', VAR_HIT, 0, 0.0)], block([C('Hit_Check', 0, 0, 2)], inner))


def clamp_into(out_var, v_var, lo, hi):
    """out_var = v + clamp(out_var - v, lo, hi), v the victim's offset in v_var (v_var is left as -v)"""
    return ([C('SUB_FLOAT_2', out_var, v_var)] +
            block([C('Float_Var_Compare', out_var, 5, float(hi))], [C('SET_FLOAT', float(hi), out_var)]) +
            block([C('Float_Var_Compare', out_var, 4, float(lo))], [C('SET_FLOAT', float(lo), out_var)]) +
            [C('SET_FLOAT', var_word(v_var | VAR_NEG), v_var), C('SUB_FLOAT_2', out_var, v_var)])


def victim_offsets(target):
    """the target's offset from this object: forward along this object's facing (VAR_12), up (VAR_11)"""
    return [C('Position_Offset_Get', target, 0, 1, VAR_VF), C('Position_Offset_Get', target, 1, 1, VAR_VY)]


def victim_place():
    """VAR_14 / VAR_15 (the box) clamped into the victim's body: his offsets in VAR_12 / VAR_11"""
    return (clamp_into(VAR_VX, VAR_VF, -VICTIM_R, VICTIM_R) + clamp_into(VAR_PY, VAR_VY, VICTIM_LO, VICTIM_HI))


def victim_script(kind):
    """the CALLed script: the victim's place from the box's in VAR_14 / VAR_15 (README "Hit effects on the victim")"""
    if kind == 'body':
        out = [C('Target_Slot_Get', 2, VAR_VF)] + block([C('Float_Var_Compare', VAR_VF, 1, 0.0)],
                                                         victim_offsets(2) + victim_place())
    else:
        out = [C('SET_FLOAT', NOT_FOUND, VAR_VF)]
        for when in (0, 1):
            for slot in range(1, 9):
                out += block([C('Got_Hit_Check', 2 + slot, when, GOT_HIT_KINDS, GOT_HIT_FROM_OWNER)],
                             victim_offsets(2 + slot))
        out += block([C('Float_Var_Compare', VAR_VF, 1, NOT_FOUND)], victim_place())
    return out + [acmd.Command(acmd.END)]


def add_victim_script(eff, kind):
    eff.scripts[acmd.crc(VICTIM_SCRIPT[kind].lower())] = victim_script(kind)


def old_poll_at(cmds, i):
    """an hit poll starting at cmds[i] (any build: the box's centre in its effects, or the victim's call): (end index,
    level, pos, ink) or None"""
    c = cmds[i]
    if not (c.name == 'Float_Var_Compare' and c.params == [VAR_HIT, 0, 0.0] and i + 4 < len(cmds) and
            cmds[i + 1].ident == TRUE_ID and cmds[i + 2].name == 'Hit_Check' and cmds[i + 2].params == [0, 0, 2] and
            cmds[i + 3].ident == TRUE_ID):
        return None
    j = i + 4
    body = []
    while j < len(cmds) and not (cmds[j].name == 'SET_FLOAT' and cmds[j].params == [1.0, VAR_HIT]):
        body.append(cmds[j])
        j += 1
    if j >= len(cmds):
        return None
    ges = [x for x in body if x.name == 'Graphic_Effect2']
    lv = {v[0]: k for k, v in HIT_ID.items()}
    level = next((lv[x.params[0]] for x in ges if x.params[0] in lv), None)
    if level is None:
        return None
    ink = any(x.params[0] in INK_IDS for x in ges)
    sets = [x for x in body if x.name == 'SET_FLOAT' and x.params[1] in (VAR_VX, VAR_PY)]
    if sets:                                     # already this build's: the box's centre back from its world value
        f = next(x.params[0] for x in sets if x.params[1] == VAR_VX)
        u = next(x.params[0] for x in sets if x.params[1] == VAR_PY)
        pos = (0.0, u / BOX_SCALE, f / BOX_SCALE)
    else:
        g = ges[0].params
        z = g[4]
        if isinstance(z, float) and z == var_word(VAR_VX):      # body 0x266's bullets: no box (MSC hits)
            pos = (0.0, BODY_CENTRE[1], 0.0)
        else:
            pos = (0.0, float(g[3]), float(z))
    return j + 1, level, pos, ink


def victim_rework(eff, kind, log=print):
    """every hit poll of an effect.bin (hitfx's, any build) placed at the victim (the box's centre kept as the
    input), the victim script added. Polls are top-level (hitfx merges them at their frames): one inside another block
    is refused. The number of polls"""
    n = 0
    vh = acmd.crc(VICTIM_SCRIPT[kind].lower())
    for h, sc in list(eff.scripts.items()):
        if h == vh:
            continue
        inner = set()
        for a, b in extents(sc):
            inner.update(range(a, b))
        out, i, k = [], 0, 0
        while i < len(sc):
            p = old_poll_at(sc, i)
            if p is None:
                out.append(sc[i])
                i += 1
                continue
            if i in inner:
                raise SystemExit('0x%08X: a hit poll inside another block (command %d): not reworked' % (h, i))
            end, level, pos, ink = p
            out += hit_poll(level, pos, ink=ink, kind=kind)
            i = end
            k += 1
        if k:
            eff.scripts[h] = out
            n += k
    add_victim_script(eff, kind)
    log('victim: %s %d polls at the victim, %s added' % (kind, n, VICTIM_SCRIPT[kind]))
    return n


class Pose:
    """model-space places of a kind's bones on a record's animation"""
    def __init__(self, rig, anim):
        import yuya_acmd as Y
        self.rig, self.anim, self.Y = rig, anim, Y
        self.by_joint = {Y.acmd_joint(j): n for n, j in rig.joints.items()}

    def world(self, frame):
        return self.rig.world(self.anim, int(round(frame)))

    def box(self, frame, h):
        bone = self.by_joint.get(h.params[2])
        off = np.array([float(x) for x in h.params[9:12]])
        if bone is None:
            return off
        W = self.world(frame)[bone]
        R = W[:3, :3] / np.linalg.norm(W[:3, :3], axis=0, keepdims=True)
        return W[:3, 3] + R @ off

    def bone_at(self, frame, asbr_name):
        b = self.rig.bone(asbr_name)
        return None if b is None else self.world(frame)[b][:3, 3]

    def on_joint(self, frame, asbr_name):
        """(ACMD joint id, offset in its frame) of an ASBR bone, or None"""
        b = self.rig.bone(asbr_name)
        if b is None:
            return None
        j = self.rig.attach(b)
        W = self.world(frame)
        off = self.Y.to_local(W[j], W[b][:3, 3])
        return self.Y.acmd_joint(self.rig.joints[j]), off


def anm_frame(rec, anm, f):
    """an anm frame of the record's clip -> the ACMD frame (FRAME(n) is game frame n + 1), or None (another clip)"""
    import yuya_acmd as Y
    clip = rec['clips'][0]
    if clip[:clip.index('[')] != anm:
        return None
    lo = int(clip[clip.index('[') + 1:-1].split('-')[0])
    return float(Y.timing_of(rec)['real_frame'](f - lo) - 1)


def clip_of(rec):
    clip = rec['clips'][0]
    return clip[:clip.index('[')]


def trail_items(rec, pose, windows, log):
    out = []
    anm = clip_of(rec)
    busy = []
    for b1, b2, texname, samples, wins in TRAILS.get(anm, []):
        for on, off in wins:
            f0, f1 = anm_frame(rec, anm, on), anm_frame(rec, anm, off)
            if any(a < f1 and f0 < b for a, b in busy):
                log('  %s: trail %s - %s at %g - %g left out: one Sword_Glow at a time' % (anm, b1, b2, f0, f1))
                continue
            mid = (f0 + f1) / 2.0
            p1, p2 = pose.on_joint(mid, b1), pose.on_joint(mid, b2)
            if p1 is None or p2 is None:
                # ASBR's animated dummies (ecmn_dmy*): the strongest box of the window under way, from its joint to
                # its centre
                hs = [w for w in windows if w[0] <= f1 and f0 <= w[1]]
                if not hs:
                    log('  %s: trail on %s / %s: no bone and no hit window: left out' % (anm, b1, b2))
                    continue
                h = max(hs[0][2], key=lambda c: float(c.params[3]))
                off = np.array([float(x) for x in h.params[9:12]])
                p1, p2 = (h.params[2], off * 0.25), (h.params[2], off)
            busy.append((f0, f1))
            (j1, o1), (j2, o2) = p1, p2
            out.append((f0, [C('Sword_Glow', TRAIL_IDS[texname], 0, samples, j1, r2(o1[0]), r2(o1[1]), r2(o1[2]),
                               j2, r2(o2[0]), r2(o2[1]), r2(o2[2]), 1, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0,
                               0, 0, 0, 0xB, 1)]))
            out.append((max(f1, f0 + 1), [C('Terminate_Sword_Glow', TRAIL_FADE)]))
    return out


def gion_items(rec, pose):
    out = []
    anm = clip_of(rec)
    for g_anm, f, bone, gid, (ox, oy), scale in GIONS:
        if g_anm != anm:
            continue
        fr = anm_frame(rec, anm, f)
        p = pose.bone_at(fr, bone)
        if p is None:
            continue
        # (1219p: forward in X, Terminate 0's world axes; it was in Z, the depth)
        out.append((fr, [C('Graphic_Effect2', gid, 0, r2(p[2] + ox * GION_UNIT), r2(p[1] - oy * GION_UNIT), 0.0,
                           0.0, 90.0, 0.0, scale, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)]))
    return out


def arm_items(rec):
    if clip_of(rec) != ARM_CLIP:
        return []
    return [(float(f), [C('Graphic_Effect2', ID_ARM_L if s == 'l' else ID_ARM_R, ARM_BONES[s], 0.0, 0.0, 0.0,
                          0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0) for s in 'lr']) for f in ARM_FRAMES]


def rush_rework(cmds, pose, at_frames):
    """the rush blocks (VAR_30 == 1: the flash) with the flash at spine1 that frame and the body greyed"""
    out, at = [], 0.0
    i = 0
    while i < len(cmds):
        c = cmds[i]
        if c.name == 'FRAME':
            at = float(c.params[0])
        if (c.name == 'Float_Var_Compare' and i + 3 < len(cmds) and cmds[i + 1].ident == TRUE_ID
                and cmds[i + 2].name == 'Graphic_Effect2' and cmds[i + 2].params[0] == ID_RUSH):
            body = []
            j = i + 2
            while j < len(cmds) and cmds[j].name != 'FRAME' and cmds[j].ident != acmd.END:
                body.append(cmds[j])
                j += 1
            p = pose.bone_at(at, SPINE1['body'])
            ge = list(body[0].params)
            if p is not None:
                ge[2:5] = [r2(p[2]), r2(p[1]), 0.0]     # 1219p: forward in X (Terminate 0: world axes)
            body[0] = acmd.Command(body[0].ident, ge)
            body += [C('Color_Overlay', *RUSH_OVERLAY), C('Change_Overlay', RUSH_FADE, *(RUSH_OVERLAY[:3] + (0.0,)))]
            out += block([c], body)
            at_frames.append(at)
            i = j
            continue
        out.append(c)
        i += 1
    return out


def drop_ids(ids):
    return lambda c: is_effect(c) and bool(c.params) and c.params[0] in ids


def hitfx_script(kind, h, eff, game, rec, rig, log, bullet=False, rush=False):
    """eff.scripts[h] reworked; a short note"""
    if bullet:
        # 1219l: the dash attack follow-up plays at a rate (tools/yuya_followups_acmd.py G7_RATE) and its hits land
        # when the fighter is reached, so per-motion-frame polls would miss them: yuya.c draws each impact from MSC on
        # the hit that lands (yy_dh_impact, AttackModule 0x2727), and the script is empty (as yuya_followups_acmd.py
        # --patch leaves it)
        eff.scripts[h] = [acmd.Command(acmd.END)]
        return 'emptied (its impacts: yuya.c yy_dh_impact)'
    esc = eff.scripts.get(h, [acmd.Command(acmd.END)])
    if esc and esc[0].name == 'JUMP':
        return None
    gsc = game.scripts.get(resolve(game, h), [])
    windows = flat_windows(gsc)
    if windows is None:
        log('  %s 0x%08X: game script with loops / timing in a block: no hit effects' % (kind, h))
        windows = []
    pose = Pose(rig, rec['motion']) if rec and rec['motion'] in rig.omos else None
    has_trail = bool(rec and pose and TRAILS.get(clip_of(rec)))
    impacts = []
    at = 0.0
    for c in esc:
        if c.name == 'FRAME':
            at = float(c.params[0])
        elif c.name == 'WAIT':
            at += float(c.params[0])
        elif is_effect(c) and c.params and c.params[0] == IMPACT:
            impacts.append((at, c))
    gone = (IMPACT, LINE)       # ASBR draws no line on a swing without a trail (report 2026-12-19: drop_lines)
    rush_frames = []
    base = clean(esc, drop_ids(gone))
    if rush and pose:
        base = rush_rework(base, pose, rush_frames)
    segs = segments(base)
    if segs is None:
        log('  %s 0x%08X: effect script with loops / timing in a block: left as it is' % (kind, h))
        return None
    items = []
    for f, end, boxes in windows:
        lvl = window_level(boxes)
        top = max(boxes, key=lambda b: float(b.params[3]))
        imp = [c for fi, c in impacts if abs(fi - f) < 1.5]
        items.append((f, [C('SET_FLOAT', 0.0, VAR_HIT)]))
        for g in range(int(f) + 1, int(min(end, f + HIT_POLL_MAX)) + 2):
            if pose is not None:
                p = pose.box(g, top)
            elif imp:
                p = [float(x) for x in imp[0].params[2:5]]
            else:
                p = hit_points(top)[0]
            items.append((float(g), hit_poll(lvl, p, ink=kind != 'tico', kind=kind)))
    if pose is not None:
        items += trail_items(rec, pose, windows, log)
        items += gion_items(rec, pose)
    if rec:
        items += arm_items(rec)
    if rush_frames:
        import yuya_acmd as Y
        last = float(Y.timing_of(rec)['length']) - 1.0
        items.append((max(last, max(rush_frames) + 1), [C('Terminate_Overlays')]))
    if not items and segs == segments(esc):
        return None
    eff.scripts[h] = merge(segs, items)
    return '%d windows, %d trail / gion / arm items' % (len(windows),
                                                        sum(1 for _f, cs in items if cs and cs[0].name in (
                                                            'Sword_Glow', 'Graphic_Effect2')))


def drop_lines(eff, log=print):
    """Smash's AttackLine (0x100008D, made by `scripts` before the hit effects) dropped from every script of an
    effect.bin, with the LAST_EFFECT_* after it and the blocks / loops around it shortened (clean): ASBR draws no
    line on a swing whose animation has no trail (report 2026-12-19; hitfx keeps it out of new builds). The number of
    commands dropped"""
    n = 0
    for h, sc in list(eff.scripts.items()):
        k = sum(1 for c in sc if is_effect(c) and c.params and c.params[0] == LINE)
        if k:
            eff.scripts[h] = clean(sc, drop_ids((LINE,)))
            n += k
    log('drop-lines: %d AttackLine commands dropped' % n)
    return n


INK_IDS = (0x34A0034, 0x34A0035, 0x34A0036)      # PtcYuyaInkL / M / H


def drop_ink(eff, log=print):
    """the hit sets' ink (PtcYuyaInk*: the black splash / ink flipbooks, the grey shock) dropped from every script of an
    effect.bin, cleanly (report 2026-12-19, docs/asbr-particle-code.md section 6: Highway Star's own hit effect,
    4hws01_eff_hit01, is hit00 with its splash and ink pieces never emitted: only stop keys). The commands dropped"""
    n = 0
    for h, sc in list(eff.scripts.items()):
        k = sum(1 for c in sc if is_effect(c) and c.params and c.params[0] in INK_IDS)
        if k:
            eff.scripts[h] = clean(sc, drop_ids(INK_IDS))
            n += k
    log('drop-ink: %d ink commands dropped' % n)
    return n


def records_by_script(kind, eff, table, hashes, recs):
    """{script crc: record} (a Stand-on / Highway Star script by its own name, a slot's by the motion table)"""
    out = {}
    for r in recs:
        if r['kind'] != kind or not r.get('clips'):
            continue
        h = acmd.crc(r['script'].lower()) if r.get('script') else None
        if h in eff.scripts and h not in table:
            out.setdefault(h, r)
            continue
        want = int(r['hash'], 16) if r.get('hash') else None
        for i, x in enumerate(hashes):
            if x == want and i < len(table) and table[i]:
                out.setdefault(table[i], r)
    return out


def build_hitfx(a, log=print):
    import json
    import mtable
    import yuya_acmd as Y
    if os.path.abspath(a.base) != os.path.abspath(a.out):
        if os.path.isdir(a.out):
            raise SystemExit('%s exists: give a new folder' % a.out)
        shutil.copytree(a.base, a.out)
    mo = Y.Motions(a.rpx)
    recs = []
    for path in a.motions:
        d = json.load(open(path))
        recs += d['body'] + d['tico']
    rigs = {'body': Y.Rig(a.skeleton, os.path.join(a.model, 'body', 'c00', 'model.vbn'),
                          os.path.join(a.motion, 'body', 'main.pac')),
            'tico': Y.Rig(a.tico_skeleton, os.path.join(a.model, 'tico', 'c00', 'model.vbn'),
                          os.path.join(a.motion, 'tico', 'main.pac'))}
    report = {}
    for kind, sub in (('body', 'body'), ('tico', os.path.join('weapon', 'tico'))):
        d = os.path.join(a.out, sub)
        game = acmd.ACMDFile.load(os.path.join(d, 'game.bin'))
        eff = acmd.ACMDFile.load(os.path.join(d, 'effect.bin'))
        table = mtable.read(os.path.join(d, 'motion.mtable'))
        hashes = mo.body if kind == 'body' else mo.tico
        if any(c.name == 'SET_FLOAT' and c.params == [1.0, VAR_HIT] for sc in eff.scripts.values() for c in sc):
            raise SystemExit('%s: its effect.bin has hitfx\'s polls already (VAR_13 = 1): give the effect.bin from '
                             'before hitfx (a second pass would add every poll twice)' % d)
        byscript = records_by_script(kind, eff, table, hashes, recs)
        done = []
        hs = sorted(set([x for x in table if x]) | set(byscript))
        for h in hs:
            if h not in eff.scripts:
                continue
            bullet = kind == 'body' and len(table) > BULLET_SLOT and table[BULLET_SLOT] == h
            rush = kind == 'body' and h in {acmd.crc(n) for n in RUSH_SCRIPTS}
            note = hitfx_script(kind, h, eff, game, byscript.get(h), rigs[kind], log, bullet=bullet, rush=rush)
            if note:
                done.append((h, note))
        add_victim_script(eff, kind)
        eff.save(os.path.join(d, 'effect.bin'))
        left = [hex(c.params[0]) for sc in eff.scripts.values() for c in sc
                if is_effect(c) and c.params and c.params[0] == IMPACT]
        report[kind] = (len(done), left)
        log('%s: %d effect scripts reworked; AttackImpact left in %d commands' % (kind, len(done), len(left)))
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('bank')
    b.add_argument('in_dir')
    b.add_argument('xfbin')
    b.add_argument('out_dir')
    b.add_argument('foot_xfbin', nargs='?', help="ASBR's 4fgm01eff1.xfbin: the Stand-off footprints too")
    b.add_argument('--body-xfbin', help="ASBR's 4hws01col0.xfbin (the arm after-images' texture)")
    b.add_argument('--bayonetta', help="vanilla fighter/bayonetta/effect/bayonetta/bayonetta.010d0000.ptcl (the "
                   "distortion template)")
    b.add_argument('--gion', help="ASBR's data/ui/duel/gion/gion.xfbin (the onomatopoeia)")
    s = sub.add_parser('scripts')
    for k in ('base', 'out', 'rpx', 'model', 'motion', 'skeleton', 'tico_skeleton'):
        s.add_argument('--' + k.replace('_', '-'), required=True)
    x = sub.add_parser('hitfx', help='the hit effects, smears, onomatopoeia, arm after-images and the rush overlay')
    for k in ('base', 'out', 'rpx', 'model', 'motion', 'skeleton', 'tico_skeleton'):
        x.add_argument('--' + k.replace('_', '-'), required=True)
    x.add_argument('--motions', nargs='+', required=True, help="yuya_motions.py's json files (the clips and rates)")
    dl = sub.add_parser('drop-lines', help="an effect.bin without Smash's AttackLine (report 2026-12-19)")
    dl.add_argument('in_bin')
    dl.add_argument('out_bin')
    r = sub.add_parser('hits-redo', help="a built bank's seven hit sets made again (the .ptcl only; report 2026-12-19)")
    r.add_argument('in_dir')
    r.add_argument('xfbin')
    r.add_argument('out_dir')
    di = sub.add_parser('drop-ink', help="an effect.bin without the hit sets' ink (Highway Star's: report 2026-12-19)")
    di.add_argument('in_bin')
    di.add_argument('out_bin')
    r = sub.add_parser('fx-redo', help="a built bank's hit sets and Stand flashes made again (the .ptcl only; report "
                       "2026-12-19, docs/asbr-particle-code.md)")
    r.add_argument('in_dir')
    r.add_argument('xfbin')
    r.add_argument('out_dir')
    f = sub.add_parser('feet', help="the Stand-off feet's models (EffYuyaFootmark / Sole / Stomp, EffYuyaDrainMark, "
                       "EffYuyaFootFlame) and a built bank's efc with the stomp's (0x34A003E) and the drain mark's "
                       "(0x34A003F, 1219l) entries added if it lacks them (report 2026-12-19)")
    f.add_argument('in_efc')
    f.add_argument('foot_xfbin')
    f.add_argument('out_dir')
    v = sub.add_parser('hitfx-victim', help="an effect.bin's hit polls (hitfx's, any build) placed at the victim hit, the "
                       "victim script added (report 2026-12-19: hit effects on his body; README \"Hit effects on the "
                       "victim\")")
    v.add_argument('in_bin')
    v.add_argument('out_bin')
    v.add_argument('--kind', choices=('body', 'tico'), required=True)
    m = sub.add_parser('msc-feet', help="Highway Star's effect.bin with the carriers' prints dropped (tico.c draws them)")
    m.add_argument('in_bin')
    m.add_argument('out_bin')
    a = ap.parse_args()
    if a.cmd == 'drop-lines':
        eff = acmd.ACMDFile.load(a.in_bin)
        drop_lines(eff)
        eff.save(a.out_bin)
    elif a.cmd == 'hits-redo':
        redo_hits(a.in_dir, a.xfbin, a.out_dir)
    elif a.cmd == 'drop-ink':
        eff = acmd.ACMDFile.load(a.in_bin)
        drop_ink(eff)
        eff.save(a.out_bin)
    elif a.cmd == 'fx-redo':
        redo_flashes(a.in_dir, a.xfbin, a.out_dir)
    elif a.cmd == 'feet':
        import efc as EFC
        e = EFC.Efc(open(a.in_efc, 'rb').read())
        if len(e.entries) == (ID_FOOTSTOMP & 0xFFFF):
            add_stomp(e)
        assert len(e.entries) > (ID_FOOTSTOMP & 0xFFFF) and e.models[e.entries[ID_FOOTSTOMP & 0xFFFF][2] - 1] == \
            'EffYuyaFootStomp', len(e.entries)
        if len(e.entries) == (ID_DRAINMARK & 0xFFFF):
            add_mark(e)
        assert len(e.entries) > (ID_DRAINMARK & 0xFFFF) and e.models[e.entries[ID_DRAINMARK & 0xFFFF][2] - 1] == \
            'EffYuyaDrainMark', len(e.entries)
        write_foot_flames(a.foot_xfbin, a.out_dir)
        os.makedirs(a.out_dir, exist_ok=True)
        open(os.path.join(a.out_dir, 'yuya.010d0000.efc'), 'wb').write(e.build())
        write_feet(a.foot_xfbin, a.out_dir)
    elif a.cmd == 'hitfx-victim':
        eff = acmd.ACMDFile.load(a.in_bin)
        victim_rework(eff, a.kind)
        eff.save(a.out_bin)
    elif a.cmd == 'msc-feet':
        eff = acmd.ACMDFile.load(a.in_bin)
        strip_feet(eff)
        eff.save(a.out_bin)
    elif a.cmd == 'hitfx':
        build_hitfx(a)
    elif a.cmd == 'bank':
        build_bank(a.in_dir, a.xfbin, a.out_dir, foot_xfbin=a.foot_xfbin, body_xfbin=a.body_xfbin, bayo=a.bayonetta,
                   gion=a.gion)
    else:
        build_scripts(a)


if __name__ == '__main__':
    main()
