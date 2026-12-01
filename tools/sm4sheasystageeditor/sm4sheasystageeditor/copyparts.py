"""Parts taken from another stage: the model folders (with their textures, skeleton, material animation and their
animation folder) and the collisions that belong to them (rigged to their link: the subname names the folder, or
bound to one of their bones), plus any other collisions picked.

A stage folder's texture ids must be unique: a copied texture whose id the stage already uses gets a new one (its
.nut, the model's materials and the material animation's texture patterns follow). A folder or collision name the
stage already has gets a number (the collisions rigged to a renamed folder follow it)."""
import copy

from . import _paths  # noqa: F401
from . import formats as FM
from . import stage as ST
import lvd as L  # noqa: E402


def copy_parts(doc, src, names, with_collisions=True, extra_collisions=(), log=print):
    """copies the parts NAMES of the StageDoc src into doc. extra_collisions: indices of src's collisions to copy too.
    Returns {'parts': [(old, new)], 'textures': {(part, old id): new id}, 'collisions': [names]}"""
    used = doc.used_texture_ids()
    have = doc.texture_hashes()           # id -> {picture hash: parts}: an id the stage has for the same picture is kept
    report = {'parts': [], 'textures': {}, 'collisions': []}
    taken_cols = set()
    for name in names:
        sp = src.parts[name]
        new = doc.unique_part_name(name)
        p = ST.Part(new, dict(sp.files), dict(sp.anims), origin='copied from %s' % src.name)
        ids = sp.texture_ids()
        hashes = FM.nut_texture_hashes(sp.files['model.nut']) if sp.files.get('model.nut') else {}
        mp = {}
        fresh = []
        for t in ids:
            same = t in have and set(have[t]) == {hashes.get(t)}
            if (t in used and not same) or t in mp:
                fresh.append(t)
            else:
                used.add(t)
                have.setdefault(t, {}).setdefault(hashes.get(t), []).append(new)
        if fresh:
            new_ids = doc.new_texture_ids(len(fresh), avoid=used)
            for old, nid in zip(fresh, new_ids):
                mp[old] = nid
                used.add(nid)
            p.files['model.nut'] = FM.nut_set_ids(p.files['model.nut'], mp)
            if p.files.get('model.nud'):
                p.files['model.nud'] = FM.nud_retexture(p.files['model.nud'], mp)
            if p.files.get('model.mta'):
                p.files['model.mta'] = FM.mta_retexture(p.files['model.mta'], mp)
            for old, nid in mp.items():
                report['textures'][(new, old)] = nid
        doc.parts[new] = p
        report['parts'].append((name, new))
        log('copied %s from %s%s: %d texture(s)%s%s' % (
            name, src.name, ' as %s (the stage had that name)' % new if new != name else '', len(ids),
            ', renumbered ' + ', '.join('0x%08X -> 0x%08X' % kv for kv in mp.items()) if mp else ' (ids kept: none clash)',
            ', with its animation' if p.anims else ''))
        if with_collisions:
            for c in ST.collisions_of(src.lvd, sp):
                k = src.lvd.collisions.index(c)
                if k in taken_cols:
                    continue
                taken_cols.add(k)
                nc = _copy_collision(doc, c, name, new)
                report['collisions'].append(nc.name)
                log('  its collision %s -> %s' % (c.name, nc.name))
    for k in extra_collisions:
        if k in taken_cols:
            continue
        taken_cols.add(k)
        c = src.lvd.collisions[k]
        nc = _copy_collision(doc, c, None, None)
        report['collisions'].append(nc.name)
        log('copied collision %s from %s as %s' % (c.name, src.name, nc.name))
    return report


def _copy_collision(doc, c, old_part, new_part):
    nc = copy.deepcopy(c)
    for a in ('raw_name', 'raw_subname', 'raw_bone'):
        if hasattr(nc, a):
            delattr(nc, a)
    for cl in nc.cliffs:
        for a in ('raw_name', 'raw_subname', 'raw_bone'):
            if hasattr(cl, a):
                delattr(cl, a)
    if old_part and new_part and old_part != new_part:
        for old, new in ((old_part, new_part), (old_part[4:], new_part[4:])):
            if nc.subname.startswith(old):
                nc.subname = new + nc.subname[len(old):]
                break
    nc.name = doc.unique_collision_name(nc.name)
    doc.lvd.collisions.append(nc)
    return nc


def place_copied(doc, src, rep, at):
    """(1.11) the parts copied (rep: copy_parts' report) moved so their middle is at (x, y), their collision with
    them; parts with collision rigged to them (it follows their animation in game) keep their place. Returns (the parts
    moved, the parts kept); (1.12) rep['offset'] is the move (dx, dy) (their paired gimmicks follow it)"""
    import numpy as np
    from . import render as RD
    from . import scene as SC
    moved, kept = [], []
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    rep['offset'] = (0.0, 0.0)
    for old, new in rep['parts']:
        rig = [c for c in ST.collisions_of(src.lvd, src.parts[old]) if c.flags[L.FLAG_RIG]]
        if rig and src.parts[old].animation() is not None:
            kept.append(new)
            continue
        moved.append(new)
        try:
            a, b = RD.PartModel(doc.parts[new]).bounds(0)
        except Exception:           # noqa: BLE001
            continue
        if np.isfinite(a).all():
            lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    cols = [c for c in doc.lvd.collisions if c.name in rep['collisions']]
    keep_cols = set()
    for n in kept:
        keep_cols |= {c.name for c in ST.collisions_of(doc.lvd, doc.parts[n])}
    cols = [c for c in cols if c.name not in keep_cols]
    if not np.isfinite(lo).all():
        if not cols:
            return moved, kept
        pts = np.array([p for c in cols for p in SC.col_world(c)], dtype=np.float64)
        lo, hi = np.r_[pts.min(0), 0.0], np.r_[pts.max(0), 0.0]
    m = np.eye(4)
    m[0, 3], m[1, 3] = float(at[0]) - (lo[0] + hi[0]) / 2, float(at[1]) - (lo[1] + hi[1]) / 2
    rep['offset'] = (float(m[0, 3]), float(m[1, 3]))
    for n in moved:
        p = doc.parts[n]
        if p.files.get('model.nud'):
            p.files['model.nud'] = FM.nud_transform(p.files['model.nud'], m)
    for c in cols:
        SC.transform_collision(c, m)
    return moved, kept


def move_part(doc, name, dx, dy):
    """(1.12) a copied part's model moved by (dx, dy) (to where its stage's code draws it: a paired gimmick's place)"""
    import numpy as np
    p = doc.parts[name]
    if p.files.get('model.nud') and (dx or dy):
        m = np.eye(4)
        m[0, 3], m[1, 3] = float(dx), float(dy)
        p.files['model.nud'] = FM.nud_transform(p.files['model.nud'], m)
