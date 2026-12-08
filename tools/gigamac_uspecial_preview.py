#!/usr/bin/env python3
"""Giga Mac v27's up special (fighters/gigamac/README.md "GigaMac v27") as preview stills, in the style of
tools/gigamac_dspecial_preview.py: his model posed by the new motions at the frames his compiled MSC plays them, the
shockwave's boxes and area, the pulled fighter, the grab box, the hold and the finisher's hits.

  python3 tools/gigamac_uspecial_preview.py OUT_DIR --msc gigamac.mscsb --fighter OUT_FIGHTER --model BODY_MODEL_DIR \
      [--tag v27] [--c GIGAMAC_C]

  --fighter: tools/gigamac_up_special.py's output (motion/body/main.pac)
  --model:   his body model (model/body/c00)
  writes OUT_DIR/GigaMac_<tag>_uspecial_poses.png (the four motions' key frames: the squat, the blend, the lunge, the
  arms closed; the hold loop; the finisher's release and launch; the weak throw), _shockwave.png (move frame 1 on the
  ground: the two boxes, the area, a fighter ahead and one behind; then move frame 2: both targets), _pull.png (a fighter
  ahead pulled in: motion frames 6 / 12 / 15 / 18, the grab box on 18), _turn.png (one behind only: he turns, the leap
  and the box mirrored), _hold.png (the hold in the air: ThrownN, where the held fighter is, in front of his arm),
  _finisher.png (the landing: the victim put 14 ahead, the bury boxes on frames 2 - 6, the launch's on 12)

What is exact and what is drawn: the timeline (status, motion frame, his position and facing, the fighters' positions
as the MSC writes them, the shockwave's AttackModule boxes) is the mscsb run in tools/gigamac_uspecial_msc_test.py's
simulator (the game's hits and the fighters' own motion played there); his model posed by the built main.pac (TransN's
travel taken out, as the game's MSC moves him); the grab box and the finisher's hits are the game scripts' (tools/
gigamac_up_special.py's numbers), drawn on bone 0 at his model scale; the dummies are boxes at the written places; the
effects (dust, shockwave, crack) are marked, not drawn.
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import gigamac_dspecial_preview as DP  # noqa: E402
import gigamac_up_special as UP  # noqa: E402
import omo  # noqa: E402

MOT = {0x279: 'D02SpecialHiStart', 0x275: 'D02SpecialHi', 0x281: 'D02SpecialAirHiStart', 0x291: 'D03SpecialAirLwHit'}
COL_WAVE, COL_GRAB, COL_BURY, COL_LAUNCH, COL_AREA = (255, 150, 60), (90, 200, 255), (200, 140, 80), (255, 80, 80), \
    (235, 80, 235)
S = DP.SCALE


def sim(msc, c):
    import gigamac_specials_msc_test as sp
    import gigamac_uspecial_msc_test as T
    sp.MSC = msc
    out = {}
    s = T.ustart(c, vics={1: T.fighter(22.0), 2: T.fighter(-18.0, st=0x1b)})
    rows = [snap(s, None)]
    for r in T.urun(s, 40, until=lambda s, r: s.G('global4') == 0x15f):
        rows.append(snap(s, r))
    out['pull'] = rows
    s = T.ustart(c, vics={1: T.fighter(-20.0)})
    rows = [snap(s, None)]
    for r in T.urun(s, 40, until=lambda s, r: s.G('global4') == 0x15f):
        rows.append(snap(s, r))
    out['turn'] = rows
    return out


def snap(s, r):
    return dict(mot=(r['mot'] if r else s.motion), mf=(r['mf'] if r else s.mframe), x=(r['x'] if r else s.x), y=(r['y'] if r else s.y),
                lr=s.lr, st=s.G('global4'), v={k: (o['x'], o['y'], o['st'], o['stun']) for k, o in s.vics.items()},
                boxes=[a for _t, a in s.atk if a[0] == 0x272c], post=list(s.post), t=len(s.trace))


def label(dr, x, y, text, fnt, col=(220, 220, 230)):
    dr.text((x, y), text, fill=col + (255,), font=fnt)


def panel(body, mot, fr, x, y, lr, v, floor=0.0, extra=None, title='', fnt=None):
    from PIL import Image, ImageDraw
    g = body.posed('FitLittlemacBodyMain%s.omo' % MOT[mot], fr, 90 * lr, x, y, 0.0)
    img = Image.fromarray(DP.scene(v, floor, None, g)).convert('RGBA')
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    if extra:
        extra(dr)
    img = Image.alpha_composite(img, ov)
    ImageDraw.Draw(img).text((10, 8), title, fill=(235, 235, 240, 255), font=fnt)
    return img


def grid(panels, cols):
    from PIL import Image
    w, h = panels[0].size
    rows = (len(panels) + cols - 1) // cols
    out = Image.new('RGB', (w * cols, h * rows), DP.BG)
    for i, p in enumerate(panels):
        out.paste(p.convert('RGB'), ((i % cols) * w, (i // cols) * h))
    return out


def thrown_world(body, mot, fr, x, y, lr):
    o = body.cache.get(MOT[mot]) or omo.Omo(body.pac['FitLittlemacBodyMain%s.omo' % MOT[mot]])
    w = omo.world(o, body.bones, int(fr))
    p = np.array(w['ThrowN'])[:3, 3]
    return x + lr * p[2] * S, y + p[1] * S


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    ap.add_argument('--msc', required=True)
    ap.add_argument('--fighter', required=True)
    ap.add_argument('--model', required=True)
    ap.add_argument('--tag', default='v27')
    ap.add_argument('--c', default=os.path.join(os.path.dirname(HERE), 'fighters', 'gigamac', 'gigamac.c'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    DP.W, DP.H = 480, 360
    fnt, big = DP.font(12), DP.font(14)
    body = DP.Rig(a.model, os.path.join(a.fighter, 'motion', 'body', 'main.pac'))
    data = sim(a.msc, a.c)
    pre = os.path.join(a.out, 'GigaMac_%s_uspecial_' % a.tag)
    v = DP.View(0.0, 16.0, 6.0)

    # ---- the poses
    def thrown_mark(mot, fr):
        def f(dr):
            px, py = v.px(*thrown_world(body, mot, fr, 0.0, 0.0, 1.0))
            dr.ellipse([px - 5, py - 5, px + 5, py + 5], outline=(255, 230, 90, 255), width=2)
            dr.text((px + 7, py - 6), 'ThrowN (the held fighter)', fill=(255, 230, 90, 255), font=fnt)
        return f
    poses = []
    for mot, fr, what in ((0x279, 0, 'leap 0: JumpSquat 0'), (0x279, 13, 'leap 13: JumpSquat 13 (take-off next)'),
                          (0x279, 15, 'leap 15: the blend (CatchDash 5, 50 %)'),
                          (0x279, 18, 'leap 18: CatchDash 8, the grab box on'),
                          (0x279, 22, 'leap 22: CatchDash 12, reaching'),
                          (0x279, 25, 'leap 25: CatchDash 15, arms closed (box off after)'),
                          (0x275, 0, 'hold 0 (AttackAirLw 10)'), (0x275, 4, 'hold 4 (AttackAirLw 14)'),
                          (0x281, 1, 'finisher 1: the release (LandingAirLw)'),
                          (0x281, 12, 'finisher 12: the launch'), (0x291, 0, 'weak throw 0 (ThrowF, ThrowN from '
                                                                            'the hold\'s)'),
                          (0x291, 17, 'weak throw 17: the release')):
        ex = thrown_mark(mot, fr) if mot != 0x279 else None
        if mot == 0x279 and UP.GRAB_ON <= fr < UP.GRAB_OFF:
            def ex(dr):
                DP.capsule(dr, v, (UP.GRAB_Z0 * S, UP.GRAB_Y * S), (UP.GRAB_Z1 * S, UP.GRAB_Y * S), UP.GRAB_R * S,
                           COL_GRAB)
        poses.append(panel(body, mot, fr, 0.0, 0.0, 1.0, v, extra=ex, title=what, fnt=big))
    grid(poses, 4).save(pre + 'poses.png')

    # ---- the shockwave (move frame 1, 2)
    rows = data['pull']
    vw = DP.View(0.0, 14.0, 5.2)
    shots = []
    for k, what in ((0, 'move frame 1: the shockwave (ids 0 / 1, 120 deg toward him, 2 frames)'),
                    (1, 'move frame 2: the one in hitstun pulled; the shield not')):
        r = rows[k]

        def ex(dr, r=r, k=k):
            x0, y0 = vw.px(r['x'] - 30.0, r['y'] + 22.0)
            x1, y1 = vw.px(r['x'] + 30.0, r['y'] - 8.0)
            dr.rectangle([x0, y0, x1, y1], outline=COL_AREA + (200,), width=1)
            dr.text((x0 + 3, y0 + 2), 'the targets\' area (30 each way, -8 to 22 up)', fill=COL_AREA + (230,), font=fnt)
            if k == 0:
                for b in r['boxes']:
                    p1, p2, rad = DP.box(b, r['x'], r['y'])
                    DP.capsule(dr, vw, p1, p2, rad, COL_WAVE)
                px, py = vw.px(r['x'], r['y'])
                dr.text((px - 70, py + 8), 'dust / shockwave / crack (effects)', fill=COL_WAVE + (255,), font=fnt)
            for sl, (ox, oy, st, stun) in r['v'].items():
                col = (120, 120, 255) if st == 0x1b else (240, 240, 240)
                DP.dummy(dr, vw, ox, oy, col, '%d: %s' % (sl, 'shield' if st == 0x1b else ('hitstun %d' % stun if stun
                                                                                           else 'standing')), fnt)
        shots.append(panel(body, r['mot'], r['mf'], r['x'], r['y'], r['lr'], vw, extra=ex, title=what, fnt=fnt))
    grid(shots, 2).save(pre + 'shockwave.png')

    # ---- the pull and the catch; the turn
    for key, name in (('pull', 'pull'), ('turn', 'turn')):
        rows = data[key]
        shots = []
        for want in (6, 12, 15, 18):
            r = next(r for r in rows if r['mot'] == 0x279 and int(round(r['mf'])) == want)
            vv = DP.View(r['x'] + 8.0 * r['lr'], r['y'] + 6.0, 5.0)

            def ex(dr, r=r, vv=vv, want=want):
                if UP.GRAB_ON <= want < UP.GRAB_OFF:
                    lr = r['lr']
                    DP.capsule(dr, vv, (r['x'] + lr * UP.GRAB_Z0 * S, r['y'] + UP.GRAB_Y * S),
                               (r['x'] + lr * UP.GRAB_Z1 * S, r['y'] + UP.GRAB_Y * S), UP.GRAB_R * S, COL_GRAB)
                gx, gy = vv.px(r['x'] + r['lr'] * 13.0, r['y'] - 2.0)
                dr.line([gx - 6, gy, gx + 6, gy], fill=(255, 255, 255, 255), width=1)
                dr.line([gx, gy - 6, gx, gy + 6], fill=(255, 255, 255, 255), width=1)
                for sl, (ox, oy, st, stun) in r['v'].items():
                    col = (120, 120, 255) if st == 0x1b else (240, 240, 240)
                    DP.dummy(dr, vv, ox, oy, col, '%d: hitstun %d' % (sl, stun) if st != 0x1b else '%d: shield' % sl,
                             fnt)
            t = ('motion %d: %s' % (want, 'the grab box (CatchDash 8 - 15); + his grab point' if want >= UP.GRAB_ON
                                    else 'the pull toward his grab point (+)'))
            if key == 'turn' and want == 6:
                t = 'one hit behind only: he turned on move frame 2 (motion %d)' % want
            shots.append(panel(body, 0x279, r['mf'], r['x'], r['y'], r['lr'], vv, extra=ex, title=t, fnt=fnt))
        grid(shots, 2).save(pre + name + '.png')

    # ---- the hold and the finisher
    vh = DP.View(6.0, 6.0, 6.0)
    shots = []
    for mot, fr, t in ((0x275, 0, 'the hold (0x275 looped): the held fighter on ThrowN'),
                       (0x275, 4, 'the hold, the loop\'s far frame')):
        def ex(dr, mot=mot, fr=fr):
            tx, ty = thrown_world(body, mot, fr, 0.0, 0.0, 1.0)
            DP.dummy(dr, vh, tx, ty - 6.0, (240, 200, 90), 'held (Thrown, rate 0)', fnt)
        shots.append(panel(body, mot, fr, 0.0, 0.0, 1.0, vh, floor=None, extra=ex, title=t, fnt=fnt))
    for fr, t, boxes, col in ((3, 'finisher frames 2 - 6: the bury (Effect 0xB, Part 0); the victim put 14 ahead',
                               'bury', COL_BURY),
                              (12, 'finisher frames 12 - 13: the launch (45 deg, KBG 40, BKB 72, KB weight 100; Part 1)',
                               'launch', COL_LAUNCH)):
        def ex(dr, col=col):
            for z in UP.HIT_Z:
                DP.capsule(dr, vh, (z * S, UP.HIT_Y * S), (z * S, UP.HIT_Y * S), UP.HIT_R * S, col)
            DP.dummy(dr, vh, UP_BURY_X, -6.0 if col == COL_BURY else 0.0, (240, 200, 90),
                     'buried' if col == COL_BURY else 'launched', fnt)
        shots.append(panel(body, 0x281, fr, 0.0, 0.0, 1.0, vh, extra=ex, title=t, fnt=fnt))
    grid(shots, 2).save(pre + 'finisher.png')
    for f in sorted(os.listdir(a.out)):
        if f.startswith('GigaMac_%s_uspecial_' % a.tag):
            print(os.path.join(a.out, f))


UP_BURY_X = 14.0      # gigamac.c gm_uh_bury_x()

if __name__ == '__main__':
    main()
