#!/usr/bin/env python3
"""(1.15) Checks: the Stage Builder's parts (builder.py, buildmake.py) against the game's own builder code (StageEdit run
in the emulator: stagesim.builder_run), on the user's executable and stage folders, python -I.

  python3 v115_checks.py WORK DATA CROSS_F.rpx
  DATA: a game data folder with param/, ui/, stage/melee/BattleField_f, stage/melee/64Jungle, stage/other/StageEdit

GR  the grounds' collision: game_outline against the game's code (0x02619C48) on boxes, a triangle, an L, slopes either
    side of the floor angle, chamfers either side of the short-line rule, joined / erased strokes;
BL  a block the editor writes read by the game's reader (0x026386E8: every object loaded), its moving floors (their
    floor lines 30 / 100 wide, attribute 0x2000, moved back and forth as floor_at says, frame by frame), springs and
    cannons (their models where the game puts them, a cannon turned by its angle), the ledge places (0x02637CAC's list);
    a block read back (from_block) and written again the same;
SE  StageEdit's own code run for its preview (1.14's "not yet": its lvd under common/param, its module's tables);
ED  the editor's builder edits: a stroke joins the ground it touches, another look makes a new ground, the eraser cuts,
    one undo step each, redo; the items in the scene's data (saved with the project);
MK  what they make: closed collisions with ledges, lava lines (kind 0x13) and the lava attack, a model per look with the
    StageEdit textures, a moving floor keyed back and forth at its speed with its floor line bound to it, a spring of
    12 x 12 with its power on its model, a cannon as Kongo Jungle 64's barrel with the builder cannon's model, made again
    on every edit (nothing left behind), the checks (the game's limits, a missing data folder);
SV  saved as a stage clone (Sm4shCloneTool's build): the collision file, the parts, the project's items, reopened.
"""
import json
import math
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


SHAPES = {'a box': [(-50, 0), (50, 0), (50, -20), (-50, -20)],
          'a triangle': [(-60, -10), (0, 40), (60, -10)],
          'an L': [(-60, 0), (0, 0), (0, 20), (40, 20), (40, -20), (-60, -20)],
          'a slope': [(-60, 0), (60, 30), (60, -20), (-60, -20)],
          'a T': [(-40, 0), (40, 0), (40, -10), (20, -10), (20, -30), (-20, -30), (-20, -10), (-40, -10)]}
for _c in (0.5, 1.0, 3.0, 8.0):
    SHAPES['a box chamfered %g' % _c] = [(-50, 0), (50 - _c, 0), (50, -_c), (50, -20), (-50, -20)]
for _a in (40, 46, 50, 60):
    SHAPES['a %d-degree slope' % _a] = [(-50, 0), (50, 0), (50 + 30 / math.tan(math.radians(_a)), -30), (-50, -30)]
STROKES = {'an arc of strokes': [{'r': 6, 'pts': [[x, (x * x) / 300.0] for x in range(-100, 101, 10)]}],
           'two joined strokes': [{'r': 8, 'pts': [[-80, 0], [80, 0]]}, {'r': 5, 'pts': [[0, 0], [0, 40], [30, 60]]}],
           'a square pen\'s stroke': [{'r': 10, 'pts': [[-80, 0], [0, 10], [80, 0]], 'cap': 'square'}],
           'a stroke cut by the eraser': [{'r': 10, 'pts': [[-80, 0], [80, 0]]},
                                          {'r': 4, 'pts': [[-20, 15], [-20, -15]], 'erase': True}]}


def gr_checks(se_doc, exe):
    from sm4sheasystageeditor import builder as B
    from sm4sheasystageeditor import stagesim as SS
    ok, bad, n = 0, [], 0
    for name, v in list(SHAPES.items()) + list(STROKES.items()):
        d = B.empty()
        if name in SHAPES:
            B.new_item(d, 'ground', poly=[v])
        else:
            B.new_item(d, 'ground', strokes=v)
        sim = SS.builder_run(se_doc, exe, B.to_block(d), frames=1)
        gs = sim.builder_grounds()
        for poly in B.outlines(d['items'][0]):
            n += 1
            mine, attrs, _le = B.game_outline(poly)
            hit = [g for g in gs if B.same_outline(mine, list(g[0]), 0.02)]
            if hit:
                ok += 1
                # the line kinds (floor / ceiling / walls) as the game's attributes say
                g = hit[0]
                kinds = sorted(a & 0xF00 for a in attrs)
                if kinds != sorted(a & 0xF00 for a in g[1]):
                    bad.append(name + ' (line kinds)')
            else:
                bad.append(name)
    check('GR every outline\'s collision as the game\'s code makes it (%d outlines of %d shapes: boxes, a triangle, an '
          'L, a T, slopes of 40 - 60 degrees, chamfers of 0.5 - 8, joined, square-ended and erased strokes), its points and its line '
          'kinds' % (n, len(SHAPES) + len(STROKES)), (ok, bad), (n, []))


def bl_checks(se_doc, exe):
    from sm4sheasystageeditor import builder as B
    from sm4sheasystageeditor import stagesim as SS
    d = B.empty()                        # (apart: the game's reader refuses objects that overlap)
    B.new_item(d, 'ground', look=2, poly=[SHAPES['a box']])
    B.new_item(d, 'ground', look=4, strokes=[{'r': 6, 'pts': [[-200, -60], [-120, -60]]}])
    B.new_item(d, 'lava', strokes=[{'r': 3, 'pts': [[-20, 120], [20, 120]]}])
    fs = B.new_item(d, 'floor', size=0, x=-40.0, y=40.0, x2=40.0, y2=60.0)
    fb = B.new_item(d, 'floor', size=1, x=-150.0, y=80.0, x2=-150.0, y2=20.0)
    B.new_item(d, 'spring', size=0, x=30.0, y=0.0)
    B.new_item(d, 'spring', size=1, x=-30.0, y=0.0)
    B.new_item(d, 'cannon', size=0, x=-60.0, y=100.0, angle=45.0)
    B.new_item(d, 'cannon', size=1, x=100.0, y=30.0, angle=-30.0)
    blk = B.to_block(d)
    sim = SS.builder_run(se_doc, exe, blk, frames=1)
    m = sim.m
    doc = m.w(sim.builder + 0x63C)
    objs = [(m.w(o + 0x90), m.w(o + 0x98)) for o in (m.w(doc + 4 + 4 * i) for i in range(300)) if o]
    check('BL the editor\'s block read by the game\'s reader (0x026386E8: loaded) and built: every object made, of its '
          'type (grounds 2 and 4, lava 7, moving floors 5 / 6, springs 11 / 12, cannons 9 / 10)',
          (sim.block_loaded, sim.built, sorted(t for _c, t in objs)), (1, 1, [2, 4, 5, 6, 7, 9, 10, 11, 12]))
    floors = {}
    worst = 0.0
    for f in range(0, 600):
        if f:
            sim.frame()
        for pts, attrs in sim.builder_grounds():
            if attrs == [B.A_PLATFORM | 0x800] or attrs == [0x2800]:
                w = round(abs(pts[1][0] - pts[0][0]), 3)
                floors.setdefault(w, []).append(((pts[0][0] + pts[1][0]) / 2.0, pts[0][1]))
    for it, w in ((fs, 30.0), (fb, 100.0)):
        track = floors.get(w, [])
        want = [B.floor_at(it, k) for k in range(len(track))]
        if track:
            worst = max(worst, max(math.dist(a, b) for a, b in zip(track, want)))
    check('BL the moving floors\' lines 30 and 100 wide (attribute 0x2800: 0x2000 and a floor), moving back and forth '
          'from start to end at 0.2 / 0.15 a frame as floor_at says, 600 frames (worst %.4f)' % worst,
          (sorted(floors), len(floors.get(30.0, [])), len(floors.get(100.0, [])), worst < 0.01),
          ([30.0, 100.0], 600, 600, True))
    places = {}
    for folder, mat, vis in sim.snapshot():          # (the folders' own models stay at the origin: copies placed)
        if folder in B.SPRING_MODELS + B.CANNON_MODELS and (abs(mat[3]) + abs(mat[7])) > 1e-3:
            places.setdefault(folder, []).append((round(mat[3], 2), round(mat[7], 2),
                                                 round(math.degrees(math.atan2(mat[4], mat[0])), 1)))
    check('BL the springs\' and cannons\' models where the game puts them, a cannon turned by its angle (45, -30)',
          {k: sorted(v) for k, v in places.items()},
          {'dys_SpringSmall_set': [(30.0, 0.0, 0.0)], 'dys_SpringBig_set': [(-30.0, 0.0, 0.0)],
           'dyr_Cannon_s_set': [(-60.0, 100.0, 45.0)], 'dyr_Cannon_set': [(100.0, 30.0, -30.0)]})
    sim2 = SS.builder_run(se_doc, exe, B.to_block({'items': [d['items'][0]]}), frames=1)
    gl = sorted((round(x, 1), round(y, 1), int(s)) for _g, x, y, s, _li, _on in sim2.builder_ledges())
    mine = sorted((round(x, 1), round(y, 1), s) for x, y, s, _li in B.game_outline(SHAPES['a box'])[2])
    check('BL the ledge places as the game lists them (its document +0x510: a floor end over a wall going down)', mine, gl)
    back = B.from_block(blk)
    blk2 = B.to_block(back)
    check('BL a block read back (from_block: the grounds and lava as outlines, the parts as items) and written again: '
          'the same objects', (len(back['items']), sorted(it['kind'] for it in back['items']), len(blk2) > 0,
                               B.from_block(blk2)['items'] == back['items']),
          (9, ['cannon', 'cannon', 'floor', 'floor', 'ground', 'ground', 'lava', 'spring', 'spring'], True, True))
    hold = bytearray(0x2C80)
    hold[0x40:0x44] = b'SEDB'
    hold[0x26A], hold[0x26B] = 2, 3
    hold[0x80 + 0x1F0:0x80 + 0x1F4] = len(blk).to_bytes(4, 'big')
    hold[0x440:0x440 + len(blk)] = blk
    s_, z_, _mu, b_ = B.read_holder(bytes(hold))
    check('BL the builder\'s holder as the game keeps it (\'SEDB\', size +0x26A, set +0x26B, the block at +0x440) read',
          (s_, z_, b_ == blk), (3, 2, True))


def se_checks(se_doc, exe, out):
    from sm4sheasystageeditor import stagesim as SS
    tr = SS.record(se_doc, exe, frames=120)
    check('SE StageEdit\'s own code runs for its preview (1.14: "not yet"): its set-up with common/param/StageEdit0N.lvd '
          'and its module\'s tables (%s, %d frames)' % (tr.status, tr.frames), (tr.status, tr.frames), ('ok', 120))


def _editor(bf, data):
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import stage as ST
    doc = ST.StageDoc.load(bf)
    ed = E.Editor(doc, log=lambda *a: None)
    ed.builder_data = data
    return ed


def ed_mk_checks(bf, data, have_kj):
    from sm4sheasystageeditor import builder as B
    from sm4sheasystageeditor import collision as C
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import keyframes as KF
    ed = _editor(bf, data)
    doc = ed.doc
    n0 = len(ed.undo_stack)
    g1 = ed.builder_stroke('ground', [(-60, 30), (0, 35)], radius=5, look=1)
    g2 = ed.builder_stroke('ground', [(0, 35), (60, 30)], radius=5, look=1)
    g3 = ed.builder_stroke('ground', [(-60, 80), (-20, 80)], radius=5, look=3)
    check('ED a stroke joins the ground of its look it touches, another look makes a new ground, one undo step each',
          (g1, g2, g3 != g1, len(B.items(doc, 'ground')), len(ed.undo_stack) - n0), (g1, g1, True, 2, 3))
    cut = ed.builder_stroke(None, [(0, 20), (0, 50)], radius=3, erase=True)
    it = B.item(doc, g1)
    check('ED the eraser cuts the ground it touches in two (two outlines, two collisions)',
          (cut, len(B.outlines(it)), len([c for c in doc.lvd.collisions if c.name.startswith('COL_SB_G%03d' % g1)])),
          ([g1], 2, 2))
    ed.undo()
    check('ED undo: the cut gone (one outline, one collision)',
          (len(B.outlines(B.item(doc, g1))), len([c for c in doc.lvd.collisions if
                                                  c.name.startswith('COL_SB_G%03d' % g1)])), (1, 1))
    ed.redo()
    ed.undo()
    ed.builder_stroke('lava', [(-15, 38), (15, 38)], radius=4)
    cols = [c for c in doc.lvd.collisions if C.is_closed(c) and c.name.startswith('COL_SB_G')]
    lava_lines = sum(1 for c in cols for i in range(C.line_count(c)) if c.mats[i][3] == B.LAVA_KIND)
    ledges = sum(len(c.cliffs) for c in cols)
    check('MK the grounds made closed collisions as the game\'s outline code does, the lava\'s lines lava floors (kind '
          '0x13), the lava attack set (damage 10, angle 361, growth 70, base 70)',
          (len(cols), lava_lines > 0, {k: GM.floor_settings(doc.lvd, 2)[k] for k in ('damage', 'angle', 'growth', 'base')}),
          (2, True, {'damage': 10.0, 'angle': 361, 'growth': 70, 'base': 70}))
    looks = sorted(n for n in doc.parts if n.startswith('stc_sb_look'))
    tex = {n: len(doc.parts[n].texture_ids()) for n in looks}
    check('MK a model per look (looks 2 and 4) with its textures from stage/other/StageEdit (top, front, rim strip), '
          'and the lava\'s', (looks, all(v >= 2 for v in tex.values()), 'stc_sb_lava_set' in doc.parts),
          (['stc_sb_look2_set', 'stc_sb_look4_set'], True, True))
    box = ed.builder_stroke('ground', [(-150, -40), (-100, -40)], radius=10, look=0, cap='square')
    bc = [c for c in doc.lvd.collisions if c.name.startswith('COL_SB_G%03d' % box)]
    check('MK a thick flat ground with the square pen gets its ledges where the game lists them (its floor\'s ends over '
          'walls going down; a round pen\'s ends have none, as in the game)',
          (len(bc), sum(len(c.cliffs) for c in bc)), (1, 2))
    ed.builder_set(box, ledges=False)
    check('MK Properties: Ledges off: none written',
          sum(len(c.cliffs) for c in doc.lvd.collisions if c.name.startswith('COL_SB_G%03d' % box)), 0)
    f = ed.builder_add('floor', -80, 120, size=0, x2=-20, y2=140)
    fp = [n for n in doc.parts if n.startswith('dyr_sb_floor%03d' % f)]
    p = doc.parts[fp[0]] if fp else None
    want_len = int(math.ceil(math.dist((-80, 120), (-20, 140)) / 0.2 - 1e-6))
    fc = next((c for c in doc.lvd.collisions if c.name == B.floor_col_name(f)), None)
    check('MK a moving floor: StageEdit\'s small floor model, keyed back and forth (ping-pong, %d frames there at 0.2 a '
          'frame), its 30-wide drop-through floor line bound to it (moves in game)' % want_len,
          (bool(fp), p is not None and p.keyed and p.keys['mode'], p is not None and p.keys['length'],
           fc is not None and C.drop_through(fc), fc is not None and round(fc.verts[1][0] - fc.verts[0][0], 3),
           fc is not None and C.rigged(fc)),
          (True, 'pingpong', want_len, True, 30.0, True))
    if p is not None:
        tx, ty = B.floor_turn(B.item(doc, f))
        got = [tuple(round(v, 2) for v in KF.value(p.keys, b, 'pos', fr)[:2]) for fr in (0, want_len)
               for b in [next(iter(p.keys['bones']))]]
        check('MK its keys: at its start, where it turns back (its last step at or past its end, as the game\'s)', got,
              [(0.0, 0.0), (round(tx, 2), round(ty, 2))])
    s = ed.builder_add('spring', 40, 30, size=1)
    sp = [sh for sh in doc.lvd.shapes if GM.hazard('shape', sh) == 'spring']
    sh = sp[-1] if sp else None
    check('MK a big spring: GconEventSpring 12 x 12 over its place, power 6.5, under StageEdit\'s big spring model',
          (len(sp), sh is not None and [round(v, 2) for v in sh.shape.v[:4]], sh is not None and
           GM.spring_power(doc.lvd, sh), doc.scene.parent('shape:%d' % doc.lvd.shapes.index(sh)) if sh else None),
          (1, [34.0, 46.0, 30.0, 42.0], 6.5, 'part:' + B.spring_part(s)))
    if have_kj:
        c = ed.builder_add('cannon', 90, 40, size=0, angle=30)
        br = [sh for sh in doc.lvd.shapes if GM.hazard('shape', sh) == 'barrel cannon']
        vals = GM.settings_of(doc.lvd, 'shape', br[-1]) if br else {}
        base = GM.hazard_name(br[-1]) if br else ''
        nud_same = br and doc.parts[base + '_set'].files['model.nut'] == \
            open(os.path.join(data, 'stage', 'other', 'StageEdit', 'common', 'model', 'dyr_Cannon_s_set', 'model.nut'),
                 'rb').read()
        check('MK a cannon: Kongo Jungle 64\'s barrel cannon (the clone tool\'s), launching the way it points (90 + 30), '
              'base knockback 70, fired by the player, StageEdit\'s small cannon\'s model',
              (len(br), vals.get('angle'), vals.get('power'), vals.get('auto'), bool(nud_same)),
              (1, 120.0, 70.0, 0.0, True))
        _ = c
    else:
        check('MK a cannon (skipped: no stage/melee/64Jungle)', True)
    n_parts = sorted(doc.parts)
    n_cols = sorted(c.name for c in doc.lvd.collisions)
    ed.builder_remake()
    check('MK made again: the same parts and collisions, nothing left behind',
          (sorted(doc.parts), sorted(c.name for c in doc.lvd.collisions)), (n_parts, n_cols))
    ed.builder_delete(f)
    check('MK a moving floor deleted: its model and its floor line gone',
          (any(n.startswith('dyr_sb_floor%03d' % f) for n in doc.parts),
           any(c.name == B.floor_col_name(f) for c in doc.lvd.collisions)), (False, False))
    errs = [i.text for i in ed.checks() if 'Stage Builder' in i.text and i.severity in ('error', 'warning')]
    check('MK the checks: nothing wrong with these items', errs, [])
    ed2 = _editor(bf, '')
    ed2.builder_stroke('ground', [(-30, 0), (30, 0)], radius=5)
    ed2.builder_add('cannon', 0, 30)
    sev = sorted({i.severity for i in ed2.checks() if 'Stage Builder' in i.text})
    check('MK the checks: no data folder: a warning (plain colours), a cannon without Kongo Jungle 64 an error', sev,
          ['error', 'warning'])
    d = B.data(doc)
    for _k in range(3):
        B.new_item(d, 'spring', x=0.0, y=0.0)
    d['items'] += [dict(d['items'][-1], id=1000 + k) for k in range(B.MAX_OBJECTS)]
    check('MK the checks: more objects than the game\'s builder holds (300): an error',
          any(i.severity == 'error' and '300' in i.text for i in ed.checks()), True)
    d['items'] = d['items'][:-B.MAX_OBJECTS - 3]
    js = json.dumps(doc.scene.to_json())
    check('MK the items are plain data in the scene (kept with the project and in undo)', 'builder' in json.loads(js))
    return ed


def sv_checks(work, data):
    from sm4sheasystageeditor import builder as B
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import project as PJ
    pd = os.path.join(work, 'builder_project')
    if os.path.exists(pd):
        shutil.rmtree(pd)
    proj = PJ.new_project(pd, data, None)
    proj.log = lambda *a: None
    doc = proj.open_vanilla('BattleField_f')
    ed = E.Editor(doc, log=lambda *a: None)
    ed.builder_data = data
    ed.builder_stroke('ground', [(-40, 40), (40, 40)], radius=5, look=2)
    ed.builder_stroke('lava', [(-10, 44), (10, 44)], radius=3)
    ed.builder_add('floor', -100, 60, size=1, x2=-100, y2=100)
    ed.builder_add('spring', 20, 45)
    proj.save_as_clone(doc, 'BuilderField', 'Builder Field', 2, None, False)
    folder = proj.clone_folder('BuilderField')
    lv = GM.LVD()
    lv.read(open(os.path.join(folder, 'param', 'BuilderField00.lvd'), 'rb').read())
    names = sorted(c.name for c in lv.collisions if c.name.startswith('COL_SB'))
    models = sorted(n for n in os.listdir(os.path.join(folder, 'model')) if '_sb_' in n)
    anim = os.path.isdir(os.path.join(folder, 'animation', [m for m in models if m.startswith('dyr_sb_floor')][0])) \
        if any(m.startswith('dyr_sb_floor') for m in models) else False
    check('SV saved as a stage clone (Sm4shCloneTool\'s build): its collision file has the builder\'s collisions (the '
          'ground, the moving floor), the spring and the lava\'s attack; its model folders the looks, the lava, the '
          'floor (with its animation) and the spring',
          (names, any(GM.hazard('shape', s) == 'spring' for s in lv.shapes), GM.floor_settings(lv, 2) is not None,
           models, anim),
          (['COL_SB_F003_through', 'COL_SB_G001_00'], True, True,
           ['dyr_sb_floor003_set', 'dys_sb_spring004_set', 'stc_sb_lava_set', 'stc_sb_look3_set'], True))
    d2 = proj.open_clone('BuilderField')
    its = B.items(d2)
    check('SV reopened: the builder\'s items back (the strokes, the parts\' places) with what they made',
          (sorted(it['kind'] for it in its), sum(len(it.get('strokes', ())) for it in its), sorted(
              n for n in d2.parts if '_sb_' in n) == models), (['floor', 'ground', 'lava', 'spring'], 2, True))
    e2 = E.Editor(d2, log=lambda *a: None)
    e2.builder_data = data
    gid = next(it['id'] for it in its if it['kind'] == 'ground')
    e2.builder_move(gid, 0.0, -10.0)
    c = next(c for c in d2.lvd.collisions if c.name == 'COL_SB_G001_00')
    check('SV the reopened clone\'s ground moved: its collision made again 10 lower',
          round(max(v[1] for v in c.verts), 1), 35.0)
    shutil.rmtree(pd, ignore_errors=True)


def main():
    work, data, exe = sys.argv[1:4]
    os.makedirs(work, exist_ok=True)
    from sm4sheasystageeditor import stage as ST
    se = os.path.join(data, 'stage', 'other', 'StageEdit')
    bf = os.path.join(data, 'stage', 'melee', 'BattleField_f')
    have_kj = os.path.isdir(os.path.join(data, 'stage', 'melee', '64Jungle'))
    se_doc = ST.StageDoc.load(se)
    gr_checks(se_doc, exe)
    bl_checks(se_doc, exe)
    se_checks(se_doc, exe, work)
    ed_mk_checks(bf, data, have_kj)
    sv_checks(work, data)
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
