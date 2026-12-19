#!/usr/bin/env python3
"""Labels for Yuya / Highway Star's params: what every value of his vl file and his fighter_param row does now.

Yuya (kind 0x4A) is on Rosalina's slot and Highway Star is her Luma article (tico, weapon kind 0x1AB), driven by our
MSC, so most of the names in Rosalina's sheet (reference/params/vl/Rosalina_and_Luma.csv) no longer say what a value
does. This writes, from the shipped files and the evidence below:

  reference/params/vl/Yuya_and_Highway_Star.csv   every value of fighter_param_vl_yuya.bin (the community sheet's
                                                  columns; tools/fighter_param_vl.py labels his file with it)
  OUT/Yuya_and_Highway_Star_labels.xlsx           the same, one sheet per section, plus his fighter_param row 74
                                                  and what is not in a param file (Highway Star's scripts, Yuya's
                                                  body script flags, the MSC constants)
  OUT/SmashForge/param_labels/*.ini               Smash Forge's PARAM editor labels (tools/forge_labels.py checks)

  python3 -I tools/yuya_param_labels.py --vl fighter_param_vl_yuya.bin --fp fighter_param.bin \\
      --body DATA/fighter/yuya/script/animcmd/body --tico DATA/fighter/yuya/script/animcmd/weapon/tico \\
      --out OUT [--csv reference/params/vl/Yuya_and_Highway_Star.csv]

--body / --tico: folders holding game.bin and motion.mtable (Yuya's, as shipped). Status of a value:
  Stand on stat                     a Stand-on stat (the executable answers his fighter_param stat from it)
  Highway Star: used                read for Highway Star from this file
  Yuya: used                        read for Yuya from this file
  Stand-off special                 used by a Stand-off special
  Unused now (Rosalina/Luma only)   nothing reads this file's copy for Yuya (Rosalina's / Luma's code only, or the
                                    game reads Rosalina's file for it)
  Unknown                           read by native code whose effect on Yuya / Highway Star is not traced
"""
import argparse
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import fighter_param_vl as V  # noqa: E402
import mtable as M  # noqa: E402
from yuya_stats_cave import STATS  # noqa: E402

YUYA = 74
ST_ON, ST_HS, ST_YU, ST_OFF, ST_UN, ST_UK = ('Stand on stat', 'Highway Star: used', 'Yuya: used', 'Stand-off special',
                                             'Unused now (Rosalina/Luma only)', 'Unknown')
STATUSES = [ST_ON, ST_HS, ST_YU, ST_OFF, ST_UN, ST_UK]
COLOR = {ST_ON: 'C6E0F5', ST_HS: 'E1D5F0', ST_YU: 'D5EDD5', ST_OFF: 'FCE4CC', ST_UN: 'E4E4E4', ST_UK: 'FFF2B3'}
TAG = {ST_ON: 'Stand on: ', ST_HS: 'HS: ', ST_YU: '', ST_OFF: 'Stand off: ', ST_UN: 'unused: ', ST_UK: '? '}

ROS_FILE = ('the game reads this from Rosalina\'s file (fighter_param_vl_rosetta.bin, her slot mgr+0x11B8), not this '
            'one: editing it there changes Rosalina\'s Luma / Power Star too')
GUARD = ('Rosalina\'s special status code that reads it runs only when the guard lines fall through (yuya.c: '
         '"if (yy_on())" Stand-on code, "if (yy_off_ok())" Stand-off code, else hers)')

# ---------------------------------------------------------------- vl evidence
M12 = {k: (idx, nm, d) for k, idx, nm, d in STATS}
M12_CAVE = ('tools/yuya_stats_cave.py (hook 0x02F1DBE4): while VAR_24 (Stand on) is set, fighter_param reads of these '
            'stats are answered from vl category 5 (this group, his custom slot\'s entry); tools/yuya_stats.py')
M14 = {0: 'H speed multiplier on startup', 1: 'V speed multiplier on startup', 7: 'native get_float (fn 0x02F74AD8)',
       14: 'native get_float (fn 0x02F74CD4 / 0x02F7532C)'}
M15_LIVE = ('his air down special (both Stands: yuya.c yy_lw_main 38097 / 38114, yy_fl_main 39024 / 39038, '
            'func_2250(.., 0x249, 0x24d, 0x6, 0x6a, 0x9)) sets kinetic 0x6A in the air; Rosalina\'s kinetic '
            'controller (vtable 0x10143544 -> 0x02F74CD0) reads 0x08000000 - 02 for 0x6A (native 0x02F751F4 / '
            '0x02F75208 / 0x02F752D8) while flag 0x20000078 is clear')
HS_GETTER = ('Highway Star\'s param getter (descriptor 0x04C2C438 +0x18 = 0x04C2C408, weapon_expand_append) reads '
             '[mgr+0x26D8]+0x158: Yuya\'s file, member m18 entry 0; it is his WorkModule category 4')
HS_M18 = {
    6: (ST_HS, 'high', 'HP: native weapon damage takes it off (0x031E6F70 in vtable +0xF4 fn 0x031E6F44; 0x031EC5DC '
        'in 0x031EC584; 0x031EC6B4 in 0x031EC64C). 9999 (phase 4; vanilla 50) keeps a hit from KOing him while he '
        'has a hurtbox (travel / split)'),
    8: (ST_HS, 'medium', 'native 0x031EC540 (fn 0x031EC518): the knockback he takes when hit (Luma: added %); the '
        'MSC pin (tico.c yy_pin) moves him back'),
    9: (ST_HS, 'low', 'native 0x031EC608: launch speed multiplier when hit; the MSC pin moves him back'),
    10: (ST_UK, 'low', 'native 0x031E6FC4 (vtable +0xF4 fn 0x031E6F44, his damage path); effect on Highway Star not '
         'traced'),
    24: (ST_UK, 'low', 'native 0x031E5BAC in the per-frame follow 0x031E4238 (vtable +0x74, still runs); the MSC pin '
         'sets his place each frame'),
    25: (ST_UK, 'low', 'native 0x031E5884 in the per-frame follow 0x031E4238 (vtable +0x74); also Luma MSC func_192 '
         '(dead); the MSC pin sets his place each frame'),
    28: (ST_UK, 'low', 'native 0x031E595C in the per-frame follow 0x031E4238 (vtable +0x74); the MSC pin sets his '
         'place each frame'),
    22: (ST_UK, 'low', 'native 0x031E558C / 0x031E5B7C (base register r20 = 0x14000016) in the per-frame follow '
         '0x031E4238 (vtable +0x74); the MSC pin sets his place each frame'),
    23: (ST_UK, 'low', 'native 0x031E5B94 (r20 + 1) in the per-frame follow 0x031E4238 (vtable +0x74); the MSC pin '
         'sets his place each frame'),
    29: (ST_UK, 'low', 'native 0x031E56F0 / 0x031E584C (r20 + 7) in the per-frame follow 0x031E4238 (vtable +0x74); '
         'also Luma MSC func_192 (dead); the MSC pin sets his place each frame'),
}
DEAD_TICO = {7: 'func_53', 11: 'func_66', 19: 'func_169', 20: 'func_169', 21: 'func_73', 29: 'func_192',
             30: 'func_205', 36: 'func_204', 37: 'func_204', 38: 'func_192', 47: 'func_202', 51: 'func_196'}
ROS_READS = {
    17: ('Crawl', 'Rosalina\'s fighter code 0x02F7281C reads [0x11B8]+0x144 / 0x148 for Yuya too (his crawl speeds)'),
    19: ('Highway Star (Rosalina\'s copy)', 'tico native 0x031E3380 / 0x031E3F4C / 0x031E46E4 (+0x164 / 168 / 16C), '
         '0x031E3AD4, and descriptor +0x10 getter 0x031EC7F0 (not remapped) read [0x11B8]+0x160'),
    20: ('Highway Star\'s hurtbox (Rosalina\'s copy)', 'tico hurtbox setup 0x031E347C (vtable +0x1C 0x031E3460) and '
         '0x031EC478 read [0x11B8]+0x180 / 0x17C'),
    21: ('Highway Star (Rosalina\'s copy)', 'tico native 0x031E3438 (struct, field 0x1B4) and 0x031E3898 (+0x1B0) '
         'read [0x11B8]+0x188..'),
    22: ('Luma subactions (Rosalina\'s copy)', 'tico native 0x031E684C reads [0x11B8]+0x1C4'),
    23: ('Luma (Rosalina\'s copy)', 'tico native 0x031E4684 reads [0x11B8]+0x1D4'),
    24: ('Luma attack modifiers (Rosalina\'s copy)', 'tico native 0x031E8A28 reads [0x11B8]+0x1E0..'),
    25: ('Luma attack modifiers (Rosalina\'s copy)', 'tico native 0x031E8A28 reads [0x11B8]+0x1F4..'),
    26: ('Star bits (Rosalina\'s copy)', 'tico native 0x031E3118 reads [0x11B8]+0x214; star bits are Luma\'s neutral '
         'special shots, which Highway Star never fires'),
    27: ('Star bits (Rosalina\'s copy)', 'tico native 0x031E3140 reads [0x11B8]+0x21C'),
    28: ('Power Star (Rosalina\'s copy)', 'Power Star code 0x02B4CDE8 / 0x02B4CE04 / 0x02B4CFA0 / 0x02B4EB34 / '
         '0x02B4EB50 read [0x11B8]+0x228..; his Final Smash is Rosalina\'s Power Star'),
    29: ('Power Star (Rosalina\'s copy)', 'Power Star code reads [0x11B8]+0x254'),
    30: ('Power Star (Rosalina\'s copy)', 'Power Star code reads [0x11B8]+0x264'),
    31: ('Power Star (Rosalina\'s copy)', 'Power Star code reads [0x11B8]+0x278'),
}
GROUP_NAMES = {0: 'Motions', 1: 'Idle animation odds', 2: 'Crouch idle odds', 3: 'Ground box (ECB) bones',
               4: 'Hurtboxes', 5: 'Unknown u32s', 6: 'Ledge-grab boxes', 7: 'Final Smash aura bones',
               8: 'Item attach points', 9: 'Gooey bomb attach points', 10: 'Unknown 7-float entries',
               11: 'Stat-boost modifiers', 12: 'Stand-on stats', 13: 'Side special (Rosalina)',
               14: 'Up special (Rosalina)', 15: 'Down special', 16: 'Category 4 value', 17: 'Crawl (Rosalina\'s file)',
               18: 'Highway Star', 19: 'Highway Star +0x160 (Rosalina\'s file)', 20: 'HS hurtbox (Rosalina\'s file)',
               21: 'HS +0x188 (Rosalina\'s file)', 22: 'Luma subactions (Rosalina\'s file)',
               23: 'Luma g20 (Rosalina\'s file)', 24: 'Luma g21 (Rosalina\'s file)', 25: 'Luma g22 (Rosalina\'s file)',
               26: 'Star bits (Rosalina\'s file)', 27: 'Star bits +0x21C (Rosalina\'s file)',
               28: 'Power Star (Rosalina\'s file)', 29: 'Power Star +0x254 (Rosalina\'s file)',
               30: 'Power Star +0x264 (Rosalina\'s file)', 31: 'Power Star +0x278 (Rosalina\'s file)'}
BODY_FIELDS = {1: ['motion', 'odds'], 2: ['motion', 'odds'], 3: ['bone', 'x', 'y', 'z'],
               4: ['x1', 'y1', 'z1', 'x2', 'y2', 'z2', 'radius', 'bone', 'part', 'height', 'unk', 'pool'],
               5: ['value'], 6: ['x', 'y', 'x2 / w', 'y2 / h'], 7: ['bone', 'x', 'y', 'height', 'width'],
               8: ['bone', 'x', 'y', 'z', 'rot x', 'rot y', 'rot z'],
               9: ['bone', 'x', 'y', 'z', 'rot x', 'rot y', 'rot z'],
               10: ['x', 'y', 'z', 'a', 'b', 'c', 'size'], 11: ['param ID', '?', 'multiplier', '?', '?', '?']}
M0_FIELDS = ['Loop flag', 'Blend frames', 'Cancel (IASA) frame', 'Intangible start', 'Intangible end',
             'No hitlag animation']
# Rosalina special motions Yuya plays (yuya.c yy_* code), as Stand-off specials (base slots; Stand on maps them to
# StandOn*) and the Final Smash (Rosalina's Power Star code)
OFF_MOTIONS = {0x211: 'neutral (held)', 0x215: 'neutral up release', 0x21D: 'neutral forward release',
               0x221: 'air neutral (held)', 0x225: 'neutral low release', 0x231: 'side', 0x235: 'air side',
               0x23D: 'up', 0x249: 'down', 0x24D: 'air down'}
FINAL_MOTIONS = {0x251: 'Final Smash (Rosalina\'s Power Star)', 0x252: 'Final Smash, air'}


def m0_motion_status(i, name):
    if not name:
        return ST_UN, 'empty slot (no motion in his motion table: never played)', 'high'
    if i in OFF_MOTIONS:
        return ST_OFF, 'Stand-off special: %s (Stand on plays its StandOn* slot instead, yy_standon_motion)' % \
            OFF_MOTIONS[i], 'high'
    if i in FINAL_MOTIONS:
        return ST_YU, FINAL_MOTIONS[i], 'medium'
    if 0x211 <= i <= 0x252:
        base = i - (i - 0x211) % 4
        if base in OFF_MOTIONS:
            return ST_UK, 'custom-move variant of %s: played only with a custom special slot (func_32\'s lookup)' % \
                OFF_MOTIONS[base], 'low'
        return ST_UN, 'Rosalina\'s special motion: no yy_* code plays it (her special code is behind the guards)', \
            'medium'
    if i >= 0x253:
        return ST_YU, 'Stand-on move (extra slot 0x253 - 0x269, tools/yuya_motion_cave.py stages 1 - 3)', 'high'
    return ST_YU, 'common motion', 'medium'


def m0_field_note(f, i):
    if f == 2:
        return ('the first frame he can act (0 = the motion\'s end); Ultimate-port rule, '
                'port_check C1; the Stand-off specials\' are their motions\' lengths (README "Stand-off specials")')
    return {0: 'non-zero: no loop (motion entry +6 bit 0x80)', 1: 'blend (transition) frames into this motion',
            3: 'intangibility start frame', 4: 'intangibility end frame', 5: 'disable hitlag animation'}[f]

# ---------------------------------------------------------------- the MSC's tunable values (README "Editing Yuya / Highway
# Star's params"): yuya.c / tico.c read them from this file. (member, field) -> (status, move, Forge name, description
# with units, the MSC function(s) that read it, the old constant). Fields picked so that nothing else reads them (SAFE_*)
VL_SRC = ('yuya.c reads it through his WorkModule (category %d = this group, his custom slot\'s entry: keep the 4 '
          'entries alike)')
HS_SRC = ('tico.c (Highway Star) reads it through his WorkModule category 4 (his param getter 0x04C2C408: this file\'s '
          'm18 entry 0)')
HS_OWNER = ('; Highway Star reads it too: tico native 0x031E358C (Luma class vtable 0x101833C4 +0x20) copies his owner\'s '
            'WorkModule categories 2, 3, 5 - 8 into his, so his category 8 is Yuya\'s')
SAFE_Y8 = ('nothing else reads it for Yuya: no category-8 read of fields 5 - 17 in Rosalina\'s native code (her code '
           'unit 0x02F70DC4 - 0x02F76D00, every function her data 0x101431A0 - 0x10143608 reaches) or in yuya.c '
           '(Rosalina\'s down special reads fields 0 - 4 only); not in the stat-boost list (group 12)')
SAFE_Y5 = ('nothing else reads it for Yuya: no native read in Rosalina\'s code; only Luma\'s dead MSC (tico.c func_257: '
           'yy_register replaces every status) and Rosalina\'s neutral code never touch field 15')
SAFE_HA = ('nothing else reads it: no constant or base-register read of this ID in the Luma / tico native code '
           '(0x031E0000 - 0x031F8000); Luma\'s MSC reads it only in dead functions, if at all')
SAFE_HB = ('nothing else reads it for Highway Star: tico native reads it only in Luma\'s kinetic class (vtable '
           '0x101838D8: 0x031ECDFC / 0x031EEC7C switch on the kinetic type, 0x21 - 0x31, 2, 0x20) and Highway Star\'s '
           'kinetic is always 5 (tico.c yy_pre: StatusModule(5, 5, 2, ...))')
SET_B = {13, 14, 15, 16, 17, 18, 31, 32, 33, 34, 35, 37, 41, 42, 43, 44, 45, 46, 48, 49, 50, 53}
ASBR = 'ASBR units (cm: x 0.1 = Smash units, x Yuya\'s size)'
SPD = ('ASBR cm per 1/30 s (Smash units a frame = this / 20, x his size; his distance = this x 0.5 a frame over the '
       'move\'s window)')
TUNABLE = {
    (12, 15): (ST_OFF, 'Down special (Stand off)', 'Stand off: drain tick interval',
               'frames between two drain ticks (a tick deals field 13 of group 16 x 0.4 x this / 2 %, heals Yuya '
               'field 14 x 0.4 x this / 2 as gray health). Default 20', 'yuya.c yy_dr_every()', '20'),
    (15, 5): (ST_YU, 'Stand toggle', 'Stand toggle: switch frame',
              'frames: the Stand turns on / off on this frame of the toggle (shield + special, or special in the air '
              'dodge\'s first frames). Default 6', 'yuya.c yy_toggle_startup()', '6'),
    (15, 11): (ST_YU, 'Stand toggle', 'Stand toggle: total frames',
               'frames: Yuya can act again from this frame of the toggle (its lag). Default 16',
               'yuya.c yy_toggle_total()', '16'),
    (15, 6): (ST_YU, 'Up special', 'Up special: shortest travel',
              'units (x his size): Highway Star\'s up special travel uncharged (Stand on); also where its flight '
              'speed is slowest (fields 35 / 37 of group 17). Default 40 (README "Stand-on tuning"; was 33)',
              'yuya.c yy_hi_dist_min(), tico.c yy_tv_dmin()', '40'),
    (15, 8): (ST_YU, 'Up special', 'Up special: longest travel',
              'units (x his size): Highway Star\'s up special travel at full charge, Stand on (charged over 40 '
              'frames: yuya.c yy_hi_on_charge_max). Default 110 (README "Stand-on tuning"; was 139.297 for both '
              'Stands: the Stand off keeps 139.297, the MSC constant yy_hio_dist_max / tico.c yy_tvo_dmax)',
              'yuya.c yy_hi_dist_max(), tico.c yy_tv_dmax()', '110'),
    (15, 9): (ST_OFF, 'Up special (Stand off)', 'Stand off: up special shortest travel',
              'units (x his size): the Stand-off up special\'s travel uncharged (ASBR SPA_04\'s M travel); its flight '
              'speed goes from 1 (here) to 2 a frame (the longest travel, 139.297: yuya.c yy_hio_dist_max; bug 1216: '
              'was 0.5 - 1.5; tico.c yy_tvo_speed_l / _h). Default 23.5',
              'yuya.c yy_hio_dist_min(), tico.c yy_tvo_speed_of()', '23.5'),
    (15, 10): (ST_OFF, 'Side special (Stand off)', 'Stand off: side stomps, nearest',
               'units (x his size) ahead of Yuya where the footprints stomp uncharged. Default 13',
               'yuya.c yy_fs_dmin()', '13'),
    (15, 12): (ST_OFF, 'Side special (Stand off)', 'Stand off: side stomps, farthest',
               'units (x his size) ahead of Yuya where the footprints stomp at full charge. Default 69.6',
               'yuya.c yy_fs_dmax()', '69.6'),
    (15, 13): (ST_OFF, 'Down special (Stand off)', 'Stand off: drain amount',
               'AbsorbLifeDamage: ASBR health taken from the caught fighter a tick of 1/30 s (Smash % a frame = this '
               'x 0.4 / 2, dealt every field 15 of group 13 frames). Default 0.2', 'yuya.c yy_dr_absorb()', '0.2'),
    (15, 14): (ST_OFF, 'Down special (Stand off)', 'Stand off: drain heal',
               'AbsorbLifeRecover: ASBR health Yuya gets back a tick as gray health (Smash % = this x 0.4 / 2 a '
               'frame). Default 0.2', 'yuya.c yy_dr_recover()', '0.2'),
    (15, 15): (ST_OFF, 'Down special (Stand off)', 'Stand off: gray health recovery',
               'cureLifeRecoverValue: ASBR health a tick the gray health comes back into his % (Smash % a frame = '
               'this x 0.4 / 2). Default 1', 'yuya.c yy_gr_recover_cmn()', '1'),
    (15, 16): (ST_OFF, 'Down special (Stand off)', 'Stand off: gray health delay',
               'frames after the last drain tick before the gray health starts coming back (whole frames). '
               'Default 180', 'yuya.c yy_gr_delay()', '180'),
    (15, 17): (ST_YU, 'Specials', 'Specials: max charge frames',
               'frames special can be held to charge: Stand-on side special, Stand-off neutral, side and up '
               'specials (whole frames; the Stand-on up special\'s is 40, yuya.c yy_hi_on_charge_max: README '
               '"Stand-on tuning"). Default 60',
               'yuya.c yy_s_charge_max(), yy_hi_charge_max(), yy_fn_charge_max(), yy_fs_charge_max()', '60'),
}
for _f, _c, _mv, _v, _w in ((0, 'forward', 'preset', 40, 'every motion without its own (the STAND_MODE preset); with '
                             'field 47 on he stands hypot(forward, sideways) in front'),
                            (1, 'up', 'preset', 10, 'every motion without its own'),
                            (2, 'sideways', 'preset', 50, 'every motion without its own; ASBR\'s depth, turned into '
                             'distance in front by field 47'),
                            (3, 'forward', 'dash attack', 50, 'blended in over Yuya\'s frames 4.44 - 13.33'),
                            (4, 'up', 'dash attack', -10, 'blended in over Yuya\'s frames 4.44 - 13.33'),
                            (11, 'sideways', 'dash attack', 30, 'blended in over Yuya\'s frames 4.44 - 13.33'),
                            (12, 'forward', 'down smash', 80, 'Yuya\'s frames 9.33 - 19.33, back over 4'),
                            (19, 'up', 'down smash', 10, 'Yuya\'s frames 9.33 - 19.33, back over 4'),
                            (20, 'sideways', 'down smash', 50, 'Yuya\'s frames 9.33 - 19.33, back over 4'),
                            (21, 'forward', 'forward air', 50, 'blended in over Yuya\'s frames 0 - 10'),
                            (26, 'up', 'forward air', -40, 'blended in over Yuya\'s frames 0 - 10'),
                            (27, 'sideways', 'forward air', 50, 'blended in over Yuya\'s frames 0 - 10'),
                            (30, 'forward', 'up special', 50, 'Stand-on up special: Yuya\'s frames 10.08 - 52.73'),
                            (36, 'up', 'up special', 20, 'Stand-on up special: Yuya\'s frames 10.08 - 52.73')):
    TUNABLE[(18, _f)] = (ST_HS, 'Highway Star (Stand on)', 'HS: %s offset, %s' % (_mv, _c),
                         'his place from Yuya, %s, %s: %s. Default %g' % (_c, ASBR, _w, _v),
                         'tico.c yy_live() (yy_vl(%d))' % _f, '%g' % _v)
for _f, _mv, _v, _w in ((54, 'forward tilt', 30, 'Yuya\'s frames 3 - 9 (90 out)'),
                        (13, 'forward smash', 25, 'Yuya\'s frames 5.33 - 11.33 (75 out)'),
                        (14, 'dash attack 1', 15, 'Yuya\'s frames 13.33 - 17.78'),
                        (15, 'dash attack 2', 70, 'Yuya\'s frames 17.78 - 21.11'),
                        (16, 'dash attack 3', 40, 'Yuya\'s frames 21.11 - 27.78'),
                        (17, 'dash attack 4', 10, 'Yuya\'s frames 27.78 - 37.11'),
                        (18, 'side special uncharged', 5, 'Yuya\'s frames 6.4 - 51.43; the speed is this + field 31 x '
                         'the charge'),
                        (31, 'side special, added at full charge', 30, 'the speed is field 18 + this x the charge'),
                        (32, 'down special 1', 5, 'Yuya\'s frames 5 - 10'),
                        (33, 'down special 2', 10, 'Yuya\'s frames 10 - 12.5'),
                        (34, 'down special 3', 12, 'Yuya\'s frames 12.5 - 24.5')):
    TUNABLE[(18, _f)] = (ST_HS, 'Highway Star (Stand on)', 'HS: travel speed, %s' % _mv,
                         'how fast he goes off on his own in this move, %s: %s. Default %g' % (SPD, _w, _v),
                         'tico.c yy_trav_out() (yy_vl(%d))' % _f, '%g' % _v)
for _k, _v in {
        52: (ST_HS, 'Highway Star (Stand on)', 'HS: command grab reach',
             'how far forward he goes in the Stand-on neutral (the command grab), %s. Default 90' % ASBR,
             'tico.c yy_n_travel()', '90'),
        35: (ST_HS, 'Highway Star (Stand on)', 'HS: up special flight speed, uncharged',
             'Smash units a frame (x Yuya\'s size) at the shortest travel (group 16 field 6): ASBR SPA_S_11\'s M speed '
             '(bug 1216: was 1, too slow). Default 1.5',
             'tico.c yy_tv_speed_l()', '1.5'),
        37: (ST_HS, 'Highway Star (Stand on)', 'HS: up special flight speed, full',
             'Smash units a frame (x Yuya\'s size) at the longest travel (group 16 field 8) (bug 1216: was 2, too slow). '
             'Default 3',
             'tico.c yy_tv_speed_h()', '3'),
        41: (ST_HS, 'Highway Star (Stand on)', 'HS: up special ledge box, front',
             'Smash units (x Yuya\'s size) ahead of his feet along his way that he finds a ledge in. Default 15',
             'tico.c yy_tv_box_front()', '15'),
        42: (ST_HS, 'Highway Star (Stand on)', 'HS: up special ledge box, back',
             'Smash units (x Yuya\'s size) behind his feet. Default 9', 'tico.c yy_tv_box_back()', '9'),
        43: (ST_HS, 'Highway Star (Stand on)', 'HS: up special ledge box, top',
             'Smash units (x Yuya\'s size) over his feet (its bottom, 4 under them, stays in tico.c). Default 23',
             'tico.c yy_tv_box_high()', '23'),
        44: (ST_HS, 'Highway Star (Stand on)', 'HS: smash charge shake',
             'Smash units (x Yuya\'s size) he is put to each side in turn every frame while a Stand-on smash '
             'charges. Default 0.3', 'tico.c yy_shake_amp()', '0.3'),
        47: (ST_HS, 'Highway Star (Stand on)', 'HS: sideways offset counts as distance',
             'switch (1 / 0): 1 the sideways (ASBR depth) offsets are turned into distance in front of Yuya '
             '(hypot(forward, sideways)); 0 dropped. Default 1', 'tico.c yy_flatten_depth()', '1'),
        45: (ST_OFF, 'Neutral special (Stand off)', 'Stand off: neutral kick distance',
             'Smash units (x Yuya\'s size) the footprints\' kick lands farther along the aim at full charge '
             '(charge x this). Default 40', 'tico.c yy_fn_dist()', '40'),
        46: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner speed',
             'Smash units a frame (x Yuya\'s size) the footprints run. Default 1.5', 'tico.c yy_fd_speed()', '1.5'),
        48: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner turn',
             'how fast the runner turns to its target: its speed change a frame (Smash units, x his size). '
             'Default 0.2', 'tico.c yy_fd_turn()', '0.2'),
        49: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner leap distance',
             'Smash units (x his size): it leaps at a target this near sideways. Default 15', 'tico.c yy_fd_leap_x()',
             '15'),
        50: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner leap speed',
             'Smash units a frame (x his size) of the leap. Default 1.25', 'tico.c yy_fd_leap_speed()', '1.25'),
        53: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner reach',
             'Smash units (x his size) sideways it catches a fighter in (16 high from his feet). Default 5',
             'tico.c yy_fd_reach()', '5'),
        38: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner lifetime',
             'frames it runs at most; 0 = no limit (ASBR\'s has none). Default 0', 'tico.c yy_fd_life()', '0'),
        39: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner leap frames',
             'frames the leap flies before it falls (0.75 a frame, gravity 0.05). Default 14',
             'tico.c yy_fd_leap_max()', '14'),
        40: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner print interval',
             'frames between two of its prints on the ground. Default 6', 'tico.c yy_fd_trail()', '6'),
        51: (ST_OFF, 'Down special (Stand off)', 'Stand off: down runner stopped by shield',
             'switch (1 / 0): 1 a shield ends it; 0 it catches through a shield (ASBR: unblockable). Default 0',
             'tico.c yy_fd_guard()', '0')}.items():
    TUNABLE[(18, _k)] = _v


def tunable(mi, f, path):
    """a TUNABLE row -> (status, move, meaning, confidence, evidence), and its Forge name"""
    st, move, name, desc, fn, old = TUNABLE[(mi, f)]
    if mi == 18:
        src = HS_SRC
        safe = SAFE_HB if f in SET_B else SAFE_HA
    else:
        src = VL_SRC % {12: 5, 15: 8}[mi] + (HS_OWNER if 'tico.c' in fn else '')
        safe = SAFE_Y5 if mi == 12 else SAFE_Y8
    ev = '%s: %s (was the MSC constant %s); %s' % (fn, src, old, safe)
    return (st, move, '%s: %s' % (name, desc), 'high', ev), name


def classify(path, mi, entry, f, val, comm):
    """-> (status, move, meaning, confidence, evidence)"""
    cdesc = (comm.get('Description') or '').split(' -- code: ')[0]
    if (mi, f) in TUNABLE:
        return tunable(mi, f, path)[0]
    if mi == 12:
        if f in M12:
            idx, nm, d = M12[f]
            return (ST_ON, 'Stand-on stats', 'Stand on: %s (fighter_param 0x%02X %s while the Stand is on; any '
                    'negative value = the same as Stand off). Keep the 4 entries alike (custom slots)' % (d, idx, nm),
                    'high',
                    M12_CAVE + '; Rosalina: %s' % (cdesc or '-'))
        if f == 4:
            return (ST_UN, 'Stand-on stats', 'not a stat (Rosalina: max charge time). The Stand-off neutral uses '
                    'group 16 field 17 (Specials: max charge frames) instead', 'medium',
                    'read only by Rosalina\'s neutral special code (yuya.c func_2259 / 2265 / 2270); ' + GUARD +
                    '; tools/yuya_stats_cave.py leaves slot 4 out')
        return (ST_UN, 'Stand-on stats', 'not a stat (u32); Rosalina: %s' % (cdesc or 'unnamed'), 'medium',
                'read only by Luma\'s neutral special MSC (tico.c func_257, dead: tico.c yy_register replaces every '
                'status); no native read found')
    if mi == 13:
        return (ST_UN, 'Side special (Rosalina)', 'Rosalina\'s side special: %s' % (cdesc or 'unnamed'), 'medium',
                'no yy_* read; ' + GUARD + ' (status 0x153 func_2277); Luma\'s readers tico.c func_266 / 267 are dead')
    if mi == 14:
        if f == 3:
            return (ST_UK, 'Up special (Rosalina)', 'Rosalina\'s up special field 3 (unnamed)', 'low',
                    'tico native 0x031E86F0 (vtable +0x5C fn 0x031E7144, still runs) reads 0x07000003; where '
                    'Highway Star\'s category 7 comes from is not traced')
        ev = GUARD + ' (status 0x154 func_2283 / 2285 / 2288 / 2296)'
        if f in M14:
            ev = ('native read only in Rosalina\'s kinetic types 0x66 - 0x68 / status 0x15B (her up special) and '
                  'Luma kinetic types Highway Star never uses')
        return (ST_UN, 'Up special (Rosalina)', 'Rosalina\'s up special: %s' % (cdesc or 'unnamed'), 'medium', ev)
    if mi == 15:
        if f <= 2:
            mean = ['aerial horizontal speed multiplier', 'aerial vertical speed multiplier',
                    'gravity at the start'][f]
            return (ST_YU, 'Down special', 'his air down special (both Stands, kinetic 0x6A): %s (first use in an '
                    'airtime only)' % mean, 'medium', M15_LIVE)
        ev = GUARD + ' (status 0x155 func_2298: SearchModule)' if f in (3, 4) else 'no read found'
        return (ST_UN, 'Down special', 'Rosalina\'s down special: %s' % (cdesc or 'unnamed'), 'medium', ev)
    if mi == 16:
        return (ST_UK, 'Category 4 value', 'WorkModule 0x04000000 for Yuya (Rosalina: unnamed, 4.5)', 'low',
                'copied into category 4 (0x02F1BF88); no read found in yuya.c or native')
    if mi == 18:
        nm = cdesc or 'unnamed'
        if f in HS_M18:
            st, conf, ev = HS_M18[f]
            return (st, 'Highway Star', 'Highway Star: %s' % nm, conf, HS_GETTER + '; ' + ev)
        if f in DEAD_TICO:
            ev = 'read only by Luma\'s MSC (tico.c %s, dead: yy_register replaces every status)' % DEAD_TICO[f]
        else:
            ev = 'no read found (tico.c reads none live; no native constant-ID read)'
        return (ST_UN, 'Highway Star', 'Luma: %s' % nm, 'medium', HS_GETTER + '; ' + ev)
    if mi in ROS_READS:
        move, ev = ROS_READS[mi]
        return (ST_UN, move, '%s. %s' % (cdesc or 'unnamed', ROS_FILE[0].upper() + ROS_FILE[1:]), 'high', ev)
    raise SystemExit('no rule for %s' % path)


def body_status(mi):
    """m1 - m11 (groups 2 - 12): read for Yuya from his own file (kind-indexed loaders)"""
    if mi in (5, 10):
        return ST_UK, 'low'
    return ST_YU, 'medium' if mi in (1, 2, 7, 8, 9, 11) else 'high'


# ---------------------------------------------------------------- inputs
def forge_entry_names(path):
    """group-1 entry names of a Smash Forge vl label file (its fighter_param_vl_xxx.ini), for slots whose hash has
    no known name"""
    if not path:
        return {}
    txt = open(path, encoding='utf-8', errors='replace').read().replace('\r', '')
    return {int(e): n.split(' (')[0].strip() for e, n in
            re.findall(r'\[Entry\]\ngroup=1\nentry=(\d+)\nname=([^\n]*)', txt)}


def mt_names(folder, extra=(), fallback=None, common=True):
    voc, _ = M.vocabulary()
    for line in open(os.path.join(HERE, 'Sm4shCommand', 'SM4SHCommand', 'ModAnimNames.txt'), encoding='utf-8',
                     errors='replace'):
        s = line.split('->')[0].strip()
        if s and not s.startswith(('//', '#', '[')) and '=' not in s:
            voc.setdefault(M.crc(s), s)
    for s in extra:
        voc.setdefault(M.crc(s), s)
    t = M.read(os.path.join(folder, 'motion.mtable'))
    fallback = fallback or {}
    return t, [(voc.get(h) or (common and M.common_name(i)) or (fallback[i] + '?' if i in fallback else '')
                or 'hash 0x%08X' % h)
               if h else '' for i, h in enumerate(t)]


def hs_pairs():
    """tico.c yy_hs_motion: [(yuya motion, hs motion, comment)]"""
    src = open(os.path.join(ROOT, 'fighters', 'yuya', 'weapons', 'tico.c')).read().split('\n')
    i = next(k for k, l in enumerate(src) if l.startswith('int yy_hs_motion('))
    out, m = [], None
    for k in range(i, len(src)):
        if src[k].startswith('}'):
            break
        a = re.match(r'\s*if \(m == (0x[0-9a-f]+)\)', src[k])
        if a:
            m = int(a.group(1), 16)
        b = re.match(r'\s*return (0x[0-9a-f]+);\s*//\s*(.*)', src[k])
        if b and m is not None:
            out.append((m, int(b.group(1), 16), b.group(2).strip(), k + 1))
            m = None
    return out, i + 1


def consts():
    out = []
    for rel in ('fighters/yuya/yuya.c', 'fighters/yuya/weapons/tico.c'):
        L = open(os.path.join(ROOT, rel)).read().split('\n')
        i = 0
        prev = ''
        while i < len(L):
            m = re.match(r'^(int|float)\s+(yy_\w+)\(\)\s*$', L[i])
            if m and i + 3 < len(L) and L[i + 1].strip() == '{' and L[i + 3].startswith('}'):
                r = re.match(r'^return\s+(-?(?:0x[0-9a-fA-F]+|[0-9.]+)f?);\s*(?://\s*(.*))?$', L[i + 2].strip())
                if r:
                    k, com = i - 1, []
                    while k >= 0 and L[k].startswith('//'):
                        com.insert(0, L[k][2:].strip())
                        k -= 1
                    c = ' '.join(com)
                    if r.group(2):
                        c = (c + ' ' if c else '') + r.group(2)
                    out.append({'file': rel, 'line': i + 1, 'type': m.group(1), 'name': m.group(2),
                                'value': r.group(1).rstrip('f') if not r.group(1).startswith('0x') else r.group(1),
                                'comment': c, 'group_comment': prev if not c else ''})
                    if c:
                        prev = c
                i += 4
                continue
            i += 1
    return out


def const_unit(c):
    n, t = c['name'], (c['comment'] + ' ' + c['group_comment']).lower()
    if n in ('yy_flatten_depth', 'yy_rush_free', 'yy_rush_last_in', 'yy_hi_ledge_ground', 'yy_dr_heal',
             'yy_fp_end_on_hit', 'yy_dr_end_on_throw', 'yy_fd_guard'):
        return 'switch (1 / 0)'
    if 'degree' in t or n.endswith(('_tilt', '_aim')):
        return 'degrees'
    if n.endswith(('_f', '_first', '_last', '_max', '_delay', '_len', '_every', '_frames', '_wait', '_startup',
                   '_total', '_window', '_grace', '_life', '_trail', '_spawn_f')) or 'frames' in n:
        return 'frames'
    if 'speed' in n or n.endswith(('_grav', '_fall', '_turn', '_drop')):
        return 'units / frame (x his size)' if 'size' in t else 'units / frame'
    if n.startswith(('yy_dr_', 'yy_gr_')):
        return '% / health ratio'
    if n.endswith(('_amp', '_stick')):
        return 'ratio'
    return 'units (x his size)' if 'size' in t else 'units'


def const_status(c):
    n, f = c['name'], c['file']
    if n.startswith(('yy_fn_', 'yy_fs_', 'yy_fl_', 'yy_fd_', 'yy_fp_', 'yy_hio_', 'yy_tvo_', 'yy_dr_', 'yy_gr_',
                     'yy_dh_')):
        return ST_OFF
    if f.endswith('tico.c'):
        return ST_HS
    return ST_YU


# ---------------------------------------------------------------- scripts
def fmt_cmd(c):
    s = str(c)
    return re.sub(r'Variable=var ', '', s)


def summarize(cmds, keep_hit=True):
    """[(frame, text)] of a script, the Stand Rush cue folded, consecutive equal items merged into ranges"""
    items, fr, k = [], 0.0, 0
    while k < len(cmds):
        c = cmds[k]
        n = c.name
        if n == 'FRAME':
            fr = c.params[0]
        elif n == 'WAIT':
            fr += c.params[0]
        elif n == 'Float_Var_Compare':
            body = []
            j = k + 2
            while j < len(cmds) and cmds[j].name not in ('FRAME', 'WAIT', 'Script_End', 'Float_Var_Compare'):
                body.append(fmt_cmd(cmds[j]))
                j += 1
            items.append((fr, 'if %s == %g: %s' % ('0x%08X' % c.params[0], c.params[2], '; '.join(body))))
            k = j
            continue
        elif n in ('Script_End', 'True', 'Else', 'End_If'):
            pass
        elif n in ('Special_Hitbox', 'Hitbox', 'Extended_Special_Hitbox') and not keep_hit:
            items.append((fr, 'hitbox'))
        else:
            items.append((fr, fmt_cmd(c)))
        k += 1
    out = []
    for fr, t in items:
        if out and out[-1][2] == t and fr in (out[-1][1] + 1, out[-1][1]):
            out[-1][1] = fr
        else:
            out.append([fr, fr, t])
    return ['%s: %s' % ('f%g' % a if a == b else 'f%g-%g' % (a, b), t) for a, b, t in out]


def hit_summary(cmds):
    fr, frames, dmg, n = 0.0, [], [], 0
    for c in cmds:
        if c.name == 'FRAME':
            fr = c.params[0]
        elif c.name == 'WAIT':
            fr += c.params[0]
        elif 'Hitbox' in c.name and 'Remove' not in c.name and 'Change' not in c.name:
            n += 1
            frames.append(fr)
            dmg.append(c.params[3])
    if not n:
        return 0, '', ''
    return n, 'f%g - f%g' % (min(frames), max(frames)), ' / '.join('%g' % d for d in sorted(set(dmg)))


# ---------------------------------------------------------------- build
def forge_positions(data):
    """flat value index -> (forge group 0-based, value index in the group) as SALT's ParamFile parses the file"""
    sz = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 4}
    p, g, pos, groups, cur = 8, -1, [], [], None
    while p < len(data):
        t = data[p]
        p += 1
        if t == 0x20:
            if cur and cur[1]:
                groups.append(cur)
            cur = [int.from_bytes(data[p:p + 4], 'big'), 0]
            p += 4
            g += 1
            continue
        if t == 8:
            p += 4 + int.from_bytes(data[p:p + 4], 'big')
        else:
            p += sz[t]
        pos.append((len(groups), cur[1]))
        cur[1] += 1
    groups.append(cur)
    out = []
    for gi, k in pos:
        cnt, n = groups[gi]
        es = n // cnt if cnt else 1
        out.append((gi, k // es if es else 0, k % es if es else k, k >= es * cnt))
    return out, groups


def short(s, n=60):
    s = re.sub(r'\s+', ' ', s).strip()
    return s if len(s) <= n else s[:n - 3].rstrip() + '...'


def build(a):
    data = open(a.vl, 'rb').read()
    vf = V.load(a.vl, 'rosetta')
    comm = {}
    for r in csv.DictReader(open(os.path.join(V.REF, 'Rosalina_and_Luma.csv'), newline='', encoding='utf-8')):
        comm[r['Path']] = r
    gen = {r['Path']: r for r in csv.DictReader(open(os.path.join(V.REF, 'General.csv'), newline='', encoding='utf-8'))}
    _bt, bnames = mt_names(a.body, ['SpecialNReturn', 'SpecialAirNReturn'] +
                           ['Special%sReturn_c%d' % (x, k) for x in ('N', 'AirN') for k in (2, 3, 4)],
                           forge_entry_names(a.forge_names))
    fpos, fgroups = forge_positions(data)
    leaves = list(vf.leaves())
    assert len(leaves) == len(fpos), (len(leaves), len(fpos))
    gmap = {v: k for k, v in vf.groups().items()}

    rows = []           # dicts, one per value (m12 - m15 / m26 per field, entries in Default / Custom1-3)
    seen_star = {}
    for n, (path, tok, top, entry, f) in enumerate(leaves):
        fg, fe, fv, hidden = fpos[n]
        forge = 'Group [%d] > Entry [%d] > %d%s' % (fg + 1, fe, fv, ' (not shown: past the last whole entry)'
                                                    if hidden else '')
        g = gmap.get('m%d' % top)
        group = str(g) if g else '%d+' % max(gg for gg, mm in vf.groups().items()
                                             if int(re.match(r'm(\d+)', mm).group(1)) < top)
        lid = V.leaf_id('rosetta', path, tok)
        if top == 18 and lid is not None:
            lid = (lid & 0x10000000) | 0x04000000 | (lid & 0xFFFF)
        starp = re.sub(r'\[\d+\]', '[*]', path, count=1) if top in (12, 13, 14, 15, 26) else path
        cm = comm.get(starp) or comm.get(path) or {}
        if top == 0:
            mname = bnames[entry] if entry < len(bnames) else ''
            st, why, conf = m0_motion_status(entry, mname)
            move = '0x%03X %s' % (entry, mname or '(empty)')
            mean = '%s: %s. %s' % (M0_FIELDS[f], m0_field_note(f, entry), why)
            ev = gen['m0[*].%d' % f]['Evidence'] + '; loader copies Yuya\'s own file (kind 0x4A slot, kind_expand)'
            conf = min(conf, gen['m0[*].%d' % f]['Confidence'], key=['high', 'medium', 'low'].index) if f != 2 else conf
            label = '%s%s' % (TAG[st], M0_FIELDS[f])
        elif top <= 11:
            st, conf = body_status(top)
            gr = gen['m%d[*]' % top]
            move = GROUP_NAMES[top]
            mean = '%s: entry %d, field %d. %s' % (gr['Name'], entry, f, gr['Description'])
            ev = gr['Evidence'] + '; read from Yuya\'s own file (kind-indexed loader, his slot mgr+0x26D8)'
            fn = BODY_FIELDS[top][f] if f < len(BODY_FIELDS[top]) else 'f%d' % f
            label = '%s%s: %s' % (TAG[st], GROUP_NAMES[top], fn)
            mean = mean.replace('field %d.' % f, 'field %d (%s).' % (f, fn), 1)
            if top == 11 and f == 0:
                v = tok.value
                tgt = ''
                if (v >> 24) & 0xF == 5 and (v & 0xFFFF) in M12:
                    tgt = 'Stand-on %s (vl g13 field %d)' % (M12[v & 0xFFFF][1], v & 0xFFFF)
                elif (v >> 24) & 0xF in (6, 7, 8):
                    tgt = 'a Rosalina special param (unused for Yuya)'
                mean += ' This entry scales 0x%08X%s.' % (v, ': ' + tgt if tgt else '')
                m11name = 'scales 0x%08X%s' % (v, ' (%s)' % tgt.split(' (')[0] if tgt else '')
        else:
            if starp in seen_star:
                r = seen_star[starp]
                r['vals'][entry] = tok.text()
                continue
            st, move, mean, conf, ev = classify(path, top, entry, f, tok, cm)
            sp = re.sub(r'\[[\d*]+\]', '', path if top not in (12, 13, 14, 15, 26) else starp)
            if top == 12 and f in M12:
                nm = M12[f][2]
            elif top == 15 and f <= 2:
                nm = 'air down special: ' + ['H speed mult', 'V speed mult', 'gravity at start'][f]
            else:
                nm = (cm.get('Description') or '').split(' -- code: ')[0].strip()
                nm = nm if nm and not nm.startswith('[auto]') else ''
            if (top, f) in TUNABLE:
                label = '%s %s' % (TUNABLE[(top, f)][2], sp)
            elif top in ROS_READS:
                label = 'unused (Rosalina file): %s %s' % (short(nm or move.replace(" (Rosalina's copy)", ''), 34), sp)
            else:
                label = '%s%s %s' % (TAG[st], short(nm or move.replace(' (Rosalina)', '') + ' value', 40), sp)
        row = {'Group': group, 'Name': str(f), 'Move': move,
               'Variable ID': '0x%08X' % lid if lid is not None else '', 'vals': {entry if starp != path else 0:
                                                                                  tok.text()},
               'Type': V.TNAME[tok.t], 'Description': mean, 'Comment': st, 'Confidence': conf, 'Evidence': ev,
               'Path': starp if starp != path else path, 'status': st, 'label': label, 'forge': forge,
               'fpos': (fg, fe, fv, hidden), 'top': top, 'entry': entry, 'field': f,
               'community': (cm.get('Description') or '').split(' -- code: ')[0],
               'm11name': m11name if top == 11 and f == 0 else ''}
        if starp != path:
            seen_star[starp] = row
            row['fpos_all'] = []
        rows.append(row)
    # forge positions of every entry of the [*] rows
    for n, (path, tok, top, entry, f) in enumerate(leaves):
        if top in (12, 13, 14, 15, 26):
            seen_star[re.sub(r'\[\d+\]', '[*]', path, count=1)]['fpos_all'].append(fpos[n])
    for r in seen_star.values():
        ps = r['fpos_all']
        if len({(g, v) for g, _e, v, _h in ps}) == 1:
            r['forge'] = 'Group [%d] > Entries [0]-[%d] > %d' % (ps[0][0] + 1, len(ps) - 1, ps[0][2])
        else:
            r['forge'] = ', '.join('Group [%d] > Entry [%d] > %d' % (g + 1, e, v) for g, e, v, _h in ps)
    return rows, fgroups, bnames


def write_csv(rows, path):
    cols = ['Group', 'Name', 'Move', 'Variable ID', 'Default', 'Custom1', 'Custom2', 'Custom3', 'Type', 'Description',
            'Comment', 'Confidence', 'Evidence', 'Path']
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            v = r['vals']
            w.writerow([r['Group'], r['Name'], r['Move'], r['Variable ID'], v.get(0, ''), v.get(1, ''), v.get(2, ''),
                        v.get(3, ''), r['Type'], r['Description'], '%s; Smash Forge: %s' % (r['status'], r['forge']),
                        r['Confidence'], r['Evidence'], r['Path']])


def fp_rows(fp_path):
    import fighter_param as F
    pf = F.ParamFile(fp_path)
    pos = [i for i, e in enumerate(pf.entries()) if e[0].v == YUYA]
    assert len(pos) == 1
    vals = list(pf.entry(YUYA))
    labels = {int(r['index']): r for r in csv.DictReader(open(os.path.join(ROOT, 'reference', 'params',
                                                                             'fighter_param.csv'), newline=''))}
    stat_of = {idx: (k, d) for k, idx, _n, d in STATS}
    out = []
    for i, val in enumerate(vals):
        r = labels.get(i, {})
        conf = r.get('confidence', 'low')
        st = ST_YU if conf in ('high', 'medium') else ST_UK
        note = ''
        if i in stat_of:
            note = 'Stand off value. Stand on: vl group 13 field %d (fighter_param_vl_yuya.bin; negative there = ' \
                   'this value)' % stat_of[i][0]
        if i == 44:
            note = 'also Highway Star\'s size and offsets (Yuya\'s MSC publishes it in VAR_29, tico.c yy_scale)'
        if i == 0:
            note = 'must stay 74 (0x4A): the loader finds his row by this word'
        out.append({'index': i, 'hex': '0x%03X' % i, 'id': r.get('id', ''), 'name': r.get('name', ''),
                    'value': F.fmt(val), 'unit': r.get('unit', ''),
                    'status': st, 'meaning': (note + '. ' if note else '') + r.get('description', ''),
                    'community': r.get('community_label', ''), 'Confidence': conf,
                    'Evidence': r.get('evidence', ''), 'forge': 'Group [1] > Entry [%d] > %d' % (pos[0], i),
                    'entry_pos': pos[0]})
    return out


def scripts_rows(a, bnames):
    import acmd
    pairs, line = hs_pairs()
    tt, tnames = mt_names(a.tico, common=False)
    tg = acmd.ACMDFile.load(os.path.join(a.tico, 'game.bin'))
    bt = M.read(os.path.join(a.body, 'motion.mtable'))
    bg = acmd.ACMDFile.load(os.path.join(a.body, 'game.bin'))
    hs = []
    for ym, hm, com, ln in pairs:
        cmds = tg.scripts.get(tt[hm]) if hm < len(tt) else None
        n, frames, dmg = hit_summary(cmds or [])
        anim = com.split('->')[-1].strip()[3:]
        yname = (bnames[ym] if ym < len(bnames) else '') or com.split('->')[0].strip()[3:]
        hs.append({'yuya': '0x%03X %s' % (ym, yname),
                   'hs': '0x%02X %s' % (hm, anim), 'script': anim if tnames[hm].startswith('hash') else tnames[hm],
                   'hits': n, 'frames': frames, 'dmg': dmg,
                   'status': ST_OFF if 0x23D <= ym <= 0x240 else ST_HS,
                   'where': 'tico.c:%d yy_hs_motion; game.bin of weapon/tico' % ln,
                   'detail': ' | '.join(summarize(cmds or [], keep_hit=False))[:600] or '(empty)'})
    # (0x25A StandOnAttackAirHi had no pair, Highway Star idled, until the borrowed moves gave him Zero Suit Samus's up
    # air: yy_hs_motion's pair now)
    for hm, role in ((9, 'Stand-off neutral up release (Yuya 0x215): footprint hits'),
                     (10, 'Stand-off neutral forward release (0x21D): footprint hits'),
                     (11, 'Stand-off neutral low release (0x225): footprint hits'),
                     (16, 'Stand-off side special: the five stomps')):
        cmds = tg.scripts.get(tt[hm])
        n, frames, dmg = hit_summary(cmds or [])
        hs.append({'yuya': role, 'hs': '0x%02X %s' % (hm, tnames[hm]), 'script': tnames[hm], 'hits': n,
                   'frames': frames, 'dmg': dmg, 'status': ST_OFF,
                   'where': 'tico.c "Stand-off footprints" (carrier); README "Stand-off specials"',
                   'detail': ' | '.join(summarize(cmds or [], keep_hit=False))[:600]})
    body = []
    for i in list(range(0x253, min(len(bt), 0x26A))) + sorted(OFF_MOTIONS):
        cmds = bg.scripts.get(bt[i])
        items = (summarize(cmds) or ['(empty)']) if cmds is not None else ['(no script)']
        flags = []
        for s in items:
            if '0x2100000D' in s:
                flags.append('0x2100000D: jab combo / aerial landing-lag window (Rosalina\'s flag)')
            if '0x2100001B' in s:
                flags.append('0x2100001B: smash attack hold frame')
            if '0x21000011' in s:
                flags.append('0x21000011: jab 2 into the rapid jab')
            if '0x2100000E' in s or '0x2100000F' in s:
                flags.append('0x2100000E / 0F: Rosalina\'s neutral special flags, kept from her script')
            if 'World_Stop' in s:
                flags.append('World_Stop(30, 4) when VAR_30 (0x0F00031E) = -1: the Stand Rush cue '
                             '(tools/yuya_specials_acmd.py)')
            if 'Grab_Collision' in s:
                flags.append('Grab_Collision2: the command grab box (THROW status 0x3F)')
            if 'Ledgegrab' in s:
                flags.append('Allow/Disallow_Ledgegrab: ledge grab on from this frame')
            if 'Special_Hitbox' in s or 'Hitbox' in s:
                flags.append('a hitbox on Yuya\'s own body')
        body.append({'motion': '0x%03X %s' % (i, bnames[i]), 'status': ST_OFF if i in OFF_MOTIONS else ST_YU,
                     'commands': ' | '.join(items)[:1500], 'meaning': '; '.join(dict.fromkeys(flags)),
                     'where': 'body game.bin; tools/yuya_acmd.py (StandOn* flags), tools/yuya_specials_acmd.py '
                              '(Stand Rush cue, grab), README "Phase 2: hitboxes"'})
    return hs, body


# ---------------------------------------------------------------- Smash Forge
def ini_text(s):
    s = re.sub(r'\s+', ' ', s).strip()
    return s.encode('ascii', 'replace').decode('ascii')


def write_forge(rows, fgroups, bnames, fprows, out):
    d = os.path.join(out, 'SmashForge', 'param_labels')
    os.makedirs(d, exist_ok=True)
    L = [';Yuya (kind 0x4A, Rosalina\'s slot) and Highway Star (her Luma article): fighter_param_vl_yuya.bin.',
         ';Written by tools/yuya_param_labels.py; full descriptions: reference/params/vl/Yuya_and_Highway_Star.csv.',
         ';Labels: "Stand on:" a Stand-on stat, "HS:" read for Highway Star, "Stand off:" a Stand-off special,',
         ';"unused:" nothing reads this file\'s copy for Yuya, "?" read but its effect is not traced.',
         ';No name= line before the first section: this file is matched by its file name only.']
    gnames = {1: 'Motions (Yuya)', 2: 'Idle odds', 3: 'Crouch idle odds', 4: 'Ground box bones', 5: 'Hurtboxes (Yuya)',
              6: '? unknown u32s', 7: 'Ledge-grab boxes', 8: 'Final Smash aura bones', 9: 'Item attach points',
              10: 'Gooey bomb points', 11: '? unknown floats', 12: 'Stat-boost modifiers',
              13: 'Stand-on stats (+ 15: drain interval)', 14: 'unused: side special (Rosalina)',
              15: 'unused: up special (Rosalina)', 16: 'Down special 0-2, Stand specials 5-17',
              17: 'Highway Star (offsets, speeds, specials)', 18: 'unused: HS hurtbox (Rosalina file)',
              19: 'unused: Luma subactions (Rosalina file)', 20: 'unused: Luma g20 (Rosalina file)',
              21: 'unused: Luma g21 (Rosalina file)', 22: 'unused: Luma g22 (Rosalina file)',
              23: 'unused: star bits / Power Star (Rosalina file)'}
    for g in sorted(gnames):
        L += ['[Group]', 'group=%d' % g, 'name=%s' % gnames[g]]
    for e in range(len(bnames)):
        st, _w, _c = m0_motion_status(e, bnames[e])
        tag = {ST_OFF: ' (Stand off: %s)' % OFF_MOTIONS.get(e, ''), ST_UN: ' (unused)',
               ST_UK: ' (custom slot only)'}.get(st, '')
        if bnames[e].startswith('hash ') or bnames[e].endswith('?'):
            continue                    # no known name: Forge's own fighter_param_vl_xxx.ini names it
        L += ['[Entry]', 'group=1', 'entry=%d' % e, 'name=0x%03X %s%s' % (e, bnames[e] or '-', tag)]
    for g in range(13, 17):
        for e, nm in enumerate(['slot 0 (default)', 'slot 1 (custom 1)', 'slot 2 (custom 2)', 'slot 3 (debug)']):
            L += ['[Entry]', 'group=%d' % g, 'entry=%d' % e, 'name=%s' % nm]
    mixed = {}
    for r in rows:
        for n_e, (fg, fe, fv, hidden) in enumerate(r.get('fpos_all') or [r['fpos']]):
            if fg + 1 == 23 and not hidden:
                mixed.setdefault(fe, []).append((fv, re.sub(r'\.\d+$', '', r['Path']).replace('[*]', '[%d]' % n_e)))
    for fe, ps in sorted(mixed.items()):
        names = dict.fromkeys(p for _v, p in sorted(ps))
        L += ['[Entry]', 'group=23', 'entry=%d' % fe, 'name=%s' % short(', '.join(names), 60)]
    for r in rows:
        if r['top'] == 11 and r['field'] == 0:
            L += ['[Entry]', 'group=12', 'entry=%d' % r['entry'], 'name=%s' % ini_text(r['m11name'])]
    L += ['[Entry]', 'group=17', 'entry=0', 'name=Highway Star (+ g17+ values 55-59)',
          '[Entry]', 'group=18', 'entry=0', 'name=HS hurtbox (+ g18+ values 10-21)']
    done = set()
    for r in rows:
        top, f = r['top'], r['field']
        if top == 0:
            key = (1, -1, f)
            if key in done:
                continue
            done.add(key)
            L += ['[Value]', 'group=1', 'value=%d' % f, 'name=%s' % M0_FIELDS[f],
                  'desc=%s' % ini_text(m0_field_note(f, 0))]
            continue
        for n_e, (fg, fe, fv, hidden) in enumerate(r.get('fpos_all') or [r['fpos']]):
            if hidden:
                continue
            g = fg + 1
            one = fgroups[fg][0] == 1 or top in (12, 13, 14, 15) or (1 <= top <= 11)
            key = (g, -1 if one else fe, fv)
            if key in done:
                continue
            done.add(key)
            lab = r['label'].replace(' m26.', ' m26[%d].' % n_e) if top == 26 else r['label']
            L += ['[Value]', 'group=%d' % g] + ([] if key[1] == -1 else ['entry=%d' % fe]) + \
                 ['value=%d' % fv, 'name=%s' % ini_text(lab),
                  'desc=%s' % ini_text('%s. %s [%s, %s]' % (r['status'], short(r['Description'], 220), r['Path'],
                                                            r['Confidence']))]
    open(os.path.join(d, 'fighter_param_vl_yuya.ini'), 'w', newline='\r\n').write('\n'.join(L) + '\n')
    pos = fprows[0]['entry_pos']
    F = ['name=^fighter_param$',
         ';Yuya\'s row (kind 0x4A) of fighter_param.bin, added to Forge\'s fighter_param.ini.',
         ';Every label here names entry %d only, so no other fighter\'s row changes. Forge\'s own value labels' % pos,
         ';(fighter_param.ini, listed first) win for the values they name; these fill the rest.',
         '[Entry]', 'group=1', 'entry=%d' % pos, 'name=Yuya (0x4A)']
    for r in fprows:
        nm = r['name'] or 'value %d' % r['index']
        if r['index'] in {idx for _k, idx, _n, _d in STATS}:
            nm += ' (Stand off)'
        F += ['[Value]', 'group=1', 'entry=%d' % pos, 'value=%d' % r['index'], 'name=%s' % ini_text(nm),
              'desc=%s' % ini_text('%s. %s [%s]' % (r['status'], short(r['meaning'], 220), r['Confidence']))]
    open(os.path.join(d, 'fighter_param_yuya.ini'), 'w', newline='\r\n').write('\n'.join(F) + '\n')
    readme = os.path.join(out, 'SmashForge', 'README.txt')
    open(readme, 'w', newline='\r\n').write(README_TXT % {'pos': pos})
    return d


README_TXT = """Smash Forge labels for Yuya / Highway Star
==========================================

param_labels\\fighter_param_vl_yuya.ini   his vl file (data\\param\\fighter\\fighter_param_vl_yuya.bin)
param_labels\\fighter_param_yuya.ini      his row (entry %(pos)d) of data\\param\\fighter\\fighter_param.bin

Install: copy the two .ini files into the "param_labels" folder next to Smash Forge.exe (the folder that already
holds fighter_param.ini and fighter_param_vl_xxx.ini). Don't replace or rename Forge's own files. Then close and
reopen the param file (Forge reads the labels when it opens a param file), or restart Forge.

How Forge uses them (PARAMEditor.cs, IniLabels.GetLabels):
- fighter_param_vl_yuya.ini is used for a file named fighter_param_vl_yuya.bin (exact file name). Forge's
  fighter_param_vl_xxx.ini (name=fighter_param_vl_*) loads too; where both name the same thing, the file Forge
  lists first wins (normally xxx, alphabetically): its group names for groups 1, 4, 5, 7-10 and 13-16 ("Neutral
  Special Params" for group 13: that is Yuya's Stand-on stats) and its value names for groups 1, 4, 5, 7-10.
  Every other group, entry and value name comes from this file.
- fighter_param_yuya.ini has name=^fighter_param$, so it loads with Forge's fighter_param.ini for fighter_param.bin.
  Every label in it is for entry %(pos)d (Yuya's row); no other fighter's row changes. Forge's own value names win
  for the values fighter_param.ini names; hover a value for its tooltip.

Reading the names:
  "Stand on: ..."   a Stand-on stat (group 13): Yuya uses it while his Stand is on; -1 = his Stand-off value
  "HS: ..."         read for Highway Star from this file
  "Stand off: ..."  used by a Stand-off special
  "unused: ..."     nothing reads this file's copy for Yuya. "(Rosalina file)": the game reads Rosalina's
                    fighter_param_vl_rosetta.bin for it (Highway Star's hurtbox, the Power Star, ...)
  "? ..."           read by the game, but what it changes for Yuya is not known
Each name ends with the value's path in the sheet (m18.6 = vl member m18, field 6).
Groups 13-16 have 4 entries, the custom slots 0-3 (slot 0 unless a custom special is picked): give the Stand-on
stats (group 13) the same value in all four.
Forge numbers the value types as SALT does (5 = int32), so a u32 value shows signed (0xFFFFFFFF as -1).

The Stand and Highway Star values the MSC used to hard-code (README "Editing Yuya / Highway Star's params"):
  group 13 field 15 and group 16 fields 5, 6, 8-17 (Yuya's toggle, up special travel, charge, side stomps,
  drain, gray health: give all 4 entries the same value), group 17 (Highway Star's offsets from Yuya, travel
  speeds, up special ledge box, smash shake, the Stand-off neutral / down special footprints). The game reads
  them at the match's start: edit, save, start a new match. Units are in each value's tooltip.

Forge hides some values: group 16 shows 18 values an entry and leaves out the last 3 (the category 4 value and
the crawl speeds: unknown / unused); group 23 is cut into entries of 10 values (the labels follow that cut) and its last
2 values are not shown. Group 17's values 55-59 and group 18's values 10-21 are the members after those groups.

Full descriptions, evidence and the values that are not in a param file (Highway Star's scripts, the MSC
constants): Yuya_and_Highway_Star_labels.xlsx / reference/params/vl/Yuya_and_Highway_Star.csv.
"""


# ---------------------------------------------------------------- xlsx
def write_xlsx(rows, fprows, hs, body, cons, out):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active
    ws.title = 'Read me'
    bold = Font(bold=True)
    head_fill = PatternFill('solid', fgColor='404040')
    head_font = Font(bold=True, color='FFFFFF')
    intro = [
        ['Yuya / Highway Star: params'],
        ['Files: data/param/fighter/fighter_param_vl_yuya.bin (sheets "vl ..."), data/param/fighter/fighter_param.bin '
         'row 74 (sheet "fighter_param row 74"). Values are the shipped ones (vl params package).'],
        ['Edit vl values with Smash Forge (labels: SmashForge/param_labels) or python3 tools/fighter_param_vl.py set '
         'fighter_param_vl_yuya.bin OUT PATH=VALUE (PATH from the Path column); the Stand-on stats with '
         'tools/yuya_stats.py set; fighter_param with tools/fighter_param.py set FILE OUT 74 INDEX=VALUE. No rebuild.'],
        ['Not in a param file (sheets "Not in params ..."): Highway Star\'s hitboxes are in his game.bin '
         '(Sm4shCommand), and the MSC constants need a recompile: send the new values and they get rebuilt. The '
         'Stand / Highway Star values the MSC reads from the vl file (offsets, speeds, specials, drain) are in the vl '
         'sheets: group 13 field 15, group 16 fields 5, 6, 8 - 17, group 17.'],
        [''],
        ['Status', 'Meaning'],
    ]
    legend = {ST_ON: 'a Stand-on stat: the executable answers his fighter_param stat from it while the Stand is on',
              ST_HS: 'read for Highway Star from this file', ST_YU: 'read for Yuya from this file',
              ST_OFF: 'used by a Stand-off special',
              ST_UN: 'nothing reads this file\'s copy for Yuya: Rosalina\'s / Luma\'s code only, or the game reads '
                     'Rosalina\'s file (fighter_param_vl_rosetta.bin) for it',
              ST_UK: 'read by native code whose effect on Yuya / Highway Star is not traced'}
    for r in intro:
        ws.append(r)
    ws['A1'].font = Font(bold=True, size=14)
    ws['A6'].font = bold
    ws['B6'].font = bold
    for st in STATUSES:
        ws.append([st, legend[st]])
        ws.cell(ws.max_row, 1).fill = PatternFill('solid', fgColor=COLOR[st])
    counts = {}
    for r in rows:
        counts[r['status']] = counts.get(r['status'], 0) + 1
    ws.append([''])
    ws.append(['Rows per status (vl)', ''])
    ws.cell(ws.max_row, 1).font = bold
    for st in STATUSES:
        ws.append([st, counts.get(st, 0)])
    ws.column_dimensions['A'].width = 34
    ws.column_dimensions['B'].width = 120
    for row in ws.iter_rows(min_row=2, max_row=4):
        row[0].alignment = Alignment(wrap_text=True)

    def sheet(title, cols, data, widths):
        s = wb.create_sheet(title)
        s.append(cols)
        for c in range(1, len(cols) + 1):
            s.cell(1, c).fill = head_fill
            s.cell(1, c).font = head_font
            s.column_dimensions[get_column_letter(c)].width = widths[c - 1]
        st_col = cols.index('Status') + 1 if 'Status' in cols else None
        for d in data:
            s.append(d)
            if st_col:
                st = d[st_col - 1]
                if st in COLOR:
                    s.cell(s.max_row, st_col).fill = PatternFill('solid', fgColor=COLOR[st])
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical='top')
        s.freeze_panes = 'C2'
        s.auto_filter.ref = s.dimensions
        return s

    vcols = ['Path', 'Group', 'Status', 'Move', 'Field', 'Variable ID', 'Default', 'Custom1', 'Custom2', 'Custom3',
             'Type', 'Meaning', 'Smash Forge', 'Confidence', 'Evidence', 'Community (Rosalina) label']
    vw = [14, 7, 22, 26, 6, 12, 10, 10, 10, 10, 6, 70, 26, 10, 70, 30]

    def vrow(r):
        v = r['vals']
        return [r['Path'], r['Group'], r['status'], r['Move'], int(r['Name']), r['Variable ID'], v.get(0, ''),
                v.get(1, ''), v.get(2, ''), v.get(3, ''), r['Type'], r['Description'], r['forge'], r['Confidence'],
                r['Evidence'], r['community']]
    sections = [('vl g1 motions', lambda t: t == 0), ('vl g2-12 body', lambda t: 1 <= t <= 11),
                ('vl g13 Stand-on stats', lambda t: t == 12), ('vl g14-16 specials', lambda t: 13 <= t <= 17),
                ('vl g17 Highway Star', lambda t: t in (18, 19)), ('vl g18-23 Rosalina file', lambda t: t >= 20)]
    for title, pred in sections:
        sheet(title, vcols, [vrow(r) for r in rows if pred(r['top'])], vw)
    sheet('fighter_param row 74', ['Index', 'Hex', 'Status', 'Name', 'Value', 'Unit', 'Meaning', 'Smash Forge',
                                   'Confidence', 'Community label', 'Evidence', 'ID'],
          [[r['index'], r['hex'], r['status'], r['name'], r['value'], r['unit'], r['meaning'], r['forge'],
            r['Confidence'], r['community'], r['Evidence'], r['id']] for r in fprows],
          [7, 7, 22, 26, 12, 14, 80, 26, 10, 26, 60, 12])
    s = sheet('Not in params - HS scripts', ['Yuya move', 'Status', 'Highway Star motion', 'game.bin script',
                                             'Hitbox commands', 'Hit frames', 'Damage', 'Where', 'Other commands'],
              [[h['yuya'], h['status'], h['hs'], h['script'], h['hits'], h['frames'], h['dmg'], h['where'],
                h['detail']] for h in hs], [34, 20, 26, 22, 9, 14, 14, 40, 90])
    s.insert_rows(1)
    s['A1'] = ('Highway Star\'s hitboxes: data/fighter/yuya/script/animcmd/weapon/tico/game.bin, edited in '
               'Sm4shCommand (script names as in its list). No recompile.')
    s['A1'].font = bold
    s.freeze_panes = 'C3'
    s = sheet('Not in params - body flags', ['Yuya motion', 'Status', 'What the flags do', 'Commands (frame: command)',
                                             'Where'],
              [[b['motion'], b['status'], b['meaning'], b['commands'], b['where']] for b in body],
              [28, 20, 60, 110, 50])
    s.insert_rows(1)
    s['A1'] = ('Yuya\'s body game.bin (data/fighter/yuya/script/animcmd/body/game.bin): the Stand-on scripts hold '
               'only flags; Highway Star\'s scripts hold the hitboxes. Edit in Sm4shCommand; no recompile.')
    s['A1'].font = bold
    s.freeze_panes = 'C3'
    s = sheet('Not in params - MSC constants', ['Constant', 'Status', 'Value', 'Unit', 'Type', 'Meaning', 'File:line'],
              [[c['name'] + '()', const_status(c), c['value'], const_unit(c), c['type'],
                c['comment'] or ('(same block as the one above) ' + c['group_comment'])[:800],
                '%s:%d' % (c['file'], c['line'])] for c in cons], [24, 20, 10, 22, 6, 110, 36])
    s.insert_rows(1)
    s['A1'] = ('MSC constants: need a recompile (msclang) of yuya.mscsb / tico.mscsb. Send the new values and they '
               'get rebuilt; nothing else changes. The values moved into the vl file are not here: vl sheets, group '
               '13 field 15, group 16 fields 5, 6, 8 - 17, group 17 (their Evidence names the function that reads '
               'them).')
    s['A1'].font = bold
    s.freeze_panes = 'C3'
    p = os.path.join(out, 'Yuya_and_Highway_Star_labels.xlsx')
    wb.save(p)
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--vl', required=True)
    ap.add_argument('--fp', required=True)
    ap.add_argument('--body', required=True)
    ap.add_argument('--tico', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--forge-names', help='Smash Forge\'s param_labels/fighter_param_vl_xxx.ini: names (ending in ?) '
                    'for motion slots whose script hash has no known name')
    ap.add_argument('--csv', default=os.path.normpath(os.path.join(V.REF, 'Yuya_and_Highway_Star.csv')))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows, fgroups, bnames = build(a)
    write_csv(rows, a.csv)
    fprows = fp_rows(a.fp)
    hs, body = scripts_rows(a, bnames)
    cons = consts()
    d = write_forge(rows, fgroups, bnames, fprows, a.out)
    x = write_xlsx(rows, fprows, hs, body, cons, a.out)
    cnt = {}
    for r in rows:
        cnt[r['status']] = cnt.get(r['status'], 0) + 1
    fcnt = {}
    for r in fprows:
        fcnt[r['status']] = fcnt.get(r['status'], 0) + 1
    print('wrote %s (%d rows), %s, %s' % (a.csv, len(rows), x, d))
    print('vl rows per status: ' + ', '.join('%s %d' % (s, cnt.get(s, 0)) for s in STATUSES))
    print('fighter_param row 74: ' + ', '.join('%s %d' % (s, fcnt.get(s, 0)) for s in STATUSES if fcnt.get(s)))
    print('MSC constants %d, Highway Star scripts %d, body scripts %d' % (len(cons), len(hs), len(body)))


if __name__ == '__main__':
    main()
