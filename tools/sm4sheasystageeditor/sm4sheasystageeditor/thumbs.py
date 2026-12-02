"""(1.17) The Parts palette's pictures: each recent entry's parts drawn once, small, from a little above and to the
side (as the Take parts preview frames a part), by the viewport's own simple renderer in an offscreen OpenGL context,
and kept as PNG files in a folder beside the settings file (`.sm4sheasystageeditor_thumbs`, made on the user's
machine; deleting it only makes them be drawn again). An entry with no model (a gimmick alone) gets a plain drawing of
its rectangle."""
import hashlib
import math
import os

import numpy as np

SIZE = 96
BG = (0.20, 0.21, 0.24)


def cache_dir():
    from . import settings as SE
    d = os.path.join(os.path.dirname(os.path.abspath(SE.path())), '.sm4sheasystageeditor_thumbs')
    os.makedirs(d, exist_ok=True)
    return d


def content_key(entry, parts):
    """the entry's identity and its models' bytes"""
    from . import placing as PL
    h = hashlib.sha1(PL.key(entry).encode())
    for _k, p, m in parts:
        for f in ('model.nud', 'model.nut', 'model.vbn'):
            b = p.files.get(f)
            if b:
                h.update(f.encode() + hashlib.sha1(b).digest())
        h.update(np.asarray(m, np.float64).round(4).tobytes())
    return h.hexdigest()[:24]


def path_for(entry, parts, folder=None):
    return os.path.join(folder or cache_dir(), content_key(entry, parts) + '.png')


_CTX = {}


def _renderer():
    if 'r' not in _CTX:
        import moderngl
        from . import gl as G
        ctx = moderngl.create_standalone_context(require=330)
        _CTX['ctx'], _CTX['r'] = ctx, G.Renderer(ctx)
    return _CTX['ctx'], _CTX['r']


def release():
    ctx, r = _CTX.pop('ctx', None), _CTX.pop('r', None)
    try:
        if r is not None:
            with ctx:
                r.release()
        if ctx is not None:
            ctx.release()
    except Exception:               # noqa: BLE001
        pass


def render(parts, size=SIZE, rects=()):
    """an RGBA image [size, size, 4] of parts [(key, Part, 4x4)] (texture-only parts lend their textures), framed
    to fit; rects: gimmick rectangles drawn when there is no model"""
    from . import gl as G
    models = [(k, p, m) for k, p, m in parts if p.files.get('model.nud')]
    if not models:
        return _plain(size, rects)
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    from . import placing as PL
    for _k, p, m in models:
        a, b = PL.part_bounds(p)
        if not np.isfinite(a).all():
            continue
        c = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])
        q = c @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]
        lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
    if not np.isfinite(lo).all():
        return _plain(size, rects)
    ctx, r = _renderer()
    with ctx:
        cam = G.Camera()
        cam.target = (lo + hi) / 2.0
        cam.yaw, cam.pitch = 25.0, 15.0
        rad = max(1.0, float(np.linalg.norm(hi - lo)) / 2.0)
        cam.dist = rad / max(1e-3, math.sin(math.radians(cam.fov / 2.0))) * 1.05
        fbo = ctx.framebuffer(ctx.renderbuffer((size, size)), ctx.depth_renderbuffer((size, size)))
        try:
            fbo.use()
            ctx.viewport = (0, 0, size, size)
            ctx.clear(*BG, 1.0, depth=1.0)
            r.draw_ghost(parts, cam, size, size, fbo=fbo, tint=(0.0, 0.0, 0.0, 0.0), alpha=1.0)
            img = np.frombuffer(fbo.read(components=4), np.uint8).reshape(size, size, 4)[::-1].copy()
        finally:
            fbo.release()
            r.release_ghost()
    img[..., 3] = 255
    return img


def _plain(size, rects):
    """a drawing of a gimmick's rectangle (no model)"""
    img = np.zeros((size, size, 4), np.uint8)
    img[..., :3] = (np.array(BG) * 255).astype(np.uint8)
    img[..., 3] = 255
    if rects:
        l, r_, b, t = rects[0]
        w, h = max(1e-6, r_ - l), max(1e-6, t - b)
        k = 0.7 * size / max(w, h)
        x0, x1 = int(size / 2 - w * k / 2), int(size / 2 + w * k / 2)
        y0, y1 = int(size / 2 - h * k / 2), int(size / 2 + h * k / 2)
        col = np.array([110, 210, 255, 255], np.uint8)
        for x in range(max(0, x0), min(size, x1 + 1)):
            for y in (y0, y1):
                if 0 <= y < size:
                    img[y, x] = col
        for y in range(max(0, y0), min(size, y1 + 1)):
            for x in (x0, x1):
                if 0 <= x < size:
                    img[y, x] = col
    return img


def thumbnail(entry, parts, rects=(), folder=None, size=SIZE):
    """the entry's picture's file: drawn now unless the cache has it; None when it can't be drawn"""
    p = path_for(entry, parts, folder)
    if os.path.exists(p):
        return p
    try:
        img = render(parts, size, rects)
    except Exception:               # noqa: BLE001  (no OpenGL: the palette shows the name only)
        return None
    from PIL import Image
    tmp = p + '.tmp.png'
    Image.fromarray(img, 'RGBA').save(tmp)
    os.replace(tmp, p)
    return p
