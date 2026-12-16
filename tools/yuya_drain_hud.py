#!/usr/bin/env python3
"""Yuya's drain on the damage panels (ui/info/dmg; fighters/yuya/README.md "Drain HUD"): ASBR's absorb effect
(btl_absorption_hhg_01, the super meter's) as one ribbon across the screen from the drained fighter's percent to
Yuya's, the victim's "+0.8%" in the effect's colour, and Yuya's gray health ("-2.4%") in ASBR's recoverable-health
colour. Clips "yydhrib_mc" (the ribbon's span) and "yydh_mc" (the numbers) in the per-player panel sprites, hidden
(alpha 0) until the executable shows them (tools/yuya_drain_hud_cave.c).

  python3 -I tools/yuya_drain_hud.py strip XFBIN OUT.png              the effect's 25 frames (the whole ribbon)
  python3 -I tools/yuya_drain_hud.py build SRC_DMG_DIR XFBIN OUT_DIR [--preview] [--font FONT]
  python3 -I tools/yuya_drain_hud.py check OUT_DIR                    every span's ends on the two percents

XFBIN: ASBR's data/ui/hud/btl_cmn_launch.xfbin (read only, with tools/xfbin.py; nothing in it is run). SRC_DMG_DIR:
the installed data/ui/info/dmg (dmg.flx, texlist.lst, img-*.nut: every HUD built so far); the output adds to it, so
it must be the newest one (built over an older one it drops the HUDs added since). --preview: drawn visible, for
tools/flx_render.py only.

THE EFFECT (btl_absorption_hhg_01: anm 25 frames at 30 fps = 50 Smash frames): three ribbon planes (a, b, c: one
strip each, x -196 - 243 x 1.447, about 9 tall, curved; a mirrored top to bottom), texture btl_spark00 (64 x 128 DXT5,
a quarter flame), vertex colour (121, 111, 255) with alpha fading at both ends, additive. Material curves: U scale 3.5
(mirrored repeat: streaks across the strip), V scale 2 and V offset -2 -> 1 eased over 20 frames (c from frame 0,
b from 4, a from 5; clamped): one flame, half the ribbon long, runs from the v = 1 end (left: the source, the drained
gauge) to the v = 0 end (right: the absorber's). Rendered here from the meshes, coords, texture and curves, each
plane PLANE_THICK times as wide (to read at HUD size).
On the panels (additive, blend 9): the ribbon sprite yydhribfx_mc (frame 1 none, 1 + k anm frame k) has its source
end at x 0 and the absorber's at RIB_LEN. The span sprite yydhrib_mc (in panel sprites 1, 3, 4, the per-player-count
layouts' ones) has a frame for every player count 2 - 8 and (victim panel, Yuya's panel) (span_frame), placing the
ribbon from the victim's percent to Yuya's (the root labels dmg_2 - dmg_8's panel places + each panel's two-digit
percent's centre) in the units of the later panel of the two (the host: drawn over the panels between), scaled to the
distance, its height RIB_RATIO x the distance kept in RIB_MIN - RIB_MAX, mirrored (Flash's skew, rot2 180 degrees)
when Yuya is left of the victim (flags 0x3F: the game decodes only flx.GAME_FLAGS). The cave sends the host's span
to that frame and the ribbon to 1 + k; n is the layout the game shows (the panel's +0xA0: dmg_4 in a 1v1) and a
panel's index its ordinal among the live slots (tools/yuya_drain_hud_cave.c).

THE NUMBERS (yydhnum_mc, 7 glyph children yydhg0_mc - yydhg6_mc, right-aligned by the cave): each glyph clip's frame
1 none, 2 - 15 the gray glyphs "0" - "9" "." "-" "+" "%", 16 - 29 the same in the absorb colour. Gray: btl_life_r's
colour (material life_recover: life_a x btl_life_bar at its uv1 U 0.754, the bar texture's column 48, rows V 0.008 -
0.698), top to bottom. Absorb: from the ribbon's own render (its brightest additive colour at the top to the vertex
colour 121, 111, 255). GLYPH_H tall: about a third of the percent's digits, above the percent, its right end at the
two-digit percent's "%".
One new texture (slot len(texlist), img-NNNNN.nut, BC3 1024 x 1024, id TEXTURE_ID); every other file copied unchanged.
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
SHEET_W, SHEET_H = 1024, 1024
FX = 'btl_absorption_hhg_01'
PLANES = ('a', 'b', 'c')
FX_FRAMES = 25                     # anm frames (each 2 Smash frames)
CELL_W, CELL_H = 480, 68           # a whole ribbon's cell (texels; the render's box, about 676 x 110)
PLANE_THICK = 2.0                  # each plane drawn this much wider about its middle line, to read at HUD size
RIB_LEN, RIB_TALL = 1000.0, 100.0  # the ribbon sprite's units: its two ends at x 0 and RIB_LEN, its planes' height
RIB_MIN, RIB_MAX = 50.0, 90.0      # the planes' height on the screen: ASBR's proportion (0.135 x the length), kept in
                                   # these bounds so it reads at HUD size (8 players' neighbours / 2 players' panels)
MAX_PLAYERS = 8
SPAN_PANELS = (1, 3, 4)            # the per-player-count layouts' panel sprites (dmg_2 - dmg_8; 2 is the special
                                   # modes': no ribbon there, its places are not these)
GLYPHS = '0123456789.-+%'
GLYPH_TW, GLYPH_TH = 20, 30        # a glyph's cell (texels)
GLYPH_H = 30.0                     # its height on the panel (the percent's digits: 96 cells, about 70 drawn)
GLYPH_ADV = (0.62, 0.62, 0.62, 0.62, 0.36, 0.62, 0.74)   # each glyph slot's advance x GLYPH_H, left to right: the
                                   # text is right-aligned with one decimal, so slot 4 is always the "." and 6 the "%"
NUM_GAP = 2.0                      # the numbers' bottom: this far above the percent's cells' top
N_GLYPH = 7                        # "-999.9%"
NAMES = ('yydh_mc', 'yydhnum_mc') + tuple('yydhg%d_mc' % i for i in range(N_GLYPH)) + ('yydhrib_mc', 'yydhribfx_mc')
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


def ribbon_ends(planes):
    """the ribbon's two ends (x of its planes' first / last vertex column) and its planes' vertical span"""
    pts = np.concatenate([planes[p]['pos'] for p in PLANES])
    return pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max()


def thicken(planes, k=PLANE_THICK):
    """the planes with each strip k times as wide about its middle line: every vertex moved away from the midpoint
    between it and its partner across the strip (the vertex of one of its faces at the same v, u 0.5 off: the strip
    is two quads wide, u 0 - 0.5 - 1, u 0 and 1 on one edge); the length, curve and uv unchanged"""
    out = {}
    for p, pl in planes.items():
        pos, uv = pl['pos'], pl['uv']
        new = pos.copy()
        for i in range(len(pos)):
            best = None
            for fc in pl['faces']:
                if i not in fc:
                    continue
                for j in fc:
                    if abs(uv[j, 1] - uv[i, 1]) < 1e-4 and abs(abs(uv[j, 0] - uv[i, 0]) - 0.5) < 1e-3:
                        d = np.hypot(*(pos[j] - pos[i]))
                        if best is None or d < best[0]:
                            best = (d, j)
            if best is not None:
                c = (pos[i] + pos[best[1]]) / 2.0
                new[i] = c + k * (pos[i] - c)
        out[p] = dict(pl, pos=new)
    return out


def fx_cells(planes, tex):
    """the whole ribbon's 25 cells (anm frames 1 - 25) as CELL_W x CELL_H RGBA, their box, the brightest colour"""
    fr, box = frames(planes, tex, scale=1.0)
    h, w = fr[0].shape[:2]
    cells = [_reduce(_to_rgba(fr[k], w, h), CELL_W, CELL_H) for k in range(1, FX_FRAMES + 1)]
    peak = np.concatenate([f.reshape(-1, 3) for f in fr])
    lum = peak.max(1)
    top = np.clip(peak[np.argsort(lum)[-max(1, len(lum) // 2000):]].mean(0), 0, 255)
    return cells, box, top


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


def sheet_of(cells_fx, gray, top, font_path):
    """the 1024 x 512 texture: the 25 ribbon cells (3 across), then the 2 x 14 glyphs; {name: (x, y, w, h)}"""
    sh = np.zeros((SHEET_H, SHEET_W, 4), np.uint8)
    cells = {}
    per = SHEET_W // CELL_W
    for i, im in enumerate(cells_fx):
        x, y = (i % per) * CELL_W, (i // per) * (CELL_H + 2)
        sh[y:y + CELL_H, x:x + CELL_W] = im
        cells['r%d' % (i + 1)] = (x, y, CELL_W, CELL_H)
    y0 = ((len(cells_fx) + per - 1) // per) * (CELL_H + 2)
    base = np.array([121, 111, 255], np.float32)
    x, y = 0, y0
    for set_, kw in (('g', dict(top=None, bottom=None, mid=gray)), ('p', dict(top=top, bottom=base, mid=None))):
        for k, ch in enumerate(GLYPHS):
            if x + GLYPH_TW > SHEET_W:
                x, y = 0, y + GLYPH_TH + 2
            sh[y:y + GLYPH_TH, x:x + GLYPH_TW] = glyph_cell(ch, font_path, **kw)
            cells['%s%d' % (set_, k)] = (x, y, GLYPH_TW, GLYPH_TH)
            x += GLYPH_TW + 2
    assert y + GLYPH_TH <= SHEET_H
    return sh, cells


def span_frame(n, v, y):
    """the ribbon span sprite's frame (1-based, as the cave's goto) for n players, victim panel v, Yuya's y (0-based):
    1 is none; then for n = 2 - 8 every (v, y), v major (tools/yuya_drain_hud_cave.c yd_span_frame)"""
    return 2 + n * (n - 1) * (n - 2) // 3 + v * (n - 1) + (y if y < v else y - 1)


def layouts(f):
    """{n: [(panel sprite, (x, y) of panel k's origin)] for k < n}: the root's labels dmg_1 - dmg_8 (the game's
    per-player-count layouts: the panels' places, translation only)"""
    labs = f.sprite_labels(0)
    out = {}
    for n in range(1, MAX_PLAYERS + 1):
        k = f.frame_key(0, labs['dmg_%d' % n])
        got = {}
        for pi in k.places:
            p = f.places[pi]
            nm = f.instance_name(p)
            if nm and nm.startswith('dmg_') and nm[4:].isdigit():
                m = f.transforms[p.xform].matrix()
                assert abs(m[0] - 1) < 1e-6 and abs(m[3] - 1) < 1e-6 and not m[1] and not m[2], (n, nm, m)
                got[int(nm[4:]) - 1] = (p.char, (m[4], m[5]))
        out[n] = [got[i] for i in range(n)]
    return out


def percent_centre(f, sprite):
    """the damage percent's centre in a panel sprite: the two-digit percent's cells (digits and "%")"""
    _pl, _m, nb = num_bounds(f, sprite)
    x0, y0, x1, y1 = nb['num_2']
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def span_places(f, lay):
    """{(n, v, y): (x, y, length, thickness)}: the ribbon's start (the victim's percent) in the host panel's units (the
    host: the later of the two, max(v, y), drawn over every panel between), its signed length to Yuya's percent and
    its planes' height"""
    out = {}
    for n in range(2, MAX_PLAYERS + 1):
        pan = lay[n]
        for v in range(n):
            for y in range(n):
                if v == y:
                    continue
                cv, cy_ = percent_centre(f, pan[v][0]), percent_centre(f, pan[y][0])
                pv = (pan[v][1][0] + cv[0], pan[v][1][1] + cv[1])
                py = (pan[y][1][0] + cy_[0], pan[y][1][1] + cy_[1])
                host = pan[max(v, y)][1]
                assert abs(pv[1] - py[1]) < 1e-3, 'the panels are not on one row (%d players)' % n
                length = py[0] - pv[0]
                tall = min(RIB_MAX, max(RIB_MIN, abs(length) * RIB_RATIO[0]))
                out[(n, v, y)] = (pv[0] - host[0], pv[1] - host[1], length, tall)
    return out


RIB_RATIO = [0.135]                # set from the planes by build(): their height / their length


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
    """a transform mirrored left to right (Flash skew: rot2 180 degrees; rot 0), flags 0x3F: both angles written, as
    the game decodes it (0x034024A8 handles only flx.GAME_FLAGS; the first build's 0x2F, angle B alone, left the
    ribbon's matrix unwritten: drawn unscaled at the host panel's origin, the purple streak right of its percent)"""
    return flx.Transform(0x3F, x, y, sx, sy, 0, 0x8000)


def build(src, xfbin_path, out, preview=False, font_path=FONT):
    f = flx.read(open(os.path.join(src, 'dmg.flx'), 'rb').read())
    tl = flx.Tlst(open(os.path.join(src, 'texlist.lst'), 'rb').read())
    assert not any(f.instance_name(p) in NAMES for p in f.places), 'dmg.flx already has the Yuya drain HUD'
    planes, tex, info = load(xfbin_path)
    planes = thicken(planes)
    fx_c, box, top = fx_cells(planes, tex)
    sh, cells = sheet_of(fx_c, info['gray'], top, font_path)
    tslot = len(tl.slots)
    tl.slots.append(0)
    for n, (x, y, w, h) in cells.items():
        tl.add('inf_dmg_yy_' + n, tslot, x, y, w, h, SHEET_W, SHEET_H)
    img = lambda n: 'inf_dmg_yy_' + n        # noqa: E731
    # the ribbon (yydhribfx_mc): frame 1 nothing, 1 + k anm frame k; its source end (the drained gauge's, v = 1) at
    # x 0, the absorber's at RIB_LEN, its planes' vertical middle at y 0 and their height RIB_TALL
    x0e, x1e, y0e, y1e = ribbon_ends(planes)
    RIB_RATIO[0] = (y1e - y0e) / (x1e - x0e)
    kx, ky = RIB_LEN / (x1e - x0e), RIB_TALL / (y1e - y0e)
    yc = (y0e + y1e) / 2.0
    bx0, by0, bx1, by1 = box
    rect = ((bx0 - x0e) * kx, (by0 - yc) * ky, (bx1 - bx0) * kx, (by1 - by0) * ky)
    rib = f.add_sprite([[]] + [[flx.Place(flx.KIND_IMAGE, 0, f.add_image(img('r%d' % k)), 0,
                                          info=f.add_info(None, *[round(v, 3) for v in rect]))]
                               for k in range(1, FX_FRAMES + 1)])
    # the span (yydhrib_mc, in every panel sprite): frame span_frame(n, v, y) puts the ribbon from the victim's
    # percent to Yuya's in the host panel's units (mirrored, Flash's skew, when Yuya is left of the victim)
    lay = layouts(f)
    sp = span_places(f, lay)
    # frame 1 (none) keeps the ribbon too (at its blank frame 1): one instance in every frame (same slot and
    # character), so the cave finds it whatever frame the span was on
    frames_ = [[f.sprite_place(rib, 'yydhribfx_mc', flx.Transform.make(0.0, 0.0), slot=0, depth=1, blend=9)]] + \
        [None] * len(sp)
    for (n, v, y), (x, yy, length, tall) in sp.items():
        sx, sy = abs(length) / RIB_LEN, tall / RIB_TALL
        t = flx.Transform.make(round(x, 3), round(yy, 3), round(sx, 5), round(sy, 5)) if length > 0 else \
            mirror(round(x, 3), round(yy, 3), round(sx, 5), round(sy, 5))
        frames_[span_frame(n, v, y) - 1] = [f.sprite_place(rib, 'yydhribfx_mc', t, slot=0, depth=1, blend=9)]
    assert all(fr is not None for fr in frames_)
    span = f.add_sprite(frames_)
    gw, gh = GLYPH_H * GLYPH_TW / GLYPH_TH, GLYPH_H
    gly = f.add_sprite([[]] + [[f.image_place(img('%s%d' % (s, k)), gw, gh)] for s in 'gp'
                                for k in range(len(GLYPHS))])
    # slot i's centre: its right edge is the sum of the advances right of it (the row's right end at 0), its centre
    # half its own advance left of that; the cells are drawn about their centres
    right = [-sum(GLYPH_ADV[i + 1:]) * GLYPH_H for i in range(N_GLYPH)]
    xs = [r - GLYPH_ADV[i] * GLYPH_H / 2 for i, r in enumerate(right)]
    row = f.add_sprite([[f.sprite_place(gly, 'yydhg%d_mc' % i, flx.Transform.make(round(xs[i], 3), -gh / 2), slot=i,
                                        depth=i + 1) for i in range(N_GLYPH)]])
    places = {}
    col = flx.Color((100 if preview else 0, 100, 100, 100), (0, 0, 0, 0))
    for panel in (1, 2, 3, 4):
        pl, m, nb = num_bounds(f, panel)
        cx, cy = m[4], m[5]
        sc = (m[0] ** 2 + m[1] ** 2) ** 0.5
        x3a, y3a, x3b, y3b = nb['num_3']
        x2a, y2a, x2b, y2b = nb['num_2']
        rx, by = x2b, y3a - NUM_GAP * sc                    # the numbers' right end and bottom (panel units)
        dh = f.add_sprite([[f.sprite_place(row, 'yydhnum_mc', flx.Transform.make(rx - cx, by - cy), slot=0,
                                           depth=1)]])
        top_d = max(f.places[pi].depth for pi in f.frame_key(panel, 0).places)
        f.insert_place(panel, f.sprite_place(dh, 'yydh_mc', flx.Transform.make(cx, cy, sc), color=col,
                                             slot=f.sprites[panel].nslots, depth=top_d + 1))
        if panel in SPAN_PANELS:
            f.insert_place(panel, f.sprite_place(span, 'yydhrib_mc', flx.Transform.make(0.0, 0.0), color=col,
                                                 slot=f.sprites[panel].nslots, depth=top_d + 2))
        places[panel] = dict(origin=(round(cx, 2), round(cy, 2)), scale=round(sc, 4), num3=nb['num_3'],
                             numbers_right=round(rx, 2), numbers_bottom=round(by, 2),
                             percent_centre=tuple(round(v, 2) for v in percent_centre(f, panel)))
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(src):
        if fn.endswith('.nut'):
            shutil.copy(os.path.join(src, fn), out)
    open(os.path.join(out, 'img-%05d.nut' % tslot), 'wb').write(nut.write_ntwu([(TEXTURE_ID, 0x33, sh)]))
    open(os.path.join(out, 'texlist.lst'), 'wb').write(tl.build())
    open(os.path.join(out, 'dmg.flx'), 'wb').write(flx.write(f))
    return dict(rib=rib, span=span, glyph=gly, row=row, places=places, texture_slot=tslot, cells=cells, sheet=sh,
                top=top, gray=info, rect=rect, spans=sp, glyph_size=(gw, gh), adv=xs)


def check(out_dir):
    """the built dmg: for every player count and (victim, Yuya) pair, the span frame drawn through the real layout
    (root label dmg_n, the panels' places, the host panel's yydhrib_mc, its frame, the ribbon's transform and rectangle)
    puts the ribbon's ends on the two percents' centres; -> [(n, v, y, error in units)]"""
    import flx_render as FR
    f = flx.read(open(os.path.join(out_dir, 'dmg.flx'), 'rb').read())
    lay = layouts(f)
    labs = f.sprite_labels(0)
    bad = []
    for n in range(2, MAX_PLAYERS + 1):
        root = f.frame_key(0, labs['dmg_%d' % n])
        for v in range(n):
            for y in range(n):
                if v == y:
                    continue
                host = max(v, y)
                pl = next(f.places[pi] for pi in root.places if f.instance_name(f.places[pi]) == 'dmg_%d' % (host + 1))
                m = f.transforms[pl.xform].game_matrix()
                ps = f.frame_key(pl.char, 0)
                sp = next(f.places[pi] for pi in ps.places if f.instance_name(f.places[pi]) == 'yydhrib_mc')
                m = FR._mul(m, f.transforms[sp.xform].game_matrix())
                kp = [f.places[pi] for pi in f.frame_key(sp.char, span_frame(n, v, y) - 1).places]
                assert len(kp) == 1 and f.instance_name(kp[0]) == 'yydhribfx_mc'
                m = FR._mul(m, f.transforms[kp[0].xform].game_matrix())     # as the game decodes it
                a, b = _apply(m, (0.0, 0.0)), _apply(m, (RIB_LEN, 0.0))
                cv, cy_ = percent_centre(f, lay[n][v][0]), percent_centre(f, lay[n][y][0])
                want_a = (lay[n][v][1][0] + cv[0], lay[n][v][1][1] + cv[1])
                want_b = (lay[n][y][1][0] + cy_[0], lay[n][y][1][1] + cy_[1])
                err = max(abs(a[0] - want_a[0]), abs(a[1] - want_a[1]), abs(b[0] - want_b[0]), abs(b[1] - want_b[1]))
                bad.append((n, v, y, err))
    return bad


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
        print('yydh_mc: ribbon sprite %d, span %d (%d pairs), glyph %d, row %d, texture slot %d, top colour %s, '
              'ribbon rect %s, places %s' % (r['rib'], r['span'], len(r['spans']), r['glyph'], r['row'],
                                             r['texture_slot'], np.round(r['top']).astype(int).tolist(),
                                             [round(v, 1) for v in r['rect']], r['places']))
    elif args[:1] == ['check'] and len(args) == 2:
        res = check(args[1])
        worst = max(e for *_k, e in res)
        bad = flx.bad_transforms(flx.read(open(os.path.join(args[1], 'dmg.flx'), 'rb').read()))
        for si, fi, nm, fl in bad:
            print('TRANSFORM sprite %d frame %d %s flags 0x%02X: the game does not decode it' % (si, fi + 1, nm, fl))
        worst = worst if not bad else max(worst, 1e9)
        print('%d (players, victim, Yuya) spans checked through the root layouts: the ribbon\'s ends on both '
              'percents\' centres, worst error %.4f units' % (len(res), worst))
        sys.exit(0 if worst < 0.01 else 1)
    else:
        sys.exit(__doc__)
