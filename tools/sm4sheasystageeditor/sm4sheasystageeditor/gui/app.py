"""Starting the window: Qt's OpenGL format (3.3 core, depth, multisampling), the theme, the main window; and the
screenshot run the tests use (--shots DIR)."""
import os
import sys


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    import argparse
    ap = argparse.ArgumentParser(prog='Sm4shEasyStageEditor')
    ap.add_argument('--project', help='a Sm4shCloneTool project (output) folder')
    ap.add_argument('--data', help='the game\'s data folder (a new project)')
    ap.add_argument('--exe', help='cross_f.rpx')
    ap.add_argument('--clone', help='open this stage clone of the project')
    ap.add_argument('--vanilla', help='open this vanilla stage (the base of a new clone)')
    ap.add_argument('--form', default='melee', choices=['melee', 'end'])
    ap.add_argument('--shots', help='(tests) take the screenshots into this folder and quit')
    ap.add_argument('--shot-work', help='(tests) a work folder for the screenshot run')
    a = ap.parse_args(argv[1:])
    from PySide6.QtGui import QSurfaceFormat
    from PySide6.QtWidgets import QApplication
    fmt = QSurfaceFormat()
    fmt.setVersion(3, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    fmt.setDepthBufferSize(24)
    fmt.setSamples(4)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication(argv[:1])
    app.setApplicationName('Sm4shEasyStageEditor')
    from .mainwindow import MainWindow
    settings = {} if a.shots else None
    w = MainWindow(settings)
    w.show()
    if a.shots:
        from . import shots
        shots.run(w, a)
        return 0
    if a.project:
        w.open_project_path(a.project, a.data, a.exe, pick=not (a.clone or a.vanilla))
        if w.project and (a.clone or a.vanilla):
            w.load_stage('clone' if a.clone else 'vanilla', a.clone or a.vanilla, a.form)
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
