#!/usr/bin/env python3
"""Incineroar's specials (fighters/gaogaen/README.md): his MSC and the special slots' scripts, on Bowser's.

  python3 tools/gaogaen_build.py MODEL KOOPA PKG [ULT]

The pipeline's `specials` step (port.json specials.build), after `scripts` has translated his specials into
Bowser's special slots (fighters/gaogaen/specials_acmd.json). MODEL: his converted model/body/c00 (the joints the
Revenge aura follows); KOOPA: vanilla fighter/koopa (port_sources base_fighter_dirs.koopa: Flying Slam's throw for
the fighters a thrown one hits); PKG: the package (its fighter/gaogaen, param/fighter), edited in place:
- fighter/gaogaen/script/msc/gaogaen.mscsb from fighters/gaogaen/gaogaen.c, GAO_* below;
- game.bin: Alolan Whip's grabs take Bowser's grab status (0xBE: his catch; Ultimate's 0x3F left the opponent
  in a common capture Bowser's statuses never let go of); the hits (SpecialSLariat / SpecialSShoulder) are the
  throw's release: the Throw_Specifier kind 0 gets the hit's numbers, kind 1 Bowser's, and the hit's place an
  ON_FLAG(0x2100000D) (the flag his status 0x161 lets go at);
- vl byte 5 of the special slots he plays: 0 (none in Ultimate; Bowser's 1 on his up special: port_check V1);
- the special slots no special plays (Bowser's custom-move scripts, 0x211 - 0x254 outside specials_acmd.json):
  their four scripts emptied and their vl group 1 bytes 2-5 zeroed (port_check S14 / V1 / E12 found Bowser's
  custom side special, its grab and effects on them);
- effect scripts that start Bowser's own effects (his bank's sets below Incineroar's first id: Bowser's Wait2
  breath on Ultimate's Wait2, which has no effect script) outside Bowser's Final Smash slots: emptied;
- motion/body/main.pac: Alolan Whip's start animations' root dash x special_s_start_speed_mul (whip_root);
- v8, with ULT (Ultimate's fighter/gaogaen): the ropes (ropes(): the rope article's model / motion / animcmd / MSC,
  his body pack re-keyed for them; the executable side is tools/exe_chain.py's gaogaen_rope step).
Run again after `scripts` (it reads what that step wrote); running it twice changes nothing more.
"""
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import ultimate_acmd as U  # noqa: E402

NAME = 'gaogaen'
GDIR = os.path.join(ROOT, 'fighters', NAME)
# Ultimate's vl.prc (fighter/gaogaen/param/vl.prc, ParamLabels' names), param_special_n / _hi / _lw [0]
DIVE = (4.7, 302.0)               # special_air_hi_fall_speed / _vector
DIVE_AIR = (5.3, 307.0)           # special_air_hi_fall_speed_for_air / _vector_for_air
# the stick held back past 0x284f8d34e0 (0.6) at the hover's FALL_TYPE_CHECK (SpecialAirHiTurn's frame 10; the turn
# loop lua2cpp_gaogaen 0x720581cad0 sets FLAG_FALL_2): the same speeds at special_air_hi_fall_2_vector 285 /
# _2_vector_for_air 294 (the dive's kinetics 0x7205816750)
DIVE_2, DIVE_2_AIR = (4.7, 285.0), (5.3, 294.0)
CONSTS = dict(
    # Darkest Lariat: param_special_n
    GAO_N_ACCEL='0.075f', GAO_N_MAX='0.5f', GAO_N_BRAKE='0.01f', GAO_N_AIR_VY='0.4f', GAO_N_AIR_ACCEL='0.06f',
    GAO_N_AIR_VY_MAX='1.1f',
    # Cross Chop: param_special_hi; the air start's rise GAO_HI_AIR_VY = sqrt(2 x 0.06 x 15) from FLAG_MOVE_TRANS
    # (frame 9) with special_air_hi_accel_y: 15 units, 0.3 of his ground rise (SpecialHiStart's root, ~50 units).
    # Derived: the rise is the common super_jump_punch code's (lua2cpp_common, not in the dumps); the SPECIAL_HI main
    # (lua2cpp_gaogaen 0x7205807440) uses special_air_hi_start_y_mul on his vertical speed (GAO_HI_START_Y_MUL)
    GAO_HI_LR_STICK='0.3f', GAO_HI_START_X_MUL='0.8f', GAO_HI_AIR_VY='1.34f', GAO_HI_AIR_ACCEL='0.06f',
    GAO_HI_TURN_ACCEL='0.01f', GAO_HI_TURN_VY_MAX='0.3f', GAO_HI_TURN_BRAKE='0.12f', GAO_HI_TURN_FRAME='10.0f',
    GAO_HI_FALL_X='%.4ff' % (DIVE[0] * math.cos(math.radians(DIVE[1]))),
    GAO_HI_FALL_Y='%.4ff' % (DIVE[0] * math.sin(math.radians(DIVE[1]))),
    GAO_HI_FALL_X_AIR='%.4ff' % (DIVE_AIR[0] * math.cos(math.radians(DIVE_AIR[1]))),
    GAO_HI_FALL_Y_AIR='%.4ff' % (DIVE_AIR[0] * math.sin(math.radians(DIVE_AIR[1]))),
    GAO_HI_FALL2_X='%.4ff' % (DIVE_2[0] * math.cos(math.radians(DIVE_2[1]))),
    GAO_HI_FALL2_Y='%.4ff' % (DIVE_2[0] * math.sin(math.radians(DIVE_2[1]))),
    GAO_HI_FALL2_X_AIR='%.4ff' % (DIVE_2_AIR[0] * math.cos(math.radians(DIVE_2_AIR[1]))),
    GAO_HI_FALL2_Y_AIR='%.4ff' % (DIVE_2_AIR[0] * math.sin(math.radians(DIVE_2_AIR[1]))),
    GAO_HI_FALL2_STICK='0.6f',
    # the air start keeps special_air_hi_start_y_mul of his vertical speed (SPECIAL_HI main 0x7205807440: the gravity
    # energy's set_speed(sum_speed_y x 0.3))
    GAO_HI_START_Y_MUL='0.3f',
    # the bound (HI_BOUND main / kinetics 0x7205816750 at 0x181a0): in the air again, special_hi_bound_speed_y 1.3 up,
    # special_hi_bound_speed_x 1.0 forward braking special_hi_bound_brake_x 0.02; its loop (0x7205819500): a landing
    # is LandingFallSpecial with special_hi_end_landing_frame 35 (set by SPECIAL_HI main), its end in the air
    # SpecialFall; ledges from the script's GROUND_CLIFF_CHECK at 16
    GAO_HI_BOUND_VX='1.0f', GAO_HI_BOUND_VY='1.3f', GAO_HI_BOUND_VY_MAX='2.3f', GAO_HI_BOUND_BRAKE='0.02f', GAO_HI_END_LANDING='35.0f',
    GAO_HI_BOUND_CLIFF='16.0f',
    # v7: the bound's air drift (HI_BOUND main 0x720580a6c0: the CONTROL energy reset and enabled, its speed max his air
    # speed x special_hi_bound_control_x_mul 0.5); the start's turn (SPECIAL_HI loop 0x720581cfa0: once, toward the
    # stick past special_hi_lr_stick_x, while the frame is under special_air_hi_fall_play_all_rise_frame 10)
    GAO_HI_BOUND_CONTROL_X_MUL='0.5f', GAO_HI_TURN_LR_FRAME='10.0f',
    # SpecialHiStart's damage! (DAMAGE_NO_REACTION_MODE_DAMAGE_POWER 11.99) frames 4 - 16
    GAO_HI_ARMOR='11.99f', GAO_HI_ARMOR_START='4.0f', GAO_HI_ARMOR_END='16.0f',
    # Revenge: SpecialLwStart's FLAG_STANCE_START 8 / STANCE_END 28; param_special_lw; the timer is
    # special_lw_revenge_time 60 x the ExeFS's 60.0 (main.bin 0xaba084, the float at 0x4471e0c) frames
    GAO_LW_STANCE_START='8.0f', GAO_LW_STANCE_END='28.0f', GAO_LW_AIR_Y_MUL='0.7f', GAO_LW_START_X_MUL='0.6f', GAO_AIR_BRAKE_X='0.015f',
    # Alolan Whip's air catch (param_special_s): special_air_s_catch_speed_x_mul / _brake_x / _accel_y / _speed_y_max
    # (v7: _accel_y / _speed_y_max are loaded by SPECIAL_S_THROW's main 0x72058048c0 but never used: no gravity there)
    GAO_S_AIR_CATCH_X_MUL='0.2f', GAO_S_AIR_CATCH_BRAKE='0.25f', GAO_LW_HIT_ACCEL='0.02f',
    # v7: the air start's kinetic phases (SPECIAL_S main 0x7205804070 / sub 0x7205823970, the flags set by
    # game_specialairsstart): MOVE_START 1 (the motion energy alone), MOVE_END 39 (gravity from 0, his speed braking),
    # AIR_CONTROL 67 (the air drift at special_s_attack_after_control_speed_x_stable 0.7 of his air speed). The hit /
    # throw ends (S_LARIAT 0x7205805c50, S_SHOULDER 0x7205805550): the motion alone until FLAG_ENABLE_GRAVITY (Lariat
    # 50, Shoulder 42), gravity from 0, the drift from AIR_CONTROL (58 / 52)
    GAO_S_AIR_MOVE_START='1.0f', GAO_S_AIR_MOVE_END='39.0f', GAO_S_AIR_CONTROL='67.0f', GAO_S_CONTROL_STABLE='0.7f',
    GAO_S_LARIAT_GRAVITY='50.0f', GAO_S_LARIAT_CONTROL='58.0f', GAO_S_SHOULDER_GRAVITY='42.0f',
    GAO_S_SHOULDER_CONTROL='52.0f',
    GAO_RV_BASE_ADD='0.5f', GAO_RV_ATTACK_MUL_ADD='0.075f', GAO_RV_RATE_MAX='3.0f', GAO_RV_CANCEL_PERCENT='36.0f',
    GAO_RV_CORRECT_MAX='0.5f', GAO_RV_TIME='%d' % (60 * 60),
    # v3: the stance's DamageModule::set_damage_mul_2nd(special_lw_hit_damage_mul) / HitModule::set_hit_stop_mul(
    # special_lw_hit_stop_mul) (lua2cpp_gaogaen 0x7205815a10)
    GAO_LW_HIT_DAMAGE_MUL='0.4f', GAO_LW_HIT_STOP_MUL='1.5f')
# Revenge's revenge_data (vl.prc): (sub_sec, power_mul, reaction_mul) by the category the ExeFS's status-change
# callback (main.bin 0xab9140 / 0xab9800) gives a status: 0 jab, 1 dash attack, 2 - 4 tilts, 5 - 7 smashes, 8 aerials,
# 9 pummel, 10 throw, 11 item throw, 12 item swing, 13 - 15 neutral / side / up special, 16 Final Smash
REVENGE_DATA = [(2.0, 1.0, 1.2), (4.0, 1.0, 1.15), (4.0, 1.0, 1.15), (4.0, 1.0, 1.15), (4.0, 1.0, 1.15),
                (5.0, 1.0, 1.2), (5.0, 1.0, 1.2), (5.0, 1.0, 1.2), (3.0, 1.0, 1.15), (0.0, 1.0, 1.0), (0.0, 1.0, 1.1),
                (0.0, 1.0, 1.0), (3.0, 1.0, 1.0), (5.0, 1.0, 1.1), (5.0, 1.0, 1.2), (5.0, 1.0, 1.0), (0.5, 1.0, 1.0)]
# gaogaen.c's gao_rv_react / gao_rv_sub group the entries by value: these are the groups
RV_REACT = dict(GAO_RV_REACT_A=(1.2, (0, 5, 6, 7, 14)), GAO_RV_REACT_B=(1.15, (1, 2, 3, 4, 8)),
                GAO_RV_REACT_C=(1.1, (10, 13)))
RV_SUB = dict(GAO_RV_SUB_A=(2.0, (0,)), GAO_RV_SUB_B=(4.0, (1, 2, 3, 4)), GAO_RV_SUB_C=(5.0, (5, 6, 7, 13, 14, 15)),
              GAO_RV_SUB_D=(3.0, (8, 12)))
for _n, (_v, _ix) in RV_REACT.items():
    assert all(REVENGE_DATA[i][2] == _v for i in _ix)
    CONSTS[_n] = '%gf' % _v
for _n, (_v, _ix) in RV_SUB.items():
    assert all(REVENGE_DATA[i][0] == _v for i in _ix)
    CONSTS[_n] = '%d' % round(_v * 60)
assert all(r[1] == 1.0 for r in REVENGE_DATA)               # power_mul: the rate alone
assert {i for _v, ix in RV_REACT.values() for i in ix} == {i for i, r in enumerate(REVENGE_DATA[:16]) if r[2] != 1.0}
assert {i for _v, ix in RV_SUB.values() for i in ix} == {i for i, r in enumerate(REVENGE_DATA[:16]) if r[0]}
# Alolan Whip (param_special_s): v8, the opponent's run to the ropes and back as Ultimate's (tools/gaogaen_rope.py
# Timeline: special_s_through_target_speed 11.2 to the ropes 40 behind him, their bend, the rebound at the rope's
# REBOUND_FRAME 36, back at special_s_through_target_return_speed 2.8): the lariat area special_s_lariat_offset_x1 -24
# to special_s_lariat_end_offset_x1 -10 behind him, the failure special_s_failure_offset_x1 -6, as toss motion frames;
# the Lariat's rate special_s_lariat_motion_rate_min 1.0 to _max 2.0 over the area. v3 - v7: the toss's last 24 / 2.8
# frames before its cancel frame 80 (the opponent didn't travel)
sys.path.insert(0, HERE)
import gaogaen_rope  # noqa: E402
CONSTS.update(gaogaen_rope.Timeline(gaogaen_rope.THROW_FROM).consts())
CONSTS.update(GAO_S_RATE_MIN='1.0f', GAO_S_RATE_MAX='2.0f',
              GAO_ROPE_TEST_Y='8.0f',   # the wall check's height: the middle rope's (RopeC y 8)
              GAO_ROPE_FLOOR='6.0f',    # a floor this far above / below where he'd be moved to
              GAO_ROPE_TRY='6')         # frames the rope is asked for again (the old one makes room first)
# Revenge's aura (Ultimate's SpecialLwRevenge effect script: shoulderr / l, kneer / l, feelerca at z 3; feelerca
# isn't one of his Smash 4 joints: its parent, the hip)
AURA_JOINTS = dict(GAO_J_SHOULDER_R='shoulderr', GAO_J_SHOULDER_L='shoulderl', GAO_J_KNEE_R='kneer',
                   GAO_J_KNEE_L='kneel', GAO_J_HIP='hip')
# the effects gaogaen.c starts / ends by id (literal there, so port_check E12 / E15 read them): his ids file's
EFFECTS = {0x343002C: 'gaogaen_revenge_aura', 0x3430016: 'gaogaen_belt_fire2', 0x3430017: 'gaogaen_belt_fire3',
           0x343001A: 'gaogaen_chop_arm', 0x343001B: 'gaogaen_chop_hand', 0x343001C: 'gaogaen_chop_line'}
GRAB_STATUS = 0xBE                 # Bowser's Flying Slam grabs (vanilla specialscatch / specialsaircatch)
GRABS = ('specialscatch', 'specialsaircatch')
THROWS = ('specialslanding', 'specialsjump')       # SpecialSLariat, SpecialSShoulder (specials_acmd.json)
FINAL = range(0x255, 0x259)                        # Bowser's Final Smash (Giga Bowser), kept
SPECIAL_SLOTS = range(0x211, 0x255)


def compile_msc(src, out_path, consts):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    text = open(src).read()
    for k in sorted(consts, key=len, reverse=True):
        text = text.replace(k, consts[k])
    left = sorted(set(re.findall(r'\bGAO_[A-Z0-9_]+\b', text)))
    assert not left, 'GAO_ names left: %s' % left
    with tempfile.NamedTemporaryFile('w', suffix='.c', delete=False) as f:
        f.write(text)
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'msclang/msclang.py'), '-x', os.path.join(HERE, 'mscinfo.xml'),
                            f.name, '-o', out_path], capture_output=True, text=True)
        if r.returncode:
            sys.exit('msclang failed:\n%s%s' % (r.stdout, r.stderr))
    finally:
        os.unlink(f.name)
    assert os.path.getsize(out_path) > 0
    return '%s: %d bytes' % (os.path.relpath(out_path), os.path.getsize(out_path))


def consts(model):
    out = dict(CONSTS)
    j = U.joint_ids(model)
    for k, n in AURA_JOINTS.items():
        out[k] = '0x%X' % j[n]
    ids = {k: v for k, v in json.load(open(os.path.join(GDIR, NAME + '_effects.json'))).items() if not k.startswith('_')}
    for fx, n in EFFECTS.items():
        assert int(ids[n], 16) == fx, '%s is %s now: change gaogaen.c' % (n, ids[n])
    return out


def p(c, field):
    return c.params[c.info['syntax'].index(field)]


def setp(c, field, v):
    c.params[c.info['syntax'].index(field)] = v


def special_s(game, vanilla):
    """Alolan Whip's grab status and throw releases (module docstring)"""
    log = []
    for n in GRABS:
        for c in game.scripts.get(acmd.crc(n), []):
            if 'TargetStatus' in c.info['syntax'] and p(c, 'TargetStatus') != GRAB_STATUS:
                setp(c, 'TargetStatus', GRAB_STATUS)
                log.append('%s grab -> 0x%X' % (n, GRAB_STATUS))
    kind1 = [c for c in vanilla.scripts[acmd.crc('specialslanding')] if c.name == 'Throw_Specifier' and p(c, 'Kind') == 1]
    for n in THROWS:
        sc = game.scripts.get(acmd.crc(n), [])
        hits = [i for i, c in enumerate(sc) if c.name in ('Special_Hitbox', 'Extended_Special_Hitbox', 'Hitbox')
                and p(c, 'ID') == 0]
        if not hits:
            continue                                   # done already
        hb = sc[hits[0]]
        t0 = [c for c in sc if c.name == 'Throw_Specifier' and p(c, 'Kind') == 0]
        assert t0, '%s: no Throw_Specifier' % n
        t = t0[0]
        for tf, hf in (('Damage', 'Damage'), ('Angle', 'Angle'), ('KBG', 'KBG'), ('WBKB', 'FKB'), ('BKB', 'BKB'),
                       ('Effect', 'Effect'), ('HitlagMult', 'Hitlag'), ('SFXLevel', 'SFXLevel'), ('SFXType', 'SFXType')):
            setp(t, tf, p(hb, hf))
        rest = [c for i, c in enumerate(sc) if i not in hits[1:] and not (c.name == 'Throw_Specifier' and p(c, 'Kind') == 1)]
        k = rest.index(hb)
        rest[k] = U.cmd('ON_FLAG', 0x2100000D)
        rest.insert(rest.index(t) + 1, acmd.Command(kind1[0].ident, list(kind1[0].params)))
        game.scripts[acmd.crc(n)] = rest
        log.append('%s: throw %g%% %d deg, KBG %d, BKB %d (the hit\'s), released by ON_FLAG at its frame'
                   % (n, p(t, 'Damage'), p(t, 'Angle'), p(t, 'KBG'), p(t, 'BKB')))
    return log


def ult_loops(tr):
    """the Ultimate scripts (specials_acmd.json keys) whose motion_list entry has the loop bit 0x2"""
    import port_sources
    ml = port_sources.load().ult_file('gaogaen', 'motion/body/c00/motion_list.bin')
    assert ml, 'no Ultimate gaogaen motion_list.bin (port_sources.json ult_fighters)'
    ents = U.read_motion_list(ml)
    out = set()
    for k in tr:
        if k.startswith('_'):
            continue
        g = U.hash40('game_' + k.lower())
        e = [x for x in ents if g == x['game'] or g in x['scripts']]
        if e and e[0]['flags'] & 2:
            out.add(k)
    return out


def orphans(body, vl_path, files):
    """the special slots no special plays: four scripts emptied, vl bytes 2-5 zeroed"""
    import fighter_param_vl as V
    mt = open(os.path.join(body, 'motion.mtable'), 'rb').read()
    h = list(struct.unpack('>%dI' % (len(mt) // 4), mt))
    tr = json.load(open(os.path.join(GDIR, 'specials_acmd.json')))
    played = {acmd.crc((v['name'] if isinstance(v, dict) else v).lower()): k for k, v in tr.items() if not k.startswith('_')}
    loops = ult_loops(tr)
    end = [acmd.Command(acmd.END)]
    vf = V.load(vl_path, 'koopa')
    gone, zeroed = [], []
    for i in SPECIAL_SLOTS:
        if i >= len(h) or not h[i]:
            continue
        if h[i] in played:                             # byte 5: none in Ultimate (Bowser's 1 on his up special)
            (_p, t), = V.find(vf, 'm0[%d].5' % i, '0', {})
            if t.value:
                t.set(0)
                zeroed.append('0x%X.5' % i)
            # byte 0: 0 on a looping motion, 1 on one played once, as Ultimate's motion_list loop bit (0x2) has it.
            # Bowser's fire breath (Darkest Lariat's slots) and Flying Slam fall (Revenge's air counter) loop, so
            # their 0 kept the motion going for good (v3, user: "his neutral special loops if no input is pressed")
            want = 0 if played[h[i]] in loops else 1
            (_p, t), = V.find(vf, 'm0[%d].0' % i, '0', {})
            if t.value != want:
                t.set(want)
                zeroed.append('0x%X.0=%d' % (i, want))
            continue
        live = False
        for f in files.values():
            if [c for c in f.scripts.get(h[i], []) if c.ident != acmd.END]:
                live = True
                f.scripts[h[i]] = list(end)
        if live:
            gone.append('0x%X' % i)
        for k in (2, 3, 4, 5):
            (_p, t), = V.find(vf, 'm0[%d].%d' % (i, k), '0', {})
            if t.value:
                t.set(0)
                zeroed.append('0x%X.%d' % (i, k))
        # byte 0: nothing plays these, but a stray play of a looping one (Bowser's fire-breath / Flying Slam
        # siblings) would never end, so they're played-once
        (_p, t), = V.find(vf, 'm0[%d].0' % i, '0', {})
        if t.value != 1:
            t.set(1)
            zeroed.append('0x%X.0=1' % i)
    open(vl_path, 'wb').write(vf.build())
    return ['orphan special slots emptied: %s' % (', '.join(gone) or 'none'),
            'their vl bytes zeroed: %s' % (', '.join(zeroed) or 'none')]


def base_effects(body, eff):
    """effect scripts starting Bowser's own sets (below his first id), outside the Final Smash: emptied"""
    ids = [int(v, 16) for k, v in json.load(open(os.path.join(GDIR, NAME + '_effects.json'))).items() if not k.startswith('_')]
    first = min(ids)
    mt = open(os.path.join(body, 'motion.mtable'), 'rb').read()
    h = list(struct.unpack('>%dI' % (len(mt) // 4), mt))
    final = {h[i] for i in FINAL if i < len(h)}
    out = []
    for k, sc in eff.scripts.items():
        if k in final:
            continue
        if any(('Graphic' in c.name or c.name.startswith('EFFECT')) and c.params and isinstance(c.params[0], int)
               and first >> 16 == c.params[0] >> 16 and c.params[0] < first for c in sc):
            eff.scripts[k] = [acmd.Command(acmd.END)]
            out.append('0x%X' % h.index(k) if k in h else '%08X' % k)
    return ['effect scripts with Bowser\'s own effects emptied: %s' % (', '.join(out) or 'none')]


# v6: Alolan Whip's start dash. Ultimate's start (lua2cpp_gaogaen 0x720581d4b0) resets the motion energy (CONST[628],
# with the GROUND_TRANS / AIR_TRANS reset types CONST[10252] / [10256]) and sets its speed_mul to
# special_s_start_speed_mul / special_air_s_start_speed_mul (1.3, 1.3): the root's dash x 1.3. Smash 4's MSC has no
# motion-energy multiplier, so the two start animations' root (TransN) forward track is scaled instead
WHIP_ROOT_ANIMS = ('FitKoopaBodyMainD01SpecialSCatch', 'FitKoopaBodyMainD01SpecialSAirCatch')
WHIP_ROOT = 34.9                   # their root's forward travel as converted from Ultimate's special_(air_)s_start
WHIP_SPEED_MUL = 1.3


def whip_root(pkg, model):
    import omo
    pac = os.path.join(pkg, 'fighter', NAME, 'motion/body/main.pac')
    if not os.path.exists(pac):
        return ['no motion/body/main.pac: the Whip\'s start dash not scaled']
    trans = [h for n, _p, h in omo.vbn_read(os.path.join(model, 'model.vbn')) if n == 'TransN'][0]
    ents = omo.pac_read(pac)
    out, changed = [], False
    for i, (name, data) in enumerate(ents):
        if name[:-4] not in WHIP_ROOT_ANIMS:
            continue
        o = omo.Omo(data)
        n = o.node(trans)
        assert n is not None, name
        zs = [o.sample(trans, f)[0][2] for f in range(o.frames)]
        top = max(zs)
        if abs(top - WHIP_ROOT * WHIP_SPEED_MUL) < 0.3:
            out.append('%s: root already x %g (%.1f)' % (name[:-4], WHIP_SPEED_MUL, top))
            continue
        assert abs(top - WHIP_ROOT) < 0.3, (name, top)
        poss = [o.sample(trans, f)[0] for f in range(o.frames)]
        rots = [o.sample(trans, f)[1] for f in range(o.frames)] if 'rot' in omo.tracks(o, trans) else None
        scls = [o.sample(trans, f)[2] for f in range(o.frames)] if 'scl' in omo.tracks(o, trans) else None
        omo.set_node(o, trans, [(x, y, z * WHIP_SPEED_MUL) for x, y, z in poss], rots, scls)
        ents[i] = (name, o.encode())
        changed = True
        out.append('%s: root forward x %g (%.1f -> %.1f)' % (name[:-4], WHIP_SPEED_MUL, top, top * WHIP_SPEED_MUL))
    if changed:
        omo.pac_write(pac, ents)
    return out


def ropes(ult, model, pkg):
    """v8: the rope article's files (tools/gaogaen_rope.py: model / motion / animcmd from Ultimate's rope, the MSC
    tools/gaogaen_rope_msc.py) and his body pack re-keyed for them (the toss's ThrowN, the hits' up to their hit, the
    victim slots: gaogaen_rope.body). The fireball's files (the weapon's base: model.sb / nhb / xmb, its omo header)
    from vanilla fighter/mario (port_sources base_fighter_dirs.mario, else vanilla)"""
    import port_sources
    import gaogaen_rope as GR
    import gaogaen_rope_msc as GM
    src = port_sources.load()
    mario = (src.get('base_fighter_dirs') or {}).get('mario') or src.find('vanilla', 'fighter/mario')
    if not mario or not os.path.isdir(os.path.join(mario, 'model', 'fireball')):
        return ['ropes NOT built: no vanilla fighter/mario with model/fireball (port_sources base_fighter_dirs.mario)']
    fighter = os.path.join(pkg, 'fighter', NAME)
    out = []
    R = GR.Rope(ult)
    GR.build_model(R, model, mario, fighter, log=out.append)
    GR.build_motions(R, mario, fighter, log=out.append)
    GR.build_scripts(fighter, log=out.append)
    open(GM.OUT, 'w').write(GM.generate())
    out.append(compile_msc(GM.OUT, os.path.join(fighter, 'script/msc/rope/rope.mscsb'), {}))
    pac = os.path.join(fighter, 'motion/body/main.pac')
    GR.body(ult, pac, os.path.join(model, 'model.vbn'), pac, log=out.append)
    return out


def main():
    model, koopa, pkg = sys.argv[1:4]
    ult = sys.argv[4] if len(sys.argv) > 4 else None
    fighter = os.path.join(pkg, 'fighter', NAME)
    body = os.path.join(fighter, 'script/animcmd/body')
    print(compile_msc(os.path.join(GDIR, NAME + '.c'), os.path.join(fighter, 'script/msc', NAME + '.mscsb'), consts(model)))
    files = {fn: acmd.ACMDFile.load(os.path.join(body, fn + '.bin')) for fn in ('game', 'effect', 'sound', 'expression')}
    vanilla = acmd.ACMDFile.load(os.path.join(koopa, 'script/animcmd/body/game.bin'))
    log = special_s(files['game'], vanilla)
    log += orphans(body, os.path.join(pkg, 'param/fighter/fighter_param_vl_%s.bin' % NAME), files)
    log += base_effects(body, files['effect'])
    log += whip_root(pkg, model)
    log += ropes(ult, model, pkg) if ult else ['ropes NOT built: no ULT argument (port.json specials.build_args {ult})']
    for fn, f in files.items():
        f.save(os.path.join(body, fn + '.bin'))
    print('\n'.join(log))


if __name__ == '__main__':
    main()
