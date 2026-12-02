"""The editor's state without a window: the stage being edited, the selection, undo / redo, and every edit as a
method (the window calls these; the tests and the command line too).

Every edit is one undo step: the stage's state is snapshotted before and after it (the collision file as a deep copy,
the parts' files as shared bytes)."""
import math
import os
import re

import numpy as np

from . import _paths  # noqa: F401
from . import animimport as AN
from . import builder as BU
from . import collision as C
from . import copyparts as CP
from . import formats as FM
from . import gimmicks as GM
from . import keyframes as KF
from . import modelbuild as MB
from . import scene as SC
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
        self.multi = []              # (1.3) more selected nodes (the scene tree's multi-selection): scene ids
        self.key_clip = None         # (1.5) copied keys: [(bone, channel, frame offset, value, ease)]
        if doc is not None:          # (1.11) the collision file the project's view had (View > Layout)
            from . import layouts as LY
            want = doc.scene.data.get('view', {}).get('lvd')
            if want and want != doc.lvd_rel and want in doc.files:
                LY.switch_lvd(doc, want)

    # ------------------------------------------------------------ undo
    def changed(self, what='all'):
        if getattr(self, '_quiet', 0) and what != 'drag':    # (1.15) inside a compound: once at its end
            return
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
            self.doc.scene.sync(self.doc)
            if not self._valid(self.sel):        # (1.6) what was selected is gone (deleted): nothing selected
                self.sel = None
        except Exception:
            self.doc.restore(before)
            raise
        self._push(label, before)
        self.changed()
        return out

    def compound(self, label, fn):
        """(1.14) fn() making several edits, kept as one undo step (nothing is kept if it raises)"""
        n = len(self.undo_stack)
        before = self.doc.snapshot()
        sel = self.sel
        self._quiet = getattr(self, '_quiet', 0) + 1
        try:
            out = fn()
        except Exception:
            self._quiet -= 1
            self.doc.restore(before)
            del self.undo_stack[n:]
            self.sel = sel
            self.changed()
            raise
        self._quiet -= 1
        del self.undo_stack[n:]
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
            self.doc.scene.sync(self.doc)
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
        if getattr(self.doc, 'preview_track', None) is not None:    # (1.16) the forms switched off, as restored
            self._forms_apply()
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
        if getattr(self.doc, 'preview_track', None) is not None:    # (1.16) the forms switched off, as restored
            self._forms_apply()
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
            if k in ('spawn', 'respawn', 'camera', 'blast', 'item') or k in SC.GIMMICK_KINDS:
                return sel[1] < len(self.items(k))
            if k == 'group':
                return sel[1] in self.doc.scene.data['groups']
            if k == 'builder':                       # (1.15) a Stage Builder item: ('builder', id)
                return BU.item(self.doc, sel[1]) is not None
        except (IndexError, TypeError):
            return False
        return False

    def select(self, sel, multi=None):
        """sel: the primary selection (its Properties); multi: (1.3) the other selected nodes (scene ids), [] none"""
        self.sel = sel if self._valid(sel) else None
        have = set(SC.all_ids(self.doc)) if self.doc is not None else set()
        self.multi = [n for n in (multi or []) if n in have]
        self.changed('selection')

    def selected_nodes(self):
        """(1.3) every selected node: the primary's first"""
        out = []
        p = SC.node_of(self.doc, self.sel) if self.sel else None
        if p:
            out.append(p)
        return out + [n for n in self.multi if n != p]

    def items(self, kind):
        lv = self.doc.lvd
        return {'spawn': lv.spawns, 'respawn': lv.respawns, 'camera': lv.camera, 'blast': lv.blast,
                'item': lv.items, 'dmg': lv.damage, 'shape': lv.shapes, 'gpt': lv.points}[kind]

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

    def move_collision(self, ci, dx, dy, with_children=True):
        """a whole collision moved (and, (1.3), what is under it in the scene tree)"""
        def go():
            c = self.col(ci)
            C.translate(c, dx, dy)
            if with_children:
                m = np.eye(4)
                m[0, 3], m[1, 3] = dx, dy
                self._carry('col:' + c.name, m)
        self.edit('move collision', go)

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
        def go():
            c = self.doc.lvd.collisions.pop(ci)
            self.doc.scene.removed(self.doc, 'col:' + c.name)
        self.edit('delete collision', go)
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
        if any(c.name == name for k, c in enumerate(self.doc.lvd.collisions) if k != ci):
            raise EditError('the stage has a collision %s' % name)

        def go():
            c = self.col(ci)
            old = c.name
            c.name = name
            if not C.rigged(c):              # a rigged collision's subname is its link: kept
                c.subname = name[4:] if name.startswith('COL_') else name
            self.doc.scene.rename('col:' + old, 'col:' + name)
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
        def go():
            self.items(kind).pop(k)
            self.doc.scene.shifted(kind, k)
        self.edit('delete %s' % kind, go)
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

    # ------------------------------------------------------------ (1.6) gimmicks: damage shapes, general shapes / points
    def add_gimmick(self, what, x, y, size=20.0):
        """what: 'final:<Pikmin|Ike1|Ike2|Ness|Pit>', 'damager-sphere', 'damagee-sphere', 'damager-capsule',
        'damagee-capsule', 'rect', 'circle', 'path', 'point'; (1.7) 'ladder' (from (x, y) up), 'spring', 'water'
        (around it); at (x, y). Selects it."""
        lv = self.doc.lvd
        x, y = float(x), float(y)

        def fresh(fmt):
            names = {e.subname for e in lv.damage + lv.shapes + lv.points}
            n = 1
            while fmt % n in names:
                n += 1
            return fmt % n, n

        def go():
            if what.startswith('final:'):
                w = what[6:]
                if w not in dict(GM.KIRIFUDA):
                    raise EditError('no Final Smash point "%s" (the game reads %s)' % (
                        w, ', '.join(k for k, _ in GM.KIRIFUDA)))
                if any(GM.kirifuda(p) == w for p in lv.points):
                    raise EditError('the stage has a Final Smash point "%s" already: move it' % w)
                lv.points.append(GM.final_smash_point(w, x, y))
                return 'gpt', len(lv.points) - 1
            if what.startswith(('damager-', 'damagee-')):
                role, shape = what.split('-')
                sub, _n = fresh('00_Edit' + shape.capitalize() + '%02d')
                lv.damage.append(GM.new_damage(role, shape, sub, x, y, size / 4.0, 0.0, size))
                return 'dmg', len(lv.damage) - 1
            if what in ('rect', 'circle', 'path'):
                sub, n = fresh('_tag_EDT%04d_00_Area')
                if what == 'rect':
                    g = GM.new_rect(sub, x - size, x + size, y - size / 2, y + size / 2, 'EDT', n)
                elif what == 'circle':
                    g = GM.new_circle(sub, x, y, size / 2, 'EDT', n)
                else:
                    g = GM.new_path(sub, [(x - size, y), (x + size, y)])
                lv.shapes.append(g)
                return 'shape', len(lv.shapes) - 1
            if what in GM.HAZARDS.values():                  # (1.7) a hazard of the stage clones
                code = {v: c for c, v in GM.HAZARDS.items()}[what]
                n = 1
                while any(e.subname[:12] == '_tag_%s%04d' % (code, n) for e in lv.shapes + lv.points):
                    n += 1
                lv.shapes.append(GM.new_hazard(what, x, y, n))
                return 'shape', len(lv.shapes) - 1
            if what == 'point':
                sub, n = fresh('_tag_EDP%04d_Point')
                lv.points.append(GM.new_point(sub, x, y, 0.0, 'EDP', n))
                return 'gpt', len(lv.points) - 1
            raise EditError('unknown gimmick "%s"' % what)
        sel = self.edit('add %s' % what.split(':')[0].replace('-', ' '), go)
        self.sel = sel
        self.changed('selection')
        return sel

    # ------------------------------------------------------------ (1.8) the stage clones' other hazards (2.7)
    def _add_shape(self, label, make):
        def go():
            self.doc.lvd.shapes.append(make())
            return 'shape', len(self.doc.lvd.shapes) - 1
        sel = self.edit(label, go)
        self.sel = sel
        self.changed('selection')
        return sel

    def add_enemy(self, name, x, y, **vals):
        """(1.14) an enemy spawn of kind `name` (Sm4shCloneTool 2.11's stage_enemies.ENEMIES) at (x, y): its place
        point and its settings point (vals: interval, most, first, facing). Selects it; one undo step"""
        lv = self.doc.lvd

        def go():
            place, sets = GM.new_enemy(lv, name, x, y)
            lv.points += [place, sets]
            i = len(lv.points) - 2
            for f, v in vals.items():
                GM.set_enemy_value(lv, place, f, v)
            self.sel = ('gpt', i)
            return ('gpt', i)
        try:
            return self.edit('add an enemy spawn (%s)' % name, go)
        except ValueError as e:
            raise EditError(str(e))

    def add_wind(self, x, y, strength=None, angle=None):
        """a wind rectangle around (x, y) (Sm4shCloneTool 2.7: pushes fighters in it its way)"""
        w, h = GM.HAZARD_SIZES['wind']
        lv = self.doc.lvd

        def make():
            n = GM.next_number(lv, 'WND')
            return GM.new_hazard_18('wind', n, x - w / 2, x + w / 2, y - h / 2, y + h / 2, 'Wind')
        sel = self._add_shape('add wind', make)
        vals = {f: v for f, v in (('strength', strength), ('angle', angle)) if v is not None}
        if vals:
            self.set_gimmick(*sel, **vals)
        return sel

    def add_gimmick_preset(self, what, x=0.0, y=0.0, preset=None, data=None, line=None):
        """(1.14) Stage > Add gimmick with a look (presets.py): the gimmick (a ladder, spring or water at (x, y); a
        conveyor on line (collision, line)) and, unless preset is None / 'none', the preset stage's model copied from
        the game data folder `data`, fitted to the gimmick's rectangle, the gimmick attached to it. One undo step;
        returns the model part's name (None: the gimmick alone)"""
        from . import presets as PS
        p = PS.BY_KEY.get(preset) if preset and preset != PS.NONE else None
        if p is not None and p.what != what:
            raise EditError('%s is a %s look, not a %s one' % (p.title, p.what, what))

        def make():
            if what == 'conveyor':
                if line is None:
                    raise EditError('a conveyor goes on a floor line: select one')
                return self.make_conveyor(*line)
            return self.add_gimmick(what, x, y)
        if p is None:
            make()
            return None
        if not PS.available(data, p):
            raise EditError('%s: stage/%s/%s/model/%s isn\'t in the game data folder' % (p.title, p.form, p.stage,
                                                                                         p.folder))
        src = PS.load_source(data, p)
        lv = self.doc.lvd

        def go():
            n0 = len(lv.shapes)
            make()
            if len(lv.shapes) <= n0:
                raise EditError('no gimmick rectangle was made')
            gi = len(lv.shapes) - 1
            rect = tuple(float(v) for v in lv.shapes[gi].shape.v[:4])
            rep = CP.copy_parts(self.doc, src, [p.folder], False, (), self.log)
            new = rep['parts'][0][1]
            part = self.doc.parts[new]
            lo, hi = PS.model_bounds(part)
            m = PS.fit_matrix(lo, hi, rect, p.fit)
            part.files['model.nud'] = FM.nud_transform(part.files['model.nud'], m)
            self.doc.scene.sync(self.doc)
            self.set_parent(['shape:%d' % gi], 'part:' + new)
            self.sel = ('shape', gi)
            return new
        return self.compound('add a %s with %s' % (what, p.title), go)

    def make_conveyor(self, ci, li, speed=None):
        """the collision's line li made a conveyor: a rectangle over it (from 2 below to 12 above it) whose fighters
        are carried at speed (negative: to the left)"""
        c = self.col(ci)
        pts = SC.col_world(c)
        n = len(pts)
        a, b = pts[li], pts[(li + 1) % n]
        lv = self.doc.lvd

        def make():
            k = GM.next_number(lv, 'CNV')
            return GM.new_hazard_18('conveyor', k, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]) - 2.0,
                                    max(a[1], b[1]) + 12.0, 'Belt')
        sel = self._add_shape('make a conveyor', make)
        if speed is not None:
            self.set_gimmick(*sel, speed=speed)
        return sel

    def make_platform(self, kind, target):
        """kind 'breaking' / 'falling'; target ('part', name): a model part with its bound collision, or ('col', ci): a
        collision (made a rigged collision link of its own when it isn't one: Sm4shCloneTool 2.7 turns a link's grounds
        off and on). A rectangle `_tag_BRK / FALnnnn_<LINK>` over it."""
        lv = self.doc.lvd
        what = {'breaking': 'breaking platform', 'falling': 'falling platform', 'trigger': GM.TRIGGER_PLATFORM}[kind]
        code = {'breaking': 'BRK', 'falling': 'FAL', 'trigger': 'STP'}[kind]
        if target[0] == 'part':
            name = target[1]
            cols = [c for c in lv.collisions if C.rigged(c) and c.subname == name]
            if not cols:
                raise EditError('%s has no collision bound to it (bind one in the scene tree first)' % name)
        else:
            c = self.col(target[1])
            cols = [c]
            name = c.subname if C.rigged(c) else None
        pts = [p for c in cols for p in SC.col_world(c)]
        if not pts:
            raise EditError('the collision has no points')
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]

        def go():
            nonlocal name
            if name is None:                             # a plain collision: a link of its own
                c = cols[0]
                base = re.sub(r'[^A-Za-z0-9_]', '_', c.name[4:] if c.name.startswith('COL_') else c.name) or 'plat'
                name = base
                k = 2
                have = GM.link_names(lv) | set(self.doc.parts)
                while name in have:
                    name = '%s_%d' % (base, k)
                    k += 1
                w = SC.col_world(c)
                c.flags[L.FLAG_RIG] = 1
                c.subname = name
                c.use_start = 1
                c.start = [(min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0, 0.0]
                c.bone, c.unk3 = '', -1
                SC.set_col_world(c, w)
            n = GM.next_number(lv, code)
            if kind == 'trigger':                        # (1.9) a point: the link's grounds tell who lands
                lv.points.append(GM.new_point('_tag_STP%04d_%s' % (n, name), (min(xs) + max(xs)) / 2.0, max(ys),
                                              0.0, code='STP', n=n))
                return 'gpt', len(lv.points) - 1
            lv.shapes.append(GM.new_hazard_18(what, n, min(xs), max(xs), min(ys) - 1.0, max(ys) + 1.0, name))
            return 'shape', len(lv.shapes) - 1
        sel = self.edit('make a %s' % what, go)
        self.sel = sel
        self.changed('selection')
        return sel

    def make_damage_hazard(self, i, **values):
        """the damage shape i made to work in game: a Damager hurts with an attack (damage, angle, growth, base, set,
        effect), a Damagee takes hits (life, return, trigger): a point `_tag_HRT / HITnnnn_<its name>`"""
        lv = self.doc.lvd
        d = lv.damage[i]
        role = GM.role('dmg', d)
        if role not in ('damager', 'damagee'):
            raise EditError('%s is neither a Damager nor a Damagee' % GM.label('dmg', d))
        what = 'hurting damage shapes' if role == 'damager' else 'damage shapes taking hits'
        code = 'HRT' if role == 'damager' else 'HIT'
        if any(GM.hazard('gpt', p) == what and GM.hazard_name(p) == d.subname for p in lv.points):
            raise EditError('%s works in game already (its point is in the scene)' % GM.label('dmg', d))
        x, y = GM.center('dmg', d)

        def go():
            n = GM.next_number(lv, code)
            lv.points.append(GM.new_point_hazard(what, n, d.subname, x, y))
            return 'gpt', len(lv.points) - 1
        sel = self.edit('make %s work in game' % GM.label('dmg', d), go)
        if values:
            self.set_gimmick(*sel, **values)
        self.sel = sel
        self.changed('selection')
        return sel

    def add_barrel(self, src, x, y, angle=None, power=None, auto=None):
        """a barrel cannon: Kongo Jungle 64's three barrel parts copied from src (its StageDoc) as NAME_in_set /
        NAME_set / NAME_move_set (NAME dyr_Barrel, dyr_Barrel2, ...), and its rectangle (the capture area, Kongo
        Jungle 64's 15 x 15) at (x, y). Where it goes is the NAME_move_set part's animation (Kongo Jungle 64's path, or
        your keys)."""
        names = GM.barrel_parts('dyr_Barrel')
        miss = [n for n in names if n not in src.parts]
        if miss:
            raise EditError('%s has no %s: copy the barrel from Kongo Jungle 64 (64Jungle)' % (src.name, ', '.join(miss)))
        sel = self.edit('add a barrel cannon', lambda: self._barrel_go(src, x, y))
        vals = {f: v for f, v in (('angle', angle), ('power', power), ('auto', auto)) if v is not None}
        if vals:
            self.set_gimmick(*sel, **vals)
        self.sel = sel
        self.changed('selection')
        return sel

    def _barrel_go(self, src, x, y):
        """(1.12) add_barrel's step inside an edit: the three parts (NAME dyr_Barrel, dyr_Barrel2, ...) and the
        rectangle; returns its selection"""
        lv = self.doc.lvd
        names = GM.barrel_parts('dyr_Barrel')
        base, k = 'dyr_Barrel', 2
        while any(p in self.doc.parts for p in GM.barrel_parts(base)):
            base = 'dyr_Barrel%d' % k
            k += 1
        w, h = GM.HAZARD_SIZES['barrel cannon']
        rep = CP.copy_parts(self.doc, src, names, False, (), self.log)
        for (old, new), want in zip(rep['parts'], GM.barrel_parts(base)):
            if new != want:
                self._rename(new, want)
        n = GM.next_number(lv, 'BRL')
        lv.shapes.append(GM.new_hazard_18('barrel cannon', n, x - w / 2, x + w / 2, y - h / 2, y + h / 2, base))
        return 'shape', len(lv.shapes) - 1

    def add_tornado(self, src, x, y, half=60.0):
        """(1.10) Hyrule Castle 64's tornado: its three parts copied from src (Hyrule Castle 64's StageDoc) by their
        own names (its manager finds them so), its values read from src's param/Hyrule64_f_stdat.bin (as its stage reads
        them: GM.hyrule_tornado), and one path segment across (x, y) (Hyrule's own segments are its stage's places).
        One tornado a stage (Hyrule's manager is the stage's)."""
        lv = self.doc.lvd
        miss = [n for n in GM.TORNADO_PARTS if n not in src.parts]
        if miss:
            raise EditError('%s has no %s: copy the tornado from Hyrule Castle 64 (%s)'
                            % (src.name, ', '.join(miss), GM.TORNADO_STAGE))
        have = [n for n in GM.TORNADO_PARTS if n in self.doc.parts]
        if have or GM.tornado_values(lv) is not None:
            raise EditError('the stage has a tornado already (%s): Hyrule Castle 64\'s manager is one a stage'
                            % (', '.join(have) or 'its values'))
        hy = self._hyrule(src)
        sel = self.edit('add Hyrule Castle 64\'s tornado', lambda: self._tornado_go(src, hy, x, y, half))
        self.sel = sel
        self.changed('selection')
        return sel

    @staticmethod
    def _hyrule(src):
        rel = 'param/%s_stdat.bin' % src.name
        raw = src.files.get(rel)
        if raw is None:
            raise EditError('%s has no %s: the tornado\'s values come from it' % (src.name, rel))
        try:
            return GM.hyrule_tornado(raw)
        except (ValueError, IndexError) as e:
            raise EditError('%s: %s' % (rel, e))

    def _tornado_go(self, src, hy, x, y, half=60.0):
        """(1.12) add_tornado's step inside an edit; returns its selection"""
        lv = self.doc.lvd
        rep = CP.copy_parts(self.doc, src, list(GM.TORNADO_PARTS), False, (), self.log)
        for old, new in rep['parts']:
            if new != old:
                raise EditError('the part %s came in as %s: the tornado needs its own name' % (old, new))
        GM.set_tornado_values(lv, dict(hy['values'], **dict(zip([f for f, _t in GM.TORNADO_AREA], hy['area']))))
        a, b = (hy['segments'][0][4], hy['segments'][0][5]) if hy['segments'] else (0.0, 0.0)
        k = GM.new_tornado_segment(lv, x - half, y, x + half, y, a, b)
        return 'gpt', next(j for j, p in enumerate(lv.points) if p.subname[:12] == '_tag_TWA%04d' % k)

    def add_tornado_segment(self, x, y, half=60.0):
        """(1.10) another segment of the tornado's path across (x, y) (up to 4; it picks one at random each time)"""
        lv = self.doc.lvd
        if GM.tornado_values(lv) is None:
            raise EditError('the stage has no tornado: add it first (from Hyrule Castle 64)')
        segs = GM.tornado_segments(lv)
        va, vb = (segs[0][1].z, segs[0][2].z) if segs else (0.0, 0.0)

        def go():
            try:
                k = GM.new_tornado_segment(lv, x - half, y, x + half, y, va, vb)
            except ValueError as e:
                raise EditError(str(e))
            return 'gpt', next(j for j, p in enumerate(lv.points) if p.subname[:12] == '_tag_TWA%04d' % k)
        sel = self.edit('add a tornado path segment', go)
        self.sel = sel
        self.changed('selection')
        return sel

    def tornado(self):
        """(1.10) the stage's tornado: {'values': {field: value}, 'segments': [(k, (x0, y0), (x1, y1))]}, or None"""
        lv = self.doc.lvd
        v = GM.tornado_values(lv)
        if v is None:
            return None
        return {'values': v, 'segments': [(k, (a.x, a.y), (b.x, b.y)) for k, a, b in GM.tornado_segments(lv)]}

    def hazard_settings(self, k, i):
        """(1.8) the values of a 2.7 hazard as the executable reads them, or None"""
        return GM.settings_of(self.doc.lvd, k, self.items(k)[i])

    def add_final_smash_points(self):
        """the Final Smash points the stage hasn't got (Pikmin, Ike1, Ness: what the game's stages all have) at the
        middle of its camera box, raised a little"""
        lv = self.doc.lvd
        have = {GM.kirifuda(p) for p in lv.points}
        want = [w for w in ('Pikmin', 'Ike1', 'Ness') if w not in have]
        if not want:
            raise EditError('the stage has its Final Smash points (Pikmin, Ike1, Ness) already')
        if lv.camera:
            b = lv.camera[0]
            x, y = (b.left + b.right) / 2, b.bottom + (b.top - b.bottom) * 0.5
        else:
            x, y = 0.0, 90.0

        def go():
            for w in want:
                lv.points.append(GM.final_smash_point(w, x, y + (70.0 if w == 'Ness' else 0.0)))
        self.edit('add Final Smash points', go)
        return want

    def set_gimmick(self, k, i, **fields):
        """Properties edits of a gimmick: x, y, z, radius, width, height, dx, dy; name (its subname)"""
        def go():
            e = self.items(k)[i]
            for f, val in fields.items():
                if f == 'name':
                    val = str(val).strip()
                    if not val:
                        raise EditError('a name can\'t be empty')
                    pre = e.name.split('_tag_')[0] if '_tag_' in e.name else e.name.split('_')[0] + '_'
                    GM._fresh(e, GM._name(pre, val), val)
                else:
                    try:
                        GM.set_field(k, e, f, val, self.doc.lvd)
                    except ValueError as x:
                        raise EditError(str(x))
        self.edit('%s %s' % (GM.TITLES[k], ', '.join(fields)), go)

    def damage_floor(self, typ):
        """(1.7) the attack of a damage floor type (1 spikes, 2 lava, 3 frostbite) on the stage clones, or None"""
        return GM.floor_settings(self.doc.lvd, typ)

    def set_damage_floor(self, typ, values):
        """(1.7) values {damage, angle, growth, base, set, effect} (missing: the defaults), or None: no attack (the
        floor doesn't hurt, as on any new stage slot)"""
        if typ not in GM.FLOOR_TYPES:
            raise EditError('no damage floor type %r (1 spikes, 2 lava, 3 frostbite)' % (typ,))
        if values is not None:
            bad = set(values) - {f for f, _c, _i in GM.FLOOR_FIELDS}
            if bad:
                raise EditError('unknown damage floor value(s): %s' % ', '.join(sorted(bad)))

        def go():
            lv = self.doc.lvd
            gone = [j for j, p in enumerate(lv.points) if GM.hazard('gpt', p) == 'floor settings' and
                    int(GM.tag_code(p)[1]) == typ]
            for j in reversed(gone):                         # the scene's later point ids move down
                lv.points.pop(j)
                self.doc.scene.shifted('gpt', j)
            if self.sel and self.sel[0] == 'gpt' and gone:
                self.sel = None
            if values is not None:
                GM.set_floor_settings(lv, typ, values)
        self.edit('%s floor attack' % GM.FLOOR_TYPES[typ], go)
        self.changed('selection')

    # ------------------------------------------------------------ (1.13) the whole selection
    MOVABLE = ('part', 'col', 'spawn', 'respawn', 'item', 'group', 'dmg', 'shape', 'gpt')

    def top_nodes(self, nodes=None):
        """the selected nodes that move themselves (what is under another selected node moves with it)"""
        nodes = self.selected_nodes() if nodes is None else list(nodes)
        sc = self.doc.scene
        have = set(nodes)
        return [n for n in nodes if SC.kind(n) in self.MOVABLE and not any(a in have for a in sc.ancestors(n))]

    def node_points(self, nid, frame=0):
        """(x, y, z) points that outline a node where it is (its middle and size): a model's bounds' corners, a
        collision's points, a point, a shape's outline"""
        from . import render as RD
        doc = self.doc
        k, v = SC.kind(nid), SC.key(nid)
        if k == 'part' and v in doc.parts:
            lo, hi = RD.PartModel(doc.parts[v]).bounds(frame)
            if not np.isfinite(lo).all():
                return []
            return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        if k == 'col':
            ci = SC.col_index(doc, v)
            return [(p[0], p[1], 0.0) for p in SC.col_world(doc.lvd.collisions[ci])] if ci is not None else []
        if k in ('spawn', 'respawn'):
            pt = self.items(k)[int(v)]
            return [(pt.x, pt.y, 0.0)]
        if k == 'item':
            return [(p[0], p[1], 0.0) for sec in doc.lvd.items[int(v)].sections for p in sec.points]
        if k in SC.GIMMICK_KINDS:
            pts, _c = GM.outline(k, self.items(k)[int(v)])
            return [(p[0], p[1], 0.0) for p in pts]
        if k == 'group':
            return [q for ch in doc.scene.children(doc, nid) for q in self.node_points(ch, frame)]
        return []

    def selection_centre(self, nodes=None):
        """the middle (x, y, z) of the selected nodes' bounds"""
        pts = [q for n in (self.selected_nodes() if nodes is None else nodes) for q in self.node_points(n)]
        if not pts:
            return np.zeros(3)
        a = np.asarray(pts, dtype=np.float64)
        return (a.min(0) + a.max(0)) / 2.0

    def transform_nodes(self, nodes, m, label='move the selection', centre=None):
        """(1.13) several nodes moved / turned together by m (world): models (their vertices, or their imported
        skeleton), collisions, points, shapes, groups, each with what is under it in the scene tree; 2D ones take m's
        planar part (scene.planar about centre: the selection's middle) when m turns out of the fighters' plane. One
        undo step"""
        m = np.asarray(m, dtype=np.float64)
        top = self.top_nodes(nodes)
        if not top:
            raise EditError('nothing that moves is selected')
        c = self.selection_centre(top) if centre is None else np.asarray(centre, dtype=np.float64)
        m2 = SC.planar(m, c)
        self.selection_centre_cached = c

        def go():
            for nid in top:
                self._transform_node(nid, m, m2)
        return self.edit(label, go)

    def _transform_node(self, nid, m, m2):
        doc = self.doc
        k, v = SC.kind(nid), SC.key(nid)
        if k == 'part':
            p = self.part(v)
            if AN.is_rig(p) and p.clipset.get('kind') == 'import':
                self._move_rig(p, m, True)
            else:
                p.files['model.nud'] = FM.nud_transform(p.files['model.nud'], m)
                self._carry(nid, m, self.selection_centre_cached)
        elif k == 'group':
            for ch in doc.scene.children(doc, nid):
                self._transform_node(ch, m, m2)
        else:
            self._carry_one(nid, m2, m2)
            self._carry(nid, m2)

    # ------------------------------------------------------------ (1.13) attach to a model (the magnet)
    def attach(self, nodes, part_name):
        """collisions, points and shapes attached to a model: put under it in the scene tree (set_parent), so moving,
        nudging or turning the model moves them with it. A still model: an editor-time link, written where they are
        ("baked"); an animated part with a skeleton (dyr_): a collision is bound to its bone (it follows it in
        game, 1.4). Returns whether it is a bone binding"""
        if part_name not in self.doc.parts:
            raise EditError('no model %s' % part_name)
        nodes = [n for n in nodes if SC.kind(n) not in ('part', 'group')]
        if not nodes:
            raise EditError('select a collision, a point or a shape to attach')
        self.set_parent(nodes, 'part:' + part_name)
        return SC.bindable(self.doc.parts[part_name])

    def detach(self, nodes):
        """attached / bound objects back to the top level (written where they are)"""
        sc = self.doc.scene
        nodes = [n for n in nodes if sc.parent(n) is not None]
        if not nodes:
            raise EditError('nothing selected is attached to a model')
        self.set_parent(nodes, None)

    def attached_to(self, nid):
        """the model a node is attached to (its nearest model above it in the scene tree), or None"""
        return next((SC.key(a) for a in self.doc.scene.ancestors(nid) if SC.kind(a) == 'part'), None)

    # ------------------------------------------------------------ (1.12) WASD / Q E on the selection
    def nudge_selection(self, dx, dy):
        """the selection moved by (dx, dy) in the fighters' plane: a part (what is under it with it), a collision
        (whole, from one of its lines too), a point, a spawn, a gimmick; one undo step. (1.13) Several selected: all
        of them together"""
        sel = self.sel
        if not sel:
            raise EditError('nothing selected')
        if len(self.top_nodes()) > 1:
            m = np.eye(4)
            m[0, 3], m[1, 3] = dx, dy
            return self.transform_nodes(self.selected_nodes(), m, 'nudge the selection')
        k = sel[0]
        if k == 'part':
            m = np.eye(4)
            m[0, 3], m[1, 3] = dx, dy
            return self.transform_part(sel[1], m)
        if k in ('collision', 'line'):
            return self.move_collision(sel[1], dx, dy)
        if k == 'vertex':
            v = self.doc.lvd.collisions[sel[1]].verts[sel[2]]
            return self.move_vertex(sel[1], sel[2], float(v[0]) + dx, float(v[1]) + dy)
        if k in ('spawn', 'respawn'):
            pt = self.items(k)[sel[1]]
            return self.move_point(k, sel[1], pt.x + dx, pt.y + dy)
        if k in SC.GIMMICK_KINDS:
            return self.move_gimmick(k, sel[1], dx, dy)
        raise EditError('%s can\'t be moved with the keys' % k)

    def rotate_selection(self, deg):
        """the selection turned about z through its middle by deg degrees: a part (its bound collision and what is
        under it with it), a collision (what is under it too), a gimmick (a path, a capsule, a point about its middle);
        one undo step"""
        sel = self.sel
        if not sel:
            raise EditError('nothing selected')
        k = sel[0]
        a = math.radians(float(deg))
        r = np.eye(4)
        r[0, 0], r[0, 1], r[1, 0], r[1, 1] = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)

        def about(cx, cy):
            t, b = np.eye(4), np.eye(4)
            t[0, 3], t[1, 3] = cx, cy
            b[0, 3], b[1, 3] = -cx, -cy
            return t @ r @ b
        if len(self.top_nodes()) > 1:                       # (1.13) several: about their shared middle
            c = self.selection_centre()
            return self.transform_nodes(self.selected_nodes(), about(c[0], c[1]), 'turn the selection', c)
        if k == 'part':
            from . import render as RD
            lo, hi = RD.PartModel(self.part(sel[1])).bounds(0)
            return self.transform_part(sel[1], about((lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0))
        if k in ('collision', 'line', 'vertex'):
            c = self.doc.lvd.collisions[sel[1]]
            pts = SC.col_world(c)
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            m = about((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)

            def go():
                SC.transform_collision(c, m)
                self._carry('col:' + c.name, m)
            return self.edit('rotate %s' % c.name, go)
        if k in SC.GIMMICK_KINDS:
            e = self.items(k)[sel[1]]
            cx, cy = GM.center(k, e)
            return self.edit('rotate %s' % GM.TITLES[k], lambda: GM.transform(k, e, about(cx, cy)))
        raise EditError('%s can\'t be rotated' % k)

    def move_gimmick(self, k, i, dx, dy):
        self.edit('move %s' % GM.TITLES[k], lambda: GM.move(k, self.items(k)[i], float(dx), float(dy)))

    def delete_gimmick(self, k, i):
        def go():
            self._drop_gimmick(k, self.items(k)[i])
        self.edit('delete %s' % GM.TITLES[k], go)
        self.sel = None
        self.changed('selection')

    def _drop_gimmick(self, k, e):
        """a gimmick element out of the collision file (its values / power point with it)"""
        if True:
            i = next(j for j, o in enumerate(self.items(k)) if o is e)
            hz = GM.hazard(k, e)
            twins = []
            if hz == 'spring':
                twins = [GM._twin(self.doc.lvd, e, 'SPR')]
            elif hz in GM.HAZARDS_18.values():               # (1.8) its values point
                twins = [GM._twin(self.doc.lvd, e, GM.tag_code(e)[0])]
            elif hz == 'hurting damage shapes':
                twins = [GM._twin(self.doc.lvd, e, 'HRK')]
            self.items(k).pop(i)
            self.doc.scene.shifted(k, i)
            for twin in twins:
                if twin is not None and twin in self.doc.lvd.points and not any(
                        o is not e and o.subname[:12] == e.subname[:12] and GM.hazard(k, o) for o in self.items(k)):
                    j = self.doc.lvd.points.index(twin)      # (1.7) its power point goes with it
                    self.doc.lvd.points.pop(j)
                    self.doc.scene.shifted('gpt', j)

    # ------------------------------------------------------------ parts
    def part(self, name):
        return self.doc.parts[name]

    def transform_part(self, name, m, with_collision=True):
        """moves / rotates / scales a part's model (its vertices; for a part on bones, in its bones' space) and, with
        with_collision, (1.3) everything under it in the scene tree (its collision, models, spawns ...: in world
        space, on the z = 0 plane for the points)"""
        m = np.asarray(m, dtype=np.float64)

        def go():
            p = self.part(name)
            if AN.is_rig(p) and p.clipset.get('kind') == 'import':     # (1.13) on its imported skeleton
                self._move_rig(p, m, with_collision)
                return
            c0 = self._part_centre(p) if SC.out_of_plane(m) else None
            p.files['model.nud'] = FM.nud_transform(p.files['model.nud'], m)
            if with_collision:
                self._carry('part:' + name, m, c0)
        self.edit('move part %s' % name, go)

    def _bound_to(self, p):
        """(1.13) [(collision, its scene id, its bone name, its points where the game draws them at rest)] of the
        collisions bound to the part"""
        out = []
        bones = p.bones()
        ws = FM.bone_worlds(bones) if bones else []
        for c in self.doc.lvd.collisions:
            if SC.bound_part(self.doc, c) is p:
                j = SC.game_joint(c)
                if j < len(ws):
                    pts = SC.apply_2d(SC.game_transform(ws[j]), [(float(v[0]), float(v[1])) for v in c.verts])
                    out.append((c, 'col:' + c.name, bones[j].name, pts))
        return out

    def _move_rig(self, p, m, with_collision=True):
        """(1.13) a part on its imported skeleton moved / turned / scaled evenly (animimport.transform_rig); its bound
        collisions placed again on their bones where m puts them, the rest under it carried"""
        try:
            bound = self._bound_to(p)
            c0 = self._part_centre(p)
            AN.transform_rig(p, m)
        except AN.AnimImportError as e:
            raise EditError('%s: %s' % (p.name, e))
        if not with_collision:
            return
        mine = {nid for _c, nid, _b, _p in bound}
        m2 = SC.planar(m, c0)
        for d in self.doc.scene.descendants(self.doc, 'part:' + p.name):
            if d not in mine:
                self._carry_one(d, m, m2)
        for c, _nid, bone, pts in bound:
            SC.bind(c, p, bone, pts=SC.transform_points(SC.planar(m, c0), pts))
            C.refresh_normals(c)
            C.refresh_ledges(c)

    def _part_centre(self, p, m=None):
        """the part's middle (its bounds at frame 0; with m: before m moved it)"""
        from . import render as RD
        lo, hi = RD.PartModel(p).bounds(0)
        c = (lo + hi) / 2.0 if np.isfinite(lo).all() else np.zeros(3)
        if m is not None:
            c = np.linalg.solve(m, np.r_[c, 1.0])[:3]
        return c

    def _carry(self, nid, m, centre=None):
        """everything under nid moved by m (world space). (1.13) A turn out of the fighters' plane (about x / y) moves
        what is 2D (collision, points, shapes) by its planar part only (scene.planar): where the parent's middle goes,
        its turn about the view axis and its even scale; their shape is kept"""
        doc = self.doc
        m2 = m
        if SC.out_of_plane(m):
            k0, v0 = SC.kind(nid), SC.key(nid)
            c0 = centre if centre is not None else (self._part_centre(doc.parts[v0], m) if k0 == 'part' and
                                                    v0 in doc.parts else np.zeros(3))
            m2 = SC.planar(m, c0)
            flat = [d for d in doc.scene.descendants(doc, nid) if SC.kind(d) != 'part']
            if flat:
                self.log('turned out of the fighters\' plane: %d attached 2D object(s) (collision, points, shapes) '
                         'moved with it and turned about the view axis only, their shape kept (collision is 2D in '
                         'game)' % len(flat))
        for d in doc.scene.descendants(doc, nid):
            self._carry_one(d, m, m2)

    def _carry_one(self, d, m, m2=None):
        """(1.13) one node under a moved parent moved by m (a model) or m2 (what is 2D: m's planar part)"""
        doc = self.doc
        m2 = m if m2 is None else m2
        if True:
            k, v = SC.kind(d), SC.key(d)
            if k == 'part' and v in doc.parts and doc.parts[v].files.get('model.nud'):
                q = doc.parts[v]
                if AN.is_rig(q) and q.clipset.get('kind') == 'import':
                    self._move_rig(q, m, False)
                else:
                    q.files['model.nud'] = FM.nud_transform(q.files['model.nud'], m)
            elif k == 'col':
                ci = SC.col_index(doc, v)
                if ci is not None:
                    SC.transform_collision(doc.lvd.collisions[ci], m2)
            elif k in ('spawn', 'respawn'):
                pt = self.items(k)[int(v)]
                (x, y), = SC.transform_points(m2, [(pt.x, pt.y)])
                pt.x, pt.y = x, y
                pt.start = [x, y, pt.start[2] if len(pt.start) > 2 else 0.0]
            elif k == 'item':
                for sec in doc.lvd.items[int(v)].sections:
                    sec.points = SC.transform_points(m2, sec.points)
            elif k in SC.GIMMICK_KINDS:
                GM.transform(k, self.items(k)[int(v)], m2)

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
            dr0 = p.draw_range
            p.set_xmb(ch)
            if p.draw_range != dr0 or layer is not None:
                p.layer_set = True              # (1.13) drawn on the layer set (variants.far_parts), kept with the project
        if draw_range is not None and name in self.doc.parts and int(draw_range) != self.doc.parts[name].draw_range:
            from . import layerview as LYV      # (1.17) what the new draw range does in game
            for t in LYV.side_effects(self.doc, self, name, int(draw_range)):
                if 'light set changes' not in t:
                    self.log('NOTE: %s: %s' % (name, t))
        self.edit('part settings', go)

    def move_to_layer(self, names, dr):
        """(1.17) the parts moved to draw range dr (layerview.py: its model.xmb's draw range, with the layer's light set
        and drawing order), drawn on it at once (Part.layer_set); one undo step. Returns {name: [side effects]}"""
        from . import layerview as LYV
        if isinstance(names, str):
            names = [names]
        names = [n for n in names if n in self.doc.parts]
        if int(dr) not in LYV.MOVABLE:
            raise EditError('%s can\'t take models' % LYV.title(int(dr)))
        if not names:
            raise EditError('no model to move')
        notes = {n: LYV.side_effects(self.doc, self, n, int(dr)) for n in names}

        def go():
            for n in names:
                p = self.part(n)
                if not p.files.get('model.xmb'):
                    raise EditError('%s has no model.xmb (its layer can\'t be set)' % n)
                p.set_xmb(LYV.move_values(self.doc, p, int(dr)))
                p.layer_set = True
        self.edit('move %s to the %s' % (names[0] if len(names) == 1 else '%d models' % len(names),
                                         LYV.name(int(dr)).lower()), go)
        for n, lines in notes.items():
            for t in lines:
                self.log('NOTE: %s: %s' % (n, t))
        return notes

    def attached_nodes(self, name):
        """(1.13) what is attached to a model (under it in the scene tree; groups' contents too), models excepted"""
        sc = self.doc.scene
        return [d for d in sc.descendants(self.doc, 'part:' + name) if SC.kind(d) not in ('part', 'group')]

    def delete_part(self, name, with_attached=False):
        """the part; (1.13) with_attached: what is attached to it too (its collisions, gimmicks, points), else they stay
        (at the top level)"""
        def go():
            if with_attached:
                doc = self.doc
                objs = []
                for d in self.attached_nodes(name):
                    k, v = SC.kind(d), SC.key(d)
                    if k == 'col':
                        ci = SC.col_index(doc, v)
                        if ci is not None:
                            objs.append(('col', doc.lvd.collisions[ci], d))
                    elif k in SC.GIMMICK_KINDS or k in ('spawn', 'respawn', 'item'):
                        objs.append((k, self.items(k)[int(v)], d))
                for k, e, d in objs:
                    if k == 'col':
                        ci = next(j for j, c in enumerate(doc.lvd.collisions) if c is e)
                        doc.lvd.collisions.pop(ci)
                        doc.scene.removed(doc, d)
                    elif k in SC.GIMMICK_KINDS:
                        if any(o is e for o in self.items(k)):
                            self._drop_gimmick(k, e)
                    else:
                        j = next(j for j, o in enumerate(self.items(k)) if o is e)
                        self.items(k).pop(j)
                        doc.scene.shifted(k, j)
            for c in self.doc.part_collisions(name):
                if C.rigged(c) and c.subname == name:
                    SC.unbind(c)             # its link would name a folder the stage no longer has
            p = self.doc.parts.pop(name)
            self.doc.scene.removed(self.doc, 'part:' + name)
            lv = self.doc.lvd                    # (1.9) its play settings point goes with it
            for i in reversed(range(len(lv.points))):
                if GM.hazard('gpt', lv.points[i]) == GM.ANIM_SETTINGS and GM.hazard_name(lv.points[i]) == name:
                    lv.points.pop(i)
                    self.doc.scene.shifted('gpt', i)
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

        self.edit('rename part', self._rename, name, new)
        self.sel = ('part', new)

    def _rename(self, name, new):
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
                self.doc.scene.rename('part:' + name, 'part:' + new)
                if p.keyed:
                    self._rebake(p)          # (1.5) its .omo is named after its folder
                elif AN.is_rig(p):
                    AN.write(p)              # (1.13) its clip, named after its folder
            else:
                parts[k] = p
        self.doc.parts = parts

    def import_model(self, scene, opts, at=None, rig=None):
        """(1.12) at (x, y): the model's middle put there (its own origin can be anywhere: an offset origin used to put
        it far from the spot clicked, out of view). (1.13) rig: the file's skeleton and clips (animimport.read; None:
        read here when opts.animate), kept as its bones and .omo"""
        if rig is None and getattr(opts, 'animate', False) and getattr(scene, 'path', None):
            try:
                rig = AN.read(scene)
            except AN.AnimImportError as e:
                self.log('NOTE: its animation could not be read (%s): imported still' % e)
                rig = None
        try:
            part = MB.build_part(self.doc, scene, opts, self.log, rig=rig)
        except AN.AnimImportError as e:
            raise EditError(str(e))
        if at is not None:
            from . import render as RD
            lo, hi = RD.PartModel(part).bounds(0)
            if np.isfinite(lo).all() and np.isfinite(hi).all():
                m = np.eye(4)
                m[0, 3] = float(at[0]) - (lo[0] + hi[0]) / 2.0
                m[1, 3] = float(at[1]) - (lo[1] + hi[1]) / 2.0
                if AN.is_rig(part):
                    AN.transform_rig(part, m)
                else:
                    part.files['model.nud'] = FM.nud_transform(part.files['model.nud'], m)

        def go():
            self.doc.parts[part.name] = part
            if AN.is_rig(part):                     # (1.13) once: its play settings point
                self._anim_point(part)
        self.edit('import %s' % part.name, go)
        self.sel = ('part', part.name)
        self.changed('selection')
        return part.name

    def stage_size(self):
        """(1.12) the stage's play area's size: its collision's (else its camera box's) width and height"""
        pts = [(float(v[0]), float(v[1])) for c in self.doc.lvd.collisions for v in c.verts]
        if pts:
            a = np.array(pts)
            return float(np.ptp(a[:, 0])), float(np.ptp(a[:, 1]))
        if self.doc.lvd.camera:
            b = self.doc.lvd.camera[0]
            return float(b.right - b.left), float(b.top - b.bottom)
        return 200.0, 100.0

    def size_ratio(self, name):
        """(1.12) the part's width over the stage's (1: as wide), None without a size"""
        from . import render as RD
        lo, hi = RD.PartModel(self.part(name)).bounds(0)
        if not (np.isfinite(lo).all() and np.isfinite(hi).all()):
            return None
        w = float(max(hi[0] - lo[0], hi[1] - lo[1]))
        sw = max(self.stage_size()) or 1.0
        return w / sw if w > 0 else None

    def fit_to_stage(self, name, fraction=0.8):
        """(1.12) the part scaled about its middle to `fraction` of the stage's width (its collision with it)"""
        from . import render as RD
        lo, hi = RD.PartModel(self.part(name)).bounds(0)
        w = float(max(hi[0] - lo[0], hi[1] - lo[1]))
        if not w > 0:
            raise EditError('%s has no size to fit' % name)
        k = fraction * max(self.stage_size()) / w
        c = (lo + hi) / 2.0
        m = np.eye(4)
        m[:3, :3] *= k
        m[:3, 3] = c[:3] - k * c[:3]
        self.transform_part(name, m)
        return k

    def copy_parts(self, src, names, with_collisions=True, extra=(), at=None, gimmicks=()):
        """(1.11) at (x, y): the parts put there (their middle; their collision with them), not where they sat on
        their stage, but those whose collision follows their animation (moving platforms: their place is their
        animation's), which keep theirs. (1.12) gimmicks: the parts (of names) whose paired gimmick comes too
        (pairs.find: a ladder, a spring, water, a conveyor, damage shapes as the clone tool makes them; the barrel
        cannon's and the tornado's own flows), placed with the part: a part its stage's code draws at the gimmick's
        place is moved there first, then both by the click's offset. One undo step"""
        from . import pairs as PR
        want = {n: PR.find(src, n) for n in gimmicks if n in names}
        missing = [n for n, p in want.items() if p is None]
        if missing:
            raise EditError('no gimmick is paired with %s on %s' % (', '.join(missing), src.name))
        special = {p.special for p in want.values() if p.special}
        plain = [n for n in names if not (want.get(n) and want[n].special) and
                 not ('barrel' in special and PR.row(src.name, n) and PR.row(src.name, n)[2] == 'barrel cannon') and
                 not ('tornado' in special and n in GM.TORNADO_PARTS)]
        hy = self._hyrule(src) if 'tornado' in special else None

        def go():
            rep = CP.copy_parts(self.doc, src, plain, with_collisions, extra, self.log)
            new_of = dict(rep['parts'])
            for n, p in want.items():
                if p.code_place and n in new_of:          # where its stage's code draws it (with its gimmick)
                    CP.move_part(self.doc, new_of[n], *p.code_place)
            rep['offset'] = (0.0, 0.0)
            if at is not None:
                rep['placed'], rep['kept'] = CP.place_copied(self.doc, src, rep, at)
                if rep['kept']:
                    self.log('kept where they were (their collision follows their animation): %s'
                             % ', '.join(rep['kept']))
            dx, dy = rep['offset']
            rep['gimmicks'] = []
            lv = self.doc.lvd
            for n, p in want.items():
                if p.special == 'barrel':
                    bx, by = (at if at is not None else (0.0, 0.0))
                    rep['gimmicks'].append((n, [self._barrel_go(src, float(bx), float(by))]))
                elif p.special == 'tornado':
                    if at is not None:
                        tx, ty = float(at[0]), float(at[1])
                    else:
                        sg = hy['segments'][0] if hy['segments'] else (-60.0, 0.0, 60.0, 0.0)
                        tx, ty = (sg[0] + sg[2]) / 2.0, (sg[1] + sg[3]) / 2.0
                    rep['gimmicks'].append((n, [self._tornado_go(src, hy, tx, ty)]))
                elif p.damage:
                    rep['gimmicks'].append((n, PR.add_damage(lv, src, p, new_of.get(n, n), dx, dy)))
                else:
                    rep['gimmicks'].append((n, PR.add_rect_hazards(lv, p, dx, dy)))
                    # (1.13) attached to the copied model (the magnet): it moves / turns / is deleted with it
                    for g in rep['gimmicks'][-1][1]:
                        if isinstance(g, tuple) and len(g) == 2 and g[0] in SC.GIMMICK_KINDS and \
                                new_of.get(n) in self.doc.parts:
                            self.doc.scene.data['parent']['%s:%d' % g] = 'part:' + new_of[n]
                self.log('  its gimmick: %s (%s)' % (p.label, p.how))
            return rep
        return self.edit('copy %d part(s) from %s%s' % (len(names), src.name,
                                                        ' with %d gimmick(s)' % len(want) if want else ''), go)

    def background_copy(self, name, layer):
        part = MB.background_copy(self.doc, self.part(name), layer, self.log)
        self.edit('background copy of %s' % name, lambda: self.doc.parts.__setitem__(part.name, part))
        self.sel = ('part', part.name)
        return part.name

    def collision_from_part(self, name, ledges=True, kind=0, drop=False, frame=0):
        """the part's model cut at z = 0, as new collisions (a starting point)"""
        from . import render as RD
        pm = RD.PartModel(self.part(name))
        if AN.is_rig(self.part(name)) and self.part(name).clipset.get('kind') == 'import' and pm.bones:
            return self._rig_collision(name, pm, ledges, kind, drop)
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

    def _rig_collision(self, name, pm, ledges=True, kind=0, drop=False):
        """(1.13) an animated import's collision: its meshes cut at z = 0 in their rest pose, bone by bone (a skinned
        triangle goes with its first corner's heaviest bone), each outline bound to its bone (it follows it in game,
        Sm4shCloneTool 2.5's stage motion) and put under the part in the scene tree"""
        p = self.part(name)
        ws = FM.bone_worlds(pm.bones)
        groups = {}
        for b in pm.batches:
            v = b.verts[:, :3].astype(np.float64)
            tri = b.idx.astype(np.int64).reshape(-1, 3)
            if b.skin is not None:
                ids, w = b.skin
                top = ids[np.arange(len(ids)), np.argmax(w, axis=1)]
                for bi in np.unique(top[tri[:, 0]]):
                    sel = tri[top[tri[:, 0]] == bi]
                    groups.setdefault(int(bi), []).append((v, sel))
            elif 0 <= b.bone < len(ws):
                m = ws[b.bone]
                groups.setdefault(b.bone, []).append((v @ m[:3, :3].T + m[:3, 3], tri))
            else:
                groups.setdefault(-1, []).append((v, tri))
        cut = []
        for bi, items in sorted(groups.items()):
            pos = np.concatenate([v for v, _t in items])
            off, idx = 0, []
            for v, t in items:
                idx.append(t.reshape(-1) + off)
                off += len(v)
            ch = SL.outlines(pos, np.concatenate(idx))
            if ch:
                cut.append((bi, ch))
        if not cut:
            raise EditError('%s does not cross the z = 0 plane (the fighters\' plane) at rest: move it there first'
                            % name)

        def go():
            sc = self.doc.scene
            out = []
            for bi, ch in cut:
                new = SL.to_collisions(self.doc.lvd, ch, ledges=ledges, kind=kind, drop=drop)
                for c in new:
                    nid = 'col:' + c.name
                    sc.data['parent'][nid] = 'part:' + name
                    if bi >= 0:
                        bone = pm.bones[bi].name
                        SC.bind(c, p, bone)
                        sc.data['bone'][nid] = bone
                    out.append(c)
            return out
        new = self.edit('collision from %s' % name, go)
        self.log('collision from %s: %d chain(s) on %d bone(s), bound to them (they follow them in game; check the '
                 'ledges, surfaces and drop-through platforms)' % (name, len(new), len(cut)))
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

    # ------------------------------------------------------------ (1.15) the Stage Builder's parts (builder.py)
    builder_data = ''                        # the game data folder (the StageEdit folder's models and textures)

    def builder(self):
        return BU.data(self.doc, create=True)

    def _builder_edit(self, label, fn):
        """fn(data) changes the builder's items; what they make is made again: one undo step"""
        from . import buildmake as BM
        out = {}
        keep = self.sel

        def go():
            d = BU.data(self.doc, create=True)

            def change():
                out['r'] = fn(d)
            self.edit(label, change)
            BM.remove_made(self)
            out['notes'] = BM.make(self, self.builder_data)
            self.sel = keep if self._valid(keep) and (keep[0] == 'builder' or keep[0] == 'part' and not
                                                      BU.is_made_part(keep[1])) else None   # (not what was made last)
        self.compound(label, go)
        for n in out.get('notes', []):
            self.log('NOTE: ' + n)
        self.changed('builder')
        return out.get('r')

    def builder_settings(self, **kw):
        """the set (0-4), the size (0-2), the music id"""
        bad = set(kw) - {'set', 'size', 'music'}
        if bad:
            raise EditError('no Stage Builder setting %s' % ', '.join(sorted(bad)))

        def fn(d):
            if 'set' in kw and not 0 <= int(kw['set']) < len(BU.SETS):
                raise EditError('no set %r (1 - %d)' % (kw['set'], len(BU.SETS)))
            if 'size' in kw and not 0 <= int(kw['size']) < len(BU.SIZES):
                raise EditError('no size %r' % (kw['size'],))
            for k, v in kw.items():
                d[k] = int(v)
        return self._builder_edit('Stage Builder: %s' % ', '.join(sorted(kw)), fn)

    def builder_stroke(self, kind, pts, radius=None, look=0, erase=False, into=None, cap='round'):
        """a pen stroke: kind 'ground' (look 0-4) / 'lava'; it joins the item of that kind (and look) it touches
        (into: that item's id), else makes a new one; erase: it cuts every ground and lava it touches. Returns the
        item's id (erase: the ids cut)"""
        pts = [[round(float(x), 3), round(float(y), 3)] for x, y in pts]
        if not pts:
            raise EditError('a stroke needs a point')
        r = float(radius if radius is not None else BU.PENS[1][1])
        if r <= 0:
            raise EditError('a pen needs a size')
        stroke = {'r': r, 'pts': pts}
        if cap == 'square':
            stroke['cap'] = 'square'
        if erase:
            stroke['erase'] = True

        def touches(it):
            b = BU.bounds(it)
            if b is None:
                return False
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            if min(xs) - r > b[2] or max(xs) + r < b[0] or min(ys) - r > b[3] or max(ys) + r < b[1]:
                return False
            dense = [pts[0]]                         # the stroke every half pen width
            for a, c in zip(pts[:-1], pts[1:]):
                k = max(1, int(math.dist(a, c) / max(0.5, r * 0.5)))
                dense += [(a[0] + (c[0] - a[0]) * t / k, a[1] + (c[1] - a[1]) * t / k) for t in range(1, k + 1)]
            for poly in BU.outlines(it):
                for x, y in dense:
                    if BU.point_in(poly, x, y):
                        return True
                    for q0, q1 in zip(poly, poly[1:] + poly[:1]):
                        if C.nearest_on_segment((x, y), q0, q1)[1] <= r + 0.5:
                            return True
            return False

        def fn(d):
            if erase:
                hit = [it for it in d['items'] if it['kind'] in ('ground', 'lava') and touches(it)]
                for it in hit:
                    it['strokes'].append(dict(stroke))
                return [it['id'] for it in hit]
            if kind not in ('ground', 'lava'):
                raise EditError('a pen draws ground or lava, not %r' % (kind,))
            if into is not None:
                it = next((x for x in d['items'] if x['id'] == into), None)
                if it is None:
                    raise EditError('no Stage Builder item %r' % (into,))
            else:
                it = next((x for x in d['items'] if x['kind'] == kind and (kind != 'ground' or
                           int(x.get('look', 0)) == int(look)) and touches(x)), None)
            if it is None:
                if len(d['items']) >= BU.MAX_OBJECTS:
                    raise EditError('the game\'s builder holds %d objects' % BU.MAX_OBJECTS)
                it = BU.new_item(d, kind, **({'look': int(look)} if kind == 'ground' else {}))
            it['strokes'].append(stroke)
            return it['id']
        return self._builder_edit('Stage Builder: %s' % ('erase' if erase else 'draw %s' % kind), fn)

    def builder_add(self, kind, x, y, size=0, **kw):
        """a moving floor (x2, y2 its end: default 60 to the right), a spring or a cannon (angle, degrees) at (x, y)"""
        if kind not in ('floor', 'spring', 'cannon'):
            raise EditError('the builder places moving floors, springs and cannons, not %r' % (kind,))

        def fn(d):
            if len(d['items']) >= BU.MAX_OBJECTS:
                raise EditError('the game\'s builder holds %d objects' % BU.MAX_OBJECTS)
            extra = {}
            if kind == 'floor':
                extra = {'x2': float(kw.get('x2', float(x) + 60.0)), 'y2': float(kw.get('y2', float(y)))}
            if kind == 'cannon':
                extra = {'angle': float(kw.get('angle', 0.0))}
            it = BU.new_item(d, kind, size=1 if int(size) else 0, x=float(x), y=float(y), **extra)
            return it['id']
        iid = self._builder_edit('Stage Builder: add %s' % BU.KIND_TITLES[kind].lower(), fn)
        self.sel = ('builder', iid)
        self.changed('selection')
        return iid

    def builder_set(self, iid, **kw):
        """an item's values: x, y, x2, y2, angle, size, look, ledges"""
        ok = {'x', 'y', 'x2', 'y2', 'angle', 'size', 'look', 'ledges'}
        bad = set(kw) - ok
        if bad:
            raise EditError('no Stage Builder value %s' % ', '.join(sorted(bad)))

        def fn(d):
            it = next((x for x in d['items'] if x['id'] == iid), None)
            if it is None:
                raise EditError('no Stage Builder item %r' % (iid,))
            for k, v in kw.items():
                if k in ('look',) and it['kind'] != 'ground' or k == 'ledges' and it['kind'] != 'ground':
                    raise EditError('%s has no %s' % (BU.title(it), k))
                if k in ('x2', 'y2') and it['kind'] != 'floor' or k == 'angle' and it['kind'] != 'cannon':
                    raise EditError('%s has no %s' % (BU.title(it), k))
                if k in ('x', 'y') and it['kind'] in ('ground', 'lava'):
                    raise EditError('move a drawn shape with builder_move')
                if k == 'look' and not 0 <= int(v) < len(BU.LOOKS):
                    raise EditError('no look %r (1 - %d)' % (v, len(BU.LOOKS)))
                it[k] = bool(v) if k == 'ledges' else int(v) if k in ('size', 'look') else float(v)
        return self._builder_edit('Stage Builder: %s' % ', '.join(sorted(kw)), fn)

    def builder_move(self, iid, dx, dy, handle=None):
        """an item moved by (dx, dy): a drawn shape its strokes, a part its place (handle 'end': a moving floor's end
        alone)"""
        def fn(d):
            it = next((x for x in d['items'] if x['id'] == iid), None)
            if it is None:
                raise EditError('no Stage Builder item %r' % (iid,))
            if it['kind'] in ('ground', 'lava'):
                for s in it['strokes']:
                    s['pts'] = [[p[0] + dx, p[1] + dy] for p in s['pts']]
                it['poly'] = [[[p[0] + dx, p[1] + dy] for p in poly] for poly in it.get('poly', [])]
                return
            if handle != 'end':
                it['x'] += dx
                it['y'] += dy
            if it['kind'] == 'floor':
                it['x2'] += dx
                it['y2'] += dy
        return self._builder_edit('Stage Builder: move', fn)

    def builder_delete(self, iid):
        def fn(d):
            n = len(d['items'])
            d['items'] = [x for x in d['items'] if x['id'] != iid]
            if len(d['items']) == n:
                raise EditError('no Stage Builder item %r' % (iid,))
        self._builder_edit('Stage Builder: delete', fn)
        if self.sel and self.sel[0] == 'builder':
            self.sel = None
            self.changed('selection')

    def builder_import(self, raw, replace=True):
        """(1.15) a Stage Builder block (the game's format; or its holder as the game keeps it in memory) read into the
        builder: its grounds and lava as outlines (draw / erase on them), its parts as items"""
        sset, size, music, blk = BU.read_holder(raw)
        try:
            got = BU.from_block(blk)
        except (BU.BuilderError, Exception) as e:      # noqa: BLE001
            raise EditError('not a Stage Builder block: %s' % e)

        def fn(d):
            if replace:
                d['items'] = []
            base = d['next']
            for it in got['items']:
                it['id'] = base + it['id']
                d['items'].append(it)
            d['next'] = max([x['id'] for x in d['items']] + [0]) + 1
            if sset is not None and sset < len(BU.SETS):
                d['set'] = int(sset)
            if size is not None and size < len(BU.SIZES):
                d['size'] = int(size)
            if music is not None:
                d['music'] = int(music)
            return len(got['items'])
        return self._builder_edit('Stage Builder: open a block', fn)

    def builder_export(self):
        """the builder's items as the game's block (bytes)"""
        try:
            return BU.to_block(self.builder())
        except BU.BuilderError as e:
            raise EditError(str(e))

    def builder_remake(self):
        from . import buildmake as BM
        BM.generate(self, self.builder_data, 'Stage Builder: make again')

    def builder_apply_size(self):
        """the size's camera box, blast zone and respawns (StageEdit0N.lvd from the data folder) on the stage"""
        from . import buildmake as BM
        size = int(self.builder().get('size', 1))
        p = os.path.join(BM.stageedit_folder(self.builder_data), 'common', 'param', BU.SIZES[size][1])
        if not os.path.exists(p):
            raise EditError('%s isn\'t in the game data folder (stage/other/StageEdit/common/param)' % BU.SIZES[size][1])
        src = GM.LVD()
        src.read(open(p, 'rb').read())

        def go():
            lv = self.doc.lvd
            for k in ('camera', 'blast'):
                for mine, theirs in zip(getattr(lv, k), getattr(src, k)):
                    mine.left, mine.right, mine.top, mine.bottom = theirs.left, theirs.right, theirs.top, theirs.bottom
            for mine, theirs in zip(lv.respawns, src.respawns):
                mine.x, mine.y = theirs.x, theirs.y
        self.edit('Stage Builder: the %s size\'s camera, blast zone and respawns' % BU.SIZES[size][0].lower(), go)

    # ------------------------------------------------------------ (1.5) keyframes
    def keyed_part(self, name):
        p = self.part(name)
        if not p.keyed:
            raise EditError('%s isn\'t animated with keys yet (Animate with keys)' % name)
        return p

    def _rebake(self, p):
        """the part's .omo written again from its keys (named after its folder; a part's other .omo replaced). No key:
        no .omo (the part stays at rest). (1.9) Its material / visibility keys as its model.mta (none: the model.mta
        goes once it was the keys'), and its play settings point `_tag_ANMnnnn_<folder>` (once, or a start other than
        the match's) written / removed"""
        data = KF.bake(p.keys, p.bones())
        p.anims = {n: b for n, b in p.anims.items() if not n.lower().endswith('.omo')}
        if data is not None:
            p.anims[KF.omo_name(p)] = data
        mta = KF.bake_mta(p.keys, p)
        if mta is not None:
            p.files['model.mta'] = mta
            p.keys['mta'] = True
        elif p.keys.get('mta'):
            p.files.pop('model.mta', None)
            p.keys.pop('mta', None)
        self._anim_point(p)

    def _anim_number(self, p):
        a = p.keys if p.keyed else p.clipset              # (1.13) a part's clips have their number too
        if not a.get('number'):
            used = {q.keys.get('number') for q in self.doc.parts.values() if q.keyed and q is not p}
            used |= {q.clipset.get('number') for q in self.doc.parts.values() if not q.keyed and AN.is_rig(q) and
                     q is not p}
            used |= {int(x.subname[8:12]) for x in self.doc.lvd.points if GM.tag_code(x) and
                     GM.tag_code(x)[0] == 'ANM'}
            n = 1
            while n in used:
                n += 1
            a['number'] = n
        return a['number']

    def _anim_point(self, p):
        """(1.9) the part's `_tag_ANMnnnn_<folder>` point as its keys say (x the event, y its value, z 1 once), or none
        when it plays from the match's start and loops (as every part does in game)"""
        lv = self.doc.lvd
        n = self._anim_number(p)
        pl = AN.play(p) or {'mode': 'loop'}              # (1.13) keys, or a part's clips (Loop / Once)
        mine = '_tag_ANM%04d' % n
        keep = None
        for i in reversed(range(len(lv.points))):
            e = lv.points[i]
            if e.subname[:12] == mine or (GM.hazard('gpt', e) == GM.ANIM_SETTINGS and GM.hazard_name(e) == p.name):
                if keep is None and KF.needs_point(pl) and e.subname[:12] == mine:
                    keep = e
                    continue
                lv.points.pop(i)
                self.doc.scene.shifted('gpt', i)
        if not KF.needs_point(pl) and not self._logic_names(p.name):
            return
        st = KF.start(pl)
        xyz = (float(KF.EVENT_CODES[st['event']]), float(st['value']),
               (1.0 if pl.get('mode') == 'once' else 0.0) + (2.0 if KF.restarts(pl) else 0.0))   # (1.10) bit 1
        if keep is None:
            keep = GM.new_point('%s_%s' % (mine, p.name), 0.0, 0.0, 0.0, code='ANM', n=n)
            lv.points.append(keep)
        keep.subname = '%s_%s' % (mine, p.name)
        GM._with_xyz(keep, xyz)

    def _logic_names(self, name):
        """(1.11) whether the Logic tab's rules name the part's animation (it keeps its `_tag_ANM` point)"""
        from . import logic as LGX
        try:
            return name in LGX.referenced_anims(LGX.read(self.doc))
        except LGX.LogicError:
            return False

    # ------------------------------------------------------------ (1.11) the view: layouts, Smashville's guests
    def set_view(self, label, fn):
        """a change of the editor's view of the stage (kept with the project, never written to the stage): one undo
        step"""
        return self.edit(label, fn)

    def set_stage_set(self, name):
        """(1.13) which set of a stage made of sets is shown and edited (other/StageEdit's s01 - s05; the editor's
        view: every set is written as it is)"""
        if name not in getattr(self.doc, 'sets', []):
            raise EditError('the stage has no set %s' % name)
        self.doc.load_set(name)
        self.doc.scene.sync(self.doc)
        self.sel, self.multi = None, []
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.changed()

    def show_code_placed(self, on):
        """(1.13) the parts the stage's own code places (and the editor hasn't traced) shown at their files' place (the
        origin, mostly) or hidden, as they are by default (placement.code_placed); the editor's view, one undo step"""
        from . import placement as PL
        ids = {'part:' + n for n in PL.code_placed(self.doc)}

        def go():
            sc = self.doc.scene.data
            hid = set(sc['hidden'])
            sc['hidden'] = sorted((hid - ids) if on else (hid | ids))
        self.set_view('%s the code-placed parts' % ('show' if on else 'hide'), go)
        return sorted(ids)

    def attach_track(self, tr):
        """(1.14) the stage's preview track (stagesim.Track, or None to drop it): the parts its code moves, hides or
        copies are drawn as the track says (placement.track_poses); those 1.13 hid by default (code-placed, at the
        origin) are shown again, the others stay as they were. Not an edit (the view only)"""
        from . import placement as PL
        before = set(PL.code_placed(self.doc))
        self.doc.preview_track = tr
        self._forms_apply()
        PL.apply(self.doc)
        after = set(PL.code_placed(self.doc))
        sc = self.doc.scene.data
        hid = set(sc['hidden'])
        freed = {'part:' + n for n in before - after}
        back = {'part:' + n for n in after - before}
        sc['hidden'] = sorted((hid - freed) | back)
        self.changed()
        return sorted(n[5:] for n in freed)

    # ------------------------------------------------------------ (1.16) forms, areas, rooms and events (forms.py)
    def forms(self):
        """[forms.Entry] of the stage (from its preview track; cached on it)"""
        from . import forms as FO
        tr = getattr(self.doc, 'preview_track', None)
        key = (id(tr), getattr(self.doc, 'name', ''))
        c = getattr(self.doc, '_forms_cache', None)
        if c is None or c[0] != key:
            c = (key, FO.entries(self.doc, tr))
            self.doc._forms_cache = c
        return c[1]

    def _forms_apply(self):
        from . import forms as FO
        es = self.forms()
        self.doc.forms_hidden = FO.hidden_parts(self.doc, es)
        tr = getattr(self.doc, 'preview_track', None)
        if tr is not None:
            tr.set_skip(FO.skip_spans(self.doc, es))

    def set_form_shown(self, key, on):
        """(1.16) a form / area / room / event shown or not (the editor's view, kept with the project): off, its parts
        aren't drawn and (a form) its frames are left out of the playback; one undo step"""
        from . import forms as FO
        if key not in {e.key for e in self.forms()}:
            raise EditError('the stage has no form or event %r' % key)

        def go():
            FO.set_off(self.doc, key, not on)
            self._forms_apply()
        return self.set_view('%s %s' % ('show' if on else 'hide', key), go)

    def form_frame(self, key):
        """(1.16) the played frame where the form / event first comes in the track (None: not in it)"""
        e = next((e for e in self.forms() if e.key == key), None)
        tr = getattr(self.doc, 'preview_track', None)
        if e is None or tr is None or not e.spans:
            return None
        for a, b in e.spans:
            p = tr.played(a)
            if tr.real(p) >= a and tr.real(p) < b:
                return p
        return None

    def live_layout(self, frame):
        """(1.16) {'record', 'mask', 'area', 'file'} live at the played frame (None: no track or no switches)"""
        from . import forms as FO
        tr = getattr(self.doc, 'preview_track', None)
        if tr is None or not tr.frames or 'record' not in tr.lvd:
            return None
        st = tr.lvd_at(frame)
        st['file'] = FO.lvd_name(self.doc, st.get('record'))
        return st

    def set_state(self, title, part):
        """(1.12) which part of a group of states is shown (variants.groups; the editor's view)"""
        from . import variants as VR
        self.set_view('show the state %s' % part, lambda: VR.set_state(self.doc, title, part))

    def set_course(self, name):
        """(1.11) the course shown on a stage made of course pieces (Mario Maker: layouts.courses)"""
        from . import layouts as LY
        if name not in LY.courses(self.doc):
            raise EditError('no course %r (%s)' % (name, ', '.join(LY.courses(self.doc)) or 'this stage has none'))
        return self.set_view('show the course %s' % name,
                             lambda: self.doc.scene.data['view'].__setitem__('course', name))

    def set_layout_file(self, rel):
        """(1.11) the collision file edited and drawn (View > Layout): the undo history starts again (it held the
        other file)"""
        from . import layouts as LY
        try:
            done = LY.switch_lvd(self.doc, rel)
        except ValueError as e:
            raise EditError(str(e))
        if done:
            self.undo_stack.clear()
            self.redo_stack.clear()
            self.sel = None
            self.dirty = True
            self.log('now editing %s (the undo history starts again)' % rel)
            self.changed()
        return done

    def set_village_set(self, k):
        """(1.11) which of Smashville's 25 guest sets the editor shows (placement.village); the guests of the others
        hidden, the set's shown"""
        from . import placement as PL
        v = PL.village(self.doc)
        if v is None:
            raise EditError('this stage has no guests (Smashville\'s)')
        if not 0 <= int(k) < len(v['sets']):
            raise EditError('Smashville has guest sets 1 to %d' % len(v['sets']))

        def go():
            sc = self.doc.scene.data
            old, _o = PL.guest_poses(self.doc)
            sc['view']['village_set'] = int(k)
            shown, others = PL.guest_poses(self.doc)
            hid = set(sc['hidden']) - {'part:' + n for n in list(old) + list(shown) + others}
            sc['hidden'] = sorted(hid | {'part:' + n for n in others})
            PL.apply(self.doc)
        return self.edit('show Smashville\'s guest set %d' % (int(k) + 1), go)

    # ------------------------------------------------------------ (1.11) the stage's logic (logic.py)
    def logic(self):
        """the rules the stage's collision file holds (logic.read)"""
        from . import logic as LGX
        try:
            return LGX.read(self.doc)
        except LGX.LogicError as e:
            raise EditError(str(e))

    def set_logic(self, logic, label='edit the logic'):
        """the rules written into the stage's collision file (its `_tag_LGC` points, one undo step); the keyed parts
        the rules name keep their `_tag_ANM` point"""
        from . import logic as LGX
        import copy as _copy
        lg = _copy.deepcopy(logic)

        def go():
            try:
                n = LGX.write(self.doc, lg)
            except (LGX.LogicError, KeyError, ValueError, TypeError) as e:
                raise EditError(str(e))
            for p in self.doc.parts.values():
                if p.keyed:
                    self._anim_point(p)
            return n
        return self.edit(label, go)

    def add_logic_preset(self, key, x=0.0, y=0.0):
        """(1.11) a ready-made rule set added to the logic (logic.PRESETS), on the stage's own hazards; a trigger area
        it needs is made at (x, y). Raises EditError naming what else the stage needs first"""
        from . import logic as LGX
        rules, variables, timers, need = LGX.preset(key, self.doc)
        hard = [n for n in need if 'made for you' not in n]
        if hard:
            raise EditError('this preset needs %s first' % '; '.join(hard))
        lg = self.logic()

        def go():
            if any('trigger area' in n for n in need):
                w, h = GM.HAZARD_SIZES[GM.TRIGGER_AREA]
                k = GM.next_number(self.doc.lvd, 'ARE')
                self.doc.lvd.shapes.append(GM.new_rect('_tag_ARE%04d_Area' % k, x - w / 2, x + w / 2, y - h / 2,
                                                       y + h / 2, 'ARE', k))
            r2, v2, t2, _n = LGX.preset(key, self.doc)
            merged = LGX.merge(lg, r2, v2, t2)
            LGX.write(self.doc, merged)
            for p in self.doc.parts.values():
                if p.keyed:
                    self._anim_point(p)
            return merged
        return self.edit('add the preset: %s' % dict((k, t) for k, t, _d in LGX.PRESETS)[key], go)

    def set_start(self, name, event=None, value=None, preview=None, restart=None):
        """(1.9) when the part's animation starts: event (keyframes.EVENTS: the match's start, after a time in seconds,
        a fighter touching area n / landing on platform n, the 1.8 hazard of code n set off, animation n ended, (1.10)
        an item touching area n), its value, and the frame the editor's preview starts it on for an event it can't
        see; (1.10) restart: it starts again from frame 0 each time its event comes again"""
        if event is not None and event not in KF.EVENTS:
            raise EditError('no event %r (%s)' % (event, ', '.join(KF.EVENTS)))

        def fn(p, a):
            st = KF.start(a)
            if event is not None:
                st['event'] = event
            if value is not None:
                v = float(value)
                if not math.isfinite(v) or v < 0:
                    raise EditError('the event\'s value: a number from 0')
                st['value'] = v
            if preview is not None:
                st['preview'] = max(0, int(preview))
            if restart is not None:
                st['restart'] = bool(restart)
            a['start'] = st
        return self._key_edit('start of %s: %s' % (name, KF.EVENT_TITLES.get(event, 'restarts' if restart is not None
                                                                         else 'value')), name, fn)

    def add_trigger_area(self, x, y):
        """(1.9) an area `_tag_AREnnnn_Area` around (x, y) whose touch starts the animations waiting for it"""
        w, h = GM.HAZARD_SIZES[GM.TRIGGER_AREA]
        lv = self.doc.lvd

        def make():
            n = GM.next_number(lv, 'ARE')
            return GM.new_rect('_tag_ARE%04d_Area' % n, x - w / 2, x + w / 2, y - h / 2, y + h / 2, 'ARE', n)
        return self._add_shape('add a trigger area', make)

    def animate_part(self, name, pivot=None, length=KF.DEFAULT_LENGTH, mode='loop'):
        """(1.5) a part made ready for keys, as the game's animated parts are: a dyr_ folder (renamed: stc_X -> dyr_X),
        a skeleton (an imported / still model gets a one-bone skeleton at the pivot, its meshes put on that bone in
        its space: the model doesn't move), and the collision under it in the scene tree bound to it (it moves with
        it in game). Its animation starts empty (no key: a copied part's own animation plays until the first key).
        One undo step; returns the part's (new) name"""
        p = self.part(name)
        if p.keyed:
            return name
        if mode not in KF.GAME_MODES:
            raise EditError('no play mode %r' % mode)
        if not p.files.get('model.nud'):
            raise EditError('%s has no model.nud' % name)
        if any(KF.needs_skeleton(p)):
            piv = [float(v) for v in (pivot if pivot is not None else KF.centre(p))]
        else:                                # on its skeleton already: its first bone is the pivot
            w = FM.bone_worlds(p.bones())[0]
            piv = [float(w[0, 3]), float(w[1, 3]), float(w[2, 3])]
        new = KF.dyr_name(name)
        if new != name and new in self.doc.parts:
            new = self.doc.unique_part_name(new)
        out = {}

        def go():
            part = self.part(name)
            done = KF.give_skeleton(part, piv) if any(KF.needs_skeleton(part)) else []
            if new != name:
                self._rename(name, new)
                done.append('its folder renamed %s (the game\'s animated parts are dyr_ folders)' % new)
            part.keys = KF.new(length, mode, piv)
            if KF.unique_material_hashes(part):         # (1.9) each material its own (material keys)
                done.append('its materials given their own hashes (for material keys)')
            self._anim_number(part)
            sc = self.doc.scene
            bound = []
            for d in sc.descendants(self.doc, 'part:' + new):
                if SC.kind(d) != 'col':
                    continue
                up = next((a for a in sc.ancestors(d) if SC.kind(a) != 'group'), None)
                if up == 'part:' + new:
                    self._rebind(d, sc.data['bone'].get(d))
                    bound.append(SC.key(d))
            if bound:
                done.append('its collision bound to it (moves in game): %s' % ', '.join(bound))
            out['done'] = done
            self.sel = ('part', new)         # (before the window hears of the edit: the old name is gone)
        old_sel = self.sel
        try:
            self.edit('animate %s with keys' % name, go)
        except Exception:
            self.sel = old_sel
            raise
        self.log('%s animated with keys%s' % (new, ': ' + '; '.join(out['done']) if out.get('done') else ''))
        self.changed('selection')
        return new

    def stop_animating(self, name):
        """(1.5) the part's keys and its .omo removed (it stays a dyr_ part with its skeleton, at rest)"""
        def go():
            p = self.keyed_part(name)
            p.anims = {n: b for n, b in p.anims.items() if not n.lower().endswith('.omo')}
            if p.keys.get('mta'):                            # (1.9) the keys' model.mta and play settings go too
                p.files.pop('model.mta', None)
            p.keys['mode'], p.keys['start'] = 'loop', {}
            self._anim_point(p)
            p.keys = None
            if AN.is_rig(p):                                 # (1.13) its clip plays again
                AN.write(p)
                self._anim_point(p)
        self.edit('stop animating %s' % name, go)

    # ------------------------------------------------------------ (1.13) a part's clips
    def set_clip(self, name, clip=None, loop=None):
        """(1.13) which of a part's clips plays (an animated import's, or the several .omo of a copied part's folder:
        the one kept, written as `<folder>.omo`) and whether it loops (Once: Sm4shCloneTool 2.8's `_tag_ANM` point,
        z 1; the game holds its last frame). One undo step"""
        p = self.part(name)
        if not AN.is_rig(p):
            om = [n for n in p.anims if n.lower().endswith('.omo')]
            if len(om) < 2 and clip is not None:
                raise EditError('%s has no clips to choose from' % name)
        if clip is not None and AN.is_rig(p) and clip not in p.clipset['clips']:
            raise EditError('%s has no clip %r (%s)' % (name, clip, ', '.join(p.clipset['clips'])))

        def go():
            q = self.part(name)
            if not AN.is_rig(q):
                q.clipset = AN.folder_clips(q)
            if clip is not None:
                if clip not in q.clipset['clips']:
                    raise EditError('%s has no clip %r' % (name, clip))
                q.clipset['clip'] = clip
            if loop is not None:
                q.clipset['loop'] = bool(loop)
            if not q.keyed:
                AN.write(q)
                self._anim_point(q)
        what = ', '.join(x for x in (clip or '', ('loops' if loop else 'once') if loop is not None else '') if x)
        self.edit('animation of %s: %s' % (name, what), go)

    def clips(self, name):
        """(1.13) [(clip, frames, closed)] of a part (its imported clips, or its folder's .omo), the one playing, loops"""
        p = self.part(name)
        cs = p.clipset if AN.is_rig(p) else (AN.folder_clips(p) if sum(
            1 for n in p.anims if n.lower().endswith('.omo')) > 1 else None)
        if cs is None:
            return [], None, True
        return ([(n, c.get('frames', 0), c.get('closed', True)) for n, c in cs['clips'].items()], cs.get('clip'),
                cs.get('loop', True))

    def _key_edit(self, label, name, fn):
        def go():
            p = self.keyed_part(name)
            r = fn(p, p.keys)
            KF._prune(p.keys)
            self._rebake(p)
            return r
        try:
            return self.edit(label, go)
        except KF.KeyError_ as e:
            raise EditError(str(e))

    def _bone(self, p, bone):
        if bone == KF.VIS:                                   # (1.9) the meshes' visibility
            return bone
        if isinstance(bone, str) and bone.startswith('mat:'):    # (1.9) a material
            if bone.upper().replace('MAT:', 'mat:') not in [t for t, _l, _s in KF.material_targets(p)]:
                raise EditError('%s has no material %s' % (p.name, bone[4:]))
            return 'mat:' + bone[4:].upper()
        bones = p.bones()
        if not bones:
            raise EditError('%s has no skeleton' % p.name)
        if bone is None:
            return bones[0].name
        if bone not in [b.name for b in bones]:
            raise EditError('%s has no bone %s' % (p.name, bone))
        return bone

    def key_channels(self, name, target):
        """(1.9) the channels (lanes) of a key target: a bone's position / rotation / scale, a material's colour /
        effect gain, the meshes' visibility (a lane per mesh)"""
        if target == KF.VIS:
            return KF.mesh_names(self.part(name))
        if isinstance(target, str) and target.startswith('mat:'):
            return list(KF.MAT_CHANNELS)
        return list(KF.CHANNELS)

    def add_key(self, name, bone=None, ch='all', frame=0, value=None, ease=None):
        """a key at a frame (one there replaced): ch a channel (pos / rot / scl) or 'all' (the three); value None: the
        animation's value there now (a key that keeps the motion as it is); ease None: the replaced key's, else
        linear"""
        if value is not None and ch == 'all':
            raise EditError('one value for one channel')

        def fn(p, a):
            b = self._bone(p, bone)
            chans = (self.key_channels(name, b) if ch == 'all' else (ch,))
            if b == KF.VIS:
                if ch == 'all':
                    raise EditError('a visibility key is of one mesh')
                if ch not in KF.mesh_names(p):
                    raise EditError('%s has no mesh %s' % (p.name, ch))
            for c in chans:
                old = next((k for k in KF.keys(a, b, c) if k[0] == int(round(frame))), None)
                v = value if value is not None else KF.value(a, b, c, frame)
                KF.put(a, b, c, frame, v, ease or (old[2] if old else 'linear'))
        return self._key_edit('key %s at frame %d' % (name, int(round(frame))), name, fn)

    def set_keys(self, name, refs, value=None, ease=None, axis=None):
        """the keys refs [(bone, channel, frame)] given a value (all three numbers, or with axis 0-2 that one) and / or
        an easing"""
        def fn(p, a):
            for b, c, f in refs:
                k = next((k for k in KF.keys(a, b, c) if k[0] == f), None)
                if k is None:
                    raise EditError('no %s key of %s at frame %d' % (c, b, f))
                if value is not None:
                    if axis is None:
                        k[1] = [float(x) for x in value]
                    else:
                        k[1][axis] = float(value)
                if ease is not None:
                    if ease not in KF.EASES:
                        raise EditError('no easing %r' % ease)
                    k[2] = ease
        return self._key_edit('set %d key(s)' % len(refs), name, fn)

    def delete_keys(self, name, refs):
        def fn(p, a):
            for b, c, f in refs:
                KF.remove(a, b, c, f)
        return self._key_edit('delete %d key(s)' % len(refs), name, fn)

    def move_keys(self, name, refs, df):
        """the keys moved by df frames (whole frames; the group kept inside 0 .. length: a move past an end stops
        there); a key landing on another of its channel replaces it. Returns the moved keys' refs"""
        p = self.keyed_part(name)
        L = p.keys['length']
        df = int(round(df))
        if refs:
            lo = min(f for _b, _c, f in refs)
            hi = max(f for _b, _c, f in refs)
            df = max(-lo, min(L - hi, df))

        def fn(p, a):
            moving = []
            for b, c, f in refs:
                k = next((k for k in KF.keys(a, b, c) if k[0] == f), None)
                if k is not None:
                    moving.append((b, c, k))
            for b, c, k in moving:
                KF.keys(a, b, c).remove(k)
            for b, c, k in moving:
                KF.put(a, b, c, k[0] + df, k[1], k[2])
            return [(b, c, k[0] + df) for b, c, k in moving]
        if df == 0:
            return list(refs)
        return self._key_edit('move %d key(s) by %+d' % (len(refs), df), name, fn)

    def copy_keys(self, name, refs):
        """the keys refs kept to paste (at their frames from the first one); no undo step"""
        p = self.keyed_part(name)
        out = []
        f0 = min((f for _b, _c, f in refs), default=0)
        for b, c, f in refs:
            k = next((k for k in KF.keys(p.keys, b, c) if k[0] == f), None)
            if k is not None:
                out.append((b, c, f - f0, list(k[1]), k[2]))
        self.key_clip = out
        return len(out)

    def paste_keys(self, name, frame, bone=None):
        """the copied keys put at frame (each at its offset from the first; past the length: dropped); bone: on that
        bone (copied from one bone), else on the bones they came from (the part's first bone when it has no such one)"""
        clip = self.key_clip or []
        if not clip:
            raise EditError('no keys copied')

        def fn(p, a):
            names = [b.name for b in p.bones()]
            n = 0
            for b, c, off, v, e in clip:
                tb = bone if bone is not None else (b if b in names or b == KF.VIS or str(b).startswith('mat:')
                                                    else names[0])
                f = int(round(frame)) + off
                if 0 <= f <= a['length']:
                    KF.put(a, tb, c, f, v, e)
                    n += 1
            return n
        return self._key_edit('paste %d key(s) at frame %d' % (len(clip), int(round(frame))), name, fn)

    def set_animation(self, name, length=None, mode=None):
        """the animation's length (frames) and / or play mode (loop, ping-pong, (1.9) once: Sm4shCloneTool 2.8). Keys
        past a shorter length are dropped (undo brings them back)"""
        if mode is not None and mode not in KF.GAME_MODES:
            raise EditError('no play mode %r' % mode)

        def fn(p, a):
            m = mode or a['mode']
            n = int(length) if length is not None else a['length']
            if not 1 <= n <= KF.max_length(m):
                raise EditError('the length: 1 to %d frames (%s; the .omo holds %d frames)' % (
                    KF.max_length(m), KF.MODE_TITLES[m], KF.MAX_FRAMES))
            gone = 0
            for _t, chans in KF._all_stores(a):
                for ks in chans.values():
                    gone += sum(1 for k in ks if k[0] > n)
                    ks[:] = [k for k in ks if k[0] <= n]
            a['length'], a['mode'] = n, m
            if gone:
                self.log('%d key(s) past frame %d dropped' % (gone, n))
        return self._key_edit('animation of %s: %s' % (name, ', '.join(
            x for x in ('%d frames' % length if length is not None else '', KF.MODE_TITLES.get(mode, '')
                        if mode else '') if x)), name, fn)

    # ------------------------------------------------------------ (1.3) the scene tree
    def set_parent(self, nodes, parent, before=None, bone=None):
        """nodes (scene ids) made children of parent (None: the top level), in place of `before` (a sibling id) or
        last; each keeps where it is. A collision put under an animated part (a dyr_ folder with a skeleton) is bound
        to it the game's way (scene.bind; bone: which of the part's bones, else its first), one taken out of it is
        written as a still collision again (scene.unbind). One undo step; nothing changes if one can't go there."""
        doc = self.doc
        sc = doc.scene
        if parent is not None and parent in nodes:
            raise EditError('%s: a node can\'t be put under itself' % sc.label(doc, parent))
        for n in nodes:
            ok, why = sc.can_parent(doc, n, parent)
            if not ok:
                raise EditError('%s: %s' % (sc.label(doc, n), why))

        def go():
            for n in nodes:
                if parent is None:
                    sc.data['parent'].pop(n, None)
                else:
                    sc.data['parent'][n] = parent
                sc.data['bone'].pop(n, None)
                if SC.kind(n) == 'col':
                    self._rebind(n, bone)
            sib = [x for x in (sc.children(doc, parent) if parent else sc.roots(doc)) if x not in nodes]
            i = sib.index(before) if before in sib else len(sib)
            sib[i:i] = nodes
            order = [x for x in sc.data['order'] if x not in sib] + sib
            sc.data['order'] = order
        what = 'top level' if parent is None else sc.label(doc, parent)
        self.edit('parent: %s under %s' % (', '.join(sc.label(doc, n) for n in nodes[:3]) +
                                           (' ...' if len(nodes) > 3 else ''), what), go)

    def _rebind(self, nid, bone=None):
        """a collision's binding after its parent changed: bound to the animated part above it (no group between
        counts as above), else a still collision"""
        doc = self.doc
        sc = doc.scene
        c = doc.lvd.collisions[SC.col_index(doc, SC.key(nid))]
        up = next((a for a in sc.ancestors(nid) if SC.kind(a) != 'group'), None)
        part = doc.parts.get(SC.key(up)) if up and SC.kind(up) == 'part' else None
        if part is not None and SC.bindable(part):
            SC.bind(c, part, bone)
            if bone:
                sc.data['bone'][nid] = bone
        elif C.rigged(c):
            SC.unbind(c)

    def bind_bone(self, nid, bone):
        """(1.3) which bone of its part a bound collision follows"""
        self.edit('bind %s to bone %s' % (SC.key(nid), bone), lambda: self._rebind(nid, bone))

    def add_group(self, name='Group', parent=None, nodes=()):
        """a group (the editor's own) at the top level or under parent; nodes moved into it. Its id"""
        sc = self.doc.scene
        k = 1
        while 'g%d' % k in sc.data['groups']:
            k += 1
        gid = 'g%d' % k

        def go():
            sc.data['groups'][gid] = name
            if parent:
                sc.data['parent']['group:' + gid] = parent
            sc.data['order'].append('group:' + gid)
            for n in nodes:
                sc.data['parent'][n] = 'group:' + gid
                if SC.kind(n) == 'col':
                    self._rebind(n)
        ok, why = (True, '') if not parent else sc.can_parent(self.doc, 'group:x', parent)
        if not ok:
            raise EditError(why)
        self.edit('add group %s' % name, go)
        return 'group:' + gid

    def delete_group(self, nid):
        """the group removed; what was in it goes to the group's parent"""
        sc = self.doc.scene

        def go():
            kids = sc.children(self.doc, nid)
            sc.removed(self.doc, nid)
            del sc.data['groups'][SC.key(nid)]
            for n in kids:
                if SC.kind(n) == 'col':
                    self._rebind(n)
        self.edit('delete group', go)
        if self.sel == ('group', SC.key(nid)):
            self.sel = None
            self.changed('selection')

    def rename_node(self, nid, name):
        """a model part: its folder; a collision: its name; a group: its name; a point or a box: a name in the editor
        only (the game's names of spawns and boxes are kept)"""
        name = name.strip()
        if not name:
            raise EditError('a name can\'t be empty')
        k, v = SC.kind(nid), SC.key(nid)
        if k == 'part':
            return self.rename_part(v, name)
        if k == 'col':
            return self.rename_collision(SC.col_index(self.doc, v), name)
        sc = self.doc.scene
        if k == 'group':
            return self.edit('rename group', lambda: sc.data['groups'].__setitem__(v, name))
        return self.edit('name %s' % sc.label(self.doc, nid), lambda: sc.data['labels'].__setitem__(nid, name))

    def set_flag(self, nodes, which, on):
        """which: 'hidden' (not drawn in the viewport, nor its children) or 'locked' (can't be picked or dragged in
        the viewport, nor its children); the editor's only (kept in the project)"""
        sc = self.doc.scene

        def go():
            lst = [n for n in sc.data[which] if n not in nodes]
            if on:
                lst += list(nodes)
            sc.data[which] = lst
        self.edit('%s %s' % ({'hidden': ('show', 'hide'), 'locked': ('unlock', 'lock')}[which][int(bool(on))],
                             ', '.join(sc.label(self.doc, n) for n in list(nodes)[:3])), go)

    def node_hidden(self, nid):
        return self.doc.scene.hidden(nid)

    def node_locked(self, nid):
        return self.doc.scene.locked(nid)

    # ------------------------------------------------------------ checks
    def checks(self):
        out = C.check(self.doc.lvd)
        out += GM.check(self.doc.lvd, C.Issue, set(self.doc.parts))   # (1.6) gimmicks and damage floors
        for sev, txt in GM.enemy_problems(self.doc):                  # (1.14) enemy spawns
            out.append(C.Issue(sev, txt, None))
        for sev, txt, iid in BU.problems(self.doc, self.builder_data):   # (1.15) the Stage Builder's items
            out.append(C.Issue(sev, txt, ('builder', iid) if iid is not None else None))
        for p in self.doc.parts.values():
            if p.files.get('model.nud') is None:
                out.append(C.Issue('warning', 'part %s has no model.nud' % p.name, ('part', p.name)))
            if p.files.get('model.xmb') is None:
                out.append(C.Issue('warning', 'part %s has no model.xmb (the game may not draw it)' % p.name,
                                   ('part', p.name)))
        from . import placement as PL                # (1.9) parts whose place only the stage's code knows
        generic = PL.generic_stage(self.doc)
        for n, why in PL.code_placed(self.doc).items():
            if generic:                              # (1.16) the game draws it as its files say too
                out.append(C.Issue('info', 'part %s: %s (1.13\'s rule: %s)' % (n, PL.GENERIC_WHY, why), ('part', n)))
                continue
            if PL.severity(why) == 'info':          # (1.16) not a placement problem: a note
                out.append(C.Issue('info', 'part %s: %s; the editor hides it by default%s' % (
                    n, why, '' if why.startswith(PL.NOT_IN_MATCH) else ' (a stage clone draws it as the game\'s '
                    'renderer does)'), ('part', n)))
                continue
            out.append(C.Issue('warning', 'part %s: its place in game can\'t be resolved from the files (%s); the '
                               'editor hides it by default; on a stage clone the game draws it in its rest pose at its '
                               'skeleton\'s rest place (the origin): delete it, animate it with keys, or (1.16) bake '
                               'the stage\'s code into it before saving the clone (Stage > Bake the stage\'s code)' % (
                                   n, why), ('part', n)))
        try:                                         # (1.12) states / variants the stage's code shows one at a time
            from . import variants as VR
            skip = set(VR.helpers(self.doc)) | set(VR.overlays(self.doc)) | set(VR.at_origin(self.doc))
            for title, g in VR.groups(self.doc, skip):
                out.append(C.Issue('warning', '%d parts are states of one thing (%s: %s): its stage\'s code shows one '
                                   'at a time; a stage clone draws every one at once (View > Layout > States shows one '
                                   'here): keep one, or start the others with the Logic tab' % (
                                       len(g), title, ', '.join(g[:4]) + (' ...' if len(g) > 4 else '')),
                                   ('part', g[0])))
        except Exception:           # noqa: BLE001
            pass
        for p in self.doc.parts.values():          # (1.5) keyed parts
            if not p.keyed:
                continue
            if not KF.count(p.keys):
                out.append(C.Issue('info', 'part %s is animated with keys but has none yet: it stays where it is (add '
                                   'a key in the Timeline tab, K)' % p.name, ('part', p.name)))
                continue
            names = {b.name for b in p.bones()}
            lost = [b for b in KF.keyed_bones(p.keys) if b not in names]
            if lost:
                out.append(C.Issue('warning', 'part %s has keys on bones its skeleton doesn\'t have (%s): they aren\'t '
                                   'written' % (p.name, ', '.join(lost)), ('part', p.name)))
            data = p.anims.get(KF.omo_name(p))
            ok, why = KF.game_readable(data) if data else (False, 'no .omo written')
            if not ok:
                out.append(C.Issue('error', 'part %s: its animation file isn\'t what the game reads (%s)' % (p.name, why),
                                   ('part', p.name)))
        from . import logic as LGX                 # (1.11) the Logic tab's rules
        try:
            out += LGX.check(self.doc, LGX.read(self.doc), C.Issue)
        except LGX.LogicError as e:
            out.append(C.Issue('error', 'The stage\'s logic can\'t be read: %s' % e, ('logic', 0)))
        for t, hs in self.doc.texture_hashes().items():
            if len(hs) > 1:
                ps = sorted({n for names in hs.values() for n in names})
                if all(getattr(self.doc.parts.get(n), 'origin', 'stage') == 'stage' for n in ps):
                    # (1.13) the game's own files have it (Omega forms, Halberd, Pirate Ship ...): each folder's models
                    # take their textures from their own model.nut, so only a copied / imported picture is a problem
                    continue
                out.append(C.Issue('error', 'texture id 0x%08X names %d different pictures (in %s): a stage\'s texture '
                                   'ids must be unique' % (t, len(hs), ', '.join(ps)), ('part', ps[-1])))
        return out
