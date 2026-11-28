"""What the viewer draws, worked out from the stage's files (no GPU here): for each part its draw batches (vertex
arrays: position, normal, UV, colour; triangle indices; texture id; the material's GPU state), the bone each batch
follows, and the bones' world matrices at an animation frame. gl.py uploads and draws them.

How the files are read for display (Smash Forge's conventions for NUD / VBN, checked on the game's stages):
- a mesh bound to a bone (bind 8) is drawn in that bone's space (its world matrix from model.vbn's rest pose, or the
  folder's .omo at the current frame); an unbound mesh (bind 0) is in the stage's space;
- vertex colours: 127 = 1.0; a material's texture: its first texture's id in the folder's model.nut;
- blending: source 1 / 5 = source alpha, destination 1 = one minus source alpha, 2 = one (additive); the alpha test
  (516 / 518) against the material's reference; culling 1029 = back faces;
- material animations (model.mta): a material's NU_finalColorGain (its colour) and NU_effColorGain (colour and
  opacity: Battlefield's sunset backdrop fades in by it) at the current frame, matched by the material's
  NU_materialHash; texture patterns and UV scrolling are not played;
- shading: the editor's own simple light (the game's stage lights and shaders aren't emulated): lit materials get a
  sun and an ambient term, unlit ones (flags 0xA2..., 0xA3..., 0xE2...) the texture times the vertex colour.
"""
import numpy as np

from . import formats as FM

STRIDE = 12      # floats a vertex: pos 3, normal 3, uv 2, colour 4


class Batch:
    def __init__(self, mesh_index, bone, verts, idx, tex, state, name=''):
        self.mesh_index, self.bone, self.verts, self.idx, self.tex, self.state = mesh_index, bone, verts, idx, tex, \
            state
        self.name = name
        self.curves = None          # (final colour gain [frames x 4] or None, effect colour gain [frames x 4] or None)

    def gain(self, frame):
        if not self.curves:
            return (1.0, 1.0, 1.0, 1.0)
        out = [1.0, 1.0, 1.0, 1.0]
        fin, eff = self.curves
        if fin is not None:
            v = fin[int(frame) % len(fin)]
            out[:3] = [out[i] * v[i] for i in range(3)]
        if eff is not None:
            v = eff[int(frame) % len(eff)]
            out = [out[i] * v[i] for i in range(4)]
        return tuple(out)


def material_hash(m):
    """a NUD material's NU_materialHash (its float's bits), or None"""
    import struct
    for n, v in (m.props if m else []):
        if n == 'NU_materialHash' and v:
            return struct.unpack('>I', struct.pack('>f', v[0]))[0]
    return None


def mta_curves(data):
    """{material hash: (final colour gain per frame, effect colour gain per frame)} of a model.mta"""
    import mta
    out = {}
    try:
        m = mta.read(data)
    except Exception:          # noqa: BLE001
        return out
    for mat in m['mats']:
        fin = eff = None
        for pr in mat['props']:
            if pr['name'] == 'NU_finalColorGain' and pr['values'] and len(pr['values'][0]) >= 4:
                fin = [tuple(v[:4]) for v in pr['values']]
            elif pr['name'] == 'NU_effColorGain' and pr['values'] and len(pr['values'][0]) >= 4:
                eff = [tuple(v[:4]) for v in pr['values']]
        if fin or eff:
            out[mat['hash']] = (fin, eff)
    return out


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
        if not part.files.get('model.nud'):
            return
        try:
            meshes = FM.read_nud(part.files['model.nud'])
        except Exception as e:      # noqa: BLE001
            self.error = 'model.nud: %s' % e
            return
        curves = mta_curves(part.files['model.mta']) if part.files.get('model.mta') else {}
        for mi, m in enumerate(meshes):
            bone = m.bone if m.bind in (8, 4) and 0 <= m.bone < max(1, len(self.bones)) and self.bones else -1
            for p in m.polygons:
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
                h = material_hash(mat)
                if h is not None and h in curves:
                    b.curves = curves[h]
                    if curves[h][1] is not None and not b.state.blend:
                        b.state.blend = 'alpha'      # an opacity curve: drawn blended
                self.batches.append(b)
        self.textures = {}

    def bone_matrices(self, frame=0):
        if not self.bones:
            return []
        return FM.bone_worlds(self.bones, self.anim, frame)

    def bounds(self, frame=0):
        """(min, max) of its vertices as drawn at the frame"""
        mats = self.bone_matrices(frame)
        lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
        for b in self.batches:
            p = b.verts[:, :3].astype(np.float64)
            if b.bone >= 0 and b.bone < len(mats):
                p = p @ mats[b.bone][:3, :3].T + mats[b.bone][:3, 3]
            lo, hi = np.minimum(lo, p.min(0)), np.maximum(hi, p.max(0))
        return lo, hi


def part_key(part):
    """a cache key of a part's drawn content"""
    import zlib
    k = []
    for f in ('model.nud', 'model.vbn'):
        b = part.files.get(f, b'')
        k.append((len(b), zlib.crc32(b)))
    for n in sorted(part.anims):
        k.append((n, len(part.anims[n]), zlib.crc32(part.anims[n])))
    return tuple(k)


def texture_key(part):
    import zlib
    b = part.files.get('model.nut', b'')
    return (len(b), zlib.crc32(b))
