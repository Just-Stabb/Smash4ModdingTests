#!/usr/bin/env python3
"""Spirit Bomb / Super Spirit Bomb previews from the built MSC (run in tools/lucario_spiritbomb_test.py's world):

  python3 tools/lucario_spiritbomb_preview.py OUT_DIR [PKG_DIR LUCARIO_MODEL_NUD]

OUT_DIR/spiritbomb_sizes.png: the ball in his hand through the stages (the native size: Aura Sphere's formula at aura
1), thrown (x 1.15) and the final hit's growth (x 1.6), hitbox radii in units. OUT_DIR/spiritbomb_tracking.png: each
stage's flight at an opponent 30 units over the line, over Smashville's main platform (139.3 units), where it begins
to curve (units and the fraction of Smashville). OUT_DIR/superspiritbomb_path.png: the bomb's homing (60 degrees a
frame at most) at a target that runs behind Mega Lucario, and its 32.8-unit hitbox. With PKG_DIR (the built package)
and Lucario's model.nud: OUT_DIR/spiritbomb_effects.png, its look per stage at in-game size beside him (effects()).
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
    w.slots[0] = T.Slot(0.0, 0.0, 1.0, T.NSPECIAL, T.MEGA, frame=13.0)
    T.mega_at(w, 76.0)                          # v1.2: the bomb follows his count (VAR_29), not his motion frame
    w.slots[1] = T.Slot(-230.0, 0.0, 1.0, 0, 0x10)
    b, p = T.weapon('lucariom', mscsb, w, 0, dict(x=0.0, y=10.0))
    p.run(b.main2)
    T.mega_at(w, 179.0)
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


# ---------------------------------------------------------------- v1.2: the effects at in-game size
def effects(out, pkg, model_nud):
    """OUT/spiritbomb_effects.png: per stage, Spirit Bomb's look at its in-game size beside Lucario (his model.nud's
    bind pose, side view): the package's own ACMD blocks (VAR_0 1 in his hand, 2 thrown, 3 the final hit) and his
    SpecialNHold aura, each External_Graphic's set simulated from the package's ptcl (tools/fx_render.py, 40 frames of
    particles) and its model drawn at the model.nud's bound radius, x the call's Size x the ball's scale (the effects
    follow the weapon's scale, as Aura Sphere's: approximated), the hitbox circle dashed. Ball places: in his hand
    (6, 10: where the test world makes it), thrown 26 ahead, the final hit 48 ahead"""
    import numpy as np
    import acmd
    import efc as E
    import fx_render as FR
    import nud
    import ptcl as PT
    FR.S4_SHADERS = False
    fdir = os.path.join(pkg, 'fighter', 'lucario')
    bank = os.path.join(fdir, 'effect', 'lucario')
    ef = E.Efc(open(os.path.join(bank, 'lucario.010d0000.efc'), 'rb').read())
    pt = PT.Ptcl(open(os.path.join(bank, 'lucario.010d0000.ptcl'), 'rb').read())

    def blocks(fn):
        f = acmd.ACMDFile.load(os.path.join(fdir, 'script/animcmd/weapon/auraball', fn + '.bin'))
        cs = [c for c in f.scripts[0x556BA434] if c.ident != acmd.END]
        res, k = {}, 0
        while k < len(cs):
            n = cs[k + 1].params[0] - 2
            j, used, blk = k + 2, 0, []
            while used < n:
                blk.append(cs[j])
                used += acmd.INFO[cs[j].ident]['size']
                j += 1
            res[cs[k].params[2]] = blk
            k = j
        return res
    eb, gb = blocks('effect'), blocks('game')
    body = acmd.ACMDFile.load(os.path.join(fdir, 'script/animcmd/body/effect.bin')).scripts[acmd.crc('SpecialNHold')]
    radius_cache = {}

    def model_r(name):
        if name not in radius_cache:
            ms = nud.read(os.path.join(bank, 'model', name, 'model.nud'))
            pos = [q.pos if q.pos is not None else getattr(q, 'rpos', None) for m in ms for q in m.polygons]
            pos = np.concatenate([x for x in pos if x is not None])
            radius_cache[name] = float(np.sqrt((pos ** 2).sum(1)).max())
        return radius_cache[name]

    def look(cmds, at, scale):
        """[(kind, data)]: particles (x, y, r, colour) and model circles, of a block's External_Graphics"""
        shapes = []
        for c in cmds:
            if c.name != 'External_Graphic':
                continue
            syn = acmd.INFO[c.ident]['syntax']
            v = dict(zip(syn, c.params))
            n = v['Graphic'] & 0xFFFF
            _fl, sset, mi, _a, _b = ef.entries[n]
            size = v['Size'] * scale
            org = (at[0] + v['Z'] * scale, at[1] + v['Y'] * scale)   # side view: Z ahead, Y up
            if mi:
                shapes.append(('model', (org, model_r(ef.models[mi - 1]) * size, ef.models[mi - 1])))
            if sset:
                for em in FR.s4_emitters(pt, sset - 1):
                    try:
                        parts = FR.simulate(em, (0, FR.call_matrix((0, 0, 0), (0, 0, 0), size), size, None),
                                            [40])[40]
                    except Exception:               # an emitter the CPU model doesn't take
                        continue
                    for q in parts:         # (pos, vel, age, size, rot, alpha, rgb): Z ahead, Y up
                        rgb = np.clip(np.asarray(q[6], float)[:3] / max(1.0, float(np.max(q[6]))), 0, 1)
                        shapes.append(('ptcl', (org[0] + float(q[0][2]), org[1] + float(q[0][1]),
                                                max(abs(q[3][0]), abs(q[3][1])) / 2,
                                                tuple(int(255 * x) for x in rgb))))
        return shapes
    ms = nud.read(model_nud)
    pos = [q.pos if q.pos is not None else getattr(q, 'rpos', None) for m in ms for q in m.polygons]
    luc = np.concatenate([x for x in pos if x is not None])
    px = 7.0
    W, H = 5 * 470, 520
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((10, 8), 'Spirit Bomb v1.2 at in-game size (5-unit grid, Lucario\'s bind pose; blue dots: particles at '
           'frame 40 from the ptcl, circles: the effect models (solid) and the hitbox (thin))', fill=FG)
    for k, c in enumerate((0, 23, 45, 68, 90)):
        x0, y0 = 60 + k * 470, H - 60
        hand = native_scale(c / 90.0)
        thrown = hand * 1.15
        for g in range(0, 61, 5):
            d.line([(x0 + g * px, 60), (x0 + g * px, y0)], fill=(232, 232, 228))
        for g in range(0, 61, 5):
            d.line([(x0, y0 - g * px), (x0 + 60 * px, y0 - g * px)], fill=(232, 232, 228))
        d.line([(x0 - 20, y0), (x0 + 60 * px, y0)], fill=GRID, width=2)
        for v in luc[::7]:
            d.point((x0 + v[2] * px, y0 - v[1] * px), fill=(150, 150, 150))
        d.text((x0, 40), 'stage %d (charge %d / 90): hand %.2f, thrown %.2f' % (k + 1, c, hand, thrown), fill=FG)
        scenes = [(body, (0.0, 0.0), 1.0, None)]
        scenes += [(eb.get(1.0, []), (6.0, 10.0), hand, 2.2 * hand), (eb.get(2.0, []), (26.0, 10.0), thrown,
                                                                         2.2 * thrown)]
        if k == 4:
            scenes.append((eb.get(3.0, []), (48.0, 10.0), thrown * 1.6, 2.2 * thrown * 1.6))
        for cmds, at, sc, hb in scenes:
            for kind, dat in look(cmds, at, sc):
                if kind == 'ptcl':
                    x, y, r, col = dat
                    rr = max(1.0, r * px)
                    d.ellipse([x0 + x * px - rr, y0 - y * px - rr, x0 + x * px + rr, y0 - y * px + rr],
                              fill=col + (40,))
                else:
                    (x, y), r, name = dat
                    d.ellipse([x0 + x * px - r * px, y0 - y * px - r * px, x0 + x * px + r * px, y0 - y * px + r * px],
                              outline=(30, 80, 200), width=2)
            if hb:
                x, y = at
                d.ellipse([x0 + x * px - hb * px, y0 - y * px - hb * px, x0 + x * px + hb * px, y0 - y * px + hb * px],
                          outline=(200, 60, 40), width=1)
        d.text((x0, y0 + 8), 'his aura (SpecialNHold, Y 8) | in his hand (VAR_0 1) | thrown (2)%s' % (
            ' | final hit (3)' if k == 4 else ''), fill=FG)
    im.save(os.path.join(out, 'spiritbomb_effects.png'))


def main():
    if len(sys.argv) not in (2, 4):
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
    if len(sys.argv) == 4:
        effects(out, sys.argv[2], sys.argv[3])
    print('written', out)


if __name__ == '__main__':
    main()
