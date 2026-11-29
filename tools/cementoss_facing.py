#!/usr/bin/env python3
"""Which way a fighter faces in its motions, measured on the model (Cementoss v2's facing fix: v1's MHUR-sourced motions
faced the camera in game).

  python3 tools/cementoss_facing.py VBN MAIN.pac [VBN2 MAIN2.pac] --motions Wait1,WalkMiddle,AttackAirF,Attack11

Per motion and frame (forward kinematics of the vbn's bind + the OMO's tracks): the body's forward in model space,
two ways, both as a yaw about +Y (0 = +Z, the model's front (the game turns it to the fighter's facing), 90 = +X):
  feet  the mean of LToeN - LFootJ and RToeN - RFootJ, flattened;
  chest cross(LShoulderJ - RShoulderJ, up) (the shoulders' line turned a quarter: his left shoulder is on his left).
Printed per motion: the mean yaw of each (and their spread over the frames).

  python3 tools/cementoss_facing.py --sheet OUT.png --row LABEL MODEL_DIR MAIN.pac [--row ...] --motions ...
draws each row's motions from the game's camera (looking down -Z at the stage, the fighter facing right: the model's +Z
turned to +X), 4 frames each, labelled with that motion's chest / feet yaw (tools/nud_preview.py's renderer).
"""
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402
from ue4_fighter import qmat  # noqa: E402


def bind(vbn):
    import nud_preview
    bb, bw = nud_preview.vbn_bind(vbn)
    bw = [np.array(m) for m in bw]
    loc = [np.linalg.inv(bw[p]) @ bw[i] if 0 <= p < len(bb) else bw[i] for i, (_n, p, _h) in enumerate(bb)]
    return bb, loc


def world(bb, loc, o, fr):
    W = []
    for i, (name, parent, h) in enumerate(bb):
        smp = o.sample(h, fr)
        if smp is None:
            m = loc[i]
        else:
            m = np.eye(4)
            m[:3, :3] = qmat(np.array(smp[1])) * np.array(smp[2])
            m[:3, 3] = smp[0]
        W.append(m if not 0 <= parent < len(bb) else W[parent] @ m)
    return {n: w[:3, 3] for (n, _p, _h), w in zip(bb, W)}


def yaw(v):
    return math.degrees(math.atan2(v[0], v[2]))


def facing(bb, loc, data, step=1):
    o = omo.Omo(data)
    feet, chest = [], []
    for fr in range(0, o.frames, step):
        p = world(bb, loc, o, fr)
        f = (p['LToeN'] - p['LFootJ']) + (p['RToeN'] - p['RFootJ'])
        feet.append(yaw(f))
        s = p['LShoulderJ'] - p['RShoulderJ']
        chest.append(yaw(np.cross(s, [0.0, 1.0, 0.0])))
    return feet, chest


def circ_mean(a):
    r = np.radians(a)
    return math.degrees(math.atan2(np.sin(r).mean(), np.cos(r).mean()))


def report(vbn, pac, motions, label):
    bb, loc = bind(vbn)
    pk = dict(omo.pac_read(pac))
    out = {}
    for m in motions:
        name = [n for n in pk if n.endswith(m + '.omo')]
        if not name:
            continue
        feet, chest = facing(bb, loc, pk[name[0]])
        out[m] = (circ_mean(feet), circ_mean(chest))
        print('%-10s %-24s feet %7.1f  chest %7.1f  (chest range %.0f - %.0f over %d frames)' % (
            label, m, out[m][0], out[m][1], min(chest), max(chest), len(chest)))
    return out


def sheet(out, rows, motions, frames=4, size=150):
    import nud_preview as P
    from PIL import Image
    tiles = []
    for label, mdir, pac in rows:
        items, bones, bnd = P.load(mdir)
        bb, loc = bind(os.path.join(mdir, 'model.vbn'))
        pk = dict(omo.pac_read(pac))
        row = []
        for m in motions:
            name = [n for n in pk if n.endswith(m + '.omo')][0]
            o = omo.Omo(pk[name])
            feet, chest = facing(bb, loc, pk[name])
            for i in range(frames):
                fr = round(i * (o.frames - 1) / max(frames - 1, 1))
                posed = P.pose(items, bones, bnd, o, fr)
                img = P.draw(posed, size, (0.0, 12.0, 34.0), 90.0, floor=(0.0, -17.0, 17.0))
                txt = '%s %s %d' % (label, m, fr) + ('\nchest %.0f feet %.0f' % (circ_mean(chest), circ_mean(feet))
                                                    if i == 0 else '')
                row.append(P.label(img, txt))
        tiles.append(row)
    W = len(tiles[0])
    im = Image.new('RGB', (W * size, len(tiles) * size))
    for j, r in enumerate(tiles):
        for i, t in enumerate(r):
            im.paste(Image.fromarray(t), (i * size, j * size))
    im.save(out)


def main():
    if '--sheet' in sys.argv:
        args = sys.argv[1:]
        out = args[args.index('--sheet') + 1]
        ms = args[args.index('--motions') + 1].split(',') if '--motions' in args else ['Wait1', 'WalkMiddle',
                                                                                        'AttackAirF', 'Attack11']
        rows = []
        for i, t in enumerate(args):
            if t == '--row':
                rows.append(tuple(args[i + 1:i + 4]))
        sheet(out, rows, ms)
        return
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('pairs', nargs='+')
    ap.add_argument('--motions', default='Wait1,WalkMiddle,AttackAirF,Attack11')
    a = ap.parse_args()
    ms = a.motions.split(',')
    for i in range(0, len(a.pairs), 2):
        report(a.pairs[i], a.pairs[i + 1], ms, os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(a.pairs[i + 1])))) or str(i))


if __name__ == '__main__':
    main()
