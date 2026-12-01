#!/usr/bin/env python3
"""(1.10) The window's 1.10 parts: Take parts from another stage with its preview (a part's name clicked: drawn by the
viewport's renderer beside the list, turned with the mouse, another part, played), View > Show > Labels (Ctrl+L, its
kinds, saved in the settings; the selected and hovered object's label kept), View > Hide by group (spawns, floors,
a hazard kind, a model layer: not drawn, not picked, the stage's files unchanged, kept with the project, Show all),
the Timeline's Restarts and the item event, Stage > Add gimmick > Hazards > Tornado path. Needs PySide6 and a display
(run_all runs it under xvfb-run).

  python3 v110_gui_test.py PROJECT WORK

PROJECT: a project folder whose data folder has Battlefield (and Kongo Jungle 64); WORK: a folder for the settings
file. Prints a line per check."""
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
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import groups as GRP
    from sm4sheasystageeditor import keyframes as KF
    from sm4sheasystageeditor.gui import dialogs as D
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    w = MainWindow()
    w.settings['hide_points'] = False            # (1.12) the 1.10 test starts with every group shown, as 1.10 did
    w.resize(1500, 950)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(300)
    ed = w.ed
    doc = ed.doc
    v = w.view

    # ---- Take parts: the preview
    dlg = D.CopyPartsDialog(w, w.project, doc)
    dlg.show()
    SH.pump(200)
    i = dlg.stage.findData(('vanilla', '64Jungle'))
    if i < 0:
        i = dlg.stage.findData(('vanilla', 'BattleField_f'))
    dlg.stage.setCurrentIndex(i)
    SH.pump(200)
    pv = dlg.preview
    first = dlg.parts.item(0)
    dlg.parts.setCurrentItem(first)
    SH.pump(400)
    img = pv.last[1] if pv.last else None
    import numpy as np
    drawn = img is not None and int((np.abs(img[:, :, :3].astype(int) - img[0, 0, :3].astype(int)).sum(2) > 30).sum())
    check('Take parts: a part\'s name clicked: drawn in the preview beside the list (the viewport\'s renderer, '
          'offscreen; %s pixels not the background), the line says what (its layer, its place)' % drawn,
          (pv.part, bool(drawn and drawn > 200), first.data(Qt.UserRole) in pv.info.text(),
           first.checkState() == Qt.Unchecked), (first.data(Qt.UserRole), True, True, True))
    a0 = img.copy() if img is not None else None
    n0 = pv.drawn
    pv.turn(60, 10)
    SH.pump(200)
    check('the preview turned with the mouse (a drag: drawn again, another picture)',
          (pv.drawn > n0, pv.last is not None and a0 is not None and bool(np.abs(pv.last[1].astype(int) -
                                                                                   a0.astype(int)).sum() > 0)),
          (True, True))
    second = dlg.parts.item(min(1, dlg.parts.count() - 1))
    dlg.parts.setCurrentItem(second)
    SH.pump(300)
    check('another part clicked: it is drawn instead (its name in the line), the list still usable (ticking a part '
          'is its own)', (pv.part, second.data(Qt.UserRole) in pv.info.text(), pv.last[0] if pv.last else None),
          (second.data(Qt.UserRole), True, second.data(Qt.UserRole)))
    def frames(it):
        a = dlg.src.parts[it.data(Qt.UserRole)].animation()
        return a.frames if a is not None else 0
    anim = next((dlg.parts.item(j) for j in range(dlg.parts.count()) if frames(dlg.parts.item(j)) > 20), None)
    if anim is not None:
        dlg.parts.setCurrentItem(anim)
        SH.pump(200)
        f0 = pv.frame
        pv.play.setChecked(True)
        for _ in range(3):
            pv._tick()
        SH.pump(100)
        pv.play.setChecked(False)
        check('an animated part: Play advances its frame (drawn at it)', (pv.play.isEnabled(), pv.frame > f0,
                                                                          pv.last[3] == pv.frame), (True, True, True))
    sizes = dlg.split.sizes()
    check('the preview beside the lists in a splitter (both shown)', (len(sizes), min(sizes) > 100), (2, True))
    dlg.reject()
    SH.pump(100)

    # ---- labels
    lab = w.show_acts['labels']
    on0 = v.show['labels']
    lab.trigger()
    SH.pump(50)
    st = json.load(open(path))
    check('View > Show > Labels (Ctrl+L): off, saved in the settings; its kinds (camera and blast zone, item spawners, '
          'collision and ledges, gimmicks) in View > Show too',
          (on0, v.show['labels'], lab.shortcut().toString(), st.get('show', {}).get('labels', st.get('show.labels')),
           sorted(k for k in w.show_acts if k.startswith('labels_'))),
          (True, False, 'Ctrl+L', False, ['labels_boxes', 'labels_collision', 'labels_gimmicks', 'labels_items',
                                          'labels_shapes']))     # (1.13) the general shapes' and points' own
    drawn_labels = []
    real = v._label

    def spy(p, pt, text, key='text', cat=None, force=False):
        before = len(drawn_labels)
        drawn_labels.append(None)
        real(p, pt, text, key, cat, force)
        if force or (v.show['labels'] and v.show.get('labels_' + (cat or ''), True)):
            drawn_labels[before] = text
    v._label = spy
    ed.select(('camera', 0))
    v.overlay.repaint()
    SH.pump(50)
    shown = [t for t in drawn_labels if t]
    check('labels off: none drawn but the selected object\'s (the camera box)', shown, ['Camera'])
    lab.trigger()
    w.show_acts['labels_boxes'].trigger()
    ed.select(None)
    del drawn_labels[:]
    v.overlay.repaint()
    SH.pump(50)
    shown = [t for t in drawn_labels if t]
    check('labels on, Labels: camera and blast zone off: the boxes\' labels not drawn, the others are',
          ('Camera' in shown, 'Blast zone' in shown, len(shown) > 0), (False, False, True))
    w.show_acts['labels_boxes'].trigger()
    v._label = real

    # ---- hide by group
    raw = doc.lvd.write()
    sp = doc.lvd.spawns[0]
    q = v.P([(sp.x, sp.y)])[0][0]
    hit0 = v.hit(q.x(), q.y())
    w.fill_groups()
    keys = [a.data() for a in w.groups_menu.actions() if a.data()]
    w.hide_group('spawns', True)
    hit1 = v.hit(q.x(), q.y())
    check('View > Hide by group lists the stage\'s groups (spawns, floors, ledges, models by layer / prefix...); '
          'Spawns hidden: a spawn is not picked any more', (all(k in keys for k in ('spawns', 'respawns', 'col:floor',
                                                                                   'ledges', 'layer:0', 'prefix:stc_')),
                                                           hit0 and hit0[0], hit1 and hit1[0]),
          (True, 'spawn', (hit1 and hit1[0]) if hit1 and hit1[0] != 'spawn' else None))
    c = doc.lvd.collisions[0]
    pts = v.CP(c)[0]
    mid = ((pts[0].x() + pts[1].x()) / 2, (pts[0].y() + pts[1].y()) / 2)
    li = v.hit(*mid)
    w.hide_group(GRP.line_group(c, 0), True)
    li2 = v.hit(*mid)
    check('Collision: %s hidden: its line not picked' % GRP.line_group(c, 0),
          (li is not None and li[0] in ('line', 'vertex'), li2 is None or li2[0] not in ('line', 'vertex') or
           li2[1:3] != li[1:3]), (True, True))
    vis0 = v.visible_parts()
    w.hide_group('layer:0', True)
    vis1 = v.visible_parts()
    check('Models: the stage\'s layer hidden: its parts not drawn (nor picked: visible_parts), the far layers still '
          'drawn', (len(vis1) < len(vis0), all(doc.parts[n].draw_range != 0 for n in vis1)), (True, True))
    v.repaint()
    SH.pump(50)
    check('hiding never changes the stage\'s files', doc.lvd.write() == raw, True)
    w.fill_groups()
    ticked = sorted(a.data() for a in w.groups_menu.actions() if a.isCheckable() and a.isChecked())
    w.save_stage() if hasattr(w, 'save_stage') else None
    check('the hidden groups ticked in the menu, kept with the stage\'s scene tree (saved with the project)',
          (ticked, doc.scene.to_json().get('hidden_groups')), (sorted(['spawns', GRP.line_group(c, 0), 'layer:0']),
                                                              sorted(['spawns', GRP.line_group(c, 0), 'layer:0'])))
    w.hide_group(None, False)
    check('Show all: every group back', (GRP.hidden(doc), v.visible_parts() == vis0, v.hit(q.x(), q.y()) == hit0),
          (set(), True, True))

    # ---- Restarts, the item event (the Timeline)
    ed.select(('part', 'stc_Ring_neon_new_set'))
    SH.pump(50)
    w.animate_part()
    SH.pump(100)
    name = 'dyr_Ring_neon_new_set'
    k = w.keys
    w.trigger_acts[0].trigger()
    ed.select(('part', name))
    SH.pump(50)
    i = k.event.findData('item')
    k.event.setCurrentIndex(i)
    k.event.activated.emit(i)
    k.event_value.setValue(1)
    SH.pump(50)
    k.restart.setChecked(True)
    SH.pump(50)
    pts = [(e.x, e.y, e.z) for e in doc.lvd.points if GM.hazard('gpt', e) == GM.ANIM_SETTINGS]
    check('Timeline: Starts > When an item touches area n, area 1, Restarts ticked: the part\'s point x 6, y 1, z 2 '
          '(Sm4shCloneTool 2.9); the line says it', (KF.start(doc.parts[name].keys)['restart'], pts,
                                                     k.restart.isVisibleTo(k), 'item' in k.when.text()),
          (True, [(6.0, 1.0, 2.0)], True, True))

    # ---- the tornado's path (its values written as Add gimmick > Tornado writes them)
    GM.set_tornado_values(doc.lvd, {'speed': 1.0, 'wait_min': 300, 'wait_max': 600, 'active_min': 300,
                                    'active_max': 400, 'area_x0': -10, 'area_x1': 10, 'area_y2': 30})
    acts = {a.text(): a for a in w.hazard_acts}
    acts['Tornado path segment'].trigger()
    SH.pump(100)
    sel = ed.sel
    check('Stage > Add gimmick > Hazards > Tornado path segment: a segment across the view\'s middle, its start '
          'selected, its Properties the tornado\'s values', (sel[0], GM.hazard('gpt', doc.lvd.points[sel[1]]),
                                                             w.props.gim_spins['speed'].isVisibleTo(w.props),
                                                             w.props.gim_spins['speed'].value()),
          ('gpt', GM.TORNADO_PATH, True, 1.0))
    check('its Properties: one row a field (the names the tornado shares with other gimmicks, height / radius / speed, '
          'are the same fields; and its Name)', (w.props.gim_form.rowCount(), len(set(map(id, w.props.gim_spins.values())))),
          (len(w.props.gim_spins) + 1, len(w.props.gim_spins)))
    print('%d failed' % len(FAILS))
    ed.dirty = False
    w.close()
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
