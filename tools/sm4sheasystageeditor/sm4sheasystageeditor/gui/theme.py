"""Looks: dark (default), light and high-contrast themes, the text size (scalable), and the viewport's overlay colours.
Nothing relies on colour alone: every kind of line / point also has its own pattern, glyph or label."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import QApplication, QProxyStyle, QStyle, QStyleFactory

THEMES = {
    'dark': dict(window='#24262b', base='#1b1d21', alt='#2b2e34', text='#e8e8ea', dim='#9aa0a8', button='#30333a',
                 highlight='#3d7eff', hitext='#ffffff', border='#3a3e46', viewport=(0.16, 0.17, 0.19),
                 floor='#46d97a', wall='#4aa8ff', ceiling='#ff7b5c', soft='#f0d64a', ledge='#ffffff',
                 vertex='#f2f2f2', select='#ffb020', spawn='#7ee0ff', respawn='#d79cff', camera='#c8c8c8',
                 blast='#ff5a5a', item='#ffd27a', normal='#bdbdbd', draw='#ffb020',
                 gimmick='#ff8fd0', live='#9dff6a', grid='#40444c', grid_major='#848c98', ghost='#5fd8ff',
                 label_bg='#000000c0'),
    'light': dict(window='#eef0f3', base='#ffffff', alt='#f5f6f8', text='#1d1f23', dim='#5b6270', button='#e2e5ea',
                  highlight='#2f6fe0', hitext='#ffffff', border='#c4c9d2', viewport=(0.78, 0.82, 0.88),
                  floor='#0b8a3c', wall='#0a5bc4', ceiling='#c1361a', soft='#8a6d00', ledge='#000000',
                  vertex='#111111', select='#d9480f', spawn='#006d8f', respawn='#7b2fbf', camera='#333333',
                  blast='#c00000', item='#8a5200', normal='#444444', draw='#d9480f',
                  gimmick='#a3166b', live='#2f7d00', grid='#a3acba', grid_major='#5f6875', ghost='#0072b8',
                  label_bg='#ffffffd0'),
    'contrast': dict(window='#000000', base='#000000', alt='#101010', text='#ffffff', dim='#ffffff', button='#000000',
                     highlight='#ffff00', hitext='#000000', border='#ffffff', viewport=(0.0, 0.0, 0.0),
                     floor='#00ff00', wall='#00ffff', ceiling='#ff00ff', soft='#ffff00', ledge='#ffffff',
                     vertex='#ffffff', select='#ffff00', spawn='#00ffff', respawn='#ff80ff', camera='#ffffff',
                     blast='#ff4040', item='#ffff00', normal='#ffffff', draw='#ffff00',
                     gimmick='#ff80ff', live='#00ff00', grid='#707070', grid_major='#c0c0c0', ghost='#00ffff',
                     label_bg='#000000'),
}


class IndicatorStyle(QProxyStyle):
    """the platform's style, with check boxes and radio buttons (in dialogs and in lists) drawn so they show in every
    theme: an outlined box in the text's colour family, filled and ticked when on (the dark and high-contrast
    palettes made an empty box black on black)"""

    def __init__(self, base):
        super().__init__(base)
        self.c = None

    def pixelMetric(self, m, opt=None, w=None):
        v = super().pixelMetric(m, opt, w)
        if self.c is not None and m in (QStyle.PM_IndicatorWidth, QStyle.PM_IndicatorHeight,
                                        QStyle.PM_ExclusiveIndicatorWidth, QStyle.PM_ExclusiveIndicatorHeight):
            return max(v, int(round(14 * self.c['scale'])))      # the boxes grow with the text
        return v

    def drawPrimitive(self, el, opt, p, w=None):
        radio = el == QStyle.PE_IndicatorRadioButton
        if self.c is None or el not in (QStyle.PE_IndicatorCheckBox, QStyle.PE_IndicatorItemViewItemCheck) \
                and not radio:
            return super().drawPrimitive(el, opt, p, w)
        c = self.c
        st = opt.state
        on, part = bool(st & QStyle.State_On), bool(st & QStyle.State_NoChange)
        enabled = bool(st & QStyle.State_Enabled)
        r = QRectF(opt.rect)
        side = min(r.width(), r.height()) - 2
        box = QRectF(r.center().x() - side / 2, r.center().y() - side / 2, side, side)
        bw = 2.0 if c['contrast'] else 1.4
        line = QColor(c['text'] if c['contrast'] or on or part else c['dim'])
        if not enabled:
            line = QColor(c['dim'])
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(line, bw))
        fill = QColor(c['highlight'] if (on or part) and enabled else c['base'])
        p.setBrush(fill)
        if radio:
            p.drawEllipse(box.adjusted(bw / 2, bw / 2, -bw / 2, -bw / 2))
            if on:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(c['hitext']))
                p.drawEllipse(box.center(), side * 0.2, side * 0.2)
        else:
            p.drawRoundedRect(box.adjusted(bw / 2, bw / 2, -bw / 2, -bw / 2), 2.5, 2.5)
            p.setPen(QPen(QColor(c['hitext']), max(1.6, side / 7.0), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.setBrush(Qt.NoBrush)
            if on:
                path = QPainterPath(QPointF(box.left() + side * 0.24, box.top() + side * 0.52))
                path.lineTo(QPointF(box.left() + side * 0.43, box.top() + side * 0.71))
                path.lineTo(QPointF(box.left() + side * 0.77, box.top() + side * 0.30))
                p.drawPath(path)
            elif part:
                p.drawLine(QPointF(box.left() + side * 0.25, box.center().y()),
                           QPointF(box.right() - side * 0.25, box.center().y()))
        p.restore()


_STYLE = []


class Theme:
    def __init__(self, name='dark', scale=1.0):
        self.name = name if name in THEMES else 'dark'
        self.scale = scale
        self.c = THEMES[self.name]
        self.outline = None                  # (1.13) the selection's colour (Settings > Look), over the theme's

    @property
    def contrast(self):
        return self.name == 'contrast'

    def color(self, key):
        if key == 'select' and self.outline:
            return QColor(self.outline)
        v = self.c[key]
        if len(v) == 9:                      # #rrggbbaa
            q = QColor(v[:7])
            q.setAlpha(int(v[7:], 16))
            return q
        return QColor(v)

    def outline_rgba(self, alpha=1.0):
        """(1.13) the selection colour as (r, g, b, a) floats"""
        q = self.color('select')
        return (q.redF(), q.greenF(), q.blueF(), alpha)

    def ghost_rgba(self):
        """(1.17) the colour a part being placed is tinted and rimmed with (r, g, b, how much it tints)"""
        q = self.color('ghost')
        return (q.redF(), q.greenF(), q.blueF(), 0.25)

    def outline_px(self):
        """(1.13) the model outline's width, pixels (high contrast: wider)"""
        return (4.5 if self.contrast else 3.0) * max(1.0, self.scale)

    def line_width(self, base=2.0):
        return base * (1.6 if self.contrast else 1.0) * max(1.0, self.scale)

    def apply(self, app=None):
        app = app or QApplication.instance()
        c = self.c
        if not _STYLE:
            st = IndicatorStyle(QStyleFactory.create(app.style().name()))
            _STYLE.append(st)
            app.setStyle(st)
        _STYLE[0].c = dict(c, contrast=self.contrast, scale=self.scale)
        pal = QPalette()
        for role, key in ((QPalette.Window, 'window'), (QPalette.Base, 'base'), (QPalette.AlternateBase, 'alt'),
                          (QPalette.Text, 'text'), (QPalette.WindowText, 'text'), (QPalette.Button, 'button'),
                          (QPalette.ButtonText, 'text'), (QPalette.Highlight, 'highlight'),
                          (QPalette.HighlightedText, 'hitext'), (QPalette.ToolTipBase, 'base'),
                          (QPalette.ToolTipText, 'text'), (QPalette.PlaceholderText, 'dim')):
            pal.setColor(role, QColor(c[key]))
        pal.setColor(QPalette.Disabled, QPalette.Text, QColor(c['dim']))
        pal.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(c['dim']))
        pal.setColor(QPalette.Disabled, QPalette.WindowText, QColor(c['dim']))
        app.setPalette(pal)
        size = 10 * self.scale
        f = QFont(app.font())
        f.setPointSizeF(size)
        app.setFont(f)
        bw = 2 if self.contrast else 1
        app.setStyleSheet('''
            QToolBar { spacing: 4px; padding: 3px; border-bottom: %(bw)dpx solid %(border)s; }
            QToolButton { padding: 4px 6px; border-radius: 5px; border: %(bw)dpx solid transparent; }
            QToolButton:hover { border: %(bw)dpx solid %(border)s; background: %(alt)s; }
            QToolButton:checked { background: %(highlight)s; color: %(hitext)s; border: %(bw)dpx solid %(text)s; }
            QToolButton:focus { border: %(bw)dpx dashed %(text)s; }
            QDockWidget::title { padding: 5px; background: %(alt)s; font-weight: bold; }
            QGroupBox { border: %(bw)dpx solid %(border)s; border-radius: 6px; margin-top: 1.2em; padding: 6px 0px; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; font-weight: bold; }
            QPushButton { padding: 5px 12px; border-radius: 5px; border: %(bw)dpx solid %(border)s;
                          background: %(button)s; }
            QPushButton:hover { border-color: %(highlight)s; }
            QPushButton:focus, QLineEdit:focus, QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus,
            QTreeWidget:focus, QListWidget:focus, QCheckBox:focus { border: %(bw)dpx solid %(highlight)s; }
            QPushButton:default { border: 2px solid %(highlight)s; }
            QLineEdit, QDoubleSpinBox, QSpinBox, QComboBox { padding: 3px; border: %(bw)dpx solid %(border)s;
                          border-radius: 4px; background: %(base)s; }
            QTreeWidget, QListWidget, QPlainTextEdit { border: %(bw)dpx solid %(border)s; background: %(base)s; }
            QStatusBar { border-top: %(bw)dpx solid %(border)s; }
            QLabel#hint { color: %(dim)s; }%(slider)s
            QLabel#title { font-size: %(big)fpt; font-weight: bold; }
        ''' % dict(c, bw=bw, big=size * 1.3, slider=self.SLIDER % c if self.contrast else ''))

    # high contrast: the frame slider's groove and handle in white (the style drew them black on black)
    SLIDER = '''
            QSlider::groove:horizontal { height: 4px; background: %(border)s; border-radius: 2px; }
            QSlider::handle:horizontal { background: %(text)s; width: 14px; margin: -6px 0; border-radius: 7px; }
            QSlider::handle:horizontal:focus { background: %(highlight)s; }'''
