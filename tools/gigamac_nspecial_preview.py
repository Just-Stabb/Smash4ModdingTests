#!/usr/bin/env python3
"""Giga Mac's neutral special (the Flash Fist, fighters/gigamac/README.md "GigaMac v18" - "v21") as an animated preview:
his model posed frame by frame as his compiled MSC plays the move, its hitboxes, and its effects drawn offline.

  python3 tools/gigamac_nspecial_preview.py OUT_DIR --msc gigamac.mscsb --effect-bin effect.bin --pac main.pac \
      --model MODEL_DIR --lm-fx littlemac.010d0000 --common-fx common.010d0000 [--fd End_f_00.lvd] \
      [--bf BattleField_f00.lvd] [--pct 120] [--no-mp4] [--tag v22] [--c GIGAMAC_C]

  --lm-fx / --common-fx: a .ptcl / .efc pair's path without the extension (Little Mac's bank, the common bank)
  writes OUT_DIR/GigaMac_<tag>_nspecial_preview.gif (+ .mp4 with ffmpeg) and key-frame PNGs (_f23_pull / _f24_line_half /
  _f25_line / _f27_gust / _hit_flash / _hit_launch); v19: the screen shakes (the MSC's quakes) named on the frames they
  start (their look is the game's quake_camera animations: not drawn); v20: the effects' models (an .efc entry's
  model/<name>/: the shockwave's EffCommonHitNormalShockWave) drawn too, and a close-up of the release
  (_f24_cone: frames 24 / 26 / 29, ground and air, side and 3/4); v21: the beam (the line's blue centre line, common
  0x1000070) with the line, the 60-frame recovery (rate 0.729, actionable on 88), a _f26_line still; v22: the slash
  (common 0x1000092) with them, a _slash_travel still (frames 24 / 25 / 26 / 28 / 30: the near 480 units and the whole
  line), texture slot 0's UV repeat / wrap baked in (uv_baked: mirrored quarter flares were drawn as hard squares),
  an MSC end by kind (0x2723 with 0, 0) stops emission instead of killing, the wide panel's line a see-through band

What is exact and what is drawn:
- The timeline (status, motion and motion frame, the 0.729 recovery rate (v21; v18 - v20 1.4838), his position, the
  air's 0.75 gravity / 8-frame stall / gentle fall, the hitstop freeze, every hitbox and its fields, the flash's redraws and colours) is
  the mscsb run frame by frame in tools/gigamac_nspecial_msc_test.py's simulator (the game's status flow mocked).
- The model is his c00 posed by main.pac's motions at those frames (fractional frames: the two nearest blended);
  TransN's X / Z (the motion's own travel, which the game takes as movement and his MSC turns off) is not drawn.
  Bone 0 (the line, the pull, the effects on it) is taken as his position.
- The effects are the effect scripts in the package's effect.bin (ACMD frames mapped through the motion frame, so
  the recovery's rate and the hitstop shift them) and the MSC's flash requests, each emitter of the real Little Mac /
  common particle banks simulated by tools/fx_render.py stage 1 (colour x texture, alpha / add blending; no shaders,
  no bloom, no distortion), with the scripts' LAST_EFFECT_SET_COLOR; following effects freeze in hitlag.
- v20: an effect whose .efc entry has a model (the common bank's 0x1000001: EffCommonHitNormalShockWave) draws it
  too: its meshes posed by its model.omo at the effect's age (gone after the omo's frames), each mesh's texture x its
  material's NU_effColorGain from model.mta at that frame (alpha its 4th value) x the call's LAST_EFFECT_SET_COLOR
  (that the game applies the set colour to an effect's model: not confirmed), alpha-blended or added as the
  material's name / blend says (A_AB / A_ADD), in sort-bias order; no shader beyond that.
- On hit: a weight-100 dummy at --pct, launched at 48 degrees with the README's knockback formula; its flight (launch
  speed KB x 0.03 decaying 0.051 a frame, gravity 0.087 capped at 1.5, no DI) is an approximation.
"""
import argparse
import math
import os
import re
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import acmd  # noqa: E402
import efc  # noqa: E402
import fx_render as FX  # noqa: E402
import nud_preview as NP  # noqa: E402
import omo  # noqa: E402
import ptcl  # noqa: E402

SCALE = 1.09                       # his fighter_param model scale: positions, offsets and sizes x it
T0 = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 21, 22, 17, 18, 19, 20, 24, 23, 25)  # jtb n - 1 -> vbn
MOT = {0x22d: 'D00SpecialNStart', 0x241: 'D00SpecialAirNStart', 0x239: 'D00SpecialNDash', 0x24d: 'D00SpecialAirNDash'}
SCRIPT = {0x22d: 'specialnstart', 0x241: 'specialairnstart', 0x239: 'specialndash', 0x24d: 'specialairndash'}
GO, PULL, LINE0, LINE1, END = 21, 23, 24, 27, 87       # v21: END 87 (v18 - v20: 57)
HITSTOP = 23
W, H_TOP, H_WIDE, H_BAR = 960, 340, 230, 84
BG = (22, 24, 32)
COL_LINE, COL_PULL, COL_BODY = (255, 70, 60), (235, 80, 235), (250, 215, 60)
DUST, DUST_ALPHA = (0x1000009, 0x100008C), 0.4   # the ground's dust drawn fainter (it hid him: noted on the image)


def F(a, k):
    return struct.unpack('>f', struct.pack('>I', a[k] & 0xFFFFFFFF))[0]


# ------------------------------------------------------------------ the simulation (the MSC)
C_SOURCE = None                    # --c: the gigamac.c the --msc was built from (default: the checkout's)


def simulate_move(msc, air=False, hit_at=None, n=62):
    import gigamac_airrun_msc_test as ar
    import gigamac_dash_msc_test as dt
    import gigamac_nspecial_msc_test as T
    T.MSC = ar.MSC = dt.MSC = msc
    c = C_SOURCE or os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    s = T.ns_start(c, air=air, height=300.0)
    y0 = s.y
    out = []
    for k in range(1, n + 1):
        frozen = s.hitstop > 0
        nlog, ncam = len(s.fx_log), len(s.cam_log)
        r = s.step()
        out.append(dict(k=k, st=r['st'], mot=s.motion, mf=s.mframe, rate=s.rate, x=r['x'], y=r['y'] - y0, vy=r['vy'],
                        sit=r['sit'], boxes=dict(r['boxes']), frozen=frozen,
                        fx=[a for f, a in s.fx_log[nlog:]], snd=[a for f, a in s.snd_log if f == k],
                        cam=[(sid, a) for f, sid, a in s.cam_log[ncam:]]))
        if hit_at == k:
            s.hit_kinds |= 2
            s.hitstop = HITSTOP
    return out


# ------------------------------------------------------------------ the model
class Model:
    def __init__(self, model_dir, pac):
        self.items, self.bones, self.bind = NP.load(model_dir)
        self.inv = [np.linalg.inv(b) for b in self.bind]
        self.pac = dict(omo.pac_read(pac))
        self.omos = {}
        self.names = [b[0] for b in self.bones]

    def motion(self, mot, air):
        name = 'FitLittlemacBodyMain%s.omo' % MOT.get(mot, 'A04Fall' if air else 'A00Wait1')
        if name not in self.omos:
            self.omos[name] = omo.Omo(self.pac[name])
        return self.omos[name]

    def world(self, mot, fr, air):
        """{bone: 4x4} in model units at a (fractional) motion frame, TransN's X / Z taken out"""
        o = self.motion(mot, air)
        fr = min(max(fr, 0.0), o.frames - 1)
        f0 = int(math.floor(fr))
        t = fr - f0
        w0 = omo.world(o, self.bones, f0)
        w1 = omo.world(o, self.bones, min(f0 + 1, o.frames - 1)) if t > 1e-6 else w0
        w = {n: (1 - t) * np.array(w0[n]) + t * np.array(w1[n]) for n in w0}
        tx, tz = w['TransN'][0, 3], w['TransN'][2, 3]
        for m in w.values():
            m[0, 3] -= tx
            m[2, 3] -= tz
        return w

    def posed(self, w, place):
        """the skinned meshes in world units: place = 4x4 (his position x SCALE)"""
        skin = [place @ w[n] @ self.inv[i] for i, n in enumerate(self.names)]
        out = []
        for it in self.items:
            P = np.c_[it['pos'], np.ones(len(it['pos']))]
            Nn = np.c_[it['nrm'], np.zeros(len(it['pos']))]
            pos = np.zeros((len(P), 3))
            nrm = np.zeros((len(P), 3))
            for j in range(it['bi'].shape[1]):
                for b in np.unique(it['bi'][:, j]):
                    sel = it['bi'][:, j] == b
                    pos[sel] += it['bw'][sel, j:j + 1] * (skin[b] @ P[sel].T).T[:, :3]
                    nrm[sel] += it['bw'][sel, j:j + 1] * (skin[b] @ Nn[sel].T).T[:, :3]
            t = np.maximum(it['bw'].sum(1), 1e-6)[:, None]
            out.append(dict(it, pos=pos / t, nrm=nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)))
        return out


def place_matrix(x, y):
    m = np.diag([SCALE, SCALE, SCALE, 1.0])
    m[1, 3], m[2, 3] = y, x                         # world: X depth, Y up, Z forward (he faces right)
    return m


def bone_matrix(w, bone, place):
    """a hitbox / effect bone (jtb id; 0: his position) -> world"""
    if bone == 0:
        return place
    return place @ w[NP_BONES[T0[bone - 1]]]


NP_BONES = []


# ------------------------------------------------------------------ effects
class Bank:
    def __init__(self, base):
        self.p = ptcl.Ptcl(open(base + '.ptcl', 'rb').read())
        self.e = efc.Efc(open(base + '.efc', 'rb').read())
        self.cache = {}
        self.base, self.mcache = base, {}

    def model(self, gid):
        """v20: the effect's .efc model (model/<name>/ next to the bank), or None: {'items', 'bones', 'bind', 'omo',
        'gain' [per item: [rgba] a frame], 'add' [per item], 'bias' [per item], 'frames'}"""
        i = gid & 0xFFFF
        if i in self.mcache:
            return self.mcache[i]
        out = None
        ent = self.e.entries[i] if i < len(self.e.entries) else None
        d = os.path.join(os.path.dirname(self.base), 'model', self.e.models[ent[2] - 1]) if ent and ent[2] else None
        if d and os.path.isfile(os.path.join(d, 'model.nud')):
            import mta
            import nud
            items, bones, bind = NP.load(d)
            o = omo.Omo(open(os.path.join(d, 'model.omo'), 'rb').read())
            anim = mta.read(open(os.path.join(d, 'model.mta'), 'rb').read()) if os.path.isfile(
                os.path.join(d, 'model.mta')) else {'mats': []}
            by_hash = {}
            for mt in anim['mats']:
                for pr in mt['props']:
                    if pr['name'] == 'NU_effColorGain':
                        by_hash[mt['hash']] = (pr['values'], 'A_ADD' in mt['name'])
            gain, add, bias = [], [], []
            for m in nud.read(os.path.join(d, 'model.nud')):       # NP.load's order: meshes, then polygons
                for pg in m.polygons:
                    mat = pg.materials[0]
                    props = dict(mat.props)
                    h = struct.unpack('>I', struct.pack('>f', props.get('NU_materialHash', [0.0])[0]))[0]
                    vals, is_add = by_hash.get(h, ([props.get('NU_effColorGain', [1.0, 1.0, 1.0, 1.0])], mat.dst == 2))
                    gain.append(vals)
                    add.append(is_add or mat.dst == 2)
                    bias.append(m.sort_bias)
            out = dict(items=items, bones=bones, bind=bind, omo=o, gain=gain, add=add, bias=bias, frames=o.frames)
        self.mcache[i] = out
        return out

    def emitters(self, gid):
        """the effect's emitters; stage 1 takes its colour combiner from the emitter (+0x314, docs/ptcl-format.md: 0
        colour, alpha = texture red; 1 colour x texture, alpha = texture alpha; 2 colour 1 + (colour 0 - colour 1) x
        texture, alpha = texture red or alpha), not from a guess"""
        if gid not in self.cache:
            ent = self.e.entries[gid & 0xFFFF]
            ems = FX.s4_emitters(self.p, ent[1] - 1) if ent[1] else []
            datas = [e['data'] for e in self.p.sets[ent[1] - 1]['emitters'] if e['data'] is not None] if ent[1] else []
            for em, d in zip(ems, datas):
                mode = struct.unpack_from('>I', bytes(d), 0x314)[0]
                em.combine = mode if mode in (0, 1, 2) else 1
                # alpha: the texture's red where its alpha is a constant 1 (BC4 shapes: R R R 1), else its alpha (the
                # smokes' RGBA textures hold the shape in alpha)
                em.alpha_from_red = mode in (0, 2) and em.tex is not None and float(em.tex[..., 3].min()) > 0.99
                em.tex = uv_baked(em.tex, d)
            self.cache[gid] = ems
        return self.cache[gid]


def uv_baked(tex, d):
    """v22: texture slot 0's UV repeat (tex0_uv_scale, +0x508) and wrap (its texres word's bits 24-27 / 28-31: 0
    mirror, 1 repeat, 2 clamp) baked into the image, so stage 1 (which samples a quad's 0-1 UVs once) draws what the
    game samples: a flare stored as a quarter (scale 2, mirrored: PtcLittlemacStraight's flare2, the attack lines'
    flare1) was drawn as that quarter, a hard-edged square, before"""
    if tex is None:
        return tex
    su, sv = (float(x) for x in struct.unpack_from('>2f', bytes(d), 0x508))
    word = struct.unpack_from('>I', bytes(d), ptcl.TEXRES + 0x0C)[0]
    if abs(su - 1) < 1e-6 and abs(sv - 1) < 1e-6 or su <= 0 or sv <= 0:
        return tex
    th, tw = tex.shape[:2]
    W_, H_ = int(round(tw * su)), int(round(th * sv))
    u = FX._wrap((np.arange(W_) + 0.5) / W_ * su, (word >> 24) & 0xF)
    v = FX._wrap((np.arange(H_) + 0.5) / H_ * sv, (word >> 28) & 0xF)
    return tex[(v * th).astype(int).clip(0, th - 1)][:, (u * tw).astype(int).clip(0, tw - 1)]


def parse_script(text):
    """the formatted effect script -> [(acmd frame, name, {arg: value})], Set_Loop / Goto unrolled"""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    cmds = []
    for ln in lines:
        m = re.match(r'(\w+)\((.*)\)$', ln)
        if not m:
            continue
        args = {}
        for kv in m.group(2).split(','):
            if '=' in kv:
                k, v = kv.split('=', 1)
                v = v.strip()
                args[k.strip()] = int(v, 16) if v.lower().startswith('0x') else float(v)
        cmds.append((m.group(1), args))
    out, frame, i, loops = [], 0.0, 0, []
    while i < len(cmds):
        name, a = cmds[i]
        if name == 'FRAME':
            frame = max(frame, a['Frames'])
        elif name == 'WAIT':
            frame += a['Frames']
        elif name == 'Set_Loop':
            loops.append([i + 1, int(a['Iterations'])])
        elif name == 'Goto':
            if loops:
                loops[-1][1] -= 1
                if loops[-1][1] > 0:
                    i = loops[-1][0]
                    continue
                loops.pop()
        else:
            out.append((frame, name, a))
        i += 1
    return out


class Fx:
    """an effect instance: its emitters simulated in the bone's frame, placed each frame"""
    def __init__(self, gid, ems, bone, xyz, rot, size, col, birth, follow):
        self.gid, self.ems, self.bone, self.size = gid, ems, bone, size
        self.cm = FX.call_matrix(np.array(xyz, float), np.array(rot, float), size)
        self.col = np.array(col, float) / 255.0
        self.birth, self.follow = birth, follow
        self.amul = DUST_ALPHA if gid in DUST else 1.0
        self.stop = None          # the display frame emission stops (Terminate / the motion's end)
        self.mdl = None           # v20: its .efc model (Bank.model), drawn by fx_parts / compose
        self.kill = None          # the display frame its particles go (killed at once)
        self.sims = None
        self.fixed = None         # a non-following one's matrix at its birth

    def run(self, length, stop_local):
        self.sims = [FX.simulate(em, (0, self.cm, self.size * SCALE, stop_local), list(range(length)), seed=k + 1)
                     for k, em in enumerate(self.ems)]


def build_effects(sim, bank_of, effect_bin, air, model, clock, model_of=None):
    """the effect scripts (by motion) and the MSC's requests (0x272C / kills 0x2723) -> [Fx] (model_of: gid -> its
    .efc model or None, v20)"""
    f = acmd.ACMDFile.load(effect_bin)
    fxs, terms = [], []
    # the scripts: each motion segment (the frame whose end set it, to the frame before the next)
    segs = []
    for r in sim:
        if not segs or segs[-1][0] != r['mot']:
            segs.append([r['mot'], r['k'], r['k']])
        segs[-1][2] = r['k']
    for mot, k0, k1 in segs:
        if mot not in SCRIPT:
            continue
        cmds = parse_script(acmd.fmt_script(f.scripts[acmd.crc(SCRIPT[mot])]))
        live = []

        def fire_frame(F_):
            for r in sim[k0 - 1:k1]:
                if r['k'] > k0 and r['mf'] >= F_ - 1 - 1e-6 or F_ <= 1 and r['k'] == k0 + 1:
                    return r['k']
            return None
        last = None
        for F_, name, a in cmds:
            k = fire_frame(F_)
            if name == 'LAST_EFFECT_SET_COLOR':
                if last is not None:
                    last.col = np.array([a['Red'], a['Green'], a['Blue']]) / 255.0
                continue
            if k is None:
                continue
            if name in ('External_Graphic', 'Graphic_Effect3'):
                g = a['Graphic']
                xyz = [a['X'], a['Y'], a['Z']]
                if name == 'Graphic_Effect3':
                    rng = np.random.default_rng(int(F_ * 7 + k))
                    xyz = [xyz[0] + rng.uniform(-1, 1) * a.get('RandomX', 0), xyz[1],
                           xyz[2] + rng.uniform(-1, 1) * a.get('RandomZ', 0)]
                e = Fx(g, bank_of(g), int(a['Bone']), xyz, [a['XRot'], a['YRot'], a['ZRot']], a['Size'], (255,) * 3,
                       k, name == 'External_Graphic')
                if name == 'External_Graphic' and a.get('Terminate', 0):
                    e.stop = k1 + 2           # the motion changes at the end of the frame after k1
                fxs.append(e)
                live.append(e)
                last = e
            elif name == 'Terminate_Graphic_Effect':
                terms.append((k, a['Graphic']))
                for e in fxs:
                    if e.gid == a['Graphic'] and e.birth <= k and (e.stop is None or e.stop > k):
                        e.stop = k
    # the MSC's own requests (the flash)
    for r in sim:
        k = r['k']
        for a in r['fx']:
            if a[0] == 0x2723:
                for e in fxs:
                    if e.gid == a[1] and e.birth <= k and e.kill is None:
                        if tuple(a[2:4]) == (0, 0):      # v22: ended, its particles left to play out (as the
                            if e.stop is None or e.stop > k:   # script's Terminate_Graphic_Effect(.., 0, 0))
                                e.stop = k
                        else:
                            e.kill = k
            elif a[0] == 0x272c:
                e = Fx(a[1], bank_of(a[1]), a[2], [F(a, 3), F(a, 4), F(a, 5)], [F(a, 6), F(a, 7), F(a, 8)], F(a, 9),
                       [F(a, 17), F(a, 18), F(a, 19)], k, False)
                fxs.append(e)
                for kt, g in terms:                 # a script's Terminate (by kind) also ends the MSC's ones
                    if g == e.gid and kt > k and (e.stop is None or e.stop > kt):
                        e.stop = kt
    n = len(sim)
    for e in fxs:
        if model_of is not None:
            e.mdl = model_of(e.gid)
        if e.follow:
            stop_local = None if e.stop is None else clock[e.stop - 1] - clock[e.birth - 1] if e.stop <= n else None
        else:
            stop_local = None if e.stop is None else e.stop - e.birth
        e.run(n - e.birth + 2, stop_local)
        if not e.follow:
            r = sim[e.birth - 1]
            w = model.world(r['mot'], r['mf'], air)
            e.fixed = bone_matrix(w, e.bone, place_matrix(r['x'], r['y']))
    return fxs


def fx_parts(e, k, clock, mats, shift=0.0):
    """e's particles at display frame k, placed in world space (shift: his drawn position's offset, for the ones
    placed once at their birth)"""
    if k < e.birth or (e.kill is not None and k >= e.kill):
        return []
    local = (clock[k - 1] - clock[e.birth - 1]) if e.follow else k - e.birth
    if e.follow:
        G = mats(e.bone)
    else:
        G = e.fixed.copy()
        G[2, 3] += shift
    R, t = G[:3, :3], G[:3, 3]
    out = []
    for em, sim in zip(e.ems, e.sims):
        parts = sim.get(local, [])
        if not parts:
            continue
        q = []
        for p, v, age, sz, rot, alpha, rgb, rgb1, lin, born, d in parts:
            q.append((R @ p + t, R @ v, age, sz, rot, alpha * e.amul, np.asarray(rgb) * e.col,
                      None if rgb1 is None else np.asarray(rgb1) * e.col, R @ lin, born, R @ d))
        out.append((em, q, G @ e.cm))
    if e.mdl is not None and 0 <= local < e.mdl['frames']:
        out.append(('MODEL', model_tris(e, local, G @ e.cm), None))
    return out


def model_tris(e, age, M):
    """v20: e's .efc model at its age (frames), placed by M (bone x call): [(world pos, uv, img, tri, wrap, rgb,
    alpha, add, bias)]"""
    md = e.mdl
    posed = NP.pose(md['items'], md['bones'], md['bind'], md['omo'], int(min(age, md['frames'] - 1)))
    out = []
    for j, it in enumerate(posed):
        g = md['gain'][j]
        g = g[int(min(age, len(g) - 1))]
        P = np.c_[it['pos'], np.ones(len(it['pos']))] @ M.T
        out.append((P[:, :3], it['uv'], it['img'], it['tri'], it['wrap'], np.array(g[:3]) * e.col,
                    float(g[3]) if len(g) > 3 else 1.0, md['add'][j], md['bias'][j]))
    return sorted(out, key=lambda t: t[8])


def draw_model_tris(rgb, tris, to_px, depth_axis=None):
    """v20: rasterise model_tris into rgb [h, w, 3] (0-1): to_px(world [n, 3]) -> (sx, sy); texture x colour, alpha
    x the gain's; added (A_ADD) or alpha-blended (A_AB) over what is there; no depth test (effects draw after him)"""
    h, w = rgb.shape[:2]
    for pos, uv, img, tri, wrap, col, galpha, add, _b in tris:
        sx, sy = to_px(pos)
        th, tw = img.shape[:2]
        for t in tri:
            x0, y0 = sx[t], sy[t]
            area = (x0[1] - x0[0]) * (y0[2] - y0[0]) - (x0[2] - x0[0]) * (y0[1] - y0[0])
            if abs(area) < 1e-9:
                continue
            lx, hx = int(max(0, x0.min())), int(min(w - 1, x0.max()) + 1)
            ly, hy = int(max(0, y0.min())), int(min(h - 1, y0.max()) + 1)
            if hx <= lx or hy <= ly:
                continue
            ys, xs = np.mgrid[ly:hy, lx:hx] + 0.5
            w0 = ((x0[1] - xs) * (y0[2] - ys) - (x0[2] - xs) * (y0[1] - ys)) / area
            w1 = ((x0[2] - xs) * (y0[0] - ys) - (x0[0] - xs) * (y0[2] - ys)) / area
            w2 = 1 - w0 - w1
            ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not ins.any():
                continue
            u = w0 * uv[t[0], 0] + w1 * uv[t[1], 0] + w2 * uv[t[2], 0]
            v = w0 * uv[t[0], 1] + w1 * uv[t[1], 1] + w2 * uv[t[2], 1]
            tx = np.clip((NP._wrap(u, wrap[0]) * tw).astype(int), 0, tw - 1)
            ty = np.clip((NP._wrap(v, wrap[1]) * th).astype(int), 0, th - 1)
            tex = img[ty, tx].astype(np.float64) / 255.0
            a = (tex[..., 3] if tex.shape[-1] > 3 else np.ones(tex.shape[:2])) * galpha
            c = tex[..., :3] * col
            yi, xi = (ys[ins] - 0.5).astype(int), (xs[ins] - 0.5).astype(int)
            if add:
                rgb[yi, xi] = np.clip(rgb[yi, xi] + c[ins] * a[ins][:, None], 0, 1)
            else:
                aa = np.clip(a[ins], 0, 1)[:, None]
                rgb[yi, xi] = rgb[yi, xi] * (1 - aa) + np.clip(c[ins], 0, 1) * aa
    return rgb


# ------------------------------------------------------------------ drawing
class View:
    """a panel: world x0..x1 (Z), y0..y1, ppu pixels a unit"""
    def __init__(self, x0, y1, ppu, w, h):
        self.x0, self.y1, self.ppu, self.w, self.h = x0, y1, ppu, w, h
        self.x1, self.y0 = x0 + w / ppu, y1 - h / ppu

    def px(self, x, y):
        return (x - self.x0) * self.ppu, (self.y1 - y) * self.ppu


def model_image(posed, v):
    """the model drawn into the panel (BG elsewhere) + a mask of his pixels"""
    span = max(v.w, v.h) / v.ppu
    size = max(v.w, v.h)
    cx, cy = v.x0 + span / 2, v.y1 - span / 2
    img = NP.draw(posed, size, (cx, cy, span), yaw=90)
    img = img[:v.h, :v.w]
    mask = np.any(img != np.array(NP.BG, np.uint8), axis=2)
    return img, mask


def compose(v, posed, fx_items, grid=True, floor=None):
    """background, the model, the particles -> uint8 [h, w, 3]"""
    base = np.zeros((v.h, v.w, 3)) + np.array(BG) / 255.0
    if grid:
        for gx in range(int(math.ceil(v.x0 / 10)) * 10, int(v.x1) + 1, 10):
            px = int((gx - v.x0) * v.ppu)
            if 0 <= px < v.w:
                base[:, px] = base[:, px] * 0.6 + 0.4 * np.array((40, 44, 58)) / 255.0
        for gy in range(int(math.ceil(v.y0 / 10)) * 10, int(v.y1) + 1, 10):
            py = int((v.y1 - gy) * v.ppu)
            if 0 <= py < v.h:
                base[py, :] = base[py, :] * 0.6 + 0.4 * np.array((40, 44, 58)) / 255.0
    if floor is not None:
        py = int((v.y1 - floor) * v.ppu)
        if 0 <= py < v.h:
            base[py:, :] = np.array((34, 38, 30)) / 255.0
            base[py:py + 2, :] = np.array((120, 200, 110)) / 255.0
    if posed is not None:
        img, mask = model_image(posed, v)
        base[mask] = img[mask] / 255.0
    cv = FX.Canvas.__new__(FX.Canvas)
    cv.x0, cv.y1, cv.ppu, cv.w, cv.h = v.x0, v.y1, v.ppu, v.w, v.h
    cv.rgb = base
    for em, parts, cm in fx_items:
        if isinstance(em, str):               # v20: an effect's model (fx_parts' 'MODEL' item)
            draw_model_tris(cv.rgb, parts, lambda p: ((p[:, 2] - v.x0) * v.ppu, (v.y1 - p[:, 1]) * v.ppu))
            continue
        FX.draw(cv, em, parts, cm)
    return cv.image()


def capsule(dr, v, p1, p2, r, col, alpha=90, width=2):
    (x1, y1), (x2, y2) = v.px(*p1), v.px(*p2)
    rr = r * v.ppu
    fill = col + (alpha,)
    line = col + (235,)
    if math.hypot(x2 - x1, y2 - y1) < 0.5:
        dr.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=fill, outline=line, width=width)
        return
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * rr, dx / L * rr
    dr.polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], fill=fill)
    for (cx, cy) in ((x1, y1), (x2, y2)):
        dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fill)
    dr.line([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny)], fill=line, width=width)
    dr.line([(x1 - nx, y1 - ny), (x2 - nx, y2 - ny)], fill=line, width=width)
    for (cx, cy) in ((x1, y1), (x2, y2)):
        dr.arc([cx - rr, cy - rr, cx + rr, cy + rr], 0, 360, fill=line, width=width)


def box_world(a, mats):
    G = mats(a[3])
    p1 = G @ np.array([F(a, 10), F(a, 11), F(a, 12), 1.0])
    q = [F(a, 41), F(a, 42), F(a, 43)]
    p2 = G @ np.array(q + [1.0]) if all(map(math.isfinite, q)) and any(abs(x) > 1e-6 for x in q) else p1
    return (p1[2], p1[1]), (p2[2], p2[1]), F(a, 9) * SCALE


def draw_boxes(im, v, boxes, mats, labels=True, font=None):
    from PIL import Image, ImageDraw
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    tags = []
    for bid in sorted(boxes, key=lambda b: -b):
        a = boxes[bid]
        part = a[2]
        p1, p2, r = box_world(a, mats)
        col = COL_LINE if part == 0 else COL_PULL if part == 1 else COL_BODY
        capsule(dr, v, p1, p2, r, col, alpha={0: 30, 1: 90, 2: 28}[part], width=1 if part == 2 else 2)
        if part == 1:                                    # the pull's direction
            ang = a[5]
            cx, cy = v.px(*p1)
            d = 1 if ang == 270 else -1
            dr.line([(cx, cy - 6 * d), (cx, cy + 10 * d)], fill=(255, 255, 255, 255), width=2)
            dr.polygon([(cx - 5, cy + 6 * d), (cx + 5, cy + 6 * d), (cx, cy + 13 * d)], fill=(255, 255, 255, 255))
        if part == 0:
            tags.append(('line', p1, p2, (F(a, 43) + F(a, 9)) * SCALE if a[3] == 0 else r))
        elif part == 1:
            tags.append(('pull', p1, p2, r))
    out = Image.alpha_composite(im.convert('RGBA'), ov)
    if labels:
        d2 = ImageDraw.Draw(out)
        for kind, p1, p2, r in tags:
            x, y = v.px(*p1)
            if kind == 'line':
                ex = min(v.px(*p2)[0], v.w - 4)
                txt = 'LINE  17%  48deg' + ('  -> reaches %.0f units ahead' % r if v.px(*p2)[0] > v.w else '')
                text(d2, (max(x + 30, 4), y - 6.5 * v.ppu - 15), txt, COL_LINE + (255,), font)
                if v.px(*p2)[0] > v.w:
                    d2.polygon([(ex, y - 6), (ex, y + 6), (ex + 4, y)], fill=(255, 255, 255, 255))
            else:
                text(d2, (x + r * v.ppu + 4, y - 6), 'PULL', COL_PULL + (255,), font)
    return out.convert('RGB')


def text(dr, xy, s, col=(230, 230, 235), font=None, shadow=True):
    if shadow:
        dr.text((xy[0] + 1, xy[1] + 1), s, fill=(0, 0, 0), font=font)
    dr.text(xy, s, fill=col, font=font)


def phase(k, air, hit=None):
    if k == 1:
        return 'B pressed (SpecialN)'
    if k <= GO:
        s = 'startup: the charge animation at rate 1 (no charge; releases by itself)'
    elif k == GO + 1:
        s = 'the punch (SpecialN%sDash), rate 1' % ('Air' if air else '')
    elif k == PULL:
        s = 'PULL windboxes (frame 23 only)'
    elif k == LINE0:
        s = 'LINE out: half its length (the 1-frame travel); its effect\'s near half'
    elif k <= LINE1:
        s = 'LINE: full length, 1101 units'
    elif k <= END:
        s = 'recovery: the rest of the punch at rate 0.729 (60 frames)'
    else:
        s = 'actionable (frame %d on)' % (END + 1)
    if air:
        if 2 <= k < LINE0:
            s += ' | gravity x0.75'
        elif LINE0 <= k <= LINE0 + 7:
            s += ' | AIR STALL (vy 0, 8 frames)'
        elif LINE0 + 8 <= k <= END:
            s += ' | gentle fall (+0.025 / f, max 0.6)'
    return s


def load_font(size):
    from PIL import ImageFont
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf',
              '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ------------------------------------------------------------------ the stage panel
class Stage:
    def __init__(self, fd, bf):
        import lvd
        self.poly, self.blast, self.cam, self.bf = None, (-240.0, 240.0, 180.0, -115.0), None, None
        if fd and os.path.exists(fd):
            L = lvd.LVD(fd)
            self.poly = [tuple(p) for p in L.collisions[0].verts]
            b = L.blast[0]
            self.blast = (b.left, b.right, b.top, b.bottom)
            if L.camera:
                c = L.camera[0]
                self.cam = (c.left, c.right, c.top, c.bottom)
        if self.poly is None:
            self.poly = [(-86.9, 0), (86.9, 0), (86.9, -7.5), (59, -37), (0, -65.5), (-59, -37), (-86.9, -7.5)]
        if bf and os.path.exists(bf):
            L = lvd.LVD(bf)
            b = L.blast[0]
            edge = max(abs(x) for x, _y in L.collisions[0].verts)
            self.bf = (b.left, b.right, b.top, b.bottom, edge)


def wide_panel(stage, gm_x, gm_y, posed, fx_items, boxes, mats, dummy=None, trail=(), font=None, title=''):
    from PIL import Image, ImageDraw
    x0, x1 = -290.0, 1090.0
    ppu = W / (x1 - x0)
    y1 = 215.0
    v = View(x0, y1, ppu, W, H_WIDE)
    img = compose(v, None, fx_items, grid=False)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im, 'RGBA')
    bl, br, bt, bb = stage.blast
    # blast zones: outside shaded
    for rect in ((x0, y1, bl, v.y0), (br, y1, x1, v.y0), (bl, y1, br, bt), (bl, bb, br, v.y0)):
        (ax, ay), (bx, by) = v.px(rect[0], rect[1]), v.px(rect[2], rect[3])
        dr.rectangle([ax, ay, bx, by], fill=(120, 20, 30, 55))
    (ax, ay), (bx, by) = v.px(bl, bt), v.px(br, bb)
    dr.rectangle([ax, ay, bx, by], outline=(255, 90, 90, 220), width=1)
    if stage.cam:
        cl, cr, ct, cb = stage.cam
        (ax, ay), (bx, by) = v.px(cl, ct), v.px(cr, cb)
        for xx in range(int(ax), int(bx), 8):
            dr.line([(xx, ay), (xx + 4, ay)], fill=(140, 140, 160, 160))
            dr.line([(xx, by), (xx + 4, by)], fill=(140, 140, 160, 160))
    dr.polygon([v.px(x, y) for x, y in stage.poly], fill=(70, 74, 92, 255), outline=(150, 220, 140, 255))
    text(dr, (v.px(br, 0)[0] + 3, v.px(0, bt)[1] + 2), 'FD blast zone %+.0f' % br, (255, 120, 120), font)
    text(dr, (v.px(-80, 0)[0], v.px(0, -70)[1] + 4), 'Final Destination (End_f LVD)', (170, 175, 190), font)
    # distance ruler from him
    for d in range(0, 1101, 100):
        px, py = v.px(gm_x + d, v.y0)
        dr.line([(px, H_WIDE - 9), (px, H_WIDE - 1)], fill=(200, 200, 210, 200))
        if d and d % 200 == 0:
            text(dr, (px - 12, H_WIDE - 22), '%d' % d, (180, 180, 195), font, shadow=False)
    m = gm_x + 1057
    px = v.px(m, 0)[0]
    for yy in range(4, H_WIDE - 26, 6):
        dr.line([(px, yy), (px, yy + 3)], fill=(255, 210, 80, 200))
    s = 'the farthest blast zone from any stage edge (README): 1057 ahead ->'
    text(dr, (px - 6 - dr.textlength(s, font=font), 4), s, (255, 210, 80), font)
    if stage.bf:
        text(dr, (6, 4), 'Battlefield: blast %+.0f / %+.0f, top %.0f, bottom %.0f; edges +-%.0f' % stage.bf,
             (170, 175, 190), font)
    # his boxes (the line) and him
    for a in boxes.values():
        if a[2] != 0:
            continue
        p1, p2, r = box_world(a, mats)
        (ax, ay), (bx, by) = v.px(*p1), v.px(*p2)
        # v22: a see-through band (its edges solid): the effects down its middle show through (they were under a
        # solid bar)
        w_ = max(2, int(2 * r * ppu))
        dr.line([(ax, ay), (bx, by)], fill=COL_LINE + (70,), width=w_)
        for e_ in (-w_ / 2.0, w_ / 2.0):
            dr.line([(ax, ay + e_), (bx, by + e_)], fill=COL_LINE + (230,), width=1)
        text(dr, (bx - 70, by - 18), 'line end %+.0f' % (p2[0] - gm_x + r), COL_LINE, font)
    if posed is not None:
        mv = View(gm_x - 24, gm_y + 40, ppu * 2.2, 110, 110)
        mi, mask = model_image(posed, mv)
        # rendered at 2.2x the wide panel's scale, shrunk back: drawn to scale
        small = Image.fromarray(mi).resize((50, 50))
        msk = Image.fromarray((mask * 255).astype(np.uint8)).resize((50, 50))
        px, py = v.px(gm_x - 24, gm_y + 40)
        im.paste(small, (int(px), int(py)), msk)
        dr = ImageDraw.Draw(im, 'RGBA')
    if trail:
        pts = [v.px(x, y) for x, y in trail]
        for i in range(0, len(pts) - 1, 2):
            dr.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 200), width=1)
    if dummy is not None:
        dx, dy, ko = dummy
        px, py = v.px(dx, dy)
        dr.ellipse([px - 4, py - 9, px + 4, py + 1], fill=(200, 200, 205, 255), outline=(0, 0, 0, 255))
        if ko:
            text(dr, (px - 30, py - 26), 'KO!', (255, 230, 90), font)
    text(dr, (6, 19), title, (220, 220, 230), font)
    return im


# ------------------------------------------------------------------ the dummy
def knockback(dmg, kbg, bkb, pct, weight):
    p, d = pct + dmg, dmg
    return ((p / 10.0 + p * d / 20.0) * 200.0 / (weight + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def dummy_path(x0, y0, launch_frame, pct, blast, n):
    """{frame: (x, y, ko)} from the launch (approximation: no DI, gravity 0.087 capped at 1.5)"""
    kb = knockback(17.0, 75, 80, pct, 100)
    sp = kb * 0.03
    ang = math.radians(48)
    hitstun = int(kb * 0.4)
    x, y, vg = x0, y0, 0.0
    out, ko = {}, None
    flight = launch_frame + max(hitstun, int(sp / 0.051))       # the launch's own frames (not a later fall)
    bl, br, bt, bb = blast
    for k in range(launch_frame, n + 1):
        if ko is None:
            x += sp * math.cos(ang)
            y += sp * math.sin(ang) + vg
            sp = max(0.0, sp - 0.051)
            vg = max(-1.5, vg - 0.087)
            if (x > br or x < bl or y > bt or y < bb) and k <= flight:
                ko = k
        out[k] = (x, y, ko is not None)
    return out, kb, hitstun, ko


def draw_dummy(dr, v, x, y, shake=0.0, launched=False, font=None):
    px, py = v.px(x + shake, y)
    s = v.ppu
    h, w = 15 * s, 4.5 * s
    col = (205, 205, 212, 255)
    dr.rounded_rectangle([px - w, py - h, px + w, py - 3 * s], radius=int(w), fill=col, outline=(0, 0, 0, 255))
    dr.ellipse([px - 3.2 * s, py - h - 6 * s, px + 3.2 * s, py - h + 0.4 * s], fill=col, outline=(0, 0, 0, 255))
    dr.line([(px - 2 * s, py - 3 * s), (px - 2.5 * s, py)], fill=(0, 0, 0, 255), width=max(1, int(s)))
    dr.line([(px + 2 * s, py - 3 * s), (px + 2.5 * s, py)], fill=(0, 0, 0, 255), width=max(1, int(s)))
    text(dr, (px - 22, py + 4), 'dummy', (200, 200, 210), font)


# ------------------------------------------------------------------ frames
QUAKE_NAME = {2: 's', 3: 's', 4: 'm', 5: 'l', 6: 'xl', 7: 'pow_block'}   # docs/native-notes.md "Camera quakes"


def shake_label(dr, sim, k, right_top, font, show=12):
    """the quakes / rumbles the MSC asked for within the last `show` frames, right-aligned at right_top"""
    lines = []
    for r in sim[max(0, k - show):k]:
        for sid, a in r.get('cam', ()):
            if sid == 0xD and a[0] == 3:
                lines.append('SCREEN SHAKE from frame %d: quake kind %d "%s"' % (r['k'], a[1], QUAKE_NAME.get(a[1], '?')))
            elif sid == 0xE:
                lines.append('RUMBLE 0x%X from frame %d' % (a[1], r['k']))
    for i, t in enumerate(lines[-3:]):
        text(dr, (right_top[0] - dr.textlength(t, font=font), right_top[1] + 15 * i), t, (255, 150, 90), font)


def corner_note(dr, font, extra=''):
    """what is approximated, in the bottom-right corner"""
    s = ('APPROXIMATED: effects (the real Little Mac / common particles drawn by a CPU stage-1 renderer: no shaders, '
         'no bloom; dust at 40% opacity)' + extra)
    text(dr, (W - 8 - dr.textlength(s, font=font), H_TOP + H_WIDE + H_BAR - 16), s, (255, 200, 120), font)


def legend(im, y, font, gif_note):
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im, 'RGBA')
    dr.rectangle([0, y, W, y + H_BAR], fill=(14, 15, 20, 255))
    items = ((COL_LINE, 'line (id 0): 17%, 48deg, BKB 80 / KBG 75, hitlag x2, SDI x0, wins clanks; frames 24-27'),
             (COL_PULL, 'pull windboxes (ids 1-2): 0%, WBKB 90, 270deg (+90deg below in the air); frame 23 only'),
             (COL_BODY, 'body boxes (ids 3-7): projectile nullify (no damage, hit no one); frames 4-58'))
    for i, (c, s) in enumerate(items):
        yy = y + 5 + i * 15
        dr.rectangle([8, yy + 2, 22, yy + 12], fill=c + (160,), outline=c + (255,))
        text(dr, (28, yy), s, (215, 215, 222), font, shadow=False)
    text(dr, (8, y + 51), gif_note, (150, 155, 170), font, shadow=False)


def render_frames(args):
    from PIL import Image, ImageDraw
    font = load_font(11)
    big = load_font(15)
    model = Model(args.model, args.pac)
    NP_BONES[:] = model.names
    lm, cmn = Bank(args.lm_fx), Bank(args.common_fx)

    def bank_of(g):
        return lm.emitters(g) if (g >> 16) == 0x329 else cmn.emitters(g)

    def model_of(g):
        return lm.model(g) if (g >> 16) == 0x329 else cmn.model(g)
    stage = Stage(args.fd, args.bf)
    note = ('frame = game frame (1 = the B press); GIF at 50 fps (0.83x; the MP4 is 60 fps), replays at 1/4 speed. '
            'Exact: timing, pose, boxes, position (the MSC simulated).')

    def prepare(air, hit_at=None, n=END + 5):
        sim = simulate_move(args.msc, air=air, hit_at=hit_at, n=n)
        clock, c = [], 0
        for r in sim:
            c += 0 if r['frozen'] else 1
            clock.append(c)
        fxs = build_effects(sim, bank_of, args.effect_bin, air, model, clock, model_of)
        return sim, clock, fxs

    def state(sim, k, air, ox=0.0, oy=0.0):
        r = sim[k - 1]
        w = model.world(r['mot'], r['mf'], air)
        place = place_matrix(r['x'] + ox, r['y'] + oy)
        return r, w, place, (lambda b: bone_matrix(w, b, place))

    frames = []         # (image, duration ms, tag)

    # ---- clip 1: whiff, ground (left) and air (right), the stage below
    gsim, gclock, gfx = prepare(False)
    asim, aclock, afx = prepare(True)
    gm_wide_x = -60.0
    clip1 = []
    for k in range(1, len(gsim) + 1):
        canvas = Image.new('RGB', (W, H_TOP + H_WIDE + H_BAR), BG)
        for side, (sim, clock, fxs, air) in enumerate(((gsim, gclock, gfx, False), (asim, aclock, afx, True))):
            r, w, place, mats = state(sim, k, air)
            v = View(-22.0, 58.0 if not air else 31.0, 5.0, W // 2, H_TOP)
            posed = model.posed(w, place)
            items = [it for e in fxs for it in fx_parts(e, k, clock, mats)]
            img = compose(v, posed, items, floor=0.0 if not air else None)
            im = draw_boxes(Image.fromarray(img), v, r['boxes'], mats, font=font)
            dr = ImageDraw.Draw(im, 'RGBA')
            if air:
                py0 = v.px(0, 0)[1]
                for xx in range(0, W // 2, 10):
                    dr.line([(xx, py0), (xx + 5, py0)], fill=(120, 200, 255, 120))
                text(dr, (W // 2 - 150, py0 - 14), 'his height at the B press', (120, 200, 255), font, shadow=False)
                text(dr, (8, H_TOP - 36), 'height: %+.1f from the B press   vy %+.3f / frame' % (r['y'], r['vy']),
                     (150, 210, 255), font)
            text(dr, (8, 6), ('AIR' if air else 'GROUND') + '  frame %d' % k, (255, 255, 255), big)
            shake_label(dr, sim, k, (W // 2 - 8, 6), font)
            ph = phase(k, air).split(' | ')
            text(dr, (8, 26), ph[0], (215, 225, 240), font)
            if len(ph) > 1:
                text(dr, (8, 41), ph[1], (150, 210, 255), font)
            text(dr, (8, H_TOP - 20), '%s f%.1f  x%.4g' % (MOT.get(r['mot'], 'Wait' if not air else 'Fall')[3:],
                                                           r['mf'], r['rate']), (150, 150, 165), font)
            canvas.paste(im, (side * (W // 2), 0))
        ImageDraw.Draw(canvas).line([(W // 2, 0), (W // 2, H_TOP)], fill=(80, 80, 100), width=2)
        # the stage
        r, w, place, mats = state(gsim, k, False, gm_wide_x)
        posed = model.posed(w, place)
        items = [it for e in gfx for it in fx_parts(e, k, gclock, mats, gm_wide_x)]
        wi = wide_panel(stage, r['x'] + gm_wide_x, 0.0, posed, items, r['boxes'], mats, font=font,
                        title='wide: the ground version from FD\'s left spawn (x %.0f), to scale' % gm_wide_x)
        canvas.paste(wi, (0, H_TOP))
        legend(canvas, H_TOP + H_WIDE, font, note)
        corner_note(ImageDraw.Draw(canvas), font)
        clip1.append(canvas)
    frames += [(im, 20, 'w%d' % (i + 1)) for i, im in enumerate(clip1)]
    frames[-1] = (frames[-1][0], 800, frames[-1][2])
    for i in range(18, 33):                               # the release at 1/4 speed
        im = clip1[i].copy()
        text(ImageDraw.Draw(im), (W // 2 - 60, H_TOP - 40), 'REPLAY x0.25', (255, 230, 90), big)
        frames.append((im, 80, 'r%d' % (i + 1)))
    frames[-1] = (frames[-1][0], 600, frames[-1][2])

    # ---- clip 2: on hit (ground), a dummy 45 units ahead
    gm_x = -60.0
    dx0 = gm_x + 45.0
    launch = LINE0 + HITSTOP + 1
    path, kb, hitstun, ko = dummy_path(dx0, 0.0, launch, args.pct, stage.blast, launch + 200)
    n2 = min(ko + 16, launch + 150) if ko else launch + hitstun + 12
    hsim, hclock, hfx = prepare(False, hit_at=LINE0, n=n2)
    ko_pct = next((p for p in range(0, 400) if dummy_path(dx0, 0.0, launch, p, stage.blast, launch + 300)[3]), None)
    flash_frames = {}
    snd_k = next((r['k'] for r in hsim if r['snd']), None)
    for r in hsim:
        for a in r['fx']:
            if a[0] == 0x272c and a[1] == 0x3290001:
                flash_frames[r['k']] = 'WHITE' if F(a, 17) > 200 else 'blue'
    for k in range(1, n2 + 1):
        r, w, place, mats = state(hsim, k, False, gm_x)
        v = View(gm_x - 22.0, 58.0, 5.0, W, H_TOP)
        posed = model.posed(w, place)
        items = [it for e in hfx for it in fx_parts(e, k, hclock, mats, gm_x)]
        img = compose(v, posed, items, floor=0.0)
        im = draw_boxes(Image.fromarray(img), v, r['boxes'], mats, font=font)
        dr = ImageDraw.Draw(im, 'RGBA')
        if k < launch:
            shake = (0.8 if k % 2 else -0.8) if LINE0 < k < launch else 0.0
            draw_dummy(dr, v, dx0, 0.0, shake, font=font)
        else:
            x, y, gone = path[k]
            if not gone:
                draw_dummy(dr, v, x, y, font=font)
            pts = [v.px(*path[j][:2]) for j in range(launch, k + 1)]
            if len(pts) > 1:
                dr.line(pts, fill=(255, 255, 255, 140), width=1)
        hs = [rr for rr in hsim[:k] if rr['frozen']]
        line2 = phase(k if k <= LINE0 else max(LINE0, k - HITSTOP) if not hsim[k - 1]['frozen'] else LINE0, False)
        if hsim[k - 1]['frozen']:
            line2 = 'HITSTOP %d / %d (hitlag x2; both frozen; SDI x0)' % (len(hs), HITSTOP)
        text(dr, (8, 6), 'ON HIT (ground)  frame %d' % k, (255, 255, 255), big)
        shake_label(dr, hsim, k, (W - 8, 6), font)
        text(dr, (8, 26), line2, (215, 225, 240), font)
        if k in flash_frames or any(kk in flash_frames for kk in (k - 1,)):
            f = flash_frames.get(k) or flash_frames.get(k - 1)
            text(dr, (8, 42), 'line + arm flash: %s  (redrawn every 2 frames for 12 frames, then blue)' % f,
                 (255, 255, 255) if f == 'WHITE' else (120, 170, 255), font)
        if snd_k and snd_k <= k < snd_k + 25:
            text(dr, (W // 2 - 40, 42), 'SOUND (frame %d): snd_se_LittlemacG_KOgeuge_Burst' % snd_k, (255, 230, 90),
                 font)
        if k >= launch:
            text(dr, (8, H_TOP - 36), 'dummy: weight 100 at %d%%: KB %.0f, launch %.2f / frame at 48deg, hitstun %d%s'
                 % (args.pct, kb, kb * 0.03, hitstun, ('   KO on frame %d' % ko) if ko else
                    '   (from this spot it KOs from %s%%)' % ko_pct), (230, 230, 240), font)
        text(dr, (8, H_TOP - 20), '%s f%.1f  x%.4g' % (MOT.get(r['mot'], 'Wait')[3:], r['mf'], r['rate']),
             (150, 150, 165), font)
        canvas = Image.new('RGB', (W, H_TOP + H_WIDE + H_BAR), BG)
        canvas.paste(im, (0, 0))
        trail = [path[j][:2] for j in range(launch, k + 1)] if k >= launch else ()
        dm = (dx0, 0.0, False) if k < launch else path[k]
        wi = wide_panel(stage, gm_x + r['x'], 0.0, posed, items, r['boxes'], mats, dummy=dm, trail=trail, font=font,
                        title='wide: the hit, to scale (him at x %.0f, the dummy at %.0f)' % (gm_x, dx0))
        canvas.paste(wi, (0, H_TOP))
        legend(canvas, H_TOP + H_WIDE, font, note)
        corner_note(ImageDraw.Draw(canvas), font, '; dummy flight')
        frames.append((canvas, 20, 'h%d' % k))
    frames[-1] = (frames[-1][0], 1000, frames[-1][2])
    return frames, dict(kb=kb, hitstun=hitstun, ko=ko, launch=launch, ko_pct=ko_pct)


def title_card(s1, s2):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W, H_TOP + H_WIDE + H_BAR), (12, 13, 18))
    dr = ImageDraw.Draw(im)
    f1, f2 = load_font(26), load_font(14)
    dr.text((W // 2 - dr.textlength(s1, font=f1) / 2, 250), s1, fill=(240, 240, 250), font=f1)
    dr.text((W // 2 - dr.textlength(s2, font=f2) / 2, 295), s2, fill=(160, 190, 255), font=f2)
    return im


def release_closeup(args, path, frames=(24, 26, 29), yaw=50.0):
    """v20: a close-up of the release (ground and air): side views with every effect (his arm's bones marked:
    RShoulderJ red, RArmJ green, RHandN blue) and 3/4 views (yaw degrees about his Y) with the effects' models only
    (the particles' renderer draws the side alone)"""
    from PIL import Image, ImageDraw
    font = load_font(11)
    model = Model(args.model, args.pac)
    NP_BONES[:] = model.names
    lm, cmn = Bank(args.lm_fx), Bank(args.common_fx)

    def bank_of(g):
        return lm.emitters(g) if (g >> 16) == 0x329 else cmn.emitters(g)

    def model_of(g):
        return lm.model(g) if (g >> 16) == 0x329 else cmn.model(g)
    th = math.radians(yaw)
    R = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
    cols = []
    for air in (False, True):
        sim = simulate_move(args.msc, air=air, n=max(frames) + 1)
        clock, c = [], 0
        for r in sim:
            c += 0 if r['frozen'] else 1
            clock.append(c)
        fxs = build_effects(sim, bank_of, args.effect_bin, air, model, clock, model_of)
        rows = []
        for k in frames:
            r = sim[k - 1]
            w = model.world(r['mot'], r['mf'], air)
            place = place_matrix(r['x'], r['y'])

            def mats(b, w=w, place=place):
                return bone_matrix(w, b, place)
            posed = model.posed(w, place)
            hand = mats(0x17)[:3, 3]
            v = View(hand[2] - 34, hand[1] + 22, 9.0, 480, 380)
            im = Image.fromarray(compose(v, posed, [it for e in fxs for it in fx_parts(e, k, clock, mats)]))
            dr = ImageDraw.Draw(im)
            for b, cc in ((0x15, (255, 60, 60)), (0x16, (60, 255, 60)), (0x17, (60, 170, 255))):
                px, py = v.px(mats(b)[2, 3], mats(b)[1, 3])
                dr.ellipse([px - 3, py - 3, px + 3, py + 3], outline=cc)
            text(dr, (6, 4), '%s frame %d: side' % ('AIR' if air else 'GROUND', k), (255, 255, 255), font)
            span, size = 380 / 9.0, 380
            q = hand @ R.T
            cx, cy = q[0] - 8, q[1] - 3
            img = NP.draw(posed, size, (cx, cy, span), yaw=yaw).astype(np.float64) / 255.0
            for e in fxs:
                if e.mdl is None or k < e.birth or (e.kill is not None and k >= e.kill):
                    continue
                local = (clock[k - 1] - clock[e.birth - 1]) if e.follow else k - e.birth
                if 0 <= local < e.mdl['frames']:
                    G = mats(e.bone) if e.follow else e.fixed
                    draw_model_tris(img, model_tris(e, local, G @ e.cm),
                                    lambda p: ((((p @ R.T)[:, 0] - cx) / span + 0.5) * size,
                                               (0.5 - ((p @ R.T)[:, 1] - cy) / span) * size))
            im2 = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
            text(ImageDraw.Draw(im2), (6, 4), '3/4 (%.0f deg): effect models only' % yaw, (255, 255, 255), font)
            row = Image.new('RGB', (480 + size, 380), BG)
            row.paste(im, (0, 0))
            row.paste(im2, (480, 0))
            rows.append(row)
        col = Image.new('RGB', (rows[0].width, 380 * len(rows)), BG)
        for i, rr in enumerate(rows):
            col.paste(rr, (0, 380 * i))
        cols.append(col)
    out = Image.new('RGB', (cols[0].width * 2 + 4, cols[0].height), (80, 80, 100))
    out.paste(cols[0], (0, 0))
    out.paste(cols[1], (cols[0].width + 4, 0))
    out.save(path)


def slash_strip(args, path, frames=(24, 25, 26, 28, 30)):
    """v22: the slash travelling out with the line (ground, a whiff): each frame twice, the near 480 units (2 px a unit)
    and the whole line (0.8 px a unit), every effect drawn, the line hitbox's edges (red) over them, his model in the
    near view"""
    from PIL import Image, ImageDraw
    font, big = load_font(11), load_font(13)
    model = Model(args.model, args.pac)
    NP_BONES[:] = model.names
    lm, cmn = Bank(args.lm_fx), Bank(args.common_fx)

    def bank_of(g):
        return lm.emitters(g) if (g >> 16) == 0x329 else cmn.emitters(g)
    sim = simulate_move(args.msc, air=False, n=max(frames) + 1)
    clock = list(range(1, len(sim) + 1))
    fxs = build_effects(sim, bank_of, args.effect_bin, False, model, clock)
    rows = []
    for k in frames:
        r = sim[k - 1]
        w = model.world(r['mot'], r['mf'], False)
        place = place_matrix(r['x'], r['y'])

        def mats(b, w=w, place=place):
            return bone_matrix(w, b, place)
        posed = model.posed(w, place)
        items = [it for e in fxs for it in fx_parts(e, k, clock, mats)]
        for (x0, ppu, h, wide) in ((-30.0, 2.0, 110, False), (-30.0, 0.8, 70, True)):
            v = View(r['x'] + x0, 9.2 + h / 2.0 / ppu, ppu, W, h)
            im = Image.fromarray(compose(v, None if wide else posed, items, grid=False))
            dr = ImageDraw.Draw(im, 'RGBA')
            for a in r['boxes'].values():
                if a[2] != 0:
                    continue
                p1, p2, rr = box_world(a, mats)
                for e_ in (-rr, rr):
                    dr.line([v.px(p1[0], p1[1] + e_), v.px(p2[0], p2[1] + e_)], fill=COL_LINE + (200,), width=1)
            for z in range(0, 1200, 100):
                px_ = v.px(r['x'] + z, 0)[0]
                if 0 <= px_ < W:
                    dr.line([(px_, h - 6), (px_, h - 1)], fill=(150, 150, 165, 200))
                    if wide or z % 100 == 0:
                        text(dr, (px_ + 2, h - 16), '%d' % z, (150, 150, 165), font, shadow=False)
            ph = 'the line half out (to 509)' if r['boxes'].get(0) and k == LINE0 else \
                'the line full (to 1010)' if r['boxes'].get(0) else 'the line gone (from 28): the slash playing out'
            text(dr, (6, 4), 'GROUND frame %d%s: %s' % (k, '  (whole line)' if wide else '  (near 480 units)', ph),
                 (255, 255, 255), big)
            rows.append(im)
    out = Image.new('RGB', (W, sum(i.height for i in rows) + 2 * len(rows)), (80, 80, 100))
    y = 0
    for im in rows:
        out.paste(im, (0, y))
        y += im.height + 2
    out.save(path)


def save_gif(path, seq):
    """one palette for every frame (from a mosaic of them), no dithering: unchanged areas stay byte-identical, so
    each frame stores only what changed"""
    from PIL import Image
    ims = [f[0] for f in seq]
    pick = ims[::max(1, len(ims) // 24)]
    tw, th = W // 4, ims[0].size[1] // 4
    mos = Image.new('RGB', (tw * 6, th * ((len(pick) + 5) // 6)))
    for i, im in enumerate(pick):
        mos.paste(im.resize((tw, th)), ((i % 6) * tw, (i // 6) * th))
    # the overlay colours (and their blends over the background) get entries of their own: a 224-colour median cut of
    # the sample, then them
    key = [COL_LINE, COL_PULL, COL_BODY, (255, 255, 255), (255, 200, 120), (255, 210, 80), (120, 200, 255)]
    extra = [tuple(int(a * c[n] + (1 - a) * BG[n]) for n in range(3)) for c in key for a in (1.0, 0.63, 0.35, 0.12)]
    base = mos.quantize(colors=224, method=Image.Quantize.MEDIANCUT).getpalette()[:224 * 3]
    pal = Image.new('P', (1, 1))
    pal.putpalette(base + [v for c in extra for v in c] + [0] * (3 * (256 - 224 - len(extra))))
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in ims]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[f[1] for f in seq], loop=0, optimize=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    for o in ('--msc', '--effect-bin', '--pac', '--model', '--lm-fx', '--common-fx'):
        ap.add_argument(o, required=True)
    ap.add_argument('--fd')
    ap.add_argument('--bf')
    ap.add_argument('--pct', type=int, default=120)
    ap.add_argument('--no-mp4', action='store_true')
    ap.add_argument('--tag', default='v22')
    ap.add_argument('--c', help='the gigamac.c the --msc was built from (an older version\'s; default the checkout\'s)')
    args = ap.parse_args()
    global C_SOURCE
    C_SOURCE = args.c
    FX.S4_SHADERS = False
    FX.ULT_SHADERS = False
    os.makedirs(args.out, exist_ok=True)
    frames, info = render_frames(args)
    t1 = title_card('Giga Mac %s: neutral special (Flash Fist)' % args.tag, 'clip 1: whiffed, ground (left) and air (right)')
    t2 = title_card('clip 2: on hit', 'a weight-100 dummy at %d%%, 45 units ahead' % args.pct)
    k2 = next(i for i, f in enumerate(frames) if f[2].startswith('h'))
    seq = [(t1, 1400, 't1')] + frames[:k2] + [(t2, 1400, 't2')] + frames[k2:]
    base = os.path.join(args.out, 'GigaMac_%s_nspecial_preview' % args.tag)
    save_gif(base + '.gif', seq)
    stills = {'w23': '_f23_pull', 'w24': '_f24_line_half', 'w25': '_f25_line', 'w26': '_f26_line', 'w27': '_f27_gust',
              'h26': '_hit_flash',
              'h%d' % (info['launch'] + 12): '_hit_launch'}
    for im, _d, tag in seq:
        if tag in stills:
            im.save(base + stills.pop(tag) + '.png')
    release_closeup(args, base + '_f24_cone.png')
    slash_strip(args, base + '_slash_travel.png')
    if not args.no_mp4:
        try:
            p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
                                  '%dx%d' % seq[0][0].size, '-r', '60', '-i', '-', '-c:v', 'libx264', '-pix_fmt',
                                  'yuv420p', '-crf', '24', '-preset', 'medium', base + '.mp4'], stdin=subprocess.PIPE)
            for im, d, _tag in seq:
                reps = 1 if d == 20 else max(1, round(d / 1000 * 60))
                if d == 80:
                    reps = 4
                b = im.tobytes()
                for _ in range(reps):
                    p.stdin.write(b)
            p.stdin.close()
            p.wait()
        except OSError as ex:
            print('no mp4: %s' % ex)
    print('kb %.1f hitstun %d ko %s launch frame %d, KO from %s%%' % (info['kb'], info['hitstun'], info['ko'],
                                                                       info['launch'], info['ko_pct']))
    for f in sorted(os.listdir(args.out)):
        if f.startswith('GigaMac_%s_nspecial_preview' % args.tag):
            print('%s %d' % (os.path.join(args.out, f), os.path.getsize(os.path.join(args.out, f))))


if __name__ == '__main__':
    main()
