"""The editor's state without a window: the stage being edited, the selection, undo / redo, and every edit as a
method (the window calls these; the tests and the command line too).

Every edit is one undo step: the stage's state is snapshotted before and after it (the collision file as a deep copy,
the parts' files as shared bytes)."""
import math

import numpy as np

from . import _paths  # noqa: F401
from . import collision as C
from . import copyparts as CP
from . import formats as FM
from . import modelbuild as MB
from . import slicer as SL
from . import stage as ST
import lvd as L  # noqa: E402

UNDO_LIMIT = 200


class EditError(Exception):
    pass


class Editor:
    def __init__(self, doc=None, log=print):
        self.doc = doc
        self.log = log
        self.sel = None              # see select()
        self.undo_stack, self.redo_stack = [], []
        self.dirty = False
        self.listeners = []
        self.snap = 1.0              # grid snapping (units; 0 = off)
        self.snap_vertices = True

    # ------------------------------------------------------------ undo
    def changed(self, what='all'):
        for f in self.listeners:
            f(what)

    def _push(self, label, before):
        self.undo_stack.append((label, before, self.doc.snapshot(), self.sel))
        del self.undo_stack[:-UNDO_LIMIT]
        self.redo_stack.clear()
        self.dirty = True

    def edit(self, label, fn, *a, **kw):
        """runs fn(*a, **kw) as one undo step (nothing is kept if it raises)"""
        before = self.doc.snapshot()
        try:
            out = fn(*a, **kw)
        except Exception:
            self.doc.restore(before)
            raise
        self._push(label, before)
        self.changed()
        return out

    def begin(self):
        """a drag in the viewport: changes go straight into the stage until commit() makes them one undo step (or
        cancel() puts the stage back)"""
        self._drag_before = self.doc.snapshot()

    def commit(self, label):
        before = getattr(self, '_drag_before', None)
        self._drag_before = None
        if before is not None:
            self._push(label, before)
            self.changed()

    def cancel(self):
        before = getattr(self, '_drag_before', None)
        self._drag_before = None
        if before is not None:
            self.doc.restore(before)
            self.changed()

    def undo(self):
        if not self.undo_stack:
            return None
        label, before, after, sel = self.undo_stack.pop()
        self.redo_stack.append((label, before, after, sel))
        self.doc.restore(before)
        self.sel = sel if self._valid(sel) else None
        self.dirty = True
        self.changed()
        return label

    def redo(self):
        if not self.redo_stack:
            return None
        label, before, after, sel = self.redo_stack.pop()
        self.undo_stack.append((label, before, after, sel))
        self.doc.restore(after)
        self.sel = sel if self._valid(sel) else None
        self.dirty = True
        self.changed()
        return label

    def undo_label(self):
        return self.undo_stack[-1][0] if self.undo_stack else None

    def redo_label(self):
        return self.redo_stack[-1][0] if self.redo_stack else None

    # ------------------------------------------------------------ selection
    def _valid(self, sel):
        if sel is None or self.doc is None:
            return False
        lv = self.doc.lvd
        k = sel[0]
        try:
            if k == 'part':
                return sel[1] in self.doc.parts
            if k == 'collision':
                return sel[1] < len(lv.collisions)
            if k == 'line':
                return sel[1] < len(lv.collisions) and sel[2] < C.line_count(lv.collisions[sel[1]])
            if k == 'vertex':
                return sel[1] < len(lv.collisions) and sel[2] < len(lv.collisions[sel[1]].verts)
            if k in ('spawn', 'respawn', 'camera', 'blast', 'item'):
                return sel[1] < len(self.items(k))
        except (IndexError, TypeError):
            return False
        return False

    def select(self, sel):
        self.sel = sel if self._valid(sel) else None
        self.changed('selection')

    def items(self, kind):
        lv = self.doc.lvd
        return {'spawn': lv.spawns, 'respawn': lv.respawns, 'camera': lv.camera, 'blast': lv.blast,
                'item': lv.items}[kind]

    # ------------------------------------------------------------ snapping
    def snapped(self, x, y, exclude=None):
        """(x, y) snapped: to a vertex within 1.5 grid steps (snap_vertices), else to the grid"""
        if self.snap_vertices and self.doc is not None:
            best, bd = None, max(self.snap, 1.0) * 1.5
            for ci, c in enumerate(self.doc.lvd.collisions):
                for vi, v in enumerate(c.verts):
                    if exclude and (ci, vi) == exclude:
                        continue
                    d = math.dist(v, (x, y))
                    if d < bd:
                        best, bd = v, d
            if best is not None:
                return float(best[0]), float(best[1])
        if self.snap > 0:
            return round(x / self.snap) * self.snap, round(y / self.snap) * self.snap
        return x, y

    # ------------------------------------------------------------ collision edits
    def col(self, ci):
        return self.doc.lvd.collisions[ci]

    def move_vertex(self, ci, vi, x, y):
        def go():
            C.move_vertex(self.col(ci), vi, x, y)
        self.edit('move point', go)

    def move_collision(self, ci, dx, dy):
        self.edit('move collision', lambda: C.translate(self.col(ci), dx, dy))

    def add_collision(self, points, closed=False, drop=False, kind=0):
        def go():
            c = C.new_collision(self.doc.lvd, points, closed=closed, drop=drop, kind=kind)
            self.doc.lvd.collisions.append(c)
            return len(self.doc.lvd.collisions) - 1
        ci = self.edit('draw %s' % ('platform' if drop else 'collision'), go)
        self.sel = ('collision', ci)
        self.changed('selection')
        return ci

    def insert_vertex(self, ci, li, x=None, y=None):
        vi = self.edit('add point', lambda: C.insert_vertex(self.col(ci), li, x, y))
        self.sel = ('vertex', ci, vi)
        self.changed('selection')
        return vi

    def delete_vertex(self, ci, vi):
        def go():
            if not C.delete_vertex(self.col(ci), vi):
                del self.doc.lvd.collisions[ci]
        self.edit('delete point', go)
        self.sel = None
        self.changed('selection')

    def delete_line(self, ci, li):
        def go():
            c = self.col(ci)
            pieces = C.split_at_line(c, li)
            lv = self.doc.lvd
            del lv.collisions[ci]
            for k, (v, n, m, cl) in enumerate(pieces):
                name = c.name if k == 0 else self.doc.unique_collision_name(c.name + '_b')
                lv.collisions.insert(ci + k, C.chain_to_collision(c, v, n, m, cl, name))
        self.edit('delete line', go)
        self.sel = None
        self.changed('selection')

    def delete_collision(self, ci):
        self.edit('delete collision', lambda: self.doc.lvd.collisions.pop(ci))
        self.sel = None
        self.changed('selection')

    def set_kind(self, ci, lines, kind):
        def go():
            c = self.col(ci)
            for li in lines:
                c.mats[li][L.MAT_KIND] = kind
        self.edit('surface: %s' % C.kind_name(kind), go)

    def set_line_flag(self, ci, li, bit, on):
        def go():
            m = self.col(ci).mats[li]
            m[L.MAT_FLAGS] = (m[L.MAT_FLAGS] | bit) if on else (m[L.MAT_FLAGS] & ~bit & 0xFF)
        self.edit('line flag', go)

    def set_ledge(self, ci, li, side, on):
        self.edit('%s %s ledge' % ('add' if on else 'remove', 'left' if side == 'L' else 'right'),
                  lambda: C.set_ledge(self.col(ci), li, side, on))

    def flip_normal(self, ci, li):
        self.edit('flip normal', lambda: C.flip_normal(self.col(ci), li))

    def flip_all(self, ci):
        def go():
            c = self.col(ci)
            for i in range(C.line_count(c)):
                C.flip_normal(c, i)
        self.edit('flip normals', go)

    def auto_normals(self, ci):
        def go():
            c = self.col(ci)
            C.auto_normals(c)
            if C.drop_through(c):
                c.normals = [n if n[1] >= 0 else [-n[0], -n[1]] for n in c.normals]
        self.edit('auto normals', go)

    def set_normal(self, ci, li, nx, ny):
        ln = math.hypot(nx, ny)
        if ln < 1e-9:
            raise EditError('a normal can\'t be zero')
        self.edit('set normal', lambda: self.col(ci).normals.__setitem__(li, [nx / ln, ny / ln]))

    def set_drop_through(self, ci, on):
        self.edit('drop-through %s' % ('on' if on else 'off'), lambda: C.set_drop_through(self.col(ci), on))

    def close_collision(self, ci):
        def go():
            c = self.col(ci)
            if C.is_closed(c) or len(c.verts) < 3:
                return
            c.verts.append(list(c.verts[0]))
            c.normals.append([0.0, 1.0])
            c.mats.append(bytearray(c.mats[-1]))
            for cl in c.mats[-1:]:
                cl[L.MAT_FLAGS] &= ~(L.LEDGE_LEFT | L.LEDGE_RIGHT) & 0xFF
            C.auto_normals(c)
        self.edit('close outline', go)

    def rename_collision(self, ci, name):
        def go():
            c = self.col(ci)
            c.name = name
            c.subname = name[4:] if name.startswith('COL_') else name
        self.edit('rename collision', go)

    # ------------------------------------------------------------ points and boxes
    def move_point(self, kind, k, x, y):
        def go():
            p = self.items(kind)[k]
            p.x, p.y = float(x), float(y)
            p.start = [float(x), float(y), p.start[2] if len(p.start) > 2 else 0.0]
        self.edit('move %s' % kind, go)

    def add_point(self, kind, x, y):
        def go():
            items = self.items(kind)
            n = len(items) + 1
            name = ('START_00_P%02d' if kind == 'spawn' else 'RESTART_00_P%02d') % n
            items.append(L.point(name, '00_P%02d' % n, x, y))
            return len(items) - 1
        k = self.edit('add %s' % kind, go)
        self.sel = (kind, k)
        self.changed('selection')

    def delete_point(self, kind, k):
        self.edit('delete %s' % kind, lambda: self.items(kind).pop(k))
        self.sel = None
        self.changed('selection')

    def set_box(self, kind, k, left, right, top, bottom):
        def go():
            b = self.items(kind)[k]
            b.left, b.right, b.top, b.bottom = map(float, (left, right, top, bottom))
        self.edit('%s box' % ('camera' if kind == 'camera' else 'blast zone'), go)

    def move_item_point(self, k, s, pi, x, y):
        def go():
            self.doc.lvd.items[k].sections[s].points[pi] = [float(x), float(y)]
        self.edit('move item spawner point', go)

    def add_item_line(self, points):
        def go():
            lv = self.doc.lvd
            if lv.items:
                it = lv.items[0]
                s = L.Shape()
                s.type, s.v, s.points = 4, [0.0] * 4, [[float(x), float(y)] for x, y in points]
                it.sections.append(s)
                return 0
            lv.items.append(L.item_spawner('ItemPopup__tag_IPP0001_00_item0', '_tag_IPP0001_00_item01', 0x9840001,
                                           [points]))
            return len(lv.items) - 1
        self.edit('add item spawner line', go)

    # ------------------------------------------------------------ parts
    def part(self, name):
        return self.doc.parts[name]

    def transform_part(self, name, m, with_collision=True):
        """moves / rotates / scales a part's model (its vertices; for a part on bones, in its bones' space) and, with
        with_collision, the collisions that belong to it (their points on the z = 0 plane)"""
        m = np.asarray(m, dtype=np.float64)

        def go():
            p = self.part(name)
            p.files['model.nud'] = FM.nud_transform(p.files['model.nud'], m)
            if with_collision:
                for c in self.doc.part_collisions(p):
                    for v in c.verts:
                        q = m[:3, :3] @ np.array([v[0], v[1], 0.0]) + m[:3, 3]
                        v[0], v[1] = float(q[0]), float(q[1])
                    C.refresh_normals(c)
                    C.refresh_ledges(c)
        self.edit('move part %s' % name, go)

    def set_layer(self, name, layer=None, lightset=None, draw_range=None, order=None, shadow=None):
        def go():
            p = self.part(name)
            ch = {}
            if layer is not None:
                ls, dr, od, cs, _tp = MB.layer_settings(self.doc, layer)
                ch = {'lightset': {'number': ls}, 'draw_range': {'number': dr}, 'drawing_order': {'number': od}}
            if lightset is not None:
                ch['lightset'] = {'number': lightset}
            if draw_range is not None:
                ch['draw_range'] = {'number': draw_range}
            if order is not None:
                ch['drawing_order'] = {'number': order}
            if shadow is not None:
                ch['shadow'] = {'caster': 1 if shadow else 0}
            p.set_xmb(ch)
        self.edit('part settings', go)

    def delete_part(self, name):
        def go():
            p = self.doc.parts.pop(name)
            return p
        self.edit('delete part %s' % name, go)
        self.sel = None
        self.changed('selection')

    def rename_part(self, name, new):
        import re
        if not re.match(r'^[A-Za-z0-9_]+$', new):
            raise EditError('a folder name: letters, digits and _')
        if new in self.doc.parts:
            raise EditError('the stage has a part %s' % new)

        def go():
            parts = {}
            for k, p in self.doc.parts.items():
                if k == name:
                    for c in self.doc.part_collisions(p):
                        for old, nn in ((name, new), (name[4:], new[4:])):
                            if c.subname.startswith(old):
                                c.subname = nn + c.subname[len(old):]
                                break
                    p.name = new
                    parts[new] = p
                else:
                    parts[k] = p
            self.doc.parts = parts
        self.edit('rename part', go)
        self.sel = ('part', new)

    def import_model(self, scene, opts):
        part = MB.build_part(self.doc, scene, opts, self.log)

        def go():
            self.doc.parts[part.name] = part
        self.edit('import %s' % part.name, go)
        self.sel = ('part', part.name)
        self.changed('selection')
        return part.name

    def copy_parts(self, src, names, with_collisions=True, extra=()):
        rep = self.edit('copy %d part(s) from %s' % (len(names), src.name), CP.copy_parts, self.doc, src, names,
                        with_collisions, extra, self.log)
        return rep

    def background_copy(self, name, layer):
        part = MB.background_copy(self.doc, self.part(name), layer, self.log)
        self.edit('background copy of %s' % name, lambda: self.doc.parts.__setitem__(part.name, part))
        self.sel = ('part', part.name)
        return part.name

    def collision_from_part(self, name, ledges=True, kind=0, drop=False, frame=0):
        """the part's model cut at z = 0, as new collisions (a starting point)"""
        from . import render as RD
        pm = RD.PartModel(self.part(name))
        mats = pm.bone_matrices(frame)
        pos_all, idx_all, off = [], [], 0
        for b in pm.batches:
            p = b.verts[:, :3].astype(np.float64)
            if 0 <= b.bone < len(mats):
                p = p @ mats[b.bone][:3, :3].T + mats[b.bone][:3, 3]
            pos_all.append(p)
            idx_all.append(b.idx.astype(np.int64) + off)
            off += len(p)
        if not pos_all:
            raise EditError('%s has no triangles' % name)
        pos, idx = np.concatenate(pos_all), np.concatenate(idx_all)
        chains = SL.outlines(pos, idx)
        if not chains:
            raise EditError('%s does not cross the z = 0 plane (the fighters\' plane): move it there first' % name)

        def go():
            return SL.to_collisions(self.doc.lvd, chains, ledges=ledges, kind=kind, drop=drop)
        new = self.edit('collision from %s' % name, go)
        self.log('collision from %s: %d chain(s), %d line(s) (check the ledges, surfaces and drop-through platforms)'
                 % (name, len(new), sum(C.line_count(c) for c in new)))
        return new

    def collision_from_scene(self, scene, m, ledges=True, kind=0, drop=False):
        pos, idx, off = [], [], 0
        for mm in scene.meshes:
            t = mm.transformed(m)
            pos.append(t.pos)
            idx.append(t.idx + off)
            off += len(t.pos)
        chains = SL.outlines(np.concatenate(pos), np.concatenate(idx))
        return self.edit('collision from model', lambda: SL.to_collisions(self.doc.lvd, chains, ledges, kind, drop))

    # ------------------------------------------------------------ checks
    def checks(self):
        out = C.check(self.doc.lvd)
        for p in self.doc.parts.values():
            if p.files.get('model.nud') is None:
                out.append(C.Issue('warning', 'part %s has no model.nud' % p.name, ('part', p.name)))
            if p.files.get('model.xmb') is None:
                out.append(C.Issue('warning', 'part %s has no model.xmb (the game may not draw it)' % p.name,
                                   ('part', p.name)))
        for t, hs in self.doc.texture_hashes().items():
            if len(hs) > 1:
                ps = sorted({n for names in hs.values() for n in names})
                out.append(C.Issue('error', 'texture id 0x%08X names %d different pictures (in %s): a stage\'s texture '
                                   'ids must be unique' % (t, len(hs), ', '.join(ps)), ('part', ps[-1])))
        return out
