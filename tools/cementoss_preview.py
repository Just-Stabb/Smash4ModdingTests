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
  python3 tools/cementoss_preview.py stairs FIGHTER_DIR OUT.png [OLD_FIGHTER_DIR]
      v3.1.1: the up special's stairs (cemslab, every step shown) from the game's camera, a 3/4 view from above and a
      close 3/4 view of the lower steps; OLD_FIGHTER_DIR (v3.1's) as a second row for comparison
  python3 tools/cementoss_preview.py walls FIGHTER_DIR OUT.png
      v3.1.1: beta's wall (cemwall sections) as v3.1 drew them and as v3.1.1 does: a straight wall, one turning into the
      screen, a ring round a point, and one over a slope and a step in the floor, from a 3/4 camera
  python3 tools/cementoss_preview.py platforms DUMP.json OUT.png
      v3.3.5: a pillar, a slab and a wall section carried by Battlefield's left platform (moving 0.5 right / 0.2 up a
      frame), at frames 1, 71 and 149, side on (the stage's lines grey, the moving platform blue, the block's
      collision box as its MSC wrote it): DUMP from `CEM_DUMP=DUMP.json CEM_ONLY=v335 tools/cementoss_msc_test.py ...`
  python3 tools/cementoss_preview.py slopes FIGHTER_DIR OUT.png [DxYorster_00.lvd]
      v3.3.6: sloped cement: a pillar on Yoshi's Island (Melee)'s pipe as v3.3.5 drew it (upright) and as v3.3.6 does
      (along the normal), pillars on 20 / 40-degree slopes, wall sections square to a slope, a slab along one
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


def platforms(dump, out):
    """v3.3.5: the MSC test's boxes over Battlefield's moving left platform (a 2D side view)"""
    import json
    from PIL import Image, ImageDraw
    d = json.load(open(dump))
    arts = [a for a in ('cempillar', 'cemslab', 'cemwall') if a in d]
    picks = (1, 71, 149)
    W, H, sc, vx, vy = 360, 260, 2.0, -90.0, 110.0          # each panel: x -90 .. 90, y -20 .. 110
    img = Image.new('RGB', (W * len(picks), H * len(arts) + 18), (250, 250, 247))
    dr = ImageDraw.Draw(img)
    for r, art in enumerate(arts):
        lines = d[art]['lines']
        frames = {f: (box, plat) for f, box, plat in d[art]['frames']}
        for c, f in enumerate(picks):
            if f not in frames:
                continue
            box, plat = frames[f]
            pan = Image.new('RGB', (W - 4, H - 4), (250, 250, 247))
            pd = ImageDraw.Draw(pan)
            P = lambda x, y: ((x - vx) * sc, (vy - y) * sc)  # noqa: E731
            for x0, y0, x1, y1, pas in lines:
                pd.line([P(x0, y0), P(x1, y1)], fill=(170, 170, 170), width=1 if pas else 2)
            for ln in plat:
                if ln:
                    pd.line([P(ln[0], ln[1]), P(ln[2], ln[3])], fill=(40, 110, 220), width=3)
            if box[2] > box[0]:
                pd.rectangle([P(box[0], box[3]), P(box[2], box[1])], outline=(90, 80, 70), fill=(196, 188, 172))
            pd.text((6, 4), '%s, frame %d' % (art[3:], f), fill=(20, 20, 20))
            img.paste(pan, (W * c + 2, H * r + 2))
    dr.text((6, H * len(arts) + 3), 'v3.3.5: blocks carried by Battlefield\'s left platform (blue, 0.5 right / 0.2 up '
            'a frame); grey: the stage', fill=(60, 60, 60))
    img.save(out)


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


def view_rot(yaw, pitch):
    """the scene turned yaw about Y (draw()'s own turn), then pitched toward the camera (a camera above, looking down)"""
    t, q = math.radians(yaw), math.radians(pitch)
    ry = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
    rx = np.array([[1, 0, 0], [0, math.cos(q), -math.sin(q)], [0, math.sin(q), math.cos(q)]])
    return rx @ ry


def stairs(fdir, out, old=None):
    """v3.1.1 (the user: "the stairs look really 2 dimensional"): the stairs as cemslab's motion 1 shows them (the slab
    hidden, every step), facing right (model +Z to screen right), from the game's camera (8 degrees above), a 3/4 view
    (35 degrees round toward its near end, 25 above) and a close 3/4 view of the lower steps; OLD's stairs (v3.1) in a second row"""
    from PIL import Image
    size = 300
    tiles = []
    for d, tag in ((fdir, 'v3.1.1'), (old, 'v3.1')):
        if not d:
            continue
        items, bones, bind = P.load(os.path.join(d, 'model', 'cemslab', 'c00'))
        names = [b[0] for b in bones]
        posed0 = P.pose(items, bones, bind, grown(names, 99, 0.0, 0.0), 0)
        posed0 = [it for it in posed0 if np.abs(it['pos']).max() > 1e-3]
        row = []
        for what, yaw, pitch, view in (('game camera', 90.0, 8.0, (50.0, 40.0, 120.0)),
                                       ('3/4 above', 125.0, 25.0, (45.0, 40.0, 150.0)),
                                       ('3/4 close, lower steps', 125.0, 20.0, (12.0, 8.0, 60.0))):
            posed = rot(posed0, view_rot(yaw, pitch))
            row.append(P.label(P.draw(posed, size, view, 0.0), '%s: %s' % (tag, what)))
        tiles.append(row)
    im = Image.new('RGB', (len(tiles[0]) * size, len(tiles) * size))
    for j, r in enumerate(tiles):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(out)


# v3.1.1: beta's layouts (cementoss.c cem_b_section: cells 24.06 apart, the first run unshifted, every later run drawn
# cem_b_corner() 4.5 back toward its corner; tools/cementoss_msc_test.py checks the same from the built MSC)
WALL_W = 295 * 0.13048 * 0.625
WALL_H = 533 * 0.75 * 0.13048 * 0.625
WALL_HALF = 330 * 0.13048 * 0.625 / 2
WALL_CASES = (('straight', [(1, 0, 0), (1, 1, 0), (1, 2, 0), (1, 3, 0)]),
              ('turning into the screen', [(1, 0, 0), (3, 0, -1), (1, 1, -1), (1, 2, -1)]),
              ('a ring (in, along, out)', [(1, 0, 0), (3, 0, -1), (1, 1, -1), (4, 1, 0)]),
              ('over a slope and a step', [(1, 0, 0), (1, 1, 0), (1, 2, 0), (1, 3, 0)]))


def wall_ground(x, case):
    if case != 'over a slope and a step':
        return 0.0
    if x < 50.0:
        return 0.2 * max(x, 0.0)        # rising 0.2 a unit
    return 5.0                          # then a step 5 down (the slope's top is 10)


def wall_layout(cells, case, new):
    """[(variant, x, ground y, z, sink)] in the world (x along the stage, z out of the screen)"""
    out, turned = [], False
    for d, ix, iz in cells:
        if d in (3, 4):
            turned = True
        sh = 4.5 if (new and turned) else 0.0
        dx = {1: 1.0, 2: -1.0}.get(d, 0.0)
        dz = {3: -1.0, 4: 1.0}.get(d, 0.0)
        x, z = 12.0 + ix * WALL_W - dx * sh, iz * WALL_W - dz * sh
        y = wall_ground(x, case)
        v = 1 if (new and d in (3, 4)) else 0
        sink = 0.0
        if new:
            half = 184.5 * 0.13048 * 0.625 / 2 if v else WALL_HALF
            sink = 1.0 + y - min(y, wall_ground(x - half, case), wall_ground(x + half, case))
        out.append((v, x, y, z, sink))
    return out


def ground_item(case, img, near=-35.0):
    """the floor as a strip from near to 35 deep (for the 3/4 view), in the scene's frame (x = -world Z, z = world X)"""
    xs = np.linspace(-10.0, 110.0, 121)
    pos, tri = [], []
    for k, x in enumerate(xs):
        y = wall_ground(x, case)
        pos += [(near, y, x), (35.0, y, x)]
        if k:
            a = 2 * (k - 1)
            tri += [(a, a + 2, a + 1), (a + 1, a + 2, a + 3)]
    pos = np.array(pos)
    return dict(name='ground', pos=pos, nrm=np.tile([0.0, 1.0, 0.0], (len(pos), 1)), tri=np.array(tri),
                uv=np.zeros((len(pos), 2)), img=img, wrap=(1, 1), cull=0)


def walls(fdir, out):
    """v3.1.1 (the user: "Beta's wall into the Z axis and sometimes X look like they do not connect"): each case as v3.1
    drew it (every section along the stage, on the grid, standing on the ground under its centre) and as v3.1.1 does
    (sections in a Z run turned along it, every run after a corner 4.5 back toward it, the model reaching 1 below the
    lower ground under its ends), from a 3/4 camera above"""
    from PIL import Image
    items, bones, bind = P.load(os.path.join(fdir, 'model', 'cemwall', 'c00'))
    names = [b[0] for b in bones]
    gimg = np.full((2, 2, 4), (70, 95, 70, 255), np.uint8)
    size = 260
    rows = []
    for new in (False, True):
        row = []
        for case, cells in WALL_CASES:
            scene = [ground_item(case, gimg)]
            for v, x, y, z, sink in wall_layout(cells, case, new):
                posed = P.pose(items, bones, bind, grown(names, v, WALL_H + sink, 0.0, axis=1), 0)
                posed = [it for it in posed if np.abs(it['pos']).max() > 1e-3]
                scene += [dict(it, pos=it['pos'] + [-z, y - sink, x]) for it in posed]
            posed = rot(scene, view_rot(125.0, 25.0))
            row.append(P.label(P.draw(posed, size, (8.0, 20.0, 120.0), 0.0), '%s: %s' % ('v3.1.1' if new else 'v3.1',
                                                                                         case)))
            if case == 'over a slope and a step':       # and from the game's camera, closer: the ends on the ground
                posed = rot([ground_item(case, gimg, near=8.0)] + scene[1:], view_rot(90.0, 5.0))
                row.append(P.label(P.draw(posed, size, (45.0, 18.0, 110.0), 0.0), '%s: slope + step, game camera'
                                   % ('v3.1.1' if new else 'v3.1')))
        rows.append(row)
    im = Image.new('RGB', (len(rows[0]) * size, len(rows) * size))
    for j, r in enumerate(rows):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(out)


def line_ground(lines, img, near=-30.0, far=30.0):
    """v3.3.6: stage lines (x0, y0, x1, y1, nx, ny) as strips from near to far deep, in the scene's frame (x = -world Z,
    z = world X)"""
    pos, nrm, tri = [], [], []
    for x0, y0, x1, y1, nx, ny in lines:
        a = len(pos)
        pos += [(near, y0, x0), (far, y0, x0), (near, y1, x1), (far, y1, x1)]
        nrm += [(0.0, ny, nx)] * 4
        tri += [(a, a + 2, a + 1), (a + 1, a + 2, a + 3), (a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
    pos = np.array(pos)
    return dict(name='ground', pos=pos, nrm=np.array(nrm), tri=np.array(tri), uv=np.zeros((len(pos), 2)), img=img,
                wrap=(1, 1), cull=0)


def tilted(posed, deg, x, y, zs=1.0):
    """v3.3.6: a block posed at its base (the model's origin, facing right: model +Z = world X), stretched zs along
    model Z, turned deg counter-clockwise in the stage plane (PostureModule(4, -deg)) and put at world (x, y)"""
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    out = []
    for it in posed:
        p_ = it['pos'] * [1.0, 1.0, zs]
        n_ = it['nrm'] / [1.0, 1.0, zs]
        n_ = n_ / np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-9)
        q = np.stack([p_[:, 0], p_[:, 2] * s_ + p_[:, 1] * c, p_[:, 2] * c - p_[:, 1] * s_], 1)
        m = np.stack([n_[:, 0], n_[:, 2] * s_ + n_[:, 1] * c, n_[:, 2] * c - n_[:, 1] * s_], 1)
        out.append(dict(it, pos=q + [0.0, y, x], nrm=m))
    return out


def slopes(fdir, out, lvd=None):
    """v3.3.6 (the user: "Pillars, walls, and slabs should all follow the slope of whatever it is made on"; his
    screenshot: Yoshi's Island (Melee), a pillar upright on the diagonal pipe, one corner floating): the blocks' own
    models as the articles place them, from the game's camera: the YI pipe (DxYorster's lvd, its 45-degree line) as
    v3.3.5 drew the pillar (upright, at the ball's contact) and as v3.3.6 does (along the normal, its base flush); a
    pillar on 20 / 40-degree slopes; two wall sections 14.43 apart on a 20-degree slope (square to it, stretched
    1 / cos 20 along it); a slab along a 20-degree slope"""
    from PIL import Image
    sys.path.insert(0, HERE)
    gimg = np.full((2, 2, 4), (96, 150, 80, 255), np.uint8)
    size = 300
    pil = P.load(os.path.join(fdir, 'model', 'cempillar', 'c00'))
    wal = P.load(os.path.join(fdir, 'model', 'cemwall', 'c00'))
    sla = P.load(os.path.join(fdir, 'model', 'cemslab', 'c00'))

    def block(m, k, tip, base, axis):
        items, bones, bind = m
        names = [b[0] for b in bones]
        posed = P.pose(items, bones, bind, grown(names, k, tip, base, axis=axis), 0)
        return [it for it in posed if np.abs(it['pos']).max() > 1e-3]

    pillar = block(pil, 0, FULL['cempillar'], 0.0, 1)
    wall = block(wal, 0, 32.6, 0.0, 1)
    slab = [it for it in block(sla, 0, 65.3 / 2, 65.3 / 2, 2) if it['pos'][:, 1].max() < 1.0]   # (not the stairs' steps)
    cam = view_rot(90.0, 5.0)
    tiles = []

    def shot(scene, view, text):
        tiles.append(P.label(P.draw(rot(scene, cam), size, view, 0.0), text))

    if lvd:
        sys.path.insert(0, HERE)
        from cementoss_wallrun_test import World
        w = World()
        w.add_lvd(lvd)
        ls = [ln[:6] for ln in w.lines if -140.0 < min(ln[0], ln[2]) and max(ln[0], ln[2]) < 40.0 and ln[5] > 0.3]
        k = [ln for ln in w.lines if 0.3 < ln[5] < 0.98 and abs(ln[0] - ln[2]) > 30.0 and ln[4] > 0][0]
        mx, my = (k[0] + k[2]) / 2, (k[1] + k[3]) / 2
        deg = -math.degrees(math.atan2(k[4], k[5]))
        g = line_ground(ls, gimg)
        shot([g] + tilted(pillar, 0.0, mx, my), (mx, my + 20.0, 110.0), 'v3.3.5: YI pipe, upright (a corner off it)')
        shot([g] + tilted(pillar, deg, mx, my), (mx, my + 20.0, 110.0), 'v3.3.6: YI pipe, along its normal (%.0f)' % deg)
    for a in (20.0, 40.0):
        t = math.tan(math.radians(a))
        g = line_ground([(-80.0, -80.0 * t, 80.0, 80.0 * t, -math.sin(math.radians(a)), math.cos(math.radians(a)))], gimg)
        shot([g] + tilted(pillar, a, 0.0, 0.0), (0.0, 18.0, 100.0), 'v3.3.6: pillar on a %.0f-degree slope' % a)
    a = 20.0
    t = math.tan(math.radians(a))
    g = line_ground([(-80.0, -80.0 * t, 80.0, 80.0 * t, -math.sin(math.radians(a)), math.cos(math.radians(a)))], gimg)
    zs = 1.0 / math.cos(math.radians(a))
    scene = [g]
    for x in (-14.434, 0.0, 14.434):
        scene += tilted(wall, a, x, x * t, zs)
    shot(scene, (0.0, 14.0, 90.0), 'v3.3.6: wall sections square to 20 deg')
    th = 6.5
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    shot([g] + tilted(slab, a, -s_ * th, c * th), (0.0, 5.0, 100.0), 'v3.3.6: slab along 20 deg')
    im = Image.new('RGB', (3 * size, ((len(tiles) + 2) // 3) * size))
    for i, tl in enumerate(tiles):
        im.paste(Image.fromarray(tl), ((i % 3) * size, (i // 3) * size))
    im.save(out)


if __name__ == '__main__':
    {'blocks': blocks, 'aims': aims, 'faces': faces, 'jumps': jumps, 'wallrun': wallrun, 'stairs': stairs, 'walls': walls,
     'platforms': platforms, 'slopes': slopes}[sys.argv[1]](*sys.argv[2:])
