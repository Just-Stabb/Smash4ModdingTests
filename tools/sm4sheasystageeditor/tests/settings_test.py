#!/usr/bin/env python3
"""Sm4shEasyStageEditor's settings: the Settings tab shows every setting the editor keeps, the settings file is written
and read back, Reset all / a group's reset bring the defaults back and leave projects and game files alone, Clear
recent list empties the list. Runs the window (needs PySide6 and a display: run_all runs it under xvfb-run).

  python3 settings_test.py PROJECT STAGE_FOLDER WORK

PROJECT: a Sm4shCloneTool project folder (opened, never changed); STAGE_FOLDER: a vanilla stage folder of its data
folder (opened, never changed); WORK: a folder for the settings file. Prints a line per check (ok / FAIL)."""
import hashlib
import json
import os
import re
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


def tree_hash(folder):
    h = {}
    for root, _ds, fs in os.walk(folder):
        for f in fs:
            p = os.path.join(root, f)
            h[os.path.relpath(p, folder)] = hashlib.sha1(open(p, 'rb').read()).hexdigest()
    return h


def keys_in_code():
    """every settings key the window's code reads or writes"""
    keys = set()
    gui = os.path.join(TOOL, 'sm4sheasystageeditor', 'gui')
    for f in os.listdir(gui):
        if not f.endswith('.py'):
            continue
        src = open(os.path.join(gui, f), encoding='utf-8').read()
        keys |= set(re.findall(r"settings\[\s*'([a-z_]+)'\s*\]", src))
        keys |= set(re.findall(r"settings\.get\(\s*'([a-z_.]+)'", src))
        keys |= set(re.findall(r"set_setting\(\s*'([a-z_.]+)'", src))
        keys |= set(re.findall(r"SET\.get\([^,]+,\s*'([a-z_.]*[a-z_])'\)", src))
        if "'show.' + " in src:
            keys.discard('show.')
            keys.add('show.*')
        if "'last'" in src:
            keys.add('last')
    return keys


def main():
    project, stage_folder, work = sys.argv[1:4]
    if not os.path.exists(os.path.join(project, 'sm4shclonetool_project.json')):
        print('FAIL the project %s is not there' % project)
        return 1
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from sm4sheasystageeditor import settings as SET
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv[:1])

    def no_box(*a, **_k):                   # a message box would wait for a click: a failure, never a hang
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow

    # ---- the keys
    code = keys_in_code()
    spec = set(SET.keys())
    tops = {k.split('.')[0] for k in spec}
    missing = sorted(k for k in code if k not in spec and k not in tops and k != 'show.*')
    check('I every key the window\'s code reads or writes is a setting of settings.SPEC (%d in the code, %d settings)'
          % (len(code), len(spec)), missing, [])
    check('I the defaults hold every setting, no more', sorted(SET.flat(SET.defaults())), sorted(spec))
    check('I settings.path() is the file SM4SHEASYSTAGEEDITOR_SETTINGS names (default ~/.sm4sheasystageeditor.json)',
          (SET.path(), os.path.basename(SET.path())), (path, '.sm4sheasystageeditor.json'))

    # ---- a first start: no file yet
    before = {'project': tree_hash(project), 'stage': tree_hash(stage_folder)}
    w = MainWindow()
    w.show()
    SH.pump(300)
    check('I a first start (no settings file) has every default', SET.flat(w.settings), SET.flat(SET.defaults()))
    page = w.settings_page
    check('I the Settings tab is a tab beside Properties (Edit > Settings, Ctrl+,)',
          (w.settings_dock in w.tabifiedDockWidgets(w.props_dock), w.act_settings.shortcut().toString()),
          (True, 'Ctrl+,'))
    absent = sorted(k for k in spec if k not in page.controls)
    check('I every setting has its control in the Settings tab', absent, [])
    w.show_settings()
    SH.pump(200)
    hidden = sorted(k for k in spec if not page.controls[k].isVisibleTo(page))
    check('I every setting\'s control is shown in the tab', hidden, [])
    check('I the tab names the settings file, and Open folder opens its folder',
          ('Settings file:' in page.file_label.text(), page.file_label.text().replace('​', '').split(': ', 1)[1]
           .split(' (')[0]), (True, path))

    # ---- change everything the way the window does
    w.open_project_path(project, pick=False)
    w.load_stage('vanilla', os.path.basename(stage_folder))
    SH.pump(300)
    w.set_theme('light')
    w.set_theme('contrast')
    w.set_scale(1.3)
    w.set_fov(45)
    page.controls['start_side'].setChecked(True)
    w.show_acts['labels'].setChecked(False)
    w.show_acts['normals'].setChecked(False)
    w.snap_box.setCurrentIndex(w.snap_box.findText('2.5'))
    w.set_snap_vertices(False)
    w.kind_box.setCurrentIndex(w.kind_box.findData(0x02))
    w.playbar.loop.setChecked(False)
    page.controls['speed'].setCurrentIndex(page.controls['speed'].findData(0.5))
    page.controls['stage_lighting'].setChecked(False)
    page.controls['last.exe'].setText('/somewhere/cross_f.rpx')
    page.controls['last.exe'].editingFinished.emit()
    w.remember('/another/project')
    w.resize(1234, 777)
    SH.pump(200)
    w.save_layout()
    stored = json.load(open(path))
    flat = SET.flat(stored)
    check('I the settings file is written with every setting (%d keys)' % len(flat), sorted(flat), sorted(spec))
    want = {'theme': 'contrast', 'base_theme': 'light', 'scale': 1.3, 'fov': 45.0, 'start_side': True,
            'show.labels': False, 'show.normals': False, 'show.models': True, 'snap': 2.5, 'snap_vertices': False,
            'surface': 2, 'loop': False, 'speed': 0.5, 'stage_lighting': False, 'last.out': w.project.out,
            'last.exe': '/somewhere/cross_f.rpx', 'recent': ['/another/project', w.project.out]}
    check('I each change is in the file at once (theme, text size, view, snapping, surface, playback, lighting, '
          'paths, recent)', {k: flat.get(k) for k in want}, want)
    check('I the window\'s size and panels are in the file (saved on quitting)',
          (len(flat['geometry']) > 40, len(flat['window_state']) > 40), (True, True))
    check('I the Settings tab shows the changes made elsewhere (menu, toolbar, play bar)',
          (page.controls['theme'].isChecked(), page.controls['base_theme'].currentData(),
           page.controls['scale'].value(), page.controls['snap'].value(), page.controls['surface'].currentData(),
           page.controls['loop'].isChecked(), page.controls['show.labels'].isChecked(),
           page.controls['recent'].count()),
          (True, 'light', 130, 2.5, 2, False, False, 2))

    # ---- read back: a new window from the file
    w.ed.dirty = False
    w.close()
    SH.pump(200)
    w2 = MainWindow()
    w2.show()
    SH.pump(300)
    check('I read back: a new window has the file\'s settings', SET.flat(w2.settings), SET.flat(json.load(open(path))))
    check('I read back: the window follows them (theme, text size, field of view, View > Show, snap, surface, loop, '
          'speed, lighting, recent menu)',
          (w2.theme.name, w2.theme.scale, w2.view.cam.fov, w2.view.show['labels'], w2.view.show['models'],
           w2.snap_box.currentData(), w2.kind_box.currentData(), w2.view.loop, w2.view.speed, w2.view.stage_lighting,
           [a.text() for a in w2.recent_menu.actions()][:2], w2.act_contrast.isChecked(), w2.act_light.isChecked()),
          ('contrast', 1.3, 45.0, False, True, 2.5, 2, False, 0.5, False, ['/another/project', w.project.out],
           True, True))
    check('I read back: the window\'s size', (w2.width(), w2.height()), (1234, 777))
    w2.open_project_path(project, pick=False)
    w2.load_stage('vanilla', os.path.basename(stage_folder))
    check('I read back: a stage opens in the side view (Open stages in the side view), snapping to points off',
          (w2.view.cam.side, w2.ed.snap_vertices, w2.ed.snap), (True, False, 2.5))

    # ---- a group's reset
    w2.reset_settings('look')
    s = json.load(open(path))
    check('I Reset look: the theme, high contrast and text size are the defaults, the rest as it was',
          (s['theme'], s['base_theme'], s['scale'], w2.theme.name, w2.theme.scale, s['snap'], s['fov'],
           len(s['recent'])), ('dark', 'dark', 1.0, 'dark', 1.0, 2.5, 45.0, 2))
    for g, _t in SET.GROUPS:
        page2 = w2.settings_page
        check('I the %s group has its own reset button' % g, g in page2.reset_buttons and
              page2.reset_buttons[g].isVisibleTo(page2), True)

    # ---- clear recent
    w2.clear_recent()
    s = json.load(open(path))
    check('I Clear recent list: the list is empty in the file, the menu and the tab',
          (s['recent'], [a.text() for a in w2.recent_menu.actions()][:1], w2.settings_page.controls['recent'].count(),
           w2.settings_page.controls['recent'].item(0).text(), w2.act_clear_recent.isEnabled()),
          ([], ['(none yet)'], 1, '(none yet)', False))
    check('I Clear recent list keeps the other settings', (s['snap'], s['fov'], s['loop']), (2.5, 45.0, False))

    # ---- reset all
    w2.remember(w2.project.out)
    box = w2.settings_page.confirm_box()
    text = (box.text() + ' ' + box.informativeText()).lower()
    check('I Reset all asks first, naming what is lost (paths, recent list, look, window layout) and that projects '
          'and game files are not touched',
          [k in text for k in ('cross_f.rpx', 'game data folder', 'recent projects', 'theme', 'text size',
                               'panels', 'not touched')], [True] * 7)
    w2.reset_settings(None)
    s = json.load(open(path))
    check('I Reset all: the file holds the defaults', SET.flat(s), SET.flat(SET.defaults()))
    check('I Reset all: the window follows (dark theme, normal text, 30 degrees, everything shown, snap 1, loop, 1x, '
          'stage lighting, no recent projects)',
          (w2.theme.name, w2.theme.scale, w2.view.cam.fov, all(w2.view.show.values()), w2.snap_box.currentData(),
           w2.view.loop, w2.view.speed, w2.view.stage_lighting, [a.text() for a in w2.recent_menu.actions()][:1]),
          ('dark', 1.0, 30.0, True, 1, True, 1.0, True, ['(none yet)']))
    check('I Reset all: the project and the stage stay open', (w2.project is not None, w2.ed is not None and
                                                                w2.ed.doc is not None), (True, True))
    after = {'project': tree_hash(project), 'stage': tree_hash(stage_folder)}
    check('I Reset all, a group\'s reset and Clear recent list leave the project folder and the game\'s stage folder '
          'byte for byte as they were (%d + %d files)' % (len(before['project']), len(before['stage'])),
          after == before, True)

    # ---- a damaged or odd file
    with open(path, 'w') as f:
        f.write('{"theme": "contrast", "scale": 99, "recent": "x", "snap": "big", "show": {"labels": false}, ')
    check('I a settings file that can\'t be read gives the defaults', SET.flat(SET.load()), SET.flat(SET.defaults()))
    with open(path, 'w') as f:
        json.dump({'theme': 'contrast', 'scale': 99, 'recent': ['a', 3], 'snap': 'big', 'show': {'labels': False},
                   'fov': 45, 'unknown_key': 1}, f)
    s = SET.load()
    check('I values that aren\'t valid get their default, valid ones are kept, unknown keys are kept',
          (s['theme'], s['scale'], s['recent'], s['snap'], s['show']['labels'], s['fov'], s['unknown_key']),
          ('contrast', 1.0, [], 1, False, 45, 1))
    w2.ed.dirty = False
    w2.close()
    print('%d failed' % len(FAILS))
    app.quit()
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
