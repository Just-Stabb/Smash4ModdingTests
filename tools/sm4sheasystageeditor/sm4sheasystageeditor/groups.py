"""(1.10) Hide by group: whole kinds of the stage's objects switched off in the viewport (both views): not drawn and not
picked. The view's only: the stage's files and the build never change; the hidden groups are kept with the stage's
scene tree in the project (sm4sheasystageeditor.json, `hidden_groups`), beside the tree's own per-row hiding.

Groups: spawns, respawns, item spawners, Final Smash points, other general points, camera box, blast zone, collision by
line kind (floors, walls, ceilings, drop-through), ledges, gimmicks (damage shapes, general shapes) and each hazard
kind the stage has, and the models by layer (the model.xmb draw range: the stage, near, far backgrounds...) and by
their folders' prefix (stc_ still, dyr_ animated, dys_ skinned / placed by the stage's code)."""
from . import collision as C
from . import gimmicks as GM

FIXED = [('spawns', 'Spawns'), ('respawns', 'Respawns'), ('items', 'Item spawners'),
         ('fs_points', 'Final Smash points'), ('points', 'Other general points'), ('camera', 'Camera box'),
         ('blast', 'Blast zone'), ('col:floor', 'Collision: floors'), ('col:wall', 'Collision: walls'),
         ('col:ceiling', 'Collision: ceilings'), ('col:soft', 'Collision: drop-through'), ('ledges', 'Ledges'),
         ('gimmicks', 'Gimmicks (damage shapes, general shapes)')]
PREFIXES = [('stc_', 'Models: stc_ (still)'), ('dyr_', 'Models: dyr_ (animated)'),
            ('dys_', 'Models: dys_ (skinned / placed by the stage\'s code)')]


# (1.12) hidden on a stage opened without a saved view (Settings > View: Hide spawns and points)
DEFAULT_HIDDEN = ['spawns', 'respawns', 'items', 'fs_points']
DEFAULTS_ON = True


def hidden(doc):
    v = doc.scene.data.get('hidden_groups')
    if v is None:
        return set(DEFAULT_HIDDEN) if DEFAULTS_ON else set()
    return set(v)


def set_hidden(doc, key, on):
    """key hidden (on) or shown"""
    h = hidden(doc)
    (h.add if on else h.discard)(key)
    doc.scene.data['hidden_groups'] = sorted(h)


def show_all(doc):
    doc.scene.data['hidden_groups'] = []


def part_groups(part):
    out = {'layer:%d' % part.draw_range}
    for p, _t in PREFIXES:
        if part.name.startswith(p):
            out.add('prefix:' + p)
    return out


def gimmick_group(k, e):
    hz = GM.hazard(k, e)
    if hz is not None:
        return 'hazard:' + hz
    if k == 'gpt':
        return 'fs_points' if GM.kirifuda(e) else 'points'
    return 'gimmicks'


def line_group(c, i):
    if C.drop_through(c):
        return 'col:soft'
    return 'col:' + (C.line_type(c.normals[i]) if i < len(c.normals) else 'floor')


def present(doc):
    """[(key, title)] of the groups the stage has (the fixed ones, its hazard kinds, its layers and prefixes)"""
    from . import stage as ST
    out = list(FIXED)
    lv = doc.lvd
    kinds = []
    for k in ('shape', 'gpt', 'dmg'):
        for e in GM.section(lv, k):
            hz = GM.hazard(k, e)
            if hz and not GM.settings_point(k, e) and hz not in kinds:
                kinds.append(hz)
    out += [('hazard:' + hz, 'Hazard: %s' % hz) for hz in kinds]
    from . import hazardview as HV                   # (1.11) the hazards' shapes and paths from the stage's code
    have = {it['group'] for it in HV.items(doc)}
    out += [(k, t) for k, t in HV.GROUPS if k in have]
    ranges = sorted({p.draw_range for p in doc.parts.values()})
    out += [('layer:%d' % r, 'Models: %s' % ST.DRAW_RANGES.get(r, 'draw range %d' % r)) for r in ranges]
    out += [('prefix:' + p, t) for p, t in PREFIXES if any(n.startswith(p) for n in doc.parts)]
    return out


def part_hidden(doc, name, h=None):
    h = hidden(doc) if h is None else h
    p = doc.parts.get(name)
    return p is not None and bool(part_groups(p) & h)
