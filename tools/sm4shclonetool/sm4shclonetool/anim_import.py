"""(2.1) Animations from FBX (binary or ASCII, 7.x) and COLLADA (.dae) files, turned into a fighter's .omo files: the
main animation and its part animations (hands, props, swing bones), split across the fighter's motion packs the way
its own motions are.

Reading a file gives every node's local transform at the game's 60 frames a second, keyed by name:
  - FBX: GlobalSettings (up / front / coord axis, UnitScaleFactor, TimeMode / CustomFrameRate), the node property
    templates, each Model's Lcl Translation / Rotation / Scaling with its RotationOrder, PreRotation / PostRotation,
    rotation / scaling pivots and offsets (local = T Roff Rp Rpre R Rpost^-1 Rp^-1 Soff Sp S Sp^-1); the animation
    stacks (takes: chosen by name, the first by default), the curves of the stack's first layer (constant, linear and
    cubic keys: Bezier from the keys' slopes and weights, TCB from tension / continuity / bias); the stack's
    LocalStart / LocalStop; the bind pose (Pose "BindPose") when it has every bone;
  - COLLADA: asset up_axis / unit, the visual scene's nodes (matrix / translate / rotate / scale elements in order;
    joints by name, sid or id), library_animations (nested animations too) with channels on a whole element or a part of
    it (".X", ".ANGLE", "(i)", "(r)(c)"), LINEAR / STEP / BEZIER / HERMITE keys; animation clips (by name or id, the
    first by default: its instanced animations and its start / end); the skins' bind matrices.
Mapping onto the fighter's skeleton (model/body/c00/model.vbn): bones by name. The file's convention is found from its
rest pose (its static node transforms, or its bind pose): for each bone the file's world rotation is compared with the
fighter's rest, over the 24 axis-aligned bone-axis corrections K (the game's own axes; Blender's 90 degrees about Z,
game (x, y, z) = file (y, -x, z); ...): file world = A * game world (positions in the file's units) * K, A being the
scene's own axes / unit scale / placement (Y-up, Z-up, mirrored ...), fitted. The correction whose bones agree is used
(reported with the rest-pose error left); none: refused. Each frame then: game world = A^-1 file world K^-1, the game's
locals from the fighter's own parents (bones the file doesn't have hold their rest pose).
"""
import math
import os
import re
import struct
import xml.etree.ElementTree as ET

import numpy as np

from . import _paths  # noqa: F401

FPS = 60.0
TICKS = 46186158000                     # FBX time units a second
SCENE_EXTS = ('.fbx', '.dae')
ANIM_TYPES = [('Animations (OMO, FBX, COLLADA)', '*.omo *.fbx *.dae'), ('OMO (Smash 4)', '*.omo'), ('FBX', '*.fbx'),
              ('COLLADA', '*.dae'), ('all files', '*.*')]
REST_TOL = 1e-4                         # a bone "moved" when its local matrix leaves the rest pose by more
MAX_FRAMES = 0xFFFF
AUTO_PARTS = ('moved', 'all', 'none')
FBX_FPS = {0: 30.0, 1: 120.0, 2: 100.0, 3: 60.0, 4: 50.0, 5: 48.0, 6: 30.0, 7: 30.0, 8: 29.97, 9: 29.97, 10: 25.0,
           11: 24.0, 12: 1000.0, 13: 23.976, 15: 96.0, 16: 72.0, 17: 59.94, 18: 119.88}
FBX_ORDER = {0: 'XYZ', 1: 'XZY', 2: 'YZX', 3: 'YXZ', 4: 'ZXY', 5: 'ZYX', 6: 'XYZ'}
BLENDER_K = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])      # file local = K^-1 game local K


class AnimError(Exception):
    pass


def is_scene(path):
    return os.path.splitext(str(path))[1].lower() in SCENE_EXTS


# ---------------------------------------------------------------- matrices (numpy, column vectors)
def _axis_rot(axis, deg):
    a = np.radians(np.asarray(deg, dtype=np.float64))
    c, s = np.cos(a), np.sin(a)
    z, o = np.zeros_like(a), np.ones_like(a)
    m = {'X': [[o, z, z], [z, c, -s], [z, s, c]], 'Y': [[c, z, s], [z, o, z], [-s, z, c]],
         'Z': [[c, -s, z], [s, c, z], [z, z, o]]}[axis]
    return np.moveaxis(np.array(m), (0, 1), (-2, -1))


def euler(deg, order='XYZ'):
    """[..., 3] angles in degrees (x, y, z) -> [..., 3, 3]; order: the axes in the order they apply (XYZ: Rz Ry Rx)"""
    deg = np.asarray(deg, dtype=np.float64)
    r = None
    for ax in order:
        m = _axis_rot(ax, deg[..., 'XYZ'.index(ax)])
        r = m if r is None else m @ r
    return r


def axis_angle(axis, deg):
    """[F, 3] axes, [F] angles (degrees) -> [F, 3, 3]"""
    ax = np.asarray(axis, dtype=np.float64)
    n = np.linalg.norm(ax, axis=-1, keepdims=True)
    ax = np.where(n > 0, ax / np.where(n > 0, n, 1), [0.0, 0.0, 1.0])
    a = np.radians(np.asarray(deg, dtype=np.float64))
    c, s, t = np.cos(a), np.sin(a), 1 - np.cos(a)
    x, y, z = ax[..., 0], ax[..., 1], ax[..., 2]
    m = [[t * x * x + c, t * x * y - s * z, t * x * z + s * y], [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
         [t * x * z - s * y, t * y * z + s * x, t * z * z + c]]
    return np.moveaxis(np.array(m), (0, 1), (-2, -1))


def affine(lin, t):
    lin = np.asarray(lin, dtype=np.float64)
    m = np.zeros(lin.shape[:-2] + (4, 4))
    m[..., :3, :3] = lin
    m[..., :3, 3] = t
    m[..., 3, 3] = 1.0
    return m


def translation(t):
    t = np.asarray(t, dtype=np.float64)
    return affine(np.broadcast_to(np.eye(3), t.shape[:-1] + (3, 3)), t)


def scaling(s):
    s = np.asarray(s, dtype=np.float64)
    lin = np.zeros(s.shape[:-1] + (3, 3))
    for i in range(3):
        lin[..., i, i] = s[..., i]
    return affine(lin, np.zeros(s.shape))


def polar(m):
    """the rotation nearest to m (3x3)"""
    u, _s, vt = np.linalg.svd(m)
    r = u @ vt
    if np.linalg.det(r) < 0:
        u[:, -1] *= -1
        r = u @ vt
    return r


def mat_quat(r):
    """[F, 3, 3] rotations -> [F, 4] quaternions x y z w, w >= 0"""
    r = np.asarray(r, dtype=np.float64)
    q = np.zeros((len(r), 4))
    t = r[:, 0, 0] + r[:, 1, 1] + r[:, 2, 2]
    c0 = t > 0
    c1 = ~c0 & (r[:, 0, 0] > r[:, 1, 1]) & (r[:, 0, 0] > r[:, 2, 2])
    c2 = ~c0 & ~c1 & (r[:, 1, 1] > r[:, 2, 2])
    c3 = ~(c0 | c1 | c2)
    if c0.any():
        m = r[c0]
        s = np.sqrt(t[c0] + 1.0) * 2
        q[c0] = np.stack([(m[:, 2, 1] - m[:, 1, 2]) / s, (m[:, 0, 2] - m[:, 2, 0]) / s, (m[:, 1, 0] - m[:, 0, 1]) / s,
                          0.25 * s], 1)
    if c1.any():
        m = r[c1]
        s = np.sqrt(np.maximum(1.0 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1e-300)) * 2
        q[c1] = np.stack([0.25 * s, (m[:, 0, 1] + m[:, 1, 0]) / s, (m[:, 0, 2] + m[:, 2, 0]) / s,
                          (m[:, 2, 1] - m[:, 1, 2]) / s], 1)
    if c2.any():
        m = r[c2]
        s = np.sqrt(np.maximum(1.0 + m[:, 1, 1] - m[:, 0, 0] - m[:, 2, 2], 1e-300)) * 2
        q[c2] = np.stack([(m[:, 0, 1] + m[:, 1, 0]) / s, 0.25 * s, (m[:, 1, 2] + m[:, 2, 1]) / s,
                          (m[:, 0, 2] - m[:, 2, 0]) / s], 1)
    if c3.any():
        m = r[c3]
        s = np.sqrt(np.maximum(1.0 + m[:, 2, 2] - m[:, 0, 0] - m[:, 1, 1], 1e-300)) * 2
        q[c3] = np.stack([(m[:, 0, 2] + m[:, 2, 0]) / s, (m[:, 1, 2] + m[:, 2, 1]) / s, 0.25 * s,
                          (m[:, 1, 0] - m[:, 0, 1]) / s], 1)
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    q[q[:, 3] < 0] *= -1
    return q


def decompose(m):
    """[F, 4, 4] -> (translation [F, 3], quaternion [F, 4], scale [F, 3]); a mirrored matrix gets a negative x scale"""
    lin = m[:, :3, :3]
    s = np.linalg.norm(lin, axis=1)
    s = np.where(s > 1e-12, s, 1e-12)
    s[np.linalg.det(lin) < 0, 0] *= -1
    r = lin / s[:, None, :]
    u, _w, vt = np.linalg.svd(r)
    r = u @ vt
    return m[:, :3, 3].copy(), mat_quat(r), s


def compose(t, q, s):
    """(translation, quaternion x y z w, scale) [F, ...] -> [F, 4, 4]"""
    q = np.asarray(q, dtype=np.float64)
    x, y, z, w = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    r = np.moveaxis(np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                              [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]), (0, 1), (-2, -1))
    return affine(r * np.asarray(s, dtype=np.float64)[:, None, :], t)


def rotations24():
    """the 24 axis-aligned rotations, identity first, then Blender's bone roll"""
    out = []
    import itertools
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            m = np.zeros((3, 3))
            for i in range(3):
                m[i, perm[i]] = signs[i]
            if np.linalg.det(m) > 0:
                out.append(m)
    out.sort(key=lambda m: (not np.allclose(m, np.eye(3)), not np.allclose(m, BLENDER_K)))
    return out


def axis_name(v):
    i = int(np.argmax(np.abs(v)))
    return '%s%s' % ('+' if v[i] > 0 else '-', 'XYZ'[i]) if abs(v[i]) > 0.999 else '(%.2f, %.2f, %.2f)' % tuple(v)


def k_name(k):
    if np.allclose(k, np.eye(3)):
        return 'the game\'s own bone axes'
    if np.allclose(k, BLENDER_K):
        return 'Blender\'s bone axes (90 degrees about Z: game (x, y, z) = file (y, -x, z))'
    # file local = K^-1 game local K: the file's x / y / z axes in game axes
    cols = ['%s' % axis_name(k.T[:, j]) for j in range(3)]
    return 'bone axes rotated (file x, y, z = game %s)' % ', '.join(cols)


# ---------------------------------------------------------------- the fighter's skeleton and motion packs
class Skeleton:
    """model.vbn bones (names, parents, hashes, rest locals) and the fighter's motion packs' layout: [(stem, bone
    indexes, omo head)] main first (each pack's most common bone set of its animations, the vanilla split)"""

    def __init__(self, vbn, packs=(), label='the fighter'):
        self.label = label
        d = vbn
        if d[:4] not in (b'VBN ', b' NBV'):
            raise AnimError('%s: model.vbn is not a VBN file' % label)
        e = '<' if d[:4] == b' NBV' else '>'
        n = struct.unpack(e + 'I', d[8:12])[0]
        if 28 + 112 * n > len(d):
            raise AnimError('%s: model.vbn is cut short' % label)
        self.names, self.parents, self.hashes = [], [], []
        for i in range(n):
            o = 28 + 76 * i
            self.names.append(d[o:o + 64].split(b'\0')[0].decode('latin1'))
            _t, p, h = struct.unpack(e + 'IiI', d[o + 64:o + 76])
            self.parents.append(p if 0 <= p < n and p != i else -1)
            self.hashes.append(h)
        v = np.array(struct.unpack(e + '%df' % (9 * n), d[28 + 76 * n:28 + 112 * n]), dtype=np.float64).reshape(n, 9)
        lin = euler(np.degrees(v[:, 3:6]), 'XYZ') * v[:, None, 6:9]
        self.rest = affine(lin, v[:, 0:3])
        self.index = {nm: i for i, nm in enumerate(self.names)}
        self.order = self._order()
        self.rest_world = np.zeros((n, 4, 4))
        for i in self.order:
            p = self.parents[i]
            self.rest_world[i] = self.rest[i] if p < 0 else self.rest_world[p] @ self.rest[i]
        by_hash = {h: i for i, h in enumerate(self.hashes)}
        self.parts = []
        for stem, entries in packs:
            sets, heads = {}, {}
            for _name, blob in entries:
                if blob[:4] != b'OMO ' or len(blob) < 0x20:
                    continue
                nc = struct.unpack('>H', blob[0x0E:0x10])[0]
                no = struct.unpack('>I', blob[0x14:0x18])[0]
                if no + 16 * nc > len(blob):
                    continue
                key = tuple(struct.unpack('>I', blob[no + 16 * k + 4:no + 16 * k + 8])[0] for k in range(nc))
                sets[key] = sets.get(key, 0) + 1
                heads[blob[4:0x0E]] = heads.get(blob[4:0x0E], 0) + 1
            if not sets:
                continue
            best = max(sets.items(), key=lambda kv: (kv[1], len(kv[0])))[0]
            bones = [by_hash[h] for h in best if h in by_hash]
            head = max(heads.items(), key=lambda kv: kv[1])[0]
            self.parts.append((stem, bones, head))
        self.parts.sort(key=lambda p: p[0] != 'main')
        if not self.parts or self.parts[0][0] != 'main':
            self.parts.insert(0, ('main', [], b'\x00\x01\x00\x03\x09\x18\x11\x06\x00\x00'))

    def _order(self):
        done, out = set(), []
        for i in range(len(self.names)):
            chain = []
            j = i
            while j >= 0 and j not in done:
                if j in chain:                       # a loop of parents: cut it
                    self.parents[chain[-1]] = -1
                    break
                chain.append(j)
                j = self.parents[j]
            for k in reversed(chain):
                done.add(k)
                out.append(k)
        return out


# ---------------------------------------------------------------- a read file
class Node:
    """a transform node of a file: names (to match the fighter's bones), its parent, its rest (static) local
    transform, its bind-pose world transform if the file has one, local(times) -> [F, 4, 4]"""

    def __init__(self, nid, names, parent, joint, rest, local, animated, bind=None):
        self.id, self.names, self.parent, self.joint = nid, names, parent, joint
        self.rest, self.local, self.animated, self.bind = rest, local, animated, bind


class Scene:
    def __init__(self):
        self.nodes = {}
        self.fmt = ''
        self.up = None              # the axis the file says is up ('+Y', '+Z', ...)
        self.unit = None            # the file's unit, in metres, if it says
        self.fps = FPS              # the file's frame rate
        self.takes = []
        self.take = None
        self.span = (0.0, 0.0)      # seconds
        self.notes = []

    def worlds(self, ids, times):
        """{node id: [F, 4, 4] world} of these nodes (and their ancestors)"""
        out = {}

        def w(i):
            if i not in out:
                n = self.nodes[i]
                loc = n.local(times)
                out[i] = loc if n.parent is None or n.parent not in self.nodes else w(n.parent) @ loc
            return out[i]
        for i in ids:
            w(i)
        return out

    def rest_worlds(self, ids, bind=False):
        out = {}

        def w(i):
            if i not in out:
                n = self.nodes[i]
                if bind and n.bind is not None:
                    out[i] = n.bind
                else:
                    out[i] = n.rest if n.parent is None or n.parent not in self.nodes else w(n.parent) @ n.rest
            return out[i]
        for i in ids:
            w(i)
        return out


# ---------------------------------------------------------------- FBX
def _s(x):
    return x.decode('latin-1') if isinstance(x, (bytes, bytearray)) else str(x)


def _obj_name(raw):
    s = _s(raw)
    if '\x00\x01' in s:
        return s.split('\x00\x01')[0]
    if '::' in s:
        return s.split('::', 1)[1]
    return s


_ATOK = re.compile(r'[ \t\r\n]*(?:(;[^\n]*)|"([^"]*)"|([A-Za-z_][\w|\-]*)[ \t]*:|\*(\d+)|'
                   r'([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)(?![\w.])|(\{)|(\})|(,)|([A-Za-z_][\w.\-|]*))')
_NUM = re.compile(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')


def _num(s):
    return int(s) if re.fullmatch(r'[-+]?\d+', s) else float(s)


def fbx_ascii(text):
    """(version, nodes) of an ASCII FBX: nodes as the binary reader gives them, (name, [props], [children])"""
    m = re.search(r';\s*FBX\s+(\d+)\.(\d+)\.(\d+)', text[:4096])
    ver = int(m.group(1)) * 1000 + int(m.group(2)) * 100 + int(m.group(3)) if m else 0
    pos = [0]

    def tok():
        while True:
            mt = _ATOK.match(text, pos[0])
            if not mt or mt.end() == pos[0]:
                rest = text[pos[0]:].strip()
                if not rest:
                    return None
                raise AnimError('ASCII FBX: can\'t read at character %d: %r' % (pos[0], rest[:30]))
            if mt.group(1) is not None:
                pos[0] = mt.end()
                continue
            return mt

    def peek():
        save = pos[0]
        t = tok()
        pos[0] = save
        return t

    def value(mt):
        if mt.group(2) is not None:
            return mt.group(2)
        if mt.group(4) is not None:
            return ('*', int(mt.group(4)))
        if mt.group(5) is not None:
            return _num(mt.group(5))
        if mt.group(9) is not None:
            return mt.group(9)
        raise AnimError('ASCII FBX: a value expected at character %d' % mt.start())

    def is_value(mt):
        return mt is not None and any(mt.group(k) is not None for k in (2, 4, 5, 9))

    def block(inner, depth):
        if depth > 64:
            raise AnimError('ASCII FBX: nested deeper than 64')
        out = []
        while True:
            mt = tok()
            if mt is None:
                if inner:
                    raise AnimError('ASCII FBX: a block is not closed')
                return out
            pos[0] = mt.end()
            if mt.group(7) is not None:
                if not inner:
                    raise AnimError('ASCII FBX: a "}" too many at character %d' % mt.start())
                return out
            if mt.group(3) is None:
                raise AnimError('ASCII FBX: a name expected at character %d' % mt.start())
            name, props, kids = mt.group(3), [], []
            nx = peek()
            if is_value(nx):
                pos[0] = nx.end()
                props.append(value(nx))
                while True:
                    nx = peek()
                    if nx is None or nx.group(8) is None:
                        break
                    pos[0] = nx.end()
                    nx = tok()
                    if not is_value(nx):
                        break
                    pos[0] = nx.end()
                    props.append(value(nx))
            nx = peek()
            if nx is not None and nx.group(6) is not None:
                pos[0] = nx.end()
                if props and isinstance(props[0], tuple):
                    am = re.compile(r'\s*a\s*:\s*([^}]*)\}').match(text, pos[0])
                    if not am:
                        raise AnimError('ASCII FBX: an array of %s is not "a: ..."' % name)
                    pos[0] = am.end()
                    vals = [v for v in am.group(1).replace('\n', ' ').split(',') if v.strip()]
                    props = [[_num(v.strip()) for v in vals]]
                else:
                    kids = block(True, depth + 1)
            out.append((name, props, kids))
    nodes = block(False, 0)
    if not ver:
        for hn in nodes:
            if hn[0] == 'FBXHeaderExtension':
                for k in hn[2]:
                    if k[0] == 'FBXVersion' and k[1]:
                        ver = int(k[1][0])
    return ver, nodes


def _find(nodes, name):
    return [n for n in nodes if n[0] == name]


def _props70(node):
    out = {}
    if node is None:
        return out
    for p70 in _find(node[2], 'Properties70'):
        for p in p70[2]:
            if p[0] == 'P' and p[1]:
                out[_s(p[1][0])] = list(p[1][4:])
    return out


def _vec(props, key, default):
    v = props.get(key)
    if not v or len(v) < 3:
        return np.array(default, dtype=np.float64)
    return np.array([float(x) for x in v[:3]], dtype=np.float64)


def _scalar(props, key, default):
    v = props.get(key)
    try:
        return v[0] if v else default
    except (TypeError, IndexError):
        return default


class FbxCurve:
    """an AnimationCurve: keys (seconds, values) and their attributes (interpolation, slopes, weights)"""

    def __init__(self, node, ascii_):
        d = {k[0]: k[1] for k in node[2]}

        def arr(name):
            v = d.get(name)
            return v[0] if v and isinstance(v[0], list) else (v or [])
        t = arr('KeyTime')
        vals = arr('KeyValueFloat') or arr('KeyValueDouble')
        if len(t) != len(vals):
            raise AnimError('FBX: a curve has %d key times and %d values' % (len(t), len(vals)))
        self.t = np.array(t, dtype=np.float64) / TICKS
        self.v = np.array(vals, dtype=np.float64)
        self.default = float(d['Default'][0]) if d.get('Default') else (self.v[0] if len(self.v) else 0.0)
        flags = [int(x) for x in arr('KeyAttrFlags')] or [4]
        data = list(arr('KeyAttrDataFloat'))
        refs = [int(x) for x in arr('KeyAttrRefCount')] or [len(self.t)]
        n = len(self.t)
        idx = []
        for a, c in enumerate(refs):
            idx += [a] * c
        idx = (idx + [len(flags) - 1] * n)[:n]
        idx = [min(i, len(flags) - 1) for i in idx]
        self.flags = np.array([flags[i] for i in idx], dtype=np.int64)
        data += [0.0] * (4 * len(flags) - len(data))
        self.rs = np.array([float(data[4 * i]) for i in idx])
        self.ls = np.array([float(data[4 * i + 1]) for i in idx])
        wb = []
        for i in idx:
            x = data[4 * i + 2]
            if isinstance(x, int) or (float(x) == int(float(x)) and abs(float(x)) >= 1):
                wb.append(int(x) & 0xFFFFFFFF)
            else:
                wb.append(struct.unpack('<I', struct.pack('<f', float(x)))[0])
        wb = np.array(wb, dtype=np.int64)
        self.wr = np.where(self.flags & 0x01000000, (wb & 0xFFFF) / 9999.0, 1 / 3.0)
        self.wl = np.where(self.flags & 0x02000000, ((wb >> 16) & 0xFFFF) / 9999.0, 1 / 3.0)
        self.tcb = np.array([[float(data[4 * i + k]) for k in range(3)] for i in idx]).reshape(-1, 3)
        _ = ascii_
        if n and np.any(np.diff(self.t) < 0):
            raise AnimError('FBX: a curve\'s key times go backwards')
        self.kinds = sorted({('constant' if f & 2 else 'cubic' if f & 8 else 'linear')
                             for f in self.flags[:max(n - 1, 0)]})

    def slopes(self):
        """(right slope, next key's left slope) of each key: TCB keys get Kochanek-Bartels tangents"""
        rs, ls = self.rs.copy(), self.ls.copy()
        n = len(self.t)
        for i in np.nonzero((self.flags & 0x200) != 0)[0]:
            ten, con, bia = self.tcb[i]
            for j, side in ((i, 'r'), (i + 1, 'l')):
                if j <= 0 or j >= n - 1:
                    d = (self.v[min(j + 1, n - 1)] - self.v[max(j - 1, 0)]) / max(
                        self.t[min(j + 1, n - 1)] - self.t[max(j - 1, 0)], 1e-12)
                else:
                    d0 = (self.v[j] - self.v[j - 1]) / max(self.t[j] - self.t[j - 1], 1e-12)
                    d1 = (self.v[j + 1] - self.v[j]) / max(self.t[j + 1] - self.t[j], 1e-12)
                    if side == 'r':
                        d = (1 - ten) * ((1 + bia) * (1 - con) * d0 + (1 - bia) * (1 + con) * d1) / 2
                    else:
                        d = (1 - ten) * ((1 + bia) * (1 + con) * d0 + (1 - bia) * (1 - con) * d1) / 2
                if side == 'r':
                    rs[i] = d
                else:
                    ls[i] = d
        return rs, ls

    def __call__(self, times):
        t, v = self.t, self.v
        times = np.asarray(times, dtype=np.float64)
        if len(t) == 0:
            return np.full(times.shape, self.default)
        if len(t) == 1:
            return np.full(times.shape, v[0])
        i = np.clip(np.searchsorted(t, times, side='right') - 1, 0, len(t) - 2)
        t0, t1, v0, v1 = t[i], t[i + 1], v[i], v[i + 1]
        dt = np.maximum(t1 - t0, 1e-12)
        u = np.clip((times - t0) / dt, 0.0, 1.0)
        f = self.flags[i]
        out = v0 + (v1 - v0) * u
        const = (f & 2) != 0
        out = np.where(const, np.where((f & 0x100) != 0, v1, v0), out)
        cub = ((f & 8) != 0) & ~const
        if cub.any():
            rs, ls = self.slopes()
            wr, wl = self.wr[i], self.wl[i]
            x1, x2 = wr, 1 - wl
            y1, y2 = v0 + rs[i] * wr * dt, v1 - ls[i] * wl * dt
            lo, hi = np.zeros_like(u), np.ones_like(u)
            for _k in range(48):                       # x(s) = u, x monotonic for weights in [0, 1]
                s = (lo + hi) / 2
                x = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3
                lo, hi = np.where(x < u, s, lo), np.where(x < u, hi, s)
            s = (lo + hi) / 2
            y = (1 - s) ** 3 * v0 + 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3 * v1
            out = np.where(cub, y, out)
        out = np.where(times <= t[0], v[0], out)
        return np.where(times >= t[-1], v[-1], out)


def read_fbx(path, take=None):
    with open(path, 'rb') as f:
        head = f.read(32)
    if head[:20] == b'Kaydara FBX Binary  ':
        import fbx_bin
        try:
            ver, nodes = fbx_bin.load(path)
        except Exception as e:      # noqa: BLE001 (a malformed file: whatever the reader raised)
            raise AnimError('%s: not a readable binary FBX (%s)' % (os.path.basename(path), e))
        kind, asc = 'binary', False
    else:
        try:
            text = open(path, 'rb').read().decode('utf-8', 'replace')
        except OSError as e:
            raise AnimError(str(e))
        if 'Objects' not in text[:4000000] and 'FBXHeaderExtension' not in text[:100000]:
            raise AnimError('%s: neither a binary nor an ASCII FBX' % os.path.basename(path))
        ver, nodes = fbx_ascii(text)
        kind, asc = 'ASCII', True
    if ver and ver < 7000:
        raise AnimError('%s: FBX %d.%d: the importer reads FBX 7 (7.x binary or ASCII; export as FBX 7.4 or 7.5)'
                        % (os.path.basename(path), ver // 1000, ver % 1000 // 100))
    sc = Scene()
    sc.fmt = 'FBX %s %d' % (kind, ver)
    top = {}
    for n in nodes:
        top.setdefault(n[0], n)
    gs = _props70(top.get('GlobalSettings'))
    up, sign = int(_scalar(gs, 'UpAxis', 1)), int(_scalar(gs, 'UpAxisSign', 1))
    sc.up = '%s%s' % ('+' if sign >= 0 else '-', 'XYZ'[up if 0 <= up < 3 else 1])
    sc.front = '%s%s' % ('+' if int(_scalar(gs, 'FrontAxisSign', 1)) >= 0 else '-',
                         'XYZ'[min(max(int(_scalar(gs, 'FrontAxis', 2)), 0), 2)])
    sc.unit = float(_scalar(gs, 'UnitScaleFactor', 1.0)) / 100.0
    tm = int(_scalar(gs, 'TimeMode', 0))
    sc.fps = float(_scalar(gs, 'CustomFrameRate', 30.0)) if tm == 14 else FBX_FPS.get(tm, 30.0)
    if sc.fps <= 0:
        sc.fps = 30.0
    tmpl = {}
    for ot in _find((top.get('Definitions') or ('', [], []))[2], 'ObjectType'):
        if ot[1] and _s(ot[1][0]) == 'Model':
            for pt in _find(ot[2], 'PropertyTemplate'):
                tmpl.update(_props70(pt))
    if 'Objects' not in top or 'Connections' not in top:
        raise AnimError('%s: no Objects / Connections (not an FBX 7 scene)' % os.path.basename(path))
    objs = [n for n in top['Objects'][2] if n[1]]
    byid = {n[1][0]: n for n in objs}
    kind_of = {i: n[0] for i, n in byid.items()}
    conns = [c[1] for c in top['Connections'][2] if c[0] == 'C' and len(c[1]) >= 3]
    models = {n[1][0]: n for n in objs if n[0] == 'Model'}
    parent, oo_children = {}, {}
    for c in conns:
        how, a, b = _s(c[0]), c[1], c[2]
        if how == 'OO':
            if a in models and b in models:
                parent[a] = b
            oo_children.setdefault(b, []).append(a)
    stacks = [n for n in objs if n[0] == 'AnimationStack']
    sc.takes = [_obj_name(n[1][1]) for n in stacks] if stacks else []
    if not stacks:
        raise AnimError('%s: no animation (no AnimationStack / take)' % os.path.basename(path))
    st = _pick(stacks, [[t] for t in sc.takes], take, path, 'take')
    sc.take = _obj_name(st[1][1])
    layers = [c for c in oo_children.get(st[1][0], []) if kind_of.get(c) == 'AnimationLayer']
    cnodes = set()
    for k, lay in enumerate(layers):
        cn = {c for c in oo_children.get(lay, []) if kind_of.get(c) == 'AnimationCurveNode'}
        if k == 0:
            cnodes = cn
        elif cn:
            sc.notes.append('take %s has %d animation layers: the first is read' % (sc.take, len(layers)))
            break
    if not layers:                     # some writers connect the curve nodes to the stack itself
        cnodes = {c for c in oo_children.get(st[1][0], []) if kind_of.get(c) == 'AnimationCurveNode'}
    chan, curves = {}, {}
    for c in conns:
        how, a, b = _s(c[0]), c[1], c[2]
        if how != 'OP' or len(c) < 4:
            continue
        if a in cnodes and b in models:
            prop = _s(c[3])
            chan.setdefault(b, {})['Lcl Scaling' if prop == 'Lcl Scale' else prop] = a     # (assimp writes "Lcl Scale")
        elif kind_of.get(a) == 'AnimationCurve' and b in cnodes:
            curves.setdefault(b, {})[_s(c[3])] = a
    sp = _props70(st)
    t0 = _scalar(sp, 'LocalStart', None)
    t1 = _scalar(sp, 'LocalStop', None)
    if t1 is None or (t0 is not None and float(t1) <= float(t0)):
        t0, t1 = _scalar(sp, 'ReferenceStart', None), _scalar(sp, 'ReferenceStop', None)
    curve_cache = {}

    def curve(cid):
        if cid not in curve_cache:
            curve_cache[cid] = FbxCurve(byid[cid], asc)
        return curve_cache[cid]
    kinds = set()
    allt = []
    for cn, axes in curves.items():
        for cid in axes.values():
            cv = curve(cid)
            kinds |= set(cv.kinds)
            if len(cv.t):
                allt += [cv.t[0], cv.t[-1]]
    if t1 is None or t0 is None or float(t1) <= float(t0):
        if not allt:
            raise AnimError('%s: take %s has no keys' % (os.path.basename(path), sc.take))
        sc.span = (min(allt), max(allt))
    else:
        sc.span = (float(t0) / TICKS, float(t1) / TICKS)
    sc.key_kinds = sorted(kinds)
    binds = {}
    for n in objs:
        if n[0] == 'Pose' and len(n[1]) > 2 and _s(n[1][2]) == 'BindPose':
            for pn in _find(n[2], 'PoseNode'):
                d = {k[0]: k[1] for k in pn[2]}
                if d.get('Node') and d.get('Matrix') and isinstance(d['Matrix'][0], list) and len(d['Matrix'][0]) == 16:
                    binds[d['Node'][0]] = np.array(d['Matrix'][0], dtype=np.float64).reshape(4, 4).T
    inherit = set()
    for mid, m in models.items():
        p = dict(tmpl)
        p.update(_props70(m))
        name = _obj_name(m[1][1])
        typ = _s(m[1][2]) if len(m[1]) > 2 else ''
        it = int(_scalar(p, 'InheritType', 1))
        if it != 1:
            inherit.add(name)
        ch = {}
        for prop, cn in chan.get(mid, {}).items():
            cnp = _props70(byid[cn])
            ch[prop] = [(curve(curves[cn][ax]) if ax in curves.get(cn, {}) else
                         float(_scalar(cnp, ax, 0.0)) if ax in cnp else None) for ax in ('d|X', 'd|Y', 'd|Z')]
        node = _fbx_node(mid, name, typ, p, ch, binds.get(mid))
        node.parent = parent.get(mid)
        sc.nodes[mid] = node
    if inherit:
        sc.notes.append('InheritType other than RSrs on %d node(s) (%s): read as RSrs' % (
            len(inherit), ', '.join(sorted(inherit)[:4])))
    return sc


def _pick(objs, names, want, path, what):
    """the object named want (names: each object's names, first the one shown), the first when want is empty"""
    if want is None or want == '':
        return objs[0]
    for fold in (False, True):
        for o, ns in zip(objs, names):
            if any((n == want) if not fold else (n.lower() == str(want).lower()) for n in ns if n):
                return o
    raise AnimError('%s: no %s %r (the file has: %s)' % (os.path.basename(path), what, want,
                                                         ', '.join(ns[0] for ns in names) or 'none'))


def _fbx_node(mid, name, typ, p, ch, bind):
    order = FBX_ORDER.get(int(_scalar(p, 'RotationOrder', 0)), 'XYZ')
    base = {'Lcl Translation': _vec(p, 'Lcl Translation', (0, 0, 0)),
            'Lcl Rotation': _vec(p, 'Lcl Rotation', (0, 0, 0)), 'Lcl Scaling': _vec(p, 'Lcl Scaling', (1, 1, 1))}
    pre = euler(_vec(p, 'PreRotation', (0, 0, 0)), 'XYZ')
    post = euler(_vec(p, 'PostRotation', (0, 0, 0)), 'XYZ')
    roff, rp = _vec(p, 'RotationOffset', (0, 0, 0)), _vec(p, 'RotationPivot', (0, 0, 0))
    soff, spv = _vec(p, 'ScalingOffset', (0, 0, 0)), _vec(p, 'ScalingPivot', (0, 0, 0))

    def build(tr, ro, sc_):
        r = pre @ euler(ro, order) @ post.T
        m = translation(tr) @ translation(roff + rp) @ affine(r, np.zeros(tr.shape)) @ translation(soff + spv - rp)
        return m @ scaling(sc_) @ translation(-spv)

    def values(times, prop):
        out = np.tile(base[prop], (len(times), 1))
        for k, c in enumerate(ch.get(prop) or []):
            if callable(c):
                out[:, k] = c(times)
        return out

    def local(times):
        times = np.asarray(times, dtype=np.float64)
        return build(values(times, 'Lcl Translation'), values(times, 'Lcl Rotation'), values(times, 'Lcl Scaling'))
    rest = build(base['Lcl Translation'][None], base['Lcl Rotation'][None], base['Lcl Scaling'][None])[0]
    animated = any(callable(c) for v in ch.values() for c in v)
    return Node(mid, [name], None, typ in ('LimbNode', 'Limb', 'Root'), rest, local, animated, bind)


# ---------------------------------------------------------------- COLLADA
def _floats(text):
    return np.array([float(x) for x in (text or '').split()], dtype=np.float64)


def read_dae(path, take=None):
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as e:
        raise AnimError('%s: not a readable COLLADA file (%s)' % (os.path.basename(path), e))
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    if root.tag != 'COLLADA':
        raise AnimError('%s: not a COLLADA file (its root is <%s>)' % (os.path.basename(path), root.tag))
    sc = Scene()
    sc.fmt = 'COLLADA %s' % root.get('version', '')
    asset = root.find('asset')
    up = (asset.findtext('up_axis') if asset is not None else None) or 'Y_UP'
    sc.up = '+' + up.strip()[:1].upper()
    u = asset.find('unit') if asset is not None else None
    sc.unit = float(u.get('meter', '1')) if u is not None else None
    sc.front = None
    sources = {}
    for s in root.iter('source'):
        sid = s.get('id')
        fa, na = s.find('float_array'), s.find('Name_array')
        if na is None:
            na = s.find('IDREF_array')
        acc = s.find('technique_common/accessor')
        stride = int(acc.get('stride', '1')) if acc is not None else 1
        if fa is not None:
            sources[sid] = (_floats(fa.text), stride)
        elif na is not None:
            sources[sid] = ((na.text or '').split(), stride)
    # visual scene
    vs_lib = root.find('library_visual_scenes')
    if vs_lib is None or vs_lib.find('visual_scene') is None:
        raise AnimError('%s: no visual scene (no nodes)' % os.path.basename(path))
    want = root.find('scene/instance_visual_scene')
    vs = None
    if want is not None:
        vs = next((v for v in vs_lib.findall('visual_scene') if '#' + (v.get('id') or '') == want.get('url')), None)
    vs = vs if vs is not None else vs_lib.find('visual_scene')
    els = {}                           # node id -> [(kind, sid, values)]
    info = {}
    order = []

    def walk(el, parent, depth):
        if depth > 256:
            raise AnimError('%s: nodes nested deeper than 256' % os.path.basename(path))
        for n in el.findall('node'):
            nid = n.get('id') or '%s#%d' % (n.get('name') or n.get('sid') or 'node', len(order))
            tr = []
            for c in n:
                if c.tag in ('matrix', 'translate', 'rotate', 'scale', 'lookat', 'skew'):
                    tr.append((c.tag, c.get('sid'), _floats(c.text)))
            els[nid] = tr
            names = [x for x in (n.get('name'), n.get('sid'), n.get('id')) if x]
            info[nid] = (names, parent, n.get('type', 'NODE') == 'JOINT')
            order.append(nid)
            walk(n, nid, depth + 1)
    walk(vs, None, 0)
    # animations: channels per animation (nested ones with their parents)
    by_anim, all_ch = {}, []

    def anim(a, chain, depth):
        if depth > 64:
            raise AnimError('%s: animations nested deeper than 64' % os.path.basename(path))
        samplers = {s.get('id'): {i.get('semantic'): (i.get('source') or '').lstrip('#') for i in s.findall('input')}
                    for s in a.findall('sampler')}
        ids = chain + ([a.get('id')] if a.get('id') else [])
        for c in a.findall('channel'):
            smp = samplers.get((c.get('source') or '').lstrip('#'))
            if smp is None:
                continue
            ch = (c.get('target') or '', smp)
            all_ch.append(ch)
            for i in ids:
                by_anim.setdefault(i, []).append(ch)
        for sub in a.findall('animation'):
            anim(sub, ids, depth + 1)
    lib = root.find('library_animations')
    for a in (lib.findall('animation') if lib is not None else []):
        anim(a, [], 0)
    clips = root.findall('library_animation_clips/animation_clip')
    sc.takes = [c.get('name') or c.get('id') or 'clip' for c in clips]
    span = None
    if clips:
        cl = _pick(clips, [[c.get('name') or c.get('id') or 'clip', c.get('id')] for c in clips], take, path, 'clip')
        sc.take = cl.get('name') or cl.get('id')
        chans = []
        for ia in cl.findall('instance_animation'):
            chans += by_anim.get((ia.get('url') or '').lstrip('#'), [])
        if cl.get('start') is not None or cl.get('end') is not None:
            span = (float(cl.get('start') or 0), float(cl.get('end')) if cl.get('end') else None)
    else:
        if take:
            if take in by_anim:
                chans = by_anim[take]
                sc.take = take
            else:
                raise AnimError('%s: no animation clip %r (the file has none; animations: %s)' % (
                    os.path.basename(path), take, ', '.join(sorted(by_anim)[:8]) or 'none'))
        else:
            chans = all_ch
    if not chans:
        raise AnimError('%s: no animation channels%s' % (os.path.basename(path),
                                                          ' in clip %s' % sc.take if clips else ''))
    # channels -> (node, element sid, component indexes) with their samplers
    bound = {}
    by_sid = {}
    for nid in order:
        for k, (_kind, sid, _v) in enumerate(els[nid]):
            if sid:
                by_sid[(nid, sid)] = k
    alias = {}
    for nid in order:
        for nm in info[nid][0]:
            alias.setdefault(nm, nid)
    tmin, tmax = [], []
    kinds = set()
    for target, smp in chans:
        m = re.match(r'^([^/]+)/(?:.*/)?([^/.()]+)(?:\.(\w+)|((?:\(\d+\))+))?$', target)
        if not m:
            sc.notes.append('channel target %r not understood: skipped' % target)
            continue
        nid = m.group(1) if m.group(1) in els else alias.get(m.group(1))
        if nid is None or (nid, m.group(2)) not in by_sid:
            continue
        k = by_sid[(nid, m.group(2))]
        kind, _sid, v = els[nid][k]
        size = len(v)
        if m.group(3):
            mem = m.group(3).upper()
            comps = {'X': [0], 'Y': [1], 'Z': [2], 'ANGLE': [3], 'W': [3]}.get(mem)
            if kind == 'rotate' and mem in ('X', 'Y', 'Z'):
                comps = {'X': [0], 'Y': [1], 'Z': [2]}[mem]
            if comps is None:
                sc.notes.append('channel %s: member %s not read' % (target, mem))
                continue
        elif m.group(4):
            ix = [int(x) for x in re.findall(r'\((\d+)\)', m.group(4))]
            comps = [ix[0] * 4 + ix[1]] if len(ix) == 2 else [ix[0]]
        else:
            comps = list(range(size))
        if any(c >= size for c in comps):
            continue
        cv = _dae_channel(smp, sources, len(comps), path)
        if cv is None:
            continue
        kinds |= cv.kinds
        tmin.append(cv.t[0])
        tmax.append(cv.t[-1])
        bound.setdefault(nid, []).append((k, comps, cv))
    if not bound:
        raise AnimError('%s: no channel animates a node of the visual scene' % os.path.basename(path))
    sc.key_kinds = sorted(kinds)
    if span is None:
        span = (min(tmin), max(tmax))
    elif span[1] is None:
        span = (span[0], max(tmax))
    sc.span = span
    # skins: bind matrices (inverse) -> bind worlds
    binds = {}
    for skin in root.iter('skin'):
        jsrc = isrc = None
        for i in skin.findall('joints/input'):
            if i.get('semantic') == 'JOINT':
                jsrc = sources.get((i.get('source') or '').lstrip('#'))
            elif i.get('semantic') == 'INV_BIND_MATRIX':
                isrc = sources.get((i.get('source') or '').lstrip('#'))
        if not jsrc or not isrc or len(isrc[0]) < 16 * len(jsrc[0]):
            continue
        for j, nm in enumerate(jsrc[0]):
            nid = next((x for x in order if nm in info[x][0]), None)
            if nid is not None:
                try:
                    binds.setdefault(nid, np.linalg.inv(isrc[0][16 * j:16 * j + 16].reshape(4, 4)))
                except np.linalg.LinAlgError:
                    pass
    for nid in order:
        names, parent, joint = info[nid]
        sc.nodes[nid] = _dae_node(nid, names, parent, joint, els[nid], bound.get(nid, []), binds.get(nid))
    return sc


class DaeCurve:
    def __init__(self, t, out, interp, tin, tout, comps):
        self.t, self.out, self.interp, self.tin, self.tout, self.comps = t, out, interp, tin, tout, comps
        self.kinds = {x.lower() for x in interp[:max(len(t) - 1, 1)]}
        self._trs = None

    def __call__(self, times):
        """[F, comps]"""
        t, out = self.t, self.out
        times = np.asarray(times, dtype=np.float64)
        if len(t) == 1:
            return np.tile(out[0], (len(times), 1))
        i = np.clip(np.searchsorted(t, times, side='right') - 1, 0, len(t) - 2)
        t0, t1 = t[i], t[i + 1]
        dt = np.maximum(t1 - t0, 1e-12)
        u = np.clip((times - t0) / dt, 0.0, 1.0)[:, None]
        v0, v1 = out[i], out[i + 1]
        res = v0 + (v1 - v0) * u
        kind = np.array([self.interp[k] for k in i])
        step = kind == 'STEP'
        if self.comps == 16:                # a whole matrix: translation / scale lerped, rotation slerped between keys
            if self._trs is None:
                self._trs = decompose(out.reshape(-1, 4, 4))
            kt, kq, ks = self._trs
            q0, q1 = kq[i], kq[i + 1].copy()
            q1[(q0 * q1).sum(1) < 0] *= -1
            uu = np.where(step, 0.0, u[:, 0])
            dot = np.clip((q0 * q1).sum(1), -1.0, 1.0)
            th = np.arccos(dot)
            sn = np.sin(th)
            small = sn < 1e-9
            w0 = np.where(small, 1 - uu, np.sin((1 - uu) * th) / np.where(small, 1, sn))
            w1 = np.where(small, uu, np.sin(uu * th) / np.where(small, 1, sn))
            q = q0 * w0[:, None] + q1 * w1[:, None]
            q /= np.linalg.norm(q, axis=1, keepdims=True)
            m = compose(kt[i] + (kt[i + 1] - kt[i]) * uu[:, None], q, ks[i] + (ks[i + 1] - ks[i]) * uu[:, None])
            res = m.reshape(-1, 16)
            exact = (np.abs(u[:, 0]) < 1e-9) | step
            res = np.where(exact[:, None], v0, res)
            res = np.where((times <= t[0])[:, None], out[0], res)
            return np.where((times >= t[-1])[:, None], out[-1], res)
        res = np.where(step[:, None], v0, res)
        bez = (kind == 'BEZIER') | (kind == 'HERMITE')
        if bez.any() and self.tout is not None and self.tin is not None:
            c = self.comps
            for ci in range(c):
                to, ti = self.tout[i], self.tin[i + 1]
                if to.shape[1] == 2 * c:
                    x1, y1 = to[:, 2 * ci], to[:, 2 * ci + 1]
                    x2, y2 = ti[:, 2 * ci], ti[:, 2 * ci + 1]
                    herm = kind == 'HERMITE'
                    x1 = np.where(herm, t0 + x1 / 3, x1)
                    y1 = np.where(herm, v0[:, ci] + y1 / 3, y1)
                    x2 = np.where(herm, t1 - x2 / 3, x2)
                    y2 = np.where(herm, v1[:, ci] - y2 / 3, y2)
                else:
                    x1, x2 = t0 + dt / 3, t1 - dt / 3
                    y1, y2 = v0[:, ci] + to[:, ci] / 3, v1[:, ci] - ti[:, ci] / 3
                xs1, xs2 = (x1 - t0) / dt, (x2 - t0) / dt
                uu = u[:, 0]
                lo, hi = np.zeros_like(uu), np.ones_like(uu)
                for _k in range(48):
                    s = (lo + hi) / 2
                    x = 3 * (1 - s) ** 2 * s * xs1 + 3 * (1 - s) * s * s * xs2 + s ** 3
                    lo, hi = np.where(x < uu, s, lo), np.where(x < uu, hi, s)
                s = (lo + hi) / 2
                y = (1 - s) ** 3 * v0[:, ci] + 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3 * v1[:, ci]
                res[:, ci] = np.where(bez, y, res[:, ci])
        res = np.where((times <= t[0])[:, None], out[0], res)
        return np.where((times >= t[-1])[:, None], out[-1], res)


def _dae_channel(smp, sources, ncomp, path):
    ins = sources.get(smp.get('INPUT'))
    outs = sources.get(smp.get('OUTPUT'))
    if ins is None or outs is None or not len(ins[0]):
        return None
    t = np.asarray(ins[0], dtype=np.float64)
    n = len(t)
    vals = np.asarray(outs[0], dtype=np.float64)
    if len(vals) < n * ncomp:
        raise AnimError('%s: a channel has %d values for %d keys of %d' % (os.path.basename(path), len(vals), n, ncomp))
    out = vals[:n * ncomp].reshape(n, ncomp)
    ip = sources.get(smp.get('INTERPOLATION'))
    interp = [x.upper() for x in ip[0]] if ip else ['LINEAR'] * n
    interp = (interp + ['LINEAR'] * n)[:n]
    tans = []
    for sem in ('IN_TANGENT', 'OUT_TANGENT'):
        s = sources.get(smp.get(sem))
        if s is None or not len(s[0]):
            tans.append(None)
            continue
        a = np.asarray(s[0], dtype=np.float64)
        w = len(a) // n if n else 0
        tans.append(a[:n * w].reshape(n, w) if w in (ncomp, 2 * ncomp) else None)
    if np.any(np.diff(t) < 0):
        raise AnimError('%s: a channel\'s key times go backwards' % os.path.basename(path))
    return DaeCurve(t, out, interp, tans[0], tans[1], ncomp)


def _dae_element(kind, v):
    """[F, n] values of one transform element -> [F, 4, 4]"""
    if kind == 'matrix':
        return v.reshape(-1, 4, 4).copy()
    if kind == 'translate':
        return translation(v[:, :3])
    if kind == 'scale':
        return scaling(v[:, :3])
    if kind == 'rotate':
        return affine(axis_angle(v[:, :3], v[:, 3]), np.zeros((len(v), 3)))
    if kind == 'lookat':
        eye, at, up = v[:, 0:3], v[:, 3:6], v[:, 6:9]
        f = at - eye
        f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
        s = np.cross(f, up)
        s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12)
        u = np.cross(s, f)
        return affine(np.stack([s, u, -f], axis=2), eye)
    raise AnimError('COLLADA: a <%s> transform is not read' % kind)


def _dae_node(nid, names, parent, joint, els, chans, bind):
    def local(times):
        times = np.asarray(times, dtype=np.float64)
        m = np.broadcast_to(np.eye(4), (len(times), 4, 4)).copy()
        for k, (kind, _sid, v) in enumerate(els):
            if kind == 'skew':
                continue
            vals = np.tile(v, (len(times), 1))
            for ek, comps, cv in chans:
                if ek == k:
                    vals[:, comps] = cv(times)
            m = m @ _dae_element(kind, vals)
        return m
    rest = np.eye(4)
    for kind, _sid, v in els:
        if kind != 'skew':
            rest = rest @ _dae_element(kind, v[None])[0]
    return Node(nid, names, parent, joint, rest, local, bool(chans), bind)


def load(path, take=None):
    ext = os.path.splitext(path)[1].lower()
    if not os.path.isfile(path):
        raise AnimError('no animation file %s' % path)
    if ext == '.fbx':
        return read_fbx(path, take)
    if ext == '.dae':
        return read_dae(path, take)
    raise AnimError('%s: not an FBX or COLLADA file' % path)


# ---------------------------------------------------------------- the mapping onto the skeleton
def match_bones(scene, skel):
    """({fighter bone index: node id}, [file joints not in the skeleton])"""
    out, used = {}, set()
    low = {n.lower(): i for i, n in enumerate(skel.names)}
    for nid, node in scene.nodes.items():
        cand = None
        for nm in node.names:
            for c in (nm, re.split(r'[:|]', nm)[-1]):
                if c in skel.index:
                    cand = skel.index[c]
                    break
            if cand is not None:
                break
        if cand is None:
            for nm in node.names:
                for c in (nm, re.split(r'[:|]', nm)[-1]):
                    if c.lower() in low:
                        cand = low[c.lower()]
                        break
                if cand is not None:
                    break
        if cand is None:
            for nm in node.names:          # COLLADA ids of a Blender export: <armature>_<bone>
                for i, bn in enumerate(skel.names):
                    if nm.endswith('_' + bn) and len(nm) > len(bn) + 1:
                        cand = i
                        break
                if cand is not None:
                    break
        if cand is None or cand in used:
            continue
        if cand in out:
            continue
        out[cand] = nid
        used.add(cand)
    mapped = set(out.values())
    extra = []
    for nid, node in scene.nodes.items():
        if nid in mapped:
            continue
        p, under = node.parent, False
        while p is not None and p in scene.nodes:
            if p in mapped:
                under = True
                break
            p = scene.nodes[p].parent
        if node.joint or under:
            extra.append(node.names[0])
    return out, extra


def fit(scene, skel, mapping, scale=None):
    """the convention: the bone-axis correction K, the scene transform (alpha R_A, beta, t_A); per rest source"""
    idx = sorted(mapping, key=lambda i: skel.order.index(i))
    best = None
    sources = [('the file\'s rest pose', False)]
    if all(scene.nodes[mapping[i]].bind is not None for i in idx):
        sources.append(('the file\'s bind pose', True))
    g = skel.rest_world[idx]
    rg = g[:, :3, :3]
    pg = g[:, :3, 3]
    irg = np.linalg.inv(rg)
    size = max(float(np.max(np.linalg.norm(pg - pg.mean(0), axis=1))), 1e-6)
    for label, bind in sources:
        w = scene.rest_worlds([mapping[i] for i in idx], bind)
        wf = np.array([w[mapping[i]] for i in idx])
        lf, pf = wf[:, :3, :3], wf[:, :3, 3]
        for k in rotations24():
            m = lf @ k.T @ irg
            det = np.linalg.det(m)
            alpha_b = np.cbrt(det)
            ok = np.abs(alpha_b) > 1e-9
            rb = m / np.where(ok, alpha_b, 1.0)[:, None, None]
            ra = polar(rb[ok].sum(0)) if ok.any() else np.eye(3)
            ang = _angles(rb, ra)
            ang[~ok] = 180.0
            med = float(np.median(ang))
            keep = ang <= max(1.0, 3 * med)
            if keep.sum() >= 1:
                ra = polar(rb[keep].sum(0))
                ang = _angles(rb, ra)
                ang[~ok] = 180.0
            alpha = float(np.median(alpha_b[ok])) if ok.any() else 1.0
            q = pf @ ra                                   # R_A^T p_f
            if scale is not None:
                beta = alpha / float(scale)
                c = (q - beta * pg).mean(0)
            else:
                dg, dq = pg - pg.mean(0), q - q.mean(0)
                den = float((dg * dg).sum())
                beta = float((dq * dg).sum()) / den if den > 1e-12 else alpha
                if abs(beta) < 1e-12:
                    beta = alpha
                c = q.mean(0) - beta * pg.mean(0)
            perr = np.linalg.norm((q - c) / beta - pg, axis=1)
            score = (float(np.median(ang)), float(np.mean(ang)))
            cand = {'k': k, 'ra': ra, 'alpha': alpha, 'beta': beta, 'ta': ra @ c, 'ang': ang, 'perr': perr,
                    'source': label, 'bind': bind, 'score': score, 'idx': idx, 'size': size}
            if best is None or score[0] < best['score'][0] - 1e-6 or \
                    (abs(score[0] - best['score'][0]) <= 1e-6 and score[1] < best['score'][1] - 1e-6):
                best = cand
    return best


def _angles(rb, ra):
    """degrees between each rb[i] (near-rotations) and ra"""
    t = np.einsum('ij,nij->n', ra, rb)
    return np.degrees(np.arccos(np.clip((t - 1) / 2, -1.0, 1.0)))


def _parse_range(frames):
    if frames is None or frames == '':
        return None
    if isinstance(frames, (tuple, list)):
        a, b = frames
    else:
        m = re.match(r'^\s*(-?\d+(?:\.\d+)?)\s*(?:-|:|\.\.)\s*(-?\d+(?:\.\d+)?)\s*$', str(frames))
        if not m:
            raise AnimError('frame range %r: give FIRST-LAST (the file\'s frame numbers, e.g. 0-40)' % (frames,))
        a, b = float(m.group(1)), float(m.group(2))
    if float(b) < float(a):
        raise AnimError('frame range %s-%s: the last frame is before the first' % (a, b))
    return float(a), float(b)


class Result:
    def __init__(self):
        self.main = None
        self.parts = {}
        self.forced = {}
        self.info = {}
        self.summary = ''


def convert(path, skel, take=None, scale=None, auto_parts='moved', want=None, ticks=None):
    """the animation file as the fighter's omo files. Returns a Result: main (bytes), parts {stem: bytes}, forced
    {stem: bytes} (every part whose bones the file has, moved or not: what a part-animation field uses), locals (the
    game locals before the .omo's 16-bit quantization), info, summary.
    want: (FIRST, LAST) or 'A-B' in the file's frames; scale: positions x scale (None: fitted from the rest pose);
    ticks: the file's times count this many to a second (None: seconds, as the file says; files written by assimp
    keep its ticks: 1000 a second from a COLLADA source, the frame rate from an FBX one)."""
    if auto_parts not in AUTO_PARTS:
        raise AnimError('parts %r: one of %s' % (auto_parts, ', '.join(AUTO_PARTS)))
    if scale is not None:
        scale = float(scale)
        if not scale or not math.isfinite(scale):
            raise AnimError('scale %r: a number other than 0' % scale)
    tsc = float(ticks) if ticks not in (None, '') else 1.0
    if not tsc > 0 or not math.isfinite(tsc):
        raise AnimError('ticks %r: a number of the file\'s time units a second, more than 0' % ticks)
    sc = load(path, take)
    base = os.path.basename(path)
    mapping, extra = match_bones(sc, skel)
    if len(mapping) < 3:
        raise AnimError('%s: %d of its nodes are bones of %s (model.vbn: %s ...): is it this fighter\'s skeleton?' % (
            base, len(mapping), skel.label, ', '.join(skel.names[:4])))
    f = fit(sc, skel, mapping, scale)
    ang, perr, size = f['ang'], f['perr'], f['size']
    good_r = float(np.mean(ang <= 2.0))
    good_p = float(np.mean(perr <= 0.01 * size + 1e-3))
    worst_r = f['idx'][int(np.argmax(ang))]
    worst_p = f['idx'][int(np.argmax(perr))]
    if np.median(ang) > 0.5 or good_r < 0.9 or (good_p < 0.9 and scale is None):
        raise AnimError(
            '%s: its rest pose does not match %s\'s skeleton under any axis convention tried (the 24 bone-axis '
            'corrections, the scene\'s up axis and unit fitted): the best (%s, from %s) leaves %.1f%% of the bones '
            'within 2 degrees (median %.2f, worst %.1f at %s) and %.1f%% within 1%% of the skeleton\'s size in '
            'position (worst %.3f at %s). Export it with the fighter\'s own rest pose (model/body/c00/model.vbn)'
            % (base, skel.label, k_name(f['k']), f['source'], 100 * good_r, float(np.median(ang)), float(ang.max()),
               skel.names[worst_r], 100 * good_p, float(perr.max()), skel.names[worst_p]))
    # time span and frames
    t0, t1 = sc.span[0] / tsc, sc.span[1] / tsc
    rng = _parse_range(want)
    fps = sc.fps if sc.fmt.startswith('FBX') else FPS
    if rng:
        t0, t1 = rng[0] / fps, rng[1] / fps
    n = int(round((t1 - t0) * FPS)) + 1
    if n < 1 or n > MAX_FRAMES:
        raise AnimError('%s: %d frames (an .omo holds 1 to %d)' % (base, n, MAX_FRAMES))
    times = t0 + np.arange(n) / FPS
    # game worlds
    ids = [mapping[i] for i in f['idx']]
    wf = sc.worlds(ids, times * tsc)
    ra, alpha, beta, ta, k = f['ra'], f['alpha'], f['beta'], f['ta'], f['k']
    nb = len(skel.names)
    wg = [None] * nb
    for i in skel.order:
        if i in mapping:
            m = wf[mapping[i]]
            lin = ra.T @ m[:, :3, :3] @ k.T / alpha
            t = ((m[:, :3, 3] - ta) @ ra) / beta
            wg[i] = affine(lin, t)
        else:
            p = skel.parents[i]
            wg[i] = np.broadcast_to(skel.rest[i], (n, 4, 4)) if p < 0 else wg[p] @ skel.rest[i]
    loc = [None] * nb
    for i in range(nb):
        p = skel.parents[i]
        loc[i] = wg[i] if p < 0 else np.linalg.solve(wg[p], wg[i])
    moved = [i for i in range(nb) if i in mapping and np.abs(loc[i] - skel.rest[i]).max() > REST_TOL]
    moved_set = set(moved)
    # the split
    res = Result()
    assigned = set()
    plan = []
    for stem, bones, head in skel.parts:
        mine = [b for b in bones if b not in assigned]
        assigned |= set(mine)
        plan.append((stem, mine, head))
    extras = [i for i in skel.order if i in moved_set and i not in assigned]
    lines = []
    held = set()
    for stem, bones, head in plan:
        if stem == 'main':
            bones = bones + sorted(extras, key=skel.order.index)
        if not bones:
            continue
        have = [b for b in bones if b in mapping]
        if stem != 'main' and not have:
            continue
        blob = _omo(head, n, [(skel.hashes[b], decompose(loc[b])) for b in bones])
        if stem == 'main':
            res.main = blob
            held |= {b for b in bones if b not in mapping}
            lines.append('main %d bones' % len(bones))
            continue
        res.forced[stem] = blob
        mv = [b for b in have if b in moved_set]
        if auto_parts == 'all' or (auto_parts == 'moved' and mv):
            res.parts[stem] = blob
            held |= {b for b in bones if b not in mapping}
            lines.append('%s %d' % (stem, len(bones)))
        else:
            lines.append('%s: none (%s)' % (stem, 'its bones stay at the rest pose' if auto_parts == 'moved' else
                                            'parts=none'))
    if res.main is None:
        raise AnimError('%s: none of %s\'s main animation bones are in the file' % (base, skel.label))
    det_up = axis_name(ra @ np.array([0.0, 1.0, 0.0]))
    det_front = axis_name(ra @ np.array([0.0, 0.0, 1.0]))
    mirror = alpha < 0
    pos_scale = alpha / beta
    info = {
        'format': sc.fmt, 'take': sc.take, 'takes': sc.takes, 'frames': n, 'file_fps': fps,
        'range': (round(t0 * fps, 3), round(t1 * fps, 3)), 'ticks': ticks, 'bone_axes': k_name(k),
        'bone_axes_matrix': k.tolist(), 'rest_source': f['source'], 'up': det_up, 'front': det_front,
        'declared_up': sc.up, 'declared_unit': sc.unit, 'mirrored': bool(mirror), 'position_scale': pos_scale,
        'scale_given': scale is not None,
        'rest_error_deg': (float(np.median(ang)), float(ang.max()), skel.names[worst_r]),
        'rest_error_pos': (float(np.median(perr)), float(perr.max()), skel.names[worst_p]),
        'matched': len(mapping), 'skeleton': nb, 'skipped': sorted(extra), 'held': sorted(skel.names[b] for b in held),
        'extras': [skel.names[b] for b in extras], 'parts': sorted(res.parts), 'split': lines,
        'key_kinds': getattr(sc, 'key_kinds', []), 'notes': list(sc.notes)}
    res.info = info
    res.locals = loc
    sk = info['skipped']
    res.summary = (
        '%s: %s%s; %d frames (file frames %g-%g at %g fps%s, sampled at 60)%s; convention: %s, scene up %s / '
        'front %s%s (file says up %s%s), positions x%.6g%s; rest pose (%s) error: median %.4f deg, worst %.4f deg '
        '(%s), position worst %.4f (%s); %d of %d fighter bones in the file; %s%s%s%s' % (
            base, sc.fmt, (', take %r of %d (%s)' % (sc.take, len(sc.takes), ', '.join(sc.takes[:6])) if sc.takes
                           else ''), n, info['range'][0], info['range'][1], fps,
            (', times read as %g to a second' % tsc) if ticks not in (None, '') else '',
            (', keys: %s' % ', '.join(info['key_kinds'])) if info['key_kinds'] else '', info['bone_axes'], det_up,
            det_front, ', mirrored' if mirror else '', sc.up or '?',
            (', unit %g m' % sc.unit) if sc.unit else '', pos_scale, ' (given)' if scale is not None else ' (fitted)',
            f['source'], info['rest_error_deg'][0], info['rest_error_deg'][1], info['rest_error_deg'][2],
            info['rest_error_pos'][1], info['rest_error_pos'][2], len(mapping), nb, ', '.join(lines),
            ('; animated bones no vanilla motion has (in main): %s' % ', '.join(info['extras'])) if extras else '',
            ('; not in the skeleton (skipped): %d (%s%s)' % (len(sk), ', '.join(sk[:6]), ' ...' if len(sk) > 6 else ''))
            if sk else '',
            ('; held at the rest pose (not in the file): %d' % len(held)) if held else '') +
        ''.join('; note: %s' % x for x in sc.notes))
    return res


def _best_rotation(uf, lo, rng, quat):
    """the u16 x y z of each frame (of the 8 roundings) whose quaternion, w = sqrt(1 - x^2 - y^2 - z^2) as the game
    rebuilds it, is nearest the true one: plain rounding loses w near a half turn (w ~ 0)"""
    best, err = None, None
    base = np.floor(uf)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                u = np.clip(base + np.array([dx, dy, dz]), 0, 65535)
                xyz = lo + rng * u / 65535.0
                w = np.sqrt(np.maximum(0.0, 1.0 - (xyz * xyz).sum(1)))
                e = np.abs(np.concatenate([xyz, w[:, None]], 1) - quat).max(1)
                if best is None:
                    best, err = u, e
                else:
                    better = e < err
                    best = np.where(better[:, None], u, best)
                    err = np.where(better, e, err)
    return best


def _omo(head, frames, nodes):
    """an .omo: head (its bytes 4-0x0E), frames, [(bone hash, (pos, quat, scale))]"""
    import omo as O
    out = []
    for h, (pos, quat, scl) in nodes:
        flags, consts, keys = 0, b'', [b''] * frames
        quat = np.where(quat[:, 3:4] < 0, -quat, quat)
        for vals, bit, interp, const in ((pos, O.POS, 0x08 << 16, 0x20 << 16), (quat[:, :3], O.ROT, 5 << 12, 7 << 12),
                                         (scl, O.SCL, 0x081, 0x201)):
            vals = np.asarray(vals, dtype=np.float64)
            if np.allclose(vals, vals[0], atol=1e-6, rtol=0):
                flags |= bit | const
                consts += struct.pack('>3f', *vals[0])
                continue
            lo = np.array(struct.unpack('>3f', struct.pack('>3f', *vals.min(0))), dtype=np.float64)
            rng = np.array(struct.unpack('>3f', struct.pack('>3f', *(vals.max(0) - lo))), dtype=np.float64)
            uf = np.where(rng > 0, (vals - lo) / np.where(rng > 0, rng, 1) * 65535, 0)
            u = np.clip(np.rint(uf), 0, 65535)
            if bit == O.ROT:
                u = _best_rotation(uf, lo, rng, quat)
            u = u.astype('>u2')
            flags |= bit | interp
            consts += struct.pack('>6f', *lo, *rng)
            keys = [keys[i] + u[i].tobytes() for i in range(frames)]
        out.append([flags, h, consts, keys])
    o = O.Omo.__new__(O.Omo)
    o.head, o.frames, o.nodes = bytes(head), frames, out
    return o.encode()


# ---------------------------------------------------------------- a cache (Check, then Build: converted once)
_CACHE = {}


def convert_cached(path, skel_key, skel, **kw):
    try:
        st = os.stat(path)
    except OSError as e:
        raise AnimError(str(e))
    key = (os.path.abspath(path), st.st_size, st.st_mtime_ns, skel_key, tuple(sorted(kw.items())))
    if key not in _CACHE:
        if len(_CACHE) > 16:
            _CACHE.clear()
        _CACHE[key] = convert(path, skel, **kw)
    return _CACHE[key]
