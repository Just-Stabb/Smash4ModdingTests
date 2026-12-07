#!/usr/bin/env python3
"""Giga Mac's down special (fighters/gigamac/README.md "GigaMac v23"): the stand Giga Mac Platinum's pulls and the air
slam as an animated preview, in the style of tools/gigamac_nspecial_preview.py: his model and the stand's posed frame by
frame as his compiled MSC plays the move, the pull area, the pulls and the hitboxes.

  python3 tools/gigamac_dspecial_preview.py OUT_DIR --msc gigamac.mscsb --fighter OUT_FIGHTER --model BODY_MODEL_DIR
      [--tag v23] [--no-mp4] [--c GIGAMAC_C]

  --fighter: tools/gigamac_down_special.py's fighter folder (motion/body/main.pac, motion/platinum/main.pac,
             model/platinum/c00)
  --model:   his body model (model/body/c00)
  writes OUT_DIR/GigaMac_<tag>_dspecial_preview.mp4 (ffmpeg) and stills: _tap_pull (the tap's pull), _hold_pull (the
  held pull), _stand (the stand out, close), _slam_fall (the body hit in the fall), _slam_landing (the landing hit)

What is exact and what is drawn:
- The timeline (status, motion and its frame, his position, the stand's place / mode / motion frame, every pulled
  fighter's position as the MSC writes it, SLOT_FACE, DamageFly writes, every hitbox) is the mscsb run frame by frame in
  tools/gigamac_dspecial_msc_test.py's simulator (the status flow and kinetics mocked).
- The models are his c00 and the stand's (model/platinum/c00) posed by their main.pac motions at those frames (TransN's
  X / Z, a motion's own travel, taken out: his MSC moves him), seen from the side camera; the stand is drawn at 55 % over the stage (its textures' alpha, src / dst blending in game),
  behind him in depth (Z -6). Both at his model scale (1.09: the article's own scale in game is not confirmed).
- The pull area is the MSC's (gm_pl_in: the capsule 12 behind to 64 ahead of the stand, 24 up, radius 26 + 2), drawn on
  the stand's hit frames (its ACMD hitbox is the same capsule); the pull point (12 ahead of the stand) is marked.
- The dummies are boxes at the places the MSC writes; how the game moves them between writes (their own status) is not
  drawn. The body hit / landing hit are drawn as their AttackModule capsules; whom they hit is not simulated.
- No effects are drawn (the flash, wind and landing smoke of the scripts): the effects preview tool is the nspecial one.
"""
import argparse
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import nud_preview as NP  # noqa: E402
import omo  # noqa: E402

SCALE = 1.09
W, H = 960, 400
BG = (22, 24, 32)
COL_AREA, COL_BODY, COL_LAND, COL_POINT = (235, 80, 235), (250, 215, 60), (255, 140, 60), (255, 255, 255)
STAND_ALPHA, STAND_Z = 0.55, -6.0
BODY_MOT = {0x285: 'D03SpecialLw', 0x289: 'D03SpecialLwHit', 0x28D: 'D03SpecialAirLw', 0x197: 'A00Wait1'}
WAIT_ST = 0xA6                     # the simulator's Wait (his idle status; motion 0x197)


def font(size):
    from PIL import ImageFont
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


class Rig:
    """a model and its main.pac"""
    def __init__(self, model_dir, pac):
        self.items, self.bones, self.bind = NP.load(model_dir)
        self.pac = dict(omo.pac_read(pac))
        self.cache = {}

    def posed(self, name, fr, yaw, x, y, z):
        o = self.cache.get(name)
        if o is None:
            o = self.cache[name] = omo.Omo(self.pac[name])
        w = {n: np.array(m, float) for n, m in omo.world(o, self.bones, int(min(max(round(fr), 0), o.frames - 1))).items()}
        tx, tz = w['TransN'][0, 3], w['TransN'][2, 3]          # the motion's own travel: not drawn (as the nspecial
        skin = []                                               # preview: his MSC moves him)
        for i, (n, _p, _h) in enumerate(self.bones):
            m = np.array(w[n], float)
            m[0, 3] -= tx
            m[2, 3] -= tz
            skin.append(m @ np.linalg.inv(self.bind[i]))
        p = []
        for it in self.items:
            P = np.c_[it['pos'], np.ones(len(it['pos']))]
            Nn = np.c_[it['nrm'], np.zeros(len(it['pos']))]
            pos, nrm = np.zeros((len(P), 3)), np.zeros((len(P), 3))
            for j in range(it['bi'].shape[1]):
                for b in np.unique(it['bi'][:, j]):
                    sel = it['bi'][:, j] == b
                    pos[sel] += it['bw'][sel, j:j + 1] * (skin[b] @ P[sel].T).T[:, :3]
                    nrm[sel] += it['bw'][sel, j:j + 1] * (skin[b] @ Nn[sel].T).T[:, :3]
            t = np.maximum(it['bw'].sum(1), 1e-6)[:, None]
            p.append(dict(it, pos=pos / t, nrm=nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)))
        th = math.radians(yaw)
        R = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
        return [dict(it, pos=(it['pos'] @ R.T) * SCALE + np.array([x, y, z]), nrm=it['nrm'] @ R.T) for it in p]


class View:
    def __init__(self, cx, cy, ppu):
        self.cx, self.cy, self.ppu = cx, cy, ppu
        self.span = max(W, H) / ppu

    def px(self, x, y):
        return (x - self.cx) * self.ppu + W / 2, (self.cy - y) * self.ppu + H / 2

    def render(self, posed):
        """the models drawn (BG elsewhere) -> (rgb [H, W], mask)"""
        size = max(W, H)
        img = NP.draw(posed, size, (self.cx, self.cy, self.span))
        top = (size - H) // 2
        img = img[top:top + H, :W]
        return img, np.any(img != np.array(NP.BG, np.uint8), axis=2)


def scene(v, floor, stand, giga):
    base = np.zeros((H, W, 3)) + np.array(BG, float)
    for gx in range(int((v.cx - W / 2 / v.ppu) // 10) * 10, int(v.cx + W / 2 / v.ppu) + 10, 10):
        px = int(v.px(gx, 0)[0])
        if 0 <= px < W:
            base[:, px] = base[:, px] * 0.6 + 0.4 * np.array((40, 44, 58))
    if floor is not None:
        py = int(v.px(0, floor)[1])
        if 0 <= py < H:
            base[py:, :] = (34, 38, 30)
            base[py:py + 2, :] = (120, 200, 110)
    if stand:
        img, m = v.render(stand)
        base[m] = base[m] * (1 - STAND_ALPHA) + img[m] * STAND_ALPHA
    if giga:
        img, m = v.render(giga)
        base[m] = img[m]
    return base.astype(np.uint8)


def capsule(dr, v, p1, p2, r, col, alpha=70):
    (x1, y1), (x2, y2) = v.px(*p1), v.px(*p2)
    rr = r * v.ppu
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    if L > 0.5:
        nx, ny = -dy / L * rr, dx / L * rr
        dr.polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)],
                   fill=col + (alpha,))
        dr.line([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny)], fill=col + (235,), width=2)
        dr.line([(x1 - nx, y1 - ny), (x2 - nx, y2 - ny)], fill=col + (235,), width=2)
    for cx, cy in ((x1, y1), (x2, y2)) if L > 0.5 else ((x1, y1),):
        dr.pieslice([cx - rr, cy - rr, cx + rr, cy + rr], 0, 360, fill=col + (alpha,))
        dr.arc([cx - rr, cy - rr, cx + rr, cy + rr], 0, 360, fill=col + (235,), width=2)


def f32(a, k):
    import struct
    return struct.unpack('>f', struct.pack('>I', a[k] & 0xFFFFFFFF))[0]


def box(a, x, y):
    """an AttackModule(0x272c) record on bone 0 -> (p1, p2, r) on screen axes (his facing right)"""
    y1, z1, y2, z2 = f32(a, 11), f32(a, 12), f32(a, 42), f32(a, 43)
    return (x + z1 * SCALE, y + y1 * SCALE), (x + z2 * SCALE, y + y2 * SCALE), f32(a, 9) * SCALE


def dummy(dr, v, x, y, col, label, fnt, face=None, row=0):
    px, py = v.px(x, y)
    s = v.ppu
    dr.rounded_rectangle([px - 4.5 * s, py - 15 * s, px + 4.5 * s, py], radius=int(3 * s), fill=col + (255,),
                         outline=(0, 0, 0, 255))
    if face:
        ex = px + face * 3 * s
        dr.polygon([(ex, py - 12 * s), (ex, py - 8 * s), (ex + face * 3 * s, py - 10 * s)], fill=(20, 20, 20, 255))
    dr.text((px - 20, py + 3 + 15 * row), label, fill=(210, 210, 220, 255), font=fnt)


# ------------------------------------------------------------------ the runs (the MSC)
def runs(msc, c):
    import gigamac_dspecial_msc_test as T
    T.MSC = msc
    T.ar.MSC = msc
    out = {}
    # tap: a grounded dummy 60 ahead, one tumbling 30 up and 75 ahead
    s = T.ground(c, others=[(1, 60.0, 0.0), (2, 75.0, 30.0, 0x4C, 2)])
    out['tap'] = record(T, s, 46, held=set())
    # hold (special held to frame 8, when the stand decides): a grounded dummy 95 ahead, at the area's far end (the
    # held pull brings it to the point whatever the distance), a shielding one 10 behind him
    s = T.ground(c, held=True, others=[(1, 95.0, 0.0), (2, -10.0, 0.0, 0x1B)])
    out['hold'] = record(T, s, 8, held={1}) + record(T, s, 62, k0=8, held=set())
    # the slam: 80 over the floor, 2 a frame forward
    s = T.air(c, height=80.0, floor=0.0, vx=2.0)
    out['slam'] = record(T, s, 80)
    return out


def record(T, s, n, k0=0, **kw):
    rows = []
    for k in range(n):
        nf, nw, ns = len(s.faces), len(s.writes), len(s.status_w)
        r = s.step(**kw)
        rows.append(dict(k=k0 + k + 1, mot=r['mot'], mf=r['mf'], x=r['x'], y=r['y'], sit=r['sit'],
                         boxes=dict(r.get('boxes', {})), st=r['st'], stand=(s.var(26), s.var(27), s.var(25)),
                         others={k2: dict(o) for k2, o in s.others.items()}, faces=s.faces[nf:],
                         pulled=sorted(set(sl for _f, sl, _q, _v in s.writes[nw:])), fly=s.status_w[ns:]))
    return rows


# ------------------------------------------------------------------ frames
def frames(args, data):
    from PIL import Image, ImageDraw
    import gigamac_dspecial_msc_test as T
    body = Rig(args.model, os.path.join(args.fighter, 'motion', 'body', 'main.pac'))
    stand = Rig(os.path.join(args.fighter, 'model', 'platinum', 'c00'),
                os.path.join(args.fighter, 'motion', 'platinum', 'main.pac'))
    fnt, big = font(13), font(17)
    out = []
    for name, rows in (('tap', data['tap']), ('hold', data['hold']), ('slam', data['slam'])):
        v = View(55.0, 40.0, 3.2) if name != 'slam' else View(70.0, 45.0, 3.4)
        if name == 'hold':
            v = View(60.0, 40.0, 2.6)
        life = T.LEN_TAP if name == 'tap' else T.LEN_HOLD
        hit = T.HIT_TAP if name == 'tap' else T.HIT_HOLD
        land = next((r['k'] for r in rows if r['mot'] == T.SLW_HIT), None)
        for r in rows:
            k = r['k']
            mot = BODY_MOT.get(r['mot'], 'A04Fall')
            g = body.posed('FitLittlemacBodyMain%s.omo' % mot, r['mf'], 90, r['x'], r['y'], 0.0)
            st = None
            sx, sy, mode = r['stand']
            if name != 'slam' and k - 1 < life - 2:
                m = 'HoldR' if mode == 2.0 else 'TapR'
                st = stand.posed('FitGigamacPlatinum%s.omo' % m, k - 1, 90, sx, sy, STAND_Z)
            im = Image.fromarray(scene(v, 0.0, st, g)).convert('RGBA')
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            notes = []
            if st is not None and hit <= k <= hit + 1:
                capsule(dr, v, (sx + T.Z0, sy + T.CY), (sx + T.Z1, sy + T.CY), T.R + T.MARGIN, COL_AREA, 45)
                notes.append(('PULL AREA: 2%, set KB 10, 28 frames of stun', COL_AREA))
            if st is not None:
                p = v.px(sx + T.FRONT, sy)
                dr.line([(p[0] - 6, p[1] - 6), (p[0] + 6, p[1] + 6)], fill=COL_POINT + (255,), width=2)
                dr.line([(p[0] - 6, p[1] + 6), (p[0] + 6, p[1] - 6)], fill=COL_POINT + (255,), width=2)
            for bid, a in sorted(r['boxes'].items()):
                p1, p2, rad = box(a, r['x'], r['y'])
                col = COL_BODY if bid in (0, 1) else COL_LAND
                capsule(dr, v, p1, p2, rad, col, 60)
            if any(b in r['boxes'] for b in (0, 1)):
                notes.append(('BODY HIT: 12%, 45 deg, BKB 45, KBG 75 (away from him)', COL_BODY))
            if any(b in r['boxes'] for b in (2, 3)):
                notes.append(('LANDING HIT: 6%, 120 deg toward him, grounded only', COL_LAND))
            for sl, o in sorted(r['others'].items()):
                face = None
                for _f, val in r['faces']:
                    if abs(abs(val) - sl) < 0.5:
                        face = 1 if val > 0 else -1
                col = (205, 205, 212) if o['st'] not in (0x47, 0x4C, 0x1B) else (
                    (150, 200, 255) if o['st'] == 0x1B else (255, 170, 170))
                if any(s2 == sl for _f, s2, _v in r['fly']):
                    col = (255, 120, 120)
                tag = 'P%d' % (sl + 1) + {0x4C: ' tumble', 0x1B: ' shield', 0x47: ' fly'}.get(o['st'], '')
                if any(s2 == sl for _f, s2, _v in r['fly']):
                    tag += ' -> DamageFly'
                if sl in r['pulled']:
                    tag += '  (pulled)'
                dummy(dr, v, o['x'], o['y'], col, tag, fnt, face, row=sl % 2)
            im = Image.alpha_composite(im, ov)
            d2 = ImageDraw.Draw(im)
            title = {'tap': 'Down special, tapped: the stand pulls 14 units toward its point',
                     'hold': 'Down special, held: the pull later, to the point right in front of the stand',
                     'slam': 'Down special in the air: the slam (no stand)'}[name]
            d2.text((12, 8), 'Giga Mac %s  |  %s' % (args.tag, title), fill=(235, 235, 240), font=big)
            phase = 'frame %d  status 0x%X  motion %s %.1f' % (k, r['st'], mot, r['mf'])
            if r['st'] == WAIT_ST:
                phase = 'frame %d  Wait: Giga Mac free to act' % k
            if name != 'slam':
                phase += '  |  stand: %s, frame %d%s' % ('hold' if mode == 2.0 else 'tap' if mode == 1.0 else
                                                         'deciding', k - 1, '' if st is not None else ' (gone)')
                if k == 30:
                    notes.append(('Giga Mac actionable from frame 31 (Wait asked for on 30)', (180, 255, 180)))
            else:
                if k < T.START:
                    phase += '  |  startup (body hit from frame %d)' % T.START
                elif land and k >= land:
                    phase += '  |  landed on frame %d: end lag %d frames' % (land, T.LAND_LAG)
                else:
                    phase += '  |  the fall: no time limit'
            d2.text((12, 32), phase, fill=(200, 200, 210), font=fnt)
            for i, (n, col) in enumerate(notes):
                d2.text((12, H - 22 - 18 * i), n, fill=col + (255,), font=fnt)
            tag = '%s%d' % (name[0], k)
            out.append((im.convert('RGB'), 80 if name == 'slam' else 70, tag))
    return out


def title(s1, s2):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((40, H // 2 - 30), s1, fill=(240, 240, 245), font=font(26))
    d.text((40, H // 2 + 12), s2, fill=(200, 200, 210), font=font(16))
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    for o in ('--msc', '--fighter', '--model'):
        ap.add_argument(o, required=True)
    ap.add_argument('--tag', default='v23')
    ap.add_argument('--no-mp4', action='store_true')
    ap.add_argument('--c', default=os.path.join(os.path.dirname(HERE), 'fighters', 'gigamac', 'gigamac.c'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    data = runs(a.msc, a.c)
    seq = frames(a, data)
    base = os.path.join(a.out, 'GigaMac_%s_dspecial_preview' % a.tag)
    land = next(r['k'] for r in data['slam'] if r['mot'] == 0x289)
    stills = {'t11': '_tap_pull', 'h33': '_hold_pull', 't8': '_stand', 's30': '_slam_fall', 's%d' % land: '_slam_landing'}
    for im, _d, t in seq:
        if t in stills:
            im.save(base + stills.pop(t) + '.png')
    seq = [(title('Giga Mac %s: down special' % a.tag, 'tapped, held, and the air slam'), 1400, 'title')] + seq
    if not a.no_mp4:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
                              '%dx%d' % (W, H), '-r', '60', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                              '-crf', '24', '-preset', 'medium', base + '.mp4'], stdin=subprocess.PIPE)
        for im, d, _t in seq:
            b = im.tobytes()
            for _ in range(max(1, round(d / 1000 * 60))):
                p.stdin.write(b)
        p.stdin.close()
        p.wait()
    for f in sorted(os.listdir(a.out)):
        if f.startswith('GigaMac_%s_dspecial_preview' % a.tag):
            print(os.path.join(a.out, f), os.path.getsize(os.path.join(a.out, f)))


if __name__ == '__main__':
    main()
