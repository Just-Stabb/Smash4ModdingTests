#!/usr/bin/env python3
"""Cementoss v3.0's borrowed normals checked (tools/cementoss_borrow.py): the motions, the scripts, the cancel frames /
landing lags, and each throw's held fighter (ThrowN) frame by frame.

  python3 -I tools/cementoss_borrow_test.py SRC MARIO SOURCES FIGHTER MODEL_DIR VL PARAM GAO_DUMP

FIGHTER  the built fighter/cementoss (motion/body/main.pac, script/animcmd/body/*), MODEL_DIR his model/body/c00,
VL / PARAM the built fighter_param_vl_cementoss.bin / fighter_param.bin, GAO_DUMP the smashline ThrowB.txt.
Exits 1 on a failure.
"""
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import cementoss_borrow as B  # noqa: E402
import omo  # noqa: E402
import ue4_fighter as U  # noqa: E402

fails = []


def check(ok, what):
    print('%s %s' % ('ok  ' if ok else 'FAIL', what))
    if not ok:
        fails.append(what)


def angle(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    c = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


LIMBS = [('LKneeJ', 'LFootJ'), ('RKneeJ', 'RFootJ'), ('LLegJ', 'LKneeJ'), ('LArmJ', 'LHandN'), ('RArmJ', 'RHandN'),
         ('LShoulderJ', 'LArmJ'), ('HipN', 'NeckN')]


def motion_tests(sk, sources, pac):
    built = {n[len(B.PREFIX):-4]: d for n, d in omo.pac_read(pac)}
    for key, spec in B.MOVES.items():
        src = B.source(sources, spec)
        ours = B.our_frames(sk, built[key])
        n_want = src.frames
        if spec.get('squeeze'):
            at, share = spec['squeeze']
            n_want = src.frames - at + int(round(at * share))
        finite = all(np.all(np.isfinite(np.asarray(P))) for _R, P in ours)
        check(len(ours) == n_want and finite, '%s <- %s %s: %d frames (want %d), finite' % (
            key, spec['src'], spec['motion'], len(ours), n_want))
        if spec.get('flip'):
            continue
        # every limb points where the source's does (the retarget), frame by frame
        worst, squashed = 0.0, 0
        for f, (_R, P) in enumerate(ours):
            fs = f
            if spec.get('squeeze'):
                at, share = spec['squeeze']
                na = int(round(at * share))
                if f < na:
                    continue
                fs = f - na + at
            Ws = src.world(fs)
            if max(float(np.max(np.abs(np.linalg.norm(Ws[n][:3, :3], axis=0) - 1.0))) for n in Ws
                   if n in sk.by_name and n in sk.std) > 0.05:
                squashed += 1                   # the source scales its bones: its joints' places aren't a rigid pose
                continue
            for a, b in LIMBS:
                if a == 'HipN' and b == 'NeckN':
                    continue
                d_ours = P[sk.by_name[b]] - P[sk.by_name[a]]
                d_src = Ws[b][:3, 3] - Ws[a][:3, 3]
                worst = max(worst, angle(d_ours, d_src))
        # (Bowser's down throw and Incineroar's back throw move the hand off the forearm's line a little: translation keys
        # on HandN; his forearm keeps its length: up to 4 degrees)
        check(worst < 5.0, '%s: every limb along the source\'s (worst %.2f deg; %d frames the source squashes / '
              'stretches left out: he turns as it does, unscaled)' % (key, worst, squashed))
        if spec.get('squeeze'):
            at, share = spec['squeeze']
            na = int(round(at * share))
            Ws = src.world(at)
            P = ours[na][1]
            w = max(angle(P[sk.by_name[b]] - P[sk.by_name[a]], Ws[b][:3, 3] - Ws[a][:3, 3]) for a, b in LIMBS[:6])
            check(w < 3.0 and na == 7, '%s: its frame %d (the first hit) is the source\'s frame %d (worst %.2f deg)'
                  % (key, na, at, w))
        if spec.get('throwN'):
            held = B.our_frames(sk, built[spec['throwN']])
            ti = sk.by_name['ThrowN']
            d = max(float(np.linalg.norm(ours[f][1][ti] - held[min(f, len(held) - 1)][1][ti])) for f in range(len(ours)))
            check(d < 1e-3, '%s: ThrowN is his %s\'s (the held fighter stays put; max %.4f)' % (key, spec['throwN'], d))
    # the down air: head up, the legs below the hip at the chop, his first / last frames Sonic's own
    ours = B.our_frames(sk, built['C05AttackAirLw'])
    pitch = B.torso_pitch(sk, ours)
    check(max(abs(p) for p in pitch) < 60.0, 'down air: head up every frame (torso pitch %.0f .. %.0f deg)' %
          (min(pitch), max(pitch)))
    hip = sk.by_name['HipN']
    low = min(min(P[hip][1] - P[sk.by_name['LFootJ']][1], P[hip][1] - P[sk.by_name['RFootJ']][1])
              for _R, P in ours[14:16])
    check(low > 5.0, 'down air chop (frames 14-15): both feet at least %.1f below the hip (the legs chop down)' % low)
    src = B.source(sources, B.MOVES['C05AttackAirLw'])
    sp = B.torso_pitch(sk, B.retarget(sk, src, 1.0))
    check(abs(pitch[0] - sp[0]) < 1.0 and abs((pitch[-1] - sp[-1]) % 360.0) < 1.0,
          'down air: frame 0 and the last frame are Sonic\'s own pose (pitch %.0f / %.0f vs %.0f / %.0f)' % (
              pitch[0], pitch[-1], sp[0], sp[-1] % 360.0))


def release_frame(sc):
    f = 0.0
    for c in sc:
        if c.name == 'FRAME':
            f = float(c.params[0])
        elif c.name == 'WAIT':
            f += float(c.params[0])
        elif c.name == 'Throw_Applier':
            return int(f)
    return None


def throw_spec(sc):
    for c in sc:
        if c.name == 'Throw_Specifier' and int(B.get_p(c, 'Kind')) == 0:
            return {k: c.params[c.info['syntax'].index(k)] for k in ('Damage', 'Angle', 'KBG', 'BKB', 'FacingRestriction')}


THROWS = {'throwf': ('E01ThrowF', 'roy'), 'throwb': ('E01ThrowB', 'gaogaen'), 'throwhi': ('E01ThrowHi', 'donkey'),
          'throwlw': ('E01ThrowLw', 'koopa')}
# the source's launch way: 1 forward, -1 backward (facing restriction 4 = back), and where the held fighter is at the
# release (ThrowN: + in front)
WEIGHTS = (70, 100, 130)            # light (e.g. Pikachu 79 ...), middle, heavy (Bowser 130)


def throw_tests(sk, sources, fighter):
    built = {n[len(B.PREFIX):-4]: d for n, d in omo.pac_read(os.path.join(fighter, 'motion', 'body', 'main.pac'))}
    g = acmd.ACMDFile.load(os.path.join(fighter, 'script', 'animcmd', 'body', 'game.bin'))
    ti = sk.by_name['ThrowN']
    for name, (key, srcname) in THROWS.items():
        sc = g.scripts[acmd.crc(name)]
        rel = release_frame(sc)
        sp = throw_spec(sc)
        ours = B.our_frames(sk, built[key])
        tn = [np.asarray(P[ti]) for _R, P in ours]
        steps = [float(np.linalg.norm(tn[f + 1] - tn[f])) for f in range(min(rel, len(tn) - 1))]
        floor = min(t[1] for t in tn[:rel + 1])
        check(rel is not None and rel < len(ours), '%s: released at frame %s of %d' % (name, rel, len(ours)))
        src = B.source(sources, B.MOVES[key])
        k = (sk.P[sk.by_name['HipN']][1] - sk.P[sk.by_name['TransN']][1]) / B.hip_height(src.bind)

        def stn(f):
            W = src.world(min(f, src.frames - 1))
            return W['TransN'][:3, 3] * k + (W['ThrowN'][:3, 3] - W['TransN'][:3, 3]) * k
        dev = max(float(np.linalg.norm(tn[f] - stn(f))) for f in range(rel + 1))
        check(dev < 0.05, '%s: the held fighter (ThrowN) follows the %s\'s path x %.2f to the release, frame by frame '
              '(off by %.3f at most; its fastest frame %.1f units, the source\'s own swing)' % (name, srcname, k, dev,
                                                                                         max(steps)))
        # the source's ThrowN at its release, x the hip ratio: where his is
        Ws = src.world(min(rel, src.frames - 1))
        want = Ws['TransN'][:3, 3] * k + (Ws['ThrowN'][:3, 3] - Ws['TransN'][:3, 3]) * k
        check(float(np.linalg.norm(tn[rel] - want)) < 0.05, '%s: ThrowN at the release (%.1f, %.1f, %.1f) = the %s\'s '
              'x %.2f' % (name, tn[rel][0], tn[rel][1], tn[rel][2], srcname, k))
        for lr in (1.0, -1.0):
            side = tn[rel][2] * lr                  # in front (+) / behind along the screen, his facing lr
            way = (-1.0 if int(sp['FacingRestriction']) == 4 else 1.0) * lr
            launch = ' / '.join('w%d %.0f-%.0f' % (w, B.throw_kb(0 + sp['Damage'], sp['Damage'], w, sp['KBG'], sp['BKB']),
                                                    B.throw_kb(100 + sp['Damage'], sp['Damage'], w, sp['KBG'], sp['BKB']))
                                for w in WEIGHTS)
            print('     %s facing %s: held at screen x %+.1f, launched %s at %d deg, knockback (0 %% - 100 %%) %s' % (
                name, 'right' if lr > 0 else 'left', side, 'right' if way > 0 else 'left', sp['Angle'], launch))
        if name == 'throwb':
            check(tn[rel][2] < 0 and int(sp['FacingRestriction']) == 4,
                  'throwb: held behind him at the release, launched backward (facing restriction 4)')
    # the back throw: Ultimate's launch kept with the 14 % folded in
    sp = throw_spec(g.scripts[acmd.crc('throwb')])
    worst = max(abs(B.throw_kb(p + 14, 14, w, sp['KBG'], sp['BKB']) - B.throw_kb(p + 14, 0, w, 340, 57)) /
                B.throw_kb(p + 14, 0, w, 340, 57) for w in range(60, 141, 5) for p in range(0, 201, 5))
    check(float(sp['Damage']) == 14.0 and worst < 0.005,
          'throwb: 14 %% in the throw, its launch within %.2f %% of Ultimate\'s (0 %%, KBG 340 / BKB 57 after the 14 %%)'
          % (worst * 100))
    check(not any(c.name.lower() in B.HIT_CMDS_L for c in g.scripts[acmd.crc('throwb')]),
          'throwb: no hitbox (Ultimate\'s catch-only hit touches nobody else)')


def script_tests(fighter, model_dir, sources):
    body = os.path.join(fighter, 'script', 'animcmd', 'body')
    f = {k: acmd.ACMDFile.load(os.path.join(body, k + '.bin')) for k in ('game', 'effect', 'sound', 'expression')}
    names, _bind = B.joints(model_dir)
    n1 = max(k for k in names if k < 1000)
    for name in list(B.SCRIPTS) + ['throwb']:
        for kind, af in f.items():
            check(acmd.crc(name) in af.scripts, '%s: a %s script' % (name, kind))
        g = f['game'].scripts[acmd.crc(name)]
        bones = [int(B.get_p(c, 'Bone')) for c in g if c.name.lower() in B.HIT_CMDS_L]
        check(all(0 <= b <= n1 for b in bones), '%s: hitbox joints %s all his (0 - %d)' % (name, bones, n1))
        fx = [c for c in f['effect'].scripts[acmd.crc(name)] if any(a in (c.info.get('syntax') or []) for a in B.EFFECT_ARGS)]
        check(all(B.common_effect(B.get_p(c, a)) for c in fx for a in B.EFFECT_ARGS if a in c.info['syntax']),
              '%s: common effects only (%d)' % (name, len(fx)))
        snd = f['sound'].scripts[acmd.crc(name)]
        sfx = [int(B.get_p(c, 'SFX')) for c in snd if 'SFX' in (c.info.get('syntax') or [])]
        voice = [int(B.get_p(c, 'Sequence')) for c in snd if c.name == 'Low_Voice_Clip']
        check(all(s >> 16 in (0, 2) for s in sfx) and all(v == B.VOICE for v in voice),
              '%s: common sounds / his own (Mario bank 2) only %s, voice his pool %s' % (
                  name, [hex(s) for s in sfx], [hex(v) for v in voice]))
    g = f['game'].scripts
    hb = [c for c in g[acmd.crc('attackairhi')] if c.name.lower() in B.HIT_CMDS_L]
    check(hb and all(int(B.get_p(c, 'Angle')) == 350 and abs(float(B.get_p(c, 'Hitlag')) - 1.5) < 1e-6 for c in hb),
          'up air: every hitbox at 350 degrees, hitlag x1.5 (%d)' % len(hb))
    ts = throw_spec(g[acmd.crc('throwlw')])
    check(int(ts['KBG']) == 100, "down throw: Bowser's KBG 80 x1.25 = %d" % ts['KBG'])
    fr = [float(c.params[0]) for c in g[acmd.crc('attacklw3')] if c.name == 'FRAME']
    check(fr[:2] == [7.0, 10.0], "down tilt: hit at frame 7 (Ganondorf's 10 x 0.7), off at 10 (13 - 3): %s" % fr)
    for name, dmg in (('catchattack', 2.0), ('catchattack2', 3.0)):
        hb = [c for c in g[acmd.crc(name)] if c.name.lower() in B.HIT_CMDS_L]
        check(len(hb) == 1 and float(B.get_p(hb[0], 'Damage')) == dmg and int(B.get_p(hb[0], 'NoGrabRelease')) == 1,
              '%s: one pummel hitbox, Peach\'s %g %%, NoGrabRelease' % (name, dmg))
    mt = open(os.path.join(body, 'motion.mtable'), 'rb').read()
    check(struct.unpack_from('>I', mt, 4 * 0x5B)[0] == acmd.crc(B.SLOT_0x5B),
          'motion.mtable 0x5B: %s (the second pummel)' % B.SLOT_0x5B)
    # the down air's hitbox layout: sweetspot ids before the sourspot (the lower id wins), legs / feet
    chop = []
    after = False
    for c in g[acmd.crc('attackairlw')]:
        if c.name == 'Hit_Reset':
            after = True
        elif after and c.name == 'Special_Hitbox':
            chop.append((int(B.get_p(c, 'ID')), int(B.get_p(c, 'Bone')), int(B.get_p(c, 'Angle'))))
    sweet = [x for x in chop if x[2] < 180]
    sour = [x for x in chop if x[2] >= 180]
    check(sweet and sour and max(i for i, _b, _a in sweet) < min(i for i, _b, _a in sour) and
          {names[b] for _i, b, _a in sweet} <= set(B.LEG[:2] + B.LEG[4:6]) and
          {names[b] for _i, b, _a in sour} <= {'LFootJ', 'RFootJ'} and
          all(260 <= a <= 290 for _i, _b, a in sour) and all(80 <= a <= 90 for _i, _b, a in sweet),
          'down air chop: sweetspot %s on the legs (80-90 deg), sourspot %s on the feet (a spike), sweet ids first' % (
              sweet, sour))


def param_tests(vl, param, fighter):
    import fighter_param_vl as V
    import subprocess
    vf = V.load(vl, 'mario')
    for m, (v, why) in B.CANCEL.items():
        (_p, t), = V.find(vf, 'm0[%d].2' % m, '0', {})
        check(t.value == v, 'cancel frame of 0x%03X: %d (%s)' % (m, t.value, why))
    out = subprocess.run([sys.executable, os.path.join(HERE, 'fighter_param.py'), 'get', param, '0x48'] +
                         list(B.LANDING), capture_output=True, text=True, check=True).stdout.split('\n')
    got = {l.split(' = ')[0]: float(l.split(' = ')[1]) for l in out if ' = ' in l}
    for k, (v, why) in B.LANDING.items():
        check(got.get(k) == v, '%s = %s (%s)' % (k, got.get(k), why))
    # the motion lengths the statuses go by: a throw ends with its motion, the cancel frames inside it
    built = {n[len(B.PREFIX):-4]: omo.Omo(d).frames for n, d in omo.pac_read(os.path.join(fighter, 'motion', 'body',
                                                                                            'main.pac'))}
    for m, key in ((0x78, 'E01ThrowF'), (0x79, 'E01ThrowB'), (0x7A, 'E01ThrowHi'), (0x7B, 'E01ThrowLw'),
                   (0x5D, 'C02AttackLw3'), (0x68, 'C05AttackAirN'), (0x6B, 'C05AttackAirHi'), (0x6C, 'C05AttackAirLw')):
        check(B.CANCEL[m][0] <= built[key], '%s: cancel %d within its %d frames' % (key, B.CANCEL[m][0], built[key]))


def main():
    src, mario, sources, fighter, model_dir, vl, param, dump = sys.argv[1:9]
    sk = B.our_skeleton(src, mario)
    motion_tests(sk, sources, os.path.join(fighter, 'motion', 'body', 'main.pac'))
    throw_tests(sk, sources, fighter)
    script_tests(fighter, model_dir, sources)
    param_tests(vl, param, fighter)
    del dump
    print('%d failures' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
