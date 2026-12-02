#!/usr/bin/env python3
"""G9. (1.17) The window's placing with the mouse, the template button and the layers: Take parts opening the Parts
palette (the browser at once while it is empty), a part following the mouse as a ghost (its pixels, its place snapped,
in the side view and in 3D), left clicks placing it again and again, undo, Esc and a right click stopping, "More
parts..." adding to the list, the list's pictures, pin and order kept in the settings (a second window reads them),
an imported model placed the same way, the stage picker's "Start from a template..." making Blank Stage A, the
toolbar's layer shown (All layers by default; [ / ] step; only that layer drawn and picked; the banner), models moved
between layers by dropping them on the Scene tree's Layers rows (undo) and the right-click menus, and the screenshots
84 - 92. Needs PySide6 and a display (run_all runs it under xvfb-run, python -I).

  python3 v117_gui_test.py PROJECT WORK [SHOTS]"""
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


def cube_obj(path, size, origin):
    h = size / 2.0
    ox, oy, oz = origin
    vs = [(ox + x * h, oy + y * h * 0.4, oz + z * h * 0.5) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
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
    os.environ.pop('SM4SHEASYSTAGEEDITOR_EMULATE', None)
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    import numpy as np
    from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
    from PySide6.QtGui import QColor, QKeyEvent, QMouseEvent, QPainter, QPen
    from PySide6.QtWidgets import QAbstractItemView, QApplication, QDialog, QMessageBox
    app = QApplication(sys.argv[:1])   # noqa: F841
    boxes = []

    def box(*a, **_k):
        boxes.append(a[2] if len(a) > 2 else a)
        return QMessageBox.Yes
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(box))
    from sm4sheasystageeditor import layerview as LYV
    from sm4sheasystageeditor import placing as PL
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import settings as SET
    from sm4sheasystageeditor import templates as TP
    from sm4sheasystageeditor.gui import dialogs as D
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    s = SET.load()
    s['emulate'] = False
    SET.save(s)
    w = MainWindow()
    w.resize(1600, 1000)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(300)
    v = w.view
    data = w.project.data
    have = lambda n: os.path.isdir(os.path.join(data, 'stage', 'melee', n))   # noqa: E731

    def shot(name, widget=None):
        SH.pump(300)
        (widget or w).grab().save(os.path.join(shots, name + '.png'))

    def mouse(kind, x, y, button=Qt.LeftButton):
        btn = button if kind != QEvent.MouseMove else Qt.NoButton
        pt = QPointF(x, y)
        ev = QMouseEvent(kind, pt, v.mapToGlobal(pt), btn, button if kind == QEvent.MouseButtonPress else
                         Qt.NoButton, Qt.NoModifier)
        QApplication.sendEvent(v, ev)

    def click(x, y, button=Qt.LeftButton):
        mouse(QEvent.MouseButtonPress, x, y, button)
        mouse(QEvent.MouseButtonRelease, x, y, button)
        SH.pump(150)

    def key(k):
        QApplication.sendEvent(v, QKeyEvent(QEvent.KeyPress, k, Qt.NoModifier))
        SH.pump(120)

    def shortcut(k):
        v.setFocus()                                  # (the view's own key handling; the actions' shortcuts below)
        key(k)

    def picture():
        SH.pump(150)
        img = v.grabFramebuffer().convertToFormat(v.grabFramebuffer().Format.Format_RGBA8888)
        b = img.constBits()
        return np.frombuffer(b, np.uint8).reshape(img.height(), img.bytesPerLine() // 4, 4)[:, :img.width(), :3]\
            .astype(int)

    # what the browser picks each time it opens
    picks = []

    def fake_copy(self):
        stage_name, names = picks.pop(0)
        i = self.stage.findText(stage_name)
        if self.stage.currentIndex() == i:
            self._load()
        self.stage.setCurrentIndex(i)
        SH.pump(150)
        for k in range(self.parts.count()):
            it = self.parts.item(k)
            if it.data(Qt.UserRole) in names:
                it.setCheckState(Qt.Checked)
        return QDialog.Accepted
    D.CopyPartsDialog.exec = fake_copy

    # ---- Take parts: the palette; empty, the browser at once
    pok = 'Kalos' if have('Kalos') else 'BattleField_f'
    k = __import__('sm4sheasystageeditor.stage', fromlist=['StageDoc']).StageDoc.load(
        os.path.join(data, 'stage', 'melee', pok))
    first = 'dys_pochama_set' if 'dys_pochama_set' in k.parts else next(n for n in k.parts if n.startswith('stc_'))
    picks.append((pok, [first]))
    w.snap_box.setCurrentIndex(w.snap_box.findData(5))
    w.set_snap_vertices(False)
    v.cam.side = True
    w.act_view3d.setChecked(True)
    v.frame_all()
    SH.pump(200)
    w.act_copy.trigger()
    SH.pump(300)
    rp = w.settings['recent_parts']
    check('PA Take parts (Ctrl+Shift+C): the Parts palette shown; with no part used yet, the browser at once; the part '
          'picked follows the mouse (Place mode) and is first in the list with its picture',
          (w.parts_dock.isVisible(), v.mode, v.ghost is not None, len(rp), rp[0]['names'] if rp else None,
           bool(rp and rp[0].get('thumb') and os.path.exists(rp[0]['thumb'])), w.parts_palette.list.count()),
          (True, 'place', True, 1, [first], True, 1))
    check('PA the picture is cached beside the settings file', os.path.dirname(rp[0]['thumb']),
          os.path.join(os.path.dirname(path), '.sm4sheasystageeditor_thumbs'))
    # ---- the ghost follows the mouse, snapped
    W_, H_ = v.width(), v.height()
    a = (W_ * 0.30, H_ * 0.40)
    b = (W_ * 0.70, H_ * 0.35)
    mouse(QEvent.MouseMove, *a)
    SH.pump(150)
    ga = v.ghost_at
    wa = v.plane(*a)
    want_a = w.ed.snapped(*wa)
    check('PA the ghost follows the mouse: at the spot under it, snapped to the grid (5)',
          ([round(t, 3) for t in ga], all(abs(t / 5.0 - round(t / 5.0)) < 1e-6 for t in ga)),
          ([round(float(t), 3) for t in want_a], True))
    img_a = picture()
    shot('85_ghost_part_side_view')
    mouse(QEvent.MouseMove, *b)
    SH.pump(150)
    gb = v.ghost_at
    img_b = picture()
    wb = v.plane(*b)
    check('PA moved with the mouse: the ghost at the new spot', [round(t, 3) for t in gb],
          [round(float(t), 3) for t in w.ed.snapped(*wb)])

    def region(img, xy, r=14):
        x, y = int(xy[0]), int(xy[1])
        return img[max(0, y - r):y + r, max(0, x - r):x + r]
    pa = v.cam.project(np.array([[ga[0], ga[1], 0.0]]), W_, H_)[0][0]
    pb = v.cam.project(np.array([[gb[0], gb[1], 0.0]]), W_, H_)[0][0]
    da = np.abs(region(img_a, pa) - region(img_b, pa)).mean()
    db = np.abs(region(img_a, pb) - region(img_b, pb)).mean()
    check('PA the ghost is drawn (its real model, see-through and tinted): the pixels at its spot change when it moves '
          'away (%.1f, %.1f)' % (da, db), bool(da > 8 and db > 8), True)
    check('PA the hint is shown in the view while placing', any('Left click: place' in t for _w, t in
                                                                 getattr(v, 'banners', [])), True)
    # ---- left clicks place, again and again
    before = set(w.ed.doc.parts)
    click(*a)
    click(*b)
    new = [n for n in w.ed.doc.parts if n not in before]
    mids = []
    for n in new:
        lo, hi = RD.PartModel(w.ed.doc.parts[n]).bounds(0)
        mids.append([round(float(t), 2) for t in ((lo + hi) / 2)[:2]])
    check('PA each left click places one where the ghost was (and placing goes on)',
          (len(new), sorted(mids), v.mode, v.ghost is not None),
          (2, sorted([[round(float(t), 2) for t in ga], [round(float(t), 2) for t in gb]]), 'place', True))
    w.undo()
    SH.pump(100)
    check('PA Ctrl+Z takes the last one back (one undo step each), still placing',
          (len([n for n in w.ed.doc.parts if n not in before]), v.mode), (1, 'place'))
    key(Qt.Key_Escape)
    check('PA Esc stops placing (Select mode, no ghost)', (v.mode, v.ghost), ('select', None))
    # a right click stops too; the palette's entry starts it again
    it = w.parts_palette.list.item(0)
    w.parts_palette._clicked(it)
    SH.pump(150)
    mode1 = v.mode
    click(W_ * 0.5, H_ * 0.5, Qt.RightButton)
    check('PA a click on the palette\'s part starts placing it; a right click (no drag) stops',
          (mode1, v.mode, v.ghost), ('place', 'select', None))
    # ---- More parts... adds to the list
    more = []
    if have('XDonkey'):
        picks.append(('XDonkey', ['stc_HASIGO_03_set']))
        more.append('stc_HASIGO_03_set')
    bf_parts = [n for n, p in w.ed.doc.parts.items() if n.startswith('stc_') and p.draw_range == 0 and
                p.files.get('model.nud')]
    picks.append(('BattleField_f', bf_parts[:1]))
    more.append(bf_parts[0])
    for _m in more:
        w.parts_palette.more.click()
        SH.pump(250)
        key(Qt.Key_Escape)
    rp = w.settings['recent_parts']
    check('PA "More parts..." opens the browser; what is picked goes first in the list (most recent first)',
          [e['names'][0] for e in rp], list(reversed(more)) + [first])
    # a gimmick with a look goes into the list too
    if have('XDonkey'):
        os.environ['SM4SHEASYSTAGEEDITOR_LOOK'] = 'ladder.75m'
        w.add_gimmick('ladder')
        SH.pump(200)
        if getattr(w, '_look_dialog', None) is not None:
            w._look_dialog.close()
        del os.environ['SM4SHEASYSTAGEEDITOR_LOOK']
        check('PA a ladder with 75m\'s look follows the mouse too and goes into the list',
              (v.mode, w.settings['recent_parts'][0]['kind']), ('place', 'look'))
        key(Qt.Key_Escape)
    # pin
    last = w.settings['recent_parts'][-1]
    w.pin_recent_part(PL.key(last), True)
    rp = w.settings['recent_parts']
    check('PA Pin: the entry goes to the top and is marked', (PL.key(rp[0]) == PL.key(last), rp[0].get('pinned'),
                                                             w.parts_palette.list.item(0).text().startswith('* ')),
          (True, True, True))
    # ---- an imported model, placed the same way
    obj = os.path.join(work, 'crate.obj')
    cube_obj(obj, 40.0, (300.0, 120.0, 0.0))

    def fake_import(self):
        self.path.setText(obj)
        self._load()
        self.name.setText('crate')
        return QDialog.Accepted
    D.ImportDialog.exec = fake_import
    v.cam.side = False
    w.act_view3d.setChecked(False)
    v.frame_all()
    SH.pump(200)
    before = set(w.ed.doc.parts)
    w.import_model()
    SH.pump(200)
    c = (W_ * 0.62, H_ * 0.45)
    mouse(QEvent.MouseMove, *c)
    SH.pump(200)
    gc = v.ghost_at
    check('IM Import model: after its options the model follows the mouse (3D view: the spot on the fighters\' plane)',
          (v.mode, v.ghost is not None and v.ghost.entry['kind'], [round(t, 3) for t in gc]),
          ('place', 'import', [round(float(t), 3) for t in w.ed.snapped(*v.plane(*c))]))
    shot('87_imported_model_ghost')
    click(*c)
    new = [n for n in w.ed.doc.parts if n not in before]
    lo, hi = RD.PartModel(w.ed.doc.parts[new[0]]).bounds(0) if new else (np.zeros(3), np.zeros(3))
    check('IM a left click imports it there (its middle on the spot) and it goes into the list',
          (len(new), [round(float(t), 2) for t in ((lo + hi) / 2)[:2]], w.settings['recent_parts'][1]['kind']),
          (1, [round(float(t), 2) for t in gc], 'import'))
    key(Qt.Key_Escape)
    # the ghost in 3D: a part of the list
    w.parts_palette._clicked(w.parts_palette.item_of(PL.key(next(e for e in w.settings['recent_parts']
                                                                 if e.get('names') == [first]))))
    SH.pump(200)
    v.cam.zoom(5, np.array([10.0, 30.0, 0.0]))
    mouse(QEvent.MouseMove, W_ * 0.45, H_ * 0.42)
    SH.pump(200)
    shot('86_ghost_part_3d_view')
    key(Qt.Key_Escape)
    # the palette's screenshot
    w.parts_dock.raise_()
    w.resizeDocks([w.parts_dock], [420], Qt.Horizontal)
    SH.pump(200)
    shot('84_parts_palette')
    # ---- the list kept: a second window reads it
    order = [PL.key(e) for e in w.settings['recent_parts']]
    w2 = MainWindow()
    SH.pump(200)
    keys2 = [w2.parts_palette.list.item(i).data(Qt.UserRole) for i in range(w2.parts_palette.list.count())]
    check('PA the list is kept (settings): another window shows the same parts in the same order, the pinned first, '
          'with their pictures', (keys2, all(os.path.exists(e.get('thumb') or '') for e in w2.settings['recent_parts']
                                             if e['kind'] != 'look' or e.get('preset') != 'none')), (order, True))
    check('LA a new window starts on All layers', (w2.view.layer_filter, w2.layer_box.currentData(),
                                                   w2.layer_box.currentText()), (None, None, 'All layers'))
    w2.close()
    # ---- the layer shown
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(300)
    doc = w.ed.doc
    check('LA a stage opens on All layers (every model drawn)', (v.layer_filter, len(v.visible_parts()) > 0,
                                                                 w.layer_box.currentData()), (None, True, None))
    ch = [w.layer_box.itemData(i) for i in range(w.layer_box.count())]
    check('LA the toolbar\'s layers: All layers, then each layer by name (%s)' % [w.layer_box.itemText(i) for i in
                                                                                 range(w.layer_box.count())],
          (ch[0], w.layer_box.itemText(1).startswith('Stage (draw range 0)')), (None, True))
    shortcut(Qt.Key_BracketRight)
    shortcut(Qt.Key_BracketRight)
    shortcut(Qt.Key_BracketRight)
    check('LA the keys: [ and ] (the view\'s shortcuts: Previous / Next layer, on the toolbar beside the list)',
          (w.act_layer_prev.shortcut().toString(), w.act_layer_next.shortcut().toString(),
           w.act_layer_next in v.actions(), w.act_layer_next in w.toolbars[1].actions()), ('[', ']', True, True))
    check('LA ] steps to the next layer (three times: the far background)', (v.layer_filter,
                                                                             w.layer_box.currentData()), (2, 2))
    vis = v.visible_parts()
    check('LA only that layer\'s models are drawn (and can be picked)', (bool(vis), all(doc.parts[n].draw_range == 2
                                                                                       for n in vis)), (True, True))
    ban = v.layer_banner() or ''
    check('LA the view says which layer alone is shown and that the others are hidden, not deleted',
          ('Far background only' in ban, 'not deleted' in ban), (True, True))
    col = doc.lvd.collisions[0]
    from sm4sheasystageeditor import scene as SC
    q = v.cam.project(np.array([[*SC.col_world(col)[0], 0.0]]), v.width(), v.height())[0][0]
    check('LA collision and points are drawn faded and can\'t be clicked on a background layer alone',
          (v.overlay_live(), v.hit(float(q[0]), float(q[1]))), (False, None))
    v.cam.side = False
    w.act_view3d.setChecked(False)
    v.frame_all()
    shot('90_layer_shown_far_background')
    shortcut(Qt.Key_BracketLeft)
    check('LA [ steps back (the near background)', v.layer_filter, 1)
    w.layer_box.setCurrentIndex(0)
    w.layer_box.activated.emit(0)
    SH.pump(100)
    check('LA All layers again: every model', (v.layer_filter, len(v.visible_parts()) >= len(vis)), (None, True))
    # ---- moving a model between layers: the Scene tree's Layers rows
    part = next(n for n, p in doc.parts.items() if p.draw_range == 0 and n.startswith('stc_') and
                p.files.get('model.xmb'))
    w.ed.select(('part', part))
    w.refresh_selection()
    SH.pump(100)
    tree = w.tree
    row = tree.layer_items.get(1)
    check('LM the Scene tree has a Layers row per layer, models dropped there', (row is not None,
                                                                                 bool(row.flags() &
                                                                                      Qt.ItemIsDropEnabled)),
          (True, True))
    # the screenshot of a drag: the part's row picked up over the Near background row (the tree shows only the part
    # and the Layers rows for the picture; the drag's label and line drawn over it)
    w.resizeDocks([w.stage_dock], [560], Qt.Horizontal)
    t = tree.tree
    src_it = tree.items.get('part:' + part)
    for i in range(t.topLevelItemCount()):
        ti = t.topLevelItem(i)
        ti.setHidden(ti is not src_it and ti is not tree.layer_items['root'])
    tree.layer_items['root'].setExpanded(True)
    t.scrollToItem(row)
    SH.pump(200)
    img = w.stage_dock.grab()
    pr = t.visualItemRect(row)
    srect = t.visualItemRect(src_it) if src_it is not None else None
    off = t.viewport().mapTo(w.stage_dock, QPoint(0, 0))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    hl = QColor(w.theme.color('ghost'))
    p.setPen(QPen(hl, 2))
    p.drawRect(pr.translated(off).adjusted(1, 1, -2, -2))
    lab = '%s  -> %s' % (part, LYV.name(1))
    fm = p.fontMetrics()
    bw, bh = fm.horizontalAdvance(lab) + 16, fm.height() + 8
    bx, by = off.x() + t.columnViewportPosition(2) - 40, pr.translated(off).top() - bh - 3
    bgc = QColor(w.theme.color('label_bg'))
    bgc.setAlpha(230)
    p.setBrush(bgc)
    p.drawRoundedRect(bx, by, bw, bh, 5, 5)
    p.setPen(QColor(w.theme.c['text']))
    p.drawText(bx + 8, by + fm.ascent() + 4, lab)
    if srect is not None and srect.isValid():
        p.setPen(QPen(hl, 2, Qt.DashLine))
        p.drawLine(srect.translated(off).center(), QPoint(bx + 10, by + bh // 2))
    p.end()
    img.save(os.path.join(shots, '91_drag_model_to_layer.png'))
    tree._apply_filter()
    k0 = len(w.ed.undo_stack)
    tree.dropped(row, QAbstractItemView.DropIndicatorPosition.OnItem)
    SH.pump(150)
    p_ = doc.parts[part]
    check('LM dropped on Near background: its model.xmb draw range 1 at once, one undo step, the row\'s count and '
          'Properties follow', (p_.draw_range, len(w.ed.undo_stack) - k0,
                                tree.layer_items[1].text(1) == '%d model(s)' % len(LYV.on_layer(doc, 1)),
                                w.props.layer.currentData()), (1, 1, True, 1))
    check('LM what it does in game is said (the status bar and the log)', 'Near background' in
          (getattr(w, 'last_layer_note', '') or ''), True)
    w.undo()
    SH.pump(100)
    check('LM undo: back on the stage layer', doc.parts[part].draw_range, 0)
    # right-click menus
    w.ed.select(('part', part))
    w.refresh_selection()
    lo, hi = RD.PartModel(doc.parts[part]).bounds(0)
    qq = v.cam.project(np.array([(lo + hi) / 2.0]), v.width(), v.height())[0][0]
    w.view_menu(float(qq[0]), float(qq[1]))
    SH.pump(100)
    m = getattr(w, 'view_menu_shown', None)
    sub = next((a.menu() for a in m.actions() if a.text() == 'Move to layer'), None) if m is not None else None
    titles = [a.text() for a in sub.actions()] if sub is not None else []
    check('LM the view\'s right-click menu: Move to layer > each layer by name', titles[:3],
          [LYV.title(0), LYV.title(1), LYV.title(2)])
    if m is not None:
        m.close()
    far = next(a for a in sub.actions() if a.text() == LYV.title(2))
    far.trigger()
    SH.pump(100)
    check('LM Move to layer > Far background: moved (and drawn on the far layer)', doc.parts[part].draw_range, 2)
    w.undo()
    # ---- the stage picker: Start from a template
    if have('Miiverse'):
        seen = {}

        def fake_tpl(self):
            for i in range(self.list.count()):
                if self.list.item(i).data(Qt.UserRole) == 'blank_a':
                    self.list.setCurrentRow(i)
            seen['info'] = self.info.text()
            return QDialog.Accepted
        D.TemplateDialog.exec = fake_tpl

        def fake_pick(self):
            self.resize(760, 640)
            self.show()
            SH.pump(250)
            rows = [self.tree.topLevelItem(i).text(0) for i in range(self.tree.topLevelItemCount())]
            seen['rows'] = rows
            seen['btn'] = (self.template_btn.isVisible(), self.template_btn.text())
            shot('88_stage_picker_template_button', self)
            self.template_btn.click()
            return self.result()
        D.StagePicker.exec = fake_pick
        w.ed.dirty = False
        w.open_stage()
        SH.pump(400)
        d2 = w.ed.doc
        check('TB the stage picker (where a stage to start from is picked) has "Start from a template..." and the '
              'templates listed first (%s)' % seen.get('rows'),
              (seen.get('btn'), (seen.get('rows') or [''])[0].startswith('Templates')),
              ((True, 'Start from a template...'), True))
        check('TB the button makes Blank Stage A (Miiverse\'s ground and platforms only, unsaved, no undo history)',
              (d2.name, sorted(d2.parts), w.ed.dirty, w.ed.undo_label(), 'plain stage' in seen.get('info', '')),
              ('Miiverse', sorted(TP.BLANK_KEEP), True, None, True))
        from sm4sheasystageeditor.gui import gameview
        gameview.set_game_view(w, True)
        v.cam.side = False
        w.act_view3d.setChecked(False)
        v.frame_all()
        w.ed.select(None)
        w.refresh_selection()
        w.props_dock.raise_()
        shot('89_blank_stage_a')
    else:
        check('TB (skipped: no Miiverse in the data folder)', True)
    # ---- the ghost in the side view, for the record: a 75m ladder over Blank Stage A
    check('no message box asked anything unexpected', [b for b in boxes if 'Fit it' not in str(b)], [])
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
