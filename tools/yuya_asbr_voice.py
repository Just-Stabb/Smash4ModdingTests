#!/usr/bin/env python3
"""Yuya's and Highway Star's voices from JoJo's All-Star Battle R (fighters/yuya/README.md "ASBR voices").

  python3 -I tools/yuya_asbr_voice.py build PL_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT [--previews DIR]
  python3 -I tools/yuya_asbr_voice.py check PL_XFBIN FIGHTER_DIR SOUNDLABELTABLE OUT
  python3 -I tools/yuya_asbr_voice.py ids            (the voice ids yuya.c's yy_vc_stop() stops, one a line)

PL_XFBIN: ASBR's 4fgm01_pl.xfbin (its player bank PL_4fgm01: Yuya's spoken lines S_PL_* and Highway Star's S_STA_*,
read as data only). FIGHTER_DIR: fighter/yuya as installed before this step (after yuya_asbr_sound.py: its
sound/snd_vc_Yuya + snd_se_Yuya.nus3bank, script/animcmd/body and weapon/tico sound.bin + motion.mtable).
SOUNDLABELTABLE: sound/config/soundlabeltable.bin as installed (not changed). Writes OUT/fighter/yuya/sound/
snd_vc_Yuya.nus3bank and snd_se_Yuya.nus3bank, OUT/.../body/sound.bin and OUT/.../weapon/tico/sound.bin; `check`
rebuilds into a temporary directory and exits 1 unless OUT holds exactly that and the rules below hold.

Not used: ASBR's v_btl / v_sys ACB / AWB banks (keyed HCA: his intro, taunt, victory and select-screen lines are
there). No key, no decryption: those lines are missing (README).

Where each line and frame comes from
- The sound event tables (4fgm01_ev / 4hws01_ev: tools/yuya_asbr_sound.py reads them the same way) give each move
  one PL line on an anm frame (ev N below = the record): Yuya's S_PL_* on his own moves and on the Stand's specials
  (ASBR's Stand specials are voiced by Yuya), Highway Star's S_STA_atk* on the Stand's normals. The frame goes
  through the slot's baked rates (yuya_asbr_sound.gf), the smashes on their charge's release as the SE do.
- ASBR names each line _01 and keeps a _02 alternate of most (S_PL_skill_02 for skill_01 ...; its game picks one).
  Nothing here is random: where ASBR gives one line to two Smash slots (ground / air, jab 1 / 2, the neutral's
  directions), one slot takes _01 and the other _02, so both are heard (ALT rows).
- GUESS rows: a move ASBR doesn't have (the borrowed moves, Smash-only slots) takes an ASBR line of the same use.
- The game's own voice slots (Rosalina's labels in her vc row 0x4A5, kept: the executable, her sequences and
  commonsoundtable.csb play them by label) take the ASBR line of the same use by ASBR's category name (dmgS / dmgL /
  dead / getup / gdcrash ...), or silence (her own silent placeholder) where ASBR has none.

Banks (replaced in place, as yuya_asbr_sound: labels, ids, tone order and the soundlabeltable stay)
- snd_vc_Yuya (row 0x4A5): VC below, every label holding Rosalina's (or Luma's) voice now Yuya's or silent.
- snd_se_Yuya (row 0x4A4): Highway Star's six S_STA lines on six of Rosalina's silent placeholders (HS): the vc row
  has no free label left for them, and they are the Stand's own sounds.
- Levels: loudness + tone volume = TARGET, Rosalina's vc tones of the same use measured the same way (loudness +
  volume: Attack01 - 07 -12.5 to -16.3, 002 (her up special) -13.1, Damage01 / 02 -18.0 / -17.4, DamageFly01 / 02
  -14.6 / -17.6, MissFoot01 / 02 -14.0 / -13.0, Damage_hoshikie -17.4, CliffCatch -17.8, HeavyGet -16.3, Passive
  -16.6, FuraFura -18.7, Appeal03 -12.1, Win01 - 03 -15.0 / -11.2 / -16.4).

One voice at a time
- Smash 4 doesn't do it for him: a fighter's voice player keeps 3 sequence slots (cross_f 0x02762188 li r4, 3 ->
  0x03121D68) and a new pick takes a free one without stopping the last (0x03121080). So every voice his scripts
  start is a Sound_Effect (PLAY_SE, stoppable by id), and before it the script stops every voice id he has (STOPS:
  Stop_Sound_Effect each), inside the condition where the script has one (cliffcatch's IS_RANDOM, the game's own);
  his damage, capture, swallowed and missfoot (tripped) scripts stop them on their frame 0 (a hit cuts his line);
  the Stand toggle's voice (yuya.c yy_snd_stand) stops them first too (yy_vc_stop: the `ids` list). The game's own voice picks
  (sequences: damage / launched / teeter, the item throws' grunts) keep the game's own RNG, as vanilla, and can't be
  stopped by id (no ACMD or MSC command reaches the sequence slots); the KO screams (commonsoundtable) are the game's.
- Every edit that drops a command from a True / Else block shortens the block (drop(); port_check S41 in rules()).
- Luma's voices: tico's sound.bin loses its Chico_Angry / ChiChi plays (Luma motions Highway Star never voices) and
  tico.c its Chico_Sad (Luma's KO): those labels hold Yuya's lines now.
"""
import os
import shutil
import struct
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import acmd  # noqa: E402
import yuya_asbr_sound as SE  # noqa: E402
from yuya_asbr_sound import gf  # noqa: E402

RATE = 48000
VC_ROW, SE_ROW = 0x4A5, 0x4A4

# target loudness + volume (dB) by use
T_ATK, T_SKILL, T_STA = -14.5, -13.5, -14.5

EV, ALT, GUESS, NATIVE = 'ev', 'ALT', 'GUESS', 'native'

# vc row 0x4A5: label -> (ASBR line or None = silence, Rosalina's tone there, target, use / source)
VC = {
    # Rosalina's silent numbered placeholders, her up special's 002 and Luma's voices: Yuya's move lines
    0x30: ('S_PL_atkSM_01', '001', T_ATK, 'jab 1 (ev 4fgm01 #10 ATK_5M)'),
    0x31: ('S_PL_atkSM_02', '002', T_ATK, 'jab 2 (ALT of #10)'),
    0x32: ('S_PL_atkGM_02', '003', T_ATK, 'down tilt (ev #16 ATK_2M: ASBR names _02)'),
    0x33: ('S_PL_atkJM_01', '004', T_ATK, 'down air (ev #22 ATK_8M); up air GUESS'),
    0x34: ('S_PL_throwA_01', '005', T_ATK, 'grabs (ev #26 / #28 NAGE_STR)'),
    0x35: ('S_PL_throwB_01', '006', T_ATK, 'forward / back throw (ev #27 6NAGE_HIT, #30 4NAGE_HIT)'),
    0x36: ('S_PL_throwB_02', '007', T_ATK, 'up / down throw (GUESS: ALT of the throw line)'),
    0x37: ('S_PL_skill_01', '008', T_SKILL, 'down special (ev #32 SPA_01)'),
    0x38: ('S_PL_skill_02', '009', T_SKILL, 'down special, air (ALT)'),
    0x39: ('S_PL_skill_03', '010', T_SKILL, 'side special (ev #33 SPA_02)'),
    0x3A: ('S_PL_skill_04', '011', T_SKILL, 'side special, air (ALT)'),
    0x3B: ('S_PL_skill_05', '012', T_SKILL, 'neutral special up / low (ev #36 - #38 SPA_05 - 07)'),
    0x3C: ('S_PL_skill_06', '013', T_SKILL, 'neutral special forward (ALT)'),
    0x3D: ('S_PL_skill_07', '014', T_SKILL, 'up special (ev #35 SPA_04)'),
    0x3E: ('S_PL_skill_09', '046', T_SKILL, 'Stand side special (ev #39 SPA_S_10)'),
    0x3F: ('S_PL_skill_10', '047', T_SKILL, 'Stand side special, air (ALT)'),
    0x40: ('S_PL_skill_11', '048', T_SKILL, 'Stand down special (ev 4hws01 #24 SPA_S_12)'),
    0x41: ('S_PL_skill_13', '049', T_SKILL, 'Stand neutral special (ev 4hws01 #26 SPA_S_13)'),
    0x60: ('S_PL_skill_15', 'Chico_Angry', T_SKILL, 'Stand neutral special hit (ev 4hws01 #31 SPA_S_14)'),
    0x61: ('S_PL_skill_17', 'Chico_ChiChi', T_SKILL, 'Stand up special (ev #40 SPA_S_11)'),
    0x62: ('S_PL_skill_19', 'Chico_Chico', T_SKILL, 'Stand dash attack (ev #41 SPA_S_15)'),
    0x63: ('S_PL_hha_01', 'Chico_Glad', T_SKILL, 'Final Smash (ev #43 HHA_01)'),
    0x64: ('S_PL_styleOn_01', 'Chico_Meta', T_SKILL, 'Stand on, ground (ev #46 STY_S_IN)'),
    0x65: ('S_PL_styleOff_01', 'Chico_Myu', T_SKILL, 'Stand off, ground (ev #47 STY_S_OUT)'),
    0x66: ('S_PL_styleOn_02', 'Chico_Sad', T_SKILL, 'Stand on, air (ALT)'),
    0x67: ('S_PL_styleOff_02', 'Win01_02', T_SKILL, 'Stand off, air (ALT; Rosalina\'s second win1 line, free)'),
    # the voice slots the game (her sequences, her scripts' labels, commonsoundtable) plays
    0x43: ('S_PL_gogogo_01', 'Appeal01', -12.5, 'up taunt (GUESS: gogogo by name; ASBR\'s taunt lines are keyed)'),
    0x44: ('S_PL_gogogo_02', 'Appeal02', -12.5, 'side taunt (GUESS, as Appeal01)'),
    0x45: ('S_PL_move_01', 'Appeal03', -12.5, 'down taunt (GUESS: a long PL line)'),
    0x46: ('S_PL_atkSS_01', 'Attack01', T_ATK, 'attack pool seq 7 (ATK_5L\'s ev #8); up tilt GUESS'),
    0x47: ('S_PL_atkGS_01', 'Attack02', T_ATK, 'attack pool seq 7 (ATK_2L\'s ev #14); forward tilt GUESS'),
    0x48: ('S_PL_atkJS_01', 'Attack03', T_ATK, 'attack pool seq 7; neutral air (ev #20 ATK_8L)'),
    0x49: ('S_PL_atkGS_02', 'Attack04', T_ATK, 'attack pool seq 7 (ALT of 2L); dash attack GUESS'),
    0x4A: ('S_PL_atkSL_01', 'Attack05', T_ATK, 'strong pool seq 5; forward smash (ev #12 ATK_5H)'),
    0x4B: ('S_PL_atkGL_01', 'Attack06', T_ATK, 'strong pool seq 5; down smash (ev #18 ATK_2H); up smash GUESS'),
    0x4C: ('S_PL_atkJL_01', 'Attack07', T_ATK, 'strong pool seq 6; forward air (ev #24 ATK_8H); back air GUESS'),
    0x4D: ('S_PL_sideA_01', 'CliffCatch', -17.5, 'ledge catch (GUESS: a short PL grunt; ASBR has no ledge)'),
    0x4E: ('S_PL_dead_02', 'Damage_hoshikie', -16.0, 'star KO (commonsoundtable: PL dead)'),
    0x4F: ('S_PL_dmgS_03', 'Damage01', -17.5, 'damage pick seq 8 (PL dmgS)'),
    0x50: ('S_PL_dmgS_05', 'Damage02', -17.5, 'damage pick seq 8 (PL dmgS)'),
    0x51: ('S_PL_dmgL_01', 'DamageFly01', -15.5, 'launched pick seq 9 (PL dmgL)'),
    0x52: ('S_PL_dmgL_02', 'DamageFly02', -15.5, 'launched pick seq 9 (PL dmgL)'),
    0x53: ('S_PL_gdcrash_02', 'FuraFura', -17.5, 'shield break (PL gdcrash: guard crash)'),
    0x54: (None, 'FuraSleep', None, 'asleep: ASBR has none (silent)'),
    0x55: ('S_PL_throwA_02', 'HeavyGet', -16.5, 'heavy item lift (GUESS: the grab effort, ALT)'),
    0x58: ('S_PL_dead_01', 'MissFoot01', -13.5, 'KO scream (commonsoundtable: PL dead)'),
    0x59: ('S_PL_dmgL_06', 'MissFoot02', -13.5, 'KO scream (commonsoundtable: the longest PL dmgL)'),
    0x5A: (None, 'Ottotto', None, 'teeter: ASBR has none (silent)'),
    0x5B: ('S_PL_getup_01', 'Passive', -16.5, 'tech and wake-up (PL getup)'),
    0x5C: (None, 'SwimUp', None, 'swimming: ASBR has none (silent)'),
    0x5D: ('S_PL_ghha_01', 'Win01', -14.0, 'victory 1 (GUESS: a GHA line; ASBR\'s win lines are keyed)'),
    0x5E: ('S_PL_ghha_05', 'Win02', -14.0, 'victory 2 (GUESS, as Win01)'),
    0x5F: ('S_PL_move_02', 'Win03', -14.0, 'victory 3 (GUESS: a long PL line)'),
}
SILENT_KEPT = {0x42: 'ouen_Rosetta', 0x56: 'Jump01', 0x57: 'Jump02'}   # already silent: asserted, left
# se row 0x4A4: Highway Star's lines on Rosalina's silent placeholders
HS = {
    0x2B: ('S_STA_atkSS_01', 'Special_L03', T_STA, 'jab, up air GUESS (ev 4hws01 #1 ATK_S_5L)'),
    0x2C: ('S_STA_atkSS_02', 'Special_L04', T_STA, 'neutral air (ALT of #13 ATK_S_8L)'),
    0x2D: ('S_STA_atkSM_01', 'Special_L05', T_STA, 'forward tilt, forward air (ev #3 ATK_S_5M, #16 ATK_S_8M)'),
    0x34: ('S_STA_atkSM_02', 'Special_S03', T_STA, 'down tilt (ALT of #9 ATK_S_2M); up tilt GUESS'),
    0x36: ('S_STA_atkSL_01', 'Special_S05', T_STA, 'forward smash, down air (ev #5 ATK_S_5H, #18 ATK_S_8H); back air GUESS'),
    0x3C: ('S_STA_atkSL_02', 'swing_ll', T_STA, 'down smash (ALT of #11 ATK_S_2H); up smash GUESS'),
}


def vid(label):
    return (VC_ROW << 16) | label


def hid(label):
    return (SE_ROW << 16) | label


LINE = {VC[k][0][2:]: vid(k) for k in VC if VC[k][0]}
LINE.update({HS[k][0][2:]: hid(k) for k in HS})
assert len(LINE) == sum(1 for k in VC if VC[k][0]) + len(HS), 'a line on two labels'
# labels only the game's sequences / commonsoundtable play (not stoppable by id), and the results screen's
NOT_STOPPED = {0x4E, 0x4F, 0x50, 0x51, 0x52, 0x58, 0x59, 0x5D, 0x5E, 0x5F}
# every voice id a Sound_Effect of his (script or MSC) plays in battle: stopped before each new one
STOPS = sorted({vid(k) for k in VC if VC[k][0] and k not in NOT_STOPPED} | {hid(k) for k in HS})

# slots' baked rates (yuya_motions.json "rates"; yuya_asbr_sound's, and these)
R_SPA02 = [(0, 0.5), (5, 1.0)]                              # SpecialS / AirS: spa_02, SPA_02
R_NAGE_HIT = [(0, 1.0)]                                     # ThrowF / B: atk_6nage_hit / 4nage_hit
R_S15 = [(0, 1.0), (9, 1.5), (16, 1.0)]                     # StandOnAttackDash: spa_05, SPA_S_15

# body sound.bin: script -> [op]
#   ('say', line, frame, source)   stops + Sound_Effect(line) at the frame
#   ('swapseq', line, source)      the script's Low_Voice_Clip (Rosalina's voice pick) -> stops + Sound_Effect(line)
#   ('se_no_3d', line, frame, source)   a results-screen line (PLAY_SE_NO_3D, as vanilla's)
#   ('fly', frame, source)         PLAY_FLY_VOICE(seq 8, seq 9), the game's launched pick (as vanilla's)
#   ('stop', frame, source)        the stops alone (he is hit / grabbed / falls: his own line ends)
R = SE
BODY = {
    # Yuya, Stand off
    'attack11': [('say', 'PL_atkSM_01', gf(R.R_5M, 1), EV + ' 4fgm01 #10 ATK_5M')],
    'attack12': [('say', 'PL_atkSM_02', gf(R.R_5M, 1), ALT + ' of #10')],
    'attacklw3': [('say', 'PL_atkGM_02', gf(R.R_2M, 1), EV + ' #16 ATK_2M')],
    'attacks4': [('say', 'PL_atkSL_01', 7, 'release: ' + EV + ' #12 ATK_5H')],
    'attacks4hi': [('swapseq', 'PL_atkSL_01', 'Rosalina\'s angled forward smash: as attacks4')],
    'attacks4lw': [('swapseq', 'PL_atkSL_01', 'Rosalina\'s angled forward smash: as attacks4')],
    'attacklw4': [('say', 'PL_atkGL_01', 10, 'release: ' + EV + ' #18 ATK_2H')],
    'attackairn': [('say', 'PL_atkJS_01', gf(R.R_8L, 1), EV + ' #20 ATK_8L')],
    'attackairf': [('say', 'PL_atkJL_01', gf(R.R_8H, 1), EV + ' #24 ATK_8H')],
    'attackairlw': [('say', 'PL_atkJM_01', gf(R.R_8M, 1), EV + ' #22 ATK_8M')],
    'attacks3': [('say', 'PL_atkGS_01', 5, GUESS + ' (Little Mac\'s): ASBR 2L\'s line, on its swing')],
    'attackhi3': [('say', 'PL_atkSS_01', 8, GUESS + ' (Bayonetta\'s): ASBR 5L\'s line, on its swing')],
    'attackhi4': [('say', 'PL_atkGL_01', 8, GUESS + ' (Fox\'s): ASBR 2H\'s line, on its swing')],
    'attackairb': [('say', 'PL_atkJL_01', 7, GUESS + ' (Donkey Kong\'s): ASBR 8H\'s line, on its swing')],
    'attackairhi': [('say', 'PL_atkJM_01', 16, GUESS + ' (Captain Falcon\'s): ASBR 8M\'s line, on its swing')],
    'attackdash': [('swapseq', 'PL_atkGS_02', GUESS + ': Rosalina\'s dash attack; a light PL line')],
    'catch': [('say', 'PL_throwA_01', gf(R.R_NAGE, 1), EV + ' #26 ATK_6NAGE_STR')],
    'catchdash': [('say', 'PL_throwA_01', gf(R.R_NAGE, 1), EV + ' #26 ATK_6NAGE_STR')],
    'catchturn': [('say', 'PL_throwA_01', gf(R.R_NAGE, 1), EV + ' #28 ATK_4NAGE_STR')],
    'throwf': [('say', 'PL_throwB_01', gf(R_NAGE_HIT, 1), EV + ' #27 ATK_6NAGE_HIT')],
    'throwb': [('say', 'PL_throwB_01', gf(R_NAGE_HIT, 1), EV + ' #30 ATK_4NAGE_HIT')],
    'throwhi': [('swapseq', 'PL_throwB_02', GUESS + ': Rosalina\'s throw; ALT of the throw line')],
    'throwlw': [('swapseq', 'PL_throwB_02', GUESS + ': Rosalina\'s throw; ALT of the throw line')],
    'speciallw': [('say', 'PL_skill_01', gf(R.R_SPA01, 1), EV + ' #32 SPA_01')],
    'specialairlw': [('say', 'PL_skill_02', gf(R.R_SPA01, 1), ALT + ' of #32')],
    'specials': [('say', 'PL_skill_03', gf(R_SPA02, 1), EV + ' #33 SPA_02')],
    'specialairs': [('say', 'PL_skill_04', gf(R_SPA02, 1), ALT + ' of #33')],
    'specialnchargestart': [('say', 'PL_skill_05', gf(R.R_N_UP, 1), EV + ' #36 SPA_05')],
    'specialnreturn': [('say', 'PL_skill_06', gf(R.R_N_FWD, 1), ALT + ' of #37 SPA_06')],
    'specialairnchargestart': [('say', 'PL_skill_05', gf(R.R_N_LOW, 1), EV + ' #38 SPA_07')],
    'specialhi': [('say', 'PL_skill_07', gf(R.R_SPA04, 1), EV + ' #35 SPA_04')],
    'final': [('say', 'PL_hha_01', gf(R.R_HHA, 9), EV + ' #43 HHA_01')],
    'finalair': [('say', 'PL_hha_01', gf(R.R_HHA, 9), EV + ' #43 HHA_01')],
    # Highway Star (Stand on): his normals, ASBR's S_STA lines; his specials voiced by Yuya (ASBR's PL on SPA_S_*)
    'standonattack11': [('say', 'STA_atkSS_01', gf(R.R_S5L, 1), EV + ' 4hws01 #1 ATK_S_5L')],
    'standonattacks3s': [('say', 'STA_atkSM_01', gf(R.R_S5M, 1), EV + ' 4hws01 #3 ATK_S_5M')],
    'standonattacklw3': [('say', 'STA_atkSM_02', gf(R.R_S2M, 1), ALT + ' of 4hws01 #9 ATK_S_2M')],
    'standonattacks4s': [('say', 'STA_atkSL_01', 7, 'release: ' + EV + ' 4hws01 #5 ATK_S_5H')],
    'standonattacklw4': [('say', 'STA_atkSL_02', 10, 'release: ' + ALT + ' of 4hws01 #11 ATK_S_2H')],
    'standonattackairn': [('say', 'STA_atkSS_02', gf(R.R_S8L, 1), ALT + ' of 4hws01 #13 ATK_S_8L')],
    'standonattackairf': [('say', 'STA_atkSM_01', gf(R.R_S8M, 1), EV + ' 4hws01 #16 ATK_S_8M')],
    'standonattackairlw': [('say', 'STA_atkSL_01', gf(R.R_S8H, 1), EV + ' 4hws01 #18 ATK_S_8H')],
    'standonattackairhi': [('say', 'STA_atkSS_01', 4, GUESS + ' (Zero Suit Samus\'s up air): S_8L\'s, on its swing')],
    'standonattackhi3': [('say', 'STA_atkSM_02', 10, GUESS + ' (Peach\'s up tilt): S_5M\'s, on its swing')],
    'standonattackhi4': [('say', 'STA_atkSL_02', 20, GUESS + ' (Ganondorf\'s up smash): S_5H\'s, on its swing')],
    'standonattackairb': [('say', 'STA_atkSL_01', 14, GUESS + ' (Ganondorf\'s forward air): S_8H\'s, on its swing')],
    'standonattackdash': [('say', 'PL_skill_19', gf(R_S15, 1), EV + ' 4fgm01 #41 SPA_S_15')],
    'standonspecials': [('say', 'PL_skill_09', gf(R.R_S10, 1), EV + ' #39 SPA_S_10')],
    'standonspecialairs': [('say', 'PL_skill_10', gf(R.R_S10, 1), ALT + ' of #39')],
    'standonspecialhi': [('say', 'PL_skill_17', gf(R.R_S11, 1), EV + ' #40 SPA_S_11')],
    'standonspecialairhi': [('say', 'PL_skill_17', gf(R.R_S11, 1), EV + ' #40 SPA_S_11')],
    'standonspeciallw': [('say', 'PL_skill_11', gf(R.R_S12, 1), EV + ' 4hws01 #24 SPA_S_12')],
    'standonspecialairlw': [('say', 'PL_skill_11', gf(R.R_S12, 1), EV + ' 4hws01 #24 SPA_S_12')],
    'standonspecialn': [('say', 'PL_skill_13', gf(R.R_S13, 1), EV + ' 4hws01 #26 SPA_S_13')],
    'standonspecialairn': [('say', 'PL_skill_13', gf(R.R_S13, 1), EV + ' 4hws01 #26 SPA_S_13')],
    'standonspecialnhit': [('say', 'PL_skill_15', gf(R.R_S14, 1), EV + ' 4hws01 #31 SPA_S_14')],
    # the game's voice slots in his scripts
    'appealhir': [('say', 'PL_gogogo_01', 31, GUESS + ': taunt, on the script\'s first frame mark')],
    'appealhil': [('say', 'PL_gogogo_01', 31, GUESS + ': taunt')],
    'appealsr': [('say', 'PL_gogogo_02', 16, GUESS + ': taunt (vanilla: Appeal03 here)')],
    'appealsl': [('say', 'PL_gogogo_02', 16, GUESS + ': taunt')],
    'appeallwr': [('say', 'PL_move_01', 16, GUESS + ': taunt')],
    'appeallwl': [('say', 'PL_move_01', 16, GUESS + ': taunt')],
    'win1': [('se_no_3d', 'PL_ghha_01', 35, GUESS + ': vanilla\'s Win01 frame')],
    'win2': [('se_no_3d', 'PL_ghha_05', 20, GUESS + ': vanilla\'s Win02 frame')],
    'win3': [('se_no_3d', 'PL_move_02', 75, GUESS + ': vanilla\'s Win03 frame')],
    # shield break (Rosalina's: motion 0xF0 the launch, the shield-break sound 0x61 and her damage pick at 10; 0xF2 the
    # landing, 0x61 and FuraFura; furafura, the dizzy loop, FuraFura on each loop): ASBR's guard-crash line once, on the
    # landing; the dizzy loop silent (ASBR's stun lines are empty in its bank: nothing to repeat)
    0x18D732AC: [('seq', 0x80180008, 10, 'shield break launch: the game\'s damage pick (seq 8), vanilla\'s frame')],
    0x46CCF353: [('say', 'PL_gdcrash_02', 0, 'shield break landing (vanilla: FuraFura on frame 0; PL gdcrash)')],
    'passive': [('say', 'PL_getup_01', 2, 'tech (vanilla: Passive; PL getup)')],
    'downstandu': [('say', 'PL_getup_01', 5, 'wake-up (PL getup; GUESS frame: the script\'s mark)')],
    'downstandd': [('say', 'PL_getup_01', 10, 'wake-up (PL getup; GUESS frame: the script\'s mark)')],
    'damageflyhi': [('fly', 10, 'the launched pick, vanilla\'s frame (an earlier pass had dropped it)')],
    'damageflyn': [('fly', 10, 'as damageflyhi')],
    'damageflylw': [('fly', 10, 'as damageflyhi')],
    'damageflyroll': [('fly', 10, 'as damageflyhi')],
}
STOP_AT_0 = ('damagehi1', 'damagehi2', 'damagehi3', 'damagen1', 'damagen2', 'damagen3', 'damagelw1', 'damagelw2',
             'damagelw3', 'damageair1', 'damageair2', 'damageair3', 'damageelec', 'damageflyhi', 'damageflyn',
             'damageflylw', 'damageflytop', 'damageflyroll', 'downboundu', 'downboundd', 'capturepulledhi',
             'capturepulledlw', 'missfoot', 'swallowed')

SOUND = acmd.BY_NAME['sound_effect']
STOP = acmd.BY_NAME['stop_sound_effect']
SEQ = acmd.BY_NAME['low_voice_clip']
FLY = acmd.BY_NAME['play_fly_voice']
NO3D = acmd.BY_NAME['play_se_no_3d']
TRUE, RANDOM = acmd.BY_NAME['true'], acmd.BY_NAME['is_random']
BLOCKS = {TRUE, 0x870CF021, 0x895B9275}     # True / False / Else: Offset = words from the command to its block's end
JUMPS = {0x38A3EC78, 0x4C0DBE48}            # Goto / Thread_Start: not in a script this edits
FRAME, WAIT = acmd.BY_NAME['frame'], acmd.BY_NAME['wait']
KEEP = {acmd.BY_NAME[n] for n in ('sound_effect', 'sound_effect2', 'sound_effect3', 'sound_effect4',
                                   'transient_sound_effect', 'stop_sound_effect', 'low_voice_clip', 'play_fly_voice',
                                   'play_se_no_3d')}
VOICE_PLAY = {SOUND, NO3D}
TICO_LUMA = (vid(0x60), vid(0x61))         # Chico_Angry / ChiChi on Luma's motions (labels Yuya's now)
SEQ_FLY = (0x80180008, 0x80180009)


def key(name):
    return name if isinstance(name, int) else acmd.crc(name)


def sname(name):
    return '%08X' % name if isinstance(name, int) else name


def stops():
    return [acmd.Command(STOP, [s]) for s in STOPS]


def is_voice(c):
    return (c.ident in VOICE_PLAY and int(c.params[0]) in set(LINE.values()) | {vid(k) for k in VC}) or \
        c.ident in (SEQ, FLY)


# ---------------------------------------------------------------- banks

def silent_of(data, row_tones, label):
    import lucario_spiritbomb_sound as L
    nm, _v, audio = L.tone_audio(data, row_tones[label])
    n = struct.unpack('>I', audio[0x10:0x14])[0]
    assert audio[:4] == b'IDSP' and n <= SE.PLACEHOLDER_MAX * RATE, '%s is not silent' % nm
    return audio


def build_bank(data, table, row, plan, sources, exe_dsp, log, silent_label=None):
    import cementoss_sound as CS
    import fighter_own_bank as FB
    import lucario_spiritbomb_sound as L
    import ultimate_sound as US
    name, bank_id = FB.binf(data)
    row_tones = FB.Table(table).tones(row)
    silent = silent_of(data, row_tones, silent_label) if silent_label is not None else None
    replace = {}
    for label, (line, rosa, target, use) in sorted(plan.items()):
        ti = row_tones[label]
        got, vol0, _audio = L.tone_audio(data, ti)
        assert got.endswith('_' + rosa), 'label 0x%X is tone %d %s, not %s' % (label, ti, got, rosa)
        assert sum(1 for t in row_tones if t == ti) == 1, 'tone %d has another label' % ti
        if line is None:
            replace[ti] = (silent, None)
            log.append('bank 0x%07X tone %3d %-30s <- silence (%s)' % ((row << 16) | label, ti, got, use))
            continue
        pcm, vol = L.level(SE.to_pcm(sources[line]), target)
        replace[ti] = (FB.idsp_oneshot(exe_dsp, pcm), vol)
        log.append('bank 0x%07X tone %3d %-30s <- %-17s %.2f s loud %+.1f vol %+.1f = %+.1f  %s' % (
            (row << 16) | label, ti, got, line, len(pcm) / RATE, L.loudness(pcm), vol, L.loudness(pcm) + vol, use))
    blob, _first = US.bank(data, name + '_', name, bank_id, [], (b'', '', b''), replace)
    return CS.compact(blob)


# ---------------------------------------------------------------- scripts

def timeline(cmds, where):
    t, ev = 0.0, []
    for c in cmds:
        if c.ident == acmd.END:
            continue
        if c.ident == FRAME:
            t = float(c.params[0])
        elif c.ident == WAIT:
            t += float(c.params[0])
        elif c.ident in KEEP:
            ev.append((t, c))
        else:
            raise SystemExit('%s: %s is not a timer or sound command: not rewritten' % (where, c.name))
    return ev, t


def emit(ev, end):
    """FRAME / commands (stable: the order commands of one frame were given in)"""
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


def say(line):
    return stops() + [acmd.Command(SOUND, [LINE[line]])]


def body_scripts(f, mtable, log):
    for name, ops in BODY.items():
        h = key(name)
        name = sname(name)
        assert h in mtable, '%s is not in his body motion.mtable' % name
        if h not in f.scripts:
            f.scripts[h] = [acmd.Command(acmd.END)]
        ev, end = timeline(f.scripts[h], name)
        for op in ops:
            if op[0] == 'say':
                assert not any(is_voice(c) for _t, c in ev), '%s already has a voice' % name
                ev.extend((float(op[2]), c) for c in say(op[1]))
                log.append('body %-22s f%-3d %-15s 0x%07X  %s' % (name, op[2], op[1], LINE[op[1]], op[3]))
            elif op[0] == 'swapseq':
                hit = [(t, c) for t, c in ev if c.ident == SEQ]
                assert len(hit) == 1, '%s: %d voice picks' % (name, len(hit))
                t = hit[0][0]
                ev = [(tt, c) for tt, c in ev if c.ident != SEQ]
                ev.extend((t, c) for c in say(op[1]))
                log.append('body %-22s f%-3d %-15s 0x%07X  (was %s) %s' % (name, t, op[1], LINE[op[1]], hit[0][1],
                                                                          op[2]))
            elif op[0] == 'se_no_3d':
                assert not any(is_voice(c) for _t, c in ev), '%s already has a voice' % name
                ev.append((float(op[2]), acmd.Command(NO3D, [LINE[op[1]]])))
                log.append('body %-22s f%-3d %-15s 0x%07X  %s' % (name, op[2], op[1], LINE[op[1]], op[3]))
            elif op[0] == 'seq':
                assert not any(is_voice(c) for _t, c in ev), '%s already has a voice' % name
                ev.extend((float(op[2]), c) for c in stops() + [acmd.Command(SEQ, [op[1]])])
                log.append('body %-22s f%-3d Low_Voice_Clip(0x%X)  %s' % (name, op[2], op[1], op[3]))
            elif op[0] == 'fly':
                assert not any(c.ident == FLY for _t, c in ev), '%s already has its fly voice' % name
                ev.append((float(op[1]), acmd.Command(FLY, list(SEQ_FLY))))
                log.append('body %-22s f%-3d PLAY_FLY_VOICE(seq 8, seq 9)  %s' % (name, op[1], op[2]))
        f.scripts[h] = emit(ev, end)
    for name in STOP_AT_0:
        h = acmd.crc(name)
        assert h in mtable, '%s is not in his body motion.mtable' % name
        cmds = f.scripts.get(h, [acmd.Command(acmd.END)])
        f.scripts[h] = stops() + cmds
        log.append('body %-22s f0   stops (%d voice ids)' % (name, len(STOPS)))
    cliffcatch(f, log)
    item_picks(f, log)


def cliffcatch(f, log):
    """vanilla's IS_RANDOM(2) ledge voice kept (the game's RNG, as Rosalina's): the stops go inside its True block,
    so they run only when he speaks (True's offset: its own 2 words + the block's)"""
    h = acmd.crc('cliffcatch')
    cmds = f.scripts[h]
    k = next(i for i, c in enumerate(cmds) if c.ident == TRUE)
    assert cmds[k - 1].ident == RANDOM and cmds[k + 1].ident == SOUND and int(cmds[k + 1].params[0]) == vid(0x4D), \
        'cliffcatch is not IS_RANDOM / True / CliffCatch'
    assert int(cmds[k].params[0]) == 4, 'cliffcatch\'s True block is not one command'
    body = stops() + [cmds[k + 1]]
    words = sum(len(c.encode()) // 4 for c in body)
    f.scripts[h] = cmds[:k] + [acmd.Command(TRUE, [2 + words])] + body + cmds[k + 2:]
    log.append('body %-22s stops inside IS_RANDOM(2)\'s True (offset %d), CliffCatch 0x%07X' % ('cliffcatch', 2 + words,
                                                                                               vid(0x4D)))


def silent_play(c):
    """a play of a label left silent (swimming, asleep) or the teeter pick (seq A: Ottotto only, silent): no stops"""
    if c.ident in VOICE_PLAY:
        return int(c.params[0]) in {vid(k) for k in VC if VC[k][0] is None}
    return c.ident == SEQ and int(c.params[0]) == 0x8018000A


def item_picks(f, log):
    """the scripts that keep a voice pick of the game's (item throws: seq 7) or play a kept label (Rosalina's item
    swings: Attack01 / 05; itemheavyget, passiveceil, passivewall, swimup ...): the stops before it"""
    names = {key(n) for n in list(BODY) + list(STOP_AT_0) + ['cliffcatch']}
    for h, cmds in f.scripts.items():
        if h in names:
            continue
        out, n = [], 0
        for c in cmds:
            if is_voice(c) and not silent_play(c):
                out.extend(stops())
                n += 1
            out.append(c)
        if n:
            assert not any(c.ident in BLOCKS | JUMPS for c in cmds), '%08X: a voice in a condition' % h
            f.scripts[h] = out
            log.append('body %08X stops before %d kept voice command(s)' % (h, n))


def drop(cmds, gone):
    """cmds without those for which gone(c), each True / Else whose block held one shortened by its size (an offset
    counts the words from the True / Else itself to the end of its block: Luma's conditional cries sit in them)"""
    pos, p = [], 0
    for c in cmds:
        pos.append(p)
        p += c.info['size']
    out = [acmd.Command(c.ident, list(c.params)) for c in cmds]
    cut = [i for i, c in enumerate(cmds) if gone(c)]
    assert not any(c.ident in JUMPS for c in cmds), 'a Goto / Thread_Start in a script edited'
    for i in cut:
        for j, c in enumerate(cmds):
            if c.ident in BLOCKS and pos[j] < pos[i] < pos[j] + int(c.params[0]):
                out[j].params[0] = int(out[j].params[0]) - cmds[i].info['size']
    return [c for i, c in enumerate(out) if i not in set(cut)], len(cut)


def tico_scripts(f, log):
    for h, cmds in f.scripts.items():
        keep, n = drop(cmds, lambda c: c.ident == SOUND and int(c.params[0]) in TICO_LUMA)
        if n:
            log.append('tico %08X %d Luma voice(s) out%s' % (h, n, ' (in its True / Else blocks: offsets less)' if any(
                c.ident in BLOCKS for c in cmds) else ''))
            f.scripts[h] = keep


def rules(body, tico, vc_bank, table):
    """voice ids: every line placed is played by something; none on Highway Star's tico scripts; before every voice
    Sound_Effect of his (outside the results screen) the full stop list"""
    bad = []
    played = set()
    for h, sc in body.scripts.items():
        for i, c in enumerate(sc):
            if c.ident in VOICE_PLAY and int(c.params[0]) in STOPS:
                played.add(int(c.params[0]))
                pre = [int(x.params[0]) for x in sc[max(0, i - len(STOPS)):i] if x.ident == STOP]
                if sorted(pre) != STOPS:
                    bad.append('body %08X: voice 0x%X without the stops before it' % (h, int(c.params[0])))
            if c.ident == NO3D:
                played.add(int(c.params[0]))
    for h, sc in tico.scripts.items():
        for c in sc:
            if c.ident in VOICE_PLAY and (int(c.params[0]) >> 16) == VC_ROW or \
                    (c.ident in VOICE_PLAY and int(c.params[0]) in {hid(k) for k in HS}):
                bad.append('tico %08X: a voice on Highway Star (0x%X)' % (h, int(c.params[0])))
    msc = {LINE['PL_styleOn_01'], LINE['PL_styleOn_02'], LINE['PL_styleOff_01'], LINE['PL_styleOff_02']}
    native = {vid(k) for k in (0x43, 0x44, 0x45, 0x46, 0x47, 0x48, 0x49, 0x4A, 0x4B, 0x4C, 0x4D, 0x4E, 0x4F, 0x50,
                               0x51, 0x52, 0x53, 0x55, 0x58, 0x59, 0x5B)}
    for line, i in LINE.items():
        if i not in played and i not in msc and i not in native:
            bad.append('%s (0x%X) played by nothing' % (line, i))
    # every True / Else block still ends on a command (port_check S41)
    import port_check as PC
    for kind, f in (('body', body), ('tico', tico)):
        for h, sc in f.scripts.items():
            bad.extend('%s %08X: %s' % (kind, h, b) for b in PC.acmd_block_errors(sc))
    # no Rosalina / Luma voice left: every label of row 0x4A5 with audio is one of ours
    import fighter_own_bank as FB
    import lucario_spiritbomb_sound as L
    row = FB.Table(table).tones(VC_ROW)
    for label, ti in enumerate(row):
        if ti < 0 or ti >= 0xFFFF:
            continue
        nm, _v, audio = L.tone_audio(vc_bank, ti)
        n = struct.unpack('>I', audio[0x10:0x14])[0]
        if n > SE.PLACEHOLDER_MAX * RATE and label not in VC:
            bad.append('vc label 0x%X (%s) still holds its old voice' % (label, nm))
        if label in SILENT_KEPT and n > SE.PLACEHOLDER_MAX * RATE:
            bad.append('vc label 0x%X (%s) is not silent' % (label, nm))
    return bad


# ---------------------------------------------------------------- main

def build(pl, fighter, table, out, previews=None):
    import minecraft_music as mm
    log = []
    tmp = tempfile.mkdtemp(prefix='yuya_vc_')
    exe_dsp = mm.dspenc()
    tab = open(table, 'rb').read()
    try:
        exe = SE.decoder(tmp)
        names = {v[0] for v in VC.values() if v[0]} | {v[0] for v in HS.values()}
        src = SE.asbr_tones(SE.battle_bank(pl), names, exe, tmp)
        snd = os.path.join(fighter, 'sound')
        vc = build_bank(open(os.path.join(snd, 'snd_vc_Yuya.nus3bank'), 'rb').read(), tab, VC_ROW, VC, src, exe_dsp,
                        log, silent_label=0x56)
        se = build_bank(open(os.path.join(snd, 'snd_se_Yuya.nus3bank'), 'rb').read(), tab, SE_ROW, HS, src, exe_dsp,
                        log)
    finally:
        if os.path.exists(exe_dsp):
            os.remove(exe_dsp)
        shutil.rmtree(tmp, ignore_errors=True)
    ac = os.path.join(fighter, 'script', 'animcmd')
    body = acmd.ACMDFile.load(os.path.join(ac, 'body', 'sound.bin'))
    body_scripts(body, SE.motions(os.path.join(ac, 'body', 'motion.mtable')), log)
    tico = acmd.ACMDFile.load(os.path.join(ac, 'weapon', 'tico', 'sound.bin'))
    tico_scripts(tico, log)
    bad = rules(body, tico, vc, tab)
    if bad:
        raise SystemExit('rules: ' + '; '.join(bad))
    files = {
        'fighter/yuya/sound/snd_vc_Yuya.nus3bank': vc,
        'fighter/yuya/sound/snd_se_Yuya.nus3bank': se,
        'fighter/yuya/script/animcmd/body/sound.bin': body.encode(),
        'fighter/yuya/script/animcmd/weapon/tico/sound.bin': tico.encode(),
    }
    for rel, data in files.items():
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(data)
    if previews:
        write_previews(vc, se, tab, previews, log)
    return log


PREVIEWS = (('vc', 0x30, 'jab1_atkSM_01'), ('vc', 0x3D, 'upb_skill_07'), ('vc', 0x41, 'stand_neutral_skill_13'),
            ('vc', 0x63, 'final_hha_01'), ('vc', 0x64, 'stand_on_styleOn_01'), ('vc', 0x51, 'launched_dmgL_01'),
            ('vc', 0x58, 'ko_dead_01'), ('vc', 0x43, 'taunt_gogogo_01'), ('vc', 0x5D, 'win1_ghha_01'),
            ('se', 0x2D, 'highway_star_STA_atkSM_01'), ('se', 0x36, 'highway_star_STA_atkSL_01'))


def write_previews(vc, se, table, out, log):
    """wavs of some lines as the game has them (IDSP decoded, at the tone volume)"""
    import fighter_own_bank as FB
    import lucario_spiritbomb_sound as L
    os.makedirs(out, exist_ok=True)
    tab = FB.Table(table)
    for bank, label, nm in PREVIEWS:
        data, row = (vc, VC_ROW) if bank == 'vc' else (se, SE_ROW)
        _n, vol, audio = L.tone_audio(data, tab.tones(row)[label])
        x = L.decode_idsp(audio)[:, 0] * 10 ** (vol / 20)
        p = os.path.join(out, 'yuya_voice_%s.wav' % nm)
        with wave.open(p, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(np.round(np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
        log.append('preview %s' % p)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if a[:1] == ['ids']:
        print('\n'.join('0x%x' % s for s in STOPS))
        return
    prev = None
    if '--previews' in sys.argv:
        prev = sys.argv[sys.argv.index('--previews') + 1]
        a.remove(prev)
    if len(a) != 5 or a[0] not in ('build', 'check'):
        sys.exit(__doc__)
    cmd, pl, fighter, table, out = a
    if cmd == 'build':
        print('\n'.join(build(pl, fighter, table, out, prev)))
        print('written', out)
        return
    tmp = tempfile.mkdtemp(prefix='yuya_vc_chk_')
    try:
        build(pl, fighter, table, tmp)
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
