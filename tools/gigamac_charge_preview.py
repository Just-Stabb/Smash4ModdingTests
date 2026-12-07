#!/usr/bin/env python3
"""Giga Mac's explosion charge look (fighters/gigamac/README.md "GigaMac v25"): stills of the steam and the tint at a
few charge values, from his compiled MSC's own calls.

  python3 tools/gigamac_charge_preview.py OUT_DIR --msc gigamac.mscsb --model MODEL_C00 --pac BODY_MAIN_PAC \
      --common-fx COMMON_FX/common.010d0000 [--c GIGAMAC_C] [--tag v25] [--charges 360,400,780,1200]

What is drawn: his compiled gm_bomb_update run frame by frame in tools/gigamac_bomb_msc_test.py's simulator (Wait, on
the ground) from 0 to each charge; every steam puff it requested in the last 50 frames (EffectModule 0x272C: the
common bank's 0x10000CD, its bone, offset, size and colour) simulated by tools/fx_render.py on his Wait1 pose (the
puffs follow their bone: the pose of the still's frame, approximate for the older ones), and the tint as the fighter
shaders draw an overlay (lit x (1 - a) + rgb x a, tools/gekkouga_tint_preview.py) with the alpha of the still's frame.
One row a charge, facing right and left (left: the right picture mirrored: the steam rises the same either way).
Writes OUT_DIR/GigaMac_<tag>_charge_look.png. Offline only; the game's lighting, bloom and the overlay's exact
blend are approximations.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fx_render as FX  # noqa: E402
import gigamac_bomb_msc_test as BT  # noqa: E402
import gigamac_nspecial_preview as NSP  # noqa: E402
import gigamac_walk_msc_test as WT  # noqa: E402

i2f = BT.i2f
WINDOW = 50          # puffs requested this many frames before the still (13 frames of emission + 34 of life)


def msc_calls(msc, cpath, charge):
    """[(frame, puff args)] in the last WINDOW frames and the tint alpha on the still's frame (0 when none)"""
    s = BT.Sim(msc, cpath, WT.params(None))
    s.gset('gm_bomb_t', 0)
    s.gset('gm_bomb_fx', -1)
    puffs, alpha = [], 0.0
    for k in range(1, charge + 1):
        ne, nb = len(s.g.effects), len(s.g.blend)
        s.update(0x0, 0)
        if k > charge - WINDOW:
            puffs += [(k, e) for _f, e in s.g.effects[ne:] if e[:2] == (0x272C, 0x10000CD)]
        tint = [e for _f, e in s.g.blend[nb:] if e[0] == 0x2711]
        alpha = i2f(tint[-1][4]) / 255.0 if tint else 0.0
        rgb = tuple(i2f(x) / 255.0 for x in tint[-1][1:4]) if tint else (0.0, 0.0, 0.0)
    return puffs, alpha, rgb


def still(model, bank, puffs, charge, alpha, rgb, v):
    w = model.world(None, 0.0, False)
    place = NSP.place_matrix(0.0, 0.0)
    posed = model.posed(w, place)
    items = []
    for k, e in puffs:
        bone, x, y, z, size = e[2], i2f(e[3]), i2f(e[4]), i2f(e[5]), i2f(e[9])
        col = tuple(i2f(c) for c in e[17:20])
        fx = NSP.Fx(0xCD, bank.emitters(0xCD), bone, (x, y, z), (0.0, 0.0, 0.0), size, col, k, True)
        fx.run(WINDOW + 2, None)
        age = charge - k
        G = NSP.bone_matrix(w, bone, place)
        R, t = G[:3, :3], G[:3, 3]
        for em, sim in zip(fx.ems, fx.sims):
            parts = sim[age] if age < len(sim) else []
            q = [(R @ p + t, R @ vv, a, sz, rot, al, np.asarray(c) * fx.col,
                  None if c1 is None else np.asarray(c1) * fx.col, R @ lin, born, R @ d)
                 for p, vv, a, sz, rot, al, c, c1, lin, born, d in parts]
            if q:
                items.append((em, q, G @ fx.cm))
    img, mask = NSP.model_image(posed, v)
    base = NSP.compose(v, None, [], grid=True, floor=0.0).astype(float) / 255.0
    lit = img.astype(float) / 255.0
    base[mask] = lit[mask] * (1 - alpha) + np.array(rgb) * alpha
    cv = FX.Canvas.__new__(FX.Canvas)
    cv.x0, cv.y1, cv.ppu, cv.w, cv.h = v.x0, v.y1, v.ppu, v.w, v.h
    cv.rgb = base
    for em, parts, cm in items:
        FX.draw(cv, em, parts, cm)
    return cv.image(), len(items)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    ap.add_argument('--msc', required=True)
    ap.add_argument('--c', default=os.path.join(HERE, '..', 'fighters', 'gigamac', 'gigamac.c'))
    ap.add_argument('--model', required=True)
    ap.add_argument('--pac', required=True)
    ap.add_argument('--common-fx', required=True)
    ap.add_argument('--tag', default='v25')
    ap.add_argument('--charges', default='360,400,780,1200')
    a = ap.parse_args()
    model = NSP.Model(a.model, a.pac)
    NSP.NP_BONES[:] = model.names
    bank = NSP.Bank(a.common_fx)
    v = NSP.View(-22.0, 52.0, 9.0, 396, 495)
    rows = []
    for c in [int(x) for x in a.charges.split(',')]:
        puffs, alpha, rgb = msc_calls(a.msc, a.c, c)
        im, n = still(model, bank, puffs, c, alpha, rgb, v)
        rows.append((c, im, alpha, len(puffs)))
        print('charge %4d (%.1f s): tint alpha %.3f, %d puffs requested in the last %d frames' % (
            c, c / 60.0, alpha, len(puffs), WINDOW))
    W = Image.new('RGB', (2 * v.w + 30, len(rows) * (v.h + 30)), (20, 22, 28))
    d = ImageDraw.Draw(W)
    for i, (c, im, alpha, n) in enumerate(rows):
        y = i * (v.h + 30)
        d.text((10, y + 8), 'charge %d (%.1f s): tint %.0f %%, %d puffs in the last %d frames  |  right / left' % (
            c, c / 60.0, 100 * alpha, n, WINDOW), fill=(230, 230, 230))
        W.paste(Image.fromarray(im), (10, y + 26))
        W.paste(Image.fromarray(im[:, ::-1]), (20 + v.w, y + 26))
    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, 'GigaMac_%s_charge_look.png' % a.tag)
    W.save(out)
    print(out)


if __name__ == '__main__':
    main()
