"""(1.12) Stage templates: recipes the editor applies to a vanilla stage of the user's own data folder (nothing of the
game ships with the editor). File > New from template opens the base stage and runs the recipe with the editor's own
edits; the result is saved as a new stage clone as any vanilla stage is.

"Miiverse, neutral lighting, rising top platform" (`miiverse_rising`), on stage/melee/Miiverse:

- its main stage (stc_ring_set), its platforms (stc_platform_set) and its backdrop (stc_background_set, stc_mark_set);
  the Miiverse posts its own code places (stc_frame_set, stc_messageboard_set and the dyr_*Motion_set joints they
  follow) are left out: a stage clone runs the generic stage, which would draw them at the origin;
- a neutral light set: every light set its models use (Miiverse: set 0) written in its render/light_set_param.bin as
  one white directional light from the front and above (angles -45, 0, 0: travelling (0, -0.707, -0.707)), the other
  two directional lights off, a mid grey ambient (value 0.5), no tint (saturation 0), the set's fog colour black
  (Miiverse's own for set 0); the file's layout and every other value as they were. The game's light-set builder
  0x03413008 reads it (1.7's trace), the game view draws it;
- its top platform rising up and coming back down now and then, the way Kalos Pokemon League's hall platforms do
  (traced in Kalos's code, v288; the internals notes, "The Miiverse template (1.12)"): the top platform's triangles
  split into a part of their own (`formats.nud_keep_triangles`), animated with keys (1.5) with its collision
  (COL_00_PlatformC_through) bound to it, the keys baked frame by frame from Kalos's motion (`kalos_rise`,
  `kalos_return`), played once (1.9) and started by the Logic tab (1.11): timer 1 runs from the start for the hall's
  time (10 s), and when it reaches 0 the animation restarts and the timer starts again for the whole cycle.

(1.17) "Blank Stage A" (`blank_a`), on stage/melee/Miiverse: a plain starting point. Miiverse's layout as it is (its
collision file untouched: the ground COL_00_Floor01 and the three drop-through platforms, the 8 spawns, the 8 respawns,
the item spawner, the Final Smash points, the camera box (-170..170, -80..130) and the blast zone (-250..250,
-138..192)), the same neutral light set as above, and only what fighters stand on drawn: its ground (stc_ring_set) and
its three platforms (stc_platform_set, one model). Everything else is left out: the backdrop (stc_background_set), the
Miiverse marks behind it (stc_mark_set), the posts and their frames (stc_messageboard_set, stc_frame_set) and the three
joints they follow (dyr_FighterCallMotion_set, dyr_dummyMotion_set, dyr_shootDownMotion_set). Miiverse's ground and
platforms are one mesh each with nothing else baked into them (a green checked side and a white top): kept whole. No
rising platform (that is the other template).

Kalos (stage class at 0x0245BA90, its update 0x0245DA00): a phase machine (+0x1978) with the time in it (+0x1968):
phase 1 stays in the current room for its time (params list +0x1140: the hall 600 frames, each room 1500;
Kalos_stdat.bin values 1-5), then picks the next room (a room after the hall, the hall after a room: 0x0245DAC0 -
0x0245DC18); phase 2 ends the room (the hall: at once, 0x0245C3B0); phase 3 leaves it: the hall's two side platforms
(stc_B00_YAKUMONO_bighall_surinuke_set, the link at +0x29D4) rise (0x0245C794: speed 0.1 (+0x1168) plus 0.015 a frame
(+0x116C), at most 5.0 (+0x1170), until 200 up (+0x1158)), model and collision moved together (0x0245C5A8:
0x03159248 and the link mover 0x0315EF88); phase 4 is the ride to the next room (150 frames, 0x10062790); phase 5
arrives (back in the hall: the platforms come down, 0x0245D4D8: from 200 at 4.0 a frame (+0x115C) less 0.041 a frame
(+0x1160), at least 0.2 (+0x1164), until 0). No warning comes first for the hall (phase 2 returns at once).
"""
from . import gimmicks as GM
from . import keyframes as KF

# Kalos's values (its stdat, read with its deserializer 0x0245AD80's layout; the executable's constants)
KALOS = {'hall': 600.0, 'room': 1500.0, 'ride': 150.0, 'top': 200.0, 'up_speed': 0.1, 'up_accel': 0.015,
         'up_max': 5.0, 'down_speed': 4.0, 'down_accel': -0.041, 'down_min': 0.2}
KALOS_STDAT = {'hall': 1, 'room': 2, 'top': 7, 'down_speed': 8, 'down_accel': 9, 'down_min': 10, 'up_speed': 11,
               'up_accel': 12, 'up_max': 13}       # token indices in Kalos_stdat.bin (params +0x1140 .. +0x1170)
KEY_STEP = 4                                        # a key every 4 frames along the curves (linear between)

TEMPLATES = [
    {'key': 'blank_a', 'title': 'Blank Stage A', 'base': 'Miiverse', 'form': 'melee',
     'description': 'A plain stage to build on: Miiverse\'s ground and three platforms, its spawn and respawn points, '
                    'item spawner, camera and blast zone, with a plain even light. No background and no decoration: '
                    'add your own parts (Take parts, Import model) or change anything. Built from your own Miiverse '
                    'folder; save it as a new stage clone.'},
    {'key': 'miiverse_rising', 'title': 'Miiverse, neutral lighting, rising top platform', 'base': 'Miiverse',
     'form': 'melee',
     'description': 'Miiverse\'s main stage and platforms (its posts left out), a plain even light (white from the '
                    'front and above, mid ambient, no tint), and its top platform rising up and coming back down now '
                    'and then the way Kalos Pokemon League\'s hall platforms do (10 s down, then up 200 in about 2.6 '
                    's, gone 30 s, back down in about 1.9 s; Kalos\'s own timing and motion). Built from your own '
                    'Miiverse folder; save it as a new stage clone.'},
]
BLANK_KEEP = ['stc_ring_set', 'stc_platform_set']         # (1.17) Blank Stage A: what fighters stand on
DROP = ['dyr_FighterCallMotion_set', 'dyr_dummyMotion_set', 'dyr_shootDownMotion_set', 'stc_frame_set',
        'stc_messageboard_set']
SPLIT_FROM, TOP_PART, TOP_COL = 'stc_platform_set', 'stc_platform_top_set', 'COL_00_PlatformC_through'
NEUTRAL = {'dir': (-45.0, 0.0, 0.0), 'dir_value': 1.0, 'ambient': 0.5}


def kalos_values(kalos_stdat=None):
    """KALOS, from the user's Kalos_stdat.bin when given (bytes)"""
    out = dict(KALOS)
    if kalos_stdat:
        try:
            tk = GM.stdat_tokens(kalos_stdat)
            if tk[0][0] == 0x20:
                for k, i in KALOS_STDAT.items():
                    out[k] = float(tk[i][1])
        except (IndexError, ValueError, TypeError):
            return dict(KALOS)
    return out


def kalos_rise(k=KALOS):
    """the hall platforms' rise, frame by frame (0x0245C794 at a frame rate of 1): [height after frame 1, 2, ...]
    up to the first at or past the top"""
    y, v, out = 0.0, k['up_speed'], []
    while True:
        y += v
        v = min(v + k['up_accel'], k['up_max'])
        out.append(y)
        if y >= k['top'] or len(out) > 100000:
            return out


def kalos_return(k=KALOS):
    """their way back (0x0245D4D8): [height after frame 1, 2, ...] down to 0"""
    y, v, out = k['top'], k['down_speed'], []
    while True:
        y = max(0.0, y - v)
        v = max(v + k['down_accel'], k['down_min'])
        out.append(y)
        if y <= 0.0 or len(out) > 100000:
            return out


def kalos_cycle(k=KALOS):
    """(rise frames, hold frames, return frames, the whole cycle's frames, the first rise's frame): the hold is the
    ride there and back (2 x 150) and a room's time (1500); a room's own arrival, ending and leaving frames (each
    room's code) are not in it"""
    r, d = len(kalos_rise(k)), len(kalos_return(k))
    hold = 2 * k['ride'] + k['room']
    return r, int(hold), d, int(k['hall'] + r + hold + d), int(k['hall'])


def platform_keys(k=KALOS, step=KEY_STEP):
    """[(frame, height)] of the template's animation: 0 at frame 0, the rise, the top held, the return (a key every
    `step` frames along the curves and at each end), and its length"""
    up, down = kalos_rise(k), kalos_return(k)
    r, hold, d, _cyc, _first = kalos_cycle(k)
    keys = [(0, 0.0)]
    for f in range(step, r, step):
        keys.append((f, up[f - 1]))
    keys.append((r, up[-1]))
    keys.append((r + hold, up[-1]))
    for f in range(step, d, step):
        keys.append((r + hold + f, up[-1] - (k['top'] - down[f - 1])))
    keys.append((r + hold + d, 0.0))
    return keys, r + hold + d


# ---------------------------------------------------------------- the neutral light set
def _param_tokens(d):
    import struct
    sizes = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 4}
    i, toks = 8, []
    while i < len(d):
        t = d[i]
        if t == 32:
            toks.append(('G', struct.unpack('>I', d[i + 1:i + 5])[0], i))
            i += 5
        elif t == 8:
            n = struct.unpack('>I', d[i + 1:i + 5])[0]
            i += 5 + n
        else:
            toks.append((t, None, i))
            i += 1 + sizes[t]
    return toks


def neutral_light_set(data, sets):
    """render/light_set_param.bin's bytes with the light sets `sets` (0-15) made neutral (NEUTRAL: its first light a
    white directional one from the front and above, its second and third off, its fourth a mid grey ambient, its fog
    colour black): values written in place, each with its own type (the file's layout unchanged)"""
    import struct
    if data[:4] != b'\xff\xff\x00\x00':
        raise ValueError('not a light_set_param.bin')
    buf = bytearray(data)
    toks = _param_tokens(data)
    groups = [k for k, t in enumerate(toks) if t[0] == 'G']
    lights = next((k for k in groups if toks[k][1] == 68), None)
    fogs = next((k for k in groups if toks[k][1] == 17), None)
    if lights is None:
        raise ValueError('light_set_param.bin: no group of 68 lights')
    vals = [t for t in toks[lights + 1:] if t[0] != 'G'][:68 * 8]
    per = len(vals) // 68

    def put(tok, v):
        t, _n, at = tok
        if t == 7:
            struct.pack_into('>f', buf, at + 1, float(v))
        elif t in (5, 6):
            struct.pack_into('>i' if t == 5 else '>I', buf, at + 1, int(v))
        elif t in (3, 4):
            struct.pack_into('>h' if t == 3 else '>H', buf, at + 1, int(v))
        else:
            buf[at + 1] = int(v) & 0xFF
    ax, ay, az = NEUTRAL['dir']
    for s in sets:
        b = s + 1
        for li in range(4):
            e = vals[(b * 4 + li) * per:(b * 4 + li) * per + 8]
            if li == 0:
                row = (1, 1, 0.0, 0.0, NEUTRAL['dir_value'], ax, ay, az)
            elif li == 3:
                row = (1, 0, 0.0, 0.0, NEUTRAL['ambient'], 0.0, 0.0, 0.0)
            else:
                row = (0, 1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
            for tok, v in zip(e, row):
                put(tok, v)
        if fogs is not None:
            fv = [t for t in toks[fogs + 1:] if t[0] != 'G'][b * 3:b * 3 + 3]
            for tok, v in zip(fv, (0.0, 0.0, 0.0)):
                put(tok, v)
    return bytes(buf)


# ---------------------------------------------------------------- the recipe
class TemplateError(Exception):
    pass


def _top_platform(doc):
    """the highest drop-through collision of the stage (Miiverse: COL_00_PlatformC_through) and the y between it and
    the next highest one"""
    from . import collision as C
    from . import scene as SC
    plats = []
    for c in doc.lvd.collisions:
        if C.drop_through(c):
            pts = SC.col_world(c)
            plats.append((max(p[1] for p in pts), min(p[0] for p in pts), max(p[0] for p in pts), c.name))
    if not plats:
        raise TemplateError('the stage has no drop-through platform')
    plats.sort(reverse=True)
    top = plats[0]
    below = plats[1][0] if len(plats) > 1 else top[0] - 20.0
    return top, (top[0] + below) / 2.0


def apply(ed, key, kalos_stdat=None, log=print):
    """the template `key` applied to the Editor ed (its doc: the template's base stage, opened from the user's own
    folder); returns a summary dict. The undo history starts after it (a template is where the stage starts)"""
    from . import copyparts as CP
    from . import formats as FM
    from . import logic as LGX
    t = next((x for x in TEMPLATES if x['key'] == key), None)
    if t is None:
        raise TemplateError('no template %r' % key)
    doc = ed.doc
    if doc.name != t['base']:
        raise TemplateError('the template is built on %s, not %s' % (t['base'], doc.name))
    if key == 'blank_a':
        return apply_blank(ed, t, log)
    if SPLIT_FROM not in doc.parts:
        raise TemplateError('%s has no %s' % (doc.name, SPLIT_FROM))
    k = kalos_values(kalos_stdat)
    out = {'template': key}
    # 1. the posts its code places: left out
    for n in DROP:
        if n in doc.parts:
            ed.delete_part(n)
    out['dropped'] = [n for n in DROP]
    # 2. the top platform as a part of its own
    (ty, x0, x1, col), split = _top_platform(doc)
    src = doc.parts[SPLIT_FROM]
    nud = src.files['model.nud']

    def is_top(tri):
        cy = float(tri[:, 1].mean())
        cx = float(tri[:, 0].mean())
        return cy > split and x0 - 25.0 <= cx <= x1 + 25.0
    top_nud, kept, dropped = FM.nud_keep_triangles(nud, is_top)
    rest_nud, _k2, _d2 = FM.nud_keep_triangles(nud, lambda tri: not is_top(tri))
    if not kept:
        raise TemplateError('no triangle of %s above y %.1f' % (SPLIT_FROM, split))

    def go():
        from . import stage as ST
        part = ST.Part(TOP_PART, dict(src.files), {}, origin='split from %s' % SPLIT_FROM,
                       note='the top platform (template %s)' % key)
        part.files['model.nud'] = top_nud
        doc.parts[TOP_PART] = part
        src.files['model.nud'] = rest_nud
    ed.edit('split the top platform out of %s' % SPLIT_FROM, go)
    out['split'] = {'kept': kept, 'left': dropped, 'at_y': split, 'collision': col}
    # 3. animated with keys, its collision bound
    piv = KF.centre(doc.parts[TOP_PART])
    name = ed.animate_part(TOP_PART, piv, 1000, 'once')
    ed.set_parent(['col:' + col], 'part:' + name)
    keys, length = platform_keys(k)
    ed.set_animation(name, length=length, mode='once')

    def fn(p, a):
        b = p.bones()[0].name
        for f, h in keys:
            KF.put(a, b, 'pos', f, [0.0, float(h), 0.0], 'linear')
    ed._key_edit('the top platform\'s keys (Kalos\'s rise and return)', name, fn)
    ed.set_start(name, event='logic')
    out['part'], out['keys'], out['length'] = name, len(keys), length
    # 4. the logic: timer 1 from the start (the hall's time), then the whole cycle
    r, hold, d, cyc, first = kalos_cycle(k)
    lg = ed.logic()
    lg['timers'] = [x for x in lg['timers'] if int(x['n']) != 1] + [
        {'n': 1, 'name': 'Kalos cycle', 'start': round(first / 60.0, 4)}]
    lg['rules'].append({'name': 'Rise and return like Kalos', 'mode': 'becomes',
                        'conditions': [{'kind': 'timer', 'variant': 0, 'not': False, 'a': 1.0, 'b': 0.0}],
                        'actions': [{'kind': 'animation', 'variant': 2, 'a': name, 'b': 0.0, 'part': ''},
                                    {'kind': 'timer', 'variant': 0, 'a': 1.0, 'b': round(cyc / 60.0, 4),
                                     'part': ''}]})
    ed.set_logic(lg, 'the template\'s rule: rise and return every %.2f s' % (cyc / 60.0))
    out['cycle'] = {'rise': r, 'hold': hold, 'return': d, 'period': cyc, 'first': first}
    # 5. the neutral light set
    rel = 'render/light_set_param.bin'
    if rel not in doc.files:
        raise TemplateError('%s has no %s' % (doc.name, rel))
    sets = sorted({int(p.lightset) for p in doc.parts.values() if 0 <= int(p.lightset) <= 15} or {0})

    def light():
        doc.files[rel] = neutral_light_set(doc.files[rel], sets)
    ed.edit('neutral lighting', light)
    out['light_sets'] = sets
    ed.undo_stack.clear()
    ed.redo_stack.clear()
    ed.dirty = True
    ed.changed()
    log('template %s: %s' % (t['title'], ', '.join('%s %s' % kv for kv in out.items() if kv[0] != 'template')))
    return out


def apply_blank(ed, t, log=print):
    """(1.17) Blank Stage A: every part but BLANK_KEEP left out, the collision file as it is, the neutral light set"""
    doc = ed.doc
    missing = [n for n in BLANK_KEEP if n not in doc.parts]
    if missing:
        raise TemplateError('%s has no %s' % (doc.name, ', '.join(missing)))
    out = {'template': t['key']}
    dropped = [n for n in list(doc.parts) if n not in BLANK_KEEP]
    for n in dropped:
        ed.delete_part(n)
    out['kept'], out['dropped'] = list(BLANK_KEEP), dropped
    rel = 'render/light_set_param.bin'
    if rel not in doc.files:
        raise TemplateError('%s has no %s' % (doc.name, rel))
    sets = sorted({int(p.lightset) for p in doc.parts.values() if 0 <= int(p.lightset) <= 15} or {0})

    def light():
        doc.files[rel] = neutral_light_set(doc.files[rel], sets)
    ed.edit('neutral lighting', light)
    out['light_sets'] = sets
    ed.undo_stack.clear()
    ed.redo_stack.clear()
    ed.dirty = True
    ed.changed()
    log('template %s: kept %s; left out %s; neutral light set(s) %s' % (t['title'], ', '.join(BLANK_KEEP),
                                                                       ', '.join(dropped), sets))
    return out


def cycle_text(k=KALOS):
    r, hold, d, cyc, first = kalos_cycle(k)
    return ('first rise at %d frames (%.1f s), up in %d frames, held %d, down in %d, every %d frames (%.2f s)'
            % (first, first / 60.0, r, hold, d, cyc, cyc / 60.0))

