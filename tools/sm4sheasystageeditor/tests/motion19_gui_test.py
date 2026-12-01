#!/usr/bin/env python3
"""(1.9) Motion, part 3 and the Master & packs tab in the window: a Battlefield part animated with keys, Plays > Once,
Starts (after a time, a fighter touching area n with its preview frame) written as the part's play settings point,
Keys of > a material (K keys its colour and effect gain: the model.mta written) and Visibility (a double-click on a
mesh's lane hides it there), the part's clock in the preview, Stage > Add gimmick > Animation triggers (an area, the
selected collision a platform), File > Master & packs (the tab shown; a scan of the project's executable; Check merge
with no pack). Needs PySide6 and a display (run_all runs it under xvfb-run).

  python3 motion19_gui_test.py PROJECT WORK

PROJECT: a project folder whose data folder has Battlefield and an executable (opened, never changed); WORK: a folder
for the settings file. Prints a line per check."""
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
    project, work = sys.argv[1:3]
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv[:1])

    def no_box(*a, **_k):
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor import events as EV
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import keyframes as KF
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
    doc = ed.doc
    ed.select(('part', 'stc_Ring_neon_new_set'))
    SH.pump(100)
    w.animate_part()
    SH.pump(200)
    name = 'dyr_Ring_neon_new_set'
    p = doc.parts.get(name)
    k = w.keys
    check('S Animate with keys on a Battlefield part: keyed, the Timeline tab with its Starts row',
          (p is not None and p.keyed, k.part, k.start_row.isVisibleTo(k)), (True, name, True))
    w.view.setFocus()
    w.act_key.trigger()
    k.length.setValue(60)
    SH.pump(50)
    i = k.mode.findData('once')
    k.mode.setCurrentIndex(i)
    k.mode.activated.emit(i)
    SH.pump(50)
    n = p.keys['number']
    pts = [(e.subname, e.x, e.y, e.z) for e in doc.lvd.points if GM.hazard('gpt', e) == GM.ANIM_SETTINGS]
    check('S Plays > Once (now selectable): the part plays once; its play settings point _tag_ANM%04d (z 1)' % n,
          (p.keys['mode'], pts), ('once', [('_tag_ANM%04d_%s' % (n, name), 0.0, 0.0, 1.0)]))
    i = k.event.findData('time')
    k.event.setCurrentIndex(i)
    k.event.activated.emit(i)
    SH.pump(50)
    k.event_value.setValue(1.5)
    SH.pump(50)
    pts = [(e.x, e.y, e.z) for e in doc.lvd.points if GM.hazard('gpt', e) == GM.ANIM_SETTINGS]
    check('S Starts > After a time, 1.5 s: the point (x 1, y 1.5); the value shown, no preview field; the line says when',
          (pts, k.event_value_box.isVisibleTo(k), k.preview_box.isVisibleTo(k), 'frame 90' in k.when.text()),
          ([(1.0, 1.5, 1.0)], True, False, True))
    w.act_trigger_area = w.trigger_acts[0]
    w.trigger_acts[0].trigger()
    SH.pump(50)
    ed.select(('part', name))
    SH.pump(50)
    i = k.event.findData('area')
    k.event.setCurrentIndex(i)
    k.event.activated.emit(i)
    k.event_value.setValue(1)
    k.preview.setValue(100)
    SH.pump(50)
    check('S Add gimmick > Animation triggers > Trigger area: _tag_ARE0001_Area; Starts > a fighter touching area 1, '
          'previewed at frame 100 (its field shown)',
          ([e.subname for e in doc.lvd.shapes if GM.hazard('shape', e) == GM.TRIGGER_AREA], KF.start(p.keys),
           k.preview_box.isVisibleTo(k)),
          (['_tag_ARE0001_Area'], {'event': 'area', 'value': 1.0, 'preview': 100, 'restart': False}, True))
    w.view.seek(50)
    SH.pump(50)
    f50 = EV.part_frame(doc, name, 50)
    w.view.seek(130)
    SH.pump(50)
    check('S the preview follows the part\'s clock: frame 0 before its start (at 50), 30 frames in at 130; the lanes\' '
          'cursor on it', (f50, EV.part_frame(doc, name, 130), k.cursor()), ((0, False), (30, False), 30))
    # material keys
    tg = KF.material_targets(p)
    i = k.bone_box.findData(tg[0][0])
    k.bone_box.setCurrentIndex(i)
    SH.pump(50)
    chans = k.channels()
    w.view.setFocus()
    w.act_key.trigger()
    SH.pump(50)
    check('S Keys of > a material: its lanes colour gain and effect gain; K keys both (at the frame shown, 30): the '
          'part\'s model.mta written', (chans, sorted((KF.store(p.keys, tg[0][0]) or {}).keys()),
                                        bool(p.files.get('model.mta')), p.keys.get('mta')),
          (['final', 'eff'], ['eff', 'final'], True, True))
    k.lanes.sel = {(tg[0][0], 'final', 30)}
    k.selection_changed()
    k.vy.setValue(0.25)
    SH.pump(50)
    check('S the selected colour key\'s value fields: four (r, g, b, a); green typed 0.25',
          ([s.isVisibleTo(k) for s in (k.vx, k.vy, k.vz, k.vw)],
           KF.keys(p.keys, tg[0][0], 'final')[0][1]), ([True] * 4, [1.0, 0.25, 1.0, 1.0]))
    i = k.bone_box.findData(KF.VIS)
    k.bone_box.setCurrentIndex(i)
    SH.pump(50)
    lanes = k.lanes
    mesh = k.channels()[0]
    x, y = lanes._x(20), lanes.row * 1.5
    QApplication.sendEvent(lanes, QMouseEvent(QEvent.MouseButtonDblClick, QPointF(x, y), lanes.mapToGlobal(QPointF(x, y)),
                                              Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
    SH.pump(50)
    check('S Keys of > Visibility: a lane per mesh; a double-click on %s\'s at frame 20: hidden from there (a step key)'
          % mesh, [(kk[0], kk[1], kk[2]) for kk in KF.keys(p.keys, KF.VIS, mesh)], [(20, [0.0], 'step')])
    w.act_undo.trigger()
    SH.pump(50)
    p = doc.parts[name]
    check('S undo from the window: the visibility key gone', KF.keys(p.keys, KF.VIS, mesh), [])
    # a trigger platform
    ed.select(('collision', 2))
    SH.pump(50)
    w.trigger_acts[1].trigger()
    SH.pump(50)
    check('S Animation triggers > Trigger platform (collision 2 selected): _tag_STP0001_<its link>',
          [e.subname for e in doc.lvd.points if GM.hazard('gpt', e) == GM.TRIGGER_PLATFORM],
          ['_tag_STP0001_' + doc.lvd.collisions[2].subname])
    # Master & packs
    w.act_master.trigger()
    SH.pump(100)
    mp = w.master_page
    check('T File > Master & packs: its tab shown (the bottom panel\'s, beside the Timeline)',
          (w.bottom.currentWidget() is mp, mp.isVisible()), (True, True))
    mp.use_project_exe()
    mp.scan()
    mp.wait()
    SH.pump(300)
    check('T Scan (the project\'s executable, vanilla): the clone tool\'s master scan report and summary in the tab',
          (mp.report is not None, bool(mp.summary.text()), 'vanilla' in mp.text.toPlainText().lower()),
          (True, True, True))
    ok = mp.check_merge()
    check('T Check merge with no pack: the plan (the project\'s own clones first), ready',
          (ok, mp.text.toPlainText().startswith('Merge plan')), (True, True))
    w.ed.dirty = False
    w.close()
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
