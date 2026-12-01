"""N. (1.5) Keyframes on your own parts (keyframes.py, Editor.animate_part / add_key / ...), called by run_all.py:

- easing: each curve's values at a quarter, a half and three quarters; a segment's value; Loop joining the last key to
  the first, Ping-pong / no loop holding the ends; step holding;
- an imported model (no skeleton of its own on its meshes) made animatable: its folder dyr_, a one-bone skeleton at
  the pivot, its meshes on that bone (bind 8, as the game's animated parts: Kongo Jungle 64's platforms), drawn where
  it was, its collision under it bound (moves in game); Sm4shCommand's loaders open the part;
- key editing: add (a channel / all three, the value there now), set a value / an axis / the easing, move (whole frames,
  kept inside the length), delete, copy / paste, the length (keys past it dropped), the play mode ((1.9) once
  accepted), every edit one undo step, all undone = the stage's files byte for byte as before, all redone = after;
- the .omo written: what the game's reader takes (header 1.3, node layout, track types), frame count L + 1 (last =
  first: the game's loop is frame count - 1), ping-pong 2L + 1 (there and back); read back frame by frame with the
  editor's reader (omo.py + the skeleton) against the keys themselves, and with Sm4shCommand's own reader (its Hitbox
  Viewer's Skeleton / Omo, Smash Forge's layout);
- in game (with the executable): a new stage clone with the keyed platform and its bound collision built; the clone's
  files (the part's folder, its .omo, the bound collision); Sm4shCloneTool 2.5's stage motion in unicorn on the build
  (the generic update, the patch, the ground manager: motion_checks' machine) puts the collision where the editor's
  preview does (scene.game_points) and where the keys say (the keys' own bone matrix), every few frames over two
  loops, the joint's matrix being the written .omo's at the game's frame;
- saved and opened again: the keys, the .omo and where the parts came from back; a key changed and saved again; an
  older project (no keys in its notes: 1.4) and one with no notes at all (1.2) still open, their .omo playing as it is.
"""
import json
import math
import os
import shutil
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import formats as FM  # noqa: E402
from sm4sheasystageeditor import keyframes as KF  # noqa: E402
from sm4sheasystageeditor import meshio  # noqa: E402
from sm4sheasystageeditor import modelbuild as MB  # noqa: E402
from sm4sheasystageeditor import render as RD  # noqa: E402
from sm4sheasystageeditor import scene as SC  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402
from sm4sheasystageeditor import timing  # noqa: E402

KEYS = [  # the platform's animation: up and right with an ease, a turn, a squash; a step key
    ('pos', 0, (0, 0, 0), 'inout'), ('pos', 60, (40, 25, 0), 'out'), ('pos', 90, (10, 30, 0), 'linear'),
    ('rot', 0, (0, 0, 0), 'linear'), ('rot', 60, (0, 0, 35), 'in'), ('rot', 100, (0, 0, -20), 'step'),
    ('scl', 0, (1, 1, 1), 'linear'), ('scl', 45, (1.5, 0.75, 1), 'inout')]


def near(a, b, tol):
    return float(np.abs(np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)).max()) <= tol


def keyed_platform(ed, models, log=print):
    """an imported island on Battlefield, its collision under it, animated with KEYS: (part, [collision names])"""
    sc = meshio.load(os.path.join(models, 'scene.obj'))
    n = ed.import_model(sc, MB.ImportOptions('lift', 'auto', 0, 1.0, (0, 0, 0), (0, 60, 0)))
    ed.collision_from_part(n)
    cols = [c.name for c in ed.doc.lvd.collisions[-3:]]
    ed.set_parent(['col:' + c for c in cols], 'part:' + n)
    n = ed.animate_part(n)
    for ch, f, v, e in KEYS:
        ed.add_key(n, None, ch, f, v, e)
    return n, cols


def easing_checks(check):
    got = [round(KF.ease(e, t), 6) for e in KF.EASES for t in (0.25, 0.5, 0.75)]
    want = [0.25, 0.5, 0.75, 0.0625, 0.25, 0.5625, 0.4375, 0.75, 0.9375, 0.125, 0.5, 0.875, 0.0, 0.0, 0.0]
    check('N easing at a quarter, half, three quarters: linear t, in t^2, out 1 - (1 - t)^2, in-out (doubled t^2 to '
          'the middle, mirrored), step 0 (held)', got, want)
    a = KF.new(100, 'loop')
    KF.put(a, 'b', 'pos', 20, (0, 0, 0), 'in')
    KF.put(a, 'b', 'pos', 60, (40, -8, 4), 'step')
    KF.put(a, 'b', 'pos', 80, (10, 10, 10), 'out')
    vals = [list(np.round(KF.value(a, 'b', 'pos', f), 4)) for f in (40, 59, 70, 90, 10, 0, 100)]
    # 40: in at a half (0.25); 59, 70: held (step); 90 / 10 / 0: the loop's join 80 -> 20 + 100 (out, 40 frames)
    j = [KF.ease('out', t) for t in (10 / 40, 30 / 40, 20 / 40)]
    want = [[10.0, -2.0, 1.0], [0.0, 0.0, 0.0], [40.0, -8.0, 4.0], [round(10 - 10 * j[0], 4)] * 3,
            [round(10 - 10 * j[1], 4)] * 3, [round(10 - 10 * j[2], 4)] * 3, [round(10 - 10 * j[2], 4)] * 3]
    want[1] = [round(40 * KF.ease('in', 39 / 40), 4), round(-8 * KF.ease('in', 39 / 40), 4),
               round(4 * KF.ease('in', 39 / 40), 4)]
    check('N a segment\'s value (ease in at its middle), a step key held to the next key, Loop joining the last key to '
          'the first one length later (eased as the last key says; frame 0 and the length the same)', vals, want)
    a['mode'] = 'pingpong'
    check('N Ping-pong (and no loop): the first / last key held before / after them',
          [list(KF.value(a, 'b', 'pos', f)) for f in (5, 95)], [[0.0, 0.0, 0.0], [10.0, 10.0, 10.0]])


def skeleton_checks(check, doc, ed, name, before_files, s4c_fn, work):
    p = doc.parts[name]
    bones = p.bones()
    binds = KF.mesh_binds(p)
    piv = p.keys['pivot']
    check('N an imported model animated: its folder %s (a dyr_ folder, as the game\'s animated parts), a one-bone '
          'skeleton with the bone at the pivot (the model\'s middle, %s), every mesh on it (bind 8, bone 0: Kongo '
          'Jungle 64\'s platforms\' layout)' % (name, ', '.join('%.1f' % v for v in piv)),
          (name.startswith('dyr_'), len(bones), [round(v, 3) for v in bones[0].pos], sorted({(b, bo) for _i, b, bo in
                                                                                         binds})),
          (True, 1, [round(v, 3) for v in piv], [(8, 0)]))
    old = ST.Part('x', before_files)
    lo0, hi0 = RD.PartModel(old).bounds(0)
    lo1, hi1 = RD.PartModel(p).bounds(0)
    check('N ... drawn where it was (its vertices in the bone\'s space now; the model\'s bounds at rest the same)',
          (near(lo0, lo1, 1e-3), near(hi0, hi1, 1e-3)), (True, True))
    if s4c_fn:
        d = os.path.join(work, 'keyed_part', name)
        os.makedirs(d, exist_ok=True)
        for f, b in p.files.items():
            open(os.path.join(d, f), 'wb').write(b)
        s4c_fn([d], 'keyed')
        shutil.rmtree(os.path.dirname(d))


def edit_checks(check, doc, ed, name):
    p = doc.parts[name]
    a = p.keys
    b = p.bones()[0].name
    n0 = len(ed.undo_stack)
    snap0 = doc.to_files()
    ed.add_key(name, None, 'all', 30)
    v30 = [KF.value(a, b, ch, 30).tolist() for ch in KF.CHANNELS]
    check('N add a key on all three channels at frame 30: the value there now (the motion doesn\'t change)',
          ([any(k[0] == 30 for k in KF.keys(p.keys, b, ch)) for ch in KF.CHANNELS], len(ed.undo_stack) - n0),
          ([True, True, True], 1))
    ed.set_keys(name, [(b, 'pos', 30)], value=12.5, axis=1)
    ed.set_keys(name, [(b, 'pos', 30), (b, 'rot', 30)], ease='step')
    k = next(k for k in KF.keys(p.keys, b, 'pos') if k[0] == 30)
    check('N set one axis of a key\'s value, the easing of two keys', (k[1][1], k[2], next(
        k for k in KF.keys(p.keys, b, 'rot') if k[0] == 30)[2]), (12.5, 'step', 'step'))
    moved = ed.move_keys(name, [(b, 'pos', 30), (b, 'rot', 30)], 200)
    check('N move keys by +200 frames: stopped at the length (whole frames, kept inside 0 .. %d)' % p.keys['length'],
          sorted(moved), sorted([(b, 'pos', p.keys['length']), (b, 'rot', p.keys['length'])]))
    ed.move_keys(name, moved, -(p.keys['length'] - 30))
    ed.copy_keys(name, [(b, 'pos', 30), (b, 'pos', 60)])
    ed.paste_keys(name, 70)
    check('N copy two keys (30, 60) and paste them at frame 70: at 70 and 100 with their values and easings',
          [(k[0], k[1], k[2]) for k in KF.keys(p.keys, b, 'pos') if k[0] in (70, 100)],
          [(70, [v30[0][0], 12.5, v30[0][2]], 'step'), (100, [40.0, 25.0, 0.0], 'out')])
    ed.delete_keys(name, [(b, 'pos', 70), (b, 'pos', 100)])
    try:
        ed.set_animation(name, mode='once')
        once = 'accepted'
    except E.EditError as e:
        once = str(e)
    check('N (1.9) the play mode "once" accepted (Sm4shCloneTool 2.8 plays it once on the stage clones)', once,
          'accepted')
    ed.set_animation(name, mode='loop')
    had = KF.all_frames(p.keys)
    ed.set_animation(name, length=80)
    check('N a shorter length (80): the keys past it dropped (%s), the others kept' % [f for f in had if f > 80],
          KF.all_frames(p.keys), [f for f in had if f <= 80])
    n_edits = len(ed.undo_stack) - n0
    for _ in range(n_edits):
        ed.undo()
    check('N undo every key edit (%d steps): the stage\'s files byte for byte as before' % n_edits,
          doc.to_files() == snap0, True)
    for _ in range(n_edits):
        ed.redo()
    redone = doc.to_files()
    for _ in range(n_edits):
        ed.undo()
    return redone


CSC = '/usr/lib/dotnet/sdk/8.0.134/Roslyn/bincore/csc.dll'     # as run_all.py's (Sm4shCommand's checks)
MONO = '/usr/lib/mono/4.5'


def omo_checks(check, doc, name, work, s4c):
    p = doc.parts[name]
    a = p.keys
    data = p.anims[KF.omo_name(p)]
    bones = p.bones()
    an = p.animation()
    ok, why = KF.game_readable(data)
    tt = KF.track_types(data)
    check('N the .omo written: what the game\'s reader takes (\'OMO \' 1.3, the node table / constants / frames, '
          'position interpolated, rotation interpolated, scale interpolated: the game\'s stage parts\' node kind), '
          '%d frames for %d (the last = the first)' % (an.frames, a['length']),
          (ok, why, data[:8], [t[1:] for t in tt], an.frames,
           near(FM.bone_worlds(bones, an, 0)[0], FM.bone_worlds(bones, an, an.frames - 1)[0], 1e-4)),
          (True, '', b'OMO \x00\x01\x00\x03', [(2, 5, 2)], a['length'] + 1, True))
    worst = 0.0
    for f in range(an.frames):
        w1 = FM.bone_worlds(bones, an, f)[0]
        w2 = KF.worlds(a, bones, KF.key_frame(a, f))[0]
        worst = max(worst, float(np.abs(w1 - w2).max()))
    check('N read back with the editor\'s reader, frame by frame (%d frames): the bone\'s matrix = the keys\' own within '
          '%.4f (16-bit tracks)' % (an.frames, worst), worst < 0.01, True)
    # ping-pong
    b = dict(a, mode='pingpong')
    pp = KF.bake(b, bones)
    from omo import Omo
    po = Omo(pp)
    L = a['length']
    sym = all(near(FM.bone_worlds(bones, po, L + k)[0], FM.bone_worlds(bones, po, L - k)[0], 1e-4)
              for k in range(0, L + 1, 7))
    check('N ping-pong baked into the frames (the game only loops): %d frames (2L + 1), frame L + k = frame L - k, the '
          'last = the first' % po.frames, (po.frames, sym, near(FM.bone_worlds(bones, po, 0)[0],
                                                                 FM.bone_worlds(bones, po, 2 * L)[0], 1e-4)),
          (2 * L + 1, True, True))
    # the game's loop: frame count - 1
    check('N the game\'s loop of the written file: every %d frames (frame count - 1: its last frame is never shown); '
          'the preview and scene.game_points loop the same way' % (an.frames - 1),
          (KF.loop_length(an.frames), RD.motion_frame(an.frames - 1, an.frames), RD.motion_frame(an.frames + 4,
                                                                                                   an.frames)),
          (L, 0, 5))
    if not s4c:
        return
    d = os.path.join(work, 'omo_check')
    os.makedirs(d, exist_ok=True)
    vbn, om = os.path.join(d, 'model.vbn'), os.path.join(d, 'anim.omo')
    open(vbn, 'wb').write(p.files['model.vbn'])
    open(om, 'wb').write(data)
    exe = os.path.join(work, 'OmoCheck.exe')
    refs = ['-r:' + os.path.join(s4c, 'SM4SHCommand.exe')] + ['-r:%s/%s' % (MONO, x) for x in (
        'mscorlib.dll', 'System.dll', 'System.Core.dll')]
    r = subprocess.run(['dotnet', CSC, '-nologo', '-nowarn:1701,1702', '-out:' + exe, '-nostdlib'] + refs +
                       [os.path.join(HERE, 'sm4shcommand_omo.cs')], capture_output=True, text=True)
    if not check('N sm4shcommand_omo.cs builds against Sm4shCommand', r.returncode, 0):
        print(r.stdout[-1500:], r.stderr[-1500:])
        return
    run_dir = os.path.join(work, 'sm4shcommand_run')
    if not os.path.isdir(run_dir):
        os.makedirs(run_dir)
        for f in os.listdir(s4c):
            if f.endswith(('.exe', '.dll')):
                shutil.copyfile(os.path.join(s4c, f), os.path.join(run_dir, f))
    shutil.copyfile(exe, os.path.join(run_dir, 'OmoCheck.exe'))
    r = subprocess.run(['mono', os.path.join(run_dir, 'OmoCheck.exe'), vbn, om], capture_output=True, text=True)
    lines = r.stdout.splitlines()
    worst, n = 0.0, 0
    for ln in lines[1:]:
        bits = ln.split()
        f, bi = int(bits[1]), int(bits[3])
        m = np.array([float(x) for x in bits[4:16]]).reshape(3, 4)
        w = FM.bone_worlds(bones, an, f)[bi][:3, :4]
        worst = max(worst, float(np.abs(m - w).max()))
        n += 1
    check('N Sm4shCommand\'s own reader (its Hitbox Viewer\'s Skeleton and Omo, Smash Forge\'s OMO layout) reads the '
          '.omo frame by frame as the editor does (%s; %d frames x bones, the matrices within %.5f)' % (
              lines[0] if lines else r.stderr[-200:], n, worst),
          (r.returncode, lines[0] if lines else '', n, worst < 1e-3),
          (0, 'frames %d bones %d' % (an.frames, len(bones)), an.frames * len(bones), True))
    shutil.rmtree(d)


def game_checks(check, work, data, exe, models):
    """a new stage clone with the keyed platform, built; in unicorn on the build: the game's code against the
    preview; saved / opened again; older projects"""
    from sm4sheasystageeditor import project as PJ
    out = os.path.join(work, 'keys_project')
    if os.path.exists(out):
        shutil.rmtree(out)
    logs = []
    proj = PJ.new_project(out, data, exe)
    proj.log = logs.append
    doc = proj.open_vanilla('BattleField_f')
    ed = E.Editor(doc, log=logs.append)
    name, cols = keyed_platform(ed, models, logs.append)
    ed.set_animation(name, length=120)
    proj.save_as_clone(doc, 'KeyedField', 'Keyed Field', 2, None, bool(exe))
    folder = proj.clone_folder('KeyedField')
    p = doc.parts[name]
    on_disk = open(os.path.join(folder, 'animation', name, KF.omo_name(p)), 'rb').read()
    import lvd as L
    lv = L.LVD()
    lv.read(open(os.path.join(folder, 'param', 'KeyedField00.lvd'), 'rb').read())
    bound = [c for c in lv.collisions if c.name in cols]
    rest = FM.bone_worlds(p.bones())[0]
    check('N a new stage clone KeyedField with the keyed platform: its folder %s (model, one-bone skeleton, the .omo '
          'of its keys as written), its 3 collisions bound to it (rig flag, link %s, start = the bone\'s rest)'
          % (name, name), (sorted(os.listdir(os.path.join(folder, 'model', name))), on_disk == p.anims[KF.omo_name(p)],
                           [(c.flags[L.FLAG_RIG], c.subname, [round(v, 3) for v in c.start[:2]]) for c in bound]),
          (['model.nud', 'model.nut', 'model.vbn', 'model.xmb'], True,
           [(1, name, [round(float(rest[0, 3]), 3), round(float(rest[1, 3]), 3)])] * 3))
    if exe:
        rpx = os.path.join(out, 'INSTALL_TO_code', 'cross_f.rpx')
        unicorn_checks(check, doc, name, cols, rpx, on_disk)
    # saved and opened again
    proj2 = PJ.Project(out, log=logs.append)
    doc2 = proj2.open_clone('KeyedField')
    p2 = doc2.parts[name]
    check('N opened again: the keys back (as saved, in sm4sheasystageeditor.json), the .omo, where the part came from '
          '(imported), the collision bound', (p2.keys == p.keys, p2.anims == p.anims, p2.origin, [
              doc2.scene.status(doc2, 'col:' + c)[0] for c in cols]), (True, True, 'imported', ['bound'] * 3))
    ed2 = E.Editor(doc2, log=logs.append)
    ed2.add_key(name, None, 'pos', 110, (0, -10, 0), 'linear')
    proj2.save(doc2)
    doc3 = PJ.Project(out).open_clone('KeyedField')
    p3 = doc3.parts[name]
    check('N a key added after opening it again, saved: back with it, its .omo written again',
          (any(k[0] == 110 for k in KF.keys(p3.keys, p3.bones()[0].name, 'pos')),
           p3.anims[KF.omo_name(p3)] == KF.bake(p3.keys, p3.bones()),
           p3.anims[KF.omo_name(p3)] != on_disk), (True, True, True))
    # an older project: its notes without keys (1.4), no notes at all (before 1.1)
    side = os.path.join(out, PJ.SIDE)
    notes = json.load(open(side))
    rec = notes['stages']['melee/KeyedField']
    rec.pop('keys', None)
    rec.pop('parts', None)
    json.dump(notes, open(side, 'w'))
    doc4 = PJ.Project(out).open_clone('KeyedField')
    p4 = doc4.parts[name]
    os.unlink(side)
    doc5 = PJ.Project(out).open_clone('KeyedField')
    p5 = doc5.parts[name]
    check('N an older project still opens: notes without keys (1.4): the part not keyed, its .omo playing as it is, '
          'its collision bound; no notes at all: the same, the tree flat',
          (p4.keyed, p4.animation() is not None and p4.animation().frames == KF.written_frames(p3.keys),
           doc4.scene.status(doc4, 'col:' + cols[0])[0], p5.keyed, p5.animation() is not None,
           doc5.scene.parent('col:' + cols[0])), (False, True, 'bound', False, True, 'part:' + name))
    open(os.path.join(work, 'keys_project_log.txt'), 'w').write('\n'.join(map(str, logs)))
    shutil.rmtree(out)


def unicorn_checks(check, doc, name, cols, rpx, omo_bytes):
    """Sm4shCloneTool 2.5's stage motion on the build, in unicorn (motion_checks' machine): the platform's three
    collisions on one link (the part's folder), the joint's world matrix the written .omo's at the game's frame"""
    from sm4shclonetool import exe as X
    from sm4shclonetool import stage_motion as SM
    from sm4shclonetool.rpx import Rpx
    from omo import Omo
    import motion_checks as MC
    sys.path.insert(0, MC.CT_TESTS)
    import stage_motion_test as MT
    x = Rpx(rpx)
    base, rec = X.find_marker(x)
    reg = rec['registry']
    from sm4shclonetool import VERSION as CT_VERSION
    check('N the build\'s executable carries Sm4shCloneTool\'s stage motion (2.5 on), unchanged for keyed parts (a keyed '
          'part plays through the game\'s own animation of its dyr_ folder): its hook calls the motion code',
          (x.r32(SM.HOOK) != SM.one(SM.HOOK, SM.ORIGINAL[1]), rec.get('tool')), (True, CT_VERSION))
    m = MT.M(rpx)
    m.manager()
    p = doc.parts[name]
    bones = p.bones()
    an = Omo(omo_bytes)                       # the written file, as the game reads it
    cs = [doc.lvd.collisions[SC.col_index(doc, c)] for c in cols]
    hs = [m.ground([(float(v[0]), float(v[1])) for v in c.verts], (float(c.start[0]), float(c.start[1]))) for c in cs]
    sk = m.skeleton(len(bones))
    lk = m.link(name, hs, int(cs[0].unk3))
    m.models([m.model(name, sk)])
    stage = m.stage(reg['stages'][0]['kind'], [lk])
    period = an.frames - 1
    bad_prev, bad_keys, n = [], [], 0
    worst = 0.0
    for frame in list(range(0, 2 * period + 3, 5)) + [period - 1, period, period + 1]:
        g = KF.game_frame(an.frames, frame)
        for j, w in enumerate(FM.bone_worlds(bones, an, g)):
            MC.put_matrix(m, sk, j, w)
        m.frame(stage)
        exact = KF.worlds(p.keys, bones, KF.key_frame(p.keys, g))[0]
        for c, h in zip(cs, hs):
            got = m.line(h)
            want = SC.game_points(c, p, frame)
            keys = SC.apply_2d(SC.game_transform(exact), [(float(v[0]), float(v[1])) for v in c.verts])
            n += 1
            if not all(abs(a - b) < 2e-3 for q, r in zip(got, want) for a, b in zip(q, r)):
                bad_prev.append((frame, c.name, got[:1], want[:1]))
            d = max(abs(a - b) for q, r in zip(got, keys) for a, b in zip(q, r))
            worst = max(worst, d)
            if d > 0.05:
                bad_keys.append((frame, c.name, got[:1], keys[:1]))
    check('N the game\'s code (the generic update, the patch, the ground manager, in unicorn on the build) puts the '
          'keyed platform\'s 3 bound collisions where the editor\'s preview does (scene.game_points), over two of its '
          '%d-frame loops (%d placements)' % (period, n), bad_prev[:2], [])
    check('N ... and where the keys themselves put them (within %.4f: the .omo\'s 16-bit tracks)' % worst,
          bad_keys[:2], [])
    del m


def gui_keys_checks(check, work, data, models):
    """the key editor in the window (keys_gui_test.py, under xvfb)"""
    sw = os.path.join(work, 'keys_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    from sm4sheasystageeditor import project as PJ
    project = os.path.join(sw, 'project')
    PJ.new_project(project, data)
    env = dict(os.environ, HOME=sw)
    cmd = [sys.executable, os.path.join(HERE, 'keys_gui_test.py'), project, models, sw]
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=900)
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('N the key editor test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                               ': ' + r.stderr[-600:]),
          (r.returncode, '0 failed' in r.stdout, len(lines) >= 12), (0, True, True))
    shutil.rmtree(sw, ignore_errors=True)


def keyframe_checks(check, work, bf, data, exe, s4c, s4c_fn):
    import model_writers as MW
    models = os.path.join(work, 'models')
    if not os.path.exists(os.path.join(models, 'scene.obj')):
        MW.write_all(models)
    easing_checks(check)
    doc = ST.StageDoc.load(bf)
    ed = E.Editor(doc, log=lambda *_a: None)
    sc = meshio.load(os.path.join(models, 'scene.obj'))
    n = ed.import_model(sc, MB.ImportOptions('lift', 'auto', 0, 1.0, (0, 0, 0), (0, 60, 0)))
    before_files = dict(doc.parts[n].files)
    ed.collision_from_part(n)
    cols = [c.name for c in doc.lvd.collisions[-3:]]
    ed.set_parent(['col:' + c for c in cols], 'part:' + n)
    pre = doc.to_files()
    name = ed.animate_part(n)
    check('N ... the collision under it bound to it, "bound (moves in game)"; one undo step (undone: the stage\'s files '
          'as before)', ([SC.STATUS_TEXT[doc.scene.status(doc, 'col:' + c)[0]] for c in cols],
                         ed.undo_label(), (ed.undo(), doc.to_files() == pre)[1], ed.redo() is not None),
          ([SC.STATUS_TEXT['bound']] * 3, 'animate %s with keys' % n, True, True))
    skeleton_checks(check, doc, ed, name, before_files, s4c_fn, work)
    for ch, f, v, e in KEYS:
        ed.add_key(name, None, ch, f, v, e)
    edit_checks(check, doc, ed, name)
    omo_checks(check, doc, name, work, s4c)
    els = timing.elements(doc)
    el = next(e for e in els if e.label.startswith(name))
    check('N the timeline lists the keyed part: "%s", its loop, its keys\' frames marked' % el.label,
          (el.length, el.markers), (doc.parts[name].keys['length'], KF.all_frames(doc.parts[name].keys)))
    if data:
        game_checks(check, work, data, exe, models)
        gui_keys_checks(check, work, data, models)
