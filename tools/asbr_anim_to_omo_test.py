#!/usr/bin/env python3
"""Checks tools/asbr_anim_to_omo.py and tools/yuya_motions.py.

Unit (always; no game data):
  - timeline: rate 1 plays half an anm frame a game frame (10 anm frames -> 19 game frames); the Mapper's worked
    example (rates {0: 2, 3: 1, 5: 1.5}: 14 game frames, anm frames 0, 1, 2, 3, 3.5, 4, ... 9); a loop ends on its
    first pose (2 (n - 1) + 1 frames); a held frame;
  - Target.locals / worlds round trip: random world rotations and positions -> locals -> FK gives them back, with an
    inherited scale; no scale below MIN_SCALE;
  - the OMO writer: every bone keyed, constant tracks constant, the frames' quaternions back from omo.Omo.sample;
    rotation type 10 (smallest three, vanilla's) round trip; a turn near 180 degrees written as type 10;
  - yuya_motions: the Stand-on keys parse as Smash keys; the jobs from made-up suggestions (a Stand-on slot with Stand
    off's clip shares its body motion and takes Highway Star's pairing; one with its own clip gets <group>StandOn<name>;
    Highway Star's clip goes under Luma's name for the slot when Luma has one, else <group>Hs<name>, a Stand-off
    pairing under <group>HsOff<name>; Luma's other names get his nearest clip); base_travel (the base's TransN travel
    resampled to a motion's length).

Real (--real DIR, or $ASBR_XFBIN_DIR: the unpacked ASBR files; --sidecars DIR: xfbin_to_fbx's output, CODE/anims/*.fbx):
known clips (4fgm01_atk_5l, Yuya's 5L, and 4fgm01_bas_nut, his idle; 4hws01_atk_s_5l, Highway Star's Stand 5L)
converted onto the default target and onto --skeleton / --tico-skeleton (phase 2's sidecars, with --vbn / --tico-vbn),
written to an OMO and read back; the
OMO's bones, posed by forward kinematics, at game frames 0, 2k (anm frame k at rate 1) are the decoded sidecar
FBX's (fbx_anim, the converter's own reading of the same anm) world positions x the scale, to 1e-2 units (1 mm; on
the default target ASBR's non-uniform thigh stretch sheared down the leg, as in ASBR, leaves up to 4e-3; on phase 2's
skeletons 1e-3 at most), and their rotations its world rotations through the bone's frame change, to 5e-3 (3e-4 seen;
type 5 rotations with w near 0 left 2e-2 on Highway Star's arm before type 10); the 5L's PRM rates make 15 game
frames whose 6th shows anm frame 4 (its hit). The proxies: Yuya's HS_NeckN / HS_SpineN / HS_TrallN baked from
4hws01_atk_s_5l sit where Highway Star's neck / spine / trall are in his own converted motion (1e-4). The files are
only read (python3 -I).

  python3 -I tools/asbr_anim_to_omo_test.py [--real DIR] [--sidecars DIR] [--skeleton SKEL --vbn VBN]
                                            [--tico-skeleton SKEL --tico-vbn VBN]
"""
import argparse
import os
import struct
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asbr_anim_to_omo as T  # noqa: E402
import omo  # noqa: E402

FAILS = []


def ok(cond, what):
    print(('ok    ' if cond else 'FAIL  ') + what)
    if not cond:
        FAILS.append(what)


def rot(axis, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    m = np.eye(3)
    i, j = [(1, 2), (0, 2), (0, 1)][axis]
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def fk(tgt, lp, lq, ls):
    """world rotations / positions from locals, scale inherited (as the game's matrix palette)"""
    n, B = lp.shape[:2]
    R = np.zeros((n, B, 3, 3))
    P = np.zeros((n, B, 3))
    M = np.zeros((n, B, 4, 4))
    for i, b in enumerate(tgt.bones):
        m = np.zeros((n, 4, 4))
        m[:, :3, :3] = T.qmat(lq[:, i]) * ls[:, i][:, None, :]
        m[:, :3, 3] = lp[:, i]
        m[:, 3, 3] = 1
        p = b['parent']
        M[:, i] = m if p < 0 else np.einsum('nij,njk->nik', M[:, p], m)
        P[:, i] = M[:, i, :3, 3]
        R[:, i] = np.array([T.ortho(x) for x in M[:, i, :3, :3]])
    return R, P


def unit():
    ok(len(T.timeline(10)) == 19, 'timeline: 10 anm frames at rate 1 -> 19 game frames (half a frame each)')
    t = T.timeline(10, [{'from': 0, 'rate': 2.0}, {'from': 3, 'rate': 1.0}, {'from': 5, 'rate': 1.5}])
    want = [0, 1, 2, 3, 3.5, 4, 4.5, 5, 5.75, 6.5, 7.25, 8, 8.75, 9]
    ok(len(t) == 14 and np.allclose(t, want), 'timeline: the Mapper\'s worked example (14 frames: %s)' % t)
    lp = T.timeline(25, loop=True)
    ok(len(lp) == 49 and lp[0] == 0 and lp[-1] == 24, 'timeline: a loop of 25 frames -> 49 game frames, 0 .. 24')
    ok(T.timeline(5, held=2, hold=7) == [2.0] * 7, 'timeline: a held frame')
    # a made-up target: 4 bones in a chain, plus a branch
    bones = [dict(name='TransN', parent=-1, hash=1, source=None, C=np.eye(3), bind=np.eye(4)),
             dict(name='RotN', parent=0, hash=2, source=None, C=np.eye(3), bind=np.eye(4)),
             dict(name='A', parent=1, hash=3, source=None, C=np.eye(3), bind=np.eye(4)),
             dict(name='B', parent=2, hash=4, source=None, C=np.eye(3), bind=np.eye(4)),
             dict(name='C', parent=1, hash=5, source=None, C=np.eye(3), bind=np.eye(4))]
    tgt = T.Target(bones, 0.1)
    rng = np.random.default_rng(3)
    n = 6
    R = np.array([[T.ortho(rng.normal(size=(3, 3))) for _b in bones] for _f in range(n)])
    P = rng.normal(size=(n, 5, 3)) * 5
    S = np.ones((n, 5, 3))
    S[:, 2] = 1.5
    S[:, 4, 1] = 0.0
    S = np.where(np.abs(S) < T.MIN_SCALE, T.MIN_SCALE, S)
    lp, lq, ls = tgt.locals(R, P, S)
    R2, P2 = fk(tgt, lp, lq, ls)
    ok(np.abs(P2 - P).max() < 1e-9 and np.abs(R2 - R).max() < 1e-9,
       'locals -> FK gives the worlds back with a scaled parent (%.1e)' % np.abs(P2 - P).max())
    ok(ls.min() >= T.MIN_SCALE, 'no scale under MIN_SCALE')
    data = T.omo_bytes(tgt, lp, lq, ls)
    o = omo.Omo(data)
    ok(o.frames == n and len(o.nodes) == 5, 'OMO: %d frames, every bone keyed' % o.frames)
    err = 0
    for i, b in enumerate(bones):
        for f in range(n):
            p, q, s = o.sample(b['hash'], f)
            q = np.array(q)
            q0 = lq[f, i] * (1 if lq[f, i, 3] >= 0 else -1)
            err = max(err, np.abs(np.array(p) - lp[f, i]).max() / (np.abs(lp[:, i]).max() + 1e-9),
                      np.abs(q - q0).max())
    ok(err < 1e-3, 'OMO: positions and quaternions read back (%.1e)' % err)
    const = [nd for nd in o.nodes if nd[1] == 1][0]
    ok(len(const[3][0]) < 18, 'OMO: a bone that changes only partly has constant tracks')
    qs = rng.normal(size=(500, 4))
    qs /= np.linalg.norm(qs, axis=1, keepdims=True)
    back = np.array([omo._rot10(omo.rot10_bytes(q)) for q in qs])
    back *= np.sign((back * qs).sum(1))[:, None]
    ok(np.abs(back - qs).max() < 1e-5, 'OMO rotation type 10 (vanilla\'s smallest-three) round trip (%.1e)'
       % np.abs(back - qs).max())
    ang = np.radians(np.r_[np.linspace(90, 179.9, 30), 179.99])  # a turn swinging to near 180 degrees: w near 0
    q180 = np.c_[np.sin(ang / 2), np.zeros(31), np.zeros(31), np.cos(ang / 2)]
    one = T.Target([dict(name='TransN', parent=-1, hash=7, source=None, C=np.eye(3), bind=np.eye(4))], 0.1)
    o = omo.Omo(T.omo_bytes(one, np.zeros((31, 1, 3)), q180[:, None], np.ones((31, 1, 3))))
    got = np.array([o.sample(7, f)[1] for f in range(31)])
    c5, _k = omo.interp_track([tuple(q[:3]) for q in q180])
    e5 = T._rot5_error(q180, c5)
    ok((o.nodes[0][0] >> 12) & 0xF == 10 and np.abs(got - q180).max() < 1e-4 and e5 > T.ROT5_MAX_ERROR,
       'OMO: a rotation near 180 degrees goes as type 10 and reads back (%.1e; type 5 would be %.1e off)'
       % (np.abs(got - q180).max(), e5))
    import yuya_motions as Y
    ok(all(Y.KEY_RX.match(Y.stand_key(k)) for k in ('A00Wait1', 'C00Attack11', 'B02EscapeN')) and
       Y.stand_key('A00Wait1') == 'A00StandOnWait1' and Y.stand_key('D02SpecialHi', 'HsOff') == 'D02HsOffSpecialHi',
       'Stand-on keys are Smash keys (%s)' % Y.stand_key('A00Wait1'))
    tab = Y.hs_table_example()
    ok(all(Y.KEY_RX.match(r['motion'][len(Y.TICO_PREFIX):]) for r in tab), 'HS table example: Smash keys')
    jobs_unit(Y)
    o = omo.Omo(T.omo_bytes(T.Target([dict(name='TransN', parent=-1, hash=Y.TRANSN, source=None, C=np.eye(3),
                                           bind=np.eye(4))], 0.1),
                            np.array([[[0, 0, 2.0 * f]] for f in range(5)]), np.tile([0, 0, 0, 1.0], (5, 1, 1)),
                            np.ones((5, 1, 3))))
    tr = Y.base_travel(o.encode(), 9)
    ok(tr.shape == (9, 3) and abs(tr[-1, 2] - 16.0) < 1e-2 and abs(tr[4, 2] - 8.0) < 1e-2,
       'base_travel: 4 frames of 2 units a frame carried over 9 frames (%.2f at the last)' % tr[-1, 2])


def _sg(clips, entry='', parts=None, use='source', inherit=None, hold=None, level='high'):
    pieces = [{'raw': c, 'frames': 11, 'entries': [entry] if entry else []} for c in clips]
    return {'use': use, 'pieces': pieces if use == 'source' else [], 'entry': entry, 'hold': hold, 'why': 'test',
            'level': level, 'inherit': inherit,
            'parts': [{'id': 'stand', 'rates_from': 'E', 'pieces': [{'source': p, 'first': 0, 'last': 10}]}
                      for p in parts or []]}


def jobs_unit(Y):
    """make_jobs on made-up suggestions"""
    base = {'tico': {'main.pac': [(Y.TICO_PREFIX + k + '.omo', b'') for k in
                                  ('A00Wait1', 'C00Attack11', 'D02SpecialHi', 'A01Walk', 'F00Damage')]}}
    main = {'body/A00Wait1': _sg(['4fgm01_bas_nut']), 'body/C00Attack11': _sg(['4fgm01_atk_5m']),
            'body/A01WalkMiddle': _sg(['4fgm01_bas_walk_front']),
            'body/D02SpecialHi': _sg(['4fgm01_spa_04'], 'PL_ANM_SPA_04', ['4hws01_spa_04']),
            'body/C01AttackS3S': _sg([], use='base', level='keep')}
    on = {'body/A00Wait1': _sg(['4fgm01_bas_nut'], parts=['4hws01_bas_s_nut']),
          'body/C00Attack11': _sg(['4fgm01_atk_s_5l'], 'PL_ANM_ATK_S_5L', ['4hws01_atk_s_5l']),
          'body/A01WalkMiddle': _sg(['4fgm01_bas_walk_front'], parts=['4hws01_bas_s_walk_front']),
          'body/D02SpecialHi': _sg(['4fgm01_spa_06'], 'PL_ANM_SPA_S_11', ['4hws01_spa_06']),
          'body/C01AttackS3S': _sg(['4fgm01_atk_s_5m'], 'PL_ANM_ATK_S_5M', ['4hws01_atk_s_5m'])}
    body, tico, _notes = Y.make_jobs({'main': main, 'stand_on': on}, base)
    b = body['body']
    ok(set(b) == {'A00Wait1', 'C00Attack11', 'C00StandOnAttack11', 'A01WalkMiddle', 'D02SpecialHi',
                  'D02StandOnSpecialHi', 'C01StandOnAttackS3S'},
       'jobs: shared idle / walk, new Stand-on jab, up special, forward tilt (%s)' % sorted(b))
    ok(b['A00Wait1'].hs_key == 'A00Wait1' and b['A00Wait1'].slots == ['Stand off body/A00Wait1', 'Stand on body/A00Wait1'],
       'jobs: the shared idle carries Highway Star\'s Stand-on idle under Luma\'s name')
    ok(b['C00StandOnAttack11'].hs_key == 'C00Attack11' and b['C00Attack11'].hs is None,
       'jobs: the Stand-on jab\'s Highway Star clip under Luma\'s C00Attack11; Stand off\'s jab has none')
    ok(b['A01WalkMiddle'].hs_key == 'A01HsWalkMiddle', 'jobs: no Luma name for the slot -> A01HsWalkMiddle')
    ok(b['D02SpecialHi'].hs_key == 'D02HsOffSpecialHi' and b['D02StandOnSpecialHi'].hs_key == 'D02SpecialHi',
       'jobs: a Stand-off pairing -> D02HsOffSpecialHi, Stand on\'s -> Luma\'s D02SpecialHi')
    ok(b['C01StandOnAttackS3S'].hs_key == 'C01HsAttackS3S', 'jobs: Stand on only, no Luma name -> C01HsAttackS3S')
    ok(tico['A01Walk'].pieces[0][0] == '4hws01_bas_s_walk_front' and tico['F00Damage'].pieces[0][0] == '4hws01_dmg_s_nut'
       and tico['A01Walk'].yuya == [], 'jobs: Luma\'s other names get Highway Star\'s nearest clip')
    ok(tico['C00Attack11'].yuya == [Y.BODY_PREFIX + 'C00StandOnAttack11'] and tico['C00Attack11'].entry == 'E',
       'jobs: Highway Star\'s motion knows its Yuya motion and takes its rates from his own entry')


def fbx_worlds(path, frames):
    """{bone: [(R, P) at each FBX frame (60 fps clock, so anm frame k is 2k)]}"""
    import fbx_anim
    bones, _n = fbx_anim.load(path)
    out = {}
    for f in frames:
        W = {}

        def get(name):
            if name not in W:
                b = bones[name]
                m = fbx_anim._matrix(*b['sample'](f))
                W[name] = m if b['parent'] is None else get(b['parent']) @ m
            return W[name]
        for nm in bones:
            out.setdefault(nm, []).append(get(nm))
    return out


def real(src, sidecars, skel, vbn, tskel, tvbn):
    rig = T.SourceRig(src, '4fgm01')
    hrig = T.SourceRig(src, '4hws01')
    cases = [('default', T.Target.default(rig))]
    if skel:
        cases.append((os.path.basename(skel), T.Target.load(skel, rig, vbn=vbn)))
    hcases = [('default', T.Target.default(hrig, T.STANDARD_TICO))]
    if tskel:
        hcases.append((os.path.basename(tskel), T.Target.load(tskel, hrig, T.STANDARD_TICO, vbn=tvbn)))
    for anm, rg, cs in (('4fgm01_atk_5l', rig, cases), ('4fgm01_bas_nut', rig, cases),
                        ('4hws01_atk_s_5l', hrig, hcases)):
        frames, _loop = rg.length(anm)
        n = int(frames + 1e-6) + 1
        for label, tgt in cs:
            clip = T.convert(rg, tgt, [(anm, 0, n - 1)], [])
            with tempfile.TemporaryDirectory() as td:
                p = os.path.join(td, 'm.omo')
                open(p, 'wb').write(T.omo_bytes(tgt, clip.lp, clip.lq, clip.ls))
                o = omo.Omo(open(p, 'rb').read())
            ok(o.frames == 2 * (n - 1) + 1 and len(o.nodes) == len(tgt.bones),
               '%s on %s: %d game frames, all %d bones keyed' % (anm, label, o.frames, len(tgt.bones)))
            lp = np.zeros((o.frames, len(tgt.bones), 3))
            lq = np.zeros((o.frames, len(tgt.bones), 4))
            ls = np.ones((o.frames, len(tgt.bones), 3))
            for i, b in enumerate(tgt.bones):
                for f in range(o.frames):
                    a, q, s = o.sample(b['hash'], f)
                    lp[f, i], lq[f, i], ls[f, i] = a, q, s
            R, P = fk(tgt, lp, lq, ls)
            fbx = os.path.join(sidecars, rg.code, 'anims', anm + '.fbx') if sidecars else None
            if not fbx or not os.path.exists(fbx):
                print('skip  %s: no sidecar FBX' % anm)
                continue
            ks = [0, 3, 6, n - 1]
            fw = fbx_worlds(fbx, [2 * k for k in ks])
            ep = er = 0.0
            cnt = 0
            for i, b in enumerate(tgt.bones):
                if b['source'] is None:
                    continue
                nm = rg.sk.names[b['source']]
                if nm not in fw:
                    continue
                for j, k in enumerate(ks):
                    m = fw[nm][j]
                    ep = max(ep, np.abs(P[2 * k, i] - tgt.scale * m[:3, 3]).max())
                    rf = T.ortho(m[:3, :3]) @ T.XF.C[:3, :3] @ b['C']        # the FBX's bone axes undone, then C
                    er = max(er, np.abs(R[2 * k, i] - rf).max())
                    cnt += 1
            ok(ep < 1e-2 and er < 5e-3, '%s on %s: %d bone-frames at anm frames %s match the sidecar FBX (position %.1e, '
               'rotation %.1e)' % (anm, label, cnt, ks, ep, er))
    proxies(rig, hrig, cases[-1][1], hcases[-1][1])
    t = T.timeline(11, rig.rates('4fgm01_atk_5l'))
    ok(len(t) == 15 and t[5] == 4.0 and t[4] == 3.5,
       '5L (anm frames 0 - 10) with its PRM rates: %d game frames, game frame 6 (1-based) shows anm frame %g, its hit '
       '(docs/xfbin-conversion.md: 5 frames of startup before it)' % (len(t), t[5]))


def proxies(rig, hrig, tgt, htgt):
    """Yuya's HS_* joints baked from Highway Star's clip sit where his bones are in his own converted motion"""
    import yuya_motions as Y
    anm = '4hws01_atk_s_5l'
    n = int(hrig.length(anm)[0] + 1e-6) + 1
    rates = hrig.rates(anm)
    hc = T.convert(hrig, htgt, [(anm, 0, n - 1)], rates)
    ov = Y.proxy_bake(tgt, hrig, hc)
    yn = int(rig.length('4fgm01_atk_s_5l')[0] + 1e-6) + 1
    m = hc.frames
    yc = T.convert(rig, tgt, [('4fgm01_atk_s_5l', 0, yn - 1)], rig.rates('4fgm01_atk_s_5l'),
                   overrides=lambda t: {i: (r[[min(k, m - 1) for k in range(len(t))]],
                                            p[[min(k, m - 1) for k in range(len(t))]]) for i, (r, p) in ov.items()})
    err = 0.0
    for jn, src in Y.PROXIES.items():
        hi = htgt.index.get({'trall': 'TransN', 'spine': 'WaistN'}.get(src, src))
        if jn not in tgt.index or hi is None:
            continue
        k = min(yc.frames, hc.frames)
        lp, lq, ls = yc.lp, yc.lq, yc.ls
        R, P = fk(tgt, lp, lq, ls)
        err = max(err, np.abs(P[:k, tgt.index[jn]] - hc.P[:k, hi]).max())
    ok(len(ov) == 3 and err < 1e-4, 'proxies: HS_TrallN / HS_NeckN / HS_SpineN in Yuya\'s motion follow Highway Star\'s '
       'trall / neck / spine in his (%.1e)' % err)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--real', default=os.environ.get('ASBR_XFBIN_DIR'))
    ap.add_argument('--sidecars')
    ap.add_argument('--skeleton')
    ap.add_argument('--vbn')
    ap.add_argument('--tico-skeleton')
    ap.add_argument('--tico-vbn')
    a = ap.parse_args()
    unit()
    if a.real:
        real(a.real, a.sidecars, a.skeleton, a.vbn, a.tico_skeleton, a.tico_vbn)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
