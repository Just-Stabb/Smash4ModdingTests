#!/usr/bin/env python3
"""Lucario's Aura Charges in the damage panel (ui/info/dmg; fighters/lucario/README.md "Aura HUD"): the light-blue aura
image with the level beside it, a clip "lkaura_mc" in every per-player panel sprite (1 - 4), hidden (alpha 0) until
the executable shows it on a Lucario / Mega Lucario panel (tools/lucario_cave.c lk_panel).

  python3 tools/lucario_hud_flx.py SRC_DMG_DIR AURA.png OUT_DIR [--preview] [--font FONT]

SRC_DMG_DIR: the installed data/ui/info/dmg (dmg.flx, texlist.lst, img-*.nut: Mewtwo v1's the newest, with his
clock); AURA.png: the aura image (aura_blue_glow_v4.png, 455 x 547, fitted into an 80 x 100 cell); --font: the
number's font (default Inter Black Italic, the percent's heavy italic); --preview[=ALPHA]: drawn visible (alpha 100, or
ALPHA: 55 is level 0's), for tools/flx_render.py only.

"lkaura_mc": the image (ICON_W x ICON_H, its centre at 0, 0) and right of it "lknum_mc" (12 frames: 1 - 11 the levels
0 - 10, 12 "MAX": LVL MAX, level 11, Mega Lucario), its left edge NUM_GAP right of the image, NUM_H tall, centred on the
image's height: white to ice blue, a dark navy outline and a sky-blue glow (the image's own colours). Its place: each
panel's portrait (face_bg_mc) -> right of the hexagon by AURA_RIGHT x its width, up by AURA_UP x its height, AURA_FACE x
its height tall: over the percent's left (Mewtwo's clock's spot, his panel only; the trait badge is Kirby's only).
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

TEXTURE_ID = 0x2800FE34            # (the trait badge 0x2800FE00 / 01, Greninja's 0x2800FE30 / 31, Cementoss's 0x2800FE32,
                                   # Mewtwo's 0x2800FE33)
SHEET = 256
ICON_TEX = (80, 100)               # the image's cell on the sheet (texels)
ICON_W, ICON_H = 96.0, 120.0       # the image in lkaura_mc's units
CELL_H = 58                        # a number's cell height (texels); widths by its text
CELL_W = {1: 42, 2: 70, 3: 104}    # by the text's length: "0" - "9", "10", "MAX"
NUM_H = 70.0                       # the number's height in lkaura_mc units
MAX_H = 0.8                        # "MAX": this x NUM_H (it stays inside panel 1's frame)
NUM_GAP = -8.0                     # its left edge right of the image's right edge (v1.1: into the glow, nearer the image)
NUM_Y = 14.0                       # its centre below the image's centre (v1.1: lower, nearer its base)
AURA_FACE = 0.74                   # the image's height: this x the hexagon's
AURA_RIGHT = 0.78                  # its centre: this x the hexagon's width right of the hexagon's centre ...
AURA_UP = 0.62                     # ... this x its height above it
NAMES = ('lkaura_mc', 'lknum_mc')
FONT = '/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf'
FILL_TOP, FILL_BOTTOM = (255, 255, 255), (178, 228, 255)     # white to ice blue (the image's light core)
OUTLINE = (6, 30, 56)              # dark navy (the image's darkest outline)
GLOW = (70, 170, 255)              # sky blue (its glow)
MAX_FILL_TOP, MAX_FILL_BOTTOM = (255, 255, 255), (120, 210, 255)
LABELS = [str(d) for d in range(11)] + ['MAX']


def number_cell(text, font_path, ss=4):
    """one cell (CELL_H x its width, RGBA), drawn ss x larger and reduced"""
    cw = CELL_W[len(text)]
    w, h = cw * ss, CELL_H * ss
    size = int(h * (0.80 if text != 'MAX' else 0.66))
    font = ImageFont.truetype(font_path, size)
    bbox = font.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    if tw > w * 0.88:
        font = ImageFont.truetype(font_path, int(size * w * 0.88 / tw))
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
    top, bottom = (MAX_FILL_TOP, MAX_FILL_BOTTOM) if text == 'MAX' else (FILL_TOP, FILL_BOTTOM)
    fill = np.array(top, np.float32) * (1 - t) + np.array(bottom, np.float32) * t
    m = np.asarray(mask, np.float32)[..., None] / 255.0
    out[..., :3] = out[..., :3] * (1 - m) + fill * m
    out[..., 3:] = np.maximum(out[..., 3:], m)
    rgba = np.concatenate([out[..., :3] * out[..., 3:], out[..., 3:]], axis=2)       # premultiplied for the reduction
    red = np.zeros((CELL_H, cw, 4), np.float32)
    for c in range(4):
        ch = Image.fromarray(rgba[..., c] * (255.0 if c == 3 else 1.0))      # float ('F') image
        red[..., c] = np.asarray(ch.resize((cw, CELL_H), Image.BOX), np.float32)
    a = red[..., 3:] / 255.0
    col = np.where(a > 1e-4, red[..., :3] / np.maximum(a, 1e-4), 0)
    return np.clip(np.concatenate([col, red[..., 3:]], axis=2), 0, 255).astype(np.uint8)


def icon_cell(path):
    """the aura image fitted into ICON_TEX (its aspect kept, centred; premultiplied box filter, so the glow's edge stays
    clean)"""
    src = Image.open(path).convert('RGBA')
    k = min(ICON_TEX[0] / src.width, ICON_TEX[1] / src.height)
    size = (max(1, round(src.width * k)), max(1, round(src.height * k)))
    im = np.asarray(src, np.float32)
    rgba = np.concatenate([im[..., :3] * im[..., 3:] / 255.0, im[..., 3:]], axis=2)
    red = np.zeros((ICON_TEX[1], ICON_TEX[0], 4), np.float32)
    x0, y0 = (ICON_TEX[0] - size[0]) // 2, (ICON_TEX[1] - size[1]) // 2
    for c in range(4):
        red[y0:y0 + size[1], x0:x0 + size[0], c] = np.asarray(Image.fromarray(rgba[..., c]).resize(size, Image.BOX),
                                                              np.float32)
    a = red[..., 3:] / 255.0
    col = np.where(a > 1e-4, red[..., :3] / np.maximum(a, 1e-4), 0)
    return np.clip(np.concatenate([col, red[..., 3:]], axis=2), 0, 255).astype(np.uint8)


def sheet_of(icon, font_path):
    """the 256 x 256 texture and its cells {name: (x, y, w, h)}: the image at (0, 0), the 12 number cells around it"""
    sh = np.zeros((SHEET, SHEET, 4), np.uint8)
    ih, iw = icon.shape[:2]
    sh[:ih, :iw] = icon
    cells = {'icon': (0, 0, iw, ih)}
    def row_x(y):                                       # rows beside the image start right of it
        return iw + 2 if y < ih + 2 else 0
    x, y = row_x(0), 0
    for k, text in enumerate(LABELS):
        cw = CELL_W[len(text)]
        if x + cw > SHEET:
            y += CELL_H + 2
            x = row_x(y)
        assert x + cw <= SHEET and y + CELL_H <= SHEET, (text, x, y)
        sh[y:y + CELL_H, x:x + cw] = number_cell(text, font_path)
        cells['num%d' % k] = (x, y, cw, CELL_H)
        x += cw + 2
    return sh, cells


def build(src, icon_path, out, preview=False, font_path=FONT):
    f = flx.read(open(os.path.join(src, 'dmg.flx'), 'rb').read())
    tl = flx.Tlst(open(os.path.join(src, 'texlist.lst'), 'rb').read())
    assert not any(f.instance_name(p) in NAMES for p in f.places), 'dmg.flx already has the Lucario HUD'
    tslot = len(tl.slots)
    tl.slots.append(0)
    icon = icon_cell(icon_path)
    sh, cells = sheet_of(icon, font_path)
    for n, (x, y, w, h) in cells.items():
        tl.add('inf_dmg_lk_' + n, tslot, x, y, w, h, SHEET, SHEET)
    img = lambda n: 'inf_dmg_lk_' + n        # noqa: E731
    hs = [NUM_H * (MAX_H if t == 'MAX' else 1.0) for t in LABELS]
    num = f.add_sprite([[f.image_place(img('num%d' % k), h * CELL_W[len(t)] / CELL_H, h, cx=0.0)]
                        for k, (t, h) in enumerate(zip(LABELS, hs))])
    aura = f.add_sprite([[f.image_place(img('icon'), ICON_W, ICON_H, slot=0, depth=1),
                          f.sprite_place(num, 'lknum_mc', flx.Transform.make(ICON_W / 2 + NUM_GAP, NUM_Y), slot=1,
                                         depth=2)]])
    places = {}
    col = flx.Color((int(100 if preview is True else preview or 0), 100, 100, 100), (0, 0, 0, 0))
    for panel in (1, 2, 3, 4):
        k = f.frame_key(panel, 0)
        pl = next(f.places[pi] for pi in k.places if f.instance_name(f.places[pi]) == 'face_bg_mc')
        m = f.transforms[pl.xform].matrix()
        fx, fy = m[4], m[5]
        fs = (m[0] ** 2 + m[1] ** 2) ** 0.5
        sc = AURA_FACE * GG.FACE_H * fs / ICON_H
        x = fx + AURA_RIGHT * GG.FACE_W * fs
        y = fy - AURA_UP * GG.FACE_H * fs
        places[panel] = (round(x, 3), round(y, 3), round(sc, 4))
        top = max(f.places[pi].depth for pi in k.places)
        f.insert_place(panel, f.sprite_place(aura, 'lkaura_mc', flx.Transform.make(x, y, sc), color=col,
                                             slot=f.sprites[panel].nslots, depth=top + 1))
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(src):
        if fn.endswith('.nut'):
            shutil.copy(os.path.join(src, fn), out)
    open(os.path.join(out, 'img-%05d.nut' % tslot), 'wb').write(nut.write_ntwu([(TEXTURE_ID, 0x33, sh)]))
    open(os.path.join(out, 'texlist.lst'), 'wb').write(tl.build())
    open(os.path.join(out, 'dmg.flx'), 'wb').write(flx.write(f))
    return dict(aura=aura, num=num, places=places, texture_slot=tslot, cells=cells, sheet=sh)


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
    pv = [a for a in argv if a.startswith('--preview')]
    info = build(*args, preview=(int(pv[0].split('=')[1]) if '=' in pv[0] else True) if pv else False, font_path=font)
    print('lkaura_mc: sprite %d (lknum_mc %d), texture slot %d, places %s' % (
        info['aura'], info['num'], info['texture_slot'], info['places']))
