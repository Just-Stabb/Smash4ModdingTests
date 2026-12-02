"""The Scene panel (1.3, left; it replaces 1.2's Stage list): every object of the stage as a tree, Godot-style.

- Drag one (or several) onto another to make them its children, between two to put them there, onto the empty space
  below to take them back to the top level. A child keeps its place, and moves with its parent from then on.
- The tick box shows / hides (the viewport only), the "In game" column says what the game makes of the link (scene.py:
  bound, baked, editor only; its tooltip says why), the third column what the object is and where it is from its
  parent.
- Click to select (it is selected in the viewport too, and the viewport's selection shows here), Ctrl / Shift+click for
  several. Right-click for the menu. Keys: F2 rename, H hide / show, L lock / unlock, Ctrl+G group, Ctrl+Right make
  it a child of the one above, Ctrl+Left out of its parent, F frame it in the viewport, Del delete.
- The filter field keeps the rows whose name has its text (and their parents).
- (1.17) The Layers rows at the bottom: each layer of the stage's models (the stage, near and far backgrounds ...) with
  how many models are on it; drop models on one to move them there (their model.xmb's draw range: what the game reads),
  double-click one to show that layer alone. Right-click a model: Move to layer."""
from PySide6.QtCore import QEvent, QItemSelectionModel, Qt, Signal
from PySide6.QtGui import QAction, QFont, QKeySequence
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMenu, QToolButton,
                               QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from .. import collision as C
from .. import scene as SC
from . import icons as I

ROLE = Qt.UserRole
LEGEND = ('In game: <b>bound</b> = written as the game\'s moving-platform binding: it moves with its bone in game '
          '(1.4: Sm4shCloneTool 2.5\'s stage motion); <b>baked</b> = written where it is, moved with its parent only in the editor; '
          '<b>editor only</b> = groups and names; <b>keys</b> (and a key icon) = a part animated with keys (1.5): it plays '
          'them in game; (1.6) gimmicks: <b>live</b> = read by every stage (the Final Smash points), <b>stage code '
          'only</b> = kept, but only a stage\'s own code uses it. Hover a row for more.')


class Tree(QTreeWidget):
    """the tree itself: drops become set_parent edits (the panel fills it again from the stage)"""

    def __init__(self, panel):
        super().__init__()
        self.panel = panel
        self.setDragDropMode(QAbstractItemView.InternalMove)
        self.setDefaultDropAction(Qt.MoveAction)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setEditTriggers(QAbstractItemView.EditKeyPressed | QAbstractItemView.SelectedClicked)

    def dropEvent(self, e):
        e.setDropAction(Qt.IgnoreAction)
        e.ignore()
        pos = e.position().toPoint()
        target = self.itemAt(pos)
        where = self.dropIndicatorPosition()
        self.panel.dropped(target, where)

    def keyPressEvent(self, e):
        if not self.panel.key(e):
            super().keyPressEvent(e)


class SceneTree(QWidget):
    selected = Signal(object)            # kept from 1.2's Stage list (the window's _tree_select)
    visibility = Signal(str, bool)

    def __init__(self, win):
        super().__init__()
        self.win = win
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(3)
        row = QHBoxLayout()
        row.setContentsMargins(4, 2, 4, 0)
        self.filter = QLineEdit()
        self.filter.setPlaceholderText('Filter by name')
        self.filter.setClearButtonEnabled(True)
        self.filter.setAccessibleName('Filter the scene tree')
        self.filter.setToolTip('Shows the rows whose name has this text (and their parents)')
        self.filter.textChanged.connect(lambda _t: self._apply_filter())
        row.addWidget(self.filter, 1)
        self.group_btn = QToolButton()
        self.group_btn.setText('Group')
        self.group_btn.setToolTip('Put the selected objects in a new group (Ctrl+G); with nothing selected, an empty '
                                  'group')
        self.group_btn.clicked.connect(self.group_selected)
        row.addWidget(self.group_btn)
        v.addLayout(row)
        self.tree = Tree(self)
        t = self.tree
        t.setHeaderLabels(['Scene', 'In game', 'What, where'])
        t.setColumnWidth(0, 230)
        t.setColumnWidth(1, 110)
        t.setAccessibleName('Scene tree')
        t.setUniformRowHeights(True)
        t.itemSelectionChanged.connect(self._selection)
        t.itemChanged.connect(self._changed)
        t.setContextMenuPolicy(Qt.CustomContextMenu)
        t.customContextMenuRequested.connect(self._menu)
        v.addWidget(t, 1)
        self.legend = QLabel(LEGEND)
        self.legend.setObjectName('hint')
        self.legend.setWordWrap(True)
        self.legend.setTextFormat(Qt.RichText)
        self.legend.setContentsMargins(4, 0, 4, 2)
        v.addWidget(self.legend)
        self._filling = False
        self.items = {}                  # node id -> item

    # ------------------------------------------------------------ helpers
    @property
    def ed(self):
        return self.win.ed

    def setColumnWidth(self, c, w):          # (1.2's Stage list API)
        self.tree.setColumnWidth(c, w)

    def nid(self, it):
        d = it.data(0, ROLE) if it is not None else None
        return d if isinstance(d, str) else None

    def selected_ids(self):
        """the selected nodes, in the tree's order (top to bottom)"""
        sel = {id(it) for it in self.tree.selectedItems()}
        out = []

        def walk(it):
            if id(it) in sel and self.nid(it):
                out.append(self.nid(it))
            for i in range(it.childCount()):
                walk(it.child(i))
        for i in range(self.tree.topLevelItemCount()):
            walk(self.tree.topLevelItem(i))
        return out

    # ------------------------------------------------------------ filling
    def fill(self, ed, _hidden=None):
        t = self.tree
        self._filling = True
        open_ = {n: it.isExpanded() for n, it in self.items.items()}
        lr = getattr(self, 'layer_items', {}).get('root')            # (1.17) the Layers rows open or not
        try:
            self._layers_open = lr.isExpanded() if lr is not None else True
        except RuntimeError:                     # (its row already gone)
            self._layers_open = True
        t.clear()
        self.layer_items = {}
        self.items = {}
        if ed is None or ed.doc is None:
            self._filling = False
            return
        doc = ed.doc
        sc = doc.scene
        bold = QFont(t.font())
        bold.setBold(True)

        def add(parent_item, nid):
            k = SC.kind(nid)
            label = sc.label(doc, nid)
            code, why = sc.status(doc, nid)
            it = QTreeWidgetItem(parent_item, [label, SC.STATUS_TEXT[code] if code != 'root' else '',
                                               self._info(doc, nid)])
            it.setData(0, ROLE, nid)
            fl = it.flags() | Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsDragEnabled
            if k in SC.PARENTS:
                fl |= Qt.ItemIsDropEnabled
            else:
                fl &= ~Qt.ItemIsDropEnabled
            if k not in SC.CHILDREN:
                fl &= ~Qt.ItemIsDragEnabled
            it.setFlags(fl)
            it.setCheckState(0, Qt.Unchecked if nid in sc.data['hidden'] else Qt.Checked)
            tip = '%s (%s). %s%s' % (label, SC.KIND_TITLES.get(k, k), why,
                                      '\nLocked: it can\'t be picked or dragged in the viewport.' if sc.locked(nid)
                                      else '')
            part = doc.parts.get(SC.key(nid)) if k == 'part' else None
            if part is not None and part.keyed:              # (1.5) animated with keys: a key icon, "keys"
                from .. import keyframes as KF
                a = part.keys
                it.setIcon(0, I.icon('key', self.win.theme.c['text']))
                it.setText(1, (it.text(1) + ', keys') if it.text(1) else 'keys (plays in game)')
                tip += ('\nAnimated with keys: %d key(s), %d frames, %s. In game it plays them (its animation, '
                        'animation/%s/%s); a collision under it is bound to it and moves with it.' % (
                            KF.count(a), a['length'], KF.MODE_TITLES[a['mode']].lower(), part.name,
                            KF.omo_name(part)))
            if code in ('baked', 'bound') and k not in ('part', 'group') and \
                    any(SC.kind(a) == 'part' for a in sc.ancestors(nid)):          # (1.13) attached: a magnet
                it.setIcon(0, I.icon('magnet', self.win.theme.c['text']))
                up = next(SC.key(a) for a in sc.ancestors(nid) if SC.kind(a) == 'part')
                tip += ('\nAttached to %s: it moves with it in the editor%s.' % (
                    up, ' and follows its bone in game' if code == 'bound' else ' (written where it is)'))
            for col in range(3):
                it.setToolTip(col, tip)
            if k == 'group':
                it.setFont(0, bold)
            if sc.locked(nid):
                f = QFont(t.font())
                f.setItalic(True)
                it.setFont(0, f)
                it.setText(0, label + '  (locked)')
            self.items[nid] = it
            for ch in sc.children(doc, nid):
                add(it, ch)
            if k == 'col':
                c = doc.lvd.collisions[SC.col_index(doc, SC.key(nid))]
                ci = SC.col_index(doc, SC.key(nid))
                for li in range(C.line_count(c)):
                    n = c.normals[li] if li < len(c.normals) else [0, 1]
                    li_it = QTreeWidgetItem(it, ['line %d' % li, '', '%s%s' % (
                        'drop-through ' if C.drop_through(c) else '', C.line_type(n))])
                    li_it.setData(0, ROLE, ('line', ci, li))
                    li_it.setFlags((li_it.flags() | Qt.ItemIsSelectable) & ~Qt.ItemIsDragEnabled &
                                   ~Qt.ItemIsDropEnabled & ~Qt.ItemIsEditable)
                    li_it.setToolTip(0, 'A line of %s: select it to edit it (a line stays in its collision)' % c.name)
            it.setExpanded(open_.get(nid, k in ('group',) or (k == 'part' and bool(sc.children(doc, nid)))))
        for r in sc.roots(doc):
            add(t, r)
        from .. import builder as BU                         # (1.15) the Stage Builder's items
        bits = BU.items(doc)
        if bits:
            root = QTreeWidgetItem(t, ['Stage Builder', 'editor items', '%d item(s): what they make is in the tree '
                                                                       '(SB_ / _sb_)' % len(bits)])
            root.setFont(0, bold)
            root.setFlags(root.flags() & ~Qt.ItemIsDragEnabled & ~Qt.ItemIsDropEnabled & ~Qt.ItemIsEditable &
                          ~Qt.ItemIsUserCheckable)
            root.setToolTip(0, 'The Stage Builder\'s items (the palette: View > Panels > Stage Builder): each makes '
                               'collision, a model and gimmicks in the stage, made again when it changes')
            for bi in bits:
                row = QTreeWidgetItem(root, [BU.title(bi), 'makes its parts', BU.KIND_TITLES[bi['kind']]])
                row.setData(0, ROLE, ('builder', bi['id']))
                row.setFlags(row.flags() & ~Qt.ItemIsDragEnabled & ~Qt.ItemIsDropEnabled & ~Qt.ItemIsEditable &
                             ~Qt.ItemIsUserCheckable)
                row.setToolTip(0, 'A Stage Builder item: select it to edit it (Properties), drag it in the viewport')
                self.items[('builder', bi['id'])] = row
            root.setExpanded(open_.get('builder_root', True))
            self.items['builder_root'] = root
        self._fill_layers(doc, bold, open_)
        self._filling = False
        self._apply_filter()
        self.show_selection(ed.sel)

    def _fill_layers(self, doc, bold, open_):
        """(1.17) the Layers rows: drop targets for models"""
        from .. import layerview as LYV
        t = self.tree
        self.layer_items = {}         # (kept apart from self.items: those are the scene's nodes)
        root = QTreeWidgetItem(t, ['Layers (drop models here)', '', LYV.EXPLAIN])
        root.setFont(0, bold)
        root.setFlags((root.flags() | Qt.ItemIsEnabled) & ~Qt.ItemIsDragEnabled & ~Qt.ItemIsDropEnabled &
                      ~Qt.ItemIsEditable & ~Qt.ItemIsUserCheckable & ~Qt.ItemIsSelectable)
        root.setToolTip(0, LYV.EXPLAIN + ' Drag a model onto a layer below to move it there (undo brings it back); '
                                         'double-click a layer to show it alone.')
        root.setToolTip(2, LYV.EXPLAIN)
        have = set(LYV.ranges(doc))
        for dr in sorted(set(LYV.MOVABLE) | have):
            n = len(LYV.on_layer(doc, dr))
            row = QTreeWidgetItem(root, [LYV.title(dr), '%d model(s)' % n, LYV.WHAT.get(dr, '')])
            row.setData(0, ROLE, ('layer', dr))
            fl = (row.flags() | Qt.ItemIsEnabled) & ~Qt.ItemIsDragEnabled & ~Qt.ItemIsEditable & \
                ~Qt.ItemIsUserCheckable & ~Qt.ItemIsSelectable
            if dr in LYV.MOVABLE:
                fl |= Qt.ItemIsDropEnabled
            else:
                fl &= ~Qt.ItemIsDropEnabled
            row.setFlags(fl)
            tip = '%s: %s. %d model(s) on it.%s' % (LYV.title(dr), LYV.WHAT.get(dr, ''), n,
                                                    ' Drop models here to move them to it.' if dr in LYV.MOVABLE
                                                    else '')
            for c in range(3):
                row.setToolTip(c, tip)
            self.layer_items[dr] = row
        root.setExpanded(self._layers_open)
        self.layer_items['root'] = root
        if not getattr(self, '_layer_dbl', False):
            self._layer_dbl = True
            t.itemDoubleClicked.connect(self._layer_double)

    def _layer_double(self, it, _col):
        d = it.data(0, ROLE) if it is not None else None
        if isinstance(d, tuple) and d[0] == 'layer':
            self.win.set_layer_filter(d[1])

    def drop_on_layer(self, dr, nodes=None):
        """(1.17) the selected models (or nodes) moved to the layer dr"""
        nodes = nodes if nodes is not None else self.selected_ids()
        parts = [SC.key(n) for n in nodes if SC.kind(n) == 'part']
        return self.win.move_parts_to_layer(parts, dr)

    def _info(self, doc, nid):
        k, v = SC.kind(nid), SC.key(nid)
        out = ''
        if k == 'part':
            p = doc.parts[v]
            out = '%s%s' % (p.layer, '' if p.origin == 'stage' else ', ' + p.origin)
        elif k == 'col':
            c = doc.lvd.collisions[SC.col_index(doc, v)]
            out = '%s, %d line(s)%s' % ('drop-through' if C.drop_through(c) else 'solid', C.line_count(c),
                                        ', %d ledge(s)' % len(c.cliffs) if c.cliffs else '')
        elif k in ('spawn', 'respawn'):
            pt = doc.lvd.spawns[int(v)] if k == 'spawn' else doc.lvd.respawns[int(v)]
            out = '(%.1f, %.1f)' % (pt.x, pt.y)
        elif k in ('camera', 'blast'):
            b = (doc.lvd.camera if k == 'camera' else doc.lvd.blast)[int(v)]
            out = 'x %.0f..%.0f, y %.0f..%.0f' % (b.left, b.right, b.bottom, b.top)
        elif k == 'item':
            out = '%d line(s)' % len(doc.lvd.items[int(v)].sections)
        elif k in SC.GIMMICK_KINDS:                          # (1.6)
            from .. import gimmicks as GM
            e = SC._items(doc, k)[int(v)]
            out = '%s at (%.1f, %.1f)' % (GM.shape_kind(k, e), *GM.center(k, e))
        elif k == 'group':
            out = 'group (editor only)'
        rel = SC.relative(doc, nid)
        if rel is not None:
            out += '; %+.1f, %+.1f from its parent' % rel
        return out

    def _apply_filter(self):
        text = self.filter.text().strip().lower()

        def walk(it):
            shown = False
            for i in range(it.childCount()):
                shown |= walk(it.child(i))
            mine = not text or text in it.text(0).lower()
            it.setHidden(not (mine or shown))
            if text and shown:
                it.setExpanded(True)
            return mine or shown
        for i in range(self.tree.topLevelItemCount()):
            walk(self.tree.topLevelItem(i))

    # ------------------------------------------------------------ selection both ways
    def show_selection(self, sel):
        if self.ed is None or self.ed.doc is None:
            return
        t = self.tree
        t.blockSignals(True)
        try:
            t.clearSelection()
            if sel is None:
                return
            if sel[0] in ('line', 'vertex'):
                ci = sel[1]
                nid = SC.node_of(self.ed.doc, sel)
                it = self.items.get(nid)
                if sel[0] == 'line' and it is not None:
                    for i in range(it.childCount()):
                        if it.child(i).data(0, ROLE) == ('line', ci, sel[2]):
                            it.setExpanded(True)
                            it = it.child(i)
                            break
            elif sel[0] == 'builder':                       # (1.15)
                it = self.items.get(('builder', sel[1]))
            else:
                it = self.items.get(SC.node_of(self.ed.doc, sel))
            for n in self.ed.multi:
                if n in self.items:
                    self.items[n].setSelected(True)
            if it is not None:
                t.setCurrentItem(it, 0, QItemSelectionModel.Select)
                it.setSelected(True)
                t.scrollToItem(it)
        finally:
            t.blockSignals(False)

    def _selection(self):
        if self._filling or self.ed is None:
            return
        t = self.tree
        cur = t.currentItem()
        if cur is not None and not cur.isSelected():
            cur = None
        items = t.selectedItems()
        if cur is None and items:
            cur = items[0]
        d = cur.data(0, ROLE) if cur is not None else None
        if isinstance(d, tuple):
            sel = d
        else:
            sel = SC.sel_of(self.ed.doc, d) if d else None
        multi = [self.nid(i) for i in items if i is not cur and self.nid(i)]
        self.ed.select(sel, multi)
        self.win.refresh_selection()

    def _changed(self, it, col):
        if self._filling or col != 0 or self.ed is None:
            return
        nid = self.nid(it)
        if not nid:
            return
        sc = self.ed.doc.scene
        hidden = it.checkState(0) != Qt.Checked
        if hidden != (nid in sc.data['hidden']):
            self.win.run(lambda: self.ed.set_flag([nid], 'hidden', hidden))
            return
        text = it.text(0).replace('  (locked)', '').strip()
        if text and text != sc.label(self.ed.doc, nid):
            self.win.run(lambda: self.ed.rename_node(nid, text))

    # ------------------------------------------------------------ parenting
    def dropped(self, target, where):
        """a drop: onto an item (its child), above / below one (beside it), onto the empty space (top level)"""
        if self.ed is None:
            return
        nodes = self.selected_ids()
        if not nodes:
            return
        P = QAbstractItemView.DropIndicatorPosition
        d = target.data(0, ROLE) if target is not None else None
        if isinstance(d, tuple) and d[0] == 'layer':             # (1.17) onto a layer: the models move there
            self.drop_on_layer(d[1], nodes)
            return
        tid = self.nid(target)
        if target is None or where == P.OnViewport:
            parent, before = None, None
        elif where == P.OnItem and tid:
            parent, before = tid, None
        else:
            if not tid:                          # a line: beside its collision instead
                target = target.parent()
                tid = self.nid(target)
            parent = self.nid(target.parent()) if target.parent() is not None else None
            if where == P.AboveItem:
                before = tid
            else:
                sib = self._siblings(parent)
                i = sib.index(tid) + 1 if tid in sib else len(sib)
                before = sib[i] if i < len(sib) else None
        self.reparent(nodes, parent, before)

    def _siblings(self, parent):
        doc = self.ed.doc
        return doc.scene.children(doc, parent) if parent else doc.scene.roots(doc)

    def reparent(self, nodes, parent, before=None):
        try:
            self.ed.set_parent(nodes, parent, before)
        except Exception as e:      # noqa: BLE001
            self.win.log('can\'t: %s' % e)
            return False
        doc = self.ed.doc
        for n in nodes:
            code, _why = doc.scene.status(doc, n)
            self.win.log('%s is now %s%s: %s' % (doc.scene.label(doc, n), 'under ' + doc.scene.label(doc, parent)
                                                if parent else 'at the top level', '',
                                                SC.STATUS_TEXT[code] if code != 'root' else 'written as it is'))
        return True

    def child_of_above(self):
        """the selected node made a child of the row above it (an outliner's indent)"""
        it = self.tree.currentItem()
        nid = self.nid(it)
        if not nid:
            return
        above = self.tree.itemAbove(it)
        while above is not None and not (self.nid(above) and SC.kind(self.nid(above)) in SC.PARENTS):
            above = self.tree.itemAbove(above)
        if above is None:
            self.win.log('no model, collision or group above it to put it under')
            return
        self.reparent(self.selected_ids() or [nid], self.nid(above))

    def out_of_parent(self):
        doc = self.ed.doc
        nodes = self.selected_ids()
        if not nodes:
            return
        p = doc.scene.parent(nodes[0])
        if p is None:
            return
        self.reparent(nodes, doc.scene.parent(p), before=None)

    def group_selected(self):
        if self.ed is None or self.ed.doc is None:
            return
        nodes = [n for n in self.selected_ids() if SC.kind(n) in SC.CHILDREN]
        doc = self.ed.doc
        parent = doc.scene.parent(nodes[0]) if nodes else None
        try:
            gid = self.ed.add_group('Group', parent, nodes)
        except Exception as e:      # noqa: BLE001
            self.win.log('can\'t: %s' % e)
            return
        self.ed.select(('group', SC.key(gid)))
        self.win.refresh_selection()

    def toggle(self, which):
        nodes = self.selected_ids()
        if not nodes or self.ed is None:
            return
        on = not all(n in self.ed.doc.scene.data[which] for n in nodes)
        self.win.run(lambda: self.ed.set_flag(nodes, which, on))

    def rename(self):
        it = self.tree.currentItem()
        nid = self.nid(it)
        if not nid:
            return
        doc = self.ed.doc
        new, ok = QInputDialog.getText(self, 'Rename', 'New name of %s:' % doc.scene.label(doc, nid),
                                       text=doc.scene.label(doc, nid))
        if ok and new.strip():
            self.win.run(lambda: self.ed.rename_node(nid, new))

    def delete(self):
        nodes = self.selected_ids()
        groups = [n for n in nodes if SC.kind(n) == 'group']
        for g in groups:
            self.win.run(lambda g=g: self.ed.delete_group(g))
        if not groups:
            self.win.delete_selection()

    def frame(self):
        nid = self.nid(self.tree.currentItem())
        if nid:
            self.win.frame_node(nid)

    def key(self, e):
        """the tree's own keys; True when handled"""
        k, mod = e.key(), e.modifiers()
        if self.ed is None:
            return False
        if k == Qt.Key_F2:
            self.rename()
        elif k == Qt.Key_H and not mod:
            self.toggle('hidden')
        elif k == Qt.Key_L and not mod:
            self.toggle('locked')
        elif k == Qt.Key_G and mod & Qt.ControlModifier:
            self.group_selected()
        elif k == Qt.Key_Right and mod & Qt.ControlModifier:
            self.child_of_above()
        elif k == Qt.Key_Left and mod & Qt.ControlModifier:
            self.out_of_parent()
        elif k == Qt.Key_Delete:
            self.delete()
        elif k == Qt.Key_F and not mod:
            self.frame()
        else:
            return False
        return True

    # ------------------------------------------------------------ the menu
    def _menu(self, pos):
        if self.ed is None or self.ed.doc is None:
            return
        doc = self.ed.doc
        it = self.tree.itemAt(pos)
        nid = self.nid(it)
        m = QMenu(self)
        d = it.data(0, ROLE) if it is not None else None
        if isinstance(d, tuple) and d[0] == 'builder':       # (1.15) a Stage Builder item
            from .. import builder as BU
            bi = BU.item(doc, d[1])
            a = m.addAction('Edit %s in the Stage Builder palette' % (BU.title(bi) if bi else 'it'))
            a.triggered.connect(lambda: (self.ed.select(d), self.win.show_builder(), self.win.refresh_selection()))
            a = m.addAction('Delete it (and what it made)')
            a.triggered.connect(lambda: self.win.run(lambda: self.ed.builder_delete(d[1])))
            a = m.addAction('Make the Stage Builder\'s parts again')
            a.triggered.connect(lambda: self.win.run(lambda: self.ed.builder_remake()))
            self.menu_shown = m
            m.popup(self.tree.viewport().mapToGlobal(pos))
            return

        def act(text, fn, key=None, enabled=True):
            a = QAction(text, m)
            if key:
                a.setShortcut(QKeySequence(key))
            a.setEnabled(enabled)
            a.triggered.connect(fn)
            m.addAction(a)
            return a
        nodes = self.selected_ids()
        act('Rename...', self.rename, 'F2', bool(nid))
        act('Hide / show', lambda: self.toggle('hidden'), 'H', bool(nodes))
        act('Lock / unlock', lambda: self.toggle('locked'), 'L', bool(nodes))
        m.addSeparator()
        act('Group the selected', self.group_selected, 'Ctrl+G')
        act('Make a child of the one above', self.child_of_above, 'Ctrl+Right', bool(nid))
        act('Out of its parent', self.out_of_parent, 'Ctrl+Left', bool(nodes) and doc.scene.parent(nodes[0])
            is not None)
        pm = m.addMenu('Make a child of')
        pm.setEnabled(bool(nodes))
        for cand in SC.all_ids(doc):
            if SC.kind(cand) in SC.PARENTS and cand not in nodes:
                ok = all(doc.scene.can_parent(doc, n, cand)[0] for n in nodes)
                a = pm.addAction(doc.scene.label(doc, cand))
                a.setEnabled(ok)
                a.triggered.connect(lambda _c=False, cand=cand: self.reparent(nodes, cand))
        pm.addSeparator()
        pm.addAction('(the top level)').triggered.connect(lambda: self.reparent(nodes, None))
        if nid and SC.kind(nid) == 'col' and doc.scene.status(doc, nid)[0] == 'bound':
            up = next(a for a in doc.scene.ancestors(nid) if SC.kind(a) == 'part')
            bones = doc.parts[SC.key(up)].bones()
            if len(bones) > 1:
                bm = m.addMenu('Follow the bone')
                for b in bones:
                    a = bm.addAction(b.name)
                    a.triggered.connect(lambda _c=False, b=b.name: self.win.run(lambda: self.ed.bind_bone(nid, b)))
        parts = [SC.key(n) for n in nodes if SC.kind(n) == 'part']               # (1.17) Move to layer
        if parts:
            from .. import layerview as LYV
            lm = m.addMenu('Move to layer')
            lm.setToolTip(LYV.EXPLAIN)
            cur = {doc.parts[n].draw_range for n in parts}
            for dr in LYV.MOVABLE:
                a = lm.addAction(LYV.title(dr))
                a.setToolTip(LYV.WHAT[dr])
                a.setEnabled(cur != {dr})
                a.triggered.connect(lambda _c=False, dr=dr: self.win.move_parts_to_layer(parts, dr))
        flat = [n for n in nodes if SC.kind(n) not in ('part', 'group')]          # (1.13) the magnet
        act('Attach to model...', lambda: self.win.attach_selection(), None, bool(flat))
        act('Detach from model', lambda: self.win.detach_selection(), None,
            any(doc.scene.parent(n) is not None for n in flat))
        m.addSeparator()
        act('Frame it in the viewport', self.frame, 'F', bool(nid))
        act('Delete', self.delete, 'Del', bool(nodes))
        m.exec(self.tree.viewport().mapToGlobal(pos))

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self.tree.setColumnWidth(0, int(self.fontMetrics().horizontalAdvance('M') * 16))
