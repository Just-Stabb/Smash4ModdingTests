"""Byte-level helpers on the stage's model files, so that a file the editor doesn't change stays byte for byte as it
was and a file it does change keeps every byte it doesn't need to touch:

- model.vbn: bones with their rest transforms (read / write);
- model.nud: where every polygon's vertices and materials are; move / rotate / scale a model's vertices in place
  (positions, normals, tangents, the bounding spheres); change texture ids in its materials;
- model.nut (NTWU and NTP3): the texture ids (GIDX) a file has, and changing them in place;
- model.mta: texture ids in its texture-pattern animations;
- texture decoding for the viewer (vendor/nut.py), any format the game's stage models use.
"""
import math
import struct
import zlib

import numpy as np

from . import _paths  # noqa: F401
import nud  # noqa: E402
import nut  # noqa: E402

NO_PARENT = 0x0FFFFFFF


# ---------------------------------------------------------------- packing
def unpack(data):
    """(bytes, packed): some of the game's model files are zlib-packed"""
    if data[:2] == b'\x78\x9c':
        return zlib.decompress(data), True
    return data, False


def repack(data, packed):
    return zlib.compress(data) if packed else data


# ---------------------------------------------------------------- VBN
class Bone:
    def __init__(self, name, parent=-1, hash_=0, type_=0, pos=(0, 0, 0), rot=(0, 0, 0), scl=(1, 1, 1)):
        self.name, self.parent, self.hash, self.type = name, parent, hash_, type_
        self.pos, self.rot, self.scl = list(pos), list(rot), list(scl)

    def local(self):
        """rest local matrix (4x4, column vectors): T x Rz x Ry x Rx x S (Smash Forge's VBN order)"""
        return trs(self.pos, euler_quat(self.rot), self.scl)


def vbn_read(data):
    d = data
    e = '<' if d[:4] == b' NBV' else '>'
    count = struct.unpack(e + 'I', d[8:12])[0]
    bones = []
    off = 28
    for _ in range(count):
        name = d[off:off + 64].split(b'\0')[0].decode('latin1')
        t, parent, h = struct.unpack(e + 'IiI', d[off + 64:off + 76])
        bones.append(Bone(name, -1 if parent in (NO_PARENT, -1) else parent, h, t))
        off += 76
    for b in bones:
        v = struct.unpack(e + '9f', d[off:off + 36])
        b.pos, b.rot, b.scl = list(v[:3]), list(v[3:6]), list(v[6:9])
        off += 36
    return bones


def vbn_write(bones):
    """a big-endian model.vbn ('VBN ', version 1.2, every bone type 0), as the game's stage files"""
    out = struct.pack('>4sHHI4I', b'VBN ', 1, 2, len(bones), len(bones), 0, 0, 0)
    for b in bones:
        out += b.name.encode('latin1').ljust(64, b'\0') + struct.pack(
            '>IiI', b.type, NO_PARENT if b.parent < 0 else b.parent, b.hash & 0xFFFFFFFF)
    for b in bones:
        out += struct.pack('>9f', *b.pos, *b.rot, *b.scl)
    return out


def bone_hash(name):
    """a hash for a new bone (the game's own bone hashes are matched by the animations only: a new part's bone gets
    the CRC-32 of its name)"""
    return zlib.crc32(name.encode('latin1')) & 0xFFFFFFFF


# ---------------------------------------------------------------- math (column vectors, 4x4 numpy)
def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def euler_quat(r):
    """quaternion (x, y, z, w) of Rz(r[2]) Ry(r[1]) Rx(r[0])"""
    def axis(i, a):
        q = [0.0, 0.0, 0.0, math.cos(a / 2)]
        q[i] = math.sin(a / 2)
        return q

    def mul(a, b):
        ax, ay, az, aw = a
        bx, by, bz, bw = b
        return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]
    return mul(mul(axis(2, r[2]), axis(1, r[1])), axis(0, r[0]))


def trs(p, q, s):
    m = np.eye(4)
    m[:3, :3] = quat_mat(q) * np.asarray(s, dtype=np.float64)[None, :]
    m[:3, 3] = p
    return m


def rot_xyz(deg):
    """4x4 rotation: about X, then Y, then Z (degrees)"""
    rx, ry, rz = [math.radians(a) for a in deg]
    q = euler_quat((rx, ry, rz))
    m = np.eye(4)
    m[:3, :3] = quat_mat(q)
    return m


def compose(translate=(0, 0, 0), rotate=(0, 0, 0), scale=1.0):
    """T x R x S (scale a number or 3 numbers)"""
    s = np.full(3, float(scale)) if np.isscalar(scale) else np.asarray(scale, dtype=np.float64)
    m = rot_xyz(rotate)
    m[:3, :3] = m[:3, :3] * s[None, :]
    m[:3, 3] = translate
    return m


def bone_worlds(bones, anim=None, frame=0):
    """[4x4 world] per bone: its rest local (or the animation's local for that bone at that frame)"""
    out = []
    for b in bones:
        loc = None
        if anim is not None:
            s = anim.sample(b.hash, min(frame, max(anim.frames - 1, 0)))
            if s is not None:
                loc = trs(*s)
        if loc is None:
            loc = b.local()
        out.append(out[b.parent] @ loc if 0 <= b.parent < len(out) else loc)
    return out


# ---------------------------------------------------------------- NUD layout
class NudPoly:
    pass


def nud_layout(d):
    """[(mesh entry offset, name, bind, bone, [NudPoly])] of an unpacked NDP3; each NudPoly: entry q, nv, vs, us,
    vert (absolute vertex offset), vadd (absolute add offset), idx (absolute index offset), nidx, strip, mats
    (absolute material offsets)"""
    assert d[:4] == b'NDP3', d[:4]
    nmesh, = struct.unpack('>h', d[0xA:0xC])
    pstart, psize, vsize, vasize = struct.unpack('>iiii', d[0x10:0x20])
    poly_base = 0x30 + pstart
    vert_base = poly_base + psize
    va_base = vert_base + vsize
    str_base = va_base + vasize
    out = []
    for i in range(nmesh):
        o = 0x30 + i * 0x30
        name_off, _, bind, bone, npoly, obj = struct.unpack('>iHHhhi', d[o + 32:o + 48])
        name = d[str_base + name_off:d.index(b'\0', str_base + name_off)].decode('latin1')
        polys = []
        for j in range(npoly):
            q = obj + j * 0x30
            p = NudPoly()
            p.q = q
            poff, voff, vaoff, p.nv, p.vs, p.us = struct.unpack('>iiiHBB', d[q:q + 16])
            p.mats = [m for m in struct.unpack('>4i', d[q + 16:q + 32]) if m]
            p.nidx, sf = struct.unpack('>HH', d[q + 32:q + 36])
            p.strip = sf >> 8
            p.idx, p.vert, p.vadd = poly_base + poff, vert_base + voff, va_base + vaoff
            polys.append(p)
        out.append((o, name, bind, bone, polys))
    return out


def _normal_slots(vt):
    """[(byte offset from the vertex start, dtype, count)] of the direction vectors (normal, bitangent, tangent) of an
    unrigged vertex of normal type vt"""
    if vt == 6:
        return [(12, '>f2', 3)]
    if vt == 7:
        return [(12, '>f2', 3), (20, '>f2', 3), (28, '>f2', 3)]
    if vt == 1:
        return [(16, '>f4', 3)]
    if vt == 3:
        return [(16, '>f4', 3), (32, '>f4', 3), (48, '>f4', 3)]
    return []


def _add_slots(vt):
    if vt == 6:
        return [(12, '>f2', 3)]
    if vt == 7:
        return [(12, '>f2', 3), (20, '>f2', 3), (28, '>f2', 3)]
    return []


def _xform_block(buf, start, nv, stride, m, slots, pos=True):
    """transform nv vertices of buf (bytearray) from start: position (3 floats at 0) by m, the direction slots by
    m's inverse transpose (normalised)"""
    if nv == 0:
        return np.zeros((0, 3))
    a = np.frombuffer(bytes(buf[start:start + nv * stride]), np.uint8).reshape(nv, stride).copy()
    p = a[:, :12].copy().view('>f4').reshape(nv, 3).astype(np.float64)
    p2 = p @ m[:3, :3].T + m[:3, 3]
    a[:, :12] = p2.astype('>f4').view(np.uint8).reshape(nv, 12)
    nm = np.linalg.inv(m[:3, :3]).T
    for off, dt, n in slots:
        size = np.dtype(dt).itemsize * n
        v = a[:, off:off + size].copy().view(dt).reshape(nv, n).astype(np.float64)
        v2 = v @ nm.T
        ln = np.linalg.norm(v2, axis=1, keepdims=True)
        v2 = np.where(ln > 1e-12, v2 / np.maximum(ln, 1e-12), v)
        a[:, off:off + size] = v2.astype(dt).view(np.uint8).reshape(nv, size)
    buf[start:start + nv * stride] = a.tobytes()
    return p2


def nud_transform(data, m, meshes=None):
    """the .nud's bytes with every vertex moved by the 4x4 matrix m (positions; normals / tangents by its inverse
    transpose), the meshes' and the model's bounding spheres recomputed; every other byte kept. meshes: (1.5) only
    those mesh indices moved"""
    d, packed = unpack(data)
    buf = bytearray(d)
    allp = []
    for mi, (o, _name, _bind, _bone, polys) in enumerate(nud_layout(d)):
        mp = []
        if meshes is not None and mi not in meshes:
            for p in polys:
                if p.vs >> 4 == 0:
                    a = np.frombuffer(bytes(buf[p.vert:p.vert + p.nv * nud._vertex_stride(p.vs, p.us)]), np.uint8)
                    st = nud._vertex_stride(p.vs, p.us)
                else:
                    st = nud._vertex_add_stride(p.vs)
                    a = np.frombuffer(bytes(buf[p.vadd:p.vadd + p.nv * st]), np.uint8)
                if p.nv:
                    allp.append(a.reshape(p.nv, st)[:, :12].copy().view('>f4').reshape(p.nv, 3).astype(np.float64))
            continue
        for p in polys:
            vt = p.vs & 0xF
            if p.vs >> 4 == 0:
                stride = nud._vertex_stride(p.vs, p.us)
                mp.append(_xform_block(buf, p.vert, p.nv, stride, m, _normal_slots(vt)))
            else:
                stride = nud._vertex_add_stride(p.vs)
                mp.append(_xform_block(buf, p.vadd, p.nv, stride, m, _add_slots(vt)))
        if mp and sum(len(x) for x in mp):
            pos = np.concatenate(mp)
            allp.append(pos)
            sph = nud._sphere(pos)
            sort_bias, = struct.unpack('>f', buf[o + 28:o + 32])
            struct.pack_into('>8f', buf, o, *sph, sph[0], sph[1], sph[2], sort_bias)
    if allp:
        struct.pack_into('>4f', buf, 0x20, *nud._sphere(np.concatenate(allp)))
    return repack(bytes(buf), packed)


def nud_bind(data, meshes, bind, bone):
    """(1.5) the .nud's bytes with those meshes put on a bone (bind 8: the whole mesh on one bone, as the game's animated
    stage parts) and the header's highest bone (0x0E) kept at least that bone; every other byte kept"""
    d, packed = unpack(data)
    buf = bytearray(d)
    for mi, (o, _name, _bind, _bone, _polys) in enumerate(nud_layout(d)):
        if mi in set(meshes):
            struct.pack_into('>Hh', buf, o + 38, bind, bone)
    top, = struct.unpack('>h', buf[0x0E:0x10])
    if bone > top:
        struct.pack_into('>h', buf, 0x0E, bone)
    return repack(bytes(buf), packed)


def nud_texture_ids(data):
    """the texture ids (hashes) the model's materials use, in order of first use"""
    d, _ = unpack(data)
    out = []
    for _o, _n, _b, _bo, polys in nud_layout(d):
        for p in polys:
            for mo in p.mats:
                ntex, = struct.unpack('>H', d[mo + 10:mo + 12])
                for k in range(ntex):
                    h, = struct.unpack('>I', d[mo + 0x20 + 0x18 * k:mo + 0x24 + 0x18 * k])
                    if h not in out:
                        out.append(h)
    return out


def nud_retexture(data, mapping):
    """the .nud's bytes with each material texture id in mapping {old: new} changed (nothing else)"""
    d, packed = unpack(data)
    buf = bytearray(d)
    seen = set()
    for _o, _n, _b, _bo, polys in nud_layout(d):
        for p in polys:
            for mo in p.mats:
                if mo in seen:
                    continue
                seen.add(mo)
                ntex, = struct.unpack('>H', d[mo + 10:mo + 12])
                for k in range(ntex):
                    at = mo + 0x20 + 0x18 * k
                    h, = struct.unpack('>I', d[at:at + 4])
                    if h in mapping:
                        struct.pack_into('>I', buf, at, mapping[h])
    return repack(bytes(buf), packed)


def nud_material_hashes(data):
    """(1.9) [(mesh index, mesh name, polygon index, material slot, offset of its NU_materialHash float in the unpacked
    bytes, the float's bits)] of every material (a material shared by polygons: once)"""
    d, _ = unpack(data)
    str_base = None
    pstart, psize, vsize, vasize = struct.unpack('>iiii', d[0x10:0x20])
    str_base = 0x30 + pstart + psize + vsize + vasize
    out, seen = [], set()
    for mi, (_o, name, _b, _bo, polys) in enumerate(nud_layout(d)):
        for pi, p in enumerate(polys):
            for k, mo in enumerate(p.mats):
                if mo in seen:
                    continue
                seen.add(mo)
                ntex, = struct.unpack('>H', d[mo + 10:mo + 12])
                o = mo + 0x20 + 0x18 * ntex
                while True:
                    nxt, name_off, _, cnt, _ = struct.unpack('>iiHHi', d[o:o + 16])
                    if name_off and d[str_base + name_off:d.index(b'\0', str_base + name_off)] == b'NU_materialHash' \
                            and cnt & 0xFF:
                        out.append((mi, name, pi, k, o + 16, struct.unpack('>I', d[o + 16:o + 20])[0]))
                    if nxt == 0:
                        break
                    o += nxt
    return out


def nud_set_material_hashes(data, mapping):
    """(1.9) the .nud's bytes with the NU_materialHash floats at those offsets {offset: bits} set (nothing else)"""
    d, packed = unpack(data)
    buf = bytearray(d)
    for off, bits in mapping.items():
        struct.pack_into('>I', buf, off, bits & 0xFFFFFFFF)
    return repack(bytes(buf), packed)


def nud_skin(data):
    """(1.9) {(mesh index, polygon index): (bone indices [n, 4], weights [n, 4])} of the rigged polygons (vertex type
    6 / 7 with bone data: the high nibble of the vertex size, 1 u32 + f32, 2 u16 + f16, 4 u8 + u8 / 255), the
    vertices in the model's space at the skeleton's rest"""
    import numpy as np
    d, _ = unpack(data)
    out = {}
    for mi, (_o, _n, _b, _bo, polys) in enumerate(nud_layout(d)):
        for pi, p in enumerate(polys):
            vt, bt = p.vs & 15, p.vs >> 4
            if bt not in (1, 2, 4) or vt not in (6, 7) or not p.nv:
                continue
            st = 12 + {6: 8, 7: 24}[vt] + {1: 32, 2: 16, 4: 8}[bt]
            at = 12 + {6: 8, 7: 24}[vt]
            a = np.frombuffer(d, np.uint8, p.nv * st, p.vadd).reshape(p.nv, st)
            raw = a[:, at:].copy()
            if bt == 1:
                ids = raw[:, :16].view('>u4').reshape(p.nv, 4).astype(np.int64)
                w = raw[:, 16:32].view('>f4').reshape(p.nv, 4).astype(np.float64)
            elif bt == 2:
                ids = raw[:, :8].view('>u2').reshape(p.nv, 4).astype(np.int64)
                w = raw[:, 8:16].view('>f2').reshape(p.nv, 4).astype(np.float64)
            else:
                ids = raw[:, :4].astype(np.int64)
                w = raw[:, 4:8].astype(np.float64) / 255.0
            out[(mi, pi)] = (ids, w)
    return out


def nud_bounds(data):
    """(min xyz, max xyz) of the model's vertices as stored (unrigged: their own space; the viewer places them)"""
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for m in read_nud(data):
        for p in m.polygons:
            pos = p.pos if p.pos is not None else getattr(p, 'rpos', None)
            if pos is not None and len(pos):
                lo, hi = np.minimum(lo, pos.min(0)), np.maximum(hi, pos.max(0))
    return lo, hi


def read_nud(data):
    """nud.read on bytes"""
    import os
    import tempfile
    d, _ = unpack(data)
    fd, path = tempfile.mkstemp(suffix='.nud')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(d)
        return nud.read(path)
    finally:
        os.unlink(path)


# ---------------------------------------------------------------- NUT ids
def nut_id_offsets(data):
    """[(offset of the id in the unpacked bytes, id)] of every texture of an NTWU / NTP3 .nut"""
    d, _ = unpack(data)
    out = []
    if d[:4] == b'NTWU':
        _, texs = nut.load_bytes(d)
        for t in texs:
            if t.gidx >= 0:
                out.append((t.gidx + 8, t.tex_id))
    elif d[:4] == b'NTP3':
        count, = struct.unpack('>H', d[6:8])
        hp = 0x10
        for _ in range(count):
            hs, = struct.unpack('>H', d[hp + 0xC:hp + 0xE])
            g = d.find(b'GIDX', hp, hp + hs)
            if g >= 0:
                out.append((g + 8, struct.unpack('>I', d[g + 8:g + 12])[0]))
            hp += hs
    return out


def nut_ids(data):
    return [i for _o, i in nut_id_offsets(data)]


def nut_set_ids(data, mapping):
    """the .nut's bytes with its texture ids changed by mapping {old: new}"""
    d, packed = unpack(data)
    buf = bytearray(d)
    for off, tid in nut_id_offsets(d):
        if tid in mapping:
            struct.pack_into('>I', buf, off, mapping[tid])
    return repack(bytes(buf), packed)


def nut_images(data, max_size=1024):
    """{texture id: RGBA [h, w, 4] uint8} of a .nut, the first mip, at most max_size (halved by striding)"""
    d, _ = unpack(data)
    out = {}
    if d[:4] == b'NTP3':
        for tid, _fmt, img in nut.read_ntp3(d):
            out[tid] = bleed(_shrink(img, max_size))
        return out
    d, texs = nut.load_bytes(d)
    for t in texs:
        try:
            img = nut.decode(d, t)
        except Exception:                       # a format the decoder doesn't know: a grey checker
            img = np.full((8, 8, 4), 160, np.uint8)
            img[::2, ::2, :3] = 90
        if t.dim not in (1, 2) and img.shape[0] > img.shape[1] * 2:   # cube maps / arrays: the first face
            img = img[:img.shape[1]]
        out[t.tex_id] = bleed(_shrink(img, max_size))
    return out


def bleed(img, steps=4):
    """an RGBA picture with the colour of its fully transparent texels filled from their visible neighbours (and the
    rest with the visible mean), so mipmaps and filtering don't pull in whatever colour they hold (the viewer only)"""
    a = img[..., 3]
    if a.min() > 0 or a.max() == 0:
        return img
    rgb = img[..., :3].astype(np.float32)
    have = a > 0
    for _ in range(steps):
        if have.all():
            break
        acc = np.zeros_like(rgb)
        n = np.zeros(have.shape, np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            h2 = np.roll(have, (dy, dx), (0, 1))
            acc += np.roll(rgb, (dy, dx), (0, 1)) * h2[..., None]
            n += h2
        fill = (~have) & (n > 0)
        rgb[fill] = acc[fill] / n[fill][:, None]
        have = have | fill
    if not have.all():
        rgb[~have] = rgb[have].mean(0)
    out = img.copy()
    out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return out


def _shrink(img, max_size):
    while max(img.shape[:2]) > max_size:
        img = img[::2, ::2]
    return np.ascontiguousarray(img)


# ---------------------------------------------------------------- MTA texture patterns
def mta_texture_refs(data):
    """[(offset, texture id)] of the texture ids in a model.mta's texture-pattern animations (each pattern's default
    and its keys' ids)"""
    d = data
    if d[:4] != b'MTA4':
        return []
    out = []
    mc, mo = struct.unpack('>II', d[0x18:0x20])
    for i in range(mc):
        e, = struct.unpack('>I', d[mo + 4 * i:mo + 4 * i + 4])
        has_pat = d[e + 16]
        po, = struct.unpack('>I', d[e + 20:e + 24])
        if not has_pat or po + 4 > len(d):
            continue
        pd, = struct.unpack('>I', d[po:po + 4])
        if not pd:
            continue
        default, kc, ko = struct.unpack('>iII', d[pd:pd + 12])
        out.append((pd, default & 0xFFFFFFFF))
        for j in range(kc):                    # a key: two ints, a texture id and a frame (both checked)
            for k in (0, 4):
                out.append((ko + 8 * j + k, struct.unpack('>I', d[ko + 8 * j + k:ko + 8 * j + k + 4])[0]))
    return out


def mta_retexture(data, mapping):
    buf = bytearray(data)
    for off, tid in mta_texture_refs(data):
        if tid in mapping:
            struct.pack_into('>I', buf, off, mapping[tid])
    return bytes(buf)


def nud_hidden(data):
    """the .nud's bytes with every polygon's indices zeroed: nothing is drawn, everything else (meshes, materials,
    bones: the folder's material animations and skeleton still match) as it was"""
    d, packed = unpack(data)
    buf = bytearray(d)
    for _o, _n, _b, _bo, polys in nud_layout(d):
        for p in polys:
            buf[p.idx:p.idx + 2 * p.nidx] = bytes(2 * p.nidx)
    return repack(bytes(buf), packed)


def nud_keep_triangles(data, keep):
    """(1.12) the .nud's bytes with the triangles keep(three positions as stored, a 3 x 3 array) says no to made
    degenerate (their three indices the first one's: nothing drawn), everything else as it was (vertices, materials,
    bones: a split part keeps the folder's material animation and skeleton). Triangle lists only (strip byte 0x40, the
    stages' usual); a triangle strip raises ValueError. Returns (bytes, triangles kept, triangles dropped)"""
    d, packed = unpack(data)
    buf = bytearray(d)
    meshes = read_nud(data)
    kept = dropped = 0
    for (_o, name, _b, _bo, polys), m in zip(nud_layout(d), meshes):
        for p, q in zip(polys, m.polygons):
            pos = q.pos if q.pos is not None else getattr(q, 'rpos', None)
            if pos is None or not p.nidx:
                continue
            if p.strip != 0x40:
                raise ValueError('%s: a triangle strip (0x%02X): only triangle lists can be split' % (name, p.strip))
            idx = struct.unpack('>%dH' % p.nidx, d[p.idx:p.idx + 2 * p.nidx])
            out = list(idx)
            for t in range(0, p.nidx - 2, 3):
                tri = idx[t:t + 3]
                if tri[0] == tri[1] == tri[2]:
                    continue
                if keep(np.asarray([pos[i] for i in tri], dtype=np.float64)):
                    kept += 1
                else:
                    out[t:t + 3] = [tri[0]] * 3
                    dropped += 1
            struct.pack_into('>%dH' % p.nidx, buf, p.idx, *out)
    return repack(bytes(buf), packed), kept, dropped


def nud_is_hidden(data):
    d, _ = unpack(data)
    for _o, _n, _b, _bo, polys in nud_layout(d):
        for p in polys:
            if any(d[p.idx:p.idx + 2 * p.nidx]):
                return False
    return True


def nut_texture_hashes(data):
    """{texture id: a hash of its picture (format, size and image bytes)} of a .nut: two textures with one id are the
    same texture when their hashes are equal (the game's stages share ids between folders that way)"""
    d, _ = unpack(data)
    out = {}
    if d[:4] == b'NTWU':
        _, texs = nut.load_bytes(d)
        for t in texs:
            out[t.tex_id] = zlib.crc32(struct.pack('>iii', t.fmt, t.w, t.h) + d[t.data_off:t.data_off + t.image_size])
    elif d[:4] == b'NTP3':
        for tid, fmt, img in nut.read_ntp3(d):
            out[tid] = zlib.crc32(bytes([fmt]) + img.tobytes())
    return out
