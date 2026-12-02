"""(1.17) The Parts palette (Stage > Take parts, Ctrl+Shift+C; View > Panels > Parts): the parts used lately, each
with its picture, Super Mario Maker style: click one and it follows the mouse in the view until a left click places it
(again and again: right click or Esc stops). "More parts..." opens the full Take parts browser (any stage, any part);
"Import a model..." brings in your own model the same way. Pin keeps an entry at the top; Remove and Clear tidy the
list (pinned ones stay). The list is kept in the settings (placing.py)."""
import os

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMenu,
                               QPushButton, QSizePolicy, QVBoxLayout, QWidget)

from .. import placing as PL

THUMB = 96


def _hint(text):
    h = QLabel(text)
    h.setObjectName('hint')
    h.setWordWrap(True)
    return h


class PartsPalette(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setAccessibleName('Parts palette')
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(6)
        t = QLabel('Parts')
        t.setObjectName('title')
        v.addWidget(t)
        v.addWidget(_hint('Click a part, then click in the view to put it there. Click again to put another; right '
                          'click or Esc when you are done. Ctrl+Z takes the last one back.'))
        row = QHBoxLayout()
        self.more = QPushButton('More parts...')
        self.more.setToolTip('Browse every stage\'s parts (the game\'s stages and your clones) and pick new ones: '
                             'they go into this list and follow the mouse until you click')
        self.more.setAccessibleName('More parts')
        self.more.clicked.connect(lambda: self.win.copy_parts())
        self.more.setDefault(True)
        row.addWidget(self.more, 1)
        self.imp = QPushButton('Import a model...')
        self.imp.setToolTip('Your own 3D model (OBJ, FBX, COLLADA, glTF): after its options it follows the mouse until '
                            'you click')
        self.imp.clicked.connect(lambda: self.win.import_model())
        row.addWidget(self.imp, 1)
        v.addLayout(row)
        self.list = QListWidget()
        self.list.setViewMode(QListWidget.IconMode)
        self.list.setIconSize(QSize(THUMB, THUMB))
        self.list.setGridSize(QSize(THUMB + 22, THUMB + 40))
        self.list.setResizeMode(QListWidget.Adjust)
        self.list.setMovement(QListWidget.Static)
        self.list.setWordWrap(True)
        self.list.setUniformItemSizes(True)
        self.list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.list.setMinimumHeight(THUMB // 2)
        self.list.setAccessibleName('Recently used parts')
        self.list.setToolTip('Recently used parts (pinned ones first): click one to place it')
        self.list.itemClicked.connect(self._clicked)
        self.list.itemActivated.connect(self._clicked)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._menu)
        self.list.currentItemChanged.connect(lambda *_a: self._buttons())
        v.addWidget(self.list, 1)
        self.empty = _hint('No parts used yet. Press "More parts..." to pick some from any stage, or "Import a '
                           'model..." for your own.')
        v.addWidget(self.empty)
        row = QHBoxLayout()
        self.pin_btn = QPushButton('Pin')
        self.pin_btn.setToolTip('Keep the selected part at the top of the list (pinned parts are never pushed out)')
        self.pin_btn.clicked.connect(self.toggle_pin)
        row.addWidget(self.pin_btn)
        self.remove_btn = QPushButton('Remove')
        self.remove_btn.setToolTip('Take the selected part off the list (nothing in your stage changes)')
        self.remove_btn.clicked.connect(self.remove_current)
        row.addWidget(self.remove_btn)
        self.clear_btn = QPushButton('Clear list')
        self.clear_btn.setToolTip('Empty the list, pinned parts kept (nothing in your stage changes)')
        self.clear_btn.clicked.connect(lambda: self.win.clear_recent_parts())
        row.addWidget(self.clear_btn)
        v.addLayout(row)
        self.status = QLabel('')
        self.status.setWordWrap(True)
        self.status.setObjectName('hint')
        v.addWidget(self.status)
        self.stop_btn = QPushButton('Stop placing (Esc)')
        self.stop_btn.setToolTip('Stop placing the part (a right click in the view does the same)')
        self.stop_btn.clicked.connect(lambda: self.win.end_placement())
        v.addWidget(self.stop_btn)
        self.stop_btn.hide()
        self.refresh()

    # ------------------------------------------------------------ the list
    def entries(self):
        return PL.ordered(self.win.settings.get('recent_parts') or [])

    def _icon(self, e):
        p = e.get('thumb')
        pm = QPixmap(p) if p and os.path.exists(p) else QPixmap()
        if pm.isNull():
            pm = QPixmap(THUMB, THUMB)
            pm.fill(QColor('#33363d'))
            q = QPainter(pm)
            q.setPen(QColor('#e8e8ea'))
            q.drawText(pm.rect().adjusted(4, 4, -4, -4), Qt.AlignCenter | Qt.TextWordWrap,
                       'no picture' if e.get('kind') != 'look' else e.get('what', ''))
            q.end()
        if e.get('pinned'):                       # a pin: a corner triangle (and "Pinned" in the tooltip)
            pm = pm.copy()
            q = QPainter(pm)
            q.setRenderHint(QPainter.Antialiasing)
            q.setPen(Qt.NoPen)
            q.setBrush(QColor('#ffb020'))
            from PySide6.QtCore import QPointF
            from PySide6.QtGui import QPolygonF
            w = pm.width()
            q.drawPolygon(QPolygonF([QPointF(w - 26, 0), QPointF(w, 0), QPointF(w, 26)]))
            q.end()
        return QIcon(pm)

    def refresh(self):
        cur = self.current_key()
        self.list.clear()
        es = self.entries()
        avail = getattr(self.win, 'entry_available', lambda _e: (True, ''))
        for e in es:
            text = PL.title(e)
            it = QListWidgetItem(self._icon(e), ('* ' if e.get('pinned') else '') + text)
            it.setData(Qt.UserRole, PL.key(e))
            ok, why = avail(e)
            tip = PL.describe(e) + ('' if ok else '\nNot available now: %s' % why)
            it.setToolTip(tip)
            it.setData(Qt.AccessibleDescriptionRole, tip)
            if not ok:
                it.setFlags(it.flags() & ~Qt.ItemIsEnabled)
            self.list.addItem(it)
            if PL.key(e) == cur:
                self.list.setCurrentItem(it)
        self.empty.setVisible(not es)
        self.clear_btn.setEnabled(any(not e.get('pinned') for e in es))
        self._buttons()

    def _buttons(self):
        e = self.current_entry()
        self.pin_btn.setEnabled(e is not None)
        self.remove_btn.setEnabled(e is not None)
        self.pin_btn.setText('Unpin' if e is not None and e.get('pinned') else 'Pin')

    def current_key(self):
        it = self.list.currentItem() if hasattr(self, 'list') else None
        return it.data(Qt.UserRole) if it is not None else None

    def current_entry(self):
        k = self.current_key()
        return next((e for e in self.entries() if PL.key(e) == k), None)

    def item_of(self, k):
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == k:
                return self.list.item(i)
        return None

    def _clicked(self, it):
        k = it.data(Qt.UserRole)
        e = next((x for x in self.entries() if PL.key(x) == k), None)
        if e is not None:
            self.win.start_placement(e)

    def toggle_pin(self):
        e = self.current_entry()
        if e is not None:
            self.win.pin_recent_part(PL.key(e), not e.get('pinned'))

    def remove_current(self):
        e = self.current_entry()
        if e is not None:
            self.win.remove_recent_part(PL.key(e))

    def _menu(self, pos):
        it = self.list.itemAt(pos)
        m = QMenu(self)
        if it is not None:
            self.list.setCurrentItem(it)
            e = self.current_entry()
            m.addAction('Place it').triggered.connect(lambda: self._clicked(it))
            m.addAction('Unpin' if e and e.get('pinned') else 'Pin to the top').triggered.connect(self.toggle_pin)
            m.addAction('Remove from the list').triggered.connect(self.remove_current)
            m.addSeparator()
        m.addAction('More parts...').triggered.connect(lambda: self.win.copy_parts())
        m.addAction('Import a model...').triggered.connect(lambda: self.win.import_model())
        self.menu_shown = m
        m.popup(self.list.viewport().mapToGlobal(pos))

    # ------------------------------------------------------------ while placing
    def placing(self, label):
        """label: what is being placed (None: nothing)"""
        if label:
            self.status.setText('Placing %s: click in the view to put it there (again for another).' % label)
        else:
            self.status.setText('')
        self.stop_btn.setVisible(bool(label))
