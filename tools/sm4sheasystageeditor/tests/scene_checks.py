"""(1.3) run_all's J and K: the scene tree (parenting, world places kept, moving with the parent, undo / redo, the
links written in the collision file as the game's own, saved in the project and read back, older projects flat) and
the grid's lines (spacing, majors, axes, coarser when zoomed out, fading, clipped in front of the camera)."""
import copy
import json
import os
import shutil

import numpy as np

from sm4sheasystageeditor import editor as E
from sm4sheasystageeditor import formats as FM
from sm4sheasystageeditor import gl as G
from sm4sheasystageeditor import grid as GR
from sm4sheasystageeditor import project as PJ
from sm4sheasystageeditor import scene as SC
from sm4sheasystageeditor import stage as ST
import lvd as L


def null_log(*_a):
    pass


def world(doc, nid):
    k, v = SC.kind(nid), SC.key(nid)
    if k == 'col':
        return [tuple(round(x, 3) for x in p) for p in SC.col_world(doc.lvd.collisions[SC.col_index(doc, v)])]
    if k == 'part':
        from sm4sheasystageeditor import render as RD
        lo, hi = RD.PartModel(doc.parts[v]).bounds()
        return tuple(round(float(x), 2) for x in np.r_[lo, hi])
    if k in ('spawn', 'respawn'):
        pt = (doc.lvd.spawns if k == 'spawn' else doc.lvd.respawns)[int(v)]
        return round(pt.x, 3), round(pt.y, 3)
    if k == 'item':
        return [tuple(round(x, 3) for x in p) for s in doc.lvd.items[int(v)].sections for p in s.points]
    return None


def scene_checks(check, work, bf, jungle, yoshi, data=None):
    if not jungle:
        check('J the scene tree needs Kongo Jungle 64 (64Jungle) in the stages', False)
        return
    # ---- a stage opens flat, the rigged collisions under their parts
    doc = ST.StageDoc.load(jungle)
    sc = doc.scene
    check('J a stage without a saved tree opens flat: every object at the top level but the moving platforms\' '
          'collisions, under their parts (their rig link)',
          (len(sc.roots(doc)), sc.children(doc, 'part:dyr_MovePlate_01'), sc.children(doc, 'part:dyr_MovePlate_02'),
           sc.status(doc, 'col:COL_00_MovingPlatform01_through')[0]),
          (len(SC.all_ids(doc)) - 2, ['col:COL_00_MovingPlatform01_through'], ['col:COL_00_MovingPlatform02_through'],
           'bound'))
    ed = E.Editor(doc, log=null_log)
    raw0, scene0 = doc.lvd.write(), copy.deepcopy(sc.data)
    mp = 'col:COL_00_MovingPlatform01_through'
    w0 = world(doc, mp)
    # ---- the game's own binding, written back byte for byte
    ed.set_parent([mp], None)
    c = doc.lvd.collisions[SC.col_index(doc, 'COL_00_MovingPlatform01_through')]
    check('J a moving platform\'s collision out of its part: a still collision (rig flag off, no start, its subname '
          'its name), at the same place', (c.flags[L.FLAG_RIG], c.use_start, c.subname, world(doc, mp)),
          (0, 0, '00_MovingPlatform01_through', w0))
    ed.set_parent([mp], 'part:dyr_MovePlate_01')
    check('J put back under its part (dyr_MovePlate_01): bound again the game\'s way, and the collision file is Kongo '
          'Jungle 64\'s own byte for byte (rig flag, link = the folder, start = the bone\'s rest position (-12.2, '
          '46.24), points relative to it)', (doc.lvd.write() == raw0, [round(x, 2) for x in c.start], world(doc, mp)),
          (True, [-12.2, 46.24, 0.0], w0))
    # ---- another collision bound to a part: the binding's fields
    pl = 'col:COL_00_Platform01_through'
    wp = world(doc, pl)
    ed.set_parent([pl], 'part:dyr_MovePlate_02')
    c2 = doc.lvd.collisions[SC.col_index(doc, 'COL_00_Platform01_through')]
    rest = FM.bone_worlds(doc.parts['dyr_MovePlate_02'].bones())[0][:3, 3]
    check('J a platform put under an animated part (dyr_MovePlate_02): written bound (flags [0, 1, 0, 1], subname '
          'dyr_MovePlate_02, use_start 1, start = its bone\'s rest position, bone / joint left empty as the game\'s '
          'stages have them), still where it was; its status "bound"',
          (list(c2.flags), c2.subname, c2.use_start, [round(x, 3) for x in c2.start[:2]], c2.bone, c2.unk3,
           world(doc, pl), sc.status(doc, pl)[0]),
          ([0, 1, 0, 1], 'dyr_MovePlate_02', 1, [round(float(rest[0]), 3), round(float(rest[1]), 3)], '', -1, wp,
           'bound'))
    back = L.LVD()
    back.read(doc.lvd.write())
    b2 = next(x for x in back.collisions if x.name == 'COL_00_Platform01_through')
    check('J the binding reads back from the written collision file', (list(b2.flags), b2.subname, b2.use_start),
          ([0, 1, 0, 1], 'dyr_MovePlate_02', 1))
    # ---- baked links: everything keeps its place, then moves with its parent
    links = [('col:COL_00_Floor01', 'part:stc_Plant_set'), ('spawn:0', 'part:stc_Plant_set'),
             ('respawn:1', 'col:COL_00_Floor01'), ('part:dyr_Bird_L_set', 'col:COL_00_Floor01'),
             ('part:stc_BattleStage_shadow_set', 'part:stc_BattleStage_set')]
    if doc.lvd.items:
        links.append(('item:0', 'part:stc_Plant_set'))
    before = {n: world(doc, n) for n, _p in links}
    for n, p in links:
        ed.set_parent([n], p)
    check('J re-parented (collision -> model, spawn -> model, respawn -> collision, model -> collision, model -> '
          'model, item spawner -> model): each keeps its world place', {n: world(doc, n) for n, _p in links}, before)
    check('J their status: baked (written where they are; the game links none of them)',
          {n: sc.status(doc, n)[0] for n, _p in links}, {n: 'baked' for n, _p in links})
    m = FM.compose((7, -3, 0), (0, 0, 0), 1.0)
    ed.transform_part('stc_Plant_set', m)
    moved_c = world(doc, 'col:COL_00_Floor01')
    want_c = [(round(x + 7, 3), round(y - 3, 3)) for x, y in before['col:COL_00_Floor01']]
    check('J the parent moved (+7, -3): its children moved with it (the collision, the spawn), and so did the '
          'grandchildren (the respawn under that collision, the model under it)',
          (moved_c, world(doc, 'spawn:0'), world(doc, 'respawn:1'),
           np.allclose(world(doc, 'part:dyr_Bird_L_set'), np.array(before['part:dyr_Bird_L_set']) +
                       [7, -3, 0, 7, -3, 0], atol=0.02)),
          (want_c, (round(before['spawn:0'][0] + 7, 3), round(before['spawn:0'][1] - 3, 3)),
           (round(before['respawn:1'][0] + 7, 3), round(before['respawn:1'][1] - 3, 3)), True))
    ci = SC.col_index(doc, 'COL_00_Floor01')
    ed.move_collision(ci, 0, 10)
    check('J a collision moved (0, +10): what is under it moved too (the respawn, the model)',
          (world(doc, 'respawn:1'), np.allclose(world(doc, 'part:dyr_Bird_L_set'),
                                                np.array(before['part:dyr_Bird_L_set']) + [7, 7, 0, 7, 7, 0],
                                                atol=0.02)),
          ((round(before['respawn:1'][0] + 7, 3), round(before['respawn:1'][1] + 7, 3)), True))
    # rotating a part: a bound collision under it keeps its binding, its points turn with the model
    ed.set_parent(['col:COL_00_Platform02_through'], 'part:dyr_MovePlate_02')
    w3 = world(doc, 'col:COL_00_Platform02_through')
    r = FM.compose((0, 0, 0), (0, 0, 90), 1.0)
    ed.transform_part('dyr_MovePlate_02', r)
    c3 = doc.lvd.collisions[SC.col_index(doc, 'COL_00_Platform02_through')]
    check('J a part turned 90 degrees: the collision bound to it turns with it (about the origin, in world space), '
          'still bound to the bone\'s rest position',
          (world(doc, 'col:COL_00_Platform02_through'), c3.subname, [round(x, 3) for x in c3.start[:2]]),
          ([(round(-y, 3), round(x, 3)) for x, y in w3], 'dyr_MovePlate_02',
           [round(float(rest[0]), 3), round(float(rest[1]), 3)]))
    # ---- what can't be done
    errs = []
    for n, p in (('camera:0', 'part:stc_Plant_set'), ('part:stc_Plant_set', 'col:COL_00_Floor01'),
                 ('col:COL_00_Floor01', 'spawn:2'), ('part:stc_Plant_set', 'part:stc_Plant_set')):
        try:
            ed.set_parent([n], p)
            errs.append(None)
        except E.EditError as e:
            errs.append(str(e).split(': ', 1)[1][:30])
    check('J refused, with the reason: the camera box under a model (it belongs to the stage), a model under its own '
          'child, anything under a spawn, a node under itself', [e is not None for e in errs], [True] * 4)
    # ---- groups, names, hidden / locked
    g = ed.add_group('Spawns', nodes=['spawn:1', 'spawn:2'])
    ed.rename_node(g, 'Main spawns')
    ed.rename_node('respawn:0', 'Top respawn')
    ed.set_flag(['part:stc_Background_set'], 'hidden', True)
    ed.set_flag([g], 'locked', True)
    check('J a group with two spawns, named; a respawn named (the editor\'s only); a part hidden; the group locked '
          '(its spawns too); a group\'s status "editor only"',
          (sc.children(doc, g), sc.label(doc, g), sc.label(doc, 'respawn:0'), doc.lvd.respawns[0].name[:8],
           sc.hidden('part:stc_Background_set'), sc.locked('spawn:2'), sc.status(doc, g)[0]),
          (['spawn:1', 'spawn:2'], 'Main spawns', 'Top respawn', 'RESTART_', True, True, 'editor'))
    ed.delete_point('spawn', 0)
    check('J a spawn deleted: the later spawns\' places in the tree move down with them',
          sc.children(doc, g), ['spawn:0', 'spawn:1'])
    # deleting a part: what was under it goes up, a collision bound to it is still again
    ed.delete_part('dyr_MovePlate_02')
    c4 = doc.lvd.collisions[SC.col_index(doc, 'COL_00_Platform01_through')]
    check('J a part deleted: the collision bound to it is a still collision again (rig flag off) at the top level',
          (c4.flags[L.FLAG_RIG], sc.parent('col:COL_00_Platform01_through')), (0, None))
    # ---- undo / redo of all of it
    steps = len(ed.undo_stack)
    after_raw, after_scene = doc.lvd.write(), copy.deepcopy(sc.data)
    while ed.undo():
        pass
    check('J undo of every step (%d): the collision file byte for byte and the tree as they were' % steps,
          (doc.lvd.write() == raw0, sc.data == scene0), (True, True))
    while ed.redo():
        pass
    check('J redo of every step: the same file and tree again', (doc.lvd.write() == after_raw, sc.data == after_scene),
          (True, True))
    # ---- a bone that isn't the first (a part with several bones)
    if yoshi:
        yd = ST.StageDoc.load(yoshi)
        ye = E.Editor(yd, log=null_log)
        n = 'col:' + yd.lvd.collisions[0].name
        wy = world(yd, n)
        bones = yd.parts['dyr_Cloud_set'].bones()
        ye.set_parent([n], 'part:dyr_Cloud_set', bone=bones[2].name)
        cy = yd.lvd.collisions[0]
        check('J bound to the third bone of a part with %d (Yoshi\'s Island\'s clouds): the bone\'s name and joint '
              'index written (not confirmed in game: the game\'s stages leave them empty), still where it was'
              % len(bones), (cy.bone, cy.unk3, world(yd, n), yd.scene.data['bone'].get(n)),
              (bones[2].name, 2, wy, bones[2].name))
    # ---- grid lines
    grid_checks(check)
    # ---- saved in the project, read back; an older project opens flat
    if data:
        project_tree_checks(check, work, data)


def grid_checks(check):
    check('K the grid\'s size: the snapping grid\'s when linked (and snapping is on), else its own',
          (GR.effective_step(2.5, 10, True), GR.effective_step(0, 10, True), GR.effective_step(2.5, 4, False)),
          (2.5, 10.0, 4.0))
    cam = G.Camera()
    cam.side = True
    cam.target = np.array([0.0, 20.0, 0.0])
    cam.half_h = 60.0
    g = GR.lines(cam, 1200, 720, 5.0, 4)
    xs = sorted({round(float(s[0][0]), 6) for s, k in zip(g['segs'], g['kind']) if s[0][0] == s[1][0]})
    ys = sorted({round(float(s[0][1]), 6) for s, k in zip(g['segs'], g['kind']) if s[0][1] == s[1][1]})
    kinds = {round(float(s[0][0]), 3): int(k) for s, k in zip(g['segs'], g['kind']) if s[0][0] == s[1][0]}
    check('K side view, a 5-unit grid (120 units high, 1200 x 720 pixels): lines every 5 units over the whole picture '
          '(x -100 .. 100, y -40 .. 80), on z = 0',
          (xs[0], xs[-1], ys[0], ys[-1], all(abs(b - a - 5) < 1e-6 for a, b in zip(xs, xs[1:])),
           float(np.abs(g['segs'][:, :, 2]).max()), g['level']), (-100.0, 100.0, -40.0, 80.0, True, 0.0, 5.0))
    check('K a major line every 4 cells (x = 20, 40 ...), the axis at x = 0, the others minor; full strength in the '
          'side view', (kinds[0.0], kinds[20.0], kinds[-40.0], kinds[5.0], kinds[15.0], float(g['alpha'].min())),
          (2, 1, 1, 0, 0, 1.0))
    cam.half_h = 6000.0
    g2 = GR.lines(cam, 1200, 720, 5.0, 4)
    check('K zoomed far out: the minor lines left out (a line every %g units drawn, a multiple of the grid\'s major '
          'step), never more than %d a direction' % (g2['level'], GR.MAX_LINES),
          (g2['level'] > 5 and g2['level'] % 20 == 0, len(g2['segs']) <= 2 * GR.MAX_LINES + 2,
           'zoomed out' in GR.describe(g2)), (True, True, True))
    cam3 = G.Camera()
    cam3.target = np.array([0.0, 20.0, 0.0])
    g3 = GR.lines(cam3, 1200, 720, 10.0, 5)
    v = cam3.view()
    pts = g3['segs'].reshape(-1, 3)
    depth = -(np.c_[pts, np.ones(len(pts))] @ v.T)[:, 2]
    d = np.array([np.hypot(*(s.mean(0)[:2] - cam3.target[:2])) for s in g3['segs']])
    near_a = g3['alpha'][d < g3['radius'] * 0.3]
    far_a = g3['alpha'][d > g3['radius'] * 0.95]
    check('K 3D: every segment in front of the camera; the lines near the camera\'s target at full strength, the '
          'far ones faded (weaker than any near one)',
          (bool((depth > 0).all()), float(near_a.min()) if len(near_a) else None,
           bool(len(far_a) == 0 or far_a.max() < near_a.min())), (True, 1.0, True))


def project_tree_checks(check, work, data):
    out = os.path.join(work, 'scene_project')
    if os.path.exists(out):
        shutil.rmtree(out)
    proj = PJ.new_project(out, data)
    logs = []
    proj.log = logs.append
    doc = proj.open_vanilla('BattleField_f')
    ed = E.Editor(doc, log=null_log)
    jungle = ST.StageDoc.load(os.path.join(data, 'stage', 'melee', '64Jungle'))
    ed.copy_parts(jungle, ['dyr_MovePlate_01', 'stc_Plant_set'])
    plat = 'col:COL_00_Platform01_through'
    ed.set_parent([plat], 'part:dyr_MovePlate_01')
    ed.set_parent(['spawn:0'], 'part:stc_Plant_set')
    g = ed.add_group('Far things', nodes=['part:dyr_m_SKY_DOME_set'])
    ed.set_flag(['part:stc_moon__set'], 'hidden', True)
    ed.set_flag(['col:COL_00_Floor01'], 'locked', True)
    want = copy.deepcopy(doc.scene.to_json())
    pc = doc.lvd.collisions[SC.col_index(doc, 'COL_00_Platform01_through')]
    want_bind = (list(pc.flags), pc.subname, pc.use_start, list(pc.start))
    proj.save_as_clone(doc, 'TreeField', 'Tree Field', 2, None, False)
    side = PJ.Project(out).side()['stages']['melee/TreeField']
    check('J saved in the project: the tree in sm4sheasystageeditor.json (parents, the group, hidden, locked)',
          (side.get('tree', {}).get('parent', {}).get(plat), side['tree']['groups'], side['tree']['hidden'],
           side['tree']['locked']), ('part:dyr_MovePlate_01', {SC.key(g): 'Far things'}, ['part:stc_moon__set'],
                                     ['col:COL_00_Floor01']))
    folder = proj.clone_folder('TreeField')
    lvds = [f for f in os.listdir(os.path.join(folder, 'param')) if f.endswith('.lvd')]
    pkg = L.LVD()
    pkg.read(open(os.path.join(folder, 'param', lvds[0]), 'rb').read())
    pb = next(c for c in pkg.collisions if c.name == 'COL_00_Platform01_through')
    check('J the package\'s collision file (the clone\'s %s): the platform bound to dyr_MovePlate_01 as written in '
          'the editor (rig flag, link, start)' % lvds[0], (list(pb.flags), pb.subname, pb.use_start, list(pb.start)),
          want_bind)
    doc2 = PJ.Project(out).open_clone('TreeField')
    check('J the clone reopened: the same tree (parents, groups, names, hidden, locked)',
          doc2.scene.to_json(), want)
    # an older project: its notes have no tree
    s = json.load(open(os.path.join(out, PJ.SIDE)))
    del s['stages']['melee/TreeField']['tree']
    json.dump(s, open(os.path.join(out, PJ.SIDE), 'w'))
    doc3 = PJ.Project(out).open_clone('TreeField')
    check('J a project saved before 1.3 (no tree in its notes) opens flat: no groups, nothing hidden, the bound '
          'collisions under their part (from their rig link: the one bound in the editor and the one copied with '
          'the part), everything else at the top level',
          (doc3.scene.data['groups'], doc3.scene.data['hidden'], doc3.scene.data['parent']),
          ({}, [], {plat: 'part:dyr_MovePlate_01', 'col:COL_00_MovingPlatform01_through': 'part:dyr_MovePlate_01'}))
    shutil.rmtree(out)
