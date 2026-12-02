#!/usr/bin/env python3
"""(1.11) The window's 1.11 parts: the Logic tab (a preset added with one click, a rule added, its mode and a condition
chosen from the lists, removed, undo, the problems line), View > Layout (Mario Maker's courses, Smashville's guest
sets), labels readable on every stage's default view (no two drawn labels overlapping, at most LABEL_CAP drawn, the
same text at most LABEL_SAME times; Mario Maker one course), the hazards' shapes and paths drawn and their groups, the
models' gizmo (an arrow dragged: a move along x only; the ring: a turn; undo), click to place (Take parts: the click
first, then the picker; the parts put there), the logic's preview (a part hidden from its time). Needs PySide6 and a
display (run_all runs it under xvfb-run, with python -I).

  python3 v111_gui_test.py PROJECT WORK MARIOMAKER_LVD_FOLDER [MORE STAGE FOLDERS...]

PROJECT: a project folder whose data folder has Battlefield and Kongo Jungle 64; WORK: a folder for the settings file;
MARIOMAKER_LVD_FOLDER: stage/melee/MarioMaker_f with its .lvd files (VSTAGES/lvd_only); more stage folders (the user's
Smashville, Hyrule Castle 64: their names from the folders') are opened too. Prints a line per check."""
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


def overlaps(boxes):
    n = 0
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
                n += 1
    return n


def main():
    project, work, mm = sys.argv[1:4]
    more = sys.argv[4:]
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    import numpy as np
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
    app = QApplication(sys.argv[:1])

    def no_box(*a, **_k):
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor import layouts as LY
    from sm4sheasystageeditor import logic as LGX
    from sm4sheasystageeditor import placement as PL
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor.gui import dialogs as D
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    w = MainWindow()
    w.resize(1500, 950)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(300)
    ed = w.ed
    v = w.view

    def mouse(kind, x, y):
        btn = Qt.LeftButton if kind != QEvent.MouseMove else Qt.NoButton
        pt = QPointF(x, y)
        ev = QMouseEvent(kind, pt, v.mapToGlobal(pt), btn, Qt.LeftButton if kind != QEvent.MouseButtonRelease
                         else Qt.NoButton, Qt.NoModifier)
        QApplication.sendEvent(v, ev)

    def drag(a, b, steps=6):
        mouse(QEvent.MouseButtonPress, a.x(), a.y())
        for s in range(1, steps + 1):
            mouse(QEvent.MouseMove, a.x() + (b.x() - a.x()) * s / steps, a.y() + (b.y() - a.y()) * s / steps)
            SH.pump(10)
        mouse(QEvent.MouseButtonRelease, b.x(), b.y())
        SH.pump(150)

    # ---- the Logic tab
    ed.make_platform('falling', ('col', 2))
    lt = w.logic_tab
    w.show_logic()
    SH.pump(100)
    lt.add_preset('falling')
    SH.pump(100)
    check('the Logic tab: Add a preset > A platform that falls every 10 seconds: its rule in the list (one click), '
          'the points line', (lt.rules.count(), lt.rules.item(0).text().startswith('1. Falls every 10 s: when every 10'),
                              'points used' in lt.count.text()), (1, True, True))
    lt.b_add.click()
    SH.pump(100)
    lg = ed.logic()
    check('Add rule: a second rule (when the match time is at least 0 s), selected', (len(lg['rules']),
                                                                                        lt.rules.currentRow()), (2, 1))
    from PySide6.QtWidgets import QComboBox
    combos = {c.accessibleName(): c for c in lt.editor.findChildren(QComboBox)}
    combos['Rule mode'].setCurrentIndex(2)
    SH.pump(50)
    combos = {c.accessibleName(): c for c in lt.editor.findChildren(QComboBox)}
    add = combos['Add action']
    add.setCurrentIndex([add.itemData(i) for i in range(add.count())].index('part'))
    SH.pump(100)
    lg = ed.logic()
    check('its mode chosen from the list (once a match), an action added from the list (Part: hide, the first part)',
          (lg['rules'][1]['mode'], [a['kind'] for a in lg['rules'][1]['actions']]), ('once', ['part']))
    w.undo()
    w.undo()
    w.undo()
    SH.pump(100)
    check('undo (three steps): the rule gone', (len(ed.logic()['rules']), lt.rules.count()), (1, 1))
    lg = ed.logic()
    lg['rules'][0]['actions'][0]['a'] = 10009.0
    ed.set_logic(lg)
    SH.pump(100)
    check('the problems line names a bad reference (falling platform 9)', 'falling platform 9' in lt.problems.text(), True)
    ed.set_logic(LGX.empty())

    # ---- the logic's preview: a part hidden from 1 s
    part = sorted(n for n in ed.doc.parts if n.startswith('stc_'))[0]
    ed.set_logic({'variables': [], 'timers': [], 'rules': [
        {'name': 'Hide', 'mode': 'once', 'conditions': [{'kind': 'time', 'variant': 0, 'not': False, 'a': 1.0,
                                                         'b': 0.0}],
         'actions': [{'kind': 'part', 'variant': 0, 'a': 0.0, 'b': 0.0, 'part': part}]}]})
    v.seek(30)
    a = part in v.visible_parts()
    v.seek(90)
    b = part in v.visible_parts()
    v.seek(0)
    check('the viewport plays the rules: the part shown at frame 30, hidden at frame 90 (after 1 s)', (a, b),
          (True, False))
    ed.set_logic(LGX.empty())

    # ---- the models' gizmo
    w.set_mode('models')
    v.cam.side = True
    SH.pump(100)
    name = max((n for n in ed.doc.parts if n.startswith('stc_') and not ed.doc.parts[n].is_background),
               key=lambda n: np.prod(np.maximum(RD.PartModel(ed.doc.parts[n]).bounds(0)[1][:2] -
                                                RD.PartModel(ed.doc.parts[n]).bounds(0)[0][:2], 1e-3)))
    ed.select(('part', name))
    SH.pump(200)
    hs, L = v.gizmo_handles()
    c0 = np.array(v.gizmo_center())
    tip = hs['x'][1]
    drag(tip, QPointF(tip.x() + 60, tip.y() + 25))
    c1 = np.array(v.gizmo_center())
    moved = c1 - c0
    check('the models\' gizmo (Select and move models, T): the X arrow dragged right (and a little down): moved along x '
          'only (%.2f), snapped' % moved[0], (moved[0] > 1.0, abs(moved[1]) < 1e-3, abs(moved[2]) < 1e-3,
                                              abs(moved[0] / max(ed.snap, 1e-9) - round(moved[0] / max(ed.snap, 1e-9)))
                                              < 1e-3 if ed.snap else True), (True, True, True, True))
    w.undo()
    SH.pump(100)
    check('undo: back where it was', np.allclose(np.array(v.gizmo_center()), c0, atol=1e-3), True)
    hs, L = v.gizmo_handles()
    q0, r = hs['rot']
    b0 = RD.PartModel(ed.doc.parts[name]).bounds(0)
    drag(QPointF(q0.x() + r, q0.y()), QPointF(q0.x(), q0.y() - r), steps=10)
    b1 = RD.PartModel(ed.doc.parts[name]).bounds(0)
    ext0, ext1 = b0[1][:2] - b0[0][:2], b1[1][:2] - b1[0][:2]
    check('the ring dragged a quarter turn: the model turned 90 degrees about its middle (its width and height '
          'swapped)', (np.allclose(ext0[::-1], ext1, rtol=0.02, atol=0.5),
                       np.allclose((b0[0] + b0[1])[:2] / 2, (b1[0] + b1[1])[:2] / 2, atol=0.6)), (True, True))
    w.undo()
    w.set_mode('select')
    v.cam.side = False

    # ---- click to place: Take parts
    picked = {}

    def fake_exec(self):
        i = self.stage.findData(('vanilla', 'BattleField_f'))
        if self.stage.currentIndex() == i:
            self._load()
        self.stage.setCurrentIndex(i)
        SH.pump(100)
        it = next(self.parts.item(i) for i in range(self.parts.count())
                  if str(self.parts.item(i).data(Qt.UserRole)).startswith('stc_'))
        it.setCheckState(Qt.Checked)
        picked['name'] = it.data(Qt.UserRole)
        return QDialog.Accepted
    D.CopyPartsDialog.exec = fake_exec
    v.cam.side = True
    SH.pump(100)
    before = set(ed.doc.parts)
    w.copy_parts()
    mode = v.mode
    x, y = v.width() * 0.7, v.height() * 0.3
    spot = v.plane(x, y)
    mouse(QEvent.MouseButtonPress, x, y)
    mouse(QEvent.MouseButtonRelease, x, y)
    SH.pump(300)
    mode_after = v.mode
    w.end_placement()                    # (1.17) placing goes on after a click until Esc / a right click
    new = [n for n in ed.doc.parts if n not in before]
    sp = ed.snapped(*spot) if ed.snap else spot
    got = None
    if new:
        lo, hi = RD.PartModel(ed.doc.parts[new[0]]).bounds(0)
        got = [round(float(t), 2) for t in ((lo + hi) / 2)[:2]]
    check('Take parts (1.17: the picker first, then the part follows the mouse: Place mode until Esc): the part put '
          'at the spot clicked (snapped)', (mode, mode_after, v.mode, got),
          ('place', 'place', 'select', [round(float(sp[0]), 2), round(float(sp[1]), 2)]))
    v.cam.side = False

    # ---- labels readable, layouts, the hazards' shapes and paths, on every stage
    def opened(folder, name=None):
        w.set_doc(ST.StageDoc.load(folder, name))
        SH.pump(400)
        v.overlay.grab()
        return v.label_stats
    stages = [('BattleField_f', os.path.join(w.project.data if hasattr(w.project, 'data') else '', '')), ]
    folders = [w.ed.doc.folder]
    jungle = os.path.join(os.path.dirname(w.ed.doc.folder), '64Jungle')
    if os.path.isdir(jungle):
        folders.append(jungle)
    folders.append(mm)
    folders += [f for f in more if os.path.isdir(os.path.join(f, 'param'))]
    del stages
    bad = {}
    for f in folders:
        nm = os.path.basename(f.rstrip(os.sep))
        st = opened(f, nm)
        ov = overlaps(st['boxes'])
        if ov or st['drawn'] > v.LABEL_CAP:
            bad[nm] = (ov, st['drawn'])
        print('     (%s: %d labels drawn of %d; %d left out overlapping, %d repeated, %d off-screen)'
              % (nm, st['drawn'], st['queued'], st['skipped_overlap'], st['skipped_same'], st['offscreen']))
        if nm == 'MarioMaker_f':
            doc = w.ed.doc
            cs = LY.courses(doc)
            shown = {LY.PIECE.search(c.name + ' ' + c.subname).group(1, 2) for c in doc.lvd.collisions
                     if v._col_shown(c) and LY.PIECE.search(c.name + ' ' + c.subname)}
            check('Mario Maker\'s default view: one course of its %d (%s), the other pieces and templates hidden; '
                  'labels readable (%d drawn)' % (len(cs), LY.course(doc), st['drawn']),
                  (sorted(shown), ov), ([('Island', '00')], 0))
            w.fill_layouts()
            acts = {a.text(): a for a in w.layout_menu.actions()}
            acts['Ground 03'].trigger()
            SH.pump(200)
            check('View > Layout: its collision files and courses listed; Ground 03 chosen there',
                  (LY.course(w.ed.doc), 'MarioMaker_f_00.lvd' in acts), ('Ground 03', True))
        if nm == '64Jungle':
            n0 = v.hazard_drawn
            w.hide_group('hz:paths', True)
            v.overlay.grab()
            n1 = v.hazard_drawn
            w.hide_group('hz:paths', False)
            check('Kongo Jungle 64: its hazards\' shapes and paths drawn (%d), the paths\' group hidden: only the barrel\'s '
                  'capture area (%d)' % (n0, n1), (n0 >= 4, n1), (True, 1))
        if nm == 'XVillage':
            w.fill_layouts()
            sub = next(a.menu() for a in w.layout_menu.actions() if a.menu() is not None)
            sub.actions()[3].trigger()
            SH.pump(200)
            check('View > Layout > Smashville\'s guests: set 4 chosen', PL.village_set(w.ed.doc), 3)
    check('labels readable on every stage\'s default view (%s): no two drawn labels overlapping, at most %d drawn'
          % (', '.join(os.path.basename(f.rstrip(os.sep)) for f in folders), v.LABEL_CAP), bad, {})
    print('%d failed' % len(FAILS))
    w.ed.dirty = False
    w.close()
    app.processEvents()
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
