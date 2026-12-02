#!/usr/bin/env python3
"""Sm4shEasyStageEditor's tests (repository only), on the game's own stage folders.

  python3 tools/sm4sheasystageeditor/tests/run_all.py WORK VSTAGES VPARAM VUI [VANILLA.rpx] [SM4SHCOMMAND_RUN]
      [--shots DIR]

VSTAGES: a folder with the game's stage folders (VSTAGES/melee/<Name>/: Battlefield (BattleField_f) is needed; Kongo
Jungle 64 (64Jungle: moving platforms rigged to animated parts) and Yoshi's Island Melee (DxYorster) are used when
there). VPARAM / VUI: the game's param folder and ui folder (message/melee.msbt) for the stage clones. VANILLA.rpx:
the game's v288 executable (the clones' executable patch). SM4SHCOMMAND_RUN: a built Sm4shCommand (its own NUD / NUT /
VBN loaders open the imported and copied parts). --shots: the window's screenshots (needs PySide6 and a display).

What it checks (results in WORK/results.txt):
  A. round trips: every file of each stage read and written back byte for byte (the folder, .lvd, model.xmb, model.vbn,
     .nut ids, .nud texture ids / an identity move / hidden models, .omo);
  B. collision edits (every edit, undo / redo to the byte, saved and read back) and the checks catching bad collision;
  C. model imports from test-written OBJ, COLLADA, FBX (binary and ASCII), glTF (.gltf / .glb): the parts' files read
     back (NUD, NUT pictures, VBN, xmb), big meshes split, collision from the model;
  D. parts copied between two stages (textures renumbered on a clash, names, animations, rigged collision);
  E. Sm4shCloneTool: a new stage clone with the edits (its build and the editor's save in one transaction), reopened,
     saved again (a removed part kept hidden), built, a failed save rolled back, a clone of the clone;
  F. the command line; G. the window's screenshots, and the layout check at 1280x720, 1366x768 and 1920x1080 with
     normal and with large text / high contrast (nothing cut off, overlapping, off-screen or out of tab order);
  H. playback (the lighting files, the timeline's elements, the material animations' colour / fade / UV / texture
     swaps, looping); I. the settings (settings_test.py: the Settings tab shows every setting, the file is written and
     read back, reset / a group's reset / clear recent, projects and game files untouched);
  J. (1.3) the scene tree (scene_checks.py): a stage opens flat with its moving platforms' collisions under their
     parts, parenting keeps world places, children move with their parents, refusals, groups / names / hidden /
     locked, undo / redo to the byte, the game's moving-platform binding written (Kongo Jungle 64's own file rebuilt
     byte for byte), saved in the project and in the package's collision file, read back, an older project flat;
  K. (1.3) the grid's lines (spacing, majors, axes, zoomed out, 3D fading and clipping);
  L. (1.3) the Scene panel and the grid in the window (scene_gui_test.py: selection both ways, drops, keys, renaming,
     undo, filter; the grid drawn under the collision in both views, its toolbar field / action / settings, read back,
     reset);
  M. (1.4) motion (motion_checks.py, with the executable): the build carries Sm4shCloneTool 2.5's stage motion (the
     patched rpx's hook and code, the patch set's site and cave), the copied moving platform's collision bound, and the
     game's own code (unicorn on the build) putting it where the editor's preview does, its animation's whole loop,
     turned / scaled joints.
  N. (1.5) keyframes (keyframe_checks.py, keys_gui_test.py): easing, an imported model given a skeleton, key editing and
     undo, the .omo written (what the game's reader takes, its loop, ping-pong) and read back frame by frame (the
     editor's reader, Sm4shCommand's), a keyed platform with its bound collision built as a stage clone and the game's
     code (unicorn on the build) against the preview and the keys, saved / opened again, older projects, the key
     editor in the window.
  O. (1.6) gimmicks (gimmick_checks.py, gimmicks_gui_test.py): every game collision file under VSTAGES (the stage
     folders and VSTAGES/lvd_only/, the game's .lvd files alone) read whole and written back byte for byte, the
     editor's damage shapes / areas / paths / points as the game's own, editing (drag, typed, renamed, under a part,
     deleted, undo / redo to the byte, saved and read back), the checks (Final Smash points, damage floors), the code
     the statements rest on (the executable), and the window (Scene panel status, drawn, picked, dragged, Add gimmick).
  Q. (1.7) the game view (render_checks.py, render_gl_test.py): material flags decoded as the game's shaders read them,
     the light-angle convention and fog colours as the game's code, the fog maths, the effects' files (locator, .ptcl,
     particles), the GPU programs against the reference maths, pictures of the stages (day / night, fog, effects; more
     stage folders from SM4SHEASYSTAGEEDITOR_RENDER_STAGES).
  R. (1.8) Sm4shCloneTool 2.7's hazards (hazard_checks.py).
  S. (1.9) motion, part 3 (motion19_checks.py, motion19_gui_test.py): once, events, material / visibility keys, trigger
     areas and platforms, the per-part clock; in game with Sm4shCloneTool 2.8 (its stage_anim_test.py machine on the
     build); the falling platform's donut values (VPARAM's MarioMaker_f_stdat.bin).
  T. (1.9) the Master & packs tab (motion19_gui_test.py, master_gui_test.py: scan, export, merge).
  X. (1.10) Smashville's guests where its code puts them (smashville_checks.py, python -I, the user's XVillage folder:
     $SM4SHEASYSTAGEEDITOR_SMASHVILLE or in $SM4SHEASYSTAGEEDITOR_RENDER_STAGES); Q draws them in the game view.
  Y. (1.10) the window: the Take parts preview, labels on / off by kind, hide by group, Restarts, the tornado's
     path (v110_gui_test.py).
  W. (1.10) Hyrule Castle 64's tornado, restarting animations, the item area event (v110_checks.py), in game on the
     project's build (Sm4shCloneTool 2.9's stage_extras_test machine).
  Z. (1.11) codable hazards: the Logic tab's rules (presets, points, checks, preview, in game with Sm4shCloneTool
     2.10's stage_logic_test machine on the project's build), one layout at a time (Mario Maker's collision files and
     courses), the hazards' shapes and paths, Take parts to a spot, the preview's textures (v111_checks.py); the
     window's 1.11 parts (v111_gui_test.py: the Logic tab, View > Layout, readable labels on every stage, the models'
     gizmo, click to place); Hyrule Castle 64's own folder (hyrule_checks.py, python -I: its stdat read with the
     executable's own formats, Add Tornado copying its parts, its path and catch area drawn, its preview, the game
     view; $SM4SHEASYSTAGEEDITOR_HYRULE64).
  U. (1.9) rigged meshes skinned (motion19_checks.py on the CPU, render_gl_test.py on the GPU).
  V. (1.9) parts whose place only the stage's code knows (Smashville's guests): flagged, hidden, warned (placement.py).
  GR-SV, G7. (1.15) the Stage Builder's parts against the game's own builder code (StageEdit run in the emulator:
     v115_checks.py, python -I) and the window's Stage Builder (v115_gui_test.py, screenshots 67 - 76);
     $SM4SHEASYSTAGEEDITOR_VANILLA_STAGES with other/StageEdit.
  SC-WA, G8. (1.16) transforming / travelling stages: the stages' own code in the emulator against the research's frame
     numbers (Castle Siege's swaps, Kalos's Dragon room / Rayquaza forced, Mushroom Kingdom U, Pokemon Stadium 2), the
     forms, the bake, Sm4shCloneTool 2.12's form schedule on the game's generic stage, copied rigged parts
     (v116_checks.py, python -I) and the window's Forms panel (v116_gui_test.py, screenshots 77 - 83).
  RL-LY, G9. (1.17) placing parts with the mouse, the recent list, Blank Stage A, layers (v117_checks.py,
     python -I) and the window's Parts palette, ghost, template button and layers (v117_gui_test.py, screenshots
     84 - 91).
"""
import copy
import hashlib
import math
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
sys.path.insert(0, HERE)
from sm4sheasystageeditor import collision as C  # noqa: E402
from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import formats as FM  # noqa: E402
from sm4sheasystageeditor import meshio  # noqa: E402
from sm4sheasystageeditor import modelbuild as MB  # noqa: E402
from sm4sheasystageeditor import project as PJ  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402
import lvd as L  # noqa: E402
import nud  # noqa: E402
import nut  # noqa: E402
import omo  # noqa: E402
import xmb  # noqa: E402
import model_writers as MW  # noqa: E402
import scene_checks as SCK  # noqa: E402

RES, FAILS = [], []
CSC = '/usr/lib/dotnet/sdk/8.0.134/Roslyn/bincore/csc.dll'
MONO = '/usr/lib/mono/4.5'


def check(what, got, want=True):
    ok = got == want
    RES.append('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    print(RES[-1], flush=True)
    return ok


def tree_hash(folder):
    h = {}
    for root, _ds, fs in os.walk(folder):
        for f in fs:
            p = os.path.join(root, f)
            h[os.path.relpath(p, folder)] = hashlib.sha1(open(p, 'rb').read()).hexdigest()
    return h


def null_log(*_a):
    pass


# ---------------------------------------------------------------- A. round trips
def roundtrips(work, stages):
    for name, folder in stages.items():
        doc = ST.StageDoc.load(folder)
        orig = {}
        for root, _ds, fs in os.walk(folder):
            for f in fs:
                p = os.path.join(root, f)
                orig[os.path.relpath(p, folder).replace(os.sep, '/')] = open(p, 'rb').read()
        out = doc.to_files()
        check('A %s: the editor holds all %d files and gives them back byte for byte' % (name, len(orig)),
              out == orig)
        dst = os.path.join(work, 'roundtrip', name)
        doc.save(dst)
        check('A %s: saved unchanged, the folder is byte-identical' % name, tree_hash(dst) == tree_hash(folder))
        shutil.rmtree(dst)
        check('A %s: the .lvd rewrites byte for byte (%d collisions, %d spawns)' % (
            name, len(doc.lvd.collisions), len(doc.lvd.spawns)), doc.lvd.write(), doc.lvd_raw)
        nx = nv = nn = nm = no = 0
        bad = []
        for p in doc.parts.values():
            f = p.files
            if f.get('model.xmb'):
                nx += 1
                if xmb.edit(f['model.xmb'], {}) != f['model.xmb']:
                    bad.append('%s xmb edit()' % p.name)
                vals = {e: dict(kv) for e, kv in xmb.parse(f['model.xmb']) if kv}
                if xmb.edit(f['model.xmb'], vals) != f['model.xmb']:
                    bad.append('%s xmb same values' % p.name)
            if f.get('model.vbn'):
                nv += 1
                if FM.vbn_write(FM.vbn_read(f['model.vbn'])) != f['model.vbn']:
                    bad.append('%s vbn' % p.name)
            if f.get('model.nut'):
                nn += 1
                d = f['model.nut']
                ids = FM.nut_ids(d)
                if FM.nut_set_ids(d, {}) != d:
                    bad.append('%s nut ids none' % p.name)
                fwd = {t: t + 0x1234 for t in ids}
                back = {v: k for k, v in fwd.items()}
                if FM.nut_set_ids(FM.nut_set_ids(d, fwd), back) != d or FM.nut_ids(FM.nut_set_ids(d, fwd)) != \
                        [fwd[t] for t in ids]:
                    bad.append('%s nut ids renumber' % p.name)
            if f.get('model.nud'):
                nm += 1
                d = f['model.nud']
                tids = FM.nud_texture_ids(d)
                fwd = {t: t ^ 0x00F00000 for t in tids}
                back = {v: k for k, v in fwd.items()}
                if FM.nud_retexture(d, {}) != d or FM.nud_retexture(FM.nud_retexture(d, fwd), back) != d:
                    bad.append('%s nud retexture' % p.name)
                moved = FM.nud_transform(d, np.eye(4))
                a, b = FM.read_nud(d), FM.read_nud(moved)
                for ma, mb in zip(a, b):
                    for pa, pb in zip(ma.polygons, mb.polygons):
                        pos_a = pa.pos if pa.pos is not None else pa.rpos
                        pos_b = pb.pos if pb.pos is not None else pb.rpos
                        if pos_a is not None and not np.array_equal(pos_a, pos_b):
                            bad.append('%s identity move positions' % p.name)
                        if pa.nrm is not None and np.abs(pa.nrm - pb.nrm).max() > 2e-3 and \
                                np.abs(np.linalg.norm(pa.nrm, axis=1) - 1).max() < 0.01:
                            bad.append('%s identity move normals' % p.name)
                hid = FM.nud_hidden(d)
                if len(hid) != len(d) or not FM.nud_is_hidden(hid) or FM.nud_texture_ids(hid) != tids:
                    bad.append('%s hidden' % p.name)
            an = p.animation()
            if p.anims:
                no += 1
                if an is None or an.encode() != next(v for k, v in sorted(p.anims.items()) if k.endswith('.omo')):
                    bad.append('%s omo' % p.name)
        check('A %s: %d model.xmb (edit with no change / the same values), %d model.vbn, %d .nut (ids renumbered and '
              'back), %d .nud (texture ids and back; an identity move; hidden), %d .omo: all byte for byte'
              % (name, nx, nv, nn, nm, no), bad, [])


# ---------------------------------------------------------------- B. collision edits
def collision_edits(work, bf):
    doc = ST.StageDoc.load(bf)
    ed = E.Editor(doc, log=null_log)
    lv = doc.lvd
    raw0 = lv.write()
    n0 = len(lv.collisions)
    # a closed outline drawn counter-clockwise: its normals still point out
    ci = ed.add_collision([(100, 0), (140, 0), (140, 20), (100, 20)], closed=True, kind=0x01)
    c = lv.collisions[ci]
    check('B a drawn outline is closed (first point repeated) with outward normals',
          (C.is_closed(c), [tuple(round(x, 3) for x in n) for n in c.normals]),
          (True, [(0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)]))
    check('B its lines: ceiling, wall, floor, wall; surface 0x01 (Rock)',
          ([C.line_type(n) for n in c.normals], {m[L.MAT_KIND] for m in c.mats}),
          (['ceiling', 'wall', 'floor', 'wall'], {1}))
    top = next(i for i, n in enumerate(c.normals) if C.line_type(n) == 'floor')
    ed.set_ledge(ci, top, 'L', True)
    ed.set_ledge(ci, top, 'R', True)
    check('B ledges at the floor\'s ends: cliffs at (100, 20) left and (140, 20) right, flags 0x40 / 0x80',
          (sorted((cl.x, cl.y, cl.angle, cl.line) for cl in c.cliffs), c.mats[top][L.MAT_FLAGS]),
          (sorted([(100.0, 20.0, -1.0, top), (140.0, 20.0, 1.0, top)]), 0xC0))
    check('B the new outline passes the checks', [str(i) for i in C.check(lv) if 'COL_00_Floor02' in i.text], [])
    pi = ed.add_collision([(-30, 80), (30, 80)], drop=True)
    p = lv.collisions[pi]
    check('B a drawn drop-through platform: flag set, normal up', (p.flags[L.FLAG_DROP], p.normals), (1, [[0.0, 1.0]]))
    # moving a point keeps each line's side; the ledge follows
    ed.move_vertex(ci, 3, 98, 24)
    check('B moving a point: the ledge follows the floor\'s end, normals stay outward',
          ((c.cliffs[0].x, c.cliffs[0].y), all(n[0] * w[0] + n[1] * w[1] > 0 for n, w in
                                                zip(c.normals, [C.auto_normal(c, i) for i in range(4)]))),
          ((98.0, 24.0), True))
    vi = ed.insert_vertex(ci, top, 120, 26)
    # the floor runs right to left (the outline is clockwise): its right ledge is on the first half
    check('B splitting the floor (it runs right to left): 5 lines, the right ledge on the first half, the left on the '
          'second, each half with its own ledge flag',
          (C.line_count(c), sorted((cl.line, cl.angle) for cl in c.cliffs), c.mats[top][L.MAT_FLAGS],
           c.mats[top + 1][L.MAT_FLAGS]), (5, [(top, 1.0), (top + 1, -1.0)], 0x80, 0x40))
    ed.delete_vertex(ci, vi)
    check('B deleting that point: 4 lines again, both ledges on the floor (flags 0xC0)',
          (C.line_count(c), sorted(cl.line for cl in c.cliffs), c.mats[top][L.MAT_FLAGS]), (4, [top, top], 0xC0))
    ed.set_kind(ci, [0, 1], 0x0C)
    check('B surface of two lines set to ice (0x0C)', [m[L.MAT_KIND] for m in c.mats][:2], [0x0C, 0x0C])
    ed.set_line_flag(ci, 1, L.NO_WALL_JUMP, True)
    check('B no wall jump on a wall (flag 0x10)', c.mats[1][L.MAT_FLAGS], 0x10)
    # the checks catch bad collision
    ed.flip_normal(ci, top)
    iss = [i.text for i in C.check(lv)]
    check('B check: a floor flipped into its shape is an error', any('points into the shape' in t for t in iss))
    ed.auto_normals(ci)
    iss = [i.text for i in C.check(lv) if lv.collisions[ci].name in i.text]
    check('B Auto normals fixes it', [t for t in iss if 'points into' in t], [])
    ed.flip_normal(pi, 0)
    check('B check: a drop-through platform facing down is an error',
          any('facing down' in i.text for i in C.check(lv)))
    ed.flip_normal(pi, 0)
    bad = C.new_collision(lv, [(200, 0), (220, 0), (220, -20)], kind=0)
    lv.collisions.append(bad)
    C.set_ledge(bad, 1, 'R', True)            # a ledge on a wall
    bad.cliffs.append(L.cliff('CLIFF_X', 'X', 210, 0, -1, 0))   # a ledge in the middle of a line
    lv.collisions.append(C.new_collision(lv, [(300, 0), (300, 0.0)]))
    iss = [i.text for i in C.check(lv)]
    check('B check: a ledge hanging from a wall, a ledge off its line\'s end, a zero-length line',
          [any(k in t for t in iss) for k in ('ledges hang from floors', 'is not at its line', 'zero length')],
          [True, True, True])
    lv.collisions.pop()
    lv.collisions.pop()
    o = C.new_collision(lv, [(0, -200), (20, -200), (20, -180), (0, -180)])
    lv.collisions.append(o)
    lv.spawns.append(L.point('START_00_P99', '00_P99', 1000, 1000))
    iss = [i.text for i in C.check(lv)]
    check('B check: an outline with walls left open, a spawn outside the blast zone',
          [any('not closed' in t for t in iss), any('outside the blast zone' in t for t in iss)], [True, True])
    lv.collisions.pop()
    lv.spawns.pop()
    # points and boxes
    ed.add_point('spawn', 10, 30)
    ed.move_point('spawn', len(lv.spawns) - 1, 12, 31)
    ed.set_box('camera', 0, -180, 180, 140, -90)
    ed.set_box('blast', 0, -260, 260, 200, -150)
    ed.add_item_line([(-50, 60), (50, 60)])
    ed.move_item_point(0, len(lv.items[0].sections) - 1, 1, 55, 61)
    check('B spawn added and moved (its start follows), boxes set, an item spawner line added and moved',
          ((lv.spawns[-1].x, lv.spawns[-1].y, lv.spawns[-1].start[:2]), (lv.camera[0].left, lv.camera[0].top),
           (lv.blast[0].right, lv.blast[0].bottom), lv.items[0].sections[-1].points),
          ((12.0, 31.0, [12.0, 31.0]), (-180.0, 140.0), (260.0, -150.0), [[-50.0, 60.0], [55.0, 61.0]]))
    # deleting a line splits an open chain / opens an outline
    main = 0
    nl = C.line_count(lv.collisions[main])
    ed.delete_line(main, 5)
    check('B deleting a line of a closed outline leaves one open chain of the other lines',
          (C.is_closed(lv.collisions[main]), C.line_count(lv.collisions[main])), (False, nl - 1))
    after = lv.write()
    steps = len(ed.undo_stack)
    while ed.undo():
        pass
    check('B undo of every step (%d) gives the original .lvd byte for byte' % steps, doc.lvd.write(), raw0)
    while ed.redo():
        pass
    check('B redo of every step gives the edited .lvd byte for byte', doc.lvd.write(), after)
    dst = os.path.join(work, 'edited_bf')
    doc.save(dst)
    back = ST.StageDoc.load(dst)
    check('B saved and read back: the .lvd reads and rewrites byte for byte, %d collisions (was %d)'
          % (len(back.lvd.collisions), n0), (back.lvd.write() == after, back.lvd.write() == back.lvd_raw), (True, True))
    c2, c1 = back.lvd.collisions[ci], doc.lvd.collisions[ci]

    def r(v):
        return [[round(float(x), 4) for x in p] for p in v]
    check('B the outline read back: points, normals (float32), surfaces, flags, ledges',
          (r(c2.verts), r(c2.normals), [bytes(m) for m in c2.mats],
           [(cl.name, round(cl.x, 4), round(cl.y, 4), cl.angle, cl.line) for cl in c2.cliffs]),
          (r(c1.verts), r(c1.normals), [bytes(m) for m in c1.mats],
           [(cl.name, round(cl.x, 4), round(cl.y, 4), cl.angle, cl.line) for cl in c1.cliffs]))
    other = {k: v for k, v in back.to_files().items() if k != back.lvd_rel}
    first = {k: v for k, v in ST.StageDoc.load(bf).to_files().items() if k != back.lvd_rel}
    check('B every other file of the stage unchanged', other == first)
    shutil.rmtree(dst)


# ---------------------------------------------------------------- C. imports
def imports(work, bf, s4c):
    mdir = os.path.join(work, 'models')
    paths = MW.write_all(mdir)
    grass = np.asarray(__import__('PIL.Image', fromlist=['Image']).open(os.path.join(mdir, 'grass.png')).convert('RGBA'))
    folders = {}
    for kind, path in paths.items():
        doc = ST.StageDoc.load(bf)
        ed = E.Editor(doc, log=null_log)
        sc = meshio.load(path)
        lo, hi = sc.bounds()
        check('C %s: read: 3 meshes, 36 triangles, x -60..100, y -10..32, z -15..15, the grass texture found' % kind,
              (len(sc.meshes), sc.triangles(), [round(float(x), 3) for x in lo], [round(float(x), 3) for x in hi],
               sorted(m.name for m in sc.materials.values() if m.texture)),
              (3, 36, [-60.0, -10.0, -15.0], [100.0, 32.0, 15.0], ['grass']))
        used = doc.used_texture_ids()
        name = ed.import_model(sc, MB.ImportOptions('island_' + kind, 'auto', 0, 1.0, (0, 0, 0), (0, 50, 0)))
        p = doc.parts[name]
        meshes = FM.read_nud(p.files['model.nud'])
        allpos = np.concatenate([q.pos for m in meshes for q in m.polygons])
        tris = sum(len(q.idx) // 3 for m in meshes for q in m.polygons)
        ids = p.texture_ids()
        check('C %s: the part %s: model.nud reads back (3 meshes, 36 triangles, moved up 50), %d new texture ids '
              '(none the stage had)' % (kind, name, len(ids)),
              (len(meshes), tris, [round(float(x), 3) for x in allpos.min(0)], [round(float(x), 3) for x in allpos.max(0)],
               len(ids), bool(set(ids) & used)),
              (3, 36, [-60.0, 40.0, -15.0], [100.0, 82.0, 15.0], 2, False))
        mats = {q.materials[0].textures[0]['hash'] for m in meshes for q in m.polygons}
        flags = {hex(q.materials[0].flags) for m in meshes for q in m.polygons}
        check('C %s: materials: lit (0xA4001041, the game\'s stage ring setup) on the stage layer, each using a '
              'texture of the part\'s .nut' % kind, (flags, mats <= set(ids)), ({'0xa4001041'}, True))
        imgs = FM.nut_images(p.files['model.nut'])
        d, texs = nut.load_bytes(p.files['model.nut'])
        err = 99.0
        for t in texs:
            if (t.w, t.h) == (64, 64) and t.fmt & 0x3F == 0x31:
                e_ = float(np.abs(nut.decode(d, t)[..., :3].astype(int) - grass[..., :3].astype(int)).mean())
                err = min(err, e_)
        gimg = err < 99
        check('C %s: the grass texture in model.nut (NTWU BC1 64x64), its picture within BC1 error (mean %.1f)' % (
            kind, err), gimg and err < 12, True)
        uv = np.concatenate([q.uvs[0] for m in meshes for q in m.polygons])
        check('C %s: UVs flipped to the game\'s (v down): 0..1' % kind, (round(float(uv.min()), 3),
                                                                        round(float(uv.max()), 3)), (0.0, 1.0))
        bones = FM.vbn_read(p.files['model.vbn'])
        check('C %s: a one-bone model.vbn; model.xmb on the stage layer (draw range 0, the stage\'s light set)' % kind,
              (len(bones), p.draw_range, p.lightset), (1, 0, 4))
        new = ed.collision_from_part(name)
        boxes = sorted((round(min(v[0] for v in c.verts), 2), round(min(v[1] for v in c.verts), 2),
                        round(max(v[0] for v in c.verts), 2), round(max(v[1] for v in c.verts), 2)) for c in new)
        check('C %s: collision from the model: 3 closed outlines (the platform, the slope, the slab), ledges on '
              'their top corners' % kind, (boxes, all(C.is_closed(c) for c in new),
                                           [len(c.cliffs) for c in new]),
              ([(-60.0, 40.0, 60.0, 50.0), (-30.0, 80.0, 30.0, 82.0), (60.0, 40.0, 100.0, 70.0)], True, [2, 2, 2]))
        iss = [i for i in C.check(doc.lvd) if i.severity == 'error']
        check('C %s: no check errors after the import' % kind, [i.text for i in iss], [])
        out = os.path.join(work, 'imported', kind)
        doc.save(out)
        back = ST.StageDoc.load(out)
        check('C %s: saved and read back (the part\'s files and the collision byte for byte)' % kind,
              (back.parts[name].files == p.files, back.lvd.write() == doc.lvd.write()), (True, True))
        # keep the part's folder only (disk space)
        keep = os.path.join(work, 'imported_parts', name)
        shutil.copytree(os.path.join(out, 'model', name), keep)
        shutil.rmtree(out)
        folders[kind] = keep
    # textures as TGA and DDS (Pillow writes them; the import reads them back exactly)
    from PIL import Image
    got = {}
    for ext in ('tga', 'dds', 'jpg', 'bmp'):
        p_ = os.path.join(mdir, 'grass_t.%s' % ext)
        try:
            Image.fromarray(grass if ext not in ('jpg', 'bmp') else grass[..., :3]).save(p_)
        except Exception as e:      # noqa: BLE001
            got[ext] = 'Pillow can\'t write it here: %s' % e
            continue
        img = MB.load_image(p_)
        got[ext] = 'exact' if np.array_equal(img[..., :3], grass[..., :3]) else \
            'within %.1f' % float(np.abs(img[..., :3].astype(int) - grass[..., :3]).mean())
    check('C textures read from TGA / DDS / JPG / BMP: %s' % got,
          [got.get('tga'), got.get('dds'), str(got.get('bmp'))], ['exact', 'exact', 'exact'])
    obj = open(paths['obj']).read()
    mtl = open(os.path.join(mdir, 'scene.mtl')).read().replace('grass.png', 'grass_t.dds')
    open(os.path.join(mdir, 'scene_dds.mtl'), 'w').write(mtl)
    open(os.path.join(mdir, 'scene_dds.obj'), 'w').write(obj.replace('scene.mtl', 'scene_dds.mtl'))
    sc = meshio.load(os.path.join(mdir, 'scene_dds.obj'))
    check('C an OBJ whose material uses a DDS texture: found', sorted(os.path.basename(m.texture) for m in
                                                                     sc.materials.values() if m.texture),
          ['grass_t.dds'])
    # layers and presets
    doc = ST.StageDoc.load(bf)
    ed = E.Editor(doc, log=null_log)
    sc = meshio.load(paths['obj'])
    n2 = ed.import_model(sc, MB.ImportOptions('far', 'auto', 2, 30.0))
    p = doc.parts[n2]
    flags = {hex(q.materials[0].flags) for m in FM.read_nud(p.files['model.nud']) for q in m.polygons}
    tp = MB.template_xmb(doc, 2)
    check('C far background layer: draw range 2 with the stage\'s far light set / order (%s), unlit materials' % tp.name,
          (p.draw_range, p.lightset, p.drawing_order, flags), (2, tp.lightset, tp.drawing_order, {'0xa2001001'}))
    for key, *_r in MB.PRESETS:
        n3 = ed.import_model(sc, MB.ImportOptions('p_' + key, key, 0))
        fl = {(q.materials[0].flags, q.materials[0].src, q.materials[0].dst, q.materials[0].alpha_func)
              for m in FM.read_nud(doc.parts[n3].files['model.nud']) for q in m.polygons}
        pr = MB.PRESET[key]
        want = {(pr[2], pr[3], pr[4], pr[5])} if 'cutout' in key or 'blend' in key or key == 'glow' else \
            {(pr[2], pr[3], pr[4], pr[5])}
        check('C preset %s: materials %s' % (key, sorted(hex(x[0]) for x in fl)), fl, want)
    # a mesh too big for one polygon
    g = 300
    yy, xx = np.mgrid[0:g, 0:g].astype(np.float64)
    pos = np.c_[xx.ravel() - g / 2, np.zeros(g * g), yy.ravel() - g / 2]
    q = (np.arange(g - 1)[:, None] * g + np.arange(g - 1)[None, :]).ravel()
    idx = np.c_[q, q + g, q + 1, q + 1, q + g, q + g + 1].ravel()
    big = meshio.Scene('test')
    big.meshes = [meshio.Mesh('grid', pos, idx, uv=np.c_[xx.ravel() / g, yy.ravel() / g])]
    big.materials = {'': meshio.Material('')}
    n4 = ed.import_model(big, MB.ImportOptions('big', 'auto', 0))
    polys = [qq for m in FM.read_nud(doc.parts[n4].files['model.nud']) for qq in m.polygons]
    check('C a %d-vertex, %d-triangle mesh is split into polygons of at most 65535 vertices / indices (%d polygons, '
          'every triangle kept)' % (g * g, len(idx) // 3, len(polys)),
          (all(len(x.pos) <= 65535 and len(x.idx) <= 65535 for x in polys), sum(len(x.idx) for x in polys)),
          (True, len(idx)))
    if s4c:
        sm4shcommand(work, s4c, list(folders.values()), 'imported')
    return folders


def sm4shcommand(work, s4c, folders, what):
    """Sm4shCommand's own loaders (NudModel, Nut, Skeleton) on the folders"""
    exe = os.path.join(work, 'SseCheck.exe')
    if not os.path.exists(exe):
        refs = ['-r:' + os.path.join(s4c, x) for x in ('SM4SHCommand.exe',)] + \
               ['-r:%s/%s' % (MONO, x) for x in ('mscorlib.dll', 'System.dll', 'System.Core.dll')]
        r = subprocess.run(['dotnet', CSC, '-nologo', '-nowarn:1701,1702', '-out:' + exe, '-nostdlib'] + refs +
                           [os.path.join(HERE, 'sm4shcommand_check.cs')], capture_output=True, text=True)
        if not check('sm4shcommand_check.cs builds against Sm4shCommand (%s)' % s4c, r.returncode, 0):
            print(r.stdout[-2000:], r.stderr[-2000:])
            return
        run_dir = os.path.join(work, 'sm4shcommand_run')
        if os.path.exists(run_dir):
            shutil.rmtree(run_dir)
        os.makedirs(run_dir)
        for f in os.listdir(s4c):
            if f.endswith(('.exe', '.dll')):
                shutil.copyfile(os.path.join(s4c, f), os.path.join(run_dir, f))
        shutil.copyfile(exe, os.path.join(run_dir, 'SseCheck.exe'))
    run_dir = os.path.join(work, 'sm4shcommand_run')
    r = subprocess.run(['mono', os.path.join(run_dir, 'SseCheck.exe')] + folders, capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    for ln in lines:
        print('   ' + ln)
    want = {}
    for f in folders:
        ms = FM.read_nud(open(os.path.join(f, 'model.nud'), 'rb').read())
        polys = [p for m in ms for p in m.polygons]
        nb = len(FM.vbn_read(open(os.path.join(f, 'model.vbn'), 'rb').read())) if os.path.exists(
            os.path.join(f, 'model.vbn')) else 0
        want[os.path.basename(f)] = 'meshes %d polys %d verts %d tris %d bones %d' % (
            len(ms), len(polys), sum(p.nv for p in polys), sum(len(p.idx) // 3 if p.strip == 0x40 else 0 for p in polys),
            nb)
    got = {}
    for ln in lines:
        if ln.startswith('folder '):
            bits = ln.split()
            got[bits[1]] = ' '.join(bits[2:12])
            ok_tex = 'unresolved 0' in ln and 'bad 0' in ln
            check('Sm4shCommand opens %s %s: %s' % (what, bits[1], ' '.join(bits[2:])), ok_tex, True)
    check('Sm4shCommand\'s loaders agree with the editor\'s on every %s part (meshes, polygons, vertices, triangles, '
          'bones; exit %d)' % (what, r.returncode), (r.returncode, {k: got.get(k) for k in want}), (0, want))


# ---------------------------------------------------------------- D. parts from another stage
def copies(work, bf, jungle, yoshi, s4c):
    if not jungle:
        check('D parts from another stage: skipped (no 64Jungle given)', True)
        return
    doc = ST.StageDoc.load(bf)
    ed = E.Editor(doc, log=null_log)
    src = ST.StageDoc.load(jungle)
    rep = ed.copy_parts(src, ['dyr_MovePlate_01', 'stc_Plant_set', 'dyr_Barrel_set'])
    mp = doc.parts['dyr_MovePlate_01']
    cols = doc.part_collisions(mp)
    check('D 3 parts of Kongo Jungle 64 copied into Battlefield: files byte for byte (no texture id clash), '
          'animations with them',
          ([doc.parts[n].files == src.parts[n].files for n in ('dyr_MovePlate_01', 'stc_Plant_set', 'dyr_Barrel_set')],
           sorted(mp.anims), rep['textures']), ([True, True, True], sorted(src.parts['dyr_MovePlate_01'].anims), {}))
    check('D the moving platform\'s rigged collision came with it (subname = its folder; rig and drop-through flags, '
          'start point)', [(c.name, c.subname, c.flags, c.use_start, c.start) for c in cols],
          [(c.name, c.subname, c.flags, c.use_start, c.start) for c in src.part_collisions(src.parts['dyr_MovePlate_01'])])
    # the same part again: renamed, its collision renamed and re-linked
    ed.copy_parts(src, ['dyr_MovePlate_01'])
    mp2 = doc.parts.get('dyr_MovePlate_01_2')
    cols2 = doc.part_collisions(mp2) if mp2 else []
    check('D copied again: the folder renamed dyr_MovePlate_01_2, its collision renamed and rigged to it',
          (mp2 is not None, [(c.name, c.subname) for c in cols2]),
          (True, [('COL_00_MovingPlatform01_through_2', 'dyr_MovePlate_01_2')]))
    check('D after the copies: no check errors (texture ids unique per picture)',
          [i.text for i in ed.checks() if i.severity == 'error'], [])
    # a texture id clash: one of the stage's ids given to a different picture of the source
    target_id = doc.parts['stc_c_Ring_set'].texture_ids()[0]
    src2 = ST.StageDoc.load(yoshi or jungle)
    pname = next(n for n, p in src2.parts.items() if p.texture_ids())
    sp = src2.parts[pname]
    old_id = sp.texture_ids()[0]
    sp.files['model.nut'] = FM.nut_set_ids(sp.files['model.nut'], {old_id: target_id})
    sp.files['model.nud'] = FM.nud_retexture(sp.files['model.nud'], {old_id: target_id})
    pics_before = FM.nut_images(sp.files['model.nut'])
    rep = ed.copy_parts(src2, [pname])
    newname = rep['parts'][0][1]
    np_ = doc.parts[newname]
    nid = rep['textures'].get((newname, target_id))
    check('D a clashing texture id (0x%08X: another picture in the stage) renumbered: the .nut, the model\'s '
          'materials, the pictures unchanged' % target_id,
          (nid is not None and nid not in (target_id,), nid in np_.texture_ids(), nid in FM.nud_texture_ids(
              np_.files['model.nud']), target_id in FM.nud_texture_ids(np_.files['model.nud']),
           all(np.array_equal(pics_before[k if k != target_id else target_id], FM.nut_images(np_.files['model.nut'])[
               k if k != target_id else nid]) for k in pics_before)),
          (True, True, True, False, True))
    check('D after the clash: no check errors', [i.text for i in ed.checks() if i.severity == 'error'], [])
    # extra collisions picked by hand
    ed.copy_parts(src, [], True, [1])
    check('D a collision picked by hand copied (renamed on a clash)', doc.lvd.collisions[-1].name,
          'COL_00_Platform01_through_2')
    out = os.path.join(work, 'copied_bf')
    doc.save(out)
    back = ST.StageDoc.load(out)
    check('D saved and read back: %d parts, the .lvd byte for byte' % len(back.parts),
          (sorted(back.parts) == sorted(doc.parts), back.lvd.write() == doc.lvd.write()), (True, True))
    if s4c:
        sm4shcommand(work, s4c, [os.path.join(out, 'model', n) for n in ('dyr_MovePlate_01', 'stc_Plant_set',
                                                                          'dyr_MovePlate_01_2', newname)], 'copied')
    shutil.rmtree(out)
    # background copy
    ed2 = E.Editor(ST.StageDoc.load(bf), log=null_log)
    bn = ed2.background_copy('stc_c_Ring_set', 2)
    bp = ed2.doc.parts[bn]
    check('D a part copied as a far background: draw range 2, its own texture ids',
          (bp.draw_range, bool(set(bp.texture_ids()) & set(ed2.doc.parts['stc_c_Ring_set'].texture_ids()))), (2, False))


# ---------------------------------------------------------------- E. Sm4shCloneTool
def fixture_data(work, vstages, vparam, vui):
    d = os.path.join(work, 'data')
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(os.path.join(d, 'stage', 'melee'))
    os.makedirs(os.path.join(d, 'ui'))
    os.symlink(os.path.abspath(vparam), os.path.join(d, 'param'))
    os.symlink(os.path.abspath(os.path.join(vui, 'message')), os.path.join(d, 'ui', 'message'))
    for n in os.listdir(os.path.join(vstages, 'melee')):
        os.symlink(os.path.abspath(os.path.join(vstages, 'melee', n)), os.path.join(d, 'stage', 'melee', n))
    if os.path.isdir(os.path.join(vstages, 'end')):
        os.makedirs(os.path.join(d, 'stage', 'end'))
        for n in os.listdir(os.path.join(vstages, 'end')):
            os.symlink(os.path.abspath(os.path.join(vstages, 'end', n)), os.path.join(d, 'stage', 'end', n))
    # stage-select icons for Battlefield (synthetic: the tests have no UI dump of them)
    a = np.zeros((128, 256, 4), np.uint8)
    a[..., 2] = 200
    a[..., 3] = 255
    for st in ('stage_10', 'stage_00', 'stage_30'):
        p = os.path.join(d, 'ui', 'replace', 'stage', st)
        os.makedirs(p)
        open(os.path.join(p, '%s_BattleField_f.nut' % st), 'wb').write(nut.write_ntwu([(0x2800F000 + len(st), 0x33,
                                                                                          a)]))
    p = os.path.join(d, 'ui', 'replace', 'append', 'stage', 'stage_13')
    os.makedirs(p)
    open(os.path.join(p, 'stage_13_BattleField_f.nut'), 'wb').write(nut.write_ntwu([(0x2800634B, 0x33, a)]))
    return d


def project_checks(work, vstages, vparam, vui, exe):
    data = fixture_data(work, vstages, vparam, vui)
    out = os.path.join(work, 'project')
    if os.path.exists(out):
        shutil.rmtree(out)
    logs = []
    proj = PJ.new_project(out, data, exe)
    proj.log = logs.append
    doc = proj.open_vanilla('BattleField_f')
    ed = E.Editor(doc, log=logs.append)
    sc = meshio.load(os.path.join(work, 'models', 'scene.obj'))
    iname = ed.import_model(sc, MB.ImportOptions('island', 'auto', 0, 1.0, (0, 0, 0), (0, 60, 0)))
    ed.collision_from_part(iname)
    ed.move_point('spawn', 0, -42, 24.23)
    ed.copy_parts(ST.StageDoc.load(os.path.join(vstages, 'melee', '64Jungle')), ['dyr_MovePlate_01']) \
        if os.path.isdir(os.path.join(vstages, 'melee', '64Jungle')) else None
    import hazard_checks as HC                           # (1.7) the clone gets hazards: P checks them in game below
    HC.add_hazards(ed)
    import motion19_checks as MC19                       # (1.9) the clone gets animations on events: S in game below
    names19 = MC19.add_motion19(ed)
    import v110_checks as V110                           # (1.10) the clone gets a tornado: W checks it in game below
    V110.add_110(ed)
    import v111_checks as V111                           # (1.11) the clone gets rules: Z checks them in game below
    V111.add_111(ed)
    want_files = doc.to_files(rename=('BattleField_f', 'EditedField'))
    spec = proj.save_as_clone(doc, 'EditedField', 'Edited Field', 2, None, bool(exe))
    folder = proj.clone_folder('EditedField')
    got = tree_hash(folder)
    check('E a new stage clone EditedField (cosmetic 0x%X) from vanilla Battlefield with the edits: its package folder '
          'is the edited stage, file names renamed (%d files)' % (spec['cosmetic'], len(want_files)),
          got == {k.replace('/', os.sep): hashlib.sha1(v).hexdigest() for k, v in want_files.items()})
    reg = PJ.R.load_project(out)['registry']
    check('E the project lists the stage clone (Sm4shCloneTool\'s registry): EditedField from BattleField_f, page 2',
          [(s['name'], s['source'], s['page']) for s in reg['stages']], [('EditedField', 'BattleField_f', 2)])
    pkg = os.path.join(out, 'INSTALL_TO_data')
    check('E Sm4shCloneTool\'s files of the clone: ui_stage_db.bin, melee.msbt, its icons',
          [os.path.exists(os.path.join(pkg, *p.split('/'))) for p in (
              'param/ui/ui_stage_db.bin', 'ui/message/melee.msbt', 'ui/replace/stage/stage_10/stage_10_EditedField.nut',
              'ui/replace/append/stage/stage_13/stage_13_EditedField.nut')], [True] * 4)
    if exe:
        from sm4shclonetool import exe as X
        rpx = os.path.join(out, 'INSTALL_TO_code', 'cross_f.rpx')
        info = X.inspect(rpx) if os.path.exists(rpx) else {}
        check('E the executable patched with the clone\'s stage kind (its marker lists EditedField)',
              (info.get('state'), [s['name'] for s in info.get('registry', {}).get('stages', [])]),
              ('patched', ['EditedField']))
        if 'dyr_MovePlate_01' in doc.parts:            # (1.4) M. motion: the bound platform moves in game
            import motion_checks as MC
            MC.motion_checks(check, doc, rpx, folder, work)
        HC.hazard_game_checks(check, doc, rpx, folder)   # (1.7) P. the hazards in game
        HC.hazard18_game_checks(check, rpx, folder)      # (1.8) R. Sm4shCloneTool 2.7's hazards in game
        MC19.motion19_game_checks(check, rpx, folder, names19)   # (1.9) S. Sm4shCloneTool 2.8's animations in game
        V110.v110_game_checks(check, rpx, folder)       # (1.10) W. Sm4shCloneTool 2.9's tornado in game
        V111.v111_game_checks(check, rpx, folder)       # (1.11) Z. Sm4shCloneTool 2.10's logic in game
    # reopen
    proj = PJ.Project(out, log=logs.append)
    doc2 = proj.open_clone('EditedField')
    check('E the clone reopens as it was saved (every file)', doc2.to_files() == want_files)
    # edit: delete a part, move a point; save
    ed2 = E.Editor(doc2, log=logs.append)
    ed2.delete_part('stc_moon__set')
    ed2.move_point('respawn', 0, 5, 75)
    before = tree_hash(out)
    proj.save(doc2)
    nudp = os.path.join(folder, 'model', 'stc_moon__set', 'model.nud')
    check('E saved again: the removed part kept as a hidden model (an install over an older one can\'t remove its '
          'folder), noted in sm4sheasystageeditor.json',
          (os.path.exists(nudp) and FM.nud_is_hidden(open(nudp, 'rb').read()),
           PJ.Project(out).side()['stages']['melee/EditedField']['removed']), (True, ['stc_moon__set']))
    doc3 = proj.open_clone('EditedField')
    check('E reopened: the removed part isn\'t listed, the respawn moved',
          ('stc_moon__set' in doc3.parts, (doc3.lvd.respawns[0].x, doc3.lvd.respawns[0].y)), (False, (5.0, 75.0)))
    # a save that fails part way: the project folder as it was
    before = tree_hash(out)
    real = proj._write_stage

    def broken(doc, name, fresh=False):
        real(doc, name, fresh)
        raise RuntimeError('a test failure after writing')
    proj._write_stage = broken
    ed3 = E.Editor(doc3, log=logs.append)
    ed3.move_point('spawn', 1, 33, 24.23)
    try:
        proj.save(doc3)
        failed = False
    except RuntimeError:
        failed = True
    proj._write_stage = real
    check('E a save that fails after writing is rolled back: the project folder byte for byte as before',
          (failed, tree_hash(out) == before), (True, True))
    # build (Sm4shCloneTool's), with the stage saved in it
    summary = proj.build(doc3)
    check('E Build: Sm4shCloneTool\'s build of the project with the stage saved in the same transaction (%s)'
          % '; '.join(summary.get('checks', [])[:2]),
          ST.StageDoc.load(folder).lvd.spawns[1].x, 33.0)
    # a clone of the clone
    doc4 = proj.open_clone('EditedField')
    spec2 = proj.save_as_clone(doc4, 'EditedField2', 'Edited Field 2', 2, None, bool(exe))
    reg = PJ.R.load_project(out)['registry']
    check('E a clone of the clone: EditedField2 (cosmetic 0x%X) from EditedField, its folder the same stage' %
          spec2['cosmetic'], ([s['name'] for s in reg['stages']], ST.StageDoc.load(proj.clone_folder('EditedField2'))
                              .lvd.write() == doc4.lvd.write()), (['EditedField', 'EditedField2'], True))
    open(os.path.join(work, 'project_log.txt'), 'w').write('\n'.join(map(str, logs)))
    if exe:                                # (1.9) T. the Master & packs tab with the project's build
        MC19.master_gui(check, work, out, data, exe)
    shutil.rmtree(out)                     # disk space: the project's two clones and executable
    return out, data


# ---------------------------------------------------------------- H. playback
def playback(stages):
    from sm4sheasystageeditor import lighting, render as RD, timing
    bf = ST.StageDoc.load(stages['BattleField_f'])
    L = lighting.Lights(bf.files)
    check('H Battlefield\'s lighting: animation/light.bin, 7203 frames, a record every 3', (L.kind, L.frames, L.step),
          ('animated', 7203, 3))
    a, b = L.light_set(4, 0), L.light_set(4, 945)
    check('H light set 4 (the ring\'s) changes over the day: night at 0 dimmer than midday (945)',
          sum(sum(c) for _d, c in a[1]) < sum(sum(c) for _d, c in b[1]), True)
    check('H a light\'s direction points towards it (from above for the main lights)', all(d[1] > 0 for d, _c in b[1][:1]),
          True)
    els = timing.elements(bf, L)
    names = [e.label for e in els]
    check('H Battlefield\'s timeline: lighting, part animations, material curves (colour, fade, UV scroll, texture '
          'swaps), the ambient sounds, and what the game times',
          ['Lighting (day / night)' in names, any('dyr_n1_sunset_set: material (fade)' in n for n in names),
           any('texture swaps' in n and 'UV scroll' in n for n in names), 'Ambient sounds (not played)' in names,
           sum(e.by_game for e in els) >= 2, timing.length(els)], [True, True, True, True, True, 7203])
    snd = next(e for e in els if e.label.startswith('Ambient'))
    check('H the ambient sounds\' frames (sound/sequence.bin): 0, 3120, 5040, 5760, looping at 7200',
          (snd.markers, snd.length), ([0, 3120, 5040, 5760], 7200))
    pm = RD.PartModel(bf.parts['dyr_n1_sunset_set'])
    bt = next(x for x in pm.batches if x.anim)
    check('H the sunset backdrop: faded out at frame 0 (night), shown later (its NU_effColorGain)',
          (bt.at(0)[0][3] <= 0.001, max(bt.at(f)[0][3] for f in range(0, 7200, 150)) > 0.1), (True, True))
    pm = RD.PartModel(bf.parts['stc_s_ring_kusa_set'])
    sw = [x for x in pm.batches if x.anim and x.anim.get('pattern')]
    texs = {x.at(f)[2] for x in sw for f in range(0, 120)}
    check('H the grass\'s texture swaps: several textures over 2 seconds, each in the part\'s .nut',
          (len(texs) > 2, texs <= set(bf.parts['stc_s_ring_kusa_set'].texture_ids())), (True, True))
    pm = RD.PartModel(bf.parts['dyr_m_SKY_DOME_set'])
    uvs = {x.at(f)[1] for x in pm.batches if x.anim and x.anim.get('uv') for f in (0, 1800, 3600)}
    check('H the sky dome\'s UV scrolling changes over time', len(uvs) > 1, True)
    check('H looping on an element\'s own length; held on its last frame without loop',
          (RD.wrap(1300, 1201), RD.wrap(1300, 1201, False), RD.wrap(5, 1)), (99, 1200, 0))
    if '64Jungle' in stages:
        j = ST.StageDoc.load(stages['64Jungle'])
        L2 = lighting.Lights(j.files)
        els = timing.elements(j, L2)
        mp = RD.PartModel(j.parts['dyr_MovePlate_01'])
        p0, p1 = mp.bone_matrices(0)[0][:3, 3], mp.bone_matrices(250)[0][:3, 3]
        check('H Kongo Jungle 64: fixed lighting (render/light_set_param.bin), the moving platform\'s 499-frame loop '
              'moves its bone, the birds\' texture swaps',
              (L2.kind, L2.light_set(4, 0) is not None, next(e.length for e in els if e.label ==
                                                              'dyr_MovePlate_01: animation'),
               bool(np.abs(p0 - p1).max() > 1), any('dyr_Bird_L_set: material (texture swaps)' == e.label for e in els)),
              ('static', True, 499, True, True))
        mp_an = j.parts['dyr_MovePlate_01'].animation()
        check('H (1.5) a bone animation loops as the game plays it: every frame count - 1 frames (Kongo Jungle 64\'s '
              'platform: 500 frames, its last a copy of its first, a 499-frame loop): frame 499 shows frame 0',
              (RD.motion_frame(499, mp_an.frames), RD.motion_frame(500, mp_an.frames), bool(np.allclose(
                  mp.bone_matrices(499)[0], mp.bone_matrices(0)[0]))), (0, 1, True))


# ---------------------------------------------------------------- F. the command line
def cli_checks(work, bf, jungle):
    py = sys.executable
    cli = os.path.join(TOOL, 'cli.py')
    r = subprocess.run([py, cli, 'info', '--stage', bf], capture_output=True, text=True)
    check('F cli info (exit %d): parts and collisions listed' % r.returncode,
          (r.returncode, 'stc_c_Ring_set' in r.stdout, 'COL_00_Floor01' in r.stdout), (0, True, True))
    out = os.path.join(work, 'cli_import')
    r = subprocess.run([py, cli, 'import', '--stage', bf, '--model', os.path.join(work, 'models', 'scene_bin.fbx'),
                        '--name', 'cliisland', '--move', '0,60,0', '--collision', '--out', out], capture_output=True,
                       text=True)
    ok = r.returncode == 0 and os.path.exists(os.path.join(out, 'model', 'stc_cliisland_set', 'model.nud'))
    check('F cli import an FBX with collision into a folder (exit %d)' % r.returncode, ok)
    if jungle:
        out2 = os.path.join(work, 'cli_copy')
        r = subprocess.run([py, cli, 'copy', '--stage', bf, '--from', jungle, '--parts', 'dyr_MovePlate_02',
                            '--out', out2], capture_output=True, text=True)
        check('F cli copy a part (exit %d)' % r.returncode, (r.returncode, os.path.isdir(
            os.path.join(out2, 'model', 'dyr_MovePlate_02'))), (0, True))
    r = subprocess.run([py, cli, 'check', '--stage', out], capture_output=True, text=True)
    check('F cli check on the imported stage (exit %d: no errors)' % r.returncode, r.returncode, 0)
    for d in (out, os.path.join(work, 'cli_copy')):
        if os.path.isdir(d):
            shutil.rmtree(d)


# ---------------------------------------------------------------- G. the window
def gui_shots(work, data, exe, shots):
    proj = os.path.join(work, 'gui_project')
    if os.path.exists(proj):
        shutil.rmtree(proj)
    gw = os.path.join(work, 'gui_work')
    os.makedirs(gw, exist_ok=True)
    env = dict(os.environ, HOME=gw)
    cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24', sys.executable, os.path.join(TOOL, 'editor.py'),
           '--project', proj, '--data', data, '--vanilla', 'BattleField_f', '--shots', shots, '--shot-work', gw]
    if exe:
        cmd[cmd.index('--vanilla'):cmd.index('--vanilla')] = ['--exe', exe]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=900)
    pngs = sorted(f for f in os.listdir(shots) if f.endswith('.png')) if os.path.isdir(shots) else []
    log = open(os.path.join(shots, 'shots_log.txt')).read() if os.path.exists(os.path.join(shots, 'shots_log.txt')) \
        else r.stderr[-2000:]
    check('G the window\'s screenshots (%d): %s' % (len(pngs), ', '.join(pngs)), (r.returncode, len(pngs) >= 24),
          (0, True))
    check('G the screenshot run\'s edits: imported, copied, saved as a new clone',
          ['imported stc_floating_island_set' in log, 'copied {' in log, 'saved as clone EditedField' in log],
          [True, True, True])
    lc = os.path.join(shots, 'layout_check.txt')
    probs = open(lc).read().splitlines() if os.path.exists(lc) else ['(no layout check: %s)' % r.stderr[-400:]]
    sizes = [ln for ln in log.splitlines() if ln.startswith('layout ') and ln.endswith(': checked')]
    check('G the layout check: the window (every Properties page, the Settings tab) and the dialogs at 1280x720, '
          '1366x768 and 1920x1080, normal and large text / high contrast: nothing cut off, overlapping, off-screen, '
          'bigger than the screen or out of tab order (%d sizes checked)%s' % (
              len(sizes), ''.join('\n     ' + p for p in probs[:20])), (len(sizes), len(probs)), (6, 0))


# ---------------------------------------------------------------- I. the settings
def settings_checks(work, data):
    sw = os.path.join(work, 'settings_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    project = os.path.join(sw, 'project')
    PJ.new_project(project, data)                       # a project to open (the test never changes it)
    env = dict(os.environ, HOME=sw)
    cmd = [sys.executable, os.path.join(HERE, 'settings_test.py'), project,
           os.path.join(data, 'stage', 'melee', 'BattleField_f'), sw]
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('I the settings test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                              ': ' + r.stderr[-600:]),
          (r.returncode, '0 failed' in r.stdout, len(lines) >= 20), (0, True, True))
    shutil.rmtree(sw, ignore_errors=True)


# ---------------------------------------------------------------- L. the Scene panel and the grid (1.3)
def scene_gui_checks(work, data, jungle):
    if not jungle:
        check('L the Scene panel test needs Kongo Jungle 64', False)
        return
    sw = os.path.join(work, 'scene_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    project = os.path.join(sw, 'project')
    PJ.new_project(project, data)
    env = dict(os.environ, HOME=sw)
    cmd = [sys.executable, os.path.join(HERE, 'scene_gui_test.py'), project,
           os.path.join(data, 'stage', 'melee', os.path.basename(jungle)), sw]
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
    check('L the Scene panel and grid test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                         ': ' + r.stderr[-600:]),
          (r.returncode, '0 failed' in r.stdout, len(lines) >= 25), (0, True, True))
    shutil.rmtree(sw, ignore_errors=True)


def v110_gui(work, data):
    """Y. (1.10) v110_gui_test.py under xvfb: a new project with Battlefield and Kongo Jungle 64"""
    import motion19_checks as MC19
    from sm4sheasystageeditor import project as PJ
    sw = os.path.join(work, 'v110_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    project = os.path.join(sw, 'project')
    PJ.new_project(project, data, None)
    MC19._gui(check, [sys.executable, os.path.join(HERE, 'v110_gui_test.py'), project, sw], 900,
              'Y the window\'s 1.10 test (the Take parts preview, labels, hide by group, restarts, the tornado path)')
    shutil.rmtree(sw)


def hyrule_checks(work, bf, exe):
    """H. (1.11) Hyrule Castle 64's own folder ($SM4SHEASYSTAGEEDITOR_HYRULE64, or a folder named Hyrule64_f in
    $SM4SHEASYSTAGEEDITOR_RENDER_STAGES), run with python -I under xvfb (the user's game files)"""
    import render_checks as RC
    cands = [os.environ.get('SM4SHEASYSTAGEEDITOR_HYRULE64', '')] + \
        os.environ.get('SM4SHEASYSTAGEEDITOR_RENDER_STAGES', '').split(os.pathsep)
    src = next((f for f in cands if f and os.path.isdir(f) and
                (os.path.basename(f.rstrip(os.sep)) == 'Hyrule64_f' or f == cands[0])), None)
    if src is None:
        check('H (skipped: no Hyrule Castle 64 folder: $SM4SHEASYSTAGEEDITOR_HYRULE64)', True)
        return
    wd = os.path.join(work, 'hyrule')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    ed_dir = os.path.dirname(HERE)
    cmd = RC.isolated(os.path.join(HERE, 'hyrule_checks.py'), [src, bf, wd, exe or '', ed_dir,
                                                                os.path.dirname(ed_dir)])
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1500, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:], ln.startswith('ok  '))
    check('H Hyrule Castle 64\'s checks ran to their end under python -I (exit %d)%s'
          % (r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-600:]), (r.returncode, len(lines) >= 6),
          (0, True))


def v111_gui(work, data, vstages):
    """G2. (1.11) v111_gui_test.py under xvfb, python -I (the user's stage folders from the environment are given on
    its command line): a new project with Battlefield and Kongo Jungle 64"""
    import render_checks as RC
    from sm4sheasystageeditor import project as PJ
    sw = os.path.join(work, 'v111_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    project = os.path.join(sw, 'project')
    PJ.new_project(project, data, None)
    extra = [f for f in [os.environ.get('SM4SHEASYSTAGEEDITOR_SMASHVILLE', ''),
                         os.environ.get('SM4SHEASYSTAGEEDITOR_HYRULE64', '')] +
             os.environ.get('SM4SHEASYSTAGEEDITOR_RENDER_STAGES', '').split(os.pathsep) if f and os.path.isdir(f)]
    mm = os.path.join(vstages, 'lvd_only', 'melee', 'MarioMaker_f')
    cmd = RC.isolated(os.path.join(HERE, 'v111_gui_test.py'), [project, sw, mm] + sorted(set(extra)))
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1500, env=dict(os.environ, HOME=sw))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G2 the window\'s 1.11 test (the Logic tab, layouts, labels, the models\' gizmo, click to place) ran to its '
          'end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) > 8), (0, True))
    shutil.rmtree(sw)


def v112(work, data, bf, exe, shots):
    """P2 / T2. (1.12) paired gimmicks and the Miiverse template, on the user's own vanilla stage folders
    ($SM4SHEASYSTAGEEDITOR_VANILLA_STAGES: a folder with melee/<Name>/), python -I (their files), skipped cleanly
    without them; the window's part (v112_gui_test.py) on a project whose data folder links Battlefield, 75m and
    Miiverse"""
    import render_checks as RC
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if not (van and os.path.isdir(os.path.join(van, 'melee'))):
        check('P2 / T2 (skipped: no vanilla stage folders: $SM4SHEASYSTAGEEDITOR_VANILLA_STAGES)', True)
        return
    wd = os.path.join(work, 'v112')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    ed_dir = os.path.dirname(HERE)
    r = subprocess.run(RC.isolated(os.path.join(HERE, 'v112_checks.py'), [van, bf, wd, exe or '', ed_dir,
                                                                          os.path.dirname(ed_dir)]),
                       capture_output=True, text=True, timeout=2400, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': got')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('P2 / T2 the 1.12 checks ran to their end under python -I (exit %d)%s'
          % (r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]), (r.returncode, len(lines) >= 10),
          (0, True))
    need = [n for n in ('XDonkey', 'Miiverse') if os.path.isdir(os.path.join(van, 'melee', n))]
    if len(need) < 2:
        check('G3 (skipped: the window test needs 75m and Miiverse in $SM4SHEASYSTAGEEDITOR_VANILLA_STAGES)', True)
        return
    from sm4sheasystageeditor import project as PJ
    d2 = os.path.join(wd, 'data')
    os.makedirs(os.path.join(d2, 'stage', 'melee'))
    for n in ('param', 'ui'):
        if os.path.exists(os.path.join(data, n)):
            os.symlink(os.path.abspath(os.path.join(data, n)), os.path.join(d2, n))
    os.symlink(os.path.abspath(bf), os.path.join(d2, 'stage', 'melee', 'BattleField_f'))
    for n in ('XDonkey', 'Miiverse', 'Kalos'):
        if os.path.isdir(os.path.join(van, 'melee', n)):
            os.symlink(os.path.join(van, 'melee', n), os.path.join(d2, 'stage', 'melee', n))
    project = os.path.join(wd, 'project')
    PJ.new_project(project, d2, None)
    out = shots or os.path.join(wd, 'shots')
    cmd = RC.isolated(os.path.join(HERE, 'v112_gui_test.py'), [project, os.path.join(wd, 'gui'), out])
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1500, env=dict(os.environ, HOME=wd))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G3 the window\'s 1.12 test (Take parts\' paired gimmick, New from template) ran to its end (exit %d)%s'
          % (r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]), (r.returncode, len(lines) >= 5),
          (0, True))
    shutil.rmtree(wd, ignore_errors=True)


def v112b_gui(work, data, shots):
    """G4. (1.12) v112b_gui_test.py under xvfb: imports of very different sizes always seen, W / A / S / D, Q / E, the
    spawns and points hidden by default"""
    from sm4sheasystageeditor import project as PJ
    sw = os.path.join(work, 'v112b_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    project = os.path.join(sw, 'project')
    PJ.new_project(project, data, None)
    cmd = [sys.executable, os.path.join(HERE, 'v112b_gui_test.py'), project, sw, shots or os.path.join(sw, 'shots')]
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200, env=dict(os.environ, HOME=sw))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G4 the window\'s 1.12 editing test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                            ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) >= 8), (0, True))
    shutil.rmtree(sw, ignore_errors=True)


def v113(work, data, bf, exe, s4c):
    """(1.13) v113_checks.py under python -I (the user's stage folders): animated imports, the drawing settings, 75m,
    attaching, several selected, turns saved, StageEdit's sets, the Omega texture ids"""
    import render_checks as RC
    wd = os.path.join(work, 'v113')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    r = subprocess.run(RC.isolated(os.path.join(HERE, 'v113_checks.py'), [
        wd, bf, data, exe or '', s4c or '', os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')]),
        capture_output=True, text=True, timeout=3600, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': got')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('AN-SE the 1.13 checks ran to their end under python -I (exit %d)%s' % (
        r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]), (r.returncode, len(lines) >= 20), (0, True))
    shutil.rmtree(wd, ignore_errors=True)


def v113_gui(work, data, shots):
    """G5. (1.13) v113_gui_test.py under xvfb (python -I: the user's stage folders): an animated import through the
    dialog, the clips in Properties, the outline, box selection, several selected dragged, attaching, the rotation
    sphere, depth picking and Alt+click, the camera's reset, the drawing settings applied at once, 75m in the view"""
    import render_checks as RC
    from sm4sheasystageeditor import project as PJ
    sw = os.path.join(work, 'v113_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    d2 = os.path.join(sw, 'data')
    os.makedirs(os.path.join(d2, 'stage', 'melee'))
    for n in ('param', 'ui'):
        if os.path.exists(os.path.join(data, n)):
            os.symlink(os.path.abspath(os.path.join(data, n)), os.path.join(d2, n))
    for n in os.listdir(os.path.join(data, 'stage', 'melee')):
        os.symlink(os.path.abspath(os.path.join(data, 'stage', 'melee', n)), os.path.join(d2, 'stage', 'melee', n))
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if van and os.path.isdir(os.path.join(van, 'melee', 'XDonkey')) and \
            not os.path.exists(os.path.join(d2, 'stage', 'melee', 'XDonkey')):
        os.symlink(os.path.join(van, 'melee', 'XDonkey'), os.path.join(d2, 'stage', 'melee', 'XDonkey'))
    project = os.path.join(sw, 'project')
    PJ.new_project(project, d2, None)
    cmd = RC.isolated(os.path.join(HERE, 'v113_gui_test.py'), [project, sw, shots or os.path.join(sw, 'shots')])
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400, env=dict(os.environ, HOME=sw))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G5 the window\'s 1.13 test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                   ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) >= 15), (0, True))
    shutil.rmtree(sw, ignore_errors=True)


def v114(work, exe):
    """(1.14) v114_checks.py under python -I (the user's stage folders and executable): the stages' own code in the
    emulator against the hand-traced numbers (Kalos, 75m, Palutena's Temple), the preview track in the editor, the
    cache, the gimmick looks, the enemy spawns"""
    import render_checks as RC
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if not (exe and van and os.path.isdir(os.path.join(van, 'melee', 'XDonkey'))):
        check('EM-EN the 1.14 checks (skipped: they need the game\'s cross_f.rpx and its stage folders '
              '($SM4SHEASYSTAGEEDITOR_VANILLA_STAGES))', True)
        return
    wd = os.path.join(work, 'v114')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    r = subprocess.run(RC.isolated(os.path.join(HERE, 'v114_checks.py'), [wd, van, exe]),
                       capture_output=True, text=True, timeout=3600, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': got')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('EM-EN the 1.14 checks ran to their end under python -I (exit %d)%s' % (
        r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]), (r.returncode, len(lines) >= 25), (0, True))
    shutil.rmtree(wd, ignore_errors=True)


def v114_gui(work, data, shots, exe):
    """G6. (1.14) v114_gui_test.py under xvfb (python -I): a game stage's code run when it opens (75m, Kalos), the
    gimmick looks' dialog, the enemy spawns, screenshots 61 - 66"""
    import render_checks as RC
    from sm4sheasystageeditor import project as PJ
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if not (exe and van and os.path.isdir(os.path.join(van, 'melee'))):
        check('G6 the window\'s 1.14 test (skipped: it needs the game\'s cross_f.rpx and its stage folders)', True)
        return
    sw = os.path.join(work, 'v114_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    d2 = os.path.join(sw, 'data')
    os.makedirs(os.path.join(d2, 'stage', 'melee'))
    for n in ('param', 'ui'):
        if os.path.exists(os.path.join(data, n)):
            os.symlink(os.path.abspath(os.path.join(data, n)), os.path.join(d2, n))
    for n in ('XDonkey', 'Kalos', 'BattleField_f', 'XDolpic', 'Angeland', 'Wrecking', 'Windyhill', 'Pacland',
              'MarioMaker_f'):
        if os.path.isdir(os.path.join(van, 'melee', n)):
            os.symlink(os.path.join(van, 'melee', n), os.path.join(d2, 'stage', 'melee', n))
    project = os.path.join(sw, 'project')
    PJ.new_project(project, d2, None)
    cmd = RC.isolated(os.path.join(HERE, 'v114_gui_test.py'), [project, sw, exe, shots or os.path.join(sw, 'shots')])
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400, env=dict(os.environ, HOME=sw))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G6 the window\'s 1.14 test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                   ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) >= 12), (0, True))
    shutil.rmtree(sw, ignore_errors=True)


def _v115_data(sw, data):
    """a data folder for the 1.15 checks: the user's param / ui, BattleField_f, 64Jungle and other/StageEdit"""
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    d2 = os.path.join(sw, 'data')
    os.makedirs(os.path.join(d2, 'stage', 'melee'))
    os.makedirs(os.path.join(d2, 'stage', 'other'))
    for n in ('param', 'ui'):
        if os.path.exists(os.path.join(data, n)):
            os.symlink(os.path.abspath(os.path.join(data, n)), os.path.join(d2, n))
    for n in ('BattleField_f', '64Jungle'):
        if os.path.isdir(os.path.join(van, 'melee', n)):
            os.symlink(os.path.join(van, 'melee', n), os.path.join(d2, 'stage', 'melee', n))
    os.symlink(os.path.join(van, 'other', 'StageEdit'), os.path.join(d2, 'stage', 'other', 'StageEdit'))
    return d2


def v116(work, exe):
    """(1.16) v116_checks.py under python -I (the user's stage folders and executable)"""
    import render_checks as RC
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if not (exe and van and os.path.isdir(os.path.join(van, 'melee', 'XEmblem'))):
        check('SC-WA the 1.16 checks (skipped: they need the game\'s cross_f.rpx and its stage folders '
              '($SM4SHEASYSTAGEEDITOR_VANILLA_STAGES))', True)
        return
    wd = os.path.join(work, 'v116')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    r = subprocess.run(RC.isolated(os.path.join(HERE, 'v116_checks.py'), [wd, van, exe]),
                       capture_output=True, text=True, timeout=5400, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': got')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('SC-WA the 1.16 checks ran to their end under python -I (exit %d)%s' % (
        r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]), (r.returncode, len(lines) >= 30), (0, True))
    shutil.rmtree(wd, ignore_errors=True)


def v116_gui(work, data, shots, exe):
    """G8. (1.16) v116_gui_test.py under xvfb (python -I): Castle Siege's forms, the Forms panel, Mushroom Kingdom U's
    area change, Kalos's event forced, the bake; screenshots 77 - 83"""
    import render_checks as RC
    from sm4sheasystageeditor import project as PJ
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if not (exe and van and os.path.isdir(os.path.join(van, 'melee', 'XEmblem'))):
        check('G8 the window\'s 1.16 test (skipped: it needs the game\'s cross_f.rpx and its stage folders)', True)
        return
    sw = os.path.join(work, 'v116_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    d2 = os.path.join(sw, 'data')
    os.makedirs(os.path.join(d2, 'stage', 'melee'))
    for n in ('param', 'ui'):
        if os.path.exists(os.path.join(data, n)):
            os.symlink(os.path.abspath(os.path.join(data, n)), os.path.join(d2, n))
    for n in ('XEmblem', 'MarioU', 'Kalos', 'BattleField_f'):
        if os.path.isdir(os.path.join(van, 'melee', n)):
            os.symlink(os.path.join(van, 'melee', n), os.path.join(d2, 'stage', 'melee', n))
    project = os.path.join(sw, 'project')
    PJ.new_project(project, d2, None)
    cmd = RC.isolated(os.path.join(HERE, 'v116_gui_test.py'), [project, sw, exe, shots or os.path.join(sw, 'shots')])
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=dict(os.environ, HOME=sw))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G8 the window\'s 1.16 test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                   ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) >= 18), (0, True))
    shutil.rmtree(sw, ignore_errors=True)


V117_STAGES = ('Miiverse', 'BattleField_f', 'Kalos', '64Jungle', 'XDonkey')


def _v117_data(sw, data, vparam=None, vui=None):
    """(1.17) a data folder: the user's param / ui (their stage-select pictures: Blank Stage A is saved as a clone of
    Miiverse) and the stages the checks take parts from"""
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    d2 = os.path.join(sw, 'data')
    os.makedirs(os.path.join(d2, 'stage', 'melee'))
    for n, given in (('param', vparam), ('ui', vui)):
        src = given if given and os.path.isdir(given) else os.path.join(data, n)
        if os.path.exists(src):
            os.symlink(os.path.abspath(src), os.path.join(d2, n))
    for n in V117_STAGES:
        f = os.path.join(van, 'melee', n) if van else ''
        if not os.path.isdir(f):
            f = os.path.join(data, 'stage', 'melee', n)
        if os.path.isdir(f):
            os.symlink(os.path.abspath(f), os.path.join(d2, 'stage', 'melee', n))
    return d2


def v117(work, data, vparam=None, vui=None):
    """(1.17) v117_checks.py under python -I: placing parts with the mouse (the ghost against the placement), the
    recent list, Blank Stage A, models moved between layers (saved and read back)"""
    import render_checks as RC
    wd = os.path.join(work, 'v117')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    d2 = _v117_data(wd, data, vparam, vui)
    if not os.path.isdir(os.path.join(d2, 'stage', 'melee', 'BattleField_f')):
        check('RL-LY the 1.17 checks (skipped: no BattleField_f)', True)
        return
    r = subprocess.run(RC.isolated(os.path.join(HERE, 'v117_checks.py'), [os.path.join(wd, 'w'), d2]),
                       capture_output=True, text=True, timeout=3600, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': got')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('RL-LY the 1.17 checks ran to their end under python -I (exit %d)%s' % (
        r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]), (r.returncode, len(lines) >= 40), (0, True))
    shutil.rmtree(wd, ignore_errors=True)


def v117_gui(work, data, shots, vparam=None, vui=None):
    """G9. (1.17) v117_gui_test.py under xvfb (python -I): the Parts palette, the ghost following the mouse, clicks
    placing, undo, Esc / right click, More parts, the list kept, an import placed, the template button, the layer
    shown, models moved between layers; screenshots 84 - 91"""
    import render_checks as RC
    from sm4sheasystageeditor import project as PJ
    sw = os.path.join(work, 'v117_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    d2 = _v117_data(sw, data, vparam, vui)
    if not os.path.isdir(os.path.join(d2, 'stage', 'melee', 'BattleField_f')):
        check('G9 the window\'s 1.17 test (skipped: no BattleField_f)', True)
        return
    project = os.path.join(sw, 'project')
    PJ.new_project(project, d2, None)
    cmd = RC.isolated(os.path.join(HERE, 'v117_gui_test.py'), [project, sw, shots or os.path.join(sw, 'shots')])
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=dict(os.environ, HOME=sw))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G9 the window\'s 1.17 test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                   ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) >= 30), (0, True))
    shutil.rmtree(sw, ignore_errors=True)


def v115(work, data, exe):
    """(1.15) v115_checks.py under python -I: the Stage Builder's parts against the game's own builder code (StageEdit
    run in the emulator), the editor's builder edits, what they make, a stage clone saved with them"""
    import render_checks as RC
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if not (exe and van and os.path.isdir(os.path.join(van, 'other', 'StageEdit'))):
        check('GR-SV the 1.15 checks (skipped: they need the game\'s cross_f.rpx and its stage folders with '
              'other/StageEdit ($SM4SHEASYSTAGEEDITOR_VANILLA_STAGES))', True)
        return
    wd = os.path.join(work, 'v115')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    os.makedirs(wd)
    d2 = _v115_data(wd, data)
    r = subprocess.run(RC.isolated(os.path.join(HERE, 'v115_checks.py'), [os.path.join(wd, 'w'), d2, exe]),
                       capture_output=True, text=True, timeout=3600, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': got')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('GR-SV the 1.15 checks ran to their end under python -I (exit %d)%s' % (
        r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-800:]), (r.returncode, len(lines) >= 28), (0, True))
    shutil.rmtree(wd, ignore_errors=True)


def v115_gui(work, data, shots):
    """G7. (1.15) v115_gui_test.py under xvfb (python -I): the Stage Builder palette, drawing, placing, Properties, the
    Scene tree, the menus, undo, the checks, saved and opened again, a block; screenshots 67 - 76"""
    import render_checks as RC
    from sm4sheasystageeditor import project as PJ
    van = os.environ.get('SM4SHEASYSTAGEEDITOR_VANILLA_STAGES', '')
    if not (van and os.path.isdir(os.path.join(van, 'other', 'StageEdit'))):
        check('G7 the window\'s 1.15 test (skipped: it needs the game\'s stage folders with other/StageEdit)', True)
        return
    sw = os.path.join(work, 'v115_gui_work')
    if os.path.exists(sw):
        shutil.rmtree(sw)
    os.makedirs(sw)
    d2 = _v115_data(sw, data)
    project = os.path.join(sw, 'project')
    PJ.new_project(project, d2, None)
    cmd = RC.isolated(os.path.join(HERE, 'v115_gui_test.py'), [project, sw, shots or os.path.join(sw, 'shots')])
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400, env=dict(os.environ, HOME=sw))
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('G7 the window\'s 1.15 test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                   ': ' + r.stderr[-800:]),
          (r.returncode, len(lines) >= 20), (0, True))
    shutil.rmtree(sw, ignore_errors=True)


def smashville_checks():
    """X. (1.10) Smashville's guests where its code puts them: on the user's own Smashville folder
    ($SM4SHEASYSTAGEEDITOR_SMASHVILLE, or a folder named XVillage in $SM4SHEASYSTAGEEDITOR_RENDER_STAGES), run with
    python -I (the user's game files)"""
    import render_checks as RC
    cands = [os.environ.get('SM4SHEASYSTAGEEDITOR_SMASHVILLE', '')] + \
        os.environ.get('SM4SHEASYSTAGEEDITOR_RENDER_STAGES', '').split(os.pathsep)
    src = next((f for f in cands if f and os.path.isdir(f) and
                (os.path.basename(f.rstrip(os.sep)) == 'XVillage' or f == cands[0])), None)
    if src is None:
        check('X (skipped: no Smashville folder: $SM4SHEASYSTAGEEDITOR_SMASHVILLE)', True)
        return
    ed_dir = os.path.dirname(HERE)
    r = subprocess.run(RC.isolated(os.path.join(HERE, 'smashville_checks.py'),
                                   [src, ed_dir, os.path.dirname(ed_dir)]), capture_output=True, text=True,
                       timeout=900, cwd=os.path.dirname(HERE))
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:], ln.startswith('ok  '))
    check('X Smashville\'s checks ran to their end under python -I (exit %d)%s'
          % (r.returncode, '' if r.returncode == 0 else ': ' + r.stderr[-600:]), (r.returncode, len(lines) >= 6),
          (0, True))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    shots = None
    if '--shots' in sys.argv:
        shots = sys.argv[sys.argv.index('--shots') + 1]
        args.remove(shots)
    work, vstages, vparam, vui = args[:4]
    exe = args[4] if len(args) > 4 and args[4] else None
    s4c = args[5] if len(args) > 5 else None
    os.makedirs(work, exist_ok=True)
    melee = os.path.join(vstages, 'melee')
    stages = {n: os.path.join(melee, n) for n in sorted(os.listdir(melee))}
    bf = stages['BattleField_f']
    jungle, yoshi = stages.get('64Jungle'), stages.get('DxYorster')
    roundtrips(work, stages)
    collision_edits(work, bf)
    imports(work, bf, s4c)
    copies(work, bf, jungle, yoshi, s4c)
    playback(stages)
    _out, data = project_checks(work, vstages, vparam, vui, exe)
    cli_checks(work, bf, jungle)
    settings_checks(work, data)
    SCK.scene_checks(check, work, bf, jungle, yoshi, data)
    scene_gui_checks(work, data, jungle)
    import keyframe_checks as KC                         # (1.5) N. keyframes
    KC.keyframe_checks(check, work, bf, data, exe, s4c, (lambda f, w: sm4shcommand(work, s4c, f, w)) if s4c else None)
    import gimmick_checks as GC                          # (1.6) O. gimmicks
    GC.gimmick_checks(check, work, vstages, bf, exe)
    GC.gimmick_gui(check, work, vstages, bf)
    import hazard_checks as HC                           # (1.7) P. hazards in game (the editor's side)
    HC.hazard_checks(check, work, bf)
    HC.hazard18_checks(check, work, bf, jungle)         # (1.8) R. Sm4shCloneTool 2.7's hazards (the editor's side)
    import motion19_checks as MC19                       # (1.9) S. motion part 3, U. skinning (the editor's side)
    MC19.motion19_checks(check, work, bf, vparam)
    MC19.placement_checks(check, work, bf, [stages[n] for n in ('64Jungle', 'DxYorster') if n in stages] +
                          [x for x in os.environ.get('SM4SHEASYSTAGEEDITOR_RENDER_STAGES', '').split(os.pathsep)
                           if x and os.path.isdir(x) and os.path.basename(x.rstrip(os.sep)) != 'XVillage'])
    MC19.motion19_gui(check, work, data, exe)
    import v110_checks as V110                           # (1.10) W. the tornado, restarts, the item event
    V110.v110_checks(check, work, bf)
    smashville_checks()                                  # (1.10) X. Smashville's guests (the user's folder)
    v110_gui(work, data)                                 # (1.10) Y. the preview, labels, groups in the window
    import v111_checks as V111                           # (1.11) Z. the logic, layouts, hazards' shapes / paths
    V111.logic_checks(check, work, bf)
    V111.layout_checks(check, work, vstages)
    V111.hazard_view_checks(check, work, bf, jungle)
    hyrule_checks(work, bf, exe)                         # (1.11) H. Hyrule Castle 64's own files (the user's folder)
    v111_gui(work, data, vstages)                        # (1.11) G2. the Logic tab, layouts, labels, models, placing
    v112(work, data, bf, exe, shots)                     # (1.12) P2 / T2. paired gimmicks, the Miiverse template
    v112b_gui(work, data, shots)                         # (1.12) G4. imports seen, WASD, Q / E, points hidden
    v113(work, data, bf, exe, s4c)                       # (1.13) AN / LY / XD / MG / MS / RT / SE
    v113_gui(work, data, shots)                          # (1.13) G5. the window's 1.13
    v114(work, exe)                                      # (1.14) EM / KA / XD / AN / TR / PR / EN
    v114_gui(work, data, shots, exe)                     # (1.14) G6. the window's 1.14
    v115(work, data, exe)                                # (1.15) GR / BL / SE / ED / MK / SV
    v115_gui(work, data, shots)                          # (1.15) G7. the window's 1.15
    v116(work, exe)                                      # (1.16) SC / KA / MU / TR / FO / ED / BK / GE / CP / WA
    v116_gui(work, data, shots, exe)                     # (1.16) G8. the window's 1.16
    v117(work, data, vparam, vui)                        # (1.17) RL / PG / IM / LK / BA / LY
    v117_gui(work, data, shots, vparam, vui)             # (1.17) G9. the window's 1.17
    import render_checks as RC                           # (1.7) Q. the game view
    RC.render_checks(check, work, stages, shots)
    if shots:
        gui_shots(work, data, exe, shots)
    RES.append('%d checks, %d failed' % (len(RES), len(FAILS)))
    print(RES[-1])
    open(os.path.join(work, 'results.txt'), 'w').write('\n'.join(RES) + '\n')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
