"""Z. (1.11) Codable hazards (the Logic tab's rules, Sm4shCloneTool 2.10's interpreter), one layout at a time, the
hazards' shapes and paths, parts placed where you click, the Take parts preview's textures (repository tests:
run_all.py calls them).

- the logic: the three presets on a Battlefield copy with its hazards (a falling platform, hurting damage shapes, a
  trigger area, a part animated with keys started by the logic), what a preset needs first, the `_tag_LGC` points (one
  after another at the end of the general points, the header's count, the instructions as the interpreter reads
  them), read back from the points and from the written file, the checks naming bad references, the interpreter's
  128-point limit, the preview (a part restarted every 2 s, a part hidden after 1 s), undo to the byte;
- in game (the project's build): the stage clone's rules as the editor wrote them, validated and run by
  Sm4shCloneTool's tests/stage_logic_test.py machine on the built cross_f.rpx (the falling platform set off every 10
  s, the conveyor's speed, the spring's power, a counter, the water off in sudden death);
- layouts: Mario Maker's collision files (VSTAGES/lvd_only), the game's first one by default, its courses (one shown,
  the other pieces and the templates hidden), another collision file chosen;
- the hazards' shapes and paths from the stages' code (hazardview.py) on Kongo Jungle 64 (the barrel's path and
  capture area, the moving platforms' paths) and their groups in Hide by group;
- Take parts to a spot (copyparts.place_copied: moved there, a moving platform kept), the preview's textures from the
  stage's other parts (preview.mini_doc).
"""
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CT_TESTS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'sm4shclonetool', 'tests')

from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import events as EV  # noqa: E402
from sm4sheasystageeditor import gimmicks as GM  # noqa: E402
from sm4sheasystageeditor import logic as LGX  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402


def _hazards(ed):
    """a falling platform (collision 2), hurting damage shapes, a trigger area, a part animated with keys that the
    logic starts"""
    ed.make_platform('falling', ('col', 2))
    dm = ed.add_gimmick('damager-sphere', 20, 20)[1]
    ed.make_damage_hazard(dm, damage=12, angle=50, growth=70, base=40)
    ed.add_trigger_area(0, 30)
    part = sorted(n for n in ed.doc.parts if n.startswith('stc_'))[0]
    name = ed.animate_part(part, length=120)
    ed.add_key(name, None, 'pos', 0, (0, 0, 0))
    ed.add_key(name, None, 'pos', 120, (0, 30, 0))
    ed.set_start(name, 'logic')
    return name


def logic_checks(check, work, bf):
    wd = os.path.join(work, 'v111')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    raw = doc.lvd.write()
    try:
        ed.add_logic_preset('falling')
        r0 = 'made'
    except E.EditError as e:
        r0 = 'refused' if 'falling platform' in str(e) else str(e)
    check('Z a preset refused while the stage lacks what it needs (a falling platform), saying what', r0, 'refused')
    anim = _hazards(ed)
    for k, _t, _d in LGX.PRESETS:
        ed.add_logic_preset(k, 0.0, 30.0)
    lg = ed.logic()
    check('Z the three presets added (a platform falling every 10 s, a lava floor switched on by an area, a switch: '
          'a variable, a timer, an animation): 6 rules, a variable, a timer',
          ([r['name'] for r in lg['rules']], len(lg['variables']), len(lg['timers'])),
          (['Falls every 10 s', 'Lava off at the start', 'Lava on when someone enters', 'Count while someone stands',
            'Open', 'Close'], 1, 1))
    lv = doc.lvd
    pts = LGX.program_points(lv)
    idx = [i for i, _n, _p in pts]
    check('Z written as Sm4shCloneTool 2.10 reads them: _tag_LGC0001.. one after another at the end of the general '
          'points (the interpreter walks them as an array), the header x 1 and y its count',
          (idx == list(range(len(lv.points) - len(pts), len(lv.points))), pts[0][2].x, int(pts[0][2].y), len(pts)),
          (True, 1.0, len(pts), len(pts)))
    got = [(p.subname, p.x, p.y, p.z) for _i, _n, p in pts]
    check('Z the first rule\'s points (after the header, the variable and the timer): a rule (x 1000: each time it '
          'becomes true), every 10 s (x 10001, y 10), set off falling platform 1 (x 36000, y 10001)', got[3:6],
          [('_tag_LGC0004_Falls every 10 s', 1000.0, 0.0, 0.0), ('_tag_LGC0005', 10001.0, 10.0, 0.0),
           ('_tag_LGC0006', 36000.0, 10001.0, 0.0)])
    lv2 = GM.LVD()
    lv2.read(lv.write())
    doc2 = ST.StageDoc.load(folder)
    doc2.lvd = lv2
    doc2.parts = doc.parts
    check('Z read back from the written collision file: the same rules', LGX.read(doc2), lg)
    nm = next(p for p in lv.points if GM.tag_code(p) and GM.tag_code(p)[0] == 'ANM' and GM.hazard_name(p) == anim)
    check('Z the animated part started by the logic: its _tag_ANM point x 7 (Sm4shCloneTool 2.10: waits for the rules)',
          (nm.x, EV.describe(doc, anim).startswith('Starts when the Logic tab')), (7.0, True))
    from sm4sheasystageeditor import collision as C
    bad = ed.logic()
    bad['rules'].append({'name': 'Bad', 'mode': 'becomes',
                         'conditions': [{'kind': 'area', 'variant': 0, 'not': False, 'a': 9.0, 'b': 0.0},
                                        {'kind': 'variable', 'variant': 0, 'not': False, 'a': 5.0, 'b': 1.0}],
                         'actions': [{'kind': 'hazard', 'variant': 1, 'a': 50001.0, 'b': 0.0, 'part': ''},
                                     {'kind': 'part', 'variant': 0, 'a': 0.0, 'b': 0.0, 'part': 'nope'},
                                     {'kind': 'hazard value', 'variant': 3, 'a': 70001.0, 'b': 5.0, 'part': ''}]})
    ed.set_logic(bad)
    texts = [i.text for i in ed.checks() if i.text.startswith('Rule 7')]
    check('Z the checks name a rule\'s bad references (area 9, variable 5 undeclared, conveyor 1 the stage hasn\'t, no '
          'part "nope", a spring power on hurting shapes): switched off in game', len(texts), 5)
    many = ed.logic()
    many['rules'].append({'name': 'Big', 'mode': 'while', 'conditions': [],
                          'actions': [{'kind': 'variable', 'variant': 1, 'a': 1.0, 'b': 1.0, 'part': ''}] * 130})
    try:
        ed.set_logic(many)
        big = 'written'
    except E.EditError as e:
        big = 'refused' if '128' in str(e) else str(e)
    check('Z more than the interpreter\'s 128 points: refused', big, 'refused')
    # the preview: a part restarted every 2 s, a part hidden after 1 s
    other = sorted(n for n in doc.parts if n.startswith('stc_') and n != anim)[0]
    pv = {'variables': [], 'timers': [], 'rules': [
        {'name': 'Again', 'mode': 'becomes', 'conditions': [{'kind': 'time', 'variant': 1, 'not': False, 'a': 2.0,
                                                          'b': 0.0}],
         'actions': [{'kind': 'animation', 'variant': 2, 'a': anim, 'b': 0.0, 'part': ''}]},
        {'name': 'Hide', 'mode': 'once', 'conditions': [{'kind': 'time', 'variant': 0, 'not': False, 'a': 1.0,
                                                         'b': 0.0}],
         'actions': [{'kind': 'part', 'variant': 0, 'a': 0.0, 'b': 0.0, 'part': other}]}]}
    ed.set_logic(pv)
    sm = LGX.sim(doc)
    fr = [EV.part_frame(doc, anim, f)[0] for f in (0, 60, 119, 120, 121, 239, 240)]
    check('Z the preview: the part the logic starts waits at frame 0, restarts every 2 s (frames 120, 240: its clock '
          'from 0); the part hidden from 1 s (frame 60)', (fr, other in sm.at(59)['hidden'], other in sm.at(60)['hidden']),
          ([0, 0, 0, 0, 1, 119, 0], False, True))
    while ed.undo_stack:
        ed.undo()
    check('Z undo of everything: the collision file byte for byte', doc.lvd.write() == raw, True)


def add_111(ed):
    """the project's stage clone's rules (run_all's project checks): every 10 s the falling platform (motion19's), at 3
    s the conveyor's speed 2.5 and the spring's power 5, a counter each frame, the water off in sudden death"""
    ed.add_logic_preset('falling')
    lg = ed.logic()
    lg['variables'].append({'n': 2, 'name': 'Frames', 'value': 0.0})
    lg['rules'] += [
        {'name': 'Faster belt', 'mode': 'once',
         'conditions': [{'kind': 'time', 'variant': 0, 'not': False, 'a': 3.0, 'b': 0.0}],
         'actions': [{'kind': 'hazard value', 'variant': 0, 'a': 50001.0, 'b': 2.5, 'part': ''},
                     {'kind': 'hazard value', 'variant': 3, 'a': 80001.0, 'b': 5.0, 'part': ''}]},
        {'name': 'Count', 'mode': 'while', 'conditions': [],
         'actions': [{'kind': 'variable', 'variant': 1, 'a': 2.0, 'b': 1.0, 'part': ''}]},
        {'name': 'No water in sudden death', 'mode': 'while',
         'conditions': [{'kind': 'match', 'variant': 0, 'not': False, 'a': 0.0, 'b': 0.0}],
         'actions': [{'kind': 'hazard', 'variant': 0, 'a': 90001.0, 'b': 0.0, 'part': ''}]}]
    ed.set_logic(lg)


def v111_game_checks(check, rpx, folder):
    """Z in game: the build's stage clone's rules as the editor wrote them, in Sm4shCloneTool's stage_logic_test
    machine on the built cross_f.rpx"""
    sys.path.insert(0, CT_TESTS)
    import stage_hazards_test as HT
    import stage_logic_test as LT
    from sm4shclonetool.rpx import Rpx
    from sm4shclonetool import exe as X
    import sm4shclonetool.stage_gimmicks as G
    from sm4shclonetool import stage_logic_asm as LG
    lvdname = [f for f in os.listdir(os.path.join(folder, 'param')) if f.endswith('.lvd')][0]
    lv = GM.LVD()
    lv.read(open(os.path.join(folder, 'param', lvdname), 'rb').read())
    base, rec = X.find_marker(Rpx(rpx))
    kind = [s['kind'] for s in rec['registry']['stages'] if s['name'] == 'EditedField'][0]
    m = LT.machine(HT.M)(rpx)
    m.manager()
    shapes = [m.elem(e.subname, e.shape.type, e.shape.v) for e in lv.shapes]
    points = [m.elem(e.subname, e.type, (e.x, e.y, e.z)) for e in lv.points
              if not e.subname.startswith(('_tag_TWV', '_tag_TWA', '_tag_TWB'))]
    st = m.lvd_stage(kind, shapes, points)
    m.setup(st)
    P, S = m.elems(st, G.POINTS), m.elems(st, G.SHAPES)
    lgc = sorted((t, e) for t, e in P.items() if t.startswith('_tag_LGC'))
    stat = [LT.status(m, e) for _t, e in lgc]
    check('Z in game (the build\'s cross_f.rpx, EditedField kind 0x%X): the editor\'s %d logic points validated by the '
          'interpreter\'s setup (each status 1)' % (kind, len(lgc)), set(stat), {1})
    fal = S[next(t for t in S if t.startswith('_tag_FAL0001'))]
    cnv = m.w(S[next(t for t in S if t.startswith('_tag_CNV0001'))] + G.ST_OBJ)
    spr = m.w(S[next(t for t in S if t.startswith('_tag_SPR0001'))] + G.ST_OBJ)
    wtr = m.w(S[next(t for t in S if t.startswith('_tag_WTR0001'))] + G.ST_OBJ)
    var = next(e for t, e in lgc if t.startswith('_tag_LGC0002'))
    m.update(st, 200)
    v1 = (m.third(cnv)[1:4], round(m.fl(spr + G.SPRING_POWER), 3), round(m.fl(var + G.ST_T)))
    flags = []
    for f in range(201, 602):
        m.mu.mem_write(fal + G.ST_FLAG, b'\0')
        m.update(st)
        if m.mu.mem_read(fal + G.ST_FLAG, 1)[0] == 2:
            flags.append(f)
    m.rec['gim_off'][:] = []
    m.setw(m.settings + 0x14, LG.SUDDEN_BIT)
    m.update(st)
    check('Z in game: at 3 s the conveyor\'s speed 2.5 (kind 4, to the right) and the spring\'s power 5; the counter '
          '200 after 200 frames; the falling platform set off at the 600th frame (its flag 2, g_trig); in sudden death '
          'the water off (0x03133DFC)', (v1, flags, [x[0][0] for x in m.rec['gim_off']]),
          (((4, 2.5, 0.0), 5.0, 200), [600], [wtr]))


def layout_checks(check, work, vstages):
    """Z. Mario Maker's collision files (VSTAGES/lvd_only/melee/MarioMaker_f: the game's own .lvd files alone)"""
    from sm4sheasystageeditor import layouts as LY
    src = os.path.join(vstages, 'lvd_only', 'melee', 'MarioMaker_f')
    if not os.path.isdir(src):
        check('Z layouts (skipped: no MarioMaker_f in VSTAGES/lvd_only)', True)
        return
    wd = os.path.join(work, 'v111_layouts', 'MarioMaker_f')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    shutil.copytree(src, wd)
    doc = ST.StageDoc.load(wd)
    ed = E.Editor(doc, log=lambda *a: None)
    check('Z Mario Maker: the game\'s first collision file by default (StageBase\'s loader: *00.lvd, *01.lvd...: '
          'MarioMaker_00.lvd, the course pieces its code reads), the others listed',
          (doc.lvd_rel, [r.split('/')[-1] for r in LY.lvd_files(doc)]),
          ('param/MarioMaker_00.lvd', ['MarioMaker_00.lvd', 'MarioMaker_01.lvd', 'MarioMaker_02.lvd',
                                       'MarioMaker_03.lvd', 'MarioMaker_f_00.lvd']))
    cs = LY.courses(doc)
    hid = LY.hidden(doc)
    shown = [c for c in doc.lvd.collisions if 'col:' + c.name not in hid]
    themes = {m.group(1) + ' ' + m.group(2) for c in shown for m in [LY.PIECE.search(c.name + ' ' + c.subname)] if m}
    check('Z its courses (Island 00-06, Ground 00-07): one shown (Island 00: its A, B and C sections), the other '
          'pieces and the templates its code places (Misc_, Float_) hidden',
          (len(cs), LY.course(doc), sorted(themes), any(c.name.startswith(('COL_Misc', 'COL_Float')) for c in shown)),
          (15, 'Island 00', ['Island 00'], False))
    raw = doc.lvd.write()
    ed.set_course('Ground 03')
    shown = [c.name for c in doc.lvd.collisions if 'col:' + c.name not in LY.hidden(doc)]
    check('Z another course chosen (View > Layout): its pieces shown; the stage\'s files unchanged; undo',
          (shown, doc.lvd.write() == raw), (['COL_Land_Ground_03_C_Static', 'COL_Land_Ground_03_B_Static',
                                             'COL_Land_Ground_03_A_Static'], True))
    ed.undo()
    ed.set_layout_file('param/MarioMaker_f_00.lvd')
    check('Z another collision file edited (MarioMaker_f_00.lvd: its one floor); the one before kept in the folder as it '
          'was', (doc.lvd_rel, len(doc.lvd.collisions), doc.files['param/MarioMaker_00.lvd'] == raw, LY.courses(doc)),
          ('param/MarioMaker_f_00.lvd', 1, True, []))
    out = os.path.join(work, 'v111_layouts', 'saved')
    doc.save(out)
    check('Z saved: every collision file there, byte for byte', sorted(os.listdir(os.path.join(out, 'param'))) ==
          sorted(os.listdir(os.path.join(src, 'param'))) and all(
              open(os.path.join(out, 'param', f), 'rb').read() == open(os.path.join(src, 'param', f), 'rb').read()
              for f in os.listdir(os.path.join(src, 'param'))), True)


def hazard_view_checks(check, work, bf, jungle):
    """Z. the hazards' shapes and paths (hazardview.py) on Kongo Jungle 64; Take parts to a spot; the preview's
    textures"""
    from sm4sheasystageeditor import groups as GRP
    from sm4sheasystageeditor import hazardview as HV
    if jungle:
        doc = ST.StageDoc.load(jungle)
        its = HV.items(doc, 0)
        kinds = sorted({(i['kind'], i['group']) for i in its})
        barrel = [i for i in its if i['owner'] == 'dyr_Barrel_move_set']
        cap = [i for i in barrel if i['kind'] == 'catch'][0]['pts']
        w = max(p[0] for p in cap) - min(p[0] for p in cap)
        check('Z Kongo Jungle 64: its barrel\'s path (dyr_Barrel_move_set\'s joint over its animation) and capture area '
              '(15 x 15: its data), its moving platforms\' paths; groups Hazards: shapes / paths in Hide by group',
              (kinds, round(w, 3), sorted(i['owner'] for i in its if i['kind'] == 'path'),
               [k for k, _t in GRP.present(doc) if k.startswith('hz:')]),
              ([('catch', HV.SHAPES), ('path', HV.PATHS)], 15.0,
               ['dyr_Barrel_move_set', 'dyr_MovePlate_01', 'dyr_MovePlate_02'], [HV.SHAPES, HV.PATHS]))
        path = [i for i in its if i['owner'] == 'dyr_MovePlate_01'][0]['pts']
        from sm4sheasystageeditor import render as RD
        pm = RD.PartModel(doc.parts['dyr_MovePlate_01'])
        from sm4sheasystageeditor import scene as SC
        j = next(SC.game_joint(c) for c in doc.lvd.collisions if SC.bound_part(doc, c) is not None and
                 SC.bound_part(doc, c).name == 'dyr_MovePlate_01')
        w0 = pm.bone_matrices(0)[j]
        check('Z a moving platform\'s path starts at its bound joint\'s place at frame 0 (as the game moves its '
              'collision)', [round(v, 3) for v in path[0]], [round(float(w0[0, 3]), 3), round(float(w0[1, 3]), 3)])
        # Take parts to a spot
        dst = os.path.join(work, 'v111_place', 'BattleField_f')
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(bf, dst)
        d2 = ST.StageDoc.load(dst)
        ed = E.Editor(d2, log=lambda *a: None)
        still = sorted(n for n in doc.parts if n.startswith('stc_'))[0]
        rep = ed.copy_parts(doc, [still, 'dyr_MovePlate_01'], True, (), at=(40.0, 25.0))
        lo, hi = RD.PartModel(d2.parts[still]).bounds(0)
        src_c = RD.PartModel(doc.parts['dyr_MovePlate_01']).bounds(0)
        got_c = RD.PartModel(d2.parts['dyr_MovePlate_01']).bounds(0)
        check('Z Take parts at the spot clicked (40, 25): the still part\'s middle there; the moving platform kept where '
              'it was (its collision follows its animation)',
              ([round(float(v), 2) for v in ((lo + hi) / 2)[:2]], rep['kept'],
               np.allclose(src_c[0], got_c[0]) and np.allclose(src_c[1], got_c[1])),
              ([40.0, 25.0], ['dyr_MovePlate_01'], True))
    # the preview's textures from another part
    from sm4sheasystageeditor.gui import preview as PV
    doc = ST.StageDoc.load(bf)
    from sm4sheasystageeditor import formats as FM
    name = next(n for n, p in doc.parts.items() if p.files.get('model.nut') and p.files.get('model.nud') and
                set(FM.nud_texture_ids(p.files['model.nud'])) & set(p.texture_ids()))
    doc.parts[name].files.pop('model.nut')
    need = set(FM.nud_texture_ids(doc.parts[name].files['model.nud']))
    md = PV.mini_doc(doc, name)
    extra = [n for n in md.parts if n != name]
    have = set()
    for n in extra:
        have |= set(md.parts[n].texture_ids())
    check('Z the Take parts preview: a part whose textures are in other parts\' .nut files (as a stage can keep them; '
          'its own taken away here) gets them: those parts in its mini stage as textures only (no model)',
          (bool(need), need <= have, all(n.startswith(PV.TEX_ONLY) and not md.parts[n].files.get('model.nud')
                                         for n in extra)), (True, True, True))
