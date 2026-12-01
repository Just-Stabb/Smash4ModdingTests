"""(1.15) The Stage Builder's items made into the stage (builder.py has what the game does): collisions, models and
Sm4shCloneTool's gimmicks, named SB_* / *_sb_*, made again from the items after every builder edit (one undo step with
the edit). Everything is an ordinary part of the stage from then on (Build, Save as clone, the checks), and the items
(the strokes, the parts' places) stay editable in the Stage Builder palette.
"""
import hashlib
import math
import os

import numpy as np

from . import builder as B
from . import collision as C
from . import copyparts as CP
from . import formats as FM
from . import gimmicks as GM
from . import keyframes as KF
from . import modelbuild as MB
from . import scene as SC
from . import stage as ST

_SRC = {}                 # the user's StageEdit / Kongo Jungle 64 folders read once: path -> StageDoc
_LOOKS = {}               # built look models: key -> Part files (the textures' encoding is slow)


class MakeError(Exception):
    pass


def stageedit_folder(data):
    return os.path.join(data, 'stage', 'other', 'StageEdit') if data else ''


def have_stageedit(data):
    return bool(data) and os.path.isdir(os.path.join(stageedit_folder(data), 'common', 'model'))


def _src(path, name, form):
    if path not in _SRC:
        doc = ST.StageDoc()
        doc.folder, doc.name, doc.form = path, name, form
        # only the models we copy: StageEdit's common/model (its sets aren't parts), or a whole stage folder
        if name == 'StageEdit':
            for n in sorted(os.listdir(os.path.join(path, 'common', 'model'))):
                fs = {}
                for f in os.listdir(os.path.join(path, 'common', 'model', n)):
                    fs[f] = open(os.path.join(path, 'common', 'model', n, f), 'rb').read()
                anims = {}
                ad = os.path.join(path, 'common', 'animation', n)
                if os.path.isdir(ad):
                    for f in os.listdir(ad):
                        anims[f] = open(os.path.join(ad, f), 'rb').read()
                doc.parts[n] = ST.Part(n, fs, anims)
            doc.lvd = GM.LVD()
        else:
            doc = ST.StageDoc.load(path, name, form)
        _SRC[path] = doc
    return _SRC[path]


def stageedit(data):
    if not have_stageedit(data):
        raise MakeError('the Stage Builder\'s parts come from stage/other/StageEdit in the game data folder (Settings > '
                        'Paths): it isn\'t there')
    return _src(stageedit_folder(data), 'StageEdit', 'other')


def jungle(data):
    p = os.path.join(data or '', 'stage', 'melee', '64Jungle')
    if not os.path.isdir(os.path.join(p, 'model')):
        return None
    return _src(p, '64Jungle', 'melee')


# ---------------------------------------------------------------- remove what was made
def remove_made(ed):
    """what the builder made before (by its names): parts with what is attached to them, collisions, gimmicks"""
    doc = ed.doc
    lv = doc.lvd
    made = B.made_of(doc)
    for name in [n for n in doc.parts if B.is_made_part(n) or n in made['parts']]:
        ed.delete_part(name, with_attached=True)
    for c in [c for c in lv.collisions if B.is_made_col(c.name) or c.name in made['cols']]:
        ci = next((i for i, x in enumerate(lv.collisions) if x is c), None)
        if ci is not None:
            ed.delete_collision(ci)
    for k, lst, names in (('shape', lv.shapes, made['shapes']), ('gpt', lv.points, made['points'])):
        for e in [e for e in lst if e.subname in names]:
            i = next((i for i, x in enumerate(lst) if x is e), None)
            if i is not None:
                ed.delete_gimmick(k, i)


# ---------------------------------------------------------------- make
def _lava_polys(doc):
    return [poly for it in B.items(doc, 'lava') for poly in B.outlines(it)]


def _near_lava(lava, a, b):
    mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
    for poly in lava:
        if B.point_in(poly, mx, my) or B.point_in(poly, mx, my + 1.0) or B.point_in(poly, mx, my - 1.0):
            return True
    return False


def ground_collisions(doc, it, lava):
    """the collisions of a ground item (closed, as the game's outline code makes them), its ledges, lava lines"""
    out = []
    for k, poly in enumerate(B.outlines(it)):
        pts, attrs, ledges = B.game_outline(poly)
        if len(pts) < 4:
            continue
        name = B.ground_col_name(it['id'], k)
        c = C.new_collision(doc.lvd, pts, closed=True, kind=0, name=name)
        for i in range(C.line_count(c)):
            if _near_lava(lava, c.verts[i], c.verts[i + 1]):
                c.mats[i] = C.L.material(B.LAVA_KIND)
        if it.get('ledges', True):
            for x, y, side, _li in ledges:
                for i in range(C.line_count(c)):
                    a, b = c.verts[i], c.verts[i + 1]
                    if B.line_kind(a, b) != 'floor' and C.line_type(c.normals[i]) != 'floor':
                        continue
                    left, right = (a, b) if a[0] <= b[0] else (b, a)
                    if side < 0 and math.dist(left, (x, y)) < 1e-3:     # a left ledge: the line's left end
                        C.set_ledge(c, i, 'L', True)
                        break
                    if side > 0 and math.dist(right, (x, y)) < 1e-3:
                        C.set_ledge(c, i, 'R', True)
                        break
        nl = C.line_count(c)             # (the editor's lines: a ledge whose next line is a floor in its terms isn't one)
        for cl in list(c.cliffs):
            side = 'L' if cl.angle < 0 else 'R'
            q = C.ledge_point(c, cl.line, side)
            first = math.dist(q, c.verts[cl.line]) < 1e-3
            nb = (cl.line - 1 if first else cl.line + 1) % nl
            if C.line_type(c.normals[nb]) == 'floor':
                C.set_ledge(c, cl.line, side, False)
        out.append(c)
    return out


def _look_part(doc, polys, look, sset, data, name, scene_fn):
    key = hashlib.sha1(repr((name, look, sset, data, [[tuple(q) for q in p] for p in polys])).encode()).hexdigest()
    if key in _LOOKS:
        files = dict(_LOOKS[key])
        p = ST.Part(name, files, origin='imported', note='Stage Builder')
        return p
    sc = scene_fn()
    opts = MB.ImportOptions(name=name[4:-4], preset='lit', layer=0, flip_v=True, max_texture=256)
    part = MB.build_part(doc, sc, opts, log=lambda *_a: None)
    if part.name != name:
        part.name = name
    _LOOKS[key] = dict(part.files)
    return part


def _copy_model(ed, src, folder, new, at=(0.0, 0.0), turn=0.0):
    """src's model folder copied as `new`, its vertices moved to `at` (and turned about z, degrees)"""
    doc = ed.doc
    rep = CP.copy_parts(doc, src, [folder], False, (), lambda *_a: None)
    got = rep['parts'][0][1]
    if got != new:
        ed._rename(got, new)
    p = doc.parts[new]
    m = np.eye(4)
    if turn:
        a = math.radians(turn)
        m[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    m[0, 3], m[1, 3] = at
    if p.files.get('model.nud'):
        p.files['model.nud'] = FM.nud_transform(p.files['model.nud'], m)
    return p


def make(ed, data):
    """the builder's items made into the stage (inside the caller's compound); returns notes"""
    doc = ed.doc
    d = B.data(doc, create=True)
    notes = []
    made = {'parts': [], 'cols': [], 'shapes': [], 'points': []}
    lv = doc.lvd
    lava = _lava_polys(doc)
    sset = int(d.get('set', 0))
    grounds = B.items(doc, 'ground')
    # grounds: collisions, then a model per look
    cols = []
    for it in grounds:
        cols += ground_collisions(doc, it, lava)

    def add_cols():
        for c in cols:
            lv.collisions.append(c)
    if cols:
        ed.edit('Stage Builder: ground collision', add_cols)
        made['cols'] += [c.name for c in cols]
    have = have_stageedit(data)
    folder = stageedit_folder(data)
    if not have and (grounds or B.items(doc, 'lava')):
        notes.append('the grounds\' and the lava\'s looks need stage/other/StageEdit in the game data folder: plain '
                     'colours instead')
    for look in range(len(B.LOOKS)):
        polys = [poly for it in grounds if int(it.get('look', 0)) == look for poly in B.outlines(it)]
        if not polys:
            continue
        name = B.look_part(look)
        tex = B.textures_of(look, sset, folder) if have else {}
        part = _look_part(doc, polys, look, sset, folder, name,
                          lambda: B.ground_scene(polys, look, sset, folder, tex=tex))

        def add(part=part):
            doc.parts[part.name] = part
        ed.edit('Stage Builder: %s' % name, add)
        made['parts'].append(part.name)
    if lava:
        img = B.lava_texture(sset, folder) if have else None
        part = _look_part(doc, lava, -1, sset, folder, B.lava_part(),
                          lambda: B.lava_scene(lava, sset, folder, img=img))

        def add_l(part=part):
            doc.parts[part.name] = part
        ed.edit('Stage Builder: lava', add_l)
        made['parts'].append(part.name)
        if GM.floor_settings(lv, 2) is None or d.get('lava_attack_set'):
            ed.set_damage_floor(2, dict(B.LAVA_ATTACK))
            d['lava_attack_set'] = True
    # moving floors, springs, cannons
    src = stageedit(data) if have else None
    for it in B.items(doc):
        k = it['kind']
        if k not in ('floor', 'spring', 'cannon'):
            continue
        size = int(it.get('size', 0))
        if k == 'floor':
            name = B.floor_part(it['id'])
            col = C.new_collision(lv, B.floor_line(it), closed=False, drop=True, name=B.floor_col_name(it['id']))
            if src is not None:
                ed.edit('Stage Builder: %s' % name, lambda: _copy_model(ed, src, B.FLOOR_MODELS[size], name,
                                                                         (it['x'], it['y'])))
            else:
                notes.append('%s: no StageEdit folder: its floor line alone, still' % B.title(it))
            ed.edit('Stage Builder: %s' % col.name, lambda: lv.collisions.append(col))
            made['cols'].append(col.name)
            if name in doc.parts:
                ed.set_parent(['col:' + col.name], 'part:' + name)
                dist = math.dist((it['x'], it['y']), (it['x2'], it['y2']))
                if dist > 0.5:
                    length = B.floor_steps(it)
                    if length > KF.MAX_FRAMES // 2 - 1:
                        notes.append('%s: its trip is %d frames, the animation holds %d: shortened' % (
                            B.title(it), length, KF.MAX_FRAMES // 2 - 1))
                        length = KF.MAX_FRAMES // 2 - 1
                    tx, ty = B.floor_turn(it)
                    new = ed.animate_part(name, pivot=(it['x'], it['y'], 0.0), length=length, mode='pingpong')
                    ed.add_key(new, ch='pos', frame=0, value=[0.0, 0.0, 0.0])
                    ed.add_key(new, ch='pos', frame=length, value=[tx, ty, 0.0])
                    name = new
                made['parts'].append(name)
        elif k == 'spring':
            w, h = B.SPRING_AREA
            pts0 = {p.subname for p in lv.points}
            sel = ed.add_gimmick('spring', it['x'], it['y'] + h / 2.0)
            ed.set_gimmick(sel[0], sel[1], width=w, height=h, power=B.SPRING_POWER[size])
            e = ed.items(sel[0])[sel[1]]
            made['shapes'].append(e.subname)
            made['points'] += [p.subname for p in lv.points if p.subname not in pts0]
            if src is not None:
                name = B.spring_part(it['id'])
                ed.edit('Stage Builder: %s' % name, lambda: _copy_model(ed, src, B.SPRING_MODELS[size], name,
                                                                         (it['x'], it['y'])))
                gi = next(i for i, x in enumerate(lv.shapes) if x is e)
                ed.set_parent(['shape:%d' % gi], 'part:' + name)
                made['parts'].append(name)
        else:
            kj = jungle(data)
            if kj is None:
                notes.append('%s: a cannon is Kongo Jungle 64\'s barrel cannon on a stage clone (stage/melee/64Jungle '
                             'in the game data folder): not made' % B.title(it))
                continue
            before = set(doc.parts)
            pts0 = {p.subname for p in lv.points}
            att = B.CANNON_ATTACK[size]
            sel = ed.add_barrel(kj, it['x'], it['y'], angle=(90.0 + float(it.get('angle', 0.0))) % 360.0,
                                power=float(att['base']), auto=0.0)
            e = ed.items(sel[0])[sel[1]]
            made['shapes'].append(e.subname)
            base = GM.hazard_name(e)
            new_parts = [n for n in doc.parts if n not in before]
            if src is not None:
                def swap(base=base):
                    names = GM.barrel_parts(base)
                    mv = doc.parts.get(names[2])
                    if mv is not None:                 # its place: still, at the cannon (no path)
                        mv.anims = {n: b for n, b in mv.anims.items() if not n.lower().endswith('.omo')}
                        bones = FM.vbn_read(mv.files['model.vbn']) if mv.files.get('model.vbn') else []
                        if bones:
                            bones[0].pos = [float(it['x']), float(it['y']), 0.0]
                            mv.files['model.vbn'] = FM.vbn_write(bones)
                    cs = src.parts[B.CANNON_MODELS[size]]
                    for n in names[:2]:
                        p = doc.parts.get(n)
                        if p is None:
                            continue
                        for f in ('model.nud', 'model.nut', 'model.vbn'):
                            if cs.files.get(f):
                                p.files[f] = cs.files[f]
                        if p.files.get('model.nud') and it.get('angle'):
                            a = math.radians(float(it['angle']))
                            m = np.eye(4)
                            m[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
                            p.files['model.nud'] = FM.nud_transform(p.files['model.nud'], m)
                        p.anims = {('%s.omo' % n if k_.lower().endswith('.omo') else k_): b
                                   for k_, b in cs.anims.items()}
                ed.edit('Stage Builder: the cannon\'s look', swap)
            made['parts'] += new_parts
            made['points'] += [p.subname for p in lv.points if p.subname not in pts0]
    d['made'] = made
    return notes


def generate(ed, data, label='Stage Builder'):
    """remove what the builder made, make it again from its items: one undo step"""
    out = {}

    def go():
        remove_made(ed)
        out['notes'] = make(ed, data)
    ed.compound(label, go)
    for n in out.get('notes', []):
        ed.log('NOTE: ' + n)
    return out.get('notes', [])
