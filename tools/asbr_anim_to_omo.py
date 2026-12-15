#!/usr/bin/env python3
"""ASBR (JoJo's All-Star Battle R) animation clips -> Smash 4 OMO motions, on a target skeleton (Yuya's body or
Highway Star as Luma: docs/yuya-build-plan.md "## 6. Model"; fighters/yuya/README.md "## Phase 3: motions").

  python3 -I tools/asbr_anim_to_omo.py SRC_DIR CODE ANM OUT.omo [--skeleton SKEL.json --vbn model.vbn]
                                       [--entry PL_ANM_X] [--rate 1] [--loop] [--root keep|strip]

SRC_DIR: the unpacked ASBR files (CODEbod1.xfbin, CODEmot*.xfbin, CODEprm*.bin.xfbin). CODE: 4fgm01 (Yuya) / 4hws01
(Highway Star). ANM: the anm chunk (4fgm01_atk_5m). --entry: the PRM entry whose ME_ANM_SPEED_SET speeds are baked
(default: the anm's first entry; --rate 1: none). --skeleton: the target (below; default: the build plan's).

**The target skeleton** is an input, so the final model.vbn of phase 2 plugs in without code changes:
- phase 2's sidecar (xfbin_skeleton.py: body_skeleton.json / tico_skeleton.json; `bones`: name, parent, hash, source,
  frame_change, bind_pos; `scale`) with its model.vbn (--vbn, else one next to the json): each bone's frame change C
  is the sidecar's, the bind the vbn's (checked against each other: --info prints how far they agree);
- a `model.vbn` alone: the bones are matched to ASBR's by name (the renames of fighters/yuya/model.json for the
  standard bones, else xfbin_skeleton.short_name), the frame changes and the scale fitted from its bind pose;
- nothing: the build plan's table on ASBR's own skeleton (every bone kept, standard hashes from the base's model.vbn
  when given with --base-vbn, else zlib.crc32 of the name).

**The conversion** (frame by frame): ASBR's locals (xfbin_to_fbx.sample_entry: the anm's keys, quaternions slerped)
-> ASBR world matrices (the whole clump, dropped bones included) -> each target bone's world
`[A R_src C | scale A t_src]` (A: ASBR's Z up -> Smash's Y up, facing +Z, the character's left +X; C: the bone's frame
change; scale: cm -> Smash units, 0.1 on the plan) -> locals against the target parents. Bones without a source keep
their bind local under their parent. Scales: the source bone's local scale (no zero: clamped to MIN_SCALE). Every
target bone is keyed in every motion (an article plays only its main.pac: an unkeyed bone draws at the origin).

**Timing.** An anm frame is 1/30 s and Smash 4 plays an OMO at one frame a 60 fps game frame
(docs/xfbin-conversion.md "Why 30 fps"), so the clip is sampled every half anm frame, with the PRM entry's speed
changes baked in (moveset_mapper.slot_timing: the Mapper's and Hitbox Viewer's arithmetic, so the frames match the
Mapper's real frames). A loop samples 0 .. its length (2 x frames + 1 game frames: Smash's loops end on their first
pose, as Rosalina's Wait1).

Library: SourceRig(src_dir, code), Target.load(path, rig, ...), timeline(...), convert(...) -> Clip, omo_bytes(...).
"""
import argparse
import json
import math
import os
import re
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import asbr_prm  # noqa: E402
import moveset_mapper as mm  # noqa: E402
import omo  # noqa: E402
import xfbin as X  # noqa: E402
import xfbin_skeleton as XS  # noqa: E402
import xfbin_to_fbx as XF  # noqa: E402

A3 = XF.A[:3, :3]                       # ASBR Z up, facing -Y -> Smash Y up, facing +Z (the left stays +X)
SCALE = 0.1                             # cm -> Smash units (phase 2's model scale, docs/yuya-build-plan.md)
ANM_FPS = 30.0                          # an anm frame is 1/30 s (docs/xfbin-conversion.md "Why 30 fps")
MIN_SCALE = 0.01                        # no zero scale in a track (port_check A1: a zero scale breaks the bone)
# a Rosalina OMO header (versions / flags) for motions written from scratch: the base motions' own
OMO_HEAD = bytes.fromhex('00010003091d11120000')

MODEL_JSON = os.path.join(HERE, '..', 'fighters', 'yuya', 'model.json')


def standard(key):
    """the standard bones' renames [(ASBR bone without "CODEt0 ", the clump's own root as 'CODE'), Smash bone] from
    phase 2's bone map (fighters/yuya/model.json "models" KEY "bones" "rename"; the build plan's "## 6. Model"):
    key 'body' (Yuya) or 'tico' (Highway Star as Luma)"""
    b = XS.load_map(MODEL_JSON, 'models.%s.bones' % key)
    return [('CODE' if k == b['prefix'] else k, v) for k, v in b['rename'].items()]


STANDARD = standard('body')
STANDARD_TICO = standard('tico')


# ---------------------------------------------------------------- maths
def qmat(q):
    """[.., 4] (x, y, z, w) -> [.., 3, 3]"""
    q = np.asarray(q, np.float64)
    q = q / np.linalg.norm(q, axis=-1, keepdims=True)
    x, y, z, w = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def mat2q(r):
    """[n, 3, 3] rotation matrices -> [n, 4] (x, y, z, w), continuous along n (each the sign nearest the previous)"""
    r = np.asarray(r, np.float64)
    out = np.array([omo.mat2q(m.tolist()) for m in r])
    for i in range(1, len(out)):
        if np.dot(out[i], out[i - 1]) < 0:
            out[i] = -out[i]
    return out


def ortho(m):
    """the nearest rotation of a 3x3 (scale and shear removed)"""
    u, _s, vt = np.linalg.svd(m)
    r = u @ vt
    if np.linalg.det(r) < 0:
        u[:, -1] *= -1
        r = u @ vt
    return r


def euler_vbn(r):
    """3x3 -> the vbn's Euler XYZ radians (M = Rz Ry Rx, fbx_anim._matrix)"""
    return np.radians(XF.euler_xyz(np.asarray(r)[None])[0])


# ---------------------------------------------------------------- the source
class SourceRig:
    """an ASBR character: its skeleton (CODEbod1's first clump) and its anms (CODEmot*, CODEghh*, CODEmot*_CODE)"""

    def __init__(self, src_dir, code, anm_files=None):
        self.src, self.code = src_dir, code
        bod = X.load(os.path.join(src_dir, '%sbod1.xfbin' % code))
        self.sk = XF.Skeleton(bod.clumps()[0])
        self.prefix = self.sk.names[0].split(' ')[0] + ' '          # "4fgm01t0 "
        files = anm_files or sorted(f for f in os.listdir(src_dir)
                                    if re.match(r'^%s(mot\d|ghh\d)[^.]*\.xfbin$' % code, f))
        self._chunks, self._cache = {}, {}
        for f in files:
            for c in X.load(os.path.join(src_dir, f)).anms():
                self._chunks.setdefault(c.name, c)
        prm = sorted(os.path.join(src_dir, f) for f in os.listdir(src_dir)
                     if re.match(r'^%sprm(_gha)?\.bin\.xfbin$' % code, f))
        self.entries = asbr_prm.by_anm(prm) if prm else {}

    def names(self):
        return sorted(self._chunks)

    def anm(self, name):
        if name not in self._cache:
            if name not in self._chunks:
                raise KeyError('%s: no anm %s' % (self.code, name))
            self._cache[name] = self._chunks[name].parsed()
        return self._cache[name]

    def length(self, name):
        """(frames: the header length in anm frames, loop flag)"""
        a = self.anm(name)
        return a['frame_count'] / X.TICKS, bool(a['loop'])

    def rates(self, name, entry=None):
        """the PRM's ME_ANM_SPEED_SET rows [{from, rate}] of the entry (None: the anm's first; '': none)"""
        if entry == '':
            return []
        es = self.entries.get(name) or []
        if entry:
            es = [e for e in es if e['event'] == entry] or es
        return [dict(r) for r in es[0]['rates']] if es else []

    def worlds(self, name, at):
        """[len(at), bones, 4, 4] source-space world matrices of the main skeleton at anm times `at` (fractional)"""
        a = self.anm(name)
        sk = self.sk
        at = np.asarray(at, np.float64)
        locs = [np.repeat(r[None], len(at), 0) for r in sk.rest]
        for ci, cl in enumerate(a['clumps']):
            if cl['name'] != sk.name:
                continue
            for i, m in XF.clump_locals(a, ci, sk, at).items():
                locs[i] = m
            break
        w = [None] * len(locs)
        for i in range(len(locs)):          # parents come first in an xfbin clump
            p = sk.parents[i]
            w[i] = locs[i] if p < 0 else np.einsum('nij,njk->nik', w[p], locs[i])
        return np.stack(w, 1), np.stack(locs, 1)


# ---------------------------------------------------------------- the target
class Target:
    """bones: [{name, parent, hash, source (source bone index or None), C (3x3 frame change), bind (4x4 local)}],
    scale. World of a source bone at a frame: [A R_src C | scale A t_src]; of the others: parent world x bind."""

    def __init__(self, bones, scale, origin=''):
        self.bones, self.scale, self.origin = bones, scale, origin
        self.index = {b['name']: i for i, b in enumerate(bones)}
        assert len({b['hash'] for b in bones}) == len(bones), 'bone hash collision'

    # -- builders
    @staticmethod
    def source_name_map(rig, standard):
        """{target name: source bone index} by the renames, then phase 2's own names for the rest
        (xfbin_skeleton.short_name: "CODEt0 l cheek 03" -> "l_cheek_03")"""
        out = {}
        pre = rig.prefix
        std = {(pre.strip() if s == 'CODE' else pre + s): t for s, t in standard}
        for i, n in enumerate(rig.sk.names):
            if n in std:
                out[std[n]] = i
        for i, n in enumerate(rig.sk.names):
            if i in out.values():
                continue
            out.setdefault(XS.short_name(n, pre.strip()), i)
        return out

    @classmethod
    def default(cls, rig, standard=STANDARD, base_vbn=None):
        """the plan's table on ASBR's own skeleton: every bone, the standard ones renamed; frame change identity
        except the root's (its bind made the identity, as phase 2's); ThrowN added under RotN at the feet"""
        hashes = {}
        if base_vbn:
            hashes = {n: h for n, _p, h in omo.vbn_read(base_vbn)}
        names = {v: k for k, v in cls.source_name_map(rig, standard).items()}
        sk = rig.sk
        bones = []
        for i, n in enumerate(sk.names):
            t = names.get(i, n)
            p = sk.parents[i]
            c = np.eye(3)
            if p < 0:
                c = (A3 @ XF.decompose(sk.world[i][None])[1][0]).T
            bones.append(dict(name=t, parent=p, hash=hashes.get(t, zlib.crc32(t.encode()) & 0xFFFFFFFF), source=i, C=c))
        tgt = cls(bones, SCALE, 'default (the build plan on %s)' % sk.name)
        if 'ThrowN' not in tgt.index and 'RotN' in tgt.index:
            bones.append(dict(name='ThrowN', parent=tgt.index['RotN'], hash=hashes.get('ThrowN', zlib.crc32(b'ThrowN')),
                              source=None, C=np.eye(3)))
            tgt = cls(bones, SCALE, tgt.origin)
        tgt._binds_from_source(rig)
        return tgt

    @classmethod
    def from_json(cls, path, rig, vbn=None):
        """phase 2's skeleton.json (fighters/yuya/README.md "Phase 2"): bones with source names and frame changes"""
        d = json.load(open(path))
        idx = {n: i for i, n in enumerate(rig.sk.names)}
        bones = []
        for b in d['bones']:
            src = idx.get(b.get('source')) if b.get('kind', 'source') == 'source' and b.get('source') else None
            fc = b.get('frame_change')
            c = qmat(np.array(fc))[...] if fc else np.eye(3)
            bones.append(dict(name=b['name'], parent=b['parent'], hash=int(str(b['hash']), 0), source=src, C=c,
                              bind_pos=np.array(b.get('bind_pos') or (0, 0, 0), np.float64)))
        tgt = cls(bones, float(d.get('scale', SCALE)), 'skeleton.json ' + path)
        tgt.joints = d.get('joints') or {}
        tgt.dropped = d.get('dropped') or {}
        if vbn:         # the sidecar's C kept (phase 2's), the vbn's bind; how far the two agree is checked
            tgt._binds_from_vbn(vbn, rig, refit=False)
        else:
            tgt._binds_from_source(rig, json_pos=True)
        return tgt

    @classmethod
    def from_vbn(cls, vbn, rig, standard=STANDARD, mapping=None):
        """a model.vbn: bones matched by name (mapping {name: source name} first, then the plan's), frame changes and
        the scale fitted from its bind"""
        names = cls.source_name_map(rig, standard)
        idx = {n: i for i, n in enumerate(rig.sk.names)}
        for k, v in (mapping or {}).items():
            names[k] = idx[v]
        bones = []
        for n, p, h, _m in XS.read_vbn(open(vbn, 'rb').read()):
            bones.append(dict(name=n, parent=p, hash=h, source=names.get(n), C=np.eye(3)))
        tgt = cls(bones, SCALE, 'model.vbn ' + vbn)
        tgt._binds_from_vbn(vbn, rig, refit=True)
        return tgt

    @classmethod
    def load(cls, path, rig, standard=STANDARD, base_vbn=None, vbn=None):
        """--skeleton: phase 2's sidecar (body_skeleton.json / tico_skeleton.json) with its model.vbn (--vbn, else a
        model.vbn next to the json: the bind; else the json's bind positions), a model.vbn alone, or None (the default)"""
        if not path:
            return cls.default(rig, standard, base_vbn)
        if path.endswith('.json'):
            v = vbn or os.path.join(os.path.dirname(path), 'model.vbn')
            return cls.from_json(path, rig, v if os.path.exists(v) else None)
        return cls.from_vbn(path, rig, standard)

    # -- binds
    def _src_world(self, rig, i):
        """the target world [R | P] a source bone has at ASBR's rest"""
        w = rig.sk.world[self.bones[i]['source']]
        r = ortho(w[:3, :3])
        return A3 @ r @ self.bones[i]['C'], self.scale * (A3 @ w[:3, 3])

    def _binds_from_source(self, rig, json_pos=False):
        """bind locals from ASBR's rest (and the json's bind positions for the bones without a source)"""
        R, P = [None] * len(self.bones), [None] * len(self.bones)
        for i, b in enumerate(self.bones):
            p = b['parent']
            if b['source'] is not None:
                R[i], P[i] = self._src_world(rig, i)
            else:
                R[i] = R[p] if p >= 0 else np.eye(3)
                if json_pos and 'bind_pos' in b:
                    P[i] = b['bind_pos']
                else:
                    P[i] = P[p] if p >= 0 else np.zeros(3)
                    if b['name'] == 'ThrowN':
                        P[i] = np.array([0.0, 0.1, P[p][2] if p >= 0 else 0.0])
        self._set_binds(R, P)

    def _binds_from_vbn(self, vbn, rig, refit):
        """bind locals from the vbn (xfbin_skeleton.read_vbn). refit: each source bone's frame change C = (A R_src)^-1
        R_vbn and the scale fitted; else the given C and scale kept and checked: c_error (the largest angle, radians,
        between A R_src C and the vbn's bind frame) and fit_error (position, Smash units)"""
        vb = XS.read_vbn(open(vbn, 'rb').read())
        W = XS.worlds(vb)
        byname = {n: i for i, (n, _p, _h, _m) in enumerate(vb)}
        R, P = [None] * len(self.bones), [None] * len(self.bones)
        src_p, vbn_p, c_err = [], [], 0.0
        for i, b in enumerate(self.bones):
            j = byname.get(b['name'])
            if j is None:
                raise SystemExit('%s: bone %s not in %s' % (self.origin, b['name'], vbn))
            if vb[j][2] != b['hash']:
                raise SystemExit('%s: bone %s hash 0x%08X, the vbn 0x%08X' % (self.origin, b['name'], b['hash'], vb[j][2]))
            R[i], P[i] = ortho(W[j][:3, :3]), W[j][:3, 3].copy()
            if b['source'] is not None:
                ws = rig.sk.world[b['source']]
                if refit:
                    b['C'] = (A3 @ ortho(ws[:3, :3])).T @ R[i]
                else:
                    d = (A3 @ ortho(ws[:3, :3]) @ b['C']).T @ R[i]
                    c_err = max(c_err, math.acos(max(-1.0, min(1.0, (np.trace(d) - 1) / 2))))
                src_p.append(A3 @ ws[:3, 3])
                vbn_p.append(P[i])
        if src_p:
            s, v = np.array(src_p), np.array(vbn_p)
            if refit:
                self.scale = float((s * v).sum() / max((s * s).sum(), 1e-12))
            self.fit_error = float(np.abs(s * self.scale - v).max())
        self.c_error = c_err
        self.vbn = vbn
        self._set_binds(R, P)

    def _set_binds(self, R, P):
        for i, b in enumerate(self.bones):
            p = b['parent']
            m = np.eye(4)
            if p < 0:
                m[:3, :3], m[:3, 3] = R[i], P[i]
            else:
                m[:3, :3] = R[p].T @ R[i]
                m[:3, 3] = R[p].T @ (P[i] - P[p])
            b['bind'] = m
        self.bind_R, self.bind_P = R, P

    # -- vbn (for previews and tests only: phase 2 writes the real one)
    def vbn_bytes(self):
        n = len(self.bones)
        out = struct.pack('>4sHHI4I', b'VBN ', 1, 2, n, n, 0, 0, 0)
        for b in self.bones:
            out += b['name'].encode()[:63].ljust(64, b'\0') + struct.pack(
                '>IiI', 0, 0x0FFFFFFF if b['parent'] < 0 else b['parent'], b['hash'])
        for b in self.bones:
            out += struct.pack('>9f', *b['bind'][:3, 3], *euler_vbn(b['bind'][:3, :3]), 1.0, 1.0, 1.0)
        return out

    # -- the conversion
    def worlds(self, src_world, src_local, overrides=None):
        """target world rotations [n, B, 3, 3], positions [n, B, 3] and local scales [n, B, 3] from the source's world /
        local matrices [n, S, 4, 4]; overrides {target bone index: (R [n, 3, 3] or None, P [n, 3])} (bakes)"""
        n = src_world.shape[0]
        B = len(self.bones)
        R = np.zeros((n, B, 3, 3))
        P = np.zeros((n, B, 3))
        S = np.ones((n, B, 3))
        src_rot = {}
        for i, b in enumerate(self.bones):
            s = b['source']
            if s is not None:
                if s not in src_rot:
                    src_rot[s] = np.array([ortho(m) for m in src_world[:, s, :3, :3]])
                R[:, i] = np.einsum('ij,njk,kl->nil', A3, src_rot[s], b['C'])
                P[:, i] = self.scale * np.einsum('ij,nj->ni', A3, src_world[:, s, :3, 3])
                ls = np.linalg.norm(src_local[:, s, :3, :3], axis=1)        # the source local scale per axis
                # along the target bone's axes (C's columns): |diag(ls) C e_k|, exact for a uniform scale
                S[:, i] = np.sqrt(np.einsum('nj,jk->nk', ls * ls, b['C'] * b['C']))
            else:
                p = b['parent']
                pr = R[:, p] if p >= 0 else np.repeat(np.eye(3)[None], n, 0)
                pp = P[:, p] if p >= 0 else np.zeros((n, 3))
                R[:, i] = np.einsum('nij,jk->nik', pr, b['bind'][:3, :3])
                P[:, i] = pp + np.einsum('nij,j->ni', pr, b['bind'][:3, 3])
            if overrides and i in overrides:
                r, pos = overrides[i]
                if r is not None:
                    R[:, i] = r
                P[:, i] = pos
        S = np.where(np.abs(S) < MIN_SCALE, MIN_SCALE, S)
        return R, P, S

    def locals(self, R, P, S):
        """world rotations / positions and local scales -> local positions [n, B, 3], quaternions [n, B, 4], scales.
        Scale is inherited down the chain (as a matrix palette): a child's local position is divided by its parent's
        accumulated scale"""
        n, B = R.shape[0], R.shape[1]
        lp = np.zeros((n, B, 3))
        lq = np.zeros((n, B, 4))
        acc = np.ones((n, B, 3))
        for i, b in enumerate(self.bones):
            p = b['parent']
            if p < 0:
                lr, lp[:, i] = R[:, i], P[:, i]
                acc[:, i] = S[:, i]
            else:
                rt = np.transpose(R[:, p], (0, 2, 1))
                lr = np.einsum('nij,njk->nik', rt, R[:, i])
                lp[:, i] = np.einsum('nij,nj->ni', rt, P[:, i] - P[:, p]) / acc[:, p]
                acc[:, i] = acc[:, p] * S[:, i]
            lq[:, i] = mat2q(lr)
        return lp, lq, S


# ---------------------------------------------------------------- timing
def timeline(n, rates=(), loop=False, length='source', hold=0, held=None):
    """the anm time (joined frames) each game frame shows: n joined frames (0 .. n - 1) at 30 fps with the rate
    rows baked (moveset_mapper.slot_timing: the Mapper's real frames); loop: every half frame 0 .. n - 1 (the last the
    first's pose again), no rates; hold: the last frame repeated `hold` more frames; held: one frame for `hold` frames"""
    if held is not None:
        return [float(held)] * max(1, hold)
    if loop:
        return [k / 2.0 for k in range(2 * (n - 1) + 1)]
    t = mm.slot_timing([{'first': 0, 'last': n - 1}], list(rates), length, None, hold, lambda p: ANM_FPS)
    return list(t['anim']) + [float(n - 1)] * hold


def joined(rig, pieces):
    """[(anm, first, last)] -> (n joined frames, [(piece start, anm, first)])"""
    out, k = [], 0
    for anm, first, last in pieces:
        out.append((k, anm, first))
        k += last - first + 1
    return k, out


def sample_pieces(rig, pieces, times):
    """the source worlds / locals at joined times (each time in its piece, not blended across a join)"""
    n, parts = joined(rig, pieces)
    groups = {}
    for gi, t in enumerate(times):
        pi = max(i for i, (k, _a, _f) in enumerate(parts) if k <= t + 1e-9 or i == 0)
        k, anm, first = parts[pi]
        groups.setdefault(pi, []).append((gi, first + t - k))
    W = L = None
    for pi, lst in groups.items():
        w, loc = rig.worlds(parts[pi][1], [x for _g, x in lst])
        if W is None:
            W = np.zeros((len(times),) + w.shape[1:])
            L = np.zeros((len(times),) + loc.shape[1:])
        for (g, _x), a, b in zip(lst, w, loc):
            W[g], L[g] = a, b
    return W, L


# ---------------------------------------------------------------- root / bakes
def root_shift(rig, W, mode, base_travel=None):
    """the whole body moved so the root (trall) keeps no horizontal travel ('strip'), then the base motion's TransN
    travel per frame added in Smash space ('base': walks, runs, rolls the game moves the fighter by); 'keep': as is.
    Returns the source worlds changed and the Smash-space travel added [n, 3]"""
    n = W.shape[0]
    add = np.zeros((n, 3))
    if mode == 'keep':
        return W, add
    W = W.copy()
    tr = W[:, 0, :3, 3].copy()
    d = tr - tr[0]
    d[:, 2] = 0.0                               # ASBR Z is up: only the ground plane's travel goes
    W[:, :, :3, 3] -= d[:, None, :]
    if mode == 'base' and base_travel is not None:
        add = np.asarray(base_travel, np.float64)[:n]
    return W, add


def have_override(yuya, hs_world, side):
    """the HaveN bake (docs/yuya-build-plan.md "## 3. Items"): Yuya's `l / r wep d` (L / RHaveN) world in source space
    moved onto Highway Star's hand, keeping wep d's rest offset from Yuya's own hand: [n, 4, 4]"""
    sk = yuya.sk
    pre = yuya.prefix
    hand, wep = sk.index[pre + '%s hand' % side], sk.index[pre + '%s wep d' % side]
    off = np.linalg.inv(sk.world[hand]) @ sk.world[wep]
    hs_pre = hs_world['prefix']
    return np.einsum('nij,jk->nik', hs_world['W'][:, hs_world['index'][hs_pre + '%s hand' % side]], off)


# ---------------------------------------------------------------- OMO
ROT5_MAX_ERROR = 2e-4     # a rotation track whose x y z (type 5, w rebuilt) would be further off goes as type 10


def _rot5_error(rot, c):
    """how far type 5's 16-bit x y z, w rebuilt as sqrt(1 - |xyz|^2), leaves the quaternions (rot: w >= 0)"""
    lo, rng = np.array(struct.unpack('>3f', c[:12])), np.array(struct.unpack('>3f', c[12:]))
    u = np.round(np.where(rng > 0, (rot[:, :3] - lo) / np.where(rng > 0, rng, 1) * 65535, 0))
    xyz = lo + rng * u / 65535.0
    w = np.sqrt(np.maximum(0.0, 1.0 - (xyz * xyz).sum(1)))
    return float(np.abs(np.c_[xyz, w] - rot).max())


def _node(o, h, pos, rot, scl):
    """one bone's tracks (constant when they don't change), quaternions with w >= 0 (type 5 stores x y z); a rotation
    near 180 degrees (w near 0, where w rebuilt from 16-bit x y z drifts) as type 10 (omo.rot10_bytes)"""
    flags, consts, keys = 0, b'', [b''] * o.frames
    rot = np.where(rot[:, 3:4] < 0, -rot, rot)
    for vals, bit, interp, const in ((pos, omo.POS, 0x08 << 16, 0x20 << 16), (rot[:, :3], omo.ROT, 5 << 12, 7 << 12),
                                     (scl, omo.SCL, 0x081, 0x201)):
        vals = np.asarray(vals, np.float64)
        if np.allclose(vals, vals[0], atol=1e-6):
            flags |= bit | const
            consts += struct.pack('>3f', *vals[0])
            continue
        c, k = omo.interp_track([tuple(v) for v in vals])
        if bit == omo.ROT and _rot5_error(rot, c) > ROT5_MAX_ERROR:
            c, k, interp = b'', [omo.rot10_bytes(q) for q in rot], 10 << 12
        flags |= bit | interp
        consts += c
        keys = [keys[i] + k[i] for i in range(o.frames)]
    o.nodes.append([flags, h, consts, keys])


def omo_bytes(tgt, lp, lq, ls, head=OMO_HEAD):
    n = lp.shape[0]
    o = omo.Omo(b'OMO ' + head + struct.pack('>HHH', 0, n, 0) + struct.pack('>III', 0x20, 0x20, 0x20))
    for i, b in enumerate(tgt.bones):
        _node(o, b['hash'], lp[:, i], lq[:, i], ls[:, i])
    return o.encode()


class Clip:
    """a converted motion: its game frames' anm times, the target locals, and what went in"""

    def __init__(self, **kw):
        self.__dict__.update(kw)


def convert(rig, tgt, pieces, rates=(), loop=False, length='source', hold=0, held=None, root='keep',
            base_travel=None, overrides=None, src_override=None):
    """pieces [(anm, first, last)] -> Clip(times, frames, lp, lq, ls, R, P). src_override(W) may change the source
    worlds (the HaveN bake) before the conversion; overrides: target-space bakes (the proxies)"""
    n, _parts = joined(rig, pieces)
    times = timeline(n, rates, loop, length, hold, held)
    W, L = sample_pieces(rig, pieces, times)
    W, add = root_shift(rig, W, root, base_travel)
    if src_override:
        W = src_override(W, times)
    R, P, S = tgt.worlds(W, L, overrides(times) if overrides else None)
    if root == 'base':
        P = P + add[:, None, :]
    lp, lq, ls = tgt.locals(R, P, S)
    return Clip(times=times, frames=len(times), lp=lp, lq=lq, ls=ls, R=R, P=P, W=W)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src')
    ap.add_argument('code')
    ap.add_argument('anm')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--skeleton')
    ap.add_argument('--vbn', help='the model.vbn of a --skeleton json (default: model.vbn next to it)')
    ap.add_argument('--base-vbn')
    ap.add_argument('--entry')
    ap.add_argument('--rate', type=float)
    ap.add_argument('--loop', action='store_true')
    ap.add_argument('--root', default='keep', choices=('keep', 'strip'))
    ap.add_argument('--info', action='store_true')
    a = ap.parse_args()
    rig = SourceRig(a.src, a.code)
    std = STANDARD_TICO if a.code == '4hws01' else STANDARD
    tgt = Target.load(a.skeleton, rig, std, a.base_vbn, a.vbn)
    frames, loop = rig.length(a.anm)
    n = int(math.floor(frames + 1e-6)) + 1
    rates = [] if a.rate == 1 else rig.rates(a.anm, a.entry)
    clip = convert(rig, tgt, [(a.anm, 0, n - 1)], rates, loop or a.loop, root=a.root)
    print('%s: %d anm frames (%s), rates %s -> %d game frames; target %s, %d bones, scale %g' % (
        a.anm, n, 'loop' if loop or a.loop else 'once', rates or 'none', clip.frames, tgt.origin, len(tgt.bones),
        tgt.scale))
    if getattr(tgt, 'vbn', None):
        print('  vbn %s: frame changes within %.2g rad of its bind, positions within %.2g' % (
            tgt.vbn, tgt.c_error, tgt.fit_error))
    if a.out:
        open(a.out, 'wb').write(omo_bytes(tgt, clip.lp, clip.lq, clip.ls))
        print('wrote', a.out)


if __name__ == '__main__':
    main()
