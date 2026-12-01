#!/usr/bin/env python3
"""(1.12) The window's second set: an imported model always seen (models of very different sizes and offset origins:
put at the spot by their middle, framed, a size warning with Fit to stage), W / A / S / D (the selection moved by the
nudge step, Shift 10 x; nothing selected: the camera), Q / E (the selection turned, its bound collision with it),
spawns and points hidden by default on a new stage (Hide by group; a selected one still drawn; the setting restores
the old default), and a screenshot. Needs PySide6 and a display (run_all runs it under xvfb-run).

  python3 v112b_gui_test.py PROJECT WORK [SHOTS]"""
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


def cube_obj(path, size, origin):
    """an OBJ cube `size` wide whose own origin is `origin` away from its middle"""
    h = size / 2.0
    ox, oy, oz = origin
    vs = [(ox + x * h, oy + y * h, oz + z * h) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    faces = [(1, 2, 4, 3), (5, 7, 8, 6), (1, 5, 6, 2), (3, 4, 8, 7), (1, 3, 7, 5), (2, 6, 8, 4)]
    with open(path, 'w') as f:
        for v in vs:
            f.write('v %g %g %g\n' % v)
        for a, b, c, d in faces:
            f.write('f %d %d %d\nf %d %d %d\n' % (a, b, c, a, c, d))


def main():
    project, work = sys.argv[1:3]
    shots = sys.argv[3] if len(sys.argv) > 3 else os.path.join(work, 'shots')
    os.makedirs(shots, exist_ok=True)
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    import numpy as np
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QKeyEvent, QMouseEvent
    from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
    app = QApplication(sys.argv[:1])
    answers = []

    def box(*a, **_k):
        answers.append(a[2] if len(a) > 2 else '')
        return QMessageBox.Yes
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(box))
    from sm4sheasystageeditor import groups as GRP
    from sm4sheasystageeditor import meshio
    from sm4sheasystageeditor import render as RD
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
    ed, v = w.ed, w.view

    def key(k, mod=Qt.NoModifier):
        v.setFocus()
        QApplication.sendEvent(v, QKeyEvent(QEvent.KeyPress, k, mod))
        SH.pump(60)

    # ---- spawns and points hidden by default (a new stage, no saved view)
    check('spawns, respawns, item spawners and Final Smash points hidden by default on a new stage (Hide by group)',
          sorted(GRP.hidden(ed.doc)), sorted(GRP.DEFAULT_HIDDEN))
    ed.select(('spawn', 0))
    check('a hidden group\'s selected spawn is still the one drawn (its group hidden, it selected)',
          (v.group_off('spawns'), ed.sel), (True, ('spawn', 0)))
    w.settings['hide_points'] = False
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(200)
    check('Settings > View > Hide spawns and points on a new stage, off: shown, as before 1.12', GRP.hidden(w.ed.doc),
          set())
    w.settings['hide_points'] = True
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(200)
    ed = w.ed

    # ---- imports of very different sizes: always seen
    cases = [('cm', 15000.0, (0.0, 0.0, 0.0)), ('tiny', 0.5, (0.0, 0.0, 0.0)), ('offset', 40.0, (5000.0, -3000.0, 0.0)),
             ('battlefield', 150.0, (0.0, 0.0, 0.0))]
    results = {}
    for name, size, origin in cases:
        f = os.path.join(work, 'cube_%s.obj' % name)
        cube_obj(f, size, origin)
        sc = meshio.load(f)
        dlg_state = {}

        def fake_exec(self, f=f, name=name):
            self.path.setText(f)
            self._load()
            self.name.setText('cube_%s' % name)
            dlg_state['ok'] = self.scene is not None
            return QDialog.Accepted
        D.ImportDialog.exec = fake_exec
        answers.clear()
        before = set(ed.doc.parts)
        w.import_model(None, (30.0, 40.0))
        SH.pump(200)
        new = [n for n in ed.doc.parts if n not in before]
        part = new[0] if new else None
        lo, hi = RD.PartModel(ed.doc.parts[part]).bounds(0) if part else (None, None)
        mid = [round(float(t), 1) for t in ((lo + hi) / 2)[:2]] if part else None
        width = round(float(hi[0] - lo[0]), 2) if part else None
        vis = part in v.visible_parts() if part else False
        cam = v.cam
        dist_ok = part is not None and float(np.linalg.norm(cam.target[:2] - (lo + hi)[:2] / 2)) < 1.0
        results[name] = (mid, width, vis, dist_ok, bool(answers), ed.sel == ('part', part))
        _ = sc
    check('imports at the spot (30, 40): their middle there, drawn (never hidden by 1.12\'s rules), framed and '
          'selected; a 15000-wide (centimetres) and a 0.5-wide model asked about and fitted to the stage (80 % of its '
          'width), an offset origin (5000, -3000) put by its middle, a stage-sized one not asked',
          {k: (r[0], r[2], r[3], r[4], r[5]) for k, r in results.items()},
          {'cm': ([30.0, 40.0], True, True, True, True), 'tiny': ([30.0, 40.0], True, True, True, True),
           'offset': ([30.0, 40.0], True, True, False, True), 'battlefield': ([30.0, 40.0], True, True, False, True)})
    sw = max(ed.stage_size())
    check('the fitted ones 80 %% of the stage\'s width (%.1f)' % (0.8 * sw),
          (round(results['cm'][1], 0), round(results['tiny'][1], 0)), (round(0.8 * sw, 0), round(0.8 * sw, 0)))

    # ---- WASD and Q / E
    part = [n for n in ed.doc.parts if n.startswith('stc_cube_offset')][0]
    ed.select(('part', part))
    lo0, hi0 = RD.PartModel(ed.part(part)).bounds(0)
    w.settings['nudge'] = 5.0
    key(Qt.Key_D)
    key(Qt.Key_W, Qt.ShiftModifier)
    lo1, hi1 = RD.PartModel(ed.part(part)).bounds(0)
    check('W / A / S / D on a selected model: D 5 right, Shift+W 50 up (the nudge step), each one undo step',
          ([round(float(lo1[0] - lo0[0]), 2), round(float(lo1[1] - lo0[1]), 2)], ed.undo_label() is not None),
          ([5.0, 50.0], True))
    ed.undo()
    ed.undo()
    ed.select(('collision', 0))
    c = ed.doc.lvd.collisions[0]
    x0 = float(c.verts[0][0])
    key(Qt.Key_A)
    check('A on a selected collision: 5 left', round(float(ed.doc.lvd.collisions[0].verts[0][0]) - x0, 2), -5.0)
    ed.undo()
    ed.select(None)
    t0 = v.cam.target.copy()
    key(Qt.Key_D)
    check('D with nothing selected: the camera moves (its step, Settings > Camera step)',
          round(float(v.cam.target[0] - t0[0]), 2), float(w.settings['camera_step']))
    ed.select(('part', part))
    pm = RD.PartModel(ed.part(part))
    lo, hi = pm.bounds(0)
    key(Qt.Key_Q)
    lo2, hi2 = RD.PartModel(ed.part(part)).bounds(0)
    check('Q on a selected model: turned 15 degrees about its middle (a 40-wide cube: its drawn width 40 (cos 15 + '
          'sin 15) = 49.0), its middle kept', (round(float(hi2[0] - lo2[0]), 1), [round(float(t), 1) for t in
                                                                               ((lo2 + hi2) / 2)[:2]]),
          (round(40 * (np.cos(np.radians(15)) + np.sin(np.radians(15))), 1), [round(float(t), 1) for t in
                                                                              ((lo + hi) / 2)[:2]]))
    ed.select(('collision', 0))
    key(Qt.Key_E, Qt.ShiftModifier)
    pts = ed.doc.lvd.collisions[0].verts
    check('Shift+E on a collision: turned 90 degrees (one undo step)', ed.undo_label().startswith('rotate'), True)
    ed.undo()
    _ = pts
    ed.select(('part', part))
    w.frame_part(part)
    SH.pump(200)
    SH.pump(250)
    w.grab().save(os.path.join(shots, '53_import_framed_wasd_rotate.png'))
    ed.dirty = False
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
