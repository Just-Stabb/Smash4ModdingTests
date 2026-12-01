"""(1.13) Imported models' skeletons and animation clips: an FBX / COLLADA / glTF model that has a skeleton (joints, a
skin) or animated nodes comes in as a `dyr_` part with its own model.vbn and its clip as the part's .omo, the
animation the game plays for a stage part.

What the game plays (v288, read in its code; the internals notes, "Animated imports (1.13)"): the stage's model pass
(0x0315A970 -> 0x0315A678) opens `animation/<folder>/` and builds the folder's animation set (0x0315A46C ->
0x031671C0; the files: 0x03326EF4 walks the folder, every `.omo` / `.pac` file into 0x03326740), keyed by the CRC-32 of
the file's name up to its first '.' (the loop at 0x03326CD4, the table 0x101992C0, start 0, the result inverted:
`zlib.crc32(stem, 0xFFFFFFFF)`) in an ordered tree (0x03329720, unsigned keys); the model's player (0x03158A70) then
plays motion **0** of the set (0x0330A590(player, 0) -> 0x033277E4: the tree's first entry). So the generic stage of a
stage clone plays the folder's .omo whose name has the smallest key, not the one named after the folder: a folder
with one .omo is the only sure case, and the editor writes exactly one, `<folder>.omo`, the clip chosen.

The file is read with Sm4shCloneTool's converter (anim_import.py: its FBX and COLLADA readers, their takes / clips,
curves, pivots and spans, the 60 frames a second it samples at, and its .omo writer `_omo`); a glTF's skins and
animations by this module (`GltfScene`, the same node interface). The converter's matching step (a file onto a
fighter's existing skeleton: bones by name, a fitted axis convention, 3 bones at least) has nothing to match here: the
part's skeleton is made from the file itself, so its convention is known exactly:

- bone 0 is the part's root (the folder's name without `dyr_`), its rest the import's turn and move (and the file's
  up axis); under it every node of the file that moves (animated in a clip, a skin's joint, a mesh on an animated
  node) with its parents, each with its rest local from the file (the skin's bind pose where it has one), positions
  times the import's scale;
- a clip's frames: each bone's local from the file at the clip's times (t0 + k / 60), positions times the scale;
  bones whose local leaves the rest are written (the converter's "moved" rule), with its .omo writer;
- meshes: skinned ones (bind 4, up to 4 bones a vertex, u8 weights) at the bind pose in the model's space, a mesh on
  a moving node on that node's bone (bind 8, in its space), the others still (bind 0).

Loop or once: the game loops every stage part's animation on frame count - 1 frames (keyframes.py); a clip whose last
frame differs from its first gets a copy of its first frame added for Loop (so the loop shows every frame of it);
Once (Sm4shCloneTool 2.8's `_tag_ANM` point, z 1) plays its frames and holds the last.

Moving the part afterwards (transform_rig): a turn about any axis and a move go into the root bone's rest (the meshes
on bones don't change; still and skinned vertices move with it), an even scale multiplies the bones' positions and
the clips' position tracks (their constants: exact, nothing re-quantized); an uneven scale is refused.

A part's clips: `part.clipset` = {'clips': {name: {'once': .omo bytes, 'loop': .omo bytes, 'frames', 'closed'}},
'clip': the one written, 'loop': bool, 'number' (its `_tag_ANM` number), 'source': the file's name, 'root': bone 0's
name, 'scale', 'kind': 'import' | 'folder'} (a copied part's several .omo as clips: 'folder')."""
import base64
import copy
import json
import math
import os
import re
import struct
import zlib

import numpy as np

from . import _paths  # noqa: F401
from . import formats as FM
from . import keyframes as KF
from sm4shclonetool import anim_import as AI  # noqa: E402
import omo as O  # noqa: E402

FPS = 60.0
TOL = 1e-4
MAX_BONES = 255                          # a skinned vertex's bone ids are bytes


class AnimImportError(Exception):
    pass


def game_key(name):
    """the key the game's animation set orders a file by: the CRC-32 (start 0, inverted) of its name up to its first
    '.' (0x03326CD4)"""
    stem = name.split('.', 1)[0]
    return zlib.crc32(stem.encode('latin-1', 'replace'), 0xFFFFFFFF)


def game_choice(names):
    """the .omo the generic stage plays of a folder's files (motion 0 of its set: the smallest key), or None"""
    om = [n for n in names if n.lower().endswith(('.omo', '.pac'))]
    return min(om, key=game_key) if om else None


# ---------------------------------------------------------------- glTF (the converter's node interface)
class GltfScene:
    """a glTF's nodes (AI.Node: rest, local(times)) for one of its animations"""

    def __init__(self, path, take=None):
        data = open(path, 'rb').read()
        bins = []
        if data[:4] == b'glTF':
            _m, _v, length = struct.unpack('<III', data[:12])
            o, doc = 12, None
            while o < length:
                clen, ctype = struct.unpack('<II', data[o:o + 8])
                chunk = data[o + 8:o + 8 + clen]
                if ctype == 0x4E4F534A:
                    doc = json.loads(chunk.decode('utf-8'))
                elif ctype == 0x004E4942:
                    bins.append(chunk)
                o += 8 + clen
        else:
            doc = json.loads(data.decode('utf-8'))
        base = os.path.dirname(os.path.abspath(path))
        bufs = []
        for b in doc.get('buffers', []):
            uri = b.get('uri')
            if uri is None:
                bufs.append(bins[0] if bins else b'')
            elif uri.startswith('data:'):
                bufs.append(base64.b64decode(uri.split(',', 1)[1]))
            else:
                bufs.append(open(os.path.join(base, uri), 'rb').read())
        self.doc, self.bufs = doc, bufs
        self.fmt = 'glTF %s' % doc.get('asset', {}).get('version', '')
        self.up, self.unit, self.fps, self.notes = '+Y', 1.0, FPS, []
        anims = doc.get('animations', [])
        self.takes = [a.get('name') or 'animation%d' % i for i, a in enumerate(anims)]
        if not anims:
            raise AnimImportError('%s: no animation' % os.path.basename(path))
        k = 0
        if take not in (None, ''):
            if take not in self.takes:
                raise AnimImportError('%s: no animation %r (the file has: %s)' % (os.path.basename(path), take,
                                                                                  ', '.join(self.takes)))
            k = self.takes.index(take)
        self.take = self.takes[k]
        nodes = doc.get('nodes', [])
        parent = {}
        for i, n in enumerate(nodes):
            for c in n.get('children', []):
                parent[c] = i
        chans = {}
        t0, t1 = [], []
        for ch in anims[k].get('channels', []):
            tg = ch.get('target', {})
            if 'node' not in tg or tg.get('path') not in ('translation', 'rotation', 'scale'):
                continue
            smp = anims[k]['samplers'][ch['sampler']]
            times = self._acc(smp['input']).reshape(-1)
            vals = self._acc(smp['output'])
            chans.setdefault(tg['node'], {})[tg['path']] = (times, vals, smp.get('interpolation', 'LINEAR'))
            if len(times):
                t0.append(float(times[0]))
                t1.append(float(times[-1]))
        if not t0:
            raise AnimError_('%s: animation %s moves no node' % (os.path.basename(path), self.take))
        self.span = (min(t0), max(t1))
        self.key_kinds = sorted({v[2].lower() for c in chans.values() for v in c.values()})
        self.nodes = {}
        for i, n in enumerate(nodes):
            nid = 'n%d' % i
            self.nodes[nid] = self._node(nid, n, parent.get(i), chans.get(i, {}))

    def _acc(self, i):
        doc = self.doc
        a = doc['accessors'][i]
        comp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        dt = np.dtype({5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']])
        bv = doc['bufferViews'][a['bufferView']]
        raw = self.bufs[bv['buffer']][bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        st = bv.get('byteStride')
        isz = dt.itemsize * comp
        o = a.get('byteOffset', 0)
        n = a['count']
        if st and st != isz:
            out = np.array([np.frombuffer(raw, dt, comp, o + r * st) for r in range(n)])
        else:
            out = np.frombuffer(raw, dt, n * comp, o).reshape(n, comp)
        out = out.astype(np.float64)
        if a.get('normalized') and dt.kind in 'iu':
            out /= {('u', 1): 255.0, ('i', 1): 127.0, ('u', 2): 65535.0, ('i', 2): 32767.0}.get((dt.kind, dt.itemsize),
                                                                                              1.0)
        return out

    @staticmethod
    def _sample(times, vals, interp, t, quat=False):
        n = len(times)
        cubic = interp == 'CUBICSPLINE'
        v = vals.reshape(n, 3, -1)[:, 1] if cubic else vals
        if n == 1:
            return np.tile(v[0], (len(t), 1))
        k = np.clip(np.searchsorted(times, t, side='right') - 1, 0, n - 2)
        ta, tb = times[k], times[k + 1]
        dt = np.where(tb > ta, tb - ta, 1.0)
        u = np.clip((t - ta) / dt, 0.0, 1.0)[:, None]
        a, b = v[k], v[k + 1]
        if interp == 'STEP':
            out = np.where(u >= 1.0, b, a)
        elif cubic:
            m0 = vals.reshape(n, 3, -1)[k, 2] * dt[:, None]
            m1 = vals.reshape(n, 3, -1)[k + 1, 0] * dt[:, None]
            u2, u3 = u * u, u * u * u
            out = (2 * u3 - 3 * u2 + 1) * a + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * b + (u3 - u2) * m1
        elif quat:                                                   # slerp
            d = (a * b).sum(1, keepdims=True)
            b = np.where(d < 0, -b, b)
            d = np.abs(d)
            th = np.arccos(np.clip(d, -1.0, 1.0))
            sn = np.sin(th)
            small = sn < 1e-6
            wa = np.where(small, 1 - u, np.sin((1 - u) * th) / np.where(small, 1, sn))
            wb = np.where(small, u, np.sin(u * th) / np.where(small, 1, sn))
            out = wa * a + wb * b
        else:
            out = a + (b - a) * u
        out = np.where((t < times[0])[:, None], v[0], out)
        out = np.where((t > times[-1])[:, None], v[-1], out)
        if quat:
            out = out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
        return out

    def _node(self, nid, n, parent, ch):
        if 'matrix' in n:
            rest = np.array(n['matrix'], dtype=np.float64).reshape(4, 4).T
            base = None
        else:
            base = (np.array(n.get('translation', [0, 0, 0]), dtype=np.float64),
                    np.array(n.get('rotation', [0, 0, 0, 1]), dtype=np.float64),
                    np.array(n.get('scale', [1, 1, 1]), dtype=np.float64))
            rest = AI.compose(base[0][None], base[1][None], base[2][None])[0]
        sample = self._sample

        def local(times):
            times = np.asarray(times, dtype=np.float64)
            if base is None:
                return np.broadcast_to(rest, (len(times), 4, 4)).copy()
            t = sample(*ch['translation'], times) if 'translation' in ch else np.tile(base[0], (len(times), 1))
            r = sample(*ch['rotation'], times, quat=True) if 'rotation' in ch else np.tile(base[1], (len(times), 1))
            s = sample(*ch['scale'], times) if 'scale' in ch else np.tile(base[2], (len(times), 1))
            return AI.compose(t, r, s)
        names = [n.get('name') or nid]
        node = AI.Node(nid, names, None if parent is None else 'n%d' % parent, False, rest, local,
                       bool(ch) and base is not None, None)
        return node


class AnimError_(AnimImportError):
    pass


def load_scene(path, take=None):
    """the file's nodes for one take / clip / animation (the converter's AI.Scene, or a GltfScene)"""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in ('.gltf', '.glb'):
            return GltfScene(path, take)
        return AI.load(path, take)
    except AI.AnimError as e:
        raise AnimImportError(str(e))


# ---------------------------------------------------------------- the file's skeleton and clips
class Rig:
    """what of a model file can move: its nodes (rest, parents), its clips, the bones it needs"""

    def __init__(self, msc):
        self.path = msc.path
        self.binds = dict(getattr(msc, 'binds', {}) or {})
        first = load_scene(self.path)
        self.fmt = first.fmt
        takes = list(first.takes or [])
        self.dae_all = not takes                  # a COLLADA without clips: its animations as one
        self.clips = takes or ['Animation']
        self.nodes = first.nodes
        self.scenes = {self.clips[0]: first}
        self.notes = list(first.notes)
        animated = set()
        for c in self.clips:
            sc = self.scene(c)
            animated |= {k for k, n in sc.nodes.items() if n.animated}
        self.animated = animated
        joints = set()
        for m in msc.meshes:
            if m.skin is not None:
                joints |= set(m.skin[0])
        self.joints = joints
        moving = set()
        for nid in animated:
            moving |= {nid} | set(self.descendants(nid))
        mesh_nodes = {m.node for m in msc.meshes if m.node in moving and m.skin is None}
        want = animated | joints | mesh_nodes
        keep = set()
        for nid in want:
            x = nid
            while x is not None and x in self.nodes and x not in keep:
                keep.add(x)
                x = self.nodes[x].parent
        self.order = [n for n in self._preorder() if n in keep]
        if not self.order:
            raise AnimImportError('nothing in %s moves' % os.path.basename(self.path))

    def _preorder(self):
        kids = {}
        for k, n in self.nodes.items():
            kids.setdefault(n.parent if n.parent in self.nodes else None, []).append(k)
        out = []

        def walk(p):
            for k in kids.get(p, []):
                out.append(k)
                walk(k)
        walk(None)
        return out

    def descendants(self, nid):
        out = []
        for k, n in self.nodes.items():
            x = n.parent
            while x is not None and x in self.nodes:
                if x == nid:
                    out.append(k)
                    break
                x = self.nodes[x].parent
        return out

    def scene(self, clip):
        if clip not in self.scenes:
            self.scenes[clip] = load_scene(self.path, None if self.dae_all else clip)
        return self.scenes[clip]

    def name(self, nid):
        n = self.nodes[nid]
        return n.names[0] if n.names else str(nid)

    def rest_world(self, nid, bind=True):
        """the node's world in the file at rest (bind: the skin's bind pose where the file gives one)"""
        if bind and nid in self.binds:
            return self.binds[nid]
        n = self.nodes[nid]
        loc = n.rest
        return loc if n.parent not in self.nodes else self.rest_world(n.parent, bind) @ loc


def read(msc):
    """the model's Rig, or None (nothing animated: a still import); AnimImportError: unreadable"""
    if msc.path is None or os.path.splitext(msc.path)[1].lower() not in ('.fbx', '.dae', '.gltf', '.glb'):
        return None
    try:
        return Rig(msc)
    except AnimImportError as e:
        if re.search(r'no animation|has no keys|no channel|no animation channels|moves no node', str(e)):
            return None
        raise


# ---------------------------------------------------------------- the part's skeleton
def euler_of(r):
    """(x, y, z) radians of a rotation matrix R = Rz Ry Rx (the VBN's order)"""
    sy = -r[2, 0]
    sy = max(-1.0, min(1.0, sy))
    ry = math.asin(sy)
    if abs(sy) < 0.999999:
        rx = math.atan2(r[2, 1], r[2, 2])
        rz = math.atan2(r[1, 0], r[0, 0])
    else:
        rx = math.atan2(-r[1, 2], r[1, 1])
        rz = 0.0
    return rx, ry, rz


def bone_of_local(name, parent, m):
    """an FM.Bone from a 4x4 local (translation, rotation, per-axis scale; a mirror on x)"""
    lin = m[:3, :3]
    s = np.linalg.norm(lin, axis=0)
    s = np.where(s > 1e-12, s, 1e-12)
    if np.linalg.det(lin) < 0:
        s[0] = -s[0]
    r = AI.polar(lin / s[None, :])
    return FM.Bone(name, parent, FM.bone_hash(name), 0, [float(v) for v in m[:3, 3]], list(euler_of(r)),
                   [float(v) for v in s])


def _unique_names(names):
    out, seen = [], set()
    for n in names:
        b = re.sub(r'[^\x20-\x7e]', '_', n)[:60] or 'bone'
        c, k = b, 2
        while c in seen or FM.bone_hash(c) in {FM.bone_hash(x) for x in seen}:
            c = '%s_%d' % (b[:56], k)
            k += 1
        seen.add(c)
        out.append(c)
    return out


def similarity(m):
    """(scale, rotation 3x3, translation) of a 4x4 that turns, moves and scales evenly; AnimImportError if not"""
    lin = np.asarray(m, dtype=np.float64)[:3, :3]
    d = np.linalg.det(lin)
    if d <= 1e-12:
        raise AnimImportError('an animated model can\'t be mirrored or flattened')
    s = d ** (1.0 / 3.0)
    r = lin / s
    if np.abs(r @ r.T - np.eye(3)).max() > 1e-4:
        raise AnimImportError('an animated model scales evenly (the same in x, y and z)')
    return s, r, np.asarray(m, dtype=np.float64)[:3, 3]


class Built:
    """the part's skeleton and its clips, built from a Rig and the import's options"""

    def __init__(self, rig, imp, root_name):
        """imp: the import's 4x4 (its scale, turn and move, and the file's up axis: a similarity)"""
        self.rig = rig
        self.scale, r, t = similarity(imp)
        self.imp = np.asarray(imp, dtype=np.float64)
        root = np.eye(4)
        root[:3, :3], root[:3, 3] = r, t
        names = _unique_names([root_name] + [rig.name(n) for n in rig.order])
        if len(names) > MAX_BONES:
            raise AnimImportError('%d bones: a part holds %d at most' % (len(names), MAX_BONES))
        self.index = {nid: k + 1 for k, nid in enumerate(rig.order)}
        s = self.scale
        bones = [bone_of_local(names[0], -1, root)]
        for k, nid in enumerate(rig.order):
            n = rig.nodes[nid]
            par = self.index.get(n.parent, 0)
            w = rig.rest_world(nid)
            loc = w if par == 0 else np.linalg.solve(rig.rest_world(n.parent), w)
            if par == 0 and n.parent in rig.nodes:            # a parent that isn't a bone: its world
                loc = w
            g = loc.copy()
            g[:3, 3] *= s
            bones.append(bone_of_local(names[k + 1], par, g))
        self.bones = bones
        self.vbn = FM.vbn_write(bones)
        self.bones = FM.vbn_read(self.vbn)                    # as the game reads them (float32)
        self.worlds = FM.bone_worlds(self.bones)

    def game_world_rest(self, nid, bind=False):
        """the game's world of a node at rest (its place chain: bind False, as the meshes were placed)"""
        w = self.rig.rest_world(nid, bind)
        out = self.imp @ w
        out[:3, :3] /= self.scale
        return out

    def clip(self, name):
        """{'once', 'loop', 'frames', 'closed', 'locals'} of a clip (once / loop: .omo bytes; None when it moves
        nothing)"""
        sc = self.rig.scene(name)
        t0, t1 = sc.span
        n = int(round((t1 - t0) * FPS)) + 1
        if n < 1 or n > KF.MAX_FRAMES - 1:
            raise AnimImportError('clip %s: %d frames (an .omo holds 1 to %d)' % (name, n, KF.MAX_FRAMES - 1))
        times = t0 + np.arange(n) / FPS
        locs = {}
        for nid in self.rig.order:
            node = sc.nodes.get(nid)
            k = self.index[nid]
            if node is None:
                continue
            loc = node.local(times)
            if self.bones[k].parent == 0 and node.parent in self.rig.nodes:
                loc = self.rig.rest_world(node.parent, False)[None] @ loc
            loc = loc.copy()
            loc[:, :3, 3] *= self.scale
            rest = self.bones[k].local()
            if np.abs(loc - rest[None]).max() > TOL:
                locs[k] = loc
        if not locs:
            return None
        ks = sorted(locs)
        closed = all(np.abs(locs[k][-1] - locs[k][0]).max() <= max(TOL, 1e-5 * float(np.abs(locs[k][:, :3, 3]).max()))
                     for k in ks)
        once = self._omo(n, {k: locs[k] for k in ks})
        loop = once if closed or n == 1 else self._omo(n + 1, {k: np.concatenate([locs[k], locs[k][:1]]) for k in ks})
        return {'once': once, 'loop': loop, 'frames': n, 'closed': bool(closed), 'locals': locs}

    def _omo(self, n, locs):
        nodes = [(self.bones[k].hash, AI.decompose(locs[k])) for k in sorted(locs)]
        return AI._omo(KF.HEAD, n, nodes)


# ---------------------------------------------------------------- moving a part with its skeleton
def scale_omo(data, k):
    """the .omo with every position track times k (its constants: the keys stay as they are)"""
    o = O.Omo(data)
    for node in o.nodes:
        f, _h, c, _keys = node
        if f & O.POS:
            t = (f >> 16) & 255
            nf = 6 if t == 8 else 3 if t == 32 else 0
            if nf:
                vals = struct.unpack('>%df' % nf, c[:4 * nf])
                node[2] = struct.pack('>%df' % nf, *[v * k for v in vals]) + c[4 * nf:]
    return o.encode()


def transform_rig(part, m):
    """the part (on its imported skeleton) moved / turned / scaled evenly by m (world): its root bone's rest, its bones'
    positions and its clips' position tracks by the scale, its still and skinned vertices by m, the vertices on bones by
    the scale. Its bound collisions are the editor's to place again (scene.bind)"""
    k, r, t = similarity(m)
    bones = part.bones()
    rl = bones[0].local()
    nl = np.eye(4)
    nl[:3, :3] = r @ rl[:3, :3]
    nl[:3, 3] = k * (r @ rl[:3, 3]) + t
    nb = bone_of_local(bones[0].name, -1, nl)
    nb.hash, nb.type = bones[0].hash, bones[0].type
    out = [nb]
    for b in bones[1:]:
        b2 = FM.Bone(b.name, b.parent, b.hash, b.type, [v * k for v in b.pos], b.rot, b.scl)
        out.append(b2)
    part.files['model.vbn'] = FM.vbn_write(out)
    data = part.files['model.nud']
    lay = FM.nud_layout(FM.unpack(data)[0])
    on_bone = {mi for mi, (_o, _n, bind, bone, _p) in enumerate(lay) if bind == 8 and bone >= 0}
    rest = set(range(len(lay))) - on_bone
    if rest:
        data = FM.nud_transform(data, m, meshes=rest)
    if on_bone and abs(k - 1.0) > 1e-12:
        data = FM.nud_transform(data, np.diag([k, k, k, 1.0]), meshes=on_bone)
    part.files['model.nud'] = data
    cs = part.clipset
    if abs(k - 1.0) > 1e-12:
        for c in cs['clips'].values():
            for key in ('once', 'loop'):
                if c.get(key):
                    c[key] = scale_omo(c[key], k)
        for n in list(part.anims):
            if n.lower().endswith('.omo'):
                part.anims[n] = scale_omo(part.anims[n], k)
        cs['scale'] = cs.get('scale', 1.0) * k


# ---------------------------------------------------------------- the clips of a part
def is_rig(part):
    return getattr(part, 'clipset', None) is not None


def write(part):
    """the part's animation folder: the chosen clip as `<folder>.omo` (its Loop / Once version), nothing else"""
    cs = part.clipset
    c = cs['clips'].get(cs.get('clip'))
    part.anims = {n: b for n, b in part.anims.items() if not n.lower().endswith(('.omo', '.pac'))}
    if c is not None:
        data = c['loop'] if cs.get('loop', True) else c['once']
        if data:
            part.anims[KF.omo_name(part)] = data


def mode(part):
    """'loop' / 'once' of a part's clips (None: not a part with clips)"""
    if not is_rig(part):
        return None
    return 'loop' if part.clipset.get('loop', True) else 'once'


def play(part):
    """the play settings the `_tag_ANM` point is written from (keyframes' fields: mode, start, number)"""
    if part.keyed:
        return part.keys
    if is_rig(part):
        cs = part.clipset
        cs.setdefault('start', {})
        return {'mode': mode(part), 'start': cs['start'], 'number': cs.get('number'), '_cs': cs}
    return None


def folder_clips(part):
    """(1.13) a part whose folder has several .omo as clips (Take parts / a stage's own): kind 'folder', the clip the
    game plays now chosen"""
    om = sorted(n for n in part.anims if n.lower().endswith('.omo'))
    clips = {}
    for n in om:
        try:
            fr = O.Omo(part.anims[n]).frames
        except Exception:      # noqa: BLE001
            continue
        clips[n.rsplit('.', 1)[0]] = {'once': part.anims[n], 'loop': part.anims[n], 'frames': fr, 'closed': True}
    ch = game_choice(om)
    return {'kind': 'folder', 'clips': clips, 'clip': ch.rsplit('.', 1)[0] if ch else None, 'loop': True,
            'source': 'its animation folder', 'root': None, 'scale': 1.0}


# ---------------------------------------------------------------- saved in the project's notes
def to_json(cs):
    out = {k: v for k, v in cs.items() if k != 'clips'}
    out['clips'] = {n: {'once': base64.b64encode(c['once']).decode() if c.get('once') else None,
                        'loop': base64.b64encode(c['loop']).decode() if c.get('loop') and c['loop'] is not c['once']
                        else None,
                        'frames': int(c.get('frames', 0)), 'closed': bool(c.get('closed'))}
                    for n, c in cs['clips'].items()}
    return out


def from_json(d):
    if not isinstance(d, dict) or not isinstance(d.get('clips'), dict):
        return None
    out = {k: copy.deepcopy(v) for k, v in d.items() if k != 'clips'}
    out['clips'] = {}
    for n, c in d['clips'].items():
        try:
            once = base64.b64decode(c['once']) if c.get('once') else None
            loop = base64.b64decode(c['loop']) if c.get('loop') else once
        except (ValueError, TypeError, KeyError):
            continue
        out['clips'][str(n)] = {'once': once, 'loop': loop, 'frames': int(c.get('frames', 0) or 0),
                                'closed': bool(c.get('closed'))}
    out['loop'] = bool(out.get('loop', True))
    if out.get('clip') not in out['clips']:
        out['clip'] = next(iter(out['clips']), None)
    return out
