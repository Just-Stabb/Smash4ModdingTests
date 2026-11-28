"""Looks: dark (default), light and high-contrast themes, the text size (scalable), and the viewport's overlay colours.
Nothing relies on colour alone: every kind of line / point also has its own pattern, glyph or label."""
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication

THEMES = {
    'dark': dict(window='#24262b', base='#1b1d21', alt='#2b2e34', text='#e8e8ea', dim='#9aa0a8', button='#30333a',
                 highlight='#3d7eff', hitext='#ffffff', border='#3a3e46', viewport=(0.16, 0.17, 0.19),
                 floor='#46d97a', wall='#4aa8ff', ceiling='#ff7b5c', soft='#f0d64a', ledge='#ffffff',
                 vertex='#f2f2f2', select='#ffb020', spawn='#7ee0ff', respawn='#d79cff', camera='#c8c8c8',
                 blast='#ff5a5a', item='#ffd27a', normal='#bdbdbd', draw='#ffb020', grid='#3a3e46', label_bg='#000000c0'),
    'light': dict(window='#eef0f3', base='#ffffff', alt='#f5f6f8', text='#1d1f23', dim='#5b6270', button='#e2e5ea',
                  highlight='#2f6fe0', hitext='#ffffff', border='#c4c9d2', viewport=(0.78, 0.82, 0.88),
                  floor='#0b8a3c', wall='#0a5bc4', ceiling='#c1361a', soft='#8a6d00', ledge='#000000',
                  vertex='#111111', select='#d9480f', spawn='#006d8f', respawn='#7b2fbf', camera='#333333',
                  blast='#c00000', item='#8a5200', normal='#444444', draw='#d9480f', grid='#c4c9d2',
                  label_bg='#ffffffd0'),
    'contrast': dict(window='#000000', base='#000000', alt='#101010', text='#ffffff', dim='#ffffff', button='#000000',
                     highlight='#ffff00', hitext='#000000', border='#ffffff', viewport=(0.0, 0.0, 0.0),
                     floor='#00ff00', wall='#00ffff', ceiling='#ff00ff', soft='#ffff00', ledge='#ffffff',
                     vertex='#ffffff', select='#ffff00', spawn='#00ffff', respawn='#ff80ff', camera='#ffffff',
                     blast='#ff4040', item='#ffff00', normal='#ffffff', draw='#ffff00', grid='#808080',
                     label_bg='#000000'),
}


class Theme:
    def __init__(self, name='dark', scale=1.0):
        self.name = name if name in THEMES else 'dark'
        self.scale = scale
        self.c = THEMES[self.name]

    @property
    def contrast(self):
        return self.name == 'contrast'

    def color(self, key):
        v = self.c[key]
        if len(v) == 9:                      # #rrggbbaa
            q = QColor(v[:7])
            q.setAlpha(int(v[7:], 16))
            return q
        return QColor(v)

    def line_width(self, base=2.0):
        return base * (1.6 if self.contrast else 1.0) * max(1.0, self.scale)

    def apply(self, app=None):
        app = app or QApplication.instance()
        c = self.c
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
            QGroupBox { border: %(bw)dpx solid %(border)s; border-radius: 6px; margin-top: 1.2em; padding: 6px; }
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
            QLabel#hint { color: %(dim)s; }
            QLabel#title { font-size: %(big)fpt; font-weight: bold; }
        ''' % dict(c, bw=bw, big=size * 1.3))
