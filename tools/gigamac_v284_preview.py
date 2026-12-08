#!/usr/bin/env python3
"""Giga Mac v28.4 previews (fighters/gigamac/README.md "GigaMac v28.4"):

  _dspecial_pull.png  the grounded down special's pull, tapped and held, facing right and left, from the game camera
                      (straight on, 8 degrees down): the stand, his dust (common 0x1000009, the dash smoke, drawn with
                      tools/fx_render.py from the common effect file's emitters) and the grey cone (common
                      0x1000001), both with their .efc models (posed, texture x material gain x the call's colour),
                      the pull area outlined (the stand's hit capsule; the hold's far pull to its last dust)
  _jab_step.png       the jab at the user's screenshot's spacing (Marth's centre 32 ahead of his, measured from it:
                      tools/gigamac_jab_msc_test.py J6), v28.3 and v28.4, both facings: him on the hit's frame (Jab 3's
                      pose there) where each build puts him (v28.3: Jab 3's own travel; v28.4: + the MSC's step, run in
                      the MSC interpreter), Marth's body (a capsule, his width from the screenshot), the hitboxes
                      (attack13's, on their bones); the screenshot first

usage: gigamac_v284_preview.py OUT --msc v284.mscsb --c gigamac.c --fighter DIR284 --model BODY_MODEL
       --common-fx COMMON --effect STAND_EFFECT_BIN --shot 91.png [--only pull jab]
(DIR: a folder holding motion/body/main.pac, model/platinum/c00, motion/platinum/main.pac as the package installs them)
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_down_special as GD  # noqa: E402
import gigamac_dspecial_preview as DP  # noqa: E402
from gigamac_v283_preview import label, sheet  # noqa: E402

def draw_fx(sfx, v, base, fxs, k):
    """StandFx.draw with the effects' .efc models too (the dash smoke's puffs, the cone's cards: posed at their age,
    texture x material gain x the call's colour; tools/gigamac_nspecial_preview.py model_tris / draw_model_tris)"""
    import fx_render as FX
    NSP = sfx.NSP
    cv = FX.Canvas.__new__(FX.Canvas)
    cv.x0, cv.y1, cv.ppu, cv.w, cv.h = v.cx - DP.W / 2 / v.ppu, v.cy + DP.H / 2 / v.ppu, v.ppu, DP.W, DP.H
    cv.rgb = base / 255.0
    for e in fxs:
        for em, parts, cm in NSP.fx_parts(e, k, None, None):
            if isinstance(em, str):
                NSP.draw_model_tris(cv.rgb, parts, lambda P: ((P[:, 2] - cv.x0) * v.ppu, (cv.y1 - P[:, 1]) * v.ppu))
            else:
                FX.draw(cv, em, parts, cm)
    return cv.image().astype(float)


def pull(a, out, fnt):
    from PIL import Image, ImageDraw
    import gigamac_dspecial_msc_test as T
    DP.W, DP.H = 640, 330
    DP.STAND_Z = 0.0                        # v28.3: the article (the effects' bone 0) at Z 0, its model 16 behind
    body = DP.Rig(a.model, os.path.join(a.fighter, 'motion', 'body', 'main.pac'))
    stand = DP.Rig(os.path.join(a.fighter, 'model', 'platinum', 'c00'),
                   os.path.join(a.fighter, 'motion', 'platinum', 'main.pac'))
    own = getattr(a, 'own_fx', None)        # v28.5 (tools/gigamac_v285_preview.py): his own bank, the grey cone
    sfx = DP.StandFx(a.common_fx, a.effect, own)
    M = DP.cam_mat(0.0, 8.0, (0.0, 20.0, 0.0))
    tiles = []
    for hold in (False, True):
        name = 'hold' if hold else 'tap'
        n = 24 if hold else T.TAP_N
        at = GD.gust_at(hold)
        reach = GD.DUST_Z[hold][-1]
        for lr in (1.0, -1.0):
            mot = ('Hold' if hold else 'Tap') + ('R' if lr > 0 else 'L')
            calls = [c for c in sfx.calls([(mot, 0, 160)], n=n) if c[1] in GD.PULL_FX]
            for c in calls:                     # (v28.5 moved the cone to his own grey bank: this draws v28.4's)
                if c[1] == GD.CONE and not own:
                    c[1] = GD.CONE_V284
            fxs = sfx.instances(calls, 14.0 * lr, 0.0, lr, at + n + 30, view=M)
            for e in fxs:
                e.mdl = sfx.bank.model(e.gid)
            for f in ((at + 3, at + 13 + 6) if hold else (at + 3, at + 7)):
                span = reach + 80.0
                v = DP.View(lr * (14.0 + reach / 2 - 10.0), 30.0, DP.W / span)
                g = DP.cam_posed(body.posed('FitLittlemacBodyMainA00Wait1.omo', 20, 90 * lr, 0.0, 0.0, 0.0), M)
                st = DP.cam_posed(stand.posed('FitGigamacPlatinum%s.omo' % mot, f, 90 * lr, 14.0 * lr, GD.LIFT,
                                              DP.STAND_Z, scale=DP.STAND_S), M)
                im = Image.fromarray(DP.scene(v, None, None, None))
                dr = ImageDraw.Draw(im, 'RGBA')
                fl = [v.px(*DP.cam_pt(M, x, 0.0, z)) for x, z in ((-60 * lr, 25), ((reach + 60) * lr, 25),
                                                                  ((reach + 60) * lr, -25), (-60 * lr, -25))]
                dr.polygon(fl, fill=(34, 38, 30, 255), outline=(120, 200, 110, 255))
                arr = np.asarray(im, float)
                im = Image.fromarray(DP.scene_on(v, arr, st, g, lambda b, f=f: draw_fx(sfx, v, b, fxs, f + 1)))
                ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
                od = ImageDraw.Draw(ov)
                z1 = T.Z1_HOLD if hold else T.Z1
                p1 = DP.cam_pt(M, lr * (14.0 + T.Z0), T.CY)
                p2 = DP.cam_pt(M, lr * (14.0 + z1), T.CY)
                DP.capsule(od, v, p1, p2, T.R, DP.COL_AREA, 0 if own else 30)    # (v28.5: outline only, the grey unmixed)
                if hold:
                    px, py = v.px(*DP.cam_pt(M, lr * (14.0 + reach), 0.0))
                    od.line([(px, 92), (px, py)], fill=DP.COL_AREA + (200,), width=2)
                    od.text((px - (150 if lr > 0 else -6), 94), 'the far pull: %g ahead' % reach,
                            fill=DP.COL_AREA + (255,), font=fnt)
                im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
                live = sum(1 for c in calls if c[0] <= f < c[0] + GD.WIND_LIFE)
                label(im, ['%s, facing %s, stand frame %d (waves every %d from %d): %d pieces out'
                           % (name, 'right' if lr > 0 else 'left', f, GD.WIND_EVERY, at, live),
                           'dust: 0x1000009 x %d (size %g) on his floor, drifting in to the stand' % (
                               len(GD.DUST_Z[hold]), GD.DUST_SIZE),
                           ('cone: 0x%X (his own grey copy) at %s, size %g' if own else
                            'cone: 0x%X at %s, size %g (its model keeps its own yellow / violet tint)') % (
                               GD.CONE if own else GD.CONE_V284, '/'.join(str(c) for c in GD.CONE_RGB),
                               GD.CONE_SIZE[hold]),
                           'magenta: the pull area (the hit capsule)%s' % (', outlined' if own else '')], fnt)
                tiles.append(im)
    sheet(tiles, 2, out + 'dspecial_pull.png')


def jab(a, out, fnt):
    from PIL import Image, ImageDraw
    import gigamac_jab_msc_test as J
    DP.W, DP.H = 520, 300
    pac = os.path.join(a.fighter, 'motion', 'body', 'main.pac')
    body = DP.Rig(a.model, pac)
    rig = J.Rig(pac, os.path.join(a.model, 'model.vbn'))
    own = rig.trans(2.4) - rig.trans(0.0)
    shot = Image.open(a.shot).convert('RGB')        # (the user's screenshot: read as pixels only)
    crop = shot.crop((380, 150, 695, 320))
    crop = crop.resize((int(crop.size[0] * 1.6), int(crop.size[1] * 1.6)))
    t0 = Image.new('RGB', (DP.W, DP.H), DP.BG)
    t0.paste(crop, ((DP.W - crop.size[0]) // 2, 40))
    tiles = [label(t0, ['the user\'s screenshot (v28.3, Smashville; 4.3 px a unit): centres 32.0 apart,',
                        'his front 15.7 from Marth\'s back'], fnt)]
    for tag in ('v28.3', 'v28.4'):
        for lr in (1.0, -1.0):
            if tag == 'v28.4':
                rows = J.step_run(a.msc, a.c, rig, others=[__import__('gigamac_solid_msc_test').Other(lr * J.SHOT_GAP)],
                                  lr=lr)
                x = J.hit_row(rows)['x']
            else:
                x = lr * own
            mx = lr * J.SHOT_GAP
            v = DP.View(lr * 14.0, 16.0, DP.W / 70.0)
            g = body.posed('FitLittlemacBodyMainC00Attack13.omo', 2, 90 * lr, x, 0.0, 0.0)
            w = body.posed('FitLittlemacBodyMainA00Wait1.omo', 20, 90 * lr, 0.0, 0.0, 0.0)
            img, m = v.render(w)
            base = DP.scene(v, 0.0, None, None).astype(float)
            base[m] = base[m] * 0.55 + img[m] * 0.25            # where he started (the Wait pose), faint
            img, m = v.render(g)
            base[m] = img[m]
            im = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            DP.capsule(dr, v, (mx, J.MARTH_HALF), (mx, 19.0 - J.MARTH_HALF), J.MARTH_HALF, (120, 170, 255), 90)
            for z, y, r in rig.boxes(2.4):
                DP.capsule(dr, v, (x + lr * z, y), (x + lr * z, y), r, (255, 90, 90), 60)
            front = x + lr * J.SHOT_FRONT
            for px_x, col in ((front, (255, 220, 120)), (mx - lr * J.MARTH_HALF, (120, 170, 255))):
                p = v.px(px_x, 0.0)
                dr.line([(p[0], p[1] - 150), (p[0], p[1] + 6)], fill=col + (200,), width=1)
            im = Image.alpha_composite(im, ov).convert('RGB')
            gap = abs(mx - x)
            label(im, ['%s, facing %s: on the hit\'s frame (move frame 4)' % (tag, 'right' if lr > 0 else 'left'),
                       'moved %.1f (%s): centres %.1f apart' % (
                           abs(x), 'Jab 3\'s own travel' if tag == 'v28.3' else 'its own %.1f + the step %.1f' % (
                               own, abs(x) - own), gap),
                       'his front (yellow) %.1f from Marth\'s back (blue)' % (gap - J.SHOT_FRONT - J.MARTH_HALF),
                       'red: the hitboxes; faint: where he started'], fnt)
            tiles.append(im)
    sheet(tiles, 3, out + 'jab_step.png')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    for o in ('--msc', '--c', '--fighter', '--model', '--common-fx', '--effect', '--shot'):
        ap.add_argument(o, required=True)
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fnt = DP.font(12)
    out = os.path.join(a.out, 'GigaMac_v28.4_')
    jobs = dict(pull=lambda: pull(a, out, fnt), jab=lambda: jab(a, out, fnt))
    for k, f in jobs.items():
        if not a.only or k in a.only:
            f()


if __name__ == '__main__':
    main()
