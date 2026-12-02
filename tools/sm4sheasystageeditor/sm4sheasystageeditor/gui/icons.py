"""The toolbar's icons, drawn with QPainter (no image files): simple line glyphs in the theme's text colour."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPainterPath, QPen, QPixmap, QColor, QPolygonF

SIZE = 64


def _pen(p, color, w=5):
    pen = QPen(color, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)


def _arrow(p, x0, y0, x1, y1, head=10):
    p.drawLine(QPointF(x0, y0), QPointF(x1, y1))
    a = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        p.drawLine(QPointF(x1, y1), QPointF(x1 - head * math.cos(a + s * 0.5), y1 - head * math.sin(a + s * 0.5)))


def draw(name, p, c):
    _pen(p, c)
    if name == 'open':
        path = QPainterPath()
        path.moveTo(8, 50)
        path.lineTo(8, 14)
        path.lineTo(24, 14)
        path.lineTo(30, 20)
        path.lineTo(54, 20)
        path.lineTo(54, 50)
        path.closeSubpath()
        p.drawPath(path)
        p.drawLine(8, 28, 54, 28)
    elif name == 'save':
        p.drawRoundedRect(QRectF(10, 10, 44, 44), 4, 4)
        p.drawRect(QRectF(20, 10, 24, 14))
        p.drawRect(QRectF(18, 34, 28, 20))
    elif name == 'build':
        p.drawLine(14, 50, 36, 28)
        p.drawRoundedRect(QRectF(30, 10, 22, 14), 3, 3)
        p.drawLine(41, 24, 41, 30)
        _arrow(p, 44, 54, 56, 42, 6)
    elif name in ('undo', 'redo'):
        path = QPainterPath()
        if name == 'undo':
            path.moveTo(50, 46)
            path.cubicTo(50, 24, 34, 20, 16, 26)
            p.drawPath(path)
            _arrow(p, 22, 34, 14, 26, 0)
            p.drawLine(14, 26, 22, 16)
        else:
            path.moveTo(14, 46)
            path.cubicTo(14, 24, 30, 20, 48, 26)
            p.drawPath(path)
            p.drawLine(48, 26, 42, 16)
            p.drawLine(48, 26, 40, 34)
    elif name == 'view3d':
        p.drawPolygon(QPolygonF([QPointF(32, 8), QPointF(54, 20), QPointF(54, 44), QPointF(32, 56), QPointF(10, 44),
                                 QPointF(10, 20)]))
        p.drawLine(32, 32, 32, 56)
        p.drawLine(32, 32, 10, 20)
        p.drawLine(32, 32, 54, 20)
    elif name == 'side':
        p.drawRect(QRectF(8, 12, 48, 40))
        p.drawLine(14, 40, 50, 40)
        p.drawLine(22, 28, 34, 28)
    elif name == 'frame':
        for x, y, dx, dy in ((10, 10, 1, 1), (54, 10, -1, 1), (10, 54, 1, -1), (54, 54, -1, -1)):
            p.drawLine(x, y, x + 12 * dx, y)
            p.drawLine(x, y, x, y + 12 * dy)
        p.drawEllipse(QPointF(32, 32), 7, 7)
    elif name == 'play':
        p.setBrush(c)
        p.drawPolygon(QPolygonF([QPointF(20, 12), QPointF(52, 32), QPointF(20, 52)]))
    elif name == 'pause':
        p.setBrush(c)
        p.drawRect(QRectF(18, 12, 9, 40))
        p.drawRect(QRectF(37, 12, 9, 40))
    elif name in ('step_fwd', 'step_back', 'rewind'):
        p.setBrush(c)
        if name == 'step_fwd':
            p.drawPolygon(QPolygonF([QPointF(14, 14), QPointF(40, 32), QPointF(14, 50)]))
            p.drawRect(QRectF(44, 14, 6, 36))
        else:
            p.drawPolygon(QPolygonF([QPointF(50, 14), QPointF(24, 32), QPointF(50, 50)]))
            p.drawRect(QRectF(14, 14, 6, 36))
            if name == 'rewind':
                p.drawPolygon(QPolygonF([QPointF(36, 14), QPointF(20, 32), QPointF(36, 50)]))
    elif name == 'select':
        path = QPainterPath()
        path.moveTo(16, 8)
        path.lineTo(16, 50)
        path.lineTo(27, 40)
        path.lineTo(35, 56)
        path.lineTo(42, 52)
        path.lineTo(34, 37)
        path.lineTo(48, 36)
        path.closeSubpath()
        p.drawPath(path)
    elif name == 'draw':
        p.drawLine(10, 50, 26, 30)
        p.drawLine(26, 30, 44, 36)
        p.drawLine(44, 36, 54, 14)
        for x, y in ((10, 50), (26, 30), (44, 36), (54, 14)):
            p.setBrush(c)
            p.drawEllipse(QPointF(x, y), 4, 4)
    elif name == 'move':
        for a in range(4):
            ang = a * math.pi / 2
            _arrow(p, 32, 32, 32 + 22 * math.cos(ang), 32 + 22 * math.sin(ang), 8)
    elif name == 'import':
        p.drawRect(QRectF(10, 30, 44, 24))
        _arrow(p, 32, 6, 32, 40, 10)
    elif name == 'copy':
        p.drawRoundedRect(QRectF(8, 8, 30, 30), 3, 3)
        p.drawRoundedRect(QRectF(24, 24, 30, 30), 3, 3)
    elif name == 'slice':
        p.drawPolygon(QPolygonF([QPointF(12, 44), QPointF(32, 16), QPointF(52, 44)]))
        pen = QPen(c, 5, Qt.DashLine)
        p.setPen(pen)
        p.drawLine(4, 34, 60, 34)
    elif name == 'check':
        p.drawLine(12, 34, 26, 48)
        p.drawLine(26, 48, 52, 16)
    elif name == 'spawn':
        p.drawEllipse(QPointF(32, 20), 9, 9)
        p.drawLine(32, 29, 32, 46)
        p.drawLine(20, 54, 32, 46)
        p.drawLine(44, 54, 32, 46)
    elif name == 'platform':
        pen = QPen(c, 6, Qt.DashLine)
        p.setPen(pen)
        p.drawLine(8, 26, 56, 26)
        _pen(p, c, 4)
        _arrow(p, 32, 32, 32, 54, 8)
    elif name == 'delete':
        p.drawLine(16, 16, 48, 48)
        p.drawLine(48, 16, 16, 48)
    elif name == 'eye':
        path = QPainterPath()
        path.moveTo(6, 32)
        path.quadTo(32, 6, 58, 32)
        path.quadTo(32, 58, 6, 32)
        p.drawPath(path)
        p.drawEllipse(QPointF(32, 32), 7, 7)
    elif name == 'background':
        p.drawLine(6, 46, 20, 26)
        p.drawLine(20, 26, 30, 38)
        p.drawLine(30, 38, 42, 18)
        p.drawLine(42, 18, 58, 46)
        p.drawEllipse(QPointF(14, 14), 5, 5)
    elif name == 'grid':
        _pen(p, c, 3)
        for k in (12, 24, 40, 52):
            p.drawLine(k, 6, k, 58)
            p.drawLine(6, k, 58, k)
        _pen(p, c, 5)
        p.drawLine(32, 6, 32, 58)
        p.drawLine(6, 32, 58, 32)
    elif name == 'group':
        p.drawRect(QRectF(8, 18, 48, 34))
        p.drawLine(8, 18, 14, 10)
        p.drawLine(14, 10, 28, 10)
        p.drawLine(28, 10, 32, 18)
    elif name == 'parent':
        p.drawRect(QRectF(8, 8, 22, 16))
        p.drawRect(QRectF(34, 40, 22, 16))
        p.drawLine(19, 24, 19, 48)
        p.drawLine(19, 48, 34, 48)
    elif name == 'key':                     # (1.5) a keyframe: a diamond on a lane
        p.drawLine(4, 32, 60, 32)
        path = QPainterPath()
        path.moveTo(32, 12)
        path.lineTo(50, 32)
        path.lineTo(32, 52)
        path.lineTo(14, 32)
        path.closeSubpath()
        p.setBrush(c)
        p.drawPath(path)
        p.setBrush(Qt.NoBrush)
    elif name == 'magnet':                  # (1.13) attached to a model: a horseshoe magnet
        _pen(p, c, 9)
        path = QPainterPath()
        path.moveTo(14, 12)
        path.lineTo(14, 34)
        path.arcTo(QRectF(14, 16, 36, 36), 180, 180)
        path.lineTo(50, 12)
        p.drawPath(path)
        _pen(p, c, 3)
        p.drawLine(QPointF(8, 14), QPointF(20, 14))
        p.drawLine(QPointF(44, 14), QPointF(56, 14))
    elif name in ('layer_prev', 'layer_next'):     # (1.17) layers: three stacked sheets and an arrow
        _pen(p, c, 4)
        for k, y in enumerate((14, 26, 38)):
            path = QPainterPath()
            path.moveTo(10, y + 6)
            path.lineTo(30, y)
            path.lineTo(50, y + 6)
            path.lineTo(30, y + 12)
            path.closeSubpath()
            p.drawPath(path)
        _pen(p, c, 5)
        if name == 'layer_prev':
            _arrow(p, 58, 54, 40, 54, 8)
        else:
            _arrow(p, 40, 54, 58, 54, 8)
    elif name == 'text':
        f = p.font()
        f.setPixelSize(40)
        f.setBold(True)
        p.setFont(f)
        p.drawText(QRectF(0, 4, 64, 56), Qt.AlignCenter, 'A')
    else:
        p.drawEllipse(QPointF(32, 32), 18, 18)


def icon(name, color):
    pm = QPixmap(SIZE, SIZE)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    draw(name, p, QColor(color))
    p.end()
    return QIcon(pm)
