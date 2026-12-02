#!/usr/bin/env python3
"""(1.12) The window's 1.12 parts: Take parts' "Also add its gimmick" (a paired part clicked: the check box and what
comes with it shown; a part with no pair: no check box; ticked: the part and its ladder copied to the spot clicked, the
ladder at the part's foot; one undo step), File > New from template (Miiverse: the template's stage, its keyed platform,
its rule, its light set; the game view at a frame with the platform up), and their screenshots. Needs PySide6 and a
display (run_all runs it under xvfb-run, with python -I).

  python3 v112_gui_test.py PROJECT WORK [SHOTS]

PROJECT: a project whose data folder has Battlefield, 75m (XDonkey) and Miiverse (the user's own stage folders);
WORK: a folder for the settings file; SHOTS: where the screenshots go (48-50). Prints a line per check."""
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
    shots = sys.argv[3] if len(sys.argv) > 3 else os.path.join(work, 'shots')
    os.makedirs(shots, exist_ok=True)
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
    app = QApplication(sys.argv[:1])

    def no_box(*a, **_k):
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import logic as LGX
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import templates as TP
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

    def shot(name, widget=None):
        SH.pump(250)
        img = (widget or w).grab()
        img.save(os.path.join(shots, name + '.png'))

    def mouse(kind, x, y):
        btn = Qt.LeftButton if kind != QEvent.MouseMove else Qt.NoButton
        pt = QPointF(x, y)
        ev = QMouseEvent(kind, pt, v.mapToGlobal(pt), btn, Qt.LeftButton if kind != QEvent.MouseButtonRelease
                         else Qt.NoButton, Qt.NoModifier)
        QApplication.sendEvent(v, ev)

    # ---- Take parts: a paired part
    seen = {}

    def fake_exec(self):
        i = self.stage.findText('XDonkey')
        if self.stage.currentIndex() == i:
            self._load()
        self.stage.setCurrentIndex(i)
        SH.pump(200)
        seen['stage'] = (i, self.stage.count())
        items = {self.parts.item(k).data(Qt.UserRole): self.parts.item(k) for k in range(self.parts.count())}
        self.parts.setCurrentItem(items['stc_CHIKEI_set'])
        SH.pump(100)
        seen['unpaired'] = not self.pair_box.isHidden()
        self.parts.setCurrentItem(items['stc_HASIGO_03_set'])
        SH.pump(100)
        seen['paired'] = (not self.pair_box.isHidden(), self.pair_box.text(), self.pair_info.text()[:80])
        self.pair_box.setChecked(True)
        seen['ticked'] = items['stc_HASIGO_03_set'].checkState() == Qt.Checked
        self.resize(1100, 680)
        shot('48_take_parts_paired_gimmick', self)
        return QDialog.Accepted
    D.CopyPartsDialog.exec = fake_exec
    v.cam.side = True
    SH.pump(100)
    w.copy_parts()
    x, y = v.width() * 0.62, v.height() * 0.35
    spot = v.plane(x, y)
    mouse(QEvent.MouseButtonPress, x, y)
    mouse(QEvent.MouseButtonRelease, x, y)
    SH.pump(400)
    w.end_placement()                    # (1.17) placing goes on after a click until Esc / a right click
    check('Take parts: a part with no pair (75m\'s stc_CHIKEI_set) shows no check box', seen.get('unpaired'), False)
    check('Take parts: a paired part (75m\'s stc_HASIGO_03_set) shows "Also add its gimmick" with what comes '
          '(a ladder 10 x 64) and where it was read; ticking it ticks the part',
          (seen.get('paired', (None,))[0], 'a ladder 10 x 64' in (seen.get('paired') or ('', '', ''))[1],
           'From constants in the code' in (seen.get('paired') or ('', '', ''))[2], seen.get('ticked')),
          (True, True, True, True))
    lad = [s for s in ed.doc.lvd.shapes if s.subname.startswith('_tag_LDR')]
    sp = ed.snapped(*spot) if ed.snap else spot
    part = ed.doc.parts.get('stc_HASIGO_03_set')
    got = None
    if part is not None and lad:
        lo, hi = RD.PartModel(part).bounds(0)
        got = (round(float(lo[0] + hi[0]) / 2 - (lad[0].shape.v[0] + lad[0].shape.v[1]) / 2, 2),
               round(float(lo[1]) - lad[0].shape.v[2], 2), round(lad[0].shape.v[3] - lad[0].shape.v[2], 2),
               [round(float(t), 1) for t in ((lo + hi) / 2)[:2]])
    check('the part and its ladder copied to the spot clicked: the ladder (_tag_LDR, 64 high) centred on the part, its '
          'foot at the part\'s foot, the part\'s middle at the spot', (len(lad), GM.hazard('shape', lad[0]) if lad
                                                                     else None, got),
          (1, 'ladder', (0.0, 0.0, 64.0, [round(float(sp[0]), 1), round(float(sp[1]), 1)])))
    v.cam.side = False
    w.view.frame_all()
    ed.select(('shape', ed.doc.lvd.shapes.index(lad[0]))) if lad else None
    shot('49_paired_ladder_copied')
    label = ed.undo_label()
    ed.undo()
    SH.pump(100)
    check('one undo step (%s): the part and its ladder gone' % label,
          ('stc_HASIGO_03_set' in ed.doc.parts, any(s.subname.startswith('_tag_LDR') for s in ed.doc.lvd.shapes)),
          (False, False))

    # ---- File > New from template
    dlg_seen = {}

    def fake_tpl(self):
        dlg_seen['items'] = [self.list.item(k).text() for k in range(self.list.count())]
        for k in range(self.list.count()):          # (1.17: Blank Stage A is listed first) the Miiverse rising one
            if self.list.item(k).data(Qt.UserRole) == 'miiverse_rising':
                self.list.setCurrentRow(k)
        dlg_seen['info'] = self.info.text()
        self.resize(720, 400)
        shot('50_template_dialog', self)
        return QDialog.Accepted
    D.TemplateDialog.exec = fake_tpl
    ed.dirty = False
    w.new_from_template()
    SH.pump(600)
    ed = w.ed
    check('File > New from template: the dialog lists "Miiverse, neutral lighting, rising top platform" on Miiverse '
          '(in the data folder), with its description', (any(t.startswith('Miiverse, neutral lighting') for t in
                                                             dlg_seen.get('items', [])),
                                                         'Kalos' in dlg_seen.get('info', '')), (True, True))
    doc = ed.doc
    p = doc.parts.get('dyr_platform_top_set')
    lg = LGX.read(doc)
    check('the template applied: Miiverse with its top platform a keyed part (once, started by the logic), its rule, '
          'its neutral light set; no undo history (a new stage), unsaved',
          (doc.name, p is not None and p.keys['mode'], len(lg['rules']), w.view.lights.game_set(0)['ambient'],
           ed.undo_label(), ed.dirty), ('Miiverse', 'once', 1, (0.5, 0.5, 0.5), None, True))
    r, hold, _d, _c, first = TP.kalos_cycle()
    from sm4sheasystageeditor.gui import gameview
    gameview.set_game_view(w, True)
    w.view.frame = float(first + r + 60)
    w.view.frame_all()
    w.view.update()
    shot('51_template_miiverse_platform_up')
    w.view.frame = 0.0
    w.view.update()
    shot('52_template_miiverse_platform_down')
    ed.dirty = False
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
