"""What the viewer draws, worked out from the stage's files (no GPU here): for each part its draw batches (vertex
arrays: position, normal, UV, colour; triangle indices; texture id; the material's GPU state), the bone each batch
follows, and the bones' world matrices at an animation frame. gl.py uploads and draws them.

How the files are read for display (Smash Forge's conventions for NUD / VBN, checked on the game's stages):
- a mesh bound to a bone (bind 8) is drawn in that bone's space (its world matrix from model.vbn's rest pose, or the
  folder's .omo at the current frame); an unbound mesh (bind 0) is in the stage's space; (1.9) a rigged mesh (bind 4,
  its vertices weighted to up to four bones, in the model's space at the skeleton's rest) is skinned: each vertex
  moved by the sum of its bones' (world at the frame x inverse world at rest), weighted (skinned());
- vertex colours: 127 = 1.0; a material's texture: its first texture's id in the folder's model.nut;
- blending: source 1 / 5 = source alpha, destination 1 = one minus source alpha, 2 = one (additive); the alpha test
  (516 / 518) against the material's reference; culling 1029 = back faces;
- material animations (model.mta), matched by the material's NU_materialHash: NU_finalColorGain (its colour),
  NU_effColorGain (colour and opacity: Battlefield's sunset backdrop fades in by it), NU_colorSamplerUV (UV scrolling),
  texture patterns (swaps: a texture id from a frame on), and the meshes' visibility tracks; each on its own length;
- lighting (lighting.py): each part lit by its model.xmb light set from the stage's light.bin (animated) or
  light_set_param.bin;
- shading: the lights' directions and colours on the normals plus the set's ambient (the game's shaders aren't
  emulated: no specular, fog, shadows or bloom); unlit materials (flags 0xA2..., 0xA3..., 0xE2...) are the texture times
  the vertex colour.
"""
import numpy as np

from . import formats as FM

STRIDE = 12      # floats a vertex: pos 3, normal 3, uv 2, colour 4


def wrap(frame, length, loop=True):
    """an element's own frame: looping on its length, or held on its last frame"""
    if length <= 1:
        return 0
    f = int(frame)
    return f % length if loop else min(max(f, 0), length - 1)


def motion_frame(frame, frames, loop=True):
    """(1.5) a bone animation's (.omo) frame as the game plays it: its loop is frames - 1 long (the game sets the frame
    back to 0 when it reaches the last one, which the game's looping parts make a copy of the first:
    keyframes.game_frame); without Loop, held on its last frame"""
    if frames <= 1:
        return 0
    f = max(0, int(frame))
    return f % (frames - 1) if loop else min(f, frames - 1)


class Batch:
    def __init__(self, mesh_index, bone, verts, idx, tex, state, name=''):
        self.mesh_index, self.bone, self.verts, self.idx, self.tex, self.state = mesh_index, bone, verts, idx, tex, \
            state
        self.name = name
        self.skin = None            # (1.9) (bone indices [n, 4], weights [n, 4]) of a rigged polygon, or None
        self.anim = None            # the material's MTA entry (see mta_entries), or None
        self.vis = None             # the mesh's MTA visibility track (frames, [(frame, state)]), or None

    def at(self, frame, loop=True):
        """(colour gain rgba, uv (scale u, scale v, move u, move v), texture id, visible) at the frame"""
        gain, uv, tex, vis = [1.0, 1.0, 1.0, 1.0], (1.0, 1.0, 0.0, 0.0), self.tex, True
        a = self.anim
        if a:
            if a.get('final'):
                v = a['final'][wrap(frame, len(a['final']), loop)]
                gain[:3] = [gain[i] * v[i] for i in range(3)]
            if a.get('eff'):
                v = a['eff'][wrap(frame, len(a['eff']), loop)]
                gain = [gain[i] * v[i] for i in range(4)]
            if a.get('uv'):
                uv = tuple(a['uv'][wrap(frame, len(a['uv']), loop)])
            if a.get('pattern'):
                frames, default, keys = a['pattern']
                f = wrap(frame, frames, loop)
                tex = default
                for kf, tid in keys:
                    if kf <= f:
                        tex = tid
        if self.vis:
            frames, keys = self.vis
            f = wrap(frame, frames, loop)
            for kf, st in keys:
                if kf <= f:
                    vis = bool(st)
        return tuple(gain), uv, tex, vis

    def gain(self, frame):
        return self.at(frame)[0]


def material_hash(m):
    """a NUD material's NU_materialHash (its float's bits), or None"""
    import struct
    for n, v in (m.props if m else []):
        if n == 'NU_materialHash' and v:
            return struct.unpack('>I', struct.pack('>f', v[0]))[0]
    return None


def mta_entries(data, texture_ids=()):
    """({material hash: {'final', 'eff', 'uv': [per frame], 'pattern': (frames, default id, [(frame, id)]), 'frames'}},
    {mesh name: (frames, [(frame, visible)])}) of a model.mta: colour gains (NU_finalColorGain; NU_effColorGain with
    its opacity), UV scrolling (NU_colorSamplerUV: scale u, v, move u, v), texture swaps (the pattern's keys: a texture
    id and the frame it starts) and visibility"""
    import mta
    mats, vis = {}, {}
    try:
        m = mta.read(data)
    except Exception:          # noqa: BLE001
        return mats, vis
    ids = set(texture_ids)
    for mat in m['mats']:
        e = {}
        for pr in mat['props']:
            vals = pr['values']
            if not vals or len(vals[0]) < 4:
                continue
            if pr['name'] == 'NU_finalColorGain':
                e['final'] = [tuple(v[:4]) for v in vals]
            elif pr['name'] == 'NU_effColorGain':
                e['eff'] = [tuple(v[:4]) for v in vals]
            elif pr['name'] == 'NU_colorSamplerUV' and len(vals) > 1:
                e['uv'] = [tuple(v[:4]) for v in vals]
        pat = mat.get('pattern')
        if pat and pat.get('keys'):
            keys = []
            for a, b in pat['keys']:
                a, b = a & 0xFFFFFFFF, b & 0xFFFFFFFF
                tid, fr = (a, b) if a in ids or b not in ids else (b, a)
                keys.append((int(fr), tid))
            e['pattern'] = (max(1, int(pat['frames'])), pat['default'] & 0xFFFFFFFF, sorted(keys))
        if e:
            e['frames'] = max([len(e.get(k) or ()) for k in ('final', 'eff', 'uv')] +
                              [e['pattern'][0] if 'pattern' in e else 0])
            mats[mat['hash']] = e
    for v in m.get('vis', []):
        vis[v['name']] = (max(1, int(v['frames']) + 1), sorted((int(k[0]), int(k[1])) for k in v['keys']))
    return mats, vis


class MatState:
    def __init__(self, m):
        self.flags = m.flags if m else 0
        self.blend = None
        if m and (m.src or m.dst):
            self.blend = 'add' if m.dst == 2 else 'alpha'
        af = m.alpha_func if m else 0
        self.alpha_ref = 0.0
        if af in (516, 518, 0x204, 0x206) or (m and m.ref_alpha):
            self.alpha_ref = max(1.0 / 255, (m.ref_alpha if m else 0) / 255.0)
        self.cull = bool(m and m.cull == 1029)
        nib = (self.flags >> 24) & 0x0F
        self.lit = nib not in (2, 3)

    def key(self):
        return (self.blend or '', self.alpha_ref > 0, self.cull, self.lit)


def _strip_to_list(idx):
    out = []
    run = []
    for v in list(idx) + [0xFFFF]:
        if v == 0xFFFF:
            for k in range(len(run) - 2):
                a, b, c = run[k], run[k + 1], run[k + 2]
                if a == b or b == c or a == c:
                    continue
                out += [a, b, c] if k % 2 == 0 else [b, a, c]
            run = []
        else:
            run.append(int(v))
    return np.array(out, dtype=np.int64)


class PartModel:
    """a part's meshes ready to draw (in their own / their bone's space) and its bones"""

    def __init__(self, part):
        self.name = part.name
        self.batches = []
        self.bones = []
        self.anim = None
        self.error = None
        self.lo = np.full(3, np.inf)
        self.hi = np.full(3, -np.inf)
        try:
            self.bones = part.bones()
        except Exception as e:      # noqa: BLE001
            self.error = 'model.vbn: %s' % e
        self.anim = part.animation()
        self.set_pose(part)
        if not part.files.get('model.nud'):
            return
        try:
            meshes = FM.read_nud(part.files['model.nud'])
        except Exception as e:      # noqa: BLE001
            self.error = 'model.nud: %s' % e
            return
        tids = part.texture_ids()
        try:
            skins = FM.nud_skin(part.files['model.nud']) if self.bones else {}
        except Exception:           # noqa: BLE001
            skins = {}
        self.skin_cache = {}
        self._inv_rest = None
        curves, vis = mta_entries(part.files['model.mta'], tids) if part.files.get('model.mta') else ({}, {})
        self.mta_frames = max([e['frames'] for e in curves.values()] + [v[0] for v in vis.values()] + [0])
        self.lightset = part.lightset or 0
        for mi, m in enumerate(meshes):
            bone = m.bone if m.bind in (8, 4) and 0 <= m.bone < max(1, len(self.bones)) and self.bones else -1
            for pi, p in enumerate(m.polygons):
                pos = p.pos if p.pos is not None else getattr(p, 'rpos', None)
                if pos is None or not len(pos):
                    continue
                n = len(pos)
                nrm = p.nrm if p.nrm is not None else getattr(p, 'rnrm', None)
                v = np.zeros((n, STRIDE), np.float32)
                v[:, 0:3] = pos
                v[:, 3:6] = nrm if nrm is not None else (0, 1, 0)
                if p.uvs:
                    v[:, 6:8] = p.uvs[0]
                v[:, 8:12] = (p.col / 127.0) if p.col is not None else 1.0
                idx = np.asarray(p.idx, dtype=np.int64)
                if p.strip != 0x40:
                    idx = _strip_to_list(idx)
                idx = idx[: len(idx) // 3 * 3]
                if len(idx) == 0 or idx.max() >= n:
                    continue
                mat = p.materials[0] if p.materials else None
                tex = mat.textures[0]['hash'] if mat and mat.textures else None
                b = Batch(mi, bone, v, idx.astype(np.uint32), tex, MatState(mat), m.name)
                sk = skins.get((mi, pi))
                if sk is not None and len(sk[0]) == n and bone < 0:
                    ids, w = sk
                    w = np.where(ids < len(self.bones), w, 0.0)
                    b.skin = (np.minimum(ids, len(self.bones) - 1), w)
                b.mat = mat                                         # (1.7) for the game view (shading.py)
                b.uvs = [np.asarray(u, np.float32) for u in p.uvs]
                h = material_hash(mat)
                if h is not None and h in curves:
                    b.anim = curves[h]
                    if curves[h].get('eff') and not b.state.blend:
                        b.state.blend = 'alpha'      # an opacity curve: drawn blended
                if m.name in vis:
                    b.vis = vis[m.name]
                self.batches.append(b)
        self.textures = {}
        if self.place is not None:                              # (1.10) its unrigged meshes where its code puts it
            r, t = self.place[:3, :3], self.place[:3, 3]
            for b in self.batches:
                if b.bone < 0 and getattr(b, 'skin', None) is None:
                    b.verts[:, 0:3] = (b.verts[:, 0:3].astype(np.float64) @ r.T + t).astype(np.float32)
                    b.verts[:, 3:6] = (b.verts[:, 3:6].astype(np.float64) @ r.T).astype(np.float32)

    def bone_matrices(self, frame=0, loop=True):
        if not self.bones:
            return []
        f = motion_frame(frame, self.anim.frames, loop) if self.anim is not None else 0
        w = FM.bone_worlds(self.bones, self.anim, f)
        if self.place is not None:                              # (1.10) its stage's code's place
            return [self.place @ m for m in w]
        return w

    def skinned(self, b, mats, key=None):
        """(1.9) a rigged batch's (positions, normals) [n, 3] float32 with its bones' world matrices mats (the
        frame's): each vertex moved by sum_k w_k (W_k x inverse rest W_k); key: a cache key for that frame"""
        hit = self.skin_cache.get(id(b))
        if key is not None and hit is not None and hit[0] == key:
            return hit[1]
        if self._inv_rest is None:
            self._inv_rest = np.array([safe_inv(w) for w in FM.bone_worlds(self.bones)])
        k = np.array([mats[i] if i < len(mats) else np.eye(4) for i in range(len(self.bones))]) @ self._inv_rest
        ids, w = b.skin
        m = np.einsum('nk,nkij->nij', w, k[ids])
        p = b.verts[:, 0:3].astype(np.float64)
        n = b.verts[:, 3:6].astype(np.float64)
        pos = np.einsum('nij,nj->ni', m[:, :3, :3], p) + m[:, :3, 3]
        nrm = np.einsum('nij,nj->ni', m[:, :3, :3], n)
        ln = np.linalg.norm(nrm, axis=1, keepdims=True)
        nrm = np.where(ln > 1e-9, nrm / np.maximum(ln, 1e-9), n)
        out = (pos.astype(np.float32), nrm.astype(np.float32))
        if key is not None:
            self.skin_cache[id(b)] = (key, out)
        return out

    def skinned_verts(self, b, mats, key=None):
        """(1.9) the batch's vertex array (STRIDE floats a vertex) skinned"""
        pos, nrm = self.skinned(b, mats, key)
        v = b.verts.copy()
        v[:, 0:3], v[:, 3:6] = pos, nrm
        return v

    def set_pose(self, part):
        """where its stage's code puts it (placement.apply): (1.10) one place, (1.13) copies a frame at a time, (1.14)
        the stage's preview track"""
        self.place = None
        self.instances = None
        sp = getattr(part, 'stage_pose', None)
        if sp and callable(sp.get('instances')):
            self.instances = sp['instances']
        if sp and sp.get('matrix'):
            self.place = np.array(sp['matrix'], dtype=np.float64)

    def bounds(self, frame=0):
        """(min, max) of its vertices as drawn at the frame ((1.13) every copy its stage's code draws)"""
        if getattr(self, 'instances', None) is not None:
            lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
            ins, self.instances = self.instances, None
            try:
                l0, h0 = self.bounds(frame)
                try:
                    mats = [m for m in ins(int(frame)) if m is not None]
                except Exception:   # noqa: BLE001
                    mats = []
                for m in mats:
                    if not np.isfinite(l0).all():
                        continue
                    c = np.array([[x, y, z] for x in (l0[0], h0[0]) for y in (l0[1], h0[1]) for z in (l0[2], h0[2])])
                    q = c @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]
                    lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
            finally:
                self.instances = ins
            return lo, hi
        mats = self.bone_matrices(frame)
        lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
        for b in self.batches:
            p = b.verts[:, :3].astype(np.float64)
            if getattr(b, 'skin', None) is not None and mats:          # (1.10) rigged: as drawn
                p = self.skinned(b, mats)[0].astype(np.float64)
            elif b.bone >= 0 and b.bone < len(mats):
                p = p @ mats[b.bone][:3, :3].T + mats[b.bone][:3, 3]
            p = p[np.isfinite(p).all(1)]                 # (1.12) a degenerate bone's vertices left out
            if len(p):
                lo, hi = np.minimum(lo, p.min(0)), np.maximum(hi, p.max(0))
        return lo, hi


def instance_mats(pm, frame):
    """(1.13) the matrices a part is drawn with at a frame: [None] (once, where it is), or one per copy its stage's code
    moves (placement.py: 75m's lifts), [] when every copy is hidden"""
    if pm is None or getattr(pm, 'instances', None) is None:
        return [None]
    try:
        return [m for m in pm.instances(int(frame)) if m is not None]
    except Exception:               # noqa: BLE001
        return [None]


def safe_inv(m):
    """(1.12) a bone's inverse; a singular one (a rest bone scaled to 0: Town and City's guests) its pseudo-inverse"""
    m = np.asarray(m, dtype=np.float64)
    if not np.isfinite(m).all():
        return np.eye(4)
    try:
        if abs(np.linalg.det(m)) > 1e-12:
            return np.linalg.inv(m)
        return np.linalg.pinv(m)
    except np.linalg.LinAlgError:
        return np.eye(4)


def part_key(part):
    """a cache key of a part's drawn content (its meshes and skeleton; (1.5) its animation has its own: anim_key)"""
    import zlib
    k = []
    for f in ('model.nud', 'model.vbn', 'model.mta'):
        b = part.files.get(f, b'')
        k.append((len(b), zlib.crc32(b)))
    return tuple(k)


def anim_key(part):
    """(1.5) a cache key of a part's bone animation: a new one (keys edited) is read again without uploading the
    meshes again"""
    import zlib
    return tuple((n, len(b), zlib.crc32(b)) for n, b in sorted(part.anims.items()))


def texture_key(part):
    import zlib
    b = part.files.get('model.nut', b'')
    return (len(b), zlib.crc32(b))
