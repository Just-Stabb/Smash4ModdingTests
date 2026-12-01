"""W. (1.10) Ready-made hazards from other stages and restarting animations (Sm4shCloneTool 2.9): the editor's side and
the game's (repository tests: run_all.py calls them).

- Hyrule Castle 64's tornado (Stage > Add gimmick > Hazards > Tornado): its three parts copied by their own names from
  a Hyrule Castle 64 folder, its values read from that folder's `param/Hyrule64_f_stdat.bin` as the game's deserializer
  reads it (a test folder: Battlefield's with three parts renamed and a stdat written in the game's format), the
  `_tag_TWV` points (its 22 values and catch area), a path segment (`_tag_TWA` / `_TWB`), another one, the 4-segment
  limit, the one-tornado-a-stage refusal, a missing stdat, its Properties fields and edits, its labels / status, the
  checks, the collision file written and read back, undo to the byte;
- animations: Restarts (the `_tag_ANM` point's z bit 1), the item area event (x 6), the preview restarting every y
  seconds, the checks;
- in game (the project's build, with the executable): the stage clone's tornado points made into Hyrule Castle 64's
  manager by Sm4shCloneTool's tests/stage_extras_test.py machine on the built cross_f.rpx, its params block holding
  the editor's values and path.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CT_TESTS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'sm4shclonetool', 'tests')

from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import events as EV  # noqa: E402
from sm4sheasystageeditor import gimmicks as GM  # noqa: E402
from sm4sheasystageeditor import keyframes as KF  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402

# a test Hyrule Castle 64 stdat (the game's typed values: 7 float, 0x20 a list): 2 segments, 3 points, 22 values
SEGS = [(-80.0, 0.0, 80.0, 0.0, 90.0, 1.0), (-40.0, 30.0, 40.0, 30.0, 0.0, 2.0)]
AREA = [(-15.0, 0.0), (15.0, 0.0), (0.0, 45.0)]
VALUES = [600.0, 1200.0, 480.0, 720.0, 0.75, 60.0, 90.0, 8.0, 0.3, 30.0, 14.0, 60.0, 2.5, 0.5, 30.0, 10.0, 1.0,
          0.0, 40.0, 40.0, 100.0, 140.0]


def make_stdat(segs=SEGS, area=AREA, values=VALUES):
    b = bytearray(b'\xff\xff' + bytes(6))

    def f(v):
        b.extend(b'\x07' + struct.pack('>f', v))
    b.extend(b'\x20' + struct.pack('>I', len(segs)))
    for s in segs:
        for v in s:
            f(v)
    b.extend(b'\x20' + struct.pack('>I', len(area)))
    for p in area:
        for v in p:
            f(v)
    for v in values:
        f(v)
    return bytes(b)


def fake_hyrule(work, bf):
    """a Hyrule Castle 64 folder for the tests: Battlefield's with three of its parts named as the tornado's and a
    stdat in the game's format (the real one is the user's game file)"""
    folder = os.path.join(work, 'Hyrule64_f')
    if os.path.exists(folder):
        shutil.rmtree(folder)
    shutil.copytree(bf, folder)
    models = sorted(os.listdir(os.path.join(folder, 'model')))
    for old, new in zip([m for m in models if m.startswith('stc_')][:3], GM.TORNADO_PARTS):
        os.rename(os.path.join(folder, 'model', old), os.path.join(folder, 'model', new))
        a = os.path.join(folder, 'animation', old)
        if os.path.isdir(a):
            os.rename(a, os.path.join(folder, 'animation', new))
    for fn in os.listdir(os.path.join(folder, 'param')):
        if 'BattleField_f' in fn:
            os.rename(os.path.join(folder, 'param', fn), os.path.join(folder, 'param',
                                                                      fn.replace('BattleField_f', 'Hyrule64_f')))
    open(os.path.join(folder, 'param', 'Hyrule64_f_stdat.bin'), 'wb').write(make_stdat())
    return folder


def add_110(ed):
    """what the project's stage clone gets (run_all's project checks): the tornado's values and two path segments
    (its parts aren't in the test data: the executable makes it from the points; Hyrule's models drawn when copied),
    and a restarting animation waiting for an item in area 1 (motion19's area)"""
    lv = ed.doc.lvd
    names = [f for f, _t in GM.TORNADO_FIELDS + GM.TORNADO_AREA]
    GM.set_tornado_values(lv, dict(zip(names, VALUES + [c for p in AREA for c in p])))
    GM.new_tornado_segment(lv, -60.0, 10.0, 60.0, 10.0, 90.0, 1.0)
    GM.new_tornado_segment(lv, 40.0, 40.0, -40.0, 40.0, 0.0, 2.0)


def v110_checks(check, work, bf):
    wd = os.path.join(work, 'v110')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    hy = ST.StageDoc.load(fake_hyrule(wd, bf), 'Hyrule64_f')
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    lv = doc.lvd
    raw = lv.write()
    t = GM.hyrule_tornado(hy.files['param/Hyrule64_f_stdat.bin'])
    check('W Hyrule Castle 64\'s stdat read as its deserializer reads it (0x023E7DA4: a list of 6-value segments, a list '
          'of 2-value points, 22 values)', (t['segments'], t['area'], [round(t['values'][f], 4) for f, _t in GM.TORNADO_FIELDS]),
          (SEGS, [c for p in AREA for c in p], VALUES))
    sel = ed.add_tornado(hy, 10, 20)
    parts = [n for n in GM.TORNADO_PARTS if n in doc.parts]
    tw = ed.tornado()
    check('W Stage > Add gimmick > Hazards > Tornado: Hyrule Castle 64\'s three parts copied by their own names (its '
          'manager finds them so), its values from its stdat, a path segment across the view\'s middle (x 10 - 60 .. 10 '
          '+ 60, y 20; Hyrule\'s first segment\'s own values 90 / 1), the start selected',
          (parts, [round(tw['values'][f], 4) for f, _t in GM.TORNADO_FIELDS], tw['segments'],
           GM.tag_code(ed.items(*sel[:1])[sel[1]])[0]),
          (GM.TORNADO_PARTS, VALUES, [(1, (-50.0, 20.0), (70.0, 20.0))], 'TWA'))
    tws = sorted(p.subname for p in lv.points if GM.tag_code(p) and GM.tag_code(p)[0] in ('TWV', 'TWA', 'TWB'))
    check('W written as the executable reads them: _tag_TWV0001..0010 (the 22 values then the catch area\'s 6, x / y / '
          'z each), _tag_TWA0001 / TWB0001 (the segment\'s start x, y, its value; end)',
          (tws[:2], len(tws), [round(v, 3) for v in (lv.points[sel[1]].x, lv.points[sel[1]].y, lv.points[sel[1]].z)]),
          (['_tag_TWA0001_Path', '_tag_TWB0001_Path'], 12, [-50.0, 20.0, 90.0]))
    e = lv.points[sel[1]]
    check('W its labels, In game status (live, Sm4shCloneTool 2.9), the values points not drawn (settings), the path '
          'points drawn', (GM.label('gpt', e), doc.scene.status(doc, 'gpt:%d' % sel[1])[0],
                           sum(1 for p in lv.points if GM.hazard('gpt', p) == GM.TORNADO and GM.settings_point('gpt', p)),
                           GM.settings_point('gpt', e)),
          ('Tornado path 1 start', 'live', 10, False))
    vals = dict(GM.fields('gpt', e, lv))
    check('W its Properties (a path point): x, y, z, its value, and the tornado\'s 22 values and catch area',
          ([f for f in ('x', 'y', 'value', 'wait_min', 'radius', 'launch_e', 'area_y2') if f in vals],
           vals['radius'], vals['area_y2']), (['x', 'y', 'value', 'wait_min', 'radius', 'launch_e', 'area_y2'],
                                              14.0, 45.0))
    ed.set_gimmick('gpt', sel[1], radius=20.0, wait_min=300.0, value=45.0)
    tw = ed.tornado()
    check('W typed: radius 20, wait_min 300 (its TWV points), the segment\'s value 45',
          (tw['values']['radius'], tw['values']['wait_min'], lv.points[sel[1]].z), (20.0, 300.0, 45.0))
    ed.add_tornado_segment(0, 80)
    ed.add_tornado_segment(0, 100)
    ed.add_tornado_segment(0, 120)
    try:
        ed.add_tornado_segment(0, 140)
        fifth = 'made'
    except E.EditError as x:
        fifth = 'refused' if '4' in str(x) else str(x)
    try:
        ed.add_tornado(hy, 0, 0)
        again = 'made'
    except E.EditError as x:
        again = 'refused' if 'already' in str(x) else str(x)
    check('W Tornado path segment: up to 4 (Hyrule\'s manager takes 4), the start\'s value from the first; a second '
          'tornado refused', ([k for k, _a, _b in ed.tornado()['segments']], fifth, again,
                              GM.tornado_segments(lv)[1][1].z), ([1, 2, 3, 4], 'refused', 'refused', 45.0))
    from sm4sheasystageeditor import collision as C
    issues = GM.check(lv, C.Issue, set(doc.parts))
    tw_iss = [i.text for i in issues if 'ornado' in i.text]
    check('W the checks: the tornado\'s info line, no warning', ([i.severity for i in issues if 'ornado' in i.text],
                                                                 'path segment' in ' '.join(tw_iss)), (['info'], True))
    GM.set_tornado_values(lv, {'speed': 0.0})
    bad = [i.severity for i in GM.check(lv, C.Issue, set(doc.parts) - {'dyr_twister_set'}) if 'ornado' in i.text]
    GM.set_tornado_values(lv, {'speed': 0.75})
    check('W the checks warn about a missing tornado part and a speed of 0', sorted(bad),
          ['info', 'warning', 'warning'])
    lv2 = GM.LVD()
    lv2.read(lv.write())
    check('W the collision file written and read back: the same tornado', GM.tornado_values(lv2) == GM.tornado_values(lv)
          and len(GM.tornado_segments(lv2)) == 4, True)
    hy2 = ST.StageDoc.load(fake_hyrule(os.path.join(wd, 'nostdat'), bf), 'Hyrule64_f')
    del hy2.files['param/Hyrule64_f_stdat.bin']
    doc_b = ST.StageDoc.load(folder)
    try:
        E.Editor(doc_b, log=lambda *a: None).add_tornado(hy2, 0, 0)
        ns = 'made'
    except E.EditError as x:
        ns = 'refused' if 'stdat' in str(x) else str(x)
    check('W a Hyrule Castle 64 folder without its stdat: refused (the values come from it)', ns, 'refused')
    while ed.undo_stack:
        ed.undo()
    check('W undo of everything: the collision file byte for byte, the parts gone', (doc.lvd.write() == raw,
                                                                                    [n for n in GM.TORNADO_PARTS
                                                                                     if n in doc.parts]), (True, []))

    # ---- restarting animations, the item area event
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    part = sorted(n for n in doc.parts if n.startswith('stc_'))[0]
    name = ed.animate_part(part)
    ed.set_animation(name, length=40, mode='once')
    ed.add_trigger_area(0, 30)
    ed.set_start(name, event='item', value=1, preview=12)
    ed.set_start(name, restart=True)
    pt = [p for p in doc.lvd.points if GM.hazard('gpt', p) == GM.ANIM_SETTINGS][0]
    check('W an item touches area 1 (event 6), Restarts on, plays once: its _tag_ANM point x 6, y 1, z 3 (bit 0 once, '
          'bit 1 restarts: Sm4shCloneTool 2.9)', (pt.x, pt.y, pt.z, KF.restarts(doc.parts[name].keys)),
          (6.0, 1.0, 3.0, True))
    check('W the Starts line says it', ('an item touches area 1' in EV.describe(doc, name),
                                        'again' in EV.describe(doc, name)), (True, True))
    ed.set_start(name, event='time', value=0.5)
    ed.set_animation(name, mode='loop')
    fr = [EV.part_frame(doc, name, f)[0] for f in (29, 30, 31, 59, 60, 61, 95)]
    check('W restarting every 0.5 s (a time): the preview back to frame 0 every 30 frames from its start',
          fr, [0, 0, 1, 29, 0, 1, 5])
    ed.set_start(name, restart=False)
    check('W Restarts off: z 0 (loops, starts once)', [p.z for p in doc.lvd.points
                                                       if GM.hazard('gpt', p) == GM.ANIM_SETTINGS], [0.0])
    ed.set_start(name, event='item', value=7)
    from sm4sheasystageeditor import collision as C
    iss = [i.text for i in GM.check(doc.lvd, C.Issue, set(doc.parts)) if 'ARE0007' in i.text]
    check('W the checks: an item event naming an area the stage hasn\'t', len(iss), 1)


def v110_game_checks(check, rpx, folder):
    """W in game: the build's stage clone's tornado as the editor wrote it, made by Hyrule Castle 64's own manager in
    Sm4shCloneTool's stage_extras_test machine on the built cross_f.rpx"""
    sys.path.insert(0, CT_TESTS)
    import stage_hazards_test as HT
    import stage_extras_test as XT
    from sm4shclonetool.rpx import Rpx
    from sm4shclonetool import exe as X
    lvdname = [f for f in os.listdir(os.path.join(folder, 'param')) if f.endswith('.lvd')][0]
    lv = GM.LVD()
    lv.read(open(os.path.join(folder, 'param', lvdname), 'rb').read())
    base, rec = X.find_marker(Rpx(rpx))
    kinds = [s['kind'] for s in rec['registry']['stages'] if s['name'] == 'EditedField']
    m = XT.machine(HT.M)(rpx)
    m.manager()
    sk = m.skeleton(1)
    mods = [m.model(nm, sk) for nm in GM.TORNADO_PARTS]
    shapes = [m.elem(e.subname, e.shape.type, e.shape.v) for e in lv.shapes]
    points = [m.elem(e.subname, e.type, (e.x, e.y, e.z)) for e in lv.points
              if not e.subname.startswith('_tag_LGC')]       # (1.11) the logic: checked in Z (its own machine)
    st = m.lvd_stage(kinds[0], shapes, points, models=mods)
    m.setup(st)
    P = m.elems(st, 0x74)
    ev = P.get(next(p.subname for p in lv.points if p.subname.startswith('_tag_TWV0001')))
    import sm4shclonetool.stage_gimmicks as G
    mgr, prm = m.w(ev + G.ST_OBJ), m.w(ev + G.ST_T)
    segs = GM.tornado_segments(lv)
    v = GM.tornado_values(lv)
    got = (mgr != 0, m.w(prm + 8), [round(m.fl(prm + 0x28 + 4 * i), 3) for i in range(22)],
           [[round(m.fl(m.w(prm + 0xC) + 0x18 * s + 4 * i), 3) for i in range(4)] for s in range(m.w(prm + 8))])
    check('W in game (the build\'s cross_f.rpx, EditedField kind 0x%X): Hyrule Castle 64\'s tornado manager made from '
          'the editor\'s points, its params block holding the editor\'s 22 values and its %d path segments'
          % (kinds[0], len(segs)), got,
          (True, len(segs), [round(v[f], 3) for f, _t in GM.TORNADO_FIELDS],
           [[round(a.x, 3), round(a.y, 3), round(b.x, 3), round(b.y, 3)] for _k, a, b in segs]))
