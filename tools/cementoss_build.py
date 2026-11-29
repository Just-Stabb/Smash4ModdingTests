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
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import ue4_fighter as U  # noqa: E402

CDIR = os.path.join(ROOT, 'fighters', 'cementoss')
CONFIG = os.path.join(CDIR, 'ue4_config.json')
TEX_BASE = 0x40C80000

# costume -> his MHUR model (Model/<group>/<name>/Mesh/SK_Ch101_<id>_00.psk). MHUR has six; the last two slots repeat
# the default and the first Original outfit (no recolours: the user's art rule)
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
        U.build_model(psk_of(a.src, m), bdir if os.path.exists(bdir) else base, out, cfg, TEX_BASE + 0x400 * n,
                      log=lambda s: print('  ' + s))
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


def hitbox(i, bone, dmg, angle, kbg, fkb, bkb, size, x, y=0.0, z=0.0, sfx_level=0, sfx_type=1, typ=4):
    vals = [i, 0, bone, float(dmg), angle, kbg, fkb, bkb, float(size), float(x), float(y), float(z), 0, 0, 1.0, 1.0,
            1, 1, 0, sfx_level, sfx_type, 3, 1, typ]
    return C('Hitbox', **dict(zip(HIT_KEYS, vals)))


# joint ids (0 TransN, n = model.jtb table 0 entry n - 1; Mario's table): his hands / forearms
L_ARM, L_HAND, R_ARM, R_HAND = 0x10, 0x11, 0x16, 0x17
ANG = 361          # the Sakurai angle

# his jab (MHUR ground melee 1 - 3: 20 / 30 / 25 -> 2.7 / 4.0 / 3.3 %) and forward air (air melee 1: 60 -> 8 %), the
# frames from his animations (fighters/cementoss/README.md "Normals"): (start, end) windows of a hit, the hand
JAB = {
    'attack11': dict(windows=[(12, 16, 'R')], dmg=2.7, angle=ANG, kbg=100, fkb=15, bkb=0, combo=20, sfx=0x35),
    'attack12': dict(windows=[(17, 21, 'L')], dmg=4.0, angle=ANG, kbg=100, fkb=20, bkb=0, combo=24, sfx=0x36),
    'attack13': dict(windows=[(12, 16, 'L'), (20, 24, 'R'), (30, 34, 'L'), (40, 44, 'R')], dmg=3.3, angle=ANG,
                     kbg=80, fkb=0, bkb=45, combo=None, sfx=0x37),
}
FAIR = dict(windows=[(16, 22, 'R')], dmg=8.0, angle=55, kbg=90, fkb=0, bkb=30, landing=(3, 58), sfx=0x35)
CANCEL = {'attack11': 36, 'attack12': 40, 'attack13': 100, 'attackairf': 58}
HAND = {'L': (L_HAND, L_ARM), 'R': (R_HAND, R_ARM)}


def hit_script(spec, sfx_level=0, sfx_type=1, typ=4):
    out = []
    for s, e, side in spec['windows']:
        hand, arm = HAND[side]
        out += [frame(s),
                hitbox(0, hand, spec['dmg'], spec['angle'], spec['kbg'], spec['fkb'], spec['bkb'], 3.6, 2.0,
                       sfx_level=sfx_level, sfx_type=sfx_type, typ=typ),
                hitbox(1, arm, spec['dmg'], spec['angle'], spec['kbg'], spec['fkb'], spec['bkb'], 2.6, 1.5,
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
        if spec['combo'] is not None:
            s += [frame(spec['combo']), C('ON_FLAG', Variable=0x21000013)]
        g.scripts[acmd.crc(name)] = s + end
    lo, hi = FAIR['landing']
    s = [frame(lo), C('ON_FLAG', Variable=0x2100000D)] + hit_script(FAIR, sfx_level=1) + \
        [frame(hi), C('OFF_FLAG', Variable=0x2100000D)]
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
    a = ap.parse_args()
    {'models': models, 'motions': motions, 'scripts': scripts, 'vl': vl, 'msc': msc}[a.cmd](a)


if __name__ == '__main__':
    main()
