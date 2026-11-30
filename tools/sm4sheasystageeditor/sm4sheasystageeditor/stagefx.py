"""(1.7) The stage's own particle effects for the game view: which play by themselves, where, and their particles at a
frame (no GPU here; glgame.py draws them).

What the stage folder holds (read from the game's stages):
- `effect/effect_locator.xmb`: the effects the stage places: per entry effect_name (an emitter set of the .ptcl), pos,
  rot (degrees), scale, joint / model (empty in the vanilla files read), id (a name: Battlefield's `locator7`) and
  **type**: 1 the effect plays from the start by itself (Battlefield's `PtcBattlefield_f_00_always_leaf`, the leaves
  and grass blowing over the stage), 0 a place the stage's own code starts it at (Kongo Jungle 64's barrel smoke,
  Gaur Plain's ground breaking), which the view lists but doesn't draw. Sets named `_always_` without a locator entry
  (Gaur Plain's fireflies) are also started by the stage's code. The xmb's names pool is at its header's word 9.
- `effect/effect.010d0000.ptcl` (EFTF v0x42, NintendoWare eft; the emitter fields' offsets as read in the game's code
  and its files) and `.efc`.

The particles (an honest approximation of eft's emitter, not its GPU programs): emission every interval + 1 frames
from emit_start, `rate` particles an emission (fractions carried), each born in the emitter's volume (eft's volume
types: point, circles, spheres, cylinders, boxes) with all-direction speed out of it + directional speed along
emit_direction (turned within the dispersion angle), x (1 - random), its life less a random whole number of frames;
then each frame moved by its velocity, the velocity x air resistance + gravity (in closed form, so any frame is drawn
without playing the ones before it); size x the 3-key scale curve, alpha the 3-key alpha curve, colour 0 (constant or
its 3 keys) x colour scale, rotation init + random + velocity x age; the texture's first flipbook cell. Drawn as quads:
types 0 / 7 / 8 facing the camera, type 3 along the motion, 1 / 2 / 4 in the emitter's frame, each turned by its own
rotation (Rx Rz Ry). Not modelled: key animations, fields (spin, magnet, random), children, colour 1, fluctuation,
flipbook playback, the emitters' own pixel programs (rgb = colour x texture, alpha = colour alpha x texture alpha, or
its red for one-channel textures).
"""
import math
import struct
import zlib

import numpy as np

MAGIC = b'EFTF'
HEADER, SET_SIZE, TBL = 0x48, 0x1C, 0x10
TEXRES, TEXRES_SIZE = 0x40, 0xD8
EFT_GX2 = {2: 0x1A, 3: 0x31, 4: 0x431, 5: 0x32, 6: 0x432, 7: 0x33, 8: 0x433, 9: 0x34, 10: 0x234, 11: 0x35, 12: 0x235}
FOREVER = 0x7FFFFFFF


def _be(fmt, d, o):
    v = struct.unpack_from(fmt, d, o)
    return v[0] if len(v) == 1 else list(v)


def _cstr(d, o):
    e = d.find(b'\0', o)
    return d[o:e if e >= 0 else len(d)].decode('latin1')


# ---------------------------------------------------------------- the locator
def read_xmb(d):
    """[(entry name, parent index, {key: value})] of an xmb (names pool at header word 9, values at word 10)"""
    h = struct.unpack('>4s10I', d[:44])
    if h[0] != b'XMB ':
        raise ValueError('not an XMB')
    ne, eoff, poff, names, vals = h[1], h[6], h[7], h[9], h[10]
    out = []
    for i in range(ne):
        noff, n, _nch, first, _x, parent, _y = struct.unpack('>IHHHHhh', d[eoff + 16 * i:eoff + 16 * i + 16])
        p = {}
        for k in range(first, first + n):
            ko, vo = struct.unpack('>II', d[poff + 8 * k:poff + 8 * k + 8])
            p[_cstr(d, names + ko)] = _cstr(d, vals + vo)
        out.append((_cstr(d, names + noff), parent, p))
    return out


def _vec(s, n=3, default=0.0):
    try:
        v = [float(x) for x in s.split(',')]
    except ValueError:
        v = []
    return (v + [default] * n)[:n]


def locator(data):
    """the stage's effect entries: [{'effect', 'pos', 'rot' (degrees), 'scale', 'type', 'id', 'joint', 'model'}]"""
    out = []
    for name, _parent, p in read_xmb(data):
        if name != 'entry' or 'effect_name' not in p:
            continue
        out.append({'effect': p['effect_name'], 'pos': _vec(p.get('pos', '')), 'rot': _vec(p.get('rot', '')),
                    'scale': _vec(p.get('scale', ''), default=1.0), 'type': int(p.get('type') or 0),
                    'id': p.get('id', ''), 'joint': p.get('joint', ''), 'model': p.get('model', '')})
    return out


# ---------------------------------------------------------------- the .ptcl
class Emitter:
    pass


def _three(v0, v1, v2, s1, s2, t):
    """eft's 3-key ramp at t (0-1): v0 -> v1 at s1, held to s2, -> v2 at 1"""
    t = np.asarray(t, np.float64)
    a = v0 + (v1 - v0) * np.where(s1 > 0, t / max(s1, 1e-9), 1.0)
    c = v1 + (v2 - v1) * np.where(s2 < 1, (t - s2) / max(1 - s2, 1e-9), 0.0)
    return np.where(t < s1, a, np.where(t <= s2, v1, c))


class Ptcl:
    """a .ptcl's emitter sets: [{'name', 'emitters': [Emitter]}]; textures decoded on demand (texture())"""

    def __init__(self, data):
        d = bytes(data)
        if d[:2] == b'\x78\x9c':
            d = zlib.decompress(d)
        if d[:4] != MAGIC:
            raise ValueError('not an EFTF file')
        self.d = d
        h = struct.unpack_from('>15I', d, 0)
        _m, _v, nsets, _fname, self.name_pos, self.tex_pos, self.tex_size = h[:7]
        self.sets = []
        for i in range(nsets):
            _u, _upd, npos, _rt0, n, tbl, _rt1 = struct.unpack_from('>7I', d, HEADER + SET_SIZE * i)
            ems = []
            for k in range(n):
                pos = _be('>I', d, tbl + TBL * k)
                if pos:
                    ems.append(self._emitter(pos))
            self.sets.append({'name': _cstr(d, self.name_pos + npos), 'emitters': ems})
        self._tex = {}

    def set_index(self, name):
        return next((i for i, s in enumerate(self.sets) if s['name'] == name), None)

    def _emitter(self, o):
        d = self.d
        f = lambda off, fmt: _be(fmt, d, o + off)      # noqa: E731
        e = Emitter()
        e.offset = o
        e.name = _cstr(d, self.name_pos + f(0x38, '>I'))
        e.one_time = f(0x2FF, '>B')
        e.blend = f(0x324, '>I')
        e.volume = f(0x340, '>I')
        e.radius = np.array(f(0x348, '>3f'), np.float64)
        e.e_scale, e.e_rot, e.e_trans = (np.array(f(x, '>3f'), np.float64) for x in (0x408, 0x414, 0x420))
        e.rate = f(0x444, '>f')
        e.start = f(0x44C, '>i')
        e.end = f(0x450, '>i')
        e.interval = max(0, f(0x454, '>i'))
        e.all_dir = f(0x45C, '>f')
        e.vel_random = f(0x460, '>f')
        e.dir_speed = f(0x464, '>f')
        e.direction = np.array(f(0x468, '>3f'), np.float64)
        e.dispersion = f(0x474, '>f')
        e.air = f(0x484, '>f')
        e.gravity = np.array(f(0x4A4, '>3f'), np.float64)
        e.world_gravity = f(0x2F8, '>B')
        life = f(0x4B0, '>i')
        e.life = 600 if life == FOREVER else max(1, life)
        e.life_random = max(0, f(0x4B4, '>i')) if life != FOREVER else 0
        e.ptype = f(0x4BC, '>I')
        e.cells = (max(1, f(0x4D7, '>B')), max(1, f(0x4D8, '>B')))
        e.uv_scale = tuple(f(0x508, '>2f'))
        e.c0_type = f(0x648, '>I')
        e.c0_keys = np.array(f(0x650, '>32f'), np.float64).reshape(8, 4)
        e.c_sections = [f(0x750 + 8 * k, '>2i')[0] / 100.0 for k in range(3)]
        e.color_scale = f(0x778, '>f')
        a0 = f(0x784, '>f')
        a1 = a0 + f(0x788, '>f')
        e.alpha = (a0, a1, a1 + f(0x78C, '>f'), f(0x790, '>f'), f(0x794, '>f'))
        sec = [v / 100.0 for v in f(0x7C4, '>2i')]
        s0 = np.array(f(0x7DC, '>2f'))
        s1 = s0 + np.array(f(0x7E4, '>2f'))
        e.scale_keys = (s0, s1, s1 + np.array(f(0x7EC, '>2f')), sec[0], sec[1])
        e.scale_random = np.array(f(0x7CC, '>2f'), np.float64)
        e.size = np.array(f(0x7D4, '>2f'), np.float64)
        e.rot_init, e.rot_random, e.rot_vel = (np.array(f(x, '>3f'), np.float64) for x in (0x7F8, 0x804, 0x810))
        e.tex_size = tuple(_be('>2H', d, o + TEXRES))
        return e

    def texture(self, e):
        """an emitter's slot 0 texture as RGBA [h, w, 4] uint8, its first flipbook cell's UV scale, and whether its
        alpha is its red (a one-channel texture), or None"""
        if e.offset in self._tex:
            return self._tex[e.offset]
        res = None
        try:
            res = self._decode(e)
        except Exception:      # noqa: BLE001
            res = None
        self._tex[e.offset] = res
        return res

    def _decode(self, e):
        import nut
        d = self.d
        o = e.offset + TEXRES
        w, h = _be('>2H', d, o)
        tile, swz = _be('>I', d, o + 4), _be('>I', d, o + 8)
        sel = _be('>I', d, o + 0x14)
        fmt, size, pos = _be('>I', d, o + 0x2C), _be('>I', d, o + 0x30), _be('>I', d, o + 0x34)
        gx2 = EFT_GX2.get(fmt)
        if not w or not size or gx2 is None:
            return None
        bc = nut._is_bc(gx2 & 63)
        ew, eh = ((w + 3) // 4, (h + 3) // 4) if bc else (w, h)
        pitch = -(-ew // 32) * 32

        class S:
            pass
        s = S()
        s.fmt, s.w, s.h, s.tile_mode, s.swizzle, s.pitch = gx2, w, h, tile, swz, pitch
        s.image_size = min(pitch * (-(-eh // 16) * 16) * (nut._bpp(gx2 & 63) // 8), size)
        s.data_off = 0
        img = nut.decode(d[self.tex_pos + pos:self.tex_pos + pos + size], s)
        chans = [(sel >> (24 - 8 * i)) & 0xFF for i in range(4)]
        src = np.concatenate([img, np.zeros_like(img[..., :1]), np.full_like(img[..., :1], 255)], 2)
        rgba = np.stack([src[..., c if c < 4 else (4 if c == 4 else 5)] for c in chans], 2).astype(np.uint8)
        red_alpha = chans[3] == 5 and chans[0] == chans[1] == chans[2]
        return rgba, (1.0 / e.cells[0], 1.0 / e.cells[1]), red_alpha


# ---------------------------------------------------------------- emission and particles
def _rot(r, order='zyx'):
    cx, cy, cz = np.cos(r)
    sx, sy, sz = np.sin(r)
    m = {'x': np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]),
         'y': np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]),
         'z': np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])}
    return m[order[0]] @ m[order[1]] @ m[order[2]]


def emitter_matrix(e, place):
    """emitter -> world: the locator's place (translate, rotate in degrees Rz Ry Rx, scale) x the emitter's SRT"""
    m = np.eye(4)
    m[:3, :3] = _rot(np.radians(place['rot'])) @ np.diag(place['scale'])
    m[:3, 3] = place['pos']
    em = np.eye(4)
    em[:3, :3] = _rot(e.e_rot) @ np.diag(e.e_scale)
    em[:3, 3] = e.e_trans
    return m @ em


def _shape(rng, vt, r, n):
    """n points of eft's emitter volume types (0 point, 1-3 circles, 4-7 spheres, 8-9 cylinders, 10-11 boxes, 12-13
    lines, 14 rectangle): circles / cylinders round Y in XZ"""
    if vt == 0:
        return np.zeros((n, 3))
    a = rng.uniform(0, 2 * math.pi, n)
    if vt in (1, 2, 3):
        k = np.sqrt(rng.uniform(size=n)) if vt == 3 else np.ones(n)
        return np.c_[np.sin(a) * r[0] * k, np.zeros(n), np.cos(a) * r[2] * k]
    if vt in (8, 9):
        k = np.sqrt(rng.uniform(size=n)) if vt == 9 else np.ones(n)
        return np.c_[np.sin(a) * r[0] * k, rng.uniform(-1, 1, n) * r[1], np.cos(a) * r[2] * k]
    if vt in (10, 11, 14):
        b = rng.uniform(-1, 1, (n, 3))
        if vt == 14:
            b[:, 1] = 0
        return b * r
    if vt in (12, 13):
        return np.c_[np.zeros(n), np.zeros(n), rng.uniform(-1, 1, n) * r[2]]
    d = rng.normal(size=(n, 3))
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    k = rng.uniform(size=n) ** (1 / 3) if vt == 7 else np.ones(n)
    return d * r * k[:, None]


def _spread(rng, d, deg, n):
    d = d / (np.linalg.norm(d) or 1.0)
    if not deg:
        return np.tile(d, (n, 1))
    a = np.radians(deg) * rng.uniform(size=n)
    b = rng.uniform(0, 2 * math.pi, n)
    u = np.cross(d, [0, 1.0, 0] if abs(d[1]) < 0.9 else [1.0, 0, 0])
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    return d * np.cos(a)[:, None] + (u * np.cos(b)[:, None] + w * np.sin(b)[:, None]) * np.sin(a)[:, None]


class Particles:
    """the particles alive at a frame: centres [n, 3], sizes [n, 2], rotations [n, 3], velocities [n, 3],
    colours [n, 4] (rgb x colour scale, alpha)"""

    def __init__(self, n=0):
        self.pos = np.zeros((n, 3))
        self.size = np.zeros((n, 2))
        self.rot = np.zeros((n, 3))
        self.vel = np.zeros((n, 3))
        self.rgba = np.zeros((n, 4))

    def __len__(self):
        return len(self.pos)


def particles(e, place, frame, seed=0):
    """eft's emitter (as described above) started at frame 0 by the stage, at `frame`: Particles"""
    frame = int(frame)
    step = e.interval + 1
    if frame < e.start or e.rate <= 0:
        return Particles()
    last = (frame - e.start) // step
    if e.one_time:
        last = min(last, max(0, (e.end - e.start) // step))
    first = max(0, (frame - e.start - e.life) // step)
    m = emitter_matrix(e, place)
    lin = m[:3, :3]
    out = []
    for k in range(first, last + 1):
        born = e.start + k * step
        count = int(math.floor((k + 1) * e.rate + 1e-6) - math.floor(k * e.rate + 1e-6))
        if count <= 0:
            continue
        rng = np.random.default_rng([seed, e.offset, k])
        p0 = _shape(rng, e.volume, e.radius, count)
        dirs = _spread(rng, e.direction, e.dispersion, count)
        nrm = np.linalg.norm(p0, axis=1, keepdims=True)
        outward = np.where(nrm > 1e-6, p0 / np.maximum(nrm, 1e-9), _spread(rng, np.array([0, 1.0, 0]), 180, count))
        v0 = (outward * e.all_dir + dirs * e.dir_speed) * (1 - e.vel_random * rng.uniform(size=count))[:, None]
        life = e.life - np.floor(rng.uniform(size=count) * e.life_random)
        sr = 1 - e.scale_random[0] * rng.uniform(size=count)
        sry = sr if e.scale_random[1] == e.scale_random[0] else 1 - e.scale_random[1] * rng.uniform(size=count)
        rot0 = e.rot_init + e.rot_random * rng.uniform(size=(count, 3))
        age = frame - born
        alive = (age >= 0) & (age < life)
        if not alive.any():
            continue
        n = float(age)
        a = e.air
        g = e.gravity if e.world_gravity else lin @ e.gravity / max(np.linalg.norm(lin[:, 1]), 1e-6)
        pw = (lin @ p0.T).T + m[:3, 3]
        vw = (lin @ v0.T).T
        if abs(1 - a) < 1e-9:
            pos = pw + vw * n + g * (n * (n - 1) / 2)
            vel = vw + g * n
        else:
            an = a ** n
            geo = (1 - an) / (1 - a)
            pos = pw + vw * geo + g / (1 - a) * (n - geo)
            vel = vw * an + g * geo
        t = np.clip(age / np.maximum(life, 1), 0, 1)
        sk = e.scale_keys
        sx = _three(sk[0][0], sk[1][0], sk[2][0], sk[3], sk[4], t)
        sy = _three(sk[0][1], sk[1][1], sk[2][1], sk[3], sk[4], t)
        sc = float(np.mean(place['scale']))
        alpha = _three(*e.alpha, t)
        if e.c0_type == 2:
            s = e.c_sections
            k0, k1, k2 = e.c0_keys[0, :3], e.c0_keys[1, :3], e.c0_keys[2, :3]
            tt = t[:, None]
            rgb = np.where(tt <= s[0], k0, np.where(tt >= s[2], k2,
                                                    k0 + (k1 - k0) * np.clip((tt - s[0]) / max(s[1] - s[0], 1e-6), 0, 1)
                                                    + (k2 - k1) * np.clip((tt - s[1]) / max(s[2] - s[1], 1e-6), 0, 1)))
        else:
            rgb = np.tile(e.c0_keys[0, :3], (count, 1))
        q = Particles(int(alive.sum()))
        q.pos = pos[alive]
        q.vel = vel[alive]
        q.size = np.c_[e.size[0] * sx * sr * sc, e.size[1] * sy * sry * sc][alive]
        q.rot = (rot0 + e.rot_vel * n)[alive]
        q.rgba = np.c_[rgb * e.color_scale, np.clip(alpha, 0, None) * e.c0_keys[0, 3]][alive]
        out.append(q)
    if not out:
        return Particles()
    r = Particles()
    for name in ('pos', 'size', 'rot', 'vel', 'rgba'):
        setattr(r, name, np.concatenate([getattr(q, name) for q in out]))
    return r


def quads(e, parts, cam_right, cam_up, lin=None):
    """the particles' corners [n, 4, 3] (UV corners (0,0) (1,0) (1,1) (0,1)): types 0 / 7 / 8 facing the camera
    (8 upright), 3 along the motion, the rest in the emitter's frame `lin`; each turned by its own rotation"""
    n = len(parts)
    if n == 0:
        return np.zeros((0, 4, 3))
    right, up = np.asarray(cam_right, np.float64), np.asarray(cam_up, np.float64)
    fwd = np.cross(right, up)
    corners = np.array([[-0.5, 0.5, 0], [0.5, 0.5, 0], [0.5, -0.5, 0], [-0.5, -0.5, 0]])
    out = np.zeros((n, 4, 3))
    frame0 = np.eye(3) if lin is None else lin / np.maximum(np.linalg.norm(lin, axis=0), 1e-9)
    for i in range(n):
        if e.ptype in (0, 7):
            b = np.stack([right, up, -fwd], 1)
        elif e.ptype == 8:
            y = np.array([0, 1.0, 0])
            x = np.cross(y, -fwd)
            x /= np.linalg.norm(x) or 1.0
            b = np.stack([x, y, np.cross(x, y)], 1)
        elif e.ptype == 3 and np.linalg.norm(parts.vel[i]) > 1e-4:
            y = parts.vel[i] / np.linalg.norm(parts.vel[i])
            x = np.cross(y, -fwd)
            if np.linalg.norm(x) < 1e-6:
                x = right.copy()
            x /= np.linalg.norm(x)
            b = np.stack([x, y, np.cross(x, y)], 1)
        else:
            b = frame0
        r = _rot(parts.rot[i], 'xzy') if e.ptype not in (0, 7, 8) else _rot(np.array([0, 0, parts.rot[i][2]]))
        c = corners * np.r_[parts.size[i], 1.0]
        out[i] = parts.pos[i] + (b @ r @ c.T).T
    return out


class StageEffects:
    """a stage's effects: the locator's entries, which are drawn (type 1, their set found) and which are left to the
    stage's code"""

    def __init__(self, files):
        self.ptcl = None
        self.entries = []
        self.error = None
        name = next((n for n in files if n.startswith('effect/') and n.endswith('.ptcl')), None)
        loc = files.get('effect/effect_locator.xmb')
        try:
            if name:
                self.ptcl = Ptcl(files[name])
            if loc:
                self.entries = locator(loc)
        except Exception as e:      # noqa: BLE001
            self.error = str(e)
            self.ptcl = None
        self.drawn = []             # [(entry, set index)]
        self.listed = []            # [(set name, why it isn't drawn)]
        if self.ptcl is None:
            return
        placed = set()
        for en in self.entries:
            si = self.ptcl.set_index(en['effect'])
            placed.add(en['effect'])
            if si is None:
                self.listed.append((en['effect'], 'not in the .ptcl'))
            elif en['type'] == 1:
                self.drawn.append((en, si))
            else:
                where = en['id'] or 'a locator'
                self.listed.append((en['effect'], 'placed at %s, started by the stage\'s code' % where))
        for s in self.ptcl.sets:
            if s['name'] not in placed:
                self.listed.append((s['name'], 'started by the stage\'s code'))

    def frame(self, frame):
        """[(emitter, place, Particles)] of the drawn effects at a frame"""
        out = []
        for en, si in self.drawn:
            for e in self.ptcl.sets[si]['emitters']:
                out.append((e, en, particles(e, en, frame)))
        return out

    def describe(self):
        if self.ptcl is None:
            return 'no stage effects' + (' (%s)' % self.error if self.error else '')
        return '%d effect set(s): drawn %s; not drawn: %s' % (
            len(self.ptcl.sets), ', '.join(en['effect'] for en, _si in self.drawn) or 'none',
            '; '.join('%s (%s)' % x for x in self.listed) or 'none')
