#!/usr/bin/env python3
"""Renders a skinned binary FBX (a model as tools/xfbin_to_fbx.py or Blender writes it), at rest or posed by an
animation FBX of the same skeleton, with tools/nud_preview.py's software rasteriser. Reads the files back with
tools/fbx_bin.py, so it checks what the Moveset Mapper gets.

  python3 tools/fbx_preview.py MODEL.fbx OUT.png [--anim ANIM.fbx --frames 0,5,10] [--yaw 0,90] [--size 360]
                                [--hitboxes ANIM.json [--rate-set N]] [--focus NAME[,NAME..] [--zoom F]]

One tile a (frame, yaw); yaw 0 looks at the model's front (+Z toward the viewer, Y up), 90 at its side.
Skinning: v = sum of w x bone world (posed) x cluster Transform x v (Blender's clusters: Transform = the mesh in
the bone's bind space). The pose: each animated bone's Lcl Translation / Rotation (Euler XYZ) / Scaling at that
frame (linear keys, the file's TimeMode frame rate), the others at their rest Lcl values.

--hitboxes: an xfbin_to_fbx sidecar; its rate set N's (default 0) hitboxes live on each frame (on <= frame <= off)
are drawn as red wire boxes, a green cross at the bone they follow (hitbox_world: docs/xfbin-conversion.md).

--focus: frame only the meshes whose names contain one of these (e.g. 'face,eye' for a close-up of the head; every
mesh is still drawn); --zoom F: a view F times closer.

Textures with alpha are alpha-tested as the Moveset Mapper does (any texel alpha under 250: texels under 128 are not
drawn): ASBR's eyelashes are black cards cut out by their alpha. --no-alpha-test draws them whole.
"""
import argparse
import bisect
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import fbx_bin as F  # noqa: E402
import nud_preview as NP  # noqa: E402

TICKS = 46186158000
NO_ALPHA_TEST = False              # --no-alpha-test: draw every texel (as before; for comparisons)
TIME_MODES = {0: 30, 1: 120, 2: 100, 3: 60, 4: 50, 5: 48, 6: 30, 7: 30, 10: 25, 11: 24}


def _name(raw):
    return raw.split(b'\x00')[0].decode('utf-8', 'replace')


def _arr(node, name):
    for k in node[2]:
        if k[0] == name:
            return k[1][0]
    return None


def _mat16(v):
    return np.array(v, np.float64).reshape(4, 4).T


def lcl_matrix(t, r, s):
    x, y, z = (math.radians(a) for a in r)
    rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    m = np.eye(4)
    m[:3, :3] = rz @ ry @ rx @ np.diag(s)
    m[:3, 3] = t
    return m


class Scene:
    """the models (name, kind, parent, rest Lcl), meshes with their clusters and textures, curves"""

    def __init__(self, path):
        self.path = path
        _v, nodes = F.load(path)
        gs = F.props70(F.find(nodes, 'GlobalSettings')[0])
        tm = gs.get('TimeMode', [0])[0]
        self.fps = gs.get('CustomFrameRate', [30])[0] if tm == 14 else TIME_MODES.get(tm, 30)
        objs = F.find(nodes, 'Objects')[0][2]
        self.byid = {n[1][0]: n for n in objs}
        conns = [c[1] for c in F.find(nodes, 'Connections')[0][2] if c[0] == 'C']
        self.kids, self.parent, self.op = {}, {}, []
        for c in conns:
            how, a, b = c[0], c[1], c[2]
            self.kids.setdefault(b, []).append(a)
            if how == b'OO' and self.kind(a) == 'Model' and self.kind(b) == 'Model':
                self.parent[a] = b
            if how == b'OP':
                self.op.append((a, b, c[3].decode()))
        self.models = {i: n for i, n in self.byid.items() if n[0] == 'Model'}
        self.names = {i: _name(n[1][1]) for i, n in self.models.items()}
        self.rest = {}
        for i, n in self.models.items():
            p = F.props70(n)
            self.rest[i] = [list(p.get('Lcl Translation', [0, 0, 0])), list(p.get('Lcl Rotation', [0, 0, 0])),
                            list(p.get('Lcl Scaling', [1, 1, 1]))]
        self.curves = {}          # model id -> {prop: {axis: (frames, values)}}
        self.stop = 0
        for st in [n for n in objs if n[0] == 'AnimationStack']:
            self.stop = F.props70(st).get('LocalStop', [0])[0] / TICKS * self.fps
        for cn, mid, prop in self.op:
            if self.kind(cn) == 'AnimationCurveNode' and mid in self.models:
                ax = {}
                for cv, cn2, axis in self.op:
                    if cn2 == cn and self.kind(cv) == 'AnimationCurve':
                        c = self.byid[cv]
                        ax[axis] = ([t / TICKS * self.fps for t in _arr(c, 'KeyTime')], _arr(c, 'KeyValueFloat'))
                self.curves.setdefault(mid, {})[prop] = ax

    def kind(self, i):
        n = self.byid.get(i)
        return n[0] if n else None

    def bone_by_name(self):
        return {self.names[i]: i for i, n in self.models.items() if n[1][2] in (b'LimbNode', b'Limb', b'Root')}

    def local(self, mid, frame=None, curves=None):
        t, r, s = (list(v) for v in self.rest[mid])
        ch = (curves or {}).get(mid) if frame is not None else None
        if ch:
            for k, prop in enumerate(('Lcl Translation', 'Lcl Rotation', 'Lcl Scaling')):
                for j, ax in enumerate(('d|X', 'd|Y', 'd|Z')):
                    c = ch.get(prop, {}).get(ax)
                    if c:
                        (t, r, s)[k][j] = _sample(c, frame)
        return lcl_matrix(t, r, s)

    def worlds(self, frame=None, curves=None, rename=None):
        """{model id: world}; curves keyed by model id of this scene (rename: other scene's ids -> ours)"""
        w = {}

        def get(i):
            if i not in w:
                p = self.parent.get(i)
                loc = self.local(i, frame, curves)
                w[i] = loc if p is None else get(p) @ loc
            return w[i]
        for i in self.models:
            get(i)
        return w


def _sample(c, f):
    ts, vs = c
    if f <= ts[0]:
        return vs[0]
    if f >= ts[-1]:
        return vs[-1]
    i = bisect.bisect_right(ts, f) - 1
    return vs[i] + (vs[i + 1] - vs[i]) * (f - ts[i]) / (ts[i + 1] - ts[i])


def meshes(sc):
    """[{name, pos, nrm, uv, tri, clusters: [(bone model id, indexes, weights, Transform)], img}]"""
    from PIL import Image
    out = []
    base = os.path.dirname(sc.path)
    cache = {}
    for mid, m in sc.models.items():
        if m[1][2] != b'Mesh':
            continue
        geo = [k for k in sc.kids.get(mid, []) if sc.kind(k) == 'Geometry']
        if not geo:
            continue
        g = sc.byid[geo[0]]
        pos = np.array(_arr(g, 'Vertices'), np.float64).reshape(-1, 3)
        pvi = np.array(_arr(g, 'PolygonVertexIndex'), np.int64)
        tri = np.where(pvi < 0, -pvi - 1, pvi).reshape(-1, 3)
        uv = np.zeros((len(pos), 2))
        for k in g[2]:
            if k[0] == 'LayerElementUV' and k[1][0] == 0:
                u = np.array(_arr(k, 'UV')).reshape(-1, 2)
                ui = np.array(_arr(k, 'UVIndex'))
                uv[tri.ravel()] = u[ui]
        uv[:, 1] = 1 - uv[:, 1]
        clusters = []
        for sk in [k for k in sc.kids.get(geo[0], []) if sc.kind(k) == 'Deformer']:
            for cl in sc.kids.get(sk, []):
                if sc.kind(cl) != 'Deformer':
                    continue
                bone = [b for b in sc.kids.get(cl, []) if sc.kind(b) == 'Model'][0]
                n = sc.byid[cl]
                clusters.append((bone, np.array(_arr(n, 'Indexes') or [], np.int64),
                                 np.array(_arr(n, 'Weights') or [], np.float64), _mat16(_arr(n, 'Transform'))))
        img = None
        for mat in [k for k in sc.kids.get(mid, []) if sc.kind(k) == 'Material']:
            for tex, m2, prop in sc.op:
                if m2 == mat and prop == 'DiffuseColor' and sc.kind(tex) == 'Texture':
                    fn = _arr(sc.byid[tex], 'RelativeFilename').decode()
                    if fn not in cache:
                        p = os.path.join(base, fn)
                        cache[fn] = np.asarray(Image.open(p).convert('RGBA')) if os.path.exists(p) else None
                    img = cache[fn]
        # the Mapper's rule (Preview.cs): a texture with any alpha under 250 is alpha-tested, texels under 128 dropped
        at = img is not None and bool((img[..., 3] < 250).any())
        if img is None:
            img = np.full((4, 4, 4), 200, np.uint8)
        out.append(dict(name=sc.names[mid], pos=pos, uv=uv, tri=tri, clusters=clusters, img=img, wrap=(1, 1), cull=0,
                        alpha_test=at and not NO_ALPHA_TEST))
    return out


def posed_worlds(sc, anim=None, frame=0.0):
    """{model id: world}: the model's rest, or posed by the animation (bones by name)"""
    if anim is None:
        return sc.worlds()
    ours = sc.bone_by_name()
    theirs = anim.bone_by_name()
    curves = {ours[n]: anim.curves[i] for n, i in theirs.items() if n in ours and i in anim.curves}
    return sc.worlds(frame, curves)


def skeleton_root(sc):
    bones = sc.bone_by_name()
    ids = set(bones.values())
    return [i for i in bones.values() if sc.parent.get(i) not in ids][0]


def hitbox_world(sc, w, rest, hb):
    """(centre [3], axes [3, 3] (columns: the character's left, up, forward), half sizes [3]) of a sidecar hitbox in
    the FBX scene: the bone's world position + the offset in the character's frame, which is the FBX axes at rest
    turned by the root bone's world rotation relative to its rest"""
    bones = sc.bone_by_name()
    root = skeleton_root(sc)
    rot = w[root][:3, :3] @ np.linalg.inv(rest[root][:3, :3])
    centre = w[bones[hb['bone']]][:3, 3] + rot @ np.asarray(hb['offset'], float)
    return centre, rot, np.asarray(hb['half_size'], float)


def live(hb, f):
    on = 0 if hb['on'] == 'Start' else hb['on']
    off = math.inf if hb['off'] == 'End' else hb['off']
    return on <= f <= off


def box_lines(c, ax, half):
    signs = ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))
    corners = [c + ax @ (half * np.array(s)) for s in signs]
    edges = ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7))
    return [(corners[a], corners[b]) for a, b in edges]


def draw_boxes(img, boxes, size, view, yaw):
    """red wire boxes (and a green cross at each bone) over a drawn tile"""
    from PIL import Image, ImageDraw
    th = math.radians(yaw)
    R = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
    cx, cy, span = view

    def scr(p):
        q = R @ p
        return (((q[0] - cx) / span + 0.5) * size, (0.5 - (q[1] - cy) / span) * size)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for c, ax, half, bone in boxes:
        for a, b in box_lines(c, ax, half):
            d.line([scr(a), scr(b)], fill=(255, 60, 60), width=2)
        x, y = scr(bone)
        d.line([(x - 5, y), (x + 5, y)], fill=(80, 255, 80), width=2)
        d.line([(x, y - 5), (x, y + 5)], fill=(80, 255, 80), width=2)
    return np.asarray(im)


def pose(sc, items, anim=None, frame=0.0):
    """posed copies of the mesh items: bone worlds from the model's rest, or the animation's (bones by name)"""
    w = posed_worlds(sc, anim, frame)
    out = []
    for it in items:
        P = np.c_[it['pos'], np.ones(len(it['pos']))]
        acc = np.zeros((len(P), 3))
        tot = np.zeros(len(P))
        for bone, idx, wt, tr in it['clusters']:
            if len(idx) == 0:
                continue
            q = (w[bone] @ tr @ P[idx].T).T[:, :3]
            acc[idx] += wt[:, None] * q
            tot[idx] += wt
        pos = acc / np.maximum(tot, 1e-9)[:, None]
        a, b, c = (pos[it['tri'][:, k]] for k in range(3))
        fn = np.cross(b - a, c - a)
        vn = np.zeros_like(pos)
        for k in range(3):
            np.add.at(vn, it['tri'][:, k], fn)
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        out.append(dict(it, pos=pos, nrm=vn))
    return out


def sheet(tiles, cols):
    from PIL import Image
    h, w = tiles[0].shape[:2]
    rows = (len(tiles) + cols - 1) // cols
    can = np.zeros((rows * h, cols * w, 3), np.uint8)
    for k, t in enumerate(tiles):
        r, c = divmod(k, cols)
        can[r * h:(r + 1) * h, c * w:(c + 1) * w] = t
    return Image.fromarray(can)


def render(model, out, anim=None, frames=None, yaws=(0, 90), size=360, title='', hitboxes=(), focus=(), zoom=1.0):
    sc = Scene(model)
    items = meshes(sc)
    framed = [k for k, it in enumerate(items) if any(f in it['name'] for f in focus)] if focus else None
    if framed == []:
        raise SystemExit('--focus: no mesh named like %s' % ', '.join(focus))
    an = Scene(anim) if anim else None
    if an is not None and frames is None:
        n = int(round(an.stop))
        frames = sorted(set(int(round(x)) for x in np.linspace(0, n, 6)))
    frames = frames if an is not None else [None]
    posed = [pose(sc, items, an, f) for f in frames]
    rest = sc.worlds()
    bones = sc.bone_by_name()
    boxes = []
    for f in frames:
        w = posed_worlds(sc, an, f)
        boxes.append([hitbox_world(sc, w, rest, hb) + (w[bones[hb['bone']]][:3, 3],) for hb in hitboxes
                      if hb.get('bone') in bones and live(hb, f or 0)])
    view = None
    tiles = []
    for yaw in yaws:
        for f, ps, bx in zip(frames, posed, boxes):
            extra = [dict(pos=np.array([p for x in bx for e in box_lines(*x[:3]) for p in e]))] if bx else []
            v = NP.fit([ps[k] for k in framed] if framed else ps + extra, yaw, 1.25 / zoom)
            view = view or {}
            view[yaw] = (v[0], v[1], max(view.get(yaw, (0, 0, 0))[2], v[2]))
    for yaw in yaws:
        for f, ps, bx in zip(frames, posed, boxes):
            img = NP.draw(ps, size, view[yaw], yaw)
            if bx:
                img = draw_boxes(img, bx, size, view[yaw], yaw)
            note = ' (%d hitbox%s)' % (len(bx), 'es' if len(bx) > 1 else '') if bx else ''
            tiles.append(NP.label(img, '%s %s yaw %d%s' % (title, 'rest' if f is None else 'f%d' % f, yaw, note)))
    sheet(tiles, len(frames)).save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('out')
    ap.add_argument('--anim')
    ap.add_argument('--frames')
    ap.add_argument('--yaw', default='0,90')
    ap.add_argument('--size', type=int, default=360)
    ap.add_argument('--title', default='')
    ap.add_argument('--hitboxes', help='an xfbin_to_fbx animation sidecar (ANM.json): draw its hitboxes')
    ap.add_argument('--rate-set', type=int, default=0, help='which of the sidecar\'s rate sets (default 0)')
    ap.add_argument('--focus', default='', help='frame only the meshes whose names contain one of these (a,b,..)')
    ap.add_argument('--zoom', type=float, default=1.0, help='view this many times closer')
    ap.add_argument('--no-alpha-test', action='store_true', help='draw texels with alpha under 128 too')
    a = ap.parse_args()
    global NO_ALPHA_TEST
    NO_ALPHA_TEST = a.no_alpha_test
    frames = [int(x) for x in a.frames.split(',')] if a.frames else None
    hbs = []
    if a.hitboxes:
        import json
        with open(a.hitboxes) as fh:
            rs = json.load(fh).get('rate_sets', [])
        hbs = rs[a.rate_set]['hitboxes'] if a.rate_set < len(rs) else []
    render(a.model, a.out, a.anim, frames, [float(y) for y in a.yaw.split(',')], a.size, a.title, hbs,
           [f for f in a.focus.split(',') if f], a.zoom)


if __name__ == '__main__':
    main()
