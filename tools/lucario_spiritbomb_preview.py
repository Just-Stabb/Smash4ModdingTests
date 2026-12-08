#!/usr/bin/env python3
"""Spirit Bomb / Super Spirit Bomb previews from the built MSC (run in tools/lucario_spiritbomb_test.py's world):

  python3 tools/lucario_spiritbomb_preview.py OUT_DIR

OUT_DIR/spiritbomb_sizes.png: the ball in his hand through the stages (the native size: Aura Sphere's formula at aura
1), thrown (x 1.15) and the final hit's growth (x 1.6), hitbox radii in units. OUT_DIR/spiritbomb_tracking.png: each
stage's flight at an opponent 30 units over the line, over Smashville's main platform (139.3 units), where it begins
to curve (units and the fraction of Smashville). OUT_DIR/superspiritbomb_path.png: the bomb's homing (60 degrees a
frame at most) at a target that runs behind Mega Lucario, and its 32.8-unit hitbox.
"""
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lucario_spiritbomb_test as T  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

BG, FG, GRID = (250, 250, 248), (30, 30, 30), (200, 200, 200)
STAGE_COL = [(120, 120, 120), (60, 130, 200), (40, 160, 120), (220, 140, 40), (200, 50, 60)]


def native_scale(ratio, aura=1.0):
    """the auraball's size in his hand (native, status 1): (lerp(1, 4, ratio) x aura x 2.6 + 0.5) / 3.5"""
    return ((1.0 + 3.0 * ratio) * aura * 2.6 + 0.5) / 3.5


def sizes(out):
    im = Image.new('RGB', (900, 330), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 8), 'Spirit Bomb: in his hand -> thrown (x1.15) -> final hit (x1.6); hitbox radius in units (aura 1)',
           fill=FG)
    px = 6.0
    for k, c in enumerate((0, 23, 45, 68, 90)):
        s = native_scale(c / 90.0)
        cx = 90 + k * 170
        for row, (mul, label) in enumerate(((1.0, 'hand'), (1.15, 'thrown'), (1.15 * 1.6, 'final'))):
            r = 2.2 * s * mul
            cy = 80 + row * 85 if row < 2 else 255
            d.ellipse([cx - r * px / 2.5, cy - r * px / 2.5, cx + r * px / 2.5, cy + r * px / 2.5],
                      outline=STAGE_COL[k], width=2)
            d.text((cx + 40, cy - 6), '%s %.1f' % (label, r), fill=FG)
        d.text((cx - 30, 30), 'stage %d (charge %d)' % (k + 1, c), fill=STAGE_COL[k])
    im.save(os.path.join(out, 'spiritbomb_sizes.png'))


def tracking(out, mscsb):
    W, H = 1100, 420
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    sx, x0, y0 = 6.0, 60, 330
    d.text((10, 8), 'Spirit Bomb tracking (vertical only), an opponent 30 units up at 160 units: the X travelled before '
           'it curves', fill=FG)
    d.line([x0, y0, x0 + T.SV * sx, y0], fill=FG, width=3)
    d.text((x0, y0 + 8), "Smashville's main platform: 139.3 units", fill=FG)
    tx, ty = 160.0, 30.0 - 8.0
    d.ellipse([x0 + tx * sx - 5, y0 - (ty + 8) * sx - 5, x0 + tx * sx + 5, y0 - (ty + 8) * sx + 5], fill=(0, 0, 0))
    for k, c in enumerate((0, 23, 45, 68, 90)):
        w = T.World()
        w.slots[0] = T.Slot(0.0, 0.0, 1.0, T.NSPECIAL, T.LUCARIO)
        w.slots[1] = T.Slot(tx, ty, -1.0, 0, 0x10)
        b, p = T.weapon('lucario', mscsb, w, 0, dict(x=0.0, y=0.0))
        p.run(b.main1)
        b.ints[0x10000007] = c
        b.scale = native_scale(c / 90.0)
        p.run(b.main2)
        pts, start = [(b.x, b.y)], None
        for _ in range(200):
            xb = b.x
            b.frame()
            if start is None and p.GF('sb_vy') != 0.0:
                start = xb
            pts.append((b.x, b.y))
            if b.removed or p.G('sb_phase') != 1 or b.x > 175:
                break
        d.line([(x0 + x * sx, y0 - y * sx) for x, y in pts], fill=STAGE_COL[k], width=2)
        lab = 'stage %d: %s' % (k + 1, 'no tracking' if start is None else 'curves from %.1f units (%.2f of Smashville)'
                                % (start, start / T.SV))
        d.text((x0 + 10, 40 + 18 * k), lab, fill=STAGE_COL[k])
        if start is not None:
            d.line([x0 + start * sx, y0 - 6, x0 + start * sx, y0 + 6], fill=STAGE_COL[k], width=3)
    im.save(os.path.join(out, 'spiritbomb_tracking.png'))


def ssb_path(out, mscsb):
    W, H = 900, 640
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    sx, ox, oy = 1.3, 450, 560
    d.text((10, 8), 'Super Spirit Bomb: thrown at the nearest (frame 179), homing at 1.25 a frame, turning at most 60 '
           'degrees a frame', fill=FG)
    w = T.World()
    w.slots[0] = T.Slot(0.0, 0.0, 1.0, T.NSPECIAL, T.MEGA, frame=76.0)
    w.slots[1] = T.Slot(-230.0, 0.0, 1.0, 0, 0x10)
    b, p = T.weapon('lucariom', mscsb, w, 0, dict(x=0.0, y=10.0))
    p.run(b.main2)
    w.slots[0].frame = 179.0
    b.frame()
    pts, tp = [(b.x, b.y)], []
    for f in range(260):
        t = w.slots[1]
        if f < 90:
            t.x += 2.2                          # runs right under him, then leaps up and away
        else:
            t.x += 1.4
            t.y = min(220.0, t.y + 1.6)
        tp.append((t.x, t.y))
        b.frame()
        pts.append((b.x, b.y))
        if math.hypot(t.x - b.x, t.y + 8 - b.y) < 32.76:
            b.frame(contact=2)
            break
    d.line([(ox - 260 * sx, oy), (ox + 260 * sx, oy)], fill=GRID, width=1)
    d.line([(ox + x * sx, oy - y * sx) for x, y in tp], fill=(120, 120, 120), width=2)
    d.line([(ox + x * sx, oy - y * sx) for x, y in pts], fill=(200, 60, 40), width=3)
    x, y = pts[-1]
    r = 32.76 * sx
    d.ellipse([ox + x * sx - r, oy - y * sx - r, ox + x * sx + r, oy - y * sx + r], outline=(200, 60, 40), width=2)
    d.ellipse([ox - 5, oy - 5, ox + 5, oy + 5], fill=(40, 80, 200))
    d.text((ox + 8, oy + 6), 'Mega Lucario', fill=(40, 80, 200))
    d.text((10, 26), 'grey: the target (running right under him, then up and away); red: the bomb (contact after %d frames), circle: its hitbox 32.8'
           % (len(pts) - 1), fill=FG)
    im.save(os.path.join(out, 'superspiritbomb_path.png'))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp()
    luc = os.path.join(tmp, 'l.mscsb')
    meg = os.path.join(tmp, 'm.mscsb')
    T.compile_msc(os.path.join(T.ROOT, 'fighters/lucario/weapons/auraball.c'), luc)
    T.compile_msc(os.path.join(T.ROOT, 'fighters/lucariom/weapons/auraball.c'), meg)
    sizes(out)
    tracking(out, luc)
    ssb_path(out, meg)
    print('written', out)


if __name__ == '__main__':
    main()
