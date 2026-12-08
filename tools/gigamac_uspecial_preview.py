#!/usr/bin/env python3
"""Giga Mac v27's up special (fighters/gigamac/README.md "GigaMac v27"; v28: "GigaMac v28") as preview stills, in the style of
tools/gigamac_dspecial_preview.py: his model posed by the new motions at the frames his compiled MSC plays them, the
shockwave's boxes and area, the pulled fighter, the grab box, the hold and the finisher's hits.

  python3 tools/gigamac_uspecial_preview.py OUT_DIR --msc gigamac.mscsb --fighter OUT_FIGHTER --model BODY_MODEL_DIR \
      [--tag v27] [--c GIGAMAC_C] [--v27 V27.mscsb V27.c]

  --fighter: tools/gigamac_up_special.py's output (motion/body/main.pac)
  --model:   his body model (model/body/c00)
  writes OUT_DIR/GigaMac_<tag>_uspecial_poses.png (the four motions' key frames: the squat, the blend, the lunge, the
  arms closed; the hold loop; the finisher's release and launch; the weak throw), _shockwave.png (move frame 1 on the
  ground: the two boxes, the area, a fighter ahead and one behind; then move frame 2: both targets), _pull.png (a fighter
  ahead pulled in: motion frames 6 / 12 / 15 / 18, the grab box on 18), _turn.png (one behind only: he turns, the leap
  and the box mirrored), _hold.png (the hold in the air: ThrownN, where the held fighter is, in front of his arm),
  _finisher.png (the landing: the victim put 14 ahead, the bury boxes on frames 2 - 6, the launch's on 12)
  v28: _hold.png his pose through the hold (the lead-in from the grab point, the loop) with the held fighter's box on
  his down fist, both facings (v27's place outlined); _link.png the shockwave into the grab as the game plays the hit
  (hit, hitlag, the 120-degree launch, the pull, the catch); _angles.png (with --v27) the three leaps' paths, v27 and
  v28 (x 1.2 reach), the box's end and the peak marked; the finisher's last panel its end (actionable, frame 30)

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
    ap.add_argument('--v27', nargs=2, help='v27\'s mscsb and gigamac.c (the angles\' v27 paths)')
    ap.add_argument('--v281', nargs=2, help='(v28.2) v28.1\'s mscsb and gigamac.c (_floors: the finisher then and now)')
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
                          (0x275, 0, 'hold 0: the lead-in (ThrowN at the grab point)'),
                          (0x275, 4, 'hold 4: the loop (AttackAirLw 10), on the fist'),
                          (0x275, 8, 'hold 8 (AttackAirLw 14), on the fist'),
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
    grid(poses, 5).save(pre + 'poses.png')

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
    for mot, fr, t in ((0x275, 4, 'the hold (0x275, the loop 4 - 11): the held fighter on ThrowN (v28: the fist)'),
                       (0x275, 8, 'the hold, the loop\'s far frame (AttackAirLw 14)')):
        def ex(dr, mot=mot, fr=fr):
            tx, ty = thrown_world(body, mot, fr, 0.0, 0.0, 1.0)
            DP.dummy(dr, vh, tx, ty, (240, 200, 90), 'held (Thrown, rate 0)', fnt)
        shots.append(panel(body, mot, fr, 0.0, 0.0, 1.0, vh, floor=None, extra=ex, title=t, fnt=fnt))
    for fr, t, boxes, col in ((3, 'finisher frames 2 - 6: the bury (Effect 0xB, Part 0); the victim put 14 ahead',
                               'bury', COL_BURY),
                              (12, 'finisher frames 12 - 13: the launch (45 deg, KBG %d, BKB %d, KB weight 100; Part '
                                   '1; v28.2: 1.5 x, + the low box)' % (UP.LAUNCH['KBG'], UP.LAUNCH['BKB']),
                               'launch', COL_LAUNCH)):
        def ex(dr, col=col):
            bx = [(UP.HIT_Y, z, UP.HIT_R) for z in UP.HIT_Z] if col == COL_BURY else \
                [(y, z, r) for _i, y, z, r in UP.launch_boxes()]
            for y, z, r in bx:
                DP.capsule(dr, vh, (z * S, y * S), (z * S, y * S), r * S, col)
            DP.dummy(dr, vh, UP_BURY_X, -6.0 if col == COL_BURY else 0.0, (240, 200, 90),
                     'buried' if col == COL_BURY else 'launched', fnt)
        shots.append(panel(body, 0x281, fr, 0.0, 0.0, 1.0, vh, extra=ex, title=t, fnt=fnt))
    shots.append(panel(body, 0x281, 30, 0.0, 0.0, 1.0, vh, title='v28 finisher frame 30: actionable (end lag 16: frames '
                       '14 - 29)', fnt=fnt))
    grid(shots, 2).save(pre + 'finisher.png')
    v28_stills(a, body, pre, fnt, big)
    floors_still(a, body, pre, fnt)
    for f in sorted(os.listdir(a.out)):
        if f.startswith('GigaMac_%s_uspecial_' % a.tag):
            print(os.path.join(a.out, f))


UP_BURY_X = 14.0      # gigamac.c gm_uh_bury_x()


def hold_still(body, pre, fnt):
    """v28: his pose through 0x275 (the lead-in, the loop) with the held fighter's box on ThrowN (its feet: the
    body centred on his forearm and glove), facing right and left; v27's ThrowN (0, -2, 12) outlined"""
    shots = []
    for lr in (1.0, -1.0):
        for fr, t in ((0, 'the catch: lead-in 0 (the grab point)'), (2, 'lead-in 2'), (4, 'the loop 4 (AttackAirLw 10)'),
                      (6, 'loop 6 (12)'), (8, 'loop 8 (14: the pump\'s bottom)'), (10, 'loop 10 (12)')):
            vh = DP.View(0.0, 2.0, 5.5)

            def ex(dr, fr=fr, lr=lr, vh=vh):
                tx, ty = thrown_world(body, 0x275, fr, 0.0, 0.0, lr)
                if fr >= UP.HOLD_IN:
                    ox, oy = vh.px(lr * 12.0 * S, -2.0 * S)
                    s = vh.ppu
                    dr.rectangle([ox - 4.5 * s, oy - 15 * s, ox + 4.5 * s, oy], outline=(150, 150, 160, 200), width=1)
                    dr.text((ox - 20, oy + 3), 'v27 (beside his legs)', fill=(150, 150, 160, 230), font=fnt)
                DP.dummy(dr, vh, tx, ty, (240, 200, 90), '', fnt)
                o = body.cache.get('FitLittlemacBodyMain%s.omo' % MOT[0x275])
                w = omo.world(o, body.bones, fr)
                g = np.array(w[UP.HOLD_BONE]) @ np.array(list(UP.HOLD_CENTRE) + [1.0])
                gx, gy = vh.px(lr * g[2] * S, g[1] * S)
                dr.ellipse([gx - 4, gy - 4, gx + 4, gy + 4], outline=(255, 80, 80, 255), width=2)
            t2 = '%s %s' % ('facing right:' if lr > 0 else 'facing left:', t)
            shots.append(panel(body, 0x275, fr, 0.0, 0.0, lr, vh, floor=None, extra=ex, title=t2, fnt=fnt))
    grid(shots, 6).save(pre + 'hold.png')


def link_still(a, body, pre, fnt):
    """v28: the shockwave into the grab (gigamac_uspecial_msc_test.timeline: the game's hit, hitlag, the launch, the
    pull, the catch), a fighter 20 ahead"""
    import gigamac_specials_msc_test as sp
    import gigamac_uspecial_msc_test as T
    sp.MSC = a.msc
    s, rows = T.timeline(a.c)
    h = T.hitlag(4.0)
    pick = [(1, 'move 1: the hit (4 %, its effect and sound; dust at -14 / 0 / +14: marked)'),
            (4, 'move 4: hitlag (%d frames: both frozen)' % h), (12, 'move 12: the 120-degree launch (toward him)'),
            (20, 'move 20: the pull (motion 12)'), (24, 'move 24: the take-off, carried along'),
            (rows[-1]['f'], 'move %d: caught (0x15F, motion 18: the box\'s first frame)' % rows[-1]['f'])]
    shots = []
    for f, t in pick:
        r = next(r for r in rows if r['f'] == f)
        vv = DP.View(r['x'] + 6.0, r['y'] + 7.0, 4.2)
        if r.get('st') == 0x15f:
            mot, mf = 0x275, 0
        else:
            mot, mf = 0x279, r['mf']

        def ex(dr, r=r, f=f, vv=vv):
            ox, oy = r['v'][0], r['v'][1]
            if f == 1:
                for b in [b for _t, b in s.atk if b[0] == 0x272c]:
                    p1, p2, rad = DP.box(b, r['x'], r['y'])
                    DP.capsule(dr, vv, p1, p2, rad, COL_WAVE, alpha=35)
                for dx in (-14.0, 0.0, 14.0):
                    px, py = vv.px(r['x'] + dx, r['y'])
                    dr.polygon([(px - 8, py), (px, py - 9), (px + 8, py)], outline=(200, 170, 120, 255))
            DP.dummy(dr, vv, ox, oy, (255, 120, 120) if r['hitlag'] or f == 1 else (240, 240, 240),
                     'hitstun %.0f%s' % (r['stun'], ' (hitlag)' if r['hitlag'] else ''), fnt)
            if f == 1:
                px, py = vv.px(ox, oy + 7.0)
                dr.ellipse([px - 10, py - 10, px + 10, py + 10], outline=(255, 255, 120, 255), width=3)
            if r['w']:
                gx, gy = vv.px(r['x'] + 13.0, r['y'] + 2.7)
                dr.line([gx - 6, gy, gx + 6, gy], fill=(255, 255, 255, 255), width=1)
                dr.line([gx, gy - 6, gx, gy + 6], fill=(255, 255, 255, 255), width=1)
        shots.append(panel(body, mot, mf, r['x'], r['y'], 1.0, vv, extra=ex, title=t, fnt=fnt))
    grid(shots, 3).save(pre + 'link.png')


def angles_still(a, body, pre, fnt):
    """v28: the three leaps' paths (whiffed, from the ground), v27 grey and v28 coloured; the box's end (motion 25)
    and the peak marked; his v28 pose at the peak"""
    import gigamac_specials_msc_test as sp
    import gigamac_uspecial_msc_test as T
    from PIL import Image, ImageDraw

    def path(msc, c, stick):
        sp.MSC = msc
        s = T.ustart(c)
        out = []
        while len(out) < 200 and s.G('global4') == 0x162:
            r = s.ustep(stick=stick if not any(q['sit'] == 2 for q in out) else (0.0, 0.0))
            out.append(r)
        return out
    shots = []
    for name, st28, st27 in (('high: up (60)', (0.0, 1.0), (0.0, 1.0)), ('mid: neutral / forward / back (45)',
                                                                         (0.0, 0.0), (0.0, 0.0)),
                             ('low: down (32; v27 forward)', (0.0, -1.0), (1.0, 0.0))):
        p28 = path(a.msc, a.c, st28)
        p27 = path(a.v27[0], a.v27[1], st27) if a.v27 else []
        pk = max(range(len(p28)), key=lambda i: p28[i]['y'])
        vv = DP.View(32.0, 14.0, 4.4)

        def ex(dr, p28=p28, p27=p27, vv=vv):
            for pp, col, w in ((p27, (150, 150, 160, 255), 2), (p28, (90, 220, 255, 255), 3)):
                if not pp:
                    continue
                pts = [vv.px(r['x'], r['y']) for r in pp]
                dr.line(pts, fill=col, width=w)
                for r in pp:
                    if r['mot'] == 0x279 and abs(r['mf'] - (UP.GRAB_OFF - 1)) < 1e-6:
                        x, y = vv.px(r['x'], r['y'])
                        dr.rectangle([x - 4, y - 4, x + 4, y + 4], outline=col, width=2)
                q = max(pp, key=lambda r: r['y'])
                x, y = vv.px(q['x'], q['y'])
                dr.ellipse([x - 4, y - 4, x + 4, y + 4], outline=col, width=2)
                x, y = vv.px(pp[-1]['x'], pp[-1]['y'])
                dr.line([x, y - 6, x, y + 6], fill=col, width=2)
            dr.text((10, 26), 'grey v27, blue v28 (x 1.2): square box end, circle peak, tick landing',
                    fill=(220, 220, 230, 255), font=fnt)
        r = p28[pk]
        shots.append(panel(body, 0x279, r['mf'], r['x'], r['y'], 1.0, vv, extra=ex, title=name, fnt=fnt))
    grid(shots, 3).save(pre + 'angles.png')


def v28_stills(a, body, pre, fnt, big):
    hold_still(body, pre, fnt)
    link_still(a, body, pre, fnt)
    angles_still(a, body, pre, fnt)


def floors_still(a, body, pre, fnt):
    """v28.2: _floors.png: the finisher's bury and launch on each floor (the stage, a platform's middle, its end 8 ahead,
    the ledge 6 ahead), the victim light and doing nothing (v28.1's worst case), in tools/gigamac_uspecial_msc_test.py's
    hit model (section A: FSim, fin_case): his pose and the launch's boxes on its first frame, the victim's place from
    the release to then (its trail) and on the launch's frame; v28.1 (--v281) beside v28.2"""
    import gigamac_specials_msc_test as sp
    import gigamac_uspecial_msc_test as T
    vers = [('v28.2', a.msc, a.c, True)]          # (not sp.MSC: _angles leaves v27's there)
    if a.v281:
        vers.insert(0, ('v28.1', a.v281[0], a.v281[1], False))
    shots = []
    for st in ('the stage', 'a platform (its middle, 27 up)', 'a platform\'s end (8 ahead)', 'the ledge (6 ahead)'):
        fl, segs = T.STAGES[st]
        for name, msc, c, new in vers:
            f, rows = T.fin_case(msc, c, st, new_boxes=new)
            b, l = T.fin_hits(f)
            hit = f.fin['parts'].get((1, 1))
            lf = hit[1] if hit else UP.LAUNCH_ON - 1
            at = [r for r in rows if r[0] >= UP.RELEASE_AT - 1 and r[0] <= lf]
            vic = [r for r in rows if r[0] == lf]
            vx, vy = (vic[0][3], fl + vic[0][4]) if vic else (at[-1][3], fl + at[-1][4])
            v = DP.View(12.0, fl + 2.0, 6.0)
            launch = [(y, z, r) for _i, y, z, r in (UP.launch_boxes() if new else
                                                     [(i, UP.HIT_Y, z, UP.HIT_R) for i, z in enumerate(UP.HIT_Z)])]

            def ex(dr, at=at, vx=vx, vy=vy, launch=launch, fl=fl, segs=segs, l=l, b=b):
                for x0, y0, x1, y1 in segs:
                    p0, p1 = v.px(x0, y0), v.px(x1, y1)
                    dr.line([p0, p1], fill=(120, 200, 110, 255), width=3)
                for y, z, r in launch:
                    DP.capsule(dr, v, (z * S, fl + y * S), (z * S, fl + y * S), r * S, COL_LAUNCH)
                pts = [v.px(r[3], fl + r[4]) for r in at]
                if len(pts) > 1:
                    dr.line(pts, fill=(255, 230, 90, 160), width=1)
                DP.dummy(dr, v, vx, vy, (120, 230, 120) if l else (240, 90, 90),
                         'launched' if l else ('missed (%s)' % ('buried, then free' if b else 'fell')), fnt)
            t = '%s, %s: %s' % (name, st, 'bury + launch connect' if l else 'the launch MISSES')
            shots.append(panel(body, 0x281, max(lf - 1, 0), 0.0, fl, 1.0, v, floor=None, extra=ex, title=t, fnt=fnt))
    grid(shots, len(vers)).save(pre + 'floors.png')

if __name__ == '__main__':
    main()
