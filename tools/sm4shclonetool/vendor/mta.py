"""Material animations (.mta, MTA4): read; write property curves.

Adapted for Sm4shCloneTool from the Smash 4 research tools (comments and unused parts taken out; the tool
sets the code addresses itself, see its README "The executable")."""
import struct
import sys

def _cstr(d, o):
    return d[o:d.index(b'\x00', o)].decode('latin1')

def read(d):
    assert d[:4] == b'MTA4', d[:4]
    unk, frames, _start, _end, rate, mc, mo, vc, vo = struct.unpack('>9I', d[4:40])
    out = dict(unk=unk, frames=frames, rate=rate, mats=[], vis=[])
    for i in range(mc):
        e = struct.unpack('>I', d[mo + 4 * i:mo + 4 * i + 4])[0]
        no, mh, pc, pp, has_pat = struct.unpack('>IIIIB', d[e:e + 17])
        po, sno, mh2 = struct.unpack('>III', d[e + 20:e + 32])
        m = dict(name=_cstr(d, no), hash=mh, hash2=mh2, name2=_cstr(d, sno) if sno else None, props=[], pattern=None)
        for k in range(pc):
            q = struct.unpack('>I', d[pp + 4 * k:pp + 4 * k + 4])[0]
            pn, u1, count, fc, u2, typ, do = struct.unpack('>IIIIHHI', d[q:q + 24])
            values = [list(struct.unpack('>%df' % count, d[do + j * 4 * count:do + (j + 1) * 4 * count])) for j in range(fc)]
            m['props'].append(dict(name=_cstr(d, pn), u1=u1, u2=u2, type=typ, values=values))
        if has_pat:
            pd = struct.unpack('>I', d[po:po + 4])[0]
            if pd:
                default, kc, ko, pfc, pu = struct.unpack('>iIIIi', d[pd:pd + 20])
                m['pattern'] = dict(default=default, frames=pfc + 1, unk=pu, keys=[struct.unpack('>ii', d[ko + 8 * j:ko + 8 * j + 8]) for j in range(kc)])
        out['mats'].append(m)
    for i in range(vc):
        e = struct.unpack('>I', d[vo + 4 * i:vo + 4 * i + 4])[0]
        no, u1, do = struct.unpack('>III', d[e:e + 12])
        fc, u2, kc, ko = struct.unpack('>IHhI', d[do:do + 12])
        out['vis'].append(dict(name=_cstr(d, no), u1=u1, frames=fc, u2=u2, keys=[struct.unpack('>hBB', d[ko + 4 * j:ko + 4 * j + 4]) for j in range(kc)]))
    return out
ALIGN = 32

def _pad(b, n=ALIGN):
    return b + b'\x00' * (-len(b) % n)

def write(frames, mats, rate=60, unk=9, vis=()):
    out = bytearray(b'MTA4' + struct.pack('>9I', unk, frames, 0, frames - 1, rate, len(mats), 56 if mats else 0, 0, 0) + b'\x00' * 16)
    table = len(out)
    out += b'\x00' * (4 * len(mats))

    def align():
        out.extend(b'\x00' * (-len(out) % ALIGN))

    def put(at, fmt, *v):
        struct.pack_into(fmt, out, at, *v)
    for i, m in enumerate(mats):
        align()
        e = len(out)
        put(table + 4 * i, '>I', e)
        out += struct.pack('>IIIIB3xIII', e + 32, m['hash'] & 4294967295, len(m['props']), 0, 0, 0, 0, 0)
        out += _pad(m['name'].encode('latin1') + b'\x00', 4)
        put(e + 12, '>I', len(out))
        ptable = len(out)
        out += b'\x00' * (4 * len(m['props']))
        for k, p in enumerate(m['props']):
            vals = p['values']
            count = len(vals[0])
            align()
            q = len(out)
            put(ptable + 4 * k, '>I', q)
            out += struct.pack('>IIIIHHI8x', q + 32, p.get('u1', 1), count, len(vals), p.get('u2', 0), p.get('type', 1 if len(vals) > 1 else 2), 0)
            out += _pad(p['name'].encode('latin1') + b'\x00')
            put(q + 20, '>I', len(out))
            out += b''.join((struct.pack('>%df' % count, *v) for v in vals))
        put(e + 20, '>I', len(out))
    if vis:
        align()
        vt = len(out)
        put(32, '>II', len(vis), vt)
        out += b'\x00' * (4 * len(vis))
        for i, (name, keys) in enumerate(vis):
            align()
            e = len(out)
            put(vt + 4 * i, '>I', e)
            nm = _pad(name.encode('latin1') + b'\x00')
            out += struct.pack('>III', e + 32, 0, e + 32 + len(nm)) + b'\x00' * 20 + nm
            ko = len(out) + 32
            out += struct.pack('>IHhI', frames - 1, 1, len(keys), ko) + b'\x00' * 20
            out += b''.join((struct.pack('>hBB', f, v, 0) for f, v in keys))
        align()
    return bytes(out)

def _vis_bytes(base, vis):
    out = bytearray(b'\x00' * (4 * len(vis)))
    for i, (name, last, keys) in enumerate(vis):
        out += b'\x00' * (-(base + len(out)) % ALIGN)
        e = base + len(out)
        struct.pack_into('>I', out, 4 * i, e)
        nm = _pad(name.encode('latin1') + b'\x00')
        out += struct.pack('>III', e + 32, 0, e + 32 + len(nm)) + b'\x00' * 20 + nm
        ko = base + len(out) + 32
        out += struct.pack('>IHhI', last, 1, len(keys), ko) + b'\x00' * 20
        out += b''.join((struct.pack('>hBB', f, v, 0) for f, v in keys))
    return bytes(out)

def add_vis(d, tracks, append=()):
    r = read(d)
    vc, vo = struct.unpack('>II', d[32:40])
    if not vc:
        return d
    vis = [(v['name'], v['frames'], [(f, s) for f, s, _ in v['keys']]) for v in r['vis']]
    assert d[vo:] == _vis_bytes(vo, vis), 'vis layout'
    out = []
    for name, last, keys in vis:
        out.append((name, last, keys))
        if name in tracks:
            new, k = tracks[name]
            out.append((new, last, list(k) if k is not None else [(0, 0)]))
    out += [(n, vis[0][1], list(k)) for n, k in append]
    if len(out) == len(vis):
        return d
    b = bytearray(d[:vo]) + _vis_bytes(vo, out)
    struct.pack_into('>I', b, 32, len(out))
    return bytes(b)

def pac_map(d, fn):
    assert d[:4] == b'KCAP', d[:4]
    n = struct.unpack('>I', d[8:12])[0]
    ents = []
    for i in range(n):
        no, o, s = (struct.unpack('>I', d[16 + 4 * (i + k * n):20 + 4 * (i + k * n)])[0] for k in range(3))
        ents.append((no, o, s))
    files = [fn(_cstr(d, no), d[o:o + s]) for no, o, s in ents]
    if all((len(f) == s for f, (_no, _o, s) in zip(files, ents))):
        out = bytearray(d)
        for f, (_no, o, s) in zip(files, ents):
            out[o:o + s] = f
        return bytes(out)
    first = min((o for _no, o, _s in ents))
    out = bytearray(d[:first])
    for i, f in enumerate(files):
        out += b'\x00' * (-len(out) % 16)
        struct.pack_into('>I', out, 16 + 4 * (i + n), len(out))
        struct.pack_into('>I', out, 16 + 4 * (i + 2 * n), len(f))
        out += f
    if len(d) >= 8 and struct.unpack('>I', d[4:8])[0] == len(d):
        struct.pack_into('>I', out, 4, len(out))
    return bytes(out)
