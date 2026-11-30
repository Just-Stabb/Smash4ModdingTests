#!/usr/bin/env python3
"""Cementoss's skill HUD in the damage panel (ui/info/dmg; fighters/cementoss/README.md "v2: the skill HUD"): MHUR's own
skill slot (WBP_UniqueInfo, three of them in WBP_ActionInfo) rebuilt from its sprites and widget layout, a clip
"cemhud_mc" in every per-player panel sprite (1 - 4), hidden (alpha 0) until the executable shows it on a Cementoss panel
(tools/cementoss_cave.c cem_panel). Nothing drawn here: every image is MHUR's (the asset library's decoded GUI textures).

  python3 tools/cementoss_hud_flx.py SRC_DMG_DIR ASSETS OUT_DIR [--preview]

SRC_DMG_DIR: the installed data/ui/info/dmg (dmg.flx, texlist.lst, img-*.nut: Greninja's beetle safety v1 the newest);
ASSETS: the MHUR asset library (.../cem2/assets: GUI/InGame/..., Character/Ch101/GUI/Skill/...). --preview: drawn
visible (alpha 100), for tools/flx_render.py only.

"cemhud_mc" holds "cem_sk0_mc" / "cem_sk1_mc" / "cem_sk2_mc" (alpha, beta, gamma: MHUR's slot, 300 x 92 units, left to
right), each with (positions from WBP_UniqueInfo: the slot's centre at 0, 0):
  the magazine base T_ui_hud_MagazineBase (300 x 92), the skill picture T_ui_Skill_Ch101_UniqueN ("cem_ic_mc", 3
  frames: MHUR's L1 / L2 / L3 variation (the same picture: the variants' pictures are not in the upload)), the type mark
  T_ui_hud_skill_card_<alpha|beta|gamma>_icon (30 x 30 at 140, -39), the magazine bar ("cem_n_mc", 17 frames: frame 1
  empty, 1 + k: k / 16 of the bar: shots / max) MHUR's yellow (1, 0.99, 0) 92 x 10 in its frame
  T_ui_hud_ActionInfo_BulletGauge (98 x 14 at -92, 18), the reload bar ("cem_sw_mc", 25 frames: 1 empty, 2 - 25 the part
  still reloading, 24 steps) MHUR's dark red (0.39, 0.03, 0.03) 92 x 6 in its frame (98 x 10 at -92, 30). v2.8: the level
  ("cem_lv_mc", T_ui_level_number's digit after "Lv.") is gone (no levels: the user); its sheet cells kept.
The bars' fills are MHUR's ProgressBar fill colours on a flat cell (the widget draws them as flat colour too).
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flx  # noqa: E402
import nut  # noqa: E402
import gekkouga_gauge_flx as GG  # noqa: E402

TEXTURE_ID = 0x2800FE32            # (the trait badge 0x2800FE00 / 01, Greninja's gauge 0x2800FE30, his radar 0x2800FE31)
SHEET = 1024
SLOT_W, SLOT_H = 300.0, 92.0
YELLOW = (255, 252, 0, 255)        # WBP_UniqueInfo _remainingBullet fill (1, 0.99, 0)
DARK_RED = (99, 8, 8, 255)         # _coolTime fill (0.39, 0.03, 0.03)
FILL_STEPS = 16                    # the magazine bar's frames 2 - 17
SWEEP_STEPS = 24                   # the reload bar's frames 2 - 25 (tools/cementoss_cave.c SWEEP_STEPS)
ROW_FACE = 2.5                     # v2's row of three slots: this x the portrait hexagon's width across (the size unit)
HUD_SCALE = 1.75                   # v2.8.1 (the user: "reduce the size of the hud", 1.75x): each slot this x v2's (v2.2
                                   # - v2.8: 2.5, the user's bug 17), the three stacked in a column (alpha on top);
                                   # its bottom-left corner stays where v2.2 - v2.8's 2.5x column had it (ANCHOR_SCALE):
                                   # as close to the portrait, no gap, inside the old column's area
ANCHOR_SCALE = 2.5                 # the column whose bottom-left corner sets the anchor (v2.2's placement, 2.5x) ...
COL_UP = 0.25                      # ... the column's bottom this x the hexagon's height over the hexagon's top ...
COL_RIGHT = 0.45                   # ... its centre this x the hexagon's width right of the hexagon's centre
SLOT_SPACE = 12.0                  # between slots (slot units)
NAMES = ('cemhud_mc', 'cem_sk0_mc', 'cem_sk1_mc', 'cem_sk2_mc', 'cem_ic_mc', 'cem_sw_mc', 'cem_n_mc', 'cem_lv_mc')
SKILLS = (('Unique1', 'alpha'), ('Unique2', 'beta'), ('Unique3', 'gamma'))
UP_ENTRY = True                    # v3.1: a 4th entry, the up special's cooldown (T_ui_SpecialSkill_Ch101); False: v2.8.1's
NAMES = NAMES + ('cem_sk3_mc',)


def rgba(path):
    return np.asarray(Image.open(path).convert('RGBA'))


def assets(root):
    ai = os.path.join(root, 'GUI', 'InGame', 'HUD', 'ActionInfo', 'Sprites')
    inv = os.path.join(root, 'GUI', 'InGame', 'Inventory', 'Sprites', 'new', 'inventory_parts')
    lvl = os.path.join(root, 'GUI', 'InGame', 'HUD', 'FieldPopUpUI', 'Sprites', 'Level')
    sk = os.path.join(root, 'Character', 'Ch101', 'GUI', 'Skill')
    out = {'base': rgba(os.path.join(ai, 'T_ui_hud_MagazineBase.png')),
           'gauge': rgba(os.path.join(ai, 'T_ui_hud_ActionInfo_BulletGauge.png')),
           'digits': rgba(os.path.join(lvl, 'T_ui_level_number.png')),
           'lv': rgba(os.path.join(lvl, 'T_ui_level_01_Sprite.png'))}
    for n, t in SKILLS:
        out['icon_' + t] = rgba(os.path.join(sk, 'T_ui_Skill_Ch101_%s.png' % n))
        out['type_' + t] = rgba(os.path.join(inv, 'T_ui_hud_skill_card_%s_icon_Sprite.png' % t))
    out['icon_special'] = rgba(os.path.join(sk, 'T_ui_SpecialSkill_Ch101.png'))     # v3.1: the up special's
    return out


def sheet_of(a):
    """the 1024 x 1024 texture and its cells {name: (x, y, w, h)}"""
    sh = np.zeros((SHEET, SHEET, 4), np.uint8)
    cells = {}
    cur = [0, 0, 0]                 # x, y, row height

    def put(name, im):
        h, w = im.shape[:2]
        if cur[0] + w > SHEET:
            cur[0], cur[1], cur[2] = 0, cur[1] + cur[2] + 2, 0
        x, y = cur[0], cur[1]
        assert y + h <= SHEET, 'sheet full'
        sh[y:y + h, x:x + w] = im
        cells[name] = (x, y, w, h)
        cur[0] += w + 2
        cur[2] = max(cur[2], h)
    put('base', a['base'])
    for _n, t in SKILLS:
        put('icon_' + t, a['icon_' + t])
    for _n, t in SKILLS:
        put('type_' + t, a['type_' + t])
    if UP_ENTRY:
        put('icon_special', a['icon_special'])
    put('gauge', a['gauge'])
    put('lv', a['lv'])
    dg = a['digits']
    dw = dg.shape[1] // 9
    for k in range(9):
        put('digit_%d' % (k + 1), dg[:, k * dw:(k + 1) * dw])
    put('yellow', np.tile(np.array(YELLOW, np.uint8), (8, 8, 1)))
    put('red', np.tile(np.array(DARK_RED, np.uint8), (8, 8, 1)))
    return sh, cells


def at(f, sprite, x, y, name=None, sx=1.0, sy=None, depth=0, slot=0):
    return f.sprite_place(sprite, name, flx.Transform.make(x, y, sx, sy), slot=slot, depth=depth)


def image_sprite(f, img, w, h, cx=0.5, cy=0.5):
    return f.add_sprite([[f.image_place(img, w, h, cx, cy)]])


def build(src, root, out, preview=False):
    f = flx.read(open(os.path.join(src, 'dmg.flx'), 'rb').read())
    tl = flx.Tlst(open(os.path.join(src, 'texlist.lst'), 'rb').read())
    tslot = len(tl.slots)
    tl.slots.append(0)
    a_sp = assets(root)
    sh, cells = sheet_of(a_sp)
    for n, (x, y, w, h) in cells.items():
        tl.add('inf_dmg_cem_' + n, tslot, x, y, w, h, SHEET, SHEET)
    img = lambda n: 'inf_dmg_cem_' + n        # noqa: E731
    base = image_sprite(f, img('base'), SLOT_W, SLOT_H)
    gauge_n = image_sprite(f, img('gauge'), 98, 14)
    gauge_s = image_sprite(f, img('gauge'), 98, 10)
    # the bars: frame 1 empty, then k / steps of the bar, from its left end
    fill = f.add_sprite([[]] + [[f.image_place(img('yellow'), 92.0 * k / FILL_STEPS, 10, 0.0, 0.5)]
                                for k in range(1, FILL_STEPS + 1)])
    sweep = f.add_sprite([[]] + [[f.image_place(img('red'), 92.0 * k / SWEEP_STEPS, 6, 0.0, 0.5)]
                                 for k in range(1, SWEEP_STEPS + 1)])
    skills = []
    for i, (_n, t) in enumerate(SKILLS):
        icon = f.add_sprite([[f.image_place(img('icon_' + t), 200, 109)]] * 3)
        typ = image_sprite(f, img('type_' + t), 30, 30)
        parts = [at(f, base, 0, 0, depth=1, slot=0),
                 at(f, icon, 70, -4, 'cem_ic_mc', depth=2, slot=1),
                 at(f, typ, 140, -39, depth=3, slot=2),
                 at(f, gauge_n, -92, 18, depth=4, slot=3),
                 at(f, fill, -138, 18, 'cem_n_mc', depth=5, slot=4),
                 at(f, gauge_s, -92, 30, depth=6, slot=5),
                 at(f, sweep, -138, 30, 'cem_sw_mc', depth=7, slot=6)]
        # v2.8 (the user: the level-up gimmick cut): no level text ("Lv." + the digit, cem_lv_mc) any more; their sheet
        # cells stay (texlist / img unchanged); the executable's goto on cem_lv_mc finds no clip and does nothing
        skills.append(f.add_sprite([parts]))
    if UP_ENTRY:
        # v3.1: the up special's entry (cem_sk3_mc): MHUR's slot with his special-action picture (one frame) and the
        # cooldown bar (cem_sw_mc, as the reload bar); no magazine, no type mark. On top of the column (above alpha),
        # so the column's bottom-left corner (its anchor by the portrait) stays where it was
        sh_ = a_sp['icon_special'].shape
        icon = f.add_sprite([[f.image_place(img('icon_special'), 109.0 * sh_[1] / sh_[0], 109)]])
        parts = [at(f, base, 0, 0, depth=1, slot=0),
                 at(f, icon, 70, -4, 'cem_ic_mc', depth=2, slot=1),
                 at(f, gauge_s, -92, 30, depth=3, slot=2),
                 at(f, sweep, -138, 30, 'cem_sw_mc', depth=4, slot=3)]
        skills.append(f.add_sprite([parts]))
    row = []
    for i, sp in enumerate(skills):
        y = (i - 1) * (SLOT_H + SLOT_SPACE)              # alpha on top (flx y grows downward)
        if i == 3:
            y = -2 * (SLOT_H + SLOT_SPACE)              # v3.1: the up special above alpha
        row.append(at(f, sp, 0, y, 'cem_sk%d_mc' % i, depth=i + 1, slot=i))
    hud = f.add_sprite([row])
    places = {}
    col = flx.Color((100 if preview else 0, 100, 100, 100), (0, 0, 0, 0))
    for panel in (1, 2, 3, 4):
        k = f.frame_key(panel, 0)
        pl = next(f.places[pi] for pi in k.places if f.instance_name(f.places[pi]) == 'face_bg_mc')
        m = f.transforms[pl.xform].matrix()
        fx, fy = m[4], m[5]
        fs = (m[0] ** 2 + m[1] ** 2) ** 0.5
        width = ROW_FACE * GG.FACE_W * fs
        sc0 = ANCHOR_SCALE * width / (3 * SLOT_W + 2 * SLOT_SPACE)
        sc = HUD_SCALE * width / (3 * SLOT_W + 2 * SLOT_SPACE)
        x = fx + COL_RIGHT * GG.FACE_W * fs + SLOT_W / 2 * (sc - sc0)   # its left edge where the 2.5x column's was
        y = fy - GG.FACE_H / 2 * fs - COL_UP * GG.FACE_H * fs - (1.5 * SLOT_H + SLOT_SPACE) * sc  # its bottom too
        places[panel] = (round(x, 3), round(y, 3), round(sc, 4))
        top = max(f.places[pi].depth for pi in k.places)
        f.insert_place(panel, f.sprite_place(hud, 'cemhud_mc', flx.Transform.make(x, y, sc), color=col,
                                             slot=f.sprites[panel].nslots, depth=top + 1))
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(src):
        if fn.endswith('.nut'):
            shutil.copy(os.path.join(src, fn), out)
    open(os.path.join(out, 'img-%05d.nut' % tslot), 'wb').write(nut.write_ntwu([(TEXTURE_ID, 0x33, sh)]))
    open(os.path.join(out, 'texlist.lst'), 'wb').write(tl.build())
    open(os.path.join(out, 'dmg.flx'), 'wb').write(flx.write(f))
    return dict(hud=hud, skills=skills, places=places, texture_slot=tslot, cells=cells)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 3:
        sys.exit(__doc__)
    info = build(*args, preview='--preview' in sys.argv)
    print('cemhud_mc: sprite %d, texture slot %d, places %s' % (info['hud'], info['texture_slot'], info['places']))
