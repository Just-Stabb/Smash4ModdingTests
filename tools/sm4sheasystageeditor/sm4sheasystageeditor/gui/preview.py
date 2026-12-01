"""(1.10) A model part's preview (Take parts from another stage): the part alone, drawn by the viewport's own renderers
(the game view or the simple view, as the window shows the stage) offscreen at its place / pose in game, framed to fit,
turned with the mouse, its animation played, its bound collision drawn over it.

Pictures are drawn on a worker thread with its own OpenGL context (moderngl's standalone one), so the list stays
usable while a part loads; the parts drawn last are kept (their models stay uploaded: CACHE). With
SM4SHEASYSTAGEEDITOR_SYNC set (the tests) everything runs on the calling thread."""
import collections
import math
import os

import numpy as np
from PySide6.QtCore import QObject, QPointF, QSize, Qt, QThread, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

CACHE = 6                     # stages' parts kept drawn (their models uploaded)
FPS = 15


TEX_ONLY = '__textures_of__'


def mini_doc(src, name):
    """a stage with only the part `name` of src (its files: lights, effects). (1.11) The textures its materials name
    that its own model.nut hasn't come from the stage's other parts (a stage can keep its textures in one part's
    .nut: the renderers look a missing id up in every part's textures, as the viewport has them all; without this the
    preview drew such parts with its 'missing' texture): those parts are in as textures only (their model.nut, no
    model: nothing of them drawn)"""
    from .. import formats as FM
    from .. import stage as ST
    d = ST.StageDoc()
    d.folder, d.name, d.form = src.folder, src.name, src.form
    d.files = src.files
    d.lvd = src.lvd
    part = src.parts[name]
    d.parts = {name: part}
    try:
        want = set(FM.nud_texture_ids(part.files['model.nud'])) if part.files.get('model.nud') else set()
        have = set(part.texture_ids())
    except Exception:               # noqa: BLE001
        want, have = set(), set()
    need = want - have
    for n, p in src.parts.items():
        if not need or n == name or not p.files.get('model.nut'):
            continue
        try:
            ids = set(p.texture_ids())
        except Exception:           # noqa: BLE001
            continue
        if ids & need:
            d.parts[TEX_ONLY + n] = ST.Part(TEX_ONLY + n, {'model.nut': p.files['model.nut']})
            need -= ids
    return d


def framing(part):
    """(target, radius, its PartModel): the middle and half the size of the part's drawn bounds (at its place / pose
    in game); fit(radius, aspect) the camera's distance that shows it whole"""
    from .. import render as RD
    pm = RD.PartModel(part)
    lo, hi = pm.bounds(0)
    if not np.all(np.isfinite(lo)):
        return np.array([0.0, 0.0, 0.0]), 50.0, pm
    c = (lo + hi) / 2
    r = max(1.0, float(np.linalg.norm(hi - lo)) / 2)
    return c, r, pm


def fit(r, aspect, fov=30.0):
    """the distance at which a sphere of radius r fills the view (fov vertical, degrees; aspect w / h) with a margin"""
    t = math.tan(math.radians(fov / 2)) * min(1.0, aspect)
    return r / max(1e-3, math.sin(math.atan(t))) * 1.1


class Worker(QObject):
    done = Signal(object)

    def __init__(self):
        super().__init__()
        self.ctx = self.r = self.g = None
        self.docs = collections.OrderedDict()       # (stage key, part) -> (mini doc, lights)
        self.fbo = self.size = None

    def _gl(self):
        if self.ctx is None:
            import moderngl
            from .. import gl as G
            from .. import glgame as GG
            self.ctx = moderngl.create_standalone_context(require=330)
            self.r = G.Renderer(self.ctx)
            self.g = GG.GameRenderer(self.r)

    @Slot(object)
    def render(self, job):
        try:
            self.done.emit(dict(job, image=self._render(job)))
        except Exception as e:          # noqa: BLE001
            self.done.emit(dict(job, error=str(e)))

    def _render(self, job):
        self._gl()
        with self.ctx:                    # its context current (on the window's thread the viewport's may be)
            return self._draw(job)

    def _draw(self, job):
        from .. import gl as G
        from .. import lighting
        key = (job['stage'], job['part'])
        if key in self.docs:
            self.docs.move_to_end(key)
        else:
            d = mini_doc(job['src'], job['part'])
            self.docs[key] = (d, lighting.Lights(d.files))
            while len(self.docs) > CACHE:
                old, _v = self.docs.popitem(last=False)
                ent = self.r.models.pop(old[1], None)
                if ent is not None:
                    for vao, vbo, ibo, _b in ent[2]:
                        vao.release()
                        vbo.release()
                        ibo.release()
        doc, lights = self.docs[key]
        for n in list(self.r.models):                 # only this stage's parts: a name clash across stages
            if n not in doc.parts and (job['stage'], n) not in self.docs:
                self.r.models.pop(n, None)
        if any(k[1] == job['part'] and k != key for k in self.docs):
            self.r.models.pop(job['part'], None)       # another stage's part of the same name: drawn again
        w, h = job['size']
        if self.size != (w, h):
            if self.fbo is not None:
                self.fbo.release()
            self.fbo = self.ctx.framebuffer(self.ctx.renderbuffer((w, h)), self.ctx.depth_renderbuffer((w, h)))
            self.size = (w, h)
        cam = G.Camera()
        cam.target = np.array(job['target'], float)
        cam.yaw, cam.pitch, cam.dist = job['yaw'], job['pitch'], job['dist']
        cam.far_layers = True
        if job['game']:
            self.g.draw(doc, cam, w, h, fbo=self.fbo, frame=job['frame'], lights=lights)
        else:
            self.r.draw(doc, cam, w, h, fbo=self.fbo, frame=job['frame'], lights=lights)
        data = self.fbo.read(components=4)
        img = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1].copy()
        return img, cam.matrix(w, h)

    @Slot()
    def release(self):
        try:
            if self.r is not None and self.ctx is not None:
                with self.ctx:
                    self.r.release()
            if self.ctx is not None:
                self.ctx.release()
        except Exception:               # noqa: BLE001
            pass
        self.ctx = None


class PartPreview(QWidget):
    """the picture, a line saying what is shown, Play (its animation) and Collision (its bound collision)"""
    request = Signal(object)

    def __init__(self, parent=None, game_view=lambda: False):
        super().__init__(parent)
        self.game_view = game_view
        self.setMinimumSize(QSize(180, 180))
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        self.pic = QLabel('Click a part\'s name to see it here')
        self.pic.setAlignment(Qt.AlignCenter)
        self.pic.setWordWrap(True)
        self.pic.setMinimumSize(QSize(160, 140))
        self.pic.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.pic.setAccessibleName('The selected part\'s preview')
        self.pic.setToolTip('Drag to turn it; the wheel zooms')
        self.pic.setObjectName('preview')
        v.addWidget(self.pic, 1)
        self.info = QLabel('')
        self.info.setObjectName('hint')
        self.info.setWordWrap(True)
        v.addWidget(self.info)
        h = QHBoxLayout()
        self.play = QCheckBox('Play')
        self.play.setToolTip('Play its animation (as the game loops it)')
        self.play.toggled.connect(self._play)
        h.addWidget(self.play)
        self.cols = QCheckBox('Collision')
        self.cols.setChecked(True)
        self.cols.setToolTip('Draw the collision bound to it (a moving platform\'s) where the game puts it')
        self.cols.toggled.connect(lambda _c: self._show())
        h.addWidget(self.cols)
        h.addStretch(1)
        v.addLayout(h)
        self.src = self.part = self.stage = None
        self.yaw, self.pitch, self.radius, self.zoom, self.target = 25.0, 15.0, 50.0, 1.0, (0.0, 0.0, 0.0)
        self.frame = 0
        self.frames = 0
        self.last = None              # (part, image, matrix)
        self.pending = None
        self.busy = False
        self.drawn = 0
        self._drag = None
        self.sync = bool(os.environ.get('SM4SHEASYSTAGEEDITOR_SYNC'))
        self.worker = Worker()
        self.thread = None
        if not self.sync:
            self.thread = QThread(self)
            self.worker.moveToThread(self.thread)
            self.thread.start()
        self.request.connect(self.worker.render, Qt.QueuedConnection if not self.sync else Qt.DirectConnection)
        self.worker.done.connect(self._done, Qt.QueuedConnection if not self.sync else Qt.DirectConnection)
        self.timer = QTimer(self)
        self.timer.setInterval(int(1000 / FPS))
        self.timer.timeout.connect(self._tick)
        self.pic.installEventFilter(self)

    def close_worker(self):
        self.timer.stop()
        if self.thread is not None:
            from PySide6.QtCore import QMetaObject
            QMetaObject.invokeMethod(self.worker, 'release', Qt.BlockingQueuedConnection)
            self.thread.quit()
            self.thread.wait(3000)
            self.thread = None
        else:
            self.worker.release()

    # ------------------------------------------------------------ what to show
    def show_part(self, src, stage_key, name):
        """the part `name` of src (a StageDoc), framed to fit"""
        if src is None or name not in src.parts:
            self.src = self.part = None
            self.pic.setPixmap(QPixmap())
            self.pic.setText('Click a part\'s name to see it here')
            self.info.setText('')
            return
        self.src, self.stage, self.part = src, stage_key, name
        p = src.parts[name]
        try:
            target, radius, pm = framing(p)
        except Exception as e:      # noqa: BLE001
            self.info.setText('%s: %s' % (name, e))
            return
        self.target, self.radius, self.zoom = tuple(float(v) for v in target), radius, 1.0
        self.yaw, self.pitch, self.frame = 25.0, 15.0, 0
        self.frames = pm.anim.frames if pm.anim is not None else 0
        self.play.setEnabled(self.frames > 1)
        sp = getattr(p, 'stage_pose', None)
        where = ('where its stage\'s code puts it' if sp else 'at its place and pose in its files')
        self.info.setText('%s (%s%s), %s, %s view' % (name, p.layer, ', animated: %d frames' % self.frames
                                                     if self.frames > 1 else '', where,
                                                     'game' if self.game_view() else 'simple'))
        if not self.last or self.last[0] != name:
            self.pic.setText('Loading %s ...' % name)
        self._ask()

    def _ask(self):
        if self.part is None:
            return
        sz = self.pic.size()
        w, h = max(64, sz.width()), max(64, sz.height())
        job = {'src': self.src, 'stage': self.stage, 'part': self.part, 'size': (w, h), 'target': self.target,
               'yaw': self.yaw, 'pitch': self.pitch, 'dist': fit(self.radius, w / float(h)) * self.zoom,
               'frame': self.frame,
               'game': bool(self.game_view())}
        if self.busy:
            self.pending = job                  # only the last asked is drawn
            return
        self.busy = True
        self.request.emit(job)

    @Slot(object)
    def _done(self, job):
        self.busy = False
        if self.pending is not None:
            nxt, self.pending = self.pending, None
            self.busy = True
            self.request.emit(nxt)
        if job.get('part') != self.part:
            return
        if job.get('error'):
            self.pic.setText('Can\'t draw it: %s' % job['error'])
            return
        img, mvp = job['image']
        self.last = (job['part'], img, mvp, job['frame'])
        self.drawn += 1
        self._show()

    def _show(self):
        if not self.last:
            return
        name, img, mvp, frame = self.last
        h, w = img.shape[:2]
        q = QImage(img.data, w, h, 4 * w, QImage.Format_RGBA8888).copy()
        if self.cols.isChecked() and self.src is not None and name in self.src.parts:
            self._collision(q, mvp, frame)
        self.pic.setPixmap(QPixmap.fromImage(q))

    def _collision(self, q, mvp, frame):
        """the collision bound to the part, where the game puts it at the frame (scene.game_points)"""
        from .. import collision as C
        from .. import scene as SC
        part = self.src.parts[self.part]
        cols = list(self.src.part_collisions(part))
        if not cols:
            return
        p = QPainter(q)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(255, 200, 60), 2))
        w, h = q.width(), q.height()
        for c in cols:
            pts = SC.game_points(c, part, frame) or [(float(v[0]), float(v[1])) for v in c.verts]
            qs = []
            for x, y in pts:
                v = mvp @ np.array([x, y, 0.0, 1.0])
                if v[3] <= 0:
                    qs = []
                    break
                qs.append(QPointF((v[0] / v[3] + 1) * w / 2, (1 - v[1] / v[3]) * h / 2))
            for a, b in zip(qs, qs[1:]):
                p.drawLine(a, b)
        p.end()
        _ = C

    # ------------------------------------------------------------ the mouse, playing
    def eventFilter(self, obj, e):
        from PySide6.QtCore import QEvent
        if obj is self.pic and self.part is not None:
            t = e.type()
            if t == QEvent.MouseButtonPress:
                self._drag = e.position()
                return True
            if t == QEvent.MouseMove and self._drag is not None:
                d = e.position() - self._drag
                self._drag = e.position()
                self.turn(d.x(), d.y())
                return True
            if t == QEvent.MouseButtonRelease:
                self._drag = None
                return True
            if t == QEvent.Wheel:
                self.zoom *= 0.9 if e.angleDelta().y() > 0 else 1.1
                self._ask()
                return True
            if t == QEvent.Resize:
                QTimer.singleShot(0, self._ask)
        return super().eventFilter(obj, e)

    def turn(self, dx, dy):
        self.yaw -= dx * 0.5
        self.pitch = max(-89.0, min(89.0, self.pitch + dy * 0.5))
        self._ask()

    def _play(self, on):
        if on and self.frames > 1:
            self.timer.start()
        else:
            self.timer.stop()

    def _tick(self):
        if self.part is None or self.frames <= 1:
            return
        self.frame = (self.frame + max(1, 60 // FPS)) % max(1, self.frames - 1)
        self._ask()
