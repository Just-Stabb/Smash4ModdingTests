"""(1.11) The Logic tab: the stage's own rules ("when ... do ..."), edited with lists and dropdowns (logic.py holds the
data, Editor.set_logic writes it into the collision file: every change one undo step). Sm4shCloneTool 2.10's
interpreter runs them in game on the stage clones."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFrame, QGroupBox, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QMenu, QPushButton, QScrollArea, QSplitter,
                               QToolButton, QVBoxLayout, QWidget)

from .. import logic as LGX

NUM_RANGE = (-100000.0, 100000.0)


class LogicTab(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.data = LGX.empty()
        self._busy = False
        self.setAccessibleName('Logic')
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        bar = QHBoxLayout()
        self.b_add = QPushButton('Add rule')
        self.b_add.setToolTip('A new rule: when (its conditions) do (its actions)')
        self.b_add.clicked.connect(self.add_rule)
        self.b_preset = QToolButton()
        self.b_preset.setText('Add a preset')
        self.b_preset.setToolTip('Ready-made rule sets, on the stage\'s own hazards (one click)')
        self.b_preset.setPopupMode(QToolButton.InstantPopup)
        pm = QMenu(self.b_preset)
        for key, title, why in LGX.PRESETS:
            a = pm.addAction(title)
            a.setToolTip(why)
            a.triggered.connect(lambda _c=False, k=key: self.add_preset(k))
        self.b_preset.setMenu(pm)
        self.b_del = QPushButton('Delete rule')
        self.b_del.clicked.connect(self.delete_rule)
        self.b_up = QPushButton('Up')
        self.b_up.clicked.connect(lambda: self.move_rule(-1))
        self.b_down = QPushButton('Down')
        self.b_down.clicked.connect(lambda: self.move_rule(1))
        self.b_var = QPushButton('Add variable')
        self.b_var.clicked.connect(lambda: self.add_decl('variables'))
        self.b_tmr = QPushButton('Add timer')
        self.b_tmr.clicked.connect(lambda: self.add_decl('timers'))
        for b in (self.b_add, self.b_preset, self.b_del, self.b_up, self.b_down, self.b_var, self.b_tmr):
            bar.addWidget(b)
        bar.addStretch(1)
        self.count = QLabel('')
        bar.addWidget(self.count)
        lay.addLayout(bar)
        split = QSplitter(Qt.Horizontal)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        self.rules = QListWidget()
        self.rules.setAccessibleName('Rules')
        from PySide6.QtWidgets import QSizePolicy
        self.rules.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)    # (its long lines don't widen it)
        self.rules.setMinimumWidth(160)
        self.rules.currentRowChanged.connect(lambda _r: self.show_rule())
        ll.addWidget(QLabel('Rules (in the order the game runs them, each frame)'))
        ll.addWidget(self.rules, 1)
        self.decls = QLabel('')
        self.decls.setWordWrap(True)
        ll.addWidget(self.decls)
        self.decl_box = QWidget()
        self.decl_lay = QVBoxLayout(self.decl_box)
        self.decl_lay.setContentsMargins(0, 0, 0, 0)
        ll.addWidget(self.decl_box)
        split.addWidget(left)
        self.editor = QWidget()
        self.ed_lay = QVBoxLayout(self.editor)
        self.ed_lay.setContentsMargins(4, 0, 0, 0)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setWidget(self.editor)
        split.addWidget(sc)
        split.setStretchFactor(0, 2)
        split.setStretchFactor(1, 3)
        split.setSizes([400, 600])
        self.split = split
        lay.addWidget(split, 1)
        self.problems = QLabel('')
        self.problems.setWordWrap(True)
        lay.addWidget(self.problems)

    # ------------------------------------------------------------ the data
    @property
    def ed(self):
        return self.win.ed

    def refresh(self):
        if self.ed is None or self._busy:
            return
        try:
            self.data = self.ed.logic()
            err = ''
        except Exception as e:      # noqa: BLE001
            self.data, err = LGX.empty(), str(e)
        row = max(0, self.rules.currentRow())
        self.rules.blockSignals(True)
        self.rules.clear()
        for i, r in enumerate(self.data['rules']):
            it = QListWidgetItem(self.rule_line(i, r))
            it.setToolTip(self.rule_line(i, r, True))
            self.rules.addItem(it)
        self.rules.blockSignals(False)
        if self.data['rules']:
            self.rules.setCurrentRow(min(row, len(self.data['rules']) - 1))
        n = len(LGX.compile_points(self.data, LGX.anim_numbers(self.ed.doc)))
        self.count.setText('%d of %d points used' % (n, LGX.MAX_POINTS))
        self._decls()
        self.show_rule()
        issues = []
        if err:
            issues.append('The stage\'s logic can\'t be read: %s' % err)
        from .. import collision as C
        issues += ['%s: %s' % (i.severity, i.text) for i in LGX.check(self.ed.doc, self.data, C.Issue)]
        self.problems.setText('\n'.join(issues[:6]) if issues else 'No problems: every rule names what the stage has.')

    def rule_line(self, i, r, long=False):
        doc = self.ed.doc
        when = ' and '.join(LGX.describe(doc, c, True) for c in r['conditions']) or 'always'
        do = ', '.join(LGX.describe(doc, x, False) for x in r['actions']) or 'nothing'
        s = '%d. %s: when %s (%s), do %s' % (i + 1, r.get('name') or 'Rule', when, LGX.MODE_TITLES[r.get('mode',
                                                                                                         'becomes')], do)
        return s if long or len(s) < 110 else s[:107] + '...'

    def commit(self, label='edit the logic'):
        if self.ed is None:
            return
        self._busy = True
        try:
            self.win.run(lambda: self.ed.set_logic(self.data, label))
        finally:
            self._busy = False
        self.refresh()

    # ------------------------------------------------------------ rules
    def current(self):
        i = self.rules.currentRow()
        return i if 0 <= i < len(self.data['rules']) else None

    def add_rule(self):
        self.data['rules'].append({'name': 'Rule %d' % (len(self.data['rules']) + 1), 'mode': 'becomes',
                                   'conditions': [{'kind': 'time', 'variant': 0, 'not': False, 'a': 0.0, 'b': 0.0}],
                                   'actions': []})
        self.commit('add a rule')
        self.rules.setCurrentRow(len(self.data['rules']) - 1)

    def add_preset(self, key):
        if self.ed is None:
            return
        x, y = self.win.view.cam.target[0], self.win.view.cam.target[1]
        self.win.run(lambda: self.ed.add_logic_preset(key, float(x), float(y)))
        self.refresh()
        self.rules.setCurrentRow(len(self.data['rules']) - 1)

    def delete_rule(self):
        i = self.current()
        if i is not None:
            self.data['rules'].pop(i)
            self.commit('delete a rule')

    def move_rule(self, d):
        i = self.current()
        if i is None or not 0 <= i + d < len(self.data['rules']):
            return
        r = self.data['rules']
        r[i], r[i + d] = r[i + d], r[i]
        self.commit('move a rule')
        self.rules.setCurrentRow(i + d)

    def add_decl(self, which):
        have = {int(v['n']) for v in self.data[which]}
        n = 1
        while n in have:
            n += 1
        if which == 'variables':
            self.data[which].append({'n': n, 'name': 'Variable %d' % n, 'value': 0.0})
        else:
            self.data[which].append({'n': n, 'name': 'Timer %d' % n, 'start': 0.0})
        self.commit('add a %s' % which[:-1])

    def _decls(self):
        while self.decl_lay.count():
            w = self.decl_lay.takeAt(0).widget()
            if w is not None:
                w.deleteLater()
        for which, field, title in (('variables', 'value', 'starts at'), ('timers', 'start', 'runs from (s, 0: no)')):
            for v in self.data[which]:
                row = QWidget()
                h = QHBoxLayout(row)
                h.setContentsMargins(0, 0, 0, 0)
                h.addWidget(QLabel('%s %d' % (which[:-1].capitalize(), int(v['n']))))
                nm = QLineEdit(v.get('name', ''))
                nm.setAccessibleName('%s %d name' % (which[:-1], v['n']))
                nm.editingFinished.connect(lambda v=v, nm=nm: self._set(v, 'name', nm.text()))
                h.addWidget(nm, 1)
                h.addWidget(QLabel(title))
                sp = self._spin(v.get(field, 0.0))
                sp.setAccessibleName('%s %d %s' % (which[:-1], v['n'], title))
                sp.editingFinished.connect(lambda v=v, sp=sp, f=field: self._set(v, f, sp.value()))
                h.addWidget(sp)
                rm = QPushButton('Remove')
                rm.clicked.connect(lambda _c=False, w=which, v=v: (self.data[w].remove(v), self.commit('remove')))
                h.addWidget(rm)
                self.decl_lay.addWidget(row)

    def _set(self, obj, key, val):
        if obj.get(key) == val:
            return
        obj[key] = val
        self.commit('edit the logic: %s' % key)

    def _spin(self, v, lo=NUM_RANGE[0], hi=NUM_RANGE[1], dec=2):
        sp = QDoubleSpinBox()
        sp.setRange(lo, hi)
        sp.setDecimals(dec)
        sp.setValue(float(v or 0.0))
        sp.setKeyboardTracking(False)
        return sp

    # ------------------------------------------------------------ the selected rule
    def show_rule(self):
        while self.ed_lay.count():
            it = self.ed_lay.takeAt(0)
            w = it.widget()
            if w is not None:
                w.deleteLater()
        i = self.current()
        if i is None or self.ed is None:
            self.ed_lay.addWidget(QLabel('No rule: Add rule, or Add a preset.'))
            self.ed_lay.addStretch(1)
            return
        r = self.data['rules'][i]
        top = QHBoxLayout()
        top.addWidget(QLabel('Name'))
        nm = QLineEdit(r.get('name', ''))
        nm.setAccessibleName('Rule name')
        nm.setMaxLength(LGX.NAME_MAX)
        nm.editingFinished.connect(lambda: self._set(r, 'name', nm.text()))
        top.addWidget(nm, 1)
        top.addWidget(QLabel('Runs'))
        mode = QComboBox()
        mode.setAccessibleName('Rule mode')
        for m in LGX.MODES:
            mode.addItem(LGX.MODE_TITLES[m], m)
        mode.setCurrentIndex(LGX.MODES.index(r.get('mode', 'becomes')))
        mode.currentIndexChanged.connect(lambda _i: self._set(r, 'mode', mode.currentData()))
        top.addWidget(mode)
        w = QWidget()
        w.setLayout(top)
        self.ed_lay.addWidget(w)
        for cond in (True, False):
            box = QGroupBox('When (all of these)' if cond else 'Do')
            bl = QVBoxLayout(box)
            items = r['conditions'] if cond else r['actions']
            for x in items:
                bl.addWidget(self._row(r, items, x, cond))
            add = QComboBox()
            add.setAccessibleName('Add condition' if cond else 'Add action')
            add.addItem('Add a condition...' if cond else 'Add an action...', None)
            for k, t in (LGX.COND_TITLES if cond else LGX.ACTION_TITLES).items():
                add.addItem(t, k)
            add.currentIndexChanged.connect(lambda _i, add=add, items=items, cond=cond: self._add_item(add, items,
                                                                                                   cond))
            bl.addWidget(add)
            self.ed_lay.addWidget(box)
        self.ed_lay.addStretch(1)

    def _add_item(self, combo, items, cond):
        k = combo.currentData()
        if not k:
            return
        x = {'kind': k, 'variant': 0, 'a': self._default(k, cond), 'b': 0.0}
        if cond:
            x['not'] = False
        else:
            x['part'] = (LGX.part_names(self.ed.doc) or [''])[0] if k == 'part' else ''
        items.append(x)
        self.commit('add a %s' % ('condition' if cond else 'action'))

    def _default(self, kind, cond):
        doc = self.ed.doc
        spec = (LGX.CONDITIONS if cond else LGX.ACTIONS)[kind][2]
        t = spec[0][2] if spec else None
        opts = self._options(t)
        if opts:
            return opts[0][1]
        return 1.0 if t in ('var', 'timer') else 0.0

    def _options(self, t):
        """[(title, value)] a field of type t can name"""
        doc = self.ed.doc
        lv = doc.lvd
        if t == 'area':
            return [('area %d%s' % (n, ' (%s)' % s if s else ''), float(n)) for n, s in LGX.areas(lv).items()]
        if t == 'platform':
            return [('platform %d (%s)' % (n, s), float(n)) for n, s in LGX.platforms(lv).items()]
        if t and t.startswith('hazard'):
            kinds = {'hazard_trig': LGX.TRIG_KINDS, 'hazard_onoff': LGX.ONOFF_KINDS,
                     'hazard_value': tuple(LGX.VALUE_KINDS), 'hazard_trig4': LGX.TRIG_KINDS}[t]
            out = [('%s [%d]' % (s, c), float(c)) for c, s in LGX.hazards(lv).items() if c // 10000 in kinds]
            if t == 'hazard_trig4':
                out += [('animation %d [%d]' % (n, 40000 + n), float(40000 + n))
                        for n in sorted(set(LGX.anim_numbers(doc).values()))]
            return out
        if t == 'anim':
            return [(n, n) for n in LGX.animations(doc)]
        if t == 'var':
            return [('variable %d (%s)' % (int(v['n']), v.get('name', '')), float(v['n'])) for v in self.data['variables']]
        if t == 'timer':
            return [('timer %d (%s)' % (int(v['n']), v.get('name', '')), float(v['n'])) for v in self.data['timers']]
        if t == 'part':
            return [(n, n) for n in LGX.part_names(doc)]
        return None

    def _row(self, r, items, x, cond):
        spec = (LGX.CONDITIONS if cond else LGX.ACTIONS)[x['kind']]
        row = QFrame()
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        if cond:
            neg = QCheckBox('not')
            neg.setToolTip('True when the condition is not')
            neg.setChecked(bool(x.get('not')))
            neg.toggled.connect(lambda on: self._set(x, 'not', bool(on)))
            h.addWidget(neg)
        h.addWidget(QLabel((LGX.COND_TITLES if cond else LGX.ACTION_TITLES)[x['kind']]))
        var = QComboBox()
        var.setAccessibleName('%s variant' % x['kind'])
        for code, title in spec[1]:
            var.addItem(title, code)
        var.setCurrentIndex(max(0, [c for c, _t in spec[1]].index(x.get('variant', 0))
                                if x.get('variant', 0) in [c for c, _t in spec[1]] else 0))
        var.currentIndexChanged.connect(lambda _i: self._set(x, 'variant', var.currentData()))
        h.addWidget(var)
        for field, title, t in spec[2]:
            key = field
            opts = self._options(t)
            if opts is not None:
                cb = QComboBox()
                cb.setAccessibleName('%s %s' % (x['kind'], title))
                cur = x.get(key)
                for lab, val in opts:
                    cb.addItem(lab, val)
                if cur not in [v for _l, v in opts]:
                    cb.addItem('%s (missing)' % (cur if isinstance(cur, str) else '%g' % float(cur or 0)), cur)
                cb.setCurrentIndex([cb.itemData(k) for k in range(cb.count())].index(cur)
                                   if cur in [cb.itemData(k) for k in range(cb.count())] else 0)
                cb.currentIndexChanged.connect(lambda _i, cb=cb, key=key: self._set(x, key, cb.currentData()))
                h.addWidget(cb, 1)
            else:
                h.addWidget(QLabel(title))
                lo, hi = (0.0, 100.0) if t == 'percent' else ((0.0, 36000.0) if t == 'seconds' else NUM_RANGE)
                sp = self._spin(x.get(key, 0.0), lo, hi)
                sp.setAccessibleName('%s %s' % (x['kind'], title))
                sp.editingFinished.connect(lambda sp=sp, key=key: self._set(x, key, sp.value()))
                h.addWidget(sp)
        rm = QPushButton('Remove')
        rm.setAccessibleName('Remove %s' % ('condition' if cond else 'action'))
        rm.clicked.connect(lambda: (items.remove(x), self.commit('remove a %s' % ('condition' if cond else 'action'))))
        h.addWidget(rm)
        return row
