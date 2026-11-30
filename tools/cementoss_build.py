#!/usr/bin/env python3
"""Cementoss (fighter kind 0x48, MHUR's Ch101 on Mario's base): the fighter folder's own parts (fighters/cementoss/README.md).

  python3 -I tools/cementoss_build.py models SRC KIND_FOLDER MARIO OUT_FIGHTER --empty DIR
  python3 -I tools/cementoss_build.py motions SRC MARIO OUT_FIGHTER --ch000 CH000
  python3 -I tools/cementoss_build.py scripts MARIO_BODY_SCRIPTS OUT_FIGHTER
  python3 -I tools/cementoss_build.py vl VL_IN VL_OUT OUT_FIGHTER
  python3 -I tools/cementoss_build.py msc OUT_FIGHTER

SRC        his rip's Ch101 folder (Model/, Animation/: untrusted data, read only; run with -I)
MARIO      Mario's fighter folder (model/body/c00, motion/, script/animcmd/body)
OUT_FIGHTER the kind folder (tools/add_fighter.py --folder MARIO: fighter/cementoss), written in place

- models: costumes c00 - c07 from his six MHUR models (COSTUMES; tools/ue4_fighter.py model), lNN = cNN (copies:
  the same textures under the same ids), texture block 0x40C80000 + 0x400 x NN.
- motions: fighters/cementoss/motions.json (his MHUR animations; the rest Mario's retargeted).
- scripts: game.bin = Mario's + the roll-off speed (tools/rolloff_acmd.py --plain --add, the default 2.2) + his jab 1-3
  and forward air (JAB / FAIR below; MHUR damage / 7.5); their effect scripts emptied (his effects aren't made yet),
  sound / expression scripts re-timed to his hits. Forward tilt: none (a forward-tilt input does the jab: MSC).
- vl: his jab / forward air cancel frames (vl group 1 byte 2), hurtboxes / ECB / ledge boxes from his own body.
- msc: fighters/cementoss/cementoss.c compiled.
"""
import argparse
import math
import json
import os
import shutil
import re
import struct
import subprocess
import sys
import tempfile
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import omo  # noqa: E402
import ue4_fighter as U  # noqa: E402

CDIR = os.path.join(ROOT, 'fighters', 'cementoss')
CONFIG = os.path.join(CDIR, 'ue4_config.json')
TEX_BASE = 0x40C80000

# costume -> his MHUR model (Model/<group>/<name>/Mesh/SK_Ch101_<id>_00.psk). MHUR has six; the last two slots repeat
# the default and the first Original outfit (no recolours: the user's art rule)
# v3.3.1 (the user): the attack brows' plate (eyetype_A) not on the armour costume: it pokes through its goggles
HIDE_BONES = {'Or/K1_00': ['eyetype_A']}
COSTUMES = ['Default', 'Or/F1_00', 'Or/H1_00', 'Or/K1_00', 'Eq/F1_00', 'Fm/A1_00', 'Default', 'Or/F1_00']


def psk_of(src, model):
    d = os.path.join(src, 'Model', model, 'Mesh')
    return os.path.join(d, [f for f in os.listdir(d) if f.endswith('.psk')][0])


def config(**over):
    cfg = U.load_config(CONFIG)
    cfg.update(over)
    return cfg


def models(a):
    cfg = config(empty_sb=os.path.join(a.empty, 'model.sb'), empty_nhb=os.path.join(a.empty, 'model.nhb'))
    base = os.path.join(a.mario, 'model', 'body', 'c00')
    for n, m in enumerate(COSTUMES):
        out = os.path.join(a.out, 'model', 'body', 'c%02d' % n)
        if os.path.exists(out):
            shutil.rmtree(out)
        print('c%02d <- %s' % (n, m))
        # the base costume's own files (its eyelid / face pacs, model.ik ...) from the same costume of Mario's
        bdir = os.path.join(a.mario, 'model', 'body', 'c%02d' % n)
        U.build_model(psk_of(a.src, m), bdir if os.path.exists(bdir) else base, out,
                      dict(cfg, hide_bones=HIDE_BONES.get(m, [])), TEX_BASE + 0x400 * n, log=lambda s: print('  ' + s))
        low = os.path.join(a.out, 'model', 'body', 'l%02d' % n)
        if os.path.exists(low):
            shutil.rmtree(low)
        shutil.copytree(out, low)


def motions(a):
    cfg = config()
    if a.ch000:                     # MHUR's shared motions (Ch000): its rotations on his bones (ue4_fighter pos_scale)
        cfg['anim_dirs'] = {'Ch000': os.path.join(a.ch000, 'Animation')}
        cfg['pos_scale'] = {'Ch000': ch000_scale(a.src, a.ch000)}
    plan = json.load(open(os.path.join(CDIR, 'motions.json')))
    _sk, rep = U.build_motions(psk_of(a.src, 'Default'), a.mario, a.out, cfg, plan, os.path.join(a.src, 'Animation'),
                               only=a.only.split(',') if a.only else None)
    json.dump(rep, open(os.path.join(a.out, '..', '..', 'motion_report.json'), 'w'), indent=0)


def ch000_scale(src, ch000):
    """his pelvis height over Ch000's (jointroot's bind length: 84.9 / 90.3 cm)"""
    a = U.Psk(psk_of(src, 'Default'))
    d = os.path.join(ch000, 'Model', 'Default', 'Mesh')
    b = U.Psk(os.path.join(d, [f for f in os.listdir(d) if f.endswith('.psk')][0]))
    la = np.linalg.norm([t for n, _p, _q, t in a.bones if n == 'jointroot'][0])
    lb = np.linalg.norm([t for n, _p, _q, t in b.bones if n == 'jointroot'][0])
    return float(la / lb)


# ---------------------------------------------------------------- scripts
def C(name, **kw):
    """a command by its Sm4shCommand name, parameters in its order"""
    ident = acmd.BY_NAME[name.lower()]
    syntax = acmd.INFO[ident].get('syntax') or []
    fmt = acmd.INFO[ident].get('format') or []
    params = [float(kw[s]) if f == 1 else int(kw[s]) for s, f in zip(syntax, fmt)]
    return acmd.Command(ident, params)


def frame(n):
    return C('FRAME', Frames=float(n))


HIT_KEYS = ('ID', 'Part', 'Bone', 'Damage', 'Angle', 'KBG', 'FKB', 'BKB', 'Size', 'X', 'Y', 'Z', 'Effect', 'Trip',
            'Hitlag', 'SDI', 'Clang', 'Rebound', 'ShieldDamage', 'SFXLevel', 'SFXType', 'Ground/Air',
            'Direct/Indirect', 'Type')


def hitbox(i, bone, dmg, angle, kbg, fkb, bkb, size, x, y=0.0, z=0.0, sfx_level=0, sfx_type=1, typ=4, hitstun=None):
    vals = [i, 0, bone, float(dmg), angle, kbg, fkb, bkb, float(size), float(x), float(y), float(z), 0, 0, 1.0, 1.0,
            1, 1, 0, sfx_level, sfx_type, 3, 1, typ]
    if hitstun is None:
        return C('Hitbox', **dict(zip(HIT_KEYS, vals)))
    # v2.7: an Extra hitbox (docs/acmd-extra-commands.md): the plain Hitbox's fields, the specials at a plain hitbox's
    # own (HitBits 0x3F, CollisionPart 0xF, Shieldable, FacingRestrict 3), and HitstunMul (negative: frames added)
    kw = dict(zip(HIT_KEYS, vals))
    kw.update({'HitBits': 0x3F, 'Unk41': 0, 'CollisionPart': 0xF, 'NoScale': 0, 'Shieldable': 1, 'Reflectable': 0,
               'Absorbable': 0, 'Rehit': 0, 'IgnoreInvuln': 0, 'HitAllStates': 0, 'FacingRestrict': 3,
               'NoGrabRelease': 0, 'TeamDamage': 0, 'DisableHitlag': 0, 'NoGFX': 0, 'Flinchless': 0, 'Shape': 0,
               'HitstunMul': float(hitstun), 'HitstopMul': 0.0, 'HitstopFrames': 0, 'SelfHitstopMul': 0.0,
               'SelfHitstopFrames': 0, 'DIMul': 0.0})
    return C('Extra_Special_Hitbox', **kw)


# joint ids (0 TransN, n = model.jtb table 0 entry n - 1; Mario's table): his hands / forearms
L_ARM, L_HAND, R_ARM, R_HAND = 0x10, 0x11, 0x16, 0x17
ANG = 361          # the Sakurai angle

# his jab (MHUR ParamDB DamageParamTable 地上格闘1 - 4: 20 / 30 / 25 / 25 -> 2.7 / 4.0 / 3.3 / 3.3 %) and forward air
# (空中格闘1: 60 -> 8 %). v2.2: every frame MHUR's own (tools/cementoss_mhur_timing.py, the motions play at MHUR's
# speed): the hit windows = the montages' ANS_Attack, the next jab (flag 0x2100000D, Mario's own combo flag v1 left
# out: the user's "only jab 1") = AN_AttackComboChain, the IASA (CANCEL, vl) = AN_ReturnToNormal. (start, end, hand
# [, a launch: MHUR DamageType 3 / HitPower]) per hit; the jab 3's three hits each hit (Hit_Log_Clear between)
# v2.5 (MHUR's own hit volumes): the jab montages' ANS_Attack: a sphere on "root", _radius 90 cm (jab 3's last hit,
# 地上格闘4: 100), offset (0, -80, 100) cm (Ch000's: 80 ahead, 100 up; MHUR's root faces -Y) -> x 0.13048: (size, y up,
# z ahead) on TransN (bone 0), one hitbox a hit
JAB_ROOT = (11.74, 13.05, 10.44)
# v2.7 (the user: "jabs don't have enough hitstun to connect into themselves"): MHUR's jab hits are DamageType 2 (a
# weak flinch, ParamDB DamageParamTable 地上格闘1 - 3, AdditinalSeconds 0): the victim plays its weak damage reaction
# (Ch000 dm102_DmgFrontNagara: 0.7 s), which outlasts the gap to the next jab's hit; Smash's hitstun from the same
# knockback (set 15 / 20 -> ~30 -> 11 - 13 frames) doesn't. Kept MHUR's timing and knockback; frames added with an
# Extra hitbox's HitstunMul (negative: that many frames more): the gap from this hit's first frame to the next jab's
# first hit (its chain frame + its first hit frame) + 1, less the hitstun of the lightest case (the heaviest
# fighter, weight 130): jab 1 14 -> 28 + 11: 26 needed, 11 given: -15; jab 2 11 -> 23 + 12: 25, 12: -13; jab 3's
# first two hits (12 -> 18, 18 -> 23: 7 / 6 needed, 11 given): -3 for margin (tools/cementoss_msc_test.py
# jab_hitstun_tests)
# v2.9 (the user: "make jab's hits unable to make a grounded opponent slip off the edge"): Hitbox_Hold(0, 1) (ground hold,
# exe_v46y_hold and later: cem8) on jab 1, jab 2 and jab 3's first two hits: a grounded victim not launched upward isn't
# moved by the hit (damage, hitstun, hitlag kept); in the air as before. Not on jab 3's launcher
JAB = {
    'attack11': dict(windows=[(14, 18, 'R')], dmg=2.7, angle=ANG, kbg=100, fkb=15, bkb=0, combo=28, span=33, sfx=0x35,
                     root=JAB_ROOT, hitstun=-15, hold=True),
    'attack12': dict(windows=[(11, 14, 'L')], dmg=4.0, angle=ANG, kbg=100, fkb=20, bkb=0, combo=23, span=28, sfx=0x36,
                     root=JAB_ROOT, hitstun=-13, hold=True),
    'attack13': dict(windows=[(12, 15, 'L'), (18, 20, 'R'),
                              (23, 26, 'L', dict(angle=45, kbg=105, fkb=0, bkb=40, root=(13.05, 13.05, 10.44),
                                                 hitstun=None, hold=False))],
                     dmg=3.3, angle=ANG, kbg=50, fkb=0, bkb=20, combo=None, sfx=0x37, root=JAB_ROOT, hitstun=-3,
                     hold=True),
}
FAIR = dict(windows=[(13, 25, 'R')], dmg=8.0, angle=55, kbg=80, fkb=0, bkb=30, landing=(3, 36), sfx=0x35)
# v2.5 (MHUR's own hit volume): at011_AttackAir1_Montage's ANS_Attack_0: a capsule on "root", _radius 80 cm, _height
# 145 cm (UE's half height, the caps included: its straight part +-65 cm), offset (0, -160, 80) cm turned -90 about X
# (its axis along the facing; MHUR's root faces -Y), Ch000's offset (_editCharaId Ch101). x 0.13048: radius 10.44,
# centre 20.88 ahead and 10.44 up, from 12.4 to 29.4 ahead: two spheres on TransN (bone 0) at its ends
FAIR_MHUR = [(0, 10.44, 10.44, 12.40), (1, 10.44, 10.44, 29.36)]      # (id, size, y up, z ahead)
CANCEL = {'attack11': 44, 'attack12': 36, 'attack13': 51, 'attackairf': 36}
HAND = {'L': (L_HAND, L_ARM), 'R': (R_HAND, R_ARM)}


def hit_script(spec, sfx_level=0, sfx_type=1, typ=4):
    out = []
    for k, w in enumerate(spec['windows']):
        s, e, side = w[:3]
        v = dict(spec, **(w[3] if len(w) > 3 else {}))
        hand, arm = HAND[side]
        if v.get('root'):
            size, y, z = v['root']
            out += [frame(s)] + ([C('Hit_Log_Clear', Part=0)] if k else []) + [
                hitbox(0, 0, v['dmg'], v['angle'], v['kbg'], v['fkb'], v['bkb'], size, 0.0, y, z,
                       sfx_level=sfx_level, sfx_type=sfx_type, typ=typ, hitstun=v.get('hitstun'))] + \
                ([C('Hitbox_Hold', ID=0, Mode=1)] if v.get('hold') else []) + [
                frame(e), C('Remove_All_Hitboxes')]
            continue
        out += [frame(s)] + ([C('Hit_Log_Clear', Part=0)] if k else []) + [
                hitbox(0, hand, v['dmg'], v['angle'], v['kbg'], v['fkb'], v['bkb'], 3.6, 2.0,
                       sfx_level=sfx_level, sfx_type=sfx_type, typ=typ),
                hitbox(1, arm, v['dmg'], v['angle'], v['kbg'], v['fkb'], v['bkb'], 2.6, 1.5,
                       sfx_level=sfx_level, sfx_type=sfx_type, typ=typ),
                frame(e), C('Remove_All_Hitboxes')]
    return out


def scripts(a):
    body = os.path.join(a.out, 'script', 'animcmd', 'body')
    tmp = os.path.join(body, 'game.bin')
    # the roll-off speed (universal mechanics: the default 2.2 / 1.0) on Mario's rolls
    subprocess.run([sys.executable, os.path.join(HERE, 'rolloff_acmd.py'), os.path.join(a.mario_scripts, 'game.bin'),
                    tmp, '--plain', '--add', 'EscapeF', 'EscapeB'], check=True)
    g = acmd.ACMDFile.load(tmp)
    end = [acmd.Command(acmd.END)]
    for name, spec in JAB.items():
        s = hit_script(spec, sfx_level=1 if name == 'attack13' else 0)
        g.scripts[acmd.crc(name)] = s + end
    jab_chain(g)
    lo, hi = FAIR['landing']
    s0, e0 = FAIR['windows'][0][:2]
    s = [frame(lo), C('ON_FLAG', Variable=0x2100000D), frame(s0)] + \
        [hitbox(i, 0, FAIR['dmg'], FAIR['angle'], FAIR['kbg'], FAIR['fkb'], FAIR['bkb'], size, 0.0, y, z, sfx_level=1)
         for i, size, y, z in FAIR_MHUR] + [frame(e0), C('Remove_All_Hitboxes'), frame(hi),
                                             C('OFF_FLAG', Variable=0x2100000D)]
    g.scripts[acmd.crc('attackairf')] = s + end
    g.save(tmp)
    # effects: none of his yet (the user sends them); Mario's would fire at Mario's frames
    e = acmd.ACMDFile.load(os.path.join(body, 'effect.bin'))
    for name in list(JAB) + ['attackairf']:
        e.scripts[acmd.crc(name)] = list(end)
    e.save(os.path.join(body, 'effect.bin'))
    # sounds / rumble: Mario's swing at his hit frames
    so = acmd.ACMDFile.load(os.path.join(body, 'sound.bin'))
    for name, spec in list(JAB.items()) + [('attackairf', FAIR)]:
        s = [frame(spec['windows'][0][0]), C('Sound_Effect', SFX=spec['sfx'])]
        if name == 'attack13':
            s.append(C('Low_Voice_Clip', Sequence=0x80000007))
        so.scripts[acmd.crc(name)] = s + end
    so.save(os.path.join(body, 'sound.bin'))
    ex = acmd.ACMDFile.load(os.path.join(body, 'expression.bin'))
    for name, spec in list(JAB.items()) + [('attackairf', FAIR)]:
        old = ex.scripts.get(acmd.crc(name), [])
        keep = [c for c in old if c.name in ('Item_Visibility', 'SLOPE')]
        ex.scripts[acmd.crc(name)] = keep + [frame(spec['windows'][0][0] - 1),
                                             C('Rumble', Kind=0x11 if name == 'attackairf' else 0x10, StartFrame=0)] + end
    ex.save(os.path.join(body, 'expression.bin'))
    for name in list(JAB) + ['attackairf']:
        print(name)
        print(acmd.fmt_script(g.scripts[acmd.crc(name)], '    '))


# ---------------------------------------------------------------- vl: cancel frames, shapes
# hurtboxes: (joint id, bone, its end (a bone, or a fraction of the way from the bone to its own bind top), the bones
# whose skin measures the radius, part, height); Mario's ten, on his body
HURT = [
    (0xC, 'WaistN', 'NeckN', ('COG', 'hip', 'waist', 'spine', 'chest'), 0, 1),
    (0x13, 'HeadN', 'top', ('head', 'face', 'jaw_A', 'L_eye', 'R_eye'), 0, 2),
    (0x15, 'RShoulderJ', 'RArmJ', ('R_arm', 'R_arm_EX'), 0, 1),
    (0xF, 'LShoulderJ', 'LArmJ', ('L_arm', 'L_arm_EX'), 0, 1),
    (0x16, 'RArmJ', 'hand', ('R_elbow', 'R_elbow_EX', 'R_wrist_EX', 'R_hand'), 1, 1),
    (0x10, 'LArmJ', 'hand', ('L_elbow', 'L_elbow_EX', 'L_wrist_EX', 'L_hand'), 1, 1),
    (0x8, 'RLegJ', 'RKneeJ', ('R_leg', 'R_leg_EX'), 3, 0),
    (0x4, 'LLegJ', 'LKneeJ', ('L_leg', 'L_leg_EX'), 3, 0),
    (0x9, 'RKneeJ', 'RFootJ', ('R_knee', 'R_knee_EX', 'R_ankle'), 3, 0),
    (0x5, 'LKneeJ', 'LFootJ', ('L_knee', 'L_knee_EX', 'L_ankle'), 3, 0),
]
LEDGE = [(0.0, 15.0, 17.0, 17.0), (0.0, 4.0, 10.2, 10.2)]     # Ganondorf's (the same build)


def shapes(sk, psk):
    """hurtboxes / ECB from his bind: each capsule along its bone (to the next bone, or the hand to the fingers' middle,
    the head to its top), its radius the 60th percentile of his skin's distance from it"""
    pos = U.C @ psk.points.T
    pos = (pos.T * U.load_config(CONFIG)['scale'])
    top_w = {}
    for w, p, b in psk.weights:
        if w > top_w.get(p, (0, None))[0]:
            top_w[p] = (w, psk.names[b])
    out = []
    for jid, bone, to, skin, part, height in HURT:
        i = sk.by_name[bone]
        p0 = sk.P[i]
        if to == 'top':
            pts = np.array([pos[p] for p, (_w, n) in top_w.items() if n in skin])
            p1 = p0 + np.array([0, (pts[:, 1].max() - p0[1]) * 0.45, 0])
        elif to == 'hand':
            hand = sk.by_name['LHandN' if bone.startswith('L') else 'RHandN']
            p1 = sk.P[hand] + 0.4 * (sk.P[sk.by_name[('L' if bone.startswith('L') else 'R') + '_middlefinger_A']] - sk.P[hand])
        else:
            p1 = sk.P[sk.by_name[to]]
        pts = np.array([pos[p] for p, (_w, n) in top_w.items() if n in skin])
        d = p1 - p0
        t = np.clip((pts - p0) @ d / max(d @ d, 1e-9), 0, 1)
        dist = np.linalg.norm(pts - (p0 + t[:, None] * d), axis=1)
        r = float(np.percentile(dist, 60))
        R = sk.R[i]
        a, b = R.T @ (p1 - p0) * 0.0, R.T @ (p1 - p0)
        # capsule ends pulled in by the radius (the ends are spheres)
        L = np.linalg.norm(b)
        if L > 2 * r:
            a2, b2 = b / L * r * 0.6, b / L * (L - r * 0.6)
        else:
            a2, b2 = a, b
        out.append(dict(x1=round(float(a2[0]), 3), y1=round(float(a2[1]), 3), z1=round(float(a2[2]), 3),
                        x2=round(float(b2[0]), 3), y2=round(float(b2[1]), 3), z2=round(float(b2[2]), 3),
                        radius=round(r, 3), bone=jid, part=part, height=height, unk=0, pool=2))
    head = sk.by_name['HeadN']
    ecb = [dict(bone=0x13, x=1.5, y=0.0, z=0.0), dict(bone=0x15, x=0.0, y=0.0, z=0.0), dict(bone=0xF, x=0.0, y=0.0, z=0.0),
           dict(bone=0x9, x=0.0, y=0.0, z=0.0), dict(bone=0x5, x=0.0, y=0.0, z=0.0), dict(bone=0x3, x=0.0, y=0.0, z=0.0)]
    del head
    return out, ecb


def vl(a):
    import fighter_param_vl as V
    import mtable
    import vl_shapes
    body = os.path.join(a.out, 'script', 'animcmd', 'body')
    mt = list(struct.unpack('>%dI' % (os.path.getsize(os.path.join(body, 'motion.mtable')) // 4),
                            open(os.path.join(body, 'motion.mtable'), 'rb').read()))
    vf = V.load(a.vl_in, 'mario')
    for name, c in CANCEL.items():
        i = mt.index(acmd.crc(name))
        (_p, t), = V.find(vf, 'm0[%d].2' % i, '0', {})
        print('  0x%03X %-11s cancel %d (Mario\'s %d)' % (i, name, c, t.value))
        t.set(c)
    open(a.vl_out, 'wb').write(vf.build())
    del mtable
    # shapes from his default costume's body
    src = a.src
    psk = U.Psk(psk_of(src, 'Default'))
    base = os.path.join(a.out, 'model', 'body', 'c00')
    mbase = os.path.join(a.mario, 'model', 'body', 'c00')
    sk = U.Skeleton(psk, os.path.join(mbase, 'model.vbn'), open(os.path.join(mbase, 'model.jtb'), 'rb').read(), config())
    del base
    hurt, ecb = shapes(sk, psk)
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        js = vl_shapes_json(a.vl_out, hurt, ecb)
        json.dump(js, f)
    try:
        subprocess.run([sys.executable, os.path.join(HERE, 'vl_shapes.py'), a.vl_out, '--apply', f.name, a.vl_out], check=True)
    finally:
        os.unlink(f.name)
    del vl_shapes
    for h in hurt:
        print('  hurtbox joint 0x%X: (%.2f %.2f %.2f) - (%.2f %.2f %.2f) r %.2f' % (
            h['bone'], h['x1'], h['y1'], h['z1'], h['x2'], h['y2'], h['z2'], h['radius']))


def vl_cancel(a):
    """v2.2: only the cancel (IASA) frames (CANCEL: MHUR's AN_ReturnToNormal) written into an existing vl file (v1's)"""
    import fighter_param_vl as V
    body = os.path.join(a.out, 'script', 'animcmd', 'body')
    mt = list(struct.unpack('>%dI' % (os.path.getsize(os.path.join(body, 'motion.mtable')) // 4),
                            open(os.path.join(body, 'motion.mtable'), 'rb').read()))
    vf = V.load(a.vl_in, 'mario')
    for name, c in CANCEL.items():
        i = mt.index(acmd.crc(name))
        (_p, t), = V.find(vf, 'm0[%d].2' % i, '0', {})
        print('  0x%03X %-11s cancel %d (was %d)' % (i, name, c, t.value))
        t.set(c)
    open(a.vl_out, 'wb').write(vf.build())


def vl_shapes_json(path, hurt, ecb):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        name = f.name
    subprocess.run([sys.executable, os.path.join(HERE, 'vl_shapes.py'), path, '--json', name], check=True,
                   stdout=subprocess.DEVNULL)
    js = json.load(open(name))
    os.unlink(name)
    js['hurtboxes'] = hurt
    js['ecb_bones'] = ecb
    js['ledge_boxes'] = [dict(zip(('x', 'y', 'w', 'h'), v)) for v in LEDGE]
    return js


# ---------------------------------------------------------------- msc
def msc(a):
    out = os.path.join(a.out, 'script', 'msc', 'cementoss.mscsb')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x', os.path.join(HERE, 'mscinfo.xml'),
                    os.path.join(CDIR, 'cementoss.c'), '-o', out], check=True)
    assert os.path.getsize(out) > 0
    print('cementoss.mscsb: %d bytes' % os.path.getsize(out))


# ---------------------------------------------------------------- v2: his articles (cement ball, pillar, wall, slab)
# Models from MHUR's effect meshes (the first upload's Effect/Mesh pskx: SM_ef_Ch101_wall_01 the pillar, wall_00 the
# wall, wall_02 the slab, skill02bullet_00 the ball) and their materials (MI_ef_Ch101_wall_L1 / L2 / L3: colour x the
# cement_RGBA channel (A / G / B), the variation's normal map, the UV tiling): three variants a block (MHUR's L1 / L2 /
# L3, levels 1-3 / 4-8 / 9; their cross-section x 1 / 1.15 / 1.3: size+ at levels 4 and 9), motion k showing variant k
# (the others' bones scaled to 0). A block lies along +Z (weapon models do; the facing / 0x2717 turn it): each variant's
# mesh in its bind collapsed onto the origin's plane, its vertices on Tip<k>N / Base<k>N weighted by how far along the
# mesh they are, so the MSC draws any length by moving Base<k>N back (and Tip<k>N forward: the slab) along Z (ModelModule
# 7, joints 0x7D0 + bone). The ball: one rigid mesh.
ART_BONES = ['TopN', 'Tip0N', 'Base0N', 'Tip1N', 'Base1N', 'Tip2N', 'Base2N']
# v2.4 (the user's bug 27): the pillar's 4th variant lies along its facing (+Z), its cross-section centred: a pillar
# from a wall grows out of it by the facing alone (the 0x2717 turns did nothing in game: it clipped into the wall)
# v2.4 (bug 31): its variants 4 - 6 the standing L1 - L3 turned 180 about X (a ceiling's, growing down) and 7 the lying
# one turned 180 about Y (out of a wall the other way): growing them by moving a Tip the other way mirrored the mesh
# (drawn inside out). Motion k shows variant k and k + 4 (the four motion slots are the base's); the MSC scales the one
# it doesn't use to nothing (ModelModule 0) and leaves its Tip / Base at the origin (at worst a flat sliver in the surface)
ART_BONES_H = ART_BONES + ['Tip3N', 'Base3N', 'Tip4N', 'Base4N', 'Tip5N', 'Base5N', 'Tip6N', 'Base6N', 'Tip7N', 'Base7N']


def art_bones(n):
    """TopN and Tip<k>N / Base<k>N for n variants"""
    return ['TopN'] + [b for k in range(n) for b in ('Tip%dN' % k, 'Base%dN' % k)]


# v2.8 (the user: the level-up gimmick cut): only level 1's variants are built (the L2 / L3 ones' slots stay empty:
# the variant numbers below unchanged); the per-level sizes are kept in the README.
# v2.5 (MHUR's DB, Projectile/Bullet/Ch101): each level tier's own size and a cracked copy of every variant (MHUR shows
# its _Crack mesh once the block's health is down to ひび割れ体力: here the same mesh, its texture cracked by
# T_ef_Ch101_wall_0N_Crack_C's crack lines; the MSC swaps to it). Pillar (Unique1.json スケール XY 2 / 2.4 / 3 on
# SM_ef_Ch101_wall_01, then the user's half): variants 0 - 7 as v2.4, 8 - 15 their cracked copies; the standing and
# ceiling ones at their tier's size, the lying ones (3 / 7) at L1's (the MSC scales them: ModelModule 0). Wall
# (Unique2.json: no XY scale): 0 - 2, cracked 3 - 5. Slab (Unique3.json 補間後メッシュスケール 2 / 2.5 / (3, 3, 6), on the
# user's L1 size: x 1 / 1.25 / 1.5 across, x 1 / 1.25 / 3 thick): 0 - 2, cracked 3 - 5
PILLAR_XY = (1.0, 1.2, 1.5)
SLAB_XY = (1.0, 1.25, 1.5)
SLAB_Z = (1.0, 1.25, 3.0)
CRACK_TEX = {'cempillar': 'T_ef_Ch101_wall_01_Crack_C', 'cemwall': 'T_ef_Ch101_wall_00_Crack_C',
             'cemslab': 'T_ef_Ch101_wall_02_Crack_C'}
# MI_ef_Ch101_wall_L1 / L2 / L3: Color (linear), the cement_RGBA channel, the UV tiling (uNum, vNum)
CEMENT = [((0.38, 0.41, 0.41), 3, (2, 1), 'T_ef_Ch101_Cement_L1_00_N'),
          ((0.25, 0.27, 0.26), 1, (2, 2), 'T_ef_Ch101_Cement_L2_00_N'),
          ((0.209767, 0.223958, 0.221721), 2, (2, 2), 'T_ef_Ch101_Cement_L3_00_N')]
BALL_COLOUR = (0.223442, 0.244993, 0.25)        # MI_ef_Ch101_skill02Bullet_00
# v2.2: the blocks at MHUR's own size and orientation (the user's bugs 9 / 15). MHUR's meshes are in cm and his body
# (SK_Ch101_Default_00) is 180.1 cm tall: K = 23.5 / 180.1 Smash units a cm (his Smash height 23.5). Which mesh is
# which (MHUR data): the skills' projectiles name their generators Unique1 / WrappedUnique2 / Unique3 (ab001 / sa000 /
# sa040 notifies), and their break effects' pieces (PS_Ch101_skill01 / 02 / 03 WallBreak: SM_ef_Ch101_wallBreak_00-09 /
# 10-19 / 20-29) match SM_ef_Ch101_wall_00 (330 x 185 cm, 497 tall) / wall_01 (188 x 190, 497) / wall_02
# (500 x 500 x 50): alpha's pillar = wall_00, beta's wall section = wall_01, gamma's slab = wall_02. A wall in MHUR
# faces the way it was shot (its broad side across the path), so the broad side spans the depth (model X) and the
# narrow one the stage (model Z, the facing): seen from the game camera edge-on, as MHUR shows it to the shooter.
# Per block: mesh, its growth (model 'y': rises, Tip / Base on Y; 'z': spreads both ways along the facing), the UE axis
# it grows along and its (start, end) in cm, the UE axes on model X (depth) and on the other cross axis
MHUR_K = 23.5 / 180.1
# v2.3 (the user's bugs 21 / 22): MHUR's own blocks from its Projectile blueprints: alpha's pillar BPB_Cement = the
# square column SM_ef_Ch101_wall_01, beta's section BPB_RiseCement = the wall SM_ef_Ch101_wall_00 (its 330 cm broad
# side along the stage: attached sections make one wall), gamma's slab BPB_Cement3 = wall_02 (v2.2 had alpha / beta
# the wrong way round, from the break effects). Their collision meshes (SM_ef_Ch101_wall00 / 01 / 02_collision) have
# the meshes' own bounds; the per-level children (_L1 / _L2 / _L3) change no size. At his scale (the user's halving is
# on hold until he has seen the real sizes). The last entry: an extra scale (1: MHUR's).
BLOCKS = {
    'cempillar': ('SM_ef_Ch101_wall_01', 'y', 2, (0.0, 497.6), 0, 1, 1.25),    # v2.5: XY 2 (DB) at 62.5 % (bug 34)
    'cemwall': ('SM_ef_Ch101_wall_00', 'y', 2, (0.0, 497.5), 1, 0, 0.625),     # v2.7: 62.5 % (the pillars', the user)
    'cemslab': ('SM_ef_Ch101_wall_02', 'z', 0, (-250.0, 250.0), 1, 2, 1.0),
}
WALL_SEG = 0.6                         # v3.3: beta's sections x this along the wall (cementoss.c cem_b_seg)
BALL_RADIUS = 55.0 * 23.5 / 180.1      # MHUR's SM_ef_Ch101_skill02bullet_00 (r ~55 cm) at his scale: 7.2


def srgb(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def read_pskx(path):
    """a static mesh pskx (no skeleton): points, wedges (point, uv, material), faces, materials, normals"""
    b = open(path, 'rb').read()
    c = U.chunks(b)
    ds, dc, o = c['PNTS0000']
    pts = np.frombuffer(b, '<f4', dc * 3, o).reshape(-1, 3).astype(np.float64)
    ds, dc, o = c['VTXW0000']
    w = np.frombuffer(b, np.dtype([('p', '<u2'), ('pad', '<u2'), ('u', '<f4'), ('v', '<f4'), ('m', 'u1'), ('r', 'u1'),
                                   ('pad2', '<u2')]), dc, o)
    ds, dc, o = c['FACE0000']
    f = np.frombuffer(b, np.dtype([('w', '<u2', 3), ('m', 'u1'), ('a', 'u1'), ('s', '<u4')]), dc, o)
    nrm = None
    for k in c:
        if k.startswith('VTXNORMS'):
            ds, dc, o = c[k]
            nrm = np.frombuffer(b, '<f4', dc * 3, o).reshape(-1, 3).astype(np.float64)
    return dict(pts=pts, wp=w['p'].astype(np.int64), uv=np.stack([w['u'], w['v']], 1).astype(np.float64),
                faces=f['w'].astype(np.int64), nrm=nrm)


def art_vbn(names):
    import edge_snake_articles as ES
    return ES.vbn(names)


def art_jtb(n):
    return struct.pack('>H', n) + struct.pack('>%dH' % n, *range(n))


def block_polys(mesh, spec, k, tmpl, tex_ids, tex=None, turn=None, xs=1.0, ys=1.0):
    """variant k's polygon (k: MHUR's L1 / L2 / L3 look, x1 / 1.15 / 1.3 size): MHUR's mesh at his scale, its growth
    axis collapsed onto 0 and weighted Tip / Base by the way along (the article sets the length: ModelModule 7 on
    Tip<k>N, along Y for a rising block, +Z / -Z for the slab). turn (v2.4, bug 31): 'x' the variant turned 180 about
    X (it grows down -Y: a ceiling's), 'y' turned 180 about Y (it grows along -Z: a wall's the other way); a Tip moved
    the other way would mirror the mesh, and a mirrored mesh draws inside out (its front faces culled)"""
    import nud
    import ultimate_fighter as UF
    _m, grow, gax, (glo, ghi), xax, oax, scale = spec
    sz = MHUR_K * scale                  # v2.3: the levels' variants one size (MHUR's _L1 - _L3 children)
    wedges = mesh['wp']
    P = mesh['pts'][wedges]
    N = mesh['nrm'][wedges] if mesh['nrm'] is not None else np.tile([0, 0, 1.0], (len(wedges), 1))
    tri = mesh['faces'][:, [0, 2, 1]]          # (umodel / FModel wind clockwise against the normals)
    tex = k if tex is None else tex
    _col, ch, (un, vn), _n = CEMENT[tex % 3]
    g = np.clip((P[:, gax] - glo) / (ghi - glo), 0.0, 1.0)
    x = (P[:, xax] - 0.5 * (P[:, xax].min() + P[:, xax].max())) * sz * xs
    if grow == 'y':
        z = (P[:, oax] - 0.5 * (P[:, oax].min() + P[:, oax].max())) * sz * ys
        pos = [np.stack([x, np.zeros(len(P)), z], 1)]
        nrm = [np.stack([N[:, xax] / xs, N[:, gax], N[:, oax] / ys], 1)]
    elif grow == 'zc':
        y = (P[:, oax] - 0.5 * (P[:, oax].min() + P[:, oax].max())) * sz * ys   # a pillar lying along +Z, centred
        pos = [np.stack([x, y, np.zeros(len(P))], 1)]
        nrm = [np.stack([N[:, xax] / xs, N[:, oax] / ys, N[:, gax]], 1)]
    else:
        y = (P[:, oax] - P[:, oax].max()) * sz * ys     # the slab's top at 0 (its collision line)
        pos = [np.stack([x, y, np.zeros(len(P))], 1)]
        nrm = [np.stack([N[:, xax] / xs, N[:, oax] / ys, N[:, gax]], 1)]
    if turn == 'x':
        pos[0] = pos[0] * [1.0, -1.0, -1.0]
        nrm[0] = nrm[0] * [1.0, -1.0, -1.0]
    elif turn == 'y':
        pos[0] = pos[0] * [-1.0, 1.0, -1.0]
        nrm[0] = nrm[0] * [-1.0, 1.0, -1.0]
    elif turn == 'q':                    # v3.1.1: a quarter turn about Y (its length from model Z onto model X)
        pos[0] = pos[0][:, [2, 1, 0]] * [1.0, 1.0, -1.0]
        nrm[0] = nrm[0][:, [2, 1, 0]] * [1.0, 1.0, -1.0]
    nrm[0] = nrm[0] / np.maximum(np.linalg.norm(nrm[0], axis=1, keepdims=True), 1e-9)
    tri = wind_out(pos[0], nrm[0], g, tri, grow_dirs(grow, turn))
    uv = [mesh['uv'] * [un, vn]]
    fr = [g]
    idx = [tri]
    pos, nrm, uv, fr = np.concatenate(pos), np.concatenate(nrm), np.concatenate(uv), np.concatenate(fr)
    p = nud.Polygon()
    p.pos, p.nrm = pos, nrm
    tn = np.cross(nrm, [0.0, 1.0, 0.0])
    bad = np.linalg.norm(tn, axis=1) < 1e-4
    tn[bad] = np.cross(nrm[bad], [1.0, 0.0, 0.0])
    tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    p.tan, p.bit = tn, np.cross(nrm, tn)
    bi = np.zeros((len(pos), 4), np.int64)
    bw = np.zeros((len(pos), 4), np.int64)
    bi[:, 0], bi[:, 1] = 1 + 2 * k, 2 + 2 * k           # Tip<k>N, Base<k>N
    wt = np.round(255 * fr).astype(np.int64)
    bw[:, 0], bw[:, 1] = wt, 255 - wt
    p.bones, p.weights = bi, bw
    p.uvs = [uv]
    p.col = np.full((len(pos), 4), UF.WHITE)
    p.idx = np.concatenate(idx).ravel()
    m = tmpl['opaque'].copy()
    m.textures[0]['hash'], m.textures[1]['hash'] = tex_ids[tex]
    for tt in m.textures[:2]:
        tt['wrap_s'], tt['wrap_t'] = 1, 1
    p.materials = [m]
    return p


def grow_dirs(grow, turn=None):
    """the way a variant's Tip (and Base) move as the article grows it: (tip, base) unit vectors"""
    if grow == 'y':
        return (0.0, -1.0 if turn == 'x' else 1.0, 0.0), (0.0, 0.0, 0.0)
    if grow == 'zc':
        return (0.0, 0.0, -1.0 if turn == 'y' else 1.0), (0.0, 0.0, 0.0)
    return (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)            # the slab: Tip +Z, Base -Z


def wind_out(pos, nrm, g, tri, dirs, length=20.0):
    """v2.4 (the user's bug 31: the pillar's near side didn't draw, its back faces showed): every triangle wound
    counter-clockwise seen from the side its normals face (NUD / GX2 front faces; the material culls the back), with the
    variant grown (its collapsed mesh's winding can't be read at length 0). umodel's order flipped by the axis swap of
    a mesh read Y-up from MHUR's Z-up (the pillar's x / z / y: a mirror) came out inside out"""
    tip, base = np.asarray(dirs[0]), np.asarray(dirs[1])
    q = pos + length * (g[:, None] * tip + (1.0 - g[:, None]) * base)
    gn = np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]])
    flip = (gn * nrm[tri].sum(1)).sum(1) < 0
    out = tri.copy()
    out[flip] = tri[flip][:, [0, 2, 1]]
    return out


def cement_textures(tex, fx, keyed=True, crack=None, levels_cut=True):
    """the three variants' (colour, normal) texture ids: colour = sRGB(Color) x (0.4 + 0.6 x its cement_RGBA channel);
    with crack (a T_ef_Ch101_wall_0N_Crack_C name) three more after them: the same, darkened along its crack lines (G)
    and shaded by its pieces (R)"""
    from PIL import Image
    rgba = U.load_rgba(os.path.join(fx, 'Tex', 'T_ef_Ch101_cement_RGBA.png')).astype(np.float64)
    out = []
    cr = None
    if crack:
        im = Image.open(os.path.join(fx, 'Tex', crack + '.png')).convert('RGB').resize(rgba.shape[1::-1])
        cr = np.asarray(im).astype(np.float64) / 255.0
    for pas in ((0, 1) if crack else (0,)):
        for k, (col, ch, _uv, nmap) in enumerate(CEMENT):
            if k and levels_cut:
                out.append((None, None))        # v2.8: MHUR's L2 / L3 looks not built (no levels)
                continue
            a = rgba[..., ch] / 255.0
            img = np.zeros(rgba.shape[:2] + (4,), np.float64)
            img[..., :3] = 255.0 * srgb(col) * (0.4 + 0.6 * a[..., None])
            if pas:
                img[..., :3] *= ((1.0 - 0.7 * cr[..., 1]) * (0.8 + 0.2 * cr[..., 0]))[..., None]
            img[..., 3] = 255
            c = tex.add(('crack' if pas else 'cement', k), np.clip(np.round(img), 0, 255).astype(np.uint8), 512)
            n = tex.add(('normal', k), U.load_rgba(os.path.join(fx, 'Tex', nmap + '.png')), 512)
            out.append((c, n))
    return out


# v3.1: the up special's stairs (cemslab motion 1; tools/cementoss_articles_msc.py st_*): STAIRS_N steps along a line
# rising STAIRS_DEG from the article's origin along its +Z (its facing), STAIRS_DS apart along the line; each step a
# block of MHUR's slab mesh (SM_ef_Ch101_wall_02, the cement look: no new art) scaled to its tread (run along Z,
# STAIRS_W across), its top through the line at the tread's middle (feet on the line stand on the treads), STAIRS_DROP
# deep so the blocks overlap into one flight.
# v3.1.1 (the user: "the stairs look really 2 dimensional"): v3.1 squashed the 500 x 500 x 50 cm slab to 18 x 4.2 x 6
# with its smooth corner normals (every vertex (0.88, 0.34, 0.34)-like) divided by the target sizes instead of the
# scale factors: a side face's normals pointed mostly along the run and its corners swung 45 degrees, so each block
# shaded as one smooth blob and the flight's camera-facing sides as one flat sawtooth; its UVs were the slab's own,
# squeezed (a side face showed a 0.5 x 0.025 strip of the texture over 4.2 x 6 units: streaks) and the same on every
# step. Now each step is the slab mesh re-cut to the step (its 2.5 cm chamfer kept at his scale, MHUR_K: not squashed
# with the block), flat-shaded (each face its own normal: the tread, the riser, the sides and the chamfers lit apart),
# the cement texture box-mapped per face at the slab block's own density (MHUR's tiling (2, 1) over 500 cm), each step
# its own offset into it; STAIRS_W the slab block's depth (500 cm at his scale: v3.1 18).
STAIRS_N = 24
STAIRS_DEG = 40.0
STAIRS_DS = 5.5
STAIRS_W = 500.0 * MHUR_K               # 65.2 (v3.1: 18)
STAIRS_DROP = 6.0



def step_mesh(mesh, lo, hi):
    """MHUR's slab mesh re-cut to the box lo - hi (model x, y, z): each point at its side's face, its chamfer kept at
    his scale (the mesh's model axes: x = UE x, y = UE z (its thickness), z = UE y); flat triangles (3 vertices
    each), wound counter-clockwise from outside, with their face normals"""
    P = mesh['pts']
    ue = np.stack([P[:, 0], P[:, 2], P[:, 1]], 1)                  # model x, y, z
    half_ue = np.abs(ue).max(0)
    c, half = (lo + hi) / 2.0, (hi - lo) / 2.0
    pts = c + np.sign(ue) * (half - (half_ue - np.abs(ue)) * MHUR_K)    # the chamfer (2.5 cm) at his scale
    tri = mesh['wp'][mesh['faces']]                                  # faces -> point indices
    v = pts[tri]                                                     # (n, 3, 3)
    fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    out = ((v.mean(1) - c) * fn).sum(1) < 0
    v[out] = v[out][:, [0, 2, 1]]
    fn[out] = -fn[out]
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    return v.reshape(-1, 3), np.repeat(fn, 3, 0)


def box_uv(pos, nrm, du, dv, off):
    """the texture projected along each face's main axis at du / dv repeats a unit (u along the step's x or z, v down)"""
    ax = np.abs(nrm).argmax(1)
    u = np.where(ax == 0, pos[:, 2], pos[:, 0])
    v = np.where(ax == 1, pos[:, 2], -pos[:, 1])
    return np.stack([u * du + off[0], v * dv + off[1]], 1)


def stairs_polys(mesh, tmpl, tex_ids, first_bone):
    import nud
    import ultimate_fighter as UF
    run = STAIRS_DS * math.cos(math.radians(STAIRS_DEG))
    rise = STAIRS_DS * math.sin(math.radians(STAIRS_DEG))
    _col, _ch, (un, vn), _n = CEMENT[0]
    du, dv = un / (500.0 * MHUR_K), vn / (500.0 * MHUR_K)          # the slab block's own texel density
    out = []
    for k in range(STAIRS_N):
        top = (k + 0.5) * rise
        lo = np.array([-STAIRS_W / 2, top - STAIRS_DROP, k * run])
        hi = np.array([STAIRS_W / 2, top, (k + 1) * run])
        pos, nrm = step_mesh(mesh, lo, hi)
        off = ((k * 0.381966) % 1.0, (k * 0.618034) % 1.0)            # each step its own part of the texture
        p = nud.Polygon()
        p.pos, p.nrm = pos, nrm
        tn = np.cross(nrm, [0.0, 1.0, 0.0])
        bad = np.linalg.norm(tn, axis=1) < 1e-4
        tn[bad] = np.cross(nrm[bad], [1.0, 0.0, 0.0])
        tn /= np.linalg.norm(tn, axis=1, keepdims=True)
        p.tan, p.bit = tn, np.cross(nrm, tn)
        bi = np.zeros((len(pos), 4), np.int64)
        bw = np.zeros((len(pos), 4), np.int64)
        bi[:, 0] = first_bone + k
        bw[:, 0] = 255
        p.bones, p.weights = bi, bw
        p.uvs = [box_uv(pos, nrm, du, dv, off)]
        p.col = np.full((len(pos), 4), UF.WHITE)
        p.idx = np.arange(len(pos))
        m = tmpl['opaque'].copy()
        m.textures[0]['hash'], m.textures[1]['hash'] = tex_ids[0]
        for tt in m.textures[:2]:
            tt['wrap_s'], tt['wrap_t'] = 1, 1
        p.materials = [m]
        out.append(p)
    return out


def art_motion(head, names, k, frames=2):
    """motion k: variant k (an int, or a set of them) shown, the others' Tip / Base scaled to nothing"""
    import ultimate_fighter as UF
    o = omo.Omo(b'OMO ' + head + struct.pack('>HHH', 0, frames, 0) + struct.pack('>III', 0x20, 0x20, 0x20))
    for i, n in enumerate(names):
        h = zlib.crc32(n.encode()) & 0xFFFFFFFF
        hide = n[-2:] == 'NN' and False
        mt = re.match(r'^(?:Tip|Base)(\d+)N$', n)
        v = int(mt.group(1)) if mt else None
        if n.startswith('Step'):
            v = 'stairs'                    # v3.1: the stairs' steps, shown only in their motion ('stairs' in k)
        s = 1.0 if v is None or v in (k if isinstance(k, (set, tuple)) else (k,)) else 0.0
        UF._node(o, h, np.zeros((frames, 3)), np.tile([0, 0, 0, 1.0], (frames, 1)), np.full((frames, 3), s))
    return o.encode()


def articles(a):
    """OUT_FIGHTER/model/<article>/c00-c07, motion/<article>/main.pac, script/animcmd/weapon/<article>/ (game: the
    hitbox from VAR_0 / VAR_1, effect / sound empty), script/msc/<article> (tools/cementoss_articles_msc.py)"""
    import nud
    import ultimate_fighter as UF
    import fighter_texture_ids as TX
    fx = os.path.join(a.src, 'Effect')
    mario = a.mario
    tmpl = UF.templates(nud.read(os.path.join(mario, 'model', 'body', 'c00', 'model.nud')))
    fb_model = os.path.join(mario, 'model', 'fireball', 'c00')
    head = omo.Omo(omo.pac_read(os.path.join(mario, 'motion', 'fireball', 'main.pac'))[0][1]).head
    anims = {n: s['anims'] for n, s in
             next(r for r in json.load(open(os.path.join(HERE, 'extra_kinds.json')))['kinds']
                  if r['name'] == 'cementoss')['weapons'].items()}
    for art in ('cempillar', 'cemwall', 'cemslab', 'cemball'):
        tex = UF.Textures(None, TX.article_id('cementoss', art))
        if art == 'cemball':
            names = ['TopN', 'BallN']
            m = read_pskx(os.path.join(fx, 'Mesh', 'SM_ef_Ch101_skill02bullet_00.pskx'))
            P = m['pts'][m['wp']]
            kk = BALL_RADIUS / 55.0
            p = nud.Polygon()
            p.pos = np.stack([P[:, 1], P[:, 2], P[:, 0]], 1) * kk
            N = m['nrm'][m['wp']]
            p.nrm = np.stack([N[:, 1], N[:, 2], N[:, 0]], 1)
            p.nrm /= np.maximum(np.linalg.norm(p.nrm, axis=1, keepdims=True), 1e-9)
            tn = np.cross(p.nrm, [0.0, 1.0, 0.0])
            bad = np.linalg.norm(tn, axis=1) < 1e-4
            tn[bad] = np.cross(p.nrm[bad], [1.0, 0.0, 0.0])
            tn /= np.linalg.norm(tn, axis=1, keepdims=True)
            p.tan, p.bit = tn, np.cross(p.nrm, tn)
            p.bones = np.zeros((len(P), 4), np.int64)
            p.bones[:, 0] = 1
            p.weights = np.zeros((len(P), 4), np.int64)
            p.weights[:, 0] = 255
            p.uvs = [m['uv'] * 0.3]
            p.col = np.full((len(P), 4), UF.WHITE)
            p.idx = m['faces'][:, [0, 2, 1]].ravel()
            rgba = U.load_rgba(os.path.join(fx, 'Tex', 'T_ef_Ch101_cement_RGBA.png')).astype(np.float64)
            img = np.zeros(rgba.shape[:2] + (4,), np.float64)
            img[..., :3] = 255.0 * srgb(BALL_COLOUR) * (0.45 + 0.55 * rgba[..., 3:4] / 255.0)
            img[..., 3] = 255
            mt = tmpl['opaque'].copy()
            mt.textures[0]['hash'] = tex.add('ball', np.clip(np.round(img), 0, 255).astype(np.uint8), 256)
            mt.textures[1]['hash'] = tex.add('n', U.load_rgba(os.path.join(fx, 'Tex', 'T_ef_Ch101_concrete_00_N.png')), 256)
            for tt in mt.textures[:2]:
                tt['wrap_s'], tt['wrap_t'] = 1, 1
            p.materials = [mt]
            polys = [p]
            motions = [art_motion(head, names, 0) for _ in range(4)]
        else:
            spec = BLOCKS[art]
            mesh = read_pskx(os.path.join(fx, 'Mesh', spec[0] + '.pskx'))
            ids = cement_textures(tex, fx, crack=CRACK_TEX[art])       # 0 - 2 intact, 3 - 5 cracked
            if art == 'cempillar':
                hspec = (spec[0], 'zc', spec[2], spec[3], spec[4], spec[5], spec[6])
                plan = [(spec, k, None, PILLAR_XY[k]) for k in range(3)] + [(hspec, 0, None, 1.0)] + \
                    [(spec, k, 'x', PILLAR_XY[k]) for k in range(3)] + [(hspec, 0, 'y', 1.0)]
                names = art_bones(16)
                polys = [block_polys(mesh, sp, c * 8 + v, tmpl, ids, tex=t + 3 * c, turn=tn, xs=f, ys=f)
                         for c in (0, 1) for v, (sp, t, tn, f) in enumerate(plan) if t == 0]  # v2.8: L1's only
                motions = [art_motion(head, names, {k, k + 4, k + 8, k + 12}) for k in (0, 1, 2, 3)]
            else:
                names = art_bones(6)
                fx_, fy_ = (SLAB_XY, SLAB_Z) if art == 'cemslab' else ((1.0,) * 3, (1.0,) * 3)
                if art == 'cemwall':
                    fx_ = (WALL_SEG,) * 3                       # v3.3: a section 60 % as wide (the user)
                polys = [block_polys(mesh, spec, c * 3 + k, tmpl, ids, tex=k + 3 * c, xs=fx_[k], ys=fy_[k])
                         for c in (0, 1) for k in range(1)]     # v2.8 (no levels): L1's variant only
                if art == 'cemwall':
                    # v3.1.1 (the user: "beta's wall into the Z axis ... look like they do not connect"): a section
                    # in a run in / out of the screen is turned along it: the L2 slot (variant 1, its cracked copy 4,
                    # motion 1), freed by the level cut, holds L1's section turned a quarter about Y (its 26.9 length
                    # across the stage plane, its 15.1 depth along it). An article can't be turned after it is made
                    # (0x2717 did nothing in game: v2.4), so the turn is in the model
                    polys += [block_polys(mesh, spec, c * 3 + 1, tmpl, ids, tex=3 * c, turn='q', xs=WALL_SEG)
                              for c in (0, 1)]
                motions = [art_motion(head, names, {k, k + 3}) for k in (0, 1, 2, 0)]
                if art == 'cemslab':
                    # v3.1: the up special's stairs on the slab's freed L2 slot (motion 1): STAIRS_N steps of MHUR's
                    # slab mesh, each on its own bone (Step<k>N: joint 0x7D0 + 13 + k), the slab's variants hidden
                    names = names + ['Step%dN' % k for k in range(STAIRS_N)]
                    polys += stairs_polys(mesh, tmpl, ids, len(art_bones(6)))
                    motions = [art_motion(head, names, {k, k + 3}) for k in (0, 1, 2, 0)]
                    motions[1] = art_motion(head, names, {'stairs'})
        meshes = [nud.Mesh('cement', polys, bone=-1, bind=4)]
        for c in range(8):
            out = os.path.join(a.out, 'model', art, 'c%02d' % c)
            os.makedirs(out, exist_ok=True)
            for f in ('model.sb', 'model.nhb', 'model.xmb'):
                shutil.copy(os.path.join(fb_model, f), os.path.join(out, f))
            open(os.path.join(out, 'model.mta'), 'wb').close()
            open(os.path.join(out, 'model.vbn'), 'wb').write(art_vbn(names))
            open(os.path.join(out, 'model.jtb'), 'wb').write(art_jtb(len(names)))
            open(os.path.join(out, 'model.nud'), 'wb').write(nud.write(meshes, top_bone=len(names) - 1))
            open(os.path.join(out, 'model.nut'), 'wb').write(tex.nut())
        md = os.path.join(a.out, 'motion', art)
        os.makedirs(md, exist_ok=True)
        uniq = []
        for i, nm in enumerate(anims[art]):
            if nm + '.omo' not in [u for u, _d in uniq]:
                uniq.append((nm + '.omo', motions[i]))
        omo.pac_write(os.path.join(md, 'main.pac'), uniq)
        print('%s: %d bones, %d polygons, textures %s, motions %s' % (
            art, len(names), len(polys), ', '.join('0x%08X' % i for i, _im in tex.images), [u for u, _d in uniq]))
    article_scripts(a.out)


def var_param(ident, follow=True):
    """a hitbox field read from a variable (exe_v43: the ID's bits in the parameter, |FOLLOW 0x00100000)"""
    return struct.unpack('>f', struct.pack('>I', ident | (0x00100000 if follow else 0)))[0]


ART_HITS = {   # angle, KBG, FKB, BKB, SFX type, reflectable / absorbable
    'cemball': (361, 50, 0, 25, 0x1D, 1),
    'cempillar': (85, 70, 0, 45, 0x1D, 0),
    'cemwall': (50, 80, 0, 50, 0x1D, 0),
    'cemslab': (70, 60, 0, 40, 0x1D, 0),
}


def article_scripts(out):
    """each article's 4 motion slots' game script: from frame 1, one Extra_Special_Hitbox on its root (Damage VAR_0,
    Size VAR_1, both |FOLLOW: its MSC sets them every frame, size 0 = no hit); effect / sound scripts empty"""
    names = ['cemballmain', 'cemballmain2', 'cemballmain3', 'cemballmain4']
    for art, (ang, kbg, fkb, bkb, sfx, refl) in ART_HITS.items():
        d = os.path.join(out, 'script', 'animcmd', 'weapon', art)
        os.makedirs(d, exist_ok=True)
        scr = ['%s%d' % (art, i) for i in range(4)]
        open(os.path.join(d, 'motion.mtable'), 'wb').write(b''.join(struct.pack('>I', acmd.crc(n)) for n in scr))
        hit = C('Extra_Special_Hitbox', **dict(zip(acmd.INFO[acmd.BY_NAME['extra_special_hitbox']]['syntax'], [
            0, 0, 0, var_param(0x0F000300), ang, kbg, fkb, bkb, var_param(0x0F000301), 0.0, 0.0, 0.0, 0, 0.0, 1.0, 1.0,
            1, 1, 0, 1, sfx, 3, 0, 0, 0x3F, 0, 0xF, 0, 1, refl, refl, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0,
            0.0, 0.0, 0, 0.0, 0, 0.0])))
        game = {acmd.crc(n): [frame(1), hit, acmd.Command(acmd.END)] for n in scr}
        acmd.ACMDFile(game).save(os.path.join(d, 'game.bin'))
        for f in ('effect.bin', 'sound.bin', 'expression.bin'):
            acmd.ACMDFile({acmd.crc(n): [acmd.Command(acmd.END)] for n in scr}).save(os.path.join(d, f))


# ---------------------------------------------------------------- v2: the specials' body scripts
# His specials are MSC (cementoss.c "Cementoss v2"): the strips' frames are set from his status, so no ACMD hitbox /
# article / effect runs on them; Mario's scripts on those slots (the fireball, cape, F.L.U.D.D.) emptied, and the slots
# that got his own animations (tools/cementoss_cave.py MOTIONS) named after them (motion.mtable; ModAnimNames.txt)
V2_EMPTIED = ['specialn', 'specialairn', 'specials', 'specialairs', 'speciallwstart', 'speciallwhold', 'speciallwlight',
              'specialairlwstart', 'specialairlwhold', 'specialairlwlight']
V2_SLOTS = {0x212: 'SpecialNShot', 0x216: 'SpecialAirNShot', 0x21A: 'SpecialSHold', 0x21B: 'SpecialSEnd',
            0x21E: 'SpecialAirSDive', 0x21F: 'SpecialAirSLand', 0x220: 'SpecialAirSEnd', 0x22A: 'PassiveAir'}


# v2.3 (the user's bug 19: his own attacks hurt his cement; MHUR's BPB_Cement / BPB_RiseCement DurableBullet:
# _friendryFireDamage / _selfAttackDamageMul true): every hitbox of his body scripts also writes its damage (x the
# cement multiplier) to his VAR_23 while it is out (0 at Remove_All_Hitboxes); his MSC (cem_v2_frame) passes it to his
# cement in VAR_31's low bits, and a block his attack's point reaches takes it once (cementoss_articles_msc.py
# cm_owner_attack). The jabs x2 (the user: "his jab does extra damage to it"; MHUR's BGDamageRate for 地上格闘1-4 is
# 1.0 and its self multiplier's value isn't in the uploads: x2 is the user's). Scripts with blocks (True / Else /
# loops) are left alone: an inserted command would move their offsets.
CEMENT_VAR = 0x0F000317          # VAR_23
CEMENT_MUL = {'attack11': 2.0, 'attack12': 2.0, 'attack13': 2.0}
BLOCK_CMDS = {0xA5BD4F32, 0x870CF021, 0x47810508, 0xC31DF569, 0x895B9275, 0x0EB375E3, 0x38A3EC78}
HIT_CMDS = {'hitbox', 'extended_hitbox', 'special_hitbox', 'extended_special_hitbox', 'special_hitbox2',
            'intensity_special_hitbox', 'intensity_extended_special_hitbox', 'extra_special_hitbox',
            'extra_extended_special_hitbox', 'collateral_hitbox', 'extended_collateral_hitbox'}


def jab_chain(g):
    """v2.5 (bug 36): no combo flags at all (his MSC chains the jabs); v2.4 (the user's bug 32): Mario's combo flag 0x2100000D on at MHUR's
    AN_AttackComboChain (jab 1 frame 28, jab 2 frame 23) and off after its ANS_AttackComboInputSpan (33.4 / 28.0: off
    from 34 / 29); 0x21000013 (Mario's held-button restart of jab 1, which v2.2 set with it) left out (MHUR has no
    held repeat). A press any time before the chain is buffered by his MSC (cementoss.c cem_jab_input). Idempotent"""
    for name, spec in JAB.items():
        if spec['combo'] is None:
            continue
        h = acmd.crc(name)
        sc = [c for c in g.scripts[h] if not (c.name in ('ON_FLAG', 'OFF_FLAG') and
                                               c.params and c.params[-1] in (0x2100000D, 0x21000013))]
        end = sc.pop() if sc and sc[-1].ident == acmd.END else acmd.Command(acmd.END)
        while sc and sc[-1].name == 'FRAME':        # (the flags' old frame)
            sc.pop()
        g.scripts[h] = sc + [end]           # v2.5 (bug 36): no combo flag: his MSC chains (cementoss.c cem_jab_frame)


def cement_marks(g, default=1.0):
    """default: the multiplier of every script not in CEMENT_MUL (v3.3: 2.0, every move x2 on his blocks)"""
    names = {acmd.crc(n): n for n in list(CEMENT_MUL)}
    marked = skipped = 0
    for h, sc in g.scripts.items():
        sc = [c for c in sc if not (c.name == 'SET_FLOAT' and c.params and c.params[-1] == CEMENT_VAR)]
        hits = [c for c in sc if c.name.lower() in HIT_CMDS]
        if not hits:
            continue
        if any(c.ident in BLOCK_CMDS for c in sc):
            skipped += 1
            continue
        mul = CEMENT_MUL.get(names.get(h), default)
        out = []
        for c in sc:
            out.append(c)
            if c.name.lower() in HIT_CMDS:
                dmg = c.params[3] if len(c.params) > 3 else 0.0
                try:
                    dmg = float(dmg)
                except (TypeError, ValueError):
                    dmg = 0.0
                if 0 < dmg < 1000:
                    out.append(C('SET_FLOAT', Value=round(dmg * mul, 2), Variable=CEMENT_VAR))
            elif c.name.lower() == 'remove_all_hitboxes':
                out.append(C('SET_FLOAT', Value=0.0, Variable=CEMENT_VAR))
        g.scripts[h] = out
        marked += 1
    return marked, skipped


def v2scripts(a):
    body = os.path.join(a.out, 'script', 'animcmd', 'body')
    mt = os.path.join(body, 'motion.mtable')
    tab = bytearray(open(mt, 'rb').read())
    for slot, name in V2_SLOTS.items():
        struct.pack_into('>I', tab, 4 * slot, acmd.crc(name))
    open(mt, 'wb').write(bytes(tab))
    for f in ('game', 'effect', 'sound', 'expression'):
        path = os.path.join(body, f + '.bin')
        g = acmd.ACMDFile.load(path)
        for n in V2_EMPTIED + [v.lower() for v in V2_SLOTS.values()]:
            g.scripts[acmd.crc(n)] = [acmd.Command(acmd.END)]
        if f == 'game':
            for name, spec in JAB.items():      # v2.7: the jabs' hitboxes made again (their hitstun: JAB above)
                g.scripts[acmd.crc(name)] = hit_script(spec, sfx_level=1 if name == 'attack13' else 0) + \
                    [acmd.Command(acmd.END)]
            jab_chain(g)
            n_marked, n_skipped = cement_marks(g)
            print('v2.3 cement marks: %d scripts, %d skipped (blocks)' % (n_marked, n_skipped))
        if f == 'sound':
            # v2.2: his taunts (MHUR's emotes, actionable from frame 1: cementoss.c func_690) say their line at once
            # through a voice pick (tools/cementoss_sound.py TAUNT_SEQ: it isn't cut when the taunt is), Mario's
            # taunt sounds out
            for k, nm in enumerate(('appealhi', 'appeals', 'appeallw')):
                for side in ('r', 'l'):
                    g.scripts[acmd.crc(nm + side)] = [C('Low_Voice_Clip', Sequence=0x8000000B + k),
                                                      acmd.Command(acmd.END)]
        g.save(path)
    print('v2 scripts: %d emptied, %d slots named (%s)' % (len(V2_EMPTIED), len(V2_SLOTS), ', '.join(V2_SLOTS.values())))


# v3.1: the up special is the cement stairs (cementoss.c "v3.1": status 0x154 plays motion 0x221 / 0x225, MHUR's
# special action): Mario's Super Jump Punch scripts emptied (its hitboxes, its jump flags, its coin effects / sounds);
# the stairs' own effects come with v3.2
V31_EMPTIED = ['specialhi', 'specialairhi']


def v31scripts(a):
    body = os.path.join(a.out, 'script', 'animcmd', 'body')
    for f in ('game', 'effect', 'sound', 'expression'):
        path = os.path.join(body, f + '.bin')
        g = acmd.ACMDFile.load(path)
        for n in V31_EMPTIED:
            g.scripts[acmd.crc(n)] = [acmd.Command(acmd.END)]
        g.save(path)
    print('v3.1 scripts: %s emptied' % ', '.join(V31_EMPTIED))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('models')
    p.add_argument('src')
    p.add_argument('mario')
    p.add_argument('out')
    p.add_argument('--empty', required=True)
    p = sub.add_parser('motions')
    p.add_argument('src')
    p.add_argument('mario')
    p.add_argument('out')
    p.add_argument('--ch000', help="MHUR's shared character's export (Ch000: Animation/, Model/Default/Mesh/*.psk)")
    p.add_argument('--only', help='these motions only (keys, comma separated), into the existing packs')
    p = sub.add_parser('scripts')
    p.add_argument('mario_scripts')
    p.add_argument('out')
    p = sub.add_parser('vl')
    p.add_argument('vl_in')
    p.add_argument('vl_out')
    p.add_argument('src')
    p.add_argument('mario')
    p.add_argument('out')
    p = sub.add_parser('msc')
    p.add_argument('out')
    p = sub.add_parser('vl_cancel')
    p.add_argument('vl_in')
    p.add_argument('vl_out')
    p.add_argument('out')
    p = sub.add_parser('v2scripts')
    p.add_argument('out')
    p = sub.add_parser('v31scripts')
    p.add_argument('out')
    p = sub.add_parser('articles')
    p.add_argument('src')
    p.add_argument('mario')
    p.add_argument('out')
    a = ap.parse_args()
    {'models': models, 'motions': motions, 'scripts': scripts, 'vl': vl, 'vl_cancel': vl_cancel, 'msc': msc, 'articles': articles,
     'v2scripts': v2scripts, 'v31scripts': v31scripts}[a.cmd](a)


if __name__ == '__main__':
    main()
