#!/usr/bin/env python3
"""Cementoss v2 previews (contact sheets, tools/nud_preview.py's renderer):

  python3 tools/cementoss_preview.py blocks FIGHTER_DIR OUT.png
      the pillar / wall / slab at 25 / 50 / 100 % of their length, variants L1 / L2 / L3 (levels 1 / 4 / 9), each as the
      game places it (the pillar rising, the wall and slab along the stage), seen from the game's camera; and the ball
  python3 tools/cementoss_preview.py aims FIGHTER_DIR OUT.png
      the aimed strips (alpha's hold and shot, gamma's hold and fling, ground) at 5 of the 13 aims (down .. up), from
      the game's camera, the fighter facing right
  python3 tools/cementoss_preview.py faces FIGHTER_DIR OUT.png [OLD_FIGHTER_DIR]
      v2.4 (bug 31): the pillar out of a floor / ceiling / both walls, the wall and the slab, turned 30 degrees off the
      game's camera (front, then from behind) with back faces culled as the material says, so a face drawn inside out
      shows; OLD_FIGHTER_DIR (v2.3's) the same way for comparison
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

FULL = {'cempillar': 46.97, 'cemwall': 20.88, 'cemslab': 65.3}    # v2.5 (L1): pillar MHUR's 576 cm at 62.5 %, wall the
# user's 60 % of v2.4's (bug 34), slab the user's; the levels' lengths
TIER_LEN = {'cempillar': (1.0, 1.6, 2.0), 'cemwall': (1.0, 1.0 / 0.75, 1.4 / 0.75), 'cemslab': (1.0, 1.25, 1.5)}
CRACKED = {'cempillar': 8, 'cemwall': 3, 'cemslab': 3}               # the cracked copy of variant k: k + this


def grown(names, k, tip, base, frames=1, axis=2):
    import ultimate_fighter as UF
    o = omo.Omo(b'OMO ' + b'\x00\x01\x00\x03\x00\x00\x00\x00\x00\x00' + struct.pack('>HHH', 0, frames, 0) +
                struct.pack('>III', 0x20, 0x20, 0x20))
    for n in names:
        h = zlib.crc32(n.encode()) & 0xFFFFFFFF
        import re
        mt = re.match(r'^(?:Tip|Base)(\d+)N$', n)
        v = int(mt.group(1)) if mt else None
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
                L = FULL[art] * TIER_LEN[art][k] * frac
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
        # v2.5 (bug 37): each level's cracked copy (shown from MHUR's crack health), full size, next to the intact one
        row = []
        for k in range(3):
            L = FULL[art] * TIER_LEN[art][k]
            for v, tag in ((k, 'intact'), (k + CRACKED[art], 'cracked')):
                if art == 'cemslab':
                    o = grown(names, v, L / 2, L / 2)
                    view = (0.0, -3.0, 140.0)
                else:
                    o = grown(names, v, L, 0.0, axis=1)
                    view = (0.0, 40.0, 140.0) if art == 'cempillar' else (0.0, 20.0, 70.0)
                img = P.draw(P.pose(items, bones, bind, o, 0), size, view, 90.0, floor=(0.0, -60.0, 60.0))
                row.append(P.label(img, '%s L%d %s' % (art[3:], k + 1, tag)))
        tiles.append(row + [np.zeros((size, size, 3), np.uint8)] * (9 - len(row)))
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
    # v2.4 (bugs 27 / 31): the pillar out of each surface as its MSC draws it (cp_var / cp_model: its own variant each
    # way, never a Tip moved the other way, which mirrors the mesh and draws it inside out), made facing right or left
    # (a left-made article turned 180 about Y), then the wall and the slab; the first row from the game's camera, the
    # second from behind; back faces culled as the material says (1029)
    items, bones, bind = P.load(os.path.join(fdir, 'model', 'cempillar', 'c00'))
    names = [b[0] for b in bones]
    if 'Tip7N' in names:
        L = FULL['cempillar'] * 0.6
        cases = [('floor', 0, L, 1, 1), ('ceiling', 4, -L, 1, 1), ('wall R, made R', 3, L, 2, 1),
                 ('wall L, made R', 7, -L, 2, 1), ('wall R, made L', 7, -L, 2, -1), ('wall L, made L', 3, L, 2, -1)]
        turn = np.diag([-1.0, 1.0, -1.0])
        for back in (False, True):
            row = []
            for what, k, tip, axis, lr in cases:
                posed = P.pose(items, bones, bind, grown(names, k, tip, 0.0, axis=axis), 0)
                if lr < 0:
                    posed = rot(posed, turn)
                cy = -10.0 if what == 'ceiling' else (0.0 if 'wall' in what else 12.0)
                row.append(P.label(P.draw(posed, size, (0.0, cy, 70.0), 270.0 if back else 90.0),
                                   'pillar %s%s' % (what, ', back' if back else '')))
            for art in ('cemwall', 'cemslab'):
                it2, bo2, bi2 = P.load(os.path.join(fdir, 'model', art, 'c00'))
                n2 = [b_[0] for b_ in bo2]
                Lf = FULL[art]
                o = grown(n2, 0, Lf / 2, Lf / 2) if art == 'cemslab' else grown(n2, 0, Lf, 0.0, axis=1)
                view = (0.0, -3.0, 80.0) if art == 'cemslab' else (0.0, 17.0, 50.0)
                row.append(P.label(P.draw(P.pose(it2, bo2, bi2, o, 0), size, view, 270.0 if back else 90.0),
                                   '%s%s' % (art[3:], ', back' if back else '')))
            tiles.append(row + [np.zeros((size, size, 3), np.uint8)] * (len(tiles[0]) - len(row)))
    im = Image.new('RGB', (len(tiles[0]) * size, len(tiles) * size))
    for j, r in enumerate(tiles):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(out)


def faces(fdir, out, old=None):
    from PIL import Image
    size = 170
    tiles = []
    for d in [fdir] + ([old] if old else []):
        items, bones, bind = P.load(os.path.join(d, 'model', 'cempillar', 'c00'))
        names = [b[0] for b in bones]
        new = 'Tip7N' in names
        L = FULL['cempillar'] * 0.6
        if new:
            cases = [('floor', 0, L, 1), ('ceiling', 4, -L, 1), ('wall R', 3, L, 2), ('wall L', 7, -L, 2)]
        else:       # v2.3: one variant moved either way
            cases = [('floor', 0, L, 1), ('ceiling', 0, -L, 1), ('wall R', 3, L, 2), ('wall L', 3, -L, 2)]
        tag = 'v2.4' if new else 'v2.3'
        for yaw in (60.0, 240.0):
            row = []
            for what, k, tip, axis in cases:
                posed = P.pose(items, bones, bind, grown(names, k, tip, 0.0, axis=axis), 0)
                cy = -10.0 if what == 'ceiling' else (0.0 if 'wall' in what else 12.0)
                row.append(P.label(P.draw(posed, size, (0.0, cy, 70.0), yaw), '%s pillar %s%s' % (
                    tag, what, ', back' if yaw > 180 else '')))
            for art in ('cemwall', 'cemslab'):
                it2, bo2, bi2 = P.load(os.path.join(d, 'model', art, 'c00'))
                n2 = [b_[0] for b_ in bo2]
                Lf = FULL[art]
                o = grown(n2, 0, Lf / 2, Lf / 2) if art == 'cemslab' else grown(n2, 0, Lf, 0.0, axis=1)
                view = (0.0, -3.0, 80.0) if art == 'cemslab' else (0.0, 17.0, 50.0)
                posed = P.pose(it2, bo2, bi2, o, 0)
                if art == 'cemslab':        # seen a little from above (a slab's top)
                    c, s_ = math.cos(math.radians(25)), math.sin(math.radians(25))
                    posed = rot(posed, np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]]))
                row.append(P.label(P.draw(posed, size, view, yaw), '%s %s%s' % (tag, art[3:],
                                                                                 ', back' if yaw > 180 else '')))
            tiles.append(row)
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


def jumps(fdir, out, model, before=None):
    """v2.5 (the user: the jump snapped into the fall): each jump's last 5 frames then the fall's first 2, from the game's
    camera; with BEFORE (an older main.pac) its row first"""
    from PIL import Image
    items, bones, bind = P.load(model)
    size = 140
    tiles = []
    packs = ([('before', before)] if before else []) + [('v2.5', os.path.join(fdir, 'motion', 'body', 'main.pac'))]
    for tag, pac in packs:
        pk = dict(omo.pac_read(pac))
        fall = omo.Omo(pk['FitMarioBodyMainA04Fall.omo'])
        for name in ('A03JumpF', 'A03JumpAerialF'):
            o = omo.Omo(pk['FitMarioBodyMain%s.omo' % name])
            row = []
            for k in range(5, 0, -1):
                fr = o.frames - k
                img = P.draw(P.pose(items, bones, bind, o, fr), size, (0.0, 13.0, 34.0), 90.0)
                row.append(P.label(img, '%s %s %d' % (tag, name[3:], fr)))
            for fr in (0, 1):
                img = P.draw(P.pose(items, bones, bind, fall, fr), size, (0.0, 13.0, 34.0), 90.0)
                row.append(P.label(img, '%s Fall %d' % (tag, fr)))
            tiles.append(row)
    im = Image.new('RGB', (7 * size, len(tiles) * size))
    for j, r in enumerate(tiles):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(out)


def wallrun(fdir, out, model):
    """v2.6: his run turned to the surface as the wall run's MSC turns it (TransN pitched by atan2(N.x x facing, N.y),
    v2.6.1: its translation held at 0; the feet on the surface): a floor, a 70-degree slope, a wall, each made facing right and left, with the surface
    drawn; from the game's camera"""
    from PIL import Image
    items, bones, bind = P.load(model)
    pk = dict(omo.pac_read(os.path.join(fdir, 'motion', 'body', 'main.pac')))
    run = omo.Omo(pk['FitMarioBodyMainA02Run.omo'])
    size = 170
    row = []
    for lr in (1.0, -1.0):
        for what, nx, ny in (('floor', 0.0, 1.0), ('slope 70', -0.9397 * lr, 0.342), ('wall', -1.0 * lr, 0.0)):
            th = math.atan2(nx * lr, ny)
            c, s_ = math.cos(th), math.sin(th)
            pitch = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])      # about the model's X (side) axis
            # v2.6.1: TransN as the game has it in the wall run (cem_wr_pitch): its rotation replaced by the pitch,
            # its translation held at 0 (his run's TransN travel, 15 forward at frame 10, slid him into the wall)
            tn = np.linalg.inv(np.array(omo.world(run, bones, 10)['TransN']))
            posed = [dict(it, pos=(np.c_[it['pos'], np.ones(len(it['pos']))] @ tn.T)[:, :3], nrm=it['nrm'] @ tn[:3, :3].T)
                     for it in P.pose(items, bones, bind, run, 10)]
            posed = rot(posed, pitch)
            if lr < 0:
                posed = rot(posed, np.diag([-1.0, 1.0, -1.0]))
            img = P.draw(posed, size, (0.0, 0.0, 60.0), 90.0)
            # the surface through his feet (the origin), along its tangent
            tx, ty = ny * lr, -nx * lr
            for k in range(-60, 61):
                u = k * 0.5
                px = int(round((u * tx / 60.0 + 0.5) * size))
                py = int(round((0.5 - u * ty / 60.0) * size))
                if 0 <= px < size and 0 <= py < size:
                    img[py, px] = (40, 200, 90)
            row.append(P.label(img, '%s, facing %s (pitch %.0f)' % (what, 'right' if lr > 0 else 'left',
                                                                     math.degrees(th))))
    im = Image.new('RGB', (len(row) * size, size))
    for i, t in enumerate(row):
        im.paste(Image.fromarray(t), (i * size, 0))
    im.save(out)


if __name__ == '__main__':
    {'blocks': blocks, 'aims': aims, 'faces': faces, 'jumps': jumps, 'wallrun': wallrun}[sys.argv[1]](*sys.argv[2:])
