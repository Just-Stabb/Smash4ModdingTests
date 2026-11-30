#!/usr/bin/env python3
"""(1.3) The Scene panel and the grid in the window: the tree lists every object and follows the viewport's selection
(and the other way), several selected, drops onto / between / out, its keys (hide, lock, child of the one above, out
of its parent), inline renaming, its "In game" column, undo; hidden objects not drawn, locked ones not picked. The
grid: drawn in the viewport (3D and side view), under the collision (a floor line's pixels are the same with and
without it), its toolbar field and View > Show action, its settings saved, read back by a new window and reset.
Runs the window (needs PySide6 and a display: run_all runs it under xvfb-run).

  python3 scene_gui_test.py PROJECT STAGE_FOLDER WORK

PROJECT: a Sm4shCloneTool project folder (opened, never changed); STAGE_FOLDER: a vanilla stage folder with moving
platforms (64Jungle) of its data folder; WORK: a folder for the settings file. Prints a line per check."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)

FAILS = []


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    project, stage_folder, work = sys.argv[1:4]
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtWidgets import QAbstractItemView, QApplication, QMessageBox
    app = QApplication(sys.argv[:1])

    def no_box(*a, **_k):
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor import collision as COL
    from sm4sheasystageeditor import scene as SC
    global C_line_count, C_line_type
    C_line_count, C_line_type = COL.line_count, COL.line_type
    from sm4sheasystageeditor import settings as SET
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    w = MainWindow()
    w.resize(1500, 900)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    w.load_stage('vanilla', os.path.basename(stage_folder))
    SH.pump(400)
    ed, doc, panel = w.ed, w.ed.doc, w.tree
    t = panel.tree
    check('L the Scene panel (left, "Scene") lists every object of the stage (%d)' % len(SC.all_ids(doc)),
          (w.stage_dock.windowTitle(), sorted(panel.items), panel.items['col:COL_00_MovingPlatform01_through']
           .parent() is panel.items['part:dyr_MovePlate_01']),
          ('Scene', sorted(SC.all_ids(doc)), True))
    check('L the "In game" column: the moving platforms\' collisions bound, the rest as written',
          (panel.items['col:COL_00_MovingPlatform01_through'].text(1), panel.items['spawn:0'].text(1)),
          (SC.STATUS_TEXT['bound'], ''))
    # selection both ways
    ed.select(('spawn', 2))
    SH.pump(50)
    check('L selected in the viewport: selected in the tree', [panel.nid(i) for i in t.selectedItems()], ['spawn:2'])
    t.clearSelection()
    t.setCurrentItem(panel.items['col:COL_00_Floor01'])
    SH.pump(50)
    check('L selected in the tree: selected in the viewport (and Properties)', (ed.sel, w.props.stack.currentWidget()
                                                                               is w.props.forms['collision'][0]),
          (('collision', 0), True))
    panel.items['spawn:0'].setSelected(True)
    SH.pump(50)
    check('L two rows selected: the second is one more selected node (drawn selected in the viewport too)',
          (ed.sel, ed.multi, 'spawn:0' in ed.selected_nodes()), (('collision', 0), ['spawn:0'], True))
    # drops
    t.clearSelection()
    for n in ('col:COL_00_Platform01_through', 'spawn:1'):
        panel.items[n].setSelected(True)
    P = QAbstractItemView.DropIndicatorPosition
    panel.dropped(panel.items['part:stc_Plant_set'], P.OnItem)
    SH.pump(50)
    check('L two rows dropped onto a model: both its children (the tree shows them under it), each keeping its place',
          (doc.scene.children(doc, 'part:stc_Plant_set'), panel.items['spawn:1'].parent() is
           panel.items['part:stc_Plant_set']), (['col:COL_00_Platform01_through', 'spawn:1'], True))
    t.clearSelection()
    panel.items['spawn:3'].setSelected(True)
    panel.dropped(panel.items['spawn:1'], P.AboveItem)
    check('L dropped between two children: a child too, in that place',
          doc.scene.children(doc, 'part:stc_Plant_set'), ['col:COL_00_Platform01_through', 'spawn:3', 'spawn:1'])
    t.clearSelection()
    panel.items['spawn:3'].setSelected(True)
    panel.dropped(None, P.OnViewport)
    check('L dropped on the empty space: back at the top level', doc.scene.parent('spawn:3'), None)
    t.clearSelection()
    panel.items['camera:0'].setSelected(True)
    panel.dropped(panel.items['part:stc_Plant_set'], P.OnItem)
    check('L the camera box dropped on a model: refused (it belongs to the whole stage), said in the log',
          (doc.scene.parent('camera:0'), 'belongs to the whole stage' in w.bottom.log.toPlainText()), (None, True))

    # keys
    def key(k, mod=Qt.NoModifier):
        t.setFocus()
        e = QKeyEvent(QEvent.KeyPress, k, mod)
        t.keyPressEvent(e)
        SH.pump(30)
    t.clearSelection()
    t.setCurrentItem(panel.items['part:stc_Background_set'])
    key(Qt.Key_H)
    check('L H hides the selected (its box unticked; the viewport doesn\'t draw it)',
          (doc.scene.hidden('part:stc_Background_set'), 'stc_Background_set' in w.view.visible_parts(),
           panel.items['part:stc_Background_set'].checkState(0) == Qt.Unchecked), (True, False, True))
    key(Qt.Key_H)
    t.setCurrentItem(panel.items['col:COL_00_Floor01'])
    key(Qt.Key_L)
    x, y = w.view.P([doc.lvd.collisions[0].verts[1]])[0][0].x(), w.view.P([doc.lvd.collisions[0].verts[1]])[0][0].y()
    check('L L locks the selected: the viewport no longer picks it', (doc.scene.locked('col:COL_00_Floor01'),
                                                                      (w.view.hit(x, y) or ('',))[0] in ('vertex',
                                                                                                         'line')),
          (True, False))
    key(Qt.Key_L)
    check('L L again unlocks it: picked again', (w.view.hit(x, y) or ('',))[0] in ('vertex', 'line'), True)
    t.clearSelection()
    t.setCurrentItem(panel.items['part:stc_Background_set'])
    panel.items['part:stc_Background_set'].setSelected(True)
    above = panel.nid(t.itemAbove(panel.items['part:stc_Background_set']))
    key(Qt.Key_Right, Qt.ControlModifier)
    got_parent = doc.scene.parent('part:stc_Background_set')
    t.setCurrentItem(panel.items['part:stc_Background_set'])
    panel.items['part:stc_Background_set'].setSelected(True)
    key(Qt.Key_Left, Qt.ControlModifier)
    one_up = doc.scene.parent('part:stc_Background_set')
    t.setCurrentItem(panel.items['part:stc_Background_set'])
    panel.items['part:stc_Background_set'].setSelected(True)
    key(Qt.Key_Left, Qt.ControlModifier)
    check('L Ctrl+Right: a child of the row above (%s); Ctrl+Left: out one level (%s), again: the top level'
          % (above, doc.scene.parent(above)), (got_parent, one_up, doc.scene.parent('part:stc_Background_set')),
          (above, doc.scene.parent(above), None))
    t.clearSelection()
    for n in ('spawn:4', 'spawn:5'):
        panel.items[n].setSelected(True)
    key(Qt.Key_G, Qt.ControlModifier)
    g = next(iter(doc.scene.data['groups']))
    check('L Ctrl+G: the selected in a new group (shown bold, "editor only")',
          (doc.scene.children(doc, 'group:' + g), panel.items['group:' + g].text(1)),
          (['spawn:4', 'spawn:5'], SC.STATUS_TEXT['editor']))
    it = panel.items['group:' + g]
    it.setText(0, 'Side spawns')
    SH.pump(50)
    check('L renamed in place (the row\'s text edited)', doc.scene.data['groups'][g], 'Side spawns')
    n_undo = len(ed.undo_stack)
    ed.undo()
    ed.undo()
    check('L undo: the rename and the group undone (the tree shows the spawns at the top level again)',
          (doc.scene.data['groups'], panel.items['spawn:4'].parent()), ({}, None))
    ed.redo()
    check('L redo: the group back (%d steps on the undo list)' % n_undo, len(doc.scene.data['groups']), 1)
    # the filter
    panel.filter.setText('MovePlate')
    SH.pump(50)
    shown = [n for n, i in panel.items.items() if not i.isHidden()]
    check('L the filter keeps the matching rows (and their parents)', sorted(shown),
          ['part:dyr_MovePlate_01', 'part:dyr_MovePlate_02'])
    panel.filter.setText('')

    # ---- the grid
    w.toggle_view()
    SH.pump(200)

    def grab():
        SH.pump(120)
        return w.view.grab().toImage()
    w.set_grid(show=True, linked=False, size=10.0, major=5)
    on = grab()
    w.act_grid.trigger()
    off = grab()
    check('L G (View > Show > Grid, the toolbar\'s Grid) turns it off: the setting and the viewport',
          (SET.get(w.settings, 'grid.show'), w.view.grid['show'], w.act_grid.isChecked()), (False, False, False))
    diff = sum(1 for yy in range(0, on.height(), 7) for xx in range(0, on.width(), 7) if on.pixel(xx, yy) !=
               off.pixel(xx, yy))
    check('L the grid is drawn in the side view (%d sampled pixels differ with it on)' % diff, diff > 200, True)
    from PySide6.QtGui import QColor
    floor = QColor(w.theme.color('floor')).rgb()
    c = doc.lvd.collisions[0]
    hits = []
    for li in range(C_line_count(c)):
        if C_line_type(c.normals[li]) != 'floor':
            continue
        a, b = c.verts[li], c.verts[li + 1]
        for k in range(1, 8):
            f = k / 8.0
            q = w.view.P([(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)])[0][0]
            xi, yi = int(round(q.x())), int(round(q.y()))
            def shows(img):
                return any(img.pixel(xi + dx, yi + dy) == floor for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                           if 0 <= xi + dx < img.width() and 0 <= yi + dy < img.height())
            if shows(off):                  # not under a spawn's circle or a label
                hits.append(shows(on))
    check('L under the collision: with the grid on, every sampled point of the floor lines that shows the floor '
          'line\'s own colour without the grid (%d) still shows it (the grid is drawn before it)' % len(hits),
          (len(hits) > 10, all(hits)), (True, True))
    w.act_grid.trigger()
    w.toggle_view()
    on3 = grab()
    w.act_grid.trigger()
    off3 = grab()
    w.act_grid.trigger()
    diff3 = sum(1 for yy in range(0, on3.height(), 7) for xx in range(0, on3.width(), 7) if on3.pixel(xx, yy) !=
                off3.pixel(xx, yy))
    check('L and in 3D (%d sampled pixels differ)' % diff3, diff3 > 100, True)
    i = w.grid_box.findData(2.5)
    w.grid_box.setCurrentIndex(i)
    w._grid_box_changed(i)
    check('L the toolbar\'s Grid field: 2.5 units, its own size (not linked to Snap); the viewport and the Settings '
          'tab follow', (SET.get(w.settings, 'grid.size'), SET.get(w.settings, 'grid.linked'), w.view.grid['step'],
                         w.settings_page.controls['grid.size'].value(), w.settings_page.controls['grid.linked']
                         .isChecked()), (2.5, False, 2.5, 2.5, False))
    w.settings_page.controls['grid.major'].setValue(8)
    w.snap_box.setCurrentIndex(w.snap_box.findText('5'))
    check('L Snap 5 doesn\'t change an unlinked grid; the major lines (Settings tab) every 8',
          (w.view.grid['step'], w.view.grid['major']), (2.5, 8))
    w.settings_page.controls['grid.linked'].setChecked(True)
    check('L linked again (Settings tab): the grid is Snap\'s 5, the toolbar says "as Snap"',
          (w.view.grid['step'], w.grid_box.currentData()), (5.0, 'linked'))
    s = json.load(open(path))
    check('L the grid\'s settings are in the settings file at once', s.get('grid'),
          {'show': True, 'linked': True, 'size': 2.5, 'major': 8})
    ed.dirty = False
    w.save_layout()
    w.close()
    SH.pump(100)
    w2 = MainWindow()
    w2.show()
    SH.pump(200)
    check('L read back by a new window (the viewport\'s grid, the toolbar, the action)',
          (w2.view.grid, w2.grid_box.currentData(), w2.act_grid.isChecked()),
          ({'show': True, 'step': 5.0, 'major': 8}, 'linked', True))
    w2.reset_settings('grid')
    s = json.load(open(path))
    check('L Reset grid: the grid\'s defaults (shown, linked, size 10, a major line every 10), Snap kept',
          (s['grid'], s['snap'], w2.view.grid), ({'show': True, 'linked': True, 'size': 10.0, 'major': 10}, 5,
                                                 {'show': True, 'step': 5.0, 'major': 10}))
    w2.close()
    print('%d failed' % len(FAILS))
    app.quit()
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
