"""(tests) The layout check the screenshot run makes on the window and every dialog, at the usual screen sizes and with
large text / high contrast: text cut off (labels, buttons, check boxes, combo boxes too narrow for their text),
widgets of one layout overlapping, widgets outside their window (buttons off-screen), a window bigger than the screen,
toolbar actions pushed into the overflow menu, and a tab order that doesn't follow the reading order."""
from PySide6.QtCore import QPoint, QRect
from PySide6.QtWidgets import (QAbstractButton, QAbstractScrollArea, QCheckBox, QComboBox, QDockWidget, QLabel,
                               QPushButton, QRadioButton, QScrollArea, QStyle, QStyleOptionComboBox, QTabBar,
                               QToolBar, QToolButton, QWidget)

# the usual screens, and the room a window gets on them (a title bar and a taskbar: about 70 pixels)
SIZES = ((1280, 720), (1366, 768), (1920, 1080))
CHROME = 70


def room(size):
    return size[0], size[1] - CHROME


def _shown(w, top):
    return w.isVisibleTo(top) and w.width() > 0 and w.height() > 0


def _scrolled(w, top):
    """inside a scroll area (below top): may be scrolled out of view on purpose"""
    p = w.parentWidget()
    while p is not None and p is not top:
        if isinstance(p, QAbstractScrollArea):
            return True
        p = p.parentWidget()
    return False


def _name(w):
    t = ''
    for attr in ('text', 'currentText', 'title', 'windowTitle'):
        f = getattr(w, attr, None)
        if callable(f):
            try:
                t = f()
            except TypeError:
                continue
            if t:
                break
    return '%s %r' % (type(w).__name__, (t or w.objectName() or w.accessibleName() or '')[:40])


def _text_room(w):
    """(text width, room for it) of a widget showing one line of text, or None"""
    fm = w.fontMetrics()
    if isinstance(w, QLabel):
        if w.wordWrap() or not w.text() or w.pixmap() is not None and not w.pixmap().isNull():
            return None
        t = w.text()
        if '<' in t and '>' in t:          # rich text: Qt lays it out
            return None
        need = max(fm.horizontalAdvance(line) for line in t.splitlines() or [''])
        return need, w.contentsRect().width() - 2 * w.margin() - (w.indent() if w.indent() > 0 else 0)
    if isinstance(w, QComboBox):
        if not w.currentText():
            return None
        opt = QStyleOptionComboBox()
        w.initStyleOption(opt)
        r = w.style().subControlRect(QStyle.CC_ComboBox, opt, QStyle.SC_ComboBoxEditField, w)
        return fm.horizontalAdvance(w.currentText()), r.width()
    if isinstance(w, (QPushButton, QCheckBox, QRadioButton)) or isinstance(w, QToolButton) and w.text():
        if not w.text():
            return None
        return w.sizeHint().width(), w.width()
    return None


def _widest(w):
    """what makes a widget as wide as it is: its widest shown child, down the tree"""
    path = []
    while True:
        kids = [k for k in w.children() if isinstance(k, QWidget) and k.isVisibleTo(w)]
        if not kids:
            break
        k = max(kids, key=lambda k: k.minimumSizeHint().width())
        if k.minimumSizeHint().width() < w.minimumSizeHint().width() - 40:
            break
        w = k
        path.append('%s %d' % (_name(k), k.minimumSizeHint().width()))
    return ' > '.join(path[-3:])


def check(top, what, screen=None, focus_order=True):
    """the layout problems of top (a window or a dialog, shown and laid out), as lines of text"""
    probs = []
    R = top.rect()
    if screen is not None:
        sw, sh = screen
        if top.width() > sw or top.height() > sh:
            probs.append('%s: %dx%d, bigger than the room on the screen (%dx%d)' % (what, top.width(), top.height(),
                                                                                      sw, sh))
    hidden_docks = [d for d in top.findChildren(QDockWidget)
                    if not R.intersects(QRect(d.mapTo(top, QPoint(0, 0)), d.size()))]
    leaves = [w for w in top.findChildren(QWidget) if _shown(w, top) and not w.isWindow()
              and not any(d.isAncestorOf(w) or d is w for d in hidden_docks)]
    for w in leaves:
        g = QRect(w.mapTo(top, QPoint(0, 0)), w.size())
        if not _scrolled(w, top) and not R.contains(g) and isinstance(w, (QAbstractButton, QLabel, QComboBox)):
            probs.append('%s: %s is outside the window (%d,%d %dx%d of %dx%d)' % (
                what, _name(w), g.x(), g.y(), g.width(), g.height(), R.width(), R.height()))
        tr = _text_room(w)
        if tr is not None and tr[0] > tr[1] + 1:
            probs.append('%s: %s cut off (needs %d px, has %d)' % (what, _name(w), tr[0], tr[1]))
    # widgets of one layout overlapping
    for parent in [top] + [w for w in leaves]:
        lay = parent.layout() if isinstance(parent, QWidget) else None
        if lay is None:
            continue
        kids = [k for k in parent.children() if isinstance(k, QWidget) and _shown(k, top) and not k.isWindow()
                and lay.indexOf(k) >= 0 and k.geometry().intersects(parent.rect())]
        # ((1.17) a dock in a tab that isn't the current one is parked outside the window by Qt: two such docks
        # (Settings and Parts behind Properties) are not an overlap anyone sees)
        for i, a in enumerate(kids):
            for b in kids[i + 1:]:
                x = a.geometry().intersected(b.geometry())
                if x.width() > 2 and x.height() > 2:
                    probs.append('%s: %s and %s overlap' % (what, _name(a), _name(b)))
    # panels (scroll areas that only scroll down) whose contents are wider than the panel
    for sa in top.findChildren(QScrollArea):
        if sa in leaves and sa.widgetResizable() and sa.widget() is not None:
            need = sa.widget().minimumSizeHint().width()
            if need > sa.viewport().width() + 1:
                probs.append('%s: %s is wider than its panel (needs %d px, has %d: %s)' % (
                    what, _name(sa), need, sa.viewport().width(), _widest(sa.widget())))
    # toolbars: actions pushed into the overflow menu
    for tb in top.findChildren(QToolBar):
        if not _shown(tb, top):
            continue
        hidden = [a.iconText() or a.text() or _name(tb.widgetForAction(a)) for a in tb.actions()
                  if not a.isSeparator() and tb.widgetForAction(a) is not None
                  and not tb.widgetForAction(a).isVisibleTo(tb)]
        if hidden:
            probs.append('%s: toolbar items in its overflow menu: %s' % (what, ', '.join(hidden)))
    if focus_order:
        probs += tab_order(top, what)
    return probs


def tab_order(top, what):
    """Tab should go through a window's fields in reading order: each row left to right, rows top to bottom
    (inside one group box, its fields; a dock's or a tab's own, apart)"""
    from PySide6.QtCore import Qt
    seq = []
    w = top.nextInFocusChain()
    seen = set()
    while w is not None and w is not top and id(w) not in seen:
        seen.add(id(w))
        if (_shown(w, top) and w.isEnabled() and w.focusPolicy() & Qt.TabFocus and not isinstance(w, QTabBar)
                and not _scrolled(w, top) and w.window() is top):
            seq.append(w)
        w = w.nextInFocusChain()
    probs = []

    def box(w):
        p = w.parentWidget()
        while p is not None and p is not top:
            if isinstance(p, QDockWidget):
                return p
            p = p.parentWidget()
        return top
    for a, b in zip(seq, seq[1:]):
        if box(a) is not box(b):
            continue
        ga, gb = QRect(a.mapTo(top, QPoint(0, 0)), a.size()), QRect(b.mapTo(top, QPoint(0, 0)), b.size())
        same_row = ga.top() < gb.bottom() and gb.top() < ga.bottom()
        if (same_row and gb.left() < ga.left() - 4) or (not same_row and gb.bottom() < ga.top()):
            probs.append('%s: Tab goes from %s back to %s' % (what, _name(a), _name(b)))
    return probs
