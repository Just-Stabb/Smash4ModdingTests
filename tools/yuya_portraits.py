#!/usr/bin/env python3
"""Yuya Fungami's Smash 4 portraits, rendered from his ASBR model (his own four colours) and framed as the user's UI
frames their other fighters.

  python3 -I tools/yuya_portraits.py render FBX_DIR OUT_DIR [--anim NAME] [--frame F] [--yaw Y] [--eye-chin PX]
  python3 -I tools/yuya_portraits.py build RENDER_DIR USER_UI ROS_CHR TEMPLATES OUT [--contact PNG] [--log TXT]

render  FBX_DIR is tools/xfbin_to_fbx.py's output for 4fgm01 (4fgm01_model.fbx, anims/, tex/ with col1-3/: the
        textures of ASBR's 4fgm01col0-3.xfbin). Untrusted data: read only, run with -I. Writes yuya_cN.png (RGBA,
        straight alpha, c0-c3 = ASBR's colours 1-4), yuya_head_cN.png (the head alone: face, hair, eyes, teeth, for
        the stock icon) and landmarks.json (eye midpoint, chin, head box, in the pictures' pixels).
        The look is ASBR's: cel shading with the model's own lit (_d) and shadow (_s) colour maps, a two-tone step
        on one key light, and an inverted-hull ink outline. Pose: dem_win_02_lp (his second victory pose), frame 0,
        turned YAW degrees (default -35: his body three-quarters and his face a little to
        the viewer's left, as the user's human fighters' portraits).
build   RENDER_DIR from render; USER_UI the user's own ui/replace/chr subset (chr_00 / chr_10 / chr_13 of their
        other fighters: the hexagon icons and the panel art); ROS_CHR vanilla Rosalina's chr folders (her sets are
        crops of one render, the framing every plain set keeps); TEMPLATES Yuya's phase 1 portraits (the files'
        format, size and GIDX texture id are kept, only the picture changes). Writes OUT/<set>/<set>_Yuya_NN.nut.

Framing (the user: "Every portrait must match the user's UI, framed like their other characters"). The anchor is a
face's eye midpoint E and its eye-to-chin height s (the same measure on every fighter, whatever their hair):
- chr_13 (the panel): E and s are the mean of the user's chr_13 human fighters (Marth, Ike, Link, Robin, measured on
  their pictures: E (228, 101), s 56 of 448 px); chr_11 / chr_12 / chr_90 are the same framing moved through
  Rosalina's sets, which are crops of her one chr_90 render (each set's fit into her chr_90 by
  ultimate_portraits.register_best), so Yuya's sets are crops of one render the way hers are.
- chr_70 (the full body): not a crop of her chr_90 (its fit scores 0.69: her chr_70 is a render of its own), so his
  whole figure is fitted into CHR70_BOX (rows 6 - 506 of 512), centred, as hers fills it.
- chr_00 / chr_10 (the hexagon icons): the user's own frame. The ring is the median of the user's 13 icons outside
  the inner hexagon (the ring is the same in every one, the art inside varies: fitted on the pixels that vary),
  the backdrop inside a smooth surface fitted on what those icons show of it. Measured on the user's human icons
  (Marth, Ike, Link, Robin, Hero): eyes at chr_00 (49, 53), chr_10 (92, 68), eye-chin 37.5 / 35 px, their chins at
  y 91 / 103 and their hair to the hexagon's top. Their anime faces are short for their heads (crown-chin ~2.2
  eye-chins) and Yuya's long jaw puts his at 2.28 with flat-top hair, so at their eye-chin his head left the top of the
  hexagon empty and read smaller: his head is sized and placed as theirs, crown near the top, chin where theirs are
  (chr_00 E (49, 50) s 40 of 128; chr_10 E (93, 63) s 40 of 192 x 128).
- stock_90: the head alone (yuya_head), fitted into the box Rosalina's head takes in her icon, with her icon's dark
  outline and drop shadow (ultimate_portraits.style_fit on her icon).
- chrn_11 / chrn_12 / chrn_40: "YUYA FUNGAMI" in the game's plate style (tools/sm4shclonetool plates: small capitals,
  outline, drop shadow) in Rosalina's plates' colours and layout; the game's own plates have no Y / F / G / M among
  the glyph sources here.
"""
import argparse
import glob
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'sm4shclonetool'))

ANIM = '4fgm01_dem_win_02_lp'
COLOURS = 4
COSTUME_COLOUR = [0, 1, 2, 3, 0, 1, 2, 3]          # Smash 4 costume _NN -> ASBR colour (c04-c07 repeat c00-c03)
HEAD_MESHES = ('face (1)', 'face (2)', 'eye_r', 'eye_l', 'teeth', 'tongue')
LIGHT = np.array([-0.45, 0.55, 0.70])                 # a key light from the viewer's upper left, in front
SS = 2                                                # supersampling
OUTLINE = 0.30                                        # inverted hull thickness (model units; he is ~186 tall)
OUTLINE_HEAD = 0.18
EYE_HULL_GAP = 2.0                                    # face triangles this close to an eyeball (x its radius) get no ink
NO_HULL = ('eye_', 'teeth', 'tongue')                # inside the head: their hull would ink over the eyes

# the user's framing, measured on their own pictures (docstring)
TARGET = {
    'chr_13': ((228.0, 101.0), 56.0),
    'chr_00': ((49.0, 50.0), 40.0),
    'chr_10': ((93.0, 63.0), 40.0),
}
CHR70_BOX = (6.0, 506.0)                             # chr_70: Rosalina's figure, crown to toe (rows of 512)
STOCK_CUT = 0.12                                      # stock_90: the head cut this many eye-chins under the chin
PLAIN = ('chr_11', 'chr_12', 'chr_13', 'chr_70', 'chr_90')
HEX = ('chr_00', 'chr_10')
PLATES = ('chrn_11', 'chrn_12', 'chrn_40')
PLATE_TEXT = 'Yuya Fungami'
UI = 'Yuya'


# ================================================================ render
def _tex(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(np.float32) / 255.0


def textures(fbx_dir, colour):
    """{'d': lit, 's': shadow, 'iris': eye} for ASBR colour 0-3"""
    t = os.path.join(fbx_dir, 'tex')
    sub = t if colour == 0 else os.path.join(t, 'col%d' % colour)
    return {'d': _tex(os.path.join(sub, 't_4fgm01_body01_d_#%d.png' % colour)),
            's': _tex(os.path.join(sub, 't_4fgm01_body01_s_#%d.png' % colour)),
            'iris': _tex(os.path.join(sub, 't_4fgm01_iris_on_ffffff.png'))}


def corner_uvs(sc, items):
    """each mesh item's UVs per triangle corner [ntri, 3, 2] (fbx_preview.meshes keeps one UV a vertex, so the last
    corner wins on a seam: the eyeballs' iris came out as the map's black pupil)"""
    import fbx_preview as FP
    out = []
    for mid, m in sc.models.items():
        if m[1][2] != b'Mesh':
            continue
        geo = [k for k in sc.kids.get(mid, []) if sc.kind(k) == 'Geometry']
        if not geo:
            continue
        g = sc.byid[geo[0]]
        pvi = np.array(FP._arr(g, 'PolygonVertexIndex'), np.int64)
        n = len(pvi) // 3
        uvc = np.zeros((n, 3, 2))
        for k in g[2]:
            if k[0] == 'LayerElementUV' and k[1][0] == 0:
                u = np.array(FP._arr(k, 'UV')).reshape(-1, 2)
                ui = np.array(FP._arr(k, 'UVIndex'))
                uvc = u[ui].reshape(n, 3, 2).copy()
        uvc[..., 1] = 1 - uvc[..., 1]
        out.append(uvc)
    assert len(out) == len(items) and all(len(o) == len(it['tri']) for o, it in zip(out, items))
    for o, it in zip(out, items):
        it['uvc'] = o


def raster(items, R, scale, ox, oy, W, H, hull=0.0, gbuf=None):
    """deferred raster of posed mesh items (view rotation R, pixel = (x * scale + ox, -y * scale + oy)) into gbuf:
    z, mesh index, u, v, lambert. hull > 0: draws each mesh's back faces pushed out along the normals, as ink
    (mesh index -1)"""
    if gbuf is None:
        gbuf = {'z': np.full((H, W), -1e30), 'id': np.full((H, W), -2, np.int16), 'u': np.zeros((H, W), np.float32),
                'v': np.zeros((H, W), np.float32), 'l': np.zeros((H, W), np.float32)}
    zb = gbuf['z']
    for k, it in enumerate(items):
        p = it['pos'] @ R.T
        n = it['nrm'] @ R.T
        th = hull * it.get('hull', 1.0)
        if hull and th <= 0:
            continue
        if hull:
            p = p + n * th
        sx = p[:, 0] * scale + ox
        sy = -p[:, 1] * scale + oy
        sz = p[:, 2]
        lam = n @ (LIGHT / np.linalg.norm(LIGHT))
        tri = it['tri']
        if hull and it.get('hull_skip') is not None:      # no ink from the eyelids' inner faces over the eyes
            tri = tri[~it['hull_skip'][tri].any(1)]
        a, b, c = (p[tri[:, j]] for j in range(3))
        fz = np.cross(b - a, c - a)[:, 2]
        for ti, t in enumerate(tri):
            if hull and fz[ti] >= 0:          # the hull: back faces only
                continue
            x0, y0 = sx[t], sy[t]
            area = (x0[1] - x0[0]) * (y0[2] - y0[0]) - (x0[2] - x0[0]) * (y0[1] - y0[0])
            if abs(area) < 1e-12:
                continue
            lx, hx = int(max(0, math.floor(x0.min()))), int(min(W - 1, math.ceil(x0.max())))
            ly, hy = int(max(0, math.floor(y0.min()))), int(min(H - 1, math.ceil(y0.max())))
            if hx < lx or hy < ly:
                continue
            ys, xs = np.mgrid[ly:hy + 1, lx:hx + 1] + 0.5
            w0 = ((x0[1] - xs) * (y0[2] - ys) - (x0[2] - xs) * (y0[1] - ys)) / area
            w1 = ((x0[2] - xs) * (y0[0] - ys) - (x0[0] - xs) * (y0[2] - ys)) / area
            w2 = 1 - w0 - w1
            ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not ins.any():
                continue
            z = w0 * sz[t[0]] + w1 * sz[t[1]] + w2 * sz[t[2]]
            yi, xi = (ys - 0.5).astype(int), (xs - 0.5).astype(int)
            sel = ins & (z > zb[yi, xi])
            if not sel.any():
                continue
            yi, xi = yi[sel], xi[sel]
            zb[yi, xi] = z[sel]
            if hull:
                gbuf['id'][yi, xi] = -1
                continue
            W0, W1, W2 = w0[sel], w1[sel], w2[sel]
            uv = it['uvc'][ti]                  # this triangle's own corners' UVs (seams kept)
            gbuf['id'][yi, xi] = k
            gbuf['u'][yi, xi] = W0 * uv[0, 0] + W1 * uv[1, 0] + W2 * uv[2, 0]
            gbuf['v'][yi, xi] = W0 * uv[0, 1] + W1 * uv[1, 1] + W2 * uv[2, 1]
            gbuf['l'][yi, xi] = W0 * lam[t[0]] + W1 * lam[t[1]] + W2 * lam[t[2]]
    return gbuf


def sample(img, u, v, clamp=False):
    """bilinear, wrapping (clamp: edge texels past 0 - 1: the eyes, whose UVs run far past the iris map)"""
    h, w = img.shape[:2]
    if clamp:
        u, v = np.clip(u, 0.5 / w, 1 - 0.5 / w), np.clip(v, 0.5 / h, 1 - 0.5 / h)
    x = (u % 1.0) * w - 0.5
    y = (v % 1.0) * h - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    x0, x1 = x0 % w, (x0 + 1) % w
    y0, y1 = y0 % h, (y0 + 1) % h
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x1] * fx * (1 - fy) + img[y1, x0] * (1 - fx) * fy
            + img[y1, x1] * fx * fy)


def shade(gbuf, items, tex):
    """premultiplied RGBA at the G-buffer's size: the lit / shadow maps stepped on the light (cel shading), the eyes'
    iris map unlit, the hull black"""
    H, W = gbuf['id'].shape
    out = np.zeros((H, W, 4), np.float32)
    ink = gbuf['id'] == -1
    out[ink] = (0.06, 0.05, 0.07, 1.0)
    for k, it in enumerate(items):
        m = gbuf['id'] == k
        if not m.any():
            continue
        u, v = gbuf['u'][m], gbuf['v'][m]
        if 'eye_' in it['name']:
            col = sample(tex['iris'], u, v, clamp=True)[:, :3]
        else:
            d = sample(tex['d'], u, v)[:, :3]
            s = sample(tex['s'], u, v)[:, :3]
            lam = gbuf['l'][m]
            t = np.clip((lam + 0.05) / 0.12, 0, 1)[:, None]        # the two-tone step, slightly soft
            col = s * (1 - t) + d * t
            col = col * (0.92 + 0.12 * np.clip(lam, 0, 1)[:, None])
        out[m, :3] = np.clip(col, 0, 1)
        out[m, 3] = 1.0
    # down to the output size: coverage-weighted (premultiplied) box filter
    out = out.reshape(H // SS, SS, W // SS, SS, 4).mean((1, 3))
    return out


def to_png(f, path):
    a = f[..., 3:4]
    rgb = np.where(a > 1e-4, f[..., :3] / np.maximum(a, 1e-4), 0)
    Image.fromarray(np.clip(np.concatenate([rgb, a], 2) * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA').save(path)


def render(a):
    import fbx_preview as FP
    sc = FP.Scene(os.path.join(a.fbx_dir, '4fgm01_model.fbx'))
    items = FP.meshes(sc)
    corner_uvs(sc, items)
    an = FP.Scene(os.path.join(a.fbx_dir, 'anims', a.anim + '.fbx'))
    posed = FP.pose(sc, items, an, a.frame)
    for it in posed:
        it['hull'] = 0.0 if any(h in it['name'] for h in NO_HULL) else \
            OUTLINE_HEAD / OUTLINE if any(h in it['name'] for h in HEAD_MESHES) else 1.0
    th = math.radians(a.yaw)
    R = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
    byname = {it['name']: it for it in posed}

    def mesh(key):
        return [it for n, it in byname.items() if key in n][0]
    eye = 0.5 * ((mesh('eye_r')['pos'] @ R.T).mean(0) + (mesh('eye_l')['pos'] @ R.T).mean(0))
    for side in ('eye_r', 'eye_l'):
        ep = mesh(side)['pos']
        ctr, rad = ep.mean(0), np.linalg.norm(ep - ep.mean(0), axis=1).max()
        for it in posed:
            if 'face (1)' in it['name']:
                near_eye = np.linalg.norm(it['pos'] - ctr, axis=1) < a.eye_gap * rad
                it['hull_skip'] = near_eye if it.get('hull_skip') is None else (it['hull_skip'] | near_eye)
    eye_d = np.linalg.norm(((mesh('eye_r')['pos'] - mesh('eye_l')['pos'].mean(0)) @ R.T).mean(0)[:2])
    # the chin: the lowest point of the skin the jaw bone carries (its weight over half), near the face's middle
    # (the face mesh goes on down the neck)
    fm = mesh('face (1)')
    jaw = [b for n, b in sc.bone_by_name().items() if n.endswith('jaw')][0]
    wj = np.zeros(len(fm['pos']))
    for bone, idx, wt, _tr in fm['clusters']:
        if bone == jaw:
            wj[idx] += wt
    face = fm['pos'] @ R.T
    near = face[(wj > 0.5) & (np.abs(face[:, 0] - eye[0]) < 0.5 * eye_d)]
    chin_y = near[:, 1].min()
    s_units = eye[1] - chin_y
    scale = a.eye_chin / s_units * SS
    allp = np.concatenate([it['pos'] for it in posed]) @ R.T
    pad = 2.0
    lo, hi = allp.min(0) - pad, allp.max(0) + pad
    W = int(math.ceil((hi[0] - lo[0]) * scale / SS)) * SS
    H = int(math.ceil((hi[1] - lo[1]) * scale / SS)) * SS
    ox, oy = -lo[0] * scale, hi[1] * scale
    head_items = [it for it in posed if any(h in it['name'] for h in HEAD_MESHES)]
    print('render: %s f%g yaw %g: %d x %d px (x%d), eye-chin %.2f units -> %d px' % (
        a.anim, a.frame, a.yaw, W // SS, H // SS, SS, s_units, a.eye_chin))
    g = raster(posed, R, scale, ox, oy, W, H, hull=OUTLINE)
    g = raster(posed, R, scale, ox, oy, W, H, gbuf=g)
    gh = raster(head_items, R, scale, ox, oy, W, H, hull=OUTLINE_HEAD)
    gh = raster(head_items, R, scale, ox, oy, W, H, gbuf=gh)
    os.makedirs(a.out_dir, exist_ok=True)

    def px(p):
        return [float((p[0] * scale + ox) / SS), float((-p[1] * scale + oy) / SS)]
    hp = np.concatenate([it['pos'] for it in head_items]) @ R.T
    lm = {'anim': a.anim, 'frame': a.frame, 'yaw': a.yaw, 'size': [W // SS, H // SS], 'eye': px(eye),
          'chin': px([eye[0], chin_y]), 'eye_chin_px': a.eye_chin,
          'head_box': px([hp[:, 0].min(), hp[:, 1].max()]) + px([hp[:, 0].max(), hp[:, 1].min()])}
    for c in range(COLOURS):
        tex = textures(a.fbx_dir, c)
        to_png(shade(g, posed, tex), os.path.join(a.out_dir, 'yuya_c%d.png' % c))
        to_png(shade(gh, head_items, tex), os.path.join(a.out_dir, 'yuya_head_c%d.png' % c))
        print('  colour %d written' % c)
    json.dump(lm, open(os.path.join(a.out_dir, 'landmarks.json'), 'w'), indent=1)
    print('landmarks: %s' % lm)


# ================================================================ build
def load_render(d, c, head=False):
    import ultimate_portraits as P
    return P.to_float(np.asarray(Image.open(os.path.join(d, 'yuya_%sc%d.png' % ('head_' if head else '', c)))
                                 .convert('RGBA')))


def warp_to(art, lm, e_set, s_set, w, h):
    """art (premultiplied, the render's pixels) into a w x h picture whose eye midpoint is e_set and whose eye-to-chin
    height is s_set pixels"""
    import ultimate_portraits as P
    k = lm['eye_chin_px'] / s_set
    return P.warp(art, k, lm['eye'][0] - k * e_set[0], k, lm['eye'][1] - k * e_set[1], w, h)


def hex_frame(user_ui, st, log):
    """the user's hexagon frame for a set: (inner mask [h, w, 1], ring (premultiplied), backdrop (premultiplied),
    the donors' names). The ring is the same in each of the user's icons and the art inside isn't: the inner hexagon
    is fitted on the pixels that vary (inside) against the dark opaque ones that don't (the ring)"""
    import ultimate_portraits as P
    fs = sorted(glob.glob(os.path.join(user_ui, st, '%s_*_01.nut' % st)))
    if len(fs) < 3:
        raise SystemExit('%s: need the user\'s own %s icons (3 or more) in %s' % (st, st, user_ui))
    A = np.stack([P.to_float(P.load_s4(f)) for f in fs])
    names = [os.path.basename(f)[len(st) + 1:-7] for f in fs]
    n, h, w, _ = A.shape
    med = np.median(A, 0)
    spread = (np.percentile(A, 85, 0) - np.percentile(A, 15, 0)).max(-1)
    L = med[..., :3].max(-1)
    ring_px = (spread < 0.06) & (med[..., 3] > 0.95) & (L < 0.15)
    cand = spread > 0.15
    hull = P.fit_hexagon(cand, ring_px)
    inner, _ = P.convex_mask(hull, w, h)
    inner = inner[..., None].astype(np.float32)
    ring = med * (1 - inner)
    # the backdrop: per pixel, the median of the icons that show it there (neutral, darker than the art, and the
    # same translucent alpha); then a smooth surface (cubic) over the inside
    a = A[..., 3]
    neutral = (np.ptp(A[..., :3], axis=-1) < 0.03) & (A[..., :3].max(-1) < 0.35) & (a > 0.02) & (a < 0.95)
    known = neutral.sum(0) >= 2
    inside = inner[..., 0] > 0.999
    bg = np.zeros((h, w, 4), np.float32)
    kn = known & inside
    if kn.sum() > 50:
        vals = np.where(neutral[..., None], A, np.nan)
        obs = np.nanmedian(vals, 0)
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
        xs, ys = xs / w - 0.5, ys / h - 0.5
        basis = np.stack([np.ones_like(xs), xs, ys, xs * xs, xs * ys, ys * ys, xs ** 3, xs * xs * ys, xs * ys * ys,
                          ys ** 3], -1)
        for c in range(4):
            coef = np.linalg.lstsq(basis[kn], obs[..., c][kn], rcond=None)[0]
            bg[..., c] = basis @ coef
        lo, hi = np.nanpercentile(obs[kn], 2, axis=0), np.nanpercentile(obs[kn], 98, axis=0)
        bg = np.clip(bg, lo, hi).astype(np.float32)
        bg[..., :3] = np.minimum(bg[..., :3], bg[..., 3:4])
    log.append('%s: the user\'s frame from %d icons (%s): inner hexagon %s, backdrop fitted on %d px (alpha %.2f - %.2f)'
               % (st, n, ', '.join(names), [(round(x, 1), round(y, 1)) for x, y in hull], int(kn.sum()),
                  float(bg[..., 3][inside].min()), float(bg[..., 3][inside].max())))
    return inner, ring, bg, names


def build(a):
    import nut
    import ultimate_portraits as P
    from sm4shclonetool import plates as PL
    log = []
    lm = json.load(open(os.path.join(a.render_dir, 'landmarks.json')))
    arts = [load_render(a.render_dir, c) for c in range(COLOURS)]
    heads = [load_render(a.render_dir, c, True) for c in range(COLOURS)]
    tpl = P.Templates(a.templates)
    cache = {}

    def ros(st, nn=1):
        return P.load_s4(os.path.join(a.ros_chr, st, '%s_Rosetta_%02d.nut' % (st, nn)))
    ref90 = P.to_float(ros('chr_90'))
    refs = {st: P.SetRef(st, P.SETS[st][0], P.SETS[st][1], ros(st), ref90, cache, log)
            for st in PLAIN + ('stock_90',)}
    # the user's chr_13 framing, through Rosalina's chr_13 -> chr_90 fit, is the one render all plain sets crop
    (ex, ey), s13 = TARGET['chr_13']
    F13 = refs['chr_13'].F
    e90 = (F13.ax * ex + F13.bx, F13.ay * ey + F13.by)
    s90 = F13.ay * s13
    log.append('framing: chr_13 eye (%.1f, %.1f), eye-chin %.1f px -> chr_90 eye (%.1f, %.1f), eye-chin %.1f px; '
               'the render: eye-chin %.1f px' % (ex, ey, s13, e90[0], e90[1], s90, lm['eye_chin_px']))
    if lm['eye_chin_px'] < s90:
        log.append('WARNING: the render is smaller than chr_90 needs (%.1f < %.1f px): render with --eye-chin %d'
                   % (lm['eye_chin_px'], s90, math.ceil(s90)))
    hexes = {st: hex_frame(a.user_ui, st, log) for st in HEX}

    def picture(st, c, w, h):
        """premultiplied picture of a set for ASBR colour c"""
        if st == 'chr_70':
            # Rosalina's chr_70 is her whole figure (not a crop of her chr_90's render: its fit scores 0.69): his
            # whole figure, top to toe, in the box hers takes (rows CHR70_BOX), centred
            x0, y0, x1, y1 = P.box_of(arts[c][..., 3])
            ty0, ty1 = CHR70_BOX
            k = (y1 - y0) / (ty1 - ty0)
            return P.warp(arts[c], k, (x0 + x1) / 2 - k * w / 2, k, y0 - k * ty0, w, h)
        if st in PLAIN:
            ref = refs[st]
            F = ref.F
            k = lm['eye_chin_px'] / s90
            pic = P.warp(arts[c], k * F.ax, k * (F.bx - e90[0]) + lm['eye'][0], k * F.ay,
                         k * (F.by - e90[1]) + lm['eye'][1], w, h)
            return pic * ref.window_mask()
        if st in HEX:
            inner, ring, bg, _n = hexes[st]
            (hx, hy), hs = TARGET[st]
            return ring + P.over(warp_to(arts[c], lm, (hx, hy), hs, w, h), bg) * inner
        if st == 'stock_90':
            ref = refs[st]
            style, col, box = stock
            hd = heads[c].copy()
            # the head down to just under the chin (the face mesh goes on down the neck), the cut feathered
            ycut = lm['chin'][1] + STOCK_CUT * lm['eye_chin_px']
            rows = np.arange(hd.shape[0]) + 0.5
            hd *= np.clip((ycut - rows) / (0.08 * lm['eye_chin_px']) + 0.5, 0, 1)[:, None, None]
            x0, y0, x1, y1 = P.box_of(hd[..., 3])
            ux0, uy0 = max(2.0, box[0] - 3), max(2.0, box[1] - 3)
            ux1, uy1 = min(w - 2.0, box[2] + 3), min(h - 2.0, box[3] + 2)
            sc = max((x1 - x0) / (ux1 - ux0), (y1 - y0) / (uy1 - uy0))
            bx = (x0 + x1) / 2 - sc * (ux0 + ux1) / 2
            by = (y0 + y1) / 2 - sc * (uy0 + uy1) / 2
            head = P.warp(hd, sc, bx, sc, by, w, h)
            outer = P.style_apply(head[..., 3], style)
            return P.over(head, np.concatenate([col * outer[..., None], outer[..., None]], 2))
        raise KeyError(st)

    style, _col, box = P.stock_parts(refs['stock_90'], log)
    # the outline's colour: the dark rim of her icon (stock_parts' median took her hair in: its head cut is partial)
    O = refs['stock_90'].O
    rim = (O[..., 3] > 0.9) & (O[..., :3].max(-1) < 0.25 * O[..., 3])
    col = np.median(O[..., :3][rim] / O[..., 3:4][rim], 0).astype(np.float32)
    log.append('stock_90: outline colour %s (her icon\'s dark rim, %d px)' % (tuple(int(round(v * 255)) for v in col),
                                                                          int(rim.sum())))
    stock = (style, col, box)
    font = PL.resolve_font(None, 'plate')
    contact = []
    written = 0
    for st in PLAIN + HEX + ('stock_90',) + PLATES:
        nns = [nn for nn in range(1, 9) if tpl.get(st, UI, nn) is not None]
        if not nns:
            log.append('%s: no template; skipped' % st)
            continue
        row = []
        for nn in nns:
            d, texs = P.load_nut_bytes(tpl.get(st, UI, nn))
            t = texs[0]
            c = COSTUME_COLOUR[nn - 1]
            if st in PLATES:
                base = Image.fromarray(ros(st))
                img, lines = PL.render(PLATE_TEXT, st, font, (t.w, t.h), PL.plate_style(base))
                img = np.asarray(img)
                note = 'plate "%s"' % ' / '.join(lines)
            else:
                img = P.to_straight(picture(st, c, t.w, t.h))
                note = 'ASBR colour %d' % (c + 1)
            new = nut.replace(d, t, np.ascontiguousarray(img))
            dst = os.path.join(a.out, st, '%s_%s_%02d.nut' % (st, UI, nn))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(new)
            written += 1
            d2, t2 = P.load_nut_bytes(new)
            assert [x for _o, x in P.texture_ids(d2)] == [x for _o, x in P.texture_ids(d)]
            row.append((nn, nut.decode(d2, t2[0])))
            log.append('wrote %s: %s, texture 0x%08X, %dx%d, format 0x%X' % (dst, note, t.tex_id, t.w, t.h, t.fmt))
        contact.append((st, row))
    log.append('%d files' % written)
    if a.contact:
        contact_sheet(contact, a, a.contact)
    text = '\n'.join(log)
    print(text)
    if a.log:
        open(a.log, 'w').write(text + '\n')


def contact_sheet(rows, a, path, H=150):
    """one row a set: Rosalina's vanilla _01 and the user's references (Marth, Ike, Link, Robin, Hero where the user's
    UI has the set), then Yuya's costumes 1-8; on grey"""
    import ultimate_portraits as P
    refs_names = ('Marth', 'Ike', 'Link', 'Reflet', 'Hero')
    tiles_rows = []
    for st, row in rows:
        items = []
        p = os.path.join(a.ros_chr, st, '%s_Rosetta_01.nut' % st)
        if os.path.exists(p):
            items.append(('Rosalina', P.load_s4(p)))
        for n in refs_names:
            p = os.path.join(a.user_ui, st, '%s_%s_01.nut' % (st, n))
            if os.path.exists(p):
                items.append(('user %s' % n, P.load_s4(p)))
        items += [('Yuya_%02d' % nn, img) for nn, img in row]
        tiles = []
        for label, img in items:
            im = Image.fromarray(img)
            sc = H / im.height if im.height >= im.width / 2 else 2 * H / im.width
            if st == 'chr_12':
                sc = H / im.height
            im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            bg = Image.new('RGBA', (max(im.width, 70), H + 14), (70, 70, 78, 255))
            bg.alpha_composite(im, ((bg.width - im.width) // 2, 14))
            ImageDraw.Draw(bg).text((2, 1), label, fill=(255, 255, 255))
            tiles.append(bg)
        W = sum(t.width + 4 for t in tiles)
        r = Image.new('RGBA', (W + 70, H + 14), (40, 40, 44, 255))
        ImageDraw.Draw(r).text((2, H // 2), st, fill=(255, 255, 0))
        x = 70
        for t in tiles:
            r.alpha_composite(t, (x, 0))
            x += t.width + 4
        tiles_rows.append(r)
    W = max(r.width for r in tiles_rows)
    sheet = Image.new('RGBA', (W, sum(r.height + 4 for r in tiles_rows)), (30, 30, 34, 255))
    y = 0
    for r in tiles_rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 4
    sheet.convert('RGB').save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('render')
    r.add_argument('fbx_dir')
    r.add_argument('out_dir')
    r.add_argument('--anim', default=ANIM)
    r.add_argument('--frame', type=float, default=0.0)
    r.add_argument('--yaw', type=float, default=-35.0)
    r.add_argument('--eye-chin', type=float, default=150.0)
    r.add_argument('--eye-gap', type=float, default=EYE_HULL_GAP)
    b = sp.add_parser('build')
    b.add_argument('render_dir')
    b.add_argument('user_ui')
    b.add_argument('ros_chr')
    b.add_argument('templates')
    b.add_argument('out')
    b.add_argument('--contact')
    b.add_argument('--log')
    a = ap.parse_args()
    if a.cmd == 'render':
        render(a)
    else:
        build(a)


if __name__ == '__main__':
    main()
