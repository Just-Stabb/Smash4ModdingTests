#!/usr/bin/env python3
"""Tests tools/xfbin_skeleton.py on a made-up skeleton (no game files):

  python3 tools/xfbin_skeleton_test.py

- the base's joint-table-0 bones come first, in the base's order, with the base's hashes; the renamed source bones
  carry them, a standard bone the map names no source for (ThrowN) is new at the base's place;
- the other source bones follow, parents first, under their nearest kept ancestor (a dropped bone's children
  re-parented), named without the clump prefix, hashed CRC32(name); a source bone between two standard ones (spine1)
  hangs from the lower one; unskinned leaves are left out;
- the vbn's locals give back every bone's bind world (written, read back);
- re-orientation: a standard bone's limb direction in its own frame is the base's (the base's motions turn our limbs
  as the base's), its position ours; non-standard bones keep the source's world frame; the sidecar's frame change
  C maps the source's frame onto ours;
- the joint tables: a fighter's (the base's table 0 and 1 at our indices, extra joints appended to table 1) and a
  weapon's (one count, the base's length); the ACMD joint ids;
- ASBR axes: Z up -> Y up, cm x scale; a hash clash with a base bone fails.
"""
import math
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xfbin_skeleton as X  # noqa: E402

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print('FAIL', msg)


def base_vbn(bones, le=True):
    """[(name, parent, hash, pos, euler)] -> model.vbn bytes"""
    e = '<' if le else '>'
    out = struct.pack(e + '4sHHI4I', b' NBV' if le else b'VBN ', 2, 1, len(bones), len(bones), 0, 0, 0)
    for n, p, h, _t, _r in bones:
        out += n.encode().ljust(64, b'\0') + struct.pack(e + 'IiI', 0, 0x0FFFFFFF if p < 0 else p, h)
    for _n, _p, _h, t, r in bones:
        out += struct.pack(e + '9f', *t, *r, 1, 1, 1)
    return out


H = {n: zlib.crc32(('base ' + n).encode()) for n in ('TransN', 'RotN', 'HipN', 'LLegJ', 'WaistN', 'HeadN', 'LArmJ',
                                                      'LHandN', 'ThrowN', 'FaceN', 'SWG_x')}
# a small fighter base: legs down along local +X (the bones point along +X, as Smash 4's), arm out to +X
BASE = [('TransN', -1, H['TransN'], (0, 0, 0), (0, 0, 0)),
        ('RotN', 0, H['RotN'], (0, 10, 0), (0, 0, 0)),
        ('HipN', 1, H['HipN'], (0, 0, 0), (0, 0, math.pi / 2)),          # local +X = world +Y (up)
        ('LLegJ', 2, H['LLegJ'], (0, 0, 1), (0, 0, math.pi)),           # local +X = world -Y (down)
        ('WaistN', 2, H['WaistN'], (2, 0, 0), (0, 0, 0)),
        ('HeadN', 4, H['HeadN'], (5, 0, 0), (0, 0, 0)),
        ('LArmJ', 4, H['LArmJ'], (3, 0, 1), (0, 0, -math.pi / 2)),      # local +X = world +X (out to the left)
        ('LHandN', 6, H['LHandN'], (4, 0, 0), (0, 0, 0)),
        ('ThrowN', 1, H['ThrowN'], (0, -10, 0), (0, 0, 0)),
        ('FaceN', 5, H['FaceN'], (0.5, 0, 0), (0, 0, 0)),
        ('SWG_x', 5, H['SWG_x'], (0, 1, 0), (0, 0, 0))]
JTB = struct.pack('>HH', 9, 1) + struct.pack('>10h', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9)


def coord(name, parent, pos, rot=(0, 0, 0)):
    return dict(name=name, parent=parent, pos=pos, rot=rot, scale=(1, 1, 1))


# the source: ASBR axes (Z up, cm), arms angled down 45 degrees (an A pose), a spine1 between spine and the chest
SRC = dict(bones=[
    coord('t trall', -1, (0, 0, 0)),                       # 0
    coord('t', 0, (0, 0, 100)),                            # 1
    coord('t pelvis', 1, (0, 0, 0)),                       # 2
    coord('t l thigh', 2, (10, 0, 0)),                     # 3
    coord('t spine', 2, (0, 0, 15)),                       # 4
    coord('t spine1', 4, (0, 0, 15)),                      # 5
    coord('t head', 5, (0, 0, 30)),                        # 6
    coord('t l upperarm', 5, (5, 0, 10)),                  # 7
    coord('t l hand', 7, (30, 0, -30)),                    # 8  A pose: down and out
    coord('t face bone', 6, (0, -5, 5)),                   # 9  skinned
    coord('t dropme', 6, (0, 0, 8)),                       # 10 dropped (unskinned, its child skinned)
    coord('t hair', 10, (0, 3, 2)),                        # 11 skinned
    coord('t mesh node', 1, (0, 0, 0)),                    # 12 unskinned leaf: left out
])
USED = {2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 11: 1}
MAP = dict(prefix='t', rename={'trall': 'TransN', 't': 'RotN', 'pelvis': 'HipN', 'l thigh': 'LLegJ',
                               'spine': 'WaistN', 'head': 'HeadN', 'l upperarm': 'LArmJ', 'l hand': 'LHandN'},
           drop=['dropme'], extra=[dict(name='FaceN', from_base=True),
                                   dict(name='HS_NeckN', parent='TransN', at=[1, 2, 3], table1=True)])


def main():
    src = X.clump_bones(SRC, 0.1)
    # axes: pelvis at ASBR (0, 0, 100) cm -> Smash (0, 10, 0); a point at -Y (the front) -> +Z
    check(np.allclose(src[2][2][:3, 3], [0, 10, 0]), 'pelvis world %s' % src[2][2][:3, 3])
    check(np.allclose(src[9][2][:3, 3], [0, 16.5, 0.5]), 'face bone world %s (front is +Z)' % src[9][2][:3, 3])
    sk = X.XSkeleton(src, USED, base_vbn(BASE), JTB, MAP)
    names = [b['name'] for b in sk.bones]
    check(names[:9] == ['TransN', 'RotN', 'HipN', 'LLegJ', 'WaistN', 'HeadN', 'LArmJ', 'LHandN', 'ThrowN'],
          'order %s' % names)
    check([b['hash'] for b in sk.bones[:9]] == [H[n] for n in names[:9]], 'standard bones keep the base hashes')
    check(sk.bones[8]['kind'] == 'new' and np.allclose(sk.bones[8]['world'][:3, 3], [0, 0, 0]),
          'ThrowN new at the base\'s offset from RotN: %s' % sk.bones[8]['world'][:3, 3])
    check('spine1' in names and sk.bones[names.index('spine1')]['parent'] == names.index('WaistN'),
          'spine1 under WaistN')
    check(sk.bones[names.index('HeadN')]['parent'] == names.index('WaistN'), 'HeadN under WaistN (the base\'s parent)')
    check('dropme' not in names and sk.bones[names.index('hair')]['parent'] == names.index('HeadN'),
          'a dropped bone\'s child goes to the nearest kept ancestor')
    check('mesh_node' not in names, 'unskinned leaves left out')
    check(sk.bones[names.index('face_bone')]['hash'] == zlib.crc32(b'face_bone'), 'own bones: CRC32 of the name')
    check(names[-2:] == ['FaceN', 'HS_NeckN'] and sk.bones[-2]['hash'] == H['FaceN'], 'extra bones last %s' % names[-2:])
    check(sk.bones[-2]['parent'] == names.index('HeadN'), 'FaceN under HeadN (its base parent)')
    check(np.allclose(sk.bones[-1]['world'][:3, 3], [1, 2, 3]), 'a joint at its point')
    check(sk.src_of[10] == names.index('HeadN') and sk.src_of[12] == names.index('RotN'), 'dropped -> kept ancestor')

    # the vbn gives back the bind worlds
    back = X.worlds(X.read_vbn(sk.vbn()))
    check(all(np.allclose(w, b['world'], atol=1e-4) for w, b in zip(back, sk.bones)), 'vbn round trip')
    check([n for n, *_ in X.read_vbn(sk.vbn())] == names, 'vbn names')

    # re-orientation: limb directions in the bone's own frame are the base's
    bw = X.worlds(X.read_vbn(base_vbn(BASE)))

    def local_dir(w, child_pos):
        d = np.linalg.inv(w[:3, :3]) @ (child_pos - w[:3, 3])
        return d / np.linalg.norm(d)
    arm, hand = sk.bones[names.index('LArmJ')], src[8][2][:3, 3]
    check(np.allclose(local_dir(arm['world'], hand), [1, 0, 0], atol=1e-6),
          'LArmJ: the A-pose arm points along its local +X as the base\'s: %s' % local_dir(arm['world'], hand))
    check(np.allclose(arm['world'][:3, 3], src[7][2][:3, 3]), 'LArmJ at our shoulder')
    check(all(np.allclose(sk.bones[i]['world'][:3, :3], bw[i][:3, :3]) for i in (0, 1)),
          'TransN / RotN (fixed): the base\'s frames, no swing')
    hip = sk.bones[2]
    check(np.allclose(local_dir(hip['world'], sk.bones[4]['world'][:3, 3]), local_dir(bw[2], bw[4][:3, 3]), atol=1e-6),
          'HipN -> WaistN as the base\'s')
    hand_b = sk.bones[7]
    check(np.allclose(hand_b['world'][:3, :3], arm['world'][:3, :3] @ np.linalg.inv(bw[6][:3, :3]) @ bw[7][:3, :3]),
          'LHandN (no standard child) takes its parent\'s swing')
    head = sk.bones[5]
    check(np.allclose(head['world'][:3, :3], sk.bones[4]['world'][:3, :3] @ np.linalg.inv(bw[4][:3, :3]) @ bw[5][:3, :3]),
          'HeadN (no standard child) takes its parent\'s swing')
    fb = sk.bones[names.index('face_bone')]
    check(np.allclose(fb['world'], src[9][2]), 'non-standard bones keep the source frame')
    c = arm['corr']
    check(np.allclose(src[7][2][:3, :3] @ c, arm['world'][:3, :3]), 'frame change C: A R_src C = ours')
    plain = X.XSkeleton(src, USED, base_vbn(BASE), JTB, MAP, reorient=False)
    check(np.allclose(plain.bones[6]['world'], src[7][2]), '--no-reorient keeps the source frames')

    # joint tables
    t, weapon = X.read_jtb(sk.jtb())
    check(not weapon and [names[i] for i in t[0]] == names[:9], 'table 0: %s' % t[0])
    check([names[i] for i in t[1]] == ['FaceN', 'HS_NeckN'], 'table 1 + the extra joint: %s' % t[1])
    ids = sk.joint_ids()
    check(ids['HeadN'] == 5 and ids['FaceN'] == 1000 and ids['HS_NeckN'] == 1001, 'joint ids %s' % ids)
    wjtb = struct.pack('>H', 9) + struct.pack('>9h', *range(9))
    wsk = X.XSkeleton(src, USED, base_vbn(BASE), wjtb, dict(MAP, extra=[]))
    t, weapon = X.read_jtb(wsk.jtb())
    check(weapon and len(wsk.jtb()) == len(wjtb) and t[0] == list(range(9)), 'a weapon\'s table')
    check(wsk.joint_ids()['HeadN'] == 2005, 'weapon joint ids from 2000')
    side = sk.sidecar(0.1)
    check(side['joints']['HS_NeckN'] == 1001 and side['dropped'].get('t dropme') == 'HeadN', 'sidecar')

    # a clash with a base hash fails
    bad = list(BASE)
    bad[10] = ('SWG_x', 5, zlib.crc32(b'face_bone'), (0, 1, 0), (0, 0, 0))
    try:
        X.XSkeleton(src, USED, base_vbn(bad), JTB, MAP)
        check(False, 'hash clash not caught')
    except AssertionError:
        pass
    # a big-endian base vbn reads the same
    check(np.allclose(X.worlds(X.read_vbn(base_vbn(BASE, le=False)))[6], bw[6]), 'big-endian vbn')
    print('xfbin_skeleton_test: %s' % ('FAILED %d' % len(FAILS) if FAILS else 'ok'))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
