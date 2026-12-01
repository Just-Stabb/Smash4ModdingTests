#!/usr/bin/env python3
"""(1.6) The gimmick sections in the window: the Scene panel lists the damage shapes, general shapes and points with
their "In game" status (the Final Smash points live, the rest stage code only), the viewport draws them (and hides
them with View > Show > Gimmicks), a click selects one (Properties shows its page and its values), dragging its
middle / a corner / its radius moves / resizes it as one undo step, typed values, Stage > Add gimmick, Del, undo /
redo back to the collision file byte for byte. Runs the window (needs PySide6 and a display: run_all runs it under
xvfb-run).

  python3 gimmicks_gui_test.py STAGE_FOLDER WORK

STAGE_FOLDER: a stage folder whose collision file has gimmick sections (run_all makes one: Battlefield's folder with
the Great Cave Offensive's collision file). Prints a line per check."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)

FAILS = []
N = [0]


def check(what, got, want=True):
    ok = got == want
    N[0] += 1
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    folder, work = sys.argv[1:3]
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

    def mouse(kind, x, y):
        btn = Qt.LeftButton if kind != QEvent.MouseMove else Qt.NoButton
        pt = QPointF(x, y)
        ev = QMouseEvent(kind, pt, view.mapToGlobal(pt), btn, Qt.LeftButton if kind != QEvent.MouseButtonRelease
                         else Qt.NoButton, Qt.NoModifier)
        QApplication.sendEvent(view, ev)

    def drag(a, b, steps=5):
        mouse(QEvent.MouseButtonPress, a.x(), a.y())
        for s in range(1, steps + 1):
            mouse(QEvent.MouseMove, a.x() + (b.x() - a.x()) * s / steps, a.y() + (b.y() - a.y()) * s / steps)
            SH.pump(10)
        mouse(QEvent.MouseButtonRelease, b.x(), b.y())
        SH.pump(100)

    def no_box(*a, **_k):
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import scene as SC
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    w = MainWindow()
    w.resize(1500, 900)
    w.show()
    SH.pump(300)
    w.set_doc(ST.StageDoc.load(folder))
    SH.pump(400)
    ed, doc, panel, view = w.ed, w.ed.doc, w.tree, w.view
    raw = doc.lvd.write()
    gids = [n for n in SC.all_ids(doc) if SC.kind(n) in SC.GIMMICK_KINDS]
    check('O the Scene panel lists every gimmick element (%d: damage shapes, general shapes, points)' % len(gids),
          (all(n in panel.items for n in gids), len(gids)),
          (True, len(doc.lvd.damage) + len(doc.lvd.shapes) + len(doc.lvd.points)))
    fs = next(n for n in gids if SC.kind(n) == 'gpt' and GM.kirifuda(SC._items(doc, 'gpt')[int(SC.key(n))]))
    other = next(n for n in gids if SC.kind(n) == 'shape')
    check('O "In game": a Final Smash point live, an area stage code only',
          (panel.items[fs].text(1), panel.items[other].text(1)), (SC.STATUS_TEXT['live'], SC.STATUS_TEXT['code']))
    check('O the tooltip says what the game does with it', 'StageBase' in panel.items[fs].toolTip(0), True)
    # the viewport: side view, the area framed
    view.cam.side = True
    k, i = 'shape', int(SC.key(other))
    e = doc.lvd.shapes[i]
    cx, cy = GM.center(k, e)
    view.cam.target[:] = [cx, cy, 0]
    view.cam.dist = 300.0
    view.update()
    SH.pump(200)
    img_on = view.grab().toImage()
    w.show_acts['gimmicks'].setChecked(False)
    SH.pump(200)
    img_off = view.grab().toImage()
    w.show_acts['gimmicks'].setChecked(True)
    SH.pump(200)
    (q,), _f = view.P([(cx, cy)])
    check('O drawn in the viewport (and hidden with View > Show > Gimmicks)', img_on != img_off, True)
    # click inside it: selected, its Properties page
    ed.select(None)
    mouse(QEvent.MouseButtonPress, q.x(), q.y())
    mouse(QEvent.MouseButtonRelease, q.x(), q.y())
    SH.pump(100)
    check('O a click inside the area selects it (viewport -> tree -> Properties)',
          (ed.sel, [panel.nid(t) for t in panel.tree.selectedItems()], w.props.stack.currentWidget() is
           w.props.forms['gimmick'][0]), ((k, i), ['shape:%d' % i], True))
    check('O its Properties: x, y, width, height shown (no radius)',
          (w.props.gim_spins['width'].isVisibleTo(w.props), w.props.gim_spins['radius'].isVisibleTo(w.props),
           abs(w.props.gim_spins['x'].value() - cx) < 0.01), (True, False, True))
    # drag the middle 20 units right
    n0 = len(ed.undo_stack)
    (q2,), _f = view.P([(cx + 20, cy)])
    drag(q, q2)
    nx, _ny = GM.center(k, doc.lvd.shapes[i])
    check('O dragged by its middle: moved about 20 units, one undo step', (abs(nx - cx - 20) < 3,
                                                                           len(ed.undo_stack) - n0), (True, 1))
    # a corner
    l, r, b, t = doc.lvd.shapes[i].shape.v
    (qc,), _f = view.P([(r, t)])
    (qd,), _f = view.P([(r + 10, t + 10)])
    drag(qc, qd)
    v2 = doc.lvd.shapes[i].shape.v
    check('O its top-right corner dragged: wider and taller, the other corner kept',
          (v2[0] == l, v2[2] == b, v2[1] > r + 5, v2[3] > t + 5), (True, True, True, True))
    # typed values
    w.props.gim_spins['width'].setValue(64.0)
    SH.pump(50)
    v3 = doc.lvd.shapes[i].shape.v
    check('O a typed width: 64 about its middle', round(v3[1] - v3[0], 3), 64.0)
    # Stage > Add gimmick: a damager sphere, its radius dragged
    act = next(a for a in w.gimmick_acts if a.text().startswith('Damage shape: hurts'))
    act.trigger()
    SH.pump(100)
    di = len(doc.lvd.damage) - 1
    d = doc.lvd.damage[di]
    check('O Stage > Add gimmick > Damage shape: a damager sphere, selected, stage code only',
          (ed.sel, d.name.startswith('DamagerSphere_'), d.type, panel.items['dmg:%d' % di].text(1)),
          (('dmg', di), True, 2, SC.STATUS_TEXT['code']))
    view.cam.target[:] = [d.v[0], d.v[1], 0]
    view.update()
    SH.pump(100)
    r0 = d.v[3]
    (qr,), _f = view.P([(d.v[0] + r0, d.v[1])])
    (qs,), _f = view.P([(d.v[0] + r0 + 6, d.v[1])])
    drag(qr, qs)
    check('O its radius handle dragged: bigger', doc.lvd.damage[di].v[3] > r0 + 3, True)
    # Add Final Smash points: refused (the stage has them), shown in the log; Del deletes the selection
    w.act_delete.trigger()
    SH.pump(100)
    check('O Del deletes the selected damage shape', len(doc.lvd.damage), di)
    # undo everything: the collision file byte for byte
    while ed.undo_stack:
        ed.undo()
    SH.pump(100)
    check('O undo of every step: the collision file byte for byte', doc.lvd.write() == raw, True)
    while ed.redo_stack:
        ed.redo()
    check('O redo: the edits back (the area 64 wide)', round(doc.lvd.shapes[i].shape.v[1] -
                                                             doc.lvd.shapes[i].shape.v[0], 3), 64.0)

    # ---- (1.7) P. hazards of the stage clones: Stage > Add gimmick > Ladder / Spring / Water, a spring's power,
    # Stage > Damage floors
    raw2 = doc.lvd.write()
    made = {}
    for what in ('ladder', 'spring', 'water'):
        act = next(a for a in w.gimmick_acts if a.text().lower().startswith(what))
        act.trigger()
        SH.pump(100)
        made[what] = ed.sel
    lab = {wh: (GM.label(*made[wh][:1], doc.lvd.shapes[made[wh][1]]), panel.items['shape:%d' % made[wh][1]].text(1))
           for wh in made}
    check('P Stage > Add gimmick > Ladder / Spring / Water: tagged rectangles (_tag_LDR / SPR / WTR), live on the '
          'stage clones in the Scene panel', ([doc.lvd.shapes[made[wh][1]].subname[:8] for wh in made],
                                               [v[1] for v in lab.values()]),
          (['_tag_LDR', '_tag_SPR', '_tag_WTR'], [SC.STATUS_TEXT['live']] * 3))
    si = made['spring'][1]
    ed.sel = made['spring']
    ed.changed('selection')
    SH.pump(100)
    pw = w.props.gim_spins['power']
    check('P a spring\'s page shows its power (the game\'s own 2.0) and its status', (pw.isVisible(), pw.value(),
                                                                                       'GconEventSpring' in
                                                                                       w.props.gim_info.text()),
          (True, 2.0, True))
    pw.setValue(3.5)
    SH.pump(50)
    pts = [p for p in doc.lvd.points if GM.hazard('gpt', p) == 'spring power']
    check('P its power typed (3.5): a point with its tag, x 3.5; not drawn in the viewport, not picked',
          ([(p.subname[:12], p.x) for p in pts], GM.spring_power(doc.lvd, doc.lvd.shapes[si]),
           all(GM.settings_point('gpt', p) for p in pts)), ([('_tag_SPR0001', 3.5)], 3.5, True))
    view.cam.target[:] = [pts[0].x, pts[0].y, 0]
    view.update()
    SH.pump(100)
    (qp,), _f = view.P([(pts[0].x, pts[0].y)])
    hit = view.hit(qp.x(), qp.y())
    check('P a click where the power point\'s values would put it doesn\'t pick it',
          hit is None or hit[0] != 'gpt' or doc.lvd.points[hit[1]] not in pts, True)
    # Damage floors
    from sm4sheasystageeditor.gui import dialogs as D
    real_exec = D.DamageFloorsDialog.exec

    def fill(dlg):
        dlg.boxes[1].setChecked(True)
        dlg.widgets[1]['damage'].setValue(12.0)
        dlg.widgets[1]['angle'].setValue(45)
        dlg.boxes[2].setChecked(True)
        dlg.boxes[3].setChecked(False)
        return D.QDialog.Accepted
    D.DamageFloorsDialog.exec = fill
    try:
        w.act_damage_floors.trigger()
        SH.pump(100)
    finally:
        D.DamageFloorsDialog.exec = real_exec
    check('P Stage > Damage floors: spikes damage 12 / angle 45, lava the defaults (flame), frostbite none',
          (ed.damage_floor(1), ed.damage_floor(2), ed.damage_floor(3)),
          (dict(GM.FLOOR_DEFAULTS[1], damage=12.0, angle=45), GM.FLOOR_DEFAULTS[2], None))
    check('P the dialog lists the three types with their surfaces', [g.title() for g in w.last_dialog.boxes.values()],
          ['Spikes (surface 0x12)', 'Lava (surface 0x13)', 'Frostbite (surface 0x14)'])
    n_undo = 0
    while doc.lvd.write() != raw2 and ed.undo_stack:
        ed.undo()
        n_undo += 1
    check('P undo of the hazards, the power and the floors (%d steps): the collision file byte for byte' % n_undo,
          (doc.lvd.write() == raw2, n_undo), (True, 6))
    # (1.8) Stage > Add gimmick > Hazards (Sm4shCloneTool 2.7)
    act = {a.text().split()[0].lower(): a for a in w.hazard_acts}
    act['wind'].trigger()
    SH.pump(100)
    wsel = ed.sel
    check('R Stage > Add gimmick > Hazards > Wind: a _tag_WND0001 rectangle, selected, live in the Scene panel; its '
          'page shows its strength and angle',
          (doc.lvd.shapes[wsel[1]].subname[:12], panel.items['shape:%d' % wsel[1]].text(1),
           w.props.gim_spins['strength'].isVisible(), w.props.gim_spins['angle'].isVisible(),
           w.props.gim_spins['speed'].isVisible()), ('_tag_WND0001', SC.STATUS_TEXT['live'], True, True, False))
    w.props.gim_spins['strength'].setValue(2.5)
    SH.pump(50)
    check('R its strength typed (2.5): its values point', ed.hazard_settings(*wsel)['strength'], 2.5)
    ed.sel = ('line', 0, 0)
    ed.changed('selection')
    SH.pump(50)
    act['conveyor'].trigger()
    SH.pump(100)
    check('R ... > Conveyor on the selected line: a _tag_CNV0001 rectangle over it, its page shows its speed',
          (doc.lvd.shapes[ed.sel[1]].subname[:12], w.props.gim_spins['speed'].isVisible(),
           w.props.gim_spins['speed'].value()), ('_tag_CNV0001', True, 0.5))
    print('%d checks, %d failed' % (N[0], len(FAILS)))
    w.ed.dirty = False
    w.close()
    del app
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
