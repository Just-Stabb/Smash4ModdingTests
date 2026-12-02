#!/usr/bin/env python3
"""(1.17) Checks: placing parts with the mouse (placing.py: the recent list, the ghost against the placement), Blank
Stage A (templates.py) and moving models between layers (layerview.py, Editor.move_to_layer), on the user's own files,
python -I.

  python3 v117_checks.py WORK DATA (a game data folder: param/, ui/, stage/melee/ with Miiverse, BattleField_f, Kalos,
                         64Jungle, XDonkey)

RL  the recent list: most recent first, the same entry not twice (it keeps its pin), pinned first and never pushed out,
    at most 24, clear keeps the pinned, kept in the settings file (read back as written; a bad value: the default);
PG  the ghost is where a click puts the parts: for still parts (Battlefield), a rigged animated part (Kalos's Pokemon:
    1.16's move), a moving platform that keeps its place with another part (Kongo Jungle 64), a paired ladder moved to
    its code's place (75m, its gimmick), collisions only; its drawn middle on the spot (snapped), its collision where the
    placed collision is; and the placement gives byte for byte what Editor.copy_parts(at=) gave in 1.16 at that spot;
    one undo step per placement, placed again and again;
IM  an imported model's ghost (its middle on the spot; with its collision made from it: one undo step for both);
LK  a ladder with 75m's look: the ghost's model and rectangle where Editor.add_gimmick_preset puts them;
BA  Blank Stage A on Miiverse: only its ground and platforms, its collision file as Miiverse's (collisions, spawns,
    respawns, item spawner, general points, camera box, blast zone), the neutral light set, no errors; saved as a stage
    clone and read back (only those two model folders in the clone's folder);
LY  layers: their plain names, the filter's choices and its step order (All layers first), a model moved to the far
    background (its model.xmb draw range, the layer's light set and order, drawn on it), the side effects said (a model
    with collision), undo; saved as a stage clone and the built model.xmb read back.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np  # noqa: E402

FAILS = []


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def r2(v):
    return [round(float(x), 2) for x in v]


def stage(data, name):
    from sm4sheasystageeditor import stage as ST
    return ST.StageDoc.load(os.path.join(data, 'stage', 'melee', name))


def editor(doc):
    from sm4sheasystageeditor import editor as E
    return E.Editor(doc, log=lambda *a: None)


# ---------------------------------------------------------------- RL
def rl_checks(work):
    from sm4sheasystageeditor import placing as PL
    from sm4sheasystageeditor import settings as SET

    def e(i, **kw):
        d = {'kind': 'parts', 'stage': ['vanilla', 'S%d' % i], 'names': ['stc_p%d_set' % i]}
        d.update(kw)
        return d
    lst = []
    for i in range(30):
        lst = PL.add(lst, e(i))
    check('RL the list holds at most 24, the most recent first', (len(lst), lst[0]['stage'][1], lst[-1]['stage'][1]),
          (PL.RECENT_MAX, 'S29', 'S6'))
    lst = PL.add(lst, e(10))
    check('RL an entry used again goes first, not twice', (lst[0]['stage'][1], sum(1 for x in lst if
                                                                                x['stage'][1] == 'S10')), ('S10', 1))
    k20 = PL.key(e(20))
    lst = PL.pin(lst, k20, True)
    check('RL a pinned entry goes first of all', (lst[0]['stage'][1], lst[0].get('pinned')), ('S20', True))
    lst = PL.add(lst, e(25))
    check('RL a new entry goes first of the unpinned (after the pinned)', [x['stage'][1] for x in lst[:2]],
          ['S20', 'S25'])
    lst = PL.add(lst, e(20))
    check('RL used again, a pinned entry keeps its pin', (lst[0]['stage'][1], lst[0].get('pinned')), ('S20', True))
    for i in range(100, 130):
        lst = PL.add(lst, e(i))
    check('RL a pinned entry is never pushed out', (any(x['stage'][1] == 'S20' for x in lst), len(lst)),
          (True, PL.RECENT_MAX))
    c = PL.clear(lst)
    check('RL Clear keeps the pinned ones only', [x['stage'][1] for x in c], ['S20'])
    lst = PL.pin(lst, k20, False)
    check('RL unpinned: back with the others', any(x.get('pinned') for x in lst), False)
    other = dict(e(1), thumb='/x.png', pinned=True)
    check('RL the key leaves out the picture and the pin (the same entry)', PL.key(other), PL.key(e(1)))
    check('RL different parts or options are different entries',
          len({PL.key(e(1)), PL.key(e(1, with_cols=False)), PL.key(e(1, gimmicks=['stc_p1_set'])),
               PL.key(e(1, names=['a', 'b']))}), 4)
    p = os.path.join(work, 'rl', 'settings.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s = SET.defaults()
    check('RL the setting recent_parts: empty by default', s['recent_parts'], [])
    s['recent_parts'] = lst
    SET.save(s, p)
    back = SET.load(p)
    check('RL kept in the settings file and read back as written', back['recent_parts'], lst)
    json.dump({'recent_parts': 'nonsense'}, open(p, 'w'))
    check('RL a bad value in the file: the default (empty)', SET.load(p)['recent_parts'], [])
    check('RL the titles are short and plain', [PL.title(x) for x in (
        {'kind': 'parts', 'names': ['stc_HASIGO_03_set', 'dyr_MovePlate_01']},
        {'kind': 'import', 'path': '/a/b/My Tree.fbx'}, {'kind': 'look', 'what': 'ladder', 'look_title': '75m: a ladder'})],
          ['HASIGO 03 +1', 'My Tree', '75m: a ladder'])


# ---------------------------------------------------------------- PG
def _new_cols(doc, before):
    from sm4sheasystageeditor import scene as SC
    return [[r2(p) for p in SC.col_world(c)] for c in doc.lvd.collisions if c.name not in before]


def pg_case(label, data, src_name, names, at, snap=1.0, cols=(), gimmicks=(), with_cols=True, base='BattleField_f'):
    from sm4sheasystageeditor import placing as PL
    from sm4sheasystageeditor import render as RD
    src = stage(data, src_name)
    entry = {'kind': 'parts', 'stage': ['vanilla', src_name], 'names': list(names), 'with_cols': with_cols,
             'cols': list(cols), 'gimmicks': list(gimmicks)}
    g = PL.parts_ghost(entry, src)
    ed = editor(stage(data, base))
    ed.snap = snap
    spot = ed.snapped(*at) if ed.snap else at
    lo, hi = g.bounds_at(spot)
    gcols = [[r2(p) for p in pts] for pts, _d in g.collisions(spot)]
    before_p, before_c = set(ed.doc.parts), {c.name for c in ed.doc.lvd.collisions}
    n_undo = len(ed.undo_stack)
    rep = PL.place(ed, entry, spot, src=src)
    moved = [new for old, new in rep['parts'] if old not in g.kept]
    plo, phi = np.full(3, np.inf), np.full(3, -np.inf)
    for n in moved:
        a, b = RD.PartModel(ed.doc.parts[n]).bounds(0)
        if np.isfinite(a).all():
            plo, phi = np.minimum(plo, a), np.maximum(phi, b)
    pcols = _new_cols(ed.doc, before_c)
    if np.isfinite(lo).all() and np.isfinite(plo).all():
        check('PG %s: the ghost\'s drawn bounds where the placed parts are (%s at the spot %s)' % (
            label, r2((plo + phi) / 2.0)[:2], r2(spot)), (r2(lo), r2(hi)), (r2(plo), r2(phi)))
        check('PG %s: their middle on the spot (snapped)' % label, r2(((plo + phi) / 2.0)[:2]), r2(spot))
    check('PG %s: the ghost\'s collision where the placed collision is (%d)' % (label, len(pcols)),
          sorted(gcols), sorted(pcols))
    # the same as 1.16's click at that spot
    ed2 = editor(stage(data, base))
    ed2.copy_parts(src, list(names), with_cols, list(cols), at=spot, gimmicks=list(gimmicks))
    f1, f2 = ed.doc.to_files(), ed2.doc.to_files()
    check('PG %s: placing gives what 1.16\'s click gave at that spot (every file, byte for byte: %d)' % (label, len(f1)),
          (sorted(f1) == sorted(f2), [k for k in f1 if f1[k] != f2.get(k)]), (True, []))
    check('PG %s: one undo step' % label, len(ed.undo_stack) - n_undo, 1)
    return ed, entry, src, g, before_p


def pg_checks(data):
    from sm4sheasystageeditor import placing as PL
    from sm4sheasystageeditor import render as RD
    have = lambda n: os.path.isdir(os.path.join(data, 'stage', 'melee', n))   # noqa: E731
    bf = stage(data, 'BattleField_f')
    still = next(n for n in bf.parts if n.startswith('stc_') and bf.parts[n].files.get('model.nud') and
                 not bf.parts[n].is_background)
    ed, entry, src, g, before = pg_case('Battlefield\'s %s (still)' % still, data, 'BattleField_f', [still],
                                        (37.3, 22.6), snap=5.0)
    # placed again and again; undo one at a time
    spots = [(-60.0, 40.0), (60.0, 40.0), (0.0, 90.0)]
    for sp in spots:
        PL.place(ed, entry, sp, src=src)
    new = [n for n in ed.doc.parts if n not in before]
    mids = []
    for n in new:
        a, b = RD.PartModel(ed.doc.parts[n]).bounds(0)
        mids.append(r2(((a + b) / 2.0)[:2]))
    check('PG placed again and again (Mario Maker): four copies, each at its spot', sorted(mids),
          sorted([r2(ed.snapped(37.3, 22.6))] + [r2(s) for s in spots]))
    n = len(ed.doc.parts)
    ed.undo()
    check('PG undo takes the last one back only', len(ed.doc.parts), n - 1)
    if have('Kalos'):
        k = stage(data, 'Kalos')
        pok = [x for x in ('dys_pochama_set', 'dys_pokabu_set') if x in k.parts]
        if pok:
            pg_case('Kalos\'s %s (rigged, animated: 1.16\'s move)' % pok[0], data, 'Kalos', pok[:1], (30.0, 20.0))
    if have('64Jungle'):
        pg_case('Kongo Jungle 64\'s moving platform (keeps its place) and a plant', data, '64Jungle',
                ['dyr_MovePlate_01', 'stc_Plant_set'], (-25.0, 35.0))
        j = stage(data, '64Jungle')
        k = next(i for i, c in enumerate(j.lvd.collisions) if 'MovePlate' not in c.name)
        pg_case('Kongo Jungle 64: a collision only', data, '64Jungle', [], (10.0, 10.0), cols=[k])
    if have('XDonkey'):
        ed2, _e, _s, g2, _b = pg_case('75m\'s ladder with its gimmick (moved to its code\'s place)', data, 'XDonkey',
                                      ['stc_HASIGO_03_set'], (40.0, 30.0), gimmicks=['stc_HASIGO_03_set'])
        lad = [s for s in ed2.doc.lvd.shapes if s.subname.startswith('_tag_LDR')]
        check('PG 75m\'s ladder: its ladder gimmick came with it', len(lad), 1)


# ---------------------------------------------------------------- IM / LK
def cube_obj(path, size, origin):
    h = size / 2.0
    ox, oy, oz = origin
    vs = [(ox + x * h, oy + y * h, oz + z * h) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    faces = [(1, 2, 4, 3), (5, 7, 8, 6), (1, 5, 6, 2), (3, 4, 8, 7), (1, 3, 7, 5), (2, 6, 8, 4)]
    with open(path, 'w') as f:
        for v in vs:
            f.write('v %g %g %g\n' % v)
        for a, b, c, d in faces:
            f.write('f %d %d %d\nf %d %d %d\n' % (a, b, c, a, c, d))


def im_checks(data, work):
    from sm4sheasystageeditor import meshio
    from sm4sheasystageeditor import modelbuild as MB
    from sm4sheasystageeditor import placing as PL
    from sm4sheasystageeditor import render as RD
    f = os.path.join(work, 'block.obj')
    cube_obj(f, 30.0, (500.0, -200.0, 0.0))
    sc = meshio.load(f)
    opts = MB.ImportOptions('block', 'auto', 0, 1.0, (0, 0, 0), (0, 0, 0))
    entry = {'kind': 'import', 'path': f, 'options': PL.options_json(opts), 'collision': True}
    ed = editor(stage(data, 'BattleField_f'))
    g = PL.import_ghost(entry, ed.doc, sc, opts)
    spot = (-45.0, 30.0)
    lo, hi = g.bounds_at(spot)
    n_undo = len(ed.undo_stack)
    ncol = len(ed.doc.lvd.collisions)
    name = PL.place(ed, entry, spot, scene=sc, opts=PL.options_of(entry['options']))
    a, b = RD.PartModel(ed.doc.parts[name]).bounds(0)
    check('IM an imported model\'s ghost where the import puts it (an offset origin: its middle on the spot)',
          (r2(lo), r2(hi), r2(((a + b) / 2)[:2])), (r2(a), r2(b), r2(spot)))
    check('IM with its collision made from it: the model and its collision in one undo step',
          (len(ed.undo_stack) - n_undo, len(ed.doc.lvd.collisions) - ncol), (1, 1))
    ed.undo()
    check('IM undo: both gone', (name in ed.doc.parts, len(ed.doc.lvd.collisions)), (False, ncol))
    o2 = PL.options_of(PL.options_json(MB.ImportOptions('x', 'unlit', 2, 2.5, (0, 90, 0), (0, 0, 7), False, True,
                                                        animate=False, clip='c', loop=False)))
    check('IM the import options kept in the list as plain JSON and back',
          (o2.name, o2.preset, o2.layer, o2.scale, tuple(o2.rotate), tuple(o2.translate), o2.flip_v, o2.two_sided,
           o2.animate, o2.clip, o2.loop), ('x', 'unlit', 2, 2.5, (0, 90, 0), (0, 0, 7), False, True, False, 'c', False))


def lk_checks(data):
    from sm4sheasystageeditor import placing as PL
    from sm4sheasystageeditor import presets as PS
    from sm4sheasystageeditor import render as RD
    p = PS.BY_KEY['ladder.75m']
    if not PS.available(data, p):
        check('LK (skipped: no 75m)', True)
        return
    entry = {'kind': 'look', 'what': 'ladder', 'preset': p.key, 'look_title': p.title}
    g = PL.look_ghost(entry, data)
    ed = editor(stage(data, 'BattleField_f'))
    spot = (-30.0, 0.0)
    lo, hi = g.bounds_at(spot)
    new = PL.place(ed, entry, spot, data=data)
    a, b = RD.PartModel(ed.doc.parts[new]).bounds(0)
    rect = tuple(float(v) for v in ed.doc.lvd.shapes[-1].shape.v[:4])
    check('LK a ladder with 75m\'s look: the ghost\'s model and rectangle where they are added',
          (r2(lo), r2(hi), r2(g.rectangles(spot)[0])), (r2(a), r2(b), r2(rect)))
    e2 = {'kind': 'look', 'what': 'spring', 'preset': 'none'}
    g2 = PL.look_ghost(e2, data)
    check('LK no model (the gimmick only): its rectangle alone', (len(g2.parts), len(g2.rects)), (0, 1))


# ---------------------------------------------------------------- BA
def ba_checks(data, work):
    from sm4sheasystageeditor import lighting as LT
    from sm4sheasystageeditor import project as PJ
    from sm4sheasystageeditor import templates as TP
    if not os.path.isdir(os.path.join(data, 'stage', 'melee', 'Miiverse')):
        check('BA (skipped: no Miiverse)', True)
        return
    t = next(x for x in TP.TEMPLATES if x['key'] == 'blank_a')
    check('BA "Blank Stage A" is a template on Miiverse, listed first', (t['title'], t['base'],
                                                                         TP.TEMPLATES[0]['key']),
          ('Blank Stage A', 'Miiverse', 'blank_a'))
    mii = stage(data, 'Miiverse')
    doc = stage(data, 'Miiverse')
    ed = editor(doc)
    out = TP.apply(ed, 'blank_a', None, log=lambda *a: None)
    check('BA only what fighters stand on is kept: its ground and its platforms', sorted(doc.parts),
          sorted(['stc_ring_set', 'stc_platform_set']))
    check('BA left out: the backdrop, the Miiverse marks, the posts and their frames and joints',
          sorted(out['dropped']), sorted(['stc_background_set', 'stc_mark_set', 'stc_frame_set',
                                          'stc_messageboard_set', 'dyr_FighterCallMotion_set', 'dyr_dummyMotion_set',
                                          'dyr_shootDownMotion_set']))
    check('BA no background layer, no decoration model', [n for n, p in doc.parts.items() if p.draw_range != 0], [])
    check('BA the kept models are Miiverse\'s own, unchanged', [doc.parts[n].files == mii.parts[n].files
                                                               for n in sorted(doc.parts)], [True, True])

    def col(c):
        return (c.name, c.subname, [r2(v) for v in c.verts], [r2(n) for n in c.normals], list(c.flags),
                len(c.cliffs))
    lv, mv = doc.lvd, mii.lvd
    check('BA its collisions as Miiverse\'s (the ground and three drop-through platforms: points, normals, flags, '
          'ledges)', [col(c) for c in lv.collisions], [col(c) for c in mv.collisions])
    pts = lambda L: [(round(p.x, 2), round(p.y, 2)) for p in L]   # noqa: E731
    box = lambda L: [r2((b.left, b.right, b.top, b.bottom)) for b in L]   # noqa: E731
    check('BA its spawns, respawns, camera box and blast zone as Miiverse\'s',
          (pts(lv.spawns), pts(lv.respawns), box(lv.camera), box(lv.blast)),
          (pts(mv.spawns), pts(mv.respawns), box(mv.camera), box(mv.blast)))
    check('BA its item spawner and general points (Final Smash points) as Miiverse\'s',
          ([[r2(p) for s in it.sections for p in s.points] for it in lv.items], [p.subname for p in lv.points]),
          ([[r2(p) for s in it.sections for p in s.points] for it in mv.items], [p.subname for p in mv.points]))
    gs = LT.Lights(doc.files).game_set(0)
    check('BA the neutral light set (as the Miiverse template\'s): mid grey ambient, one white light from the front and '
          'above, black fog', (r2(gs['ambient']), len(gs['dirs']), r2(gs['dirs'][0][1]) if gs['dirs'] else None,
                               r2(gs['fog']) if gs.get('fog') is not None else None),
          ([0.5, 0.5, 0.5], 1, [1.0, 1.0, 1.0], [0.0, 0.0, 0.0]))
    check('BA no errors in the checks; no undo history (a new stage)',
          ([i.text for i in ed.checks() if i.severity == 'error'], ed.undo_label()), ([], None))
    # saved as a clone, read back
    pd = os.path.join(work, 'ba_project')
    if os.path.exists(pd):
        shutil.rmtree(pd)
    proj = PJ.new_project(pd, data, None)
    proj.log = lambda *a: None
    d2 = proj.open_vanilla('Miiverse')
    e2 = editor(d2)
    TP.apply(e2, 'blank_a', None, log=lambda *a: None)
    proj.save_as_clone(d2, 'BlankA', 'Blank A', 2, None, False)
    folder = proj.clone_folder('BlankA', 'melee')
    models = sorted(os.listdir(os.path.join(folder, 'model')))
    back = proj.open_clone('BlankA')
    check('BA saved as a stage clone: its folder holds only the two kept model folders, read back with Miiverse\'s '
          'collisions and points, the light file as written',
          (models, sorted(back.parts), [col(c) for c in back.lvd.collisions], pts(back.lvd.spawns),
           back.files['render/light_set_param.bin'] == d2.files['render/light_set_param.bin']),
          (sorted(['stc_platform_set', 'stc_ring_set']), sorted(['stc_platform_set', 'stc_ring_set']),
           [col(c) for c in mv.collisions], pts(mv.spawns), True))
    shutil.rmtree(pd, ignore_errors=True)


# ---------------------------------------------------------------- LY
def ly_checks(data, work):
    import xmb as XMB
    from sm4sheasystageeditor import layerview as LYV
    from sm4sheasystageeditor import project as PJ
    from sm4sheasystageeditor import variants as VR
    bf = stage(data, 'BattleField_f')
    check('LY the layers by plain names, the draw range as the detail', [LYV.title(d) for d in (0, 1, 2)],
          ['Stage (draw range 0)', 'Near background (draw range 1)', 'Far background (draw range 2)'])
    ch = [c for c, _t in LYV.filter_choices(bf)]
    check('LY the toolbar\'s choices: All layers first (the default), then the stage\'s layers (%s)' % ch,
          (ch[0], ch[1:4]), (None, [0, 1, 2]))
    seq = [None]
    for _ in range(len(ch)):
        seq.append(LYV.step(bf, seq[-1], 1))
    check('LY next steps through every layer and back to All layers', (seq[:len(ch)], seq[-1]), (ch, None))
    check('LY previous from All layers: the last layer', LYV.step(bf, None, -1), ch[-1])
    check('LY each layer\'s models: every model on exactly one', sum(len(LYV.on_layer(bf, d)) for d in ch[1:]),
          len(bf.parts))
    ed = editor(stage(data, 'BattleField_f'))
    logs = []
    ed.log = logs.append
    doc = ed.doc
    main = next(n for n, p in doc.parts.items() if p.draw_range == 0 and doc.part_collisions(n)) if any(
        p.draw_range == 0 and doc.part_collisions(n) for n, p in doc.parts.items()) else None
    n = next(n for n, p in doc.parts.items() if p.draw_range == 0 and p.files.get('model.xmb') and n != main)
    far_tp = next((p for p in doc.parts.values() if p.draw_range == 2), None)
    k0 = len(ed.undo_stack)
    notes = ed.move_to_layer([n], 2)
    p = doc.parts[n]
    check('LY %s moved to the far background: its draw range 2, the layer\'s light set and order, drawn on the far layer, '
          'one undo step' % n, (p.draw_range, p.lightset == (far_tp.lightset if far_tp else p.lightset),
                                p.drawing_order == (far_tp.drawing_order if far_tp else p.drawing_order),
                                n in VR.far_parts(doc), len(ed.undo_stack) - k0), (2, True, True, True, 1))
    check('LY what it does in game said: drawn behind everything on the stage', any(
        'behind everything' in t for t in notes[n]), True)
    ed.undo()
    check('LY undo: back on the stage layer', (doc.parts[n].draw_range, n in VR.far_parts(doc)), (0, False))
    ej, main = ed, main
    if main is None and os.path.isdir(os.path.join(data, 'stage', 'melee', '64Jungle')):
        ej, main = editor(stage(data, '64Jungle')), 'dyr_MovePlate_01'      # its collision is rigged to it
    if main is not None:
        notes = ej.move_to_layer([main], 2)
        check('LY a model with collision (%s) moved to the far background: the warning says fighters still stand on '
              'it' % main, any('fighters still stand on it' in t for t in notes[main]), True)
        ej.undo()
    try:
        ed.move_to_layer([n], 6)
        bad = None
    except Exception as e:      # noqa: BLE001
        bad = str(e)
    check('LY render helpers (draw range 6) take no models', bool(bad) and 'can\'t take models' in bad, True)
    # saved as a clone: the built model.xmb read back
    pd = os.path.join(work, 'ly_project')
    if os.path.exists(pd):
        shutil.rmtree(pd)
    proj = PJ.new_project(pd, data, None)
    proj.log = lambda *a: None
    d2 = proj.open_vanilla('BattleField_f')
    e2 = editor(d2)
    e2.move_to_layer([n], 1)
    want = (d2.parts[n].draw_range, d2.parts[n].lightset, d2.parts[n].drawing_order)
    proj.save_as_clone(d2, 'LayeredField', 'Layered Field', 2, None, False)
    x = os.path.join(proj.clone_folder('LayeredField', 'melee'), 'model', n, 'model.xmb')
    back = {k: v for k, v in XMB.parse(open(x, 'rb').read())}
    check('LY saved as a stage clone: the built model.xmb read back has the near background\'s draw range, light set and '
          'order', (int(back['draw_range']['number']), int(back['lightset']['number']),
                    int(back['drawing_order']['number'])), want)
    check('LY ... and its draw range is 1', want[0], 1)
    shutil.rmtree(pd, ignore_errors=True)


def main():
    work, data = sys.argv[1:3]
    os.makedirs(work, exist_ok=True)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = os.path.join(work, 'settings.json')
    rl_checks(work)
    pg_checks(data)
    im_checks(data, work)
    lk_checks(data)
    ba_checks(data, work)
    ly_checks(data, work)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
