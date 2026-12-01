"""The 3D viewport: the stage's models (moderngl in a QOpenGLWidget), and on top of them, on the z = 0 plane, the
collision, ledges, spawns, respawns, camera box, blast zone, item spawners and (1.6) the gimmick sections (QPainter).
Selection by clicking (the overlay's items first, then the models), dragging to move, drawing new collision, the
camera (orbit / pan / zoom, side view)."""
import math

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF  # noqa: F401
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtWidgets import QWidget

from .. import collision as C
from .. import formats as FM
from .. import gimmicks as GM
from .. import gl as G
from .. import grid as GR
from .. import groups as GRP
from .. import scene as SC

PICK_PX = 9


class Overlay(QWidget):
    """the 2D layer over the GL view (a child widget: Qt composes it over the GL picture, and the GL state is left
    alone)"""

    def __init__(self, view):
        super().__init__(view)
        self.view = view
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def paintEvent(self, _e):
        v = self.view
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        if v.ed is not None and v.ed.doc is not None:
            v.paint_overlay(p, w, h)
        else:
            p.setPen(v.theme.color('text'))
            f = p.font()
            f.setPointSizeF(f.pointSizeF() * 1.3)
            p.setFont(f)
            p.drawText(self.rect(), Qt.AlignCenter, 'Open a project and a stage to start\n(File > Open project, '
                                                    'Ctrl+O)')
        if v.gl_error:
            p.setPen(v.theme.color('blast'))
            p.drawText(QRectF(8, h - 30, w - 16, 24), Qt.AlignLeft, 'OpenGL: %s' % v.gl_error[:200])
        p.end()


class Viewport(QOpenGLWidget):
    status = Signal(str)
    picked = Signal()

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.cam = G.Camera()
        self.ctx = None
        self.renderer = None
        self.frame = 0.0
        self.playing = False
        self.speed = 1.0                  # playback speed (the game's 60 frames a second x this)
        self.loop = True                  # each element loops on its own length (off: held on its last frame)
        self.length = 60                  # the timeline's length (the longest element)
        self.lights = None                # lighting.Lights of the stage
        self.stage_lighting = True        # off: one plain light for every part (the settings)
        self.game_view = False            # (1.7) drawn as the game draws it (glgame.py; the window sets it)
        self.frame_changed = None         # callback(frame)
        from PySide6.QtCore import QElapsedTimer
        self.clock = QElapsedTimer()
        self.mode = 'select'             # select / draw / move
        self.draw_kind = 'solid'          # solid / drop
        self.draw_pts = []
        self.cursor = None                # (x, y) on the plane
        self.drag = None
        self.preview = {}
        self.col_move = None              # (collision, dx, dy) while one is dragged in Move mode
        self.grid = None                  # (1.3) the grid: {'show', 'step', 'major'} (the window sets it)
        self.show = dict(models=True, backgrounds=True, collision=True, points=True, boxes=True, items=True,
                         normals=True, labels=True, gimmicks=True, labels_boxes=True, labels_items=True,
                         labels_collision=True, labels_gimmicks=True)
        self.hover = None                 # (1.10) the object under the mouse (its label shown with labels off)
        self.hidden_parts = set()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMouseTracking(True)
        self.setMinimumSize(240, 150)
        self.setAccessibleName('Stage viewport')
        self.setToolTip('')
        self.gl_error = None
        self.overlay = Overlay(self)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.overlay.setGeometry(self.rect())

    def update(self):
        super().update()
        self.overlay.update()

    @property
    def ed(self):
        return self.win.ed

    @property
    def theme(self):
        return self.win.theme

    # ------------------------------------------------------------ (1.3) the scene tree's hidden / locked
    def visible_parts(self):
        doc = self.ed.doc
        gh = GRP.hidden(doc)                                   # (1.10) hidden groups (models by layer / prefix)
        out = {n for n in doc.parts if n not in self.hidden_parts and not doc.scene.hidden('part:' + n) and
               not (gh and GRP.part_hidden(doc, n, gh))}
        from .. import variants as VR                       # (1.12) render helpers never; one state of each group
        try:
            out -= set(VR.helpers(doc)) | VR.hidden(doc)
        except Exception:           # noqa: BLE001
            pass
        from .. import logic as LGX                         # (1.11) parts the Logic tab's rules hide at this frame
        sm = LGX.sim(doc) if (self.playing or self.frame) else None
        if sm is not None:
            out -= sm.at(int(self.frame))['hidden']
        return out

    def group_off(self, key):
        """(1.10) the group is hidden (View > Hide by group)"""
        return key in GRP.hidden(self.ed.doc)

    def _shown(self, nid, pick=False):
        """drawn (not hidden in the scene tree), and for picking not locked either; (1.11) not hidden by the layout
        shown (layouts.py: another course's pieces)"""
        sc = self.ed.doc.scene
        return not sc.hidden(nid) and not (pick and sc.locked(nid)) and nid not in self.layout_off()

    def layout_off(self):
        """(1.11) the scene ids the layout shown hides (cached while the course and collision file are the same)"""
        from .. import layouts as LY
        doc = self.ed.doc
        key = (id(doc.lvd), len(doc.lvd.collisions), len(doc.lvd.shapes), len(doc.lvd.points),
               doc.scene.data.get('view', {}).get('course'))
        if getattr(self, '_lay_key', None) != key:
            self._lay_key, self._lay_off = key, LY.hidden(doc)
        return self._lay_off

    def _col_shown(self, c, pick=False):
        return self._shown('col:' + c.name, pick)

    # ------------------------------------------------------------ GL
    def initializeGL(self):
        try:
            import moderngl
            self.ctx = moderngl.create_context()
            self.renderer = G.Renderer(self.ctx)
        except Exception as e:      # noqa: BLE001
            self.gl_error = str(e)

    def paintGL(self):
        w, h = self.width(), self.height()
        dpr = self.devicePixelRatioF()
        if self.renderer is None or self.ed is None or self.ed.doc is None:
            if self.ctx is not None:
                fbo = self.ctx.detect_framebuffer(self.defaultFramebufferObject())
                fbo.use()
                self.ctx.clear(*self.theme.c['viewport'], 1.0)
            return
        try:
            fbo = self.ctx.detect_framebuffer(self.defaultFramebufferObject())
            fbo.use()
            self.cam.far_layers = self.show['backgrounds']
            visible = self.visible_parts() if self.show['models'] else set()
            sel = [SC.key(n) for n in self.ed.selected_nodes() if SC.kind(n) == 'part']
            draw = self.game_renderer().draw if self.game_view else self.renderer.draw     # (1.7) glgame.py
            draw(self.ed.doc, self.cam, int(w * dpr), int(h * dpr), int(self.frame), visible,
                 self.show['backgrounds'], sel, self.preview, clear=self.theme.c['viewport'], fbo=fbo,
                 lights=self.lights if self.stage_lighting else None, loop=self.loop)
            self.gl_error = None
        except Exception as e:      # noqa: BLE001
            self.gl_error = str(e)

    def game_renderer(self):
        """(1.7) the game view's renderer (glgame.GameRenderer on the simple renderer's models and textures)"""
        if getattr(self, '_game', None) is None or self._game.base is not self.renderer:
            from .. import glgame
            self._game = glgame.GameRenderer(self.renderer)
        return self._game

    # ------------------------------------------------------------ rigged collision (moving platforms)
    def col_offset(self, c):
        """(dx, dy) a collision's points are drawn at: a rigged collision's points are relative to its link's start
        (use_start), which follows its part's bone when the animation plays"""
        mv = self.col_move if self.col_move and self.col_move[0] is c else None
        extra = (mv[1], mv[2]) if mv else (0.0, 0.0)
        if not (C.rigged(c) and c.use_start):
            return extra
        off = (float(c.start[0]) + extra[0], float(c.start[1]) + extra[1])
        if True:                                     # (1.12) at every frame, frame 0 too (the bone's pose there)
            part = self._link_part(c)
            if part is not None and self.renderer is not None:
                pm = self.renderer.model(part.name)
                if pm is not None and pm.bones and pm.anim is not None:
                    from .. import events as EV
                    w = pm.bone_matrices(*EV.part_frame(self.ed.doc, part.name, int(self.frame), self.loop))
                    bi = next((k for k, b in enumerate(pm.bones) if c.bone and b.name == c.bone), 0)
                    if w and bi < len(w):
                        rest = FM.bone_worlds(pm.bones)[bi]
                        off = (off[0] + float(w[bi][0, 3] - rest[0, 3]), off[1] + float(w[bi][1, 3] - rest[1, 3]))
        return off

    def _link_part(self, c):
        from .. import stage as ST
        ln = ST.link_name(c.subname)
        doc = self.ed.doc
        return doc.parts.get(ln) or doc.parts.get('dyr_' + ln)

    def game_xform(self, c):
        """(1.4) while the animations play (or at a frame), a collision bound to a part is drawn where the game puts it
        (Sm4shCloneTool 2.5's stage motion: its bone's place, rotation and scale; scene.game_transform): the transform,
        or None (drawn at its start, as saved)"""
        if self.renderer is None:                    # (1.12) at every frame, frame 0 too
            return None
        if self.col_move and self.col_move[0] is c:
            return None
        part = SC.bound_part(self.ed.doc, c)
        if part is None:
            return None
        pm = self.renderer.model(part.name)
        j = SC.game_joint(c)
        if pm is None or not pm.bones or pm.anim is None or j >= len(pm.bones):
            return None
        from .. import events as EV
        w = pm.bone_matrices(*EV.part_frame(self.ed.doc, part.name, int(self.frame), self.loop))
        return SC.game_transform(w[j]) if j < len(w) else None

    def CP(self, c, pts=None):
        pts = c.verts if pts is None else pts
        t = self.game_xform(c)
        if t is not None:
            return self.P(SC.apply_2d(t, [(float(v[0]), float(v[1])) for v in pts]))
        dx, dy = self.col_offset(c)
        return self.P([(v[0] + dx, v[1] + dy) for v in pts])

    # ------------------------------------------------------------ overlay
    def P(self, pts):
        """world (x, y) points on the plane -> [(QPointF, in front)]"""
        a = np.asarray(pts, dtype=np.float64).reshape(-1, 2)
        q, front = self.cam.project(np.c_[a, np.zeros(len(a))], self.width(), self.height())
        return [QPointF(float(x), float(y)) for x, y in q], front

    def _pen(self, key, width, style=Qt.SolidLine):
        pen = QPen(self.theme.color(key), self.theme.line_width(width), style, Qt.RoundCap, Qt.RoundJoin)
        return pen

    LABEL_CAP = 40                  # (1.11) labels drawn at most (the selected / hovered one always)
    LABEL_SAME = 3                  # (1.11) the same text drawn at most so many times (ledge L, ledge R...)

    def _label(self, p, pt, text, key='text', cat=None, force=False):
        """(1.10) cat: the label's kind (boxes, items, collision, gimmicks: its own View > Show toggle); force: the
        selected / hovered object's, drawn with labels off. (1.11) Queued: _flush_labels lays them out without
        overlaps"""
        if not force and not (self.show['labels'] and (cat is None or self.show.get('labels_' + cat, True))):
            return
        q = getattr(self, '_label_q', None)
        if q is None:
            self._draw_label(p, self._label_box(p, pt, text), text, key)
            return
        q.append((0 if force else 1 + len(q), QPointF(pt), text, key, force))

    def _label_box(self, p, pt, text, dx=8.0, dy=0.0):
        r = p.fontMetrics().boundingRect(text)
        return QRectF(pt.x() + dx, pt.y() - r.height() - 4 + dy, r.width() + 8, r.height() + 4)

    def _draw_label(self, p, box, text, key):
        p.setPen(Qt.NoPen)
        p.setBrush(self.theme.color('label_bg'))
        p.drawRoundedRect(box, 3, 3)
        p.setPen(self.theme.color(key))
        p.drawText(box, Qt.AlignCenter, text)

    def _flush_labels(self, p, w, h):
        """(1.11) the queued labels laid out so the view stays readable: the selected / hovered object's first, then
        in drawing order; a label that would overlap one already placed tries below / left of its point, else isn't
        drawn; off-screen ones aren't; the same text at most LABEL_SAME times; at most LABEL_CAP in all. The numbers
        are kept for the tests (label_stats)"""
        q, self._label_q = self._label_q or [], None
        placed, same = [], {}
        stats = {'queued': len(q), 'drawn': 0, 'skipped_overlap': 0, 'skipped_same': 0, 'skipped_cap': 0,
                 'offscreen': 0}
        screen = QRectF(0, 0, w, h)
        for _pri, pt, text, key, force in sorted(q, key=lambda x: x[0]):
            if not force and stats['drawn'] >= self.LABEL_CAP:
                stats['skipped_cap'] += 1
                continue
            if not force and same.get(text, 0) >= self.LABEL_SAME:
                stats['skipped_same'] += 1
                continue
            box = None
            for dx, dy in ((8.0, 0.0), (8.0, 22.0), (-8.0, 0.0), (8.0, -18.0)):
                b = self._label_box(p, pt, text, dx, dy)
                if dx < 0:
                    b.moveRight(pt.x() - 8)
                if not screen.intersects(b):
                    box = 'off'
                    break
                if force or not any(b.intersects(o) for o in placed):
                    box = b
                    break
            if box == 'off':
                stats['offscreen'] += 1
                continue
            if box is None:
                stats['skipped_overlap'] += 1
                continue
            placed.append(box)
            same[text] = same.get(text, 0) + 1
            self._draw_label(p, box, text, key)
            stats['drawn'] += 1
        stats['boxes'] = [(b.x(), b.y(), b.width(), b.height()) for b in placed]
        self.label_stats = stats

    def paint_overlay(self, p, w, h):
        lv = self.ed.doc.lvd
        sel = self.ed.sel
        th = self.theme
        self.multi = set(self.ed.multi)
        self._label_q = []                         # (1.11) labels laid out at the end (_flush_labels)
        self._paint_grid(p, w, h)
        if self.show['boxes']:
            for kind, items, key, style, label in (('blast', lv.blast, 'blast', Qt.DashDotLine, 'Blast zone'),
                                                   ('camera', lv.camera, 'camera', Qt.DashLine, 'Camera')):
                for k, b in enumerate(items):
                    if not self._shown('%s:%d' % (kind, k)) or self.group_off(kind):
                        continue
                    pts, front = self.P([(b.left, b.top), (b.right, b.top), (b.right, b.bottom), (b.left, b.bottom)])
                    if not front.all():
                        continue
                    on = sel == (kind, k) or '%s:%d' % (kind, k) in self.multi
                    p.setPen(self._pen('select' if on else key, 3 if on else 1.5, style))
                    p.setBrush(Qt.NoBrush)
                    p.drawPolygon(QPolygonF(pts))
                    self._label(p, pts[0], label, key, 'boxes', on or self._hovered((kind, k)))
        if self.show['items'] and not self.group_off('items'):
            for k, it in enumerate(lv.items):
                if not self._shown('item:%d' % k):
                    continue
                for s, sec in enumerate(it.sections):
                    pts, front = self.P(sec.points)
                    if len(pts) < 2 or not front.all():
                        continue
                    on = sel is not None and sel[0] == 'item' and sel[1] == k or 'item:%d' % k in self.multi
                    p.setPen(self._pen('select' if on else 'item', 2, Qt.DotLine))
                    p.drawPolyline(QPolygonF(pts))
                    for q in pts:
                        p.setBrush(self.theme.color('item'))
                        p.drawRect(QRectF(q.x() - 3, q.y() - 3, 6, 6))
                    if s == 0:
                        self._label(p, pts[0], 'Items', 'item', 'items', on or self._hovered(('item', k)))
        if self.show.get('gimmicks', True):
            self._paint_gimmicks(p, lv, sel)
            self._paint_hazard_view(p)
        if self.show['collision']:
            for ci, c in enumerate(lv.collisions):
                if self._col_shown(c):
                    self._paint_collision(p, ci, c, sel)
        if self.show['points']:
            for kind, items, key in (('spawn', lv.spawns, 'spawn'), ('respawn', lv.respawns, 'respawn')):
                off = self.group_off(kind + 's')
                for k, pt in enumerate(items):
                    if not self._shown('%s:%d' % (kind, k)):
                        continue
                    if off and self.ed.sel != (kind, k):     # (1.12) a hidden group's selected one still shows
                        continue
                    (q,), front = self.P([(pt.x, pt.y)])
                    if not front.all():
                        continue
                    on = sel == (kind, k) or '%s:%d' % (kind, k) in self.multi
                    r = 9 * th.scale
                    p.setPen(self._pen('select' if on else key, 3 if on else 2))
                    p.setBrush(self.theme.color('label_bg'))
                    if kind == 'spawn':
                        p.drawEllipse(q, r, r)
                    else:
                        p.drawPolygon(QPolygonF([QPointF(q.x(), q.y() - r), QPointF(q.x() + r, q.y()),
                                                 QPointF(q.x(), q.y() + r), QPointF(q.x() - r, q.y())]))
                    p.setPen(self.theme.color(key))
                    txt = ('%d' if kind == 'spawn' else 'R%d') % (k + 1)
                    f = p.font()
                    f.setBold(True)
                    p.setFont(f)
                    p.drawText(QRectF(q.x() - 2 * r, q.y() - r, 4 * r, 2 * r), Qt.AlignCenter, txt)
                    f.setBold(False)
                    p.setFont(f)
        # the chain being drawn
        if self.mode == 'draw' and (self.draw_pts or self.cursor):
            pts = list(self.draw_pts) + ([self.cursor] if self.cursor else [])
            qs, _ = self.P(pts)
            key = 'soft' if self.draw_kind == 'drop' else 'draw'
            p.setPen(self._pen(key, 3, Qt.DashLine))
            if len(qs) >= 2:
                p.drawPolyline(QPolygonF(qs))
            p.setBrush(self.theme.color(key))
            for q in qs:
                p.drawEllipse(q, 4, 4)
            if self.draw_pts:
                self._label(p, qs[0], 'start (click it to close the outline)', key)
        self._flush_labels(p, w, h)
        if self.mode == 'models':
            self._paint_gizmo(p)
        self._paint_hud(p, w, h)

    def grid_lines(self):
        """(1.3) what the grid draws now (grid.lines), or None when it is off"""
        g = self.grid
        if not g or not g.get('show'):
            return None
        return GR.lines(self.cam, self.width(), self.height(), g['step'], g['major'],
                        min_px=GR.MIN_PX * self.theme.scale)

    def _paint_grid(self, p, w, h):
        """the grid on the z = 0 plane, before (under) everything else of the overlay: thin minor lines, brighter
        major lines, the x = 0 / y = 0 axes brighter and thicker still; in 3D fading with the distance"""
        g = self.grid_lines()
        self._grid_drawn = g
        if g is None or not len(g['segs']):
            return
        segs = g['segs']
        q, front = self.cam.project(segs.reshape(-1, 3), w, h)
        q = q.reshape(-1, 2, 2)
        front = front.reshape(-1, 2)
        th = self.theme
        widths = (0.8, 1.4, 2.0)
        strength = (0.75, 1.0, 1.0)
        p.save()
        p.setRenderHint(QPainter.Antialiasing, False)
        for kind_ in (0, 1, 2):
            col = QColor(th.color('grid_major' if kind_ else 'grid'))
            for i in np.nonzero((g['kind'] == kind_) & front.all(1))[0]:
                a = float(g['alpha'][i])
                if a <= 0.02:
                    continue
                c = QColor(col)
                c.setAlphaF(min(1.0, c.alphaF() * a * strength[kind_]))
                p.setPen(QPen(c, th.line_width(widths[kind_]), Qt.SolidLine, Qt.FlatCap))
                (x0, y0), (x1, y1) = q[i]
                p.drawLine(QPointF(x0, y0), QPointF(x1, y1))
        p.restore()

    def _paint_collision(self, p, ci, c, sel):
        n = C.line_count(c)
        if n == 0:
            return
        pts, front = self.CP(c)
        off = self.col_offset(c)
        drop = C.drop_through(c)
        in_multi = 'col:' + c.name in self.multi
        col_sel = sel is not None and sel[0] in ('collision', 'line', 'vertex') and sel[1] == ci or in_multi
        gh = GRP.hidden(self.ed.doc)
        for i in range(n):
            if not (front[i] and front[i + 1]) or GRP.line_group(c, i) in gh:     # (1.10) a hidden line kind
                continue
            t = 'soft' if drop else C.line_type(c.normals[i]) if i < len(c.normals) else 'floor'
            style = {'floor': Qt.SolidLine, 'soft': Qt.DashLine, 'wall': Qt.DashDotLine, 'ceiling': Qt.DotLine}[t]
            on = sel == ('line', ci, i) or sel == ('collision', ci) or in_multi
            if on:
                p.setPen(self._pen('select', 7))
                p.drawLine(pts[i], pts[i + 1])
            p.setPen(self._pen(t, 3.5 if col_sel else 2.5, style))
            p.drawLine(pts[i], pts[i + 1])
            if drop:                          # little arrows down through a drop-through platform
                a, b = pts[i], pts[i + 1]
                L = math.hypot(b.x() - a.x(), b.y() - a.y())
                k = max(1, int(L / 40))
                p.setPen(self._pen('soft', 1.5))
                for j in range(k):
                    t_ = (j + 0.5) / k
                    m = QPointF(a.x() + (b.x() - a.x()) * t_, a.y() + (b.y() - a.y()) * t_)
                    p.drawLine(m, QPointF(m.x(), m.y() + 8))
                    p.drawLine(QPointF(m.x() - 3, m.y() + 5), QPointF(m.x(), m.y() + 8))
                    p.drawLine(QPointF(m.x() + 3, m.y() + 5), QPointF(m.x(), m.y() + 8))
            if self.show['normals'] and i < len(c.normals):
                mid = ((c.verts[i][0] + c.verts[i + 1][0]) / 2 + off[0], (c.verts[i][1] + c.verts[i + 1][1]) / 2 + off[1])
                nv = c.normals[i]
                (m0, m1), fr = self.P([mid, (mid[0] + nv[0], mid[1] + nv[1])])
                d = (m1.x() - m0.x(), m1.y() - m0.y())
                ln = math.hypot(*d) or 1
                tip = QPointF(m0.x() + d[0] / ln * 14, m0.y() + d[1] / ln * 14)
                p.setPen(self._pen('normal', 1.5))
                p.drawLine(m0, tip)
                ang = math.atan2(d[1], d[0])
                for s in (-1, 1):
                    p.drawLine(tip, QPointF(tip.x() - 5 * math.cos(ang + s * 0.5), tip.y() - 5 * math.sin(ang + s * 0.5)))
        # vertices: square handles (the selected collision's bigger); (1.10) not those of hidden line kinds only
        p.setPen(self._pen('vertex', 1))
        for vi, q in enumerate(pts):
            if not front[vi] or not self._vertex_shown(c, vi, gh):
                continue
            on = sel == ('vertex', ci, vi)
            r = (5 if on else 3.5 if col_sel else 2.5) * self.theme.scale
            p.setBrush(self.theme.color('select' if on else 'vertex'))
            p.drawRect(QRectF(q.x() - r, q.y() - r, 2 * r, 2 * r))
        # ledges: a hook with L / R
        for cl in (c.cliffs if 'ledges' not in gh else ()):
            (q,), fr = self.P([(cl.x + off[0], cl.y + off[1])])
            if not fr.all():
                continue
            side = 'L' if cl.angle < 0 else 'R'
            s = -1 if side == 'L' else 1
            p.setPen(self._pen('ledge', 2.5))
            path = QPainterPath(QPointF(q.x(), q.y()))
            path.lineTo(q.x() + 10 * s, q.y())
            path.lineTo(q.x() + 10 * s, q.y() + 10)
            path.lineTo(q.x() + 5 * s, q.y() + 10)
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)
            self._label(p, QPointF(q.x() + (14 * s if s > 0 else -40), q.y() + 4), 'ledge %s' % side, 'ledge',
                        'collision', col_sel)
        hov = self.hover is not None and self.hover[0] in ('line', 'vertex', 'collision') and self.hover[1] == ci
        if (col_sel or hov) and pts:
            self._label(p, pts[0], '%s%s' % (c.name, ' (drop-through)' if drop else ''), 'select', 'collision', True)

    def _vertex_shown(self, c, vi, gh):
        """(1.10) a vertex is drawn / picked when a line of a shown kind ends at it"""
        if not gh:
            return True
        n = C.line_count(c)
        return any(GRP.line_group(c, i) not in gh for i in (vi - 1, vi) if 0 <= i < n)

    def _hovered(self, sel):
        h = self.hover
        return h is not None and tuple(h[:len(sel)]) == tuple(sel)

    def _paint_hud(self, p, w, h):
        th = self.theme
        lines = ['%s view' % ('Side' if self.cam.side else '3D'),
                 {'select': 'Select: click to pick, drag to move',
                  'draw': 'Draw %s: click to add points, Enter to finish, Esc to cancel'
                          % ('drop-through platform' if self.draw_kind == 'drop' else 'solid collision'),
                  'move': 'Move: drag a part (Shift: in depth) or a collision line',
                  'models': 'Models: click a model, drag its gizmo (arrows: X / Y / Z, square: XY, ring: turn, '
                            'box: scale)',
                  'place': 'Place: click where %s go%s (Esc: cancel)' % (getattr(self, 'place_what', 'they'),
                                                                        ' (snapped)' if self.ed and self.ed.snap
                                                                        else '')}[self.mode]]
        gd = getattr(self, '_grid_drawn', None)
        if gd is not None:
            lines.append(GR.describe(gd))
        if self.playing or self.frame:
            lines.append('frame %d of %d%s' % (int(self.frame), self.length, '  (playing, %gx)' % self.speed
                                               if self.playing else ''))
        p.setPen(Qt.NoPen)
        fm = p.fontMetrics()
        y = 8
        for t in lines:
            r = fm.boundingRect(t)
            p.setBrush(th.color('label_bg'))
            p.drawRoundedRect(QRectF(8, y, r.width() + 12, r.height() + 6), 4, 4)
            p.setPen(th.color('text'))
            p.drawText(QRectF(14, y + 1, r.width() + 4, r.height() + 4), Qt.AlignLeft | Qt.AlignVCenter, t)
            p.setPen(Qt.NoPen)
            y += r.height() + 10
        # legend (shapes and patterns, not only colours)
        if self.show['collision'] and self.show['labels']:
            items = [('floor', Qt.SolidLine, 'floor'), ('wall', Qt.DashDotLine, 'wall'),
                     ('ceiling', Qt.DotLine, 'ceiling'), ('soft', Qt.DashLine, 'drop-through')]
            x = w - 130 * th.scale
            y = 8
            p.setBrush(th.color('label_bg'))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(x - 8, y, 126 * th.scale, (len(items) * 18 + 8) * th.scale), 4, 4)
            for key, style, text in items:
                y += 18 * th.scale
                p.setPen(self._pen(key, 2.5, style))
                p.drawLine(QPointF(x, y - 5), QPointF(x + 34 * th.scale, y - 5))
                p.setPen(th.color('text'))
                p.drawText(QPointF(x + 42 * th.scale, y), text)

    # ------------------------------------------------------------ (1.11) the models' gizmo
    GIZMO_PX = 70.0

    def gizmo_center(self):
        """the selected part's middle as drawn now (world x, y, z), or None"""
        sel = self.ed.sel if self.ed else None
        if not sel or sel[0] != 'part' or self.renderer is None:
            return None
        pm = self.renderer.model(sel[1])
        if pm is None:
            return None
        key = (sel[1], int(self.frame), id(pm))
        if getattr(self, '_gz_key', None) != key:
            lo, hi = pm.bounds(int(self.frame))
            c = (lo + hi) / 2 if np.isfinite(lo).all() else np.zeros(3)
            self._gz_key, self._gz_c = key, (float(c[0]), float(c[1]), float(c[2]))
        return self._gz_c

    def _proj3(self, pts):
        a = np.asarray(pts, dtype=np.float64).reshape(-1, 3)
        q, front = self.cam.project(a, self.width(), self.height())
        return [QPointF(float(x), float(y)) for x, y in q], front

    def gizmo_handles(self):
        """{handle: screen points}: 'x' / 'y' / 'z' an arrow (centre, tip), 'xy' a square, 'rot' a ring, 'scale' a box;
        their world length (GIZMO_PX on the screen)"""
        c = self.gizmo_center()
        if c is None:
            return {}, 0.0
        (q0, q1), front = self._proj3([c, (c[0] + 1.0, c[1], c[2])])
        if not front.all():
            return {}, 0.0
        per = max(1e-6, math.hypot(q1.x() - q0.x(), q1.y() - q0.y()))
        L = self.GIZMO_PX / per
        pts = {'x': (c[0] + L, c[1], c[2]), 'y': (c[0], c[1] + L, c[2]), 'z': (c[0], c[1], c[2] + L)}
        out = {}
        for k, t in pts.items():
            (a, b), fr = self._proj3([c, t])
            if fr.all() and math.hypot(b.x() - a.x(), b.y() - a.y()) > 12:
                out[k] = (a, b)
        s = L * 0.3
        (sq,), _f = self._proj3([(c[0] + s, c[1] + s, c[2])])
        out['xy'] = (q0, sq)
        out['rot'] = (q0, self.GIZMO_PX * 1.25)
        (bx,), _f = self._proj3([(c[0] - L * 0.7, c[1] - L * 0.7, c[2])])
        out['scale'] = (q0, bx)
        return out, L

    def gizmo_hit(self, x, y):
        sel = self.ed.sel if self.ed else None
        if not sel or sel[0] != 'part':
            return None
        hs, _L = self.gizmo_handles()
        best = None
        for k in ('x', 'y', 'z', 'scale', 'xy'):
            if k not in hs:
                continue
            t = hs[k][1]
            d = math.hypot(t.x() - x, t.y() - y)
            if d < 11 and (best is None or d < best[0]):
                best = (d, k)
        if best is not None:
            return best[1]
        c, r = hs.get('rot', (None, 0))
        if c is not None and abs(math.hypot(x - c.x(), y - c.y()) - r) < 6:
            return 'rot'
        return None

    def gizmo_matrix(self, d, wp, x, y):
        """the transform the drag d gives: a move along an axis / the XY plane (snapped), a turn about z, a scale"""
        g, start, (sx, sy), c = d[1], d[3], d[4], d[5] or (0.0, 0.0, 0.0)
        ed = self.ed
        m = np.eye(4)
        if g in ('x', 'y', 'xy'):
            tx, ty = wp[0] - start[0], wp[1] - start[1]
            if ed.snap:
                tx, ty = round(tx / ed.snap) * ed.snap, round(ty / ed.snap) * ed.snap
            m[0, 3] = tx if g in ('x', 'xy') else 0.0
            m[1, 3] = ty if g in ('y', 'xy') else 0.0
        elif g == 'z':
            hs, L = self.gizmo_handles()
            a, b = hs['z'] if 'z' in hs else (QPointF(0, 0), QPointF(0, -1))
            ax, ay = b.x() - a.x(), b.y() - a.y()
            n = math.hypot(ax, ay) or 1.0
            tz = ((x - sx) * ax + (y - sy) * ay) / n * (L / self.GIZMO_PX)
            if ed.snap:
                tz = round(tz / ed.snap) * ed.snap
            m[2, 3] = tz
        else:
            (q0,), _f = self._proj3([c])
            if g == 'rot':
                a0 = math.atan2(-(sy - q0.y()), sx - q0.x())
                a1 = math.atan2(-(y - q0.y()), x - q0.x())
                ang = math.degrees(a1 - a0)
                if ed.snap:
                    ang = round(ang / 5.0) * 5.0
                r = math.radians(ang)
                k = np.eye(4)
                k[0, 0], k[0, 1], k[1, 0], k[1, 1] = math.cos(r), -math.sin(r), math.sin(r), math.cos(r)
            else:
                d0 = math.hypot(sx - q0.x(), sy - q0.y()) or 1.0
                f = max(0.05, math.hypot(x - q0.x(), y - q0.y()) / d0)
                if ed.snap:
                    f = max(0.05, round(f / 0.05) * 0.05)
                k = np.diag([f, f, f, 1.0])
            t, ti = np.eye(4), np.eye(4)
            t[:3, 3] = c
            ti[:3, 3] = [-v for v in c]
            m = t @ k @ ti
        return m

    def _paint_gizmo(self, p):
        hs, _L = self.gizmo_handles()
        if not hs:
            return
        cols = {'x': QColor(230, 70, 70), 'y': QColor(80, 200, 90), 'z': QColor(80, 140, 240)}
        for k in ('x', 'y', 'z'):
            if k not in hs:
                continue
            a, b = hs[k]
            p.setPen(QPen(cols[k], 3 * self.theme.scale))
            p.drawLine(a, b)
            p.setBrush(cols[k])
            p.drawEllipse(b, 6 * self.theme.scale, 6 * self.theme.scale)
        a, sq = hs['xy']
        p.setPen(QPen(QColor(240, 200, 60), 2))
        c = QColor(240, 200, 60)
        c.setAlpha(80)
        p.setBrush(c)
        p.drawRect(QRectF(min(a.x(), sq.x()), min(a.y(), sq.y()), abs(sq.x() - a.x()), abs(sq.y() - a.y())))
        q0, r = hs['rot']
        p.setPen(QPen(QColor(200, 200, 200), 2, Qt.DashLine))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(q0, r, r)
        _a, bx = hs['scale']
        p.setPen(QPen(QColor(220, 220, 220), 2))
        p.setBrush(QColor(220, 220, 220))
        p.drawRect(QRectF(bx.x() - 5, bx.y() - 5, 10, 10))

    def _paint_hazard_view(self, p):
        """(1.11) the hazards' hit / hurt shapes and paths from the stage's code (hazardview.py), each kind its group"""
        from .. import hazardview as HV
        try:
            its = HV.items(self.ed.doc, int(self.frame))
        except Exception as e:      # noqa: BLE001
            self.hazard_error = str(e)
            return
        self.hazard_drawn = 0
        for it in its:
            if self.group_off(it['group']) or self.ed.doc.scene.hidden('part:' + it['owner']):
                continue
            qs, front = self.P(it['pts'])
            if not front.all() or len(qs) < 2:
                continue
            k = it['kind']
            key = {'hurt': 'blast', 'catch': 'live'}.get(k, 'gimmick')
            if it['closed']:
                c = QColor(self.theme.color(key))
                c.setAlpha(55)
                p.setPen(self._pen(key, 1.5, Qt.SolidLine))
                p.setBrush(c)
                p.drawPolygon(QPolygonF(qs))
            else:
                p.setPen(self._pen(key, 1.5, Qt.DotLine if k == 'path' else Qt.SolidLine))
                p.setBrush(Qt.NoBrush)
                p.drawPolyline(QPolygonF(qs))
                heads = [(qs[-2], qs[-1])] + ([(qs[1], qs[0])] if k == 'both' else [])
                if k == 'path' and len(qs) > 8:
                    m = len(qs) // 2
                    heads = [(qs[m - 1], qs[m])]
                for a, b in heads:
                    ang = math.atan2(b.y() - a.y(), b.x() - a.x())
                    hd = 9 * self.theme.scale
                    p.drawLine(b, QPointF(b.x() - hd * math.cos(ang - 0.5), b.y() - hd * math.sin(ang - 0.5)))
                    p.drawLine(b, QPointF(b.x() - hd * math.cos(ang + 0.5), b.y() - hd * math.sin(ang + 0.5)))
            self.hazard_drawn += 1
            if it['label']:
                self._label(p, qs[0], it['label'], key, 'gimmicks')

    def _paint_gimmicks(self, p, lv, sel):
        """(1.6) damage shapes (spheres / capsules), general shapes (rectangles, circles, paths, points), general points
        (the Final Smash points in the 'live' colour: the generic stage reads them; the others in the gimmick colour,
        dashed: only a stage's own code reads them)"""
        th = self.theme
        for k in SC.GIMMICK_KINDS:
            for i, e in enumerate(SC._items(self.ed.doc, k)):
                nid = '%s:%d' % (k, i)
                if not self._shown(nid) or GM.settings_point(k, e):     # (1.7) values, not a place: not drawn
                    continue
                if self.group_off(GRP.gimmick_group(k, e)) and self.ed.sel != (k, i):   # (1.10) its group hidden
                    continue
                pts, closed = GM.outline(k, e)
                qs, front = self.P(pts)
                if not front.all():
                    continue
                on = (sel is not None and sel[0] == k and sel[1] == i) or nid in self.multi
                key = 'live' if GM.live(k, e) else 'gimmick'
                p.setPen(self._pen('select' if on else key, 3 if on else 1.5,
                                   Qt.SolidLine if key == 'live' else Qt.DashLine))
                if len(qs) == 1:
                    q = qs[0]
                    r = 7 * th.scale
                    p.setBrush(self.theme.color('label_bg'))
                    p.drawPolygon(QPolygonF([QPointF(q.x(), q.y() - r), QPointF(q.x() + r * 0.8, q.y() + r * 0.6),
                                             QPointF(q.x() - r * 0.8, q.y() + r * 0.6)]))
                elif closed:
                    c = QColor(self.theme.color('select' if on else key))
                    c.setAlpha(40)
                    p.setBrush(c)
                    p.drawPolygon(QPolygonF(qs))
                else:
                    p.setBrush(Qt.NoBrush)
                    p.drawPolyline(QPolygonF(qs))
                hz = GM.hazard(k, e)                             # (1.7) what it is in game, drawn inside it
                if hz in ('ladder', 'spring', 'water'):
                    l, r, b, t = e.shape.v
                    if hz == 'ladder':
                        lines = [((l + (r - l) * 0.2, b), (l + (r - l) * 0.2, t)), ((r - (r - l) * 0.2, b),
                                                                                     (r - (r - l) * 0.2, t))]
                        y = b + 6.0
                        while y < t:
                            lines.append(((l + (r - l) * 0.2, y), (r - (r - l) * 0.2, y)))
                            y += 8.0
                    elif hz == 'spring':
                        n = 6
                        zz = [(l + (r - l) * (0.5 + (0.3 if j % 2 else -0.3)), b + (t - b) * j / n) for j in range(n + 1)]
                        lines = list(zip(zz[:-1], zz[1:]))
                    else:
                        lines = [((l, b + (t - b) * f), (r, b + (t - b) * f)) for f in (0.9, 0.6, 0.3)]
                    p.setPen(self._pen('select' if on else key, 1.2, Qt.SolidLine))
                    for a0, a1 in lines:
                        q2, f2 = self.P([a0, a1])
                        if f2.all():
                            p.drawLine(q2[0], q2[1])
                    lines = []
                elif hz in GM.HAZARDS_18.values():               # (1.8) the 2.7 hazards: their way / what they do
                    l, r, b, t = e.shape.v
                    cx, cy, w, h = (l + r) / 2, (b + t) / 2, r - l, t - b
                    vals = GM.settings_of(self.ed.doc.lvd, k, e) or {}

                    def arrow(x0, y0, ang, ln):
                        x1, y1 = x0 + ln * math.cos(ang), y0 + ln * math.sin(ang)
                        hd = ln * 0.3
                        return [((x0, y0), (x1, y1)), ((x1, y1), (x1 - hd * math.cos(ang - 0.5), y1 - hd *
                                                                   math.sin(ang - 0.5))),
                                ((x1, y1), (x1 - hd * math.cos(ang + 0.5), y1 - hd * math.sin(ang + 0.5)))]
                    lines = []
                    if hz == 'conveyor':
                        ang = 0.0 if vals.get('speed', 0.5) >= 0 else math.pi
                        n = max(1, int(w // 30))
                        for j in range(n):
                            x0 = l + w * (j + 0.5) / n - 6 * math.cos(ang)
                            lines += arrow(x0, cy, ang, 12.0)
                    elif hz == 'wind':
                        ang = math.radians(vals.get('angle', 0.0)) + (math.pi if vals.get('strength', 1.0) < 0 else 0)
                        ln = min(w, h) * 0.4
                        lines += arrow(cx - ln / 2 * math.cos(ang), cy - ln / 2 * math.sin(ang), ang, ln)
                    elif hz == 'barrel cannon':
                        ang = math.radians(vals.get('angle', 80.0))
                        lines += arrow(cx, cy, ang, max(w, h) * 0.9)
                    elif hz == 'breaking platform':
                        zz = [(l + w * j / 6, cy + (h * 0.3 if j % 2 else -h * 0.3)) for j in range(7)]
                        lines += list(zip(zz[:-1], zz[1:]))
                    else:
                        lines += arrow(cx, t + 2, -math.pi / 2, max(8.0, h + 4))
                    p.setPen(self._pen('select' if on else key, 1.2, Qt.SolidLine))
                    for a0, a1 in lines:
                        q2, f2 = self.P([a0, a1])
                        if f2.all():
                            p.drawLine(q2[0], q2[1])
                if hz == GM.TORNADO_PATH and GM.tag_code(e)[0] == 'TWA':     # (1.10) its path: start -> end, and
                    seg = [s for s in GM.tornado_segments(self.ed.doc.lvd) if s[1] is e]   # its catch area there
                    if seg:
                        a, b = seg[0][1], seg[0][2]
                        ang = math.atan2(b.y - a.y, b.x - a.x)
                        hd = 8.0
                        lines = [((a.x, a.y), (b.x, b.y)), ((b.x, b.y), (b.x - hd * math.cos(ang - 0.5),
                                                                        b.y - hd * math.sin(ang - 0.5))),
                                 ((b.x, b.y), (b.x - hd * math.cos(ang + 0.5), b.y - hd * math.sin(ang + 0.5)))]
                        tri = GM.tornado_area(self.ed.doc.lvd, a.x, a.y)
                        lines += list(zip(tri, tri[1:] + tri[:1]))
                        p.setPen(self._pen('select' if on else key, 1.2, Qt.SolidLine))
                        for a0, a1 in lines:
                            q2, f2 = self.P([a0, a1])
                            if f2.all():
                                p.drawLine(q2[0], q2[1])
                if on:
                    p.setBrush(self.theme.color('select'))
                    hq, hf = self.P([xy for _h, xy in GM.handles(k, e)])
                    for q, f in zip(hq, hf):
                        if f:
                            p.drawRect(QRectF(q.x() - 3.5, q.y() - 3.5, 7, 7))
                self._label(p, qs[0], GM.label(k, e), key, 'gimmicks', on or self._hovered((k, i)))

    # ------------------------------------------------------------ hit testing
    def hit(self, x, y):
        """the overlay item under pixel (x, y): a selection tuple or None"""
        if self.ed is None or self.ed.doc is None:
            return None
        lv = self.ed.doc.lvd
        best = None
        bd = PICK_PX * self.theme.scale

        def consider(sel, d):
            nonlocal best, bd
            if d < bd:
                best, bd = sel, d
        m = QPointF(x, y)
        if self.show['points']:
            for kind, items in (('spawn', lv.spawns), ('respawn', lv.respawns)):
                if self.group_off(kind + 's'):
                    continue
                for k, pt in enumerate(items):
                    if not self._shown('%s:%d' % (kind, k), True):
                        continue
                    (q,), fr = self.P([(pt.x, pt.y)])
                    if fr.all():
                        consider((kind, k), math.dist((q.x(), q.y()), (x, y)) - 4)
        gh = GRP.hidden(self.ed.doc)
        if self.show['collision']:
            for ci, c in enumerate(lv.collisions):
                if not self._col_shown(c, True):
                    continue
                pts, fr = self.CP(c)
                for vi, q in enumerate(pts):
                    if fr[vi] and self._vertex_shown(c, vi, gh):
                        consider(('vertex', ci, vi), math.dist((q.x(), q.y()), (x, y)) - 3)
            if best is None:
                for ci, c in enumerate(lv.collisions):
                    if not self._col_shown(c, True):
                        continue
                    pts, fr = self.CP(c)
                    for i in range(C.line_count(c)):
                        if fr[i] and fr[i + 1] and GRP.line_group(c, i) not in gh:
                            _q, d, _t = C.nearest_on_segment((x, y), (pts[i].x(), pts[i].y()),
                                                             (pts[i + 1].x(), pts[i + 1].y()))
                            consider(('line', ci, i), d)
        if best is None and self.show['items'] and 'items' not in gh:
            for k, it in enumerate(lv.items):
                if not self._shown('item:%d' % k, True):
                    continue
                for s, sec in enumerate(it.sections):
                    pts, fr = self.P(sec.points)
                    for pi, q in enumerate(pts):
                        if fr[pi]:
                            consider(('item', k, s, pi), math.dist((q.x(), q.y()), (x, y)))
        if best is None and self.show.get('gimmicks', True):           # (1.6) a gimmick's handles, then its inside
            inside = None
            for k in SC.GIMMICK_KINDS:
                for i, e in enumerate(SC._items(self.ed.doc, k)):
                    if not self._shown('%s:%d' % (k, i), True) or GM.settings_point(k, e) or \
                            GRP.gimmick_group(k, e) in gh:
                        continue
                    hq, hf = self.P([xy for _h, xy in GM.handles(k, e)])
                    for (h, _xy), q, f in zip(GM.handles(k, e), hq, hf):
                        if f:
                            consider((k, i, h), math.dist((q.x(), q.y()), (x, y)))
                    pts, closed = GM.outline(k, e)
                    if closed and inside is None:
                        qs, fr = self.P(pts)
                        if fr.all() and QPolygonF(qs).containsPoint(QPointF(x, y), Qt.OddEvenFill):
                            inside = (k, i, 'c')
            if best is None and inside is not None:
                best = inside
        if best is None and self.show['boxes']:
            for kind, items in (('camera', lv.camera), ('blast', lv.blast)):
                for k, b in enumerate(items):
                    if not self._shown('%s:%d' % (kind, k), True) or kind in gh:
                        continue
                    pts, fr = self.P([(b.left, b.top), (b.right, b.top), (b.right, b.bottom), (b.left, b.bottom)])
                    if not fr.all():
                        continue
                    for e, (a, b2) in enumerate(zip(pts, pts[1:] + pts[:1])):
                        _q, d, _t = C.nearest_on_segment((x, y), (a.x(), a.y()), (b2.x(), b2.y()))
                        consider((kind, k, ('top', 'right', 'bottom', 'left')[e]), d)
        del m
        return best

    def pick_part(self, x, y):
        if self.renderer is None or not self.show['models']:
            return None
        self.makeCurrent()
        dpr = self.devicePixelRatioF()
        try:
            visible = {n for n in self.visible_parts() if not self.ed.node_locked('part:' + n)}
            name = self.renderer.pick(self.ed.doc, self.cam, int(self.width() * dpr), int(self.height() * dpr),
                                      x * dpr, y * dpr, int(self.frame), visible, self.show['backgrounds'])
        finally:
            self.doneCurrent()
        return name

    # ------------------------------------------------------------ mouse
    def plane(self, x, y):
        return self.cam.plane_point(x, y, self.width(), self.height())

    def mousePressEvent(self, e):
        self.setFocus()
        x, y = e.position().x(), e.position().y()
        self._last = (x, y)
        if e.button() in (Qt.RightButton, Qt.MiddleButton) or (e.button() == Qt.LeftButton and
                                                                 e.modifiers() & Qt.AltModifier):
            self.drag = ('camera', e.button(), bool(e.modifiers() & Qt.ShiftModifier))
            return
        if e.button() != Qt.LeftButton or self.ed is None or self.ed.doc is None:
            return
        wp = self.plane(x, y)
        if self.mode == 'place':                     # (1.11) click to place: then the picker opens (place_then)
            if wp is None:
                return
            sp = self.ed.snapped(*wp) if self.ed.snap else wp
            fn, self.place_then = getattr(self, 'place_then', None), None
            self.win.set_mode('select')
            if fn is not None:
                fn((float(sp[0]), float(sp[1])))
            return
        if self.mode == 'models':                    # (1.11) select a model, drag its gizmo
            g = self.gizmo_hit(x, y)
            if g is not None and wp is not None:
                self.drag = ('gizmo', g, self.ed.sel[1], wp, (x, y), self.gizmo_center())
                return
            name = self.pick_part(x, y)
            self.ed.select(('part', name) if name else None)
            self.picked.emit()
            if name is not None and wp is not None:   # a drag on the model itself moves it in x / y
                self.drag = ('gizmo', 'xy', name, wp, (x, y), self.gizmo_center())
            return
        if self.mode == 'draw':
            if wp is None:
                return
            sp = self.ed.snapped(*wp)
            if len(self.draw_pts) >= 3 and math.dist(sp, self.draw_pts[0]) < max(1.0, self.ed.snap) * 0.75:
                self.finish_draw(closed=True)
                return
            first = self.P([self.draw_pts[0]])[0][0] if self.draw_pts else None
            if first is not None and len(self.draw_pts) >= 3 and math.dist((first.x(), first.y()), (x, y)) < PICK_PX:
                self.finish_draw(closed=True)
                return
            self.draw_pts.append(sp)
            self.update()
            return
        if self.mode == 'move':
            h = self.hit(x, y)
            if h is not None and h[0] in ('line', 'vertex') and wp is not None:
                c = self.ed.doc.lvd.collisions[h[1]]
                self.ed.select(('collision', h[1]))
                self.picked.emit()
                self.drag = ('colmove', h[1], wp)
                self.col_move = (c, 0.0, 0.0)
                return
            name = self.pick_part(x, y)
            if name is None and self.ed.sel and self.ed.sel[0] == 'part':
                name = self.ed.sel[1]          # dragging beside it moves the selected part
            if name is not None and wp is not None:
                if self.ed.sel != ('part', name):
                    self.ed.select(('part', name))
                    self.picked.emit()
                self.drag = ('part', name, wp, (x, y), bool(e.modifiers() & Qt.ShiftModifier))
            return
        h = self.hit(x, y)
        if e.modifiers() & Qt.ControlModifier:
            # (1.3) Ctrl+click: one more selected (or one less), as in the scene tree
            got = h
            if got is None:
                name = self.pick_part(x, y)
                got = ('part', name) if name else None
            if got is not None:
                if got[0] in ('camera', 'blast', 'item') or got[0] in SC.GIMMICK_KINDS:
                    got = got[:2]
                nid = SC.node_of(self.ed.doc, got)
                have = self.ed.selected_nodes()
                if nid in have:
                    have.remove(nid)
                else:
                    have.append(nid)
                first = SC.sel_of(self.ed.doc, have[0]) if have else None
                self.ed.select(first, have[1:])
                self.picked.emit()
            return
        if h is None:
            name = self.pick_part(x, y)
            self.ed.select(('part', name) if name else None)
            self.picked.emit()
            return
        sel = h if h[0] not in ('camera', 'blast') else h[:2]
        if h[0] == 'item' or h[0] in SC.GIMMICK_KINDS:
            sel = (h[0], h[1])
        self.ed.select(sel)
        self.picked.emit()
        if wp is None:
            return
        if h[0] in ('vertex', 'spawn', 'respawn', 'item', 'line') or h[0] in ('camera', 'blast') or \
                h[0] in SC.GIMMICK_KINDS:
            self.ed.begin()
            self.drag = ('edit', h, wp, wp)

    def mouseMoveEvent(self, e):
        x, y = e.position().x(), e.position().y()
        wp = self.plane(x, y)
        self.cursor = self.ed.snapped(*wp) if (wp and self.ed and self.ed.doc and self.mode == 'draw') else wp
        if wp:
            self.status.emit('x %.2f  y %.2f' % wp)
        d = self.drag
        if d is None:
            if self.mode == 'draw':
                self.update()
            elif self.ed is not None and self.ed.doc is not None:      # (1.10) the hovered object's label
                h = self.hit(x, y)
                if h != self.hover:
                    self.hover = h
                    self.overlay.update()
            return
        lx, ly = self._last
        self._last = (x, y)
        if d[0] == 'camera':
            dx, dy = x - lx, y - ly
            pan = d[1] == Qt.MiddleButton or self.cam.side or d[2]
            if pan:
                self.cam.pan(dx, dy, self.height())
            else:
                self.cam.orbit(dx, dy)
            self.update()
            return
        if wp is None:
            return
        if d[0] == 'edit':
            h, start, prev = d[1], d[2], d[3]
            self._drag_edit(h, start, wp, prev)
            self.drag = ('edit', h, start, wp)
            self.ed.changed('drag')
            return
        if d[0] == 'colmove':
            dx, dy = wp[0] - d[2][0], wp[1] - d[2][1]
            if self.ed.snap:
                dx, dy = round(dx / self.ed.snap) * self.ed.snap, round(dy / self.ed.snap) * self.ed.snap
            self.col_move = (self.col_move[0], dx, dy)
            self.update()
            return
        if d[0] == 'gizmo':
            self.preview = {d[2]: self.gizmo_matrix(d, wp, x, y)}
            self.update()
            return
        if d[0] == 'part':
            name, start, (sx, sy), depth = d[1], d[2], d[3], d[4]
            m = np.eye(4)
            if depth:
                m[2, 3] = (y - sy) * 0.5 * (self.cam.dist / 300.0 if not self.cam.side else 1)
            else:
                tx, ty = self.ed.snapped(wp[0] - start[0], wp[1] - start[1]) if self.ed.snap else (wp[0] - start[0],
                                                                                                    wp[1] - start[1])
                m[0, 3], m[1, 3] = tx, ty
            self.preview = {name: m}
            self.update()

    def _drag_edit(self, h, start, wp, prev):
        ed = self.ed
        lv = ed.doc.lvd
        k = h[0]
        if k == 'vertex':
            c = lv.collisions[h[1]]
            dx, dy = self.col_offset(c)
            sx, sy = ed.snapped(wp[0] - dx, wp[1] - dy, exclude=(h[1], h[2]))
            C.move_vertex(c, h[2], sx, sy)
        elif k == 'line':
            c = lv.collisions[h[1]]
            dx, dy = wp[0] - prev[0], wp[1] - prev[1]
            for vi in (h[2], h[2] + 1):
                v = c.verts[vi]
                C.move_vertex(c, vi, v[0] + dx, v[1] + dy)
        elif k in ('spawn', 'respawn'):
            pt = ed.items(k)[h[1]]
            sx, sy = ed.snapped(*wp) if not ed.snap_vertices else (round(wp[0] / ed.snap) * ed.snap if ed.snap else wp[0],
                                                                    round(wp[1] / ed.snap) * ed.snap if ed.snap else wp[1])
            pt.x, pt.y = sx, sy
            pt.start = [sx, sy, pt.start[2] if len(pt.start) > 2 else 0.0]
        elif k == 'item':
            sec = lv.items[h[1]].sections[h[2]]
            sec.points[h[3]] = list(ed.snapped(*wp))
        elif k in SC.GIMMICK_KINDS:                                    # (1.6)
            e = ed.items(k)[h[1]]
            if h[2] == 'c':
                GM.move(k, e, wp[0] - prev[0], wp[1] - prev[1])
            else:
                GM.drag(k, e, h[2], *ed.snapped(*wp))
        elif k in ('camera', 'blast'):
            b = ed.items(k)[h[1]]
            side_ = h[2]
            v = round(wp[0 if side_ in ('left', 'right') else 1] / max(ed.snap, 0.01)) * ed.snap if ed.snap else \
                wp[0 if side_ in ('left', 'right') else 1]
            setattr(b, side_, float(v))

    def mouseReleaseEvent(self, e):
        d = self.drag
        self.drag = None
        if d is None:
            return
        if d[0] == 'edit':
            moved = math.dist(d[2], d[3]) > 1e-9
            if moved:
                self.ed.commit({'vertex': 'move point', 'line': 'move line', 'spawn': 'move spawn',
                                'respawn': 'move respawn', 'item': 'move item spawner point', 'camera': 'camera box',
                                'blast': 'blast zone', 'dmg': 'move damage shape', 'shape': 'move general shape',
                                'gpt': 'move general point'}.get(d[1][0], 'move'))
            else:
                self.ed.cancel()
        elif d[0] == 'colmove':
            _c, dx, dy = self.col_move
            self.col_move = None
            if abs(dx) > 1e-9 or abs(dy) > 1e-9:
                self.win.run(lambda: self.ed.move_collision(d[1], dx, dy, self.win.move_collision_too()))
        elif d[0] in ('part', 'gizmo') and self.preview:
            name, m = next(iter(self.preview.items()))
            self.preview = {}
            if np.abs(m - np.eye(4)).max() > 1e-9:
                self.win.run(lambda: self.ed.transform_part(name, m, with_collision=self.win.move_collision_too()))
        self.update()

    def mouseDoubleClickEvent(self, e):
        x, y = e.position().x(), e.position().y()
        if self.mode == 'draw':
            if len(self.draw_pts) >= 2:
                self.finish_draw()
            return
        h = self.hit(x, y)
        wp = self.plane(x, y)
        if h and h[0] == 'line' and wp:
            c = self.ed.doc.lvd.collisions[h[1]]
            dx, dy = self.col_offset(c)
            q, _d, _t = C.nearest_on_segment((wp[0] - dx, wp[1] - dy), c.verts[h[2]], c.verts[h[2] + 1])
            self.win.run(lambda: self.ed.insert_vertex(h[1], h[2], *self.ed.snapped(*q)))

    def wheelEvent(self, e):
        steps = e.angleDelta().y() / 120.0
        about = self.plane(e.position().x(), e.position().y())
        self.cam.zoom(steps, np.array([about[0], about[1], 0.0]) if about else None)
        self.update()

    # ------------------------------------------------------------ drawing new collision
    def finish_draw(self, closed=False):
        pts = self.draw_pts
        self.draw_pts = []
        if len(pts) >= 2:
            kind = self.win.default_kind()
            self.win.run(lambda: self.ed.add_collision(pts, closed=closed and len(pts) >= 3,
                                                       drop=self.draw_kind == 'drop', kind=kind))
        self.update()

    def cancel_draw(self):
        self.draw_pts = []
        self.update()

    # ------------------------------------------------------------ keys
    def keyPressEvent(self, e):
        k = e.key()
        mod = e.modifiers()
        if self.mode == 'place' and k == Qt.Key_Escape:        # (1.11) placing cancelled
            self.place_then = None
            self.win.set_mode('select')
            return
        if self.mode == 'draw' and k in (Qt.Key_Return, Qt.Key_Enter):
            self.finish_draw()
        elif self.mode == 'draw' and k == Qt.Key_Escape:
            self.cancel_draw()
        elif self.mode == 'draw' and k == Qt.Key_Backspace and self.draw_pts:
            self.draw_pts.pop()
            self.update()
        elif self.mode == 'draw' and k == Qt.Key_C and len(self.draw_pts) >= 3:
            self.finish_draw(closed=True)
        elif k in (Qt.Key_W, Qt.Key_A, Qt.Key_S, Qt.Key_D) and self.mode != 'draw' and \
                not mod & Qt.ControlModifier:            # (1.12) WASD: nudge the selection, or move the camera
            dx = {Qt.Key_A: -1, Qt.Key_D: 1}.get(k, 0)
            dy = {Qt.Key_W: 1, Qt.Key_S: -1}.get(k, 0)
            mult = 10.0 if mod & Qt.ShiftModifier else 0.1 if mod & Qt.AltModifier else 1.0
            self.win.nudge_selection(dx, dy, mult)
        elif k in (Qt.Key_Q, Qt.Key_E) and self.mode != 'draw' and not mod & Qt.ControlModifier:   # (1.12) turn
            self.win.rotate_selection(1 if k == Qt.Key_Q else -1, bool(mod & Qt.ShiftModifier))
        elif k in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
            dx = {Qt.Key_Left: -1, Qt.Key_Right: 1}.get(k, 0)
            dy = {Qt.Key_Up: -1, Qt.Key_Down: 1}.get(k, 0)
            sel = self.ed.sel if self.ed else None
            if mod & Qt.ControlModifier and sel and sel[0] in ('vertex', 'spawn', 'respawn'):
                step = self.ed.snap or 1.0
                if sel[0] == 'vertex':
                    v = self.ed.doc.lvd.collisions[sel[1]].verts[sel[2]]
                    self.win.run(lambda: self.ed.move_vertex(sel[1], sel[2], v[0] + dx * step, v[1] - dy * step))
                else:
                    pt = self.ed.items(sel[0])[sel[1]]
                    self.win.run(lambda: self.ed.move_point(sel[0], sel[1], pt.x + dx * step, pt.y - dy * step))
            elif self.cam.side or mod & Qt.ShiftModifier:
                self.cam.pan(-dx * 30, -dy * 30, self.height())
            else:
                self.cam.orbit(-dx * 12, -dy * 8)
            self.update()
        elif k in (Qt.Key_Plus, Qt.Key_Equal) and not mod & Qt.ControlModifier:
            self.cam.zoom(1)
            self.update()
        elif k == Qt.Key_Minus and not mod & Qt.ControlModifier:
            self.cam.zoom(-1)
            self.update()
        else:
            super().keyPressEvent(e)

    # ------------------------------------------------------------ animation
    def set_playing(self, on):
        self.playing = on
        if on:
            if not self.loop and self.frame >= self.length - 1:
                self.frame = 0.0
            self.clock.start()
            self.timer.start(16)
        else:
            self.timer.stop()
        self.update()
        if self.frame_changed:
            self.frame_changed(self.frame)

    def _tick(self):
        """the game's 60 frames a second (times the speed), from the real time passed"""
        ms = self.clock.restart()
        self.frame += ms * 60.0 / 1000.0 * self.speed
        if self.frame >= self.length:
            if self.loop:
                self.frame %= self.length
            else:
                self.frame = float(self.length - 1)
                self.set_playing(False)
        self.update()
        if self.frame_changed:
            self.frame_changed(self.frame)

    def seek(self, frame):
        self.frame = float(max(0, min(self.length - 1, int(frame))))
        self.update()
        if self.frame_changed:
            self.frame_changed(self.frame)

    def step(self, n):
        f = int(self.frame) + n
        self.seek(f % self.length if self.loop else f)

    def frame_all(self):
        """the camera on the stage's collision (and its spawns), or its camera box when it has none"""
        if self.ed is None or self.ed.doc is None:
            return
        lv = self.ed.doc.lvd
        # (1.12) the shown collisions where they are drawn, the spawns, inside the camera range (the lvd's camera box:
        # what the game's camera keeps to), so a stage whose collision reaches far (end/ forms, rising stages) frames
        # its play area
        pts = []
        for c in lv.collisions:
            try:
                if self._shown('col:' + c.name):
                    t = self.game_xform(c)
                    vs = [(float(v[0]), float(v[1])) for v in c.verts]
                    if t is not None:
                        vs = SC.apply_2d(t, vs)
                    else:
                        dx, dy = self.col_offset(c)
                        vs = [(x + dx, y + dy) for x, y in vs]
                    pts += vs
            except Exception:       # noqa: BLE001
                pts += [(float(v[0]), float(v[1])) for v in c.verts]
        pts += [(p.x, p.y) for p in lv.spawns]
        if pts and lv.camera:
            b = lv.camera[0]
            inside = [(x, y) for x, y in pts if b.left - 20 <= x <= b.right + 20 and b.bottom - 20 <= y <= b.top + 20]
            pts = inside or pts
        if pts:
            a = np.array(pts, dtype=np.float64)
            lo, hi = a.min(0), a.max(0)
            pad = max(10.0, 0.15 * float((hi - lo).max()))
            lo, hi = np.r_[lo - pad, -30.0], np.r_[hi + pad, 30.0]
        elif lv.camera:
            b = lv.camera[0]
            lo, hi = np.array([b.left, b.bottom, -40.0]), np.array([b.right, b.top, 40.0])
        else:
            lo, hi = np.array([-100.0, -50, -40]), np.array([100.0, 100, 40])
        self.cam.frame(lo, hi)
        self.update()
