#!/usr/bin/env python3
"""Cooked UE4 assets (.uasset / .uexp / .ubulk) without a .usmap mappings file: My Hero Ultra Rumble's (MHUR,
UE 4.2x, legacy file version -7, UE4 version 0: "unversioned" files). First used for Cementoss's v2 / v3 assets
(fighters/cementoss/README.md, "MHUR cooked assets").

What it reads:
- the package summary, name / import / export tables: which class each export is, what it references;
- tagged properties: MHUR cooks WITHOUT PKG_UnversionedProperties, so every property carries its tag (name, type,
  size) and parses without mappings (read_properties / dump_package): material parameters, widget trees, data
  assets, data tables, sprite rects, blueprint defaults. Native structs need their layout here (NATIVE_STRUCTS,
  read_native_struct); anything unknown is skipped by its size and reported as {'unparsed': ...}. (A package that is
  cooked with unversioned properties would need a .usmap: not handled.);
- the native data cooked after the properties, found by its own structure:
  - Texture2D / TextureCube: FTexturePlatformData, found by its pixel-format FString (PF_*), size / packed (slices,
    cube bit) in the three ints before it, then the stock mip table (bulk data flags: inline, end of file, .ubulk);
    if that table doesn't parse, mip 0 by size (start of .ubulk, or inline before the next mip's size words); BC1-7,
    B8G8R8A8, G8, G16, FloatRGBA, R11G11B10 ... -> png (BC5 gets its Z rebuilt; a cube = a 4 x 3 cross);
  - StaticMesh: FStaticMeshLODResources found by its FPositionVertexBuffer (stride 12, N, then the bulk array 12, N),
    then the FStaticMeshVertexBuffer (tangents 8 / 16 bytes, UVs half / full, any channel count), the colour buffer,
    the index buffer (16 / 32 bit) and the sections array before it (matched on the index count); material slots
    from StaticMaterials -> OBJ (+ .mtl) and .pskx (the static psk umodel writes: UE's Y negated, faces a, c, b).
    Checked against umodel / the user's UModel fork: the 56 Ch101 effect meshes and 38 Supply meshes come out with
    the same triangles, positions, UVs, winding and per-triangle materials;
  - CRIWARE sound (SoundAtomCueSheet: an ACB of @UTF tables embedded in .uexp, its AWB / AFS2 too when memory
    loaded): Cue / CueName / Synth / Sequence / Track / TrackEvent tables map each cue name to its waveforms; the
    AFS2 archive holds the HCA files; ffmpeg (6.0+) decodes HCA -> wav. Streamed waveforms (voices) come from the
    loose CriWare folder's <name>.awb, matched by the MD5 the ACB stores (StreamAwbHash): a language's ACB
    (L10N/<lang>/...) pairs with that language's AWB. Encrypted HCA (cipher 56) needs a key: reported, not decoded;
  - StringTable (namespace, key -> source string), PaperSprite (its atlas rectangle -> a cropped png), UMG widgets
    (WidgetBlueprintGeneratedClass: the widget tree with slot layout, brushes, text: .widget.txt / .json);
  - .locres (Localization/Game/<culture>/Game.locres) when one is available.

  python3 -I tools/ue4_cooked.py info ASSET.uasset [--props]       tables (+ properties; a widget's outline)
  python3 -I tools/ue4_cooked.py textures SRC_DIR OUT_DIR           every texture under SRC_DIR -> png (mirrored)
  python3 -I tools/ue4_cooked.py meshes SRC_DIR OUT_DIR [--pskx]    every StaticMesh -> obj (+ pskx)
  python3 -I tools/ue4_cooked.py sounds SRC_DIR OUT_DIR [--awb CRIWARE_DIR ...]   every ACB -> wav + cues.json
  python3 -I tools/ue4_cooked.py strings SRC_DIR OUT.json           every StringTable
  python3 -I tools/ue4_cooked.py locres GAME.locres OUT.json
  python3 -I tools/ue4_cooked.py refs SRC_DIR OUT.json              per asset: class, exports, imported objects
  python3 -I tools/ue4_cooked.py library OUT_DIR SRC_DIR... [--awb CRIWARE_DIR ...]  all of it + props/ + index.json
  python3 -I tools/ue4_cooked.py sheet OUT.png PNG_OR_DIR... [--size 128] [--cols 10] [--match SUBSTR ...]
  python3 -I tools/ue4_cooked.py render MESH.obj|MESH.pskx OUT.png [--tex PNG]

library: every SRC_DIR holds paths relative to /Game/ (Character/..., GUI/..., L10N/en/...); the output mirrors them.

Run with -I: the assets are untrusted data. Nothing here is game data; the outputs are, and never go in the repo.
"""
import io
import json
import os
import re
import struct
import subprocess
import sys
import hashlib

import numpy as np

TAG = 0x9E2A83C1
PKG_FILTER_EDITOR_ONLY = 0x80000000


# ----------------------------------------------------------------------------------------------------------------
# package

class Reader:
    def __init__(self, b, o=0):
        self.b, self.o = b, o

    def i32(self):
        v = struct.unpack_from('<i', self.b, self.o)[0]
        self.o += 4
        return v

    def u32(self):
        v = struct.unpack_from('<I', self.b, self.o)[0]
        self.o += 4
        return v

    def i64(self):
        v = struct.unpack_from('<q', self.b, self.o)[0]
        self.o += 8
        return v

    def u16(self):
        v = struct.unpack_from('<H', self.b, self.o)[0]
        self.o += 2
        return v

    def raw(self, n):
        v = self.b[self.o:self.o + n]
        self.o += n
        return v

    def fstring(self):
        n = self.i32()
        if n == 0:
            return ''
        if n < 0:
            if -n > 1 << 20:
                raise ValueError('bad FString')
            s = self.raw(-2 * n).decode('utf-16-le', 'replace')
        else:
            if n > 1 << 20:
                raise ValueError('bad FString')
            s = self.raw(n).decode('utf-8', 'replace')
        return s.rstrip('\0')


def read_fstring(b, o):
    """(string, end) or (None, o) when b[o:] isn't a plausible FString"""
    if o + 4 > len(b):
        return None, o
    n = struct.unpack_from('<i', b, o)[0]
    if n == 0:
        return '', o + 4
    if 0 < n < 4096 and o + 4 + n <= len(b) and b[o + 3 + n] == 0:
        try:
            return b[o + 4:o + 3 + n].decode('utf-8'), o + 4 + n
        except UnicodeDecodeError:
            return None, o
    if -4096 < n < 0 and o + 4 - 2 * n <= len(b) and b[o + 2 - 2 * n:o + 4 - 2 * n] == b'\0\0':
        try:
            return b[o + 4:o + 2 - 2 * n].decode('utf-16-le'), o + 4 - 2 * n
        except UnicodeDecodeError:
            return None, o
    return None, o


class Package:
    """a cooked package: path is the .uasset (its .uexp / .ubulk next to it)"""

    def __init__(self, path):
        self.path = path
        base = path[:-7] if path.endswith('.uasset') else os.path.splitext(path)[0]
        self.base = base
        self.name = os.path.basename(base)
        self.head = open(base + '.uasset', 'rb').read()
        self.uexp = open(base + '.uexp', 'rb').read() if os.path.exists(base + '.uexp') else b''
        self._ubulk = None
        r = Reader(self.head)
        if r.u32() != TAG:
            raise ValueError('not a uasset')
        self.legacy = r.i32()
        if self.legacy != -4:
            r.i32()                                          # LegacyUE3Version
        self.ue4ver = r.i32()
        self.licensee = r.i32()
        if self.legacy <= -2:
            n = r.i32()
            r.raw(n * (20 if self.legacy <= -5 else 8))       # custom versions (guid, version)
        self.header_size = r.i32()
        self.folder = r.fstring()
        self.flags = r.u32()
        if not self.flags & PKG_FILTER_EDITOR_ONLY:
            r.fstring()                                      # LocalizationId (editor packages only)
        name_count, name_off = r.i32(), r.i32()
        r.i32(), r.i32()                                     # gatherable text data
        export_count, export_off = r.i32(), r.i32()
        import_count, import_off = r.i32(), r.i32()
        depends_off = r.i32()
        r.i32(), r.i32(), r.i32(), r.i32()                   # soft package refs, searchable names, thumbnails
        self.guid = r.raw(16)
        gens = r.i32()
        r.raw(8 * gens)
        for _ in range(2):                                   # saved-by / compatible-with engine version
            r.raw(10)
            r.fstring()
        r.u32()                                              # compression flags
        if r.i32():
            raise ValueError('compressed package')
        r.u32()                                              # package source
        for _ in range(r.i32()):
            r.fstring()                                      # additional packages to cook
        if self.legacy > -7:
            r.i32()                                          # texture allocations
        r.i32()                                              # asset registry data offset
        self.bulk_start = r.i64()
        # names
        r = Reader(self.head, name_off)
        self.names = []
        for _ in range(name_count):
            self.names.append(r.fstring())
            r.u32()                                          # hashes (UE 4.22+)
        # imports: ClassPackage, ClassName, Outer, ObjectName (28 bytes)
        isz = 28
        if import_count and export_off > import_off and (export_off - import_off) % import_count == 0:
            isz = (export_off - import_off) // import_count
        self.imports = []
        for k in range(import_count):
            r = Reader(self.head, import_off + k * isz)
            cpkg, cname = self._fname(r), self._fname(r)
            outer = r.i32()
            self.imports.append({'class_package': cpkg, 'class': cname, 'outer': outer, 'name': self._fname(r)})
        # exports (104 bytes in UE 4.2x)
        esz = 104
        if export_count and depends_off > export_off and (depends_off - export_off) % export_count == 0:
            esz = (depends_off - export_off) // export_count
        self.exports = []
        for k in range(export_count):
            r = Reader(self.head, export_off + k * esz)
            cls, sup, tmpl, outer = r.i32(), r.i32(), r.i32(), r.i32()
            name = self._fname(r)
            oflags = r.u32()
            size, off = r.i64(), r.i64()
            self.exports.append({'class_index': cls, 'super': sup, 'template': tmpl, 'outer': outer, 'name': name,
                                 'object_flags': oflags, 'size': size, 'offset': off,
                                 'class': self.obj_name(cls)})

    def _fname(self, r):
        i, n = r.i32(), r.i32()
        s = self.names[i] if 0 <= i < len(self.names) else '?%d' % i
        return s if n == 0 else '%s_%d' % (s, n - 1)

    def obj_name(self, idx):
        if idx < 0:
            return self.imports[-idx - 1]['name']
        if idx > 0:
            return self.exports[idx - 1]['name'] if idx - 1 < len(getattr(self, 'exports', [])) else '?'
        return ''

    def import_path(self, k):
        """outer chain of import k: (package path, object name)"""
        imp = self.imports[k]
        o = imp['outer']
        chain = [imp['name']]
        while o < 0:
            chain.append(self.imports[-o - 1]['name'])
            o = self.imports[-o - 1]['outer']
        chain.reverse()
        return chain[0], '.'.join(chain[1:])

    @property
    def ubulk(self):
        if self._ubulk is None:
            p = self.base + '.ubulk'
            self._ubulk = open(p, 'rb').read() if os.path.exists(p) else b''
        return self._ubulk

    def export_data(self, k):
        e = self.exports[k]
        o = e['offset'] - self.header_size
        return self.uexp[o:o + e['size']]

    def main_export(self):
        """the asset's own export (named like the package; a blueprint's generated class NAME_C), else the biggest"""
        for want in (self.name, self.name + '_C'):
            for k, e in enumerate(self.exports):
                if e['name'] == want:
                    return k
        return max(range(len(self.exports)), key=lambda k: self.exports[k]['size']) if self.exports else None

    @property
    def asset_class(self):
        k = self.main_export()
        return self.exports[k]['class'] if k is not None else ''

    def referenced_objects(self):
        """[(package path, class, object name)] of the imports that are objects in other /Game packages"""
        out = []
        for k, imp in enumerate(self.imports):
            if imp['class'] == 'Package':
                continue
            pkg, obj = self.import_path(k)
            if pkg.startswith('/Game/'):
                out.append((pkg, imp['class'], obj))
        return out

    def info(self):
        return {'name': self.name, 'class': self.asset_class, 'legacy': self.legacy, 'ue4ver': self.ue4ver,
                'header_size': self.header_size, 'uexp': len(self.uexp), 'ubulk': len(self.ubulk),
                'names': self.names, 'imports': self.imports, 'exports': self.exports}


def iter_assets(src):
    for root, dirs, files in os.walk(src):
        dirs.sort()
        for f in sorted(files):
            if f.endswith('.uasset'):
                yield os.path.join(root, f)


def open_package(path):
    try:
        return Package(path)
    except Exception as e:                                   # not a package we can read
        print('skip %s: %s' % (path, e), file=sys.stderr)
        return None


# ----------------------------------------------------------------------------------------------------------------
# textures

# pixel format -> (decoder, bytes per 4x4 block or per pixel, block-compressed)
PIXEL_FORMATS = {
    'PF_DXT1': ('BC1', 8, True), 'PF_DXT3': ('BC2', 16, True), 'PF_DXT5': ('BC3', 16, True),
    'PF_BC4': ('BC4', 8, True), 'PF_BC5': ('BC5', 16, True), 'PF_BC6H': ('BC6H', 16, True),
    'PF_BC7': ('BC7', 16, True),
    'PF_B8G8R8A8': ('BGRA8', 4, False), 'PF_R8G8B8A8': ('RGBA8', 4, False), 'PF_A8R8G8B8': ('ARGB8', 4, False),
    'PF_G8': ('L8', 1, False), 'PF_A8': ('A8', 1, False), 'PF_L8': ('L8', 1, False), 'PF_G16': ('L16', 2, False),
    'PF_R8G8': ('RG8', 2, False), 'PF_V8U8': ('RG8', 2, False),
    'PF_FloatRGBA': ('RGBA16F', 8, False), 'PF_FloatRGB': ('RGB11F', 4, False), 'PF_R16F': ('R16F', 2, False),
    'PF_R32_FLOAT': ('R32F', 4, False), 'PF_A32B32G32R32F': ('RGBA32F', 16, False),
}
DXGI = {'BC1': 71, 'BC2': 74, 'BC3': 77, 'BC4': 80, 'BC5': 83, 'BC6H': 95, 'BC7': 98}

BULK_END_OF_FILE, BULK_INLINE, BULK_SEPARATE, BULK_SIZE64, BULK_UNUSED = 0x1, 0x40, 0x100, 0x2000, 0x20


def mip_bytes(fmt, w, h):
    dec, bpb, bc = PIXEL_FORMATS[fmt]
    if bc:
        return max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * bpb
    return w * h * bpb


def _dds(data, w, h, dec):
    hdr = b'DDS ' + struct.pack('<7I', 124, 0x1007 | 0x80000, h, w, len(data), 0, 1) + b'\0' * 44
    hdr += struct.pack('<II', 32, 4) + b'DX10' + b'\0' * 20 + struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    hdr += struct.pack('<5I', DXGI[dec], 3, 0, 1, 0)
    return hdr + data


def _half_to_u8(a):
    f = np.nan_to_num(a.astype(np.float32), nan=0.0, posinf=1.0, neginf=0.0)
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)


def decode_image(data, w, h, fmt):
    """one 2D image (mip / slice) -> PIL image"""
    from PIL import Image
    dec, _bpb, bc = PIXEL_FORMATS[fmt]
    if bc:
        im = Image.open(io.BytesIO(_dds(bytes(data), w, h, dec)))
        im.load()
        if dec == 'BC5':                                     # normal map: X, Y -> rebuild Z
            a = np.asarray(im.convert('RGB')).astype(np.float32) / 127.5 - 1
            z = np.sqrt(np.clip(1 - a[..., 0] ** 2 - a[..., 1] ** 2, 0, 1))
            a[..., 2] = z
            im = Image.fromarray(((a + 1) * 127.5 + 0.5).clip(0, 255).astype(np.uint8), 'RGB')
        return im
    n = w * h
    if dec == 'BGRA8':
        return Image.frombytes('RGBA', (w, h), bytes(data), 'raw', 'BGRA')
    if dec == 'RGBA8':
        return Image.frombytes('RGBA', (w, h), bytes(data))
    if dec == 'ARGB8':
        return Image.frombytes('RGBA', (w, h), bytes(data), 'raw', 'ARGB')
    if dec in ('L8', 'A8'):
        return Image.frombytes('L', (w, h), bytes(data))
    if dec == 'L16':
        return Image.fromarray((np.frombuffer(data, '<u2', n).reshape(h, w) >> 8).astype(np.uint8), 'L')
    if dec == 'RG8':
        a = np.frombuffer(data, 'u1', n * 2).reshape(h, w, 2)
        return Image.fromarray(np.dstack([a, np.zeros((h, w), np.uint8)]), 'RGB')
    if dec == 'RGBA16F':
        return Image.fromarray(_half_to_u8(np.frombuffer(data, '<f2', n * 4).reshape(h, w, 4)), 'RGBA')
    if dec == 'RGBA32F':
        return Image.fromarray(_half_to_u8(np.frombuffer(data, '<f4', n * 4).reshape(h, w, 4)), 'RGBA')
    if dec == 'R16F':
        return Image.fromarray(_half_to_u8(np.frombuffer(data, '<f2', n).reshape(h, w)), 'L')
    if dec == 'R32F':
        return Image.fromarray(_half_to_u8(np.frombuffer(data, '<f4', n).reshape(h, w)), 'L')
    if dec == 'RGB11F':                                      # R11G11B10 float
        v = np.frombuffer(data, '<u4', n).reshape(h, w)

        def uf(bits, mbits):
            e = (bits >> mbits) & 0x1F
            m = bits & ((1 << mbits) - 1)
            return np.where(e == 0, m / (1 << mbits) * 2.0 ** -14, (1 + m / (1 << mbits)) * 2.0 ** (e.astype(np.float64) - 15))
        rgb = np.dstack([uf(v & 0x7FF, 6), uf((v >> 11) & 0x7FF, 6), uf(v >> 22, 5)])
        return Image.fromarray(_half_to_u8(rgb), 'RGB')
    raise ValueError('format %s not decoded' % fmt)


def find_pixel_formats(b):
    """[(offset of the FString's length, format)] of every known PF_ FString in b"""
    out = []
    for m in re.finditer(rb'PF_[A-Za-z0-9_]+\0', b):
        i = m.start()
        n = struct.unpack_from('<i', b, i - 4)[0] if i >= 4 else 0
        name = m.group()[:-1].decode()
        if n == len(name) + 1 and name in PIXEL_FORMATS:
            out.append((i - 4, name))
    return out


class TextureData:
    """FTexturePlatformData: size, format, slices / cube, mips [(w, h, depth, bytes or None)]"""

    def __init__(self, pkg, at, fmt):
        self.format = fmt
        b = pkg.uexp
        self.w, self.h, packed = struct.unpack_from('<iiI', b, at - 12)
        self.cube = bool(packed & 0x80000000)
        self.slices = (packed & 0x3FFFFFFF) or 1                 # NumSlices (+ bit 30 bHasOptData, bit 31 cube)
        o = at + 4 + len(fmt) + 1
        if packed & 0x40000000:
            o += 8                                           # FOptTexturePlatformData
        self.mips = []
        self.notes = []
        try:
            self._mips_stock(pkg, o)
        except Exception as e:                               # the header didn't follow stock UE4: sizes only
            self.notes.append('mip table: %s; mip 0 found by size' % e)
            self.mips = []
        if not self.mips or self.mips[0][3] is None:
            d = self._mip0_by_size(pkg, o)
            if d is None:
                raise ValueError('mip 0 not found')
            self.mips = [(self.w, self.h, 1, d)]

    def _mips_stock(self, pkg, o):
        b = pkg.uexp
        r = Reader(b, o)
        first, n = r.i32(), r.i32()
        if not (0 <= first < 20 and 0 < n <= 20):
            raise ValueError('mip count %d / %d' % (first, n))
        for _ in range(n):
            cooked = r.i32()
            if cooked not in (0, 1):
                raise ValueError('bCooked %d' % cooked)
            flags = r.u32()
            if flags & BULK_SIZE64:
                count, size = r.i64(), r.i64()
            else:
                count, size = r.i32(), r.i32()
            off = r.i64()
            data = None
            if flags & BULK_UNUSED or size <= 0:
                data = None
            elif flags & BULK_SEPARATE:
                ub = pkg.ubulk
                if 0 <= off and off + size <= len(ub):
                    data = ub[off:off + size]
            elif flags & BULK_INLINE or not flags & BULK_END_OF_FILE:
                data = r.raw(size)
            else:                                            # payload at the end of the .uexp
                for base in (pkg.header_size, 0):
                    q = off - base
                    if 0 <= q and q + size <= len(b):
                        data = b[q:q + size]
                        break
            w, h = r.i32(), r.i32()
            depth = r.i32()
            if not (0 < w <= 16384 and 0 < h <= 16384 and 0 < depth <= 4096):
                raise ValueError('mip size %d x %d x %d' % (w, h, depth))
            self.mips.append((w, h, depth, data))
        # the first mip that has data and the size its format needs
        for k, (w, h, d, data) in enumerate(self.mips):
            need = mip_bytes(self.format, w, h) * max(d, self.slices if self.cube else 1)
            if data is not None and len(data) >= need:
                self.mips = self.mips[k:]
                return
        self.mips = []

    def _mip0_by_size(self, pkg, o):
        n = mip_bytes(self.format, self.w, self.h) * (6 if self.cube else self.slices)
        ub = pkg.ubulk
        if len(ub) >= n:
            return ub[:n]
        b = pkg.uexp
        for k in range(o, len(b) - n - 12):
            if struct.unpack_from('<iii', b, k + n) == (self.w, self.h, 1):
                return b[k:k + n]
        return None

    def images(self):
        """[(suffix, PIL image)]: one, or the six cube faces (+X -X +Y -Y +Z -Z) / the slices"""
        w, h, depth, data = self.mips[0]
        one = mip_bytes(self.format, w, h)
        count = 6 if self.cube else max(depth, 1) if depth > 1 else 1
        if count == 1:
            return [('', decode_image(data[:one], w, h, self.format))]
        names = ['px', 'nx', 'py', 'ny', 'pz', 'nz'] if self.cube else ['%02d' % k for k in range(count)]
        return [('_' + names[k], decode_image(data[k * one:(k + 1) * one], w, h, self.format)) for k in range(count)]

    def image(self):
        """one PIL image: a cube as a 4 x 3 cross, slices stacked"""
        from PIL import Image
        ims = self.images()
        if len(ims) == 1:
            return ims[0][1]
        w, h = ims[0][1].size
        if self.cube:
            out = Image.new('RGBA', (4 * w, 3 * h), (0, 0, 0, 0))
            at = {'px': (2, 1), 'nx': (0, 1), 'py': (1, 0), 'ny': (1, 2), 'pz': (1, 1), 'nz': (3, 1)}
            for s, im in ims:
                c, r = at[s[1:]]
                out.paste(im.convert('RGBA'), (c * w, r * h))
            return out
        out = Image.new('RGBA', (w, h * len(ims)))
        for k, (_s, im) in enumerate(ims):
            out.paste(im.convert('RGBA'), (0, k * h))
        return out


def texture(pkg):
    """TextureData of a Texture2D / TextureCube package (the last platform data: the cooked one)"""
    pfs = find_pixel_formats(pkg.uexp)
    if not pfs:
        raise ValueError('no pixel format')
    err = None
    for at, fmt in pfs:
        try:
            return TextureData(pkg, at, fmt)
        except Exception as e:
            err = e
    raise err


def is_texture(pkg):
    return pkg.asset_class in ('Texture2D', 'TextureCube', 'Texture2DArray', 'VolumeTexture', 'LightMapTexture2D',
                               'TextureRenderTarget2D')


def export_textures(src, out, log=print):
    """every texture under src -> out/<same relative path>.png; returns [index entries]"""
    entries = []
    for p in iter_assets(src):
        pkg = open_package(p)
        if pkg is None or not is_texture(pkg):
            continue
        rel = os.path.relpath(pkg.base, src)
        dst = os.path.join(out, rel + '.png')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            t = texture(pkg)
            im = t.image()
            im.save(dst, optimize=False, compress_level=6)
            entries.append({'type': 'texture', 'src': rel, 'out': os.path.relpath(dst, out), 'class': pkg.asset_class,
                            'format': t.format, 'size': [t.w, t.h], 'cube': t.cube,
                            'mip0': list(im.size), 'mips_in_file': len(t.mips), 'notes': t.notes})
        except Exception as e:
            log('FAIL %s: %s' % (rel, e))
            entries.append({'type': 'texture', 'src': rel, 'error': str(e)})
    return entries


# ----------------------------------------------------------------------------------------------------------------
# static meshes

def _half(b, o, n):
    return np.frombuffer(b, '<f2', n, o).astype(np.float64)


def _unpack_normals(raw):
    """FPackedNormal x 4 bytes -> (vectors, w). UE 4.20+ stores them signed (x / 127); earlier biased (x / 127.5 - 1):
    pick the one whose vectors are unit length"""
    a = np.frombuffer(raw, 'u1').reshape(-1, 4).astype(np.float64)
    s = np.where(a > 127, a - 256, a) / 127.0
    u = a / 127.5 - 1
    es = np.abs(np.linalg.norm(s[:, :3], axis=1) - 1).mean()
    eu = np.abs(np.linalg.norm(u[:, :3], axis=1) - 1).mean()
    v = s if es <= eu else u
    return v[:, :3], v[:, 3]


class MeshLOD:
    def __init__(self):
        self.positions = self.normals = self.tangents = None
        self.uvs = []
        self.colors = None
        self.indices = None
        self.sections = []       # [(material index, first index, triangles, min vertex, max vertex)]


def _vertex_buffers(b, o):
    """parse from a FPositionVertexBuffer at o: -> (MeshLOD, end) or None"""
    r = Reader(b, o)
    stride, n, esz, cnt = r.i32(), r.i32(), r.i32(), r.i32()
    if not (stride == 12 and esz == 12 and n == cnt and 0 < n < 4_000_000 and o + 16 + 12 * n <= len(b)):
        return None
    lod = MeshLOD()
    pos = np.frombuffer(b, '<f4', 3 * n, r.o).reshape(n, 3).astype(np.float64)
    if not np.isfinite(pos).all() or np.abs(pos).max() > 1e7:
        return None
    lod.positions = pos
    r.o += 12 * n
    # FStaticMeshVertexBuffer
    r.raw(2)                                                 # strip flags
    ntex, nv, full_uv, hi_tan = r.i32(), r.i32(), r.i32(), r.i32()
    if not (1 <= ntex <= 8 and nv == n and full_uv in (0, 1) and hi_tan in (0, 1)):
        return None
    tsz, tcnt = r.i32(), r.i32()
    if tcnt != n or tsz not in (8, 16):
        return None
    traw = r.raw(tsz * n)
    if tsz == 8:
        t = np.frombuffer(traw, 'u1').reshape(n, 8)
        lod.tangents, _ = _unpack_normals(t[:, :4].tobytes())
        lod.normals, _ = _unpack_normals(t[:, 4:].tobytes())
    else:                                                    # high precision: 2 x 4 int16
        t = np.frombuffer(traw, '<i2').reshape(n, 8).astype(np.float64) / 32767.0
        lod.tangents, lod.normals = t[:, :3], t[:, 4:7]
    usz, ucnt = r.i32(), r.i32()
    per = 8 if full_uv else 4
    if usz * ucnt != per * ntex * n or ucnt not in (n, n * ntex):
        return None
    uraw = r.raw(usz * ucnt)
    uv = (np.frombuffer(uraw, '<f4').astype(np.float64) if full_uv else _half(uraw, 0, 2 * ntex * n)).reshape(n, ntex, 2)
    lod.uvs = [uv[:, k] for k in range(ntex)]
    # FColorVertexBuffer
    r.raw(2)
    cstride, cn = r.i32(), r.i32()
    if cn:
        if cn != n:
            return None
        csz, ccnt = r.i32(), r.i32()
        lod.colors = np.frombuffer(r.raw(csz * ccnt), 'u1').reshape(n, 4)[:, [2, 1, 0, 3]]   # BGRA -> RGBA
    # FRawStaticIndexBuffer
    b32 = r.i32()
    isz, icnt = r.i32(), r.i32()
    if b32 not in (0, 1) or isz != 1 or icnt <= 0 or icnt % (4 if b32 else 2):
        return None
    idx = np.frombuffer(r.raw(icnt), '<u4' if b32 else '<u2').astype(np.int64)
    if len(idx) % 3 or idx.max() >= n:
        return None
    lod.indices = idx.reshape(-1, 3)
    return lod, r.o


def _sections(b, end, nidx, nverts):
    """the FStaticMeshSection array ending a little before the vertex buffers (at end): matched on the index count"""
    best = None
    for stride in (36, 32, 40, 28, 44):
        for k in range(1, 65):
            for gap in range(0, 33):
                start = end - gap - k * stride
                if start < 4:
                    break
                if struct.unpack_from('<i', b, start - 4)[0] != k:
                    continue
                secs, ok, nxt = [], True, 0
                for s in range(k):
                    mi, fi, nt, mn, mx = struct.unpack_from('<iIIII', b, start + s * stride)
                    if not (0 <= mi < 256 and fi == nxt and mn <= mx < nverts):
                        ok = False
                        break
                    nxt = fi + 3 * nt
                    secs.append((mi, fi, nt, mn, mx))
                if ok and nxt == nidx:
                    if best is None or gap < best[0]:
                        best = (gap, secs)
        if best:
            return best[1]
    return [(0, 0, nidx // 3, 0, nverts - 1)]


def static_mesh(pkg):
    """[MeshLOD] of a StaticMesh package, LOD 0 first; .materials = the StaticMaterials in slot order"""
    k = pkg.main_export()
    e = pkg.exports[k]
    lo = e['offset'] - pkg.header_size
    b = pkg.uexp
    data = b[lo:lo + e['size']]
    lods = []
    o = 0
    while True:
        o = data.find(b'\x0c\0\0\0', o)
        if o < 0:
            break
        got = _vertex_buffers(data, o)
        if got is None:
            o += 1
            continue
        lod, end = got
        lod.sections = _sections(data, o, lod.indices.size, len(lod.positions))
        lods.append(lod)
        o = end
    if not lods:
        raise ValueError('no vertex buffer found')
    # material slots: StaticMaterials (tagged properties: authoritative); else the material imports referenced in
    # the property block, in order
    props, _end = export_properties(pkg, k)
    sm = props.get('StaticMaterials') if isinstance(props, dict) else None
    order = []
    if isinstance(sm, dict) and sm.get('items'):
        for it in sm['items']:
            mi = (it or {}).get('MaterialInterface') if isinstance(it, dict) else None
            order.append(mi.split('.')[-1] if isinstance(mi, str) else (it or {}).get('MaterialSlotName') or 'None')
    if not order:
        mats = {-(i + 1): imp['name'] for i, imp in enumerate(pkg.imports)
                if 'Material' in imp['class'] and imp['class'] != 'Package'}
        occ = []
        first_lod = data.find(struct.pack('<4i', 12, len(lods[0].positions), 12, len(lods[0].positions)))
        for q in range(0, max(0, first_lod - 4)):
            v = struct.unpack_from('<i', data, q)[0]
            if v in mats:
                nm = struct.unpack_from('<i', data, q + 4)[0] if q + 8 <= len(data) else -1
                if 0 <= nm < len(pkg.names):
                    occ.append(mats[v])
        slots = max(s[0] for lod in lods for s in lod.sections) + 1
        order = list(dict.fromkeys(occ))
        if len(occ) == slots:                                # a material used in two slots
            order = occ
        if not order:
            order = sorted(mats.values())
    for lod in lods:
        lod.materials = order
    return lods


MIRROR = np.array([1.0, -1.0, 1.0])     # UE (left-handed) -> right-handed Z up: Y negated, as umodel / FModel export


def write_obj(lod, path, name='mesh', scale=1.0):
    """OBJ, right-handed Z up as umodel's psk (UE's Y negated, the winding turned to counter-clockwise), centimetres x
    scale; one group per section with its material slot name (.mtl next to it); UV v flipped (OBJ's origin is bottom)"""
    mats = getattr(lod, 'materials', [])
    base = os.path.splitext(path)[0]
    with open(base + '.mtl', 'w') as f:
        for i in range(max([s[0] for s in lod.sections] + [len(mats) - 1]) + 1):
            f.write('newmtl %s\n' % (mats[i] if i < len(mats) else 'mat%d' % i))
    with open(path, 'w') as f:
        f.write('# %s (ue4_cooked.py: right-handed Z up = UE with Y negated, centimetres x %g)\nmtllib %s\n'
                % (name, scale, os.path.basename(base) + '.mtl'))
        for p in lod.positions * MIRROR * scale:
            f.write('v %.6f %.6f %.6f\n' % tuple(p))
        uv = lod.uvs[0] if lod.uvs else np.zeros((len(lod.positions), 2))
        for t in uv:
            f.write('vt %.6f %.6f\n' % (t[0], 1 - t[1]))
        for nrm in lod.normals * MIRROR:
            f.write('vn %.4f %.4f %.4f\n' % tuple(nrm))
        for mi, fi, nt, _mn, _mx in lod.sections:
            f.write('g %s_%d\nusemtl %s\n' % (name, mi, mats[mi] if mi < len(mats) else 'mat%d' % mi))
            for a, b_, c in lod.indices[fi // 3:fi // 3 + nt] + 1:
                f.write('f %d/%d/%d %d/%d/%d %d/%d/%d\n' % (a, a, a, c, c, c, b_, b_, b_))


def write_pskx(lod, path):
    """a static .pskx as umodel writes it (UE's Y negated, faces a, c, b; PNTS / VTXW / FACE / MATT, empty REFSKELT /
    RAWWEIGHTS, VERTEXCOLOR, VTXNORMS, EXTRAUVSn): the first upload's format (checked against its 56 Ch101 effect
    meshes: same triangles, positions, UVs and winding), which ue4_fighter.Psk reads"""
    n = len(lod.positions)
    mats = getattr(lod, 'materials', [])
    out = bytearray()

    def chunk(cid, size, count, payload):
        out.extend(cid.encode().ljust(20, b'\0') + struct.pack('<iii', 20100422, size, count) + payload)
    chunk('ACTRHEAD', 0, 0, b'')
    chunk('PNTS0000', 12, n, (lod.positions * MIRROR).astype('<f4').tobytes())
    uv = lod.uvs[0] if lod.uvs else np.zeros((n, 2))
    w = bytearray()
    for i in range(n):
        w += struct.pack('<HHffBBH', i, 0, uv[i, 0], uv[i, 1], 0, 0, 0)
    chunk('VTXW0000', 16, n, bytes(w))
    fmat = np.zeros(len(lod.indices), np.int64)
    for mi, fi, nt, _a, _b in lod.sections:
        fmat[fi // 3:fi // 3 + nt] = mi
    f = bytearray()
    for (a, b_, c), m in zip(lod.indices, fmat):
        f += struct.pack('<HHHBBI', a, c, b_, m, 0, 0)       # umodel writes the winding reversed
    chunk('FACE0000', 12, len(lod.indices), bytes(f))
    nm = max([s[0] for s in lod.sections] + [len(mats) - 1]) + 1
    chunk('MATT0000', 88, nm, b''.join((mats[i] if i < len(mats) else 'mat%d' % i).encode()[:63].ljust(64, b'\0')
                                        + b'\0' * 24 for i in range(nm)))
    chunk('REFSKELT', 120, 0, b'')                          # umodel writes empty ones for a static mesh
    chunk('RAWWEIGHTS', 12, 0, b'')
    if lod.colors is not None:
        chunk('VERTEXCOLOR', 4, n, lod.colors.astype('u1').tobytes())
    chunk('VTXNORMS', 12, n, (lod.normals * MIRROR).astype('<f4').tobytes())
    for k in range(1, len(lod.uvs)):
        chunk('EXTRAUVS%d' % (k - 1), 8, n, lod.uvs[k].astype('<f4').tobytes())
    if n > 65535:
        raise ValueError('pskx: more than 65535 vertices')
    open(path, 'wb').write(bytes(out))


def render_mesh(lod, out_png, tex=None, size=384, view=None, bg=(40, 40, 46), uv_index=0, sections=None):
    """a small software render (orthographic, lambert, texture by UV) -> png; for checking decodes.
    tex: one PIL image, or {section index: image} (sections without one are drawn grey); view = (yaw, pitch)
    degrees, default: facing the mesh's thinnest axis, turned 20 / 15 degrees; sections = the section indices to draw
    (default all)"""
    from PIL import Image
    secs = list(enumerate(lod.sections))
    if sections is not None:
        secs = [(k, sct) for k, sct in secs if k in sections]
    tris = np.concatenate([lod.indices[fi // 3:fi // 3 + nt] for _k, (_m, fi, nt, _a, _b) in secs])
    tsec = np.concatenate([np.full(nt, k) for k, (_m, _fi, nt, _a, _b) in secs])
    used = np.unique(tris)
    ext = lod.positions[used].max(0) - lod.positions[used].min(0)
    if view is None:
        thin = int(np.argmin(ext))
        view = (20, 15) if thin == 0 else (110, 15) if thin == 1 else (20, 75)
    p = lod.positions[used]
    remap = np.zeros(len(lod.positions), np.int64)
    remap[used] = np.arange(len(used))
    tris = remap[tris]
    yaw, pitch = np.radians(view[0]), np.radians(view[1])
    rz = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]])
    rx = np.array([[np.cos(pitch), 0, -np.sin(pitch)], [0, 1, 0], [np.sin(pitch), 0, np.cos(pitch)]])   # tilt about Y
    # UE: X forward, Y right, Z up; after turning, the camera sits at -X looking along +X: screen x = Y, y = Z
    q = p @ rz.T @ rx.T
    sx, sy, dz = q[:, 1], q[:, 2], q[:, 0]          # the camera at -X looking along +X (Y right, Z up)
    lo = np.array([sx.min(), sy.min()])
    span = max(sx.max() - lo[0], sy.max() - lo[1], 1e-6)
    k = (size - 16) / span
    X = (sx - lo[0]) * k + 8 + (size - 16 - (sx.max() - lo[0]) * k) / 2
    Y = size - ((sy - lo[1]) * k + 8 + (size - 16 - (sy.max() - lo[1]) * k) / 2)
    img = np.zeros((size, size, 3), np.float64) + np.array(bg, np.float64)
    zb = np.full((size, size), np.inf)
    texs = tex if isinstance(tex, dict) else {k: tex for k, _s in secs} if tex is not None else {}
    texs = {k: np.asarray(im.convert('RGBA')).astype(np.float64) for k, im in texs.items() if im is not None}
    uv = (lod.uvs[uv_index] if lod.uvs else np.zeros((len(lod.positions), 2)))[used]
    light = np.array([0.4, -0.5, 0.75])
    light /= np.linalg.norm(light)
    nrm = lod.normals[used] @ rz.T @ rx.T if lod.normals is not None else None
    for (a, b_, c), sk in zip(tris, tsec):
        t = texs.get(sk)
        xs, ys = X[[a, b_, c]], Y[[a, b_, c]]
        x0, x1 = int(max(0, np.floor(xs.min()))), int(min(size - 1, np.ceil(xs.max())))
        y0, y1 = int(max(0, np.floor(ys.min()))), int(min(size - 1, np.ceil(ys.max())))
        if x1 < x0 or y1 < y0:
            continue
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not m.any():
            continue
        z = l0 * dz[a] + l1 * dz[b_] + l2 * dz[c]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        m &= z < sub
        if not m.any():
            continue
        if nrm is not None:
            nn = l0[..., None] * nrm[a] + l1[..., None] * nrm[b_] + l2[..., None] * nrm[c]
            nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-9
            sh = 0.35 + 0.65 * np.abs(nn[..., 0] * -light[0] + nn[..., 1] * light[1] + nn[..., 2] * light[2])
        else:
            sh = np.ones_like(z)
        if t is not None:
            u = l0 * uv[a, 0] + l1 * uv[b_, 0] + l2 * uv[c, 0]
            v = l0 * uv[a, 1] + l1 * uv[b_, 1] + l2 * uv[c, 1]
            th, tw = t.shape[:2]
            tu = ((u % 1.0) * tw).astype(int).clip(0, tw - 1)
            tv = ((v % 1.0) * th).astype(int).clip(0, th - 1)
            col = t[tv, tu]
            m &= col[..., 3] >= 128                          # alpha-tested: cut-out pixels draw nothing
            col = col[..., :3]
        else:
            col = np.zeros(z.shape + (3,)) + 200
        sub[m] = z[m]
        img[y0:y1 + 1, x0:x1 + 1][m] = (col * sh[..., None])[m]
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(out_png)


def export_meshes(src, out, pskx=True, log=print):
    entries = []
    for p in iter_assets(src):
        pkg = open_package(p)
        if pkg is None or pkg.asset_class != 'StaticMesh':
            continue
        rel = os.path.relpath(pkg.base, src)
        dst = os.path.join(out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            lods = static_mesh(pkg)
            lod = lods[0]
            write_obj(lod, dst + '.obj', pkg.name)
            ent = {'type': 'static_mesh', 'src': rel, 'out': os.path.relpath(dst + '.obj', out),
                   'vertices': len(lod.positions), 'triangles': len(lod.indices), 'lods': len(lods),
                   'uv_channels': len(lod.uvs), 'vertex_colors': lod.colors is not None,
                   'sections': [list(s) for s in lod.sections], 'materials': lod.materials,
                   'bounds_cm': [lod.positions.min(0).round(3).tolist(), lod.positions.max(0).round(3).tolist()]}
            if pskx and len(lod.positions) <= 65535:
                write_pskx(lod, dst + '.pskx')
                ent['pskx'] = os.path.relpath(dst + '.pskx', out)
            entries.append(ent)
        except Exception as e:
            log('FAIL %s: %s' % (rel, e))
            entries.append({'type': 'static_mesh', 'src': rel, 'error': str(e)})
    return entries


# ----------------------------------------------------------------------------------------------------------------
# CRIWARE: @UTF tables, ACB cue sheets, AFS2 (AWB) archives, HCA

def utf_table(b, o=0):
    """a CRI @UTF table at b[o:] -> (name, [row dicts]); data columns -> bytes (nested tables stay bytes)"""
    if b[o:o + 4] != b'@UTF':
        raise ValueError('not @UTF')
    size = struct.unpack_from('>I', b, o + 4)[0]
    t = b[o + 8:o + 8 + size]
    _ver, rows_off, str_off, data_off, name_off, ncol, stride, nrows = struct.unpack_from('>HHIIIHHI', t, 0)

    def cstr(k):
        e = t.index(b'\0', str_off + k)
        return t[str_off + k:e].decode('utf-8', 'replace')
    fmt = {0: ('>B', 1), 1: ('>b', 1), 2: ('>H', 2), 3: ('>h', 2), 4: ('>I', 4), 5: ('>i', 4), 6: ('>Q', 8),
           7: ('>q', 8), 8: ('>f', 4), 9: ('>d', 8), 0xA: ('>I', 4), 0xB: ('>II', 8)}

    def value(typ, q):
        f, n = fmt[typ]
        v = struct.unpack_from(f, t, q)
        if typ == 0xA:
            return cstr(v[0]), n
        if typ == 0xB:
            return t[data_off + v[0]:data_off + v[0] + v[1]], n
        return v[0], n
    cols, q = [], 24
    for _ in range(ncol):
        flags = t[q]
        q += 1
        name = ''
        if flags & 0x10:
            name = cstr(struct.unpack_from('>I', t, q)[0])
            q += 4
        const = None
        if flags & 0x20:
            const, n = value(flags & 0xF, q)
            q += n
        cols.append((name, flags, const))
    rows = []
    for r in range(nrows):
        q = rows_off + r * stride
        row = {}
        for name, flags, const in cols:
            if flags & 0x40:
                row[name], n = value(flags & 0xF, q)
                q += n
            else:
                row[name] = const
        rows.append(row)
    return cstr(name_off), rows


def afs2(b, o=0):
    """AFS2 archive at b[o:] -> {id: bytes}"""
    if b[o:o + 4] != b'AFS2':
        raise ValueError('not AFS2')
    _v, osz, isz = b[o + 4], b[o + 5], struct.unpack_from('<H', b, o + 6)[0]
    n, align = struct.unpack_from('<IH', b, o + 8)
    ids = [struct.unpack_from('<H' if isz == 2 else '<I', b, o + 16 + k * isz)[0] for k in range(n)]
    q = o + 16 + n * isz
    offs = [struct.unpack_from('<I' if osz == 4 else '<H', b, q + k * osz)[0] for k in range(n + 1)]
    out = {}
    for k in range(n):
        s = offs[k]
        s = (s + align - 1) // align * align
        out[ids[k]] = b[o + s:o + offs[k + 1]]
    return out


def _u16list(d):
    return list(struct.unpack('>%dH' % (len(d) // 2), d)) if isinstance(d, (bytes, bytearray)) else []


class Acb:
    """an ACB cue sheet: cues (name, id) -> waveform indices; embedded AWB"""

    def __init__(self, b, o=0):
        self.name, rows = utf_table(b, o)
        h = rows[0]
        self.header = h

        def tab(k):
            d = h.get(k)
            return utf_table(d)[1] if isinstance(d, (bytes, bytearray)) and d[:4] == b'@UTF' else []
        self.cues, self.cue_names = tab('CueTable'), tab('CueNameTable')
        self.waveforms, self.synths = tab('WaveformTable'), tab('SynthTable')
        self.sequences, self.tracks = tab('SequenceTable'), tab('TrackTable')
        self.track_events = tab('TrackEventTable') or tab('CommandTable')
        awb = h.get('AwbFile')
        self.awb = afs2(awb) if isinstance(awb, (bytes, bytearray)) and awb[:4] == b'AFS2' else {}
        self.stream_awbs = tab('StreamAwbHash')
        self.stream, self.stream_name, self.stream_note = None, None, None

    def _synth_waves(self, si, depth=0):
        out = []
        if depth > 8 or si >= len(self.synths):
            return out
        items = _u16list(self.synths[si].get('ReferenceItems'))
        for k in range(0, len(items) - 1, 2):
            out += self._ref(items[k], items[k + 1], depth + 1)
        return out

    def _sequence_waves(self, qi, depth=0):
        out = []
        if depth > 8 or qi >= len(self.sequences):
            return out
        for ti in _u16list(self.sequences[qi].get('TrackIndex')):
            if ti >= len(self.tracks):
                continue
            ei = self.tracks[ti].get('EventIndex')
            if ei is None or ei == 0xFFFF or ei >= len(self.track_events):
                continue
            cmd = self.track_events[ei].get('Command') or b''
            q = 0
            while q + 3 <= len(cmd):
                code, size = struct.unpack_from('>HB', cmd, q)
                arg = cmd[q + 3:q + 3 + size]
                if code in (2000, 2003) and size >= 4:               # note on: (type, index)
                    typ, idx = struct.unpack_from('>HH', arg, 0)
                    out += self._ref(typ, idx, depth + 1)
                q += 3 + size
        return out

    def _ref(self, typ, idx, depth=0):
        if typ == 1:
            return [idx]
        if typ == 2:
            return self._synth_waves(idx, depth)
        if typ in (3, 8):
            return self._sequence_waves(idx, depth)
        return []

    def cue_list(self):
        """[{'name', 'id', 'waveforms': [waveform table indices]}]"""
        out = []
        for cn in self.cue_names:
            ci = cn.get('CueIndex')
            c = self.cues[ci] if ci is not None and ci < len(self.cues) else {}
            waves = list(dict.fromkeys(self._ref(c.get('ReferenceType'), c.get('ReferenceIndex'))))
            out.append({'name': cn.get('CueName'), 'id': c.get('CueId'), 'waveforms': waves,
                        'length_ms': c.get('Length')})
        return out

    def waveform(self, wi):
        """(info, hca bytes or None)"""
        w = self.waveforms[wi]
        mem = w.get('MemoryAwbId', w.get('Id'))
        info = {'index': wi, 'encode': w.get('EncodeType'), 'streaming': w.get('Streaming'),
                'channels': w.get('NumChannels'), 'rate': w.get('SamplingRate'), 'samples': w.get('NumSamples'),
                'memory_id': mem, 'stream_id': w.get('StreamAwbId')}
        data = self.awb.get(mem) if w.get('Streaming') in (0, 2, None) and mem is not None else None
        if data is None and w.get('Streaming') in (1, 2) and self.stream is not None:
            data = self.stream.get(w.get('StreamAwbId'))
            info['from'] = self.stream_name
        return info, data

    def attach_stream(self, awb_dirs):
        """find the streamed AWB (CriWare folder: <name>.awb, its MD5 = the ACB's StreamAwbHash) in awb_dirs"""
        self.stream, self.stream_name, self.stream_note = None, None, None
        for row in self.stream_awbs:
            name, want = row.get('Name'), row.get('Hash')
            for d in awb_dirs or []:
                p = os.path.join(d, '%s.awb' % name)
                if not os.path.exists(p):
                    continue
                b = open(p, 'rb').read()
                got = hashlib.md5(b).digest()
                if isinstance(want, (bytes, bytearray)) and len(want) == 16 and got != want:
                    self.stream_note = '%s: MD5 differs from the ACB\'s StreamAwbHash (another language / version)' % p
                    continue
                self.stream, self.stream_name = afs2(b), p
                return True
        return False


ENCODE = {0: 'adx', 2: 'hca', 6: 'hca-mx', 7: 'vag', 8: 'atrac3', 9: 'bcwav', 13: 'dsadpcm', 19: 'atrac9'}


def hca_cipher(h):
    """the HCA header's cipher type (0 none, 1 static key, 56 keyed), None if no ciph chunk"""
    if h[:4] not in (b'HCA\0', b'\xc8\xc3\xc1\x00'):
        return None
    hsize = struct.unpack_from('>H', h, 6)[0]
    i = h.find(b'ciph', 0, hsize)
    if i < 0:
        i = h.find(bytes([0x63 | 0x80, 0x69 | 0x80, 0x70 | 0x80, 0x68 | 0x80]), 0, hsize)
    return struct.unpack_from('>H', h, i + 4)[0] if i >= 0 else 0


def hca_to_wav(hca, wav_path, ffmpeg='ffmpeg'):
    """decode HCA with ffmpeg's CRI HCA decoder (6.0+); unencrypted (cipher 0) or the static cipher (1) only"""
    r = subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'hca', '-i', 'pipe:0',
                        '-c:a', 'pcm_s16le', wav_path], input=hca, capture_output=True)
    if r.returncode or not os.path.exists(wav_path):
        raise ValueError('ffmpeg: %s' % r.stderr.decode('utf-8', 'replace').strip()[:200])


def find_acbs(b):
    """offsets of the ACB (@UTF tables named Header with a CueTable column) in b"""
    out = []
    for m in re.finditer(rb'@UTF', b):
        try:
            name, rows = utf_table(b, m.start())
        except Exception:
            continue
        if name == 'Header' and rows and 'CueTable' in rows[0]:
            out.append(m.start())
    return out


def safe_name(s):
    return re.sub(r'[^A-Za-z0-9_.\-]+', '_', s or 'unnamed')[:120]


def export_sounds(src, out, log=print, awb_dirs=None):
    """every SoundAtomCueSheet under src -> out/<rel dir>/<sheet>/<cue>.wav (one per waveform, named after its first
    cue) and cues.json (every cue -> its waveforms, wav, or why not)"""
    entries = []
    for p in iter_assets(src):
        pkg = open_package(p)
        if pkg is None or pkg.asset_class != 'SoundAtomCueSheet':
            continue
        rel = os.path.relpath(pkg.base, src)
        try:
            for e in export_sounds_pkg(pkg, os.path.join(out, os.path.dirname(rel)), out, log, awb_dirs):
                entries.append(dict(e, src=rel))
        except Exception as e:
            log('FAIL %s: %s' % (rel, e))
            entries.append({'src': rel, 'error': str(e)})
    return entries


# ----------------------------------------------------------------------------------------------------------------
# tagged properties (these packages are cooked WITHOUT PKG_UnversionedProperties: every property carries its tag, so
# they parse without mappings; only native structs need their layout here)

PKG_UNVERSIONED_PROPERTIES = 0x2000

NATIVE_STRUCTS = {
    'Vector': '<3f', 'Vector2D': '<2f', 'Vector4': '<4f', 'Rotator': '<3f', 'Quat': '<4f', 'IntPoint': '<2i',
    'IntVector': '<3i', 'LinearColor': '<4f', 'Plane': '<4f', 'DateTime': '<q', 'Timespan': '<q', 'FrameNumber': '<i',
    'Vector2f': '<2f', 'Vector3f': '<3f',
}


class PropReader(Reader):
    def __init__(self, pkg, b, o=0):
        super().__init__(b, o)
        self.pkg = pkg

    def fname(self):
        return self.pkg._fname(self)

    def obj(self):
        i = self.i32()
        return self.pkg.ref_name(i)


def _ref_name(pkg, i):
    if i == 0:
        return None
    if i < 0 and -i - 1 < len(pkg.imports):
        k = -i - 1
        p, o = pkg.import_path(k)
        return '%s:%s' % (pkg.imports[k]['class'], p + ('.' + o if o else ''))
    if 0 < i <= len(pkg.exports):
        return 'export:%d:%s' % (i - 1, pkg.exports[i - 1]['name'])
    return '?%d' % i


Package.ref_name = _ref_name


def read_text(r):
    flags = r.u32()
    ht = struct.unpack_from('<b', r.b, r.o)[0]
    r.o += 1
    if ht == -1:
        has = r.i32()
        return {'text': r.fstring()} if has else {'text': ''}
    if ht == 0:
        ns, key, src = r.fstring(), r.fstring(), r.fstring()
        return {'namespace': ns, 'key': key, 'source': src}
    if ht == 11:
        return {'string_table': r.fname(), 'key': r.fstring()}
    raise ValueError('FText history %d' % ht)


def read_native_struct(r, name, size):
    """a struct serialized natively (no tags); None if unknown"""
    if name in NATIVE_STRUCTS:
        f = NATIVE_STRUCTS[name]
        v = struct.unpack_from(f, r.b, r.o)
        r.o += struct.calcsize(f)
        return list(v) if len(v) > 1 else v[0]
    if name == 'Color':
        b_, g, r_, a = r.raw(4)
        return [r_, g, b_, a]
    if name == 'Guid':
        return r.raw(16).hex()
    if name == 'Box':
        v = struct.unpack_from('<6fB', r.b, r.o)
        r.o += 25
        return {'min': list(v[:3]), 'max': list(v[3:6]), 'valid': v[6]}
    if name == 'Box2D':
        v = struct.unpack_from('<4fB', r.b, r.o)
        r.o += 17
        return {'min': list(v[:2]), 'max': list(v[2:4]), 'valid': v[4]}
    if name in ('SoftObjectPath', 'SoftClassPath', 'StringAssetReference', 'StringClassReference'):
        return {'path': r.fname(), 'sub': r.fstring()}
    if name == 'GameplayTagContainer':
        return [r.fname() for _ in range(r.i32())]
    if name == 'GameplayTag':
        return r.fname()
    if name in ('PerPlatformFloat', 'PerPlatformInt', 'PerPlatformBool'):
        r.i32()                                              # bCooked
        if name == 'PerPlatformFloat':
            r.o += 4
            return struct.unpack_from('<f', r.b, r.o - 4)[0]
        return r.i32()
    if name == 'RichCurveKey':
        v = struct.unpack_from('<3B6f', r.b, r.o)
        r.o += 27
        return {'interp': v[0], 'tangent_mode': v[1], 'weight_mode': v[2], 'time': v[3], 'value': v[4],
                'arrive': v[5], 'leave': v[7]}
    if name == 'MovieSceneFrameRange':
        v = struct.unpack_from('<BiBi', r.b, r.o)
        r.o += 10
        return {'lower': v[1] if v[0] else None, 'upper': v[3] if v[2] else None}
    if name in ('MovieSceneSequenceID', 'MovieSceneTrackIdentifier'):
        return r.u32()
    if name == 'MovieSceneEvaluationKey':
        v = struct.unpack_from('<3I', r.b, r.o)
        r.o += 12
        return list(v)
    return None


def read_value(r, typ, size, tag, end):
    """one property value; tag = the dict of the tag's extra fields"""
    if typ == 'BoolProperty':
        return tag.get('bool')
    if typ in ('IntProperty',):
        return r.i32()
    if typ == 'Int8Property':
        r.o += 1
        return struct.unpack_from('<b', r.b, r.o - 1)[0]
    if typ == 'Int16Property':
        r.o += 2
        return struct.unpack_from('<h', r.b, r.o - 2)[0]
    if typ == 'Int64Property':
        return r.i64()
    if typ == 'UInt16Property':
        return r.u16()
    if typ == 'UInt32Property':
        return r.u32()
    if typ == 'UInt64Property':
        r.o += 8
        return struct.unpack_from('<Q', r.b, r.o - 8)[0]
    if typ == 'FloatProperty':
        r.o += 4
        return struct.unpack_from('<f', r.b, r.o - 4)[0]
    if typ == 'DoubleProperty':
        r.o += 8
        return struct.unpack_from('<d', r.b, r.o - 8)[0]
    if typ == 'ByteProperty':
        if tag.get('enum') in (None, 'None') or size == 1:
            r.o += 1
            return r.b[r.o - 1]
        return r.fname()
    if typ in ('EnumProperty', 'NameProperty'):
        return r.fname()
    if typ == 'StrProperty':
        return r.fstring()
    if typ == 'TextProperty':
        return read_text(r)
    if typ in ('ObjectProperty', 'ClassProperty', 'InterfaceProperty', 'WeakObjectProperty'):
        return r.obj()
    if typ == 'LazyObjectProperty':
        return r.raw(16).hex()
    if typ in ('SoftObjectProperty', 'SoftClassProperty', 'AssetObjectProperty'):
        return {'path': r.fname(), 'sub': r.fstring()}
    if typ == 'DelegateProperty':
        return {'object': r.obj(), 'function': r.fname()}
    if typ in ('MulticastDelegateProperty', 'MulticastInlineDelegateProperty', 'MulticastSparseDelegateProperty'):
        return [{'object': r.obj(), 'function': r.fname()} for _ in range(r.i32())]
    if typ == 'StructProperty':
        st = tag.get('struct')
        start = r.o
        v = read_native_struct(r, st, size)
        if v is not None or st in NATIVE_STRUCTS:
            return v
        r.o = start
        return read_properties(r, end)
    if typ == 'ArrayProperty':
        n = r.i32()
        inner = tag.get('inner')
        if inner == 'StructProperty':
            it = read_tag(r)                                 # the elements' struct tag
            st = it.get('struct')
            out = []
            for _ in range(n):
                s0 = r.o
                v = read_native_struct(r, st, 0)
                if v is None and st not in NATIVE_STRUCTS:
                    r.o = s0
                    v = read_properties(r, end)
                out.append(v)
            return {'struct': st, 'items': out}
        return [read_value(r, inner, 0, {}, end) for _ in range(n)] if inner != 'BoolProperty' else \
            [bool(x) for x in r.raw(n)]
    if typ == 'SetProperty':
        r.i32()
        n = r.i32()
        inner = tag.get('inner')
        if inner == 'StructProperty':
            raise ValueError('set of structs')
        return [read_value(r, inner, 0, {}, end) for _ in range(n)]
    if typ == 'MapProperty':
        rm = r.i32()
        kt, vt = tag.get('inner'), tag.get('value')
        if rm:
            raise ValueError('map keys to remove')
        n = r.i32()
        out = []
        for _ in range(n):
            k = read_properties(r, end) if kt == 'StructProperty' else read_value(r, kt, 0, {}, end)
            v = read_properties(r, end) if vt == 'StructProperty' else read_value(r, vt, 0, {}, end)
            out.append([k, v])
        return out
    raise ValueError('type %s' % typ)


def read_tag(r):
    name = r.fname()
    if name == 'None':
        return None
    typ = r.fname()
    size, idx = r.i32(), r.i32()
    t = {'name': name, 'type': typ, 'size': size, 'index': idx}
    if typ == 'StructProperty':
        t['struct'] = r.fname()
        r.raw(16)
    elif typ == 'BoolProperty':
        t['bool'] = bool(r.raw(1)[0])
    elif typ in ('ByteProperty', 'EnumProperty'):
        t['enum'] = r.fname()
    elif typ in ('ArrayProperty', 'SetProperty'):
        t['inner'] = r.fname()
    elif typ == 'MapProperty':
        t['inner'], t['value'] = r.fname(), r.fname()
    if r.raw(1)[0]:
        r.raw(16)                                            # property guid
    return t


def read_properties(r, end=None):
    """tagged properties until None -> dict (a property with ArrayIndex > 0 -> name[idx]); unparsed values are
    skipped by their size and reported as {'unparsed': type, 'bytes': n}"""
    end = len(r.b) if end is None else end
    out = {}
    while r.o < end:
        t = read_tag(r)
        if t is None:
            break
        start = r.o
        try:
            v = read_value(r, t['type'], t['size'], t, start + t['size'])
            if t['type'] != 'BoolProperty' and r.o != start + t['size']:
                raise ValueError('size mismatch %d != %d' % (r.o - start, t['size']))
        except Exception as e:
            v = {'unparsed': t['type'], 'struct': t.get('struct'), 'bytes': t['size'], 'why': str(e)[:80]}
            r.o = start + t['size']
        key = t['name'] if t['index'] == 0 else '%s[%d]' % (t['name'], t['index'])
        out[key] = v
    return out


def export_properties(pkg, k):
    """(properties dict, offset after them in the export data) of export k; ({}, 0) if they don't parse"""
    data = pkg.export_data(k)
    r = PropReader(pkg, data)
    try:
        return read_properties(r, len(data)), r.o
    except Exception as e:
        return {'error': str(e)[:120]}, 0


def jsonable(v):
    if isinstance(v, bytes):
        return v.hex()
    if isinstance(v, float):
        return round(v, 6) if math_isfinite(v) else str(v)
    if isinstance(v, dict):
        return {k: jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [jsonable(x) for x in v]
    return v


def math_isfinite(x):
    return x == x and x not in (float('inf'), float('-inf'))


def kismet_constants(pkg):
    """the literal constants in each Function export's Kismet bytecode (a scan, not a disassembly: the byte after an
    EX_FloatConst 0x1E / EX_VectorConst 0x23 / EX_IntConst 0x1D / EX_ByteConst 0x24 token read as its operand, kept
    when it looks like one: finite, |x| < 1e6, a short decimal). {function name: [(offset, kind, value)]}. Used for
    MHUR's action blueprints (Cementoss v2.2: the numbers their ExecuteUbergraph uses); each value is a lead to check
    against the graph's meaning, not proof of it."""
    import math
    out = {}
    for k, e in enumerate(pkg.exports):
        if e['class'] != 'Function':
            continue
        d = pkg.export_data(k)
        found = []

        def nice(v):
            return math.isfinite(v) and abs(v) < 1e6 and (v == 0 or abs(v) >= 1e-4) and \
                abs(round(v, 4) - v) < 1e-6 * max(1.0, abs(v))
        i = 0
        while i < len(d) - 4:
            t = d[i]
            if t == 0x1E:
                v = struct.unpack('<f', d[i + 1:i + 5])[0]
                if nice(v) and v != 0:
                    found.append((i, 'float', round(v, 4)))
                    i += 5
                    continue
            elif t == 0x23 and i + 13 <= len(d):
                v = struct.unpack('<3f', d[i + 1:i + 13])
                if all(nice(x) for x in v) and any(v):
                    found.append((i, 'vector', tuple(round(x, 4) for x in v)))
                    i += 13
                    continue
            elif t == 0x1D:
                v = struct.unpack('<i', d[i + 1:i + 5])[0]
                if 0 < abs(v) < 100000:
                    found.append((i, 'int', v))
                    i += 5
                    continue
            i += 1
        out[e['name']] = found
    return out


def dump_package(pkg):
    """every export's class / outer / properties (+ a DataTable's rows, a StringTable's entries)"""
    out = []
    for k, e in enumerate(pkg.exports):
        props, end = export_properties(pkg, k)
        d = {'name': e['name'], 'class': e['class'], 'outer': pkg.obj_name(e['outer']) if e['outer'] else None,
             'properties': props}
        data = pkg.export_data(k)
        if e['class'] == 'DataTable' and end:
            try:
                r = PropReader(pkg, data, end + 4)           # + the object's trailing guid flag
                rows = {}
                for _ in range(r.i32()):
                    row = r.fname()
                    rows[row] = read_properties(r, len(data))
                d['rows'] = rows
            except Exception as ex:
                d['rows_error'] = str(ex)[:120]
        if e['class'] == 'StringTable' and end:
            st = string_table(data, end)
            if st:
                d['string_table'] = st
        out.append(d)
    return jsonable(out)


def string_table(data, o):
    """FStringTable after the properties: namespace, {key: source string}"""
    for q in range(o, min(len(data), o + 16)):
        ns, p = read_fstring(data, q)
        if ns is None or p + 4 > len(data):
            continue
        n = struct.unpack_from('<i', data, p)[0]
        if not 0 <= n < 100000:
            continue
        p += 4
        ent, ok = {}, True
        for _ in range(n):
            k, p = read_fstring(data, p)
            v, p2 = read_fstring(data, p)
            if k is None or v is None:
                ok = False
                break
            ent[k], p = v, p2
        if ok:
            return {'namespace': ns, 'entries': ent}
    return None


# .locres (Content/Localization/Game/<culture>/Game.locres): the translated strings by namespace / key
LOCRES_MAGIC = bytes.fromhex('0e147475674a03fc4a15909dc3377f1b')


def locres(path):
    b = open(path, 'rb').read()
    r = Reader(b)
    ver = 0
    if b[:16] == LOCRES_MAGIC:
        r.o = 16
        ver = b[16]
        r.o = 17
    strings = None
    if ver >= 1:
        so = r.i64()
        if ver >= 3:
            r.u32()                                          # entries count
        q = Reader(b, so)
        strings = []
        for _ in range(q.i32()):
            s = q.fstring()
            if ver >= 2:
                q.i32()                                      # ref count
            strings.append(s)
    out = {}
    for _ in range(r.u32()):
        if ver >= 2:
            r.u32()
        ns = r.fstring()
        d = out.setdefault(ns, {})
        for _ in range(r.u32()):
            if ver >= 2:
                r.u32()
            key = r.fstring()
            r.u32()                                          # source string hash
            d[key] = strings[r.i32()] if strings is not None else r.fstring()
    return out


# ----------------------------------------------------------------------------------------------------------------
# PaperSprite: the sprite's rectangle of its (atlas) texture

def sprite_rect(pkg):
    """(texture object path, (u0, v0, u1, v1) of the baked UVs, source size) of a PaperSprite"""
    props, _ = export_properties(pkg, pkg.main_export())
    tex = props.get('BakedSourceTexture')
    rd = props.get('BakedRenderData') or {}
    items = rd.get('items') if isinstance(rd, dict) else None
    if not tex or not items:
        return None
    uv = np.array([[it[2], it[3]] for it in items])
    return tex.split(':', 1)[1], tuple(uv.min(0).tolist() + uv.max(0).tolist()), props.get('BakedSourceDimension')


def object_to_rel(objpath, mounts):
    """'/Game/GUI/X/T.T' -> the relative asset path under one of mounts {'/Game/GUI/': 'GUI/'}"""
    pkg = objpath.split('.')[0]
    for pre, rel in mounts.items():
        if pkg.startswith(pre):
            return rel + pkg[len(pre):]
    return None


# ----------------------------------------------------------------------------------------------------------------
# UMG widgets (WidgetBlueprintGeneratedClass): the widget tree with each widget's slot layout and brush

def _exp_index(ref):
    if isinstance(ref, str) and ref.startswith('export:'):
        return int(ref.split(':')[1])
    return None


def widget_tree(pkg):
    """the widget tree from WidgetTree.RootWidget: [{name, class, slot, brush, text, ..., children}]"""
    props = {}
    for k in range(len(pkg.exports)):
        props[k] = export_properties(pkg, k)[0]
    roots = [k for k, e in enumerate(pkg.exports) if e['class'] == 'WidgetTree']
    seen = set()

    def node(k, depth=0):
        if k is None or k in seen or depth > 40:
            return None
        seen.add(k)
        e, p = pkg.exports[k], props[k]
        n = {'name': e['name'], 'class': e['class']}
        if p.get('Slot') is not None:
            sp = props.get(_exp_index(p['Slot']), {})
            slot = {key: sp[key] for key in ('LayoutData', 'ZOrder', 'bAutoSize', 'Padding', 'HorizontalAlignment',
                                              'VerticalAlignment', 'Size') if key in sp}
            if slot:
                n['slot'] = slot
        for key in ('Brush', 'WidgetStyle', 'Text', 'Visibility', 'RenderTransform', 'RenderOpacity',
                    'ColorAndOpacity', 'Percent', 'BarFillType', 'FillColorAndOpacity', 'ActiveWidgetIndex',
                    'Font', 'Justification', 'MinDesiredWidth', 'WidthOverride', 'HeightOverride', 'Stretch',
                    'StretchDirection', 'UserSpecifiedScale'):
            if key in p:
                n[key] = p[key]
        if not e['class'].endswith(('Panel', 'Box', 'Switcher', 'Overlay', 'Border', 'Button', 'SizeBox',
                                    'ScaleBox', 'GridPanel', 'UniformGridPanel', 'WrapBox', 'ScrollBox',
                                    'InvalidationBox', 'RetainerBox', 'SafeZone', 'NamedSlot')) and \
                e['class_index'] < 0 and pkg.imports[-e['class_index'] - 1]['class'] == 'WidgetBlueprintGeneratedClass':
            n['user_widget'] = pkg.import_path(-e['class_index'] - 1)[0]
        kids = []
        for s in p.get('Slots', []) or []:
            c = props.get(_exp_index(s), {}).get('Content')
            ch = node(_exp_index(c), depth + 1)
            if ch:
                kids.append(ch)
        if kids:
            n['children'] = kids
        return n
    out = []
    for r in roots:
        rw = props[r].get('RootWidget')
        t = node(_exp_index(rw))
        if t:
            out.append(t)
    # widgets not reached from the root (e.g. a Border's content via its slot)
    for k, e in enumerate(pkg.exports):
        if k not in seen and pkg.obj_name(e['outer']) == 'WidgetTree' and not e['class'].endswith('Slot'):
            t = node(k)
            if t:
                t['detached'] = True
                out.append(t)
    return jsonable(out)


def _resource_names(v, out):
    """every Texture / Material / PaperSprite object path inside a property value"""
    if isinstance(v, str):
        for pre in ('Texture2D:', 'TextureCube:', 'Material:', 'MaterialInstanceConstant:', 'PaperSprite:',
                    'SlateBrushAsset:', 'Font:', 'StaticMesh:', 'TextureRenderTarget2D:'):
            if v.startswith(pre):
                out.add(v)
    elif isinstance(v, dict):
        if set(v) == {'path', 'sub'} and v['path'] and v['path'] != 'None':
            out.add('Soft:' + v['path'])
        for x in v.values():
            _resource_names(x, out)
    elif isinstance(v, list):
        for x in v:
            _resource_names(x, out)
    return out


def widget_outline(tree, indent=0):
    """a text outline of widget_tree(): class, name, anchors / offsets / alignment, brush resource and size"""
    lines = []
    for n in tree:
        bits = ['%s%s %s' % ('  ' * indent, n['class'], n['name'])]
        ld = (n.get('slot') or {}).get('LayoutData')
        if ld:
            off = ld.get('Offsets', {})
            a = ld.get('Anchors', {})
            bits.append('anchors %s-%s off L%g T%g R%g B%g align %s' % (
                a.get('Minimum', [0, 0]), a.get('Maximum', [0, 0]), off.get('Left', 0), off.get('Top', 0),
                off.get('Right', 0), off.get('Bottom', 0), ld.get('Alignment', [0, 0])))
        b = n.get('Brush')
        if isinstance(b, dict):
            res = b.get('ResourceObject')
            bits.append('brush %s %s%s' % ((res or 'none').split('.')[-1], b.get('ImageSize', ''),
                                           ' ' + b['DrawAs'].split('::')[-1] if b.get('DrawAs') else ''))
        ws = n.get('WidgetStyle')
        if isinstance(ws, dict):
            for part in ('BackgroundImage', 'FillImage', 'MarqueeImage', 'Normal', 'Image'):
                br = ws.get(part)
                if isinstance(br, dict) and br.get('ResourceObject'):
                    bits.append('%s %s %s' % (part, br['ResourceObject'].split('.')[-1], br.get('ImageSize', '')))
        if n.get('BarFillType'):
            bits.append('fill ' + str(n['BarFillType']).split('::')[-1])
        if 'user_widget' in n:
            bits.append('-> ' + n['user_widget'])
        t = n.get('Text')
        if isinstance(t, dict):
            bits.append('text %s' % (t.get('source') or '%s:%s' % (str(t.get('string_table', '')).split('.')[-1], t.get('key', ''))))
        if n.get('Visibility'):
            bits.append(n['Visibility'].split('::')[-1])
        lines.append(' | '.join(bits))
        lines += widget_outline(n.get('children', []), indent + 1)
    return lines


# ----------------------------------------------------------------------------------------------------------------
# the asset library: every root is a folder whose contents sit under /Game/ (raw/Character -> /Game/Character)

SKIP_DUMP = ('Texture2D', 'TextureCube', 'StaticMesh', 'AnimSequence', 'AnimMontage', 'SkeletalMesh', 'PhysicsAsset',
             'SoundAtomCue')


def _texture_refs(path, graph, depth=0):
    """textures reached from an object path through materials / material instances"""
    out = set()
    if depth > 4 or path not in graph:
        return out
    for r in graph[path]:
        cls, obj = r.split(':', 1) if ':' in r and not r.startswith('/') else ('', r)
        pkgp = obj.split('.')[0]
        if cls in ('Texture2D', 'TextureCube'):
            out.add(pkgp)
        elif cls in ('Material', 'MaterialInstanceConstant', 'PaperSprite', 'Soft', ''):
            out |= _texture_refs(pkgp, graph, depth + 1)
    return out


def build_library(out, roots, log=print, textures=True, meshes=True, sounds=True, props=True, awb_dirs=None):
    """roots: folders whose relative paths are /Game/ paths. Writes the decoded assets mirrored under out, props/
    JSON per package, widget outlines, and out/index.json"""
    index = {}
    graph = {}                                               # /Game package -> referenced objects ('Class:/Game/..')
    for root in roots:
        for p in iter_assets(root):
            pkg = open_package(p)
            if pkg is None:
                continue
            rel = os.path.relpath(pkg.base, root)
            gp = '/Game/' + rel.replace(os.sep, '/')
            cls = pkg.asset_class
            ent = {'class': cls, 'src': os.path.join(root, rel), 'outputs': []}
            refs = sorted({'%s:%s' % (c, pk + ('.' + o if o else '')) for pk, c, o in pkg.referenced_objects()})
            ent['imports'] = refs
            dst = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            try:
                if textures and is_texture(pkg):
                    t = texture(pkg)
                    t.image().save(dst + '.png')
                    ent['outputs'].append(rel + '.png')
                    ent.update(format=t.format, size=[t.w, t.h], cube=t.cube)
                    if t.notes:
                        ent['notes'] = t.notes
                elif meshes and cls == 'StaticMesh':
                    lods = static_mesh(pkg)
                    lod = lods[0]
                    write_obj(lod, dst + '.obj', pkg.name)
                    ent['outputs'] += [rel + '.obj', rel + '.mtl']
                    if len(lod.positions) <= 65535:
                        write_pskx(lod, dst + '.pskx')
                        ent['outputs'].append(rel + '.pskx')
                    ent.update(vertices=len(lod.positions), triangles=len(lod.indices), lods=len(lods),
                               sections=[[lod.materials[s[0]] if s[0] < len(lod.materials) else s[0]] + list(s[1:])
                                         for s in lod.sections],
                               bounds_cm=[lod.positions.min(0).round(2).tolist(), lod.positions.max(0).round(2).tolist()])
                elif sounds and cls == 'SoundAtomCueSheet':
                    for e in export_sounds_pkg(pkg, os.path.dirname(dst), out, log, awb_dirs):
                        ent['outputs'] += e.pop('outputs')
                        ent.update(e)
            except Exception as e:
                ent['error'] = str(e)[:200]
                log('FAIL %s: %s' % (gp, e))
            if cls not in SKIP_DUMP:
                d = dump_package(pkg)
                deps = set()
                for x in d:
                    _resource_names(x.get('properties'), deps)
                refs = sorted(set(refs) | {r if not r.startswith('Soft:') else r for r in deps})
                ent['imports'] = refs
                if props:
                    os.makedirs(os.path.dirname(os.path.join(out, 'props', rel)), exist_ok=True)
                    json.dump(d, open(os.path.join(out, 'props', rel + '.json'), 'w'), ensure_ascii=False,
                              separators=(',', ':'))
                    ent['outputs'].append('props/' + rel + '.json')
                main = d[pkg.main_export()]['properties'] if pkg.exports else {}
                if cls == 'MaterialInstanceConstant':
                    ent['parent'] = main.get('Parent')
                    tp = main.get('TextureParameterValues') or {}
                    ent['texture_params'] = {it.get('ParameterInfo', {}).get('Name'): it.get('ParameterValue')
                                             for it in tp.get('items', [])} if isinstance(tp, dict) else {}
                    vp = main.get('VectorParameterValues') or {}
                    ent['vector_params'] = {it.get('ParameterInfo', {}).get('Name'): it.get('ParameterValue')
                                            for it in vp.get('items', [])} if isinstance(vp, dict) else {}
                    sp = main.get('ScalarParameterValues') or {}
                    ent['scalar_params'] = {it.get('ParameterInfo', {}).get('Name'): it.get('ParameterValue')
                                            for it in sp.get('items', [])} if isinstance(sp, dict) else {}
                if cls == 'PaperSprite':
                    sr = sprite_rect(pkg)
                    if sr:
                        ent['sprite'] = {'texture': sr[0], 'uv': [round(x, 5) for x in sr[1]], 'size': sr[2]}
                if cls == 'WidgetBlueprintGeneratedClass':
                    tree = widget_tree(pkg)
                    json.dump(tree, open(dst + '.widget.json', 'w'), ensure_ascii=False, indent=1)
                    open(dst + '.widget.txt', 'w').write('\n'.join(widget_outline(tree)) + '\n')
                    ent['outputs'] += [rel + '.widget.json', rel + '.widget.txt']
                if cls in ('DataTable', 'StringTable', 'AbilityDataAsset', 'SupplyDataAsset', 'CitizenDataAsset'):
                    ent['summary'] = {k: v for k, v in main.items() if not isinstance(v, (dict, list)) or len(json.dumps(v)) < 400}
            graph[gp] = [r for r in ent['imports']]
            index[gp] = ent
    # sprites: crop their texture's rectangle (once the textures are decoded)
    for gp, ent in index.items():
        sp = ent.get('sprite')
        if not sp:
            continue
        tex = index.get(sp['texture'].split('.')[0])
        if not tex or not tex.get('outputs'):
            continue
        from PIL import Image
        im = Image.open(os.path.join(out, tex['outputs'][0]))
        w, h = im.size
        u0, v0, u1, v1 = sp['uv']
        box = (int(round(u0 * w)), int(round(v0 * h)), int(round(u1 * w)), int(round(v1 * h)))
        if box == (0, 0, w, h):
            ent['sprite']['same_as_texture'] = True
            continue
        rel = gp[len('/Game/'):]
        im.crop(box).save(os.path.join(out, rel + '.png'))
        ent['outputs'].append(rel + '.png')
    # textures reached through materials
    for gp, ent in index.items():
        if ent['class'] in ('MaterialInstanceConstant', 'Material', 'ParticleSystem', 'StaticMesh', 'PaperSprite',
                            'WidgetBlueprintGeneratedClass', 'SupplyDataAsset', 'AbilityDataAsset', 'NiagaraSystem') \
                or ent['class'].endswith('_C'):
            ent['textures'] = sorted(_texture_refs(gp, graph))
    json.dump(index, open(os.path.join(out, 'index.json'), 'w'), ensure_ascii=False, indent=1)
    return index


def export_sounds_pkg(pkg, d, out, log=print, awb_dirs=None):
    entries = []
    for at in find_acbs(pkg.uexp):
        acb = Acb(pkg.uexp, at)
        acb.attach_stream(awb_dirs)
        sd = os.path.join(d, pkg.name)
        os.makedirs(sd, exist_ok=True)
        cues, written = [], {}
        for c in acb.cue_list():
            files = []
            for k, wi in enumerate(c['waveforms']):
                if wi >= len(acb.waveforms):
                    continue
                info, hca = acb.waveform(wi)
                info['encode'] = ENCODE.get(info['encode'], info['encode'])
                if hca is None:
                    info['note'] = ('streamed from %s.awb: %s' % (acb.stream_awbs[0].get('Name') if acb.stream_awbs else '?',
                                                                   acb.stream_note or 'not found in the CriWare folders given')
                                    if info['streaming'] == 1 else 'no data in the embedded AWB')
                elif wi in written:                          # one wav per waveform: the first cue's name
                    info['wav'] = written[wi]
                else:
                    info['cipher'] = hca_cipher(hca)
                    fn = safe_name(c['name']) + ('' if len(c['waveforms']) == 1 else '_%d' % k) + '.wav'
                    try:
                        if info['encode'] not in ('hca', 'hca-mx'):
                            raise ValueError('encoding %s not decoded' % info['encode'])
                        if info['cipher'] not in (0, 1):
                            raise ValueError('HCA cipher %s needs a key' % info['cipher'])
                        hca_to_wav(hca, os.path.join(sd, fn))
                        info['wav'] = written[wi] = os.path.relpath(os.path.join(sd, fn), out)
                    except Exception as e:
                        info['error'] = str(e)
                files.append(info)
            cues.append(dict(c, files=files))
        json.dump({'acb': acb.name, 'cue_sheet': pkg.name, 'cues': cues, 'stream_awb_used': acb.stream_name,
                   'stream_awbs': [{k: (v.hex() if isinstance(v, bytes) else v) for k, v in r.items()}
                                   for r in acb.stream_awbs]},
                  open(os.path.join(sd, 'cues.json'), 'w'), indent=1, ensure_ascii=False)
        entries.append({'outputs': [os.path.relpath(os.path.join(sd, 'cues.json'), out)], 'cues': len(cues),
                        'stream_awb': acb.stream_name,
                        'waveforms': len(acb.waveforms), 'embedded_awb': len(acb.awb),
                        'wavs': len(written), 'streamed_waveforms': sum(1 for w in acb.waveforms if w.get('Streaming') == 1)})
    return entries


# ----------------------------------------------------------------------------------------------------------------
# contact sheets

def contact_sheet(items, out_png, size=128, cols=10, title=None, bg=(32, 32, 36)):
    """items: [(label, PIL image or path)] -> a grid png with labels under each cell; checkerboard behind alpha
    (a texture whose alpha is all ~0 is shown as RGB; thin strips are stretched)"""
    from PIL import Image, ImageDraw
    if not items:
        return None
    lab_h = 24
    rows = (len(items) + cols - 1) // cols
    top = 22 if title else 0
    sheet = Image.new('RGB', (cols * (size + 6) + 6, top + rows * (size + lab_h + 6) + 6), bg)
    dr = ImageDraw.Draw(sheet)
    if title:
        dr.text((6, 5), title, fill=(230, 230, 230))
    chk = Image.new('RGB', (size, size), (70, 70, 74))
    cd = ImageDraw.Draw(chk)
    for y in range(0, size, 8):
        for x in range(0, size, 8):
            if (x // 8 + y // 8) % 2:
                cd.rectangle([x, y, x + 7, y + 7], fill=(95, 95, 100))
    for k, (label, im) in enumerate(items):
        if isinstance(im, str):
            try:
                im = Image.open(im)
                im.load()
            except Exception:
                continue
        im = im.convert('RGBA')
        if im.getchannel('A').getextrema()[1] < 16:          # alpha unused (an RGB mask / data texture): show RGB
            im.putalpha(255)
        if im.size[0] < size // 4 or im.size[1] < size // 4:  # strips (1 x 256 gradients): stretch to be seen
            im = im.resize((max(im.size[0], size // 4), max(im.size[1], size // 4)), 0)
        im.thumbnail((size, size))
        c, r = k % cols, k // cols
        x, y = 6 + c * (size + 6), top + 6 + r * (size + lab_h + 6)
        cell = chk.copy()
        cell.paste(im, ((size - im.size[0]) // 2, (size - im.size[1]) // 2), im)
        sheet.paste(cell, (x, y))
        lab = label if len(label) <= size // 6 else label[:size // 6 - 1] + '~'
        lab2 = label[size // 6 - 1:][:size // 6] if len(label) > size // 6 else ''
        dr.text((x, y + size + 1), lab, fill=(220, 220, 220))
        if lab2:
            dr.text((x, y + size + 12), lab2, fill=(170, 170, 170))
    sheet.save(out_png)
    return out_png


# ----------------------------------------------------------------------------------------------------------------

def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    cmd, a = argv[0], argv[1:]
    if cmd == 'info':
        pkg = Package(a[0])
        i = pkg.info()
        print(json.dumps({k: i[k] for k in ('name', 'class', 'legacy', 'ue4ver', 'header_size', 'uexp', 'ubulk')}))
        print('names:', ' '.join(i['names']))
        for k, imp in enumerate(pkg.imports):
            print('import %d %s %s' % (-k - 1, imp['class'], '.'.join(x for x in pkg.import_path(k) if x)))
        for k, e in enumerate(pkg.exports):
            print('export %d %s %s outer=%s size=%d' % (k + 1, e['class'], e['name'], pkg.obj_name(e['outer']), e['size']))
        if '--props' in a:
            print(json.dumps(dump_package(pkg), ensure_ascii=False, indent=1))
        if pkg.asset_class == 'WidgetBlueprintGeneratedClass':
            print('\n'.join(widget_outline(widget_tree(pkg))))
    elif cmd == 'kismet':
        for fn, vals in kismet_constants(Package(a[0])).items():
            print('%s: %s' % (fn, ', '.join('%s %s @%d' % (kd, v, o) for o, kd, v in vals) or '-'))
    elif cmd == 'textures':
        e = export_textures(a[0], a[1])
        print('%d textures, %d failed' % (len(e), sum('error' in x for x in e)))
    elif cmd == 'meshes':
        e = export_meshes(a[0], a[1], pskx='--pskx' in a)
        print('%d meshes, %d failed' % (len(e), sum('error' in x for x in e)))
    elif cmd == 'sounds':
        e = export_sounds(a[0], a[1], awb_dirs=_opt_list(a, '--awb'))
        print('%d cue sheets, %d wavs' % (len(e), sum(x.get('wavs', 0) for x in e)))
    elif cmd == 'strings':
        res = {}
        for p in iter_assets(a[0]):
            pkg = open_package(p)
            if pkg and pkg.asset_class == 'StringTable':
                d = dump_package(pkg)
                res[pkg.name] = d[pkg.main_export()].get('string_table')
        json.dump(res, open(a[1], 'w'), ensure_ascii=False, indent=1)
        print('%d string tables' % len(res))
    elif cmd == 'locres':
        json.dump(locres(a[0]), open(a[1], 'w'), ensure_ascii=False, indent=1)
    elif cmd == 'refs':
        res = {}
        for p in iter_assets(a[0]):
            pkg = open_package(p)
            if pkg:
                res[os.path.relpath(pkg.base, a[0])] = {'class': pkg.asset_class,
                                                         'exports': [(e['class'], e['name']) for e in pkg.exports],
                                                         'imports': ['%s %s.%s' % (c, pk, o) for pk, c, o in pkg.referenced_objects()]}
        json.dump(res, open(a[1], 'w'), ensure_ascii=False, indent=1)
    elif cmd == 'library':
        awbs = _opt_list(a, '--awb')
        build_library(a[0], [x for x in a[1:a.index('--awb') if '--awb' in a else len(a)]], awb_dirs=awbs)
    elif cmd == 'sheet':
        size = int(a[a.index('--size') + 1]) if '--size' in a else 128
        cols = int(a[a.index('--cols') + 1]) if '--cols' in a else 10
        match = a[a.index('--match') + 1:] if '--match' in a else []
        paths = []
        for x in a[1:a.index('--size') if '--size' in a else len(a)]:
            if x.startswith('--'):
                break
            if os.path.isdir(x):
                for r, _d, fs in os.walk(x):
                    paths += [os.path.join(r, f) for f in sorted(fs) if f.endswith('.png')]
            else:
                paths.append(x)
        if match:
            paths = [p for p in paths if any(m.lower() in p.lower() for m in match)]
        contact_sheet([(os.path.splitext(os.path.basename(p))[0], p) for p in paths], a[0], size, cols)
    elif cmd == 'render':
        from PIL import Image
        lod = pskx_mesh(a[0]) if a[0].lower().endswith(('.pskx', '.psk')) else obj_mesh(a[0])
        tex = Image.open(a[a.index('--tex') + 1]) if '--tex' in a else None
        render_mesh(lod, a[1], tex)
    else:
        print(__doc__)
        return 1
    return 0


def pskx_mesh(path):
    """a MeshLOD from a static .pskx (umodel / UModel-fork exports, or write_pskx): back to UE axes and winding, one
    section per material run; materials = the MATT names. Lets the renders / tools use a UModel export where one
    exists (it reads the real properties) instead of the heuristic decode"""
    b = open(path, 'rb').read()
    o, c = 0, {}
    while o + 32 <= len(b):
        cid = b[o:o + 20].split(b'\0')[0].decode('latin1')
        _t, ds, dc = struct.unpack_from('<iii', b, o + 20)
        o += 32
        c[cid] = (ds, dc, o)
        o += ds * dc
    ds, dc, o = c['PNTS0000']
    pts = np.frombuffer(b, '<f4', dc * 3, o).reshape(-1, 3).astype(np.float64)
    ds, dc, o = c['VTXW0000']
    w = np.frombuffer(b, np.dtype([('p', '<u2'), ('pad', '<u2'), ('u', '<f4'), ('v', '<f4'), ('m', 'u1'), ('r', 'u1'),
                                   ('pad2', '<u2')]), dc, o)
    ds, dc, o = c['FACE0000']
    f = np.frombuffer(b, np.dtype([('w', '<u2', 3), ('m', 'u1'), ('a', 'u1'), ('s', '<u4')]), dc, o)
    ds, dc, o = c['MATT0000']
    mats = [b[o + i * ds:o + i * ds + 64].split(b'\0')[0].decode('latin1') for i in range(dc)]
    lod = MeshLOD()
    lod.positions = pts[w['p'].astype(np.int64)] * MIRROR          # one vertex per wedge
    lod.uvs = [np.stack([w['u'], w['v']], 1).astype(np.float64)]
    for k in range(8):
        if 'EXTRAUVS%d' % k in c:
            ds, dc, o = c['EXTRAUVS%d' % k]
            lod.uvs.append(np.frombuffer(b, '<f4', dc * 2, o).reshape(-1, 2).astype(np.float64))
    if 'VTXNORMS' in c:
        ds, dc, o = c['VTXNORMS']
        n = np.frombuffer(b, '<f4', dc * 3, o).reshape(-1, 3).astype(np.float64) * MIRROR
        lod.normals = n if len(n) == len(lod.positions) else n[w['p'].astype(np.int64)] if len(n) == len(pts) else None
    order = np.argsort(f['m'], kind='stable')
    tris = f['w'].astype(np.int64)[order][:, [0, 2, 1]]                  # umodel writes a, c, b
    fm = f['m'][order]
    lod.indices = tris
    lod.sections = []
    for m in np.unique(fm):
        k = np.nonzero(fm == m)[0]
        used = np.unique(tris[k])
        lod.sections.append((int(m), int(k[0]) * 3, len(k), int(used.min()), int(used.max())))
    if lod.normals is None:
        fn = np.cross(lod.positions[tris[:, 1]] - lod.positions[tris[:, 0]], lod.positions[tris[:, 2]] - lod.positions[tris[:, 0]])
        lod.normals = np.zeros_like(lod.positions)
        for j in range(3):
            np.add.at(lod.normals, tris[:, j], fn)
        lod.normals /= np.linalg.norm(lod.normals, axis=1, keepdims=True) + 1e-12
    lod.materials = mats
    return lod


def _opt_list(a, flag):
    """the values after flag up to the next --option"""
    if flag not in a:
        return []
    out = []
    for x in a[a.index(flag) + 1:]:
        if x.startswith('--'):
            break
        out.append(x)
    return out


def obj_mesh(path):
    """a MeshLOD back from an OBJ written by write_obj (for render)"""
    v, vt, vn, f = [], [], [], []
    for line in open(path):
        s = line.split()
        if not s:
            continue
        if s[0] == 'v':
            v.append([float(x) for x in s[1:4]])
        elif s[0] == 'vt':
            vt.append([float(s[1]), 1 - float(s[2])])
        elif s[0] == 'vn':
            vn.append([float(x) for x in s[1:4]])
        elif s[0] == 'f':
            f.append([int(x.split('/')[0]) - 1 for x in s[1:4]])
    lod = MeshLOD()
    lod.positions = np.array(v) * MIRROR
    lod.uvs = [np.array(vt)] if vt else []
    lod.normals = np.array(vn) * MIRROR if vn else None
    lod.indices = np.array(f)[:, [0, 2, 1]]
    lod.sections = [(0, 0, len(f), 0, len(v) - 1)]
    return lod


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
