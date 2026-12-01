"""(tests) The screenshot run: every main screen of the window and its dialogs, on the project and stages given, saved
as PNGs (python editor.py --project P --vanilla BattleField_f --shots DIR --shot-work WORK). Runs real edits too
(import, collision from the model, parts from another stage, a new stage clone) and writes what it did to
DIR/shots_log.txt. Then the layout check (layoutcheck.py): the window (every Properties page, the Settings tab) and
the dialogs at 1280x720, 1366x768 and 1920x1080, with normal text and with large text and high contrast; its findings
in DIR/layout_check.txt, its pictures in DIR/layout/."""
import os

from PySide6.QtCore import QCoreApplication, QEventLoop, Qt, QTimer
from PySide6.QtWidgets import QApplication

from .. import collision as C

# (1.3) the example paths the pictures show (not the test machine's): a Windows user's
EXAMPLE = {'out': 'C:\\Users\\you\\Documents\\Smash stages\\MyProject',
           'data': 'C:\\Users\\you\\Documents\\Smash stages\\data',
           'exe': 'C:\\Users\\you\\Documents\\Smash stages\\cross_f.rpx',
           'settings': 'C:\\Users\\you\\.sm4sheasystageeditor.json'}


def clean_log(w, a):
    """the log as the pictures show it: the test machine's folders replaced by the example ones"""
    text = w.bottom.log.toPlainText()
    for real, ex in ((a.project, EXAMPLE['out']), (a.data, EXAMPLE['data']), (a.exe, EXAMPLE['exe'])):
        if real:
            text = text.replace(os.path.abspath(real), ex).replace(real, ex)
    w.bottom.log.setPlainText(text)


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
    w.default_docks()
    from .dialogs import (CopyPartsDialog, ImportDialog, NewCloneDialog, ProjectDialog, ShortcutsDialog,
                          StagePicker)
    dialog('05_project_dialog', ProjectDialog(w, [EXAMPLE['out']], {'out': EXAMPLE['out'], 'data': EXAMPLE['data'],
                                                                    'exe': EXAMPLE['exe']}))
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
    island_cols = []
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
        island_cols[:] = [c.name for c in ed.doc.lvd.collisions[-3:]]
        log.append('imported %s, its collision: %s' % (name, island_cols))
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
        for i in range(dlg.parts.count()):                   # (1.10) a part clicked: its preview
            if dlg.parts.item(i).data(Qt.UserRole) == 'dyr_MovePlate_01':
                dlg.parts.setCurrentRow(i)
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
    real_log = w.bottom.log.toPlainText()
    clean_log(w, a)
    shot('17_saved_as_clone_log')
    w.bottom.log.setPlainText(real_log)
    # the lighting over time (Battlefield's day / night: light.bin), the timeline
    w.view.cam.side = False
    w.view.frame_all()
    w.view.seek(2835)
    w.bottom.setCurrentIndex(2)
    shot('19_lighting_and_timeline')
    w.bottom.setCurrentIndex(0)
    w.view.seek(0)
    from . import gameview                      # (1.7) the game view
    gameview.shots(w, shot, pump)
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
    # the Settings tab (beside Properties), the whole page, and the question Reset all asks; (1.3) shown with the
    # example paths (the settings themselves are put back after)
    import copy
    from .. import settings as SET
    real = copy.deepcopy(w.settings)
    SET.put(w.settings, 'last.out', EXAMPLE['out'])
    SET.put(w.settings, 'last.data', EXAMPLE['data'])
    SET.put(w.settings, 'last.exe', EXAMPLE['exe'])
    SET.put(w.settings, 'recent', [EXAMPLE['out'], EXAMPLE['out'].replace('MyProject', 'Tournament stages')])
    w.settings_page.refresh()
    from .settingspage import wrap_path
    w.settings_page.file_label.setText('Settings file: %s' % wrap_path(EXAMPLE['settings']))
    w.view.cam.side = False
    w.show_settings()
    shot('20_settings')
    body = w.settings_page.widget()
    pump(200)
    img = body.grab()
    img.save(os.path.join(out, '21_settings_page.png'))
    log.append('shot 21_settings_page %dx%d' % (img.width(), img.height()))
    box = w.settings_page.confirm_box()
    box.show()
    pump(300)
    shot('22_reset_settings_question', box)
    box.close()
    w.settings.clear()
    w.settings.update(real)
    w.settings_page.refresh()
    w.props_dock.raise_()
    # (1.3) the scene tree: Kongo Jungle 64's moving platforms (bound), a group, models and collision linked
    ed = w.ed
    if ed.doc.name == '64Jungle':
        ed.add_group('Starting spawns', nodes=['spawn:%d' % k for k in range(4)])
        ed.set_parent(['col:COL_00_Platform01_through', 'col:COL_00_Platform02_through'], 'part:stc_BattleStage_set')
        ed.set_parent(['part:stc_Plant_set', 'part:stc_BattleStage_shadow_set'], 'part:stc_BattleStage_set')
        ed.set_flag(['part:stc_Background_set'], 'locked', True)
        log.append('scene tree: %s' % ed.doc.scene.to_json()['parent'])
    w.view.cam.side = False
    w.view.seek(0)
    w.view.frame_all()
    w.set_grid(show=True, linked=True)
    w.resizeDocks([w.stage_dock], [430], Qt.Horizontal)
    sel = ('collision', next((i for i, c in enumerate(ed.doc.lvd.collisions) if C.rigged(c)), 0))
    ed.select(sel)
    w.refresh_selection()
    w.tree.tree.collapseAll()
    for n, it in w.tree.items.items():
        if n.startswith(('group:', 'part:')) and it.childCount():
            it.setExpanded(True)
    w.tree.tree.scrollToTop()
    shot('23_scene_tree')
    # (1.3) the grid in the side view: its own size (5), a major line every 4
    w.set_grid(show=True, linked=False, size=5.0, major=4)
    w.toggle_view()
    ed.select(None)
    shot('24_grid_side_view')
    w.toggle_view()
    w.set_grid(linked=True, size=10.0, major=10)
    # (1.4) a bound moving platform drawn where the game puts it, a quarter into its loop (the side view, its row
    # "bound (moves in game)")
    if ed.doc.name == '64Jungle':
        w.toggle_view()
        w.view.seek(125)
        ed.select(sel)
        w.refresh_selection()
        w.view.frame_all()
        shot('25_bound_platform_moving')
        w.view.seek(0)
        w.toggle_view()
    # (1.5) keys on your own part: the island imported into the clone saved above, its collision under it, animated
    # (a bob up and down with a slight turn, ease in-out), its keys in the Timeline tab
    keyed = None
    if 'EditedField' in [c['name'] for c in w.project.clones()]:
        w.load_stage('clone', 'EditedField')
        ed = w.ed
        isl = next((n for n in ed.doc.parts if 'floating_island' in n), None)
        if isl:
            have = {c.name for c in ed.doc.lvd.collisions}
            ed.set_parent(['col:' + c for c in island_cols if c in have], 'part:' + isl)
            ed.select(('part', isl))
            keyed = ed.animate_part(isl)
            ed.set_animation(keyed, length=180)
            for ch, f, v, e in (('pos', 0, (0, 0, 0), 'inout'), ('pos', 90, (0, 18, 0), 'inout'),
                                ('rot', 0, (0, 0, 0), 'inout'), ('rot', 90, (0, 0, 8), 'inout'),
                                ('scl', 0, (1, 1, 1), 'linear'), ('pos', 150, (-6, 6, 0), 'out')):
                ed.add_key(keyed, None, ch, f, v, e)
            log.append('keyed %s: %s' % (keyed, ed.doc.parts[keyed].keys))
            w.view.cam.side = False
            w.view.frame_all()
            ed.select(('part', keyed))
            w.show_keys()
            w.keys.lanes.sel = {(w.keys.bone, 'pos', 90)}
            w.keys.selection_changed()
            w.view.seek(60)
            pump(200)
            from PySide6.QtWidgets import QAbstractItemView
            it = w.tree.items['part:' + keyed]
            it.setExpanded(True)
            w.tree.tree.scrollToItem(it, QAbstractItemView.PositionAtTop)
            shot('26_keyframes_timeline')
            w.view.seek(0)
    # (1.6) gimmicks: the stage's Final Smash points (live: every stage reads them), an area and a damage shape (stage
    # code only), in the side view, the area selected
    gim = None
    if w.ed is not None and w.ed.doc is not None:
        ed = w.ed
        w.bottom.setCurrentIndex(0)
        gim = ed.add_gimmick('rect', -45, 45, size=28)
        ed.add_gimmick('damagee-capsule', 55, 5, size=22)
        ed.select(gim)
        w.refresh_selection()
        if not w.view.cam.side:
            w.toggle_view()
        w.view.frame_all()
        it = w.tree.items.get('%s:%d' % gim)
        if it is not None:
            from PySide6.QtWidgets import QAbstractItemView
            w.tree.tree.scrollToItem(it, QAbstractItemView.PositionAtCenter)
        w.run_checks()
        shot('27_gimmicks')
        # (1.7) hazards of the stage clones: a ladder, a spring (its page: the power), water; then Damage floors
        hz = [ed.add_gimmick(what, x, y) for what, x, y in (('ladder', -70, 0), ('spring', 70, 4), ('water', 0, -45))]
        ed.set_gimmick('shape', hz[1][1], power=3.5)
        ed.set_damage_floor(1, {'damage': 12.0, 'angle': 45})
        ed.select(hz[1])
        w.refresh_selection()
        w.view.frame_all()
        it = w.tree.items.get('%s:%d' % hz[1])
        if it is not None:
            from PySide6.QtWidgets import QAbstractItemView
            w.tree.tree.scrollToItem(it, QAbstractItemView.PositionAtCenter)
        w.run_checks()
        shot('28_hazards')
        from . import dialogs as D
        dlg = D.DamageFloorsDialog(w, ed)
        dlg.show()
        shot('29_damage_floors', dlg)
        dlg.close()
        # (1.8) Sm4shCloneTool 2.7's hazards: wind, a conveyor, breaking / falling platforms (the falling one's page),
        # then a barrel cannon from Kongo Jungle 64
        try:
            ed.add_wind(-60, 110, strength=1.5, angle=30)
            ed.make_conveyor(0, 0, speed=-1.0)
            n = len(ed.doc.lvd.collisions)
            if n > 2:
                ed.make_platform('breaking', ('col', n - 2))
                fp = ed.make_platform('falling', ('col', n - 1))
                ed.set_gimmick(*fp, delay=20)
                ed.select(fp)
            w.refresh_selection()
            w.view.frame_all()
            w.run_checks()
            shot('30_hazards_platforms')
            if w.project is not None:
                src = w.project.open_vanilla('64Jungle')
                br = ed.add_barrel(src, 30, -30, angle=60, power=130)
                ed.select(br)
                w.refresh_selection()
                w.view.frame_all()
                shot('31_barrel_cannon')
        except Exception as e:                               # a project without Kongo Jungle 64: no barrel shot
            log.append('1.8 hazards shot: %s' % e)
        try:                                                 # (1.9) animations on events, material keys, master
            from .. import keyframes as KF
            part = next((n for n in ('stc_Ring_neon_new_set', 'stc_o_BG_clouds_set') if n in ed.doc.parts), None)
            if part:
                nm = ed.animate_part(part, length=90)
                ed.add_key(nm, None, 'pos', 0, (0, 0, 0))
                ed.add_key(nm, None, 'pos', 90, (0, 30, 0), 'inout')
                ed.set_animation(nm, mode='once')
                ed.add_trigger_area(0, 60)
                ed.set_start(nm, 'area', 1, preview=60)
                ed.select(('part', nm))
                w.refresh_selection()
                w.bottom.setCurrentIndex(2)                  # the Timeline tab
                w.view.seek(100)
                pump(300)
                shot('32_anim_events')
                t = KF.material_targets(ed.doc.parts[nm])
                if t:
                    ed.add_key(nm, t[0][0], 'final', 0, (1, 1, 1, 1))
                    ed.add_key(nm, t[0][0], 'final', 45, (1, 0.3, 0.2, 1), 'inout')
                    ed.add_key(nm, t[0][0], 'eff', 70, (1, 1, 1, 0.4), 'step')
                    w.keys.bone = t[0][0]
                    w.keys.refresh()
                    w.keys.lanes.sel = {(t[0][0], 'final', 45)}
                    w.keys.selection_changed()
                    pump(200)
                    shot('33_material_keys')
            if w.project is not None and w.project.exe:
                w.show_master()
                w.master_page.exe.setText(w.project.exe)
                w.master_page.scan()
                w.master_page.wait()
                w.resizeDocks([w.bottom_dock], [560], Qt.Vertical)     # the bottom panel taller for the picture
                pump(400)
                shot('34_master_packs')
                w.bottom.setCurrentIndex(0)
                w.default_docks()
        except Exception as e:                               # noqa: BLE001
            log.append('1.9 shots: %s' % e)
        w.toggle_view()
    try:                                                     # (1.10)
        shots_110(w, ed, shot, dialog, log)
    except Exception as e:                                   # noqa: BLE001
        log.append('1.10 shots: %s' % e)
    w.default_docks()
    # the layout at the usual screen sizes
    model = paths['dae'] if a.shot_work else None
    probs = layout_pass(w, out, log, model, keyed, gim)
    open(os.path.join(out, 'layout_check.txt'), 'w').write(''.join(p + '\n' for p in probs))
    log.append('layout check: %d problem(s)' % len(probs))
    try:                                                     # (1.11) after the layout pass: it opens other stages
        shots_111(w, shot, log)
    except Exception as e:                                   # noqa: BLE001
        log.append('1.11 shots: %s' % e)
    open(os.path.join(out, 'shots_log.txt'), 'w').write('\n'.join(log) + '\n\nwindow log:\n' +
                                                        w.bottom.log.toPlainText())
    w.ed.dirty = False
    QApplication.instance().quit()


def shots_110(w, ed, shot, dialog, log):
    """(1.10) the Take parts preview, the tornado's path, labels off and groups hidden"""
    from . import dialogs as D
    from .. import gimmicks as GM
    others = [n for n in w.project.vanilla_stages() if n != ed.doc.name]
    if '64Jungle' in others:
        dlg = D.CopyPartsDialog(w, w.project, ed.doc)
        dlg.stage.setCurrentIndex(max(0, dlg.stage.findText('64Jungle')))
        dlg._load()

        def pick(d):
            for i in range(d.parts.count()):
                if d.parts.item(i).data(Qt.UserRole) == 'dyr_MovePlate_01':
                    d.parts.setCurrentRow(i)
            d.preview.turn(-20, 6)
            pump(300)
        dialog('36_take_parts_preview', dlg, pick)
    lv = ed.doc.lvd
    if GM.tornado_values(lv) is None:                       # its values as Add gimmick > Tornado writes them (Hyrule
        def go():                                            # Castle 64's own come from its stdat: these are examples)
            GM.set_tornado_values(lv, {'wait_min': 600, 'wait_max': 1200, 'active_min': 480, 'active_max': 720,
                                       'speed': 0.75, 'still': 60, 'hold': 90, 'offset_y': 8, 'spin': 0.3,
                                       'period': 30, 'radius': 14, 'height': 60, 'area_x0': -15, 'area_x1': 15,
                                       'area_y2': 45})
            GM.new_tornado_segment(lv, -70.0, 0.4, 60.0, 0.4)
            GM.new_tornado_segment(lv, 40.0, 60.0, -40.0, 60.0)
        ed.edit('a tornado (the screenshot\'s example values)', go)
    if not w.view.cam.side:
        w.toggle_view()
    from .. import groups as GRP
    for k, _t in GRP.present(ed.doc):                        # the other gimmicks hidden by group for the picture
        if (k.startswith('hazard:') and k != 'hazard:' + GM.TORNADO_PATH) or k in ('gimmicks', 'items', 'fs_points'):
            w.hide_group(k, True)
    i = next(j for j, p in enumerate(ed.doc.lvd.points) if p.subname.startswith('_tag_TWA0001'))
    ed.select(('gpt', i))
    w.view.frame_all()
    shot('37_tornado')
    w.hide_group(None, False)
    w.toggle_view()
    ed.select(None)
    w.show_acts['labels'].setChecked(False)
    w.hide_group('col:soft', True)
    bg = [k for k, _t in GRP.present(ed.doc) if k.startswith('layer:') and k != 'layer:0']
    for k in bg:
        w.hide_group(k, True)
    w.fill_groups()
    shot('38_labels_off_groups_hidden')
    w.hide_group(None, False)
    w.show_acts['labels'].setChecked(True)
    log.append('1.10 shots: preview, tornado, labels / groups')


def shots_111(w, shot, log):
    """(1.11) the Logic tab with its presets, the models' gizmo, Kongo Jungle 64's hazards' shapes and paths"""
    from .. import logic as LGX
    ed = w.ed
    w.default_docks()
    if not [c for c in LGX.hazards(ed.doc.lvd) if c // 10000 == 1]:
        ed.make_platform('falling', ('col', 2))
    if not LGX.areas(ed.doc.lvd):
        ed.add_trigger_area(0, 40)
    ed.add_logic_preset('falling')
    lg = ed.logic()
    lg['rules'].append({'name': 'Sudden death: no platform', 'mode': 'while',
                        'conditions': [{'kind': 'match', 'variant': 0, 'not': False, 'a': 0.0, 'b': 0.0}],
                        'actions': [{'kind': 'part', 'variant': 4, 'a': 0.0, 'b': 0.0,
                                     'part': LGX.part_names(ed.doc)[0]}]})
    ed.set_logic(lg)
    w.show_logic()
    w.resizeDocks([w.bottom_dock], [380], Qt.Vertical)
    w.logic_tab.rules.setCurrentRow(0)
    pump(300)
    shot('44_logic_tab')
    w.default_docks()
    w.set_mode('models')
    name = max((n for n in ed.doc.parts if n.startswith('stc_') and not ed.doc.parts[n].is_background),
               key=lambda n: len(ed.doc.parts[n].files.get('model.nud', b'')))
    ed.select(('part', name))
    w.view.frame_all()
    pump(300)
    shot('45_models_gizmo')
    w.set_mode('select')
    if '64Jungle' in w.project.vanilla_stages():
        w.bottom.setCurrentIndex(0)
        w.default_docks()
        w.load_stage('vanilla', '64Jungle')
        if not w.view.cam.side:
            w.toggle_view()
        w.view.seek(200)
        w.view.frame_all()
        pump(400)
        shot('46_hazard_shapes_paths')
    log.append('1.11 shots: logic tab, gizmo, hazards\' shapes and paths')


def layout_pass(w, out, log, model=None, keyed=None, gim=None):
    """the window and the dialogs at the usual screen sizes, normal and large text with high contrast: what
    layoutcheck finds (each window shown at the size it gets on that screen: the room a title bar and taskbar
    leave; the window's panels at their default sizes for it, as on a first start there)"""
    from . import layoutcheck as LC
    from . import dialogs as D
    os.makedirs(os.path.join(out, 'layout'), exist_ok=True)
    probs = []
    ed = w.ed
    doc = ed.doc
    sels = [('nothing', None), ('part', ('part', max(doc.parts, key=len))), ('collision', ('collision', 0)),
            ('line', ('line', 0, 0)), ('point', ('vertex', 0, 0)), ('spawn', ('spawn', 0)), ('box', ('camera', 0))]
    if gim is not None and gim[1] < len(ed.items(gim[0])):       # (1.6) a gimmick's page (an area: every field)
        sels.append(('gimmick', gim))
    if doc.lvd.points:
        sels.append(('final smash point', ('gpt', 0)))
    groups = list(doc.scene.data['groups'])
    if groups:
        sels.append(('group', ('group', groups[0])))
    old = (w.theme.name, w.theme.scale)
    for look in ('normal', 'large'):
        if look == 'large':
            w.set_theme('contrast')
            w.set_scale(1.4)
        else:
            w.set_theme('dark')
            w.set_scale(1.0)
        for size in LC.SIZES:
            tag = '%s_%dx%d' % (look, size[0], size[1])
            rw, rh = LC.room(size)
            w.resize(rw, rh)
            pump(100)
            w.default_docks()
            pump(200)
            for k, sel in sels:
                ed.select(sel)
                pump(60)
                probs += LC.check(w, 'window %s, %s selected' % (tag, k), (rw, rh))
                if k == 'part':
                    w.grab().save(os.path.join(out, 'layout', 'window_%s.png' % tag))
            if keyed and keyed in doc.parts:           # (1.5) the Timeline tab with a keyed part's keys
                ed.select(('part', keyed))
                w.bottom.setCurrentIndex(2)
                pump(100)
                probs += LC.check(w, 'window %s, keys in the Timeline tab' % tag, (rw, rh))
                if size == LC.SIZES[0]:
                    w.grab().save(os.path.join(out, 'layout', 'keys_%s.png' % tag))
                w.bottom.setCurrentIndex(0)
            ed.select(None)
            w.show_settings()
            pump(150)
            probs += LC.check(w, 'window %s, Settings tab' % tag, (rw, rh))
            w.grab().save(os.path.join(out, 'layout', 'settings_%s.png' % tag))
            w.show_builder()                                 # (1.15) the Stage Builder palette
            pump(150)
            probs += LC.check(w, 'window %s, Stage Builder palette' % tag, (rw, rh))
            if size == LC.SIZES[0]:
                w.grab().save(os.path.join(out, 'layout', 'builder_%s.png' % tag))
            w.builder_dock.hide()
            w.props_dock.raise_()
            dl = [('project', lambda: D.ProjectDialog(w, [w.project.out, os.path.join(os.path.dirname(w.project.out),
                                                                                  'another', 'project', 'folder')],
                                                      {'out': w.project.out})),
                  ('stage_picker', lambda: D.StagePicker(w, w.project)),
                  ('copy_parts', lambda: D.CopyPartsDialog(w, w.project, doc)),
                  ('new_clone', lambda: D.NewCloneDialog(w, doc.name, True)),
                  ('shortcuts', lambda: D.ShortcutsDialog(w)),
                  ('damage_floors', lambda: D.DamageFloorsDialog(w, ed)),       # (1.7)
                  ('reset_question', lambda: w.settings_page.confirm_box())]
            if model:
                dl.insert(2, ('import', lambda: D.ImportDialog(w, doc, model)))
            for name, mk in dl:
                dlg = mk()
                dlg.show()
                dlg.adjustSize()
                D.fit_screen(dlg, (rw, rh))
                mn = dlg.minimumSize().expandedTo(dlg.minimumSizeHint())
                if mn.width() > rw or mn.height() > rh:
                    probs.append('dialog %s %s: needs at least %dx%d, more than the screen\'s %dx%d' % (
                        name, tag, mn.width(), mn.height(), rw, rh))
                pump(150)
                probs += LC.check(dlg, 'dialog %s %s' % (name, tag), (rw, rh))
                if size == LC.SIZES[0]:
                    dlg.grab().save(os.path.join(out, 'layout', 'dialog_%s_%s.png' % (name, tag)))
                dlg.close()
                dlg.deleteLater()
            log.append('layout %s: checked' % tag)
    w.set_theme(old[0])
    w.set_scale(old[1])
    w.resize(1600, 960)
    w.default_docks()
    return probs
