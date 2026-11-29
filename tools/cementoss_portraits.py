#!/usr/bin/env python3
"""Cementoss's Smash 4 portraits (placeholders until the user's art): his MHUR GUI art framed as Mario's Smash 4 portraits,
through tools/ultimate_portraits.py (its framing, hexagon frames, stock icons and name plates), with his PNGs in place of
Ultimate's chara_N pictures.

  python3 -I tools/cementoss_portraits.py GUI S4_CHR TEMPLATES OUT [--contact PNG] [--fits FITS.json]

GUI        his rip's GUI folder (untrusted data: read only; run with -I)
S4_CHR     the Smash 4 UI the game shows (ui/replace/chr: Mario's portraits, every fighter's name plates)
TEMPLATES  tools/add_fighter.py's portraits for him (Mario's art with his texture ids)

The pictures (ultimate_portraits.py's terms):
- his chara_3 (the render), costume cNN: MHUR's costume thumbnail of the outfit that costume wears (GUI/Costume/LL,
  T_ui_Thumb_4_<costume id>_LL: a full-body render in that outfit's default colours; COSTUME_ART), so each costume's
  portraits show its outfit;
- his chara_0 (the face frame): a square around his head in that picture, found by matching his head (cut from
  FaceIcon/T_ui_Ch101_CharaImage) into it; the frame's side is HEAD_FRAME x the head block's height, so his head fills
  Mario's face frame as Mario's face does;
- Mario's chara_3 / chara_0: his own Smash 4 chr_90_01 and a square around his face in it (MARIO_FACE), so the cross
  fit (--cross) is exact;
- his stock icon (chara_2, --stock-icon): FaceIcon/T_ui_com_cahraface_Ch101 (MHUR's face icon), the same for every costume.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ultimate_portraits as P  # noqa: E402

# costume -> MHUR costume thumbnail (GUI/Costume/LL/T_ui_Thumb_4_<id>_LL.png), the outfit tools/cementoss_build.py
# COSTUMES gives it: 101000000 Default, 101605100 Or F1, 101607100 Or H1, 101610100 Or K1, 101005100 Eq F1, 101100100 Fm A1
COSTUME_ART = ['101000000', '101605100', '101607100', '101610100', '101005100', '101100100', '101000000', '101605100']
# Mario's face in his chr_90_01 (2048 x 1024): a square (x0, y0, side) from his hat's brim to below the chin
MARIO_FACE = (835, 150, 300)
# his head block in CharaImage (1024 x 1024): x0, y0, x1, y1
HEAD = (405, 318, 620, 610)
HEAD_FRAME = 1.05           # his face frame's side / his head block's height
FRAME = 256                 # chara_0's size (both fighters': their pixels are matched one to one)


def rgba(path):
    return np.asarray(Image.open(path).convert('RGBA'))


def crop_square(f, x0, y0, side, n=FRAME):
    """a side x side square of f (premultiplied float) from (x0, y0), resized to n x n (outside: clear)"""
    a = side / n
    return P.warp(f, a, x0 + 0.5 * a - 0.5, a, y0 + 0.5 * a - 0.5, n, n)


class FakeUI:
    def __init__(self, gui, s4_chr, log):
        self.pics = {}
        m90 = P.to_float(P.load_s4(os.path.join(s4_chr, 'chr_90', 'chr_90_Mario_01.nut')))
        self.pics[(3, 'mario', 0)] = m90
        x0, y0, side = MARIO_FACE
        self.pics[(0, 'mario', 0)] = crop_square(m90, x0, y0, side)
        img = P.to_float(rgba(os.path.join(gui, 'FaceIcon', 'T_ui_Ch101_CharaImage.png')))
        hx0, hy0, hx1, hy1 = HEAD
        head = img[hy0:hy1, hx0:hx1]
        icon = P.to_float(rgba(os.path.join(gui, 'FaceIcon', 'T_ui_com_cahraface_Ch101.png')))
        for c, cid in enumerate(COSTUME_ART):
            art = P.to_float(rgba(os.path.join(gui, 'Costume', 'LL', 'T_ui_Thumb_4_%s_LL.png' % cid)))
            fit = P.register_best(art, head, 0.2, 3.0)
            hh = (hy1 - hy0) * fit.ay
            side = HEAD_FRAME * hh
            cx = fit.bx + fit.ax * (hx1 - hx0) / 2
            cy = fit.by + fit.ay * (hy1 - hy0) / 2
            log.append('cementoss c%02d: %s: head at (%.0f, %.0f), %.0f px high (%s)' % (c, cid, cx, cy, hh, fit))
            self.pics[(3, 'cementoss', c)] = art
            self.pics[(0, 'cementoss', c)] = crop_square(art, cx - side / 2, cy - side / 2, side)
            self.pics[(2, 'cementoss', c)] = icon

    def has(self, n, name, c):
        return (n, name, c) in self.pics

    def chara(self, n, name, c):
        return self.pics.get((n, name, c))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('gui')
    ap.add_argument('s4_chr')
    ap.add_argument('templates')
    ap.add_argument('out')
    ap.add_argument('--contact')
    ap.add_argument('--fits')
    a = ap.parse_args()
    log = []
    ui = FakeUI(a.gui, a.s4_chr, log)
    print('\n'.join(log))
    P.UltUI = lambda _path: ui
    x0, y0, side = MARIO_FACE
    sc = side / FRAME
    argv = ['ultimate_portraits.py', '--ult-ui', '-', '--s4-chr', a.s4_chr, '--templates', a.templates,
            '--ult', 'cementoss', '--ult-base', 'mario', '--ui-name', 'Cementoss', '--s4-base', 'Mario',
            '--out', a.out, '--cross', '%.6f,%.3f,%.3f' % (sc, x0 + 0.5 * sc - 0.5, y0 + 0.5 * sc - 0.5),
            '--stock-icon', '--no-tone']
    if a.contact:
        argv += ['--contact', a.contact]
    if a.fits:
        argv += ['--fits', a.fits]
    sys.argv = argv
    P.main()


if __name__ == '__main__':
    main()
