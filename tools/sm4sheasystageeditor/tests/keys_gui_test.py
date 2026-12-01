#!/usr/bin/env python3
"""(1.5) The keys in the window: a model imported into Battlefield with its collision under it, Properties > Animate
with keys (the folder dyr_, the Timeline tab with its keys; the Scene tree's key icon and "keys", the collision
"bound (moves in game)"), K keying the bone, the lanes (a double-click adds a key, a click selects, a drag moves it by
whole frames on the snap, Del / Ctrl+C / Ctrl+V), the value fields and the easing, the length and the play mode ((1.9)
Once offered: Sm4shCloneTool 2.8), undo / redo from the window, the viewport's preview (the part's bone = the keys; its bound
collision drawn where the game puts it). Needs PySide6 and a display (run_all runs it under xvfb-run).

  python3 keys_gui_test.py PROJECT MODELS WORK

PROJECT: a project folder whose data folder has Battlefield (opened, never changed); MODELS: model_writers.py's folder
(scene.obj); WORK: a folder for the settings file. Prints a line per check."""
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
    project, models, work = sys.argv[1:4]
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    import numpy as np
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QKeyEvent, QMouseEvent
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv[:1])

    def no_box(*a, **_k):
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor import formats as FM
    from sm4sheasystageeditor import keyframes as KF
    from sm4sheasystageeditor import meshio
    from sm4sheasystageeditor import modelbuild as MB
    from sm4sheasystageeditor import scene as SC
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
    n = ed.import_model(meshio.load(os.path.join(models, 'scene.obj')),
                        MB.ImportOptions('lift', 'auto', 0, 1.0, (0, 0, 0), (0, 60, 0)))
    ed.collision_from_part(n)
    cols = [c.name for c in doc.lvd.collisions[-3:]]
    ed.set_parent(['col:' + c for c in cols], 'part:' + n)
    ed.select(('part', n))
    SH.pump(150)
    props = w.props
    check('N Properties of an imported part: "Animate with keys" with its pivot (the model\'s middle) and what it does',
          (props.anim_btn.isVisibleTo(props), props.keys_btn.isVisibleTo(props), props.pivot() is not None,
           'dyr_lift_set' in props.anim_info.text().replace('​', '')), (True, False, True, True))
    props.pvx.setValue(25.0)
    props.anim_btn.click()
    SH.pump(200)
    name = 'dyr_lift_set'
    p = doc.parts.get(name)
    check('N Animate with keys: the part keyed as %s (one undo step), its pivot as typed, the Timeline tab shown with '
          'its keys' % name, (p is not None and p.keyed, ed.undo_label(), p.keys['pivot'][0] if p else None,
                              w.bottom.currentIndex(), w.keys.part, w.keys.lanes.isVisibleTo(w.keys)),
          (True, 'animate %s with keys' % n, 25.0, 2, name, True))
    tree = w.tree
    it = tree.items.get('part:' + name)
    check('N the Scene tree: the part with a key icon and "keys (plays in game)", its collision "bound (moves in game)"',
          (it is not None and not it.icon(0).isNull(), it.text(1) if it else None,
           tree.items['col:' + cols[0]].text(1)), (True, 'keys (plays in game)', SC.STATUS_TEXT['bound']))
    k = w.keys
    bone = k.bone
    # K: all three channels at frame 0
    w.view.setFocus()
    w.act_key.trigger()
    SH.pump(50)
    check('N K keys the bone at the frame shown (0): position, rotation and scale',
          [f for ch in KF.CHANNELS for f in KF.all_frames({'bones': {bone: {ch: KF.keys(p.keys, bone, ch)}}})],
          [0, 0, 0])
    # a double-click on the position lane at frame 60
    lanes = k.lanes

    def mouse(kind, f, ch, buttons=Qt.LeftButton, mods=Qt.NoModifier):
        y = lanes.row * (KF.CHANNELS.index(ch) + 1) + lanes.row / 2
        x = lanes._x(f)
        btn = Qt.LeftButton if kind != QEvent.MouseMove else Qt.NoButton
        ev = QMouseEvent(kind, QPointF(x, y), lanes.mapToGlobal(QPointF(x, y)), btn, buttons, mods)
        QApplication.sendEvent(lanes, ev)
        SH.pump(30)

    mouse(QEvent.MouseButtonDblClick, 60, 'pos')
    check('N a double-click on the position lane at frame 60 adds a position key there',
          [kk[0] for kk in KF.keys(p.keys, bone, 'pos')], [0, 60])
    mouse(QEvent.MouseButtonPress, 60, 'pos')
    mouse(QEvent.MouseButtonRelease, 60, 'pos', Qt.NoButton)
    check('N a click selects it; its value in the fields', (k.refs(), k.vx.isEnabled()), ([(bone, 'pos', 60)], True))
    k.vx.setValue(40.0)
    k.vy.setValue(20.0)
    SH.pump(50)
    check('N typing x 40, y 20: the key\'s value (two undo steps)',
          next(kk for kk in KF.keys(p.keys, bone, 'pos') if kk[0] == 60)[1], [40.0, 20.0, 0.0])
    k.ease.setCurrentIndex(KF.EASES.index('inout'))
    k.ease.activated.emit(KF.EASES.index('inout'))
    check('N the easing box: ease in-out on the selected key',
          next(kk for kk in KF.keys(p.keys, bone, 'pos') if kk[0] == 60)[2], 'inout')
    # drag it to frame 47 with the snap at 5 frames: lands on 45
    k.snap_box.setCurrentIndex(k.snap_box.findData(5))
    mouse(QEvent.MouseButtonPress, 60, 'pos')
    mouse(QEvent.MouseMove, 47, 'pos', Qt.LeftButton)
    mouse(QEvent.MouseButtonRelease, 47, 'pos', Qt.NoButton)
    check('N dragging the key to frame 47 with the snap at 5 frames: it lands on 45 (one undo step), still selected',
          ([kk[0] for kk in KF.keys(p.keys, bone, 'pos')], ed.undo_label(), k.refs()),
          ([0, 45], 'move 1 key(s) by -15', [(bone, 'pos', 45)]))
    # the preview: the bone at frame 30 = the keys; the bound collision where the game puts it
    w.view.seek(30)
    SH.pump(200)
    pm = w.view.renderer.model(name) if w.view.renderer else None
    got = pm.bone_matrices(30)[0] if pm else None
    want = KF.worlds(p.keys, p.bones(), 30)[0]
    c = doc.lvd.collisions[SC.col_index(doc, cols[0])]
    t = w.view.game_xform(c)
    check('N the viewport plays the keys: the part\'s bone at frame 30 = the keys\' (its .omo), its bound collision '
          'drawn where the game puts it (scene.game_points)',
          (got is not None and bool(np.abs(got - want).max() < 1e-2), t is not None and np.allclose(
              SC.apply_2d(t, [(float(v[0]), float(v[1])) for v in c.verts]), SC.game_points(c, p, 30), atol=1e-4)),
          (True, True))
    # copy / paste / delete on the lanes, at the frame shown
    lanes.setFocus()
    QApplication.sendEvent(lanes, QKeyEvent(QEvent.KeyPress, Qt.Key_C, Qt.ControlModifier))
    w.view.seek(90)
    SH.pump(50)
    QApplication.sendEvent(lanes, QKeyEvent(QEvent.KeyPress, Qt.Key_V, Qt.ControlModifier))
    SH.pump(50)
    check('N Ctrl+C / Ctrl+V on the lanes: the key copied to the frame shown (90), its value and easing with it',
          [(kk[0], kk[1], kk[2]) for kk in KF.keys(p.keys, bone, 'pos')],
          [(0, [0.0, 0.0, 0.0], 'linear'), (45, [40.0, 20.0, 0.0], 'inout'), (90, [40.0, 20.0, 0.0], 'inout')])
    lanes.sel = {(bone, 'pos', 90)}
    QApplication.sendEvent(lanes, QKeyEvent(QEvent.KeyPress, Qt.Key_Delete, Qt.NoModifier))
    SH.pump(50)
    check('N Del on the lanes deletes the selected key', [kk[0] for kk in KF.keys(p.keys, bone, 'pos')], [0, 45])
    # the length, the play mode
    k.length.setValue(90)
    SH.pump(50)
    i = k.mode.findData('pingpong')
    k.mode.setCurrentIndex(i)
    k.mode.activated.emit(i)
    SH.pump(50)
    once = k.mode.model().item(KF.MODES.index('once'))
    check('N the length (90) and Ping-pong from the Timeline tab; (1.9) Once listed and selectable (Sm4shCloneTool 2.8)',
          (p.keys['length'], p.keys['mode'], p.animation().frames, once.isEnabled()), (90, 'pingpong', 181, True))
    # undo / redo from the window
    before = dict(p.keys, bones={b: {c_: [list(x) for x in v] for c_, v in ch.items()} for b, ch in
                                 p.keys['bones'].items()})
    w.act_undo.trigger()
    SH.pump(50)
    p = doc.parts[name]
    mid = p.keys['mode']
    w.act_redo.trigger()
    SH.pump(50)
    p = doc.parts[name]
    check('N Undo / redo from the window: the play mode back to Loop and again Ping-pong, the Timeline tab following',
          (mid, p.keys == before, KF.MODES[k.mode.currentIndex()]), ('loop', True, 'pingpong'))
    # K at another frame keys the bone's value there now (the motion unchanged)
    w.view.seek(20)
    SH.pump(50)
    w0 = KF.worlds(p.keys, p.bones(), 20)[0]
    w.view.setFocus()
    w.act_key.trigger()
    SH.pump(50)
    check('N K at frame 20: a key on each channel with the value there now (the pose there unchanged)',
          (all(any(kk[0] == 20 for kk in KF.keys(p.keys, bone, ch)) for ch in KF.CHANNELS),
           bool(np.abs(KF.worlds(p.keys, p.bones(), 20)[0] - w0).max() < 1e-9)), (True, True))
    check('N the checks: the keyed part\'s animation is what the game reads (no error)',
          [i.text for i in ed.checks() if 'dyr_lift_set' in i.text and i.severity == 'error'], [])
    w.ed.dirty = False
    w.close()
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
