#!/usr/bin/env python3
"""Yuya's sound effects from JoJo's All-Star Battle R (fighters/yuya/README.md "ASBR sound effects").

  python3 -I tools/yuya_asbr_sound.py build BATTLE_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT [--previews DIR]
  python3 -I tools/yuya_asbr_sound.py check BATTLE_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT

BATTLE_XFBIN: ASBR's sound_cpk/PC/battle.xfbin (its common battle SE bank, read as data only). FIGHTER_DIR: fighter/yuya
as installed before this step (its sound/snd_se_Yuya.nus3bank, script/animcmd/body and weapon/tico sound.bin +
motion.mtable). SOUNDLABELTABLE: sound/config/soundlabeltable.bin as installed (not changed). Writes OUT/fighter/yuya/
sound/snd_se_Yuya.nus3bank, OUT/.../body/sound.bin and OUT/.../weapon/tico/sound.bin; `check` rebuilds into a
temporary directory and exits 1 unless OUT holds exactly that (and the rules below hold).

Sound effects only. ASBR keeps a fighter's voice apart: its player bank (4fgm01_pl.xfbin, PL_4fgm01: S_PL_atk*,
skill_*, styleOn / Off, hha, dmg, dead ...; Highway Star's S_STA_atk*) is spoken lines (pitched, syllables: voiced runs
split by fricatives), which its sound event tables pair with each move's SE. Those are left out; Yuya's voice bank and
voice clips are unchanged.

Where each sound and frame comes from (README has the table):
- ASBR's sound event tables (4fgm01_ev.xfbin / 4hws01_ev.xfbin, player/4fgm01_ev.bin: 202-byte records, the strings
  obfuscated ~(c ^ "sndev.xfbin"[j % 11]) then each 4 bytes reversed): SE name, anm frame (u16 +0x2C, 30 fps), anm,
  event PL_ANM_*. EV below. The event names the clip (its entry): a slot whose yuya_motions.json entry is that event
  takes the sound at the event's frame through the slot's baked rates (game frame = sum of anm frames x 2 / rate).
- The skill objects (data/spc 4fgm_skl_*.xml, <SoundEffect>): the side special's bullet S_6jln_string3 when sent
  (yy_fs_spawn_f(), motion frame 23), the neutral's release bullets S_std_swing03 (spawned at anm 2), the down
  special's runner S_4fgm_walk (repeat 0, interval 10 ticks of 2 game frames: tico.c yy_fd_walk, MSC).
- The Stand's toggle: S_std_appear / S_std_disappear (ASBR's common Stand sounds by name; std_appear is what his entry
  event plays when Highway Star appears): yuya.c yy_snd_stand (MSC).
- Guessed (GUESS rows): the moves that are not ASBR's (the borrowed ones) and the Stand-on dash attack (ASBR's event has
  only a voice line): an ASBR swing of the matching weight on the frame of the common swing they had.
- The smash attacks take their swing on the charge's release (the frame their hold sound stops), not ASBR's frame 1:
  ASBR has no charge.

Highway Star's sounds are on Yuya's StandOn body scripts (as the borrowed moves' are): Highway Star's motion follow can
skip a restart of his script (tico.c yy_follow sets only the frame when the motion is the same), and his status is
pinned (no PLAY_STATUS sound may go on him: README "The endless whirl"). His tico sound.bin only loses Luma's swings on
his Stand-on motions (LUMA_SWINGS); nothing is added there.

The bank: 17 of Rosalina's silent 0.02 s placeholder tones (smash_H02 - S05, Special_H02 - L05, Special_S03 / S05,
swing_ll, Wait1 - 3: nothing of hers plays them) get the ASBR sounds in place (lucario_spiritbomb_sound's swap): the
labels, the bank id, the tone order and the soundlabeltable stay. Each sound: decoded (tools/g7221, vgmstream's
G.722.1 Annex C decoder, built here with cc), mono, peak -0.5 dBFS, its tone volume = TARGET - its loudness (the RMS of
the 50 ms windows over a tenth of the loudest: lucario_spiritbomb_sound.loudness), TARGET matched to Rosalina's tones of
the same use measured the same way (loudness + volume: swing_s / m -20.6 / -20.1, swing_l -18.0, Escape -19.3,
smash_* -13.0 / -16.8 / -15.1, Special_S01 / S02 -21.5 / -21.1, Special_L01 -20.0, Appear01 -21.8).
"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import acmd  # noqa: E402

RATE = 48000
ROW = 0x4A4                                 # soundlabeltable row of his se ids (Rosalina's; bank 46288 aliased to it)
PLACEHOLDER_MAX = 0.05                      # s: a replaced tone must be a silent placeholder this short

# ASBR battle bank tone (its in-bank name) -> (label of row 0x4A4, Rosalina's placeholder there, target dB)
TONES = {
    'S_swing01': (0x16, 'smash_H02', -20.5),        # light swing (swing_s / swing_m: -20.6 / -20.1)
    'S_swing02': (0x17, 'smash_H03', -20.5),
    'S_swing04': (0x18, 'smash_H04', -20.5),
    'S_swing06': (0x19, 'smash_H05', -18.0),        # heavy swing (swing_l -18.0)
    'S_swing10': (0x1B, 'smash_L02', -19.5),        # dodge / tech whoosh (Escape -19.3)
    'S_2jsp_swing3': (0x1C, 'smash_L03', -16.5),    # forward smash (smash_S01 / H01 / L01 -13.0 / -16.8 / -15.1)
    'S_std_swing01': (0x1D, 'smash_L04', -19.0),    # Highway Star's swings: as Yuya's, by weight
    'S_std_swing03': (0x1E, 'smash_L05', -18.0),
    'S_std_swing04': (0x20, 'smash_S02', -20.5),
    'S_std_swing05': (0x21, 'smash_S03', -18.0),
    'S_6jln_string3': (0x22, 'smash_S04', -19.0),   # specials (Special_S01 / S02 / L01 -21.5 / -21.1 / -20.0)
    'S_6elm_swing': (0x23, 'smash_S05', -19.0),
    'S_change': (0x25, 'Special_H02', -18.0),       # S_4fgm_change (sndcmnparam battle.bin's name list)
    'S_energy': (0x26, 'Special_H03', -19.0),       # S_4fgm_energy
    'S_walk': (0x27, 'Special_H04', -24.0),         # S_4fgm_walk: repeated while the runner runs, kept low
    'S_std_appear': (0x28, 'Special_H05', -20.0),   # Stand on (Appear01 -21.8)
    'S_std_disappear': (0x2A, 'Special_L02', -20.0),  # Stand off
}
SND = {n.split('S_', 1)[1]: (ROW << 16) | lab for n, (lab, _p, _t) in TONES.items()}
# the ids yuya.c / tico.c play (must match SND)
MSC_IDS = {'std_appear': 0x4A40028, 'std_disappear': 0x4A4002A, 'walk': 0x4A40027}

SWING_L, SWING_H, GRAB = 0x6E, 0x6F, 0x6C   # se_common swing_05 / 06, the common grab whoosh
HOLD = 0x11C                                # the smash charge's hold sound (stopped on the release)


def gf(rates, anm):
    """the game frame of anm frame `anm` through a slot's baked rates [(from anm, rate)] (anm 30 fps, game 60)"""
    t = 0.0
    for k, (a0, r) in enumerate(rates):
        a1 = rates[k + 1][0] if k + 1 < len(rates) else 1e9
        if anm <= a0:
            break
        t += (min(anm, a1) - a0) * 2.0 / r
    return int(t + 0.5)


# slots' baked rates (yuya_motions.json "rates", the slot's clip / entry event)
R_5M = [(0, 2.0), (6, 1.0), (8, 2.0)]                       # Attack11 / 12: atk_5m, ATK_5M
R_2M = [(0, 2.0), (5, 1.5), (7, 2.0)]                       # AttackLw3: atk_2m, ATK_2M
R_8L = [(0, 1.5), (5, 1.0)]                                 # AttackAirN: atk_8l, ATK_8L
R_8H = [(0, 0.5), (4, 1.0)]                                 # AttackAirF: atk_8h, ATK_8H
R_8M = [(0, 1.0), (9, 3.0), (14, 0.5)]                      # AttackAirLw: atk_8m, ATK_8M
R_NAGE = [(0, 2.0), (5, 1.0), (12, 0.5)]                    # Catch / CatchDash / CatchTurn: atk_nage_str
R_AXIS = [(0, 1.0)]                                         # EscapeF / B: bas_axis_*; Passive*: bas_recovery
R_SPA01 = [(0, 2.0), (7, 1.0), (8, 1.1)]                    # SpecialLw / AirLw: spa_01, SPA_01
R_SPA04 = [(0, 0.25), (3, 1.0), (20, 2.0)]                  # SpecialHi: spa_04, SPA_04
R_N_UP = [(0, 0.5), (2, 1.0)]                               # SpecialNChargeStart 0x215: spa_03_01, SPA_05
R_N_FWD = [(0, 0.34), (2, 1.0), (20, 0.5)]                  # SpecialNReturn 0x21D: spa_03_02, SPA_06
R_N_LOW = [(0, 0.5), (2, 1.0), (20, 0.72)]                  # SpecialAirNChargeStart 0x225: spa_03_03, SPA_07
R_HHA = [(0, 1.0), (48, 2.0), (50, 1.0)]                    # Final / FinalAir: hha_01, HHA_01
R_S5L = [(0, 2.0), (3, 1.0), (4, 1.5)]                      # StandOnAttack11: ATK_S_5L
R_S5M = [(0, 1.0), (1, 2.0), (4, 1.0), (5, 2.0), (10, 1.0), (15, 2.0)]   # StandOnAttackS3S: ATK_S_5M
R_S2M = [(0, 2.0), (4, 1.0)]                                # StandOnAttackLw3: ATK_S_2M
R_S8M = [(0, 1.0)]                                          # StandOnAttackAirF: ATK_S_8M
R_S8H = [(0, 1.0)]                                          # StandOnAttackAirLw: ATK_S_8H
R_S8L = [(0, 1.5), (4, 1.0), (18, 0.5), (20, 1.0)]          # StandOnAttackAirN: ATK_S_8L
R_S10 = [(0, 1.25), (10, 1.0), (11, 1.2), (23, 1.0), (24, 1.4)]          # StandOnSpecialS / AirS: SPA_S_10
R_S11 = [(0, 1.19), (14, 1.0), (24, 2.5), (34, 1.67)]       # StandOnSpecialHi / AirHi: SPA_S_11
R_S12 = [(0, 0.8), (9, 1.0), (14, 0.87), (23, 1.0)]         # StandOnSpecialLw / AirLw: SPA_S_12
R_S13 = [(0, 1.15), (16, 1.0), (19, 1.6)]                   # StandOnSpecialN / AirN: SPA_S_13
R_S14 = [(0, 1.0)]                                          # StandOnSpecialNHit: SPA_S_14
R_S16 = [(0, 1.0), (8, 1.5), (16, 1.0)]                     # StandOnAttackDashHit: SPA_S_16

# body sound.bin: script -> [op]: ("play", tone, frame, source), ("drop", sfx), ("swap", old sfx, tone, source)
#   ev: ASBR's sound event (4fgm01_ev / 4hws01_ev, record number), its anm frame through the slot's rates
#   GUESS: no ASBR event for this move (a borrowed move, or a voice-only event)
EV = 'ev'
SKILL = 'skill object'
RELEASE = 'charge release (ASBR f1)'
GUESS = 'GUESS'
N_BULLET = SKILL + ' 4fgm_skl_spa03_bullet_* (spawned at anm 2)'
BODY = {
    # Yuya, Stand off
    'attack11': [('play', 'swing02', gf(R_5M, 1), EV + ' 4fgm01 #9 ATK_5M')],
    'attack12': [('play', 'swing02', gf(R_5M, 1), EV + ' 4fgm01 #9 ATK_5M')],
    'attacklw3': [('play', 'swing02', gf(R_2M, 1), EV + ' 4fgm01 #15 ATK_2M')],
    'attacks4': [('play', '2jsp_swing3', 7, RELEASE + ': ' + EV + ' 4fgm01 #11 ATK_5H')],
    'attacklw4': [('play', 'swing06', 10, RELEASE + ': ' + EV + ' 4fgm01 #17 ATK_2H')],
    'attackairn': [('play', 'swing01', gf(R_8L, 1), EV + ' 4fgm01 #19 ATK_8L')],
    'attackairf': [('play', 'swing06', gf(R_8H, 1), EV + ' 4fgm01 #23 ATK_8H')],
    'attackairlw': [('play', 'swing02', gf(R_8M, 1), EV + ' 4fgm01 #21 ATK_8M')],
    'attacks3': [('swap', SWING_L, 'swing01', GUESS + ' (Little Mac\'s, borrowed): ASBR 2L\'s light swing')],
    'attackhi3': [('swap', SWING_L, 'swing04', GUESS + ' (Bayonetta\'s, borrowed): ASBR 5L\'s light swing')],
    'attackhi4': [('swap', SWING_H, 'swing06', GUESS + ' (Fox\'s, borrowed): ASBR 2H\'s heavy swing')],
    'attackairb': [('swap', SWING_H, 'swing06', GUESS + ' (Donkey Kong\'s, borrowed): ASBR 8H\'s heavy swing')],
    'attackairhi': [('swap', SWING_H, 'swing02', GUESS + ' (Captain Falcon\'s, borrowed): ASBR 8M\'s swing')],
    'catch': [('drop', GRAB), ('play', 'swing01', gf(R_NAGE, 1), EV + ' 4fgm01 #25 ATK_6NAGE_STR')],
    'catchdash': [('drop', GRAB), ('play', 'swing01', gf(R_NAGE, 1), EV + ' 4fgm01 #25 ATK_6NAGE_STR')],
    'catchturn': [('drop', GRAB), ('play', 'swing01', gf(R_NAGE, 1), EV + ' 4fgm01 #29 ATK_4NAGE_STR')],
    'escapef': [('play', 'swing10', gf(R_AXIS, 1), EV + ' 4fgm01 #2 BAS_AXIS_FRONT')],
    'escapeb': [('play', 'swing10', gf(R_AXIS, 1), EV + ' 4fgm01 #3 BAS_AXIS_BACK')],
    'passive': [('play', 'swing10', gf(R_AXIS, 1), EV + ' 4fgm01 #5 BAS_RECOVERY')],
    'passivestandf': [('play', 'swing10', gf(R_AXIS, 1), EV + ' 4fgm01 #5 BAS_RECOVERY')],
    'passivestandb': [('play', 'swing10', gf(R_AXIS, 1), EV + ' 4fgm01 #5 BAS_RECOVERY')],
    'specialhi': [('play', 'std_swing03', gf(R_SPA04, 1), EV + ' 4fgm01 #34 SPA_04')],
    'speciallw': [('play', 'swing02', gf(R_SPA01, 3), EV + ' 4fgm01 #31 SPA_01')],
    'specialairlw': [('play', 'swing02', gf(R_SPA01, 3), EV + ' 4fgm01 #31 SPA_01')],
    'specials': [('play', '6jln_string3', 23, SKILL + ' 4fgm_skl_spa02_bullet (sent on motion frame 23)')],
    'specialairs': [('play', '6jln_string3', 23, SKILL + ' 4fgm_skl_spa02_bullet (sent on motion frame 23)')],
    'specialnchargestart': [('play', 'std_swing03', gf(R_N_UP, 2), N_BULLET)],
    'specialnreturn': [('play', 'std_swing03', gf(R_N_FWD, 2), N_BULLET)],
    'specialairnchargestart': [('play', 'std_swing03', gf(R_N_LOW, 2), N_BULLET)],
    'final': [('play', 'change', gf(R_HHA, 15), EV + ' 4fgm01 #42 HHA_01'),
              ('play', '6elm_swing', gf(R_HHA, 48), EV + ' 4fgm01 #45 HHA_01'),
              ('play', '6jln_string3', gf(R_HHA, 60), EV + ' 4fgm01 #44 HHA_01')],
    'finalair': [('play', 'change', gf(R_HHA, 15), EV + ' 4fgm01 #42 HHA_01'),
                 ('play', '6elm_swing', gf(R_HHA, 48), EV + ' 4fgm01 #45 HHA_01'),
                 ('play', '6jln_string3', gf(R_HHA, 60), EV + ' 4fgm01 #44 HHA_01')],
    # Highway Star (his sounds on Yuya's StandOn scripts)
    'standonattack11': [('play', 'std_swing04', gf(R_S5L, 1), EV + ' 4hws01 #0 ATK_S_5L')],
    'standonattacks3s': [('play', 'std_swing01', gf(R_S5M, 1), EV + ' 4hws01 #2 ATK_S_5M')],
    'standonattacklw3': [('play', 'std_swing01', gf(R_S2M, 1), EV + ' 4hws01 #8 ATK_S_2M')],
    'standonattacks4s': [('play', 'std_swing03', 7, RELEASE + ': ' + EV + ' 4hws01 #4 ATK_S_5H')],
    'standonattacklw4': [('play', 'std_swing03', 10, RELEASE + ': ' + EV + ' 4hws01 #10 ATK_S_2H')],
    'standonattackairf': [('play', 'std_swing01', gf(R_S8M, 1), EV + ' 4hws01 #14 ATK_S_8M'),
                          ('play', 'std_swing04', gf(R_S8M, 10), EV + ' 4hws01 #15 ATK_S_8M')],
    'standonattackairlw': [('play', 'std_swing03', gf(R_S8H, 1), EV + ' 4hws01 #17 ATK_S_8H')],
    'standonattackairn': [('play', 'std_swing04', gf(R_S8L, 1), EV + ' 4hws01 #12 ATK_S_8L')],
    'standonattackairhi': [('swap', SWING_L, 'std_swing04', GUESS + ' (Zero Suit Samus\'s up air, borrowed): '
                                                                    'ASBR S_8L\'s swing')],
    'standonattackdash': [('play', 'std_swing01', 1, GUESS + ': ASBR SPA_S_15 has only a voice line (S_PL_skill_19)')],
    'standonspecials': [('play', '6elm_swing', gf(R_S10, 6), EV + ' 4hws01 #20 SPA_S_10')],
    'standonspecialairs': [('play', '6elm_swing', gf(R_S10, 6), EV + ' 4hws01 #20 SPA_S_10')],
    'standonspecialhi': [('play', 'std_swing05', gf(R_S11, 8), EV + ' 4hws01 #21 SPA_S_11')],
    'standonspecialairhi': [('play', 'std_swing05', gf(R_S11, 8), EV + ' 4hws01 #21 SPA_S_11')],
    'standonspeciallw': [('play', 'swing10', gf(R_S12, 1), EV + ' 4hws01 #22 SPA_S_12'),
                         ('play', 'std_swing03', gf(R_S12, 6), EV + ' 4hws01 #23 SPA_S_12')],
    'standonspecialairlw': [('play', 'swing10', gf(R_S12, 1), EV + ' 4hws01 #22 SPA_S_12'),
                            ('play', 'std_swing03', gf(R_S12, 6), EV + ' 4hws01 #23 SPA_S_12')],
    'standonspecialn': [('play', 'std_swing04', gf(R_S13, 7), EV + ' 4hws01 #25 SPA_S_13')],
    'standonspecialairn': [('play', 'std_swing04', gf(R_S13, 7), EV + ' 4hws01 #25 SPA_S_13')],
    'standonspecialnhit': [('play', 'std_swing03', gf(R_S14, 1), EV + ' 4hws01 #27 SPA_S_14'),
                           ('play', 'energy', gf(R_S14, 26), EV + ' 4hws01 #28 SPA_S_14'),
                           ('play', 'energy', gf(R_S14, 38), EV + ' 4hws01 #29 SPA_S_14'),
                           ('play', 'energy', gf(R_S14, 50), EV + ' 4hws01 #30 SPA_S_14')],
    'standonattackdashhit': [('play', 'change', gf(R_S16, 0), EV + ' 4hws01 #32 SPA_S_16')],
    'standonattackhi3': [('swap', SWING_L, 'std_swing01', GUESS + ' (Peach\'s up tilt, borrowed): ASBR S_5M\'s swing')],
    'standonattackhi4': [('swap', SWING_H, 'std_swing03', GUESS + ' (Ganondorf\'s up smash, borrowed): ASBR S_5H\'s')],
    'standonattackairb': [('swap', SWING_H, 'std_swing03', GUESS + ' (Ganondorf\'s forward air, borrowed): ASBR '
                                                                   'S_8H\'s')],
}
NEW_SCRIPTS = ('final', 'finalair')         # not in his sound.bin before (the motion's slot is in the mtable)

# Highway Star's tico sound.bin: Luma's swings on the motions he plays beside Yuya's StandOn moves (tico.c
# yy_hs_motion), taken out (ASBR's swings play from Yuya's StandOn scripts instead). motion index -> (name, sounds)
LUMA_SWINGS = {
    0x08: ('attack11', (0x4A40048,)), 0x0D: ('attackdash', (0x4A4004A,)), 0x0E: ('attackairn', (0x4A40049, 0x4A4004A)),
    0x0F: ('attackairf', (0x4A4004A,)), 0x12: ('attackairlw', (0x4A4004A,)), 0x13: ('attacks3', (0x4A40049,)),
    0x15: ('attacklw3', (0x4A4004A,)), 0x17: ('attacks4', (0x4A4004E,)), 0x1C: ('attacklw4', (0x4A4004D,)),
    0x62: ('specials', (0x4A40032,)),
}

T_SOUND = {'sound_effect', 'sound_effect2', 'sound_effect3', 'sound_effect4', 'transient_sound_effect'}
T_KEEP = T_SOUND | {'stop_sound_effect', 'low_voice_clip'}
FRAME, WAIT = acmd.BY_NAME['frame'], acmd.BY_NAME['wait']
PLAY = acmd.BY_NAME['sound_effect']


# ---------------------------------------------------------------- ASBR audio

def battle_bank(xfbin_path):
    import xfbin as X
    for c in X.load(xfbin_path).chunks:
        d = c.data
        for skip in (0, 4):
            if d[skip:skip + 4] == b'NUS3':
                return d[skip:]
    raise SystemExit('%s: no nus3bank chunk' % xfbin_path)


def decoder(tmp):
    src = os.path.join(HERE, 'g7221')
    exe = os.path.join(tmp, 'bnsf2pcm')
    subprocess.run(['cc', '-O2', '-o', exe, os.path.join(src, 'bnsf2pcm.c'), os.path.join(src, 'g7221_lib.c'), '-lm'],
                   check=True)
    return exe


def asbr_tones(bank, names, exe, tmp):
    """{name: float mono pcm (48 kHz)} for the tones named"""
    import minecraft_music as mm
    import minecraft_sound as ms
    pack = dict(mm.sections(bank))[b'PACK']
    _s, tones = ms.tones_of(bank)
    out = {}
    for e in tones:
        try:
            _h, nm, rest = ms.parse_entry(e)
        except (IndexError, AssertionError):
            continue
        if nm not in names or nm in out:
            continue
        off, size = struct.unpack('<II', rest[4:12])
        b = pack[off:off + size]
        assert b[:4] == b'BNSF', nm
        src, raw = os.path.join(tmp, 'in.bnsf'), os.path.join(tmp, 'out.s16')
        open(src, 'wb').write(b)
        r = subprocess.run([exe, src, raw], capture_output=True, text=True, check=True)
        rate, ch, _n = map(int, r.stdout.split())
        assert rate == RATE, (nm, rate)
        x = np.fromfile(raw, '<i2').astype(np.float64).reshape(-1, ch).mean(1) / 32768.0
        out[nm] = x
    missing = sorted(set(names) - set(out))
    if missing:
        raise SystemExit('not in the battle bank: %s' % ', '.join(missing))
    return out


def to_pcm(x):
    """peak -0.5 dBFS, int16 (fighter_own_bank.load_audio's level)"""
    x = x * (10 ** (-0.5 / 20) / max(np.abs(x).max(), 1e-9))
    return np.round(x * 32767).clip(-32768, 32767).astype(np.int16)


# ---------------------------------------------------------------- the bank

def build_bank(data, table, sources, exe_dsp, log):
    import cementoss_sound as CS
    import fighter_own_bank as FB
    import lucario_spiritbomb_sound as L
    import ultimate_sound as US
    name, bank_id = FB.binf(data)
    tab = FB.Table(table)
    row_tones = tab.tones(ROW)
    replace = {}
    for nm, (label, placeholder, target) in TONES.items():
        ti = row_tones[label]
        got, _vol, audio = L.tone_audio(data, ti)
        assert got.endswith('_' + placeholder), 'label 0x%X is tone %d %s, not %s' % (label, ti, got, placeholder)
        n = struct.unpack('>I', audio[0x10:0x14])[0]
        assert audio[:4] == b'IDSP' and n <= PLACEHOLDER_MAX * RATE, '%s is not a silent placeholder' % got
        assert sum(1 for t in row_tones if t == ti) == 1, 'tone %d has another label' % ti
        pcm, vol = L.level(to_pcm(sources[nm]), target)
        replace[ti] = (FB.idsp_oneshot(exe_dsp, pcm), vol)
        log.append('bank 0x%07X label 0x%02X tone %3d %-32s <- %-16s %.2f s, loudness %+.1f, volume %+.1f dB' % (
            (ROW << 16) | label, label, ti, got, nm, len(pcm) / RATE, L.loudness(pcm), vol))
    blob, _first = US.bank(data, name + '_', name, bank_id, [], (b'', '', b''), replace)
    return CS.compact(blob)


# ---------------------------------------------------------------- scripts

def timeline(cmds, where):
    """[(frame, command)] and the last timer's frame, from FRAME (absolute) / WAIT (relative) timers"""
    t, ev = 0.0, []
    for c in cmds:
        n = c.name.lower()
        if c.ident == acmd.END:
            continue
        if c.ident == FRAME:
            t = float(c.params[0])
        elif c.ident == WAIT:
            t += float(c.params[0])
        elif n in T_KEEP:
            ev.append((t, c))
        else:
            raise SystemExit('%s: %s is not a timer or sound command: not rewritten' % (where, c.name))
    return ev, t


def emit(ev, end):
    out, cur = [], 0.0
    for t, c in sorted(ev, key=lambda e: e[0]):
        if t != cur:
            out.append(acmd.Command(FRAME, [float(t)]))
            cur = t
        out.append(c)
    if end > cur:
        out.append(acmd.Command(FRAME, [float(end)]))
    out.append(acmd.Command(acmd.END))
    return out


def motions(path):
    d = open(path, 'rb').read()
    return [struct.unpack('>I', d[i:i + 4])[0] for i in range(0, len(d), 4)]


def body_scripts(f, mtable, log):
    for name, ops in BODY.items():
        h = acmd.crc(name)
        assert h in mtable, '%s is not in his body motion.mtable' % name
        if h not in f.scripts:
            assert name in NEW_SCRIPTS, '%s has no sound script' % name
            f.scripts[h] = [acmd.Command(acmd.END)]
        ev, end = timeline(f.scripts[h], name)
        for op in ops:
            if op[0] == 'drop':
                ev = [(t, c) for t, c in ev if not (c.name.lower() in T_KEEP - {'low_voice_clip'} and
                                                    int(c.params[0]) == op[1])]
                log.append('body %-22s drop 0x%X' % (name, op[1]))
            elif op[0] == 'play':
                ev.append((float(op[2]), acmd.Command(PLAY, [SND[op[1]]])))
                log.append('body %-22s f%-3d %-13s 0x%07X  %s' % (name, op[2], op[1], SND[op[1]], op[3]))
            elif op[0] == 'swap':
                hit = [(t, c) for t, c in ev if c.name.lower() in T_SOUND and int(c.params[0]) == op[1]]
                assert len(hit) == 1, '%s: %d of 0x%X' % (name, len(hit), op[1])
                t, c = hit[0]
                c.params[0] = SND[op[2]]
                log.append('body %-22s f%-3d %-13s 0x%07X  (was 0x%X) %s' % (name, t, op[2], SND[op[2]], op[1], op[3]))
        f.scripts[h] = emit(ev, end)


def tico_scripts(f, mtable, log):
    for m, (name, sids) in LUMA_SWINGS.items():
        assert mtable[m] == acmd.crc(name), 'tico motion 0x%X is not %s' % (m, name)
        h = mtable[m]
        keep, gone = [], 0
        for c in f.scripts.get(h, []):
            if c.name.lower() in T_SOUND and int(c.params[0]) in sids:
                gone += 1
                continue
            keep.append(c)
        f.scripts[h] = keep
        log.append('tico motion 0x%02X %-12s %d Luma swing(s) out (%s)' % (m, name, gone,
                                                                         ', '.join('0x%X' % s for s in sids)))


def rules(body, tico):
    """what the output must hold: tico has no PLAY_STATUS sound and no new one; the ids are the bank's"""
    bad = []
    for h, sc in tico.scripts.items():
        for c in sc:
            if c.name.lower() == 'transient_sound_effect':
                bad.append('tico %08X: Transient_Sound_Effect' % h)
            if c.name.lower() in T_SOUND and int(c.params[0]) in SND.values():
                bad.append('tico %08X: an ASBR sound on Highway Star' % h)
    used = {int(c.params[0]) for sc in body.scripts.values() for c in sc if c.name.lower() in T_SOUND}
    for nm, sid in SND.items():
        if sid not in used and sid not in MSC_IDS.values():
            bad.append('0x%X (%s) played by nothing' % (sid, nm))
    for k, sid in MSC_IDS.items():
        assert SND[k] == sid, k
    return bad


# ---------------------------------------------------------------- main

def build(battle, fighter, table, out, previews=None):
    import minecraft_music as mm
    log = []
    tmp = tempfile.mkdtemp(prefix='yuya_asbr_')
    exe_dsp = mm.dspenc()
    try:
        exe = decoder(tmp)
        src = asbr_tones(battle_bank(battle), set(TONES), exe, tmp)
        bank_in = open(os.path.join(fighter, 'sound', 'snd_se_Yuya.nus3bank'), 'rb').read()
        bank = build_bank(bank_in, open(table, 'rb').read(), src, exe_dsp, log)
    finally:
        if os.path.exists(exe_dsp):
            os.remove(exe_dsp)
        shutil.rmtree(tmp, ignore_errors=True)
    ac = os.path.join(fighter, 'script', 'animcmd')
    body = acmd.ACMDFile.load(os.path.join(ac, 'body', 'sound.bin'))
    body_scripts(body, motions(os.path.join(ac, 'body', 'motion.mtable')), log)
    tico = acmd.ACMDFile.load(os.path.join(ac, 'weapon', 'tico', 'sound.bin'))
    tico_scripts(tico, motions(os.path.join(ac, 'weapon', 'tico', 'motion.mtable')), log)
    bad = rules(body, tico)
    if bad:
        raise SystemExit('rules: ' + '; '.join(bad))
    files = {
        'fighter/yuya/sound/snd_se_Yuya.nus3bank': bank,
        'fighter/yuya/script/animcmd/body/sound.bin': body.encode(),
        'fighter/yuya/script/animcmd/weapon/tico/sound.bin': tico.encode(),
    }
    for rel, data in files.items():
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(data)
    if previews:
        write_previews(bank, open(table, 'rb').read(), previews, log)
    return log


def write_previews(bank, table, out, log, names=('S_swing02', 'S_swing06', 'S_std_swing03', 'S_6elm_swing',
                                                     'S_change', 'S_std_appear', 'S_walk')):
    """wavs of some converted tones as the game has them (IDSP decoded, at the tone volume)"""
    import fighter_own_bank as FB
    import lucario_spiritbomb_sound as L
    os.makedirs(out, exist_ok=True)
    row = FB.Table(table).tones(ROW)
    for nm in names:
        label = TONES[nm][0]
        _n, vol, audio = L.tone_audio(bank, row[label])
        x = L.decode_idsp(audio)[:, 0] * 10 ** (vol / 20)
        p = os.path.join(out, 'yuya_%s.wav' % nm[2:])
        with wave.open(p, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(np.round(np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
        log.append('preview %s' % p)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    prev = None
    if '--previews' in sys.argv:
        prev = sys.argv[sys.argv.index('--previews') + 1]
        a.remove(prev)
    if len(a) != 5 or a[0] not in ('build', 'check'):
        sys.exit(__doc__)
    cmd, battle, fighter, table, out = a
    if cmd == 'build':
        print('\n'.join(build(battle, fighter, table, out, prev)))
        print('written', out)
        return
    tmp = tempfile.mkdtemp(prefix='yuya_asbr_chk_')
    try:
        build(battle, fighter, table, tmp)
        ok = True
        for root, _d, fs in os.walk(tmp):
            for fn in fs:
                rel = os.path.relpath(os.path.join(root, fn), tmp)
                same = os.path.exists(os.path.join(out, rel)) and \
                    open(os.path.join(out, rel), 'rb').read() == open(os.path.join(root, fn), 'rb').read()
                print('%s: %s' % (rel, 'as built' if same else 'DIFFERS'))
                ok &= same
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
