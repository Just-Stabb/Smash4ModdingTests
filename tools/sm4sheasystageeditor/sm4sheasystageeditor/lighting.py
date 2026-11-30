"""The stage's lights, for the viewer and the timeline.

Where Smash 4 keeps a stage's lighting (read from the game's stages; the layouts as stage ports used them):
- each model folder's `model.xmb` names its **light set** (0-15);
- `animation/light.bin` (Battlefield's day / night cycle): 'LIGH', version 5, a record count, frames per record (3),
  the records' offset, five colour tracks (3 bytes a record; their use isn't known: listed, not shown), then a record
  for every 3 frames: 17 blocks of 116 bytes (block 0 the fighters' lights, block 1 + n light set n), each 4 lights of
  28 bytes (enabled, the direction the light travels, hue in degrees, saturation, value) and 4 bytes, the 4th light
  (enabled 0) the set's ambient; then 16 bytes (a position following the sun: the shadows' light);
- `render/light_set_param.bin` (every stage): the same 17 x 4 lights as a typed parameter file (a group of 68 entries:
  enabled, type, hue, saturation, value, three angles in degrees), the lighting of a stage without a light.bin; and a
  group of 17 fog colours (hue, saturation, value: the fighters', then light sets 0-15).
- (1.7, read in cross_f.rpx v288) the game's light-set builder `0x03413008` takes each light of a set (0x20 bytes:
  enabled, type, h, s, v, three angles): enabled 0 skipped; type 0 the set's ambient (its colour only), type 1 a
  directional light, any other type skipped; the colour through the HSV class `0x0334A63C`; the angles (degrees ->
  radians, `0x03339ACC`) through sinf `0x04ADEB48` / cosf `0x04ADF434` (their polynomials: -1/6, -1/2) into the
  direction the light travels, `angle_direction()` (the same words in `0x03413A08` for the header's light). A model's
  buffer (FB1) takes its set as ambientColor, lightDirColor1-3, lightDir1-3 and fogColor (`0x034237E8`, from the set's
  0xC0 bytes: +0x00 ambient, +0x10-0x30 colours, +0x40-0x60 directions, +0x70 fog); the stage shaders light with
  sat(dot(N, -lightDir)) (shading.py).
- light.bin's 116-byte blocks end with 4 bytes: the set's fog colour (x, R, G, B; Battlefield's set 1 (110, 182, 255),
  the colour its materials' NU_fogColor were made with).
- `param/light2.bin` ('LIGH', 64 bytes: one direction and colour): read as data, not used by the viewer.
"""
import colorsys
import math
import struct

import numpy as np

BLOCKS, LIGHTS, LIGHT_SIZE, BLOCK_SIZE = 17, 4, 28, 116


def _rgb(h, s, v):
    r, g, b = colorsys.hsv_to_rgb((h % 360.0) / 360.0, max(0.0, min(1.0, s)), 1.0)
    return (r * v, g * v, b * v)


def angle_direction(ax, ay, az=0.0):
    """(1.7) the direction a light_set_param light travels, from its three angles in degrees, as the game works it out
    (cross_f 0x03413A08 / 0x03413008: (0, 0, -1) turned by the angles):
    (-sin x sin z - sin y cos x cos z, sin x cos z - sin y sin z cos x, -cos x cos y)"""
    x, y, z = math.radians(ax), math.radians(ay), math.radians(az)
    sx, cx, sy, cy, sz, cz = math.sin(x), math.cos(x), math.sin(y), math.cos(y), math.sin(z), math.cos(z)
    return (-sx * sz - sy * cx * cz, sx * cz - sy * sz * cx, -cx * cy)


class _Lazy:
    """records of light.bin made on demand from its array"""

    def __init__(self, table):
        self.table = table
        self.cache = {}

    def __len__(self):
        return len(self.table)

    def __bool__(self):
        return len(self.table) > 0

    def __getitem__(self, r):
        if r not in self.cache:
            t = self.table[r]
            self.cache[r] = [[(int(x['en']), tuple(float(v) for v in x['d']), _rgb(float(x['h']), float(x['s']),
                                                                                   float(x['v'])))
                              for x in t[b]] for b in range(BLOCKS)]
        return self.cache[r]


class Lights:
    """kind 'animated' (light.bin), 'static' (light_set_param.bin) or 'none'"""

    def __init__(self, files):
        self.kind, self.frames, self.step, self.source = 'none', 0, 1, None
        self.records = []           # [blocks [lights (enabled, travel direction, rgb)]]
        self.tracks = []
        self.fogs = None            # (1.7) light.bin: [records, blocks, rgb] bytes; light_set_param: [blocks, rgb] 0-1
        lb =files.get('animation/light.bin')
        if lb and lb[:4] == b'LIGH' and len(lb) > 40:
            try:
                self._light_bin(lb)
                self.kind, self.source = 'animated', 'animation/light.bin'
            except Exception:       # noqa: BLE001
                self.records = []
        if not self.records:
            lp = files.get('render/light_set_param.bin')
            if lp:
                try:
                    self._param(lp)
                    if self.records:
                        self.kind, self.source = 'static', 'render/light_set_param.bin'
                except Exception:   # noqa: BLE001
                    self.records = []

    def _light_bin(self, d):
        _m, _ver, n, step, rec = struct.unpack('>4sIIII', d[:20])
        size = (len(d) - rec) // max(1, n)
        if size < BLOCKS * BLOCK_SIZE:
            raise ValueError('light.bin records too small')
        self.step = max(1, step)
        self.frames = n * self.step
        offs = struct.unpack('>5I', d[0x14:0x28])
        self.tracks = [np.frombuffer(d[o:o + 3 * n], np.uint8).reshape(n, 3) for o in offs]
        raw = np.frombuffer(d, np.uint8, n * size, rec).reshape(n, size)[:, :BLOCKS * BLOCK_SIZE]
        raw = np.ascontiguousarray(raw.reshape(n, BLOCKS, BLOCK_SIZE)[:, :, :LIGHTS * LIGHT_SIZE])
        dt = np.dtype([('en', '>i4'), ('d', '>f4', (3,)), ('h', '>f4'), ('s', '>f4'), ('v', '>f4')])
        self.table = raw.view(dt).reshape(n, BLOCKS, LIGHTS)
        self.records = _Lazy(self.table)
        blk = np.frombuffer(d, np.uint8, n * size, rec).reshape(n, size)[:, :BLOCKS * BLOCK_SIZE]
        self.fogs = blk.reshape(n, BLOCKS, BLOCK_SIZE)[:, :, LIGHTS * LIGHT_SIZE + 1:LIGHTS * LIGHT_SIZE + 4]

    def _param(self, d):
        assert d[:4] == b'\xff\xff\x00\x00'
        sizes = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 4}
        fmt = {1: '>?', 2: '>b', 3: '>h', 4: '>H', 5: '>i', 6: '>I', 7: '>f'}
        i, groups, cur = 8, [], None
        while i < len(d):
            t = d[i]
            i += 1
            if t == 32:
                cur = [struct.unpack('>I', d[i:i + 4])[0], []]
                groups.append(cur)
                i += 4
                continue
            if t == 8:
                ln = struct.unpack('>I', d[i:i + 4])[0]
                i += 4 + ln
                continue
            v = struct.unpack(fmt[t], d[i:i + sizes[t]])[0]
            i += sizes[t]
            if cur is not None:
                cur[1].append(v)
        for n, vals in groups:
            if n == BLOCKS * LIGHTS and len(vals) >= n * 8:
                k = len(vals) // n
                ents = [vals[j * k:(j + 1) * k] for j in range(n)]
                blocks = []
                for b in range(BLOCKS):
                    lights = []
                    for e in ents[b * LIGHTS:(b + 1) * LIGHTS]:
                        en, typ, h, s, v, rx, ry, rz = e[:8]
                        # (1.7) as the game's builder: enabled 0 skipped, type 0 ambient, 1 directional, others not
                        kind = -1 if not en or typ not in (0, 1) else int(typ)
                        lights.append((kind, angle_direction(rx, ry, rz), _rgb(h, s, v)))
                    blocks.append(lights)
                self.records = [blocks]
                self.frames = 0
            elif n == BLOCKS and len(vals) >= n * 3 and self.fogs is None:     # (1.7) the fog colours (HSV)
                self.fogs = np.array([_rgb(*vals[k * 3:k * 3 + 3]) for k in range(BLOCKS)], np.float64)

    def record(self, frame, loop=True):
        if not self.records:
            return None
        if len(self.records) == 1:
            return self.records[0]
        r = int(frame) // self.step
        r = r % len(self.records) if loop else min(r, len(self.records) - 1)
        return self.records[r]

    def light_set(self, index, frame, loop=True):
        """(ambient rgb, [(direction towards the light, rgb)] up to 3) of light set `index` (-1: the fighters'), or
        None when the stage has no lights for it"""
        rec = self.record(frame, loop)
        if rec is None:
            return None
        b = index + 1
        if not 0 <= b < len(rec):
            return None
        amb = (0.0, 0.0, 0.0)
        dirs = []
        for en, d, rgb in rec[b]:
            if en == 0 and any(rgb):
                amb = tuple(amb[i] + rgb[i] for i in range(3))
            elif en == 1:
                n = math.sqrt(sum(x * x for x in d)) or 1.0
                dirs.append(((-d[0] / n, -d[1] / n, -d[2] / n), rgb))
        if not dirs and not any(amb):
            return None
        return amb, dirs[:3]

    def game_set(self, index, frame=0, loop=True):
        """(1.7) light set `index` (-1: the fighters') as the game's model buffer takes it: {'ambient': rgb,
        'dirs': [(the direction the light travels, rgb)] (the set's directional lights in order, at most 3),
        'fog': rgb 0-1 or None}; None when the stage has no lights for it"""
        rec = self.record(frame, loop)
        if rec is None:
            return None
        b = index + 1
        if not 0 <= b < len(rec):
            return None
        amb, dirs = (0.0, 0.0, 0.0), []
        for kind, d, rgb in rec[b]:
            if kind == 0:
                amb = tuple(amb[i] + rgb[i] for i in range(3))
            elif kind == 1 and len(dirs) < 3:
                n = math.sqrt(sum(x * x for x in d)) or 1.0
                dirs.append((tuple(float(x) / n for x in d), tuple(float(c) for c in rgb)))
        fog = None
        if self.fogs is not None:
            if self.fogs.ndim == 3:
                r = int(frame) // self.step
                r = r % len(self.fogs) if loop else min(max(r, 0), len(self.fogs) - 1)
                fog = tuple(float(x) / 255.0 for x in self.fogs[r, b])
            elif b < len(self.fogs):
                fog = tuple(float(x) for x in self.fogs[b])
        return {'ambient': amb, 'dirs': dirs, 'fog': fog}

    def describe(self):
        if self.kind == 'animated':
            return '%s: %d frames (a record every %d frames), light sets 0-15 and the fighters\' lights' % (
                self.source, self.frames, self.step)
        if self.kind == 'static':
            return '%s: fixed light sets (no animation)' % self.source
        return 'no stage light files (the viewer\'s own light)'
