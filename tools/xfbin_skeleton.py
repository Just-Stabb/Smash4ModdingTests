#!/usr/bin/env python3
"""An xfbin clump's skeleton (CyberConnect2: JoJo's ASBR) as a Smash 4 model.vbn / model.jtb on a base model's
joints (docs/yuya-build-plan.md, "Phase 2: models" in fighters/yuya/README.md).

  python3 -I tools/xfbin_skeleton.py SRC.xfbin BASE_DIR OUT_DIR --map MAP.json [--key body] [--scale 0.1]

SRC.xfbin  the model's xfbin (its first clump: CODEbod1.xfbin); read only, never executed
BASE_DIR   the base's Smash 4 model folder (model.vbn, model.jtb): fighter/rosetta/model/body/c00, .../tico/c00
MAP.json   the bone map ({KEY: {...}} or the map itself): see Map below; fighters/yuya/model.json "bones"
OUT_DIR    gets model.vbn, model.jtb and skeleton.json (the sidecar below)

Coordinates. ASBR is Z up, centimetres, facing -Y; Smash 4 is Y up, facing +Z: a point p goes to scale * A p, with A
= -90 degrees about X ((x, y, z) -> (x, z, -y)), and a bone's frame axes to A R (the same handedness, left still +X).

Bones, in this order:
  1. the base's joint-table-0 bones (fighters: the 26 TransN ... ThrowN; Luma: his 14) in the base's vbn order, with the
     base's hashes: each from the source bone the map renames to it, or, when the map names none (Yuya's ThrowN), a
     new bone at the base's place (its local to its base parent, turned with that parent);
  2. every other source bone the model keeps (skinned, or an ancestor of a kept one, or named in "keep"), parents
     first, under its nearest kept source ancestor; its name is the source's without the clump prefix, spaces as
     '_' ("4fgm01t0 l cheek 03" -> "l_cheek_03"), its hash CRC32 of that name;
  3. the map's "extra" bones: the base's other joint-table bones (Rosalina's TicoN / FaceN, base hash, at the base's
     place under the nearest kept base ancestor) and new joints (proxies: own hash, at a given point under a given
     bone), all leaves with nothing skinned to them.
A standard bone's parent is the base's (asserted to be a source ancestor): a source bone between two standard ones
(Yuya's spine1 between spine = WaistN and spine2 = BustN) stays as a child of the lower one.

Frames (--no-reorient keeps the source's). The base's motions key every standard bone's local rotation and position,
so a standard bone's world in a base motion is the base's; skinning moves a vertex by world(posed) x world(bind)^-1.
For the base's animations to turn our limbs as they turn the base's, a standard bone's bind frame is the base's bind
frame for that bone, swung by the smallest rotation that takes the base's limb direction (bone -> its standard child:
the centre one when it has several, e.g. HipN -> WaistN) onto ours; a bone with no child (HandN, HeadN, ToeN, the
HaveN) or in the map's "fixed" (default TransN, RotN: the roots, no limb) takes its parent's swing; position: ours. Other bones keep the source's frame (relative to their parent's
bind they never move). The sidecar records each bone's frame change, C = (A R_src)^-1 R_ours, so a converter of the
source's own animations (phase 3) gives each bone world(t) = [A R_src(t) C | scale A t_src(t)].

Joint table: the base's (the same bone names, our indices); table 1 (fighters) gets the extra bones' joints named in
"table1" appended after the base's entries (ACMD joint 1000 + k). A weapon's table (Luma's: one u16 count, then the
entries) is written the same way, never longer than the base's.

Map (JSON): {"prefix": "4fgm01t0", "rename": {"trall": "TransN", ...}, "drop": [...], "keep": [...], "fixed": [...],
             "extra": [{"name": "TicoN", "from_base": true} | {"name": "HS_NeckN", "parent": "TransN",
                        "at": [x, y, z], "table1": true}]}
"""
import argparse
import json
import math
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

A = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])          # ASBR Z up -> Smash Y up
NO_PARENT = 0x0FFFFFFF
MIN_LEN = 1e-4


# ---------------------------------------------------------------- maths (column vectors)
def _rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])][axis]


def euler_mat(rx, ry, rz):
    """the VBN's Euler (radians): R = Rz Ry Rx"""
    return _rot(2, math.degrees(rz)) @ _rot(1, math.degrees(ry)) @ _rot(0, math.degrees(rx))


def euler_of(r):
    """rotation matrix -> the VBN's (rx, ry, rz), R = Rz Ry Rx"""
    sy = -r[2, 0]
    ry = math.asin(max(-1.0, min(1.0, sy)))
    if abs(sy) < 0.9999:
        return math.atan2(r[2, 1], r[2, 2]), ry, math.atan2(r[1, 0], r[0, 0])
    return math.atan2(-r[1, 2], r[1, 1]), ry, 0.0


def swing(a, b):
    """the smallest rotation taking direction a onto direction b (identity when either is ~0)"""
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na < MIN_LEN or nb < MIN_LEN:
        return np.eye(3)
    a, b = a / na, b / nb
    v, c = np.cross(a, b), float(np.dot(a, b))
    if c < -0.999999:                       # opposite: half a turn about any axis perpendicular to a
        p = np.cross(a, [1.0, 0, 0] if abs(a[0]) < 0.9 else [0, 1.0, 0])
        p /= np.linalg.norm(p)
        return 2 * np.outer(p, p) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def mat4(r, t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = r, t
    return m


def quat(r):
    """rotation matrix -> (x, y, z, w)"""
    tr = r[0, 0] + r[1, 1] + r[2, 2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = ((r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s, 0.25 * s)
    elif r[0, 0] > r[1, 1] and r[0, 0] > r[2, 2]:
        s = math.sqrt(1.0 + r[0, 0] - r[1, 1] - r[2, 2]) * 2
        q = (0.25 * s, (r[0, 1] + r[1, 0]) / s, (r[0, 2] + r[2, 0]) / s, (r[2, 1] - r[1, 2]) / s)
    elif r[1, 1] > r[2, 2]:
        s = math.sqrt(1.0 + r[1, 1] - r[0, 0] - r[2, 2]) * 2
        q = ((r[0, 1] + r[1, 0]) / s, 0.25 * s, (r[1, 2] + r[2, 1]) / s, (r[0, 2] - r[2, 0]) / s)
    else:
        s = math.sqrt(1.0 + r[2, 2] - r[0, 0] - r[1, 1]) * 2
        q = ((r[0, 2] + r[2, 0]) / s, (r[1, 2] + r[2, 1]) / s, 0.25 * s, (r[1, 0] - r[0, 1]) / s)
    n = math.sqrt(sum(x * x for x in q))
    return [x / n for x in q]


# ---------------------------------------------------------------- the base (Smash 4 vbn / jtb)
def read_vbn(data):
    """[(name, parent or -1, hash, local 4x4)] of a model.vbn (either byte order)"""
    e = '<' if data[:4] == b' NBV' else '>'
    n = struct.unpack(e + 'I', data[8:12])[0]
    out = []
    for i in range(n):
        o = 28 + 76 * i
        name = data[o:o + 64].split(b'\0')[0].decode()
        _t, p, h = struct.unpack(e + 'IiI', data[o + 64:o + 76])
        f = struct.unpack(e + '9f', data[28 + 76 * n + 36 * i:28 + 76 * n + 36 * i + 36])
        m = mat4(euler_mat(*f[3:6]) @ np.diag(f[6:9]), f[0:3])
        out.append((name, -1 if p in (NO_PARENT, -1) or p >= n else p, h, m))
    return out


def worlds(bones):
    w = []
    for _n, p, _h, m in bones:
        w.append(m if p < 0 else w[p] @ m)
    return w


def read_jtb(data):
    """(tables, weapon): a fighter's model.jtb (u16 n1, u16 n2, then n1 + n2 s16) -> [t0, t1]; a weapon's (u16 n, then
    n s16: Luma's) -> [t0]"""
    n = struct.unpack('>H', data[:2])[0]
    if len(data) == 2 + 2 * n:
        return [list(struct.unpack('>%dh' % n, data[2:2 + 2 * n]))], True
    n1, n2 = struct.unpack('>HH', data[:4])
    v = list(struct.unpack('>%dh' % (n1 + n2), data[4:4 + 2 * (n1 + n2)]))
    return [v[:n1], v[n1:]], False


def write_jtb(tables, weapon, tail=b''):
    if weapon:
        return struct.pack('>H', len(tables[0])) + struct.pack('>%dh' % len(tables[0]), *tables[0])
    t0, t1 = tables
    return struct.pack('>HH', len(t0), len(t1)) + struct.pack('>%dh' % len(t0 + t1), *(t0 + t1)) + tail


# ---------------------------------------------------------------- the source (xfbin clump)
def clump_bones(clump, scale):
    """[(name, parent, world 4x4 in Smash axes and units)] of an xfbin clump (xfbin.parse_clump) at rest: a coord's
    local = T(pos) Rx Ry Rz S (degrees)"""
    loc = []
    for b in clump['bones']:
        r = _rot(0, b['rot'][0]) @ _rot(1, b['rot'][1]) @ _rot(2, b['rot'][2])
        loc.append(mat4(r @ np.diag(b['scale']), b['pos']))
    w = [None] * len(loc)
    for i, b in enumerate(clump['bones']):
        p = b['parent']
        w[i] = loc[i] if p < 0 or p >= len(loc) else w[p] @ loc[i]
    out = []
    for i, b in enumerate(clump['bones']):
        r = w[i][:3, :3]
        s = np.linalg.norm(r, axis=0)
        out.append((b['name'], b['parent'] if 0 <= b['parent'] < len(loc) else -1,
                    mat4(A @ (r / s), scale * (A @ w[i][:3, 3]))))
    return out


def skinned_bones(clump):
    """{source bone index: vertex count} weighted to it (rigid models: their mesh bone)"""
    import xfbin
    used = {}
    for m in xfbin.all_models(clump):
        p = m.parsed()
        if not p.get('nud'):
            continue
        for g in p['nud']['groups']:
            for me in g['meshes']:
                if me['bone_ids'] is None:
                    used[p['mesh_bone']] = used.get(p['mesh_bone'], 0) + len(me['pos'])
                    continue
                ids, wt = me['bone_ids'], me['weights']
                for b in np.unique(ids[wt > 0]):
                    used[int(b)] = used.get(int(b), 0) + int((ids[wt > 0] == b).sum())
    return used


def short_name(name, prefix):
    if prefix and name.startswith(prefix + ' '):
        name = name[len(prefix) + 1:]
    return name.replace(' ', '_')


# ---------------------------------------------------------------- the skeleton
class XSkeleton:
    """bones: [{name, parent, hash, world (bind, 4x4), src (source index or None), corr (frame change)}]; src_of: source
    index -> our index (its nearest kept ancestor for a dropped one)"""

    def __init__(self, src, used, base_vbn, base_jtb, bmap, reorient=True):
        self.prefix = bmap.get('prefix', '')
        names = [short_name(n, self.prefix) for n, _p, _w in src]
        self.src_names = names
        self.src_full = [n for n, _p, _w in src]
        sidx = {n: i for i, n in enumerate(names)}
        parent = [p for _n, p, _w in src]
        sw = [w for _n, _p, w in src]
        base = read_vbn(base_vbn)
        bw = worlds(base)
        bidx = {b[0]: i for i, b in enumerate(base)}
        tables, self.weapon = read_jtb(base_jtb)
        self.base_tables = [[base[v][0] for v in t] for t in tables]
        self.base_tail = b'' if self.weapon else base_jtb[4 + 2 * sum(len(t) for t in tables):]
        rename = bmap.get('rename', {})
        to_std = {}
        for s, b in rename.items():
            s = short_name(s, self.prefix)
            assert s in sidx, 'rename: no source bone %r' % s
            assert b in bidx, 'rename: no base bone %r' % b
            to_std[sidx[s]] = b
        std_of = {b: s for s, b in to_std.items()}
        std = sorted({bidx[n] for n in self.base_tables[0]})
        assert std == list(range(len(std))), 'the base\'s joint table 0 bones are not its first bones'
        std_names = [base[i][0] for i in std]

        def src_anc(i):
            while i >= 0:
                yield i
                i = parent[i]

        # kept source bones: skinned ones, their ancestors, the renamed ones, "keep"; less "drop"
        keep = set(used) | set(to_std) | {sidx[short_name(n, self.prefix)] for n in bmap.get('keep', ())}
        for i in list(keep):
            keep |= set(src_anc(i))
        keep -= {sidx[short_name(n, self.prefix)] for n in bmap.get('drop', ())} - set(to_std)
        for i in keep:
            assert parent[i] < 0 or parent[i] in keep or any(a in keep for a in src_anc(parent[i])), names[i]
        bones = []
        by_name = {}

        def add(name, par, h, world, s=None, kind='source'):
            assert name not in by_name, name
            by_name[name] = len(bones)
            bones.append(dict(name=name, parent=par, hash=h, world=world, src=s, kind=kind))

        # 1. the standard bones, the base's order
        swings = {}
        fixed = set(bmap.get('fixed', ('TransN', 'RotN')))
        for bi in std:
            bname, bpar, bh, _m = base[bi]
            par = by_name[base[bpar][0]] if bpar >= 0 else -1
            s = std_of.get(bname)
            pswing = swings.get(bpar, np.eye(3))
            if s is None:               # a new bone at the base's place, turned with its parent
                pw = bones[par]['world'] if par >= 0 else np.eye(4)
                bpw = bw[bpar] if bpar >= 0 else np.eye(4)
                r = pswing @ bw[bi][:3, :3]
                t = pw[:3, 3] + pswing @ (bw[bi][:3, 3] - bpw[:3, 3])
                swings[bi] = pswing
                add(bname, par, bh, mat4(r, t), None, 'new')
                continue
            if par >= 0 and bones[par]['src'] is not None:
                assert bones[par]['src'] in set(src_anc(s)), '%s: the base parent %s is not a source ancestor' % (
                    bname, base[bpar][0])
            if not reorient:
                add(bname, par, bh, sw[s], s)
                continue
            # the limb direction: to the standard child (the centre one of several), in the base and in the source
            kids = [k for k in std if base[k][1] == bi and base[k][0] in std_of]
            if len(kids) > 1:
                kids.sort(key=lambda k: abs(bw[k][0, 3]))
            rot = pswing
            if kids and bname not in fixed:
                k = kids[0]
                db = bw[k][:3, 3] - bw[bi][:3, 3]
                ds = sw[std_of[base[k][0]]][:3, 3] - sw[s][:3, 3]
                if np.linalg.norm(db) > MIN_LEN and np.linalg.norm(ds) > MIN_LEN:
                    rot = swing(db, ds)
            swings[bi] = rot
            add(bname, par, bh, mat4(rot @ bw[bi][:3, :3], sw[s][:3, 3]), s)
        # 2. the other kept source bones, parents first
        rest = [i for i in range(len(src)) if i in keep and i not in to_std]
        while rest:
            done = []
            for i in rest:
                a = parent[i]
                while a >= 0 and a not in keep:
                    a = parent[a]
                pname = (to_std.get(a) or names[a]) if a >= 0 else None
                if pname is not None and pname not in by_name:
                    continue
                add(names[i], by_name[pname] if pname else -1, zlib.crc32(names[i].encode()) & 0xFFFFFFFF, sw[i], i)
                done.append(i)
            assert done, 'bone parents loop'
            rest = [i for i in rest if i not in done]
        # 3. extra bones
        self.table1_extra = []
        for e in bmap.get('extra', ()):
            if e.get('from_base'):
                bi = bidx[e['name']]
                b = base[bi][1]
                while base[b][0] not in by_name:
                    b = base[b][1]
                par = by_name[base[b][0]]
                pw = bones[par]['world']
                sw_ = pw[:3, :3] @ bw[b][:3, :3].T            # our parent's frame against the base's
                r = sw_ @ bw[bi][:3, :3]
                t = pw[:3, 3] + sw_ @ (bw[bi][:3, 3] - bw[b][:3, 3])
                h = base[bi][2] if e.get('hash', 'base') == 'base' else zlib.crc32((e['name'] + '#jtb').encode()) & 0xFFFFFFFF
                add(e['name'], par, h, mat4(r, t), None, 'base extra')
            else:
                par = by_name[e['parent']]
                add(e['name'], par, zlib.crc32(e['name'].encode()) & 0xFFFFFFFF,
                    mat4(np.eye(3), np.asarray(e.get('at', bones[par]['world'][:3, 3]), float)), None, 'joint')
            if e.get('table1'):
                self.table1_extra.append(e['name'])
        hashes = [b['hash'] for b in bones]
        assert len(set(hashes)) == len(hashes), 'bone hash collision'
        own = {b['hash'] for b in bones if b['kind'] in ('source', 'joint') and b['name'] not in bidx}
        clash = own & {b[2] for b in base}
        assert not clash, 'own bone hashes equal to base bones\': %s' % sorted(clash)
        for b in bones:
            b['corr'] = (np.linalg.inv(sw[b['src']][:3, :3]) @ b['world'][:3, :3]) if b['src'] is not None else None
        self.bones = bones
        self.by_name = by_name
        self.std_names = std_names
        self.base_names = [b[0] for b in base]
        self.src_of = {}
        for i in range(len(src)):
            a = i
            while a >= 0 and a not in keep:
                a = parent[a]
            name = (to_std.get(a) or names[a]) if a >= 0 else std_names[0]
            self.src_of[i] = by_name[name]
        for i in to_std:
            self.src_of[i] = by_name[to_std[i]]

    # -------------------------------------------------------- writers
    def local(self, i):
        b = self.bones[i]
        return b['world'] if b['parent'] < 0 else np.linalg.inv(self.bones[b['parent']]['world']) @ b['world']

    def vbn(self):
        """little-endian model.vbn as the game's fighters' (' NBV', 2, 1), every bone type 0"""
        n = len(self.bones)
        out = struct.pack('<4sHHI4I', b' NBV', 2, 1, n, n, 0, 0, 0)
        for b in self.bones:
            out += b['name'].encode()[:63].ljust(64, b'\0') + struct.pack(
                '<IiI', 0, NO_PARENT if b['parent'] < 0 else b['parent'], b['hash'])
        for i in range(n):
            m = self.local(i)
            r = m[:3, :3]
            s = np.linalg.norm(r, axis=0)
            out += struct.pack('<9f', *m[:3, 3], *euler_of(r / s), *s)
        return out

    def jtb(self):
        """the base's joint table, the same bone names at our indices; table 1 + the extra joints"""
        tables = [[self.by_name[n] for n in t] for t in self.base_tables]
        if self.table1_extra:
            assert not self.weapon, 'a weapon\'s joint table has no table 1'
            tables[1] += [self.by_name[n] for n in self.table1_extra]
        return write_jtb(tables, self.weapon, self.base_tail)

    def joint_ids(self):
        """{name: ACMD joint id}: table 0 from 0 (a fighter's 0 is TransN) or 2000 (a weapon's), table 1 from 1000"""
        out = {}
        tables = [self.base_tables[0]] + ([self.base_tables[1] + self.table1_extra] if not self.weapon else [])
        for k, t in enumerate(tables):
            for j, n in enumerate(t):
                out.setdefault(n, (2000 if self.weapon else 1000 * k) + j)
        return out

    def sidecar(self, scale):
        return dict(
            axes='Smash = scale * A * source; A = [[1,0,0],[0,0,1],[0,-1,0]] (ASBR Z up -> Y up)', scale=scale,
            frame_change='our bind world rotation = A R_src C: a source animation gives world(t) = [A R_src(t) C | '
                         'scale A t_src(t)] (C per bone below; identity for non-standard bones)',
            bones=[dict(index=i, name=b['name'], parent=b['parent'], hash='0x%08X' % b['hash'], kind=b['kind'],
                        source=self.src_full[b['src']] if b['src'] is not None else None,
                        bind_pos=[round(float(x), 5) for x in b['world'][:3, 3]],
                        frame_change=[round(x, 6) for x in quat(b['corr'])] if b['corr'] is not None else None)
                   for i, b in enumerate(self.bones)],
            joints=self.joint_ids(),
            dropped={n: self.bones[self.src_of[i]]['name'] for i, n in enumerate(self.src_full)
                     if self.bones[self.src_of[i]]['src'] != i})


def load_map(path, key=None):
    m = json.load(open(path))
    if key:
        for k in key.split('.'):
            m = m[k]
    return m


def build(src_xfbin, base_dir, bmap, scale=0.1, reorient=True):
    import xfbin
    xf = xfbin.load(src_xfbin)
    clump = xf.clumps()[0]
    src = clump_bones(clump, scale)
    used = skinned_bones(clump)
    return XSkeleton(src, used, open(os.path.join(base_dir, 'model.vbn'), 'rb').read(),
                     open(os.path.join(base_dir, 'model.jtb'), 'rb').read(), bmap, reorient), clump


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('base')
    ap.add_argument('out')
    ap.add_argument('--map', required=True)
    ap.add_argument('--key', help='the map\'s key in MAP.json (dotted)')
    ap.add_argument('--scale', type=float, default=0.1)
    ap.add_argument('--no-reorient', action='store_true')
    a = ap.parse_args()
    sk, _c = build(a.src, a.base, load_map(a.map, a.key), a.scale, not a.no_reorient)
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, 'model.vbn'), 'wb').write(sk.vbn())
    open(os.path.join(a.out, 'model.jtb'), 'wb').write(sk.jtb())
    json.dump(sk.sidecar(a.scale), open(os.path.join(a.out, 'skeleton.json'), 'w'), indent=1)
    print('%d bones (%d standard, %d source kept, %d extra); jtb %s' % (
        len(sk.bones), len(sk.std_names), sum(b['kind'] == 'source' for b in sk.bones) - sum(
            1 for b in sk.bones[:len(sk.std_names)] if b['src'] is not None),
        sum(b['kind'] in ('base extra', 'joint') for b in sk.bones), [len(t) for t in read_jtb(sk.jtb())[0]]))


if __name__ == '__main__':
    main()
