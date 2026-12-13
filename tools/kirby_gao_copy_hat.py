"""Kirby's Incineroar copy hat (fighters/kirby/specials.md "Incineroar copy"): the top of Incineroar's own head (his
Smash 4 model, the port's: fighter/gaogaen/model/body/cNN) - the black cap with his ears, the red stripe down its
middle and his two red brow flares - fitted onto Kirby's head as a Smash 4 hat model
(fighter/kirby/model/gaogaencap/c00 - c07: model.nud, metal.nud, model.nut and the template hat's other files).
tools/kirby_copy_more_cave.py loads model/gaogaencap/cNN (NN: Kirby's costume, as every Smash 4 copy hat) for an
Incineroar player's slot.

  python3 tools/kirby_gao_copy_hat.py GAO_BODY_DIR TEMPLATE_HAT_DIR OUT_MODEL_DIR

GAO_BODY_DIR: Incineroar's fighter/gaogaen/model/body (c00 - c07: model.nud, model.nut, model.vbn). TEMPLATE_HAT_DIR:
a rigid Kirby copy hat (Cementoss's fighter/kirby/model/cementosscap/c00 or Hero's bravecap/c00: one bone TopN; its
vbn, jtb, mta, nhb, sb and xmb are copied, its model / metal materials are the templates, its metal texture reused).

Ultimate's own hat (kirby/model/copy_gaogaen_cap) was not available (the Ultimate Kirby model archive could not be
downloaded), so the hat is made from his model, as Cementoss's (tools/kirby_cem_copy_hat.py): Ultimate's is the same
part of him (his head's top with the ears and the brows).

What is kept: the triangles of his first five body polygons (texture 0x40C30000 + 0x400 x NN, his body / head) whose
three vertices are skinned mostly to HeadN, EarL / EarR or BrowL1 / BrowR1 (not his mane: the Hair* bones, nor his
face, eyes and mouth, which are their own meshes: Kirby's face shows) and lie at or above HEAD_CUT (above his eyes).
Placement: a sphere is fitted to the kept HeadN vertices (his skull) and the cap is scaled about its centre so that
sphere becomes FIT x Kirby's body sphere (centre y 5.28, radius 4.70; BodyBN, the bone the game puts a hat on, at y
5.17: the hat's vertices are offsets from it in Kirby's world frame), then lifted LIFT (a cap on his crown, not over
his eyes). Every costume's hat uses that costume's own texture (Incineroar's cNN), so the colours are his.
Texture ids: 0x40C3F000 + 0x80 x NN (kirby_copy_hats.py's scheme; his own are 0x40C30000 - 0x40C31C01): + 0 the
body texture, + 1 its normal map, + 3 the metal texture.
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
import kirby_cem_copy_hat as CH  # noqa: E402
import kirby_copy_motions as KM  # noqa: E402

KEEP = ('HeadN', 'EarL', 'EarR', 'BrowL1', 'BrowR1')
HEAD_CUT = 18.2          # his eyes: y 17.8 - 18.8 (their own mesh), his head's top 20.4
POLYS = 5                # his body mesh's first five polygons hold his head (the rest: belt, claws, face meshes)
FIT = 1.06               # his skull's sphere -> this x Kirby's body sphere
LIFT = 0.35              # then up this much
TEX_BASE = 0x40C3F000
TEX_SIZE = 512           # his 1024 body texture, halved (the hat uses a small part of it)
SPHERE = CH.SPHERE       # Kirby's body sphere in the hat frame


def weights(path, ms):
    """each rigged polygon's bone indices / weights (p.rb, p.rw) from its vertex add section"""
    d = open(path, 'rb').read()
    if d[:2] == b'\x78\x9c':
        d = zlib.decompress(d)
    for m in ms:
        for p in m.polygons:
            if p.pos is not None or getattr(p, 'rpos', None) is None:
                continue
            st = nud._vertex_add_stride(p.vert_size)
            a = np.frombuffer(d, np.uint8, p.nv * st, p.vaoff).reshape(p.nv, st)
            o = 12 + {0: 4, 1: 20, 3: 52, 6: 8, 7: 24}[p.vert_size & 0xF]
            wt = p.vert_size >> 4
            if wt == 4:
                p.rb, p.rw = a[:, o:o + 4].astype(int), a[:, o + 4:o + 8] / 255.0
            elif wt == 2:
                p.rb = a[:, o:o + 8].copy().view('>u2').astype(int)
                p.rw = a[:, o + 8:o + 16].copy().view('>f2').astype(np.float64)
            else:
                p.rb = a[:, o:o + 16].copy().view('>u4').astype(int)
                p.rw = a[:, o + 16:o + 32].copy().view('>f4').astype(np.float64)


def sphere_fit(pts):
    """least-squares sphere (centre, radius)"""
    a = np.c_[2 * pts, np.ones(len(pts))]
    b = (pts * pts).sum(1)
    x = np.linalg.lstsq(a, b, rcond=None)[0]
    c = x[:3]
    return c, float(np.sqrt(x[3] + c @ c))


def kept(cdir):
    """[(polygon, [triangles], dominant bone names)] of the cap's triangles (his model space)"""
    ms = CH.rigged(os.path.join(cdir, 'model.nud'))
    weights(os.path.join(cdir, 'model.nud'), ms)
    names = [s[0] for s in KM.s4_skeleton(os.path.join(cdir, 'model.vbn'))]
    out = []
    for p in ms[0].polygons[:POLYS]:
        if getattr(p, 'rpos', None) is None:
            continue
        dom = np.array([names[b] for b in p.rb[np.arange(p.nv), p.rw.argmax(1)]])
        tris = [t for t in CH.triangles(p.idx, p.strip)
                if p.rpos[list(t), 1].min() >= HEAD_CUT and all(dom[v] in KEEP for v in t)]
        if tris:
            out.append((p, tris, dom))
    return out


def transform(parts):
    """(centre, scale, offset): his model space -> the hat frame, q = (v - centre) * scale + offset"""
    skull = np.concatenate([p.rpos[sorted({v for t in tris for v in t})][
        dom[sorted({v for t in tris for v in t})] == 'HeadN'] for p, tris, dom in parts])
    c, r = sphere_fit(skull)
    kc, kr = SPHERE
    s = FIT * kr / r
    return c, s, kc + np.array([0.0, LIFT, 0.0]), r


def pieces(cdir):
    parts = kept(cdir)
    c, s, off, r = transform(parts)
    out = []
    for p, tris, _dom in parts:
        used = sorted({v for t in tris for v in t})
        remap = {v: i for i, v in enumerate(used)}
        pos = (p.rpos[used] - c) * s + off
        nrm, tan, bit = CH.frames(p, used, np.ones(3))
        col = p.col[used] if p.col is not None else np.full((len(used), 4), 127.0)
        out.append((p.materials[0].textures[0]['hash'], pos, nrm, tan, bit, p.uvs[0][used], col,
                    np.array([[remap[v] for v in t] for t in tris], np.int64).ravel()))
    return out, (c, s, off, r)


def textures(cdir):
    """(body texture, its normal map) of a costume, RGBA at TEX_SIZE"""
    from PIL import Image
    d, texs = nut.load(os.path.join(cdir, 'model.nut'))
    ids = sorted(t.tex_id for t in texs)
    body, norm = ids[0], ids[1]
    assert body & 0xFF == 0 and norm == body + 1, 'not his body texture pair: %08X %08X' % (body, norm)
    out = []
    for i in (body, norm):
        img = nut.decode(d, next(t for t in texs if t.tex_id == i))
        if img.shape[0] != TEX_SIZE:
            img = np.asarray(Image.fromarray(img.astype(np.uint8)).resize((TEX_SIZE, TEX_SIZE), Image.LANCZOS))
        out.append(img)
    return out


def build(body_dir, tmpl_dir, out_dir, log=print):
    parts, (c, s, off, r) = pieces(os.path.join(body_dir, 'c00'))
    mat = nud.read(os.path.join(tmpl_dir, 'model.nud'))[0].polygons[0].materials[0]
    mmat = nud.read(os.path.join(tmpl_dir, 'metal.nud'))[0].polygons[0].materials[0]
    assert len(mat.textures) == 3 and len(mmat.textures) == 4
    md, mtexs = nut.load(os.path.join(tmpl_dir, 'model.nut'))
    metal_id = nud.read(os.path.join(tmpl_dir, 'metal.nud'))[0].polygons[0].materials[0].textures[0]['hash']
    metal = nut.decode(md, next(t for t in mtexs if t.tex_id == metal_id))
    for cn in range(8):
        body, norm = textures(os.path.join(body_dir, 'c%02d' % cn))
        base = TEX_BASE + 0x80 * cn
        dst = os.path.join(out_dir, 'gaogaencap', 'c%02d' % cn)
        os.makedirs(dst, exist_ok=True)
        for f in os.listdir(tmpl_dir):
            if f not in ('model.nud', 'metal.nud', 'model.nut'):
                shutil.copy(os.path.join(tmpl_dir, f), os.path.join(dst, f))
        meshes, metals = [], []
        for i, (_tex, pos, nrm, tan, bit, uv, col, idx) in enumerate(parts):
            p = nud.Polygon()
            p.pos, p.nrm, p.tan, p.bit = pos, nrm, tan, bit
            n = len(pos)
            p.bones = np.zeros((n, 4), np.int64)
            p.weights = np.tile([255, 0, 0, 0], (n, 1))
            p.uvs, p.col, p.idx = [uv], col, idx
            m = mat.copy()
            m.textures[0]['hash'], m.textures[1]['hash'] = base, base + 1
            p.materials = [m]
            name = 'gaogaen_cap_%d_VIS_O_OBJ' % i
            meshes.append(nud.Mesh(name, [p], bone=-1, bind=4))
            q = nud.Polygon()
            q.pos, q.nrm, q.tan, q.bit, q.bones, q.weights, q.uvs, q.col, q.idx = \
                p.pos, p.nrm, p.tan, p.bit, p.bones, p.weights, p.uvs, p.col, p.idx
            mm = mmat.copy()
            mm.textures[0]['hash'], mm.textures[2]['hash'] = base + 3, base + 1
            q.materials = [mm]
            metals.append(nud.Mesh(name, [q], bone=-1, bind=4))
        open(os.path.join(dst, 'model.nud'), 'wb').write(nud.write(meshes, top_bone=0))
        open(os.path.join(dst, 'metal.nud'), 'wb').write(nud.write(metals, top_bone=0))
        open(os.path.join(dst, 'model.nut'), 'wb').write(nut.write_ntwu(
            [(base, 0x31, body), (base + 1, 0x31, norm), (base + 3, 0x31, metal)]))
    allp = np.concatenate([q[1] for q in parts])
    kc, kr = SPHERE
    inside = (np.linalg.norm(allp - kc, axis=1) < kr).mean()
    log('gaogaencap c00 - c07: %d meshes, %d vertices, %d triangles; his skull sphere r %.2f at %s -> x %.3f; box %s '
        '.. %s (hat frame), %.1f %% of vertices inside Kirby\'s body sphere; textures 0x%08X + 0x80 x NN' % (
            len(parts), len(allp), sum(len(q[7]) // 3 for q in parts), r, np.round(c, 2).tolist(), s,
            np.round(allp.min(0), 2).tolist(), np.round(allp.max(0), 2).tolist(), 100 * inside, TEX_BASE))
    return parts


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 3:
        sys.exit(__doc__)
    build(*args)


if __name__ == '__main__':
    main()
