"""(1.12) What a stage's files hold that its own code shows one at a time, or not at all (the 1.11 audit of every
vanilla stage folder):

- **render helpers** (`helpers`): draw range 6 (render layer 15: the game's table 0x1016C11C, read by 0x0315840C;
  1.12's draw-range trace in the internals notes) and the blend-buffer / shadow helper models (BlendBufferMerge,
  BB_MERGE, shadow volumes): never drawn or picked in the editor;
- **event overlays** (`overlays`): full-screen fades, colour planes, white-outs, look / flight effects the stage's code
  shows for an event (FX_fadein, colorplane, Whiteout, REVIVAL_WHITE, Look, Hikou): hidden by default;
- **parts at the origin** (`at_origin`): animated dys_ / dyr_ parts sitting at the origin with nothing bound to them
  (joints and dummies the stage's code moves or follows): hidden by default;
- **states and variants** (`groups`): parts drawn on top of each other that the stage's code shows one at a time (open /
  closed, broken / intact, day / evening, its forms and patterns): the same drawn bounds, or the same name but for a
  state word or a number with overlapping bounds. One of each group is shown (View > Layout > States picks which;
  kept with the project, never written); the checks warn that a stage clone draws every state at once (it runs the
  generic stage, which shows every model).
"""
import re

HELPER = re.compile(r'(BlendBufferMerge|BB_MERGE|blend_buffer|BlendBuffer|shadow_model|ShadowVolume|shadow_volume)',
                    re.I)
OVERLAY = re.compile(r'(FX_fadein|fadein|colorplane|ColorPlane|Whiteout|WhiteOut|REVIVAL_WHITE|_Look_|_Look$|Hikou)')
STATE_WORDS = re.compile(r'(Open|Close|Half|Appear|Hide|Break|break|On|OFF|Off|Look|ReLook|Angry|Pattern|Walk|Static|'
                         r'Greeting|Sleep|Wake|Dash|Return|Noise|Title|Beam|Before|After|Normal|Damage|Broken|Day|'
                         r'Night|Evening|Ver|Type|Phase|Form|State|_[A-D]_|_[A-D]$)')


def _own(doc):
    """the stage's own parts (imported / copied / split parts are never auto-hidden or grouped)"""
    return {n: p for n, p in doc.parts.items() if getattr(p, 'origin', 'stage') == 'stage' and not p.keyed}


def helpers(doc):
    """{part: why} of the render helpers"""
    out = {}
    for n, p in _own(doc).items():
        try:
            dr = int(p.draw_range)
        except (TypeError, ValueError):
            dr = 0
        if dr >= 6:
            out[n] = ('a render helper (draw range %d: the game\'s render layer 15, its blend buffers / shadows), not a '
                      'model the game draws as one' % dr)
        elif HELPER.search(n):
            out[n] = 'a render helper (a blend-buffer / shadow model), not a model the game draws as one'
    return out


def overlays(doc):
    """{part: why} of the event overlays (hidden by default)"""
    return {n: 'an event effect the stage\'s own code shows (a fade, a colour plane, a white-out, a look): hidden '
               'until shown' for n in _own(doc) if OVERLAY.search(n)}


def _bounds(doc):
    """{part: (lo, hi)} of the parts' drawn bounds at frame 0 (cached while the parts' files are the same)"""
    from . import render as RD
    key = tuple((n, id(p.files.get('model.nud')), id(p.files.get('model.vbn')), tuple(p.anims)) for n, p in
                sorted(doc.parts.items()))
    c = getattr(doc, '_variant_bounds', None)
    if c is not None and c[0] == key:
        return c[1]
    out = {}
    for n, p in doc.parts.items():
        if not p.files.get('model.nud'):
            continue
        try:
            lo, hi = RD.PartModel(p).bounds(0)
            if all(abs(float(v)) < 1e30 for v in list(lo) + list(hi)):
                out[n] = ([float(v) for v in lo], [float(v) for v in hi])
        except Exception:           # noqa: BLE001
            continue
    doc._variant_bounds = (key, out)
    return out


def at_origin(doc):
    """{part: why} of animated dys_ / dyr_ parts at the origin with nothing bound to them"""
    from . import stage as ST
    b = _bounds(doc)
    bound = set()
    for c in doc.lvd.collisions:
        ln = ST.link_name(c.subname) if c.subname else ''
        if ln:
            bound.add(ln)
    out = {}
    for n, p in _own(doc).items():
        if n.startswith('stc_') and n not in bound and not p.keyed and n in b and getattr(doc, 'form', 'melee') == \
                'melee' and \
                not (getattr(p, 'stage_pose', None) or {}):
            # (1.13) a still model at the origin (its middle on x = 0, its foot or middle on y = 0, small): only a stage's
            # code puts a still model anywhere else (75m's Donkey Kong, Duck Hunt's dog, Game & Watch's actors ...)
            lo, hi = b[n]
            cx, ext = (lo[0] + hi[0]) / 2, max(hi[k] - lo[k] for k in range(3))
            if abs(cx) < 3.0 and (abs((lo[1] + hi[1]) / 2) < 3.0 or abs(lo[1]) < 1.0) and ext < 80.0 and \
                    p.draw_range in (0, 1, 3, 4) and not _on_collision(doc, lo, hi):
                out[n] = ('a still model at the stage\'s origin: the stage\'s own code places it (not traced: not '
                          'shown; View > Show code-placed parts)')
            continue
        if not n.startswith(('dys_', 'dyr_')) or n in bound or p.keyed or n not in b:
            continue
        if (getattr(p, 'stage_pose', None) or {}).get('track'):        # (1.14) its stage's code places it (emulated)
            continue
        if p.animation() is None and not n.startswith('dys_'):
            continue
        lo, hi = b[n]
        c = [(lo[k] + hi[k]) / 2 for k in range(3)]
        ext = max(hi[k] - lo[k] for k in range(3))
        # (1.13) its middle on x = 0 and its middle or its foot on y = 0 (1.12: its middle only), up to 80 (1.12: 40)
        if abs(c[0]) < 3.0 and (abs(c[1]) < 3.0 or abs(lo[1]) < 1.0) and ext < 80.0 and not _moves(p) and \
                not _on_collision(doc, lo, hi):
            out[n] = ('an animated part at the origin with nothing bound to it: the stage\'s own code places it (or '
                      'follows it)')
    return out


MOVES = 40.0


def _on_collision(doc, lo, hi):
    """(1.13) whether a point of the stage's collision lies in the part's place (x, y): then it is the stage's own ground
    there (an Omega form's platform, a room's floor), not an actor waiting for its code"""
    for c in doc.lvd.collisions:
        for v in c.verts:
            if lo[0] - 2.0 <= float(v[0]) <= hi[0] + 2.0 and lo[1] - 2.0 <= float(v[1]) <= hi[1] + 2.0:
                return True
    return False


def _moves(part):
    """its own animation takes it away from where it is at frame 0 (a bird's flight: not a part the code places)"""
    from . import render as RD
    try:
        pm = RD.PartModel(part)
        n = pm.anim.frames if pm.anim is not None else 0
        if n < 2:
            return False
        lo0, hi0 = pm.bounds(0)
        c0 = [(lo0[k] + hi0[k]) / 2 for k in (0, 1)]
        for j in range(1, 8):
            lo, hi = pm.bounds(n * j // 8)
            # (1.13) its middle travels away (a flight): a part flickering or turning in place (75m's fire) is not that
            if max(abs((lo[k] + hi[k]) / 2 - c0[k]) for k in (0, 1)) > MOVES:
                return True
    except Exception:               # noqa: BLE001
        return False
    return False


def _iou(a, b):
    lo = [max(a[0][k], b[0][k]) for k in (0, 1)]
    hi = [min(a[1][k], b[1][k]) for k in (0, 1)]
    inter = max(0.0, hi[0] - lo[0]) * max(0.0, hi[1] - lo[1])
    ar = lambda x: max(1e-6, (x[1][0] - x[0][0]) * (x[1][1] - x[0][1]))   # noqa: E731
    return inter / (ar(a) + ar(b) - inter + 1e-9)


def _stem(n):
    s = STATE_WORDS.sub('~', n)
    return re.sub(r'\d+', '#', s)


def groups(doc, skip=()):
    """[(title, [parts])] of the parts the stage's code shows one at a time (the first of each the one shown by
    default): the same drawn bounds (within 0.6, larger than 2), or the same name stem (a state word / a number apart)
    with overlapping bounds (more than 30 % of the first's)"""
    b = _bounds(doc)
    own = _own(doc)
    # (1.16) a part the stage's preview track shows / hides is drawn one state at a time already (its code's own
    # timing: Castle Siege's statues, Kalos's rooms ...): not a group
    from . import bake as BK
    done = BK.baked(doc)
    names = sorted(n for n in b if n in own and n not in skip and not own[n].is_background and n not in done and
                   not (getattr(own[n], 'stage_pose', None) or {}).get('track'))
    used, out = set(), []
    for i, a in enumerate(names):
        if a in used:
            continue
        g = [a]
        for c in names[i + 1:]:
            if c in used:
                continue
            pa, pc = b[a], b[c]
            same = all(abs(pa[0][k] - pc[0][k]) < 0.6 and abs(pa[1][k] - pc[1][k]) < 0.6 for k in range(3))
            if same and max(pa[1][k] - pa[0][k] for k in range(3)) > 2.0:
                g.append(c)
        if len(g) > 1:
            used.update(g)
            out.append(('the same place: %s' % _stem(a), g))
    by = {}
    for n in names:
        if n not in used:
            by.setdefault(_stem(n), []).append(n)
    for s, g in sorted(by.items()):
        if len(g) < 2 or s == g[0]:
            continue
        g2 = [g[0]] + [c for c in g[1:] if _iou(b[g[0]], b[c]) > 0.3]
        if len(g2) > 1:
            out.append(('variants of %s' % s, g2))
    return out


def chosen(doc):
    return dict(doc.scene.data.get('view', {}).get('states', {}))


def hidden(doc):
    """the parts the states shown hide (each group's others; cached while the parts and choices are the same)"""
    ch = chosen(doc)
    _bounds(doc)
    key = (id(getattr(doc, '_variant_bounds', None)), tuple(sorted(ch.items())), tuple(doc.parts),
           id(getattr(doc, 'preview_track', None)))
    c = getattr(doc, '_variant_hidden', None)
    if c is not None and c[0] == key:
        return c[1]
    out = set()
    skip = set(helpers(doc)) | set(overlays(doc)) | set(at_origin(doc))
    for title, g in groups(doc, skip):
        keep = ch.get(title, g[0])
        if keep not in g:
            keep = g[0]
        out |= {n for n in g if n != keep}
    doc._variant_hidden = (key, out)
    return out


def set_state(doc, title, part):
    v = doc.scene.data.setdefault('view', {})
    v.setdefault('states', {})[title] = part


FAR_EXTENT, FAR_BEHIND = 600.0, -60.0


def far_parts(doc):
    """(1.12) the parts drawn as the far layer: draw range 2 or 5 (render layers 7 and 14 of the game's table
    0x1016C11C) and far by their geometry (larger than FAR_EXTENT or wholly behind z FAR_BEHIND); draw ranges 3 / 4
    (layers 12 / 13: glows, neon, grass, effects on the stage) and near draw-range-2 parts are drawn in the stage's
    pass, depth-tested (their blending their materials')"""
    b = _bounds(doc)
    out = set()
    for n, p in doc.parts.items():
        try:
            dr = int(p.draw_range)
        except (TypeError, ValueError):
            continue
        if getattr(p, 'origin', 'stage') != 'stage' or getattr(p, 'layer_set', False):
            # an imported / copied part on a background layer, (1.13) or one whose layer was set in the editor: as set
            if dr >= 2:
                out.add(n)
            continue
        if dr not in (2, 5):
            continue
        if n not in b:
            out.add(n)
            continue
        lo, hi = b[n]
        if max(hi[k] - lo[k] for k in range(3)) > FAR_EXTENT or hi[2] < FAR_BEHIND:
            out.add(n)
    return out
