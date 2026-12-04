#!/usr/bin/env python3
"""Compare the draws of a rollback session with a reference run's (Cemu patch 0063, docs/rollback-phase2.md).

    compare_fxdraws.py LIVE_smash4_fxdraws_s1.txt REF_smash4_fxdraws_s1.txt [--slack N] [--show N]

Both files come from CEMU_SMASH4_FXDRAWS with the same windows: one D line per GPU draw made while the newest live frame was in
a window,

    D <live frame> g<GPU frame> r<restores so far> s<GPU frames since the last restore> vs <hash> ps <hash> <buffers>

each buffer ` <kind><region>[c]<address>+<size>#<hash>:<first bytes in hex>` (kind a attribute, v / p / g a vertex / pixel /
geometry uniform block, t a texture; region e the effect heap, r the rendering area; c: read from 0058 / 0059's copy, the
address it copies). The reference is a run without rollbacks (RB=save) of the same tape: its draws are the ones the game
should make. A draw of the live file matches when the reference has a draw with the same shaders and the same bytes (every
buffer's size and hash) within --slack live frames (default 2: the GPU runs a frame or two behind the newest live frame, by
a different amount in each run). A draw with no match is listed with the reference draw nearest to it (the same shaders,
the most buffers equal) and, for each buffer that differs, the first floats of both: an emitter's world matrix or
position in a uniform block shows where the effect was drawn. The report counts the unmatched draws by how many GPU frames
after a restore they came (a misplaced first frame shows at 0 - 2) and by shaders (particles whose random course differs
show at every distance).
Exit 0: every draw matched; 1: some didn't; 2: bad input.
"""
import argparse
import collections
import re
import struct
import sys

LINE = re.compile(r'^D (\d+) g(\d+) r(\d+) s(\d+) vs ([0-9a-f]+) ps ([0-9a-f]+)(.*)$')
BUF = re.compile(r' ([avpgt])([er])(c?)([0-9a-f]{8})\+([0-9a-f]+)#([0-9a-f]{8}):([0-9a-f]*)')


def parse(path):
    """frame -> list of draws; a draw: dict(frame, gpu, restores, since, vs, ps, bufs[(kind, region, copy, addr, size, hash, hex)])"""
    frames = collections.defaultdict(list)
    n = 0
    with open(path, encoding='ascii', errors='replace') as f:
        for raw in f:
            m = LINE.match(raw.rstrip('\r\n'))
            if not m:
                continue
            bufs = [(b[0], b[1], b[2] == 'c', int(b[3], 16), int(b[4], 16), b[5], b[6]) for b in BUF.findall(m.group(7))]
            d = dict(frame=int(m.group(1)), gpu=int(m.group(2)), restores=int(m.group(3)), since=int(m.group(4)),
                     vs=m.group(5), ps=m.group(6), bufs=bufs)
            frames[d['frame']].append(d)
            n += 1
    return frames, n


def signature(d):
    return (d['vs'], d['ps'], tuple(sorted((b[0], b[4], b[5]) for b in d['bufs'])))


def floats(hexs, n=12):
    raw = bytes.fromhex(hexs[:n * 8])
    out = []
    for i in range(0, len(raw) - 3, 4):
        v = struct.unpack('>f', raw[i:i + 4])[0]
        out.append('%.4g' % v if v == v and abs(v) < 1e7 else '0x' + raw[i:i + 4].hex())
    return ' '.join(out)


def nearest(d, cands):
    best, score = None, -1
    for c in sorted(cands, key=lambda c: abs(c['frame'] - d['frame'])):   # the nearest frame first on a tie
        if c['vs'] != d['vs'] or c['ps'] != d['ps']:
            continue
        have = collections.Counter((b[0], b[4], b[5]) for b in c['bufs'])
        s = sum(1 for b in d['bufs'] if have[(b[0], b[4], b[5])] > 0)
        if s > score:
            best, score = c, s
    return best


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('live')
    ap.add_argument('ref')
    ap.add_argument('--slack', type=int, default=2)
    ap.add_argument('--show', type=int, default=20, help='unmatched draws listed in full (default 20)')
    a = ap.parse_args(argv)
    try:
        live, nl = parse(a.live)
        ref, nr = parse(a.ref)
    except OSError as e:
        print('can\'t read: %s' % e)
        return 2
    if not nl or not nr:
        print('no D lines in %s' % (a.live if not nl else a.ref))
        return 2
    refsig = {f: collections.Counter(signature(d) for d in ds) for f, ds in ref.items()}
    unmatched = []
    checked = 0
    for f in sorted(live):
        if not any(g in ref for g in range(f - a.slack, f + a.slack + 1)):
            continue                                   # the reference has no draws near this frame (outside its windows)
        for d in live[f]:
            checked += 1
            sig = signature(d)
            if not any(refsig.get(g, {}).get(sig) for g in range(f - a.slack, f + a.slack + 1)):
                unmatched.append(d)
    print('draws: %d in %s, %d in %s; compared %d (frames the reference has within %d); unmatched %d' % (
        nl, a.live, nr, a.ref, checked, a.slack, len(unmatched)))
    if not unmatched:
        return 0
    by_since = collections.Counter(min(d['since'], 9) for d in unmatched)
    print('unmatched by GPU frames since the last restore: ' + ', '.join(
        '%s%d %d' % ('' if k < 9 else '>=', k, by_since[k]) for k in sorted(by_since)))
    by_sh = collections.Counter((d['vs'], d['ps']) for d in unmatched)
    print('unmatched by shaders (vs / ps), the most first:')
    for (vs, ps), c in by_sh.most_common(12):
        frames = sorted({d['frame'] for d in unmatched if d['vs'] == vs and d['ps'] == ps})
        print('  vs %s ps %s: %d draws, live frames %d - %d' % (vs, ps, c, frames[0], frames[-1]))
    print('the first %d unmatched draws, with the nearest reference draw:' % min(a.show, len(unmatched)))
    for d in unmatched[:a.show]:
        print('live frame %d (GPU frame %d, %d GPU frames after restore %d) vs %s ps %s' % (
            d['frame'], d['gpu'], d['since'], d['restores'], d['vs'], d['ps']))
        cands = [c for g in range(d['frame'] - a.slack, d['frame'] + a.slack + 1) for c in ref.get(g, [])]
        n = nearest(d, cands)
        if not n:
            print('  the reference has no draw with these shaders near this frame')
            continue
        have = {(b[0], b[4], b[5]) for b in n['bufs']}
        for b in d['bufs']:
            if (b[0], b[4], b[5]) in have:
                continue
            twin = next((r for r in n['bufs'] if r[0] == b[0] and r[4] == b[4]), None)
            print('  %s%s%s %08x+%x: %s' % (b[0], b[1], ' (copy)' if b[2] else '', b[3], b[4], floats(b[6])))
            if twin:
                print('    reference (frame %d) %08x: %s' % (n['frame'], twin[3], floats(twin[6])))
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
