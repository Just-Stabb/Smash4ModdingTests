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
    # v2.2: each taunt's own emote line (MHUR's emote animation emNNN with its VoCh101_EmotionNNN: up em002, side em007,
    # down em003)
    'Appeal01': CMC % 'Emotion002', 'Appeal02': CMC % 'Emotion007', 'Appeal03': CMC % 'Emotion003',
    'Attack01': VO % 'Attack1_0', 'Attack02': VO % 'Attack1_1', 'Attack03': VO % 'AttackS_0',
    'Attack04': VO % 'AttackM_0', 'Attack05': VO % 'AttackL_0', 'Attack06': VO % 'AttackL2_0',
    'Attack07': VO % 'AttackCharge_0',
    'CliffCatch': VO % 'Climb_0', 'Damage_hoshikie': VO % 'DamageDead', 'Damage02': VO % 'DamageMedium_0',
    'DamageFly01': VO % 'DamageBlowOff_0', 'DamageFly02': VO % 'DamageHard_0',
    'FuraFura': VO % 'DamageSurprise_0', 'FuraSleep': VO % 'DamageKnockDown_0', 'HeavyGet': VO % 'ItemGet_0',
    'MissFoot01': VO % 'DamageHard_2', 'MissFoot02': VO % 'DamageDead', 'Ottotto': VO % 'DamageSurprise_1',
    'Passive': VO % 'Recover', 'SwimUp': VO % 'Jump_0',
    'Win01': VO % 'Win', 'Win02': OUT % 'ResultS', 'Win03': OUT % 'ResultA',
    # the specials' lines (MSC plays them: cementoss.c cem_vc_*; labels 0x2E - 0x31, unused by his ACMD). v3.2 (the
    # user): MHUR's MAX-level lines, the L set (v2.2 - v3.1: S, v2.4 - v3.1 M_0 here)
    '046': VO % 'AttackUnique1L_0', '047': VO % 'AttackUnique2L_0', '048': VO % 'AttackUnique3L_0',
    '049': VO % 'AttackUniqueAir2L_0',
}
for k, n in enumerate(EFFORT):
    VC_MAP['%03d' % (k + 1)] = VO % n

# v2.2 (the user: "many of the same audio rolls"): MHUR's voice cues pick among their waveforms (VoCh101 cues.json:
# e.g. VoCh101_DamageMedium -> 5, VoCh101_AttackUnique1S -> 3). The variants Mario's tones above don't hold yet are
# appended as tones 51 - 79 (labels 0x36 - 0x52 of Mario's vc row 94 point at tones 51 - 79, which his 51-tone bank
# didn't have), and the voice picks (soundseq: Low_Voice_Clip / the game's own damage / fly / teeter voices) roll among
# each cue's whole pool. MHUR's ACB pick rule (random / no-repeat / in order) isn't in the decoded cue sheets: Smash's
# sequences pick by weight, so each pool is equal weights (MHUR's cues pick at random among their waveforms).
EXTRA = [  # (tone name, wav): appended in this order from tone 51 (label 0x36)
    ('DamageMedium_1', VO % 'DamageMedium_1'), ('DamageMedium_2', VO % 'DamageMedium_2'),
    ('DamageMedium_3', VO % 'DamageMedium_3'), ('DamageMedium_4', VO % 'DamageMedium_4'),
    ('DamageBlowOff_1', VO % 'DamageBlowOff_1'), ('DamageBlowOff_2', VO % 'DamageBlowOff_2'),
    ('DamageHard_1', VO % 'DamageHard_1'), ('DamageHard_3', VO % 'DamageHard_3'), ('DamageHard_4', VO % 'DamageHard_4'),
    ('DamageSurprise_2', VO % 'DamageSurprise_2'),
    # v3.2 (the user: MAX-level lines): each skill's L set (its L_0 on 046 - 049), the air sets of alpha (Air1) and
    # gamma (Air3), and the up special's support callout (labels 0x40 - 0x4E; v2.2 - v3.1 held the S and M sets here)
    ('Unique1L_1', VO % 'AttackUnique1L_1'), ('Unique1L_2', VO % 'AttackUnique1L_2'),
    ('Unique2L_1', VO % 'AttackUnique2L_1'), ('Unique2L_2', VO % 'AttackUnique2L_2'),
    ('Unique3L_1', VO % 'AttackUnique3L_1'), ('Unique3L_2', VO % 'AttackUnique3L_2'),
    ('UniqueAir2L_1', VO % 'AttackUniqueAir2L_1'), ('UniqueAir2L_2', VO % 'AttackUniqueAir2L_2'),
    ('UniqueAir1L_0', VO % 'AttackUniqueAir1L_0'), ('UniqueAir1L_1', VO % 'AttackUniqueAir1L_1'),
    ('UniqueAir1L_2', VO % 'AttackUniqueAir1L_2'),
    ('UniqueAir3L_0', VO % 'AttackUniqueAir3L_0'), ('UniqueAir3L_1', VO % 'AttackUniqueAir3L_1'),
    ('UniqueAir3L_2', VO % 'AttackUniqueAir3L_2'),
    # v3.3 (the user: "Use a pool of low level voicelines"): the up special (the stairs' start) says one of MHUR's
    # LOW-level skill lines (the S sets) at random. Mario's voice row has labels up to 0x52 only, so five of them (one a
    # cue: 0x4E - 0x52); v3.2's SpAction2toH (0x4E) gone
    ('Up_Unique1S_0', VO % 'AttackUnique1S_0'), ('Up_Unique2S_0', VO % 'AttackUnique2S_0'),
    ('Up_Unique3S_0', VO % 'AttackUnique3S_0'), ('Up_UniqueAir1S_0', VO % 'AttackUniqueAir1S_0'),
    ('Up_UniqueAir3S_0', VO % 'AttackUniqueAir3S_0'),
]
FIRST_EXTRA_LABEL = 0x36
TAUNT_SEQ = 11                   # sequences 11 - 13: AppealHi / S / Lw (0x8000000B - D)


def vlabel(name):
    """a voice's label (0x005ELLLL) by its tone name: Mario's tone index, or an EXTRA one's"""
    names = list(VC_ORDER)
    if name in names:
        return 0x5E0000 + names.index(name)
    return 0x5E0000 + FIRST_EXTRA_LABEL + [n for n, _w in EXTRA].index(name)


VC_ORDER = ['Appeal01', 'Appeal02', 'Appeal03', 'Attack01', 'Attack02', 'Attack03', 'Attack04', 'Attack05', 'Attack06',
            'Attack07', 'CliffCatch', 'Damage_hoshikie', 'Damage02', 'DamageFly01', 'DamageFly02', 'FuraFura',
            'FuraSleep', 'HeavyGet', 'MissFoot01', 'MissFoot02', 'Ottotto', 'Passive', 'SwimUp', 'Win01', 'Win02',
            'Win03'] + ['%03d' % k for k in range(1, 21)] + ['046', '047', '048', '049', 'Mario']
# the voice pools (MHUR cue -> its waveforms as tones), equal weights, and how often anything is said (Mario's own
# sequences' "none" share kept: the game rolls these on every hit / attack)
POOLS = {
    6: (['Ottotto', 'FuraFura', 'DamageSurprise_2'], 20),                             # teeter: DamageSurprise_0-2
    7: (['001', '002', '003', '007', '008', '009', '010', '011', '012'], 80),          # attacks: Attack1 / S / M _0-2
    8: (['013', '014', '015', '016', '017', '018'], 70),                               # strong: AttackL / L2 _0-2
    9: (['Damage02', 'DamageMedium_1', 'DamageMedium_2', 'DamageMedium_3', 'DamageMedium_4'], 80),  # DamageMedium_0-4
    10: (['DamageFly01', 'DamageBlowOff_1', 'DamageBlowOff_2', 'DamageFly02', 'DamageHard_1', 'MissFoot01',
          'DamageHard_3', 'DamageHard_4'], 100),                                       # BlowOff_0-2 + Hard_0-4
}
# the skills' lines from MSC (cementoss.c cem_vc_*: one of the three at random, never the last one again, MSC randi):
# v3.2 MHUR's AttackUnique<N>L on the ground, AttackUniqueAir<N>L in the air; the up special's one line (cem_vc_u)
SKILL_POOLS = {'a': ['046', 'Unique1L_1', 'Unique1L_2'], 'b': ['047', 'Unique2L_1', 'Unique2L_2'],
               'g': ['048', 'Unique3L_1', 'Unique3L_2'], 'a_air': ['UniqueAir1L_0', 'UniqueAir1L_1', 'UniqueAir1L_2'],
               'b_air': ['049', 'UniqueAir2L_1', 'UniqueAir2L_2'],
               'g_air': ['UniqueAir3L_0', 'UniqueAir3L_1', 'UniqueAir3L_2'],
               'u': ['Up_Unique1S_0', 'Up_Unique2S_0', 'Up_Unique3S_0', 'Up_UniqueAir1S_0', 'Up_UniqueAir3S_0']}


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
    sounds = []
    if 'vc' in name:
        for nm, wav in EXTRA:
            sounds.append((nm, FB.idsp_oneshot(exe, pcm_of(os.path.join(root, wav))), None))
            log.append('%s %d (label 0x%X) %s <- %s (added)' % (name, len(tones) + len(sounds) - 1,
                                                                 0x5E0000 + FIRST_EXTRA_LABEL + len(sounds) - 1, nm,
                                                                 os.path.basename(wav)))
    tmpl = US.template_tone(data) if sounds else (b'', '', b'')
    blob, _first = US.bank(data, prefix, name, bank_id, sounds, tmpl, replace)
    return compact(blob), kept


def sequences(sqb_in, sqb_out):
    """his soundseq with MHUR's pools (POOLS) in Mario's voice picks"""
    import struct
    sid, seqs = US.s4_sqb(open(sqb_in, 'rb').read())
    first = next(x for x in seqs if x)
    seq_const = struct.unpack('<H', first[6:8])[0]
    choice_const = struct.unpack('<H', first[8 + 14:8 + 16])[0]
    for i, (pool, say) in POOLS.items():
        w = say // len(pool)
        picks = [(vlabel(n), w) for n in pool]
        picks.append((-1, 100 - w * len(pool)))
        seqs[i] = US.s4_sequence(picks, seq_const, choice_const)
    # the taunts' lines as voice picks of their own (0x8000000B - D: Low_Voice_Clip, on the voice channel, and not
    # stopped by the status ending: a taunt cancelled keeps its line; tools/cementoss_build.py v2scripts)
    while len(seqs) < TAUNT_SEQ:
        seqs.append(None)
    seqs[TAUNT_SEQ:TAUNT_SEQ + 3] = [US.s4_sequence([(vlabel(n), 100)], seq_const, choice_const)
                                     for n in ('Appeal01', 'Appeal02', 'Appeal03')]
    open(sqb_out, 'wb').write(US.s4_sqb_data(sid, seqs))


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
    sequences(os.path.join(src, 'soundseq_Cementoss.sqb'), os.path.join(out, 'soundseq_Cementoss.sqb'))
    if '--list' in sys.argv:
        print('\n'.join(log))
        for k, pool in SKILL_POOLS.items():
            print('cem_vc_%s: %s' % (k, ' '.join('0x%X' % (vlabel(n) & 0xFFFF) for n in pool)))


if __name__ == '__main__':
    main()
