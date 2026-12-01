"""(1.9) The Master & packs tab (the bottom panel's, beside Checks, Log and Timeline; File > Master & packs): Sm4shCloneTool 2.2's master
executable scan, patch pack export and merge, in the editor's window. It calls the clone tool's own core (the package's
clonetool/: masterscan.scan / text / summary, pack.export / read / text, merge.plan / merge) on the open project, as
Sm4shCloneTool's "Master & packs (2.2)" tab does; nothing is done here that the clone tool doesn't do.

- Master scan (read only): any cross_f.rpx (vanilla, this tool's, another tool's) with, optionally, an Aroma .patch,
  an SD folder or a Cemu pack folder applied over it; the game's v288 rpx for another tool's executable. The report:
  the changed words, the code areas, the clone tool's sites taken, the expansions decoded, the registries found.
- Export this project as a patch pack (.s4pack): its clones (the stages saved here among them), imports, own files and
  hand edits to shared files, so another project can merge it with its ids moved to the next free ones.
- Merge patch packs into this project, in priority order (the project's own clones keep their ids): Check merge lists
  the plan (the ids each pack gets, the refusals); Merge builds the package and the executable outputs again with every
  clone, all or nothing.

Long runs go on a worker thread; their report comes back to the tab through a signal."""
import os
import threading

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QFileDialog, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QMessageBox, QPlainTextEdit, QPushButton, QScrollArea,
                               QVBoxLayout, QWidget)

from .panels import Flow


class _Bus(QObject):
    log = Signal(str)
    text = Signal(str)
    summary = Signal(str)
    done = Signal(str)


def _hint(text):
    h = QLabel(text)
    h.setObjectName('hint')
    h.setWordWrap(True)
    return h


class MasterPacks(QScrollArea):
    """(a scroll area, as the Settings tab: the panels beside it keep their room on a small screen)"""

    def __init__(self, win):
        super().__init__()
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        body = QWidget()
        self.setWidget(body)
        self.win = win
        self.bus = _Bus()
        self.bus.text.connect(self._show)
        self.bus.log.connect(lambda t: self.win.log(t))
        self.bus.summary.connect(lambda s: self.summary.setText(s))
        self.bus.done.connect(self._done)
        self.busy = None                     # the running job's name
        self.report = None                   # the last scan's report (masterscan.scan)
        self.setAccessibleName('Master and packs')
        v = QVBoxLayout(body)
        v.setContentsMargins(6, 6, 6, 6)
        v.addWidget(_hint('Sm4shCloneTool\'s master executable and patch packs (2.2), on the open project: scan an '
                          'executable to see what it already uses, export this project as a pack, merge other '
                          'people\'s packs into it.'))
        # the master scan
        g = QGroupBox('Master scan: what an executable already uses (read only)')
        gl = QGridLayout(g)
        self.exe, self.patch, self.vanilla = QLineEdit(), QLineEdit(), QLineEdit()
        rows = ((self.exe, 'Master cross_f.rpx', 'Any executable: vanilla, Sm4shCloneTool\'s, another tool\'s',
                 'file'),
                (self.patch, 'Applied over it', '(optional) an Aroma .patch, an SD folder (INSTALL_TO_sd) or a Cemu '
                                                'pack folder', 'any'),
                (self.vanilla, 'The game\'s v288 rpx', '(needed for another tool\'s executable) the vanilla '
                                                       'cross_f.rpx', 'file'))
        for i, (ed, label, tip, kind) in enumerate(rows):
            lab = QLabel(label)
            lab.setBuddy(ed)
            ed.setToolTip(tip)
            ed.setAccessibleName(label)
            gl.addWidget(lab, 2 * i, 0, 1, 2)
            gl.addWidget(ed, 2 * i + 1, 0)
            bb = QWidget()
            h = QHBoxLayout(bb)
            h.setContentsMargins(0, 0, 0, 0)
            b = QPushButton('File...')
            b.setToolTip('Choose a file')
            b.clicked.connect(lambda _c=False, e=ed: self._browse(e, False))
            h.addWidget(b)
            if kind == 'any':
                b = QPushButton('Folder...')
                b.setToolTip('Choose a folder (an SD folder or a Cemu pack)')
                b.clicked.connect(lambda _c=False, e=ed: self._browse(e, True))
                h.addWidget(b)
            gl.addWidget(bb, 2 * i + 1, 1)
        gl.setColumnStretch(0, 1)
        row = QWidget()
        f = Flow(row)
        self.scan_btn = QPushButton('Scan')
        self.scan_btn.setToolTip('Read the master (with what is applied over it) and report what it uses')
        self.scan_btn.clicked.connect(self.scan)
        f.addWidget(self.scan_btn)
        b = QPushButton('Use the project\'s executable')
        b.setToolTip('The project\'s patched cross_f.rpx (its build) as the master, or its input executable before a '
                     'build')
        b.clicked.connect(self.use_project_exe)
        f.addWidget(b)
        gl.addWidget(row, 6, 0, 1, 2)
        self.summary = _hint('')
        gl.addWidget(self.summary, 7, 0, 1, 2)
        v.addWidget(g)
        # export
        g = QGroupBox('Export this project as a patch pack (.s4pack)')
        gl = QGridLayout(g)
        self.title, self.creator = QLineEdit(), QLineEdit()
        for i, (ed, label) in enumerate(((self.title, 'Title'), (self.creator, 'Creator'))):
            lab = QLabel(label)
            lab.setBuddy(ed)
            ed.setAccessibleName(label)
            gl.addWidget(lab, i, 0)
            gl.addWidget(ed, i, 1)
        self.export_btn = QPushButton('Export pack...')
        self.export_btn.setToolTip('Its clones (your stages too), imports, own files and edits to shared files; another '
                                   'project merges it with its ids moved to the next free ones')
        self.export_btn.clicked.connect(self.export)
        gl.addWidget(self.export_btn, 2, 0, 1, 2)
        gl.setColumnStretch(1, 1)
        v.addWidget(g)
        # merge
        g = QGroupBox('Merge patch packs into this project')
        gv = QVBoxLayout(g)
        gv.addWidget(_hint('Highest priority first; the project\'s own clones keep their ids. The package and the '
                           'executable outputs are made again with every clone; if it fails, the project is left as '
                           'it was.'))
        self.packs = QListWidget()
        self.packs.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.packs.setAccessibleName('Packs to merge')
        self.packs.setMinimumHeight(70)
        gv.addWidget(self.packs)
        row = QWidget()
        f = Flow(row)
        self.merge_btns = []
        for text, tip, fn in (('Add pack...', 'Add .s4pack files to the list', self.add_packs),
                              ('Up', 'Raise the selected pack\'s priority', lambda: self.move(-1)),
                              ('Down', 'Lower the selected pack\'s priority', lambda: self.move(1)),
                              ('Remove', 'Take the selected packs off the list', self.remove),
                              ('Check merge', 'The plan: the ids each pack gets, and what would refuse it',
                               self.check_merge),
                              ('Merge', 'Merge the packs into this project', self.merge)):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            f.addWidget(b)
            self.merge_btns.append(b)
        gv.addWidget(row)
        self.prefer = QCheckBox('Higher pack wins on an edit clash')
        self.prefer.setToolTip('Two packs editing the same unit of a shared file: keep the higher pack\'s edit (else the '
                               'merge is refused)')
        gv.addWidget(self.prefer)
        v.addWidget(g)
        lab = QLabel('Report')
        v.addWidget(lab)
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setAccessibleName('Report')
        self.text.setLineWrapMode(QPlainTextEdit.NoWrap)
        mono = QFont('monospace')
        mono.setStyleHint(QFont.TypeWriter)
        self.text.setFont(mono)
        self.text.setMinimumHeight(120)
        v.addWidget(self.text, 1)

    # ---- helpers
    def _show(self, text):
        self.text.setPlainText(text)

    def _say(self, text):
        """the log, from any thread (through the signal)"""
        self.bus.log.emit(text)

    def _browse(self, ed, folder):
        if folder:
            p = QFileDialog.getExistingDirectory(self, 'Choose a folder', ed.text() or '')
        else:
            p, _f = QFileDialog.getOpenFileName(self, 'Choose a file', ed.text() or '',
                                                'cross_f.rpx / Aroma patch (*.rpx *.patch);;All files (*)')
        if p:
            ed.setText(p)

    def use_project_exe(self):
        """the project's patched cross_f.rpx (its build's INSTALL_TO_code) when it has one, else its input
        executable"""
        p = self.win.project
        built = os.path.join(p.out, 'INSTALL_TO_code', 'cross_f.rpx') if p is not None else ''
        if p is not None and os.path.exists(built):
            self.exe.setText(built)
            return
        if p is None or not p.exe:
            QMessageBox.information(self, 'Master & packs', 'The open project has no executable.')
            return
        self.exe.setText(p.exe)

    def session(self):
        p = self.win.project
        if p is None:
            QMessageBox.information(self, 'Master & packs', 'Open a project first (Ctrl+O).')
            return None
        try:
            return p.session(log=self._say)
        except Exception as e:      # noqa: BLE001
            QMessageBox.warning(self, 'Master & packs', str(e))
            return None

    def _start(self, name, fn):
        """fn() on a worker thread (one at a time): its text to the report, done(name) when it ends"""
        if self.busy:
            self._say('%s: %s is still running' % (name, self.busy))
            return False
        self.busy = name
        for b in [self.scan_btn, self.export_btn] + self.merge_btns:
            b.setEnabled(False)

        def run():
            msg = ''
            try:
                fn()
            except Exception as e:      # noqa: BLE001
                msg = str(e)
                self.bus.text.emit('%s failed: %s' % (name, e))
            self.bus.done.emit(msg)
        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()
        return True

    def _done(self, msg):
        name, self.busy = self.busy, None
        for b in [self.scan_btn, self.export_btn] + self.merge_btns:
            b.setEnabled(True)
        self._say('=== %s %s' % (name, ('failed: ' + msg) if msg else 'done'))
        if name == 'Merge' and not msg and self.win.project is not None:
            self.win.open_project_path(self.win.project.out, pick=False)     # the project's new registry

    def wait(self, timeout=600):
        """(tests, screenshots) the running job's end"""
        t = getattr(self, 'thread', None)
        if t is not None:
            t.join(timeout)
        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()

    # ---- the master scan
    def scan(self):
        from sm4shclonetool import masterscan as MS
        exe = self.exe.text().strip() or (self.win.project.exe if self.win.project is not None else '')
        if not exe:
            QMessageBox.information(self, 'Master & packs', 'Choose the master cross_f.rpx first.')
            return
        patches = [self.patch.text().strip()] if self.patch.text().strip() else []
        vanilla = self.vanilla.text().strip() or None

        def go():
            rep = MS.scan(exe, patches, vanilla)
            self.report = rep
            self.bus.text.emit(MS.text(rep))
            self.bus.summary.emit(MS.summary(rep))
        self._start('Master scan', go)

    # ---- packs
    def export(self):
        from sm4shclonetool import pack as PK
        s = self.session()
        if s is None:
            return
        name = (self.title.text().strip() or os.path.basename(s.out) or 'pack') + PK.EXT
        p, _f = QFileDialog.getSaveFileName(self, 'Export pack', os.path.join(os.path.dirname(s.out), name),
                                            'Patch pack (*%s)' % PK.EXT)
        if p:
            self.export_to(p)

    def export_to(self, path):
        from sm4shclonetool import pack as PK
        s = self.session()
        if s is None:
            return False

        def go():
            meta = PK.export(s, path, self.title.text().strip() or None, self.creator.text().strip() or None,
                             self._say)
            self.bus.text.emit(PK.text(meta))
            self._say('=== Pack written: %s' % path)
        return self._start('Export pack', go)

    def add_packs(self):
        from sm4shclonetool import pack as PK
        ps, _f = QFileDialog.getOpenFileNames(self, 'Add packs', '', 'Patch pack (*%s);;All files (*)' % PK.EXT)
        for p in ps:
            self.packs.addItem(p)

    def pack_paths(self):
        return [self.packs.item(i).text() for i in range(self.packs.count())]

    def move(self, d):
        i = self.packs.currentRow()
        j = i + d
        if i < 0 or not 0 <= j < self.packs.count():
            return
        it = self.packs.takeItem(i)
        self.packs.insertItem(j, it)
        self.packs.setCurrentRow(j)

    def remove(self):
        for it in self.packs.selectedItems():
            self.packs.takeItem(self.packs.row(it))

    def check_merge(self):
        """the merge's plan (read only): the ids each pack gets, the refusals"""
        from sm4shclonetool import merge as MG
        from sm4shclonetool import pack as PK
        s = self.session()
        if s is None:
            return None
        try:
            metas = [PK.read(p) for p in self.pack_paths()]
            _reg, _imp, plans, errors, notes = MG.plan(s, metas)
        except Exception as e:      # noqa: BLE001
            self._show('Check merge: %s' % e)
            return None
        lines = ['Merge plan (the project\'s %d fighter / %d stage clone(s) first):' % (
            len(s.reg['fighters']), len(s.reg['stages']))]
        for p in plans:
            lines.append('  %s: kinds %s; character ids %s; cosmetic ids %s' % (
                p['name'], ', '.join('0x%X -> 0x%X' % kv for kv in p['maps']['kind'].items()) or '-',
                ', '.join('%d -> %d' % kv for kv in p['maps']['ui_id'].items()) or '-',
                ', '.join('0x%X -> 0x%X' % kv for kv in p['maps']['cosmetic'].items()) or '-'))
        lines += ['note: ' + n for n in notes] + ['ERROR: ' + e for e in errors]
        lines.append('ready to merge' if not errors else 'refused: fix the errors above')
        self._show('\n'.join(lines) + '\n')
        return not errors

    def merge(self, ask=True):
        from sm4shclonetool import merge as MG
        s = self.session()
        if s is None:
            return False
        packs = self.pack_paths()
        if not packs:
            self._say('Merge: add a pack first')
            return False
        if ask and QMessageBox.question(
                self, 'Merge packs', 'Merge %d pack(s) into %s?\n\nThe package and the executable outputs are made '
                'again with every clone; if it fails, the project is left as it is now.' % (len(packs), s.out)) \
                != QMessageBox.Yes:
            return False
        if self.win.ed is not None and getattr(self.win, 'confirm_discard', None) and not self.win.confirm_discard():
            return False
        prefer = self.prefer.isChecked()

        def go():
            MG.merge(s, packs, self._say, prefer_higher=prefer)
            self.bus.text.emit(open(os.path.join(s.out, 'merge_report.txt')).read())
        return self._start('Merge', go)
