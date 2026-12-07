#!/usr/bin/env python3
"""Giga Mac's eyes (fighters/gigamac/README.md "GigaMac v26"): the light sclera, and stills of his face.

  python3 -I tools/gigamac_eyes.py build MODEL_C00 OUT_MODEL_BODY
      OUT_MODEL_BODY/c00 and l00 (l00 a copy of c00, port_check M6): model.nud with both eye materials' second
      texture (the sclera: the white of the eye, where the eye is open) switched to SCLERA_ID, model.nut with
      SCLERA_ID appended: his own sclera (0x40330005) with its almond lightened to Little Mac's level (SCLERA_PEAK)
  python3 -I tools/gigamac_eyes.py render MODEL_C00 BODY_MAIN_PAC OUT.png [--before MODEL_C00] [--tag TAG]
      his face front on in Wait1 frame 0: at rest (FaceN + openblink + Eye: the eyelid pac's default.mta frame 0),
      half blink (Halfblink1), blink (Blink), hurt (TalkC), close up and at about the game camera's size (the face
      about 24 pixels tall, enlarged); --before: the same of another model folder above it

Why (the user, v24 - v25: "Giga Mac's eyes never open", "Only his eyes are wrong, the mouth changes fine"): his face
data is vanilla littlemacg's (the Final Smash's Giga Mac) and animates as designed: the eyelid pac shows openblink
(the open lids) at rest and the Eye mesh behind its holes, the iris inside the opening on every frame
(gigamac_face_check C1 / E1). What it draws there is dark: the eye material (flags 0x9AE11165) draws its first
texture (the iris, 0x40330004: a small dark-teal disc in its alpha) over its second (the sclera, 0x40330005), and his
sclera's almond is a mid gray (126, on 67) where Little Mac's (0x40330105) is near white (211, on 57): no lighter than
his skin (FaceN's texture, a flat 122), so at the game's size the opening reads as skin in shadow under the brow, the
lids shut.
The light sclera keeps his own almond (its shape, where the eye is open) and background, the almond stretched from
67 - 126 to 67 - SCLERA_PEAK. The shader's sum is the project's model (docs: tools/nud_preview.py; Little Mac's eye,
whose iris texture is black outside its disc too, can only draw white through the second texture); not confirmed
on the game's own shader, and whether this was the user's "never open" is not confirmed in game (README).
"""
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nud  # noqa: E402
import nut  # noqa: E402
import omo  # noqa: E402

IRIS_ID, SCLERA_VAN, SCLERA_ID = 0x40330004, 0x40330005, 0x40330110
SCLERA_PEAK = 230.0             # near white (Little Mac's sclera almond: 211, 0x40330105): his opening is narrower
G = 'LittlemacG_%s_VIS_O_OBJ'
FACE_MESHES = ['FaceN', 'TalkA', 'TalkB', 'TalkC', 'openblink', 'Blink', 'Halfblink1', 'Halfblink2']
STATES = [('rest (Wait1 f0)', ['FaceN', 'openblink']), ('half blink', ['FaceN', 'Halfblink1']),
          ('blink', ['FaceN', 'Blink']), ('hurt (TalkC)', ['TalkC'])]


def light_sclera(img):
    """his sclera (RGBA) with the almond stretched from its background - peak to background - SCLERA_PEAK"""
    rgb = img[..., :3].astype(np.float64)
    lum = rgb.mean(2)
    lo, hi = float(np.median(lum)), float(lum.max())
    k = (SCLERA_PEAK - lo) / max(hi - lo, 1.0)
    out = img.copy()
    out[..., :3] = np.clip(np.round(lo + (rgb - lo) * k), 0, 255).astype(np.uint8)
    return out


def sclera_refs(raw):
    """offsets of the eye materials' second texture hash in a model.nud: a SCLERA_VAN / SCLERA_ID entry right after
    an IRIS_ID one (texture entries are 0x18 bytes)"""
    out = []
    for h in (SCLERA_VAN, SCLERA_ID):
        pat = struct.pack('>I', h)
        i = raw.find(pat)
        while i >= 0:
            if i >= 0x18 and raw[i - 0x18:i - 0x14] == struct.pack('>I', IRIS_ID):
                out.append(i)
            i = raw.find(pat, i + 1)
    return sorted(out)


def build(model_c00, out_body):
    raw = open(os.path.join(model_c00, 'model.nud'), 'rb').read()
    refs = sclera_refs(raw)
    assert len(refs) == 2, 'expected the two eye materials (LEye00, REye00): %s' % refs
    nb = bytearray(raw)
    for i in refs:
        nb[i:i + 4] = struct.pack('>I', SCLERA_ID)
    nd = open(os.path.join(model_c00, 'model.nut'), 'rb').read()
    dn, texs = nut.load_bytes(nd)
    ids = {t.tex_id for t in texs}
    if SCLERA_ID not in ids:
        src = [t for t in texs if t.tex_id == SCLERA_VAN][0]
        nd = nut.append_ntwu(nd, [(SCLERA_ID, 0x31, light_sclera(nut.decode(dn, src)))])
    for c in ('c00', 'l00'):
        os.makedirs(os.path.join(out_body, c), exist_ok=True)
        open(os.path.join(out_body, c, 'model.nud'), 'wb').write(bytes(nb))
        open(os.path.join(out_body, c, 'model.nut'), 'wb').write(nd)
    print('model.nud: %d eye materials -> 0x%08X; model.nut: %d textures (+0x%08X)' % (
        len(refs), SCLERA_ID, len(nut.load_bytes(nd)[1]), SCLERA_ID))


# ---------------------------------------------------------------- stills (a small rasteriser, the eye's mix)
def _strip(idx):
    out = []
    for i in range(len(idx) - 2):
        a, b, c = idx[i], idx[i + 1], idx[i + 2]
        if 0xFFFF in (a, b, c) or a == b or b == c or a == c:
            continue
        out.append((a, b, c) if i % 2 == 0 else (b, a, c))
    return np.array(out).reshape(-1, 3)


def load(mdir, names):
    """the model's meshes named G % n for n in names (and every other non-face mesh of the head's): items to pose"""
    import nud_preview as NP
    path = os.path.join(mdir, 'model.nud')
    data = open(path, 'rb').read()
    dn, texs = nut.load(os.path.join(mdir, 'model.nut'))
    images = {t.tex_id: nut.decode(dn, t).astype(float) for t in texs}
    bones, bind = NP.vbn_bind(os.path.join(mdir, 'model.vbn'))
    items = []
    for m in nud.read(path):
        if m.name.startswith('LmIntro') or not m.name.startswith('LittlemacG_'):
            continue
        short = m.name[len('LittlemacG_'):-len('_VIS_O_OBJ')]
        if short in FACE_MESHES and short not in names:
            continue
        for p in m.polygons:
            if p.pos is None:
                pos, nrm = p.rpos, p.rnrm
                st = nud._vertex_add_stride(p.vert_size)
                nbs = st - {1: 32, 2: 16, 4: 8}[p.vert_size >> 4]
                a = np.frombuffer(data, np.uint8, p.nv * st, p.vaoff).reshape(p.nv, st)[:, nbs:]
                bi, bw = a[:, :4].astype(int), a[:, 4:8].astype(np.float64) / 255.0
            else:
                pos = p.pos
                nrm = p.nrm if p.nrm is not None else np.tile([0.0, 1.0, 0.0], (len(p.pos), 1))
                bi, bw = np.full((len(pos), 1), max(m.bone, 0)), np.ones((len(pos), 1))
            if p.idx is None or not len(p.idx) or not p.idx.any():
                continue
            tri = p.idx.reshape(-1, 3) if p.strip == 0x40 else _strip(p.idx)
            items.append(dict(name=short, pos=pos, nrm=nrm, bi=bi, bw=bw, tri=tri, uvs=p.uvs, mat=p.materials[0],
                              single=p.pos is not None))
    return items, bones, bind, images


def pose(items, bones, bind, o, fr):
    w = omo.world(o, bones, fr)
    wm = [np.array(w[n]) for n, _p, _h in bones]
    skin = [wm[i] @ np.linalg.inv(bind[i]) for i in range(len(bones))]
    out = []
    for it in items:
        P = np.c_[it['pos'], np.ones(len(it['pos']))]
        N = np.c_[it['nrm'], np.zeros(len(it['pos']))]
        pos, nrm = np.zeros((len(P), 3)), np.zeros((len(P), 3))
        for j in range(it['bi'].shape[1]):
            for b in np.unique(it['bi'][:, j]):
                s = it['bi'][:, j] == b
                M = wm[b] if it['single'] else skin[b]
                pos[s] += it['bw'][s, j:j + 1] * (M @ P[s].T).T[:, :3]
                nrm[s] += it['bw'][s, j:j + 1] * (M @ N[s].T).T[:, :3]
        t = np.maximum(it['bw'].sum(1), 1e-6)[:, None]
        out.append(dict(it, pos=pos / t, nrm=nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)))
    return out, wm


def front(posed, wm, bones):
    """turn the posed head so the eyes face the viewer (+Z), the head's up up; -> (centre x, y of the eyes)"""
    eye = [it for it in posed if it['name'] == 'Eye']
    n = np.concatenate([it['nrm'] for it in eye]).mean(0)
    n /= np.linalg.norm(n)
    z = np.array([0.0, 0.0, 1.0])
    v, c = np.cross(n, z), float(n @ z)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    R = np.eye(3) + K + K @ K / (1 + c)
    hi = [b for b, _p, _h in bones].index('HeadN')
    up = R @ wm[hi][:3, 1]
    a = math.atan2(up[0], up[1])
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ R
    for it in posed:
        it['pos'] = it['pos'] @ R.T
        it['nrm'] = it['nrm'] @ R.T
    P = np.concatenate([it['pos'] for it in posed if it['name'] == 'Eye'])
    return float(P[:, 0].mean()), float(P[:, 1].mean())


def _prop(mat, name):
    for n, v in mat.props:
        if n == name:
            return v
    return None


def _sample(img, u, v):
    h, w = img.shape[:2]
    return img[np.clip((np.clip(v, 0, 1) * h).astype(int), 0, h - 1), np.clip((np.clip(u, 0, 1) * w).astype(int), 0, w - 1)]


def render(posed, images, view, size):
    """flat-shaded, texture 0 (the eye: its iris over its sclera, mix(t1, t0.rgb, t0.a), texture 0 through
    NU_colorSamplerUV)"""
    can = np.zeros((size, size, 3)) + 40.0
    zb = np.full((size, size), -1e9)
    cx, cy, span = view
    L = np.array([0.3, 0.5, 1.0])
    L /= np.linalg.norm(L)
    for it in posed:
        p = it['pos']
        sx, sy = ((p[:, 0] - cx) / span + 0.5) * size, (0.5 - (p[:, 1] - cy) / span) * size
        shade = 0.55 + 0.55 * np.clip(it['nrm'] @ L, 0, 1)
        mat = it['mat']
        csuv = _prop(mat, 'NU_colorSamplerUV') or [1, 1, 0, 0]
        t = [images.get(x['hash']) for x in mat.textures]
        eye = it['name'] == 'Eye' and len(t) > 1 and t[1] is not None
        for tr in it['tri']:
            x0, y0 = sx[tr], sy[tr]
            area = (x0[1] - x0[0]) * (y0[2] - y0[0]) - (x0[2] - x0[0]) * (y0[1] - y0[0])
            if abs(area) < 1e-9 or (mat.cull == 1029 and area > 0) or (mat.cull == 1028 and area < 0):
                continue
            lx, hx = int(max(0, x0.min())), int(min(size - 1, x0.max()) + 1)
            ly, hy = int(max(0, y0.min())), int(min(size - 1, y0.max()) + 1)
            if hx <= lx or hy <= ly:
                continue
            ys, xs = np.mgrid[ly:hy, lx:hx] + 0.5
            w0 = ((x0[1] - xs) * (y0[2] - ys) - (x0[2] - xs) * (y0[1] - ys)) / area
            w1 = ((x0[2] - xs) * (y0[0] - ys) - (x0[0] - xs) * (y0[2] - ys)) / area
            w2 = 1 - w0 - w1
            z = w0 * p[tr[0], 2] + w1 * p[tr[1], 2] + w2 * p[tr[2], 2]
            yi, xi = (ys - 0.5).astype(int), (xs - 0.5).astype(int)
            sel = (w0 >= 0) & (w1 >= 0) & (w2 >= 0) & (z > zb[yi, xi])
            if not sel.any():
                continue

            def uv(k):
                a = it['uvs'][min(k, len(it['uvs']) - 1)]
                return (w0 * a[tr[0], 0] + w1 * a[tr[1], 0] + w2 * a[tr[2], 0],
                        w0 * a[tr[0], 1] + w1 * a[tr[1], 1] + w2 * a[tr[2], 1])
            u0, v0 = uv(0)
            c0 = _sample(t[0], u0 * csuv[0] + csuv[2], v0 * csuv[1] + csuv[3]) if t[0] is not None else \
                np.zeros(u0.shape + (4,)) + 128
            col = c0[..., :3]
            if eye:
                u1, v1 = uv(1)
                a = c0[..., 3:4] / 255.0
                col = _sample(t[1], u1, v1)[..., :3] * (1 - a) + col * a
            col = col * (w0 * shade[tr[0]] + w1 * shade[tr[1]] + w2 * shade[tr[2]])[..., None]
            zb[yi[sel], xi[sel]] = z[sel]
            can[yi[sel], xi[sel]] = col[sel]
    return np.clip(can, 0, 255).astype(np.uint8)


def face_row(mdir, pac, label):
    """[(state label, close-up [320, 320, 3], game size [320, 320, 3], eye-opening brightness)] for mdir"""
    from PIL import Image
    o = omo.Omo(dict(omo.pac_read(pac))['FitLittlemacBodyMainA00Wait1.omo'])
    out = []
    for name, ns in STATES:
        items, bones, bind, images = load(mdir, ns + ['Eye'])
        posed, wm = pose(items, bones, bind, o, 0)
        cx, cy = front(posed, wm, bones)
        close = render(posed, images, (cx, cy - 1.2, 7.5), 320)
        small = close.reshape(32, 10, 32, 10, 3).mean((1, 3)).astype(np.uint8)    # the face about 24 px tall
        small = np.asarray(Image.fromarray(small).resize((320, 320), Image.NEAREST))
        eyes = [it for it in posed if it['name'] == 'Eye']
        without = render([it for it in posed if it['name'] != 'Eye'], images, (cx, cy - 1.2, 7.5), 320)
        drawn = np.abs(close.astype(int) - without.astype(int)).sum(2) > 0
        lum = float(close[drawn].mean()) if drawn.any() else 0.0
        out.append(('%s %s' % (label, name), close, small, int(drawn.sum()), lum, len(eyes)))
    return out


def render_sheet(mdir, pac, out, before=None, tag='v26'):
    from PIL import Image, ImageDraw
    rows = ([face_row(before, pac, 'before:')] if before else []) + [face_row(mdir, pac, '%s:' % tag)]
    W = Image.new('RGB', (320 * 4, (2 * 320 + 40) * len(rows)), (20, 20, 26))
    d = ImageDraw.Draw(W)
    for r, row in enumerate(rows):
        y0 = r * (2 * 320 + 40)
        for k, (lab, close, small, n, lum, _e) in enumerate(row):
            x = 320 * k
            W.paste(Image.fromarray(close), (x, y0 + 20))
            W.paste(Image.fromarray(small), (x, y0 + 340))
            d.text((x + 4, y0 + 4), lab, fill=(230, 230, 230))
            d.text((x + 4, y0 + 662), 'eye pixels %d, their mean %.0f; below: at the game\'s size' % (n, lum),
                   fill=(200, 220, 120))
            print('%-28s eye pixels %5d, mean brightness %.0f' % (lab, n, lum))
    W.save(out)


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == 'build':
        build(a[1], a[2])
    elif len(a) >= 4 and a[0] == 'render':
        before = a[a.index('--before') + 1] if '--before' in a else None
        tag = a[a.index('--tag') + 1] if '--tag' in a else 'v26'
        render_sheet(a[1], a[2], a[3], before, tag)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
