#!/usr/bin/env python3
"""CyberConnect2 .xfbin (NUCC) reader: chunks, clumps (skeletons), NUD models, materials, NTP3 textures and
nuccChunkAnm animations. Read only; nothing in a file is ever executed.

  import xfbin; x = xfbin.load(PATH)

Written for JoJo's Bizarre Adventure: All-Star Battle R (PC). The layouts follow xfbin_lib (MIT, by
SutandoTsukai181 / mosamadeeb, and the maxcabd fork used by cc2_xfbin_blender_anm), read as a reference, not
copied; see docs/xfbin-conversion.md. Everything is big-endian.

File: "NUCC" header (0x1C), the chunk table (10 counts / sizes, then the chunk type, file path and chunk name
strings (cp932), aligned to 4, then the chunk maps (type, path, name indices), the chunk references (name index,
map index) and the page indices (map indices)), then the pages: each chunk is (size, page-local map index,
version u16, unk u16, data); a page ends at its nuccChunkPage (page size: how many page indices it uses,
reference count). A chunk names other chunks by page-local index (page indices[page start + i]); an animation
names its clumps and bones through the page's references (name, map index).
"""
import struct

import numpy as np

ANM_BONE, ANM_CAMERA, ANM_MATERIAL, ANM_LIGHTDIRC, ANM_LIGHTPOINT, ANM_AMBIENT, ANM_MORPH = 1, 2, 4, 5, 6, 8, 9
ENTRY_NAMES = {1: 'bone', 2: 'camera', 4: 'material', 5: 'lightdirc', 6: 'lightpoint', 8: 'ambient', 9: 'morphmodel'}
# curve format: (struct of one key, keyed (an int frame first), name)
CURVES = {
    0x05: ('3f', False, 'FLOAT3'), 0x06: ('i3f', True, 'INT1_FLOAT3'), 0x08: ('3f', False, 'FLOAT3ALT'),
    0x0A: ('i4f', True, 'INT1_FLOAT4'), 0x0B: ('f', False, 'FLOAT1'), 0x0C: ('if', True, 'INT1_FLOAT1'),
    0x0F: ('H', False, 'SHORT1'), 0x10: ('3h', False, 'SHORT3'), 0x11: ('4h', False, 'SHORT4'),
    0x14: ('3B', False, 'BYTE3'), 0x15: ('3f', False, 'FLOAT3ALT2'), 0x16: ('f', False, 'FLOAT1ALT'),
    0x18: ('f', False, 'FLOAT1ALT2'), 0x1A: ('3f', False, 'FLOAT3ALT3'), 0x1B: ('4h', False, 'SHORT4ALT'),
}
STEP_FORMATS = (0x1A, 0x1B)       # "no interpolation" (constant) per xfbin_lib
TICKS = 100.0                     # animation ticks a frame (xfbin_lib: frame = tick x 0.01)


class XfbinError(ValueError):
    pass


class Chunk:
    def __init__(self, xf, mi, page, version=0, unk=0, data=b''):
        self.xf, self.map = xf, mi
        self.type, self.path, self.name = xf.maps[mi]
        self.page, self.version, self.unk, self.data = page, version, unk, data
        self._parsed = None

    def __repr__(self):
        return '<%s %s (%s)>' % (self.type, self.name, self.path)

    def ref(self, i):
        """the chunk a page-local index names"""
        return self.page.chunk(i)

    def parsed(self):
        if self._parsed is None:
            fn = PARSERS.get(self.type)
            self._parsed = fn(self) if fn else {}
        return self._parsed


class Page:
    def __init__(self, xf, start, ref_start):
        self.xf, self.start, self.ref_start = xf, start, ref_start
        self.chunks = []          # the chunks with data in this page, in file order
        self.size = self.ref_count = 0

    def map_index(self, i):
        return self.xf.indices[self.start + i]

    def chunk(self, i):
        """page-local index -> the chunk with data for that map (this page's, else any page's, else a stub)"""
        mi = self.map_index(i)
        for c in self.chunks:
            if c.map == mi:
                return c
        return self.xf.chunk_for_map(mi)

    def refs(self):
        """[(reference name, map index)]"""
        return [(self.xf.names[n], m) for n, m in self.xf.refs[self.ref_start:self.ref_start + self.ref_count]]


class Xfbin:
    def __init__(self, data, path=''):
        self.path = path
        d = data
        if d[:4] != b'NUCC':
            hint = '; CPK-compressed?' if d[:4] == b'CPK ' else ''
            raise XfbinError('%s: not an xfbin (no NUCC header%s)' % (path, hint))
        if len(d) < 0x44:
            raise XfbinError('%s: truncated' % path)
        self.nucc_id = struct.unpack_from('>I', d, 4)[0]
        o = 0x1C
        tc, _ts, pc, _ps, nc, _ns, mc, _msz, ic, rc = struct.unpack_from('>10I', d, o)
        o += 40
        if max(tc, pc, nc, mc, ic, rc) > len(d):
            raise XfbinError('%s: chunk table counts larger than the file' % path)

        def strs(o, n):
            out = []
            for _ in range(n):
                e = d.index(b'\0', o)
                out.append(d[o:e].decode('cp932', 'replace'))
                o = e + 1
            return out, o
        self.types, o = strs(o, tc)
        self.paths, o = strs(o, pc)
        self.names, o = strs(o, nc)
        o = (o + 3) & ~3
        m = struct.unpack_from('>%dI' % (3 * mc), d, o)
        o += 12 * mc
        self.maps = [(self.types[m[3 * i]], self.paths[m[3 * i + 1]], self.names[m[3 * i + 2]]) for i in range(mc)]
        r = struct.unpack_from('>%dI' % (2 * rc), d, o)
        o += 8 * rc
        self.refs = [(r[2 * i], r[2 * i + 1]) for i in range(rc)]
        self.indices = list(struct.unpack_from('>%dI' % ic, d, o))
        o += 4 * ic
        self.pages, self.chunks = [], []
        start = ref_start = 0
        page = Page(self, start, ref_start)
        while o + 12 <= len(d):
            size, li, ver, unk = struct.unpack_from('>IIHH', d, o)
            o += 12
            if o + size > len(d):
                raise XfbinError('%s: a chunk at 0x%x runs past the end' % (path, o - 12))
            if start + li >= len(self.indices):
                raise XfbinError('%s: a chunk at 0x%x names map %d outside the table' % (path, o - 12, li))
            mi = self.indices[start + li]
            c = Chunk(self, mi, page, ver, unk, d[o:o + size])
            o += size
            if c.type == 'nuccChunkPage':
                page.size, page.ref_count = struct.unpack_from('>II', c.data, 0)
                self.pages.append(page)
                start += page.size
                ref_start += page.ref_count
                page = Page(self, start, ref_start)
                continue
            if c.type != 'nuccChunkNull':
                page.chunks.append(c)
                self.chunks.append(c)
        self._by_map = {}
        for c in self.chunks:
            self._by_map.setdefault(c.map, c)

    def chunk_for_map(self, mi):
        c = self._by_map.get(mi)
        if c is None:
            c = Chunk(self, mi, None)
        return c

    def of_type(self, t):
        return [c for c in self.chunks if c.type == t]

    # ---------------------------------------------------------------- convenience
    def clumps(self):
        return [c.parsed() for c in self.of_type('nuccChunkClump')]

    def anms(self):
        return [c for c in self.of_type('nuccChunkAnm')]


def load(path):
    with open(path, 'rb') as f:
        return Xfbin(f.read(), path)


# ---------------------------------------------------------------- reading helpers
class R:
    def __init__(self, d, o=0):
        self.d, self.o = d, o

    def u(self, fmt):
        v = struct.unpack_from('>' + fmt, self.d, self.o)
        self.o += struct.calcsize('>' + fmt)
        return v

    def one(self, fmt):
        return self.u(fmt)[0]

    def eof(self):
        return self.o >= len(self.d)


# ---------------------------------------------------------------- coord / clump
def parse_coord(c):
    v = struct.unpack_from('>10f', c.data, 0)
    return dict(name=c.name, pos=v[0:3], rot=v[3:6], scale=v[6:9], unk=v[9])


def parse_clump(c):
    r = R(c.data)
    field00 = r.one('I')
    n = r.one('H')
    r.u('BB')
    if field00 == 2:
        r.u('14H')
    parents = list(r.u('%dh' % n))
    coords = [c.ref(i) for i in r.u('%dI' % n)]
    mn = r.one('H')
    r.u('BB')
    r.one('I')
    models = [c.ref(i) for i in r.u('%dI' % mn)]
    groups = []
    while r.o + 2 <= len(r.d):
        cnt = r.one('h')
        if cnt == -1 or r.eof():
            break
        r.u('BB')
        r.one('i')
        ids = r.u('%di' % cnt)
        groups.append([c.ref(i) if i != -1 else None for i in ids])
    bones = []
    for ch, p in zip(coords, parents):
        b = parse_coord(ch) if ch.data else dict(name=ch.name, pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), unk=1)
        b['parent'] = p
        bones.append(b)
    return dict(name=c.name, path=c.path, bones=bones, models=models, groups=groups, chunk=c)


def all_models(clump):
    """every model chunk the clump uses (its list, then its model groups'), once each"""
    seen, out = set(), []
    for m in list(clump['models']) + [x for g in clump['groups'] for x in g]:
        if m is not None and m.map not in seen:
            seen.add(m.map)
            out.append(m)
    return out


# ---------------------------------------------------------------- model (NUD)
def _half(a):
    return np.frombuffer(bytes(a), '>f2').astype(np.float32)


def parse_model(c):
    r = R(c.data)
    if 0x73 < c.version < 0x76:
        _f0, rig, attrs, _ = r.u('HHHH')
        clump_i, hit_i, mesh_bone, nud_size = r.u('IIII')
        r.u('HBB')
    else:
        _f0, rig, attrs = r.u('HHH')
        r.u('BB')
        if c.version > 0x73:
            r.one('I')
        clump_i, hit_i, mesh_bone, nud_size = r.u('IIII')
    bbox = r.u('6f') if attrs & 0x04 else None
    nud = c.data[r.o:r.o + nud_size]
    r.o += nud_size
    mc = r.one('H')
    mats = [c.ref(i) for i in r.u('%dI' % mc)]
    return dict(name=c.name, rigging=rig, attributes=attrs, mesh_bone=mesh_bone, bbox=bbox,
                nud=parse_nud(nud) if nud[:4] == b'NDP3' else None, materials=mats)


def _strip(idx, size):
    if size & 0x40:
        t = [tuple(idx[i:i + 3]) for i in range(0, len(idx) - 2, 3)]
        return [f for f in t if len(set(f)) == 3]
    out, it = [], iter(idx)
    try:
        f1, f2 = next(it), next(it)
        d = 1
        while True:
            f3 = next(it)
            if f3 == -1:
                f1, f2 = next(it), next(it)
                d = 1
                continue
            d = -d
            if f1 != f2 and f2 != f3 and f1 != f3:
                out.append((f3, f2, f1) if d > 0 else (f2, f3, f1))
            f1, f2 = f2, f3
    except StopIteration:
        pass
    return out


def _cstr(d, o):
    e = d.find(b'\0', o)
    return d[o:e if e >= 0 else len(d)].decode('cp932', 'replace')


def parse_nud(d):
    """NDP3 (CC2 variant, as Smash Forge's NUD.cs): {groups: [{name, meshes: [{pos, nrm, uv: [..], color, bone_ids,
    weights, faces, materials}]}], bone_start, bone_end}"""
    r = R(d)
    if r.u('4s')[0] != b'NDP3':
        raise XfbinError('not an NDP3 model')
    _size, _ver, ng, b0, b1 = r.u('IHHHH')
    poly0 = r.one('I') + 0x30
    poly_size, vert_size, vadd_size = r.u('III')
    vert0 = poly0 + poly_size
    vadd0 = vert0 + vert_size
    name0 = vadd0 + vadd_size
    r.u('4f')
    groups = []
    for _ in range(ng):
        r.u('8f')
        nstart = r.one('I')
        _unk, bone_flags, single, mcount = r.u('HHhH')
        r.one('I')
        groups.append(dict(name=_cstr(d, name0 + nstart), bone_flags=bone_flags, single_bind=single, count=mcount,
                           meshes=[]))
    for g in groups:
        for _ in range(g['count']):
            p_off, v_off, va_off = r.u('III')
            p_off += poly0
            v_off += vert0
            va_off += vadd0
            vc, vsize, uvsize = r.u('HBB')
            texprops = r.u('4I')
            fc, fsize, _fflag = r.u('HBB')
            r.u('12s')
            faces = _strip(list(struct.unpack_from('>%dh' % fc, d, p_off)), fsize)
            mesh = _nud_vertices(d, v_off, va_off, vc, vsize, uvsize)
            mesh['faces'] = np.array(faces, np.int64).reshape(-1, 3)
            mesh['vertex_size'], mesh['uv_size'], mesh['face_size'] = vsize, uvsize, fsize
            mesh['materials'] = [_nud_material(d, t, name0) for t in texprops if t]
            g['meshes'].append(mesh)
    return dict(groups=groups, bone_start=b0, bone_end=b1)


def _nud_material(d, o, name0):
    r = R(d, o)
    flags = r.one('I')
    r.one('I')
    src, ntex, dst = r.u('HHH')
    atest, afunc = r.u('BB')
    _ref, cull = r.u('HH')
    r.u('ffi')
    tex = []
    for _ in range(ntex):
        unk0 = r.one('i')
        r.one('I')
        r.one('H')
        mapmode = r.one('H')
        ws, wt, mn, mg, _md, _u1 = r.u('6B')
        r.one('I')
        r.one('H')
        tex.append(dict(unk0=unk0, map_mode=mapmode, wrap_s=ws, wrap_t=wt))
    props = []
    for _ in range(64):
        at = r.o
        size, nstart = r.u('II')
        r.u('3B')
        n = r.one('B')
        r.one('I')
        vals = list(r.u('%df' % n)) if n else []
        props.append(dict(name=_cstr(d, name0 + nstart) if nstart else '', values=vals))
        if size == 0:
            break
        r.o = at + size
    return dict(flags=flags, src=src, dst=dst, alpha_test=atest, alpha_func=afunc, cull=cull, textures=tex, props=props)


def _nud_vertices(d, v_off, va_off, n, vsize, uvsize):
    bone_t, vtx_t = vsize & 0xF0, vsize & 0x0F
    uv_n, uv_t = uvsize >> 4, uvsize & 0x0F
    out = dict(color=None, bone_ids=None, weights=None, nrm=None)
    col_sz = {0: 0, 2: 4, 4: 8}.get(uv_t)
    if col_sz is None:
        raise XfbinError('NUD colour type %d' % uv_t)
    if bone_t:
        # colours + UVs in the vertex clump, positions / normals / bones in the "add" clump
        stride = col_sz + 4 * uv_n
        raw = np.frombuffer(d, np.uint8, n * stride, v_off).reshape(n, stride)
        if uv_t == 2:
            out['color'] = raw[:, :4].astype(np.float32) / 255
        elif uv_t == 4:
            out['color'] = _half(raw[:, :8].tobytes()).reshape(n, 4)
        out['uv'] = [_half(raw[:, col_sz + 4 * k:col_sz + 4 * k + 4].tobytes()).reshape(n, 2) for k in range(uv_n)]
        o = va_off
    else:
        o = v_off
    vtx_sz = {0: 16, 1: 32, 2: 64, 3: 64, 6: 20, 7: 36}.get(vtx_t)
    bone_sz = {0: 0, 0x10: 32, 0x20: 16, 0x40: 8}.get(bone_t)
    if vtx_sz is None or bone_sz is None:
        raise XfbinError('NUD vertex type 0x%02X' % vsize)
    tail = (4 if uvsize >= 18 else 0) + 4 * uv_n if not bone_t else 0
    stride = vtx_sz + bone_sz + tail
    raw = np.frombuffer(d, np.uint8, n * stride, o).reshape(n, stride)
    f = lambda a, b: np.frombuffer(raw[:, a:b].tobytes(), '>f4').reshape(n, -1)  # noqa: E731
    out['pos'] = f(0, 12)
    if vtx_t in (1, 3):
        out['nrm'] = f(16, 28)
    elif vtx_t == 2:
        out['nrm'] = f(12, 24)
    elif vtx_t in (6, 7):
        out['nrm'] = _half(raw[:, 12:18].tobytes()).reshape(n, 3)
    b = vtx_sz
    if bone_t == 0x10:
        out['bone_ids'] = np.frombuffer(raw[:, b:b + 16].tobytes(), '>u4').reshape(n, 4).astype(np.int64)
        out['weights'] = f(b + 16, b + 32)
    elif bone_t == 0x20:
        out['bone_ids'] = np.frombuffer(raw[:, b:b + 8].tobytes(), '>u2').reshape(n, 4).astype(np.int64)
        out['weights'] = _half(raw[:, b + 8:b + 16].tobytes()).reshape(n, 4)
    elif bone_t == 0x40:
        out['bone_ids'] = raw[:, b:b + 4].astype(np.int64)
        out['weights'] = raw[:, b + 4:b + 8].astype(np.float32) / 255
    if not bone_t:
        t = vtx_sz
        if uvsize >= 18:
            out['color'] = raw[:, t:t + 4].astype(np.float32) / 255
            t += 4
        out['uv'] = [_half(raw[:, t + 4 * k:t + 4 * k + 4].tobytes()).reshape(n, 2) for k in range(uv_n)]
    return out


# ---------------------------------------------------------------- material / texture
def _float_count(fmt):
    return sum(k for bit, k in ((0x40, 1), (0x20, 1), (0x10, 2), (8, 4), (4, 4), (2, 4), (1, 4)) if fmt & bit)


def parse_material(c):
    r = R(c.data)
    ng = r.one('H')
    alpha = r.one('B')
    r.one('B')
    glare = r.one('f')
    r.u('3B')
    fmt = r.one('B')
    floats = r.u('%df' % _float_count(fmt))
    groups = []
    for _ in range(ng):
        n = r.one('h')
        r.one('H')
        r.one('i')
        groups.append([c.ref(i) for i in r.u('%dI' % n)])
    return dict(name=c.name, alpha=alpha, glare=glare, floats=list(floats), textures=groups)


NTP3_FORMATS = {0: 'DXT1', 1: 'DXT3', 2: 'DXT5', 6: 'A1RGB5', 7: 'ARGB4', 8: 'RGB565', 14: 'XRGB8', 17: 'ARGB8'}


def parse_texture(c):
    if len(c.data) < 12:
        return dict(name=c.name, width=0, height=0, nut=None)
    _f0, w, h, _f6, size = struct.unpack_from('>HHHHI', c.data, 0)
    nut = c.data[12:12 + size]
    info = dict(name=c.name, width=w, height=h, nut=None)
    if nut[:4] == b'NTP3':
        info['nut'] = nut
        try:
            info.update(ntp3_info(nut))
        except (struct.error, XfbinError) as e:
            info['error'] = str(e)
    return info


def ntp3_info(d):
    ver, count = struct.unpack_from('>HH', d, 4)
    hp = 0x10
    total, _z, data_size, hsize = struct.unpack_from('>IIIH', d, hp)
    mips, fmt = d[hp + 0x11], d[hp + 0x13]
    w, h = struct.unpack_from('>HH', d, hp + 0x14)
    cube = struct.unpack_from('>I', d, hp + 0x1C)[0]
    return dict(format=fmt, format_name=NTP3_FORMATS.get(fmt, 'format %d' % fmt), width=w, height=h, mips=mips,
                count=count, cube=bool(cube & 0x200), version=ver, header_size=hsize, data_size=data_size)


def decode_ntp3(d):
    """RGBA uint8 [h, w, 4] of an xfbin NTP3's first texture, first mip (each texture's data follows its header;
    DXT blocks in DDS order, untiled)"""
    import nut as N
    i = ntp3_info(d)
    w, h, fmt = i['width'], i['height'], i['format']
    o = 0x10 + i['header_size']
    if fmt in (0, 1, 2):
        ew, eh = (w + 3) // 4, (h + 3) // 4
        eb = 8 if fmt == 0 else 16
        lin = np.frombuffer(d, np.uint8, ew * eh * eb, o).reshape(ew * eh, eb)
        if fmt == 0:
            px = N._bc1_colors(lin, True)
        elif fmt == 1:
            px = N._bc1_colors(lin[:, 8:], False)
            px[:, :, 3] = np.stack([(lin[:, j // 2] >> (4 * (j & 1))) & 15 for j in range(16)], 1) * 17
        else:
            px = N._bc1_colors(lin[:, 8:], False)
            px[:, :, 3] = N._bc4_values(lin[:, :8])
        img = px.reshape(eh, ew, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(eh * 4, ew * 4, 4)[:h, :w]
        return img.astype(np.uint8)
    if fmt in (14, 17):
        a = np.frombuffer(d, np.uint8, w * h * 4, o).reshape(h, w, 4)
        img = a[..., [2, 1, 0, 3]].copy()          # B, G, R, A (little-endian ARGB words, as DDS)
        if fmt == 14:
            img[..., 3] = 255
        return img
    if fmt in (6, 7, 8):
        v = np.frombuffer(d, '<u2', w * h, o).reshape(h, w).astype(np.int32)
        img = np.zeros((h, w, 4), np.int32)
        if fmt == 8:
            img[..., 0] = (v >> 11 & 31) * 255 // 31
            img[..., 1] = (v >> 5 & 63) * 255 // 63
            img[..., 2] = (v & 31) * 255 // 31
            img[..., 3] = 255
        elif fmt == 6:
            img[..., 0] = (v >> 10 & 31) * 255 // 31
            img[..., 1] = (v >> 5 & 31) * 255 // 31
            img[..., 2] = (v & 31) * 255 // 31
            img[..., 3] = (v >> 15) * 255
        else:
            img[..., 0], img[..., 1], img[..., 2] = (v >> 8 & 15) * 17, (v >> 4 & 15) * 17, (v & 15) * 17
            img[..., 3] = (v >> 12 & 15) * 17
        return img.astype(np.uint8)
    raise XfbinError('NTP3 pixel format %d' % fmt)


# ---------------------------------------------------------------- animation
def parse_anm(c):
    """{frame_count (ticks), frame_size (ticks a frame), frames, loop, clumps: [{clump, bones: [name],
    models: [name]}], others: [chunk], parents: [((clump, bone), (clump, bone))], entries: [...]}"""
    r = R(c.data)
    fc, fs = r.u('II')
    ne, loop, ncl, nother, nocoord, ncoord = r.u('6H')
    refs = c.page.refs() if c.page else []

    def ref(i):
        if i >= len(refs):
            raise XfbinError('%s: reference %d of %d' % (c.name, i, len(refs)))
        name, mi = refs[i]
        return name, c.xf.maps[mi]
    clumps = []
    for _ in range(ncl):
        ci = r.one('I')
        nb, nm = r.u('HH')
        bones = r.u('%dI' % nb)
        models = r.u('%dI' % nm)
        cname, cmap = ref(ci)
        clumps.append(dict(name=cmap[2], ref_name=cname, path=cmap[1], bones=[ref(i)[0] for i in bones],
                           bone_types=[ref(i)[1][0] for i in bones], models=[ref(i)[0] for i in models],
                           model_types=[ref(i)[1][0] for i in models]))
    others = [c.ref(i) for i in r.u('%dI' % nother)]
    parents = []
    for _ in range(ncoord):
        pc, pb, cc, cb = r.u('hHhH')
        parents.append(((pc, pb), (cc, cb)))
    if nocoord:
        r.u('%dI' % nocoord)
    entries = []
    for _ in range(ne):
        e = _anm_entry(r, c.name)
        if e['clump'] >= 0:
            cl = clumps[e['clump']]
            e['name'] = cl['bones'][e['index']] if e['index'] < len(cl['bones']) else '?%d' % e['index']
        else:
            e['name'] = others[e['index']].name if e['index'] < len(others) else '?%d' % e['index']
            e['other'] = others[e['index']] if e['index'] < len(others) else None
        entries.append(e)
    return dict(name=c.name, path=c.path, frame_count=fc, frame_size=fs, frames=fc / TICKS, loop=loop,
                clumps=clumps, others=others, parents=parents, entries=entries)


def _anm_entry(r, name):
    clump, idx, fmt, ncurve = r.u('hHHH')
    heads = [r.u('HHHh') for _ in range(ncurve)]
    curves = []
    base = 0
    for ci, cf, nk, flags in heads:
        if cf not in CURVES:
            raise XfbinError('%s: curve format 0x%X' % (name, cf))
        kf, keyed, cname = CURVES[cf]
        k = struct.calcsize('>' + kf)
        vals = struct.unpack_from('>' + kf * nk, r.d, r.o) if nk else ()
        r.o += k * nk
        r.o += (-(r.o - base)) % 4
        per = len(struct.unpack('>' + kf, bytes(k)))
        rows = [vals[i * per:(i + 1) * per] for i in range(nk)]
        curves.append(dict(index=ci, format=cf, format_name=cname, count=nk, flags=flags, keyed=keyed, rows=rows))
    return dict(clump=clump, index=idx, format=fmt, kind=ENTRY_NAMES.get(fmt, 'format %d' % fmt), curves=curves)


def curve_keys(curve, frame_size):
    """(frames [n] float, values [n, k] float) of a curve: keyed formats carry their tick, the others one key every
    frame_size ticks; 100 ticks a frame. A last key at tick -1 is dropped. SHORT4 quaternions / 0x8000, SHORT3
    scales / 0x1000, SHORT1 (unsigned) / 0x8000, BYTE3 / 255."""
    rows = curve['rows']
    cf = curve['format']
    if curve['keyed']:
        fr = np.array([row[0] for row in rows], np.float64)
        vals = np.array([row[1:] for row in rows], np.float64)
        keep = fr != -1
        fr, vals = fr[keep] / TICKS, vals[keep]
    else:
        vals = np.array(rows, np.float64).reshape(len(rows), -1)
        fr = np.arange(len(rows), dtype=np.float64) * frame_size / TICKS
    if cf in (0x11, 0x1B, 0x0F):
        vals = vals / 0x8000
    elif cf == 0x10:
        vals = vals / 0x1000
    elif cf == 0x14:
        vals = vals / 255
    return fr, vals


PARSERS = {
    'nuccChunkCoord': parse_coord, 'nuccChunkClump': parse_clump, 'nuccChunkModel': parse_model,
    'nuccChunkMaterial': parse_material, 'nuccChunkTexture': parse_texture, 'nuccChunkAnm': parse_anm,
}
