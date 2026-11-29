#!/usr/bin/env python3
"""Cementoss's sounds and voice (fighters/cementoss/README.md "v2: sounds"): his own banks (snd_se_Cementoss /
snd_vc_Cementoss, ids 46224 / 46225 from v1: they alias Mario's soundlabeltable rows 2 / 94, so the game plays a tone
by Mario's label) with the tones swapped for MHUR's own audio where a matching cue exists (the asset library's decoded
SeCh101 / VoCh101 wavs). The swap is by tone index (ultimate_sound.bank replace=): the labels, the bank ids, the tone
order and Mario's volumes stay; only the audio changes. Tones without an MHUR match keep Mario's audio (listed by
--list).

  python3 tools/cementoss_sound.py SOUND_DIR ASSETS OUT_DIR [--list]

SOUND_DIR: his installed fighter/cementoss/sound (v1's banks); ASSETS: the MHUR asset library (.../cem2/assets).

The specials (whose ACMD is emptied in v2: fighters/cementoss/cementoss.c plays them from MSC) use Mario's special
tones, labels row 2 (SE id 0x0002LLLL) and row 94 (voice 0x005ELLLL): SE_* / VC_* below, the same numbers as
cementoss.c's CEM_SE_* / CEM_VC_*.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'mscdec'))
import fighter_own_bank as FB  # noqa: E402
import minecraft_music as mm  # noqa: E402
import minecraft_sound as ms  # noqa: E402
import ultimate_sound as US  # noqa: E402

SE = 'Character/Ch101/Sound/SeCh101/SeCh101_%s.wav'
VO = 'L10N/en/Character/Ch101/Sound/VoCh101/VoCh101_%s.wav'
CMC = 'L10N/en/Character/Ch101/Sound/VoCh101Cmc/VoCh101_%s.wav'
OUT = 'L10N/en/Character/Ch101/Sound/VoCh101Out/VoCh101Out_%s.wav'

# SE tone (Mario's name) -> (MHUR wav, longest seconds kept (faded out over the last 0.15 s), or None)
SE_MAP = {
    'swing_s': (SE % 'Attack1', None), 'swing_m': (SE % 'Attack1', None),
    'swing_l': (SE % 'AttackKillWhoosh', None), 'swing_ll': (SE % 'AttackKillWhoosh', None),
    'AttackDash': (SE % 'Attack1', None),
    'AttackAir_L01': (SE % 'Attack1', None), 'AttackAir_L02': (SE % 'AttackKillWhoosh', None),
    # the specials (MSC plays them: cementoss.c CEM_SE_*)
    'Special_N01': (SE % 'AttackUnique1Shot', 1.6),       # alpha: the cement ball fired   label 0x36
    'Special_N02': (SE % 'AttackUnique1Wall_0', None),    # alpha: the pillar rises         label 0x37
    'Special_S01': (SE % 'AttackUnique1Wall_1', None),    # beta: the wall starts          label 0x3B
    'Special_S02': (SE % 'AttackUnique1Shotb', 1.2),      # beta: the dive                 label 0x3C
    'Special_S03': (SE % 'AttackUnique1WallCrash_0', None),  # beta: the wall's end slam   label 0x3D
    'Special_L01': (SE % 'AttackUnique3Charge', None),    # gamma: the hold                 label 0x31
    'Special_L02': (SE % 'AttackUnique3Shot2', 1.6),      # gamma: the ball flung           label 0x32
    'Special_L03': (SE % 'AttackUnique1Wall_2', None),    # gamma: the slab spreads         label 0x33
}
SE_LABEL = {'Special_N01': 0x36, 'Special_N02': 0x37, 'Special_S01': 0x3B, 'Special_S02': 0x3C,
            'Special_S03': 0x3D, 'Special_L01': 0x31, 'Special_L02': 0x32, 'Special_L03': 0x33}

EFFORT = ['Attack1_0', 'Attack1_1', 'Attack1_2', 'AttackAir1_0', 'AttackAir1_1', 'AttackAir1_2', 'AttackS_0',
          'AttackS_1', 'AttackS_2', 'AttackM_0', 'AttackM_1', 'AttackM_2', 'AttackL_0', 'AttackL_1', 'AttackL_2',
          'AttackL2_0', 'AttackL2_1', 'AttackL2_2', 'AttackCharge_0', 'AttackCharge_1']
VC_MAP = {
    'Appeal01': CMC % 'Emotion000', 'Appeal02': CMC % 'Emotion001', 'Appeal03': CMC % 'Emotion002',
    'Attack01': VO % 'Attack1_0', 'Attack02': VO % 'Attack1_1', 'Attack03': VO % 'AttackS_0',
    'Attack04': VO % 'AttackM_0', 'Attack05': VO % 'AttackL_0', 'Attack06': VO % 'AttackL2_0',
    'Attack07': VO % 'AttackCharge_0',
    'CliffCatch': VO % 'Climb_0', 'Damage_hoshikie': VO % 'DamageDead', 'Damage02': VO % 'DamageMedium_0',
    'DamageFly01': VO % 'DamageBlowOff_0', 'DamageFly02': VO % 'DamageHard_0',
    'FuraFura': VO % 'DamageSurprise_0', 'FuraSleep': VO % 'DamageKnockDown_0', 'HeavyGet': VO % 'ItemGet_0',
    'MissFoot01': VO % 'DamageHard_2', 'MissFoot02': VO % 'DamageDead', 'Ottotto': VO % 'DamageSurprise_1',
    'Passive': VO % 'Recover', 'SwimUp': VO % 'Jump_0',
    'Win01': VO % 'Win', 'Win02': OUT % 'ResultS', 'Win03': OUT % 'ResultA',
    # the specials' lines (MSC plays them: cementoss.c CEM_VC_*; labels 0x2E - 0x31, unused by his ACMD)
    '046': VO % 'AttackUnique1M_0', '047': VO % 'AttackUnique2M_0', '048': VO % 'AttackUnique3M_0',
    '049': VO % 'AttackUniqueAir2M_0',
}
for k, n in enumerate(EFFORT):
    VC_MAP['%03d' % (k + 1)] = VO % n


def pcm_of(path, keep=None):
    x = FB.load_audio(path)
    if keep and len(x) > keep * FB.RATE:
        x = x[:int(keep * FB.RATE)].astype(np.float64)
        fade = int(0.15 * FB.RATE)
        x[-fade:] *= np.linspace(1, 0, fade)
        x = np.round(x).astype(np.int16)
    return x


def swap(path, root, table, exe, log):
    data = open(path, 'rb').read()
    name, bank_id = FB.binf(data)
    prefix = name + '_'
    _s, tones = ms.tones_of(data)
    replace, kept = {}, []
    for i, e in enumerate(tones):
        try:
            full = ms.parse_entry(e)[1]
        except (IndexError, AssertionError):
            continue
        rest = full[len(prefix):] if full.startswith(prefix) else full.split('_', 3)[-1]
        hit = table.get(rest)
        if hit is None:
            kept.append(rest)
            continue
        wav, keep = hit if isinstance(hit, tuple) else (hit, None)
        replace[i] = (FB.idsp_oneshot(exe, pcm_of(os.path.join(root, wav), keep)), None)
        log.append('%s %d %s <- %s' % (name, i, rest, os.path.basename(wav)))
    blob, _first = US.bank(data, prefix, name, bank_id, [], (b'', '', b''), replace)
    return compact(blob), kept


def compact(data):
    """the bank with PACK holding only the audio its tones use (the swapped tones' old audio dropped: the fighter's
    sound memory holds the whole bank)"""
    import struct
    secs = mm.sections(data)
    _s, tones = ms.tones_of(data)
    old = dict(secs)[b'PACK']
    pack, moved, entries = bytearray(), {}, []
    for e in tones:
        try:
            head, nm, rest = ms.parse_entry(e)
        except (IndexError, AssertionError):
            entries.append(bytes(e))
            continue
        off, size = struct.unpack('<II', rest[4:12])
        if (off, size) not in moved:
            pack.extend(b'\0' * (-len(pack) % 0x20))
            moved[off, size] = len(pack)
            pack.extend(old[off:off + size])
        r = bytearray(rest)
        r[4:8] = struct.pack('<I', moved[off, size])
        entries.append(bytes(ms.entry(head, nm, bytes(r))))
    pack.extend(b'\0' * (-len(pack) % 0x20))
    table, body = b'', b''
    base = 4 + 8 * len(entries)
    for e in entries:
        table += struct.pack('<II', base + len(body), len(e))
        body += e
    for s in secs:
        if s[0] == b'TONE':
            s[1] = struct.pack('<I', len(entries)) + table + body
        elif s[0] == b'PACK':
            s[1] = bytes(pack)
    toc = b''.join(struct.pack('<4sI', nm, len(b)) for nm, b in secs)
    out = b'BANKTOC ' + struct.pack('<II', 4 + len(toc), len(secs)) + toc
    out += b''.join(nm + struct.pack('<I', len(b)) + b for nm, b in secs)
    return b'NUS3' + struct.pack('<I', len(out)) + out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 3:
        sys.exit(__doc__)
    src, root, out = args
    os.makedirs(out, exist_ok=True)
    exe = mm.dspenc()
    log = []
    try:
        for fn, table in (('snd_se_Cementoss.nus3bank', SE_MAP), ('snd_vc_Cementoss.nus3bank', VC_MAP)):
            blob, kept = swap(os.path.join(src, fn), root, table, exe, log)
            open(os.path.join(out, fn), 'wb').write(blob)
            print('%s: %d bytes, Mario\'s kept: %s' % (fn, len(blob), ' '.join(kept)))
    finally:
        os.remove(exe)
    if '--list' in sys.argv:
        print('\n'.join(log))


if __name__ == '__main__':
    main()
