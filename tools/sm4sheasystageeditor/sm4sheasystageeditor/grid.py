"""The grid drawn over the stage (1.3): lines on the fighters' plane (z = 0) every `step` game units, a major line every
`major` cells, the lines through x = 0 and y = 0 as axes. What to draw for a camera, without Qt or OpenGL (the viewport
projects and paints it under the collision; the tests check it here).

- The lines cover what the camera sees of the plane (the side view: its whole picture; 3D: where the picture's rays
  meet the plane, at most a few hundred units past the camera's target, the rest faded out).
- Lines closer than MIN_PX pixels at the camera's target (or more than MAX_LINES a direction): the minor lines are
  left out and only every major one drawn (and coarser again by the same factor if still too close). `level` says
  which: the step drawn (every `major`-th line drawn is then a major one).
- 3D: each line's strength fades with its distance from the camera's target (FADE_FROM to 1 of the covered radius),
  so the far grid doesn't turn into a grey wall. The side view doesn't fade.
- Segments are clipped to the part of the plane in front of the camera (3D)."""
import math

import numpy as np

MAX_LINES = 400            # lines a direction, at most
MIN_PX = 7                 # pixels between two lines drawn, at least (at the camera's target)
FADE_FROM = 0.45           # 3D: full strength to 45 % of the radius, none at 100 %


def effective_step(snap, size, linked):
    """the grid's cell: the snapping grid's step when linked to it (and snapping is on), else its own size"""
    if linked and snap and snap > 0:
        return float(snap)
    return float(size) if size and size > 0 else 1.0


def covered(cam, w, h):
    """(x0, x1, y0, y1, centre (x, y), radius) of the plane the grid covers for the camera"""
    if cam.side:
        a = w / max(1, h)
        hw, hh = cam.half_h * a, cam.half_h
        cx, cy = float(cam.target[0]), float(cam.target[1])
        return cx - hw, cx + hw, cy - hh, cy + hh, (cx, cy), math.hypot(hw, hh)
    cx, cy = float(cam.target[0]), float(cam.target[1])
    limit = max(60.0, cam.dist * 2.2)
    pts = []
    for fx in (0.0, 0.25, 0.5, 0.75, 1.0):
        for fy in (0.0, 0.25, 0.5, 0.75, 1.0):
            q = cam.plane_point(fx * w, fy * h, w, h)
            if q is not None:
                pts.append(q)
    r = 0.0
    for x, y in pts:
        r = max(r, math.hypot(x - cx, y - cy))
    if not pts or r > limit:
        r = limit
    r = max(r, 20.0)
    return cx - r, cx + r, cy - r, cy + r, (cx, cy), r


def px_per_unit(cam, w, h):
    """pixels a game unit takes at the camera's target"""
    if cam.side:
        return h / max(1e-9, 2 * cam.half_h)
    return h / max(1e-9, 2 * cam.dist * math.tan(math.radians(cam.fov) / 2))


def lines(cam, w, h, step, major=10, min_px=MIN_PX):
    """{'segs': [n, 2, 3] world points, 'kind': [n] (0 minor, 1 major, 2 axis), 'alpha': [n] strength 0..1,
    'level': the step drawn (step, or a multiple when the minor lines are left out), 'step': step}"""
    step = float(step)
    major = max(2, int(major))
    x0, x1, y0, y1, (cx, cy), rad = covered(cam, w, h)
    level = step
    span = max(x1 - x0, y1 - y0)
    ppu = px_per_unit(cam, w, h)
    while span / level > MAX_LINES or level * ppu < min_px:
        level *= major
    segs, kinds = [], []

    def kind_of(v):
        if abs(v) < level * 1e-6:
            return 2
        k = v / level                     # zoomed out: every major-th line drawn is a major one again
        return 1 if abs(k / major - round(k / major)) < 1e-6 else 0
    for axis in (0, 1):
        lo, hi = (x0, x1) if axis == 0 else (y0, y1)
        olo, ohi = (y0, y1) if axis == 0 else (x0, x1)
        i0, i1 = math.ceil(lo / level), math.floor(hi / level)
        for i in range(i0, i1 + 1):
            v = i * level
            if axis == 0:
                segs.append(((v, olo, 0.0), (v, ohi, 0.0)))
            else:
                segs.append(((olo, v, 0.0), (ohi, v, 0.0)))
            kinds.append(kind_of(v))
    segs = np.array(segs, dtype=np.float64).reshape(-1, 2, 3)
    kinds = np.array(kinds, dtype=np.int32)
    if cam.side or not len(segs):
        alpha = np.ones(len(segs))
    else:
        segs, kinds = _clip_front(cam, segs, kinds)
        # a line's strength: by its nearest point to the centre (a long line through the middle stays strong there)
        d = _seg_dist(segs[:, 0, :2], segs[:, 1, :2], np.array([cx, cy]))
        t = np.clip((d / rad - FADE_FROM) / (1.0 - FADE_FROM), 0.0, 1.0)
        alpha = 1.0 - t * t * (3 - 2 * t)
    return {'segs': segs, 'kind': kinds, 'alpha': alpha, 'level': level, 'step': step, 'major': major,
            'centre': (cx, cy), 'radius': rad}


def _seg_dist(a, b, p):
    ab = b - a
    t = np.clip(((p - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0.0, 1.0)
    q = a + ab * t[:, None]
    return np.linalg.norm(q - p, axis=1)


def _clip_front(cam, segs, kinds):
    """3D: each segment cut to the part in front of the camera (a little past its near plane)"""
    v = cam.view()
    near = max(0.5, cam.dist / 200.0) * 1.5
    a = np.c_[segs[:, 0], np.ones(len(segs))] @ v.T
    b = np.c_[segs[:, 1], np.ones(len(segs))] @ v.T
    da, db = -a[:, 2] - near, -b[:, 2] - near                    # > 0: in front
    keep = (da > 0) | (db > 0)
    out = segs.copy()
    t = np.where(np.abs(da - db) > 1e-12, da / np.where(np.abs(da - db) > 1e-12, da - db, 1.0), 0.0)
    cut = segs[:, 0] + (segs[:, 1] - segs[:, 0]) * t[:, None]
    out[:, 0] = np.where((da <= 0)[:, None], cut, segs[:, 0])
    out[:, 1] = np.where((db <= 0)[:, None], cut, segs[:, 1])
    return out[keep], kinds[keep]


def describe(g):
    """the HUD's words for the grid drawn"""
    if g['level'] > g['step'] * (1 + 1e-9):
        return 'grid %g (zoomed out: a line every %g shown)' % (g['step'], g['level'])
    return 'grid %g, a major line every %g' % (g['step'], g['step'] * g['major'])
