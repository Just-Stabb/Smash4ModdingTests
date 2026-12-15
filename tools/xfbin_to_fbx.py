#!/usr/bin/env python3
"""CyberConnect2 .xfbin (JoJo's Bizarre Adventure: All-Star Battle R, PC) -> binary FBX 7.4 for the Moveset Mapper.

  python3 tools/xfbin_to_fbx.py SRC_DIR CODE OUT_DIR [--only ANM ...] [--no-anims] [--no-models] [--anim-file F ...]
                                [--prm CODEprm.bin.xfbin CODEprm_gha.bin.xfbin ...]

SRC_DIR holds the character's files (CODEbod1.xfbin, CODEcol0-3, CODEmot1 ...). Writes into OUT_DIR:
  CODE_model.fbx        the main model (CODEbod1's clump): skeleton, meshes (positions, normals, UVs, vertex colours,
                        skin weights), materials with their textures; CODE_model.json lists the same (bones, meshes,
                        materials, every texture and the NUD shader flags); a two-layer eye (base texture on UV set
                        0, an alpha iris on UV set 1) is baked into one texture on the first UV layer (bake_layers);
  CODE_model_f.fbx      CODEbod1_f (an extra copy of the model, own file); CODE_accN_<clump>.fbx: each clump
                        of CODEaccN.xfbin (Highway Star's alternate body, legs, disks ...), one file a skeleton;
  tex/NAME.png          every texture (col0's colours as the default; tex/colN/ the other colour sets); the baked
                        eyes as tex/LAYER_on_RRGGBB.png;
  anims/ANM.fbx         one FBX a nuccChunkAnm of CODEmot* / CODEghh* that moves a converted skeleton: the skeleton
                        and every animated bone's keys (Lcl Translation / Rotation (Euler XYZ, degrees) / Scaling,
                        linear, one key a frame at 30 fps); anims/ANM@CLUMP.fbx for another character's skeleton
                        the same animation moves (Highway Star in Yuya's), when that skeleton's file is in SRC_DIR;
  anims/ANM.json        sidecar: frames, every clump the animation moves (converted or not), effect locators with
                        their visible frames and nearest character bone, cameras / lights, and the Particle / Trail
                        chunks of the same name with the bones and effects they reference; with --prm, rate_sets:
                        each PRM entry that plays the animation, its playback rate changes (anm frames, Mapper
                        rates), hitboxes (bone, offset, half sizes, live frames), cancel frames and
                        whether it allows Stand Rush (tools/asbr_prm.py; docs/xfbin-conversion.md, "Rate sets and
                        hitboxes", "Stand Rush"); material_anims: the material curves that change (none on the
                        eyes: they turn by bone);
  CODE_anims.csv        every animation: name, file, frames, keys, the clumps, rate sets, converted or why not.

Conventions (docs/xfbin-conversion.md): the file is Y up (GlobalSettings UpAxis Y, FrontAxis +Z, CoordAxis +X, as
Blender's FBX exporter writes), units centimetres (UnitScaleFactor 1, ASBR's own units), 30 fps (TimeMode 6). ASBR's
rigs are Z up (3ds Max): A = -90 degrees about X turns them Y up. Bones carry Blender's exporter correction that
tools/fbx_anim.py undoes: a bone's FBX local = C G C^-1 (C = 90 degrees about Z: game (x, y, z) = FBX (y, -x, z)),
a root's = A G C^-1, where G is the xfbin local; so fbx_anim.game_locals() gives back G (a root: relative to its rest).
Meshes are top-level models turned by A (Lcl Rotation -90, 0, 0), vertices in the xfbin's rest space; clusters as
Blender writes them (Transform = bone bind world^-1 x mesh world, TransformLink = bone bind world) plus a BindPose.

xfbin conventions (xfbin_lib / cc2_xfbin_blender_anm, checked on 4fgm01): a coord's local = T(pos) Rx Ry Rz S
(Euler degrees, column vectors); an animation's local rotation is its quaternion (x, y, z, w) conjugated (the bone
rest rotations match it at rest, to 1e-5); translations / scales are the local values; 100 ticks a frame.
"""
import argparse
import csv
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import fbx_write as W  # noqa: E402
import asbr_prm  # noqa: E402
import xfbin as X  # noqa: E402

FPS = 30.0
TIME_MODE = 6                      # FBX eFrames30
A = np.eye(4)
A[:3, :3] = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]          # Z up -> Y up (-90 degrees about X)
C = np.eye(4)
C[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]          # Blender's bone axis correction (fbx_anim.py's C)
CI = np.linalg.inv(C)


# ---------------------------------------------------------------- maths
def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == 0:
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 1:
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def coord_rot(r):
    """an xfbin Euler (degrees) -> its rotation matrix: Rx Ry Rz"""
    return rot(0, r[0]) @ rot(1, r[1]) @ rot(2, r[2])


def trs(t, r3, s):
    m = np.eye(4)
    m[:3, :3] = r3 @ np.diag(s)
    m[:3, 3] = t
    return m


def quat_mats(q):
    """[n, 4] (x, y, z, w) -> [n, 3, 3] rotation matrices (normalised first)"""
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12)
    x, y, z, w = q.T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)


def euler_xyz(m):
    """[n, 3, 3] -> [n, 3] Euler XYZ degrees with M = Rz Ry Rx (FBX's eEulerXYZ)"""
    sy = np.clip(-m[:, 2, 0], -1, 1)
    y = np.arcsin(sy)
    cy = np.cos(y)
    ok = np.abs(cy) > 1e-6
    x = np.where(ok, np.arctan2(m[:, 2, 1], m[:, 2, 2]), np.arctan2(-m[:, 1, 2], m[:, 1, 1]))
    z = np.where(ok, np.arctan2(m[:, 1, 0], m[:, 0, 0]), 0.0)
    return np.degrees(np.stack([x, y, z], 1))


def fbx_euler_matrix(e):
    """FBX Euler XYZ degrees -> Rz Ry Rx"""
    return rot(2, e[2]) @ rot(1, e[1]) @ rot(0, e[0])


def unroll(eul):
    """make consecutive Euler triples continuous: each key takes, of its two equivalent solutions plus multiples
    of 360, the one nearest the previous key (no flips between keys)"""
    out = eul.copy()
    for i in range(1, len(out)):
        p = out[i - 1]
        best = None
        for c in (out[i], np.array([out[i][0] + 180, 180 - out[i][1], out[i][2] + 180])):
            c = c + 360 * np.round((p - c) / 360)
            d = np.abs(c - p).sum()
            if best is None or d < best[0]:
                best = (d, c)
        out[i] = best[1]
    return out


def decompose(ms):
    """[n, 4, 4] -> translations [n, 3], rotation matrices [n, 3, 3], scales [n, 3] (a negative determinant goes to
    the X scale)"""
    t = ms[:, :3, 3].copy()
    m3 = ms[:, :3, :3]
    s = np.linalg.norm(m3, axis=1)
    r = m3 / np.maximum(s[:, None, :], 1e-12)
    neg = np.linalg.det(r) < 0
    s[neg, 0] *= -1
    r[neg, :, 0] *= -1
    return t, r, s


# ---------------------------------------------------------------- skeleton
class Skeleton:
    def __init__(self, clump):
        self.name = clump['name']
        self.clump = clump
        self.names = [b['name'] for b in clump['bones']]
        self.parents = [b['parent'] for b in clump['bones']]
        self.rest = [trs(b['pos'], coord_rot(b['rot']), b['scale']) for b in clump['bones']]
        self.index = {n: i for i, n in enumerate(self.names)}
        self.world = self.worlds(self.rest)

    def worlds(self, locs):
        w = [None] * len(locs)

        def get(i, depth=0):
            if w[i] is None:
                p = self.parents[i]
                w[i] = locs[i] if p < 0 or p >= len(locs) or depth > 512 else get(p, depth + 1) @ locs[i]
            return w[i]
        for i in range(len(locs)):
            get(i)
        return w

    def fbx_local(self, i, g):
        """a bone's FBX Lcl matrix from its xfbin local (g: [.., 4, 4])"""
        return (A if self.parents[i] < 0 else C) @ g @ CI

    def fbx_world(self, i):
        return A @ self.world[i] @ CI


# ---------------------------------------------------------------- FBX scene pieces
class Ids:
    def __init__(self):
        self.n = 1000000

    def __call__(self):
        self.n += 1
        return self.n


def _header(objects, connections, stop_frame=0, takes=()):
    ts = W.L(round(stop_frame / FPS * W.TICKS))
    gs = W.node('GlobalSettings', [], [W.node('Version', [W.I(1000)]), W.props70(
        W.P('UpAxis', 'int', 'Integer', '', 1), W.P('UpAxisSign', 'int', 'Integer', '', 1),
        W.P('FrontAxis', 'int', 'Integer', '', 2), W.P('FrontAxisSign', 'int', 'Integer', '', 1),
        W.P('CoordAxis', 'int', 'Integer', '', 0), W.P('CoordAxisSign', 'int', 'Integer', '', 1),
        W.P('OriginalUpAxis', 'int', 'Integer', '', 2), W.P('OriginalUpAxisSign', 'int', 'Integer', '', 1),
        W.P('UnitScaleFactor', 'double', 'Number', '', 1.0),
        W.P('OriginalUnitScaleFactor', 'double', 'Number', '', 1.0),
        W.P('AmbientColor', 'ColorRGB', 'Color', '', 0.0, 0.0, 0.0),
        W.P('DefaultCamera', 'KString', '', '', 'Producer Perspective'),
        W.P('TimeMode', 'enum', '', '', TIME_MODE), W.P('TimeProtocol', 'enum', '', '', 2),
        W.P('SnapOnFrameMode', 'enum', '', '', 0),
        W.P('TimeSpanStart', 'KTime', 'Time', '', W.L(0)), W.P('TimeSpanStop', 'KTime', 'Time', '', ts),
        W.P('CustomFrameRate', 'double', 'Number', '', FPS))])
    hdr = W.node('FBXHeaderExtension', [], [
        W.node('FBXHeaderVersion', [W.I(1003)]), W.node('FBXVersion', [W.I(W.VERSION)]),
        W.node('EncryptionType', [W.I(0)]),
        W.node('CreationTimeStamp', [], [W.node(k, [W.I(v)]) for k, v in (
            ('Version', 1000), ('Year', 2000), ('Month', 1), ('Day', 1), ('Hour', 0), ('Minute', 0), ('Second', 0),
            ('Millisecond', 0))]),
        W.node('Creator', [W.S('xfbin_to_fbx.py (Smash4ModdingTests)')])])
    counts = {}
    for o in objects:
        counts[o[0]] = counts.get(o[0], 0) + 1
    defs = W.node('Definitions', [], [W.node('Version', [W.I(100)]), W.node('Count', [W.I(sum(counts.values()))])] +
                  [W.node('ObjectType', [W.S(k)], [W.node('Count', [W.I(v)])]) for k, v in sorted(counts.items())])
    return [hdr,
            W.node('FileId', [W.R(bytes(range(16)))]),
            W.node('CreationTime', [W.S('2000-01-01 00:00:00:000')]),
            W.node('Creator', [W.S('xfbin_to_fbx.py (Smash4ModdingTests)')]),
            gs,
            W.node('Documents', [], [W.node('Count', [W.I(1)]), W.node('Document', [W.L(999), W.S(''), W.S('Scene')], [
                W.props70(W.P('SourceObject', 'object', '', ''), W.P('ActiveAnimStackName', 'KString', '', '', '')),
                W.node('RootNode', [W.L(0)])])]),
            W.node('References'),
            defs,
            W.node('Objects', [], objects),
            W.node('Connections', [], connections),
            W.node('Takes', [], [W.node('Current', [W.S(takes[0] if takes else '')])] + [
                W.node('Take', [W.S(t)], [W.node('FileName', [W.S(t + '.tak')]),
                                          W.node('LocalTime', [W.L(0), ts]), W.node('ReferenceTime', [W.L(0), ts])])
                for t in takes])]


def _model(mid, name, kind, t, r, s, extra=()):
    return W.node('Model', [W.L(mid), W.name_class(name, 'Model'), W.S(kind)], [
        W.node('Version', [W.I(232)]),
        W.props70(W.P('RotationActive', 'bool', '', '', 1), W.P('InheritType', 'enum', '', '', 1),
                  W.P('ScalingMax', 'Vector3D', 'Vector', '', 0.0, 0.0, 0.0),
                  W.P('DefaultAttributeIndex', 'int', 'Integer', '', 0),
                  W.P('Lcl Translation', 'Lcl Translation', '', 'A', *map(float, t)),
                  W.P('Lcl Rotation', 'Lcl Rotation', '', 'A', *map(float, r)),
                  W.P('Lcl Scaling', 'Lcl Scaling', '', 'A', *map(float, s)), *extra),
        W.node('MultiLayer', [W.I(0)]), W.node('MultiTake', [W.I(0)]), W.node('Shading', [W.C(True)]),
        W.node('Culling', [W.S('CullingOff')])])


def skeleton_nodes(sk, ids):
    """(objects, connections, {bone index: model id}) of a skeleton at rest"""
    objs, conns, bid = [], [], {}
    for i, name in enumerate(sk.names):
        mid, aid = ids(), ids()
        bid[i] = mid
        t, r, s = decompose(sk.fbx_local(i, sk.rest[i])[None])
        objs.append(W.node('NodeAttribute', [W.L(aid), W.name_class(name, 'NodeAttribute'), W.S('LimbNode')], [
            W.props70(W.P('Size', 'double', 'Number', '', 3.0)), W.node('TypeFlags', [W.S('Skeleton')])]))
        objs.append(_model(mid, name, 'LimbNode', t[0], euler_xyz(r)[0], s[0]))
        conns.append(W.node('C', [W.S('OO'), W.L(aid), W.L(mid)]))
    for i in range(len(sk.names)):
        p = sk.parents[i]
        conns.append(W.node('C', [W.S('OO'), W.L(bid[i]), W.L(bid[p] if p >= 0 else 0)]))
    return objs, conns, bid


# ---------------------------------------------------------------- model
def model_meshes(sk, models):
    """[{name, material, pos, nrm, uvs, color, faces, weights: (ids [n, k], w [n, k])}] in the skeleton's rest space"""
    out = []
    for mc in models:
        if mc.type != 'nuccChunkModel':
            continue
        m = mc.parsed()
        if not m['nud']:
            continue
        mb = m['mesh_bone'] if m['mesh_bone'] < len(sk.names) else 0
        wm = sk.world[mb]
        k = 0
        for g in m['nud']['groups']:
            for me in g['meshes']:
                mat = m['materials'][k] if k < len(m['materials']) else (m['materials'][-1] if m['materials'] else None)
                k += 1
                pos = (wm[:3, :3] @ me['pos'].T).T + wm[:3, 3]
                nrm = me['nrm']
                if nrm is not None:
                    nrm = (np.linalg.inv(wm[:3, :3]).T @ nrm.T).T
                    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
                if me['bone_ids'] is not None:
                    ids_, w = me['bone_ids'], me['weights'].astype(np.float64)
                    w = np.where(ids_ < len(sk.names), w, 0)
                    w = w / np.maximum(w.sum(1, keepdims=True), 1e-9)
                else:
                    ids_, w = np.full((len(pos), 1), mb), np.ones((len(pos), 1))
                rigid = me['bone_ids'] is None
                nud_mat = me['materials'][0] if me['materials'] else {}
                out.append(dict(name='%s (%d) [%s]' % (g['name'], k, mat.name if mat else ''), model=mc.name,
                                group=g['name'], material=mat.name if mat else None, mat_chunk=mat, pos=pos, nrm=nrm,
                                uvs=[np.asarray(u, np.float64) for u in me['uv']], color=me['color'],
                                faces=me['faces'], bone_ids=ids_, weights=w, mesh_bone=sk.names[mb], rigid=rigid,
                                shader='%04X' % (nud_mat.get('flags', 0) & 0xFFFF) if nud_mat else None,
                                nud_flags=nud_mat.get('flags'), cull=nud_mat.get('cull'),
                                nud_props={p['name']: p['values'] for p in nud_mat.get('props', []) if p['name']},
                                wrap=[(t['wrap_s'], t['wrap_t']) for t in nud_mat.get('textures', [])]))
    return out


TEX_SLOTS = (('_n', 'NormalMap'), ('_s', 'SpecularColor'))


def material_slots(names):
    """{FBX property: texture name}: the group's first texture as the diffuse colour (the one the game's shaders
    sample with the UVs; t_..._d_#0 on the body), a '_n' one as the normal map, an '_s' one as the specular colour"""
    out = {}
    if names:
        out['DiffuseColor'] = names[0]
    for n in names[1:]:
        base = re.sub(r'_#\d+$', '', n)
        for suf, slot in TEX_SLOTS:
            if base.endswith(suf) and slot not in out:
                out[slot] = n
    return out


LAYER_MAPS = ('_n', '_s', '_m')
BAKE_OFFSET = 0.5                  # the baked layer's UVs: + 0.5 (its texture rolled by half, art centred)


def _tex_stem(name):
    return re.sub(r'_#\d+$', '', name)


def texture_layer(names):
    """the group's second texture when it is a colour layer, not a map (_n / _s / _m, the shared haching*): ASBR's
    two-UV-set shaders draw it with the mesh's second UV set (Yuya's eyes: t_4fgm01_iris over the eye white of
    t_4fgm01_body01_d_#0; Highway Star's skin: t_4hws01_body02_d_#0, mixed in by NU_blendParam)"""
    if len(names) < 2:
        return None
    st = _tex_stem(names[1])
    return None if st.endswith(LAYER_MAPS) or st.startswith('haching') else names[1]


def _sample(img, uv):
    """nearest texels (repeat wrap) of img [h, w, 4] at uv [n, 2] (v down the rows, as the game's)"""
    h, w = img.shape[:2]
    x = np.floor(uv[:, 0] * w).astype(np.int64) % w
    y = np.floor(uv[:, 1] * h).astype(np.int64) % h
    return img[y, x]


def bake_layers(meshes, out_dir, tex_rel, col_rel=None, log=print):
    """FBX materials carry one diffuse texture and one UV set; ASBR's eyes draw two: the base texture on UV set 0
    (the eye white, a flat patch of the body texture) and an alpha layer on UV set 1 (the iris and pupil, repeating,
    centred on UV (0, 0)). For each mesh with such a layer (texture_layer() with transparent texels, and two UV
    sets): the layer composited over the base colour under UV set 0 (the median of its texels at the vertices) into
    tex/LAYER_on_RRGGBB.png, rolled by half (the art centred; repeat or clamp sampling both show it), made the
    mesh's diffuse texture, with UV set 1 + 0.5 as its first UV layer ('UV_baked'; then the original UV_0, UV_1).
    tex/colN/ get the same file over their colour set's base. An opaque layer (Highway Star's body02, a blend at
    NU_blendParam, 0 on every material) is left out. Changes the meshes in place; {material: what was done}."""
    from PIL import Image
    out, cache = {}, {}
    col_rel = col_rel or {}

    def img(rel):
        if rel not in cache:
            cache[rel] = np.asarray(Image.open(os.path.join(out_dir, rel)).convert('RGBA'))
        return cache[rel]
    for me in meshes:
        mc = me['mat_chunk']
        mp = mc.parsed() if mc is not None else None
        names = [t.name for t in mp['textures'][0]] if mp and mp['textures'] else []
        layer = texture_layer(names)
        if layer is None or len(me['uvs']) < 2:
            continue
        mat = me['material']
        if layer not in tex_rel or names[0] not in tex_rel:
            out.setdefault(mat, dict(layer=layer, uv_set=1, kind='not baked', baked=None,
                                     note='a texture is missing: %s' % ', '.join(
                                         n for n in names[:2] if n not in tex_rel)))
            continue
        ov = img(tex_rel[layer])
        if ov[..., 3].min() == 255:
            w = (me['nud_props'].get('NU_blendParam') or [None])[0]
            out.setdefault(mat, dict(layer=layer, uv_set=1, kind='blend', weight=w, baked=None,
                                     note='an opaque second colour texture the shader mixes in by NU_blendParam; '
                                     'at 0 the first texture alone shows, so the FBX keeps it' if not w else
                                     'an opaque second colour texture mixed in by NU_blendParam %g: not baked, the '
                                     'FBX shows the first texture alone' % w))
            continue

        def base_colour(base):
            c = _sample(base, me['uvs'][0])[:, :3].astype(np.float64)
            return np.round(np.median(c, 0)).astype(int), int((c.max(0) - c.min(0)).max())

        def composite(colour):
            a = ov[..., 3:4].astype(np.float64) / 255
            rgb = np.round(ov[..., :3] * a + colour * (1 - a)).astype(np.uint8)
            px = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])
            return np.roll(px, (px.shape[0] // 2, px.shape[1] // 2), (0, 1))
        colour, spread = base_colour(img(tex_rel[names[0]]))
        name = '%s_on_%02x%02x%02x' % ((_tex_stem(layer),) + tuple(int(v) for v in colour))
        if name not in tex_rel:
            rel = 'tex/' + re.sub(r'[^\w.#-]', '_', name) + '.png'
            Image.fromarray(composite(colour), 'RGBA').save(os.path.join(out_dir, rel))
            tex_rel[name] = rel
            for sub, rels in sorted(col_rel.items()):
                var = [n for n in rels if _tex_stem(n) == _tex_stem(names[0])]
                if var:
                    cc, _ = base_colour(img(rels[var[0]]))
                    Image.fromarray(composite(cc), 'RGBA').save(os.path.join(out_dir, 'tex', sub,
                                                                             os.path.basename(rel)))
            log('  %s: %s baked over %s (#%02x%02x%02x) -> %s' % (mat, layer, names[0], *colour, tex_rel[name]))
        me['uvs'] = [me['uvs'][1] + BAKE_OFFSET, me['uvs'][0], me['uvs'][1]]
        me['uv_names'] = ['UV_baked', 'UV_0', 'UV_1']
        me['slots'] = {'DiffuseColor': name}
        out.setdefault(mat, dict(
            layer=layer, uv_set=1, kind='overlay', base_texture=names[0], base_colour=[int(v) for v in colour],
            base_spread=spread, baked=name, path=tex_rel[name], uv_offset=[BAKE_OFFSET, BAKE_OFFSET],
            uv_layers=me['uv_names'],
            note='the layer alpha-composited over the base colour its UV set 0 shows (base_spread: the largest '
                 'channel range of those texels; 0 = flat), rolled by half; the FBX\'s first UV layer is UV set 1 '
                 '+ uv_offset' + ('' if spread <= 16 else '; THE BASE IS NOT FLAT: its median colour is used')))
    return out


def alpha_cutouts(meshes, out_dir, tex_rel):
    """{material: {triangles, of, meshes}}: the triangles whose diffuse texel at their centre (first UV layer) has
    alpha under 128. ASBR draws those cut out: Yuya's eyelashes are cards of solid black texels whose alpha holds the
    lashes (75% of the card texels alpha 0), and drawn opaque they are thick black patches round the eyes. The Mapper
    alpha-tests any texture with alpha (texels under 128 dropped), so does fbx_preview; the FBX carries no flag
    (Blender: set the material's blend mode to Alpha Clip)."""
    from PIL import Image
    out, cache = {}, {}
    for me in meshes:
        names = [t.name for t in me['mat_chunk'].parsed()['textures'][0]] if me['mat_chunk'] is not None and \
            me['mat_chunk'].parsed()['textures'] else []
        tn = (me.get('slots') or material_slots(names)).get('DiffuseColor')
        if tn not in tex_rel or not me['uvs'] or not len(me['faces']):
            continue
        if tn not in cache:
            cache[tn] = np.asarray(Image.open(os.path.join(out_dir, tex_rel[tn])).convert('RGBA'))
        img = cache[tn]
        cut = int((_sample(img, me['uvs'][0][me['faces']].mean(1))[:, 3] < 128).sum())
        o = out.setdefault(me['material'], dict(triangles=0, of=0, meshes=[]))
        o['of'] += len(me['faces'])
        if cut:
            o['triangles'] += cut
            o['meshes'].append(me['name'])
    return {k: v for k, v in out.items() if v['triangles']}


def write_model(path, sk, meshes, tex_rel, info_extra=None):
    """the model FBX: skeleton, meshes skinned to it, materials and textures (tex_rel: {texture name: relative path
    of its PNG})"""
    ids = Ids()
    objs, conns, bid = skeleton_nodes(sk, ids)
    mats, texs = {}, {}
    pose_nodes = [W.node('PoseNode', [], [W.node('Node', [W.L(bid[i])]), W.node('Matrix', [W.matrix(sk.fbx_world(i))])])
                  for i in range(len(sk.names))]
    for me in meshes:
        mid, gid, skid = ids(), ids(), ids()
        tri = me['faces']
        pvi = tri.copy().astype(np.int64)
        pvi[:, 2] = -pvi[:, 2] - 1
        layer_elems, kids = [], [
            W.node('Vertices', [W.ad(me['pos'])]),
            W.node('PolygonVertexIndex', [W.ai(pvi)]),
            W.node('GeometryVersion', [W.I(124)])]
        if me['nrm'] is not None:
            kids.append(W.node('LayerElementNormal', [W.I(0)], [
                W.node('Version', [W.I(101)]), W.node('Name', [W.S('')]),
                W.node('MappingInformationType', [W.S('ByPolygonVertex')]),
                W.node('ReferenceInformationType', [W.S('Direct')]),
                W.node('Normals', [W.ad(me['nrm'][tri.ravel()])])]))
            layer_elems.append(('LayerElementNormal', 0))
        if me['color'] is not None:
            kids.append(W.node('LayerElementColor', [W.I(0)], [
                W.node('Version', [W.I(101)]), W.node('Name', [W.S('Color')]),
                W.node('MappingInformationType', [W.S('ByPolygonVertex')]),
                W.node('ReferenceInformationType', [W.S('IndexToDirect')]),
                W.node('Colors', [W.ad(np.clip(me['color'], 0, None))]), W.node('ColorIndex', [W.ai(tri.ravel())])]))
            layer_elems.append(('LayerElementColor', 0))
        uv_names = me.get('uv_names') or ['UV_%d' % k for k in range(len(me['uvs']))]
        for k, uv in enumerate(me['uvs']):
            fuv = np.c_[uv[:, 0], 1.0 - uv[:, 1]]
            kids.append(W.node('LayerElementUV', [W.I(k)], [
                W.node('Version', [W.I(101)]), W.node('Name', [W.S(uv_names[k])]),
                W.node('MappingInformationType', [W.S('ByPolygonVertex')]),
                W.node('ReferenceInformationType', [W.S('IndexToDirect')]),
                W.node('UV', [W.ad(fuv)]), W.node('UVIndex', [W.ai(tri.ravel())])]))
            layer_elems.append(('LayerElementUV', k))
        kids.append(W.node('LayerElementMaterial', [W.I(0)], [
            W.node('Version', [W.I(101)]), W.node('Name', [W.S('')]),
            W.node('MappingInformationType', [W.S('AllSame')]),
            W.node('ReferenceInformationType', [W.S('IndexToDirect')]), W.node('Materials', [W.ai([0])])]))
        layer_elems.append(('LayerElementMaterial', 0))
        for k in sorted(set(t for _e, t in layer_elems)):
            kids.append(W.node('Layer', [W.I(k)], [W.node('Version', [W.I(100)])] + [
                W.node('LayerElement', [], [W.node('Type', [W.S(e)]), W.node('TypedIndex', [W.I(t)])])
                for e, t in layer_elems if t == k]))
        objs.append(W.node('Geometry', [W.L(gid), W.name_class(me['name'], 'Geometry'), W.S('Mesh')], kids))
        objs.append(_model(mid, me['name'], 'Mesh', (0, 0, 0), (-90.0, 0, 0), (1, 1, 1)))
        conns += [W.node('C', [W.S('OO'), W.L(mid), W.L(0)]), W.node('C', [W.S('OO'), W.L(gid), W.L(mid)])]
        pose_nodes.append(W.node('PoseNode', [], [W.node('Node', [W.L(mid)]), W.node('Matrix', [W.matrix(A)])]))
        # skin
        objs.append(W.node('Deformer', [W.L(skid), W.name_class(me['name'], 'Deformer'), W.S('Skin')], [
            W.node('Version', [W.I(101)]), W.node('Link_DeformAcuracy', [W.D(50.0)])]))
        conns.append(W.node('C', [W.S('OO'), W.L(skid), W.L(gid)]))
        bi, bw = me['bone_ids'], me['weights']
        for b in sorted(set(bi[bw > 0].tolist())):
            sel = (bi == b) & (bw > 0)
            vi = np.nonzero(sel.any(1))[0]
            wv = (bw * sel).sum(1)[vi]
            cid = ids()
            link = sk.fbx_world(b)
            objs.append(W.node('Deformer', [W.L(cid), W.name_class(sk.names[b], 'SubDeformer'), W.S('Cluster')], [
                W.node('Version', [W.I(100)]), W.node('UserData', [W.S(''), W.S('')]),
                W.node('Indexes', [W.ai(vi)]), W.node('Weights', [W.ad(wv)]),
                W.node('Transform', [W.matrix(np.linalg.inv(link) @ A)]), W.node('TransformLink', [W.matrix(link)])]))
            conns += [W.node('C', [W.S('OO'), W.L(cid), W.L(skid)]), W.node('C', [W.S('OO'), W.L(bid[b]), W.L(cid)])]
        # material
        mname = me['material'] or 'default'
        if mname not in mats:
            mats[mname] = ids()
            objs.append(W.node('Material', [W.L(mats[mname]), W.name_class(mname, 'Material'), W.S('')], [
                W.node('Version', [W.I(102)]), W.node('ShadingModel', [W.S('phong')]), W.node('MultiLayer', [W.I(0)]),
                W.props70(W.P('DiffuseColor', 'Color', '', 'A', 0.8, 0.8, 0.8),
                          W.P('DiffuseFactor', 'Number', '', 'A', 1.0),
                          W.P('SpecularColor', 'Color', '', 'A', 0.2, 0.2, 0.2),
                          W.P('ShininessExponent', 'Number', '', 'A', 20.0))]))
            names = [t.name for t in (me['mat_chunk'].parsed()['textures'][0] if me['mat_chunk'] and
                                      me['mat_chunk'].parsed()['textures'] else [])]
            for slot, tn in (me.get('slots') or material_slots(names)).items():
                if tn not in tex_rel:
                    continue
                if tn not in texs:
                    tid, vid = ids(), ids()
                    texs[tn] = tid
                    rel = tex_rel[tn]
                    objs.append(W.node('Video', [W.L(vid), W.name_class(tn, 'Video'), W.S('Clip')], [
                        W.node('Type', [W.S('Clip')]),
                        W.props70(W.P('Path', 'KString', 'XRefUrl', '', rel),
                                  W.P('RelPath', 'KString', 'XRefUrl', '', rel)),
                        W.node('UseMipMap', [W.I(0)]), W.node('Filename', [W.S(rel)]),
                        W.node('RelativeFilename', [W.S(rel)])]))
                    objs.append(W.node('Texture', [W.L(tid), W.name_class(tn, 'Texture'), W.S('')], [
                        W.node('Type', [W.S('TextureVideoClip')]), W.node('Version', [W.I(202)]),
                        W.node('TextureName', [W.name_class(tn, 'Texture')]),
                        W.props70(W.P('UseMaterial', 'bool', '', '', 1)),
                        W.node('Media', [W.name_class(tn, 'Video')]), W.node('FileName', [W.S(rel)]),
                        W.node('RelativeFilename', [W.S(rel)]),
                        W.node('ModelUVTranslation', [W.D(0), W.D(0)]), W.node('ModelUVScaling', [W.D(1), W.D(1)]),
                        W.node('Texture_Alpha_Source', [W.S('None')]), W.node('Cropping', [W.I(0)] * 4)]))
                    conns.append(W.node('C', [W.S('OO'), W.L(vid), W.L(tid)]))
                conns.append(W.node('C', [W.S('OP'), W.L(texs[tn]), W.L(mats[mname]), W.S(slot)]))
        conns.append(W.node('C', [W.S('OO'), W.L(mats[mname]), W.L(mid)]))
    objs.append(W.node('Pose', [W.L(ids()), W.name_class('BindPose', 'Pose'), W.S('BindPose')], [
        W.node('Type', [W.S('BindPose')]), W.node('Version', [W.I(100)]),
        W.node('NbPoseNodes', [W.I(len(pose_nodes))])] +
        pose_nodes))
    with open(path, 'wb') as f:
        f.write(W.encode(_header(objs, conns)))


# ---------------------------------------------------------------- animation sampling
def _interp(fr, vals, at, step=False):
    """sample keys (fr [n], vals [n, k]) at frames `at`: linear (step: hold), clamped at the ends"""
    if len(fr) == 1:
        return np.repeat(vals[:1], len(at), 0)
    i = np.clip(np.searchsorted(fr, at, side='right') - 1, 0, len(fr) - 2)
    f0, f1 = fr[i], fr[i + 1]
    u = np.clip((at - f0) / np.maximum(f1 - f0, 1e-9), 0, 1)[:, None]
    if step:
        u = (u >= 1).astype(np.float64)
    return vals[i] * (1 - u) + vals[i + 1] * u


def _slerp(fr, q, at, step=False):
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12)
    for k in range(1, len(q)):           # take the shorter way between keys
        if np.dot(q[k], q[k - 1]) < 0:
            q[k] = -q[k]
    if len(fr) == 1:
        return np.repeat(q[:1], len(at), 0)
    i = np.clip(np.searchsorted(fr, at, side='right') - 1, 0, len(fr) - 2)
    u = np.clip((at - fr[i]) / np.maximum(fr[i + 1] - fr[i], 1e-9), 0, 1)
    if step:
        u = (u >= 1).astype(np.float64)
    a, b = q[i], q[i + 1]
    d = np.clip((a * b).sum(1), -1, 1)
    th = np.arccos(d)
    sn = np.sin(th)
    small = sn < 1e-6
    wa = np.where(small, 1 - u, np.sin((1 - u) * th) / np.where(small, 1, sn))
    wb = np.where(small, u, np.sin(u * th) / np.where(small, 1, sn))
    r = a * wa[:, None] + b * wb[:, None]
    return r / np.linalg.norm(r, axis=1, keepdims=True)


def entry_channels(e):
    """{'location' / 'rotation' / 'scale' / 'toggled': curve} of a bone entry, by curve index 0-3 (xfbin_lib takes
    them in curve index order; every ASBR bone entry has exactly the indices 0, 1, 2, 3)"""
    names = ('location', 'rotation', 'scale', 'toggled')
    return {names[c['index']]: c for c in e['curves'] if c['index'] < len(names)}


def sample_entry(e, frame_size, at, rest):
    """[len(at), 4, 4] xfbin locals of a bone entry (channels it lacks keep the rest's)"""
    ch = entry_channels(e)
    t0, r0, s0 = decompose(rest[None])
    n = len(at)
    t = np.repeat(t0, n, 0)
    r = np.repeat(r0, n, 0)
    s = np.repeat(s0, n, 0)
    c = ch.get('location')
    if c is not None and c['count']:
        fr, v = X.curve_keys(c, frame_size)
        t = _interp(fr, v[:, :3], at, c['format'] in X.STEP_FORMATS)
    c = ch.get('rotation')
    if c is not None and c['count']:
        fr, v = X.curve_keys(c, frame_size)
        if v.shape[1] == 4:
            q = _slerp(fr, v.copy(), at, c['format'] in X.STEP_FORMATS)
            r = np.transpose(quat_mats(q), (0, 2, 1))           # the conjugate's matrix
        else:
            e3 = _interp(fr, v[:, :3], at, c['format'] in X.STEP_FORMATS)
            r = np.array([coord_rot(x) for x in e3])
    c = ch.get('scale')
    if c is not None and c['count']:
        fr, v = X.curve_keys(c, frame_size)
        s = _interp(fr, v[:, :3], at, c['format'] in X.STEP_FORMATS)
    m = np.zeros((n, 4, 4))
    m[:, :3, :3] = r * s[:, None, :]
    m[:, :3, 3] = t
    m[:, 3, 3] = 1
    return m


def anim_frames(a):
    """the animation's length in frames (header ticks / 100) and the integer frames sampled (0 .. length)"""
    n = a['frame_count'] / X.TICKS
    return n, np.arange(int(math.floor(n + 1e-6)) + 1, dtype=np.float64)


def clump_bone_map(cl, sk):
    """the animation clump's bone list index -> skeleton bone index: by name, or (another instance of the clump,
    its bones renamed: 4hws01leg1_l_trall001, _bone009 ...) by position when no name matches"""
    coords = [i for i, t in enumerate(cl['bone_types']) if t == 'nuccChunkCoord']
    byname = {i: sk.index[cl['bones'][i]] for i in coords if cl['bones'][i] in sk.index}
    if byname or len(coords) != len(sk.names):
        return byname
    return {i: k for k, i in enumerate(coords)}


def clump_locals(a, ci, sk, at):
    """{bone index: [len(at), 4, 4] xfbin locals} of the skeleton's bones the animation's clump ci moves"""
    bm = clump_bone_map(a['clumps'][ci], sk)
    out = {}
    for e in a['entries']:
        if e['clump'] != ci or e['kind'] != 'bone' or e['index'] not in bm:
            continue
        i = bm[e['index']]
        out[i] = sample_entry(e, a['frame_size'], at, sk.rest[i])
    return out


def write_anim(path, sk, locs, nframes, name):
    """the animation FBX: the skeleton, an AnimationStack named after the animation, curves for each moved bone"""
    ids = Ids()
    objs, conns, bid = skeleton_nodes(sk, ids)
    sid, lid = ids(), ids()
    stop = W.L(round(nframes / FPS * W.TICKS))
    objs.append(W.node('AnimationStack', [W.L(sid), W.name_class(name, 'AnimStack'), W.S('')], [W.props70(
        W.P('LocalStart', 'KTime', 'Time', '', W.L(0)), W.P('LocalStop', 'KTime', 'Time', '', stop),
        W.P('ReferenceStart', 'KTime', 'Time', '', W.L(0)), W.P('ReferenceStop', 'KTime', 'Time', '', stop))]))
    objs.append(W.node('AnimationLayer', [W.L(lid), W.name_class('BaseLayer', 'AnimLayer'), W.S('')]))
    conns.append(W.node('C', [W.S('OO'), W.L(lid), W.L(sid)]))
    for i in sorted(locs):
        if np.abs(locs[i] - sk.rest[i]).max() < 1e-5:
            continue                      # at rest the whole animation: no curves (the rest Lcl values hold)
        ms = sk.fbx_local(i, locs[i])
        t, r, s = decompose(ms)
        e = unroll(euler_xyz(r))
        n = len(ms)
        times = np.round(np.arange(n) / FPS * W.TICKS).astype(np.int64)
        for prop, vals, short in (('Lcl Translation', t, 'T'), ('Lcl Rotation', e, 'R'), ('Lcl Scaling', s, 'S')):
            cn = ids()
            objs.append(W.node('AnimationCurveNode', [W.L(cn), W.name_class(short, 'AnimCurveNode'), W.S('')], [
                W.props70(*[W.P('d|' + ax, 'Number', '', 'A', float(vals[0, k])) for k, ax in enumerate('XYZ')])]))
            conns += [W.node('C', [W.S('OO'), W.L(cn), W.L(lid)]),
                      W.node('C', [W.S('OP'), W.L(cn), W.L(bid[i]), W.S(prop)])]
            for k, ax in enumerate('XYZ'):
                cv = ids()
                objs.append(W.node('AnimationCurve', [W.L(cv), W.name_class('', 'AnimCurve'), W.S('')], [
                    W.node('Default', [W.D(vals[0, k])]), W.node('KeyVer', [W.I(4008)]),
                    W.node('KeyTime', [W.al(times)]), W.node('KeyValueFloat', [W.af(vals[:, k])]),
                    W.node('KeyAttrFlags', [W.ai([0x104])]), W.node('KeyAttrDataFloat', [W.af([0, 0, 0, 0])]),
                    W.node('KeyAttrRefCount', [W.ai([n])])]))
                conns.append(W.node('C', [W.S('OP'), W.L(cv), W.L(cn), W.S('d|' + ax)]))
    with open(path, 'wb') as f:
        f.write(W.encode(_header(objs, conns, nframes, [name])))


# ---------------------------------------------------------------- sidecar
def anim_worlds(a, skels, at):
    """{(clump, bone): [len(at), 4, 4] world} for every bone of every clump the animation names: a character
    clump's bones at their sampled locals (rest when not keyed), others' at their keys (identity when not keyed),
    chained by the animation's coord parents (which may cross clumps)"""
    fs = a['frame_size']
    n = len(at)
    loc, par = {}, {}
    for ci, cl in enumerate(a['clumps']):
        sk = skels.get(cl['name'])
        for bi, (bn, bt) in enumerate(zip(cl['bones'], cl['bone_types'])):
            if bt != 'nuccChunkCoord':
                continue
            rest = sk.rest[sk.index[bn]] if sk is not None and bn in sk.index else np.eye(4)
            loc[(ci, bi)] = np.repeat(rest[None], n, 0)
    for e in a['entries']:
        if e['kind'] == 'bone' and (e['clump'], e['index']) in loc:
            k = (e['clump'], e['index'])
            loc[k] = sample_entry(e, fs, at, loc[k][0])
    for p, c in a['parents']:
        if p[0] >= 0 and c[0] >= 0 and tuple(c) in loc and tuple(p) in loc:
            par[tuple(c)] = tuple(p)
    out = {}

    def get(k, depth=0):
        if k not in out:
            p = par.get(k)
            out[k] = loc[k] if p is None or depth > 512 else get(p, depth + 1) @ loc[k]
        return out[k]
    for k in loc:
        get(k)
    return out, par


def _ranges(flags):
    out, start = [], None
    for f, on in enumerate(list(flags) + [False]):
        if on and start is None:
            start = f
        if not on and start is not None:
            out.append([start, f - 1])
            start = None
    return out


def material_anims(a):
    """[{material, clump, curves: {index: [[frame, value], ..]}}]: the material entries' curves (18 FLOAT1 each on
    ASBR, meaning unknown: UV offsets / scales, colour, alpha 205, glare among them) whose value changes during the
    animation. None on Yuya's or Highway Star's eyes: their iris moves with the eye bones, not by UV."""
    out = []
    for e in a['entries']:
        if e['kind'] != 'material':
            continue
        cv = {}
        for c in e['curves']:
            if c['count'] > 1:
                fr, v = X.curve_keys(c, a['frame_size'])
                if np.ptp(v[:, 0]) > 0:
                    cv[str(c['index'])] = [[round(float(f), 3), round(float(x), 6)] for f, x in zip(fr, v[:, 0])]
        if cv:
            out.append(dict(material=e['name'], clump=a['clumps'][e['clump']]['name'] if e['clump'] >= 0 else None,
                            curves=cv))
    return out


def anim_sidecar(a, chunk, skels, conv, at, main_ci):
    """effect clumps (locators, effect models) with their visible frames, parent and nearest character bone;
    cameras / lights; the Particle / Trail / Billboard chunks of the same name (see the module docs)"""
    fs = a['frame_size']
    worlds, par = anim_worlds(a, skels, at)
    main_bones = []
    if main_ci is not None:
        cl = a['clumps'][main_ci]
        main_bones = [(cl['bones'][bi], worlds[(main_ci, bi)][:, :3, 3]) for bi in range(len(cl['bones']))
                      if (main_ci, bi) in worlds and cl['bones'][bi] in skels[cl['name']].index]
    out = dict(name=a['name'], source=os.path.basename(chunk.xf.path), path=a['path'],
               frames=a['frame_count'] / X.TICKS,
               frame_size_ticks=fs, keys=len(at), fps=FPS, loop=a['loop'], clumps=[], effects=[], others=[], chunks=[],
               material_anims=material_anims(a))
    for ci, cl in enumerate(a['clumps']):
        ents = {e['index']: e for e in a['entries'] if e['clump'] == ci and e['kind'] == 'bone'}
        root = min(ents, key=lambda b: (par.get((ci, b), (None,))[0] == ci, b)) if ents else None
        vis = np.ones(len(at), bool)
        if root is not None:
            ch = entry_channels(ents[root])
            if ch.get('toggled') is not None and ch['toggled']['count']:
                fr, v = X.curve_keys(ch['toggled'], fs)
                vis = _interp(fr, v[:, :1], at, True)[:, 0] > 0.5
        out['clumps'].append(dict(index=ci, name=cl['name'], instance=cl['ref_name'], path=cl['path'],
                                  bones=sum(t == 'nuccChunkCoord' for t in cl['bone_types']),
                                  models=[dict(name=m, type=t) for m, t in zip(cl['models'], cl['model_types'])],
                                  fbx=conv.get(ci), visible_frames=_ranges(vis)))
        if cl['name'] in skels or root is None:
            continue
        eff = dict(clump=cl['name'], instance=cl['ref_name'], path=cl['path'], root_bone=cl['bones'][root],
                   bones=[cl['bones'][b] for b in sorted(ents)],
                   models=[dict(name=m, type=t) for m, t in zip(cl['models'], cl['model_types'])],
                   visible_frames=_ranges(vis))
        p = par.get((ci, root))
        if p is not None and p[0] != ci:
            eff['parent'] = dict(clump=a['clumps'][p[0]]['name'], instance=a['clumps'][p[0]]['ref_name'],
                                 bone=a['clumps'][p[0]]['bones'][p[1]])
        if main_bones and vis.any():
            pos = worlds[(ci, root)][:, :3, 3]
            d = np.array([np.linalg.norm(bp[vis] - pos[vis], axis=1).mean() for _n, bp in main_bones])
            b = int(np.argmin(d))
            eff['nearest_bone'] = dict(name=main_bones[b][0], mean_distance=round(float(d[b]), 2),
                                       note='inferred: the character bone nearest the locator over its visible frames')
            eff['first_visible_position'] = [round(float(v), 3) for v in pos[vis][0]]
        out['effects'].append(eff)
    for e in a['entries']:
        if e['clump'] >= 0:
            continue
        ch = {}
        for c in sorted(e['curves'], key=lambda c: c['index']):
            fr = X.curve_keys(c, fs)[0] if c['count'] else np.zeros(0)
            ch[str(c['index'])] = dict(format=c['format_name'], keys=c['count'],
                                       frames=[float(fr[0]), float(fr[-1])] if len(fr) else [])
        o = e.get('other')
        out['others'].append(dict(kind=e['kind'], name=e['name'], type=o.type if o is not None else None,
                                  path=o.path if o is not None else None, curves=ch))
    for pg in chunk.xf.pages:
        for c in pg.chunks:
            if c.name == a['name'] and c.type in ('nuccChunkParticle', 'nuccChunkTrail', 'nuccChunkBillboard'):
                refs = [pg.xf.maps[pg.map_index(k)] for k in range(pg.size)]
                out['chunks'].append(dict(
                    type=c.type, name=c.name, size=len(c.data), decoded=False,
                    bones=[n for t, _p, n in refs if t == 'nuccChunkCoord'],
                    effects=[dict(type=t, name=n, path=p) for t, p, n in refs
                             if t in ('nuccChunkAnm', 'nuccChunkBillboard', 'nuccChunkModel') and n != a['name']],
                    note="body not decoded (frames unknown); the bones / effects are the chunk page's references"))
    return out


# ---------------------------------------------------------------- textures
def export_textures(xfs, out_dir, sub=''):
    """decode every texture with data to out_dir/tex[/sub]/NAME.png; {name: relative path}, [(name, error)]"""
    from PIL import Image
    rel, errs = {}, []
    d = os.path.join(out_dir, 'tex', sub)
    for xf in xfs:
        for c in xf.of_type('nuccChunkTexture'):
            t = c.parsed()
            if not t.get('nut'):
                continue
            try:
                img = X.decode_ntp3(t['nut'])
            except (X.XfbinError, ValueError, NotImplementedError) as e:
                errs.append((c.name, str(e)))
                continue
            os.makedirs(d, exist_ok=True)
            fn = re.sub(r'[^\w.#-]', '_', c.name) + '.png'
            Image.fromarray(img, 'RGBA').save(os.path.join(d, fn))
            rel[c.name] = '/'.join(p for p in ('tex', sub, fn) if p)
    return rel, errs


# ---------------------------------------------------------------- driver
def _model_info(sk, meshes, tex_rel, src, layers=None, cutouts=None):
    mats = {}
    for me in meshes:
        if me['mat_chunk'] is not None and me['material'] not in mats:
            mp = me['mat_chunk'].parsed()
            names = [t.name for g in mp['textures'] for t in g]
            first = [t.name for t in mp['textures'][0]] if mp['textures'] else []
            mats[me['material']] = dict(textures=names, slots=me.get('slots') or material_slots(first),
                                        missing=[n for n in names if n not in tex_rel], floats=mp['floats'],
                                        glare=mp['glare'])
            if layers and me['material'] in layers:
                mats[me['material']]['layer'] = layers[me['material']]
            if cutouts and me['material'] in cutouts:
                mats[me['material']]['alpha_cutout'] = dict(cutouts[me['material']], note=(
                    'triangles whose diffuse texel at the centre has alpha < 128 (Yuya: the eyelash cards): drawn '
                    'cut out in the game; the Mapper and fbx_preview alpha-test them, Blender needs Alpha Clip'))
    return dict(source=src, clump=sk.name, bones=[dict(name=n, parent=sk.names[p] if p >= 0 else None)
                                                  for n, p in zip(sk.names, sk.parents)],
                meshes=[dict(name=m['name'], model=m['model'], material=m['material'], vertices=len(m['pos']),
                             triangles=len(m['faces']), rigid=m['rigid'],
                             mesh_bone=m['mesh_bone'], nud_shader=m['shader'], cull=m['cull'], uv_sets=len(m['uvs']),
                             uv_layers=m.get('uv_names') or ['UV_%d' % k for k in range(len(m['uvs']))],
                             vertex_colours=m['color'] is not None) for m in meshes],
                materials=mats, textures=tex_rel)


def convert(src, code, out, only=None, anims=True, models=True, anim_files=None, log=print, prm=None):
    os.makedirs(out, exist_ok=True)
    files = sorted(f for f in os.listdir(src) if f.endswith('.xfbin'))
    load = {}

    def get(f):
        if f not in load:
            load[f] = X.load(os.path.join(src, f))
        return load[f]
    bod = '%sbod1.xfbin' % code
    if bod not in files:
        raise SystemExit('%s: no %s' % (src, bod))
    # every skeleton available: CODEbod1 (main), the other bod / acc files in SRC (extra models, other characters)
    skels, skel_src = {}, {}
    for f in files:
        if re.match(r'^[0-9a-z]+(bod\d+(_f)?|acc\d+)\.xfbin$', f):
            for cl in get(f).clumps():
                if cl['name'] not in skels:
                    skels[cl['name']] = Skeleton(cl)
                    skel_src[cl['name']] = f
    main = get(bod).clumps()[0]['name']
    summary = dict(code=code, main_clump=main, models=[], anims=0, skipped=[])
    if models:
        cols = sorted(f for f in files if re.match(r'^%scol\d+\.xfbin$' % code, f))
        own = [get(f) for f in files if f.startswith(code) and re.search(r'(bod\d+(_f)?|acc\d+)\.xfbin$', f)]
        tex_rel, errs = export_textures(own + ([get(cols[0])] if cols else []), out)
        col_rel = {}
        for cf in cols[1:]:
            col_rel[cf[len(code):-6]] = export_textures([get(cf)], out, cf[len(code):-6])[0]
        for n, e in errs:
            log('  texture %s: %s' % (n, e))
        jobs = [(bod, main, '%s_model' % code)]
        for f in files:
            if f.startswith(code) and f != bod and re.search(r'(bod\d+(_f)?|acc\d+)\.xfbin$', f):
                for cl in get(f).clumps():
                    stem = f[len(code):-6]
                    tag = '_f' if stem.endswith('_f') and len(get(f).clumps()) == 1 else '_%s_%s' % (stem, cl['name'])
                    jobs.append((f, cl['name'], '%s_model%s' % (code, tag) if tag == '_f' else '%s%s' % (code, tag)))
        for f, cname, stem in jobs:
            cl = [c for c in get(f).clumps() if c['name'] == cname][0]
            sk = Skeleton(cl)
            meshes = model_meshes(sk, X.all_models(cl))
            layers = bake_layers(meshes, out, tex_rel, col_rel, log)
            write_model(os.path.join(out, stem + '.fbx'), sk, meshes, tex_rel)
            info = _model_info(sk, meshes, tex_rel, f, layers, alpha_cutouts(meshes, out, tex_rel))
            with open(os.path.join(out, stem + '.json'), 'w') as fh:
                json.dump(info, fh, indent=1)
            summary['models'].append(dict(file=stem + '.fbx', clump=cname, bones=len(sk.names), meshes=len(meshes),
                                          vertices=int(sum(len(m['pos']) for m in meshes)),
                                          triangles=int(sum(len(m['faces']) for m in meshes))))
            log('%s.fbx: %s, %d bones, %d meshes' % (stem, cname, len(sk.names), len(meshes)))
    if not anims:
        return summary
    afiles = anim_files or [f for f in files if re.match(r'^%s(mot\d|ghh\d)' % code, f)]
    prm_by_anm = asbr_prm.by_anm(prm or [])
    adir = os.path.join(out, 'anims')
    os.makedirs(adir, exist_ok=True)
    rows, seen = [], set()
    for f in afiles:
        xf = get(f)
        for c in xf.anms():
            if only and c.name not in only:
                continue
            a = c.parsed()
            nframes, at = anim_frames(a)
            name = c.name if c.name not in seen else '%s@%s' % (c.name, f[:-6])
            seen.add(name)
            conv, written, first_sk = {}, [], None
            main_ci = None
            for ci, cl in enumerate(a['clumps']):
                if cl['name'] not in skels:
                    continue
                sk = skels[cl['name']]
                locs = clump_locals(a, ci, sk, at)
                if not locs:
                    continue
                if cl['name'] == main and main_ci is None:
                    fn = name + '.fbx'
                    main_ci = ci
                else:
                    renamed = cl['ref_name'] != cl['name'] and cl['ref_name'] not in sk.index
                    inst = cl['ref_name'] if renamed else cl['name']
                    fn = '%s@%s.fbx' % (name, re.sub(r'[^\w.-]', '_', inst))
                    if 'anims/' + fn in conv.values():
                        fn = '%s@%s_%d.fbx' % (name, cl['name'], ci)
                write_anim(os.path.join(adir, fn), sk, locs, nframes, name)
                first_sk = first_sk or sk
                conv[ci] = 'anims/' + fn
                written.append(fn)
            side = anim_sidecar(a, c, skels, conv, at, main_ci)
            # every FBX of this anm (the main skeleton's and its companions', ANM@4hws01bod1.fbx ...) shares its rates
            side['rate_sets'] = [dict(asbr_prm.rate_set(e), applies_to=['anims/' + fn for fn in written])
                                 for e in prm_by_anm.get(c.name, [])]
            hsk = skels[a['clumps'][main_ci]['name']] if main_ci is not None else first_sk
            for rs in side['rate_sets']:
                for h in rs['hitboxes']:
                    h['bone_raw'] = h['bone']
                    h['bone'] = asbr_prm.resolve_bone(h['bone'], hsk.names) if hsk else None
                    if h['bone'] is None:
                        h['unsure'].append('bone: %r is not a bone of the skeleton' % h['bone_raw'])
            with open(os.path.join(adir, name + '.json'), 'w') as fh:
                json.dump(side, fh, indent=1)
            fmts = sorted({cv['format_name'] for e in a['entries'] for cv in e['curves']})
            rows.append(dict(name=name, source=f, frames=('%g' % nframes), keys=len(at),
                             frame_size_ticks=a['frame_size'],
                             fps=('%g' % FPS), clumps=' '.join(cl['name'] for cl in a['clumps']),
                             fbx=' '.join(written), effects=len(side['effects']),
                             cameras=sum(o['kind'] == 'camera' for o in side['others']),
                             particle_trail=len(side['chunks']), rate_sets=len(side['rate_sets']),
                             rate_changes=sum(len(r['rates']) > 1 or r['rates'][0]['rate'] != 1
                                              for r in side['rate_sets']),
                             hitboxes=sum(len(r['hitboxes']) for r in side['rate_sets']),
                             stand_rush=sum(bool((r['stand_rush'] or {}).get('allowed'))
                                            for r in side['rate_sets']),
                             material_anims=len(side['material_anims']),
                             key_formats=' '.join(fmts),
                             status='converted' if main_ci is not None else
                             ('converted (other skeleton only)' if written else 'skipped: no converted skeleton')))
            if not written:
                summary['skipped'].append(name)
    with open(os.path.join(out, '%s_anims.csv' % code), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ['name'])
        w.writeheader()
        w.writerows(rows)
    summary['anims'] = sum(1 for r in rows if r['fbx'])
    summary['anim_rows'] = len(rows)
    summary['anims_with_rate_sets'] = sum(1 for r in rows if r['rate_sets'])
    summary['prm'] = [os.path.basename(p) for p in prm or []]
    log('%d animations: %d written, %d skipped' % (len(rows), summary['anims'], len(summary['skipped'])))
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src')
    ap.add_argument('code')
    ap.add_argument('out')
    ap.add_argument('--only', nargs='*', help='only these animations')
    ap.add_argument('--no-anims', action='store_true')
    ap.add_argument('--no-models', action='store_true')
    ap.add_argument('--anim-file', nargs='*', help='animation files to read (default: CODEmot*, CODEghh*)')
    ap.add_argument('--prm', nargs='*', default=[], help='PRM files (CODEprm.bin.xfbin, CODEprm_gha.bin.xfbin): '
                    'each animation\'s sidecar gets the rate sets of the entries that play it')
    a = ap.parse_args()
    s = convert(a.src, a.code, a.out, a.only, not a.no_anims, not a.no_models, a.anim_file, prm=a.prm)
    with open(os.path.join(a.out, '%s_summary.json' % a.code), 'w') as fh:
        json.dump(s, fh, indent=1)


if __name__ == '__main__':
    main()
