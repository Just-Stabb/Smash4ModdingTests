#!/usr/bin/env python3
"""Checks the nuccChunkParticle / nuccChunkBillboard decoding in tools/asbr_eff_info.py (docs/asbr-particle-code.md).

Unit (always; no game data): a made-up Particle body (two 0xD0 records: a burst and a rate emitter, the piece and node
tables, the emission table with one-, two- and three-key entries padded as the loader steps them) parses back to every
field written; a made-up Billboard body (alpha / UV offset tracks with samples, the rest absent or single) gives its
tracks in data order; the blend presets for NUD dst 0 / 146 / 177; the three-key curve (k0 at age 0, k1 at the middle
time, k2 at the end, a middle time of 0) and the fade factor.

Real (--ecmn FILE: ASBR's data/effect/ecmn.xfbin, only read): ecmn_stand_start00's records as docs/asbr-particle-code.md
lists them (the ring's life 12, scale keys 2 / 2.2 / 2.4 with the middle at 0.477, colour middle 0.545, its mesh's
half extent 64.28 cm, opaque; the glow's additive blend and fade-out 0.3; the black lines' 40 a second from 33 to
216 ms; the ring's billboard V offset 0 -> -0.75 over 11 samples), and every Particle / Billboard chunk in the file
fills its size exactly with the layout read (58 and 125 in ecmn).

  python3 -I tools/asbr_eff_info_test.py [--ecmn ecmn.xfbin]
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import asbr_eff_info as A  # noqa: E402

FAILS = []


def check(cond, what):
    if not cond:
        FAILS.append(what)
        print('FAIL', what)


def close(a, b, tol=1e-5):
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


def make_record(index, **f):
    """a 0xD0 file record: the 0x10 head, then S with the given fields (the rest 0)"""
    d = bytearray(A.PARTICLE_RECORD)
    struct.pack_into('>4I', d, 0, 0, index, 0, 0)
    for off, fmt, name in A.S_FIELDS:
        if name in f:
            v = f[name]
            struct.pack_into('>' + fmt, d, 0x10 + off, *(v if isinstance(v, (list, tuple)) else [v]))
    return bytes(d)


def make_particle():
    r1 = make_record(1, emission=1, shape=2, velocity_mode=2, rotation_mode=1, fps_byte=0x1E, flags=2, field_mask=1,
                     duration=-1, count=1.0, radius=0.0, radius_random=0.13, life=12, scale0=[2, 2, 1],
                     scale_random=[0, 0, 0.5], scale1=[2.2, 2.2, 2], scale2=[2.4, 2.4, 4], scale_mid=0.477,
                     colour0=[1, 1, 1, 1], colour1=[0.918, 0.875, 0.705, 1], colour2=[0.749, 0.728, 0.162, 1],
                     colour_mid=0.545)
    r2 = make_record(2, emission=0, shape=2, velocity_mode=0, fps_byte=0x1E, flags=3, count=40.0, radius=60.0,
                     life=4, life_random=0.5, speed=20.0, speed_random=0.5, fade_in=0.1, fade_out=0.3,
                     cone_a=0.392699, scale0=[0.2, 1, 1], scale1=[0.25, 1.5, 2], scale2=[0.3, 2, 4], scale_mid=0.25,
                     colour0=[0, 0, 0, 1], colour1=[0, 0, 0, 1], colour2=[0, 0, 0, 0], colour_mid=0.75)
    t1 = r1 + r2
    t2 = struct.pack('>8I', 1, 1, 0, 0, 0x1234, 0, 0, 5) + struct.pack('>8I', 2, 2, 0, 0, 0x5678, 0, 0, 2)
    node = lambda rec: struct.pack('>14I', 7, rec, 0, 0, 0, 0xBF800000, 0, 1, 1, 0, 0, 0, 8, 0)  # noqa: E731
    t3 = node(1) + node(2) + node(2)     # more nodes than records, as 4hws01_eff_division01 has
    # emission: record 1 one key (2 words), record 2 three keys (4 words, no pad); then a pad word
    t5 = struct.pack('>2I', 1, 0x80000021) + struct.pack('>4I', 3, 0x80000021, 0xD8, 0x80000100) + b'\0' * 4
    head = b''.join(struct.pack('>IHH', w, n, b) for w, n, b in
                    ((0x28, 2, len(t1)), (0, 2, len(t2)), (0, 3, len(t3)), (0, 0, 0), (0, 2, len(t5))))
    return head + t1 + t2 + t3 + t5


def unit():
    d = make_particle()
    p = A.parse_particle(d)
    r1, r2 = p['records']
    check(r1['index'] == 1 and r2['index'] == 2, 'record indices')
    check(r1['emission'] == 1 and r2['emission'] == 0, 'emission type (burst / rate)')
    check(r1['life'] == 12 and r1['duration'] == -1 and r1['fps'] == 30, 'life / duration / fps')
    check(close(r1['scale_mid'], 0.477) and close(r1['colour_mid'], 0.545), 'middle times')
    check(close(r1['scale1'], [2.2, 2.2, 2]) and close(r1['scale_random'], [0, 0, 0.5]), 'scale keys')
    check(close(r1['colour2'], [0.749, 0.728, 0.162, 1]), 'colour key 2')
    check(close(r2['count'], 40) and close(r2['radius'], 60) and close(r2['speed'], 20) and
          close(r2['life_random'], 0.5) and close(r2['fade_out'], 0.3) and close(r2['cone_a'], 0.392699),
          'rate emitter fields')
    check([e['piece_type'] for e in p['pieces']] == [5, 2] and p['pieces'][1]['ref'] == 2, 'piece table')
    check(len(p['nodes']) == 3 and p['nodes'][2]['coord_ref'] == 7 and p['nodes'][2]['clump_ref'] == 8, 'node table')
    e1, e2 = p['emission']
    check(len(e1) == 1 and e1[0]['start'] and e1[0]['ms'] == 33, 'emission keys, one key')
    check([(k['start'], k['ms']) for k in e2] == [(True, 33), (False, 216), (True, 256)], 'emission keys, three keys')

    # a two-key entry is padded to 4 words: the next record's entry starts after the pad
    t5 = struct.pack('>4I', 2, 0x80000000, 0x10A, 0x004A2E60) + struct.pack('>2I', 1, 0x80000021)
    t1 = make_record(1, life=1) + make_record(2, life=1)
    head = b''.join(struct.pack('>IHH', w, n, b) for w, n, b in
                    ((0x28, 2, len(t1)), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 2, len(t5))))
    p = A.parse_particle(head + t1 + t5)
    check([[k['ms'] for k in e] for e in p['emission']] == [[0, 266], [33]], 'emission padding after two keys')

    # billboard: flags give D (alpha) and E (UV offset) 3 samples, F (UV scale) one, the rest none
    count = 3
    flags = (2 << 7) | (2 << 9) | (1 << 11)
    body = struct.pack('>IIHHI', 1, flags, count, 0, 50)
    body += struct.pack('>3f', 1.0, 0.5, 0.0)                       # D
    body += struct.pack('>6f', 0, 0, 0, -0.075, 0, -0.15)          # E
    body += struct.pack('>2f', 2.0, 0.25)                          # F
    bb = A.parse_billboard(body)
    check(bb['used_bytes'] == len(body), 'billboard size from its flags')
    check(close(bb['tracks']['D']['samples'], [1.0, 0.5, 0.0]), 'billboard alpha track')
    check(close(bb['tracks']['E']['samples'], [[0, 0], [0, -0.075], [0, -0.15]]), 'billboard UV offset track')
    check(close(bb['tracks']['F']['samples'], [[2.0, 0.25]]), 'billboard single sample')
    check(not bb['tracks']['A']['samples'] and not bb['tracks']['M']['samples'], 'absent tracks')
    check(bb['ticks_per_sample'] == 50 and close(bb['game_frames_per_sample'], 2.0), 'a sample every 2 Smash frames')

    b0, b146, b177 = A.nud_blend(0), A.nud_blend(146), A.nud_blend(177)
    check(b0['colour'] == 'ONE ADD ZERO' and b0['colour_name'] == 'opaque', 'dst 0 opaque')
    check(b146['colour'] == 'SRC_ALPHA ADD ONE' and b146['colour_name'] == 'additive' and
          b146['alpha'] == 'ZERO ADD ONE', 'dst 146 additive, destination alpha kept')
    check(b177['colour'] == 'SRC_ALPHA ADD INV_SRC_ALPHA' and b177['alpha'] == 'ONE ADD INV_SRC_ALPHA',
          'dst 177 alpha blend')

    k0, k1, k2 = [0, 0], [1, 2], [3, 0]
    check(close(list(A.key_at(k0, k1, k2, 0.25, 0.0)), k0), 'curve: k0 at age 0')
    check(close(list(A.key_at(k0, k1, k2, 0.25, 0.25)), k1), 'curve: k1 at the middle time')
    check(close(list(A.key_at(k0, k1, k2, 0.25, 0.625)), [2, 1]), 'curve: halfway from k1 to k2')
    check(close(list(A.key_at(k0, k1, k2, 0.25, 1.0)), k2), 'curve: k2 at the end')
    check(close(list(A.key_at(k0, k1, k2, 0.0, 0.5)), [2, 1]), 'curve: middle time 0 runs k1 -> k2')
    check(close(A.fade_at(0.1, 0.3, 0.05), 0.5) and close(A.fade_at(0.1, 0.3, 0.5), 1.0) and
          close(A.fade_at(0.1, 0.3, 0.85), 0.5), 'fade in / out')


def real(path):
    import xfbin as X
    xf = X.load(path)
    c = next(c for c in xf.chunks if c.type == 'nuccChunkParticle' and c.name == 'ecmn_stand_start00')
    o = A.particle_info(c)
    ring, glow, _shock, flame, _dist, lines = o['records']
    check(ring['piece'] == 'ecmn_bd_hitsimblering20f_00' and ring['life'] == 12, 'ring piece / life')
    check(close(ring['scale0'][:2], [2, 2]) and close(ring['scale2'][:2], [2.4, 2.4]) and
          close(ring['scale_mid'], 0.477108, 1e-4) and close(ring['colour_mid'], 0.545057, 1e-4), 'ring keys')
    m = ring['billboard']['mesh']
    check(close(m['half_cm'], [64.28, 64.28], 0.01) and m['materials'][0]['blend']['colour_name'] == 'opaque',
          'ring mesh and blend')
    uv = ring['billboard']['tracks']['E']['samples']
    check(len(uv) == 11 and close(uv[-1], [0, -0.75], 1e-4), 'ring UV scroll')
    check(glow['billboard']['mesh']['materials'][0]['blend']['colour_name'] == 'additive' and
          close(glow['fade_out'], 0.3), 'glow blend / fade')
    check(flame['count'] == 4 and close(flame['life_random'], 1.0) and flame['rotation_mode'] == 1, 'flame')
    check(lines['emission'] == 0 and close(lines['count'], 40) and
          [(k['start'], k['ms']) for k in lines['emission_keys']] == [(True, 33), (False, 216)], 'black lines')
    # every Particle and Billboard chunk of the file fills its size exactly with the layout read
    for c in xf.chunks:
        if c.type == 'nuccChunkParticle' and c.data:
            p = A.parse_particle(c.data)
            g = p['groups']
            check(0x28 + sum(x['bytes'] for x in g) == len(c.data) and len(p['emission']) == len(p['records']) and
                  g[0]['bytes'] == A.PARTICLE_RECORD * g[0]['count'] and g[1]['bytes'] == 0x20 * g[1]['count'] and
                  g[2]['bytes'] == 0x38 * g[2]['count'], 'particle layout: %s' % c.name)
        elif c.type == 'nuccChunkBillboard' and c.data:
            check(A.parse_billboard(c.data)['used_bytes'] == len(c.data), 'billboard layout: %s' % c.name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ecmn', help="ASBR's data/effect/ecmn.xfbin (only read)")
    a = ap.parse_args()
    unit()
    if a.ecmn:
        real(a.ecmn)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
