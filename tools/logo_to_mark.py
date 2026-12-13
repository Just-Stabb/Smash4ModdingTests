#!/usr/bin/env python3
"""A game logo (any colours) -> a Smash 4 series symbol ("mark") in the game's style: one flat tone, drawn grey
and semi-transparent by the game's layouts like every other series' symbol.

  python3 tools/logo_to_mark.py LOGO.png --name NAME --templates MARK_DIR --out OUT [--tex-id 0x2803A010]
          [--preview PREVIEW.png] [--keep-light] [--dark 0.35] [--glow-sat 0.15] [--glow-grow 3] [--speckle 40]

LOGO       a logo picture (RGBA). Its symbol is its dark, unsaturated, opaque part (the lettering and the bars of
           a black logo); a white logo: --keep-light (the light part instead).
           - outlines of the other tone (a black logo's white rims) are left out: they become the gaps that
             keep the letters apart, as on the game's own text symbols (F-Zero, Star Fox, Wrecking Crew);
           - coloured effects (saturation >= --glow-sat, and their light cores within --glow-grow px: My Hero
             Ultra Rumble's cyan lightning) are dropped, shape and all; a thin stroke (<= 8 px) with the symbol
             on both sides (across a letter's stem) is healed, the rest left as background; or, with
             --effect keep, the effect is part of the symbol: solid, in the symbol's one tone (its colour dropped),
             its glow from --effect-alpha up and its light cores, grown --effect-grow px (My Hero Ultra Rumble's
             lightning as the user asked: "make the lightning part of the icon rather than turning it into
             lines", "The lightning should still be gray");
           - holes in the symbol of fewer than --speckle px and at most 6 px across (the grunge texture's
             flecks) are filled; letter counters (O, R, A, B) and the gaps between letters and bars stay.
MARK_DIR   a ui/replace[/append]/mark folder holding any vanilla series' mark_00 / 30 / 60 files (the format,
           size and tiling are taken from them: mark_00 128 and mark_30 256 BC4, mark_60 256 BC3).
OUT        gets ui/replace/append/mark/mark_00|30|60/mark_NN_<NAME>.nut (the DLC series' folder: a ui_mark_db row
           with flag 1 makes the game look there first; tools/add_series.py), new texture ids from --tex-id, a PNG
           beside each, and NAME_symbol.png (the white symbol on transparency, for tools/add_series.py).

How the game draws its symbols (measured on every vanilla mark file, the user's ui of Dec 10):
- mark_00 (128 x 128) and mark_30 (256 x 256): BC4, one channel: the symbol white (255) on black, ~1 px of
  anti-aliased edge (pixels 12-243: 0.7 x the edge length); no colour, no alpha in the file: the grey and
  the transparency are the layout's (the same for every series), so a flat white mask looks like the others.
- mark_60 (256 x 256): BC3, the symbol black with a ~5 px white outline, on transparency.
- canvas: centred (centre 0.50 +- 0.02 of the side); the longer side fitted to 0.74 - 0.89 of the canvas for
  squarish symbols (Pokemon 0.78, Mario 0.75, Fire Emblem 0.78 in mark_30), 0.95 - 0.99 for wide ones
  (Duck Hunt 0.98, F-Zero 0.96, Star Fox 0.98, Street Fighter 0.99 in mark_30; 0.91 - 0.97 in mark_60).
  A symbol wider than 1.35 : 1 gets the wide fit (0.96, mark_60 0.92), else tools/add_series.py's (0.80, 0.68).
"""
import argparse
import os
import struct
import sys
from collections import deque

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nut  # noqa: E402
from add_series import SETS, mark_image  # noqa: E402
from add_stage import texture_ids  # noqa: E402

WIDE = 1.35
WIDE_SETS = {'00': (0.96, 0), '30': (0.96, 0), '60': (0.92, 5)}


def _grow(m, r):
    out = m.copy()
    for _ in range(r):
        g = out.copy()
        g[1:] |= out[:-1]
        g[:-1] |= out[1:]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = g
    return out


def _components(m):
    """4-connected components of a bool mask: a list of (ys, xs)"""
    h, w = m.shape
    seen = np.zeros_like(m)
    out = []
    for y0, x0 in zip(*np.nonzero(m)):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)])
        seen[y0, x0] = True
        ys, xs = [], []
        while q:
            y, x = q.popleft()
            ys.append(y)
            xs.append(x)
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    q.append((yy, xx))
        out.append((np.array(ys), np.array(xs)))
    return out


def _fill_across(sym, unknown, limit=8):
    """an unknown pixel becomes symbol where the symbol is on both sides of it, across a run of at most limit
    unknown pixels along its row or its column (a thin lightning stroke across a stem: the stem heals), and
    background otherwise (the effect's own shape is not kept; filling it from the nearer side instead grew
    blobs where the strokes are thick and joined letters to the bars)"""
    h, w = sym.shape

    def line(u, s):
        v = np.zeros(len(u), bool)
        i, n = 0, len(u)
        while i < n:
            if not u[i]:
                i += 1
                continue
            j = i
            while j < n and u[j]:
                j += 1
            if i > 0 and j < n and j - i <= limit and s[i - 1] and s[j]:
                v[i:j] = True
            i = j
        return v

    across = np.array([line(unknown[y], sym[y]) for y in range(h)])
    across |= np.array([line(unknown[:, x], sym[:, x]) for x in range(w)]).T
    out = sym & ~unknown
    out[unknown] = across[unknown]
    return out


def silhouette(rgba, dark=0.35, glow_sat=0.15, glow_grow=3, speckle=40, keep_light=False, effect='drop',
               effect_alpha=0.3, effect_grow=1):
    """the logo's symbol, a bool mask (its size), and a dict of what was taken out.
    effect 'drop': the coloured effect (glow and the light cores in it) left out, filled from the symbol around it;
    'keep': the effect is part of the symbol, solid, in its tone (its colour dropped): its glow from effect_alpha up
    and the light cores inside it, grown effect_grow px so a thin stroke stays a shape at the marks' size"""
    f = rgba.astype(np.float64) / 255
    a, rgb = f[..., 3], f[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    sat = rgb.max(2) - rgb.min(2)
    glow = (a > 0.05) & (sat >= glow_sat)
    tone = (lum >= dark) if keep_light else (lum < dark)
    sym = (a > 0.5) & (sat < glow_sat) & tone
    # the effect: its coloured glow and the light cores inside it; unknown, filled from around
    unknown = _grow(glow, glow_grow) & ~sym | glow
    kept = 0
    if effect == 'keep':
        light = (a > 0.5) & (lum >= 0.6) & _grow(glow, 2)          # the white cores the glow surrounds
        fx = ((a >= effect_alpha) & glow) | light
        fx = _grow(fx, effect_grow) if effect_grow else fx
        kept = int((fx & ~sym).sum())
        sym = sym | fx
        unknown = np.zeros_like(sym)
    else:
        sym = _fill_across(sym, unknown)
    # flecks: holes (not reaching the picture's edge) of fewer than speckle px, none longer than 6 px (the slivers
    # of gap between a letter and a bar are longer: filled, they joined them)
    filled = 0
    for ys, xs in _components(~sym):
        if (len(ys) < speckle and np.ptp(ys) < 6 and np.ptp(xs) < 6 and ys.min() > 0 and xs.min() > 0
                and ys.max() < sym.shape[0] - 1 and xs.max() < sym.shape[1] - 1):
            sym[ys, xs] = True
            filled += len(ys)
    ys, xs = np.nonzero(sym)
    sym = sym[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return sym, {'effect px dropped': int(unknown.sum()), 'effect px kept': kept, 'fleck px filled': filled,
                 'symbol': '%dx%d' % (sym.shape[1], sym.shape[0])}


def preview(marks, path, tint=(0.55, 0.55, 0.55), alpha=0.5):
    """each mark_30 mask as the game draws a symbol (flat grey, semi-transparent; the tint and alpha here are
    approximate: the layout's), on a light and a dark backdrop"""
    side = 256
    rows = []
    for bg in ((235, 235, 235), (40, 40, 48)):
        row = Image.new('RGB', (len(marks) * (side + 8), side + 8), bg)
        for i, m in enumerate(marks):
            v = m.astype(np.float64) / 255 * alpha
            px = np.array(bg, np.float64)[None, None] * (1 - v[..., None]) + np.array(tint) * 255 * v[..., None]
            row.paste(Image.fromarray(px.round().astype(np.uint8)), (i * (side + 8) + 4, 4))
        rows.append(row)
    out = Image.new('RGB', (rows[0].width, 2 * rows[0].height))
    out.paste(rows[0], (0, 0))
    out.paste(rows[1], (0, rows[0].height))
    out.save(path)


def find_template(mark_dir, s):
    d = os.path.join(mark_dir, 'mark_' + s)
    for n in sorted(os.listdir(d)):
        if n.endswith('.nut'):
            p = os.path.join(d, n)
            _d, texs = nut.load(p)
            t = texs[0]
            want = 0x33 if s == '60' else 0x34
            if (t.fmt & 0x3F) == want and t.w == t.h:
                return p
    raise SystemExit('no %s mark_%s template in %s' % ('BC3' if s == '60' else 'BC4', s, d))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('logo')
    ap.add_argument('--name', required=True)
    ap.add_argument('--templates', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--tex-id', default='0x2803A010')
    ap.add_argument('--preview')
    ap.add_argument('--keep-light', action='store_true')
    ap.add_argument('--dark', type=float, default=0.35)
    ap.add_argument('--glow-sat', type=float, default=0.15)
    ap.add_argument('--glow-grow', type=int, default=3)
    ap.add_argument('--speckle', type=int, default=40)
    ap.add_argument('--effect', choices=('drop', 'keep'), default='drop',
                    help='the coloured effect (glow, lightning): left out, or part of the symbol in its flat tone')
    ap.add_argument('--effect-alpha', type=float, default=0.3)
    ap.add_argument('--effect-grow', type=int, default=1)
    a = ap.parse_args()
    rgba = np.asarray(Image.open(a.logo).convert('RGBA'))
    sym, info = silhouette(rgba, a.dark, a.glow_sat, a.glow_grow, a.speckle, a.keep_light, a.effect, a.effect_alpha,
                           a.effect_grow)
    wide = sym.shape[1] / sym.shape[0] >= WIDE
    sets = WIDE_SETS if wide else SETS
    os.makedirs(a.out, exist_ok=True)
    sp = os.path.join(a.out, '%s_symbol.png' % a.name)
    s8 = (sym * 255).astype(np.uint8)
    Image.fromarray(np.dstack([s8, s8, s8, s8])).save(sp)
    log = ['%s: %s; %s fit' % (a.logo, ', '.join('%s %s' % kv for kv in info.items()), 'wide' if wide else 'square')]
    tex = int(a.tex_id, 0)
    m30 = None
    for s, (size, outline) in sets.items():
        src = find_template(a.templates, s)
        d, texs = nut.load(src)
        t = texs[0]
        img = mark_image(sym, t.w, size, outline)
        if s == '30':
            m30 = img[..., 0]
        data = bytearray(nut.replace(d, t, img))
        for off, _old in texture_ids(data):
            struct.pack_into('>I', data, off, tex)
        dst = os.path.join(a.out, 'ui', 'replace', 'append', 'mark', 'mark_' + s, 'mark_%s_%s.nut' % (s, a.name))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(bytes(data))
        Image.fromarray(nut.decode(bytes(data), nut.load(dst)[1][0])).save(dst[:-4] + '.png')
        log.append('%s (%dx%d, format 0x%X, texture 0x%08X, from %s; longer side %.2f of the canvas)' % (
            os.path.relpath(dst, a.out), t.w, t.h, t.fmt, tex, os.path.basename(src), size))
        tex += 1
    if a.preview and m30 is not None:
        preview([m30], a.preview)
        log.append('preview %s' % a.preview)
    print('\n'.join(log))


if __name__ == '__main__':
    main()
