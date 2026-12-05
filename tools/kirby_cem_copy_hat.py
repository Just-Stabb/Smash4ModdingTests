"""Kirby's Cementoss copy hat (fighters/kirby/specials.md "Cementoss copy"): the top of Cementoss's own block head
(his Smash 4 model, the port's), scaled onto the top of Kirby's head as a Smash 4 hat model
(fighter/kirby/model/cementosscap/c00 - c07: model.nud, metal.nud, model.nut and the template hat's other files).
tools/kirby_cem_copy_cave.py loads model/cementosscap/cNN (NN: Kirby's costume) for a Cementoss player's slot.

  python3 tools/kirby_cem_copy_hat.py CEM_MODEL_DIR TEMPLATE_HAT_DIR OUT_MODEL_DIR

CEM_MODEL_DIR: Cementoss's fighter/cementoss/model/body/c00 (model.nud, model.nut). TEMPLATE_HAT_DIR: a rigid Kirby
copy hat (Hero's fighter/kirby/model/bravecap/c00, tools/kirby_copy_hats.py: one bone TopN; its vbn, jtb, mta, nhb,
sb and xmb are copied, its model / metal materials are the templates, its metal texture is reused).

What is kept: the polygons textured with his head's texture (0x40C80002) above HEAD_CUT (the block's flat top and the
upper 1.1 of its four sides; his face, mouth and his eyes (their own polygons, texture 0x40C80003) stay off: Kirby's
own show), each triangle whole. v2 (the user: "not reach all the way on the sides of his head", "remove the hair"):
- no hair: his topknot (the polygons textured 0x40C80004, 796 vertices skinned to HeadN only, behind his head) is
  left out, and the hair painted on the head texture is painted over (HAIR_LUM: every texel darker than that - the
  black patch the topknot sits on at the back, its dark-grey surround, the black patch and bar on the top face - is
  filled in from the cement around it, repeated neighbour averaging); v1 kept the topknot (scaled 0.6) and the paint;
- smaller, on top: SCALE 2.2 (v1 2.8: his 3.2 wide head -> 7.0, v1 9.0 = Kirby's full head width), the sides 2.4
  deep (v1 5.0: cut at 22.3, v1 21.6), the bottom BOTTOM 3.6 above the anchor (v1 2.0), where Kirby's body sphere is
  3.1 across from its axis (its front and back walls meet it, the sides stand just clear): a block on the crown of
  his head, nothing down his sides.
v3 (the user: "make the hat taller"): the block stretched up 1.5 x (STRETCH, Y only, about its bottom: 2.4 -> 3.6
tall, the eye sockets and side holes with it); its bottom (3.6) and width (7.0) as v2.
v4 (the user: "make the block slightly longer and put the hair back"): the block widened 7.0 -> 8.0 (WIDEN, X only,
about its middle; height, depth and bottom as v3); the hair is back as v1 had it: his topknot (the polygons textured
0x40C80004, skinned to HeadN only) and the head texture as his own (v2's fill undone, so the socket tube the topknot
plugs into, inside the block, has its own dark colours again). The topknot keeps its own shape: it is scaled
SCALE x KNOT_SCALE uniformly about the middle of its front (where it meets the back of his head), and that point is
put on the socket it plugs into: the dark patch painted on the back of his head (the head's back vertices darker than
SOCKET_LUM, his y 22.31 - 22.93, x +-0.71), taken through the block's transform (the scale, the Y stretch, the X
widening), so it sits on the block's back where the paint shows it, moved up with the stretch. (On his head the
knot's own middle is at y 22.32, the bottom of the socket and of the kept block: taken as it was it hung half below
the block.)
v5 (the user: "remove the dark shadow from the topknot", "make the edges of the block reach Kirby's skin"):
- the shadow: the dark paint behind the topknot (the socket's black patch on the back wall, its dark-grey surround and
  the socket tube inside the block) is painted over from the cement around it (v2's fill), only there: the texels
  darker than SHADOW_LUM that only the block's back half uses (its triangles behind the middle, z < 0, not the top
  face; rasterised in UV, less the texels any other kept triangle uses). The top face, the eye sockets, the side
  holes and the topknot's own texture are his.
- the skin (replaced by v6): the walls' bottom edge dropped per vertex onto Kirby's body sphere, the corners pulled in.
v6 (the user: "make it so the block doesn't curve / clip", the option "straight, sunk in"): v5's per-vertex drop is
undone, the block is a plain box again (a flat bottom edge, straight walls); its footprint is narrowed (NARROW, x and z
alike, about the sphere's axis) until its bottom corners stand CORNER_D from the sphere's axis (at 8.0 wide they stood
4.79 out, outside the sphere's 4.70 footprint: nothing to sit on), then the whole block (the topknot with it, its own
size) is lowered (DROP) until those corners sit on the sphere's surface; the middle of each wall goes down into his
head, hidden in his body. NARROW and DROP are worked out from the mesh (fit()); v5's shadow removal stays.
v7 (the user picked the comparison's middle one, CORNER_D 4.0, and asked for it "slightly wider and taller"): CORNER_D
4.2 (6.96 wide, lowered 1.43), STRETCH 1.75 (up from the bottom edge: 4.28 tall). Sunk that far, the socket (and so the
topknot) sat inside his head (it did in v6 too), so the topknot is lifted up the block's back by the least that puts
every vertex of it behind the wall outside the sphere, plus KNOT_CLEAR (knot_lift()), and is a little smaller
(KNOT_SCALE 0.55, was 0.6) so, lifted, it stays below the block's top. The eye holes stand clear of his skin; the side
holes' lowest tips are just inside it (logged).
Placement (kirby_copy_hats.py): the hat's vertices are offsets in Kirby's world frame from the bone the game puts a hat
on (BodyBN, y 5.17), Kirby's body sphere centre y 5.28, radius 4.70; the block is scaled about its top's centre. One
texture set for every costume (the port's c00: his other costumes are colours of his suit, not of his head).
Texture ids: 0x40C8F000 + 0x80 x NN (kirby_copy_hats.py's scheme: Hero 0x40C5F000, Sephiroth 0x40C2F000; no file of
Cementoss's uses 0x40C8E000 or above): + 0 the head, + 1 its normal map, + 2 the topknot, + 3 the metal texture.
"""
import os
import shutil
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nud  # noqa: E402
import nut  # noqa: E402

HEAD_TEX, NORMAL_TEX, KNOT_TEX = 0x40C80002, 0x40C80001, 0x40C80004     # head, its normal map, the topknot
HEAD_CUT = 22.3         # his head block: y 18.7 - 23.4 (x +-1.6, z -1.5 - 1.1)
SCALE = 2.2
TOP = (0.0, 23.4, -0.2)     # the block top's centre (his model space): the scale's fixed point
BOTTOM = 3.6            # the cut bottom's height above the anchor after scaling (the anchor: BodyBN, y 5.17)
STRETCH = 1.75          # v3: the block stretched up (Y only) about its bottom: 2.4 -> 3.6 tall (1.5); v7: 1.75 (4.2)
WIDEN = 8.0 / 7.0       # v4: the block widened (X only) about its middle: 7.0 -> 8.0
KNOT_SCALE = 0.55       # the topknot: SCALE x this (at SCALE alone it reached twice Kirby's radius behind him: v1;
                        # 0.6 to v6; v7 0.55: lifted clear of his skin it stays below the block's top)
KNOT_CLEAR = 0.03       # v7: the topknot this far clear of his skin
SOCKET_LUM = 80         # the head's back vertices darker than this: the socket the topknot plugs into
SHADOW_LUM = 140        # v5: texels darker than this on the back wall / the socket tube: painted over (as v2's fill)
EDGE = 0.15             # the walls' bottom edge: the vertices less than this above BOTTOM
CORNER_D = 4.2          # v6: the bottom corners' distance from the sphere's axis after narrowing (4.5; v7: 4.2)
TEX_BASE = 0x40C8F000
SIZES = {HEAD_TEX: 512, NORMAL_TEX: 64, KNOT_TEX: 256}
SPHERE = (np.array([0.0, 5.28 - 5.17, 0.07]), 4.70)     # Kirby's body sphere in the hat frame


def rigged(path):
    """nud.read, with each rigged polygon's positions / normals / tangents / bitangents (p.rpos, p.rnrm, p.rtan,
    p.rbit; vertex type 7: half float normal, bitangent, tangent)"""
    d = open(path, 'rb').read()
    if d[:2] == b'\x78\x9c':
        d = zlib.decompress(d)
    ms = nud.read(path)
    for m in ms:
        for p in m.polygons:
            if p.pos is None and getattr(p, 'rpos', None) is not None:
                st = nud._vertex_add_stride(p.vert_size)
                a = np.frombuffer(d, np.uint8, p.nv * st, p.vaoff).reshape(p.nv, st)
                if p.vert_size & 0xF == 7:
                    p.rbit = a[:, 20:26].copy().view('>f2').astype(np.float64)
                    p.rtan = a[:, 28:34].copy().view('>f2').astype(np.float64)
                else:
                    p.rbit = p.rtan = None
    return ms


def triangles(idx, strip):
    idx = [int(i) for i in idx]
    if strip == 0x40:
        return [tuple(idx[i:i + 3]) for i in range(0, len(idx) - 2, 3)]
    out, flip = [], False
    for i in range(len(idx) - 2):
        a, b, c = idx[i:i + 3]
        if 0xFFFF in (a, b, c):
            flip = False
            continue
        if len({a, b, c}) == 3:
            out.append((a, c, b) if flip else (a, b, c))
        flip = not flip
    return out


def unit(v):
    return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)


def place(v, narrow=1.0, drop=0.0):
    """his model space -> the hat frame (the block's transform; v6: narrowed about the sphere's axis, lowered)"""
    q = (np.asarray(v, np.float64) - np.array(TOP)) * SCALE
    q[..., 1] += BOTTOM - SCALE * (HEAD_CUT - TOP[1])
    q[..., 1] = BOTTOM + (q[..., 1] - BOTTOM) * STRETCH - drop
    q[..., 0] *= WIDEN * narrow
    cz = SPHERE[0][2]
    q[..., 2] = cz + (q[..., 2] - cz) * narrow
    return q


def fit(parts):
    """v6: (narrow, drop): the footprint narrowed so its bottom corners stand CORNER_D from the sphere's axis, then the
    block lowered until they sit on the sphere (parts: pieces() at narrow 1, drop 0)"""
    c, r = SPHERE
    head = np.concatenate([q[1] for q in parts if q[0] == HEAD_TEX])
    edge = head[head[:, 1] < BOTTOM + EDGE]
    d = np.hypot(edge[:, 0] - c[0], edge[:, 2] - c[2])
    narrow = min(1.0, CORNER_D / d.max())
    d *= narrow
    drop = (edge[:, 1] - c[1] - np.sqrt(np.maximum(r * r - d * d, 0.0))).max()
    return narrow, drop


def knot_lift(parts):
    """v7: the least lift (+ KNOT_CLEAR) that puts every topknot vertex behind the block's back wall outside the body
    sphere; parts' topknot moved up by it, in place"""
    c, r = SPHERE
    back = np.concatenate([q[1] for q in parts if q[0] == HEAD_TEX])[:, 2].min()
    knot = [q[1] for q in parts if q[0] == KNOT_TEX]
    behind = np.concatenate([k[k[:, 2] < back] for k in knot])
    lo, hi = 0.0, 10.0
    for _ in range(50):
        m = (lo + hi) / 2
        if (np.linalg.norm(behind + [0.0, m, 0.0] - c, axis=1) >= r).all():
            hi = m
        else:
            lo = m
    lift = hi + KNOT_CLEAR if lo > 0 else 0.0
    for k in knot:
        k[:, 1] += lift
    return lift


def frames(p, used, st):
    """normals / tangents / bitangents under a per-axis stretch st"""
    nrm = unit(p.rnrm[used] / st)           # a normal takes the inverse stretch, a tangent the stretch
    tan = unit(p.rtan[used] * st) if p.rtan is not None else unit(np.cross(nrm, [0, 1, 0]))
    tan = unit(tan - nrm * (tan * nrm).sum(1, keepdims=True))
    if p.rbit is not None:
        bit = unit(p.rbit[used] * st)
        bit = unit(bit - nrm * (bit * nrm).sum(1, keepdims=True))
    else:
        bit = np.cross(nrm, tan)
    return nrm, tan, bit


def kept(cem_dir):
    for m in rigged(os.path.join(cem_dir, 'model.nud')):
        for p in m.polygons:
            if p.pos is None and getattr(p, 'rpos', None) is not None and p.materials:
                yield p, p.materials[0].textures[0]['hash']


def socket(cem_dir, head):
    """the middle of the topknot's socket (his model space): the head's back vertices painted darker than SOCKET_LUM"""
    h, w = head.shape[:2]
    pts = []
    for p, tex in kept(cem_dir):
        if tex != HEAD_TEX:
            continue
        uv = np.mod(p.uvs[0], 1.0)
        lum = head[(uv[:, 1] * (h - 1)).astype(int), (uv[:, 0] * (w - 1)).astype(int), :3].mean(1)
        back = p.rpos[:, 2] < p.rpos[:, 2].min() + 0.05
        pts.append(p.rpos[back & (lum < SOCKET_LUM) & (p.rpos[:, 1] >= HEAD_CUT)])
    pts = np.concatenate(pts)
    assert len(pts), 'no socket painted on the back of his head'
    return (pts.min(0) + pts.max(0)) / 2


def pieces(cem_dir, head, narrow=1.0, drop=0.0):
    """[(texture, pos, nrm, tan, bit, uv, col, tris)] of the kept polygons, in the hat frame; head: his head texture"""
    out = []
    sock = socket(cem_dir, head)
    for p, tex in kept(cem_dir):
        if tex not in (HEAD_TEX, KNOT_TEX):
            continue                    # his eyes, suit, hands
        tris = triangles(p.idx, p.strip)
        if tex == HEAD_TEX:
            tris = [t for t in tris if p.rpos[list(t), 1].min() >= HEAD_CUT]
        if not tris:
            continue
        used = sorted({v for t in tris for v in t})
        remap = {v: i for i, v in enumerate(used)}
        src = p.rpos[used]
        if tex == HEAD_TEX:
            pos = place(src, narrow, drop)
            nrm, tan, bit = frames(p, used, np.array([WIDEN * narrow, STRETCH, narrow]))
        else:                           # the topknot: its own shape, on the block's back
            front = src[:, 2].max()
            near = src[src[:, 2] > front - 0.5]
            at = np.array([near[:, 0].mean(), near[:, 1].mean(), front])
            pos = place([sock[0], sock[1], front], narrow, drop) + (src - at) * SCALE * KNOT_SCALE
            nrm, tan, bit = frames(p, used, np.ones(3))
        col = p.col[used] if p.col is not None else np.full((len(used), 4), 127.0)
        out.append((tex, pos, nrm, tan, bit, p.uvs[0][used], col,
                    np.array([[remap[v] for v in t] for t in tris], np.int64).ravel()))
    return out


def back_shadow(cem_dir, img):
    """v5: (the head texture's texels to paint over: darker than SHADOW_LUM, used only by the block's back half; every
    texel darker than SHADOW_LUM: the fill takes none of them, so no dark paint nearby bleeds back in)"""
    from PIL import Image, ImageDraw
    h, w = img.shape[:2]
    back, rest = Image.new('L', (w, h)), Image.new('L', (w, h))
    db, dr = ImageDraw.Draw(back), ImageDraw.Draw(rest)
    for p, tex in kept(cem_dir):
        if tex != HEAD_TEX:
            continue
        for t in triangles(p.idx, p.strip):
            t = list(t)
            if p.rpos[t, 1].min() < HEAD_CUT:
                continue
            uv = [(u * w, v * h) for u, v in p.uvs[0][t]]
            behind = p.rpos[t, 2].max() < 0.0 and p.rpos[t, 1].max() < TOP[1]
            (db if behind else dr).polygon(uv, fill=255)
    lum = img[..., :3].astype(np.float64) @ [0.299, 0.587, 0.114]
    return (np.asarray(back) > 0) & ~(np.asarray(rest) > 0) & (lum < SHADOW_LUM), lum < SHADOW_LUM


def fill(img, hole, rounds=400):
    """img with the hole's texels filled in from the texels around them (neighbour averaging, then smoothed)"""
    out = img.astype(np.float64).copy()
    known = ~hole
    rgb = out[..., :3]
    rgb[hole] = 0
    for _ in range(rounds):
        if known.all():
            break
        s = np.zeros_like(rgb)
        n = np.zeros(known.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(np.roll(known, dy, 0), dx, 1)
            s += np.roll(np.roll(rgb, dy, 0), dx, 1) * k[..., None]
            n += k
        grow = ~known & (n > 0)
        rgb[grow] = s[grow] / n[grow][:, None]
        known = known | grow
    for _ in range(20):
        s = sum(np.roll(np.roll(rgb, dy, 0), dx, 1) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        rgb[hole] = s[hole] / 4.0
    out[..., :3] = rgb
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def textures(cem_dir, tmpl_dir):
    """{source texture id: RGBA}, the template's metal texture (RGBA)"""
    d, texs = nut.load(os.path.join(cem_dir, 'model.nut'))
    out = {}
    for t in texs:
        if t.tex_id in SIZES:
            img = nut.decode(d, t)
            n = SIZES[t.tex_id]
            if img.shape[0] != n:
                from PIL import Image
                img = np.asarray(Image.fromarray(img.astype(np.uint8)).resize((n, n), Image.LANCZOS))
            out[t.tex_id] = img
    md, mtexs = nut.load(os.path.join(tmpl_dir, 'model.nut'))
    metal_nud = nud.read(os.path.join(tmpl_dir, 'metal.nud'))
    metal_id = metal_nud[0].polygons[0].materials[0].textures[0]['hash']
    metal = nut.decode(md, next(t for t in mtexs if t.tex_id == metal_id))
    return out, metal


def build(cem_dir, tmpl_dir, out_dir, log=print):
    texs, metal = textures(cem_dir, tmpl_dir)
    narrow, drop = fit(pieces(cem_dir, texs[HEAD_TEX]))  # (the socket found on his own paint)
    parts = pieces(cem_dir, texs[HEAD_TEX], narrow, drop)
    lift = knot_lift(parts)
    shadow, dark = back_shadow(cem_dir, texs[HEAD_TEX])
    texs[HEAD_TEX] = np.where(shadow[..., None], fill(texs[HEAD_TEX], dark), texs[HEAD_TEX])   # filled from cement only
    log('the shadow behind the topknot: %d texels painted over' % shadow.sum())
    mat = nud.read(os.path.join(tmpl_dir, 'model.nud'))[0].polygons[0].materials[0]
    mmat = nud.read(os.path.join(tmpl_dir, 'metal.nud'))[0].polygons[0].materials[0]
    assert len(mat.textures) == 3 and len(mmat.textures) == 4
    for c in range(8):
        base = TEX_BASE + 0x80 * c
        ids = {HEAD_TEX: base, NORMAL_TEX: base + 1, KNOT_TEX: base + 2}
        dst = os.path.join(out_dir, 'cementosscap', 'c%02d' % c)
        os.makedirs(dst, exist_ok=True)
        for f in os.listdir(tmpl_dir):
            if f not in ('model.nud', 'metal.nud', 'model.nut'):
                shutil.copy(os.path.join(tmpl_dir, f), os.path.join(dst, f))
        meshes, metals = [], []
        for i, (tex, pos, nrm, tan, bit, uv, col, idx) in enumerate(parts):
            p = nud.Polygon()
            p.pos, p.nrm, p.tan, p.bit = pos, nrm, tan, bit
            n = len(pos)
            p.bones = np.zeros((n, 4), np.int64)
            p.weights = np.tile([255, 0, 0, 0], (n, 1))
            p.uvs, p.col, p.idx = [uv], col, idx
            m = mat.copy()
            m.textures[0]['hash'], m.textures[1]['hash'] = ids[tex], ids[NORMAL_TEX]
            p.materials = [m]
            name = 'cementoss_%s_%d_VIS_O_OBJ' % ('head' if tex == HEAD_TEX else 'topknot', i)
            meshes.append(nud.Mesh(name, [p], bone=-1, bind=4))
            q = nud.Polygon()
            q.pos, q.nrm, q.tan, q.bit, q.bones, q.weights, q.uvs, q.col, q.idx = \
                p.pos, p.nrm, p.tan, p.bit, p.bones, p.weights, p.uvs, p.col, p.idx
            mm = mmat.copy()
            mm.textures[0]['hash'], mm.textures[2]['hash'] = base + 3, ids[NORMAL_TEX]
            q.materials = [mm]
            metals.append(nud.Mesh(name, [q], bone=-1, bind=4))
        open(os.path.join(dst, 'model.nud'), 'wb').write(nud.write(meshes, top_bone=0))
        open(os.path.join(dst, 'metal.nud'), 'wb').write(nud.write(metals, top_bone=0))
        open(os.path.join(dst, 'model.nut'), 'wb').write(nut.write_ntwu(
            [(ids[k], 0x31, texs[k]) for k in (HEAD_TEX, NORMAL_TEX, KNOT_TEX)] + [(base + 3, 0x31, metal)]))
    allp = np.concatenate([p[1] for p in parts])
    c, r = SPHERE
    inside = (np.linalg.norm(allp - c, axis=1) < r).mean()
    half = np.abs(allp[:, 0]).max()
    log('cementosscap c00 - c07: %d meshes, %d vertices, box %s .. %s (hat frame), %.1f %% of vertices inside '
        'Kirby\'s body sphere; half width %.2f; textures 0x%08X + 0x80 x NN' % (
            len(parts), len(allp), np.round(allp.min(0), 2).tolist(), np.round(allp.max(0), 2).tolist(),
            100 * inside, half, TEX_BASE))
    head = np.concatenate([q[1] for q in parts if q[0] == HEAD_TEX])
    edge = head[head[:, 1] < BOTTOM - drop + EDGE]
    gap = np.linalg.norm(edge - c, axis=1) - r
    log('fit: narrowed x %.4f (width %.2f, depth %.2f), lowered %.2f (bottom edge y %.2f, top y %.2f); the bottom edge '
        '%.3f .. %.3f off the skin (the corners 0 = on it, the middle in his head)' % (
            narrow, np.ptp(head[:, 0]), np.ptp(head[:, 2]), drop, edge[:, 1].min(), head[:, 1].max(), gap.min(),
            gap.max()))
    knot = np.concatenate([q[1] for q in parts if q[0] == KNOT_TEX])
    log('the topknot: lifted %.2f up the block\'s back (clear of his skin), y %.2f .. %.2f (the block\'s top %.2f)' % (
        lift, knot[:, 1].min(), knot[:, 1].max(), head[:, 1].max()))
    return parts


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 3:
        sys.exit(__doc__)
    build(*args)


if __name__ == '__main__':
    main()
