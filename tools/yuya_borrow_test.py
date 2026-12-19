#!/usr/bin/env python3
"""Checks of tools/yuya_borrow.py's output (fighters/yuya/README.md "Borrowed moves"): the motions, their scripts and
the vl rows. Reads game data: run it with -I.

  python3 -I tools/yuya_borrow_test.py SOURCES MODEL_DIR MOTION_DIR OUT_ANIMCMD [--vl fighter_param_vl_yuya.bin]

MOTION_DIR: `yuya_borrow.py motions`' output (body/main.pac, tico/main.pac, borrow_motions.json); OUT_ANIMCMD:
`yuya_borrow.py scripts`' (body/*.bin + motion.mtable, weapon/tico/*.bin, borrow_scripts.json).

Motions: every borrowed motion in its slot with the built length (and Yuya's StandOn body beside each Highway Star
move); every track finite, unit quaternions; no bone turning in a frame much faster than the source's fastest (TURN_K; a
quaternion's sign flip is no turn: the vanilla motions are full of them, 210 of Yuya's 326 body motions); the grounded moves start and end with a foot on the ground and never put
a bone under it; each hit's frame the source's (Bayonetta's frame durations baked); each bone-anchored hit where the
source has it (its direction from the hips, the turned / flipped moves: behind / above); Yuya's StandOn body hits on
Highway Star's frame.
Scripts: the hits' damage / knockback / angle the source's (the flipped kick's angle mirrored), shield damage >= 0, no
source fighter's own effect (common 0x10xxxxx and Yuya's 0x34Axxxx only), sounds only the common swings and his hold
sound's stop, Highway Star's sound scripts empty, the chain prologue on the tilts / smashes and not on the aerials, the
only flags kept the landing lag and the charge frame, motion.mtable 0x26A entries ending with the three StandOn names.
--vl: group 1's rows (blend, cancel) as yuya_borrow.py vl_rows().
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402
import yuya_borrow as Y  # noqa: E402
import yuya_asbr_sound as ASBR  # noqa: E402
import yuya_asbr_voice as VOICE  # noqa: E402

# a bone's turn in one frame (the angle between the frames' rotations, either quaternion sign: a "flipped" quaternion,
# the same rotation, counts 0) against the source motion's fastest: the sources snap too (Ganondorf's up smash's knee 94
# degrees the frame before the kick; a retargeted bone can carry two of the source's: his foot is its knee and foot)
TURN_K, TURN_ADD = 1.6, 10.0
GROUNDED = ('body_utilt', 'body_ftilt', 'body_usmash', 'body_usmash_hold', 'body_bair_land', 'body_uair_land')
FEET = ('LToeN', 'RToeN', 'LFootJ', 'RFootJ')
FOOT_ON = 2.5            # model units: a foot joint this close to the ground counts as on it
UNDER = -2.0             # no bone below this

fails = 0
count = 0


def check(what, ok, detail=''):
    global fails, count
    count += 1
    print('%s  %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ' (%s)' % detail))
    if not ok:
        fails += 1


def anim_name(spec, which='slot'):
    return (Y.BODY_PREFIX if spec['kind'] == 'body' or which == 'body' else Y.TICO_PREFIX) + spec[which] + '.omo'


def max_turn(o):
    top = 0.0
    for n in o.nodes:
        prev = None
        for fr in range(o.frames):
            q = np.array(o.sample(n[1], fr)[1])
            if prev is not None:
                top = max(top, math.degrees(2 * math.acos(min(1.0, abs(float(np.dot(prev, q)))))))
            prev = q
    return top


def src_turn(a, spec, k2):
    """the source motion's fastest bone turn (a StandOn body: its own StandOn clip's)"""
    if k2 == spec['kind']:
        return max_turn(Y.Source(a.sources, spec['src'], spec['motion']).o)
    return max_turn(omo.Omo(dict(omo.pac_read(os.path.join(a.motion, 'body', 'main.pac')))[
        Y.BODY_PREFIX + spec['body_from'] + '.omo']))


def motions(a, tgts, pacs, built):
    for key, spec in Y.MOVES.items():
        kind = spec['kind']
        names = [(kind, anim_name(spec))]
        if kind == 'tico':
            names.append(('body', anim_name(spec, 'body')))
        for k2, name in names:
            ents = pacs[k2]
            check('%s: %s in %s/main.pac' % (key, name, k2), name in ents)
            if name not in ents:
                continue
            o = omo.Omo(ents[name])
            if k2 == kind:
                check('%s: %d frames (built)' % (key, built[key]['frames']), o.frames == built[key]['frames'],
                      o.frames)
            bad, turn = [], []
            proxy = {b[2] for b in tgts['body'].bones if b[0].startswith('HS_')} if k2 != kind else set()
            for n in o.nodes:
                if n[1] in proxy:       # Yuya's HS_* proxies follow Highway Star's motion (checked as his)
                    continue
                prev = None
                for fr in range(o.frames):
                    p, q, s = o.sample(n[1], fr)
                    vals = list(p) + list(q) + list(s)
                    if not all(math.isfinite(v) for v in vals) or abs(math.sqrt(sum(x * x for x in q)) - 1) > 0.02:
                        bad.append((hex(n[1]), fr))
                        break
                    q = np.array(q if q[3] >= 0 else [-x for x in q])
                    if prev is not None:
                        ang = math.degrees(2 * math.acos(min(1.0, abs(float(np.dot(prev, q))))))
                        turn.append((ang, hex(n[1]), fr))
                    prev = q
            check('%s %s: every track finite, unit quaternions' % (key, k2), not bad, bad[:4])
            top = max(turn)
            lim = TURN_K * src_turn(a, spec, k2) + TURN_ADD
            check('%s %s: no bone turns faster than the source\'s fastest (x %g + %g = %.0f degrees a frame): %.0f '
                  '(%s, frame %d)' % (key, k2, TURN_K, TURN_ADD, lim, top[0], top[1], top[2]), top[0] <= lim)
            if k2 == 'body' and key in GROUNDED:
                sk = tgts['body']
                ys = []
                for fr in range(o.frames):
                    W = sk.world(o, fr)
                    ys.append((min(float(W[sk.by_name[b]][1, 3]) for b in FEET),
                               min(float(W[i][1, 3]) for i, b in enumerate(sk.bones) if not Y.is_helper(b[0]))))
                check('%s: a foot on the ground on the first and last frames (%.2f, %.2f)' % (key, ys[0][0], ys[-1][0]),
                      abs(ys[0][0]) < FOOT_ON and abs(ys[-1][0]) < FOOT_ON)
                low = min(y for _f, y in ys)
                check('%s: no bone under the ground (lowest %.2f)' % (key, low), low > UNDER)


def hit_frames(a, tgts, pacs, report):
    import acmd
    import yuya_fx as FX
    games = {'body': acmd.ACMDFile.load(os.path.join(a.animcmd, 'body', 'game.bin')),
             'tico': acmd.ACMDFile.load(os.path.join(a.animcmd, 'weapon', 'tico', 'game.bin'))}
    for key, spec in Y.MOVES.items():
        if not spec.get('our'):
            continue
        kind = spec['kind']
        hits = report[key]['hits']
        src = [(f, c) for f, c in Y.flat(Y.src_script(a.sources, spec['src'], 'game', spec['script']), strict=False)
               if c.name.lower() in Y.HIT_NAMES]
        want = sorted({int(round(Y.game_frame(spec, f))) + 1 for f, _c in src})
        got = sorted({h['frame'] for h in hits})
        check('%s: hits on the source\'s frames %s' % (key, want), got == want, got)
        win = FX.flat_windows(games[kind].scripts[acmd.crc(spec['our'])]) or []
        starts = sorted({int(w[0]) + 1 for w in win})
        check('%s: the script\'s hit windows start on hit frames, every hit frame in one' % key,
              set(starts) <= set(want) and all(any(w[0] + 1 <= f <= w[1] for w in win) for f in want),
              [w[:2] for w in win])
        # the source's values
        bad = []
        for (f, c), h in zip(src, hits):
            p = Y.retuned(spec, dict(zip(Y.syn(c), c.params)))     # (the source's, with the move's retune)
            ang = int(p['Angle'])
            if spec.get('flip') and ang < 360:
                ang = (360 - ang) % 360
            if (float(p['Damage']), int(p['KBG']), int(p['BKB']), int(p['FKB']), ang) != \
                    (h['dmg'], h['kbg'], h['bkb'], h['fkb'], h['angle']):
                bad.append((h['frame'], h['id']))
        check('%s: damage / knockback / angle the source\'s, with the move\'s retune (%d hits)' % (key, len(hits)),
              not bad and len(src) == len(hits), bad)
        # where: each bone-anchored hit's direction from the hips, the source's and ours
        if kind == 'tico':
            # Yuya's StandOn body: re-timed so his own hit pose lands on Highway Star's first hit
            check('%s: Yuya\'s StandOn body re-timed to Highway Star\'s first hit (%d)' % (key, min(want)),
                  Y.HIT_FRAME[key] + 1 == min(want), Y.HIT_FRAME[key])
        # the joint ids the game reads (a body's id n = jtb entry n - 1; Highway Star's 2000 + entry, the exe's weapon
        # converter 0x030B63A0: 2001 + entry, up to 1219e, put each box on his next bone)
        cmds = [c for c in games[kind].scripts[acmd.crc(spec['our'])] if 'Hitbox' in c.name and 'Bone' in Y.syn(c)]
        wrong = []
        for h in hits:
            want_id = 0 if h['anchor'] == 'bone 0' else (Y.STD_JTB.index(h['joint']) + 1 if kind == 'body' else
                                                         2000 + Y.TICO_JOINTS.index(h['joint']))
            for c in cmds:
                p = dict(zip(Y.syn(c), c.params))
                if int(p['ID']) == h['id'] and np.allclose([float(p['X']), float(p['Y']), float(p['Z'])], h['off'],
                                                           atol=1e-3) and int(p['Bone']) != want_id:
                    wrong.append((h['frame'], h['id'], h['joint'], int(p['Bone']), want_id))
        check('%s: every hit on the joint id the game reads for its bone (%s)' % (
            key, 'jtb entry n - 1' if kind == 'body' else '2000 + jtb entry'), not wrong, wrong)
        tg = tgts[kind]
        o = omo.Omo(pacs[kind][anim_name(spec)])
        so = Y.Source(a.sources, spec['src'], spec['motion'])
        for h in hits:
            if h['src_bone'] == 0 and not (spec.get('flip') or spec.get('turn')):
                continue
            Wt = tg.world(o, h['frame'] - 1)
            J = Wt[tg.by_name[h['joint']]]
            pt = J[:3, 3] + Y.unit(J) @ np.array(h['off'])
            ht = pt - Wt[tg.by_name['HipN']][:3, 3]
            if spec.get('flip'):
                check('%s f%d id %d: the flipped kick\'s hit above his hips (%.1f)' % (key, h['frame'], h['id'],
                                                                                    ht[1]), ht[1] > 0)
                continue
            if spec.get('turn'):
                check('%s f%d id %d: the turned chop\'s hit behind his hips (%.1f)' % (key, h['frame'], h['id'],
                                                                                    ht[2]), ht[2] < 0)
                continue
            fs = int(round(h['src_frame'] - 1))
            Ws = so.world(fs)
            sb = Y.STD_JTB[h['src_bone'] - 1]
            c = next(c for f, c in src if abs(Y.game_frame(spec, f) + 1 - h['frame']) < 0.5 and
                     int(dict(zip(Y.syn(c), c.params))['ID']) == h['id'])
            p = dict(zip(Y.syn(c), c.params))
            Js = Ws[sb]
            ps = Js[:3, 3] + Y.unit(Js) @ np.array([float(p['X']), float(p['Y']), float(p['Z'])])
            hs = ps - Ws['HipN'][:3, 3]
            cos = float(np.dot(hs, ht) / (np.linalg.norm(hs) * np.linalg.norm(ht) + 1e-9))
            check('%s f%d id %d on %s: its direction from the hips the source\'s (cos %.2f)' % (
                key, h['frame'], h['id'], h['joint'], cos), cos > 0.8)


def scripts(a, report):
    import acmd
    import yuya_chain_acmd as CH
    F = {}
    for kind, sub in (('body', 'body'), ('tico', os.path.join('weapon', 'tico'))):
        for fn in ('game', 'effect', 'sound', 'expression'):
            p = os.path.join(a.animcmd, sub, fn + '.bin')
            if os.path.exists(p):
                F[(kind, fn)] = acmd.ACMDFile.load(p)
    for key, spec in Y.MOVES.items():
        if not spec.get('our'):
            continue
        kind = spec['kind']
        h = acmd.crc(spec['our'])
        game = F[(kind, 'game')].scripts[h]
        boxes = [c for c in game if c.name.lower() in Y.HIT_NAMES]
        check('%s: shield damage >= 0 on every hit' % key, all(int(dict(zip(Y.syn(c), c.params))['ShieldDamage']) >= 0
                                                               for c in boxes))
        pro = CH.has(game, CH.BODY_VAR if kind == 'body' else CH.TICO_VAR)
        want = spec['our'] in CH.SCRIPTS and not spec.get('landing')
        check('%s: the chain prologue %s' % (key, 'there' if want else 'not there (an aerial)'), pro == want)
        flag_scripts = [game] if kind == 'body' else [F[('body', 'game')].scripts[acmd.crc(spec['body'][3:].lower())]]
        flags = {int(c.params[0]) for s in flag_scripts for c in s if c.name in ('ON_FLAG', 'OFF_FLAG')}
        allowed = set()
        if spec.get('landing'):
            allowed.add(0x2100000D)
        if 'AttackHi4' in spec['slot']:
            allowed.add(0x2100001B)
        check('%s: flags %s only' % (key, sorted(hex(x) for x in allowed)), flags == allowed,
              sorted(hex(x) for x in flags))
        effs = F[(kind, 'effect')].scripts[h]
        ids = {int(c.params[0]) for c in effs if 'graphic' in c.name.lower() and c.params}
        own = [hex(i) for i in ids if not (0x1000000 <= i < 0x1100000 or 0x34A0000 <= i < 0x34B0000)]
        check('%s: effects common or Yuya\'s only (%d)' % (key, len(ids)), not own, own)
        if kind == 'tico':
            snd = F[('tico', 'sound')].scripts[h]
            check('%s: Highway Star\'s sound script empty' % key, all(c.name == 'Script_End' for c in snd),
                  [c.name for c in snd])
            snd = F[('body', 'sound')].scripts[acmd.crc(spec['body'][3:].lower())]
        else:
            snd = F[('body', 'sound')].scripts[h]
        sids = [(c.name, int(c.params[0])) for c in snd if 'sound' in c.name.lower()]
        # (on the install: tools/yuya_asbr_sound.py, run after, has swapped them for ASBR's swings, and
        # tools/yuya_asbr_voice.py added his voice line with the stops of every voice id before it)
        swings = (Y.SWING_L, Y.SWING_H) + tuple(ASBR.SND.values())
        voices = set(VOICE.LINE.values())
        ok = all((n == 'Sound_Effect' and (i in swings or i in voices)) or
                 (n == 'Stop_Sound_Effect' and (i == Y.SMASH_HOLD_SND or i in VOICE.STOPS)) for n, i in sids)
        said = [i for n, i in sids if n == 'Sound_Effect' and i in voices]
        check('%s: sounds the common swings or ASBR\'s, at most one voice line (and the hold sound\'s / voices\' '
              'stops) only: %s' % (key, [(n, hex(i)) for n, i in sids if i not in VOICE.STOPS or i in said]),
              ok and len(sids) >= 1 and len(said) <= 1)
        if spec['slot'].startswith('C04AttackHi4'):
            check('%s: the hold sound stopped on the release' % key, ('Stop_Sound_Effect', Y.SMASH_HOLD_SND) in sids)
    import struct
    mt = open(os.path.join(a.animcmd, 'body', 'motion.mtable'), 'rb').read()
    ents = struct.unpack('>%dI' % (len(mt) // 4), mt)
    check('body motion.mtable: 0x26A entries ending with %s' % ', '.join(n[3:] for n in Y.NEW_BODY),
          len(ents) == 0x26A and list(ents[0x267:]) == [acmd.crc(n[3:].lower()) for n in Y.NEW_BODY])


def vl(a):
    import fighter_param_vl as V
    vf = V.load(a.vl, 'rosetta')
    check('vl group 1: 0x26A entries', len(vf.members[0].entries) == 0x26A, len(vf.members[0].entries))
    bad = []
    for m, (blend, cancel) in Y.vl_rows().items():
        got = []
        for k in (1, 2):
            (_p, tt), = V.find(vf, 'm0[%d].%d' % (m, k), '0', {})
            got.append(tt.value)
        if got != [blend, cancel]:
            bad.append((hex(m), got, [blend, cancel]))
    check('vl group 1: the borrowed moves\' blend / cancel (%d rows)' % len(Y.vl_rows()), not bad, bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    for x in ('sources', 'model', 'motion', 'animcmd'):
        ap.add_argument(x)
    ap.add_argument('--vl')
    a = ap.parse_args()
    tgts = {'body': Y.Skel(os.path.join(a.model, 'body', 'model.vbn')),
            'tico': Y.Skel(os.path.join(a.model, 'tico', 'model.vbn'))}
    pacs = {k: dict(omo.pac_read(os.path.join(a.motion, k, 'main.pac'))) for k in ('body', 'tico')}
    built = json.load(open(os.path.join(a.motion, 'borrow_motions.json')))
    report = json.load(open(os.path.join(a.animcmd, 'borrow_scripts.json')))
    motions(a, tgts, pacs, built)
    hit_frames(a, tgts, pacs, report)
    scripts(a, report)
    if a.vl:
        vl(a)
    print('\n%d checks, %d failed' % (count, fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
