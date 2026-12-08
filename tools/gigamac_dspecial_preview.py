#!/usr/bin/env python3
"""Giga Mac's down special (fighters/gigamac/README.md "GigaMac v23"): the stand Giga Mac Platinum's pulls and the air
slam as an animated preview, in the style of tools/gigamac_nspecial_preview.py: his model and the stand's posed frame by
frame as his compiled MSC plays the move, the pull area, the pulls and the hitboxes.

  python3 tools/gigamac_dspecial_preview.py OUT_DIR --msc gigamac.mscsb --fighter OUT_FIGHTER --model BODY_MODEL_DIR \
      --common-fx COMMON_FX
      [--tag v23] [--no-mp4] [--stills-only] [--c GIGAMAC_C]

  --fighter: tools/gigamac_down_special.py's fighter folder (motion/body/main.pac, motion/platinum/main.pac,
             model/platinum/c00)
  --model:   his body model (model/body/c00)
  --common-fx: the common bank's .ptcl / .efc path without the extension (v24: the stand's effects)
  writes OUT_DIR/GigaMac_<tag>_dspecial_preview.mp4 (ffmpeg) and stills: _tap_pull (the tap's pull), _hold_pull (the
  held pull), _stand (the stand out, close), _slam_fall (the body hit in the fall), _slam_landing (the landing hit);
  v24: _closeup (him and the stand facing right / left, idle and at the held pull), _wind_inward (3 frames of the
  build-up: the streaks moving in), _wind_diff (with / without the effects, and the pixels they change); v26:
  _wind_extent (the wind over the hitbox's outline, tapped and held, on a pull frame and a later one), the stand's
  effects from its MSC's schedule (platinum.c pl_gust: tools/gigamac_down_special.py gust_schedule / gust_piece), the
  hold's area drawn with its own reach (64; v25 drew the tap's 96); --stills-only: those close-ups and stills only;
  v28: _pump (the stand's pump, tapped and held; replaces _wind_inward), _wind_extent the one stretched gust (platinum.c
  pl_gust_put: gust_calls' 7th field, the set_scale's X / Y / Z), _platform (the pull on fighters on platforms above)

What is exact and what is drawn:
- The timeline (status, motion and its frame, his position, the stand's place / mode / motion frame, every pulled
  fighter's position as the MSC writes it, SLOT_FACE, DamageFly writes, every hitbox) is the mscsb run frame by frame in
  tools/gigamac_dspecial_msc_test.py's simulator (the status flow and kinetics mocked).
- The models are his c00 and the stand's (model/platinum/c00) posed by their main.pac motions at those frames (TransN's
  X / Z, a motion's own travel, taken out: his MSC moves him), seen from the side camera; the stand is drawn at 55 % over the stage (its textures' alpha, src / dst blending in game),
  behind him in depth (Z -6). Him at his model scale 1.09; v24: the stand at its own (1.363, 9 over his floor).
- The pull area is the MSC's (gm_pl_in: the capsule 12 behind to 64 ahead of the stand, 24 up, radius 26 + 2), drawn on
  the stand's hit frames (its ACMD hitbox is the same capsule); the pull point (12 ahead of the stand) is marked.
- The dummies are boxes at the places the MSC writes; how the game moves them between writes (their own status) is not
  drawn. The body hit / landing hit are drawn as their AttackModule capsules; whom they hit is not simulated.
- v24: the stand's effect scripts are drawn (StandFx: tools/fx_render.py's particles from the emitters' data, as the
  nspecial preview); his body's (the summon flash, the slam's wind and landing smoke) are not.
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
STAND_S, LIFT = 1.363, 9.0         # v24: the stand's scale (his 1.09 x 1.25) and lift (tools/gigamac_down_special.py)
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

    def posed(self, name, fr, yaw, x, y, z, scale=None):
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
        sc = SCALE if scale is None else scale
        return [dict(it, pos=(it['pos'] @ R.T) * sc + np.array([x, y, z]), nrm=it['nrm'] @ R.T) for it in p]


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


def scene(v, floor, stand, giga, fx=None):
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
    if fx:                              # v24: the stand's effects, at its depth (behind him)
        base = fx(base)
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


# ------------------------------------------------------------------ v24: the stand's effects
class StandFx:
    """the stand's effect scripts (script/animcmd/weapon/platinum/effect.bin) drawn with tools/fx_render.py as the
    nspecial preview draws his (gigamac_nspecial_preview: Bank, Fx, fx_parts): each Graphic_Effect on its bone 0
    (its place: LIFT over his floor, STAND_Z deep, x STAND_S, turned by its facing), placed once at its call (not
    following), LAST_EFFECT_SET_COLOR on the last; the particles simulated from the emitters' own data"""
    def __init__(self, common_fx, effect_bin):
        import acmd
        import gigamac_nspecial_preview as NSP
        self.NSP = NSP
        self.bank = NSP.Bank(common_fx)
        f = acmd.ACMDFile.load(effect_bin)
        self.scripts = {m: NSP.parse_script(acmd.fmt_script(f.scripts[acmd.crc('Platinum' + m)]))
                        for m in ('TapR', 'HoldR', 'TapL', 'HoldL')}

    def calls(self, plan):
        """plan [(motion, first stand frame, last)]: its effects in those frames -> [(stand frame, gid, xyz, rot, size,
        rgb)] (the hold carries on from the tap's frame: the tap's later calls never come). v26: the MSC's (platinum.c
        pl_gust: the flash on frame 1, the gusts by tools/gigamac_down_special.py gust_schedule / gust_piece, the
        stand's frame its motion's), then any its effect scripts still have (none since v26)"""
        import gigamac_down_special as GD
        out = []
        for m, f0, f1 in plan:
            hold = m.startswith('Hold')
            if f0 <= 1 <= f1:
                out.append([1, GD.FLASH, [0.0, GD.local(GD.WIND_AIM[1], GD.LIFT), 0.0], [0.0, 0.0, 0.0], GD.local(2.0),
                            tuple(float(v) for v in GD.FX_PURPLE)])
            for f, (z, y), xr, yr, size, col, sc in GD.gust_calls(hold):
                if f0 <= f <= f1:              # v28: one gust, stretched along its travel (EffectModule 0x19)
                    out.append([f, GD.WIND, [0.0, GD.local(y, GD.LIFT), GD.local(z)], [round(xr, 2), yr, 0.0],
                                GD.local(size), tuple(float(v) for v in col), tuple(GD.local(v) for v in sc)])
            last = None
            for F_, name, a in self.scripts[m]:
                if name == 'Graphic_Effect' and f0 <= F_ <= f1:
                    last = [F_, int(a['Graphic']), [a['X'], a['Y'], a['Z']], [a['XRot'], a['YRot'], a['ZRot']],
                            a['Size'], (255.0, 255.0, 255.0)]
                    out.append(last)
                elif name == 'Graphic_Effect':
                    last = None
                elif name == 'LAST_EFFECT_SET_COLOR' and last is not None:
                    last[5] = (a['Red'], a['Green'], a['Blue'])
        return sorted(out, key=lambda r: r[0])

    def instances(self, calls, sx, sy, lr, n, only=None):
        """calls -> NSP.Fx placed on the stand at (sx, sy) facing lr, simulated n frames (display frame = stand
        frame + 1)"""
        import fx_render as FX
        G = np.diag([lr * STAND_S, STAND_S, lr * STAND_S, 1.0])   # fx_render's frame: X depth (away), Y up, Z right
        G[:3, 3] = (-STAND_Z, sy + LIFT, sx)
        out = []
        for row in calls:
            F_, g, xyz, rot, size, rgb = row[:6]
            sc = row[6] if len(row) > 6 else None
            if only is not None and g not in only:
                continue
            e = self.NSP.Fx(g, self.bank.emitters(g), 0, xyz, rot, size, rgb, int(F_) + 1, False)
            e.fixed = G
            csize = size
            if sc is not None:                 # v28: the set_scale's per-axis stretch (its frame's X / Y / Z); the
                # rings' own size by its X (how eft applies a non-uniform scale to them unconfirmed)
                e.cm = FX.call_matrix(np.array(xyz, float), np.array(rot, float), 1.0) @ np.diag(list(sc) + [1.0])
                csize = sc[0]
            e.sims = [FX.simulate(em, (0, e.cm, csize * STAND_S, None), list(range(n + 2)), seed=k + 1)
                      for k, em in enumerate(e.ems)]
            out.append(e)
        return out

    def draw(self, v, base, fxs, k):
        """the particles of fxs at display frame k over base (float [H, W, 3] 0-255)"""
        import fx_render as FX
        cv = FX.Canvas.__new__(FX.Canvas)
        cv.x0, cv.y1, cv.ppu, cv.w, cv.h = v.cx - W / 2 / v.ppu, v.cy + H / 2 / v.ppu, v.ppu, W, H
        cv.rgb = base / 255.0
        for e in fxs:
            for em, parts, cm in self.NSP.fx_parts(e, k, None, None):
                FX.draw(cv, em, parts, cm)
        return cv.image().astype(float)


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
    sfx = StandFx(args.common_fx, os.path.join(args.fighter, 'script', 'animcmd', 'weapon', 'platinum', 'effect.bin'))
    out = []
    for name, rows in (('tap', data['tap']), ('hold', data['hold']), ('slam', data['slam'])):
        v = View(55.0, 40.0, 3.2) if name != 'slam' else View(70.0, 45.0, 3.4)
        if name == 'hold':
            v = View(60.0, 40.0, 2.6)
        life = T.LEN_TAP if name == 'tap' else T.LEN_HOLD
        hit = T.HIT_TAP if name == 'tap' else T.HIT_HOLD
        land = next((r['k'] for r in rows if r['mot'] == T.SLW_HIT), None)
        fxs = []
        if name != 'slam':
            sx0, sy0, _m = next(r['stand'] for r in rows if r['k'] >= 2)
            fxs = sfx.instances(sfx.calls(stand_plan(rows, life)), sx0, sy0, 1.0, len(rows) + 2)
        for r in rows:
            k = r['k']
            mot = BODY_MOT.get(r['mot'], 'A04Fall')
            g = body.posed('FitLittlemacBodyMain%s.omo' % mot, r['mf'], 90, r['x'], r['y'], 0.0)
            st = None
            sx, sy, mode = r['stand']
            if name != 'slam' and k - 1 < life - 2:
                m = 'HoldR' if mode == 2.0 else 'TapR'
                st = stand.posed('FitGigamacPlatinum%s.omo' % m, k - 1, 90, sx, sy + LIFT, STAND_Z, scale=STAND_S)
            im = Image.fromarray(scene(v, 0.0, st, g, (lambda b, k=k: sfx.draw(v, b, fxs, k)) if fxs else None)
                                 ).convert('RGBA')
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            notes = []
            if st is not None and hit <= k <= hit + 1:
                z1 = T.Z1 if name == 'tap' else T.Z1_HOLD          # v26: the hold's own reach (v25 drew the tap's)
                capsule(dr, v, (sx + T.Z0, sy + T.CY), (sx + z1, sy + T.CY), T.R + T.MARGIN, COL_AREA, 45)
                notes.append(('PULL AREA: 2%%, set KB 10, %d frames of stun' % T.STUN, COL_AREA))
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


def stand_plan(rows, life):
    """[(motion, first stand frame, last)]: TapR, then HoldR from the frame the stand switches (its VAR_25 2)"""
    sw = next((r['k'] - 1 for r in rows if r['stand'][2] == 2.0), None)
    return [('TapR', 0, life)] if sw is None else [('TapR', 0, sw - 1), ('HoldR', sw, life)]


def title(s1, s2):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((40, H // 2 - 30), s1, fill=(240, 240, 245), font=font(26))
    d.text((40, H // 2 + 12), s2, fill=(200, 200, 210), font=font(16))
    return im


# ------------------------------------------------------------------ v24: the close-ups, the wind's motion, its diff
def extras(args, data, base):
    """_closeup: him (Wait) and the stand from the game camera facing right and left, idle and at the held pull with
    the wind; _wind_inward: the hold's build-up, 3 frames 2 apart (one gust's streak jumping in); _wind_diff: the pull
    frames with and without the effects and their difference (printed: the pixels the wind changes)"""
    from PIL import Image, ImageDraw
    body = Rig(args.model, os.path.join(args.fighter, 'motion', 'body', 'main.pac'))
    stand = Rig(os.path.join(args.fighter, 'model', 'platinum', 'c00'),
                os.path.join(args.fighter, 'motion', 'platinum', 'main.pac'))
    sfx = StandFx(args.common_fx, os.path.join(args.fighter, 'script', 'animcmd', 'weapon', 'platinum', 'effect.bin'))
    fnt = font(15)
    hold_calls = sfx.calls(stand_plan(data['hold'], 80))

    def shot(v, lr, mot, f, calls, k=None, with_fx=True, him=('A00Wait1', 20), sxy=(14.0, 0.0)):
        sx, sy = sxy
        g = body.posed('FitLittlemacBodyMain%s.omo' % him[0], him[1], 90 * lr, 0.0, 0.0, 0.0)
        st = stand.posed('FitGigamacPlatinum%s.omo' % mot, f, 90 * lr, lr * sx, sy + LIFT, STAND_Z, scale=STAND_S)
        fxs = sfx.instances(calls, lr * sx, sy, lr, f + 4) if with_fx else []
        k = f + 1 if k is None else k
        return Image.fromarray(scene(v, 0.0, st, g, (lambda b: sfx.draw(v, b, fxs, k)) if fxs else None))

    # the close-ups (ppu 6: 160 units across, the stand next to him)
    tiles = []
    for lr in (1, -1):
        for f, mot, lab in ((8, 'TapR', 'idle (stand frame 8, the summon flash gone)'),
                            (60, 'HoldR', 'the held pull (frame 60): the pump\'s guard, the gust')):
            v = View(lr * 16.0, 26.0, 6.0)
            im = shot(v, lr, mot, f, hold_calls if mot == 'HoldR' else [])
            ImageDraw.Draw(im).text((10, 8), 'facing %s: %s' % ('right' if lr > 0 else 'left', lab),
                                    fill=(235, 235, 240), font=fnt)
            tiles.append(im)
    sheet = Image.new('RGB', (W * 2, H * 2))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i // 2) * W, (i % 2) * H))
    sheet.save(base + '_closeup.png')
    # v28: the pump (his Down Taunt's, AppealLwR 46 - 54) on the stand, tapped and held: the guard, the fist raised, the
    # landing on the hit's frame (the gust's), the held guard after it
    import gigamac_down_special as GD
    v = View(14.0, 26.0, 5.0)
    strip = Image.new('RGB', (5 * 360, H * 2))
    tap_calls = sfx.calls([('TapR', 0, 60)])
    for j, (mot, hit, calls) in enumerate((('TapR', GD.TAP_HIT, tap_calls), ('HoldR', GD.HOLD_HIT, hold_calls))):
        land = hit - 1
        for i, (f, lab) in enumerate(((land - GD.PUMP_RUN, 'the guard (taunt %g)' % GD.PUMP_FROM),
                                      (land - 4, 'the fist up'), (land - 2, 'pulling down'),
                                      (land, 'the landing (taunt %g): the gust' % GD.PUMP_LAND),
                                      (land + 12, 'held'))):
            im = shot(v, 1, mot, f, calls).crop((W // 2 - 100, 0, W // 2 + 260, H))
            d = ImageDraw.Draw(im)
            d.text((8, 8), '%s frame %d' % (mot[:-1].lower(), f), fill=(235, 235, 240), font=fnt)
            d.text((8, 28), lab, fill=(200, 200, 210), font=fnt)
            strip.paste(im, (i * 360, j * H))
    strip.save(base + '_pump.png')
    # the difference the effects make (the game camera's distance: the main views' ppu 3.2 / 2.6)
    rows = []
    for name, v, f, mot, calls in (('tap', View(55.0, 40.0, 3.2), 28, 'TapR', sfx.calls([('TapR', 0, 40)])),
                                   ('hold', View(60.0, 40.0, 2.6), 62, 'HoldR', hold_calls)):
        a = np.asarray(shot(v, 1, mot, f, calls), float)
        b = np.asarray(shot(v, 1, mot, f, calls, with_fx=False), float)
        dif = np.abs(a - b).max(axis=2)
        n = int((dif > 24).sum())
        lum = float(((a - b).mean(axis=2))[dif > 24].mean()) if n else 0.0
        print('wind diff %s frame %d: %d pixels changed by > 24 (%.1f %% of the frame), mean brightness +%.0f there'
              % (name, f, n, 100.0 * n / dif.size, lum))
        row = Image.new('RGB', (W * 3 // 2, H // 2))
        for j, img in enumerate((a, b, np.repeat(np.clip(dif * 3, 0, 255)[..., None], 3, axis=2))):
            t = Image.fromarray(img.astype(np.uint8)).resize((W // 2, H // 2))
            ImageDraw.Draw(t).text((6, 4), ('%s frame %d: with the wind' % (name, f), 'without', 'difference x 3')[j],
                                   fill=(235, 235, 240), font=fnt)
            row.paste(t, (j * W // 2, 0))
        rows.append(row)
    dsheet = Image.new('RGB', (W * 3 // 2, H))
    for i, r in enumerate(rows):
        dsheet.paste(r, (0, i * H // 2))
    dsheet.save(base + '_wind_diff.png')
    # v26: the wind over the hitbox's outline (its capsule, the pull area's reach), tapped and held; v28: the one gust
    # 8 frames out (sweeping in from its far end) and 19 (its widest: the far end through the stand)
    import gigamac_dspecial_msc_test as T
    tiles = []
    for name, mot, z1, calls, fs in (('tap', 'TapR', T.Z1, tap_calls, (GD.gust_at(False) + 8, GD.gust_at(False) + 19)),
                                     ('hold', 'HoldR', T.Z1_HOLD, hold_calls,
                                      (GD.gust_at(True) + 8, GD.gust_at(True) + 19))):
        ahead, behind = GD.gust_reach(name == 'hold')
        v = View(14.0 + (ahead - behind) / 2, 30.0, W / (ahead + behind + 50.0))
        for f in fs:
            im = shot(v, 1, mot, f, calls, him=('A00Wait1', 20)).convert('RGBA')
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            capsule(dr, v, (14.0 + T.Z0, T.CY), (14.0 + z1, T.CY), T.R, COL_AREA, 0)
            for x in (14.0 - behind, 14.0 + ahead):
                px = v.px(x, 0)[0]
                dr.line([(px, 40), (px, H - 30)], fill=(255, 215, 120, 160), width=1)
            im = Image.alpha_composite(im, ov).convert('RGB')
            d = ImageDraw.Draw(im)
            live = sum(1 for c in calls if c[1] == GD.WIND and c[0] <= f < c[0] + 29)
            d.text((10, 8), '%s, stand frame %d%s: the gust (%d out) over the hitbox outline (%g behind to %g ahead)'
                   % (name, f, ' (its pull)' if 0 <= f + 1 - (T.HIT_TAP if name == 'tap' else T.HIT_HOLD) <
                      (T.TAP_N if name == 'tap' else T.HOLD_N) else ' (after its pull)', live, behind, ahead),
                   fill=(235, 235, 240), font=fnt)
            tiles.append(im)
    sheet = Image.new('RGB', (W * 2, H * 2))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 2) * W, (i // 2) * H))
    sheet.save(base + '_wind_extent.png')
    platform_still(args, base, stand, body, sfx, fnt)


def platform_still(args, base, stand, body, sfx, fnt):
    """v28: _platform: the pull on a fighter standing on a platform above him (Battlefield's side one, 24.1), tapped
    and held: the MSC's path for it (tools/gigamac_dspecial_msc_test.py plat_run, the stage's floors for the line
    test): every pull frame's place, taken off the platform down to his floor and put on it on the last"""
    from PIL import Image, ImageDraw
    import gigamac_dspecial_msc_test as T
    import gigamac_down_special as GD
    T.MSC = T.ar.MSC = T.ns.MSC = args.msc
    stage = [(-80.0, 0.0, 120.0, 0.0), (20.0, T.PLAT, 60.0, T.PLAT), (60.0, 40.0, 100.0, 40.0)]
    tiles = []
    for held in (False, True):
        s, _m = T.plat_run(args.c, stage, [(1, 40.0, T.PLAT), (2, 80.0, 40.0)], held=held)
        h, n = (T.HIT_HOLD, T.HOLD_N) if held else (T.HIT_TAP, T.TAP_N)
        mot = 'HoldR' if held else 'TapR'
        f = h - 1
        v = View(48.0, 24.0, 5.2)
        g = body.posed('FitLittlemacBodyMainA00Wait1.omo', 20, 90, 0.0, 0.0, 0.0)
        st = stand.posed('FitGigamacPlatinum%s.omo' % mot, f, 90, 14.0, LIFT, STAND_Z, scale=STAND_S)
        im = Image.fromarray(scene(v, 0.0, st, g)).convert('RGBA')
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        z1 = T.Z1_HOLD if held else T.Z1
        capsule(dr, v, (14.0 + T.Z0, T.CY), (14.0 + z1, T.CY), T.R, COL_AREA, 25)
        for x0, y0, x1, y1 in stage[1:]:
            dr.line([v.px(x0, y0), v.px(x1, y1)], fill=(120, 200, 110, 255), width=4)
        for sl, x0, y0, col in ((1, 40.0, T.PLAT, (110, 190, 255)), (2, 80.0, 40.0, (255, 170, 90))):
            pts = [(x0, y0)]
            px_ = {}
            for fr, s2, q, val in s.writes:
                if s2 == sl:
                    px_.setdefault(fr, {}).setdefault(q, val)
            for fr in sorted(px_):
                pts.append((px_[fr].get(0, pts[-1][0]), px_[fr].get(1, pts[-1][1])))
            dr.line([v.px(*p) for p in pts], fill=col + (200,), width=2)
            for i, p in enumerate(pts):
                faded = i not in (0, len(pts) - 1)
                dummy(dr, v, p[0], p[1], tuple(int(c * (0.55 if faded else 1.0)) for c in col),
                      '' if faded else ('start' if i == 0 else 'end (frame %d)' % (h + n - 1)), fnt)
        px, py = v.px(14.0 + T.FRONT, 0.0)
        dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=COL_POINT + (255,))
        im = Image.alpha_composite(im, ov).convert('RGB')
        d = ImageDraw.Draw(im)
        d.text((10, 8), '%s: grounded fighters on platforms above (24.1, 40), pulled frames %d - %d: X %s, Y down to '
               'his floor evenly' % ('held' if held else 'tapped', h, h + n - 1,
                                     'to the point' if held else '%g at most' % T.TAP_D), fill=(235, 235, 240), font=fnt)
        d.text((10, 28), 'their collision none while pulled (GROUND 0), put on the floor under them on the last frame '
               '(GROUND 1; none there: falling)', fill=(200, 200, 210), font=fnt)
        tiles.append(im)
    sheet = Image.new('RGB', (W, H * 2))
    for i, t in enumerate(tiles):
        sheet.paste(t, (0, i * H))
    sheet.save(base + '_platform.png')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    for o in ('--msc', '--fighter', '--model', '--common-fx'):
        ap.add_argument(o, required=True)
    ap.add_argument('--tag', default='v24')
    ap.add_argument('--no-mp4', action='store_true')
    ap.add_argument('--stills-only', action='store_true', help='(v26) only the close-ups / wind stills (extras)')
    ap.add_argument('--c', default=os.path.join(os.path.dirname(HERE), 'fighters', 'gigamac', 'gigamac.c'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    data = runs(a.msc, a.c)
    base = os.path.join(a.out, 'GigaMac_%s_dspecial_preview' % a.tag)
    if a.stills_only:
        extras(a, data, base)
        return
    seq = frames(a, data)
    land = next(r['k'] for r in data['slam'] if r['mot'] == 0x289)
    stills = {'t11': '_tap_pull', 'h33': '_hold_pull', 't8': '_stand', 's30': '_slam_fall', 's%d' % land: '_slam_landing'}
    for im, _d, t in seq:
        if t in stills:
            im.save(base + stills.pop(t) + '.png')
    extras(a, data, base)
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
