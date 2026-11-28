"""Smash 4 stage collision / level data (.lvd): collisions (lines, normals, materials, ledges), spawns, respawns,
camera and blast-zone boxes, item spawners, general shapes and points; sections it doesn't read kept as bytes.
Layout as Smash Forge's LVD.cs (MIT).

Adapted for Sm4shCloneTool from the Smash 4 research tools (comments and unused parts taken out; the tool
sets the code addresses itself, see its README "The executable")."""
import struct
import sys
MAGIC_COL = bytes.fromhex('030401017735BB7500000002')
MAGIC_2 = bytes.fromhex('020401017735BB7500000002')
MAGIC_1 = bytes.fromhex('010401017735BB7500000002')

class R:

    def __init__(self, d, o=0):
        self.d, self.o = (d, o)

    def take(self, n):
        b = self.d[self.o:self.o + n]
        self.o += n
        return b

    def u8(self):
        return self.take(1)[0]

    def i32(self):
        return struct.unpack('>i', self.take(4))[0]

    def f32(self, n=1):
        v = struct.unpack('>%df' % n, self.take(4 * n))
        return v[0] if n == 1 else list(v)

class Entry:

    def __init__(self, name='', subname='', magic=MAGIC_2):
        self.magic = magic
        self.name, self.subname, self.bone = (name, subname, '')
        self.start = [0.0, 0.0, 0.0]
        self.use_start = 0
        self.unk1 = 0
        self.unk2 = [0.0, 0.0, 0.0]
        self.unk3 = -1

    def read_head(self, r):
        self.magic = r.take(12)
        r.u8()
        self.raw_name = r.take(56)
        self.name = self.raw_name.split(b'\x00')[0].decode()
        r.u8()
        self.raw_subname = r.take(64)
        self.subname = self.raw_subname.split(b'\x00')[0].decode()
        r.u8()
        self.start = r.f32(3)
        self.use_start = r.u8()
        r.u8()
        self.unk1 = r.i32()
        r.u8()
        self.unk2 = r.f32(3)
        self.unk3 = r.i32()
        r.u8()
        self.raw_bone = r.take(64)
        self.bone = self.raw_bone.split(b'\x00')[0].decode()

    def _str(self, attr, size):
        raw = getattr(self, 'raw_' + attr, None)
        text = getattr(self, attr)
        if raw is not None and raw.split(b'\x00')[0].decode() == text:
            return raw
        return text.encode().ljust(size, b'\x00')

    def head(self):
        return self.magic + b'\x01' + self._str('name', 56) + b'\x01' + self._str('subname', 64) + b'\x01' + struct.pack('>3fB', *self.start, self.use_start) + b'\x01' + struct.pack('>i', self.unk1) + b'\x01' + struct.pack('>3fi', *self.unk2, self.unk3) + b'\x01' + self._str('bone', 64)

class Cliff(Entry):

    def read(self, r):
        self.read_head(r)
        r.u8()
        self.x, self.y, self.angle = r.f32(3)
        self.line = r.i32()

    def write(self):
        return self.head() + b'\x01' + struct.pack('>3fi', self.x, self.y, self.angle, self.line)

class Collision(Entry):

    def __init__(self, name='', subname=''):
        super().__init__(name, subname, MAGIC_COL)
        self.flags = [0, 0, 0, 0]
        self.verts, self.normals, self.cliffs, self.mats = ([], [], [], [])

    def read(self, r):
        self.read_head(r)
        self.flags = list(r.take(4))
        r.u8()
        self.verts = []
        for _ in range(r.i32()):
            r.u8()
            self.verts.append(r.f32(2))
        r.u8()
        self.normals = []
        for _ in range(r.i32()):
            r.u8()
            self.normals.append(r.f32(2))
        r.u8()
        self.cliffs = []
        for _ in range(r.i32()):
            c = Cliff()
            c.read(r)
            self.cliffs.append(c)
        r.u8()
        self.mats = []
        for _ in range(r.i32()):
            r.u8()
            self.mats.append(bytearray(r.take(12)))

    def write(self):
        b = self.head() + bytes(self.flags) + b'\x01' + struct.pack('>i', len(self.verts))
        for v in self.verts:
            b += b'\x01' + struct.pack('>2f', *v)
        b += b'\x01' + struct.pack('>i', len(self.normals))
        for n in self.normals:
            b += b'\x01' + struct.pack('>2f', *n)
        b += b'\x01' + struct.pack('>i', len(self.cliffs))
        for c in self.cliffs:
            b += c.write()
        b += b'\x01' + struct.pack('>i', len(self.mats))
        for m in self.mats:
            b += b'\x01' + bytes(m)
        return b

class Point(Entry):

    def read(self, r):
        self.read_head(r)
        r.u8()
        self.x, self.y = r.f32(2)

    def write(self):
        return self.head() + b'\x01' + struct.pack('>2f', self.x, self.y)

class Bounds(Entry):

    def read(self, r):
        self.read_head(r)
        r.u8()
        self.left, self.right, self.top, self.bottom = r.f32(4)

    def write(self):
        return self.head() + b'\x01' + struct.pack('>4f', self.left, self.right, self.top, self.bottom)

class Shape:

    def read(self, r):
        r.u8()
        self.type = r.i32()
        self.v = r.f32(4)
        r.u8()
        r.u8()
        self.points = []
        for _ in range(r.i32()):
            r.u8()
            self.points.append(r.f32(2))

    def write(self):
        b = b'\x03' + struct.pack('>i4f', self.type, *self.v) + b'\x01\x01' + struct.pack('>i', len(self.points))
        for p in self.points:
            b += b'\x01' + struct.pack('>2f', *p)
        return b

class ItemSpawner(Entry):

    def read(self, r):
        self.read_head(r)
        r.u8()
        self.id = r.i32()
        r.u8()
        r.u8()
        self.sections = []
        for _ in range(r.i32()):
            r.u8()
            s = Shape()
            s.read(r)
            self.sections.append(s)

    def write(self):
        b = self.head() + b'\x01' + struct.pack('>i', self.id) + b'\x01\x01' + struct.pack('>i', len(self.sections))
        for s in self.sections:
            b += b'\x01' + s.write()
        return b

class GeneralShape(Entry):

    def read(self, r):
        self.read_head(r)
        r.u8()
        self.id = r.i32()
        self.shape = Shape()
        self.shape.read(r)

    def write(self):
        return self.head() + b'\x01' + struct.pack('>i', self.id) + self.shape.write()

class GeneralPoint(Entry):

    def read(self, r):
        self.read_head(r)
        r.u8()
        self.id = r.i32()
        r.u8()
        self.type = r.i32()
        self.x, self.y, self.z = r.f32(3)
        self.pad = r.take(16)

    def write(self):
        return self.head() + b'\x01' + struct.pack('>i', self.id) + b'\x01' + struct.pack('>i3f', self.type, self.x, self.y, self.z) + self.pad

class DamageShape(Entry):

    def __init__(self, name='', subname='', magic=MAGIC_1):
        super().__init__(name, subname, magic)
        self.type, self.v, self.tail_byte = (3, [0.0] * 8, 0)

    def read(self, r):
        self.read_head(r)
        r.u8()
        self.type = r.i32()
        self.v = list(r.f32(8))
        self.tail_byte = r.u8()

    def write(self):
        return self.head() + b'\x01' + struct.pack('>i8f', self.type, *self.v) + bytes([self.tail_byte])

def capsule(name, subname, start, direction, radius):
    d = DamageShape(name, subname)
    d.v = [*map(float, start), *map(float, direction), float(radius), 0.0]
    return d

class Raw(Entry):
    pass
SECTIONS = [('collisions', Collision), ('spawns', Point), ('respawns', Point), ('camera', Bounds), ('blast', Bounds), ('enemy', None), ('s7', None), ('s8', None), ('s9', None), ('s10', None), ('s11', None), ('damage', DamageShape), ('items', ItemSpawner), ('shapes', GeneralShape), ('points', GeneralPoint)]

class LVD:

    def __init__(self, path=None):
        self.head = bytes.fromhex('000000010A014C564431')
        for name, _ in SECTIONS:
            setattr(self, name, [])
        self.tail = b''
        if path:
            self.read(open(path, 'rb').read())

    def read(self, d):
        r = R(d)
        self.head = r.take(10)
        self.stop = len(SECTIONS)
        for k, (name, cls) in enumerate(SECTIONS):
            start = r.o
            r.u8()
            n = r.i32()
            if n and cls is None:
                r.o = start
                self.stop = k
                break
            items = []
            for _ in range(n):
                e = cls()
                e.read(r)
                items.append(e)
            setattr(self, name, items)
        self.tail = d[r.o:]

    def write(self):
        b = bytearray(self.head)
        for name, cls in SECTIONS[:getattr(self, 'stop', len(SECTIONS))]:
            items = getattr(self, name)
            if cls is None:
                assert not items
            b += b'\x01' + struct.pack('>i', len(items))
            for e in items:
                b += e.write()
        return bytes(b) + self.tail
MAT_KIND = 3
MAT_FLAGS = 10
LEDGE_LEFT, LEDGE_RIGHT, NO_WALL_JUMP = (64, 128, 16)
FLAG_RIG, FLAG_DROP = (1, 3)

def material(kind=0, flags=0):
    m = bytearray(12)
    m[MAT_KIND], m[MAT_FLAGS] = (kind, flags)
    return m

def _named(e, name, subname):
    e.name, e.subname = (name, subname)
    for a in ('raw_name', 'raw_subname', 'raw_bone'):
        if hasattr(e, a):
            delattr(e, a)
    return e

def cliff(name, subname, x, y, angle, line):
    c = _named(Cliff('', '', MAGIC_COL), name, subname)
    c.x, c.y, c.angle, c.line = (float(x), float(y), float(angle), int(line))
    c.start = [float(x), float(y), 0.0]
    return c

def point(name, subname, x, y):
    p = _named(Point('', '', MAGIC_2), name, subname)
    p.x, p.y = (float(x), float(y))
    p.start = [float(x), float(y), 0.0]
    return p

def bounds(name, subname, left, right, top, bottom):
    b = _named(Bounds('', '', MAGIC_2), name, subname)
    b.left, b.right, b.top, b.bottom = map(float, (left, right, top, bottom))
    b.start = [(b.left + b.right) / 2, (b.top + b.bottom) / 2, 0.0]
    return b

def item_spawner(name, subname, ident, lines):
    it = _named(ItemSpawner('', '', MAGIC_1), name, subname)
    it.id = int(ident)
    it.sections = []
    for pts in lines:
        s = Shape()
        s.type, s.v, s.points = (4, [0.0, 0.0, 0.0, 0.0], [[float(x), float(y)] for x, y in pts])
        it.sections.append(s)
    return it

def collision(name, verts, normals, mats, cliffs=(), drop_through=False):
    c = Collision(name)
    c.flags = [0, 0, 0, 1 if drop_through else 0]
    c.verts = [list(map(float, v)) for v in verts]
    c.normals = [list(map(float, n)) for n in normals]
    c.mats = [bytearray(m) for m in mats]
    for x, y, ang, line in cliffs:
        cl = Cliff('', '', MAGIC_COL)
        cl.x, cl.y, cl.angle, cl.line = (float(x), float(y), float(ang), line)
        c.cliffs.append(cl)
    return c
