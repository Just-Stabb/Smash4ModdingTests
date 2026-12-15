#!/usr/bin/env python3
"""Yuya's Stand-on stats, by name: his vl file's special_n group (fighter_param_vl_yuya.bin m12, group 13), which the
executable answers in place of his fighter_param stats while his Stand is on (tools/yuya_stats_cave.py). No
recompiling: edit the file, copy it to data/param/fighter/.

  python3 tools/yuya_stats.py list                                  the stat names, vl slots and fighter_param indices
  python3 tools/yuya_stats.py get VL [NAME ...]                     the Stand-on values (every name without NAME)
  python3 tools/yuya_stats.py set VL OUT NAME=VALUE ...             set them (all four custom-slot entries alike)
  python3 tools/yuya_stats.py same VL OUT FIGHTER_PARAM [NAME ...]  Stand-on = his Stand-off value (fighter_param kind
                                                                    0x4A), for the names given (default: every one)
  python3 tools/yuya_stats.py table VL FIGHTER_PARAM                the Markdown table: name, vl slot / ID, Stand off,
                                                                    Stand on

NAME is the fighter_param name (tools/fighter_param.py's: walk_speed_max, run_speed_max, jump_height, air_accel_y
(gravity), dive_speed_y (fast fall), weight, ...) or the vl ID (0x05000008). VALUE -1 (any negative): "the same as
Stand off" (the executable then answers the fighter_param value). A Sm4sh param editor shows the same values as
group 13 (special_n) entries 0 - 3, fields 0 - 18: the field number is the vl slot `list` prints (field 4, 0x05000004,
and field 15, a u32, are not stats: the Stand-off neutral special's own).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fighter_param_vl as V  # noqa: E402
from yuya_stats_cave import STATS  # noqa: E402

ENTRIES = 4
YUYA = 74


def stat(name):
    n = name.strip().lower()
    for row in STATS:
        k, idx, nm, _d = row
        if n in (nm, '0x%08x' % (0x05000000 | k), '0x%x' % (0x05000000 | k), '0x%08x' % (0x03000000 | idx)):
            return row
    raise SystemExit('unknown stat %r (python3 tools/yuya_stats.py list)' % name)


def tok(vf, k, e):
    hits = [t for p, t in V.find(vf, 'm12[%d].%d' % (e, k)) if p == 'm12[%d].%d' % (e, k)]
    if len(hits) != 1:
        raise SystemExit('m12[%d].%d not in this file' % (e, k))
    return hits[0]


def load(path):
    return V.load(path, 'rosetta')


def standoff(fp_path):
    import fighter_param as F
    pf = F.ParamFile(fp_path)
    e = pf.entry(YUYA)
    return {idx: e[idx].v for _k, idx, _n, _d in STATS}


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return
    cmd, a = argv[0], argv[1:]
    if cmd == 'list':
        for k, idx, nm, d in STATS:
            print('%-20s vl m12[*].%-2d 0x%08X   fighter_param 0x%02X   %s' % (nm, k, 0x05000000 | k, idx, d))
        return
    vf = load(a[0])
    if cmd == 'get':
        rows = [stat(n) for n in a[1:]] or STATS
        for k, _idx, nm, _d in rows:
            vals = [tok(vf, k, e).text() for e in range(ENTRIES)]
            print('%-20s %s' % (nm, vals[0] if len(set(vals)) == 1 else ' / '.join(vals)))
        return
    if cmd in ('set', 'same'):
        out = a[1]
        if cmd == 'set':
            pairs = [(stat(x.split('=', 1)[0]), float(x.split('=', 1)[1])) for x in a[2:]]
        else:
            so = standoff(a[2])
            rows = [stat(n) for n in a[3:]] or STATS
            pairs = [(r, so[r[1]]) for r in rows]
        for (k, _idx, nm, _d), v in pairs:
            for e in range(ENTRIES):
                tok(vf, k, e).set(float(v))
            print('%s = %s' % (nm, tok(vf, k, 0).text()))
        data = vf.build()
        V.VlFile.parse(data, 'rosetta')
        open(out, 'wb').write(data)
        return
    if cmd == 'table':
        so = standoff(a[1])
        print('| Stat | vl group 13 (m12) field / ID | Stand off (fighter_param kind 0x4A) | Stand on (vl) |')
        print('|---|---|---|---|')
        for k, idx, nm, d in STATS:
            v = float(tok(vf, k, 0).text())
            print('| %s (`%s`, fighter_param 0x%02X) | %d / 0x%08X | %g | %s |' % (
                d, nm, idx, k, 0x05000000 | k, so[idx], 'same (-1)' if v < 0 else '%g' % v))
        return
    raise SystemExit('unknown command %r' % cmd)


if __name__ == '__main__':
    main(sys.argv[1:])
