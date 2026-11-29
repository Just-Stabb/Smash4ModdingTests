"""The stage's lights, for the viewer and the timeline.

Where Smash 4 keeps a stage's lighting (read from the game's stages; the layouts as stage ports used them):
- each model folder's `model.xmb` names its **light set** (0-15);
- `animation/light.bin` (Battlefield's day / night cycle): 'LIGH', version 5, a record count, frames per record (3),
  the records' offset, five colour tracks (3 bytes a record; their use isn't known: listed, not shown), then a record
  for every 3 frames: 17 blocks of 116 bytes (block 0 the fighters' lights, block 1 + n light set n), each 4 lights of
  28 bytes (enabled, the direction the light travels, hue in degrees, saturation, value) and 4 bytes, the 4th light
  (enabled 0) the set's ambient; then 16 bytes (a position following the sun: the shadows' light);
- `render/light_set_param.bin` (every stage): the same 17 x 4 lights as a typed parameter file (a group of 68 entries:
  enabled, ?, hue, saturation, value, three angles in degrees), the lighting of a stage without a light.bin. Its angle
  convention isn't confirmed: the editor turns (0, 0, -1) by X, then Y.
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
        lb = files.get('animation/light.bin')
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
                        en, h, s, v, rx, ry = e[0], e[2], e[3], e[4], e[5], e[6]
                        a, c = math.radians(rx), math.radians(ry)
                        y, z = math.sin(a), -math.cos(a)            # (0, 0, -1) turned by X
                        dx, dz = z * math.sin(c), z * math.cos(c)  # then by Y
                        lights.append((1 if en and v > 0 and (abs(rx) + abs(ry)) > 1e-6 else (0 if en else -1),
                                       (dx, y, dz), _rgb(h, s, v)))
                    blocks.append(lights)
                self.records = [blocks]
                self.frames = 0
                return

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

    def describe(self):
        if self.kind == 'animated':
            return '%s: %d frames (a record every %d frames), light sets 0-15 and the fighters\' lights' % (
                self.source, self.frames, self.step)
        if self.kind == 'static':
            return '%s: fixed light sets (no animation)' % self.source
        return 'no stage light files (the viewer\'s own light)'
