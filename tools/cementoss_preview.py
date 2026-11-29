#!/usr/bin/env python3
"""Cementoss v2 previews (contact sheets, tools/nud_preview.py's renderer):

  python3 tools/cementoss_preview.py blocks FIGHTER_DIR OUT.png
      the pillar / wall / slab at 25 / 50 / 100 % of their length, variants L1 / L2 / L3 (levels 1 / 4 / 9), each as the
      game places it (the pillar rising, the wall and slab along the stage), seen from the game's camera; and the ball
  python3 tools/cementoss_preview.py aims FIGHTER_DIR OUT.png
      the aimed strips (alpha's hold and shot, gamma's hold and fling, ground) at 5 of the 13 aims (down .. up), from
      the game's camera, the fighter facing right
FIGHTER_DIR: a built fighter/cementoss (tools/cementoss_build.py motions / articles).
"""
import math
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nud_preview as P  # noqa: E402
import omo  # noqa: E402

FULL = {'cempillar': 42.0, 'cemwall': 60.0, 'cemslab': 32.0}


def grown(names, k, tip, base, frames=1):
    import ultimate_fighter as UF
    o = omo.Omo(b'OMO ' + b'\x00\x01\x00\x03\x00\x00\x00\x00\x00\x00' + struct.pack('>HHH', 0, frames, 0) +
                struct.pack('>III', 0x20, 0x20, 0x20))
    for n in names:
        h = zlib.crc32(n.encode()) & 0xFFFFFFFF
        v = int(n[-2]) if n[-2].isdigit() else None
        s = 1.0 if v is None or v == k else 0.0
        t = [0.0, 0.0, 0.0]
        if v == k and n.startswith('Tip'):
            t = [0.0, 0.0, tip]
        if v == k and n.startswith('Base'):
            t = [0.0, 0.0, -base]
        UF._node(o, h, np.tile(t, (frames, 1)), np.tile([0, 0, 0, 1.0], (frames, 1)), np.full((frames, 3), s))
    return o


def rot(posed, R):
    return [dict(it, pos=it['pos'] @ R.T, nrm=it['nrm'] @ R.T) for it in posed]


def blocks(fdir, out):
    from PIL import Image
    tiles = []
    size = 170
    UP = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)       # +Z -> up (the pillar's pitch 90)
    RIGHT = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)    # +Z -> +X (facing right)
    for art in ('cempillar', 'cemwall', 'cemslab'):
        items, bones, bind = P.load(os.path.join(fdir, 'model', art, 'c00'))
        names = [b[0] for b in bones]
        row = []
        for k in range(3):
            for frac in (0.25, 0.5, 1.0):
                L = FULL[art] * frac * (1 + 0.15 * k)
                if art == 'cemslab':
                    o = grown(names, k, L / 2, L / 2)
                else:
                    o = grown(names, k, 0.0, L)
                posed = P.pose(items, bones, bind, o, 0)
                if art == 'cempillar':
                    posed = rot(posed, UP)
                    posed = [dict(it, pos=it['pos'] + [0.0, L, 0.0]) for it in posed]   # its origin: the top
                    view = (0.0, 28.0, 64.0)
                else:
                    posed = rot(posed, RIGHT)
                    view = (-L / 2 if art == 'cemwall' else 0.0, 10.0 if art == 'cemwall' else 0.0, 80.0)
                img = P.draw(posed, size, view, 25.0, floor=(0.0 if art != 'cemslab' else -3.0, -40.0, 40.0))
                row.append(P.label(img, '%s L%d %d%%' % (art[3:], k + 1, round(frac * 100))))
        tiles.append(row)
    items, bones, bind = P.load(os.path.join(fdir, 'model', 'cemball', 'c00'))
    row = []
    for yw in (90.0, 45.0, 0.0):
        row.append(P.label(P.draw(P.pose(items, bones, bind, None, 0), size, (0.0, 0.0, 12.0), yw), 'ball yaw %d' % yw))
    tiles.append(row + [np.zeros((size, size, 3), np.uint8)] * (len(tiles[0]) - len(row)))
    im = Image.new('RGB', (len(tiles[0]) * size, len(tiles) * size))
    for j, r in enumerate(tiles):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(out)


def aims(fdir, out, model=None):
    from PIL import Image
    mdir = model or os.path.join(fdir, 'model', 'body', 'c00')
    items, bones, bind = P.load(mdir)
    pk = dict(omo.pac_read(os.path.join(fdir, 'motion', 'body', 'main.pac')))
    rows = [('alpha hold', 'FitMarioBodyMainD00SpecialN.omo', 24, 10), ('alpha shot', 'FitMarioBodyMainD00SpecialNShot.omo', 43, 6),
            ('gamma hold', 'FitMarioBodyMainD03SpecialLwHold.omo', 18, 8), ('gamma fling', 'FitMarioBodyMainD03SpecialLwLight.omo', 53, 7)]
    size = 150
    tiles = []
    for label, name, vlen, at in rows:
        o = omo.Omo(pk[name])
        row = []
        for k in (0, 3, 6, 9, 12):
            fr = k * vlen + at
            img = P.draw(P.pose(items, bones, bind, o, fr), size, (6.0, 13.0, 36.0), 90.0, floor=(0.0, -18.0, 18.0))
            row.append(P.label(img, '%s %+d deg' % (label, -90 + 15 * k)))
        tiles.append(row)
    im = Image.new('RGB', (5 * size, len(tiles) * size))
    for j, r in enumerate(tiles):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(out)


if __name__ == '__main__':
    {'blocks': blocks, 'aims': aims}[sys.argv[1]](*sys.argv[2:])
