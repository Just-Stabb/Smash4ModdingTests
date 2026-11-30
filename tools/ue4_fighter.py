#!/usr/bin/env python3
"""An Unreal Engine 4 fighter (UE Viewer / umodel rips: .psk skeletal mesh, .psa animations, .png textures, the
material .mat lists) as a Smash 4 fighter model folder and motion packs on a base fighter's slots. First used for
Cementoss (My Hero Ultra Rumble's Ch101, fighters/cementoss/README.md), on Mario's base.

  python3 -I tools/ue4_fighter.py model PSK BASE_cNN OUT_cNN [--tex-id ID] [--config CFG.json]
  python3 -I tools/ue4_fighter.py motions PSK BASE_FIGHTER OUT_FIGHTER --config CFG.json [--only NAME ...]

(run with -I: the rips are untrusted data, so nothing is imported from their folders.)

Coordinates. A psk / psa as umodel writes it: Z up, the character facing -Y, X lateral (its left at +X), centimetres.
Bone quaternions are conjugated (x, y, z negated) for every bone but the root, as umodel stores them. Smash 4: Y up,
the bind facing +Z, X lateral (left +X). So a UE point p is SCALE x C p with C = [[1,0,0],[0,0,1],[0,-1,0]], and a
UE bone's world rotation R is C R (the bone keeps its own local axes).

Skeleton (model.vbn): the base's 26 standard bones first (TransN ... ThrowN, the base's names, order, parents and
hashes: the game, the IK and the joint table know them), each from the UE bone the config names (STANDARD); UE bones
between two standard bones (the config's "fold": UE's hip under the legs, spine under the chest) are folded into the
child (its bind / every frame: the chain), and stay as extra bones for the vertices weighted to them; then every
other kept UE bone, parents first (its own name, CRC32 hash); face bones the config drops give their weights to the
nearest kept ancestor; last, the base's joint table 1 bones (Mario's HatN / FaceN) as leaves of their own.

Bone frames. A standard bone's bind world rotation is the base's own bone's (its local axes, so the base's hitbox and
hurtbox offsets on it point the same way along the limb) turned by the smallest rotation that takes the base bone's
direction (to its child in the config's "dirs") onto ours. The other bones keep UE's frames.

Motions:
- the source's own (the config's "motions": a psa, a frame range, sequences of pieces, a loop): each frame's UE world
  transforms (psa locals; translations the psa's: it was authored on this skeleton, RetargetSource), C x SCALE, the
  whole body turned by the config's yaw about Y (Smash's side view), its root (TransN) at the origin: the psa's root
  motion (bEnableRootMotion) left out, the game moves the fighter; 30 fps resampled to 60 (slerp).
- every other motion of the base: the base's own animation retargeted. A standard bone (and a finger the config maps)
  takes the base bone's world rotation at that frame: its bind frame is the base's turned onto our limb, so the
  limb points where the base's does, with the base's twist. Bones with no base bone keep their bind pose relative to
  their parent (the folded spine half way between the waist and the chest). Positions follow from our bone lengths;
  TransN / RotN / HipN's translations are the base's x the hip-height ratio.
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
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import nud  # noqa: E402
import nut  # noqa: E402
import omo  # noqa: E402

C = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])
FPS_RATIO = 2               # psa 30 fps -> Smash 60

# Smash 4 name <- UE bone (None: a bone of our own, at the base's bind relative to its parent)
STANDARD = [('TransN', 'root'), ('RotN', 'jointroot'), ('HipN', 'COG'), ('LLegJ', 'L_leg'), ('LKneeJ', 'L_knee'),
            ('LFootJ', 'L_ankle'), ('LToeN', 'L_toe'), ('RLegJ', 'R_leg'), ('RKneeJ', 'R_knee'), ('RFootJ', 'R_ankle'),
            ('RToeN', 'R_toe'), ('WaistN', 'waist'), ('BustN', 'chest'), ('LShoulderN', 'L_collar'),
            ('LShoulderJ', 'L_arm'), ('LArmJ', 'L_elbow'), ('LHandN', 'L_hand'), ('RShoulderN', 'R_collar'),
            ('RShoulderJ', 'R_arm'), ('RArmJ', 'R_elbow'), ('RHandN', 'R_hand'), ('NeckN', 'neck'), ('HeadN', 'head'),
            ('RHaveN', 'R_weapon'), ('LHaveN', 'L_weapon'), ('ThrowN', None)]


# ---------------------------------------------------------------- math
def qmat(q):
    """quaternion(s) x y z w -> 3x3"""
    q = np.asarray(q, np.float64)
    x, y, z, w = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    r = np.empty(q.shape[:-1] + (3, 3))
    r[..., 0, 0] = 1 - 2 * (y * y + z * z)
    r[..., 0, 1] = 2 * (x * y - z * w)
    r[..., 0, 2] = 2 * (x * z + y * w)
    r[..., 1, 0] = 2 * (x * y + z * w)
    r[..., 1, 1] = 1 - 2 * (x * x + z * z)
    r[..., 1, 2] = 2 * (y * z - x * w)
    r[..., 2, 0] = 2 * (x * z - y * w)
    r[..., 2, 1] = 2 * (y * z + x * w)
    r[..., 2, 2] = 1 - 2 * (x * x + y * y)
    return r


def mat2q(m):
    m = np.asarray(m, np.float64)
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q)
    q /= np.linalg.norm(q)
    return -q if q[3] < 0 else q


def slerp(a, b, t):
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + t * (b - a)
        return q / np.linalg.norm(q)
    th = math.acos(d)
    return (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / math.sin(th)


def align(a, b):
    """the smallest rotation taking direction a onto b"""
    a = np.asarray(a, np.float64) / np.linalg.norm(a)
    b = np.asarray(b, np.float64) / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if c < -0.9999:
        p = np.cross(a, [1, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 1, 0])
        p /= np.linalg.norm(p)
        return 2 * np.outer(p, p) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def yaw(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def euler_of(r):
    """rotation matrix -> the VBN's (rx, ry, rz): R = Rz Ry Rx"""
    sy = -r[2, 0]
    ry = math.asin(max(-1.0, min(1.0, sy)))
    if abs(sy) < 0.9999:
        rx = math.atan2(r[2, 1], r[2, 2])
        rz = math.atan2(r[1, 0], r[0, 0])
    else:
        rx = math.atan2(-r[1, 2], r[1, 1])
        rz = 0.0
    return rx, ry, rz


# ---------------------------------------------------------------- psk / psa
def chunks(b):
    o, out = 0, {}
    while o + 32 <= len(b):
        cid = b[o:o + 20].split(b'\0')[0].decode('latin1')
        _tf, ds, dc = struct.unpack_from('<iii', b, o + 20)
        o += 32
        out[cid] = (ds, dc, o)
        o += ds * dc
    return out


class Psk:
    def __init__(self, path):
        b = open(path, 'rb').read()
        c = chunks(b)
        self.path = path
        ds, dc, o = c['PNTS0000']
        self.points = np.frombuffer(b, '<f4', dc * 3, o).reshape(-1, 3).astype(np.float64)
        ds, dc, o = c['VTXW0000']
        big = len(self.points) > 65536
        dt = np.dtype([('p', '<u4' if big else '<u2'), ('pad', '<u2')] if not big else [('p', '<u4')])
        w = np.frombuffer(b, np.dtype([('p', '<u2'), ('pad', '<u2'), ('u', '<f4'), ('v', '<f4'), ('m', 'u1'),
                                       ('r', 'u1'), ('pad2', '<u2')]), dc, o)
        if big:
            raise SystemExit('psk with more than 65536 points: not supported')
        del dt
        self.wpoint = w['p'].astype(np.int64)
        self.wuv = np.stack([w['u'], w['v']], 1).astype(np.float64)
        ds, dc, o = c['FACE0000']
        f = np.frombuffer(b, np.dtype([('w', '<u2', 3), ('m', 'u1'), ('a', 'u1'), ('s', '<u4')]), dc, o)
        self.faces = f['w'].astype(np.int64)
        self.fmat = f['m'].astype(np.int64)
        ds, dc, o = c['MATT0000']
        self.mats = [b[o + i * ds:o + i * ds + 64].split(b'\0')[0].decode() for i in range(dc)]
        ds, dc, o = [v for k, v in c.items() if k.startswith('REFSKELT')][0]
        self.bones = []
        for i in range(dc):
            r = b[o + i * ds:o + (i + 1) * ds]
            name = r[:64].split(b'\0')[0].decode()
            _fl, _nc, par = struct.unpack_from('<Iii', r, 64)
            q = np.array(struct.unpack_from('<4f', r, 76), np.float64)
            p = np.array(struct.unpack_from('<3f', r, 92), np.float64)
            self.bones.append((name, par if i else -1, q, p))
        self.names = [n for n, _p, _q, _t in self.bones]
        self.parent = [p for _n, p, _q, _t in self.bones]
        ds, dc, o = c['RAWWEIGHTS']
        rw = np.frombuffer(b, np.dtype([('w', '<f4'), ('p', '<i4'), ('b', '<i4')]), dc, o)
        self.weights = [(float(x['w']), int(x['p']), int(x['b'])) for x in rw]
        if 'VTXNORMS' in c:
            ds, dc, o = c['VTXNORMS']
            self.normals = np.frombuffer(b, '<f4', dc * 3, o).reshape(-1, 3).astype(np.float64)
        else:
            self.normals = None

    def bind_world(self):
        """[(R 3x3, p)] UE world bind"""
        return ue_world(self.parent, [q for _n, _p, q, _t in self.bones], [t for _n, _p, _q, t in self.bones])


def ue_world(parent, quats, poss):
    out = []
    for i, (q, p) in enumerate(zip(quats, poss)):
        q = np.asarray(q, np.float64)
        if i > 0:
            q = np.array([-q[0], -q[1], -q[2], q[3]])
        r = qmat(q / np.linalg.norm(q))
        if parent[i] < 0:
            out.append((r, np.asarray(p, np.float64)))
        else:
            pr, pp = out[parent[i]]
            out.append((pr @ r, pp + pr @ np.asarray(p, np.float64)))
    return out


def read_psa(path):
    """(bone names, keys [frames, bones, 8]: pos 3, quat 4, time), every bone keyed every frame (AKF_ConstantKeyLerp)"""
    b = open(path, 'rb').read()
    c = chunks(b)
    ds, dc, o = c['BONENAMES']
    names = [b[o + i * ds:o + i * ds + 64].split(b'\0')[0].decode('latin1') for i in range(dc)]
    ds2, dc2, o2 = c['ANIMKEYS']
    keys = np.frombuffer(b, '<f4', dc2 * 8, o2).reshape(-1, 8).astype(np.float64)
    nf = dc2 // len(names)
    return names, keys.reshape(nf, len(names), 8)


# ---------------------------------------------------------------- config
def load_config(path):
    cfg = json.load(open(path))
    cfg.setdefault('fold', [])
    cfg.setdefault('drop_prefix', [])
    cfg.setdefault('keep', [])
    return cfg


def base_bind(vbn_path):
    """[(name, parent, hash)], [world 4x4] of a Smash 4 model.vbn"""
    import nud_preview
    return nud_preview.vbn_bind(vbn_path)


# ---------------------------------------------------------------- skeleton
class Skeleton:
    """bones: [name, parent index, hash, UE source (None: own)]; bind: world rotation / position per bone (Smash)"""

    def __init__(self, psk, base_vbn_path, base_jtb, cfg):
        self.cfg = cfg
        s = cfg['scale']
        bb, bw = base_bind(base_vbn_path)
        self.base_bones, self.base_world = bb, [np.array(m) for m in bw]
        bname = [n for n, _p, _h in bb]
        bhash = {n: h for n, _p, h in bb}
        uw = psk.bind_world()
        self.ue_bind = {n: (C @ r, s * (C @ p)) for n, (r, p) in zip(psk.names, uw)}
        self.ue_parent = {n: (psk.names[p] if p >= 0 else None) for n, p in zip(psk.names, psk.parent)}
        self.ue_local = {n: (q, t) for n, _p, q, t in psk.bones}
        keepset = set(cfg['keep'])
        late = set(cfg.get('keep_late', ())) & set(psk.names)
        self.kept = [n for n in psk.names if n not in late and
                     (n in keepset or not self._dropped(n, cfg.get('drop_under', ())))]
        bones = []
        index = {}
        std_src = dict(STANDARD)
        for name, src in STANDARD:
            bp = bb[bname.index(name)][1]
            parent = bp if 0 <= bp < 0x0FFFFFFF else -1
            bones.append([name, parent, bhash[name], src])
            if src is not None:
                index[src] = len(bones) - 1
        self.std = {n: i for i, (n, _p, _h, _s) in enumerate(bones)}
        # the UE bones a standard one's parent chain passes through (fold) must not be standard
        for f in cfg['fold']:
            assert f not in index, f
        rest = [n for n in self.kept if n not in index]
        while rest:
            moved = False
            for n in list(rest):
                p = self.ue_parent[n]
                while p is not None and p not in index and p not in self.kept:
                    p = self.ue_parent[p]
                if p is None or p in index:
                    index[n] = len(bones)
                    bones.append([n, index[p] if p is not None else 0, zlib.crc32(n.encode()) & 0xFFFFFFFF, n])
                    rest.remove(n)
                    moved = True
            assert moved, rest
        # the base's joint table 1 bones we have nothing for (Mario's HatN, FaceN): leaves of their own
        n1, n2 = struct.unpack('>HH', base_jtb[:4])
        vals = struct.unpack('>%dh' % (n1 + n2), base_jtb[4:4 + 2 * (n1 + n2)])
        self.jtb_vals = vals
        self.own = []
        for v in vals:
            name = bname[v]
            if name in self.std or name in [b[0] for b in bones]:
                continue
            b = v
            while bname[b] not in self.std:
                b = bb[b][1]
            bones.append([name, self.std[bname[b]], zlib.crc32((name + '#jtb').encode()) & 0xFFFFFFFF, None])
            self.own.append(name)
        # cfg 'keep_late': bones kept after all the others (their parents kept before them), so the earlier bones keep
        # their indices (Cementoss v3.2: the face rig's bones restored after v1's skeleton)
        for n in [n for n in psk.names if n in late]:
            p = self.ue_parent[n]
            while p is not None and p not in index:
                p = self.ue_parent[p]
            index[n] = len(bones)
            bones.append([n, index[p] if p is not None else 0, zlib.crc32(n.encode()) & 0xFFFFFFFF, n])
        assert len(set(b[2] for b in bones)) == len(bones), 'bone hash collision'
        self.bones = bones
        self.by_name = {b[0]: i for i, b in enumerate(bones)}
        self.index = index            # UE name -> our bone
        self.std_src = std_src
        self._bind_frames()

    def _dropped(self, n, under):
        """a bone below one of `under` (the face's own bones: their weights go to the nearest kept ancestor)"""
        p = self.ue_parent[n]
        while p is not None:
            if p in under:
                return True
            p = self.ue_parent[p]
        return False

    def ue_of(self, name):
        """the UE bone a vertex weight on `name` goes to: itself if kept, else its nearest kept ancestor's"""
        while name not in self.index:
            name = self.ue_parent[name]
        return self.index[name]

    def _bind_frames(self):
        """world bind rotation / position of every bone"""
        cfg = self.cfg
        bname = [n for n, _p, _h in self.base_bones]
        bwor = {n: m for (n, _p, _h), m in zip(self.base_bones, self.base_world)}
        R, P = [None] * len(self.bones), [None] * len(self.bones)
        self.align = {}
        for i, (name, parent, _h, src) in enumerate(self.bones):
            if name in self.std and src is not None:
                p = self.ue_bind[src][1]
                rm = bwor[name][:3, :3]
                d = cfg['dirs'].get(name)
                a = self.align.get(self.bones[parent][0], np.eye(3)) if parent >= 0 else np.eye(3)
                if d:
                    bd = bwor[d[0]][:3, 3] - bwor[name][:3, 3]
                    od = self.ue_bind[d[1]][1] - p
                    a = align(bd, od)
                self.align[name] = a
                R[i], P[i] = a @ rm, p
            elif src is not None:
                R[i], P[i] = self.ue_bind[src]
            else:
                # our own (ThrowN, HatN, FaceN): the base's bind relative to its parent, at our size
                bp = self.base_bones[bname.index(name)][1]
                pb = bwor[bname[bp]]
                rel = np.linalg.inv(pb) @ bwor[name]
                pr, pp = R[parent], P[parent]
                R[i] = pr @ (rel[:3, :3] / np.linalg.norm(rel[:3, :3], axis=0))
                P[i] = pp + pr @ (rel[:3, 3] * cfg.get('own_offset_scale', 1.0))
        # base bones that align toward folded / mapped finger bones: done; fingers' own frames: aligned to the base's
        for bn, un in cfg.get('fingers', {}).items():
            if un in self.index:
                i = self.index[un]
                kids = [c for c, p in self.ue_parent.items() if p == un and c in self.index]
                bkids = [n for (n, p, _h) in self.base_bones if 0 <= p < len(self.base_bones) and bname[p] == bn]
                rm = bwor[bn][:3, :3]
                a = np.eye(3)
                if kids and bkids:
                    a = align(bwor[bkids[0]][:3, 3] - bwor[bn][:3, 3], self.ue_bind[kids[0]][1] - P[i])
                elif cfg['fingers'].get('_tip_from_parent', True):
                    pu = self.ue_parent[un]
                    pb = [p for (n, p, _h) in self.base_bones if n == bn][0]
                    if pu in self.index:
                        a = align(bwor[bn][:3, 3] - bwor[bname[pb]][:3, 3], P[i] - self.ue_bind[pu][1])
                R[i] = a @ rm
        self.R, self.P = R, P

    def local(self, Rw, Pw):
        """world rotations / positions (lists) -> local 4x4 per bone"""
        out = []
        for i, (_n, parent, _h, _s) in enumerate(self.bones):
            m = np.eye(4)
            if parent < 0:
                m[:3, :3], m[:3, 3] = Rw[i], Pw[i]
            else:
                pr = Rw[parent]
                m[:3, :3] = pr.T @ Rw[i]
                m[:3, 3] = pr.T @ (Pw[i] - Pw[parent])
            out.append(m)
        return out

    def vbn(self):
        n = len(self.bones)
        out = struct.pack('<4sHHI4I', b' NBV', 2, 1, n, n, 0, 0, 0)
        for name, parent, h, _s in self.bones:
            out += name.encode()[:63].ljust(64, b'\0') + struct.pack('<IiI', 0, 0x0FFFFFFF if parent < 0 else parent, h)
        for m in self.local(self.R, self.P):
            t = m[:3, 3]
            out += struct.pack('<9f', *t, *euler_of(m[:3, :3]), 1.0, 1.0, 1.0)
        return out

    def jtb(self, base_jtb):
        bname = [n for n, _p, _h in self.base_bones]
        n1, n2 = struct.unpack('>HH', base_jtb[:4])
        out = []
        for v in self.jtb_vals:
            name = bname[v]
            b = v
            while bname[b] not in self.by_name:
                b = self.base_bones[b][1]
            out.append(self.by_name[bname[b]] if name not in self.by_name else self.by_name[name])
        return struct.pack('>HH', n1, n2) + struct.pack('>%dh' % len(out), *out) + base_jtb[4 + 2 * len(out):]


# ---------------------------------------------------------------- model
def textures_of(psk_path, mat_name):
    """(colour png, AO png or None) of a psk material: its .mat's texture triple (colorMask, AO, _D) of one prefix"""
    mdir = os.path.dirname(os.path.dirname(psk_path))
    root = os.path.dirname(os.path.dirname(mdir)) if os.path.basename(os.path.dirname(mdir)) in ('Or', 'Eq', 'Fm') \
        else os.path.dirname(mdir)
    names = []
    for cand in (os.path.join(mdir, 'Mat', mat_name + '.mat'),
                 os.path.join(root, 'Default', 'Mat', mat_name + '.mat')):
        if os.path.exists(cand):
            for line in open(cand, encoding='latin1'):
                if '=' in line:
                    v = line.strip().split('=', 1)[1]
                    if v.startswith('T_Ch'):
                        names.append(v)
            break
    if not names:
        raise SystemExit('no .mat for %s' % mat_name)
    first = names[0]
    if first.endswith('_colorMask'):
        pre = first[:-len('colorMask')]
    else:
        cm = [n for n in names if n.endswith('_colorMask')]
        pre = cm[0][:-len('colorMask')] if cm else None
    col = (pre + 'D') if pre and (pre + 'D') in names else [n for n in names if n.endswith('_D')][0]
    ao = (pre + 'AO') if pre and (pre + 'AO') in names else None

    def find(t):
        if t is None:
            return None
        for d in (os.path.join(mdir, 'Tex'), os.path.join(root, 'Default', 'Tex')):
            p = os.path.join(d, t + '.png')
            if os.path.exists(p):
                return p
        for sub in os.listdir(root):
            for dd in [os.path.join(root, sub)] + [os.path.join(root, sub, x) for x in os.listdir(os.path.join(root, sub))
                                                   if os.path.isdir(os.path.join(root, sub, x))]:
                p = os.path.join(dd, 'Tex', t + '.png')
                if os.path.exists(p):
                    return p
        raise SystemExit('texture %s not found' % t)
    return find(col), find(ao)


def load_rgba(path):
    from PIL import Image
    return np.asarray(Image.open(path).convert('RGBA'))


def build_model(psk_path, base, out, cfg, tex_id, log=print):
    import ultimate_fighter as U
    psk = Psk(psk_path)
    base_nud = nud.read(base + '/model.nud')
    base_jtb = open(base + '/model.jtb', 'rb').read()
    sk = Skeleton(psk, base + '/model.vbn', base_jtb, cfg)
    s = cfg['scale']
    tmpl = U.templates(base_nud)
    tex = U.Textures(None, tex_id)
    # per point: up to 4 (bone, weight) on our bones
    inf = [dict() for _ in range(len(psk.points))]
    for w, p, b in psk.weights:
        if w <= 0:
            continue
        k = sk.ue_of(psk.names[b])
        inf[p][k] = inf[p].get(k, 0.0) + w
    bi = np.zeros((len(inf), 4), np.int64)
    bw = np.zeros((len(inf), 4), np.int64)
    for i, d in enumerate(inf):
        items = sorted(d.items(), key=lambda kv: -kv[1])[:4] or [(sk.std['HipN'], 1.0)]
        tot = sum(v for _k, v in items)
        q = [int(round(255 * v / tot)) for _k, v in items]
        q[0] += 255 - sum(q)
        for j, (k, _v) in enumerate(items):
            bi[i, j], bw[i, j] = k, q[j]
    pos_all = s * (psk.points @ C.T)
    nrm_all = psk.normals @ C.T if psk.normals is not None else None
    polys = []
    for mi, mname in enumerate(psk.mats):
        fsel = np.nonzero(psk.fmat == mi)[0]
        if cfg.get('hide_bones'):
            # cfg 'hide_bones' (Cementoss v3.3.1: the attack brows' plate off on the goggles costume): triangles with a
            # vertex mostly on one of these bones left out
            hid = {psk.names.index(n) for n in cfg['hide_bones'] if n in psk.names}
            dom = {}
            for w_, p_, b_ in psk.weights:
                if w_ > 0.5:
                    dom[p_] = b_
            fsel = np.array([f for f in fsel if not any(dom.get(psk.wpoint[v]) in hid for v in psk.faces[f])],
                            np.int64)
        if not len(fsel):
            continue
        wedges = np.unique(psk.faces[fsel].ravel())
        remap = -np.ones(len(psk.wpoint), np.int64)
        remap[wedges] = np.arange(len(wedges))
        pts = psk.wpoint[wedges]
        # umodel writes faces wound clockwise against the normals: (w0, w2, w1)
        tri = remap[psk.faces[fsel]][:, [0, 2, 1]] if cfg.get('flip_winding', True) else remap[psk.faces[fsel]]
        p = nud.Polygon()
        p.pos = pos_all[pts]
        if nrm_all is not None:
            n = nrm_all[pts]
        else:
            n = np.tile([0.0, 1.0, 0.0], (len(pts), 1))
        ln = np.linalg.norm(n, axis=1, keepdims=True)
        n = np.where(ln > 1e-6, n / np.maximum(ln, 1e-9), [0.0, 1.0, 0.0])     # a zero normal: up
        p.nrm = n
        t = np.cross(n, [0.0, 1.0, 0.0])
        bad = np.linalg.norm(t, axis=1) < 1e-4
        t[bad] = np.cross(n[bad], [1.0, 0.0, 0.0])
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        p.tan, p.bit = t, np.cross(n, t)
        p.bones, p.weights = bi[pts], bw[pts]
        p.uvs = [psk.wuv[wedges]]
        p.col = np.full((len(pts), 4), U.WHITE)
        p.idx = tri.ravel()
        col, ao = textures_of(psk_path, mname)
        key = ('col', col, ao)
        if key not in tex.ids:
            img = load_rgba(col).astype(np.float64)
            if ao and cfg.get('bake_ao', True):
                a = U.resized(load_rgba(ao), img.shape[1], img.shape[0]).astype(np.float64)
                img[..., :3] *= 0.35 + 0.65 * a[..., :1] / 255.0
            img[..., 3] = 255
            tex.add(key, np.clip(np.round(img), 0, 255).astype(np.uint8), cfg.get('tex_top', 1024))
        m = tmpl['opaque'].copy()
        m.textures[0]['hash'] = tex.ids[key]
        if 'flat' not in tex.ids:
            tex.add('flat', np.tile(np.array([128, 128, 255, 255], np.uint8), (64, 64, 1)), 64)
        m.textures[1]['hash'] = tex.ids['flat']
        for tt in m.textures[:2]:
            tt['wrap_s'], tt['wrap_t'] = 1, 1
        bits, val = U.float_hash(mname)
        m.props = [(nm, ([val, 0.0, 0.0, 0.0] if nm == 'NU_materialHash' else v)) for nm, v in m.props]
        p.materials = [m]
        polys.append(p)
        log('  %s: %d triangles, colour %s%s' % (mname, len(fsel), os.path.basename(col),
                                                 ' x AO' if ao and cfg.get('bake_ao', True) else ''))
    slot = cfg.get('mesh_slot', 'Gamemodel')
    meshes = []
    for m in base_nud:
        if m.name == slot:
            meshes.append(nud.Mesh(m.name, polys, bone=-1, bind=4))
        else:
            # one empty triangle (a slot the base's material animations show / hide), named only our textures
            e = U.empty_polygon(tmpl)
            e.bones[:] = sk.std['HipN']
            for tt in e.materials[0].textures[:2]:
                tt['hash'] = tex.ids['flat']
            meshes.append(nud.Mesh(m.name, [e], bone=-1, bind=4))
    os.makedirs(out, exist_ok=True)
    import shutil
    for f in os.listdir(base):
        if os.path.isfile(os.path.join(base, f)):
            shutil.copy(os.path.join(base, f), os.path.join(out, f))
    open(out + '/model.vbn', 'wb').write(sk.vbn())
    open(out + '/model.jtb', 'wb').write(sk.jtb(base_jtb))
    open(out + '/model.nud', 'wb').write(nud.write(meshes, top_bone=len(sk.bones) - 1))
    metal = nud.read(base + '/metal.nud')
    mm = next(p.materials[0] for mt in metal for p in mt.polygons if len(p.materials[0].textures) >= 4).copy()
    metal_tex = tex.add(('metal',), U.base_texture(base + '/model.nut', mm.textures[0]['hash']), 256)
    mmeshes = []
    for m in meshes:
        ps = []
        for p in m.polygons:
            q = p.materials[0]
            mt = mm.copy()
            mt.textures[0]['hash'] = metal_tex
            mt.textures[2]['hash'] = q.textures[1]['hash']
            ps.append(U._with(p, [mt]))
        mmeshes.append(nud.Mesh(m.name, ps, -1, 4))
    open(out + '/metal.nud', 'wb').write(nud.write(mmeshes, top_bone=len(sk.bones) - 1))
    open(out + '/model.nut', 'wb').write(tex.nut())
    # no swing / helper bones of the base's (they name its bones)
    for f, data in (('model.sb', None), ('model.nhb', None)):
        src = cfg.get('empty_' + f.split('.')[1])
        if src and os.path.exists(src):
            shutil.copy(src, os.path.join(out, f))
    log('skeleton %d bones (%d standard, own %s); %d polygons in %s; textures %s' % (
        len(sk.bones), len(STANDARD), ', '.join(sk.own) or '-', len(polys), slot,
        ', '.join('0x%08X %dx%d' % (i, im.shape[1], im.shape[0]) for i, im in tex.images)))
    return sk


# ---------------------------------------------------------------- motions
def psa_frames(sk, psa_path, cfg, start=0, end=None, lift=0.0, flat=False, pelvis=None, yaw_deg=None, local_fn=None,
               pos_scale=None):
    """world (R, P) per bone per frame of a psa, our skeleton, at 30 fps: list of (R list, P list). local_fn(ue names,
    quats): changes the UE local rotations of a frame in place before anything else. pos_scale: the psa is another
    skeleton's with the same bones (MHUR's shared Ch000 motions on Ch101): its rotations only, every bone at our own
    bind length, the pelvis's keyed place x pos_scale (our pelvis height / its), `pelvis` given in our units"""
    names, keys = read_psa(psa_path)
    low = {n.lower(): i for i, n in enumerate(names)}
    s = cfg['scale']
    yw = yaw(cfg.get('yaw', 0.0) if yaw_deg is None else yaw_deg)
    ue_names = list(sk.ue_parent)
    ue_par = [ue_names.index(sk.ue_parent[n]) if sk.ue_parent[n] is not None else -1 for n in ue_names]
    # bind locals (for bones the psa doesn't key)
    end = keys.shape[0] if end is None else min(end, keys.shape[0])
    out = []
    for f in range(start, end):
        qs, ps = [], []
        for n in ue_names:
            j = low.get(n.lower())
            if j is None:                       # a bone the psa lacks: its bind local
                qs.append(sk.ue_local[n][0])
                ps.append(sk.ue_local[n][1])
                continue
            k = keys[f, j]
            qs.append(k[3:7])
            ps.append(k[0:3] if pos_scale is None or len(ps) <= 1 else sk.ue_local[n][1])
        if local_fn is not None:
            local_fn(ue_names, qs)
        qs[0] = sk.ue_local[ue_names[0]][0]           # the root: its bind (UE's Y-up -> Z-up turn), no root motion
        ps[0] = np.zeros(3)
        # the pelvis (jointroot, the root's child: its local Y is up) lowered by `lift` cm (MHUR's air motions hold
        # the body ~60 above the ground point); flat: its height held at the first frame's
        jr = ps[1].copy()
        if pelvis is not None:                       # held at this height (cm), the pose's own bob left out
            flat, lift = True, keys[start, low.get(ue_names[1].lower()), 1] - pelvis / (pos_scale or 1.0)
        if flat:
            jr[1] = keys[start, low.get(ue_names[1].lower()), 1]
        jr[1] -= lift
        ps[1] = jr if pos_scale is None else jr * pos_scale
        w = ue_world(ue_par, qs, ps)
        uw = {n: (yw @ C @ r, s * (yw @ C @ p)) for n, (r, p) in zip(ue_names, w)}
        R, P = [None] * len(sk.bones), [None] * len(sk.bones)
        for i, (name, parent, _h, src) in enumerate(sk.bones):
            if src is not None:
                r0 = sk.ue_bind[src][0]
                R[i] = uw[src][0] @ (r0.T @ sk.R[i])
                P[i] = uw[src][1]
            else:
                rel_r = sk.R[parent].T @ sk.R[i]
                rel_p = sk.R[parent].T @ (sk.P[i] - sk.P[parent])
                R[i] = R[parent] @ rel_r
                P[i] = P[parent] + R[parent] @ rel_p
        out.append((R, P))
    return out


def resample(frames, ratio=FPS_RATIO):
    """30 -> 60 fps: in-between frames by slerp / lerp per bone (world)"""
    if len(frames) < 2 or ratio == 1:
        return frames
    out = []
    for a, b in zip(frames[:-1], frames[1:]):
        out.append(a)
        for k in range(1, ratio):
            t = k / ratio
            R = [qmat(slerp(mat2q(ra), mat2q(rb), t)) for ra, rb in zip(a[0], b[0])]
            P = [pa + (pb - pa) * t for pa, pb in zip(a[1], b[1])]
            out.append((R, P))
    out.append(frames[-1])
    return out


class BaseAnim:
    """a base motion's world rotations / positions per frame"""

    def __init__(self, sk, data):
        self.o = omo.Omo(data)
        self.sk = sk
        self.frames = self.o.frames

    def world(self, fr):
        bb = self.sk.base_bones
        W = []
        for i, (name, parent, h) in enumerate(bb):
            smp = self.o.sample(h, fr)
            if smp is None:
                m = self.sk.base_local[i]
            else:
                m = np.eye(4)
                m[:3, :3] = qmat(np.array(smp[1])) * np.array(smp[2])
                m[:3, 3] = smp[0]
            W.append(m if not 0 <= parent < len(bb) else W[parent] @ m)
        return {n: w for (n, _p, _h), w in zip(bb, W)}


def retarget_frames(sk, data, cfg, grip=None):
    """the base's motion (OMO bytes) on our skeleton: list of (R list, P list) at 60 fps. grip (a ledge motion: the
    config's "grip"): 'first' / 'last': the whole body moved by one offset so that our hands' middle is where the
    base's is at that frame (the hands hold the ledge where the base's do; our longer arms and higher shoulders
    otherwise put them above it)"""
    if not hasattr(sk, 'base_local'):
        bb = sk.base_bones
        sk.base_local = [np.linalg.inv(sk.base_world[p]) @ sk.base_world[i] if 0 <= p < len(bb) else sk.base_world[i]
                         for i, (_n, p, _h) in enumerate(bb)]
    a = BaseAnim(sk, data)
    k = cfg['hip_ratio']
    fingers = cfg.get('fingers', {})
    rev_f = {u: b for b, u in fingers.items() if not b.startswith('_')}
    spine = cfg.get('spine_blend', {})
    out = []
    for fr in range(a.frames):
        W = a.world(fr)
        R, P = [None] * len(sk.bones), [None] * len(sk.bones)
        for i, (name, parent, _h, src) in enumerate(sk.bones):
            bn = name if name in sk.std else rev_f.get(src)
            if name in ('TransN', 'RotN', 'HipN'):
                # TransN where the base's is (a motion that moves the fighter by its root moves him as far: Mario's
                # Super Jump Punch rises as high); RotN / HipN about it at the hip-height ratio
                R[i] = W[name][:3, :3] / np.linalg.norm(W[name][:3, :3], axis=0)
                t0 = W['TransN'][:3, 3]
                P[i] = t0 + (W[name][:3, 3] - t0) * k
                continue
            if bn is not None and bn in W:
                m = W[bn][:3, :3]
                R[i] = m / np.linalg.norm(m, axis=0)
                if name in sk.std and src is None:
                    # our own standard bone (ThrowN): the base's world, its place the base's about TransN x the ratio
                    t0 = W['TransN'][:3, 3]
                    P[i] = t0 + (W[bn][:3, 3] - t0) * k
                    continue
            else:
                R[i] = None
            pr, pp = R[parent], P[parent]
            rel_p = sk.R[parent].T @ (sk.P[i] - sk.P[parent])
            P[i] = pp + pr @ rel_p
            if R[i] is None:
                R[i] = pr @ (sk.R[parent].T @ sk.R[i])
        # the folded spine between the waist and the chest: half way
        for n, (lo, hi, t) in spine.items():
            if n in sk.by_name:
                i, a_, b_ = sk.by_name[n], sk.by_name[lo], sk.by_name[hi]
                ra = R[a_] @ (sk.R[a_].T @ sk.R[i])
                rb = R[b_] @ (sk.R[b_].T @ sk.R[i])
                R[i] = qmat(slerp(mat2q(ra), mat2q(rb), t))
                # its children that aren't standard follow it
        out.append((R, P))
    if grip:
        fr = a.frames - 1 if grip == 'last' else 0
        W = a.world(fr)
        base_h = (W['LHandN'][:3, 3] + W['RHandN'][:3, 3]) / 2
        R, P = out[fr]
        ours = (P[sk.by_name['LHandN']] + P[sk.by_name['RHandN']]) / 2
        d = base_h - ours
        n = len(out)
        for f, (R, P) in enumerate(out):
            w = 1.0
            if grip == 'release':           # leaving the ledge (climb, attack, roll, jump): back to his own place by the end
                t = (f / max(n - 1, 1) - 0.35) / 0.65
                w = 1.0 - min(1.0, max(0.0, t))
            for i, (name, _p, _h, _s) in enumerate(sk.bones):
                if name != 'TransN':
                    P[i] = P[i] + d * w
    return out


def omo_bytes(head, sk, frames):
    """our bones' locals (every frame) as an OMO with the base motion's header"""
    import ultimate_fighter as U
    o = omo.Omo(b'OMO ' + head + struct.pack('>HHH', 0, len(frames), 0) + struct.pack('>III', 0x20, 0x20, 0x20))
    locs = [sk.local(R, P) for R, P in frames]
    for i, (name, _p, h, _s) in enumerate(sk.bones):
        t = np.array([l[i][:3, 3] for l in locs])
        q = np.array([mat2q(l[i][:3, :3]) for l in locs])
        # keep each bone's quaternion track continuous (w >= 0 is enforced by the writer)
        U._node(o, h, t, q, np.ones((len(frames), 3)))
    return o.encode()


def psa_path(anim_dir, name):
    for sub in sorted(os.listdir(anim_dir)):
        p = os.path.join(anim_dir, sub, name + '.psa')
        if os.path.exists(p):
            return p
    raise SystemExit('no psa %s' % name)


def stretch(frames, n):
    """frames (60 fps) re-timed to n frames (slerp between the nearest two)"""
    if n == len(frames) or len(frames) < 2:
        return frames
    out = []
    for i in range(n):
        x = i * (len(frames) - 1) / max(n - 1, 1)
        a = int(math.floor(x))
        b = min(a + 1, len(frames) - 1)
        t = x - a
        if t < 1e-6:
            out.append(frames[a])
            continue
        R = [qmat(slerp(mat2q(ra), mat2q(rb), t)) for ra, rb in zip(frames[a][0], frames[b][0])]
        P = [pa + (pb - pa) * t for pa, pb in zip(frames[a][1], frames[b][1])]
        out.append((R, P))
    return out


def aim_frames(sk, frames, aim):
    """an aimed variant (Cementoss v2: his arms follow the stick): each bone in aim["weights"] {bone: share} turned, with
    everything under it, about the model's side axis (-X: the model faces +Z, so a turn up takes +Z toward +Y) through
    its own place, by share x aim["angle"] degrees (90 up, -90 down), the bones in the order listed (the waist, the
    chest, then the arms: the arms end up turned by the sum of their chain's shares)"""
    ang = aim.get('angle', 0.0)
    if not ang:
        return frames
    names = [b[0] for b in sk.bones]
    kids = {i: [] for i in range(len(names))}
    for i, (_n, p, _h, _s) in enumerate(sk.bones):
        if p >= 0:
            kids[p].append(i)

    def subtree(i):
        out, todo = [], [i]
        while todo:
            k = todo.pop()
            out.append(k)
            todo += kids[k]
        return out
    sub = {b: subtree(names.index(b)) for b in aim['weights']}
    out = []
    for R, P in frames:
        R, P = list(R), list(P)
        for b, share in aim['weights'].items():
            a = math.radians(ang * share)
            c, sn = math.cos(a), math.sin(a)
            Q = np.array([[1, 0, 0], [0, c, sn], [0, -sn, c]])      # about -X: +Z -> (0, sin, cos)
            piv = np.array(P[sub[b][0]])
            for k in sub[b]:
                R[k] = Q @ R[k]
                P[k] = piv + Q @ (np.array(P[k]) - piv)
        out.append((R, P))
    return out


def source_frames(sk, anim_dir, spec, cfg, cache):
    """a motion spec's frames on our skeleton at 60 fps: spec = {"pieces": [[psa, first, end (exclusive)], ...]
    (psa frames, 30 fps), "frames": N (re-timed to N), "hold": K (the last frame held K more frames), "move": D (the
    body carried D along +Z over the motion: move_frames), "aim":
    {"weights": {bone: share}} with "angle" (aim_frames), "strip": [angles] (the motion once per angle, back to back: a
    pose strip a status picks from by frame)}"""
    if spec.get('strip') is not None:
        out = []
        per = []
        for ang in spec['strip']:
            one = dict(spec)
            one.pop('strip')
            one.pop('interleave', None)
            one['aim'] = dict(spec['aim'], angle=ang)
            per.append(source_frames(sk, anim_dir, one, cfg, cache))
        if spec.get('interleave'):
            # Cementoss v2.2: frame t x N + v is time t of variant v, so a fractional variant (the game's own
            # in-between of two frames) blends two neighbouring aims at the same time: the aim follows the stick
            # continuously (his MSC sets frame t x N + aim index, fractional)
            assert len({len(f) for f in per}) == 1
            return [per[v][t] for t in range(len(per[0])) for v in range(len(per))]
        for f in per:
            out += f
        return out
    out = []
    aim = spec.get('aim')
    for name, a, b in spec['pieces']:
        if spec.get('mhur') and ':' not in name:
            # MHUR's own timing (tools/cementoss_mhur_timing.py): the piece's 60 fps frames re-sampled at its real
            # play time (the montage's time stretch notifies), so it plays in Smash at the speed MHUR plays it
            one = dict(spec, pieces=[[name, a, b]])
            one.pop('mhur')
            for k in ('frames', 'hold', 'turn', 'move', 'loop_blend', 'end_into'):
                one.pop(k, None)
            fr = source_frames(sk, anim_dir, one, cfg, cache)
            out += mhur_warp(fr, name, a, b)
            continue
        key = (name, a, b, spec.get('lift', 0.0), spec.get('flat', False), spec.get('pelvis'), spec.get('yaw'))
        src, sep, nm = name.partition(':')         # "Ch000:dm110_DmgFrontWeak": another skeleton's (cfg anim_dirs)
        if key not in cache:
            if sep:
                path = psa_path(cfg['anim_dirs'][src], nm)
                scale = cfg['pos_scale'][src]
            else:
                path, scale = psa_path(anim_dir, name), None
            cache[key] = resample(psa_frames(sk, path, cfg, a, b, spec.get('lift', 0.0), spec.get('flat', False),
                                             spec.get('pelvis'), spec.get('yaw'), pos_scale=scale))
        fr = cache[key]
        if aim:
            fr = aim_frames(sk, fr, aim)
        out += fr
    if spec.get('frames'):
        out = stretch(out, spec['frames'])
    if spec.get('loop_blend'):
        out = loop_blend(out, spec['loop_blend'])
    if spec.get('end_into'):
        # Cementoss v2.5 (the user: the jump snapped into the fall): the last n frames eased into the pose another
        # clip starts with ([clip, a, b, n]: its first frame, the same pelvis / lift as this one), so the status the
        # motion hands over to starts where this one ends
        name, a, b, n = spec['end_into']
        tgt = source_frames(sk, anim_dir, {'pieces': [[name, a, b]], 'pelvis': spec.get('pelvis'),
                                           'lift': spec.get('lift', 0.0)}, cfg, cache)[0]
        out = end_blend(out, tgt, n)
    if spec.get('hold'):
        out = out + [out[-1]] * spec['hold']
    if spec.get('turn'):
        out = turn_frames(out, *spec['turn'])
    if spec.get('move'):
        out = move_frames(out, spec['move'])
    return out


def sample_at(frames, x):
    """the pose at fractional frame x (slerp / lerp between the nearest two)"""
    x = min(max(x, 0.0), len(frames) - 1.0)
    a = int(math.floor(x))
    b = min(a + 1, len(frames) - 1)
    t = x - a
    if t < 1e-6 or a == b:
        return frames[a]
    R = [qmat(slerp(mat2q(ra), mat2q(rb), t)) for ra, rb in zip(frames[a][0], frames[b][0])]
    P = [pa + (pb - pa) * t for pa, pb in zip(frames[a][1], frames[b][1])]
    return (R, P)


def mhur_warp(frames, clip, a, b):
    """a piece's frames (60 fps of clip time from psa frame a, 30 fps, to b - 1) re-timed to MHUR's real play: one
    output frame every 1/60 s of real time (tools/cementoss_mhur_timing.py real / clip_time)"""
    import cementoss_mhur_timing as T
    t0, t1 = a / 30.0, (b - 1) / 30.0
    r0, r1 = T.real(clip, t0), T.real(clip, t1)
    n = int(round(60.0 * (r1 - r0))) + 1
    return [sample_at(frames, (T.clip_time(clip, r0 + k / 60.0) - t0) * 60.0) for k in range(n)]


def end_blend(frames, target, n):
    """the last n frames eased toward `target` (a pose), the last one reaching it"""
    n = min(n, len(frames) - 1)
    out = list(frames)
    for k in range(n):
        i = len(frames) - n + k
        t = (k + 1) / float(n)
        t = t * t * (3 - 2 * t)
        R = [qmat(slerp(mat2q(ra), mat2q(rb), t)) for ra, rb in zip(frames[i][0], target[0])]
        P = [pa + (pb - pa) * t for pa, pb in zip(frames[i][1], target[1])]
        out[i] = (R, P)
    return out


def loop_blend(frames, n):
    """a seamless loop: the last n frames eased toward the first frame's pose (the loop's end meets its start)"""
    n = min(n, len(frames) - 1)
    out = list(frames)
    first = frames[0]
    for k in range(n):
        i = len(frames) - n + k
        t = (k + 1) / (n + 1.0)
        t = t * t * (3 - 2 * t)
        R = [qmat(slerp(mat2q(ra), mat2q(rb), t)) for ra, rb in zip(frames[i][0], first[0])]
        P = [pa + (pb - pa) * t for pa, pb in zip(frames[i][1], first[1])]
        out[i] = (R, P)
    return out


def base_root(sk, data, n):
    """the base motion's TransN translation per frame, for a motion of n frames: its own curve when the lengths match,
    else its travel per frame carried linearly (the rate the game moves the base at, so the clip plays at its own
    speed at the base's reference speeds)"""
    o = omo.Omo(data)
    h = next(b[2] for b in sk.base_bones if b[0] == 'TransN')
    pos = [np.array((o.sample(h, f) or ((0.0, 0.0, 0.0),))[0], np.float64) for f in range(o.frames)]
    pos = [p - pos[0] for p in pos]
    if o.frames == n:
        return pos
    per = pos[-1] / max(o.frames - 1, 1)
    return [per * i for i in range(n)]


def move_frames(frames, dist):
    """the whole body moved along the model's +Z (the fighter's facing), linearly from 0 on the first frame to dist on
    the last: the TransN travel of a motion the game moves the fighter by (kinetic type MOTION_LOOP: the crawl; the
    game's own crawls, e.g. Greninja's SquatF 0 -> 8 over 21 frames, SquatB 0 -> -8, the last frame the first's pose)"""
    n = len(frames)
    out = []
    for i, (R, P) in enumerate(frames):
        d = np.array([0.0, 0.0, dist * i / max(n - 1, 1)])
        out.append((R, [np.asarray(p) + d for p in P]))
    return out


def turn_frames(frames, deg, f0, f1):
    """the whole body turned about the model's vertical through the origin: 0 before fraction f0 of the motion, deg
    after f1, eased in between (a forward roll that ends facing back: Smash's EscapeF)"""
    n = len(frames)
    out = []
    for i, (R, P) in enumerate(frames):
        u = i / max(n - 1, 1)
        t = 0.0 if u <= f0 else 1.0 if u >= f1 else (u - f0) / (f1 - f0)
        t = t * t * (3 - 2 * t)
        Y = yaw(deg * t)
        out.append(([Y @ r for r in R], [Y @ np.asarray(p) for p in P]))
    return out


def build_motions(psk_path, base_fighter, out, cfg, plan, anim_dir, log=print, only=None):
    """every motion of the base's motion folders on our skeleton: the plan's from the source's psa (source_frames),
    the rest the base's retargeted; the hand-pose layers emptied. plan: {folder: {motion key: spec}}; a spec's
    "frames": "base" re-times it to the base motion's length (a status the game ends by the motion's end, or a
    script of the base's that the timing must keep)"""
    base = base_fighter + '/model/body/c00'
    psk = Psk(psk_path)
    sk = Skeleton(psk, base + '/model.vbn', open(base + '/model.jtb', 'rb').read(), cfg)
    cache = {}
    report = {}
    for folder in ('body', 'bodyentry', 'bodyresult', 'bodyroutemap'):
        mdir = base_fighter + '/motion/' + folder
        if not os.path.exists(mdir + '/main.pac'):
            continue
        main = omo.pac_read(mdir + '/main.pac')
        prefix = main[0][0][:main[0][0].index('Main') + 4]
        head = omo.Omo(main[0][1]).head
        fplan = plan.get(folder, {})
        entries = []
        # motions the base has no file for (a plan entry with "new": the file name, e.g. Cementoss's aim strips)
        known = {n[len(prefix):-4] for n, _d in main}
        extra = [(spec['new'] + '.omo', None) for k, spec in sorted(fplan.items())
                 if isinstance(spec, dict) and spec.get('new') and k not in known]
        for name, data in main + extra:
            if data is None:
                key = [k for k, sp in fplan.items() if isinstance(sp, dict) and sp.get('new') == name[:-4]][0]
                if only and key not in only:
                    continue
                spec = dict(fplan[key])
                frames = source_frames(sk, anim_dir, spec, cfg, cache)
                report[folder + '/' + key] = ('source', len(frames), 0, spec['pieces'])
                entries.append((name, omo_bytes(head, sk, frames)))
                continue
            key = name[len(prefix):-4]
            if only and key not in only:
                continue
            spec = fplan.get(key)
            nbase = omo.Omo(data).frames
            if spec:
                spec = dict(spec)
                if spec.get('frames') == 'base':
                    spec['frames'] = nbase
                base_move = spec.get('move') == 'base'
                if base_move:
                    spec.pop('move')
                frames = source_frames(sk, anim_dir, spec, cfg, cache)
                if base_move:
                    # the base's root travel (Smash moves walks, runs and rolls by it: kinetic type MOTION)
                    rt = base_root(sk, data, len(frames))
                    frames = [(R, [np.asarray(p) + d for p in P]) for (R, P), d in zip(frames, rt)]
                report[folder + '/' + key] = ('source', len(frames), nbase, spec['pieces'])
            else:
                frames = retarget_frames(sk, data, cfg, cfg.get('grip', {}).get(key))
                report[folder + '/' + key] = ('base', len(frames), nbase, None)
            entries.append((name, omo_bytes(head, sk, frames)))
        os.makedirs(out + '/motion/' + folder, exist_ok=True)
        if only:
            path = out + '/motion/%s/main.pac' % folder
            if os.path.exists(path):
                have = dict(omo.pac_read(path))
                have.update(dict(entries))
                entries = [(n, have[n]) for n, _d in main + extra if n in have]
        omo.pac_write(out + '/motion/%s/main.pac' % folder, entries)
        log('%s/main.pac: %d motions (%d from the source)' % (folder, len(entries),
                                                             sum(1 for k, v in report.items() if k.startswith(folder + '/')
                                                                 and v[0] == 'source')))
        for layer in ('lhand', 'rhand'):
            p = mdir + '/%s.pac' % layer
            if not os.path.exists(p):
                continue
            # one constant node on a bone we don't have (the base's hand poses turn its own finger bones)
            dummy = [b for b in sk.base_bones if b[0] not in sk.by_name][0][2]
            ents = []
            for name, data in omo.pac_read(p):
                o = omo.Omo(data)
                o.nodes = [[omo.ROT | (7 << 12), dummy, struct.pack('>3f', 0, 0, 0), [b''] * o.frames]]
                ents.append((name, o.encode()))
            omo.pac_write(out + '/motion/%s/%s.pac' % (folder, layer), ents)
        for f in os.listdir(mdir):
            if f not in ('main.pac', 'lhand.pac', 'rhand.pac'):
                import shutil
                shutil.copy(os.path.join(mdir, f), os.path.join(out, 'motion', folder, f))
    return sk, report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('model')
    m.add_argument('psk')
    m.add_argument('base')
    m.add_argument('out')
    m.add_argument('--config', required=True)
    m.add_argument('--tex-id', type=lambda v: int(v, 0), required=True)
    a = ap.parse_args()
    cfg = load_config(a.config)
    if a.cmd == 'model':
        build_model(a.psk, a.base, a.out, cfg, a.tex_id)


if __name__ == '__main__':
    main()
