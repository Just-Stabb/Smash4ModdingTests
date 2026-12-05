#!/usr/bin/env python3
"""Give Giga Mac (littlemacg) the motions he lacks, from Little Mac's, retargeted to his skeleton.

Giga Mac's motion table (in the executable) has every common motion slot, but his motion/body packs hold only
the motions Nintendo made for the transformation: no damage, capture, down, passive, dizzy, sleep, slip, item
or step motions, and no motion/bodyresult (victory / defeat poses) or motion/bodyentry pack at all. The game
looks those animations up by name (FitLittlemacGBody<Part><Name>.omo) and finds nothing; on the results screen,
when he wins, that crash is the victory-screen crash (fighters/littlemacg/README.md).

Retargeting follows what Nintendo did for the motions Giga Mac shares with Little Mac (`check` measures it
on all 145 of them that have the same length): both skeletons have the same bones (same names and hashes;
Giga Mac adds five HLP_ helper bones no animation drives), with other lengths. Nintendo's Giga Mac motions
  - keep Little Mac's local rotations (median 0 deg) except the shoulders' ShoulderN, which is turned by a
    constant ~10 deg (fitted here from those motions: rotation' = offset * rotation) and the legs, which are
    hand-tuned (median 5-11 deg; no constant offset fits, so they are copied);
  - scale TransN, RotN, HipN and ThrowN positions by the hip-height ratio k = 10.647 / 8.330 = 1.278;
  - put every other bone at Giga Mac's own bone offset (plus Little Mac's animated offset from his bind pose,
    times k: the same 0.000 median error).

usage:
  gigamac_motions.py check LITTLEMAC_DIR LITTLEMACG_DIR
      how well the retarget reproduces Nintendo's own Giga Mac motions (per bone), and the feet's height
  gigamac_motions.py build LITTLEMAC_DIR LITTLEMACG_DIR OUT_DIR
      OUT_DIR/motion/body/{main,lhand,rhand}.pac = Giga Mac's packs + the retargeted motions he lacks;
      OUT_DIR/motion/bodyresult/*.pac and motion/bodyentry/*.pac = Little Mac's, retargeted and renamed
  (LITTLEMAC_DIR / LITTLEMACG_DIR: a fighter folder, .../fighter/littlemac, with model/body/c00/model.vbn and
   motion/; vanilla files.)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import omo  # noqa: E402

SRC, DST = 'FitLittlemacBody', 'FitLittlemacGBody'
SCALED = ('TransN', 'RotN', 'HipN', 'ThrowN')       # positions times k
PARTS = ('main', 'lhand', 'rhand')
NEW_PACKS = ('bodyresult', 'bodyentry')            # Giga Mac has none: Little Mac's, whole


def skeleton(path):
    """{hash: (name, bind local position (3,), bind local rotation 3x3 (unit columns))}, [(name, parent, hash)]"""
    import struct
    d = open(path, 'rb').read()
    e = '<' if d[:4] == b' NBV' else '>'
    n = struct.unpack(e + 'I', d[8:12])[0]
    base = 28 + 76 * n
    out, order = {}, []
    for i in range(n):
        o = 28 + 76 * i
        name = d[o:o + 64].split(b'\0')[0].decode()
        _t, par, h = struct.unpack(e + 'IiI', d[o + 64:o + 76])
        v = struct.unpack(e + '9f', d[base + 36 * i:base + 36 * i + 36])
        cx, sx, cy, sy, cz, sz = (math.cos(v[3]), math.sin(v[3]), math.cos(v[4]), math.sin(v[4]),
                                  math.cos(v[5]), math.sin(v[5]))
        r = (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
             @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))
        out[h] = (name, np.array(v[:3]), r)
        order.append((name, par if 0 <= par < n else None, h))
    return out, order


def qmat(q):
    return np.array(omo.qmat(q))


def mat2q(m):
    return omo.mat2q([list(r) for r in m])


def angle(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(a.T @ b) - 1) / 2))))


def mean_rotation(ms):
    u, _s, vt = np.linalg.svd(sum(ms) / len(ms))
    r = u @ vt
    if np.linalg.det(r) < 0:
        r = u @ np.diag([1, 1, -1]) @ vt
    return r


class Retarget:
    def __init__(self, lm_dir, gm_dir):
        self.L, self.Lorder = skeleton(os.path.join(lm_dir, 'model/body/c00/model.vbn'))
        self.G, self.Gorder = skeleton(os.path.join(gm_dir, 'model/body/c00/model.vbn'))
        assert all(h in self.G and self.G[h][0] == self.L[h][0] for h in self.L), 'bone names / hashes differ'
        rot = {n: h for h, (n, _p, _r) in self.L.items()}['RotN']
        self.k = self.G[rot][1][1] / self.L[rot][1][1]
        self.lm_dir, self.gm_dir = lm_dir, gm_dir
        self.offset = {}                           # bone hash -> 3x3 pre-multiplied rotation offset
        self.pairs = self._pairs()
        self._fit_offsets()

    def _pairs(self):
        """[(part, Little Mac omo, Giga Mac omo)] for the motions both have with the same length"""
        out = []
        for part in PARTS:
            lm = dict(omo.pac_read(os.path.join(self.lm_dir, 'motion/body/%s.pac' % part)))
            for name, data in omo.pac_read(os.path.join(self.gm_dir, 'motion/body/%s.pac' % part)):
                src = SRC + name[len(DST):]
                if src in lm and 'Special' not in name and 'Final' not in name:
                    a, b = omo.Omo(lm[src]), omo.Omo(data)
                    if a.frames == b.frames:
                        out.append((part, src[len(SRC):-4], a, b))
        return out

    def _samples(self, every=4):
        """{bone hash: [(Little Mac rotation, Giga Mac rotation)]}"""
        s = {}
        for _part, _name, a, b in self.pairs:
            for fr in range(0, a.frames, max(1, a.frames // every)):
                for n in a.nodes:
                    h = n[1]
                    if h not in self.L or not (n[0] & omo.ROT):
                        continue
                    sa, sb = a.sample(h, fr), b.sample(h, fr)
                    if sb and omo.tracks(b, h) and 'rot' in omo.tracks(b, h):
                        s.setdefault(h, []).append((qmat(sa[1]), qmat(sb[1])))
        return s

    def _fit_offsets(self):
        """a constant offset for each bone whose Giga Mac rotations are Little Mac's turned the same way
        (it must more than halve the median error and be over 2 deg; only the ShoulderNs qualify)"""
        self.fit_report = []
        for h, pr in self._samples().items():
            if len(pr) < 20:
                continue
            m = mean_rotation([rb @ ra.T for ra, rb in pr])
            base = float(np.median([angle(ra, rb) for ra, rb in pr]))
            res = float(np.median([angle(m @ ra, rb) for ra, rb in pr]))
            use = angle(np.eye(3), m) > 2 and res < base / 2
            if use:
                self.offset[h] = m
            if base > 1 or use:
                self.fit_report.append((self.L[h][0], base, res, angle(np.eye(3), m), use))

    # ------------------------------------------------------------ one animation
    def local(self, h, pos, rot, scl):
        """Little Mac local (pos, quat, scale) of bone h -> Giga Mac's"""
        name, lp, _lr = self.L[h]
        gp = self.G[h][1]
        p = None
        if pos is not None:
            pos = np.array(pos)
            p = pos * self.k if name in SCALED else gp + (pos - lp) * self.k
        r = rot
        if rot is not None and h in self.offset:
            r = mat2q(self.offset[h] @ qmat(rot))
        return p, r, scl

    def omo(self, data):
        o = omo.Omo(data)
        for n in list(o.nodes):
            h = n[1]
            if h not in self.L:
                continue                            # a bone neither skeleton has (kept as it is)
            tr = omo.tracks(o, h)
            if 'pos' not in tr and not ('rot' in tr and h in self.offset):
                continue                            # rotation / scale only: Little Mac's, unchanged
            pos, rot, scl = [], [], []
            for fr in range(o.frames):
                p, q, s = o.sample(h, fr)
                p, q, s = self.local(h, p if 'pos' in tr else None, q if 'rot' in tr else None, s)
                pos.append(tuple(float(x) for x in p) if p is not None else None)
                rot.append(tuple(q) if q is not None else None)
                scl.append(tuple(s))
            if 'rot' in tr and h not in self.offset:
                # keep the rotation's own encoding (bit-exact): rebuild only the position
                self._set_pos(o, n, pos)
            else:
                omo.set_node(o, h, pos if 'pos' in tr else None, rot if 'rot' in tr else None,
                             scl if 'scl' in tr else None)
        return o.encode()

    @staticmethod
    def _set_pos(o, n, pos):
        """replace node n's position track, keeping its rotation / scale bytes"""
        f, h, c, keys = n
        sizes = omo._sizes(f)
        cs, ks = sizes[0][2], sizes[0][3]          # position comes first
        assert sizes[0][0] == 'pos'
        rest_c, rest_k = c[cs:], [k[ks:] for k in keys]
        if all(p == pos[0] for p in pos):
            import struct
            pc, pk, t = struct.pack('>3f', *pos[0]), [b''] * o.frames, 0x20
        else:
            pc, pk = omo.interp_track(pos)
            t = 0x08
        n[0] = (f & ~0x00FF0000) | (t << 16)
        n[2] = pc + rest_c
        n[3] = [pk[i] + rest_k[i] for i in range(o.frames)]

    # ------------------------------------------------------------ checks
    def fk(self, o, fr, order):
        """{bone name: world 4x4} of Giga Mac posed by omo o at frame fr (bind pose for bones it lacks)"""
        w = {}
        for name, par, h in order:
            s = o.sample(h, fr)
            tr = omo.tracks(o, h)
            p = np.array(s[0]) if s and 'pos' in tr else self.G[h][1]
            r = qmat(s[1]) if s and 'rot' in tr else self.G[h][2]
            m = np.eye(4)
            m[:3, :3] = r
            m[:3, 3] = p
            w[name] = m if par is None else w[order[par][0]] @ m
        return w

    def check(self):
        err = {}
        for _part, _name, a, b in self.pairs:
            new = omo.Omo(self.omo(a.encode()))
            for fr in (0, a.frames // 2):
                for n in b.nodes:
                    h = n[1]
                    if h not in self.L:
                        continue
                    sn, sb = new.sample(h, fr), b.sample(h, fr)
                    tr = omo.tracks(b, h)
                    if sn is None:
                        continue
                    e = err.setdefault(self.L[h][0], [[], []])
                    if 'pos' in tr and 'pos' in omo.tracks(new, h):
                        e[0].append(float(np.linalg.norm(np.array(sn[0]) - np.array(sb[0]))))
                    if 'rot' in tr:
                        e[1].append(angle(qmat(sn[1]), qmat(sb[1])))
        print('hip-height ratio k = %.4f; %d motions both have with the same length' % (self.k, len(self.pairs)))
        print('rotation offsets fitted (bone, median error copied -> with offset, offset, used):')
        for row in self.fit_report:
            print('  %-12s %5.2f -> %5.2f deg  offset %4.1f deg  %s' % (row[0], row[1], row[2], row[3],
                                                                     'used' if row[4] else '-'))
        print('retarget vs Nintendo\'s own Giga Mac motions (median position error, median rotation error):')
        for name, (pe, re) in err.items():
            print('  %-12s pos %.3f  rot %5.2f deg' % (name, np.median(pe) if pe else 0, np.median(re) if re else 0))
        return err

    def feet(self, o, order=None):
        """lowest foot / toe height over the animation (Giga Mac skeleton)"""
        order = order or self.Gorder
        low = []
        for fr in range(0, o.frames, max(1, o.frames // 12)):
            w = self.fk(o, fr, order)
            low.append(min(w[b][1, 3] for b in ('LFootJ', 'RFootJ', 'LToeN', 'RToeN')))
        return min(low), max(low)


def build(lm_dir, gm_dir, out):
    rt = Retarget(lm_dir, gm_dir)
    report = []
    for part in PARTS:
        gm = omo.pac_read(os.path.join(gm_dir, 'motion/body/%s.pac' % part))
        have = {n for n, _ in gm}
        added = []
        for name, data in omo.pac_read(os.path.join(lm_dir, 'motion/body/%s.pac' % part)):
            new = DST + name[len(SRC):]
            if new not in have:
                added.append((new, rt.omo(data)))
        os.makedirs(os.path.join(out, 'motion/body'), exist_ok=True)
        omo.pac_write(os.path.join(out, 'motion/body/%s.pac' % part), gm + added)
        report.append('body/%s.pac: %d of Giga Mac\'s + %d from Little Mac' % (part, len(gm), len(added)))
    for pack in NEW_PACKS:
        for part in PARTS:
            src = os.path.join(lm_dir, 'motion/%s/%s.pac' % (pack, part))
            if not os.path.exists(src):
                continue
            ents = [(DST + n[len(SRC):], rt.omo(d)) for n, d in omo.pac_read(src)]
            os.makedirs(os.path.join(out, 'motion', pack), exist_ok=True)
            omo.pac_write(os.path.join(out, 'motion/%s/%s.pac' % (pack, part)), ents)
            report.append('%s/%s.pac: %s' % (pack, part, ' '.join(n[len(DST) + len(part) + 3:-4] for n, _ in ents)))
    return rt, report


def main():
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == 'check':
        rt = Retarget(a[1], a[2])
        rt.check()
        gmain = dict(omo.pac_read(os.path.join(a[2], 'motion/body/main.pac')))
        lmain = dict(omo.pac_read(os.path.join(a[1], 'motion/body/main.pac')))
        print('lowest foot / toe height (min, max over sampled frames):')
        for n in ('A00Wait1', 'A04Squat', 'A02Run'):
            g = gmain.get('%sMain%s.omo' % (DST, n))
            if g:
                print('  Giga Mac own %-10s %6.2f %6.2f' % (n, *rt.feet(omo.Omo(g))))
                print('  retargeted   %-10s %6.2f %6.2f' % (n, *rt.feet(omo.Omo(rt.omo(lmain['%sMain%s.omo' % (SRC, n)])))))
        for n in ('F00DamageN1', 'F06FuraFura', 'F07FuraSleepLoop', 'G03SlipWait', 'F03DownWaitU', 'E02CaptureWaitHi'):
            print('  retargeted   %-16s %6.2f %6.2f' % (n, *rt.feet(omo.Omo(rt.omo(lmain['%sMain%s.omo' % (SRC, n)])))))
    elif len(a) == 4 and a[0] == 'build':
        _rt, report = build(a[1], a[2], a[3])
        print('\n'.join(report))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
