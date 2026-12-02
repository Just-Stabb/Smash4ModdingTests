"""(1.16) The Forms panel: a transforming / travelling stage's forms, areas, rooms and events (forms.py), each with
where the stage's emulated code has it, its lvd file, and what switching it off does in game; Go to, Preview alone
(the state forced: a short run of the stage's code), Back to the full cycle, Play the cycle, Bake into the clone."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QPushButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

COLS = ('Shown', 'Form / event', 'Where (frames)', 'Layout', 'In game')


class FormsPanel(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 6, 6, 6)
        self.head = QLabel('')
        self.head.setWordWrap(True)
        v.addWidget(self.head)
        self.tree = QTreeWidget()
        self.tree.setColumnCount(len(COLS))
        self.tree.setHeaderLabels(list(COLS))
        self.tree.setAccessibleName('Forms and events')
        self.tree.setRootIsDecorated(True)
        self.tree.itemChanged.connect(self._changed)
        self.tree.itemDoubleClicked.connect(lambda it, _c: self.go_to())
        v.addWidget(self.tree, 1)
        row = QHBoxLayout()
        self.b_go = QPushButton('Go to')
        self.b_go.setToolTip('The playback to where the stage\'s code first has it')
        self.b_go.clicked.connect(self.go_to)
        self.b_alone = QPushButton('Preview alone')
        self.b_alone.setToolTip('Its state forced (a short run of the stage\'s code from the start): the form or event '
                                'comes in a few hundred frames, whatever the random order')
        self.b_alone.clicked.connect(self.preview_alone)
        self.b_back = QPushButton('Full cycle')
        self.b_back.setToolTip('Back to the stage\'s whole recorded cycle')
        self.b_back.clicked.connect(self.full_cycle)
        self.b_play = QPushButton('Play the cycle')
        self.b_play.setToolTip('Play from frame 0 with every transition (the forms switched off are left out)')
        self.b_play.clicked.connect(self.play_cycle)
        for b in (self.b_go, self.b_alone, self.b_back, self.b_play):
            row.addWidget(b)
        v.addLayout(row)
        row2 = QHBoxLayout()
        self.b_bake = QPushButton('Bake into the clone...')
        self.b_bake.setToolTip('Each part the stage\'s code moves or shows becomes keys (place) and visibility keys '
                               '(shown), looping on the cycle, with the forms switched off left out; the lvd record '
                               'switches go to Sm4shCloneTool 2.12 (stage clones run the game\'s generic stage)')
        self.b_bake.clicked.connect(lambda: self.win.bake_forms())
        row2.addWidget(self.b_bake)
        row2.addStretch(1)
        v.addLayout(row2)
        self.note = QLabel('')
        self.note.setWordWrap(True)
        v.addWidget(self.note)
        self._busy = False
        self.refresh()

    # ------------------------------------------------------------ fill
    def refresh(self):
        from .. import forms as FO
        ed = self.win.ed
        self._busy = True
        self.tree.clear()
        ents = ed.forms() if ed is not None else []
        tr = getattr(ed.doc, 'preview_track', None) if ed is not None else None
        if ed is None:
            self.head.setText('Open a stage.')
        elif getattr(ed.doc, 'clone', None):
            self.head.setText('%s is a stage clone: it runs the game\'s generic stage (no forms). Its baked parts play '
                              'as their keys say.' % ed.doc.name)
        elif tr is None:
            self.head.setText('%s: the stage\'s own code hasn\'t run yet (View > Run the stages\' own code).'
                              % ed.doc.name)
        elif not ents:
            self.head.setText('%s: its code switches no forms, areas or lvd records in its %d recorded frames.'
                              % (ed.doc.name, tr.frames))
        else:
            forced = ' (state forced: %d word(s) written)' % len(tr.pokes) if tr.pokes else ''
            self.head.setText('%s: %d form(s), %d event(s) / transition(s) in %d frames of its code (%.0f s, seed '
                              '0x%08X)%s; the playback plays %d frames.' % (
                                  ed.doc.name, sum(1 for e in ents if e.kind == 'form'),
                                  sum(1 for e in ents if e.kind != 'form'), tr.frames, tr.frames / 60.0, tr.seed,
                                  forced, tr.length))
        off = set(FO.off_keys(ed.doc)) if ed is not None else set()
        how = {k: (w, why) for k, _t, w, why in FO.ingame(ed.doc, ents)} if ed is not None else {}
        items = {}
        for e in ents:
            it = QTreeWidgetItem()
            it.setData(0, Qt.UserRole, e.key)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(0, Qt.Unchecked if e.key in off else Qt.Checked)
            it.setText(1, '%s%s' % (e.title, '' if e.kind == 'form' else '  (%s)' % e.kind))
            it.setToolTip(1, '%d part(s): %s' % (len(e.parts), ', '.join(e.parts[:12]) +
                                                  (' ...' if len(e.parts) > 12 else '')))
            if e.spans:
                it.setText(2, '%s%s' % (', '.join('%d-%d' % s for s in e.spans[:3]),
                                        ' (+%d)' % (len(e.spans) - 3) if len(e.spans) > 3 else ''))
            else:
                it.setText(2, 'not in this run%s' % (': Preview alone forces it' if e.force is not None else ''))
            f = FO.lvd_name(ed.doc, e.lvd) if e.lvd is not None else None
            it.setText(3, f.split('/')[-1] if f else '')
            w, why = how.get(e.key, ('view only', ''))
            it.setText(4, w)
            it.setToolTip(4, why)
            items[e.key] = it
            par = items.get(e.parent) if e.parent else None
            (par.addChild(it) if par is not None else self.tree.addTopLevelItem(it))
        self.tree.expandAll()
        for c in range(len(COLS)):
            self.tree.resizeColumnToContents(c)
        self.note.setText(FO.NOTE_CLONE if ents else '')
        have = bool(ents)
        for b in (self.b_go, self.b_alone, self.b_play, self.b_bake):
            b.setEnabled(have)
        self.b_back.setEnabled(bool(tr is not None and tr.pokes))
        self._busy = False

    def current(self):
        it = self.tree.currentItem()
        return it.data(0, Qt.UserRole) if it is not None else None

    def select(self, key):
        for it in self._all():
            if it.data(0, Qt.UserRole) == key:
                self.tree.setCurrentItem(it)
                return it
        return None

    def _all(self):
        out = []

        def walk(it):
            out.append(it)
            for i in range(it.childCount()):
                walk(it.child(i))
        for i in range(self.tree.topLevelItemCount()):
            walk(self.tree.topLevelItem(i))
        return out

    # ------------------------------------------------------------ actions
    def _changed(self, it, col):
        if self._busy or col != 0:
            return
        key = it.data(0, Qt.UserRole)
        on = it.checkState(0) == Qt.Checked
        from PySide6.QtCore import QTimer
        # (the tree is filled again after this signal returns: clearing it inside its own item's signal crashes)
        QTimer.singleShot(0, lambda: (self.win.run(lambda: self.win.ed.set_form_shown(key, on)), self.win.after_forms()))

    def go_to(self, key=None):
        key = key or self.current()
        ed = self.win.ed
        if not key or ed is None:
            return
        f = ed.form_frame(key)
        if f is None:
            self.win.log('%s isn\'t in this run of the stage\'s code (or is switched off): Preview alone forces it'
                         % key)
            return
        self.win.view.set_playing(False)
        self.win.view.seek(f)
        self.win.log('at frame %d: %s' % (f, key))

    def preview_alone(self, key=None):
        key = key or self.current()
        if key:
            self.win.preview_form(key)

    def full_cycle(self):
        self.win.preview_form(None)

    def play_cycle(self):
        self.win.view.seek(0)
        self.win.view.set_playing(True)
