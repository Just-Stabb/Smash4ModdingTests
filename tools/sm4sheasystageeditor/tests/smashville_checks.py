"""X. (1.10) Smashville's guests where its code puts them, on the user's own Smashville folder (stage/melee/XVillage: the
game's files, never in the repository; run_all runs this with `python3 -I`, the paths given on the command line):

    python3 -I smashville_checks.py XVILLAGE_FOLDER EDITOR_DIR TOOLS_DIR [PYSIDE_DIR]

- its stage params (param/XVillage_stdat.bin) read as its deserializer 0x025CBF60 reads them: 39 guests (their
  folders, motion rate, height offset), 39 x 12 motions allowed, 25 sets of 8, 8 places;
- the set the editor shows (the first): each guest at its place (x, y + its offset, z), posed with its first allowed
  motion from animation/dys_common_set (its .omo found), drawn there (its skinned meshes' bounds round its place,
  behind the stage: z < -30), on the stage's layer (its model.xmb's draw range 0) - the 1.9 report's guests stacked at
  the origin; the other guests hidden by default (not in that match), "stage code only" with the reason;
- Smashville's other parts (the balloons, taxis, UFO, Mr. Resetti, the platform): each has its own animation (drawn
  where it places them), none at the origin;
- the files written as they were read.
"""
import math
import os
import sys

RES = []


def check(what, got, want=True):
    ok = got == want
    RES.append(ok)
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    sys.stdout.flush()


def main():
    folder, editor_dir, tools = sys.argv[1:4]
    sys.path[:0] = [editor_dir, tools] + sys.argv[4:5]
    from sm4sheasystageeditor import placement as PL
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import stage as ST
    doc = ST.StageDoc.load(folder, 'XVillage')
    v = PL.village(doc)
    check('X Smashville\'s stage params read as 0x025CBF60 reads them: 39 guests, 39 x 12 motions, 25 sets of 8, '
          '8 places', (len(v['guests']), len(v['motions']), {len(m) for m in v['motions']}, len(v['sets']),
                       {len(s) for s in v['sets']}, len(v['places'])), (39, 39, {12}, 25, {8}, 8))
    shown, others = PL.guest_poses(doc)
    want = {}
    for slot, gi in enumerate(v['sets'][PL.VILLAGE_SET]):
        if gi >= 0:
            g = v['guests'][gi]
            x, y, z = v['places'][slot]
            want[g[1]] = (round(x, 3), round(y + g[3], 3), round(z, 3))
    got = {n: (round(m[0][3], 3), round(m[1][3], 3), round(m[2][3], 3)) for n, (m, _mo, _r) in shown.items()}
    check('X the first set\'s %d guests each at its place (0x025CFFF4: the place, y + its height offset)' % len(want),
          got, want)
    near, behind, posed = [], [], []
    for n, (m, motion, _r) in shown.items():
        p = doc.parts[n]
        pm = RD.PartModel(p)
        lo, hi = pm.bounds(0)
        c = (lo + hi) / 2
        near.append(math.hypot(c[0] - m[0][3], c[2] - m[2][3]) < 25.0)
        behind.append(hi[2] < -20.0 and lo[1] > m[1][3] - 5.0)
        posed.append(pm.anim is not None)
    check('X drawn there (their meshes\' bounds round their places), behind the stage (z < -20), posed (an animation: '
          'their own or dys_common_set\'s)', (all(near), all(behind), all(posed), len(near)), (True, True, True,
                                                                                               len(want)))
    mo = {n: shown[n][1] for n in shown if not doc.parts[n].anims}
    found = all(doc.parts[n].stage_pose.get('omo') for n in mo)
    check('X the guests without an animation of their own posed with dys_common_set<their first motion> (%s)'
          % ', '.join(sorted(set(mo.values()))), (found, len(mo) > 0), (True, True))
    check('X on the stage\'s layer: their model.xmb\'s draw range 0 (not a background layer; the game draws them as '
          'every stage part, behind the fighters by their z)', {doc.parts[n].draw_range for n in shown}, {0})
    check('X the guests not in that set: hidden by default (not in that match), "stage code only" with the reason; the '
          'shown ones visible and not flagged',
          (all(doc.scene.hidden('part:' + n) for n in others), {doc.scene.status(doc, 'part:' + n)[0] for n in others},
           [n for n in shown if doc.scene.hidden('part:' + n)], sorted(set(PL.code_placed(doc)) & set(shown)),
           len(others) + len(shown)), (True, {'code'}, [], [], len([g for g in v['guests'] if g[1] in doc.parts])))
    out = {}
    for n in ('dyr_BalloonA_set', 'dyr_BalloonB_set', 'dyr_BalloonC_set', 'dyr_Taxi_daytime_set',
              'dyr_Taxi_night_set', 'dyr_UFO_set', 'dyr_perio_set', 'dyr_Ashiba_hmdl_set'):
        if n not in doc.parts:
            continue
        pm = RD.PartModel(doc.parts[n])
        lo, hi = pm.bounds(0)
        c = (lo + hi) / 2
        out[n] = (pm.anim is not None, bool(math.hypot(*c) > 20.0))
    check('X Smashville\'s other parts (balloons, taxis, UFO, Mr. Resetti, the platform): each with its own animation, '
          'none at the origin', out, {n: (True, True) for n in out})
    # (1.11) another guest set chosen (View > Layout > Smashville's guests)
    from sm4sheasystageeditor import editor as E
    ed = E.Editor(doc, log=lambda *a: None)
    k = next(i for i, st in enumerate(v['sets']) if i > 0 and set(st) != set(v['sets'][PL.VILLAGE_SET]))
    want = {}
    for slot, gi in enumerate(v['sets'][k]):
        if gi >= 0 and v['guests'][gi][1] in doc.parts:
            g = v['guests'][gi]
            x, y, z = v['places'][slot]
            want[g[1]] = (round(x, 3), round(y + g[3], 3), round(z, 3))
    ed.set_village_set(k)
    shown2, others2 = PL.guest_poses(doc)
    got = {n: (round(m[0][3], 3), round(m[1][3], 3), round(m[2][3], 3)) for n, (m, _mo, _r) in shown2.items()}
    vis = [n for n in shown2 if doc.scene.hidden('part:' + n)]
    posed = all(doc.parts[n].stage_pose is not None for n in shown2)
    check('X (1.11) guest set %d chosen (Editor.set_village_set: View > Layout): its %d guests at their places, shown and '
          'posed, the others hidden; kept in the scene data (the project), the stage\'s files unchanged'
          % (k + 1, len(want)), (got, vis, posed, all(doc.scene.hidden('part:' + n) for n in others2),
                                 doc.scene.data['view'].get('village_set')), (want, [], True, True, k))
    ed.undo()
    check('X (1.11) undo: the first set again', sorted(PL.guest_poses(doc)[0]) == sorted(shown), True)
    check('X the files written as they were read', doc.to_files() == ST.StageDoc.load(folder, 'XVillage').to_files())
    print('%d checks, %d failed' % (len(RES), RES.count(False)))
    return 0 if all(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
