#!/usr/bin/env python3
"""Yuya Fungami's Smash 4 portraits: ASBR's own drawn select-screen art (recoloured into his four colours) where
the set crops round his face, renders of his ASBR model elsewhere, framed as the user's UI frames their other
fighters.

  python3 -I tools/yuya_portraits.py render FBX_DIR OUT_DIR [--anim NAME] [--frame F] [--yaw Y] [--eye-chin PX]
  python3 -I tools/yuya_portraits.py art ART_PNG OUT_DIR [--fbx-dir FBX_DIR] [--keep-glow] [--no-fade]
  python3 -I tools/yuya_portraits.py build RENDER_DIR USER_UI ROS_CHR TEMPLATES OUT [--art ART_DIR] [--contact PNG]
                                     [--log TXT]

render  FBX_DIR is tools/xfbin_to_fbx.py's output for 4fgm01 (4fgm01_model.fbx, anims/, tex/ with col1-3/: the
        textures of ASBR's 4fgm01col0-3.xfbin). Untrusted data: read only, run with -I. Writes yuya_cN.png (RGBA,
        straight alpha, c0-c3 = ASBR's colours 1-4), yuya_head_cN.png (the head alone: face, hair, eyes, teeth, for
        the stock icon) and landmarks.json (eye midpoint, chin, head box, in the pictures' pixels).
        The look is ASBR's: cel shading with the model's own lit (_d) and shadow (_s) colour maps, a two-tone step
        on one key light, and an inverted-hull ink outline. Pose: dem_win_02_lp (his second victory pose), frame 0,
        turned YAW degrees (default -35: his body three-quarters and his face a little to
        the viewer's left, as the user's human fighters' portraits).
art     ART_PNG is ASBR's select art bu_4fgm01 decoded (btlsel/char/bu_4fgm01.xfbin from the launch data, plain
        NUCC: tools/xfbin.py load / parse_texture / decode_ntp3; 1080 x 1080 DXT5, Yuya with Highway Star behind
        him, cut at the thighs, straight alpha). Writes art_c0-3.png (ASBR's colours 1-4), art_classes.png (what
        the recolour sorted each pixel into) and landmarks.json. The art is colour 1; with --fbx-dir colours 2-4
        are recoloured from it (below), without it every colour is the art as drawn. The art's cream glow round
        the figure (~8 px; Smash's portraits have none) is taken off, the outline's glow-mixed pixels too (their
        colour from inside, the glow's share off their alpha), and the cut at the thighs faded over 60 px.
build   RENDER_DIR from render; USER_UI the user's own ui/replace/chr subset (chr_00 / chr_10 / chr_13 of their
        other fighters: the hexagon icons and the panel art); ROS_CHR vanilla Rosalina's chr folders (her sets are
        crops of one render, the framing every plain set keeps); TEMPLATES Yuya's phase 1 portraits (the files'
        format, size and GIDX texture id are kept, only the picture changes). Writes OUT/<set>/<set>_Yuya_NN.nut.
        --art ART_DIR (from art): chr_00 / 10 / 11 / 12 / 13 / 90 from ASBR's art, its eyes and chin the anchor
        as the render's are; chr_70 (the whole figure: the art has no legs) and stock_90 (the head alone: Highway
        Star's arm is drawn behind it) stay rendered. Logs the scale each set takes the art at (chr_90 x1.70).

The art's landmarks, measured by hand on zoomed pixel grids of bu_4fgm01: iris centres (540, 175.6) and (591, 198)
(his head is rolled ~24 degrees), so the eye midpoint E (565.5, 186.8); the chin, the lowest skin under the mouth,
(564, 264) (the jaw's ink at y 264 - 266 in columns 561 - 567); eye-chin s 77.2 px. Crown (hair top) y ~66, so
crown-chin is 2.56 eye-chins (the model's: 2.28).

The recolour (art --fbx-dir): his colours 2-4 change the coat and trousers, the coat's diamonds, the scarf, the belt,
the hair and (colour 2) the gold; the model's col0 -> col1-3 lit and shadow maps (same UV layout) give, per class, a
table from col0 luminance to colN colour (texel pairs binned on col0's luminance, 24 bins; texels sorted by how they
change: the coat navy -> maroon, the diamonds blue-grey -> gold / teal / beige, the scarf white -> blue, its ink
in the tails' box, the belt blue -> green, gold kept in colour 4, the hair by its UV boxes). The art's pixels are
sorted into those classes by their colour (purple / lavender = Highway Star with what his purple closes round, plus
two hand-drawn regions where his shading is as dark and blue as the coat; skin; gold; navy = coat; light cool grey =
diamond; light in the scarf's region = scarf; saturated cyan = belt), the ink and shading between taking their
nearest classed neighbour's class; hand-drawn regions keep his face, neck and hand (the tattoo and irises are as
blue as the coat, skin highlights as grey as a diamond) and make what isn't skin in the hair region hair. Each
pixel then becomes its class's colour N at its own luminance (past the table's ends scaled with the luminance, an
overflow spent on white). Highway Star, skin, the face, eyes and tattoo are never changed.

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
  (chr_00 E (49, 50) s 40 of 128; chr_10 E (93, 63) s 40 of 192 x 128). From the art (ART_TARGET): its head is
  taller still for its eye-chin (2.56: rolled, seen a little from below), so chin where theirs are and s near theirs
  puts the crown at the hexagon's top; its head reaches 1.55 eye-chins behind the eyes and 1.1 in front, so the
  eyes sit 7 / 8 px right of theirs to centre the head (chr_00 E (56, 55) s 36; chr_10 E (100, 66) s 37).
- Highway Star stays wherever the crop takes him in (chr_11 / 13 / 90 and the strip chr_12: ASBR's composition).
- stock_90: the head alone (yuya_head), fitted into the box Rosalina's head takes in her icon, with her icon's dark
  outline and drop shadow (ultimate_portraits.style_fit on her icon).
- chrn_11 / chrn_12 / chrn_40: "YUYA" (the user's Dec 18 rename; "YUYA FUNGAMI" before) in the game's plate style (tools/sm4shclonetool plates: small capitals,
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
# the hexagons from ASBR's art: his chin where the user's heads have theirs (y 91 / 103), s near the user's own
# (37.5 / 35): the art's head is taller for its eye-chin (crown - chin 198 px = 2.56 eye-chins, the head rolled and
# seen from a little below) than the model's (2.28), which puts his crown at the hexagon's top. His head reaches
# 1.55 eye-chins behind his eyes and 1.1 in front (the back of his head is to the left), so his eyes are 7 / 8 px
# right of the user's (49 / 92) to centre his head in the hexagon as theirs are
ART_TARGET = {
    'chr_00': ((56.0, 55.0), 36.0),
    'chr_10': ((100.0, 66.0), 37.0),
}
CHR70_BOX = (6.0, 506.0)                             # chr_70: Rosalina's figure, crown to toe (rows of 512)
STOCK_CUT = 0.12                                      # stock_90: the head cut this many eye-chins under the chin
PLAIN = ('chr_11', 'chr_12', 'chr_13', 'chr_70', 'chr_90')
HEX = ('chr_00', 'chr_10')
PLATES = ('chrn_11', 'chrn_12', 'chrn_40')
PLATE_TEXT = 'Yuya'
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


# ================================================================ art (ASBR's drawn select-screen art)
# bu_4fgm01 (ASBR's btlsel/char/bu_4fgm01.xfbin, 1080 x 1080 DXT5: Yuya with Highway Star behind him, cut at the
# thighs), measured by hand on the decoded picture (zoomed pixel grids, docstring):
ART_EYES = ((540.0, 175.6), (591.0, 198.0))          # iris centres (his right eye, his left eye; the head is rolled)
ART_CHIN = (564.0, 264.0)                             # the lowest skin under the mouth (jaw ink at y 264 - 266)
ART_FADE = 60.0                                       # the cut at the thighs (the picture's bottom row) faded over this
# hand-drawn regions (art pixels): the face and neck and the open hand are never recoloured (skin highlights are
# as light and grey as the coat's diamonds, the tattoo and irises as blue as the coat); in the hair region what
# isn't skin is hair; in the scarf region all but its ink and the coat's own navy is the scarf (elsewhere light
# grey is a diamond)
ART_FACE = ((445, 130), (650, 100), (650, 205), (615, 225), (592, 250), (572, 270), (560, 282), (525, 282),
            (495, 262), (470, 235), (445, 215))
ART_HAIR = ((440, 55), (660, 55), (660, 200), (628, 200), (612, 150), (600, 118), (575, 118), (550, 130),
            (520, 138), (495, 145), (472, 158), (458, 178), (440, 180))
ART_SCARF = ((330, 330), (380, 300), (425, 290), (470, 283), (520, 285), (560, 288), (590, 310), (560, 340),
             (540, 385), (505, 395), (470, 400), (500, 450), (505, 600), (505, 680), (480, 700), (440, 690),
             (420, 720), (395, 745), (360, 745), (330, 700), (325, 640), (345, 560), (380, 470), (385, 420),
             (345, 390), (325, 360))
ART_HAND = ((895, 250), (1065, 250), (1065, 320), (990, 370), (955, 395), (915, 393), (898, 380), (890, 350))
# Highway Star where his shading is as dark and blue as the coat: his head and arms (up and left of Yuya's
# shoulder) and his leg on the right (right of Yuya's trouser leg)
ART_HS = (((0, 0), (440, 0), (440, 200), (400, 262), (340, 300), (305, 330), (290, 370), (0, 370)),
          ((592, 660), (600, 600), (680, 600), (760, 760), (900, 900), (900, 1080), (645, 1080), (625, 1010),
           (618, 905), (608, 860), (598, 760)))
# the classes the model's colours change (col0 -> col1-3, same UV layout), and what the art is sorted into
KEEP, HS, SKIN, GOLD, COAT, DIAMOND, SCARF, BELT, HAIR = range(9)
CLASS_NAMES = ('keep', 'Highway Star', 'skin', 'gold', 'coat', 'diamond', 'scarf', 'belt', 'hair')
TEX_HAIR_BOXES = ((0, 512, 256, 900), (256, 512, 400, 800), (650, 630, 890, 930), (120, 0, 220, 220),
                  (460, 0, 570, 220))                 # hair in the 2048 x 1024 body map: tuft, comb, side, temples
TEX_SCARF_BOX = (880, 640, 1400, 900)                  # the scarf's two tails (their ink is blue in colour 4)


def _hsv(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = np.maximum(mx - mn, 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0), mx


def _lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def _lum(lin):
    return lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def _poly(pts, w, h):
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
    return np.asarray(im) > 127


def _dilate(m, r):
    for _ in range(r):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def _fill_holes(m):
    """m with every region it encloses filled (a flood of the outside from the padded border)"""
    # (copied: PIL's floodfill leaves an image made straight from an array unchanged)
    im = Image.fromarray(np.pad(~m, 1, constant_values=True).astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(im, (0, 0), 128)
    return (np.asarray(im) != 128)[1:-1, 1:-1]


def _propagate(lab, todo):
    """every todo pixel (lab < 0) takes the label of its nearest labelled pixel (4-connected growth)"""
    lab = lab.copy()
    for _ in range(400):
        un = todo & (lab < 0)
        if not un.any():
            break
        p = np.pad(lab, 1, constant_values=-1)
        for nb in (p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]):
            take = un & (nb >= 0) & (lab < 0)
            lab[take] = nb[take]
    return lab


def art_classes(rgb, fig):
    """the art's pixels sorted into CLASS_NAMES (straight RGB 0-1, fig = the figure's pixels): each pixel coloured
    plainly enough is its class by its colour (and the hand-drawn regions), the ink and shading between take their
    nearest such neighbour's"""
    h, w = fig.shape
    H, Sa, V = _hsv(rgb)
    face, hair, scarf, hand = (_poly(p, w, h) for p in (ART_FACE, ART_HAIR, ART_SCARF, ART_HAND))
    skin = (H >= 5) & (H < 45) & (Sa > 0.2) & (V > 0.25)
    # Highway Star: his purple / lavender (not the scarf's lavender shading) and everything it closes round (his
    # black diamonds, silver seams), and his dark blue-shaded parts by region
    purple = fig & (H >= 238) & (H <= 300) & (Sa > 0.10) & (V > 0.18) & ~(scarf & (V > 0.5))
    hs = fig & (_fill_holes(~_dilate(~_dilate(purple, 4), 4)) | purple)
    for p in ART_HS:
        hs |= fig & _poly(p, w, h)
    inner = fig & ~_dilate(~fig, 3)              # the outline's own pixels take their class from inside
    lab = np.full((h, w), -1, np.int16)
    # in the scarf's region all but the ink is the scarf (its shading light grey-blue or lavender, grey in the
    # knot's folds) unless it is the coat's own navy
    lab[fig & scarf & (V >= 0.25)] = SCARF
    lab[fig & (H >= 180) & (H < 238) & (Sa > 0.12) & (~scarf | ((Sa > 0.2) & (V > 0.15) & (V <= 0.5)))] = COAT
    lab[fig & (H >= 180) & (H < 215) & (Sa > 0.5) & (V > 0.4)] = BELT
    # the coat's diamonds: light and cool (not the gold's or the skin's highlights; white ones go by neighbours)
    lab[inner & ~scarf & (V > 0.40) & (Sa < 0.14) & (Sa > 0.02) & (H >= 150) & (H <= 260)] = DIAMOND
    lab[fig & skin] = SKIN
    lab[fig & (H >= 30) & (H < 65) & (Sa > 0.45) & (V > 0.35)] = GOLD
    lab[hs] = HS
    lab = _propagate(lab, fig)
    lab[fig & (lab < 0)] = COAT
    yuya = fig & (lab != HS)
    lab[yuya & hair & ~skin & (lab != GOLD)] = HAIR      # (by its own colour: the hair's ink is no skin)
    lab[yuya & (face | hand) & ~(hair & (lab == HAIR))] = KEEP
    lab[~fig] = KEEP
    return lab.astype(np.uint8)


def texel_luts(fbx_dir, log, bins=24):
    """for each class the model's colours change: col0 luminance -> colN colour (linear), from the texel pairs of
    the lit and shadow maps (same UV layout in col0 - 3)"""
    t = os.path.join(fbx_dir, 'tex')
    pairs = {k: [[] for _ in range(COLOURS)] for k in (GOLD, COAT, DIAMOND, SCARF, BELT, HAIR)}
    for m in ('d', 's'):
        C = [np.asarray(Image.open(os.path.join(t if c == 0 else os.path.join(t, 'col%d' % c),
                                                't_4fgm01_body01_%s_#%d.png' % (m, c))).convert('RGB'))
             .astype(np.float32) / 255 for c in range(COLOURS)]
        (H0, S0, V0), (H1, S1, _V1), (H2, _S2, _V2) = _hsv(C[0]), _hsv(C[1]), _hsv(C[2])
        hb = np.zeros(C[0].shape[:2], bool)
        for x0, y0, x1, y1 in TEX_HAIR_BOXES:
            hb[y0:y1, x0:x1] = True
        sb = np.zeros_like(hb)
        x0, y0, x1, y1 = TEX_SCARF_BOX
        sb[y0:y1, x0:x1] = True
        ch = np.abs(np.stack(C[1:]) - C[0]).max(-1).max(0) > 0.06
        cls = {COAT: ~hb & (H0 >= 195) & (H0 <= 245) & (S0 > 0.15) & ((H1 >= 300) | (H1 < 15)) & (S1 > 0.3),
               DIAMOND: ~hb & (S0 < 0.3) & (H1 >= 25) & (H1 < 60) & (S1 > 0.45) & (H2 >= 80) & (H2 < 180),
               SCARF: ~hb & (((V0 > 0.4) & (S0 < 0.2) & (H1 >= 195) & (H1 < 225) & (S1 > 0.25)) |
                             (sb & (V0 < 0.3) & ch)),
               BELT: ~hb & (H0 >= 190) & (H0 < 215) & (S0 > 0.45) & (H1 >= 90) & (H1 < 170),
               GOLD: ~hb & (H0 >= 20) & (H0 < 50) & (S0 > 0.4) & (np.abs(C[3] - C[0]).max(-1) < 0.03) & ch,
               HAIR: hb & (S0 < 0.25) & ch}
        for k, msk in cls.items():
            for c in range(COLOURS):
                pairs[k][c].append(_lin(C[c][msk]))
    luts = {}
    for k, per in pairs.items():
        P = [np.concatenate(p) for p in per]
        y0 = _lum(P[0])
        edges = np.unique(np.quantile(y0, np.linspace(0, 1, bins + 1)))
        idx = np.clip(np.searchsorted(edges, y0, side='right') - 1, 0, len(edges) - 2)
        ys = np.array([y0[idx == i].mean() for i in range(len(edges) - 1)])
        cols = [np.array([P[c][idx == i].mean(0) for i in range(len(edges) - 1)]) for c in range(COLOURS)]
        luts[k] = (ys, cols)
        log.append('recolour %s: %d texel pairs; mean colour %s' % (
            CLASS_NAMES[k], len(y0), ' / '.join(str(tuple(int(round(v * 255)) for v in _srgb(P[c].mean(0))))
                                                for c in range(COLOURS))))
    return luts


def _apply_lut(lut, c, y):
    """colour c of a class at col0 luminance y (linear): interpolated; past the ends scaled with the luminance,
    and an overflow spent on white (no hue shift)"""
    ys, cols = lut
    out = np.stack([np.interp(y, ys, cols[c][:, j]) for j in range(3)], -1)
    lo, hi = y < ys[0], y > ys[-1]
    out[lo] = cols[c][0] * (y[lo] / ys[0])[:, None]
    out[hi] = cols[c][-1] * (y[hi] / ys[-1])[:, None]
    m = out.max(-1, keepdims=True)
    over = m > 1
    if over.any():
        k = np.where(over, m, 1)
        base = out / k
        out = np.where(over, base + (1 - base) * np.clip((m - 1) / np.maximum(m, 1e-6), 0, 1), out)
    return out


def recolour(rgb, lab, luts, c):
    """the art (straight RGB, ASBR colour 1) in ASBR colour c + 1: each class's pixels through its texel LUT at
    the pixel's own luminance; Highway Star, skin and what isn't his clothes / hair kept"""
    if c == 0:
        return rgb
    out = rgb.copy()
    lin = _lin(rgb)
    y = _lum(lin)
    for k, lut in luts.items():
        m = lab == k
        if m.any():
            out[m] = _srgb(_apply_lut(lut, c, y[m]))
    return out


def make_art(a):
    """the `art` subcommand: ASBR's select art, cleaned, measured and in each colour -> art_cN.png + landmarks"""
    log = []
    im = np.asarray(Image.open(a.art).convert('RGBA')).astype(np.float32) / 255
    rgb, al = im[..., :3].copy(), im[..., 3].copy()
    h, w = al.shape
    # ASBR's glow round the figure: cream (255, 255, ~220) fading out over ~8 px; Smash's portraits have none
    halo = (al < 0.8) & (rgb[..., 0] > 0.9) & (rgb[..., 1] > 0.9) & (rgb[..., 2] > 0.78)
    fig = (al > 0.0) & ~halo
    if not a.keep_glow:
        al[halo] = 0
        # the outline's own pixels (2 px) are ink mixed with the glow: the colour from inside, the glow's share
        # (how far the pixel is from that colour towards the cream) taken off the alpha
        inner = fig & ~_dilate(~fig, 2)
        band = fig & ~inner
        idx = np.full((h, w), -1, np.int64)
        idx[inner] = np.flatnonzero(inner)
        idx = _propagate(idx, band)
        ok = band & (idx >= 0)
        src = rgb.reshape(-1, 3)[idx[ok]]
        li, lp = src.mean(-1), rgb[ok].mean(-1)
        t = np.where(li < 0.85, np.clip((lp - li) / np.maximum(0.93 - li, 1e-3), 0, 1), 0)
        rgb[ok] = src
        al[ok] *= 1 - t
        fig &= al > 0.02
    log.append('art %s: %d x %d; glow %s (%d px)' % (a.art, w, h, 'kept' if a.keep_glow else 'removed',
                                                     int((halo & (im[..., 3] > 0)).sum())))
    # the cut at the thighs (the bottom row is opaque): faded out over ART_FADE px
    rows = np.arange(h, dtype=np.float32) + 0.5
    al *= np.clip((h - rows) / ART_FADE, 0, 1)[:, None] if a.fade else 1
    eye = [(ART_EYES[0][0] + ART_EYES[1][0]) / 2, (ART_EYES[0][1] + ART_EYES[1][1]) / 2]
    lm = {'art': os.path.basename(a.art), 'size': [w, h], 'eyes': ART_EYES, 'eye': eye, 'chin': list(ART_CHIN),
          'eye_chin_px': ART_CHIN[1] - eye[1]}
    os.makedirs(a.out_dir, exist_ok=True)
    lab = art_classes(rgb, fig)
    pal = np.array([(0, 0, 0), (150, 80, 230), (240, 170, 120), (255, 210, 0), (30, 60, 200), (120, 255, 255),
                    (255, 255, 255), (0, 200, 120), (220, 0, 180)], np.uint8)
    Image.fromarray(np.where(fig[..., None], pal[lab], 90).astype(np.uint8)).save(
        os.path.join(a.out_dir, 'art_classes.png'))
    log.append('classes: ' + ', '.join('%s %d' % (n, int(((lab == k) & fig).sum())) for k, n in enumerate(CLASS_NAMES)))
    luts = texel_luts(a.fbx_dir, log) if a.fbx_dir else None
    for c in range(COLOURS):
        out = recolour(rgb, lab, luts, c) if luts else rgb
        Image.fromarray(np.clip(np.concatenate([out, al[..., None]], 2) * 255 + 0.5, 0, 255).astype(np.uint8),
                        'RGBA').save(os.path.join(a.out_dir, 'art_c%d.png' % c))
    lm['recoloured'] = bool(luts)
    json.dump(lm, open(os.path.join(a.out_dir, 'landmarks.json'), 'w'), indent=1)
    log.append('landmarks: eye %s, chin %s, eye-chin %.1f px' % (eye, ART_CHIN, lm['eye_chin_px']))
    print('\n'.join(log))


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
    # ASBR's drawn art (the `art` subcommand's folder): the sets that crop round his face take it; chr_70 (the
    # whole figure: the art is cut at the thighs) and stock_90 (the head alone: Highway Star's arm is behind it)
    # stay rendered
    alm, arts_d = lm, arts
    if a.art:
        alm = json.load(open(os.path.join(a.art, 'landmarks.json')))
        arts_d = [P.to_float(np.asarray(Image.open(os.path.join(a.art, 'art_c%d.png' % c)).convert('RGBA')))
                  for c in range(COLOURS)]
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
               '%s: eye-chin %.1f px' % (ex, ey, s13, e90[0], e90[1], s90, 'the art' if a.art else 'the render',
                                         alm['eye_chin_px']))
    for st in PLAIN + HEX:
        if st == 'chr_70':
            continue
        need = (ART_TARGET if a.art else TARGET)[st][1] if st in HEX else s90 / refs[st].F.ay
        if a.art:
            log.append('%s: from the art, eye-chin %.1f px -> %.1f px (x%.2f%s)' % (
                st, alm['eye_chin_px'], need, need / alm['eye_chin_px'],
                ', upscaled' if need > alm['eye_chin_px'] else ''))
    if alm['eye_chin_px'] < s90:
        log.append('WARNING: the %s is smaller than chr_90 needs (%.1f < %.1f px): x%.2f upscale%s'
                   % ('art' if a.art else 'render', alm['eye_chin_px'], s90, s90 / alm['eye_chin_px'],
                      '' if a.art else '; render with --eye-chin %d' % math.ceil(s90)))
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
            k = alm['eye_chin_px'] / s90
            pic = P.warp(arts_d[c], k * F.ax, k * (F.bx - e90[0]) + alm['eye'][0], k * F.ay,
                         k * (F.by - e90[1]) + alm['eye'][1], w, h)
            return pic * ref.window_mask()
        if st in HEX:
            inner, ring, bg, _n = hexes[st]
            (hx, hy), hs = (ART_TARGET if a.art else TARGET)[st]
            return ring + P.over(warp_to(arts_d[c], alm, (hx, hy), hs, w, h), bg) * inner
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
                note = 'ASBR colour %d%s' % (c + 1, ', ASBR art' if a.art and st not in ('chr_70', 'stock_90')
                                             else ', model render')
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
    r = sp.add_parser('art')
    r.add_argument('art', help='bu_4fgm01 decoded (RGBA PNG)')
    r.add_argument('out_dir')
    r.add_argument('--fbx-dir', help='render\'s FBX_DIR (tex/, tex/col1-3/): recolour the art into ASBR colours 2-4')
    r.add_argument('--keep-glow', action='store_true', help='keep the art\'s cream glow round the figure')
    r.add_argument('--no-fade', dest='fade', action='store_false', help='leave the cut at the thighs hard')
    b = sp.add_parser('build')
    b.add_argument('render_dir')
    b.add_argument('user_ui')
    b.add_argument('ros_chr')
    b.add_argument('templates')
    b.add_argument('out')
    b.add_argument('--art', help='the art subcommand\'s folder: chr_00 / 10 / 11 / 12 / 13 / 90 from ASBR\'s art')
    b.add_argument('--contact')
    b.add_argument('--log')
    a = ap.parse_args()
    if a.cmd == 'render':
        render(a)
    elif a.cmd == 'art':
        make_art(a)
    else:
        build(a)


if __name__ == '__main__':
    main()
