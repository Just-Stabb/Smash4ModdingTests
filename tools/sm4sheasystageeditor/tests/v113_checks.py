"""AN / LY / XD / MG / MS / RT / SE. (1.13) The editor's side of 1.13, run by run_all.py in its own process (no window):

- AN animated imports: a rigged, animated model written by the tests (model_writers.write_rig_*: glTF, FBX binary and
  ASCII, COLLADA Z-up; a skin on two joints, a node animated rigidly, two clips, one closed and one not) imported with
  a turn, a scale and a move: its bones, the clip's .omo read back with the clone tool's reader (the editor's) frame by
  frame against the file's own worlds, the same as Sm4shCloneTool's converter (anim_import.convert) on the part's
  skeleton, game-readable, Loop / Once (`_tag_ANM`), switching clips and undo, moving / turning / scaling it (the
  skin and the bones), refusing an uneven scale, its collision bound to its bones (following them: game_points),
  the preview's poses (render.PartModel), Sm4shCommand's reader on the .omo, the saved stage's files and the project's
  notes read back; which .omo the game plays of a folder (the code's words);
- LY the drawing settings (layer, light set, draw range, order, shadows) on a stage part and an imported one: at once,
  undo / redo, the far layer, saved and read back, the project's notes;
- XD 75m (the user's folder): the ten ladders at their traced places, Donkey Kong at his, the lifts moving as the code
  moves them (period, phases, hidden frame), nothing of its code's left at the origin; Duck Hunt / Game & Watch's
  still actors at the origin hidden;
- MG / MS / RT attaching, several selected moved / turned together, turns about x / y / z saved and read back;
- SE other/StageEdit's sets, the vanilla Omega folders' texture ids (no false error)."""
import os
import shutil
import struct
import subprocess
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from sm4sheasystageeditor import animimport as AN  # noqa: E402
from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import formats as FM  # noqa: E402
from sm4sheasystageeditor import keyframes as KF  # noqa: E402
from sm4sheasystageeditor import meshio  # noqa: E402
from sm4sheasystageeditor import modelbuild as MB  # noqa: E402
from sm4sheasystageeditor import render as RD  # noqa: E402
from sm4sheasystageeditor import scene as SC  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402
import model_writers as MW  # noqa: E402

IMP = ((10.0, 5.0, 0.0), (0.0, 0.0, 30.0), 2.0)
Z = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])     # y-up -> z-up (the COLLADA file's)


def ref_world(kind, clip, f, node):
    """the game's world of a node at frame f of a clip: the import's 4x4 x the file's world, its linear part / scale"""
    w = MW.rig_world(clip, f)[node]
    if kind == 'dae':
        w = Z @ w @ np.linalg.inv(Z)
        w = meshio.up_matrix('+Z') @ w
    g = FM.compose(*IMP) @ w
    g[:3, :3] /= IMP[2]
    return g


def import_rig(path, bf, clip='spin', loop=True, at=None, imp=IMP):
    doc = ST.StageDoc.load(bf)
    logs = []
    ed = E.Editor(doc, log=logs.append)
    opts = MB.ImportOptions('rig', scale=imp[2], rotate=imp[1], translate=imp[0], clip=clip, loop=loop)
    name = ed.import_model(meshio.load(path), opts, at=at)
    return doc, ed, name, logs


def omo_frames(data, bones):
    from omo import Omo
    o = Omo(data)
    return o, [FM.bone_worlds(bones, o, f) for f in range(o.frames)]


def an_checks(check, work, bf, s4c, run_omo_check):
    d = os.path.join(work, 'rig_models')
    paths = MW.write_rig_all(d)
    kinds = {'glb': 'glb', 'fbx_bin': 'fbx', 'fbx_ascii': 'fbx', 'dae': 'dae'}
    for key, path in paths.items():
        doc, ed, name, logs = import_rig(path, bf)
        p = doc.parts[name]
        bones = p.bones()
        names = [b.name for b in bones]
        worst = 0.0
        for clip in ('spin', 'wave'):
            ed.set_clip(name, clip, False)
            p = doc.parts[name]
            o, ws = omo_frames(p.anims[KF.omo_name(p)], bones)
            for f in range(o.frames):
                for node in ('Arm1', 'Arm2', 'Flag'):
                    worst = max(worst, float(np.abs(ws[f][names.index(node)] - ref_world(kinds[key], clip, f,
                                                                                            node)).max()))
        check('AN %s: imported as %s, a dyr_ part on its own skeleton (the part\'s root, then Rig, Arm1, Arm2, Flag: the '
              'file\'s moving nodes and their parents), its 2 clips (spin 61 frames closed, wave 41 not); every frame of '
              'both read back with the clone tool\'s .omo reader = the file\'s worlds through the import\'s turn, scale and '
              'move (worst %.4f, 16-bit tracks)' % (key, name, worst),
              (name, names[1:], {c: (v['frames'], v['closed']) for c, v in p.clipset['clips'].items()}, worst < 0.02),
              ('dyr_rig_set', ['Rig', 'Arm1', 'Arm2', 'Flag'], {'spin': (61, True), 'wave': (41, False)}, True))
        ok, why = KF.game_readable(p.anims[KF.omo_name(p)])
        check('AN %s: its .omo is what the game\'s reader takes (%s), the only .omo of its folder, named after it' % (
            key, why or 'header, node kinds, tracks'), (ok, sorted(p.anims)), (True, ['dyr_rig_set.omo']))
        mesh_binds = [(b, bo) for _o, _n, b, bo, _p in FM.nud_layout(FM.unpack(p.files['model.nud'])[0])]
        check('AN %s: its meshes: the still base unbound, the flag on its bone (bind 8), the bar skinned to Arm1 / Arm2 '
              '(bind 4, u8 weights)' % key, sorted(mesh_binds), sorted([(0, -1), (8, names.index('Flag')), (4, -1)]))
    # the clone tool's converter on the same file and skeleton
    doc, ed, name, logs = import_rig(paths['fbx_bin'], bf)
    p = doc.parts[name]
    from sm4shclonetool import anim_import as CAI
    sk = CAI.Skeleton(p.files['model.vbn'], label='the part')
    worst, n = 0.0, 0
    for clip in ('spin', 'wave'):
        res = CAI.convert(paths['fbx_bin'], sk, take=clip, scale=IMP[2])
        ed.set_clip(name, clip, False)
        mine = doc.parts[name].anims[KF.omo_name(doc.parts[name])]
        bones = p.bones()
        o1, w1 = omo_frames(mine, bones)
        o2, w2 = omo_frames(res.main, bones)
        n += o1.frames
        worst = max(worst, max(float(np.abs(a[k] - b[k]).max()) for a, b in zip(w1, w2) for k in range(len(bones))))
    check('AN the .omo = Sm4shCloneTool 2.0\'s FBX converter (anim_import.convert) run on the same file onto the part\'s '
          'skeleton, frame by frame (%d frames, worst %.5f)' % (n, worst), worst < 2e-3)
    # Loop / Once: the closed / open clip, the play settings point
    doc, ed, name, logs = import_rig(paths['glb'], bf, clip='wave', loop=False)
    p = doc.parts[name]
    pts = [e.subname for e in doc.lvd.points if e.subname.startswith('_tag_ANM')]
    from omo import Omo
    once_frames = Omo(p.anims[KF.omo_name(p)]).frames
    ed.set_clip(name, None, True)
    p = doc.parts[name]
    loop = Omo(p.anims[KF.omo_name(p)])
    bones = p.bones()
    same = np.abs(FM.bone_worlds(bones, loop, loop.frames - 1)[3] - FM.bone_worlds(bones, loop, 0)[3]).max() < 1e-3
    pts2 = [e.subname for e in doc.lvd.points if e.subname.startswith('_tag_ANM')]
    check('AN wave (its last frame isn\'t its first): Once writes its 41 frames and a `_tag_ANM` point (z 1: Sm4shCloneTool '
          '2.8 stops it at its end); Loop adds its first frame at its end (42: the game\'s loop of frame count - 1 shows '
          'every frame) and the point goes', (once_frames, len(pts), loop.frames, bool(same), len(pts2)),
          (41, 1, 42, True, 0))
    ed.set_clip(name, 'spin')
    p = doc.parts[name]
    sp = Omo(p.anims[KF.omo_name(p)]).frames
    ed.undo()
    check('AN switching to spin (closed: 61 frames, as it is) and undo (wave again)',
          (sp, doc.parts[name].clipset['clip']), (61, 'wave'))
    # the preview: poses at a few frames (render.PartModel), the skinned bar's far end
    doc, ed, name, logs = import_rig(paths['glb'], bf)
    p = doc.parts[name]
    pm = RD.PartModel(p)
    bar = [b for b in pm.batches if b.skin is not None][0]
    worst = 0.0
    rest_v = np.array([40.0, 8.0, -2.0, 1.0])
    for f in (0, 15, 30, 45):
        mats = pm.bone_matrices(f)
        pos = pm.skinned(bar, mats)[0].astype(np.float64)
        g = FM.compose(*IMP) @ (MW.rig_world('spin', f)['Arm2'] @ np.linalg.inv(MW.rig_world(None, 0)['Arm2'])) @ rest_v
        worst = max(worst, float(np.min(np.linalg.norm(pos - g[:3], axis=1))))
    check('AN the preview poses the part as the clip does: the skinned bar\'s far end where Arm2 carries it at frames 0, '
          '15, 30, 45 (worst %.4f)' % worst, worst < 0.05)
    # moving / turning / scaling it (its skeleton); an uneven scale refused
    m = FM.compose((15.0, 3.0, 0.0), (0.0, 0.0, 30.0), 1.5)
    v0 = _drawn(RD.PartModel(doc.parts[name]), 20)
    ed.transform_part(name, m)
    v1 = _drawn(RD.PartModel(doc.parts[name]), 20)
    err = float(np.abs(v0 @ m[:3, :3].T + m[:3, 3] - v1).max())
    refused = False
    try:
        ed.transform_part(name, np.diag([1.0, 2.0, 1.0, 1.0]))
    except E.EditError:
        refused = True
    check('AN moved, turned and scaled (x 1.5) by the editor: every vertex at frame 20 where the transform puts the old '
          'one (worst %.5f: its root bone, its bones\' positions and its clips\' position tracks, nothing re-quantized); '
          'an uneven scale refused' % err, (err < 0.02, refused), (True, True))
    # its collision bound to its bones
    doc, ed, name, logs = import_rig(paths['fbx_bin'], bf, clip='wave', at=(0.0, 30.0))
    cols = ed.collision_from_part(name)
    p = doc.parts[name]
    bound = {c.bone or '(root)': c.subname for c in cols if C_rigged(c)}
    flag = [c for c in cols if c.bone == 'Flag'][0]
    a, b = SC.game_points(flag, p, 0), SC.game_points(flag, p, 20)
    dy = b[0][1] - a[0][1]
    check('AN collision from it: cut at rest bone by bone, each outline bound to its bone (Arm1, Arm2, Flag: link %s) and '
          'under it in the scene tree, the still base not; the flag\'s follows its bone in game (scene.game_points: up '
          '%.3f at frame 20 = the clip\'s 5 x 20 / 40, x 2 (the import\'s scale) x cos 30 (its turn))' % (name, dy),
          (sorted(bound), set(bound.values()), round(dy, 2),
           all(doc.scene.parent('col:' + c.name) == 'part:' + name for c in cols)),
          (['Arm1', 'Arm2', 'Flag'], {name}, round(2.5 * 2 * np.cos(np.radians(30.0)), 2), True))
    # Sm4shCommand's reader
    if run_omo_check is not None:
        run_omo_check(p.files['model.vbn'], p.anims[KF.omo_name(p)], 'AN')
    # saved and read back, the project's notes
    out = os.path.join(work, 'rig_saved')
    if os.path.exists(out):
        shutil.rmtree(out)
    doc.save(out)
    back = ST.StageDoc.load(out)
    q = back.parts[name]
    files = sorted(os.listdir(os.path.join(out, 'model', name)))
    anims = sorted(os.listdir(os.path.join(out, 'animation', name)))
    import lvd as L
    lv = L.LVD()
    lv.read(open(os.path.join(out, doc.lvd_rel), 'rb').read())
    rig = [c for c in lv.collisions if c.subname == name]
    check('AN the saved stage: model/%s/ (model.nud, .nut, .vbn, .xmb), animation/%s/%s.omo only (the clip shown) = '
          'the part\'s, its 3 collisions bound in the collision file (rig flag, link, bones)' % (name, name, name),
          (files, anims, q.anims[KF.omo_name(q)] == p.anims[KF.omo_name(p)], len(rig),
           sorted(c.bone for c in rig)),
          (['model.nud', 'model.nut', 'model.vbn', 'model.xmb'], ['%s.omo' % name], True, 3, ['Arm1', 'Arm2', 'Flag']))
    js = AN.to_json(p.clipset)
    import json
    cs = AN.from_json(json.loads(json.dumps(js)))
    check('AN the project\'s notes keep its clips (JSON, base64): read back the same (clip, loop, every .omo)',
          (cs['clip'], cs['loop'], all(cs['clips'][k]['once'] == v['once'] and cs['clips'][k]['loop'] == v['loop']
                                       for k, v in p.clipset['clips'].items())), (p.clipset['clip'], p.clipset['loop'],
                                                                                   True))
    shutil.rmtree(out)
    shutil.rmtree(d)


def C_rigged(c):
    from sm4sheasystageeditor import collision as C
    return C.rigged(c)


def _drawn(pm, frame):
    mats = pm.bone_matrices(frame)
    out = []
    for b in pm.batches:
        if b.skin is not None:
            out.append(pm.skinned(b, mats)[0].astype(np.float64))
        elif 0 <= b.bone < len(mats):
            m = mats[b.bone]
            out.append(b.verts[:, :3].astype(np.float64) @ m[:3, :3].T + m[:3, 3])
        else:
            out.append(b.verts[:, :3].astype(np.float64))
    return np.concatenate(out)


def game_rule_checks(check, exe):
    """the generic stage plays motion 0 of a folder's animation set: the code's words"""
    names = ['dyr_Halberd_set.omo', 'dyr_Halberd_loop.omo']
    check('AN the game\'s choice of a folder\'s .omo: the smallest CRC-32 (start 0, inverted) of the name up to its first '
          '"." (Halberd\'s dyr_Halberd_set: dyr_Halberd_loop.omo, not the one named after the folder)',
          AN.game_choice(names), min(names, key=lambda n: zlib.crc32(n.split('.')[0].encode(), 0xFFFFFFFF)))
    if not exe:
        check('AN the words of the game\'s choice (skipped: no executable)', True)
        return
    from sm4shclonetool.rpx import Rpx
    mem = Rpx(exe).memory()

    def u32(a):
        for base, d in mem.items():
            if base <= a < base + len(d):
                return struct.unpack('>I', bytes(d[a - base:a - base + 4]))[0]
        raise KeyError(hex(a))

    def bl(a):
        w = u32(a)
        off = w & 0x03FFFFFC
        return a + (off - 0x04000000 if off & 0x02000000 else off)
    words = {
        'the player plays motion 0 (li r4, 0; bl 0x0330A590)': (u32(0x03158AC4), bl(0x03158AC8)),
        'motion n = the set\'s n-th entry (bl 0x033277E4)': bl(0x0330A5B0),
        'the key: the name\'s CRC-32 from 0 (li r10, 0), the table 0x101992C0': (u32(0x03326CCC), u32(0x101992C4)),
        'its first "." cut (the string at 0x10193470)': u32(0x10193470) >> 16,
        'the set\'s tree: unsigned keys (cmplw at 0x03329754)': u32(0x03329754)}
    check('AN the game\'s choice in its code (v288): %s' % '; '.join(words),
          list(words.values()), [(0x38800000, 0x0330A590), 0x033277E4, (0x39400000, 0x77073096), 0x2E00, 0x7C0B6040])


def ly_checks(check, work, bf, data):
    from sm4sheasystageeditor import variants as VR
    from sm4sheasystageeditor import project as PJ
    doc = ST.StageDoc.load(bf)
    ed = E.Editor(doc, log=lambda *a: None)
    n = 'stc_c_Ring_set'
    before = doc.parts[n].files['model.xmb']
    ed.set_layer(n, layer=2)
    p = doc.parts[n]
    far_now = n in VR.far_parts(doc)
    vals = (p.draw_range, p.lightset, p.layer_set)
    ed.undo()
    undone = (doc.parts[n].files['model.xmb'] == before, n in VR.far_parts(doc))
    ed.redo()
    check('LY a stage part (Battlefield\'s ring) put on the far background layer: its model.xmb (draw range 2, the layer\'s '
          'light set) and the far layer at once (1.12 kept the stage\'s own near parts on the stage pass), undo / redo',
          (vals[0], vals[2], far_now, undone, n in VR.far_parts(doc)), (2, True, True, (True, False), True))
    for key, val in (('lightset', 7), ('draw_range', 1), ('order', 3), ('shadow', True)):
        ed.set_layer(n, **{key: val})
    p = doc.parts[n]
    got = (p.lightset, p.draw_range, p.drawing_order, p.shadow_caster)
    out = os.path.join(work, 'ly_saved')
    if os.path.exists(out):
        shutil.rmtree(out)
    doc.save(out)
    import xmb as XMB
    back = {k: v for k, v in XMB.parse(open(os.path.join(out, 'model', n, 'model.xmb'), 'rb').read())}
    check('LY each drawing field on its own (light set 7, draw range 1, order 3, shadows on): the part at once, the saved '
          'model.xmb read back with the xmb reader', (got, back['lightset']['number'], back['draw_range']['number'],
                                                       back['drawing_order']['number'], back['shadow']['caster']),
          ((7, 1, 3, 1), '7', '1', '3', '1'))
    shutil.rmtree(out)
    # the project: saved as a clone, its notes, reopened
    pd = os.path.join(work, 'ly_project')
    if os.path.exists(pd):
        shutil.rmtree(pd)
    proj = PJ.new_project(pd, data, None)
    proj.log = lambda *a: None
    d2 = proj.open_vanilla('BattleField_f')
    e2 = E.Editor(d2, log=lambda *a: None)
    e2.set_layer(n, layer=2)
    proj.save_as_clone(d2, 'LayerField', 'Layer Field', 2, None, False)
    side = proj.side()['stages']['melee/LayerField']
    d3 = proj.open_clone('LayerField')
    q = d3.parts[n]
    check('LY saved as a stage clone and reopened: the project\'s notes list it ("layered"), its model.xmb in the clone\'s '
          'folder, and it is on the far layer again', (side.get('layered'), q.draw_range, q.layer_set,
                                                       n in VR.far_parts(d3)), ([n], 2, True, True))
    shutil.rmtree(pd)


def xd_checks(check, vstages):
    from sm4sheasystageeditor import pairs as PR
    from sm4sheasystageeditor import placement as PL
    f = os.path.join(vstages or '', 'melee', 'XDonkey')
    if not os.path.isdir(f):
        check('XD (skipped: no 75m folder in $SM4SHEASYSTAGEEDITOR_VANILLA_STAGES)', True)
        return
    doc = ST.StageDoc.load(f)
    ok = []
    for n, (x, y, _w, _h) in PR.XDONKEY_LADDERS.items():
        lo, hi = RD.PartModel(doc.parts[n]).bounds(0)
        ok.append(abs((lo[0] + hi[0]) / 2 - x) < 0.01 and abs(lo[1] - y) < 0.01)
    check('XD 75m\'s ten ladder models where its code puts them (their records at 0x0256A630: x, the foot\'s y), not '
          'stacked at the origin', ok, [True] * 10)
    lo, hi = RD.PartModel(doc.parts['stc_StgDonkey_DonkeyKong_set']).bounds(0)
    check('XD Donkey Kong at his place (-91.5, 152, -9: the stage\'s table 0x02569104 -> +0x12A8, set at 0x02569A30): on '
          'the top-left girder', [round(float(v), 1) for v in ((lo[0] + hi[0]) / 2, lo[1], lo[2])], [-91.5, 152.0, -9.0])
    lifts = doc.parts['stc_StgDonkey_Elevator_set'].stage_pose['lifts']
    pm = RD.PartModel(doc.parts['stc_StgDonkey_Elevator_set'])
    n0, n1 = len(RD.instance_mats(pm, 0)), len(RD.instance_mats(pm, 1))
    ys = [p[1] if p else None for p in lifts.at(0)]
    per = (lifts.period(0), lifts.period(3))
    a, b = lifts.at(100)[1], lifts.at(110)[1]
    c, d = lifts.at(100)[4], lifts.at(110)[4]
    check('XD the lifts as its code moves them: 6 (A-C on the rail at x -91.507 climbing, D-F at -11.507 going down), '
          'first placed at the rails\' foot / top + phase x 151.5 (%s), 0.3 a frame (the stdat\'s, 0.2 the code\'s '
          'default), hidden the frame one passes its rail\'s end (6 drawn at frame 0, 4 at frame 1: A and F start at '
          'their end), a period of %d frames' % (ys, per[0]),
          (len(ys), [round(v, 1) for v in ys], n0, n1, round(b[1] - a[1], 2), round(d[1] - c[1], 2), per[0] == per[1],
           505 <= per[0] <= 507),
          (6, [147.5, 46.5, 97.0, 97.0, 46.5, -4.0], 6, 4, 3.0, -3.0, True, True))
    cp = PL.code_placed(doc)
    at0 = []
    for n, p in doc.parts.items():
        if n in cp or not p.files.get('model.nud'):
            continue
        lo, hi = RD.PartModel(p).bounds(0)
        if np.isfinite(lo).all() and abs((lo[0] + hi[0]) / 2) < 3 and abs(lo[1]) < 1 and (hi - lo).max() < 80:
            at0.append(n)
    check('XD nothing of 75m\'s code drawn at the origin: the fire, the score digits and the 800 hidden (their code not '
          'traced: "placed by the stage\'s code" in the scene tree)',
          (at0, sorted(n for n in cp)), ([], ['dyr_StgDonkey_Fireball_set', 'stc_StgDonkey_Score_800_set',
                                              'stc_StgDonkey_Suuji_set']))
    for st, want in (('DuckHunt', ('stc_duck_A_set', 'stc_score_set')),
                     ('Gw3', ('stc__OIL_MAN_set', 'stc__HELMET_TOOL_DriverN_set'))):
        g = os.path.join(vstages, 'melee', st)
        if not os.path.isdir(g):
            check('XD %s (skipped: not in the vanilla stages)' % st, True)
            continue
        d2 = ST.StageDoc.load(g)
        cp = PL.code_placed(d2)
        hid = set(d2.scene.data['hidden'])
        check('XD %s: its still actors at the origin (%s) placed by its code, hidden by default' % (st, ', '.join(want)),
              [n in cp and 'part:' + n in hid for n in want], [True, True])


def mg_ms_rt_checks(check, work, bf):
    doc = ST.StageDoc.load(bf)
    ed = E.Editor(doc, log=lambda *a: None)
    part = 'stc_c_Ring_set'
    ci = 0
    c = doc.lvd.collisions[ci]
    nid = 'col:' + c.name
    w0 = [tuple(v) for v in SC.col_world(c)]
    bone = ed.attach([nid], part)
    m = np.eye(4)
    m[0, 3], m[1, 3] = 7.0, -3.0
    ed.select(('part', part))
    ed.nudge_selection(7.0, -3.0)
    c = doc.lvd.collisions[ci]
    moved = all(abs(a[0] + 7 - b[0]) < 1e-6 and abs(a[1] - 3 - b[1]) < 1e-6 for a, b in zip(w0, SC.col_world(c)))
    ed.undo()
    back = [tuple(v) for v in SC.col_world(doc.lvd.collisions[ci])] == w0
    check('MG a collision attached to a still model (Battlefield\'s ring): under it in the scene tree ("baked": an '
          'editor-time link, written where it is), moved with it by W / A / S / D (one undo step)',
          (bone, doc.scene.status(doc, nid)[0], moved, back), (False, 'baked', True, True))
    ed.detach([nid])
    check('MG detached: back at the top level, where it is', doc.scene.parent(nid), None)
    # several selected: moved / turned together
    n2 = 'col:' + doc.lvd.collisions[1].name
    ed.select(('part', part), [nid, n2, 'spawn:0'])
    pts0 = {n: ed.node_points(n) for n in (nid, n2, 'spawn:0')}
    ed.rotate_selection(90.0)
    cen = ed.selection_centre([('part:' + part), nid, n2, 'spawn:0'])
    ok = True
    r = np.array([[0.0, -1.0], [1.0, 0.0]])
    c0 = None
    for n in (nid, n2, 'spawn:0'):
        a, b = np.array(pts0[n])[:, :2], np.array(ed.node_points(n))[:, :2]
        if c0 is None:
            c0 = cen[:2]
        ok &= bool(np.allclose((a - c0) @ r.T + c0, b, atol=1e-3))
    check('MS a model, two collisions and a spawn selected: Q turns them together about their shared middle (90 '
          'degrees), one undo step', (ok, ed.undo_label()), (True, 'turn the selection'))
    # rotation about x / y / z: saved and read back (the vertices turned the right-handed way, as the game draws them)
    res = []
    for axis, deg in (('x', 90.0), ('y', 90.0), ('z', 90.0)):
        d3 = ST.StageDoc.load(bf)
        e3 = E.Editor(d3, log=lambda *a: None)
        rot = {'x': (deg, 0, 0), 'y': (0, deg, 0), 'z': (0, 0, deg)}[axis]
        lo, hi = RD.PartModel(d3.parts[part]).bounds(0)
        cc = (lo + hi) / 2
        t, ti = np.eye(4), np.eye(4)
        t[:3, 3], ti[:3, 3] = cc, -cc
        m = t @ FM.rot_xyz(rot) @ ti
        v0 = RD.PartModel(d3.parts[part]).batches[0].verts[:3, :3].astype(np.float64)
        e3.transform_part(part, m, with_collision=False)
        out = os.path.join(work, 'rot_%s' % axis)
        if os.path.exists(out):
            shutil.rmtree(out)
        d3.save(out)
        b4 = ST.StageDoc.load(out)
        v1 = RD.PartModel(b4.parts[part]).batches[0].verts[:3, :3].astype(np.float64)
        want = v0 @ m[:3, :3].T + m[:3, 3]
        res.append(float(np.abs(v1 - want).max()) < 1e-2)
        shutil.rmtree(out)
    check('RT a model turned 90 degrees about x, y and z (right-handed: x tips its top towards you, +z; y turns +x away '
          'from you; z counter-clockwise), saved and read back: its vertices where the turn puts them', res,
          [True, True, True])


def spring_checks(check, work, bf, data):
    """MG an imported spring model with a spring gimmick attached: moved, turned, saved as a stage clone (built),
    reopened: the built collision file's spring at the model's new place"""
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import project as PJ
    pd = os.path.join(work, 'spring_project')
    if os.path.exists(pd):
        shutil.rmtree(pd)
    proj = PJ.new_project(pd, data, None)
    proj.log = lambda *a: None
    doc = proj.open_vanilla('BattleField_f')
    ed = E.Editor(doc, log=lambda *a: None)
    obj = os.path.join(work, 'spring.obj')
    with open(obj, 'w') as f:
        vs = [(x, y, z) for x in (-6, 6) for y in (0, 8) for z in (-6, 6)]
        f.write(''.join('v %g %g %g\n' % v for v in vs))
        for a, b, c, d in [(1, 2, 4, 3), (5, 7, 8, 6), (1, 5, 6, 2), (3, 4, 8, 7), (1, 3, 7, 5), (2, 6, 8, 4)]:
            f.write('f %d %d %d\nf %d %d %d\n' % (a, b, c, a, c, d))
    name = ed.import_model(meshio.load(obj), MB.ImportOptions('spring_model'), at=(40.0, 4.0))
    k, i = ed.add_gimmick('spring', 40.0, 8.0)
    e = ed.items(k)[i]
    nid = '%s:%d' % (k, i)
    ed.attach([nid], name)
    c0 = GM.center(k, e)
    m = FM.compose((-60.0, 10.0, 0.0), (0, 0, 0), 1.0)
    ed.transform_part(name, m)
    ed.select(('part', name))
    ed.rotate_selection(90.0)
    lo, hi = RD.PartModel(doc.parts[name]).bounds(0)
    mid = (lo + hi) / 2
    e = ed.items(k)[i]
    c1 = GM.center(k, e)
    # the turn is about the model's middle: the spring, 4 above it, goes 4 to its left
    want = (round(float(mid[0]) - 4.0, 2), round(float(mid[1]), 2))
    proj.save_as_clone(doc, 'SpringField', 'Spring Field', 2, None, False)
    import lvd as L
    lv = GM.LVD()
    lv.read(open(os.path.join(proj.clone_folder('SpringField'), 'param', 'SpringField00.lvd'), 'rb').read())
    built = [GM.center('shape', s) for s in lv.shapes if GM.hazard('shape', s) == 'spring']
    d2 = proj.open_clone('SpringField')
    up = d2.scene.parent(nid)
    check('MG a spring gimmick attached to an imported spring model: moved with it (by -60, +10), turned with it (Q, '
          '90 degrees about the model\'s middle), saved as a stage clone (Sm4shCloneTool\'s build): the built collision '
          'file\'s spring at the model\'s new place (%s), still under the model when reopened' % (want,),
          (tuple(round(v, 2) for v in c0), tuple(round(v, 2) for v in c1), [tuple(round(v, 2) for v in b)
                                                                          for b in built], up),
          ((40.0, 8.0 + 0.0), want, [want], 'part:' + name))
    d3 = proj.open_clone('SpringField')
    e3 = E.Editor(d3, log=lambda *a: None)
    n_before = sum(1 for s in d3.lvd.shapes if GM.hazard('shape', s) == 'spring')
    e3.delete_part(name, with_attached=True)
    n_after = sum(1 for s in d3.lvd.shapes if GM.hazard('shape', s) == 'spring')
    check('MG deleting the model with what is attached to it (asked in the window): the spring goes too (and its power '
          'point)', (n_before, n_after, any(p.subname[:8] == '_tag_SPR' for p in d3.lvd.points)), (1, 0, False))
    shutil.rmtree(pd)


def se_checks(check, vstages):
    g = os.path.join(vstages or '', 'other', 'StageEdit')
    if os.path.isdir(g):
        doc = ST.StageDoc.load(g)
        ed = E.Editor(doc, log=lambda *a: None)
        n1 = len(doc.parts)
        ed.set_stage_set('s03')
        roots = sorted({p.root for p in doc.parts.values()})
        files = doc.to_files()
        disk = sum(len(fs) for _r, _d, fs in os.walk(g))
        check('SE other/StageEdit\'s sets: s01 - s05 found, one set\'s models with the shared common/ shown (s01: %d parts), '
              'View > Layout picks another (s03: its own and common/), every file of every set written back' % n1,
              (doc.sets, n1 > 0, roots, len(files), all(files[r] == open(os.path.join(g, *r.split('/')), 'rb').read()
                                                        for r in files if not r.lower().endswith('.lvd'))),
              (['s01', 's02', 's03', 's04', 's05'], True, ['common/', 's03/'], disk, True))
    else:
        check('SE (skipped: no other/StageEdit folder)', True)
    errs = []
    for st in ('XHalberd', 'XPalutena', 'XStadium'):
        f = os.path.join(vstages or '', 'end', st)
        if os.path.isdir(f):
            doc = ST.StageDoc.load(f)
            ed = E.Editor(doc, log=lambda *a: None)
            errs += [i.text for i in ed.checks() if 'texture id' in i.text]
    check('SE the Omega forms\' texture ids shared by different pictures in the game\'s own files are no error (each '
          'folder\'s models take their own model.nut\'s); a copied / imported picture still is', errs, [])


def omo_checker(check, work, s4c):
    """Sm4shCommand's own .omo reader (tests/sm4shcommand_omo.cs, as keyframe_checks runs it) on a part's model.vbn and
    .omo, frame by frame against the editor's reader; None without a built Sm4shCommand"""
    if not s4c or not os.path.isdir(s4c) or not shutil.which('mono') or not shutil.which('dotnet'):
        return None
    from keyframe_checks import CSC, MONO

    def run(vbn, data, tag):
        d = os.path.join(work, 'omo_check_113')
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'model.vbn'), 'wb').write(vbn)
        open(os.path.join(d, 'anim.omo'), 'wb').write(data)
        exe = os.path.join(work, 'OmoCheck113.exe')
        refs = ['-r:' + os.path.join(s4c, 'SM4SHCommand.exe')] + ['-r:%s/%s' % (MONO, x) for x in (
            'mscorlib.dll', 'System.dll', 'System.Core.dll')]
        r = subprocess.run(['dotnet', CSC, '-nologo', '-nowarn:1701,1702', '-out:' + exe, '-nostdlib'] + refs +
                           [os.path.join(HERE, 'sm4shcommand_omo.cs')], capture_output=True, text=True)
        if not check('%s sm4shcommand_omo.cs builds against Sm4shCommand' % tag, r.returncode, 0):
            print(r.stdout[-1500:], r.stderr[-1500:])
            return
        run_dir = os.path.join(work, 'sm4shcommand_run_113')
        os.makedirs(run_dir, exist_ok=True)
        for f in os.listdir(s4c):
            if f.endswith(('.exe', '.dll')):
                shutil.copyfile(os.path.join(s4c, f), os.path.join(run_dir, f))
        shutil.copyfile(exe, os.path.join(run_dir, 'OmoCheck.exe'))
        r = subprocess.run(['mono', os.path.join(run_dir, 'OmoCheck.exe'), os.path.join(d, 'model.vbn'),
                            os.path.join(d, 'anim.omo')], capture_output=True, text=True)
        from omo import Omo
        an = Omo(data)
        bones = FM.vbn_read(vbn)
        lines = r.stdout.splitlines()
        worst, n = 0.0, 0
        for ln in lines[1:]:
            bits = ln.split()
            f, bi = int(bits[1]), int(bits[3])
            m = np.array([float(x) for x in bits[4:16]]).reshape(3, 4)
            w = FM.bone_worlds(bones, an, f)[bi][:3, :4]
            worst = max(worst, float(np.abs(m - w).max()))
            n += 1
        check('%s Sm4shCommand\'s own reader (its Hitbox Viewer\'s Skeleton and Omo) reads the imported clip\'s .omo frame '
              'by frame as the editor does (%s; %d frames x bones, the matrices within %.5f)' % (
                  tag, lines[0] if lines else r.stderr[-200:], n, worst),
              (r.returncode, n, worst < 1e-3), (0, an.frames * len(bones), True))
        shutil.rmtree(d, ignore_errors=True)
    return run


def main():
    """python3 -I v113_checks.py WORK BATTLEFIELD DATA [VANILLA.rpx] [SM4SHCOMMAND_RUN] [VANILLA_STAGES]"""
    args = sys.argv[1:] + [''] * 6
    work, bf, data, exe, s4c, vst = args[:6]
    res = []

    def check(what, got, want=True):
        ok = got == want
        res.append(ok)
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)), flush=True)
        return ok
    os.makedirs(work, exist_ok=True)
    v113_checks(check, work, bf, data, exe or None, s4c or None, vst or None, omo_checker(check, work, s4c or None))
    print('%d checks, %d failed' % (len(res), res.count(False)))
    return 0 if all(res) else 1


def v113_checks(check, work, bf, data, exe, s4c, vstages, run_omo_check=None):
    w = os.path.join(work, 'v113')
    os.makedirs(w, exist_ok=True)
    an_checks(check, w, bf, s4c, run_omo_check)
    game_rule_checks(check, exe)
    ly_checks(check, w, bf, data)
    xd_checks(check, vstages)
    mg_ms_rt_checks(check, w, bf)
    spring_checks(check, w, bf, data)
    se_checks(check, vstages)
    shutil.rmtree(w, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
