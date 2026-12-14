#!/usr/bin/env python3
"""Minimal binary FBX 7.4 writer: a node tree with typed properties -> bytes (the layout tools/fbx_bin.py reads).

  import fbx_write as W
  root = [W.node('FBXHeaderExtension', [], [...]), ...]
  open(path, 'wb').write(W.encode(root))

A node is (name, [properties], [children]). A property is a typed tuple made by the helpers below: I (int32),
L (int64), D (double), F (float), S (string / bytes), C (bool), Y (int16), R (raw bytes), and arrays ai (int32),
al (int64), ad (double), af (float), ab (bool / byte). Arrays of 16+ entries are zlib-compressed (encoding 1).
Layout (Blender's encode_bin, FBX 7.4 = 32-bit offsets): the 27-byte header, the nodes (end offset, property count,
property bytes, name), a 13-byte null record after each node's children (and after a node with neither
properties nor children), the top-level null record and the footer.
"""
import struct
import zlib

import numpy as np

HEADER = b'Kaydara FBX Binary  \x00\x1a\x00'
FOOT_ID = b'\xfa\xbc\xab\x09\xd0\xc8\xd4\x66\xb1\x76\xfb\x83\x1c\xf7\x26\x7e'
FOOT_MAGIC = b'\xf8\x5a\x8c\x6a\xde\xf5\xd9\x7e\xec\xe9\x0c\xe3\x75\x8f\x29\x0b'
VERSION = 7400
NULL = b'\0' * 13
TICKS = 46186158000          # FBX time units a second


def I(v): return ('I', int(v))          # noqa: E704,E743
def L(v): return ('L', int(v))          # noqa: E704
def D(v): return ('D', float(v))        # noqa: E704
def F(v): return ('F', float(v))        # noqa: E704
def C(v): return ('C', bool(v))         # noqa: E704
def Y(v): return ('Y', int(v))          # noqa: E704
def R(v): return ('R', bytes(v))        # noqa: E704


def S(v):
    return ('S', v if isinstance(v, bytes) else str(v).encode('utf-8'))


def ai(v): return ('i', np.asarray(v, '<i4').ravel())   # noqa: E704
def al(v): return ('l', np.asarray(v, '<i8').ravel())   # noqa: E704
def ad(v): return ('d', np.asarray(v, '<f8').ravel())   # noqa: E704
def af(v): return ('f', np.asarray(v, '<f4').ravel())   # noqa: E704
def ab(v): return ('b', np.asarray(v, '<i1').ravel())   # noqa: E704


def node(name, props=(), children=()):
    return (name, list(props), list(children))


def name_class(name, cls):
    """an object's name property: b'name\\x00\\x01Class'"""
    return S(name.encode('utf-8') + b'\x00\x01' + cls.encode('ascii'))


def _prop(p):
    t, v = p
    if t == 'I':
        return b'I' + struct.pack('<i', v)
    if t == 'L':
        return b'L' + struct.pack('<q', v)
    if t == 'D':
        return b'D' + struct.pack('<d', v)
    if t == 'F':
        return b'F' + struct.pack('<f', v)
    if t == 'C':
        return b'C' + struct.pack('<B', 1 if v else 0)
    if t == 'Y':
        return b'Y' + struct.pack('<h', v)
    if t in ('S', 'R'):
        return t.encode() + struct.pack('<I', len(v)) + v
    raw = v.tobytes()
    if len(v) >= 16:
        z = zlib.compress(raw, 6)
        return t.encode() + struct.pack('<III', len(v), 1, len(z)) + z
    return t.encode() + struct.pack('<III', len(v), 0, len(raw)) + raw


def _node(out, n):
    name, props, kids = n
    start = len(out)
    out += b'\0' * 12
    nb = name.encode('ascii')
    out += struct.pack('<B', len(nb)) + nb
    p0 = len(out)
    for p in props:
        out += _prop(p)
    plen = len(out) - p0
    for k in kids:
        _node(out, k)
    if kids or not props:
        out += NULL
    struct.pack_into('<III', out, start, len(out), len(props), plen)


def encode(nodes):
    out = bytearray(HEADER + struct.pack('<I', VERSION))
    for n in nodes:
        _node(out, n)
    out += NULL
    out += FOOT_ID
    pad = ((len(out) + 15) & ~15) - len(out)
    out += b'\0' * (pad or 16)
    out += struct.pack('<I', VERSION) + b'\0' * 120 + FOOT_MAGIC
    return bytes(out)


# ---------------------------------------------------------------- Properties70 helpers
def P(name, ptype, label, flags, *vals):
    """a Properties70 'P' entry; vals typed tuples (or plain floats -> D, ints -> I, str -> S)"""
    vv = []
    for v in vals:
        if isinstance(v, tuple):
            vv.append(v)
        elif isinstance(v, bool):
            vv.append(I(int(v)))
        elif isinstance(v, int):
            vv.append(I(v))
        elif isinstance(v, float) or isinstance(v, np.floating):
            vv.append(D(v))
        else:
            vv.append(S(v))
    return node('P', [S(name), S(ptype), S(label), S(flags)] + vv)


def props70(*entries):
    return node('Properties70', [], list(entries))


def matrix(m):
    """a 4x4 (column vectors, numpy) -> FBX's 16 doubles (rows = the basis vectors, translation last)"""
    return ad(np.asarray(m, np.float64).T.ravel())
