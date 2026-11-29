"""(tests) The screenshot run: every main screen of the window and its dialogs, on the project and stages given, saved
as PNGs (python editor.py --project P --vanilla BattleField_f --shots DIR --shot-work WORK). Runs real edits too
(import, collision from the model, parts from another stage, a new stage clone) and writes what it did to
DIR/shots_log.txt."""
import os

from PySide6.QtCore import QCoreApplication, QEventLoop, Qt, QTimer
from PySide6.QtWidgets import QApplication

from .. import collision as C


def pump(ms=150):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()
    QCoreApplication.processEvents()


def run(w, a):
    out = a.shots
    os.makedirs(out, exist_ok=True)
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    log = []
    w.bottom.log.textChanged.connect(lambda: None)

    def shot(name, widget=None):
        pump(250)
        img = (widget or w).grab()
        img.save(os.path.join(out, name + '.png'))
        log.append('shot %s %dx%d' % (name, img.width(), img.height()))

    def dialog(name, dlg, setup=None):
        dlg.show()
        if setup:
            setup(dlg)
        pump(300)
        shot(name, dlg)
        dlg.close()

    w.resize(1600, 960)
    from .dialogs import (CopyPartsDialog, ImportDialog, NewCloneDialog, ProjectDialog, ShortcutsDialog,
                          StagePicker)
    dialog('05_project_dialog', ProjectDialog(w, [a.project], {'out': a.project}))
    w.open_project_path(a.project, a.data, a.exe, pick=False)
    dialog('04_stage_picker', StagePicker(w, w.project))
    w.load_stage('vanilla', a.vanilla or 'BattleField_f', a.form)
    pump(400)
    shot('01_main_3d')
    ed = w.ed
    # the side view, a ledge line of the main floor selected
    w.toggle_view()
    best = None
    for ci, c in enumerate(ed.doc.lvd.collisions):
        for cl in c.cliffs:
            best = (ci, cl.line)
            break
        if best:
            break
    if best:
        ed.select(('line',) + best)
    shot('02_side_view_collision')
    # a model part selected (3D)
    w.toggle_view()
    main = max(ed.doc.parts.values(), key=lambda p: (p.draw_range == 0 and p.name.startswith('stc_'),
                                                     len(p.files.get('model.nud', b''))))
    ed.select(('part', main.name))
    shot('03_part_selected')
    # importing a model
    if a.shot_work:
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                        'tests'))
        import model_writers as MW
        mdir = os.path.join(a.shot_work, 'models')
        paths = MW.write_all(mdir)
        dlg = ImportDialog(w, ed.doc, paths['dae'])
        dlg.name.setText('floating_island')
        dlg.ty.setValue(60)
        dlg.tz.setValue(0)
        dialog('06_import_dialog', dlg)
        opts = dlg.options()
        name = ed.import_model(dlg.scene, opts)
        ed.collision_from_part(name)
        log.append('imported %s, its collision: %s' % (name, [c.name for c in ed.doc.lvd.collisions[-3:]]))
        ed.select(('part', name))
        w.view.cam.side = False
        w.view.frame_all()
        shot('07_imported_model')
        w.toggle_view()
        ed.select(('collision', len(ed.doc.lvd.collisions) - 3))
        shot('08_collision_from_model')
        w.toggle_view()
    # parts from another stage
    others = [n for n in w.project.vanilla_stages() if n != ed.doc.name]
    if others:
        src_name = '64Jungle' if '64Jungle' in others else others[0]
        dlg = CopyPartsDialog(w, w.project, ed.doc)
        dlg.stage.setCurrentIndex(max(0, dlg.stage.findText(src_name)))
        dlg._load()
        want = []
        for i in range(dlg.parts.count()):
            it = dlg.parts.item(i)
            if it.data(Qt.UserRole) in ('dyr_MovePlate_01', 'stc_Plant_set', 'dyr_Barrel_set'):
                it.setCheckState(Qt.Checked)
                want.append(it.data(Qt.UserRole))
        dialog('09_copy_parts_dialog', dlg)
        src, names, with_cols, cols = dlg.picked()
        if src is not None and names:
            rep = ed.copy_parts(src, names, with_cols, cols)
            log.append('copied %s' % rep)
            ed.select(('part', rep['parts'][0][1]))
            shot('10_copied_parts')
    # drawing a drop-through platform
    w.toggle_view()
    w.set_mode('draw', 'drop')
    w.view.draw_pts = [(-110.0, 60.0), (-90.0, 66.0)]
    w.view.cursor = (-70.0, 66.0)
    shot('11_drawing_platform')
    w.view.finish_draw()
    w.set_mode('select')
    # a check failing: a flipped floor
    c0 = 0
    ed.flip_normal(c0, max(0, C.line_count(ed.doc.lvd.collisions[c0]) // 2))
    w.run_checks()
    w.bottom_dock.raise_()
    shot('12_checks')
    ed.undo()
    w.run_checks()
    # accessibility: high contrast, bigger text
    w.set_theme('contrast')
    w.set_scale(1.4)
    ed.select(('line',) + best if best else None)
    shot('13_high_contrast_large_text')
    w.set_scale(1.0)
    w.set_theme('light')
    w.toggle_view()
    shot('14_light_theme')
    w.set_theme('dark')
    dialog('15_shortcuts', ShortcutsDialog(w))
    # a new stage clone from it (Sm4shCloneTool's build + the editor's save, one transaction)
    dlg = NewCloneDialog(w, ed.doc.name, bool(w.project.exe))
    dlg.name.setText('EditedField')
    dlg.title.setText('Edited Field')
    dialog('16_new_clone_dialog', dlg)
    try:
        spec = w.project.save_as_clone(ed.doc, 'EditedField', 'Edited Field', 2, None, bool(w.project.exe))
        ed.dirty = False
        w.update_title()
        log.append('saved as clone EditedField: cosmetic 0x%X' % spec['cosmetic'])
    except Exception as e:      # noqa: BLE001
        log.append('save as clone failed: %s' % e)
    w.bottom.setCurrentIndex(1)
    shot('17_saved_as_clone_log')
    # the lighting over time (Battlefield's day / night: light.bin), the timeline
    w.view.cam.side = False
    w.view.frame_all()
    w.view.seek(2835)
    w.bottom.setCurrentIndex(2)
    shot('19_lighting_and_timeline')
    w.bottom.setCurrentIndex(0)
    w.view.seek(0)
    # an animated stage
    if '64Jungle' in w.project.vanilla_stages():
        w.load_stage('vanilla', '64Jungle')
        w.view.cam.side = False
        w.view.frame_all()
        w.view.seek(200)
        w.act_play.setChecked(True)
        w.view.set_playing(True)
        pump(600)
        w.bottom.setCurrentIndex(2)
        shot('18_animated_stage_playing')
        w.view.set_playing(False)
        w.bottom.setCurrentIndex(0)
    open(os.path.join(out, 'shots_log.txt'), 'w').write('\n'.join(log) + '\n\nwindow log:\n' +
                                                        w.bottom.log.toPlainText())
    w.ed.dirty = False
    QApplication.instance().quit()
