#!/usr/bin/env python3
"""Where a fighter's / weapon's hitboxes are in depth (the camera's axis) at their live frames, as the game puts them.

Smash 4 hits in 3D: a hitbox sphere has to reach the opponent's hurtboxes in depth too, and fighters stand on the
plane z = 0. A hitbox the game puts a few units into or out of the screen whiffs although it looks right from the side.

How the game places a hitbox (cross_f.rpx, release exe; docs/native-notes.md "Joint overrides"):
- AttackModule 0x02C0EAFC: world = M (X, Y, Z) + t, M the hitbox joint's world matrix from ModelModule vt+0xDC
  (joint, 0, 1, 1, 0) (0x02C0CE54). Joint 0 is the model's root (the posture: place, facing, scale), any other joint
  the MotionModule's skeleton matrix (0x02C64588) of the bone the module's joint converter ([motion+0x20]) gives.
- A fighter's body: id n (1 ..) = model.jtb table 0 entry n - 1, 1000 + k = table 1 entry k (checked on every vanilla
  body we have: their hitboxes sit on the plane only under this numbering).
- A weapon (article): its converter 0x030B63A0 (set at 0x02BCBB2C / 0x02BCBBC4) is `bone = table[joint - 0x7D0]`,
  joint 0 the root: **2000 + k = its jtb's entry k** (Luma's vanilla scripts use 2000 = TransN; Mario's pump
  ModelModule(1, 0x7D2) = entry 2). The converter doesn't check the count: a joint past the table reads whatever
  follows it as a bone index.
- Model space: the fighter faces +Z, Y is up, so model X is depth (the posture turns it to world Z both ways).

`evaluate` gives, per hitbox command and its live frames (FRAME / WAIT, one JUMP followed, condition blocks read
straight through, a box live until it is replaced or removed): its joint's bone, its centre(s) in model space per
frame (FK of the script's own animation from the pac on the vbn, a bone the animation lacks at its bind pose) and
`gap` = how far the sphere's nearest point stays from the plane (min over frames of |depth| - size; 0 when it
crosses). `bad_joint` marks a joint the converter can't resolve (a weapon id past its jtb, a body id past table 0).

tools/port_check.py S42 hitbox-plane runs it over the port's body and every weapon (docs/ultimate-port-guide.md bug
catalogue, Yuya 1219f: Highway Star's hitboxes written on 2000 + entry + 1, one bone down the chain).

    python3 -I tools/hitbox_plane.py MODEL_DIR MAIN_PAC GAME_BIN [--weapon] [--top N]
"""
import argparse
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import acmd  # noqa: E402
import omo  # noqa: E402

GRAB = ('Grab_Collision', 'Grab_Collision2', 'Grab_Collision3', 'Extended_Grab_Collision',
        'Extended_Grab_Collision2')
WEAPON_BASE = 2000


def is_box(c):
    """a hitbox / grab that makes a box (a joint, a size and an offset: not Hitbox_Hold, Change_Hitbox_Size ...)"""
    syn = c.info.get('syntax') or []
    return ('Hitbox' in c.name or c.name in GRAB) and all(n in syn for n in ('ID', 'Bone', 'Size', 'X', 'Y', 'Z'))


def P(c, n):
    syn = c.info.get('syntax') or []
    return c.params[syn.index(n)] if n in syn and syn.index(n) < len(c.params) else None


def read_jtb(data, weapon):
    """(table 0, table 1) of a model.jtb: a fighter body's two tables (u16 n1, u16 n2, entries) or a weapon's one
    (u16 count, entries); told apart by the file's length"""
    n1, n2 = struct.unpack('>HH', data[:4])
    if len(data) >= 4 + 2 * (n1 + n2) and not (weapon and len(data) == 2 + 2 * n1):
        t = struct.unpack('>%dh' % (n1 + n2), data[4:4 + 2 * (n1 + n2)])
        return list(t[:n1]), list(t[n1:])
    t = struct.unpack('>%dh' % n1, data[2:2 + 2 * n1])
    return list(t), []


def joint_bone(jid, t0, t1, weapon):
    """ACMD joint id -> vbn bone index, 'root' for joint 0, None when the converter can't resolve it"""
    jid = int(jid)
    if jid == 0:
        return 'root'
    if weapon:
        k = jid - WEAPON_BASE
        return t0[k] if 0 <= k < len(t0) else None
    if 1 <= jid <= len(t0):
        return t0[jid - 1]
    if 1000 <= jid < 1000 + len(t1):
        return t1[jid - 1000]
    return None


def walk(f, sc, seen=None):
    """[(frame, cmd)]: FRAME / WAIT followed, condition blocks read straight through, one JUMP followed"""
    out, t = [], 0.0
    seen = seen or set()
    for c in sc:
        if c.name == 'FRAME':
            t = max(t, float(c.params[0]))
        elif c.name == 'WAIT':
            t += float(c.params[0])
        elif c.name == 'JUMP':
            h = c.params[0]
            if h in f.scripts and h not in seen:
                seen.add(h)
                out += [(t + ft, x) for ft, x in walk(f, f.scripts[h], seen)]
            break
        else:
            out.append((t, c))
    return out


def live_boxes(f, sc, end):
    """[(t0, t1, cmd)]: each hitbox / grab command and the frames it is out"""
    live, evs = {}, []
    for t, c in walk(f, sc):
        if is_box(c):
            key = ('g' if c.name in GRAB else 'h', P(c, 'ID'))
            if key in live:
                evs.append((live[key][0], t, live[key][1]))
            live[key] = (t, c)
        elif c.name in ('Remove_All_Hitboxes', 'Terminate_Collisions', 'Remove_All_Grab_Collisions'):
            kind = 'g' if 'Grab' in c.name else 'h'
            for k in [k for k in live if k[0] == kind or c.name == 'Terminate_Collisions']:
                evs.append((live[k][0], t, live.pop(k)[1]))
        elif c.name in ('Remove_Hitbox', 'Remove_Grab_Collision'):
            k = ('g' if 'Grab' in c.name else 'h', P(c, 'ID'))
            if k in live:
                evs.append((live[k][0], t, live.pop(k)[1]))
    for k, (t0, c) in live.items():
        evs.append((t0, max(t0 + 1, min(end, t0 + 3)), c))
    return evs


def motions_of(pac_entries):
    """{script crc: (motion name, omo bytes)} from a main.pac's entries ('<Kind>MainA00Name.omo' -> crc('name'))"""
    out = {}
    for n, d in pac_entries:
        key = n[:-4]
        key = key[key.index('Main') + 4:] if 'Main' in key else key
        out[acmd.crc(key[3:].lower())] = (key[3:], d)
    # the straight forward tilt / smash motions (AttackS3S, AttackS4S) play the scripts AttackS3 / AttackS4 (Luma's)
    for k, (name, d) in list(out.items()):
        if name.endswith(('S3S', 'S4S')) and acmd.crc(name[:-1].lower()) not in out:
            out[acmd.crc(name[:-1].lower())] = (name[:-1], d)
    return out


class Skeleton:
    """vbn FK with the bind pose for bones an animation lacks (the game's)"""
    def __init__(self, vbn_path):
        import yuya_borrow as YB
        self.sk = YB.Skel(vbn_path)
        self.names = [b[0] for b in self.sk.bones]
        self._c = {}

    def world(self, o, key, fr):
        k = (key, fr)
        if k not in self._c:
            self._c[k] = self.sk.world(o, max(0, min(o.frames - 1, fr)))
        return self._c[k]


BONE_SLOTS = ('Bone', 'Bone1', 'Bone2', 'Bone3')


def command_joints(f):
    """[(script crc, frame, command, slot name, joint id, (x, y, z) offset)]: every joint any command names (hitboxes,
    effects: Graphic_Effect2's Bone, Sword_Glow's Bone1 - 3 ...), its offset the three parameters after it"""
    out = []
    for crc, sc in f.scripts.items():
        for t, c in walk(f, sc):
            syn = c.info.get('syntax') or []
            for i, n in enumerate(syn):
                if n in BONE_SLOTS and i < len(c.params):
                    off = tuple(float(v) for v in c.params[i + 1:i + 4]) if i + 3 < len(c.params) and all(
                        c.kind(j) == 1 for j in range(i + 1, i + 4)) else None
                    out.append((crc, t, c, n, int(c.params[i]), off))
    return out


def unresolved_joints(f, jtb_data, weapon):
    """[(script crc, command name, slot, joint id)] of any command whose joint the converter can't resolve"""
    t0, t1 = read_jtb(jtb_data, weapon)
    return [(crc, c.name, n, j) for crc, _t, c, n, j, _o in command_joints(f)
            if joint_bone(j, t0, t1, weapon) is None]


def seg_gap(depths, size):
    """the sphere-swept segment's nearest distance to the plane: 0 when its ends are on both sides"""
    if min(depths) <= 0 <= max(depths):
        return -size
    return min(abs(d) for d in depths) - size


def evaluate(game, pac_entries, vbn_path, jtb_data, weapon):
    """[dict(script, cmd, id, bone, bone_name, t0, t1, size, local, depth (max |model X|), gap, bad_joint)]"""
    f = game if isinstance(game, acmd.ACMDFile) else acmd.ACMDFile.load(game)
    t0s, t1s = read_jtb(jtb_data, weapon)
    sk = Skeleton(vbn_path)
    motions = motions_of(pac_entries)
    rows = []
    for crc, sc in f.scripts.items():
        mo = motions.get(crc)
        o = omo.Omo(mo[1]) if mo else None
        end = o.frames if o else 1
        for t0, t1, c in live_boxes(f, sc, end):
            jid = P(c, 'Bone')
            if jid is None:
                continue
            b = joint_bone(jid, t0s, t1s, weapon)
            pts = [np.array([float(P(c, 'X') or 0), float(P(c, 'Y') or 0), float(P(c, 'Z') or 0)])]
            if P(c, 'X2') is not None:
                pts.append(np.array([float(P(c, 'X2')), float(P(c, 'Y2')), float(P(c, 'Z2'))]))
            size = float(P(c, 'Size') or 0)
            row = dict(script=mo[0] if mo else '%08x' % crc, crc=crc, cmd=c.name, id=P(c, 'ID'), bone=int(jid),
                       bone_name=None, t0=t0, t1=t1, size=size, local=[tuple(p) for p in pts], depth=None, gap=None,
                       bad_joint=b is None or (b != 'root' and not 0 <= b < len(sk.names)), world=[])
            if row['bad_joint']:
                rows.append(row)
                continue
            row['bone_name'] = 'root' if b == 'root' else sk.names[b]
            if o is None and b != 'root':
                rows.append(row)                 # no animation of the script's name: not placed
                continue
            gaps, depth = [], 0.0
            for fr in range(int(t0), max(int(t0) + 1, int(math.ceil(t1)))):
                if b == 'root':
                    ws = pts                     # the posture: model space as is
                else:
                    W = sk.world(o, crc, fr)[b]
                    ws = [W[:3, :3] @ p + W[:3, 3] for p in pts]
                row['world'].append([tuple(float(v) for v in w) for w in ws])
                ds = [float(w[0]) for w in ws]
                depth = max(depth, max(abs(d) for d in ds))
                gaps.append(seg_gap(ds, size))
            row['depth'], row['gap'] = depth, min(gaps)
            rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('model_dir')
    ap.add_argument('pac')
    ap.add_argument('game')
    ap.add_argument('--weapon', action='store_true')
    ap.add_argument('--top', type=int, default=30)
    a = ap.parse_args()
    rows = evaluate(a.game, omo.pac_read(a.pac), os.path.join(a.model_dir, 'model.vbn'),
                    open(os.path.join(a.model_dir, 'model.jtb'), 'rb').read(), a.weapon)
    placed = [r for r in rows if r['gap'] is not None]
    placed.sort(key=lambda r: -r['gap'])
    for r in [r for r in rows if r['bad_joint']] + placed[:a.top]:
        print('%-22s %-26s id%-3s f%5.1f-%5.1f joint %4d %-10s size %5.2f depth %s gap %s%s' % (
            r['script'], r['cmd'][:26], r['id'], r['t0'], r['t1'], r['bone'], r['bone_name'], r['size'],
            '%6.2f' % r['depth'] if r['depth'] is not None else '   -  ',
            '%6.2f' % r['gap'] if r['gap'] is not None else '   -  ', '  BAD JOINT' if r['bad_joint'] else ''))
    print('%d boxes, %d placed, max depth %.2f, %d with the sphere > 2 off the plane, %d bad joints' % (
        len(rows), len(placed), max([r['depth'] for r in placed] or [0]), sum(1 for r in placed if r['gap'] > 2),
        sum(1 for r in rows if r['bad_joint'])))


if __name__ == '__main__':
    main()
