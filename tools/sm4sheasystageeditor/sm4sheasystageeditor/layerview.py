"""(1.17) Layers: the model.xmb draw range of each model folder, in plain words, for the toolbar's layer filter ("show
only this layer"), the Scene tree's Layers rows (drop a model on one to move it there), the menus' "Move to layer" and
Properties' explanation.

What a layer does in game (v288, 1.12's trace: model.xmb's draw_range read by 0x0315840C, mapped by the table at
0x1016C11C to the render layer the model is made in: ranges 0 - 6 -> layers 1, 2, 7, 12, 13, 14, 15):
- 0 the stage: drawn with the fighters, in front of every background;
- 1 near background: drawn just behind the stage's own layer (the game's stages put their nearby scenery there);
- 2 far background: drawn first, behind everything (backdrops, sky domes; Battlefield draws its sky to about 85000
  units): a far background never covers the stage, however near its model is;
- 3, 4 (render layers 12, 13): drawn with the stage, depth tested and blended as their materials say (Battlefield's
  ring neon, its grass, glows);
- 5 (render layer 14): sky objects (Battlefield's moon), drawn far like 2;
- 6 (render layer 15): render helpers the stage's code uses (BlendBufferMerge, shadows): never drawn by itself.
A model is lit (and fogged) by its light set; the editor gives a moved model the light set and drawing order of the
layer's other models (as Properties' Layer does since 1.13), so it is lit as they are."""
from . import stage as ST

NAMES = {0: 'Stage', 1: 'Near background', 2: 'Far background', 3: 'Glow / effects layer', 4: 'Detail layer',
         5: 'Sky objects', 6: 'Render helpers'}
WHAT = {0: 'where the fighters are: drawn in front of every background',
        1: 'scenery just behind the stage',
        2: 'backdrops and sky, drawn first: never in front of the stage',
        3: 'glows and effects drawn with the stage (Battlefield\'s neon)',
        4: 'details drawn with the stage (Battlefield\'s grass)',
        5: 'the sun, moon and other far sky objects',
        6: 'helpers the stage\'s code uses; never drawn by itself'}
MOVABLE = (0, 1, 2, 3, 4, 5)
EXPLAIN = ('A layer is how far away the game draws a model: the Stage layer is drawn with the fighters, backgrounds '
           'behind it (a far background never covers the stage), each lit and fogged by its layer\'s light set.')


def name(dr):
    return NAMES.get(dr, 'Layer %d' % dr)


def title(dr):
    """'Far background (draw range 2)'"""
    return '%s (draw range %d)' % (name(dr), dr)


def ranges(doc):
    """the draw ranges the stage's models are on (sorted)"""
    out = set()
    for p in doc.parts.values():
        try:
            out.add(int(p.draw_range))
        except (TypeError, ValueError):
            pass
    return sorted(out)


def filter_choices(doc):
    """[(None, 'All layers'), (dr, title) ...]: the toolbar's list (the stage's layers, and the three main ones)"""
    rs = sorted(set(ranges(doc)) | {0, 1, 2})
    return [(None, 'All layers')] + [(r, title(r)) for r in rs]


def on_layer(doc, dr):
    """the parts on draw range dr (None: all)"""
    if dr is None:
        return set(doc.parts)
    out = set()
    for n, p in doc.parts.items():
        try:
            if int(p.draw_range) == int(dr):
                out.add(n)
        except (TypeError, ValueError):
            pass
    return out


def step(doc, current, d):
    """the next (d = 1) or previous (d = -1) choice of filter_choices after current, wrapping (All layers in it)"""
    ch = [c for c, _t in filter_choices(doc)]
    i = ch.index(current) if current in ch else 0
    return ch[(i + d) % len(ch)]


def move_values(doc, part, dr):
    """{entry: {key: value}} for the part's model.xmb on draw range dr: the light set and drawing order of a model of
    the stage already there (modelbuild.template_xmb), else the editor's layer preset's, else its own"""
    from . import modelbuild as MB
    ch = {'draw_range': {'number': int(dr)}}
    tp = MB.template_xmb(doc, dr)
    if tp is not None and tp is not part and tp.draw_range == dr:
        ch['lightset'] = {'number': tp.lightset}
        ch['drawing_order'] = {'number': tp.drawing_order}
        return ch
    pre = next((x for x in ST.LAYERS if x[2] == dr), None)
    if pre is not None:
        if pre[1] is not None:
            ch['lightset'] = {'number': pre[1]}
        ch['drawing_order'] = {'number': pre[3]}
    return ch


def side_effects(doc, ed, name_, dr):
    """[line] what the move does in game that may not be wanted"""
    p = doc.parts[name_]
    out = []
    old = p.draw_range
    cols = list(doc.part_collisions(name_)) if hasattr(doc, 'part_collisions') else []
    try:
        att = [n for n in ed.attached_nodes(name_) if n.startswith('col:')] if ed is not None else []
    except Exception:               # noqa: BLE001
        att = []
    if dr in (2, 5) and (cols or att):
        out.append('%s has collision: fighters still stand on it, but on the %s it is drawn behind the whole stage '
                   '(it never covers the stage)' % (name_, name(dr)))
    if dr in (2, 5) and old not in (2, 5):
        out.append('on the %s it is drawn first, behind everything on the stage, however near it is' % name(dr))
    if dr in (3, 4):
        out.append('the %s is drawn with the stage, blended as its materials say (layer %d is for glows and details: '
                   'not confirmed for other models)' % (name(dr), dr))
    if old == 0 and dr != 0 and p.shadow_caster:
        out.append('it casts a shadow on the stage now; models behind the stage usually don\'t')
    ch = move_values(doc, p, dr)
    ls = ch.get('lightset', {}).get('number')
    if ls is not None and int(ls) != int(p.lightset):
        out.append('its light set changes from %d to %d (the layer\'s): it is lit and fogged as that layer\'s models'
                   % (p.lightset, int(ls)))
    return out
