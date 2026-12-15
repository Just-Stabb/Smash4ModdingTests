#!/usr/bin/env python3
"""Yuya's drain on the damage panels (ui/info/dmg; fighters/yuya/README.md "Drain HUD"): ASBR's absorb effect
(btl_absorption_hhg_01, the super meter's) on the drained fighter's percent and on Yuya's, the victim's "+0.8%" in
the effect's colour, and Yuya's gray health ("-2.4%") in ASBR's recoverable-health colour. One clip "yydh_mc" in
every per-player panel sprite (1 - 4), hidden (alpha 0) until the executable shows it (tools/yuya_drain_hud_cave.c).

  python3 -I tools/yuya_drain_hud.py strip XFBIN OUT.png              the effect's 25 frames (the whole ribbon)
  python3 -I tools/yuya_drain_hud.py build SRC_DMG_DIR XFBIN OUT_DIR [--preview] [--font FONT]

XFBIN: ASBR's data/ui/hud/btl_cmn_launch.xfbin (read only, with tools/xfbin.py; nothing in it is run). SRC_DMG_DIR:
the installed data/ui/info/dmg (dmg.flx, texlist.lst, img-*.nut: every HUD built so far); the output adds to it, so
it must be the newest one (built over an older one it drops the HUDs added since). --preview: drawn visible, for
tools/flx_render.py only.

THE EFFECT (btl_absorption_hhg_01: anm 25 frames at 30 fps = 50 Smash frames): three ribbon planes (a, b, c: one
strip each, x -196 - 243 x 1.447, about 9 tall, curved; a mirrored top to bottom), texture btl_spark00 (64 x 128 DXT5,
a quarter flame), vertex colour (121, 111, 255) with alpha fading at both ends, additive. Material curves: U scale 3.5
(mirrored repeat: streaks across the strip), V scale 2 and V offset -2 -> 1 eased over 20 frames (c from frame 0,
b from 4, a from 5; clamped): one flame, half the ribbon long, runs from the v = 1 end (left: the source, the drained
gauge) to the v = 0 end (right: the absorber's). Rendered here from the meshes, coords, texture and curves.
On the panels: the left half (the flame leaving the source) on the victim's percent, the right half (arriving) on
Yuya's, centred on the percent, additive (blend 9). The effect sprite's frames: 1 none, 1 + k the source half (k = 1 -
25, sparks leaving rightwards), 26 + k the arriving half (from the left); placed twice in yydh_mc, yydhfx_mc as drawn
and yydhfxm_mc mirrored (Flash's skew, rot2 180 degrees), for when Yuya's panel is left of the victim's.

THE NUMBERS (yydhnum_mc, 7 glyph children yydhg0_mc - yydhg6_mc, right-aligned by the cave): each glyph clip's frame
1 none, 2 - 15 the gray glyphs "0" - "9" "." "-" "+" "%", 16 - 29 the same in the absorb colour. Gray: btl_life_r's
colour (material life_recover: life_a x btl_life_bar at its uv1 U 0.754, the bar texture's column 48, rows V 0.008 -
0.698), top to bottom. Absorb: from the ribbon's own render (its brightest additive colour at the top to the vertex
colour 121, 111, 255). GLYPH_H tall: about a third of the percent's digits, above the percent, its right end at the
two-digit percent's "%".
One new texture (slot len(texlist), img-NNNNN.nut, BC3 512 x 512, id TEXTURE_ID); every other file copied unchanged.
"""
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flx  # noqa: E402
import nut  # noqa: E402
import xfbin  # noqa: E402

TEXTURE_ID = 0x2800FE35            # (Lucario's 0x2800FE34 the last before)
SHEET = 512
FX = 'btl_absorption_hhg_01'
PLANES = ('a', 'b', 'c')
FX_FRAMES = 25                     # anm frames (each 2 Smash frames)
CELL_W, CELL_H = 128, 32           # a half ribbon's cell (texels)
FX_W = 300.0                       # a half ribbon's width on the panel (num_mc units: the 3-digit percent is 222)
GLYPHS = '0123456789.-+%'
GLYPH_TW, GLYPH_TH = 20, 30        # a glyph's cell (texels)
GLYPH_H = 30.0                     # its height on the panel (the percent's digits: 96 cells, about 70 drawn)
GLYPH_ADV = (0.62, 0.62, 0.62, 0.62, 0.36, 0.62, 0.74)   # each glyph slot's advance x GLYPH_H, left to right: the
                                   # text is right-aligned with one decimal, so slot 4 is always the "." and 6 the "%"
NUM_GAP = 2.0                      # the numbers' bottom: this far above the percent's cells' top
N_GLYPH = 7                        # "-999.9%"
NAMES = ('yydh_mc', 'yydhfx_mc', 'yydhfxm_mc', 'yydhnum_mc') + tuple('yydhg%d_mc' % i for i in range(N_GLYPH))
FONT = '/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf'
OUTLINE = (24, 22, 30)             # the percent's dark outline (Smash 4's digits are black-outlined)


# ------------------------------------------------------------------------------------------------ ASBR's data
def _chunks(x):
    return x.chunks if hasattr(x, 'chunks') else x.all_chunks()


def _curve(entry, index, frame_size, n):
    """a material curve sampled at frames 0 - n (held past its last key)"""
    for cv in entry['curves']:
        if cv['index'] == index:
            fr, vals = xfbin.curve_keys(cv, frame_size)
            v = vals[:, 0]
            return np.interp(np.arange(n + 1), fr, v) if len(fr) > 1 else np.full(n + 1, v[0])
    return None


def load(path):
    """the effect's planes ({name: dict(pos [n, 2] screen, uv [n, 2], col [n, 4], faces, u_off, v_off, u_scl,
    v_scl)}), its texture (btl_spark00, RGBA float 0-255) and the recoverable health's gray (btl_life_r: [rows, 3])"""
    x = xfbin.load(path)
    chs = _chunks(x)
    by = {}
    for c in chs:
        by.setdefault((c.type, c.name), c)
    anm = by[('nuccChunkAnm', FX)].parsed()
    mats = {e['name']: e for e in anm['entries'] if e['kind'] == 'material'}
    planes = {}
    for p in PLANES:
        name = FX + p
        co = by[('nuccChunkCoord', name)].parsed()
        mesh = by[('nuccChunkModel', name)].parsed()['nud']['groups'][0]['meshes'][0]
        m = mats[name]
        pos = np.asarray(mesh['pos'], np.float64)[:, :3] * np.asarray(co['scale'])
        fs = anm['frame_size']
        rx = math.radians(co['rot'][0])                     # a: X -180 (mirrored top to bottom); y, z unrotated
        y = pos[:, 1] * math.cos(rx) - pos[:, 2] * math.sin(rx)
        scr = np.stack([pos[:, 0] + co['pos'][0], y + co['pos'][1]], 1)
        planes[p] = dict(pos=scr, uv=np.asarray(mesh['uv'][0], np.float64)[:, :2],
                         col=np.asarray(mesh['color'], np.float64), faces=np.asarray(mesh['faces']),
                         u_off=_curve(m, 0, fs, FX_FRAMES), v_off=_curve(m, 1, fs, FX_FRAMES),
                         u_scl=_curve(m, 8, fs, FX_FRAMES), v_scl=_curve(m, 9, fs, FX_FRAMES),
                         blend=(mesh['materials'][0]['src'], mesh['materials'][0]['dst']),
                         wrap=(mesh['materials'][0]['textures'][0]['wrap_s'],
                               mesh['materials'][0]['textures'][0]['wrap_t']))
    tex = xfbin.decode_ntp3(by[('nuccChunkTexture', 'btl_spark00')].parsed()['nut']).astype(np.float64)
    bar = xfbin.decode_ntp3(by[('nuccChunkTexture', 'btl_life_bar')].parsed()['nut']).astype(np.float64)
    life_r = by[('nuccChunkModel', 'btl_life_r')].parsed()['nud']['groups'][0]['meshes'][0]
    uv1 = np.asarray(life_r['uv'][1], np.float64)
    col = int(uv1[:, 0].mean() * bar.shape[1])
    r0, r1 = int(round(uv1[:, 1].min() * bar.shape[0])), int(round(uv1[:, 1].max() * bar.shape[0]))
    gray = bar[r0:r1 + 1, col, :3]
    return planes, tex, dict(gray=gray, gray_col=col, gray_rows=(r0, r1), gray_u=float(uv1[:, 0].mean()))


def _sample(tex, s, t):
    """bilinear, s mirrored-repeat (wrap 2), t clamped to the edge (wrap 4); s along the texture's width"""
    h, w = tex.shape[:2]
    s = np.abs(s) % 2.0
    s = np.where(s > 1.0, 2.0 - s, s)
    t = np.clip(t, 0.0, 1.0)
    x, y = s * w - 0.5, t * h - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    xs = [np.clip(x0, 0, w - 1), np.clip(x0 + 1, 0, w - 1)]
    ys = [np.clip(y0, 0, h - 1), np.clip(y0 + 1, 0, h - 1)]
    return (tex[ys[0], xs[0]] * (1 - fx) * (1 - fy) + tex[ys[0], xs[1]] * fx * (1 - fy) +
            tex[ys[1], xs[0]] * (1 - fx) * fy + tex[ys[1], xs[1]] * fx * fy)


def render(planes, tex, frame, box, scale=1.0):
    """additive RGB (float, 0 - 255+) of the ribbon at anm frame FRAME (0 - 25) over box (x0, y0, x1, y1) screen"""
    x0, y0, x1, y1 = box
    W, H = int(round((x1 - x0) * scale)), int(round((y1 - y0) * scale))
    out = np.zeros((H, W, 3), np.float64)
    for p in PLANES:
        pl = planes[p]
        P = (pl['pos'] - (x0, y0)) * scale
        for f in pl['faces']:
            a, b, c = P[f[0]], P[f[1]], P[f[2]]
            bx0, by0 = max(0, int(min(a[0], b[0], c[0]))), max(0, int(min(a[1], b[1], c[1])))
            bx1, by1 = min(W, int(max(a[0], b[0], c[0])) + 2), min(H, int(max(a[1], b[1], c[1])) + 2)
            if bx1 <= bx0 or by1 <= by0:
                continue
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-9:
                continue
            ys, xs = np.mgrid[by0:by1, bx0:bx1] + 0.5
            l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
            l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
            l2 = 1 - l0 - l1
            ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not ins.any():
                continue
            lam = np.stack([l0, l1, l2], -1)[..., None]
            uv = (lam * pl['uv'][list(f)][None, None]).sum(2)
            col = (lam * pl['col'][list(f)][None, None]).sum(2)
            s = uv[..., 0] * pl['u_scl'][frame] + pl['u_off'][frame]
            t = uv[..., 1] * pl['v_scl'][frame] + pl['v_off'][frame]
            tx = _sample(tex, s, t)
            a_ = tx[..., 3:] / 255.0 * col[..., 3:]
            rgb = tx[..., :3] * col[..., :3] * a_                # src alpha, dst one (NUD blend 1 / 2)
            out[by0:by1, bx0:bx1] += rgb * ins[..., None]
    return out


def ribbon_box(planes, pad=6.0):
    pts = np.concatenate([planes[p]['pos'] for p in PLANES])
    return (math.floor(pts[:, 0].min() - pad), math.floor(pts[:, 1].min() - pad),
            math.ceil(pts[:, 0].max() + pad), math.ceil(pts[:, 1].max() + pad))


def frames(planes, tex, scale=1.0):
    """[26] additive renders (anm frames 0 - 25) of the whole ribbon, and its box"""
    box = ribbon_box(planes)
    return [render(planes, tex, k, box, scale) for k in range(FX_FRAMES + 1)], box


def strip(path, out):
    planes, tex, info = load(path)
    fr, box = frames(planes, tex)
    h, w = fr[0].shape[:2]
    canvas = np.zeros(((h + 14) * len(fr), w, 3), np.float64)
    canvas[...] = (16, 18, 28)
    for k, f in enumerate(fr):
        canvas[k * (h + 14) + 14:k * (h + 14) + 14 + h] += f
    im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for k in range(len(fr)):
        dr.text((4, k * (h + 14) + 1), 'anm frame %d (Smash frames %d - %d)' % (k, 2 * k, 2 * k + 1),
                fill=(200, 200, 210))
    im.save(out)
    return box, info


# ------------------------------------------------------------------------------------------------ the cells
def _to_rgba(add, box_w, box_h):
    """an additive render as straight RGBA for a normal-blend image: colour = add / max, alpha = max (so drawn
    additively (blend 9: rgb x a) it adds back `add`)"""
    m = np.clip(add.max(-1, keepdims=True), 0, 255)
    rgb = np.where(m > 1e-3, np.clip(add, 0, 255) * 255.0 / np.maximum(m, 1e-3), 0)
    return np.concatenate([rgb, m], -1)


def _reduce(rgba, w, h):
    """premultiplied box reduction to w x h"""
    a = rgba[..., 3:] / 255.0
    pm = np.concatenate([rgba[..., :3] * a, rgba[..., 3:]], -1).astype(np.float32)
    red = np.zeros((h, w, 4), np.float32)
    for c in range(4):
        red[..., c] = np.asarray(Image.fromarray(pm[..., c]).resize((w, h), Image.BOX), np.float32)
    al = red[..., 3:] / 255.0
    col = np.where(al > 1e-4, red[..., :3] / np.maximum(al, 1e-4), 0)
    return np.clip(np.concatenate([col, red[..., 3:]], -1), 0, 255).astype(np.uint8)


def fx_cells(planes, tex):
    """the half-ribbon cells: ([25] source halves, [25] arriving halves) as CELL_W x CELL_H RGBA, the brightest
    colour and the half's aspect (height / width)"""
    fr, box = frames(planes, tex, scale=1.0)
    h, w = fr[0].shape[:2]
    mid = w // 2
    src, dst = [], []
    for k in range(1, FX_FRAMES + 1):                     # anm frames 1 - 25 (0 is the curves' start: nothing yet)
        f = fr[k]
        src.append(_reduce(_to_rgba(f[:, :mid], mid, h), CELL_W, CELL_H))
        dst.append(_reduce(_to_rgba(f[:, mid:], w - mid, h), CELL_W, CELL_H))
    peak = np.concatenate([f.reshape(-1, 3) for f in fr])
    lum = peak.max(1)
    top = np.clip(peak[np.argsort(lum)[-max(1, len(lum) // 2000):]].mean(0), 0, 255)
    return src, dst, top, h / float(mid)


def glyph_cell(ch, font_path, top, bottom, mid=None, ss=4):
    """one glyph GLYPH_TW x GLYPH_TH, a vertical fill gradient (top -> [mid ->] bottom) with a dark outline"""
    w, h = GLYPH_TW * ss, GLYPH_TH * ss
    font = ImageFont.truetype(font_path, int(h * 0.80))
    bb = font.getbbox('0')
    org = ((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1])
    if ch in '.-+%':
        cb = font.getbbox(ch)
        org = ((w - (cb[2] - cb[0])) / 2 - cb[0], org[1])
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).text(org, ch, font=font, fill=255)
    stroke = Image.new('L', (w, h), 0)
    ImageDraw.Draw(stroke).text(org, ch, font=font, fill=255, stroke_width=int(2.2 * ss), stroke_fill=255)
    stroke = stroke.filter(ImageFilter.GaussianBlur(0.6 * ss))
    out = np.zeros((h, w, 4), np.float32)
    s = np.asarray(stroke, np.float32)[..., None] / 255.0
    out[..., :3] = OUTLINE
    out[..., 3:] = s
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    if mid is None:
        fill = np.asarray(top, np.float32) * (1 - t) + np.asarray(bottom, np.float32) * t
    else:
        grad = np.asarray(mid, np.float32)                  # [rows, 3]: sampled down the glyph
        idx = np.linspace(0, len(grad) - 1, h)
        fill = np.stack([np.interp(idx, np.arange(len(grad)), grad[:, c]) for c in range(3)], -1)
    fill = np.repeat(fill[:, None, :], w, 1)
    m = np.asarray(mask, np.float32)[..., None] / 255.0
    out[..., :3] = out[..., :3] * (1 - m) + fill * m
    out[..., 3:] = np.maximum(out[..., 3:], m)
    return _reduce(np.concatenate([out[..., :3], out[..., 3:] * 255.0], -1), GLYPH_TW, GLYPH_TH)


def sheet_of(src, dst, gray, top, font_path):
    """the 512 x 512 texture: the 50 half-ribbon cells (4 across), then the 2 x 14 glyphs; {name: (x, y, w, h)}"""
    sh = np.zeros((SHEET, SHEET, 4), np.uint8)
    cells = {}
    per = SHEET // (CELL_W + 0)
    for i, im in enumerate(src + dst):
        x, y = (i % per) * CELL_W, (i // per) * (CELL_H + 2)
        sh[y:y + CELL_H, x:x + CELL_W] = im
        cells[('s%d' if i < FX_FRAMES else 'd%d') % (i % FX_FRAMES + 1)] = (x, y, CELL_W, CELL_H)
    y0 = ((len(src) + len(dst) + per - 1) // per) * (CELL_H + 2)
    base = np.array([121, 111, 255], np.float32)
    x, y = 0, y0
    for set_, kw in (('g', dict(top=None, bottom=None, mid=gray)), ('p', dict(top=top, bottom=base, mid=None))):
        for k, ch in enumerate(GLYPHS):
            if x + GLYPH_TW > SHEET:
                x, y = 0, y + GLYPH_TH + 2
            sh[y:y + GLYPH_TH, x:x + GLYPH_TW] = glyph_cell(ch, font_path, **kw)
            cells['%s%d' % (set_, k)] = (x, y, GLYPH_TW, GLYPH_TH)
            x += GLYPH_TW + 2
    assert y + GLYPH_TH <= SHEET
    return sh, cells


# ------------------------------------------------------------------------------------------------ dmg.flx
def num_bounds(f, sprite):
    """the panel's num_mc place, its matrix and its 3- / 2-digit cells' bounds (x0, y0, x1, y1) in the panel's units"""
    k = f.frame_key(sprite, 0)
    pl = next(f.places[pi] for pi in k.places if f.instance_name(f.places[pi]) == 'num_mc')
    m = f.transforms[pl.xform].matrix()
    out = {}
    for lab in ('num_3', 'num_2'):
        rects = _ops_bounds(f, pl.char, f.sprite_labels(pl.char)[lab])
        a = _apply(m, (min(r[0] for r in rects), min(r[1] for r in rects)))
        b = _apply(m, (max(r[2] for r in rects), max(r[3] for r in rects)))
        out[lab] = (a[0], a[1], b[0], b[1])
    return pl, m, out


def _apply(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def _ops_bounds(f, sprite, frame, m=(1, 0, 0, 1, 0, 0), depth=0):
    """the image rectangles (x0, y0, x1, y1) a sprite draws at a frame, children at their first frame"""
    import flx_render as FR
    out = []
    if depth > 16:
        return out
    for pi in f.frame_key(sprite, frame).places:
        p = f.places[pi]
        if p.kind == flx.KIND_IMAGE:
            r = f.infos[p.info]
            a = _apply(m, (r.x, r.y))
            b = _apply(m, (r.x + r.w, r.y + r.h))
            out.append((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])))
        elif p.kind != flx.KIND_TEXT:
            cm = FR._mul(m, f.transforms[p.xform].matrix()) if p.xform != flx.NONE16 else m
            out += _ops_bounds(f, p.char, 0, cm, depth + 1)
    return out


def mirror(x, y, sx, sy):
    """a transform mirrored left to right (Flash skew: rot2 180 degrees; rot 0)"""
    return flx.Transform(0x3 | 0x4 | 0x8 | 0x20, x, y, sx, sy, 0, 0x8000)


def build(src, xfbin_path, out, preview=False, font_path=FONT):
    f = flx.read(open(os.path.join(src, 'dmg.flx'), 'rb').read())
    tl = flx.Tlst(open(os.path.join(src, 'texlist.lst'), 'rb').read())
    assert not any(f.instance_name(p) in NAMES for p in f.places), 'dmg.flx already has the Yuya drain HUD'
    planes, tex, info = load(xfbin_path)
    s_cells, d_cells, top, aspect = fx_cells(planes, tex)
    sh, cells = sheet_of(s_cells, d_cells, info['gray'], top, font_path)
    tslot = len(tl.slots)
    tl.slots.append(0)
    for n, (x, y, w, h) in cells.items():
        tl.add('inf_dmg_yy_' + n, tslot, x, y, w, h, SHEET, SHEET)
    img = lambda n: 'inf_dmg_yy_' + n        # noqa: E731
    fw, fh = FX_W, FX_W * aspect
    # the effect sprite: 1 nothing, 2 - 26 the source half (sparks leaving it rightwards), 27 - 51 the arriving half
    # (from the left), each cell drawn about its centre; placed twice: yydhfx_mc as is, yydhfxm_mc mirrored
    fxs = f.add_sprite([[]] + [[f.image_place(img('%s%d' % (h, k)), fw, fh)] for h in 'sd'
                                for k in range(1, FX_FRAMES + 1)])
    gw, gh = GLYPH_H * GLYPH_TW / GLYPH_TH, GLYPH_H
    gly = f.add_sprite([[]] + [[f.image_place(img('%s%d' % (s, k)), gw, gh)] for s in 'gp'
                                for k in range(len(GLYPHS))])
    # slot i's centre: its right edge is the sum of the advances right of it (the row's right end at 0), its centre
    # half its own advance left of that; the cells are drawn about their centres
    right = [-sum(GLYPH_ADV[i + 1:]) * GLYPH_H for i in range(N_GLYPH)]
    xs = [r - GLYPH_ADV[i] * GLYPH_H / 2 for i, r in enumerate(right)]
    row = f.add_sprite([[f.sprite_place(gly, 'yydhg%d_mc' % i, flx.Transform.make(round(xs[i], 3), -gh / 2), slot=i,
                                        depth=i + 1) for i in range(N_GLYPH)]])
    adv = xs
    places = {}
    col = flx.Color((100 if preview else 0, 100, 100, 100), (0, 0, 0, 0))
    for panel in (1, 2, 3, 4):
        pl, m, nb = num_bounds(f, panel)
        cx, cy = m[4], m[5]
        sc = (m[0] ** 2 + m[1] ** 2) ** 0.5
        x3a, y3a, x3b, y3b = nb['num_3']
        x2a, y2a, x2b, y2b = nb['num_2']
        cy_num = (y3a + y3b) / 2
        rx, by = x2b, y3a - NUM_GAP * sc                    # the numbers' right end and bottom (panel units)
        dh = f.add_sprite([[f.sprite_place(fxs, 'yydhfx_mc', flx.Transform.make(0.0, cy_num - cy), slot=0, depth=1,
                                           blend=9),
                            f.sprite_place(fxs, 'yydhfxm_mc', mirror(0.0, cy_num - cy, 1.0, 1.0), slot=1, depth=2,
                                           blend=9),
                            f.sprite_place(row, 'yydhnum_mc', flx.Transform.make(rx - cx, by - cy), slot=2, depth=3)]])
        top_d = max(f.places[pi].depth for pi in f.frame_key(panel, 0).places)
        f.insert_place(panel, f.sprite_place(dh, 'yydh_mc', flx.Transform.make(cx, cy, sc), color=col,
                                             slot=f.sprites[panel].nslots, depth=top_d + 1))
        places[panel] = dict(origin=(round(cx, 2), round(cy, 2)), scale=round(sc, 4), num3=nb['num_3'],
                             numbers_right=round(rx, 2), numbers_bottom=round(by, 2))
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(src):
        if fn.endswith('.nut'):
            shutil.copy(os.path.join(src, fn), out)
    open(os.path.join(out, 'img-%05d.nut' % tslot), 'wb').write(nut.write_ntwu([(TEXTURE_ID, 0x33, sh)]))
    open(os.path.join(out, 'texlist.lst'), 'wb').write(tl.build())
    open(os.path.join(out, 'dmg.flx'), 'wb').write(flx.write(f))
    return dict(fx=fxs, glyph=gly, row=row, places=places, texture_slot=tslot, cells=cells, sheet=sh, top=top,
                aspect=aspect, gray=info, fx_size=(fw, fh), glyph_size=(gw, gh), adv=adv)


if __name__ == '__main__':
    argv = sys.argv[1:]
    font = FONT
    if '--font' in argv:
        i = argv.index('--font')
        font = argv[i + 1]
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith('--')]
    if args[:1] == ['strip'] and len(args) == 3:
        box, info = strip(args[1], args[2])
        print('ribbon box %s; gray: btl_life_bar column %d rows %d - %d' % (box, info['gray_col'], *info['gray_rows']))
    elif args[:1] == ['build'] and len(args) == 4:
        r = build(args[1], args[2], args[3], preview='--preview' in argv, font_path=font)
        print('yydh_mc: fx sprite %d, glyph %d, row %d, texture slot %d, top colour %s, half aspect %.3f, places %s' % (
            r['fx'], r['glyph'], r['row'], r['texture_slot'], np.round(r['top']).astype(int).tolist(), r['aspect'],
            r['places']))
    else:
        sys.exit(__doc__)
