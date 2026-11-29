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

FULL = {'cempillar': 32.5, 'cemwall': 32.5, 'cemslab': 65.3}       # v2.4: pillar / wall at half MHUR's (bug 28)


def grown(names, k, tip, base, frames=1, axis=2):
    import ultimate_fighter as UF
    o = omo.Omo(b'OMO ' + b'\x00\x01\x00\x03\x00\x00\x00\x00\x00\x00' + struct.pack('>HHH', 0, frames, 0) +
                struct.pack('>III', 0x20, 0x20, 0x20))
    for n in names:
        h = zlib.crc32(n.encode()) & 0xFFFFFFFF
        v = int(n[-2]) if n[-2].isdigit() else None
        s = 1.0 if v is None or v == k else 0.0
        t = [0.0, 0.0, 0.0]
        if v == k and n.startswith('Tip'):
            t[axis] = tip
        if v == k and n.startswith('Base'):
            t[axis] = -base
        UF._node(o, h, np.tile(t, (frames, 1)), np.tile([0, 0, 0, 1.0], (frames, 1)), np.full((frames, 3), s))
    return o


def rot(posed, R):
    return [dict(it, pos=it['pos'] @ R.T, nrm=it['nrm'] @ R.T) for it in posed]


def blocks(fdir, out, body=None):
    """v2.2: the blocks at MHUR's size from the game's camera (the fighter facing right: model +Z to screen right),
    each at 25 / 50 / 100 % of its growth and L1 / L2 / L3; the last row: each block grown next to Cementoss"""
    from PIL import Image
    tiles = []
    size = 170
    for art in ('cempillar', 'cemwall', 'cemslab'):
        items, bones, bind = P.load(os.path.join(fdir, 'model', art, 'c00'))
        names = [b[0] for b in bones]
        row = []
        for k in range(3):
            for frac in (0.25, 0.5, 1.0):
                L = FULL[art] * frac
                if art == 'cemslab':
                    o = grown(names, k, L / 2, L / 2)
                    view = (0.0, -3.0, 140.0)
                else:
                    o = grown(names, k, L, 0.0, axis=1)
                    view = (0.0, 40.0, 140.0)
                posed = P.pose(items, bones, bind, o, 0)
                img = P.draw(posed, size, view, 90.0, floor=(0.0, -60.0, 60.0))
                row.append(P.label(img, '%s L%d %d%%' % (art[3:], k + 1, round(frac * 100))))
        tiles.append(row)
    items, bones, bind = P.load(os.path.join(fdir, 'model', 'cemball', 'c00'))
    row = []
    for yw in (90.0, 45.0, 0.0):
        row.append(P.label(P.draw(P.pose(items, bones, bind, None, 0), size, (0.0, 0.0, 30.0), yw), 'ball yaw %d' % yw))
    if body:
        bi, bb, bbind = P.load(body)
        man = [dict(it, pos=it['pos'] + [0.0, 0.0, -30.0]) for it in P.pose(bi, bb, bbind, None, 0)]
        for art in ('cempillar', 'cemwall', 'cemslab'):
            items, bones, bind = P.load(os.path.join(fdir, 'model', art, 'c00'))
            names = [b[0] for b in bones]
            L = FULL[art]
            o = grown(names, 0, L / 2, L / 2) if art == 'cemslab' else grown(names, 0, L, 0.0, axis=1)
            posed = P.pose(items, bones, bind, o, 0)
            if art == 'cemslab':
                posed = [dict(it, pos=it['pos'] + [0.0, 30.0, 10.0]) for it in posed]
            else:
                posed = [dict(it, pos=it['pos'] + [0.0, 0.0, 10.0]) for it in posed]
            row.append(P.label(P.draw(man + posed, size, (0.0, 35.0, 150.0), 90.0, floor=(0.0, -70.0, 70.0)),
                               '%s L1 + him (23.5)' % art[3:]))
    tiles.append(row + [np.zeros((size, size, 3), np.uint8)] * (len(tiles[0]) - len(row)))
    # v2.4 (bug 27): the pillar out of each surface, as its MSC draws it (cp_model: no turns): a floor (up), a wall
    # facing right (the lying variant along +Z), a wall facing left (mirrored by the facing), a ceiling (down)
    items, bones, bind = P.load(os.path.join(fdir, 'model', 'cempillar', 'c00'))
    names = [b[0] for b in bones]
    if 'Tip3N' in names:
        L = FULL['cempillar'] * 0.5
        row = []
        for what, k, tip, axis, mirror in (('floor', 0, L, 1, False), ('wall, right', 3, L, 2, False),
                                           ('wall, left', 3, L, 2, True), ('ceiling', 0, -L, 1, False)):
            posed = P.pose(items, bones, bind, grown(names, k, tip, 0.0, axis=axis), 0)
            if mirror:
                posed = [dict(it, pos=it['pos'] * [1.0, 1.0, -1.0], nrm=it['nrm'] * [1.0, 1.0, -1.0]) for it in posed]
            view = (0.0, -12.0 if what == 'ceiling' else (0.0 if 'wall' in what else 15.0), 90.0)
            row.append(P.label(P.draw(posed, size, view, 90.0), 'pillar out of a %s' % what))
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
    # v2.2: the strips interleaved (frame t x 13 + aim; tools/ue4_fighter.py "interleave"): (label, file, the frame t)
    rows = [('alpha hold', 'FitMarioBodyMainD00SpecialN.omo', 0), ('alpha shot', 'FitMarioBodyMainD00SpecialNShot.omo', 2),
            ('gamma hold', 'FitMarioBodyMainD03SpecialLwHold.omo', 8), ('gamma fling', 'FitMarioBodyMainD03SpecialLwLight.omo', 3)]
    size = 150
    tiles = []
    for label, name, at in rows:
        o = omo.Omo(pk[name])
        row = []
        for k in (0, 3, 6, 9, 12):
            fr = at * 13 + k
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
