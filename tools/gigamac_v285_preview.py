#!/usr/bin/env python3
"""Giga Mac v28.5 previews (fighters/gigamac/README.md "GigaMac v28.5"):

  _dspecial_pull.png  the grounded down special's pull as tools/gigamac_v284_preview.py draws it (tapped and held,
                      facing right and left, the game camera, the pull area outlined), the cone now his own grey bank's
                      0x3490000 (tools/gigamac_grey_cone.py)
  _cone_grey.png      the cone alone from the side at ages 2 - 14, the call's colour 150 / 150 / 150 on both: v28.4's
                      common 0x1000001 (yellow / violet, blue-edged sparks) over v28.5's 0x3490000 (grey); each tile
                      gives its lit pixels' mean channel spread (0 = grey)

usage: gigamac_v285_preview.py OUT --msc v285.mscsb --c gigamac.c --fighter DIR --model BODY_MODEL --common-fx COMMON
       --own-fx OWN --effect STAND_EFFECT_BIN [--only pull cone]
(OWN: .../fighter/gigamac/effect/gigamac/gigamac.010d0000 as installed; the other options as gigamac_v284_preview.py's)
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_down_special as GD  # noqa: E402
import gigamac_dspecial_preview as DP  # noqa: E402
import gigamac_v284_preview as V284  # noqa: E402


def cone(a, out, fnt):
    from PIL import Image, ImageDraw
    import fx_render as FX
    import gigamac_nspecial_preview as NSP
    W, H, ppu = 300, 200, 2.0
    tiles = []
    for bank, gid, name in ((NSP.Bank(a.common_fx), GD.CONE_V284, 'v28.4: common 0x%X' % GD.CONE_V284),
                            (NSP.Bank(a.own_fx), GD.CONE, 'v28.5: his own 0x%X' % GD.CONE)):
        for age in (2, 5, 8, 11, 14):
            e = NSP.Fx(gid, bank.emitters(gid), 0, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 1.0, GD.CONE_RGB, 1, False)
            e.mdl = bank.model(gid)
            e.fixed = np.eye(4)
            e.sims = [FX.simulate(em, (0, e.cm, 1.0, None), list(range(20)), seed=j + 1) for j, em in enumerate(e.ems)]
            cv = FX.Canvas.__new__(FX.Canvas)
            cv.x0, cv.y1, cv.ppu, cv.w, cv.h = -15.0, 50.0, ppu, W, H
            cv.rgb = np.zeros((H, W, 3)) + np.array(DP.BG) / 255.0
            for em, parts, cm in NSP.fx_parts(e, age + 1, None, None):
                if isinstance(em, str):
                    NSP.draw_model_tris(cv.rgb, parts, lambda P: ((P[:, 2] - cv.x0) * ppu, (cv.y1 - P[:, 1]) * ppu))
                else:
                    FX.draw(cv, em, parts, cm)
            img = cv.image().astype(np.uint8)
            px = img.reshape(-1, 3).astype(float)
            lit = px[px.max(1) - max(DP.BG) > 25]
            spread = float((lit.max(1) - lit.min(1)).mean()) if len(lit) else 0.0
            im = Image.fromarray(img)
            dr = ImageDraw.Draw(im)
            dr.text((4, 4), '%s, age %d' % (name, age), fill=(235, 235, 235), font=fnt)
            dr.text((4, 20), 'colour %s; channel spread %.1f' % ('/'.join(map(str, GD.CONE_RGB)), spread),
                    fill=(190, 190, 190), font=fnt)
            tiles.append(im)
    V284.sheet(tiles, 5, out + 'cone_grey.png')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    for o in ('--msc', '--c', '--fighter', '--model', '--common-fx', '--own-fx', '--effect'):
        ap.add_argument(o, required=True)
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fnt = DP.font(12)
    out = os.path.join(a.out, 'GigaMac_v28.5_')
    jobs = dict(pull=lambda: V284.pull(a, out, fnt), cone=lambda: cone(a, out, fnt))
    for k, f in jobs.items():
        if not a.only or k in a.only:
            f()


if __name__ == '__main__':
    main()
