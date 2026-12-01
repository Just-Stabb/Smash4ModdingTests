#!/usr/bin/env python3
"""G5. (1.13) The window's 1.13: the drawing settings applied at once (a vanilla part and an imported one: the view, undo /
redo, saved as a clone and reopened), an animated import through the dialog (its clips, Loop / Once, Properties' clip),
the selection's outline (3D and side view, light and dark, several selected), box selection (inside / touching, Shift,
Ctrl, hidden groups), several selected dragged together, attaching a collision to a model, the rotation sphere (each
ring, the live fields, undo), depth picking across layers and Alt+click, the camera's reset, 75m in the view (before /
after) and the screenshots 54 - 61. Needs PySide6 and a display (run_all runs it under xvfb-run, python -I).

  python3 v113_gui_test.py PROJECT WORK [SHOTS]"""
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

    def box(*a, **_k):
        return QMessageBox.Yes
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(box))
    from sm4sheasystageeditor import keyframes as KF
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import scene as SC
    from sm4sheasystageeditor import variants as VR
    from sm4sheasystageeditor.gui import dialogs as D
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    import model_writers as MW
    w = MainWindow()
    w.resize(1500, 950)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(300)
    v = w.view

    def shot(name, widget=None):
        SH.pump(250)
        (widget or w).grab().save(os.path.join(shots, name + '.png'))

    def mouse(kind, x, y, button=Qt.LeftButton, mods=Qt.NoModifier):
        pt = QPointF(x, y)
        btn = button if kind != QEvent.MouseMove else Qt.NoButton
        ev = QMouseEvent(kind, pt, v.mapToGlobal(pt), btn, button if kind != QEvent.MouseButtonRelease else Qt.NoButton,
                         mods)
        QApplication.sendEvent(v, ev)

    def drag(a, b, steps=6, mods=Qt.NoModifier, release=True, button=Qt.LeftButton):
        mouse(QEvent.MouseButtonPress, a[0], a[1], button, mods)
        for s in range(1, steps + 1):
            mouse(QEvent.MouseMove, a[0] + (b[0] - a[0]) * s / steps, a[1] + (b[1] - a[1]) * s / steps, button, mods)
            SH.pump(10)
        if release:
            mouse(QEvent.MouseButtonRelease, b[0], b[1], button, mods)
            SH.pump(60)

    def key(k, mod=Qt.NoModifier):
        v.setFocus()
        QApplication.sendEvent(v, QKeyEvent(QEvent.KeyPress, k, mod))
        SH.pump(60)

    def scr(x, y, z=0.0):
        (q,), _f = v._proj3([(x, y, z)])
        return q.x(), q.y()

    def picture():
        img = v.grabFramebuffer()
        img = img.convertToFormat(img.Format.Format_RGBA8888)
        a = np.frombuffer(img.constBits(), np.uint8).reshape(img.height(), img.bytesPerLine() // 4, 4)[:, :img.width()]
        return a.copy()

    ed = w.ed
    # ---------------------------------------------------------------- LY the drawing settings, applied at once
    part = 'stc_c_Ring_set'
    ed.select(('part', part))
    w.refresh_selection()
    SH.pump(100)
    pr = w.props
    k_far = pr.layer.findData(2)
    pr.layer.setCurrentIndex(k_far)
    pr.layer.activated.emit(k_far)
    SH.pump(150)
    p = w.ed.doc.parts[part]
    check('LY Properties > Layer: Far background applied at once (no button): its draw range 2, drawn on the far layer, the '
          'combo showing it (1.12 always showed "(keep its own)")',
          (p.draw_range, part in VR.far_parts(w.ed.doc), pr.layer.currentData()), (2, True, 2))
    order0 = w.ed.doc.parts[part].drawing_order
    pr.lightset.setValue(9)
    SH.pump(80)
    pr.order.setValue(4)
    SH.pump(80)
    pr.caster.click()
    SH.pump(80)
    p = w.ed.doc.parts[part]
    vals = (p.lightset, p.drawing_order, p.shadow_caster)
    w.undo()
    w.undo()
    SH.pump(80)
    mid = (w.ed.doc.parts[part].lightset, w.ed.doc.parts[part].drawing_order)
    w.redo()
    w.redo()
    SH.pump(80)
    check('LY light set, drawing order and shadows each applied as changed (one undo step each), undo / redo',
          (vals, mid, (w.ed.doc.parts[part].lightset, w.ed.doc.parts[part].drawing_order)),
          ((9, 4, 1), (9, order0), (9, 4)))
    # an imported part too
    d = os.path.join(work, 'models')
    rig = MW.write_rig_gltf(d)
    state = {}

    def fake_exec(self):
        self.path.setText(rig)
        self._load()
        self.name.setText('lift_rig')
        i = self.clip.findData('wave')
        self.clip.setCurrentIndex(i)
        self.loop.setChecked(False)
        state['box'] = (self.anim_box.isVisibleTo(self), [self.clip.itemData(k) for k in range(self.clip.count())],
                        self.animate.isChecked())
        self.show()
        SH.pump(200)
        self.grab().save(os.path.join(shots, '54_import_animation.png'))
        return QDialog.Accepted
    D.ImportDialog.exec = fake_exec
    w.import_model(None, (0.0, 60.0))
    SH.pump(300)
    ed = w.ed
    name = next(n for n in ed.doc.parts if n.startswith('dyr_lift_rig'))
    p = ed.doc.parts[name]
    check('AN the import dialog shows the file\'s skeleton and clips (its Animation box: spin, wave; Keep on), imports '
          'the clip chosen once (wave, Loop off: its `_tag_ANM` point)',
          (state.get('box'), p.clipset['clip'], p.clipset['loop'],
           any(e.subname.startswith('_tag_ANM') for e in ed.doc.lvd.points)),
          ((True, ['spin', 'wave'], True), 'wave', False, True))
    ed.select(('part', name))
    w.refresh_selection()
    SH.pump(100)
    vis = pr.clip_box.isVisibleTo(pr)
    i = pr.clip_pick.findData('spin')
    pr.clip_pick.setCurrentIndex(i)
    pr.clip_pick.activated.emit(i)
    SH.pump(150)
    pr.clip_loop.click()
    SH.pump(150)
    p = ed.doc.parts[name]
    check('AN Properties > Animation clips: spin chosen and Loop on, at once (its .omo the clip\'s, the point gone)',
          (vis, p.clipset['clip'], p.clipset['loop'], len(p.anims), any(e.subname.startswith('_tag_ANM') and
                                                                          e.subname.endswith(name)
                                                                          for e in ed.doc.lvd.points)),
          (True, 'spin', True, 1, False))
    pr.layer.setCurrentIndex(pr.layer.findData(1))
    pr.layer.activated.emit(pr.layer.findData(1))
    SH.pump(100)
    check('LY the imported part\'s layer (Near background) at once', ed.doc.parts[name].draw_range, 1)
    # its preview plays: frames 0 and 15 differ
    v.seek(0)
    SH.pump(150)
    a0 = RD.PartModel(ed.doc.parts[name]).bounds(15)
    v.seek(15)
    SH.pump(150)
    shot('55_animated_import_playing')
    a1 = RD.PartModel(ed.doc.parts[name]).bounds(0)
    check('AN the imported part animates in the view (its bounds at frame 15 not those at frame 0)',
          bool(np.abs(np.asarray(a0[1]) - np.asarray(a1[1])).max() > 1.0), True)
    v.seek(0)
    # ---------------------------------------------------------------- the outline
    ed.select(('part', 'stc_c_Ring_set'))
    w.refresh_selection()
    v.update()
    SH.pump(300)
    img = picture()
    col = np.array([int(w.settings['outline_color'][k:k + 2], 16) for k in (1, 3, 5)])
    near = (np.abs(img[..., :3].astype(int) - col).sum(-1) < 40)
    dark_near = False
    ys, xs = np.nonzero(near)
    if len(ys):
        for y_, x_ in list(zip(ys, xs))[::max(1, len(ys) // 50)]:
            win = img[max(0, y_ - 4):y_ + 5, max(0, x_ - 4):x_ + 5, :3].astype(int).sum(-1)
            dark_near |= bool((win < 60).any())
    check('OU the selected model outlined in the light blue of Settings (#7FD4FF by default): its ring drawn around its '
          'silhouette (%d pixels), with a dark rim beside it for light pictures' % int(near.sum()),
          (int(near.sum()) > 200, dark_near, v.outlined), (True, True, ['stc_c_Ring_set']))
    ed.select(('part', 'stc_c_Ring_set'), ['part:' + name])
    v.update()
    SH.pump(300)
    check('OU several selected: each outlined', sorted(v.outlined), sorted(['stc_c_Ring_set', name]))
    w.set_outline_color('#FF00FF')
    SH.pump(250)
    img2 = picture()
    mag = int(((img2[..., 0] > 200) & (img2[..., 1] < 60) & (img2[..., 2] > 200)).sum())
    w.set_outline_color('#7FD4FF')
    check('OU the outline colour is a setting (magenta: %d pixels of it)' % mag, mag > 200, True)
    w.set_base_theme('light')
    SH.pump(250)
    img3 = picture()
    near3 = int((np.abs(img3[..., :3].astype(int) - col).sum(-1) < 40).sum())
    w.set_base_theme('dark')
    w.toggle_view()
    SH.pump(250)
    img4 = picture()
    near4 = int((np.abs(img4[..., :3].astype(int) - col).sum(-1) < 40).sum())
    w.toggle_view()
    check('OU readable in the light theme and in the side view too (%d / %d pixels)' % (near3, near4),
          (near3 > 200, near4 > 200), (True, True))
    # ---------------------------------------------------------------- box selection
    w.set_mode('select')
    ed.select(None)
    lv = ed.doc.lvd
    cols = [c for c in lv.collisions if v._col_shown(c)]
    pts = np.array([pp for c in cols for pp in SC.col_world(c)])
    lo, hi = pts.min(0), pts.max(0)
    a = scr(lo[0] - 15, hi[1] + 40)
    b = scr(hi[0] + 15, lo[1] - 40)
    ed.select(('part', 'stc_a_surinuke_set'), ['part:' + name])     # two models selected: outlined
    v.update()
    drag(a, b, release=False, mods=Qt.ShiftModifier)                  # Shift: the box adds to them
    SH.pump(150)
    shot('56_box_selection_dragging')
    mouse(QEvent.MouseButtonRelease, b[0], b[1], Qt.LeftButton, Qt.ShiftModifier)
    SH.pump(150)
    got = set(ed.selected_nodes())
    want_cols = {'col:' + c.name for c in cols}
    check('BX a box drawn left to right over the stage (Shift: added to two outlined models) selects what is wholly '
          'inside it: every collision shown (%d), never the background layers, nothing hidden' % len(want_cols),
          (want_cols <= got, any(SC.kind(n) == 'part' and ed.doc.parts[SC.key(n)].is_background for n in got),
           any(ed.doc.scene.hidden(n) for n in got)), (True, False, False))
    c0 = cols[0]
    vs = SC.col_world(c0)
    xs_, ys_ = [q[0] for q in vs], [q[1] for q in vs]
    mx = (min(xs_) + max(xs_)) / 2
    a = scr(hi[0] + 40.0, max(ys_) + 1.5)     # pressed on empty space (right of the stage), dragged left over its top
    b = scr(mx, max(ys_) - 1.5)
    ed.select(None)
    drag(a, b)
    touch = set(ed.selected_nodes())
    check('BX right to left: what the box touches (a thin box over %s\'s top selects it)' % c0.name,
          'col:' + c0.name in touch, True)
    a2 = scr(lo[0] - 15, hi[1] + 40)
    b2 = scr(hi[0] + 15, lo[1] - 40)
    ed.select(None)
    drag(a2, b2)
    all_ = set(ed.selected_nodes())
    drag(a, b, mods=Qt.ControlModifier)
    less = set(ed.selected_nodes())
    drag(a, b, mods=Qt.ShiftModifier)
    more = set(ed.selected_nodes())
    check('BX Ctrl takes the box\'s out (%s), Shift adds them (and what else it touches) back' % c0.name,
          ('col:' + c0.name in less, less < all_, all_ <= more), (False, True, True))
    # several selected dragged together (a line of one of them), one undo step
    ed.select(None)
    drag(a2, b2)
    nodes = ed.selected_nodes()
    before = {n: ed.node_points(n) for n in nodes if SC.kind(n) == 'col'}
    ci = SC.col_index(ed.doc, SC.key(sorted(before)[0]))
    cc = ed.doc.lvd.collisions[ci]
    q0 = SC.col_world(cc)
    mpt = ((q0[0][0] + q0[1][0]) / 2, (q0[0][1] + q0[1][1]) / 2)
    s0 = scr(*mpt)
    s1 = scr(mpt[0] + 10.0, mpt[1] + 5.0)
    n_undo = len(ed.undo_stack)
    drag(s0, s1)
    SH.pump(200)
    moved = all(np.allclose(np.array(ed.node_points(n))[:, :2] - np.array(before[n])[:, :2], [10.0, 5.0], atol=0.6)
                for n in before)
    check('MS a drag on one of several selected moves them all (%d collisions and more: by the drag, snapped), one undo '
          'step' % len(before), (moved, len(ed.undo_stack) - n_undo, ed.undo_label()),
          (True, 1, 'move the selection'))
    w.undo()
    errs = [i.text for i in ed.checks() if i.severity == 'error']
    check('BX / MS the boxes and the drag made no collision error (the checks: %d errors)' % len(errs), errs, [])
    # ---------------------------------------------------------------- attach (the magnet)
    ed.select(None)
    tgt = 'stc_c_Ring_set'
    c1 = ed.doc.lvd.collisions[0]
    ed.select(('collision', 0))
    w.refresh_selection()
    attach_vis = pr.attach_row.isVisibleTo(pr)
    w.attach_selection(tgt)
    SH.pump(150)
    nid = 'col:' + c1.name
    w0 = SC.col_world(ed.doc.lvd.collisions[0])
    ed.select(('part', tgt))
    key(Qt.Key_D)
    key(Qt.Key_W)
    SH.pump(150)
    shot('57_attached_collision_moving')
    w1 = SC.col_world(ed.doc.lvd.collisions[0])
    it = w.tree.items.get(nid)
    icon = it is not None and not it.icon(0).isNull()
    step = float(w.settings['nudge']) or (ed.snap or 1.0)
    check('MG Attach to model (Properties\' button shown, a magnet in the scene tree): the collision under the model, '
          'moved with it by D and W (%g each)' % step,
          (attach_vis, ed.doc.scene.parent(nid), icon,
           np.allclose(np.array(w1) - np.array(w0), [step, step], atol=1e-6)), (True, 'part:' + tgt, True, True))
    # ---------------------------------------------------------------- the rotation sphere
    w.set_mode('models')
    ed.select(('part', tgt))
    w.refresh_selection()
    v.update()
    SH.pump(300)
    shot('58_rotation_sphere')
    res = {}
    for ring in ('rx', 'ry', 'rz'):
        hs, _L = v.gizmo_handles()
        qs, fr = hs[ring]
        idx = [k for k in range(len(qs) - 1) if fr[k] and fr[k + 1]]
        k0 = idx[len(idx) // 3]
        p0 = (qs[k0].x(), qs[k0].y())
        hit = v.gizmo_hit(*p0)
        c = hs['ball'][0]
        ang = np.radians(35.0)
        dx, dy = p0[0] - c.x(), p0[1] - c.y()
        p1 = (c.x() + dx * np.cos(ang) - dy * np.sin(ang), c.y() + dx * np.sin(ang) + dy * np.cos(ang))
        lo0, hi0 = RD.PartModel(ed.doc.parts[tgt]).bounds(0)
        n_undo = len(ed.undo_stack)
        drag(p0, p1, steps=8, release=False)
        live = (round(pr.rx.value(), 1), round(pr.ry.value(), 1), round(pr.rz.value(), 1))
        txt = v.gizmo_angle
        mouse(QEvent.MouseButtonRelease, p1[0], p1[1])
        SH.pump(200)
        lo1, hi1 = RD.PartModel(ed.doc.parts[tgt]).bounds(0)
        axis = 'xyz'.index(ring[1])
        others = [i for i in range(3) if i != axis]
        kept = abs((hi1 - lo1)[axis] - (hi0 - lo0)[axis]) < 0.5
        changed = any(abs((hi1 - lo1)[i] - (hi0 - lo0)[i]) > 0.5 for i in others)
        res[ring] = (hit, kept, changed, len(ed.undo_stack) - n_undo, bool(txt), live[axis] != 0.0)
        w.undo()
        SH.pump(100)
    check('RS the rotation sphere: each ring (X red, Y green, Z blue) picked on its front half and dragged turns the model '
          'about that axis only (its size along the axis kept, across it changed), one undo step, the angle shown and '
          'Properties\' Rotate field of that axis following the drag', res,
          {r: (r, True, True, 1, True, True) for r in ('rx', 'ry', 'rz')})
    hs, _L = v.gizmo_handles()
    c = hs['ball'][0]
    check('RS inside the sphere, off the rings: a free turn ("ball"); the outer ring: about the view axis ("view")',
          (v.gizmo_hit(c.x() - 0.4 * hs['ball'][1], c.y() - 0.4 * hs['ball'][1]),
           v.gizmo_hit(c.x() - hs['view'][1] * 0.7071, c.y() - hs['view'][1] * 0.7071)), ('ball', 'view'))
    w.set_mode('select')
    # ---------------------------------------------------------------- depth picking, Alt+click
    doc = ed.doc
    dpr = v.devicePixelRatioF()
    W, H = int(v.width() * dpr), int(v.height() * dpr)
    v.makeCurrent()
    visible = v.visible_parts()
    ids = v.renderer.id_image(doc, v.cam, W, H, 0, visible, True)
    names = list(doc.parts)
    far = VR.far_parts(doc)
    v.doneCurrent()
    got_far = None
    for n in sorted(far):
        k = names.index(n) + 1
        ys, xs = np.nonzero(ids == k)
        if len(ys) > 50:
            y_, x_ = ys[len(ys) // 2], xs[len(xs) // 2]
            got_far = (n, x_ / dpr, (H - 1 - y_) / dpr)
            break
    pick_far = v.pick_part(got_far[1], got_far[2]) if got_far else None
    front = None
    for n in [n for n in names if n not in far and n in visible]:
        k = names.index(n) + 1
        ys, xs = np.nonzero(ids == k)
        if len(ys) > 50:
            y_, x_ = ys[len(ys) // 2], xs[len(xs) // 2]
            under = v.parts_under(x_ / dpr, (H - 1 - y_) / dpr)
            if len(under) >= 2:
                front = (n, x_ / dpr, (H - 1 - y_) / dpr, under)
                break
    check('PK a click picks what is seen there whatever its layer: a far-layer model where nothing is in front (%s)' %
          (got_far[0] if got_far else None), (got_far is not None, pick_far == (got_far[0] if got_far else None)),
          (True, True))
    if front:
        ed.select(None)
        mouse(QEvent.MouseButtonPress, front[1], front[2])
        mouse(QEvent.MouseButtonRelease, front[1], front[2])
        SH.pump(100)
        first = ed.sel
        mouse(QEvent.MouseButtonPress, front[1], front[2], Qt.LeftButton, Qt.AltModifier)
        mouse(QEvent.MouseButtonRelease, front[1], front[2], Qt.LeftButton, Qt.AltModifier)
        SH.pump(100)
        second = ed.sel
        check('PK where a stage model covers another, the click picks the front one (%s); Alt+click the one behind it '
              '(%s)' % (front[0], front[3][1]), (first, second), (('part', front[3][0]), ('part', front[3][1])))
    else:
        check('PK a spot with two models one behind the other (none found on this stage)', False)
    # the cause (1.12): one depth pass for every layer, the far layer's geometry in front of the stage's at some spots
    # ---------------------------------------------------------------- the camera's reset
    v.reset_camera()
    cam0 = (v.cam.yaw, v.cam.pitch, round(v.cam.dist, 3), tuple(np.round(v.cam.target, 3)))
    v.cam.orbit(80, 30)
    v.cam.zoom(3)
    v.cam.pan(40, 20, v.height())
    w.act_reset_camera.trigger()
    SH.pump(100)
    cam1 = (v.cam.yaw, v.cam.pitch, round(v.cam.dist, 3), tuple(np.round(v.cam.target, 3)))
    w.toggle_view()
    h0 = v.cam.half_h
    v.cam.zoom(2)
    v.cam.pan(30, 10, v.height())
    w.act_reset_camera.trigger()
    side = (round(v.cam.half_h, 3) == round(h0, 3))
    w.toggle_view()
    check('CR Ctrl+Home (View > Reset the camera): the angle, zoom and framing the stage opened with, in 3D and in the '
          'side view (its pan and zoom), the selection ignored', (cam1 == cam0, side,
                                                                  w.act_reset_camera.shortcut().toString()),
          (True, True, 'Ctrl+Home'))
    # ---------------------------------------------------------------- 75m
    if 'XDonkey' in w.project.vanilla_stages('melee'):
        w.load_stage('vanilla', 'XDonkey')
        SH.pump(400)
        d2 = w.ed.doc
        keep = {n: p.stage_pose for n, p in d2.parts.items()}
        for p in d2.parts.values():
            p.stage_pose = None
        v.makeCurrent()
        v.renderer.release()
        v.doneCurrent()
        w.show_code_parts(True)
        for p in d2.parts.values():
            p.stage_pose = None
        v.update()
        shot('59_75m_before')
        w.undo()
        for n, p in w.ed.doc.parts.items():
            p.stage_pose = keep.get(n)
        v.makeCurrent()
        v.renderer.release()
        v.doneCurrent()
        d2 = w.ed.doc
        v.seek(200)
        v.update()
        shot('60_75m_after')
        lifts = d2.parts['stc_StgDonkey_Elevator_set'].stage_pose['lifts']
        y200 = [p[1] if p else None for p in lifts.at(200)]
        y0 = [p[1] if p else None for p in lifts.at(0)]
        hid = {n for n in d2.parts if d2.scene.hidden('part:' + n)}
        check('XD 75m in the view: the ladders, Donkey Kong and the six lifts where its code puts them, the lifts moving '
              '(frame 200: %s), its fire / digits / 800 hidden (not at the origin)' % [round(x, 1) if x else x for x in
                                                                                    y200],
              (y0 != y200, {'dyr_StgDonkey_Fireball_set', 'stc_StgDonkey_Suuji_set'} <= hid,
               'stc_StgDonkey_DonkeyKong_set' in hid), (True, True, False))
        v.seek(0)
    else:
        check('XD 75m in the view (skipped: not in the data folder)', True)
    w.close()
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
