#!/usr/bin/env python3
"""T. (1.9) The Master & packs tab with a project that has a stage clone (run_all's project, its patched executable):
the scan of the project's executable (the clone tool's registry found, the stage kind decoded), Export pack (the
project as a .s4pack: its stage clone in the pack's registry), Check merge into the same project (refused: the names
are taken), then a new empty project: Check merge (ready) and Merge (the pack's stage clone in its registry, the merge
report, the executable outputs made again). The tab calls Sm4shCloneTool's own core (masterscan, pack, merge). Needs
PySide6 and a display (run_all runs it under xvfb-run).

  python3 master_gui_test.py PROJECT DATA EXE WORK

PROJECT: a project with a stage clone (read; nothing in it changed but the pack written in WORK); DATA: its data
folder; EXE: the vanilla executable (the new project's); WORK: a folder for the settings, the pack and the new
project."""
import os
import shutil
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
    project, data, exe, work = sys.argv[1:5]
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv[:1])

    def no_box(*a, **_k):
        check('no message box (%s)' % (a[2] if len(a) > 2 else a), False)
        return QMessageBox.Cancel
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(no_box))
    from sm4sheasystageeditor import project as PJ
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    from sm4shclonetool import pack as PK
    w = MainWindow()
    w.resize(1500, 950)
    w.show()
    SH.pump(300)
    names = [x['name'] for x in PJ.R.load_project(project)['registry']['stages']]
    w.open_project_path(project, pick=False)
    SH.pump(100)
    w.show_master()
    mp = w.master_page
    mp.use_project_exe()
    mp.scan()
    mp.wait()
    SH.pump(200)
    rep = mp.text.toPlainText()
    check('T scan of the project\'s patched executable: the clone tool\'s registry found (EditedField), the stage kinds '
          'decoded', ('EditedField' in rep, mp.report is not None and bool(mp.report.get('markers')),
                      bool(mp.summary.text())), (True, True, True))
    pack = os.path.join(work, 'edited.s4pack')
    if os.path.exists(pack):
        os.unlink(pack)
    mp.title.setText('Edited')
    mp.creator.setText('tests')
    mp.export_to(pack)
    mp.wait(900)
    SH.pump(200)
    meta = PK.read(pack) if os.path.exists(pack) else {}
    check('T Export pack: the project as a .s4pack, its stage clones (%s) in the pack\'s registry, its title'
          % ', '.join(names), ([s['name'] for s in (meta.get('registry') or {}).get('stages', [])], meta.get('title')),
          (names, 'Edited'))
    mp.packs.addItem(pack)
    ok = mp.check_merge()
    check('T Check merge into the same project: refused (its names are taken), said in the report',
          (ok, 'ERROR' in mp.text.toPlainText()), (False, True))
    b = os.path.join(work, 'merged_project')
    if os.path.exists(b):
        shutil.rmtree(b)
    PJ.new_project(b, data, exe)
    w.open_project_path(b, pick=False)
    SH.pump(100)
    ok = mp.check_merge()
    check('T a new empty project: Check merge ready (the pack\'s stage kind and cosmetic id planned)',
          (ok, 'ready to merge' in mp.text.toPlainText()), (True, True))
    mp.merge(ask=False)
    mp.wait(1800)
    SH.pump(500)
    reg = PJ.R.load_project(b)['registry']
    check('T Merge: the pack\'s stage clones in the new project\'s registry, the merge report, its executable made '
          'again, the window\'s project opened again',
          ([s['name'] for s in reg['stages']], os.path.exists(os.path.join(b, 'merge_report.txt')),
           os.path.exists(os.path.join(b, 'INSTALL_TO_code', 'cross_f.rpx')), w.project.out == os.path.abspath(b)),
          (names, True, True, True))
    w.close()
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
