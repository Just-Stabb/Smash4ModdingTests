#!/usr/bin/env python3
"""Mewtwo's Time Stacks HUD in the damage panel (ui/info/dmg; fighters/mewtwo/README.md "Time Stacks HUD"): the user's
clock icon (used as is) with the stack count drawn over it, a clip "mwclock_mc" in every per-player panel sprite (1 - 4),
hidden (alpha 0) until the executable shows it on a Mewtwo panel (tools/mewtwo_cave.c mw_panel).

  python3 tools/mewtwo_hud_flx.py SRC_DMG_DIR ICON.png OUT_DIR [--preview] [--font FONT]

SRC_DMG_DIR: the installed data/ui/info/dmg (dmg.flx, texlist.lst, img-*.nut: Cementoss v3.1's the newest);
ICON.png: the user's mewtwo_clock_icon.png (120 x 120); --font: the digits' font (default Inter Black Italic, the
percent's heavy italic); --preview: drawn visible (alpha 100), for tools/flx_render.py only.

"mwclock_mc": the icon (ICON_UNITS x ICON_UNITS, its centre at 0, 0) and over it "mwnum_mc" (11 frames: 1 - 10 the
digits 0 - 9, 11 "9+"), at NUM_AT, NUM_H tall: white to lavender, a dark purple outline and a violet glow (the icon's
own colours). Its place: each panel's portrait (face_bg_mc) -> right of the hexagon by CLOCK_RIGHT x its width, up by
CLOCK_UP x its height, CLOCK_FACE x its height tall: over the percent's left, where Greninja's radar sits on his panel
(none on Mewtwo's) and clear of "Lv." and the trait badge (Kirby's only).
One new texture (slot len(texlist), img-NNNNN.nut, BC3 256 x 256, id TEXTURE_ID); every other file copied unchanged.
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flx  # noqa: E402
import nut  # noqa: E402
import gekkouga_gauge_flx as GG  # noqa: E402

TEXTURE_ID = 0x2800FE33            # (the trait badge 0x2800FE00 / 01, Greninja's 0x2800FE30 / 31, Cementoss's 0x2800FE32)
SHEET = 256
ICON_UNITS = 120.0                 # the icon drawn at its own size in mwclock_mc's units
CELL_W, CELL_H = 42, 58            # a digit's cell (texels)
NUM_H = 64.0                       # the digit's height in mwclock_mc units (its cell's)
NUM_AT = (10.0, 10.0)               # the digit's centre (mwclock_mc units from the icon's centre): on the clock face
CLOCK_FACE = 0.70                  # the icon's height: this x the hexagon's
CLOCK_RIGHT = 0.98                 # its centre: this x the hexagon's width right of the hexagon's centre ...
CLOCK_UP = 0.66                    # ... this x its height above it
NAMES = ('mwclock_mc', 'mwnum_mc')
FONT = '/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf'
FILL_TOP, FILL_BOTTOM = (255, 255, 255), (214, 178, 255)     # white to lavender (the icon's highlights 174, 110, 246)
OUTLINE = (34, 6, 52)              # dark purple (the icon's darkest rim)
GLOW = (160, 70, 255)              # violet
LABELS = [str(d) for d in range(10)] + ['9+']


def digit_cell(text, font_path, ss=4):
    """one cell (CELL_H x CELL_W RGBA), drawn ss x larger and reduced"""
    w, h = CELL_W * ss, CELL_H * ss
    size = int(h * (0.80 if len(text) == 1 else 0.62))
    font = ImageFont.truetype(font_path, size)
    bbox = font.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    if tw > w * 0.86:                                  # "9+": narrower
        font = ImageFont.truetype(font_path, int(size * w * 0.86 / tw))
        bbox = font.getbbox(text)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    org = ((w - tw) / 2 - bbox[0], (h - th) / 2 - bbox[1])
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).text(org, text, font=font, fill=255)
    stroke = Image.new('L', (w, h), 0)
    ImageDraw.Draw(stroke).text(org, text, font=font, fill=255, stroke_width=int(2.6 * ss), stroke_fill=255)
    glow = stroke.filter(ImageFilter.MaxFilter(2 * ss + 1)).filter(ImageFilter.GaussianBlur(2.2 * ss))
    out = np.zeros((h, w, 4), np.float32)
    g = np.asarray(glow, np.float32)[..., None] / 255.0 * 0.85
    out[..., :3] = np.array(GLOW, np.float32)
    out[..., 3:] = g
    s = np.asarray(stroke, np.float32)[..., None] / 255.0
    out[..., :3] = out[..., :3] * (1 - s) + np.array(OUTLINE, np.float32) * s
    out[..., 3:] = np.maximum(out[..., 3:], s)
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    fill = np.array(FILL_TOP, np.float32) * (1 - t) + np.array(FILL_BOTTOM, np.float32) * t
    m = np.asarray(mask, np.float32)[..., None] / 255.0
    out[..., :3] = out[..., :3] * (1 - m) + fill * m
    out[..., 3:] = np.maximum(out[..., 3:], m)
    rgba = np.concatenate([out[..., :3] * out[..., 3:], out[..., 3:]], axis=2)       # premultiplied for the reduction
    red = np.zeros((CELL_H, CELL_W, 4), np.float32)
    for c in range(4):
        ch = Image.fromarray(rgba[..., c] * (255.0 if c == 3 else 1.0))      # float ('F') image
        red[..., c] = np.asarray(ch.resize((CELL_W, CELL_H), Image.BOX), np.float32)
    a = red[..., 3:] / 255.0
    col = np.where(a > 1e-4, red[..., :3] / np.maximum(a, 1e-4), 0)
    return np.clip(np.concatenate([col, red[..., 3:]], axis=2), 0, 255).astype(np.uint8)


def sheet_of(icon, font_path):
    """the 256 x 256 texture and its cells {name: (x, y, w, h)}: the icon at (0, 0), the 11 digit cells around it"""
    sh = np.zeros((SHEET, SHEET, 4), np.uint8)
    ih, iw = icon.shape[:2]
    sh[:ih, :iw] = icon
    cells = {'icon': (0, 0, iw, ih)}
    spots = [(iw + 2 + k * (CELL_W + 2), r * (CELL_H + 2)) for r in range(2) for k in range(3)] + \
            [(k * (CELL_W + 2), ih + 2) for k in range(5)]
    for k, (text, (x, y)) in enumerate(zip(LABELS, spots)):
        assert x + CELL_W <= SHEET and y + CELL_H <= SHEET
        sh[y:y + CELL_H, x:x + CELL_W] = digit_cell(text, font_path)
        cells['num%d' % k] = (x, y, CELL_W, CELL_H)
    return sh, cells


def build(src, icon_path, out, preview=False, font_path=FONT):
    f = flx.read(open(os.path.join(src, 'dmg.flx'), 'rb').read())
    tl = flx.Tlst(open(os.path.join(src, 'texlist.lst'), 'rb').read())
    assert not any(f.instance_name(p) in NAMES for p in f.places), 'dmg.flx already has the Mewtwo HUD'
    tslot = len(tl.slots)
    tl.slots.append(0)
    icon = np.asarray(Image.open(icon_path).convert('RGBA'))
    assert icon.shape[:2] == (120, 120), 'the icon is 120 x 120 (%s)' % (icon.shape[:2],)
    sh, cells = sheet_of(icon, font_path)
    for n, (x, y, w, h) in cells.items():
        tl.add('inf_dmg_mw_' + n, tslot, x, y, w, h, SHEET, SHEET)
    img = lambda n: 'inf_dmg_mw_' + n        # noqa: E731
    num_w = NUM_H * CELL_W / CELL_H
    num = f.add_sprite([[f.image_place(img('num%d' % k), num_w, NUM_H)] for k in range(len(LABELS))])
    clock = f.add_sprite([[f.image_place(img('icon'), ICON_UNITS, ICON_UNITS, slot=0, depth=1),
                           f.sprite_place(num, 'mwnum_mc', flx.Transform.make(*NUM_AT), slot=1, depth=2)]])
    places = {}
    col = flx.Color((100 if preview else 0, 100, 100, 100), (0, 0, 0, 0))
    for panel in (1, 2, 3, 4):
        k = f.frame_key(panel, 0)
        pl = next(f.places[pi] for pi in k.places if f.instance_name(f.places[pi]) == 'face_bg_mc')
        m = f.transforms[pl.xform].matrix()
        fx, fy = m[4], m[5]
        fs = (m[0] ** 2 + m[1] ** 2) ** 0.5
        sc = CLOCK_FACE * GG.FACE_H * fs / ICON_UNITS
        x = fx + CLOCK_RIGHT * GG.FACE_W * fs
        y = fy - CLOCK_UP * GG.FACE_H * fs
        places[panel] = (round(x, 3), round(y, 3), round(sc, 4))
        top = max(f.places[pi].depth for pi in k.places)
        f.insert_place(panel, f.sprite_place(clock, 'mwclock_mc', flx.Transform.make(x, y, sc), color=col,
                                             slot=f.sprites[panel].nslots, depth=top + 1))
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(src):
        if fn.endswith('.nut'):
            shutil.copy(os.path.join(src, fn), out)
    open(os.path.join(out, 'img-%05d.nut' % tslot), 'wb').write(nut.write_ntwu([(TEXTURE_ID, 0x33, sh)]))
    open(os.path.join(out, 'texlist.lst'), 'wb').write(tl.build())
    open(os.path.join(out, 'dmg.flx'), 'wb').write(flx.write(f))
    return dict(clock=clock, num=num, places=places, texture_slot=tslot, cells=cells, sheet=sh)


if __name__ == '__main__':
    font = FONT
    argv = sys.argv[1:]
    if '--font' in argv:
        i = argv.index('--font')
        font = argv[i + 1]
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 3:
        sys.exit(__doc__)
    info = build(*args, preview='--preview' in argv, font_path=font)
    print('mwclock_mc: sprite %d (mwnum_mc %d), texture slot %d, places %s' % (
        info['clock'], info['num'], info['texture_slot'], info['places']))
