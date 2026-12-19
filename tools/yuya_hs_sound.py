#!/usr/bin/env python3
"""Highway Star's (weapon tico) sound scripts: no status-bound loop, no Luma swing sound from the hidden Stand.

  python3 -I tools/yuya_hs_sound.py TICO_SOUND_BIN MOTION_MTABLE OUT_SOUND_BIN [--check]

The report (2026-12-19): "Neutral special causes an infinitely whirling Luma sound." Highway Star is Rosalina's Luma
article with every status pinned to one MSC idle (weapons/tico.c yy_register: yy_pre / yy_main / yy_end on all 0x32
statuses): his status never changes, only his motion. The Stand-off neutral's low release carries its footprints on
his motion 0xB (Luma's Attack100, tico.c yy_fp_neutral), whose sound script (Rosalina's, kept) starts Luma's rapid
jab loop snd_se_Chico_Attack100 (0x04A4004B: soundlabeltable row 0x4A4 = bank 2043, label 0x4B -> tone 0x65) with
Transient_Sound_Effect, which is PLAY_STATUS: a sound the game stops when the status ends. His never ends, so the loop
plays on for good (Cemu log S4YR2 "mot mot=B" + "snd id=4A4004B sm=<his SoundModule>", nothing ever stops it), through
a Training Reset too (the reset restarts his status bookkeeping in place, the loop is left playing).

What this writes (every other script byte for byte as it was):
- every Transient_Sound_Effect taken out of every tico script (Attack100's 0x4A4004B, Attack100End's 0x4A4004A,
  SpecialNFly's 0x17D): none of them can ever be stopped on Highway Star;
- every sound command taken out of the motions Highway Star plays only while hidden, as the Stand-off moves' carriers
  (CARRIERS: Attack12 / Attack13 / Attack100 the neutral's up / forward / low, AttackAirB the side / down special's
  runner): a Luma swing (0x4A40049 / 0x4A4004A) from an invisible Stand; ASBR's footprints make no Luma sound.
--check: exit 1 unless OUT_SOUND_BIN is exactly what this would write (or the input already is).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmd  # noqa: E402

TRANSIENT = 0xFB98EE28                      # Transient_Sound_Effect (PLAY_STATUS)
SOUNDS = {0xE5751F0A, 0xCDBF3106, 0xE022FE8A, 0xF7016A91, TRANSIENT}   # Sound_Effect, 2, 3, 4, Transient
CARRIERS = {0x9: 'attack12', 0xA: 'attack13', 0xB: 'attack100', 0x10: 'attackairb'}


def motions(mtable):
    d = open(mtable, 'rb').read()
    return [struct.unpack('>I', d[i:i + 4])[0] for i in range(0, len(d), 4)]


def fix(f, crcs):
    """f (ACMDFile) edited in place; [(motion or None, crc, removed command text)]"""
    carrier = {}
    for m, name in CARRIERS.items():
        assert crcs[m] == acmd.crc(name), 'motion 0x%X is not %s in this motion.mtable' % (m, name)
        carrier[crcs[m]] = m
    index = {c: i for i, c in enumerate(crcs)}
    log = []
    for h in sorted(f.scripts):
        keep = []
        for c in f.scripts[h]:
            if c.ident == TRANSIENT or (h in carrier and c.ident in SOUNDS):
                log.append((index.get(h), h, str(c)))
                continue
            keep.append(c)
        f.scripts[h] = keep
    return log


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 3:
        sys.exit(__doc__)
    src, mt, out = a
    f = acmd.ACMDFile.load(src)
    log = fix(f, motions(mt))
    data = f.encode()
    if '--check' in sys.argv:
        ok = open(out, 'rb').read() == data
        print('%s: %s' % (out, 'as written' if ok else 'DIFFERS'))
        sys.exit(0 if ok else 1)
    open(out, 'wb').write(data)
    for m, h, t in log:
        print('motion %s (0x%08X): %s removed' % ('-' if m is None else '0x%X' % m, h, t))
    print('%d commands removed, %d bytes' % (len(log), len(data)))


if __name__ == '__main__':
    main()
