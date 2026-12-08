#!/usr/bin/env python3
"""Giga Mac v28.3 previews (fighters/gigamac/README.md "GigaMac v28.3"), each v28.2 beside v28.3 from the compiled MSCs:

  _uspecial_angles.png    the up special's three leaps (whiffed, from the ground; tools/gigamac_uspecial_msc_test.py
                          leap_path): v28.2's path grey, v28.3's blue; the angle wanted (60 / 45 / 32) drawn from the
                          take-off as a dashed line; the box's end (square), the peak (circle), the landing (tick)
  _uspecial_wave_box.png  the grounded shockwave's boxes on move frame 1 (each build's own AttackModule args, x his
                          scale 1.09 in the world) and targets at the spacings the uspecial test sweeps: hit (green) or
                          not (red) by the test's hit model (the reach each way, the height up)
  _uspecial_wave_fx.png   the shockwave's effects (gm_uh_wave's EffectModule calls, drawn with tools/fx_render.py from
                          the common effect file's emitters) from the game camera (straight on, 8 degrees down), both
                          facings: v28.2 (with common 0x1000001 PtcCommonHitNormalShockWave, the blue marks) and v28.3
                          (dust 0x1000006 x 3 and the grey quake 0x1000038 only); the user's screenshot (90.png) first
  _dspecial_depth.png     the stand during the tap's pull, v28.2 (the article and model at Z -6) and v28.3 (the
                          article at Z 0, the model 16 behind: tools/gigamac_down_special.py STAND_DEPTH): the game
                          camera both facings and an oblique view (35 degrees round, 25 down), drawn with one depth
                          buffer (whatever is in front hides what is behind)
  _dspecial_fade.png      the stand's last frames, tap and hold (a 10-frame pull), from the pull's last frame to its
                          removal: shown or hidden each frame (platinum.c pl_fade_out's dither) and the opacity seen
                          over 4 frames
  _dspecial_slam.png      the air slam's motion frames 16 - 21 (motion 0x28D, rate 1) with each build's boxes: v28.2's
                          from move frame 18, v28.3's from 20 (the fist out, motion 19); its knockback at 0 % on Bowser
                          (weight 135) and Mario (98)

usage: gigamac_v283_preview.py OUT --msc v283.mscsb --c gigamac.c --v282 v282.mscsb v282.c --fighter DIR283
       --fighter282 DIR282 --model BODY_MODEL --common-fx COMMON --shot 90.png
(DIR: a folder holding motion/body/main.pac, model/platinum/c00, motion/platinum/main.pac as the package installs them)
"""
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_down_special as GD  # noqa: E402
import gigamac_dspecial_preview as DP  # noqa: E402

ANGLE_COL = (255, 220, 90)
OLD_COL, NEW_COL = (150, 150, 160), (90, 220, 255)


def label(im, lines, fnt, x=10, y=8):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text((x, y + 18 * i), t, fill=(235, 235, 240) if i == 0 else (200, 200, 210), font=fnt)
    return im


def sheet(tiles, cols, path):
    from PIL import Image
    w, h = tiles[0].size
    out = Image.new('RGB', (w * cols, h * ((len(tiles) + cols - 1) // cols)), DP.BG)
    for i, t in enumerate(tiles):
        out.paste(t.convert('RGB'), ((i % cols) * w, (i // cols) * h))
    out.save(path)
    print(path)


def dashed(dr, p0, p1, col, width=2, dash=8):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(int(L // dash), 1)
    for i in range(0, n, 2):
        a, b = i / n, min((i + 1) / n, 1.0)
        dr.line([(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a),
                 (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)], fill=col, width=width)


# ------------------------------------------------------------------ up special: the angles
def angles(a, body, out, fnt):
    import gigamac_specials_msc_test as sp
    import gigamac_uspecial_msc_test as T
    from PIL import Image, ImageDraw
    DP.W, DP.H = 640, 520
    tiles = []
    for ang, stick, name in T.ANGLES:
        sp.MSC = a.v282[0]
        old = T.leap_path(a.v282[1], stick, box_mf=T.TAKEOFF + T.OLD_LUNGE_N - 1)
        sp.MSC = a.msc
        new = T.leap_path(a.c, stick)
        v = DP.View(44.0, 44.0, 4.6)
        x0 = new["x0"]
        pk = max(new['recs'], key=lambda r: r['y'])
        g = body.posed('FitLittlemacBodyMainD02SpecialHiStart.omo', pk['mf'], 90, pk['x'] - x0, pk['y'], 0.0)
        img = Image.fromarray(DP.scene(v, 0.0, None, g)).convert('RGBA')
        ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        o = v.px(0.0, 0.0)
        for th, col in ((ang, ANGLE_COL + (255,)),):
            e = v.px(120.0 * math.cos(math.radians(th)), 120.0 * math.sin(math.radians(th)))
            dashed(dr, o, e, col)
            q = v.px(30.0 * math.cos(math.radians(th)), 30.0 * math.sin(math.radians(th)))
            dr.text((q[0] - 52, q[1] - 6), '%d deg' % th, fill=col, font=fnt)
        for pp, col, w, dur in ((old, OLD_COL + (255,), 2, old['dur']), (new, NEW_COL + (255,), 3, new['dur'])):
            recs = pp['recs']
            pts = [o] + [v.px(r['x'] - pp['x0'], r['y']) for r in recs]
            dr.line(pts, fill=col, width=w)
            b = v.px(pp['box'], pp['box_y'])
            dr.rectangle([b[0] - 5, b[1] - 5, b[0] + 5, b[1] + 5], outline=col, width=2)
            q = v.px(pp['peak'], pp['peak_y'])
            dr.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], outline=col, width=2)
            t = v.px(pp['land'], 0.0)
            dr.line([(t[0], t[1] - 8), (t[0], t[1] + 8)], fill=col, width=2)
        img = Image.alpha_composite(img, ov)
        label(img, ['%s: wanted %d deg' % (name, ang),
                    'v28.2 (grey) %.1f deg, lunge %d frames, box end %.1f, peak %.1f up, lands %.1f (f%d)' % (
                        old['trav'], old['dur'], old['box'], old['peak_y'], old['land'], old['land_f']),
                    'v28.3 (blue) %.1f deg, lunge %d frames, box end %.1f, peak %.1f up, lands %.1f (f%d)' % (
                        new['trav'], new['dur'], new['box'], new['peak_y'], new['land'], new['land_f']),
                    'square: the arms closed (the box\'s end, the hand-over); circle: the peak; tick: the landing',
                    'dashed: the angle wanted, from the take-off; the path angle is the take-off frame\'s travel'], fnt)
        tiles.append(img)
    sheet(tiles, 3, out + 'uspecial_angles.png')


# ------------------------------------------------------------------ up special: the shockwave's boxes
def wave_box(a, body, out, fnt):
    import gigamac_specials_msc_test as sp
    import gigamac_uspecial_msc_test as T
    from PIL import Image, ImageDraw
    DP.W, DP.H = 640, 360
    tiles = []
    for tag, msc, c in (('v28.2', a.v282[0], a.v282[1]), ('v28.3', a.msc, a.c)):
        sp.MSC = msc
        s = T.ustart(c)
        r = s.ustep()
        boxes = [b for _t, b in s.atk if b[0] == 0x272c]
        b = boxes[0]
        reach = (max(abs(T.i2f(b[12])), abs(T.i2f(b[-1]))) + T.i2f(b[9])) * T.SCALE
        up = (T.i2f(b[11]) + T.i2f(b[9])) * T.SCALE
        v = DP.View(0.0, 12.0, 9.0)
        g = body.posed('FitLittlemacBodyMainD02SpecialHiStart.omo', r['mf'], 90, 0.0, 0.0, 0.0)
        img = Image.fromarray(DP.scene(v, 0.0, None, g)).convert('RGBA')
        ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        for bx in boxes:
            p1, p2, rad = DP.box(bx, 0.0, 0.0)
            DP.capsule(dr, v, p1, p2, rad, (255, 150, 60))
        for sgn in (1, -1):
            p = v.px(sgn * reach, 0.0)
            dashed(dr, (p[0], p[1]), (p[0], v.px(0, up)[1]), (255, 150, 60, 200), 1, 5)
        for dx, y in ((22.0, 0.0), (25.5, 0.0), (28.0, 0.0), (31.0, 0.0), (26.0, 12.0), (-27.0, 0.0), (20.0, 16.0)):
            hit = abs(dx) <= reach and y <= up
            px, py = v.px(dx, y)
            col = (110, 230, 120, 255) if hit else (240, 90, 90, 255)
            dr.line([(px - 5, py), (px + 5, py)], fill=col, width=3)
            dr.line([(px, py), (px, py - 18)], fill=col, width=2)
            dr.text((px - 14, py + 4 + (12 if y else 0)), '%g%s' % (dx, ' / %g up' % y if y else ''), fill=col,
                    font=fnt)
        img = Image.alpha_composite(img, ov)
        f = [T.i2f(x) for x in (b[9], b[11], b[12], b[-1])]
        label(img, ['%s: the shockwave\'s boxes on move frame 1 (ids 0 / 1, ahead / behind)' % tag,
                    'radius %.2f, Y %.2f, Z %.2f - %.2f (model units, x 1.09 in the world)' % tuple(f),
                    'reach %.1f each way, %.1f up (the targets\' feet; green hit, red not)' % (reach, up)], fnt)
        tiles.append(img)
    sheet(tiles, 2, out + 'uspecial_wave_box.png')


# ------------------------------------------------------------------ up special: the shockwave's effects
def wave_fx(a, body, out, fnt):
    import fx_render as FX
    import gigamac_nspecial_preview as NSP
    from PIL import Image
    DP.W, DP.H = 480, 300
    bank = NSP.Bank(a.common_fx)
    sfx = DP.StandFx.__new__(DP.StandFx)
    sfx.NSP, sfx.bank = NSP, bank
    M = DP.cam_mat(0.0, 8.0, (0.0, 10.0, 0.0))
    side = 14.0
    calls = {'v28.2': [(0x1000006, 0.0, 0.0), (0x1000038, 0.0, 0.0), (0x1000006, side, 0.0), (0x1000006, -side, 0.0),
                       (0x1000001, 0.0, 1.0)],
             'v28.3': [(0x1000006, 0.0, 0.0), (0x1000038, 0.0, 0.0), (0x1000006, side, 0.0), (0x1000006, -side, 0.0)]}
    shot = Image.open(a.shot).convert('RGB')        # (the user's screenshot: read as pixels only)
    shot.thumbnail((DP.W, DP.H))
    t0 = Image.new('RGB', (DP.W, DP.H), DP.BG)
    t0.paste(shot, ((DP.W - shot.size[0]) // 2, (DP.H - shot.size[1]) // 2 + 20))
    tiles = [label(t0, ['the user\'s screenshot (v28.2): the blue marks', 'are the common hit shockwave 0x1000001'],
                   fnt)]
    for tag in ('v28.2', 'v28.3'):
        for lr in (1.0, -1.0):
            fxs = []
            for k, (gid, x, y) in enumerate(calls[tag]):
                e = NSP.Fx(gid, bank.emitters(gid), 0, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 1.4, (255.0, 255.0, 255.0),
                           2, False)
                G = np.eye(4)
                G[:3, 3] = (0.0, y, x)
                e.fixed = DP.fx_view(M) @ G
                e.sims = [FX.simulate(em, (0, e.cm, 1.4, None), list(range(24)), seed=k * 7 + j + 1)
                          for j, em in enumerate(e.ems)]
                fxs.append(e)
            for f in (3, 7, 12):
                v = DP.View(0.0, 14.0, DP.W / 90.0)
                g = DP.cam_posed(body.posed('FitLittlemacBodyMainD02SpecialHiStart.omo', 1, 90 * lr, 0.0, 0.0, 0.0), M)
                base = DP.scene(v, None, None, None).astype(float)
                fl = [v.px(*DP.cam_pt(M, x, 0.0, z)) for x, z in ((-60, 25), (60, 25), (60, -25), (-60, -25))]
                from PIL import ImageDraw
                im = Image.fromarray(base.astype(np.uint8))
                ImageDraw.Draw(im).polygon(fl, fill=(34, 38, 30), outline=(120, 200, 110))
                arr = np.asarray(im, float)
                im = Image.fromarray(DP.scene_on(v, arr, None, g, lambda b, f=f: sfx.draw(v, b, fxs, f)))
                label(im, ['%s, facing %s, move frame %d' % (tag, 'right' if lr > 0 else 'left', f),
                           'with 0x1000001 (its streaks blue: colour1 0 / 184 / 255;' if tag == 'v28.2' else
                           'dust x 3 and the grey quake only',
                           'fx_render draws them only as specks)' if tag == 'v28.2' else ''], fnt)
                tiles.append(im)
    sheet(tiles, 4, out + 'uspecial_wave_fx.png')


# ------------------------------------------------------------------ down special: the stand's depth
def depth(a, out, fnt):
    from PIL import Image
    DP.W, DP.H = 520, 400
    builds = (('v28.2: the article and model at Z -6', a.fighter282, -6.0),
              ('v28.3: the article at Z 0, the model 16 behind it (10 more than v28.2)', a.fighter, 0.0))
    tiles = []
    for tag, fdir, z in builds:
        body = DP.Rig(a.model, os.path.join(fdir, 'motion', 'body', 'main.pac'))
        stand = DP.Rig(os.path.join(fdir, 'model', 'platinum', 'c00'), os.path.join(fdir, 'motion', 'platinum',
                                                                                       'main.pac'))
        fr = GD.gust_at(False) + 4
        for cam, yaw, pitch, lr in (('game camera, facing right', 0.0, 8.0, 1.0),
                                    ('game camera, facing left', 0.0, 8.0, -1.0),
                                    ('oblique: 35 deg round, 25 down (facing right)', 35.0, 25.0, 1.0)):
            mot = 'TapR' if lr > 0 else 'TapL'
            M = DP.cam_mat(yaw, pitch, (0.0, 20.0, 0.0))
            g = body.posed('FitLittlemacBodyMainA00Wait1.omo', 20, 90 * lr, 0.0, 0.0, 0.0)
            st = stand.posed('FitGigamacPlatinum%s.omo' % mot, fr, 90 * lr, 14.0 * lr, GD.LIFT, z,
                             scale=DP.STAND_S)
            depth_g = float(np.mean(np.concatenate([it['pos'][:, 2] for it in g])))
            depth_s = float(np.mean(np.concatenate([it['pos'][:, 2] for it in st])))
            v = DP.View(8.0 * lr, 26.0, DP.H / 80.0)
            img, m = v.render(DP.cam_posed(g + st, M))
            base = DP.scene(v, 0.0 if not yaw else None, None, None)
            base[m] = img[m]
            im = Image.fromarray(base)
            label(im, [tag, cam, 'model depth (mean Z): him %.1f, the stand %.1f (%.1f behind)' % (
                depth_g, depth_s, depth_g - depth_s), 'one depth buffer: the nearer hides the farther'], fnt)
            tiles.append(im)
    sheet(tiles, 3, out + 'dspecial_depth.png')


# ------------------------------------------------------------------ down special: the fade
def fade(a, out, fnt):
    from PIL import Image, ImageDraw
    DP.W, DP.H = 200, 230
    body = DP.Rig(a.model, os.path.join(a.fighter, 'motion', 'body', 'main.pac'))
    stand = DP.Rig(os.path.join(a.fighter, 'model', 'platinum', 'c00'), os.path.join(a.fighter, 'motion', 'platinum',
                                                                                       'main.pac'))
    shown = GD.fade_shown()
    tiles = []
    for name, hold, n in (('tap', False, GD.TAP_PULL), ('hold (10-frame pull)', True, GD.HOLD_PULL)):
        last = GD.gust_at(hold) + n - 1
        rem = GD.removal_frame(hold, n)
        mot = 'HoldR' if hold else 'TapR'
        M = DP.cam_mat(0.0, 8.0, (0.0, 20.0, 0.0))
        v = DP.View(8.0, 24.0, DP.H / 62.0)
        g = body.posed('FitLittlemacBodyMainA00Wait1.omo', 20, 90, 0.0, 0.0, 0.0)
        for f in [last, last + 5] + list(range(last + GD.FADE_AFTER, rem + 1)):
            i = f - last - GD.FADE_AFTER
            vis = f < rem and (i < 0 or shown[i])
            items = list(g)
            if vis:
                items += stand.posed('FitGigamacPlatinum%s.omo' % mot, min(f, 59 if not hold else 136), 90, 14.0,
                                     GD.LIFT, 0.0, scale=DP.STAND_S)
            img, m = v.render(DP.cam_posed(items, M))
            base = DP.scene(v, 0.0, None, None)
            base[m] = img[m]
            im = Image.fromarray(base)
            seen = np.mean([1.0 if (j < 0 or (j < len(shown) and shown[j])) else 0.0 for j in range(i - 3, i + 1)]) \
                if i >= 0 else 1.0
            if f >= rem:
                seen = 0.0
            t = ('removed' if f >= rem else 'the pull\'s last' if f == last else 'fade %d / %d' % (i + 1, GD.FADE_FRAMES)
                 if i >= 0 else 'held')
            label(im, ['%s: stand frame %d (his %d)' % (name.split(' ')[0], f, f + 1), t,
                       ('shown' if vis else 'hidden') + (', seen %.2f' % seen if 0 <= i < GD.FADE_FRAMES else '')],
                  fnt)
            d = ImageDraw.Draw(im)
            d.rectangle([10, DP.H - 14, 10 + int((DP.W - 20) * seen), DP.H - 6], fill=(120, 220, 255))
            tiles.append(im)
    sheet(tiles, 10, out + 'dspecial_fade.png')


# ------------------------------------------------------------------ down special: the air slam
def slam(a, out, fnt):
    import gigamac_dspecial_msc_test as T
    from PIL import Image, ImageDraw
    DP.W, DP.H = 300, 300
    body = DP.Rig(a.model, os.path.join(a.fighter, 'motion', 'body', 'main.pac'))
    tiles = []
    kb = {}
    for tag, msc, c, bkb, lbkb in (('v28.2', a.v282[0], a.v282[1], 45, 60), ('v28.3', a.msc, a.c, 70, 85)):
        T.MSC = T.ar.MSC = msc
        s = T.air(c, height=80.0, floor=0.0, vx=0.0)
        rows = DP.record(T, s, 30)
        for w, who in ((135, 'Bowser'), (98, 'Mario')):
            kb[(tag, who)] = (knock(12.0, 75, bkb, w), knock(6.0, 30, lbkb, w))
        for r in [q for q in rows if q['mot'] == 0x28D and 16 <= int(round(q['mf'])) <= 21]:
            v = DP.View(r['x'] + 6.0, r['y'] + 8.0, 5.5)
            g = body.posed('FitLittlemacBodyMainD03SpecialAirLw.omo', r['mf'], 90, r['x'], r['y'], 0.0)
            im = Image.fromarray(DP.scene(v, None, None, g)).convert('RGBA')
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            for bid, b in sorted(r['boxes'].items()):
                p1, p2, rad = DP.box(b, r['x'], r['y'])
                DP.capsule(dr, v, p1, p2, rad, DP.COL_BODY, 60)
            im = Image.alpha_composite(im, ov)
            mf = int(round(r['mf']))
            label(im, ['%s: motion frame %d (move frame %d)' % (tag, mf, mf + 1),
                       'the fist ' + ('behind' if mf < 18 else 'passing' if mf == 18 else 'out (the punch)'),
                       'BOX ON' if r['boxes'] else 'no box'], fnt)
            tiles.append(im)
    tab = Image.new('RGB', (DP.W * 2, DP.H), DP.BG)
    lines = ['knockback at 0 % (tumble over 80)', 'body 12 %, KBG 75 / landing 6 %, KBG 30', '']
    for who in ('Bowser', 'Mario'):
        lines.append('%s: body %.1f -> %.1f' % (who, kb[('v28.2', who)][0], kb[('v28.3', who)][0]))
        lines.append('       landing %.1f -> %.1f' % (kb[('v28.2', who)][1], kb[('v28.3', who)][1]))
    lines += ['', 'BKB: body 45 -> 70, landing 60 -> 85']
    label(tab, lines, fnt)
    sheet(tiles, 6, out + 'dspecial_slam.png')
    tab.save(out + 'dspecial_slam_kb.png')
    print(out + 'dspecial_slam_kb.png')
    return kb


def knock(d, kbg, bkb, w, p0=0.0):
    p = p0 + d
    return ((p / 10.0 + p * d / 20.0) * 200.0 / (w + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    for o in ('--msc', '--c', '--fighter', '--fighter282', '--model', '--common-fx', '--shot'):
        ap.add_argument(o, required=True)
    ap.add_argument('--v282', nargs=2, required=True)
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fnt = DP.font(12)
    out = os.path.join(a.out, 'GigaMac_v28.3_')
    body = DP.Rig(a.model, os.path.join(a.fighter, 'motion', 'body', 'main.pac'))
    jobs = dict(angles=lambda: angles(a, body, out, fnt), wave_box=lambda: wave_box(a, body, out, fnt),
                wave_fx=lambda: wave_fx(a, body, out, fnt), depth=lambda: depth(a, out, fnt),
                fade=lambda: fade(a, out, fnt), slam=lambda: slam(a, out, fnt))
    for k, f in jobs.items():
        if not a.only or k in a.only:
            f()


if __name__ == '__main__':
    main()
