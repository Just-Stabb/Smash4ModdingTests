#!/usr/bin/env python3
"""G7. (1.15) The window's Stage Builder: its palette (the set, the size, the tools, the looks with their textures' swatches,
the pen), ground drawn with the pen in the viewport (a press, a drag, a release), joined, erased, lava painted, a moving
floor dragged from its start to its end (keyed: it moves on the timeline), springs and a cannon placed, an item dragged,
Properties' form, the Scene tree's Stage Builder rows and their right-click menu, the viewport's right-click menu, Delete,
undo / redo, the checks, the project saved and opened again, a block saved and read back, and the screenshots 67 - 76.
Needs PySide6 and a display (run_all runs it under xvfb-run, python -I).

  python3 v115_gui_test.py PROJECT WORK [SHOTS]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
sys.path.insert(0, HERE)
FAILS = []


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    project, work = sys.argv[1:3]
    shots = sys.argv[3] if len(sys.argv) > 3 else os.path.join(work, 'shots')
    os.makedirs(shots, exist_ok=True)
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv[:1])

    def box(*a, **_k):
        return QMessageBox.Yes
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(box))
    from sm4sheasystageeditor import builder as B
    from sm4sheasystageeditor import collision as C
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor.gui import builderpanel as BP
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    w = MainWindow()
    w.resize(1500, 950)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    SH.pump(300)
    logs = []
    w.log = (lambda f: (lambda t: (logs.append(str(t)), f(t))[1]))(w.log)
    v = w.view

    def shot(name, widget=None):
        SH.pump(250)
        (widget or w).grab().save(os.path.join(shots, name + '.png'))

    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(300)
    doc = w.ed.doc
    ed = w.ed
    check('the window gives the editor the data folder (the StageEdit folder\'s models and textures)',
          os.path.isdir(os.path.join(ed.builder_data, 'stage', 'other', 'StageEdit')))
    w.act_builder.trigger()
    SH.pump(300)
    bp = w.builder_panel
    check('Stage > Stage Builder parts: the palette shown, its tools, the 5 looks with their textures\' swatches',
          (w.builder_dock.isVisible(), [k for k, _t, _x in BP.TOOLS], len(bp.look_btn),
           all(not b.icon().isNull() for b in bp.look_btn)),
          (True, ['select', 'ground', 'lava', 'erase', 'floor0', 'floor1', 'spring0', 'spring1', 'cannon0', 'cannon1'], 5,
           True))
    v.cam.side = False
    w.act_view3d.setChecked(False)
    v.cam.target[:] = [0.0, 30.0, 0.0]
    v.update()
    shot('67_stage_builder_palette')

    def stroke(pts):
        """a press, a drag and a release in the viewport (its own handlers, in world units)"""
        v.mode = 'builder'
        BP.press(v, pts[0])
        for q in pts[1:]:
            BP.move(v, q)
        d, v.drag = v.drag, None
        BP.release(v, d)
        SH.pump(100)
    # ---- ground with the pen
    bp.set_tool('ground')
    bp.set_look(1)
    bp.pen = 1
    n0 = len(ed.undo_stack)
    stroke([(-60.0, 40.0), (-30.0, 42.0), (0.0, 44.0)])
    stroke([(0.0, 44.0), (30.0, 42.0), (60.0, 40.0)])
    gs = B.items(doc, 'ground')
    check('a ground drawn with the pen in two strokes: one ground (the second joined it), a model of its look, its '
          'collision, one undo step a stroke', (len(gs), 'stc_sb_look2_set' in doc.parts,
                                                [c.name for c in doc.lvd.collisions if c.name.startswith('COL_SB_G')],
                                                len(ed.undo_stack) - n0), (1, True, ['COL_SB_G001_00'], 2))
    bp.set_look(3)
    bp.pen = 2
    stroke([(-120.0, -10.0), (-80.0, -10.0)])
    check('another look: another ground', len(B.items(doc, 'ground')), 2)
    bp.set_tool('erase')
    bp.pen = 0
    stroke([(0.0, 30.0), (0.0, 60.0)])
    check('the eraser cuts the first ground in two', len(B.outlines(B.items(doc, 'ground')[0])), 2)
    bp.set_tool('lava')
    bp.pen = 1
    stroke([(-40.0, 46.0), (-20.0, 46.0)])
    lava = sum(1 for c in doc.lvd.collisions if c.name.startswith('COL_SB_G') for i in range(C.line_count(c))
               if c.mats[i][3] == B.LAVA_KIND)
    check('lava painted: the ground\'s lines under it lava floors, the lava\'s model', (lava > 0, 'stc_sb_lava_set' in
                                                                                      doc.parts), (True, True))
    v.cam.side = True
    w.act_view3d.setChecked(True)
    v.frame_all()
    v.update()
    shot('68_builder_ground_and_lava')
    # ---- parts
    bp.set_tool('floor0')
    v.mode = 'builder'
    BP.press(v, (-100.0, 80.0))
    BP.move(v, (-40.0, 100.0))
    d, v.drag = v.drag, None
    BP.release(v, d)
    SH.pump(200)
    fl = B.items(doc, 'floor')
    fp = [n for n in doc.parts if n.startswith('dyr_sb_floor')]
    check('a moving floor dragged from its start to its end (snapped to the grid): keyed, its model where it goes',
          (len(fl), fl and (fl[0]['x'], fl[0]['y'], fl[0]['x2'], fl[0]['y2']), len(fp), fp and doc.parts[fp[0]].keyed),
          (1, (-100.0, 80.0, -40.0, 100.0), 1, True))
    if fp:
        pm = RD.PartModel(doc.parts[fp[0]])
        a, b = RD.instance_mats(pm, 0), RD.instance_mats(pm, 150)
        lo0 = pm.bounds(0)[0]
        lo1 = pm.bounds(150)[0]
        check('it moves on the timeline (frame 150: 30 units along its way)', round(float(lo1[0] - lo0[0]), 1),
              round(B.floor_at(fl[0], 150)[0] - fl[0]['x'], 1))
        _ = (a, b)
    for t, p in (('spring0', (40.0, 0.0)), ('spring1', (-40.0, 0.0))):
        bp.set_tool(t)
        v.mode = 'builder'
        BP.press(v, p)
        d, v.drag = v.drag, None
        BP.release(v, d)
        SH.pump(100)
    bp.set_tool('cannon0')
    v.mode = 'builder'
    BP.press(v, (90.0, 30.0))
    BP.move(v, (70.0, 50.0))
    d, v.drag = v.drag, None
    BP.release(v, d)
    SH.pump(200)
    sp = [s for s in doc.lvd.shapes if GM.hazard('shape', s) == 'spring']
    br = [s for s in doc.lvd.shapes if GM.hazard('shape', s) == 'barrel cannon']
    cn = B.items(doc, 'cannon')
    check('two springs (power 5.0 and 6.5) and a cannon pointing the way it was dragged (45 degrees left of up)',
          (sorted(GM.spring_power(doc.lvd, s) for s in sp), len(br), cn and cn[0]['angle']), ([5.0, 6.5], 1, 45.0))
    v.seek(200)
    v.frame_all()
    v.update()
    shot('69_builder_parts_in_3d')
    v.seek(0)
    # ---- select, drag, Properties
    bp.set_tool('select')
    sid = B.items(doc, 'spring')[0]['id']
    v.drag = ('builder_drag', sid, 'body', (40.0, 0.0), (50.0, 0.0))
    d, v.drag = v.drag, None
    BP.release(v, d)
    SH.pump(100)
    check('a spring dragged 10 to the right (its gimmick and its model made again there)',
          (B.item(doc, sid)['x'], round(GM.center('shape', sorted(
              [s for s in doc.lvd.shapes if GM.hazard('shape', s) == 'spring'],
              key=lambda s: -GM.spring_power(doc.lvd, s))[1])[0], 1)), (50.0, 50.0))
    fid = fl[0]['id']
    ed.select(('builder', fid))
    w.refresh_selection()
    SH.pump(200)
    props = w.props
    check('Properties: a moving floor\'s form (its size, start, end)',
          (props.stack.currentWidget() is props.forms['builder'][0], props.b_spin['x2'].isVisibleTo(props),
           props.b_look.isVisibleTo(props)), (True, True, False))
    props.b_spin['y2'].setValue(120.0)
    SH.pump(200)
    check('Properties: its end moved (an undoable edit)', (B.item(doc, fid)['y2'], ed.undo_label()),
          (120.0, 'Stage Builder: y2'))
    w.props_dock.show()
    w.props_dock.raise_()
    shot('70_builder_properties', w.props_dock)
    # ---- the Scene tree
    tree = w.tree
    root = tree.items.get('builder_root')
    check('the Scene tree: a Stage Builder group with a row per item',
          (root is not None, root.childCount() if root is not None else 0), (True, len(B.items(doc))))
    tree.show_selection(ed.sel)
    w.stage_dock.show()
    shot('71_builder_scene_tree', w.stage_dock)
    row = tree.items.get(('builder', sid))
    tree._menu(tree.tree.visualItemRect(row).center())
    SH.pump(200)
    m = getattr(tree, 'menu_shown', None)
    check('its right-click menu: edit, delete, make again', [a.text()[:6] for a in m.actions()] if m else None,
          ['Edit S', 'Delete', 'Make t'])
    if m:
        m.close()
    q = v.P([(B.item(doc, sid)['x'], B.item(doc, sid)['y'])])[0][0]
    w.view_menu(q.x(), q.y())
    SH.pump(200)
    vm = getattr(w, 'view_menu_shown', None)
    check('the viewport\'s right-click menu on a builder item: delete, make again, the palette',
          vm is not None and [a.text()[:6] for a in vm.actions()][:3], ['Delete', 'Make t', 'Stage '])
    if vm:
        shot('72_builder_view_menu')
        vm.close()
    # ---- delete, undo, checks
    n_parts = len(doc.parts)
    ed.select(('builder', sid))
    w.delete_selection()
    SH.pump(200)
    check('Delete: the spring and what it made gone', (B.item(doc, sid), len(doc.parts) < n_parts), (None, True))
    w.act_undo.trigger()
    SH.pump(200)
    check('undo: back', (B.item(doc, sid) is not None, len(doc.parts)), (True, n_parts))
    w.run_checks()
    SH.pump(200)
    bad = [i.text for i in ed.checks() if 'Stage Builder' in i.text and i.severity == 'error']
    check('the checks: no Stage Builder error', bad, [])
    w.bottom_dock.show()
    shot('73_builder_checks')
    # ---- the block
    blk = os.path.join(work, 'stage_builder.bin')
    bp.save_block(blk)
    n_items = len(B.items(doc))
    bp.open_block(blk)
    SH.pump(300)
    check('a block saved (the game\'s format) and read back: the same kinds of items',
          (os.path.getsize(blk) > 0, sorted(it['kind'] for it in B.items(doc))[:3], len(B.items(doc)) >= n_items - 1),
          (True, ['cannon', 'floor', 'ground'], True))
    w.act_undo.trigger()
    SH.pump(300)
    # ---- the size, the set
    bp._setting(set=3)
    SH.pump(300)
    check('the set: the looks\' textures from s04 (the palette\'s swatches too)', B.data(doc)['set'], 3)
    shot('74_builder_set_space')
    w.run(lambda: ed.builder_apply_size())
    check('the size\'s camera box and blast zone put on the stage (medium: StageEdit01.lvd)',
          (doc.lvd.camera[0].left, doc.lvd.blast[0].left), (-180.0, -260.0))
    # ---- saved, opened again
    w.project.save_as_clone(doc, 'BuilderGui', 'Builder Gui', 2, None, False)     # (File > Save as clone's work)
    SH.pump(300)
    kinds = sorted(it['kind'] for it in B.items(doc))
    w.load_stage('clone', 'BuilderGui')
    SH.pump(400)
    d2 = w.ed.doc
    check('saved as a stage clone and opened again: the builder\'s items and what they made back',
          (sorted(it['kind'] for it in B.items(d2)), any(n.startswith('stc_sb_look') for n in d2.parts)), (kinds, True))
    v.cam.side = True
    w.act_view3d.setChecked(True)
    v.frame_all()
    v.update()
    shot('75_builder_reopened')
    w.builder_panel.set_tool('ground')
    v.cursor_world = (0.0, 30.0)
    v.mode = 'builder'
    BP.press(v, (-30.0, 20.0))
    BP.move(v, (0.0, 25.0))
    BP.move(v, (30.0, 20.0))
    v.update()
    shot('76_builder_pen_drawing')
    d, v.drag = v.drag, None
    w.builder_panel.set_tool('select')
    _ = (QPoint, app)
    w.close()
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
