"""Smash 4 bone animations (.omo): read every track type, sample a bone's local transform, write tracks; model.vbn
bones; the matrix helpers (4x4, column vectors).

Adapted for Sm4shCloneTool from the Smash 4 research tools (comments and unused parts taken out; the tool
sets the code addresses itself, see its README "The executable")."""
import math
import struct
POS, ROT, SCL = (16777216, 33554432, 67108864)

def vbn_read(path):
    d = open(path, 'rb').read()
    e = '<' if d[:4] == b' NBV' else '>'
    count = struct.unpack(e + 'I', d[8:12])[0]
    out = []
    off = 28
    for _ in range(count):
        name = d[off:off + 64].split(b'\x00')[0].decode()
        _t, parent, h = struct.unpack(e + 'IiI', d[off + 64:off + 76])
        out.append((name, parent, h))
        off += 76
    return out

def _sizes(flags):
    tr = []
    if flags & POS:
        t = flags >> 16 & 255
        tr.append(('pos', t, {8: 24, 32: 12, 4: 0}[t], {8: 6, 32: 0, 4: 12}[t]))
    if flags & ROT:
        t = flags >> 12 & 15
        tr.append(('rot', t, {5: 24, 7: 12, 6: 16, 10: 0}[t], {5: 6, 7: 0, 6: 2, 10: 8}[t]))
    if flags & SCL:
        t = flags & 4095
        tr.append(('scl', t, {129: 24, 513: 12}[t], {129: 6, 513: 0}[t]))
    return tr

def _rot10(kb):
    b = kb
    f = (b[0] << 12 | b[1] << 4 | b[2] >> 4, (b[2] & 15) << 16 | b[3] << 8 | b[4], b[5] << 12 | b[6] << 4 | b[7] >> 4)
    s1 = 1 / math.sqrt(2.0)
    c = [x * 2 * s1 / 1048575.0 - s1 for x in f]
    miss = b[7] & 15
    c.insert(miss, math.sqrt(max(0.0, 1.0 - sum((x * x for x in c)))))
    return tuple(c)

class Omo:

    def __init__(self, data):
        d = data
        assert d[:4] == b'OMO ', d[:4]
        self.head = d[4:14]
        nc, self.frames, fs = struct.unpack('>HHH', d[14:20])
        no, co, fo = struct.unpack('>III', d[20:32])
        self.nodes = []
        raw = [struct.unpack('>IIII', d[no + 16 * k:no + 16 * k + 16]) for k in range(nc)]
        for f, h, ci, ki in raw:
            cs = sum((t[2] for t in _sizes(f)))
            ks = sum((t[3] for t in _sizes(f)))
            consts = d[co + ci:co + ci + cs]
            keys = [d[fo + fr * fs + ki:fo + fr * fs + ki + ks] for fr in range(self.frames)]
            self.nodes.append([f, h, consts, keys])

    def encode(self):
        nc = len(self.nodes)
        fs = sum((sum((t[3] for t in _sizes(n[0]))) for n in self.nodes))
        no = 32
        co = no + 16 * nc
        consts = b''
        table = b''
        ki = 0
        for f, h, c, k in self.nodes:
            table += struct.pack('>IIII', f, h, len(consts), ki)
            consts += c
            ki += sum((t[3] for t in _sizes(f)))
        fo = co + len(consts)
        frames = b''.join((b''.join((n[3][fr] for n in self.nodes)) for fr in range(self.frames)))
        head = b'OMO ' + self.head + struct.pack('>HHH', nc, self.frames, fs) + struct.pack('>III', no, co, fo)
        return head + table + consts + frames

    def node(self, h):
        for n in self.nodes:
            if n[1] == h:
                return n
        return None

    def sample(self, h, fr):
        n = self.node(h)
        if n is None:
            return None
        f, _h, c, keys = n
        ci = ki = 0
        k = keys[fr]
        pos, rot, scl = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0))
        for kind, t, cs, ks in _sizes(f):
            cf = struct.unpack('>%df' % (cs // 4), c[ci:ci + cs]) if cs else ()
            kb = k[ki:ki + ks]
            if kind in ('pos', 'scl') and t in (8, 129) or (kind == 'rot' and t == 5):
                u = struct.unpack('>3H', kb)
                v = tuple((cf[i] + cf[3 + i] * u[i] / 65535.0 for i in range(3)))
            elif kind == 'pos' and t == 4:
                v = struct.unpack('>3f', kb)
            elif kind == 'rot' and t == 10:
                v = _rot10(kb)
            elif kind == 'rot' and t == 6:
                u = struct.unpack('>H', kb)[0]
                v = (cf[0], cf[1], cf[2] + cf[3] * u / 65535.0)
            else:
                v = cf
            if kind == 'pos':
                pos = v
            elif kind == 'rot' and t == 10:
                rot = v
            elif kind == 'rot':
                w2 = 1.0 - (v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
                rot = (v[0], v[1], v[2], math.sqrt(max(0.0, w2)))
            else:
                scl = v
            ci += cs
            ki += ks
        return (pos, rot, scl)

def interp_track(values):
    lo = [min((v[i] for v in values)) for i in range(3)]
    hi = [max((v[i] for v in values)) for i in range(3)]
    rng = [hi[i] - lo[i] for i in range(3)]
    c = struct.pack('>6f', *lo + rng)
    keys = []
    for v in values:
        u = [int(round((v[i] - lo[i]) / rng[i] * 65535)) if rng[i] > 0 else 0 for i in range(3)]
        keys.append(struct.pack('>3H', *u))
    return (c, keys)

def set_node(omo, h, pos=None, rot=None, scl=None):
    f = 0
    consts = b''
    keys = [b''] * omo.frames
    for vals, bit, kind, const in ((pos, POS, 8 << 16, None), (rot, ROT, 5 << 12, 7 << 12), (scl, SCL, 129, 513)):
        if vals is None:
            continue
        if bit == ROT:
            vals = [(-q[0], -q[1], -q[2]) if q[3] < 0 else q[:3] for q in vals]
        if const is not None and all((tuple(v) == tuple(vals[0]) for v in vals)):
            f |= bit | const
            consts += struct.pack('>3f', *vals[0])
            continue
        c, k = interp_track(vals)
        f |= bit | kind
        consts += c
        keys = [keys[i] + k[i] for i in range(omo.frames)]
    n = omo.node(h)
    data = [f, h, consts, keys]
    if n is None:
        omo.nodes.append(data)
    else:
        n[:] = data

def tracks(omo, h):
    n = omo.node(h)
    if n is None:
        return ()
    return tuple((k for k, bit in (('pos', POS), ('rot', ROT), ('scl', SCL)) if n[0] & bit))

def qmat(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]

def trs(p, q, s):
    r = qmat(q)
    return [[r[i][0] * s[0], r[i][1] * s[1], r[i][2] * s[2], p[i]] for i in range(3)] + [[0, 0, 0, 1]]

def mul(a, b):
    return [[sum((a[i][k] * b[k][j] for k in range(4))) for j in range(4)] for i in range(4)]

def inv(m):
    a = [row[:3] for row in m[:3]]
    det = a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0]) + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0])
    ia = [[(a[(j + 1) % 3][(i + 1) % 3] * a[(j + 2) % 3][(i + 2) % 3] - a[(j + 1) % 3][(i + 2) % 3] * a[(j + 2) % 3][(i + 1) % 3]) / det for j in range(3)] for i in range(3)]
    t = [m[i][3] for i in range(3)]
    it = [-sum((ia[i][k] * t[k] for k in range(3))) for i in range(3)]
    return [ia[i] + [it[i]] for i in range(3)] + [[0, 0, 0, 1]]

def decompose(m):
    p = tuple((m[i][3] for i in range(3)))
    cols = [[m[i][j] for i in range(3)] for j in range(3)]
    s = [math.sqrt(sum((c * c for c in col))) for col in cols]
    r = [[cols[j][i] / s[j] for j in range(3)] for i in range(3)]
    return (p, mat2q(r), tuple(s))

def mat2q(r):
    tr = r[0][0] + r[1][1] + r[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = ((r[2][1] - r[1][2]) / s, (r[0][2] - r[2][0]) / s, (r[1][0] - r[0][1]) / s, 0.25 * s)
    elif r[0][0] > r[1][1] and r[0][0] > r[2][2]:
        s = math.sqrt(1.0 + r[0][0] - r[1][1] - r[2][2]) * 2
        q = (0.25 * s, (r[0][1] + r[1][0]) / s, (r[0][2] + r[2][0]) / s, (r[2][1] - r[1][2]) / s)
    elif r[1][1] > r[2][2]:
        s = math.sqrt(1.0 + r[1][1] - r[0][0] - r[2][2]) * 2
        q = ((r[0][1] + r[1][0]) / s, 0.25 * s, (r[1][2] + r[2][1]) / s, (r[0][2] - r[2][0]) / s)
    else:
        s = math.sqrt(1.0 + r[2][2] - r[0][0] - r[1][1]) * 2
        q = ((r[0][2] + r[2][0]) / s, (r[1][2] + r[2][1]) / s, 0.25 * s, (r[1][0] - r[0][1]) / s)
    n = math.sqrt(sum((c * c for c in q)))
    return tuple((c / n for c in q))

def world(omo, bones, fr):
    out = {}
    for i, (name, parent, h) in enumerate(bones):
        s = omo.sample(h, fr)
        local = trs(*s) if s else trs((0, 0, 0), (0, 0, 0, 1), (1, 1, 1))
        out[name] = mul(out[bones[parent][0]], local) if 0 <= parent < len(bones) else local
    return out
