"""S. (1.9) Motion, part 3: animations that play once or start on an event, material colour / visibility keys
(keyframes.py, events.py, the editor's set_start / add_trigger_area / make_platform('trigger')), with Sm4shCloneTool
2.8's stage animations in game; U. rigged meshes skinned in the preview (render.py; the GPU pictures are
render_gl_test.py's); the falling platform's values, Mario Maker's donut block's (2.8). Called by run_all.py:

- the editor's side (Battlefield's folder): Once accepted, written L + 1 frames with its last = the keys' value at L
  (where the game stops); a part's play settings point `_tag_ANMnnnn_<folder>` (x the event, y its value, z 1 once)
  for every event, none for a part looping from the match's start, renamed with the part, removed with it / with Stop
  animating, undo to the byte; material colour / effect gain keys and visibility keys written as the part's model.mta
  (the frames of the .omo; per frame the keys' values; visibility as its changes), read back by the editor's MTA reader
  and drawn by the viewport's batches at the frame; the per-part clock (a time exactly, an area / platform / hazard at
  its preview frame, another animation's end at its start + its length, once held at its end); trigger areas (a
  rectangle `_tag_AREnnnn`) and platforms (a collision made a link, a point `_tag_STPnnnn_<link>`), live; the checks
  (an event naming what the stage hasn't, waiting for a looping animation's end); the keys kept by the project notes;
- the donut block's values: the editor's falling platform defaults and curve are those of param/stage/
  MarioMaker_f_stdat.bin (the data folder's: skipped when it isn't there);
- U: a rigged part (Gaur Plain's, from $SM4SHEASYSTAGEEDITOR_RENDER_STAGES) skinned on the CPU: at rest as it is
  stored, at a frame each vertex at the sum of its bones' (world x inverse rest), weighted;
- in game (motion19_game_checks, with the executable; the project's build): the stage clone's collision file and parts
  as the editor wrote them, in Sm4shCloneTool's tests/stage_anim_test.py machine on the built cross_f.rpx: the part
  waiting 2 seconds starts at frame 120 and stops at its end, the one waiting for its end starts then, the one waiting
  for area 1 starts when a fighter touches it; the falling platform falls as the editor's falling_timeline says
  (stage_hazards_test.py's machine).
"""
import os

TORNADO_TAGS = ('_tag_TWV', '_tag_TWA', '_tag_TWB',   # (1.10) made by Hyrule's classes: checked in W
                '_tag_LGC')                         # (1.11) the logic: checked in Z (its own machine)
import shutil
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CT_TESTS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'sm4shclonetool', 'tests')

from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import events as EV  # noqa: E402
from sm4sheasystageeditor import formats as FM  # noqa: E402
from sm4sheasystageeditor import gimmicks as GM  # noqa: E402
from sm4sheasystageeditor import keyframes as KF  # noqa: E402
from sm4sheasystageeditor import render as RD  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402
import lvd as L  # noqa: E402

A, B, C = 'stc_Ring_neon_new_set', 'stc_o_BG_clouds_set', 'stc_b_shadow_gareki_set'


def anim_points(lv):
    return sorted((p.subname, p.x, p.y, p.z) for p in lv.points if GM.hazard('gpt', p) == GM.ANIM_SETTINGS)


def add_motion19(ed):
    """the project's stage clone's 1.9 animations (run_all's project checks): A once after 2 seconds (a move, a colour
    key), B looping from when a fighter touches area 1, C once when A ends; a trigger platform (collision 2) and a
    falling platform (collision 3); returns {what: part name}"""
    out = {}
    a = ed.animate_part(A, length=60)
    p = ed.doc.parts[a]
    ed.add_key(a, None, 'pos', 0, (0, 0, 0))
    ed.add_key(a, None, 'pos', 60, (0, 40, 0))
    t = KF.material_targets(p)[0][0]
    ed.add_key(a, t, 'final', 0, (1, 1, 1, 1))
    ed.add_key(a, t, 'final', 60, (1, 0.2, 0.2, 1))
    ed.set_animation(a, mode='once')
    ed.set_start(a, 'time', 2.0)
    b = ed.animate_part(B, length=90)
    ed.add_key(b, None, 'rot', 0, (0, 0, 0))
    ed.add_key(b, None, 'rot', 45, (0, 0, 20))
    ed.add_trigger_area(0, 60)
    ed.set_start(b, 'area', 1, preview=200)
    c = ed.animate_part(C, length=30)
    ed.add_key(c, None, 'scl', 0, (1, 1, 1))
    ed.add_key(c, None, 'scl', 30, (2, 2, 1))
    ed.set_animation(c, mode='once')
    ed.set_start(c, 'anim', ed.doc.parts[a].keys['number'])
    ed.make_platform('trigger', ('col', 2))
    ed.make_platform('falling', ('col', 3))
    out.update(a=a, b=b, c=c)
    return out


def donut_file(vparam):
    p = os.path.join(vparam or '', 'stage', 'MarioMaker_f_stdat.bin')
    return p if vparam and os.path.exists(p) else None


def motion19_checks(check, work, bf, vparam=None):
    wd = os.path.join(work, 'motion19')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    raw = doc.lvd.write()
    a = ed.animate_part(A, length=40)
    p = doc.parts[a]
    b0 = p.bones()[0].name
    ed.add_key(a, None, 'pos', 0, (0, 0, 0), 'linear')
    ed.add_key(a, None, 'pos', 40, (0, 30, 0), 'linear')
    ed.set_animation(a, mode='once')
    an = p.animation()
    last = FM.bone_worlds(p.bones(), an, an.frames - 1)[0]
    want = KF.worlds(p.keys, p.bones(), 40)[0]
    check('S Once accepted (Sm4shCloneTool 2.8 turns the loop off): %d frames written (L + 1), the last the keys\' value '
          'at L (where the game stops), not the first' % an.frames,
          (p.keys['mode'], an.frames, bool(np.abs(last - want).max() < 0.05)), ('once', 41, True))
    n = p.keys['number']
    check('S once from the match\'s start: its play settings point _tag_ANM%04d_%s (x 0, y 0, z 1)' % (n, a),
          anim_points(doc.lvd), [('_tag_ANM%04d_%s' % (n, a), 0.0, 0.0, 1.0)])
    got = []
    for ev, v in (('time', 2.5), ('area', 3), ('platform', 2), ('hazard', 10001), ('anim', 7)):
        ed.set_start(a, ev, v)
        got.append(anim_points(doc.lvd)[0][1:])
    check('S each event written where the executable reads it: x the event (1 time, 2 area, 3 platform, 4 hazard, 5 an '
          'animation\'s end), y its value', got, [(1.0, 2.5, 1.0), (2.0, 3.0, 1.0), (3.0, 2.0, 1.0),
                                                 (4.0, 10001.0, 1.0), (5.0, 7.0, 1.0)])
    ed.set_start(a, 'start', 0)
    ed.set_animation(a, mode='loop')
    check('S looping from the match\'s start (as every part plays): no point', anim_points(doc.lvd), [])
    ed.set_animation(a, mode='once')
    ed.set_start(a, 'time', 1.0)
    ed.rename_part(a, 'dyr_Neon')
    check('S renaming the part renames its point', [s for s, *_r in anim_points(doc.lvd)], ['_tag_ANM%04d_dyr_Neon' % n])
    a = 'dyr_Neon'
    p = doc.parts[a]
    # material and visibility keys
    tg = KF.material_targets(p)
    t = tg[0][0]
    ed.add_key(a, t, 'final', 0, (1, 1, 1, 1))
    ed.add_key(a, t, 'final', 20, (1, 0.5, 0, 1), 'linear')
    ed.add_key(a, t, 'eff', 10, (1, 1, 1, 0.25), 'step')
    mesh = KF.mesh_names(p)[0]
    ed.add_key(a, KF.VIS, mesh, 30, 0)
    import mta
    m = mta.read(p.files['model.mta'])
    mat = [x for x in m['mats'] if '%08X' % x['hash'] == t[4:]]
    vals = {pr['name']: pr['values'] for pr in mat[0]['props']} if mat else {}
    kf = [list(np.round(KF.value(p.keys, t, 'final', f), 4)) for f in (0, 10, 20, 40)]
    check('S material keys written as the part\'s model.mta: %d frames (the .omo\'s), its material (hash %s) with '
          'NU_finalColorGain and NU_effColorGain, each frame the keys\' value; visibility: %s hidden from frame 0 (its '
          'one key: held)' % (m['frames'], t[4:], mesh),
          (m['frames'], sorted(vals), [list(np.round(vals.get('NU_finalColorGain', [[0] * 4] * 41)[f], 4))
                                       for f in (0, 10, 20, 40)], [v['name'] for v in m['vis']],
           [list(k[:2]) for v in m['vis'] for k in v['keys']]),
          (41, ['NU_effColorGain', 'NU_finalColorGain'], kf, [mesh], [[0, 0]]))
    ed.add_key(a, KF.VIS, mesh, 0, 1)
    pm = RD.PartModel(p)
    bt = [b for b in pm.batches if b.anim is not None]
    check('S the viewport\'s batches play them: the colour gain x effect gain at frame 15 (green 0.625, blue 0.25: three '
          'quarters to the second key; alpha 0.25: the effect gain\'s step key at 10), the '
          'mesh shown to 29, hidden from 30', (bool(bt), [round(x, 3) for x in bt[0].at(15)[0]] if bt else None,
                                              [b.at(29)[3] for b in pm.batches if b.name == mesh][:1],
                                              [b.at(30)[3] for b in pm.batches if b.name == mesh][:1]),
          (True, [1.0, 0.625, 0.25, 0.25], [True], [False]))
    # the clock: a time, an event at its preview, another animation's end
    c = ed.animate_part(C, length=30)
    ed.add_key(c, None, 'pos', 0, (0, 0, 0))
    ed.set_start(c, 'anim', n)
    sc = EV.schedule(doc)
    check('S the per-part clock: a time of 1 s starts at 60; an animation waiting for its end starts at 60 + its length '
          '(40); before its start a part shows frame 0, after its end (once) its last frame',
          (sc.get(a), sc.get(c), EV.part_frame(doc, a, 30), EV.part_frame(doc, a, 80), EV.part_frame(doc, a, 400),
           EV.part_frame(doc, c, 110)), (60, 100, (0, False), (20, False), (340, False), (10, True)))
    ed.set_start(a, 'area', 1, preview=150)
    check('S an event the editor can\'t see starts at its preview frame (150); one waiting for a looping animation\'s '
          'end never does', (EV.schedule(doc).get(a), EV.schedule(doc).get(c)), (150, 190))
    ed.set_animation(a, mode='loop')
    check('S ... (a looping one: never)', EV.schedule(doc).get(c), None)
    ed.set_animation(a, mode='once')
    # triggers
    sel = ed.add_trigger_area(10, 50)
    e = doc.lvd.shapes[sel[1]]
    pl = ed.make_platform('trigger', ('col', 2))
    q = doc.lvd.points[pl[1]]
    check('S Add gimmick > Animation triggers: an area _tag_ARE0001_Area, a platform: collision 2 made a link, a point '
          '_tag_STP0001_<link>; both live (made on the stage clones by Sm4shCloneTool 2.8), the point not drawn',
          (e.subname, q.subname, doc.lvd.collisions[2].flags[L.FLAG_RIG], GM.status('shape', e)[0],
           GM.status('gpt', q)[0], GM.settings_point('gpt', q), GM.label('shape', e)),
          ('_tag_ARE0001_Area', '_tag_STP0001_' + doc.lvd.collisions[2].subname, 1, 'live', 'live', True,
           'Trigger area 1'))

    def warns():
        return sorted(i.text.split(':')[0] for i in ed.checks() if i.severity == 'warning' and 'never starts' in i.text)
    ed.set_start(a, 'area', 2)
    w1 = warns()
    ed.set_start(a, 'area', 1)
    check('S checks: an animation waiting for an area the stage hasn\'t (2): a warning; for area 1: none',
          (w1, warns()), (['Animation %d (dyr_Neon)' % n], []))
    back = KF.clean(KF.as_json(p.keys))
    check('S the keys as the project notes keep them (materials, visibility, start, number) read back the same',
          back == {k: v for k, v in p.keys.items() if k != 'mta'}, True)
    ed.stop_animating(c)
    ed.delete_part(a)
    check('S Stop animating / deleting a part removes its point', anim_points(doc.lvd), [])
    while ed.undo_stack:
        ed.undo()
    check('S undo of every step: the collision file byte for byte', doc.lvd.write() == raw, True)
    # the donut's values
    f = donut_file(vparam)
    if f:
        sys.path.insert(0, os.path.dirname(CT_TESTS))
        from sm4shclonetool import stage_gimmicks as SG
        got = SG.donut_from_stdat(open(f, 'rb').read())
        d = {fl: dv for fl, _a, dv, _t in GM.SETTINGS['falling platform']}
        check('S the falling platform\'s defaults and curve are Mario Maker\'s donut block\'s (its delay %g, top speed '
              '%g, acceleration %g, shake %g: param/stage/MarioMaker_f_stdat.bin values 27-33 as the game reads them)'
              % (got['delay'], got['topspeed'], got['accel'], got['shake']),
              (d['delay'], d['topspeed'], GM.DONUT_ACCEL, GM.DONUT_SHAKE, SG.DONUT == got),
              (got['delay'], got['topspeed'], got['accel'], got['shake'], True))
    else:
        check('S (skipped: no MarioMaker_f_stdat.bin in the data folder: the donut\'s values not compared)', True)
    skin_checks(check)


def skin_checks(check):
    """U. (1.9) rigged meshes skinned on the CPU (the stages of $SM4SHEASYSTAGEEDITOR_RENDER_STAGES)"""
    for folder in [x for x in os.environ.get('SM4SHEASYSTAGEEDITOR_RENDER_STAGES', '').split(os.pathsep)
                   if x and os.path.isdir(x)]:
        doc = ST.StageDoc.load(folder)
        for name, p in sorted(doc.parts.items()):
            if not (p.files.get('model.nud') and p.animation() is not None and p.bones()):
                continue
            skin = FM.nud_skin(p.files['model.nud'])
            if not skin:
                continue
            pm = RD.PartModel(p)
            bs = [b for b in pm.batches if b.skin is not None]
            rest = FM.bone_worlds(pm.bones)
            f = max(1, pm.anim.frames // 4)
            mats = pm.bone_matrices(f)
            b = bs[0]
            p0, _n = pm.skinned(b, rest)
            p1, _n = pm.skinned(b, mats)
            ids, w = b.skin
            one = np.nonzero(w[:, 0] > 0.999)[0][:50]
            ref = []
            for i in one:
                k = ids[i, 0]
                m = mats[k] @ np.linalg.inv(rest[k])
                ref.append(m[:3, :3] @ b.verts[i, :3] + m[:3, 3])
            err = float(np.abs(np.array(ref) - p1[one]).max()) if len(one) else 0.0
            check('U (1.9) %s (Gaur Plain): %d rigged polygons skinned: at rest as stored, at frame %d moved (up to %.1f '
                  'units), a vertex of one bone at its (world x inverse rest)' % (
                      name, len(bs), f, float(np.abs(p1 - b.verts[:, :3]).max())),
                  (float(np.abs(p0 - b.verts[:, :3]).max()) < 1e-3, float(np.abs(p1 - b.verts[:, :3]).max()) > 0.5,
                   err < 1e-3, len(one) > 0), (True, True, True, True))
            return
    check('U (skipped: no stage with rigged meshes in $SM4SHEASYSTAGEEDITOR_RENDER_STAGES)', True)


def motion19_game_checks(check, rpx, folder, names):
    """S in game: the build's stage clone in Sm4shCloneTool's stage_anim_test.py / stage_hazards_test.py machines"""
    sys.path.insert(0, CT_TESTS)
    import stage_anim_test as AT
    import stage_hazards_test as HT
    import stage_motion_test as MT
    from sm4shclonetool.rpx import Rpx
    from sm4shclonetool import exe as X
    from sm4shclonetool import stage_gimmicks as SG
    doc = ST.StageDoc.load(folder)
    lv = doc.lvd
    base, rec = X.find_marker(Rpx(rpx))
    kind = [s['kind'] for s in rec['registry']['stages'] if s['name'] == 'EditedField'][0]
    m = AT.machine(HT.M)(rpx)
    m.manager()
    frames = {k: doc.parts[n].animation().frames for k, n in names.items()}
    models = {k: m.anim_model(names[k], frames[k]) for k in names}
    shapes = [m.elem(e.subname, e.shape.type, e.shape.v) for e in lv.shapes]
    points = [m.elem(e.subname, e.type, (e.x, e.y, e.z)) for e in lv.points
              if not e.subname.startswith(TORNADO_TAGS)]   # (1.10) the tornado: v110_checks' machine
    st = m.lvd_stage(kind, shapes, points, models=list(models.values()))
    m.setup(st)
    P = m.elems(st, SG.POINTS)
    S = m.elems(st, SG.SHAPES)
    el = {k: next(v for s_, v in P.items() if s_.startswith('_tag_ANM') and s_.endswith('_' + names[k])) for k in names}
    seen = {}
    La = frames['a'] - 1                 # (once: L + 1 frames written)
    for f in range(1, 120 + La + 6):
        m.tick(st, list(models.values()))
        seen[f] = {k: (m.frame_of(models[k]), AT.state(m, el[k])) for k in names}
    check('S in game (the build\'s cross_f.rpx, EditedField kind 0x%X, Sm4shCloneTool 2.8 in unicorn): %s (once, after '
          '2 s) held at frame 0, started at the 120th frame, stopped at its last (%d); %s (once, at its end) started then'
          % (kind, names['a'], La, names['c']),
          (seen[119]['a'], seen[120]['a'], seen[120 + La]['a'], seen[120 + La + 5]['a'], seen[120 + La - 1]['c'][1],
           seen[120 + La]['c'][1]), ((0.0, 1), (0.0, 2), (float(La), 3), (float(La), 3), 1, 2))
    sb = AT.state(m, el['b'])
    gim = m.w(S['_tag_ARE0001_Area'] + SG.ST_OBJ)
    mod = [b for b in m.bos if b['bo'] == m.w(gim + 0xC)][0]['mod']
    arr = mod + 0x208
    m.mu.mem_write(arr, bytes(0x18))
    m.setw(arr + 4, AT.FIGHTER_ID)
    m.setw(mod + 0x200, arr)
    m.setw(mod + 0x1FC, 1)
    m.tick(st, list(models.values()))
    check('S in game: %s (looping, when a fighter touches area 1) waiting until one does (its area: a GconArea with '
          'its water off), then started' % names['b'], (sb, AT.state(m, el['b'])), (1, 2))
    # the falling platform: the donut's curve, as the editor's falling_timeline says
    hm = HT.M(rpx)
    hm.manager()
    fal = [e for e in lv.shapes if GM.hazard('shape', e) == 'falling platform'][0]
    link = GM.hazard_name(fal)
    col = [c for c in lv.collisions if c.flags[L.FLAG_RIG] and c.subname == link][0]
    rel = [(float(v[0]), float(v[1])) for v in col.verts]
    h = hm.ground(rel, (float(col.start[0]), float(col.start[1])))
    ln = hm.link(link, [h])
    shapes = [hm.elem(e.subname, e.shape.type, e.shape.v) for e in lv.shapes]
    points = [hm.elem(e.subname, e.type, (e.x, e.y, e.z)) for e in lv.points
              if not e.subname.startswith(TORNADO_TAGS)]   # (1.10) the tornado: v110_checks' machine
    st = hm.lvd_stage(kind, shapes, points, links=[ln])
    hm.setup(st)
    y0 = hm.fl(h + 8)
    vals = GM.settings_of(lv, 'shape', fal)
    tl = GM.falling_timeline(vals['delay'], vals['topspeed'], 400, y0)
    ys = []
    for f, _state, _y in tl:
        hm.call(hm.w(h + 0x48), hm.alloc(0x20), hm.w(h + 0x4C))
        hm.update(st)
        ys.append(hm.fl(h + 8))
    gone = next((i for i, x in enumerate(tl) if x[1] == 'gone'), len(tl))
    err = max(abs(ys[i] - tl[i][2]) for i in range(gone))
    check('S in game: the falling platform (delay %g, top speed %g: the donut\'s) stood on each frame: its ground where '
          'the editor\'s falling_timeline puts it every frame (%d frames to y -200; worst %.4f)'
          % (vals['delay'], vals['topspeed'], gone, err), err < 2e-3, True)
    del MT


def _gui(check, cmd, timeout, label):
    import subprocess
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           env=dict(os.environ, HOME=cmd[-1]))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('%s ran to its end (exit %d)%s' % (label, r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) > 3), (0, True))


def motion19_gui(check, work, data, exe):
    """S / T in the window (motion19_gui_test.py, under xvfb): a new project with Battlefield and the executable"""
    from sm4sheasystageeditor import project as PJ
    sw = os.path.join(work, 'motion19_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    project = os.path.join(sw, 'project')
    PJ.new_project(project, data, exe)
    _gui(check, [sys.executable, os.path.join(HERE, 'motion19_gui_test.py'), project, sw], 900,
         'S the window\'s 1.9 animation test')


def master_gui(check, work, project, data, exe):
    """T with run_all's project (a stage clone, its patched executable): master_gui_test.py, under xvfb"""
    sw = os.path.join(work, 'master_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    _gui(check, [sys.executable, os.path.join(HERE, 'master_gui_test.py'), project, data, exe, sw], 2400,
         'T the Master & packs test')


def placement_checks(check, work, bf, others):
    """V. (1.9) parts whose place only the stage's code knows (Smashville's guests: skinned models posed by a shared
    animation folder): flagged, hidden by default, said in the scene tree and the checks; none in the other stages"""
    from sm4sheasystageeditor import placement as PL
    from sm4sheasystageeditor import variants as VR          # (1.12) helpers / event overlays / joints: their own rows

    def placed(d):
        skip = set(VR.helpers(d)) | set(VR.overlays(d)) | set(VR.at_origin(d))
        return {n: why for n, why in PL.code_placed(d).items() if n not in skip}
    got = {os.path.basename(f.rstrip(os.sep)): placed(ST.StageDoc.load(f)) for f in [bf] + list(others)}
    check('V (1.9) the stages at hand (%s): no part whose place only the stage\'s code knows (every part drawn where its '
          'files put it)' % ', '.join(sorted(got)), {k: v for k, v in got.items() if v}, {})
    src = next((f for f in others if os.path.isdir(os.path.join(f, 'model', 'dys_spring_skin_set'))), None)
    if src is None:
        check('V (skipped: no stage with a skinned part in $SM4SHEASYSTAGEEDITOR_RENDER_STAGES)', True)
        return
    wd = os.path.join(work, 'placement')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    # a guest as Smashville has them: a skinned model with no animation of its own, the stage's shared animation folder
    shutil.copytree(os.path.join(src, 'model', 'dys_spring_skin_set'), os.path.join(folder, 'model',
                                                                                     'dys_GUEST_Test_set'))
    anim = os.path.join(src, 'animation', 'dys_spring_skin_set')
    os.makedirs(os.path.join(folder, 'animation', 'dys_common_set'))
    omo = [f for f in os.listdir(anim) if f.endswith('.omo')][0]
    shutil.copy(os.path.join(anim, omo), os.path.join(folder, 'animation', 'dys_common_set', 'dys_common_set_wait.omo'))
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    cp = PL.code_placed(doc)
    warn = [i.text for i in ed.checks() if i.severity == 'warning' and 'can\'t be resolved' in i.text]
    check('V a skinned part with no animation of its own on a stage with a shared animation folder (as Smashville\'s '
          'guests, dys_common_set): its place only the stage\'s code knows; hidden by default (both views draw the '
          'scene tree\'s visible parts), "stage code only" in the scene tree, a warning in the checks',
          (sorted(cp), 'dys_common_set' in cp.get('dys_GUEST_Test_set', ''), doc.scene.hidden('part:dys_GUEST_Test_set'),
           doc.scene.status(doc, 'part:dys_GUEST_Test_set')[0], len(warn)), (['dys_GUEST_Test_set'], True, True, 'code', 1))
    check('V ... the stage\'s own parts not hidden; the files written as they were read',
          ([n for n in doc.parts if doc.scene.hidden('part:' + n) and n != 'dys_GUEST_Test_set'],
           doc.to_files() == ST.StageDoc.load(folder).to_files()), ([], True))
    shutil.rmtree(wd)
