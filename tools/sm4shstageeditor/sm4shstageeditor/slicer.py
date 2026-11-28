"""Collision from a model: the model's triangles cut by the z = 0 plane (the plane the fighters play on), the cut
segments joined into chains, straight runs merged, each chain a collision (closed outlines: their normals pointing
out; open chains: up). A starting point to edit, not a finished collision: check the result (ledges, drop-through
platforms, surface kinds)."""
import math

import numpy as np

from . import collision as C


def plane_segments(pos, idx, z=0.0):
    """[(p, q)] (x, y) segments where the triangles cross the plane z = z"""
    tri = pos[idx.reshape(-1, 3)]
    d = tri[:, :, 2] - z
    d = np.where(np.abs(d) < 1e-7, 1e-7, d)         # a vertex on the plane: just above it
    out = []
    pos_side = d > 0
    n_pos = pos_side.sum(1)
    for t, s, cnt in zip(tri, d, n_pos):
        if cnt in (0, 3):
            continue
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[a] > 0) != (s[b] > 0):
                k = s[a] / (s[a] - s[b])
                p = t[a] + k * (t[b] - t[a])
                pts.append((float(p[0]), float(p[1])))
        if len(pts) == 2 and math.dist(pts[0], pts[1]) > 1e-6:
            out.append(tuple(pts))
    return out


def chains(segments, tol=1e-3):
    """join segments sharing ends (within tol) into chains [[(x, y), ...]] (a closed one repeats its first point)"""
    key = lambda p: (round(p[0] / tol), round(p[1] / tol))  # noqa: E731
    adj = {}
    pts = {}
    for k, (a, b) in enumerate(segments):
        ka, kb = key(a), key(b)
        if ka == kb:
            continue
        pts.setdefault(ka, a)
        pts.setdefault(kb, b)
        adj.setdefault(ka, []).append((kb, k))
        adj.setdefault(kb, []).append((ka, k))
    used = set()
    out = []
    # open chains first (from the ends: points with one neighbour), then the loops
    starts = [p for p, n in adj.items() if len(n) != 2] + list(adj)
    for s in starts:
        for nb, k in adj.get(s, []):
            if k in used:
                continue
            chain = [s]
            cur, edge = nb, k
            used.add(edge)
            chain.append(cur)
            while True:
                nxt = [(n2, k2) for n2, k2 in adj[cur] if k2 not in used]
                if not nxt or cur == s:
                    break
                n2, k2 = nxt[0]
                used.add(k2)
                cur = n2
                chain.append(cur)
            out.append([pts[p] for p in chain])
    return out


def simplify(chain, angle=1.0, min_len=0.05):
    """drops points on straight runs (turning less than `angle` degrees) and points closer than min_len"""
    closed = len(chain) > 3 and math.dist(chain[0], chain[-1]) < 1e-6
    pts = [chain[0]]
    for p in chain[1:]:
        if math.dist(p, pts[-1]) >= min_len:
            pts.append(p)
    if closed and math.dist(pts[0], pts[-1]) > 1e-6:
        pts.append(pts[0])
    changed = True
    while changed and len(pts) > (4 if closed else 2):
        changed = False
        for i in range(1, len(pts) - 1):
            a, b, c = pts[i - 1], pts[i], pts[i + 1]
            a1 = math.atan2(b[1] - a[1], b[0] - a[0])
            a2 = math.atan2(c[1] - b[1], c[0] - b[0])
            turn = abs((math.degrees(a2 - a1) + 180) % 360 - 180)
            if turn < angle:
                del pts[i]
                changed = True
                break
    if closed and len(pts) > 4:
        # the start point too, when it is on a straight run
        a, b, c = pts[-2], pts[0], pts[1]
        a1 = math.atan2(b[1] - a[1], b[0] - a[0])
        a2 = math.atan2(c[1] - b[1], c[0] - b[0])
        if abs((math.degrees(a2 - a1) + 180) % 360 - 180) < angle:
            pts = pts[1:-1] + [pts[1]]
    return pts


def outlines(pos, idx, z=0.0, angle=1.0, min_len=0.05):
    segs = plane_segments(pos, idx, z)
    scale = float(np.ptp(pos[:, :2], axis=0).max()) if len(pos) else 1.0
    return [simplify(c, angle, min_len) for c in chains(segs, max(1e-4, scale * 1e-5)) if len(c) >= 2]


def to_collisions(lv, chains_, ledges=True, kind=0, drop=False):
    """new lvd collisions for the chains (added to lv); ledges: at the two top corners of each closed outline where
    its top floor meets a wall. Returns the new collisions"""
    out = []
    for pts in chains_:
        if len(pts) < 2:
            continue
        closed = len(pts) >= 4 and math.dist(pts[0], pts[-1]) < 1e-6
        if closed:
            # the game's outlines go clockwise (left along the bottom, up, right along the top) with the
            # left-hand normal outward
            if C.signed_area(pts) > 0:
                pts = pts[::-1]
        elif pts[0][0] > pts[-1][0]:
            pts = pts[::-1]
        c = C.new_collision(lv, pts, closed=closed, drop=drop and not closed, kind=kind)
        lv.collisions.append(c)
        if ledges and closed:
            add_corner_ledges(c)
        out.append(c)
    return out


def add_corner_ledges(c):
    """ledges at the outline's outermost top corners: the leftmost / rightmost end of a floor line whose next line
    (past that end) is a wall or ceiling going down"""
    n = C.line_count(c)
    best = {'L': None, 'R': None}
    for i in range(n):
        if C.line_type(c.normals[i]) != 'floor':
            continue
        for side in ('L', 'R'):
            p = C.ledge_point(c, i, side)
            first = math.dist(p, c.verts[i]) < 1e-6
            nb = (i - 1) % n if first else (i + 1) % n
            if C.line_type(c.normals[nb]) == 'floor':
                continue
            q = c.verts[nb] if first else c.verts[nb + 1]
            if q[1] >= p[1] - 1e-6:
                continue                     # the next line doesn't go down: not a ledge
            cand = (p[0] if side == 'R' else -p[0], p[1], i)
            if best[side] is None or cand[:2] > best[side][:2]:
                best[side] = cand
    for side, b in best.items():
        if b is not None:
            C.set_ledge(c, b[2], side, True)
