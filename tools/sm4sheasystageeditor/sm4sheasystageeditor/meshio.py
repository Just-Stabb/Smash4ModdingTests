"""Reading 3D models to import: Wavefront OBJ (+ MTL), FBX (binary or ASCII 7.x), COLLADA (.dae) and glTF 2.0 (.gltf
/ .glb). The scene comes out Y-up (the game's), in the file's units, as triangle meshes with their positions, normals,
UVs (v up, as the files store them), vertex colours and a material each (a colour and a diffuse texture file).

FBX and COLLADA build on Sm4shCloneTool's readers (anim_import.py: the FBX node tree, binary through vendor/fbx_bin.py
or ASCII; each node's transform with its rotation order, pre / post rotations and pivots; COLLADA's transform
elements); this module adds the geometry (polygons, their layers / inputs), the materials and the textures.
"""
import base64
import json
import os
import re
import struct
import xml.etree.ElementTree as ET

import numpy as np

from . import _paths  # noqa: F401
from sm4shclonetool import anim_import as AI  # noqa: E402

MODEL_TYPES = [('3D models (OBJ, FBX, COLLADA, glTF)', '*.obj *.fbx *.dae *.gltf *.glb'), ('Wavefront OBJ', '*.obj'),
               ('FBX', '*.fbx'), ('COLLADA', '*.dae'), ('glTF', '*.gltf *.glb'), ('all files', '*.*')]
EXTS = ('.obj', '.fbx', '.dae', '.gltf', '.glb')


class MeshError(Exception):
    pass


class Material:
    def __init__(self, name, color=(1, 1, 1, 1), texture=None, alpha=None):
        self.name, self.color, self.texture, self.alpha = name, tuple(color), texture, alpha

    def __repr__(self):
        return 'Material(%r, %s, %r)' % (self.name, self.color, self.texture)


class Mesh:
    def __init__(self, name, pos, idx, nrm=None, uv=None, col=None, material=''):
        self.name = name
        self.pos = np.asarray(pos, dtype=np.float64).reshape(-1, 3)
        self.idx = np.asarray(idx, dtype=np.int64).reshape(-1)
        self.nrm = None if nrm is None else np.asarray(nrm, dtype=np.float64).reshape(-1, 3)
        self.uv = None if uv is None else np.asarray(uv, dtype=np.float64).reshape(-1, 2)
        self.col = None if col is None else np.asarray(col, dtype=np.float64).reshape(-1, 4)
        self.material = material
        self.node = None            # (1.13) the file's node the mesh is on (its id, as animimport's rig names it)
        self.skin = None            # (1.13) (joint node ids, joints [n, 4] (into the ids), weights [n, 4]) or None

    def transformed(self, m):
        out = Mesh(self.name, self.pos @ m[:3, :3].T + m[:3, 3], self.idx, None, self.uv, self.col, self.material)
        out.node, out.skin = self.node, self.skin
        if self.nrm is not None:
            n = self.nrm @ np.linalg.inv(m[:3, :3])
            out.nrm = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        if np.linalg.det(m[:3, :3]) < 0:       # a mirroring transform: keep the triangles facing out
            out.idx = self.idx.reshape(-1, 3)[:, ::-1].reshape(-1)
        return out


class Scene:
    def __init__(self, fmt=''):
        self.fmt = fmt
        self.meshes = []
        self.materials = {}
        self.up = '+Y'
        self.unit = None            # metres per unit when the file says
        self.notes = []
        self.path = None            # (1.13) the file read (animimport reads its skeleton and clips from it)
        self.binds = {}             # (1.13) {node id: its world (file axes) at the skin's bind}, from the skins

    def bounds(self):
        if not self.meshes:
            return np.zeros(3), np.zeros(3)
        p = np.concatenate([m.pos for m in self.meshes])
        return p.min(0), p.max(0)

    def triangles(self):
        return sum(len(m.idx) // 3 for m in self.meshes)

    def vertices(self):
        return sum(len(m.pos) for m in self.meshes)

    def summary(self):
        lo, hi = self.bounds()
        return ('%s: %d mesh(es), %d triangles, %d vertices, %d material(s); size %.1f x %.1f x %.1f (file units%s)'
                % (self.fmt, len(self.meshes), self.triangles(), self.vertices(), len(self.materials),
                   *(hi - lo), ', 1 unit = %g m' % self.unit if self.unit else ''))


def load(path):
    ext = os.path.splitext(path)[1].lower()
    if not os.path.isfile(path):
        raise MeshError('no file %s' % path)
    if ext == '.obj':
        sc = read_obj(path)
    elif ext == '.fbx':
        sc = read_fbx(path)
    elif ext == '.dae':
        sc = read_dae(path)
    elif ext in ('.gltf', '.glb'):
        sc = read_gltf(path)
    else:
        raise MeshError('%s: not an OBJ, FBX, COLLADA or glTF file' % os.path.basename(path))
    sc.path = os.path.abspath(path)
    sc.meshes = [m for m in sc.meshes if len(m.idx) >= 3]
    if not sc.meshes:
        raise MeshError('%s: no triangles found' % os.path.basename(path))
    for m in sc.meshes:
        if m.material not in sc.materials:
            sc.materials[m.material] = Material(m.material)
    return sc


# ---------------------------------------------------------------- helpers
def _dedupe(pos, idx_corner, nrm=None, uv=None, col=None):
    """per-corner attributes -> unique vertices: (pos, idx, nrm, uv, col)"""
    return _dedupe_x(pos, nrm, uv, col)[:5]


def _dedupe_x(pos, nrm=None, uv=None, col=None, extra=None):
    """(1.13) _dedupe with extra per-corner columns (a skin's joints and weights) kept apart: (..., extra)"""
    cols = [pos]
    for a in (nrm, uv, col, extra):
        if a is not None:
            cols.append(a)
    key = np.concatenate(cols, axis=1)
    key = np.round(key, 6)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    k = 3
    out = [uniq[:, :3]]
    for a in (nrm, uv, col, extra):
        if a is not None:
            out.append(uniq[:, k:k + a.shape[1]])
            k += a.shape[1]
        else:
            out.append(None)
    return out[0], inv, out[1], out[2], out[3], out[4]


def top4(ids, ws):
    """(1.13) [n, k] joint ids and weights -> the 4 heaviest ([n, 4] ids, [n, 4] weights summing to 1)"""
    ids = np.asarray(ids, dtype=np.int64).reshape(len(ids), -1)
    ws = np.asarray(ws, dtype=np.float64).reshape(len(ws), -1)
    if ids.shape[1] < 4:
        pad = 4 - ids.shape[1]
        ids = np.c_[ids, np.zeros((len(ids), pad), np.int64)]
        ws = np.c_[ws, np.zeros((len(ws), pad))]
    o = np.argsort(-ws, axis=1, kind='stable')[:, :4]
    ids = np.take_along_axis(ids, o, 1)
    ws = np.clip(np.take_along_axis(ws, o, 1), 0, None)
    tot = ws.sum(1, keepdims=True)
    ws = np.where(tot > 1e-12, ws / np.where(tot > 1e-12, tot, 1), np.r_[1.0, 0, 0, 0][None])
    ids = np.where(ws > 0, ids, 0)
    return ids, ws


def _skin_mesh(mesh, joints, extra):
    """(1.13) a mesh's skin from its deduped extra columns (4 joint indices, 4 weights)"""
    if extra is not None and joints:
        mesh.skin = (list(joints), np.rint(extra[:, :4]).astype(np.int64), extra[:, 4:8].astype(np.float64))
    return mesh


def _fan(counts):
    """[(polygon start, corner offsets)] -> corner index triples of a fan triangulation"""
    tris = []
    start = 0
    for n in counts:
        for k in range(1, n - 1):
            tris += [start, start + k, start + k + 1]
        start += n
    return np.array(tris, dtype=np.int64)


def up_matrix(up):
    """the rotation taking a file's up axis to +Y"""
    m = np.eye(4)
    if up in ('+Z', 'Z'):
        m[:3, :3] = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]
    elif up == '-Z':
        m[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
    elif up in ('+X', 'X'):
        m[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
    elif up == '-Y':
        m[:3, :3] = [[1, 0, 0], [0, -1, 0], [0, 0, -1]]
    return m


def _find_texture(base_dir, name):
    """a texture path as written in a file, found next to it (also by its file name alone, any case)"""
    if not name:
        return None
    name = name.strip().strip('"')
    if name.startswith('file://'):
        name = name[7:]
        if re.match(r'^/[A-Za-z]:', name):
            name = name[1:]
    from urllib.parse import unquote
    name = unquote(name)
    cands = [name, os.path.join(base_dir, name)]
    leaf = re.split(r'[\\/]', name)[-1]
    cands += [os.path.join(base_dir, leaf), os.path.join(base_dir, 'textures', leaf)]
    for c in cands:
        if os.path.isfile(c):
            return os.path.abspath(c)
    if os.path.isdir(base_dir):
        low = leaf.lower()
        for f in os.listdir(base_dir):
            if f.lower() == low:
                return os.path.join(base_dir, f)
    return None


# ---------------------------------------------------------------- OBJ
def read_obj(path):
    sc = Scene('OBJ')
    base = os.path.dirname(os.path.abspath(path))
    v, vt, vn, vc = [], [], [], []
    groups = {}             # (object, material) -> lists of corners [(vi, ti, ni)] and polygon sizes
    order = []
    cur_obj, cur_mat = os.path.splitext(os.path.basename(path))[0], ''
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            s = line.split('#', 1)[0].strip()
            if not s:
                continue
            bits = s.split()
            t = bits[0]
            if t == 'v':
                v.append([float(x) for x in bits[1:4]])
                if len(bits) >= 7:
                    vc.append([float(x) for x in bits[4:7]] + [1.0])
                else:
                    vc.append(None)
            elif t == 'vt':
                vt.append([float(bits[1]), float(bits[2]) if len(bits) > 2 else 0.0])
            elif t == 'vn':
                vn.append([float(x) for x in bits[1:4]])
            elif t in ('o', 'g'):
                cur_obj = ' '.join(bits[1:]) or cur_obj
            elif t == 'usemtl':
                cur_mat = ' '.join(bits[1:])
            elif t == 'mtllib':
                for lib in _mtl_names(s[6:].strip()):
                    p = _find_texture(base, lib)
                    if p:
                        sc.materials.update(read_mtl(p))
            elif t == 'f':
                key = (cur_obj, cur_mat)
                if key not in groups:
                    groups[key] = ([], [])
                    order.append(key)
                corners = []
                for c in bits[1:]:
                    parts = (c.split('/') + ['', ''])[:3]
                    ix = [int(x) if x else 0 for x in parts]
                    vi = ix[0] - 1 if ix[0] > 0 else len(v) + ix[0]
                    ti = (ix[1] - 1 if ix[1] > 0 else len(vt) + ix[1]) if ix[1] else -1
                    ni = (ix[2] - 1 if ix[2] > 0 else len(vn) + ix[2]) if ix[2] else -1
                    corners.append((vi, ti, ni))
                if len(corners) >= 3:
                    groups[key][0].extend(corners)
                    groups[key][1].append(len(corners))
    V = np.array(v, dtype=np.float64).reshape(-1, 3)
    T = np.array(vt, dtype=np.float64).reshape(-1, 2) if vt else None
    N = np.array(vn, dtype=np.float64).reshape(-1, 3) if vn else None
    has_vc = any(x is not None for x in vc)
    C = np.array([x if x is not None else [1, 1, 1, 1] for x in vc], dtype=np.float64) if has_vc else None
    for key in order:
        corners, counts = groups[key]
        ca = np.array(corners, dtype=np.int64)
        pos = V[ca[:, 0]]
        uv = T[np.clip(ca[:, 1], 0, None)] if T is not None and (ca[:, 1] >= 0).all() else None
        nrm = N[np.clip(ca[:, 2], 0, None)] if N is not None and (ca[:, 2] >= 0).all() else None
        col = C[ca[:, 0]] if C is not None else None
        tri = _fan(counts)
        p, inv, n, u, c = _dedupe(pos, None, nrm, uv, col)
        sc.meshes.append(Mesh('%s' % key[0] if len(order) == 1 or not key[1] else '%s_%s' % key, p, inv[tri], n, u, c,
                              key[1]))
    return sc


def _mtl_names(s):
    return [x for x in re.findall(r'"([^"]+)"|(\S+(?:\.mtl))', s) for x in x if x] or [s]


def read_mtl(path):
    mats = {}
    base = os.path.dirname(path)
    cur = None
    for line in open(path, 'r', encoding='utf-8', errors='replace'):
        s = line.split('#', 1)[0].strip()
        if not s:
            continue
        bits = s.split()
        t = bits[0]
        if t == 'newmtl':
            cur = Material(' '.join(bits[1:]))
            mats[cur.name] = cur
        elif cur is None:
            continue
        elif t == 'Kd':
            cur.color = tuple(float(x) for x in bits[1:4]) + (cur.color[3],)
        elif t in ('d', 'Tr'):
            a = float(bits[1])
            a = 1 - a if t == 'Tr' else a
            cur.color = cur.color[:3] + (a,)
            if a < 0.999:
                cur.alpha = 'blend'
        elif t == 'map_Kd':
            cur.texture = _find_texture(base, _map_file(bits[1:]))
        elif t == 'map_d' and cur.alpha is None:
            cur.alpha = 'cutout'
    return mats


def _map_file(bits):
    """the file of a map_ statement (its options -s / -o / -bm ... skipped)"""
    out, i = [], 0
    while i < len(bits):
        b = bits[i]
        if b.startswith('-'):
            i += {'-s': 4, '-o': 4, '-t': 4, '-mm': 3}.get(b, 2)
            continue
        out.append(b)
        i += 1
    return ' '.join(out)


# ---------------------------------------------------------------- FBX
def _fbx_tree(path):
    with open(path, 'rb') as f:
        head = f.read(32)
    if head[:20] == b'Kaydara FBX Binary  ':
        import fbx_bin
        try:
            return fbx_bin.load(path)
        except Exception as e:      # noqa: BLE001
            raise MeshError('%s: not a readable binary FBX (%s)' % (os.path.basename(path), e))
    text = open(path, 'rb').read().decode('utf-8', 'replace')
    try:
        return AI.fbx_ascii(text)
    except AI.AnimError as e:
        raise MeshError(str(e))


def _child(node, name):
    for c in node[2]:
        if c[0] == name:
            return c
    return None


def _arr(node, name):
    c = _child(node, name)
    if c is None or not c[1]:
        return None
    v = c[1][0]
    return np.asarray(v if isinstance(v, list) else c[1], dtype=np.float64)


def _str_child(node, name):
    c = _child(node, name)
    return AI._s(c[1][0]) if c is not None and c[1] else ''


def _fbx_layer(geom, layer, data_name, index_name, ncomp, poly_corner, poly_of_corner, cp_of_corner):
    """a layer element's values per polygon corner [corners, ncomp], or None"""
    el = _child(geom, layer)
    if el is None:
        return None
    vals = _arr(el, data_name)
    if vals is None:
        return None
    vals = vals.reshape(-1, ncomp)
    mapping = _str_child(el, 'MappingInformationType')
    ref = _str_child(el, 'ReferenceInformationType')
    idx = _arr(el, index_name)
    if mapping in ('ByPolygonVertex', 'ByPolygonVertices'):
        k = np.arange(len(poly_corner))
    elif mapping in ('ByVertice', 'ByVertex', 'ByControlPoint'):
        k = cp_of_corner
    elif mapping == 'ByPolygon':
        k = poly_of_corner
    elif mapping == 'AllSame':
        k = np.zeros(len(poly_corner), dtype=np.int64)
    else:
        return None
    if ref == 'IndexToDirect' and idx is not None:
        k = idx.astype(np.int64)[k]
    k = np.clip(k.astype(np.int64), 0, len(vals) - 1)
    return vals[k]


def read_fbx(path):
    ver, nodes = _fbx_tree(path)
    if ver and ver < 7000:
        raise MeshError('%s: FBX %d.%d: export as FBX 7.4 or 7.5' % (os.path.basename(path), ver // 1000,
                                                                     ver % 1000 // 100))
    sc = Scene('FBX %d' % ver)
    base = os.path.dirname(os.path.abspath(path))
    top = {}
    for n in nodes:
        top.setdefault(n[0], n)
    gs = AI._props70(top.get('GlobalSettings'))
    up, sign = int(AI._scalar(gs, 'UpAxis', 1)), int(AI._scalar(gs, 'UpAxisSign', 1))
    sc.up = '%s%s' % ('+' if sign >= 0 else '-', 'XYZ'[up if 0 <= up < 3 else 1])
    sc.unit = float(AI._scalar(gs, 'UnitScaleFactor', 1.0)) / 100.0
    if 'Objects' not in top:
        raise MeshError('%s: no Objects (not an FBX 7 scene)' % os.path.basename(path))
    tmpl = {}
    for ot in AI._find((top.get('Definitions') or ('', [], []))[2], 'ObjectType'):
        if ot[1] and AI._s(ot[1][0]) == 'Model':
            for pt in AI._find(ot[2], 'PropertyTemplate'):
                tmpl.update(AI._props70(pt))
    objs = [n for n in top['Objects'][2] if n[1]]
    byid = {n[1][0]: n for n in objs}
    conns = [c[1] for c in (top.get('Connections') or ('', [], []))[2] if c[0] == 'C' and len(c[1]) >= 3]
    models = {i: n for i, n in byid.items() if n[0] == 'Model'}
    parent, geo_of, mats_of, tex_of, vid_of = {}, {}, {}, {}, {}
    skin_of, clusters_of, bone_of = {}, {}, {}             # (1.13) skins: geometry <- skin <- clusters <- bones
    for c in conns:
        how, a, b = AI._s(c[0]), c[1], c[2]
        ka, kb = byid.get(a, ('',))[0], byid.get(b, ('',))[0]
        if how == 'OO' and ka == 'Deformer' and kb == 'Geometry':
            skin_of[b] = a
        elif how == 'OO' and ka == 'Deformer' and kb == 'Deformer':
            clusters_of.setdefault(b, []).append(a)
        elif how == 'OO' and ka == 'Model' and kb == 'Deformer':
            bone_of[b] = a
        if how == 'OO' and ka == 'Model' and kb == 'Model':
            parent[a] = b
        elif how == 'OO' and ka == 'Geometry' and kb == 'Model':
            geo_of.setdefault(b, []).append(a)
        elif how == 'OO' and ka == 'Material' and kb == 'Model':
            mats_of.setdefault(b, []).append(a)
        elif ka == 'Texture' and kb == 'Material':
            prop = AI._s(c[3]) if len(c) > 3 else ''
            if prop in ('DiffuseColor', 'Diffuse', 'BaseColor', 'Maya|baseColor', '') or b not in tex_of:
                if b not in tex_of or prop in ('DiffuseColor', 'Diffuse', 'BaseColor'):
                    tex_of[b] = a
        elif ka == 'Video' and kb == 'Texture':
            vid_of[b] = a
    # materials
    for mid, n in byid.items():
        if n[0] != 'Material':
            continue
        name = AI._obj_name(n[1][1]) if len(n[1]) > 1 else 'material'
        p = AI._props70(n)
        col = p.get('DiffuseColor') or p.get('Diffuse') or [1, 1, 1]
        col = [float(x) for x in col[:3]] if len(col) >= 3 else [1.0, 1.0, 1.0]
        op = p.get('Opacity')
        tf = p.get('TransparencyFactor')
        a = float(op[0]) if op else (1.0 - float(tf[0]) if tf and float(tf[0]) > 0 else 1.0)
        m = Material(name, col + [a], None, 'blend' if a < 0.999 else None)
        tid = tex_of.get(mid)
        if tid is not None:
            t = byid[tid]
            fn = _str_child(t, 'FileName') or _str_child(t, 'RelativeFilename')
            if not fn and tid in vid_of:
                v = byid[vid_of[tid]]
                fn = _str_child(v, 'FileName') or _str_child(v, 'RelativeFilename')
            rel = _str_child(t, 'RelativeFilename')
            m.texture = _find_texture(base, rel) or _find_texture(base, fn)
            if m.texture is None and tid in vid_of:
                content = _child(byid[vid_of[tid]], 'Content')
                if content is not None and content[1] and isinstance(content[1][0], (bytes, bytearray)) and \
                        len(content[1][0]) > 8:
                    m.texture = ('embedded', bytes(content[1][0]))
        sc.materials[mid] = m
    # world transforms
    nodes_ = {}
    for mid, mo in models.items():
        p = dict(tmpl)
        p.update(AI._props70(mo))
        nodes_[mid] = (AI._fbx_node(mid, AI._obj_name(mo[1][1]), '', p, {}, None), p)
    world = {}

    def w(i):
        if i not in world:
            node = nodes_[i][0]
            world[i] = node.rest if parent.get(i) not in nodes_ else w(parent[i]) @ node.rest
        return world[i]
    axes = up_matrix(sc.up)
    for mid in models:
        for gid in geo_of.get(mid, []):
            g = byid[gid]
            verts = _arr(g, 'Vertices')
            pvi = _arr(g, 'PolygonVertexIndex')
            if verts is None or pvi is None:
                continue
            verts = verts.reshape(-1, 3)
            pvi = pvi.astype(np.int64)
            ends = pvi < 0
            cp = np.where(ends, -pvi - 1, pvi)
            counts = np.diff(np.concatenate([[-1], np.nonzero(ends)[0]]))
            poly_of_corner = np.repeat(np.arange(len(counts)), counts)
            nrm = _fbx_layer(g, 'LayerElementNormal', 'Normals', 'NormalsIndex', 3, cp, poly_of_corner, cp)
            uv = _fbx_layer(g, 'LayerElementUV', 'UV', 'UVIndex', 2, cp, poly_of_corner, cp)
            col = _fbx_layer(g, 'LayerElementColor', 'Colors', 'ColorIndex', 4, cp, poly_of_corner, cp)
            mat_el = _child(g, 'LayerElementMaterial')
            mats = mats_of.get(mid, [])
            if mat_el is not None and _arr(mat_el, 'Materials') is not None:
                mi = _arr(mat_el, 'Materials').astype(np.int64)
                if _str_child(mat_el, 'MappingInformationType') == 'AllSame' or len(mi) < len(counts):
                    poly_mat = np.full(len(counts), mi[0] if len(mi) else 0)
                else:
                    poly_mat = mi[:len(counts)]
            else:
                poly_mat = np.zeros(len(counts), dtype=np.int64)
            node, p = nodes_[mid]
            geo = AI.translation(AI._vec(p, 'GeometricTranslation', (0, 0, 0))) @ \
                AI.affine(AI.euler(AI._vec(p, 'GeometricRotation', (0, 0, 0))), np.zeros(3)) @ \
                AI.scaling(AI._vec(p, 'GeometricScaling', (1, 1, 1)))
            m = axes @ w(mid) @ geo
            name = AI._obj_name(models[mid][1][1])
            # (1.13) its skin: each control point's bones and weights (the clusters), the mesh at its bind place
            joints, cj, cw = [], None, None
            for cl in clusters_of.get(skin_of.get(gid), []):
                bone, cn = bone_of.get(cl), byid.get(cl)
                ix, wt = _arr(cn, 'Indexes'), _arr(cn, 'Weights')
                if bone is None or ix is None or wt is None:
                    continue
                if cj is None:
                    cj, cw = [[] for _ in range(len(verts))], [[] for _ in range(len(verts))]
                    tm = _arr(cn, 'Transform')
                    if tm is not None and len(tm) == 16:
                        m = axes @ tm.reshape(4, 4).T @ geo
                tl = _arr(cn, 'TransformLink')
                if tl is not None and len(tl) == 16:
                    sc.binds[bone] = tl.reshape(4, 4).T
                if bone not in joints:
                    joints.append(bone)
                for i, wv in zip(ix.astype(np.int64), wt):
                    if 0 <= i < len(verts) and wv > 0:
                        cj[i].append(joints.index(bone))
                        cw[i].append(float(wv))
            skin_x = None
            if cj is not None:
                k = max(1, max(len(x) for x in cj))
                J = np.array([x + [0] * (k - len(x)) for x in cj], dtype=np.int64)
                W = np.array([x + [0.0] * (k - len(x)) for x in cw], dtype=np.float64)
                J, W = top4(J, W)
                skin_x = np.c_[J, W]
            starts = np.concatenate([[0], np.cumsum(counts)[:-1]])
            for k in sorted(set(poly_mat.tolist())):
                sel = np.nonzero(poly_mat == k)[0]
                corner_idx = np.concatenate([np.arange(starts[s], starts[s] + counts[s]) for s in sel])
                tri = _fan(counts[sel])
                pos = verts[cp[corner_idx]]
                mid_ = mats[k] if 0 <= k < len(mats) else None
                mname = sc.materials[mid_].name if mid_ in sc.materials else ''
                pp, inv, nn, uu, cc, xx = _dedupe_x(pos, None if nrm is None else nrm[corner_idx],
                                                    None if uv is None else uv[corner_idx],
                                                    None if col is None else col[corner_idx],
                                                    None if skin_x is None else skin_x[cp[corner_idx]])
                mesh = Mesh(name if len(set(poly_mat.tolist())) == 1 else '%s_%d' % (name, k), pp, inv[tri], nn, uu,
                            cc, mname)
                mesh.node = mid
                _skin_mesh(mesh, joints, xx)
                sc.meshes.append(mesh.transformed(m))
    sc.materials = {m.name: m for m in sc.materials.values()}
    return sc


# ---------------------------------------------------------------- COLLADA
def _strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]


def read_dae(path):
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as e:
        raise MeshError('%s: not a readable COLLADA file (%s)' % (os.path.basename(path), e))
    _strip_ns(root)
    if root.tag != 'COLLADA':
        raise MeshError('%s: not a COLLADA file' % os.path.basename(path))
    sc = Scene('COLLADA %s' % root.get('version', ''))
    base = os.path.dirname(os.path.abspath(path))
    asset = root.find('asset')
    up = (asset.findtext('up_axis') if asset is not None else None) or 'Y_UP'
    sc.up = '+' + up.strip()[:1].upper()
    u = asset.find('unit') if asset is not None else None
    sc.unit = float(u.get('meter', '1')) if u is not None else None
    images = {}
    for im in root.iter('image'):
        f = im.findtext('init_from')
        if f is None:
            f = im.findtext('init_from/ref')
        if f:
            images[im.get('id')] = f.strip()
    effects = {}
    for ef in root.iter('effect'):
        params = {}
        for npar in ef.iter('newparam'):
            sid = npar.get('sid')
            surf = npar.find('surface/init_from')
            samp = npar.find('sampler2D/source')
            inst = npar.find('sampler2D/instance_image')
            if surf is not None:
                params[sid] = ('surface', (surf.text or '').strip())
            elif samp is not None:
                params[sid] = ('sampler', (samp.text or '').strip())
            elif inst is not None:
                params[sid] = ('image', (inst.get('url') or '').lstrip('#'))
        col, tex, alpha = (1.0, 1.0, 1.0, 1.0), None, None
        for tech in ef.iter('technique'):
            for shade in tech:
                d = shade.find('diffuse')
                if d is None:
                    continue
                c = d.find('color')
                if c is not None:
                    v = [float(x) for x in (c.text or '').split()]
                    col = tuple((v + [1.0] * 4)[:4])
                t = d.find('texture')
                if t is not None:
                    ref = t.get('texture')
                    img = ref
                    seen = 0
                    while img in params and seen < 4:
                        kind, val = params[img]
                        img = val
                        seen += 1
                    tex = images.get(img, img)
                tr = shade.find('transparency/float')
                if tr is not None and tr.text:
                    a = float(tr.text)
                    if 0 <= a < 0.999:
                        col = col[:3] + (a,)
                        alpha = 'blend'
                if shade.find('transparent') is not None and tex is not None and alpha is None:
                    alpha = 'cutout'
        effects[ef.get('id')] = (col, tex, alpha)
    mats = {}
    for m in root.iter('material'):
        ie = m.find('instance_effect')
        ef = effects.get((ie.get('url') or '').lstrip('#')) if ie is not None else None
        name = m.get('name') or m.get('id')
        if ef:
            mats[m.get('id')] = Material(name, ef[0], _find_texture(base, ef[1]) if ef[1] else None, ef[2])
        else:
            mats[m.get('id')] = Material(name)
    geoms = {g.get('id'): g for g in root.iter('geometry')}
    sources = {}
    for s in root.iter('source'):
        fa = s.find('float_array')
        acc = s.find('technique_common/accessor')
        if fa is not None:
            stride = int(acc.get('stride', '1')) if acc is not None else 1
            sources[s.get('id')] = AI._floats(fa.text).reshape(-1, stride)
    vs_lib = root.find('library_visual_scenes')
    want = root.find('scene/instance_visual_scene')
    vs = None
    if vs_lib is not None:
        if want is not None:
            vs = next((v for v in vs_lib.findall('visual_scene') if '#' + (v.get('id') or '') == want.get('url')), None)
        vs = vs if vs is not None else vs_lib.find('visual_scene')
    axes = up_matrix(sc.up)
    placed = []
    order, alias = [], {}                     # (1.13) node ids as the clone tool's reader names them (animimport)
    names_src = {}
    for s_ in root.iter('source'):
        na = s_.find('Name_array')
        if na is None:
            na = s_.find('IDREF_array')
        if na is not None:
            names_src[s_.get('id')] = (na.text or '').split()

    def walk(el, mat_parent, depth):
        if depth > 256:
            return
        for n in el.findall('node'):
            nid = n.get('id') or '%s#%d' % (n.get('name') or n.get('sid') or 'node', len(order))
            order.append(nid)
            for nm in (n.get('name'), n.get('sid'), n.get('id')):
                if nm:
                    alias.setdefault(nm, nid)
            m = mat_parent.copy()
            for c in n:
                if c.tag in ('matrix', 'translate', 'rotate', 'scale', 'lookat'):
                    m = m @ AI._dae_element(c.tag, AI._floats(c.text)[None])[0]
            for ig in list(n.findall('instance_geometry')) + list(n.findall('instance_controller')):
                url = (ig.get('url') or '').lstrip('#')
                sk = None
                if ig.tag == 'instance_controller':
                    ctl = next((c for c in root.iter('controller') if c.get('id') == url), None)
                    sk = ctl.find('skin') if ctl is not None else None
                    url = (sk.get('source') or '').lstrip('#') if sk is not None else ''
                binds = {im.get('symbol'): (im.get('target') or '').lstrip('#') for im in ig.iter('instance_material')}
                placed.append((url, m, binds, n.get('name') or n.get('id') or url, nid, sk))
            walk(n, m, depth + 1)
    if vs is not None:
        walk(vs, np.eye(4), 0)
    else:
        placed = [(gid, np.eye(4), {}, gid, None, None) for gid in geoms]

    def skin_of(sk, nverts):
        """(1.13) a <skin>: (joint node ids, [nverts, 8] 4 joint indexes + 4 weights, the bind shape matrix)"""
        bsm = AI._floats(sk.findtext('bind_shape_matrix') or '1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1').reshape(4, 4)
        jn, ib = None, None
        for i in sk.findall('joints/input'):
            src = (i.get('source') or '').lstrip('#')
            if i.get('semantic') == 'JOINT':
                jn = names_src.get(src)
            elif i.get('semantic') == 'INV_BIND_MATRIX' and src in sources:
                ib = sources[src].reshape(-1)
        vw = sk.find('vertex_weights')
        if not jn or vw is None:
            return None
        joints = [alias.get(nm) for nm in jn]
        if ib is not None and len(ib) >= 16 * len(jn):
            for j, nid in enumerate(joints):
                if nid is not None:
                    try:
                        sc.binds.setdefault(nid, np.linalg.inv(ib[16 * j:16 * j + 16].reshape(4, 4)))
                    except np.linalg.LinAlgError:
                        pass
        joff = woff = None
        wsrc = None
        ins = vw.findall('input')
        for i in ins:
            if i.get('semantic') == 'JOINT':
                joff = int(i.get('offset', '0'))
            elif i.get('semantic') == 'WEIGHT':
                woff = int(i.get('offset', '0'))
                wsrc = sources.get((i.get('source') or '').lstrip('#'))
        if joff is None or woff is None or wsrc is None:
            return None
        wsrc = wsrc.reshape(-1)
        stride = max(int(i.get('offset', '0')) for i in ins) + 1
        vc = AI._floats(vw.findtext('vcount') or '').astype(np.int64)
        v = AI._floats(vw.findtext('v') or '').astype(np.int64)
        k = max(1, int(vc.max()) if len(vc) else 1)
        J = np.zeros((nverts, k), np.int64)
        W = np.zeros((nverts, k))
        o = 0
        for vi, c in enumerate(vc[:nverts]):
            for q in range(c):
                ji, wi = v[(o + q) * stride + joff], v[(o + q) * stride + woff]
                if 0 <= ji < len(joints) and joints[ji] is not None:
                    J[vi, q], W[vi, q] = ji, wsrc[wi]
            o += c
        J, W = top4(J, W)
        keep = sorted({j for j in range(len(joints)) if joints[j] is not None})
        if len(keep) != len(joints):           # joints the scene hasn't: dropped (their weight goes to the others)
            remap = {j: k_ for k_, j in enumerate(keep)}
            J = np.vectorize(lambda j: remap.get(int(j), 0))(J)
            joints = [joints[j] for j in keep]
        return joints, np.c_[J, W], bsm
    for gid, m, binds, nname, nid, sk in placed:
        g = geoms.get(gid)
        if g is None or g.find('mesh') is None:
            continue
        mesh = g.find('mesh')
        vert_inputs = {}
        for vv in mesh.findall('vertices'):
            vert_inputs[vv.get('id')] = {i.get('semantic'): (i.get('source') or '').lstrip('#')
                                         for i in vv.findall('input')}
        for prim in list(mesh.findall('triangles')) + list(mesh.findall('polylist')) + list(mesh.findall('polygons')):
            inputs = []
            for i in prim.findall('input'):
                inputs.append((i.get('semantic'), (i.get('source') or '').lstrip('#'), int(i.get('offset', '0')),
                               int(i.get('set', '0'))))
            if not inputs:
                continue
            stride = max(x[2] for x in inputs) + 1
            if prim.tag == 'polygons':
                plist = [AI._floats(p.text).astype(np.int64) for p in prim.findall('p')]
                counts = [len(p) // stride for p in plist]
                pidx = np.concatenate(plist) if plist else np.zeros(0, np.int64)
            else:
                pidx = AI._floats(prim.findtext('p')).astype(np.int64)
                if prim.tag == 'polylist':
                    counts = AI._floats(prim.findtext('vcount')).astype(np.int64).tolist()
                else:
                    counts = [3] * (len(pidx) // stride // 3)
            corners = pidx.reshape(-1, stride)
            pos = nrm = uv = col = None
            uv_set = None
            skin_x, joints, mm = None, None, m
            for sem, src, off, st in inputs:
                ix = corners[:, off]
                if sem == 'VERTEX':
                    vi = vert_inputs.get(src, {'POSITION': src})
                    if vi.get('POSITION') in sources:
                        pos = sources[vi['POSITION']][ix][:, :3]
                        if sk is not None:            # (1.13) skinned: at the bind shape, the joints' weights
                            got = skin_of(sk, len(sources[vi['POSITION']]))
                            if got is not None:
                                joints, sx, mm = got
                                skin_x = sx[ix]
                    if vi.get('NORMAL') in sources and nrm is None:
                        nrm = sources[vi['NORMAL']][ix][:, :3]
                    if vi.get('TEXCOORD') in sources and uv is None:
                        uv = sources[vi['TEXCOORD']][ix][:, :2]
                    if vi.get('COLOR') in sources and col is None:
                        c = sources[vi['COLOR']][ix]
                        col = np.c_[c[:, :3], c[:, 3] if c.shape[1] > 3 else np.ones(len(c))]
                elif sem == 'NORMAL' and src in sources:
                    nrm = sources[src][ix][:, :3]
                elif sem == 'TEXCOORD' and src in sources and (uv_set is None or st < uv_set):
                    uv, uv_set = sources[src][ix][:, :2], st
                elif sem == 'COLOR' and src in sources:
                    c = sources[src][ix]
                    col = np.c_[c[:, :3], c[:, 3] if c.shape[1] > 3 else np.ones(len(c))]
            if pos is None:
                continue
            tri = _fan(counts)
            sym = prim.get('material') or ''
            mid = binds.get(sym, sym)
            mname = mats[mid].name if mid in mats else sym
            pp, inv, nn, uu, cc, xx = _dedupe_x(pos, nrm, uv, col, skin_x)
            mesh = Mesh(nname, pp, inv[tri], nn, uu, cc, mname)
            mesh.node = nid
            _skin_mesh(mesh, joints, xx)
            sc.meshes.append(mesh.transformed(axes @ mm))
    sc.materials = {m.name: m for m in mats.values()}
    return sc


# ---------------------------------------------------------------- glTF
GL_TYPES = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
GL_COMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read_gltf(path):
    data = open(path, 'rb').read()
    bins = []
    if data[:4] == b'glTF':
        _magic, _ver, length = struct.unpack('<III', data[:12])
        o = 12
        doc = None
        while o < length:
            clen, ctype = struct.unpack('<II', data[o:o + 8])
            chunk = data[o + 8:o + 8 + clen]
            if ctype == 0x4E4F534A:
                doc = json.loads(chunk.decode('utf-8'))
            elif ctype == 0x004E4942:
                bins.append(chunk)
            o += 8 + clen
        if doc is None:
            raise MeshError('%s: no JSON chunk' % os.path.basename(path))
    else:
        doc = json.loads(data.decode('utf-8'))
    base = os.path.dirname(os.path.abspath(path))
    sc = Scene('glTF %s' % doc.get('asset', {}).get('version', ''))
    sc.unit = 1.0
    buffers = []
    for i, b in enumerate(doc.get('buffers', [])):
        uri = b.get('uri')
        if uri is None:
            buffers.append(bins[0] if bins else b'')
        elif uri.startswith('data:'):
            buffers.append(base64.b64decode(uri.split(',', 1)[1]))
        else:
            p = _find_texture(base, uri)
            if p is None:
                raise MeshError('%s: buffer %s not found' % (os.path.basename(path), uri))
            buffers.append(open(p, 'rb').read())

    def view(i):
        bv = doc['bufferViews'][i]
        b = buffers[bv['buffer']]
        o = bv.get('byteOffset', 0)
        return b[o:o + bv['byteLength']], bv.get('byteStride')

    def accessor(i):
        a = doc['accessors'][i]
        n, comp = a['count'], GL_COMP[a['type']]
        dt = np.dtype(GL_TYPES[a['componentType']])
        if 'bufferView' not in a:
            return np.zeros((n, comp))
        raw, stride = view(a['bufferView'])
        o = a.get('byteOffset', 0)
        isz = dt.itemsize * comp
        if stride and stride != isz:
            arr = np.frombuffer(raw, np.uint8, n * stride - (stride - isz), o)
            rows = np.lib.stride_tricks.as_strided(arr, (n, isz), (stride, 1))
            out = np.frombuffer(rows.copy().tobytes(), dt).reshape(n, comp)
        else:
            out = np.frombuffer(raw, dt, n * comp, o).reshape(n, comp)
        out = out.astype(np.float64)
        if a.get('normalized'):
            out /= {np.dtype('u1'): 255, np.dtype('<u2'): 65535, np.dtype('i1'): 127, np.dtype('<i2'): 32767}.get(dt, 1)
        return out
    textures = []
    for t in doc.get('textures', []):
        src = t.get('source')
        img = doc['images'][src] if src is not None and src < len(doc.get('images', [])) else {}
        if 'uri' in img:
            if img['uri'].startswith('data:'):
                textures.append(('embedded', base64.b64decode(img['uri'].split(',', 1)[1])))
            else:
                textures.append(_find_texture(base, img['uri']))
        elif 'bufferView' in img:
            textures.append(('embedded', view(img['bufferView'])[0]))
        else:
            textures.append(None)
    mats = []
    for k, m in enumerate(doc.get('materials', [])):
        pbr = m.get('pbrMetallicRoughness', {})
        col = tuple(pbr.get('baseColorFactor', [1, 1, 1, 1]))
        tex = pbr.get('baseColorTexture', {}).get('index')
        mode = m.get('alphaMode', 'OPAQUE')
        mats.append(Material(m.get('name') or 'material%d' % k, col, textures[tex] if tex is not None and
                             tex < len(textures) else None, {'MASK': 'cutout', 'BLEND': 'blend'}.get(mode)))
    for m in mats:
        sc.materials[m.name] = m

    def local(n):
        if 'matrix' in n:
            return np.array(n['matrix'], dtype=np.float64).reshape(4, 4).T
        t = n.get('translation', [0, 0, 0])
        r = n.get('rotation', [0, 0, 0, 1])
        s = n.get('scale', [1, 1, 1])
        from .formats import trs
        return trs(t, r, s)
    nodes = doc.get('nodes', [])
    scene_i = doc.get('scene', 0)
    roots = doc['scenes'][scene_i]['nodes'] if doc.get('scenes') else list(range(len(nodes)))

    skins = []                                  # (1.13) (joint node ids, their bind worlds) of each skin
    for sk in doc.get('skins', []):
        js = ['n%d' % j for j in sk.get('joints', [])]
        ibm = accessor(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1) if \
            'inverseBindMatrices' in sk else np.tile(np.eye(4), (len(js), 1, 1))
        for j, mtx in zip(js, ibm):
            try:
                sc.binds.setdefault(j, np.linalg.inv(mtx))
            except np.linalg.LinAlgError:
                pass
        skins.append(js)

    def walk(i, mp, depth):
        if depth > 256:
            return
        n = nodes[i]
        m = mp @ local(n)
        if 'mesh' in n:
            me = doc['meshes'][n['mesh']]
            sk = skins[n['skin']] if isinstance(n.get('skin'), int) and n['skin'] < len(skins) else None
            for k, prim in enumerate(me.get('primitives', [])):
                if prim.get('mode', 4) != 4:
                    continue
                at = prim['attributes']
                if 'POSITION' not in at:
                    continue
                pos = accessor(at['POSITION'])
                nrm = accessor(at['NORMAL']) if 'NORMAL' in at else None
                uv = accessor(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None
                if uv is not None:
                    uv = np.c_[uv[:, 0], 1.0 - uv[:, 1]]       # glTF's v points down: stored v up here
                col = accessor(at['COLOR_0']) if 'COLOR_0' in at else None
                if col is not None and col.shape[1] == 3:
                    col = np.c_[col, np.ones(len(col))]
                idx = accessor(prim['indices']).reshape(-1).astype(np.int64) if 'indices' in prim else \
                    np.arange(len(pos))
                mname = mats[prim['material']].name if 'material' in prim and prim['material'] < len(mats) else ''
                mesh = Mesh('%s_%d' % (me.get('name') or n.get('name') or 'mesh', k), pos, idx, nrm, uv, col, mname)
                mesh.node = 'n%d' % i
                if sk is not None and 'JOINTS_0' in at and 'WEIGHTS_0' in at:    # (1.13) skinned: no node transform
                    J, W = top4(accessor(at['JOINTS_0']).astype(np.int64), accessor(at['WEIGHTS_0']))
                    mesh.skin = (list(sk), J, W)
                    sc.meshes.append(mesh)
                    continue
                sc.meshes.append(mesh.transformed(m))
        for c in n.get('children', []):
            walk(c, m, depth + 1)
    for r in roots:
        walk(r, np.eye(4), 0)
    return sc
