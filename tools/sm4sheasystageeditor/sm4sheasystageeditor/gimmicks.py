"""(1.6) The collision file's gimmick sections: damage shapes, general shapes, general points (and, read only,
enemy generators), what the game does with each, and the damage floors.

What the game does (v288, read in its code; the user guide's "Gimmicks (1.6)" has the summary):

- Every `param/*.lvd` of a stage is loaded by StageBase (0x03147410: `*.lvd`), its elements filed by kind and handed to
  the stage class's `notify_loaded_lvd_element` / `filter_loaded_lvd_element` (vtable +0x34C / +0x354; StageBase's own
  do nothing: 0x0314B9C8 `blr`, 0x0314B9CC `li r3, 1`). Only stage classes' own code looks the gimmick elements up.
- The one generic use of the gimmick sections: StageBase's lvd setup (0x0314B060) reads the **Final Smash points**
  (general points tagged `_tag____0000_Kirifuda<Pikmin|Ike1|Ike2|Ness|Pit>`, type 4: 0x03160E78 through the tag
  lookup 0x03160DBC) for every stage, a new stage slot's too. Every other general point / shape and every damage shape
  is read only by a stage class (Luigi's Mansion's pillars: `0x03142A48(stage, name)` from 0x02D19C44; Castle Siege:
  0x02D0E610 / 0x02D0E6B0): a new stage slot (the generic StageBaseCafe) keeps them but nothing uses them.
- **Damage floors**: a surface kind whose CollisionAttribute_cafe row has a damage type (1 spikes 0x12, 2 lava 0x13,
  3 frostbite 0x14, 4 hurt 0x1F: the community sheet's column after traction) makes the fighter's ground code
  (0x02C3895C) ask the stage (0x03142764): types 1-3 call vtable +0x35C, StageBase's 0x0314C218 answers 0 (no attack),
  so they hurt only on stages whose class overrides it (Mario Maker 0x024886B8, Orbital Gate 0x02C9BC8C, the Great
  Cave Offensive 0x02CA49EC, My Stage 0x0264AF88, 0x024D1B24); type 4 calls +0x364, StageBase's 0x0314C330 answers 1
  with a default attack (the generic stage's: 25.0 at +0x1C, angle 361 at +0x24, 100 at +0x28, 50 at +0x30), so
  **Hurt lines hurt in a new stage slot**, spikes / lava / frostbite lines don't.
- Ladders (GconEventLadder, ctor 0x02A878D4: 75m, Wrecking Crew, Palutena's Temple), springs (GconEventSpring,
  0x0312B814: Windy Hill, PAC-LAND, Flat Zone X, Gaur Plain, Palutena's Temple, Boxing Ring) and area gimmicks
  (GconArea 0x031280C0, kind 0xA: Delfino Plaza 0x02D06E80, Wuhu Island 0x02CEB1C0, ...) are made by stage classes'
  own code, with positions in that code (none of them reads an lvd section): not in the files at all.
- (1.7) Sm4shCloneTool 2.6's stage gimmicks make them on its stage clones from tagged elements of the file (HAZARDS:
  general rectangles `_tag_LDR` / `_tag_SPR` / `_tag_WTR`, a spring's power a general point with its tag) and answer
  spikes / lava / frostbite floors with the attack in `_tag_DMG000k` / `_tag_DMK000k` points (FLOOR_FIELDS).
- (1.8) Sm4shCloneTool 2.7 makes the rest (HAZARDS_18; the README's "Hazards in game, part 2 (1.8)"):
  rectangles `_tag_CNV` conveyors and `_tag_WND` wind (the gimmick module's third area kind, which every battle object's
  area pass reads and pushes it by: Mario Maker's / Peach's Castle 64's conveyors), `_tag_BRL0001_NAME` barrel cannons
  (Kongo Jungle 64's own class, its models the parts NAME_in_set / NAME_set / NAME_move_set), `_tag_BRK0001_LINK` /
  `_tag_FAL0001_LINK` breaking / falling platforms (a collision link: a bound part's or a rigged collision's); points
  `_tag_HRT0001_LINK` / `_tag_HIT0001_LINK` that make the link's damage shapes hurt / take hits. Each one's values are
  a general point with its 12-character tag (x, y, z: SETTINGS), a damage shape's in its own point.
"""
import copy
import math

from . import _paths  # noqa: F401
import lvd as L  # noqa: E402

# the scene's kinds for the three sections
SECTIONS = {'dmg': 'damage', 'shape': 'shapes', 'gpt': 'points'}
TITLES = {'dmg': 'damage shape', 'shape': 'general shape', 'gpt': 'general point'}
SHAPE_TYPES = {1: 'point', 2: 'circle', 3: 'rectangle', 4: 'path'}
DAMAGE_TYPES = {2: 'sphere', 3: 'capsule'}

# the Final Smash points StageBase reads on every stage (0x03160E78; the tags at 0x1016C5A4..0x1016C614)
KIRIFUDA = [
    ('Pikmin', 'Olimar\'s Final Smash (End of Day)'),
    ('Ike1', 'Ike\'s Final Smash (Great Aether), its first point'),
    ('Ike2', 'Ike\'s Final Smash (Great Aether), its second point (none: the first point is used)'),
    ('Ness', 'Ness\'s Final Smash (PK Starstorm) (none: Ike\'s second point is used)'),
    ('Pit', 'Pit\'s Final Smash (Three Sacred Treasures)'),
]
KIRIFUDA_TAG = '_tag____0000_Kirifuda'

# damage floors: CollisionAttribute_cafe's damage type of a surface kind, and whether a new stage slot hurts with it
DAMAGE_FLOORS = {0x12: (1, 'spikes'), 0x13: (2, 'lava'), 0x14: (3, 'frostbite'), 0x1F: (4, 'hurt')}
LIVE_DAMAGE_FLOORS = (0x1F,)

# (1.7) the hazards Sm4shCloneTool 2.6 makes on its stage clones from the file's tagged elements (its
# stage_gimmicks.py: the game's own GconEventLadder / GconEventSpring / GconArea water, made at the end of the generic
# stage's setup, 0x02D1CF64; the damage floors' answer at 0x0314279C). A general rectangle tagged `_tag_<CODE>nnnn`:
HAZARDS = {'LDR': 'ladder', 'SPR': 'spring', 'WTR': 'water'}
HAZARD_SIZES = {'ladder': (10.0, 60.0), 'spring': (24.0, 8.0), 'water': (160.0, 40.0)}   # spring: Flat Zone X's area
SPRING_POWER = 2.0                     # GconEventSpring's own (+0xAC; Flat Zone X sets 3.5)
# the damage floors' settings: general points `_tag_DMG000k` (x damage, y angle, z knockback growth) and `_tag_DMK000k`
# (x base knockback, y set knockback, z effect), k = 1 spikes, 2 lava, 3 frostbite; read when a fighter touches one
FLOOR_TYPES = {1: 'spikes', 2: 'lava', 3: 'frostbite'}
FLOOR_KINDS = {1: 0x12, 2: 0x13, 3: 0x14}
FLOOR_FIELDS = [('damage', 'DMG', 0), ('angle', 'DMG', 1), ('growth', 'DMG', 2), ('base', 'DMK', 0), ('set', 'DMK', 1),
                ('effect', 'DMK', 2)]
# the generic stage's own attack for these floors (0x0314C218: damage 25.0, angle 361, growth 100, set 0, base 50,
# effect 0), the effect per type a suggestion (the community sheet's element ids: 0 normal, 5 flame, 4 freezing)
FLOOR_DEFAULTS = {t: {'damage': 25.0, 'angle': 361, 'growth': 100, 'base': 50, 'set': 0, 'effect': e}
                  for t, e in ((1, 0), (2, 5), (3, 4))}
EFFECTS = [(0, 'normal'), (2, 'slash'), (3, 'electric'), (4, 'freezing'), (5, 'flame'), (8, 'slip'), (9, 'sleep'),
           (0xB, 'bury'), (0xC, 'stun'), (0xE, 'flower'), (0x11, 'grass'), (0x12, 'water'), (0x13, 'darkness'),
           (0x14, 'paralyze'), (0x15, 'aura'), (0x1A, 'magic')]


# (1.8) Sm4shCloneTool 2.7's hazards. Rectangles `_tag_<CODE>nnnn[_NAME]` (NAME: the part / link it acts on):
HAZARDS_18 = {'CNV': 'conveyor', 'WND': 'wind', 'BRL': 'barrel cannon', 'BRK': 'breaking platform',
              'FAL': 'falling platform'}
# points `_tag_<CODE>nnnn_LINK` naming a link's damage shapes (its own values: x, y, z)
POINT_HAZARDS = {'HRT': 'hurting damage shapes', 'HIT': 'damage shapes taking hits'}
NAMED = ('BRL', 'BRK', 'FAL', 'HRT', 'HIT')
HAZARD_SIZES.update({'conveyor': (100.0, 12.0), 'wind': (120.0, 80.0), 'barrel cannon': (15.0, 15.0)})
# their values: (field, the point's axis 0 x / 1 y / 2 z, default (the executable's own when there is no point), tip)
SETTINGS = {
    'conveyor': [('speed', 0, 0.5, 'how fast it carries fighters, a frame; negative: to the left (Peach\'s Castle 64\'s '
                                   '0.5)')],
    'wind': [('strength', 0, 0.5, 'how hard it pushes, a frame (the executable\'s own 0.5, as a conveyor\'s)'),
             ('angle', 1, 0.0, 'which way it blows, degrees (0 right, 90 up)')],
    'barrel cannon': [('angle', 0, 80.0, 'the launch angle (Kongo Jungle 64\'s 80)'),
                      ('power', 1, 100.0, 'the launch\'s base knockback (Kongo Jungle 64\'s 100)'),
                      ('auto', 2, 240.0, 'frames until it fires by itself (Kongo Jungle 64\'s 240); 0: only the '
                                         'player fires it')],
    'breaking platform': [('life', 0, 0.0, 'damage it takes before it breaks (0: count hits)'),
                          ('hits', 1, 1.0, 'hits it takes before it breaks (when life is 0)'),
                          ('return', 2, 0.0, 'frames until it comes back (0: never)')],
    'falling platform': [('delay', 0, 60.0, 'frames it must be stood on before it falls (Mario Maker\'s donut block: '
                                            '60; it shakes when landed on)'),
                         ('return', 1, 300.0, 'frames until it comes back once fallen (0: never)'),
                         ('topspeed', 2, 1.0, 'its top falling speed, a frame (the donut\'s 1.0; it speeds up 0.05 a '
                                              'frame to it)')],
    'hurting damage shapes': [('damage', 0, 10.0, 'the attack\'s damage'), ('angle', 1, 361.0, 'its angle'),
                              ('growth', 2, 100.0, 'its knockback growth')],
    'damage shapes taking hits': [('life', 0, 30.0, 'damage they take before they break'),
                                  ('return', 1, 0.0, 'frames until they come back (0: never)'),
                                  ('trigger', 2, 0.0, 'at 0, what they set off instead of breaking: kind x 10000 + '
                                                      'number (1 falling platform, 2 breaking platform, 3 damage '
                                                      'shapes taking hits, (1.9) 4 an animation), 0 none')]}
HURT_K = [('base', 0, 50.0, 'the attack\'s base knockback (the generic stage\'s own 50 without a point)'),
          ('set', 1, 0.0, 'its set knockback'),
          ('effect', 2, 0.0, 'its effect (0 normal, 5 flame...)')]
TRIGGER_KINDS = {1: 'FAL', 2: 'BRK', 3: 'HIT', 4: 'ANM'}
# (1.9) Mario Maker's donut block's own values (Sm4shCloneTool 2.8's falling platform: stage_gimmicks.DONUT, from
# param/stage/MarioMaker_f_stdat.bin as the game reads it): stood on for its delay (shaking from the landing), a pause
# of half its shake, then a fall of DONUT_ACCEL t^2 / 2 up to its top speed, then the top speed a frame
DONUT_SHAKE, DONUT_ACCEL = 20.0, 0.05


def falling_drop(t, top=1.0):
    """(1.9) how far a falling platform has fallen t frames into its fall (the donut's curve, 0x0248B1D4)"""
    a = DONUT_ACCEL
    if top <= 0:
        return 0.0
    T = top / a
    return a * t * t / 2.0 if t <= T else a * T * T / 2.0 + (t - T) * top


def falling_timeline(delay=60.0, top=1.0, frames=400, y0=0.0):
    """(1.9) [(frame, state, y)] of a falling platform stood on from frame 1 on, as Sm4shCloneTool 2.8 runs it:
    'wait' while its delay counts, 'pause' (half the shake), 'fall' (falling_drop), 'gone' below y -200"""
    out, t = [], 0
    stood, pause, fall = 0.0, None, None
    for f in range(1, frames + 1):
        if fall is not None:
            fall += 1
            y = y0 - falling_drop(fall, top)
            out.append((f, 'fall' if y > -200 else 'gone', y))
            if y <= -200:
                break
            continue
        if pause is not None:
            pause -= 1
            if pause <= 0:
                fall = 0
            out.append((f, 'pause', y0))
            continue
        stood += 1
        if stood >= delay:
            pause = DONUT_SHAKE * 0.5
        out.append((f, 'wait', y0))
    return out
# (1.9) Sm4shCloneTool 2.8's animation events: rectangles `_tag_AREnnnn_<name>` (an area that tells who touches it),
# points `_tag_STPnnnn_<link>` (a link's grounds tell who lands on them) and `_tag_ANMnnnn_<folder>` (a part's play
# settings: x the event, y its value, z 1 once; written by the editor from the part's keys, events.py)
TRIGGER_AREA, TRIGGER_PLATFORM, ANIM_SETTINGS = 'trigger area', 'trigger platform', 'animation settings'
LOGIC = 'logic'                                    # (1.11) the Logic tab's rules: `_tag_LGCnnnn` points (logic.py)
HAZARD_SIZES[TRIGGER_AREA] = (60.0, 40.0)


# (1.10) Sm4shCloneTool 2.9: Hyrule Castle 64's tornado (its own classes: its manager and twister), from general points
# `_tag_TWV0001`..`_TWV0010` (its values: the stdat's 22 words then its catch area's 3 points, x / y / z each) and its
# path `_tag_TWA000k` (a segment's start: x, y, its first value) / `_tag_TWB000k` (its end: x, y, its second value),
# k = 1..4. The three model parts by Hyrule's own names (the manager finds them so: 0x102FB028).
TORNADO_PARTS = ['dyr_twister_set', 'stc_twister_p_set', 'stc_twister_stone_set']
TORNADO_STAGE = 'Hyrule64_f'
TORNADO, TORNADO_PATH = 'tornado values', 'tornado path'
TORNADO_SEGMENTS = 4
# its values (stage_gimmicks.TORNADO's order, the stdat's: Hyrule's manager 0x023E9170 / 0x023EA54C, twister 0x023E8C94 /
# 0x023EB05C read them at params +0x28 + 4 i): (field, tip)
TORNADO_FIELDS = [
    ('wait_min', 'frames it waits before it comes, at least (a random time between these two: 0x023EA54C)'),
    ('wait_max', 'frames it waits before it comes, at most'),
    ('active_min', 'frames it stays, at least (a random time between these two)'),
    ('active_max', 'frames it stays, at most'),
    ('speed', 'how fast it travels along its path, a frame'),
    ('still', 'frames it stands still when it has come and before it leaves, and at each end of its path'),
    ('hold', 'frames it holds a fighter before it lets them go (and over which they rise to its height)'),
    ('offset_y', 'the height of the circle a held fighter goes round, above the tornado\'s place'),
    ('spin', 'how fast a held fighter spins'),
    ('period', 'frames a held fighter takes to go round once'),
    ('radius', 'the radius of the circle a held fighter goes round'),
    ('height', 'how high a held fighter rises'),
    ('launch_a', 'the launch on release (0x37: the fighter\'s speed up from these and its damage), first value'),
    ('launch_b', 'the launch, second value'),
    ('launch_c', 'the launch, third value'),
    ('launch_d', 'the launch, fourth value'),
    ('launch_e', 'the launch, fifth value'),
    ('unused', 'a value no code of the tornado reads (kept as Hyrule\'s)'),
    ('appear_end', 'the frame of its models\' animation where coming ends'),
    ('loop_start', 'the frame its models\' animation loops from while it stays'),
    ('loop_end', 'the frame its models\' animation loops at while it stays'),
    ('leave_end', 'the frame of its models\' animation where leaving ends')]
TORNADO_AREA = [('area_x0', 'its catch area (a triangle round its place): the first point, x'),
                ('area_y0', 'the first point, y'), ('area_x1', 'the second point, x'), ('area_y1', 'the second point, y'),
                ('area_x2', 'the third point, x'), ('area_y2', 'the third point, y')]


def stdat_tokens(data):
    """(1.10) the typed values of a stage's `_stdat.bin` as the game's reader takes them (0x033B5500 / 0x033B5448): an
    8-byte head, then a type byte and its value: 5 int, 6 int, 7 float (4 bytes), 8 a string (length, bytes), 0x20 a
    list (its count: the next values are its elements'), 1 / 2 a byte, 3 / 4 a half. [(type, value)]"""
    import struct
    o, out = 8, []
    while o < len(data):
        t = data[o]
        if t in (5, 6, 7):
            out.append((t, struct.unpack('>f' if t == 7 else '>i', data[o + 1:o + 5])[0]))
            o += 5
        elif t == 8:
            n = struct.unpack('>I', data[o + 1:o + 5])[0]
            out.append((t, data[o + 5:o + 5 + n].decode('latin-1')))
            o += 5 + n
        elif t == 0x20:
            out.append((t, struct.unpack('>I', data[o + 1:o + 5])[0]))
            o += 5
        elif t in (1, 2):
            out.append((t, data[o + 1]))
            o += 2
        elif t in (3, 4):
            out.append((t, struct.unpack('>h', data[o + 1:o + 3])[0]))
            o += 3
        else:
            raise ValueError('stdat: type 0x%X at 0x%X' % (t, o))
    return out


def hyrule_tornado(data):
    """(1.10) Hyrule Castle 64's tornado from its `Hyrule64_f_stdat.bin` as its deserializer reads it (0x023E7DA4: a
    list of 6-value segments, a list of 2-value points, 22 values; formats 0x10057FE0 / E3 / E8): {'segments': [(x0,
    y0, x1, y1, a, b)], 'area': [6 floats], 'values': {field: float}}"""
    tk = stdat_tokens(data)
    i = 0

    def lst(w):
        nonlocal i
        if tk[i][0] != 0x20:
            raise ValueError('Hyrule64_f_stdat.bin: no list at value %d' % i)
        n = tk[i][1]
        i += 1
        out = []
        for _ in range(n):
            out.append(tuple(float(tk[i + j][1]) for j in range(w)))
            i += w
        return out
    segs = lst(6)
    pts = lst(2)
    vals = [float(v) for _t, v in tk[i:i + len(TORNADO_FIELDS)]]
    if len(vals) < len(TORNADO_FIELDS) or len(pts) < 3:
        raise ValueError('Hyrule64_f_stdat.bin: %d values, %d points (22 and 3 expected)' % (len(vals), len(pts)))
    return {'segments': segs, 'area': [c for p in pts[:3] for c in p],
            'values': dict(zip([f for f, _t in TORNADO_FIELDS], vals))}


def tornado_values(lv):
    """(1.10) {field: value} of the stage's tornado (its TWV points), or None without one"""
    vals = [0.0] * 30
    have = False
    for p in lv.points:
        t = tag_code(p)
        if t and t[0] == 'TWV' and 1 <= int(t[1]) <= 10:
            k = int(t[1]) - 1
            vals[3 * k:3 * k + 3] = [float(p.x), float(p.y), float(p.z)]
            have = True
    if not have:
        return None
    names = [f for f, _t in TORNADO_FIELDS + TORNADO_AREA]
    return dict(zip(names, vals))


def set_tornado_values(lv, values):
    """(1.10) the tornado's values (some of them) into its TWV points (made when missing)"""
    names = [f for f, _t in TORNADO_FIELDS + TORNADO_AREA]
    bad = set(values) - set(names)
    if bad:
        raise ValueError('the tornado has no %s' % ', '.join(sorted(bad)))
    cur = tornado_values(lv) or {f: 0.0 for f in names}
    cur.update({f: float(v) for f, v in values.items()})
    flat = [cur[f] for f in names] + [0.0] * (30 - len(names))
    pts = {int(tag_code(p)[1]): p for p in lv.points if tag_code(p) and tag_code(p)[0] == 'TWV'}
    for k in range(1, 11):
        p = pts.get(k)
        if p is None:
            p = new_point('_tag_TWV%04d_Tornado' % k, 0.0, 0.0, 0.0, code='TWV', n=k)
            lv.points.append(p)
        _with_xyz(p, flat[3 * (k - 1):3 * k])


def tornado_segments(lv):
    """(1.10) [(k, start point, end point)] of the tornado's path (a TWA000k with its TWB000k)"""
    a, b = {}, {}
    for p in lv.points:
        t = tag_code(p)
        if t and t[0] in ('TWA', 'TWB'):
            (a if t[0] == 'TWA' else b)[int(t[1])] = p
    return [(k, a[k], b[k]) for k in sorted(a) if k in b]


def new_tornado_segment(lv, x0, y0, x1, y1, va=0.0, vb=0.0):
    """(1.10) a segment of the tornado's path (the next free number, up to 4): its two points"""
    have = {k for k, _a, _b in tornado_segments(lv)}
    k = next((n for n in range(1, TORNADO_SEGMENTS + 1) if n not in have), None)
    if k is None:
        raise ValueError('the tornado has its %d path segments already (Hyrule Castle 64\'s manager takes 4)'
                         % TORNADO_SEGMENTS)
    lv.points.append(new_point('_tag_TWA%04d_Path' % k, x0, y0, va, code='TWA', n=k))
    lv.points.append(new_point('_tag_TWB%04d_Path' % k, x1, y1, vb, code='TWB', n=k))
    return k


def tornado_area(lv, x, y):
    """(1.10) its catch area (a triangle) round (x, y), as the twister moves it with itself (0x023EA210)"""
    v = tornado_values(lv)
    if not v:
        return []
    return [(x + v['area_x%d' % i], y + v['area_y%d' % i]) for i in range(3)]


def section(lv, k):
    return getattr(lv, SECTIONS[k])


def tag_id(code, n):
    """the game's id of a `_tag_<CODE><nnnn>` element: the three letters 5 bits each (A = 1) << 14, plus the number
    (Cave's AIR0001 = 0x014C8001, End_f's GEN0001 = 0x072B8001); `____` tags have id 0"""
    if not code or code.strip('_') == '':
        return 0
    v = 0
    for ch in code.upper()[:3]:
        v = v << 5 | (ord(ch) - 64 if 'A' <= ch <= 'Z' else 0)
    return (v << 14) + int(n)


def _name(prefix, subname):
    return (prefix + subname)[:31]


def _fresh(e, name, subname):
    e.name, e.subname = name, subname
    for a in ('raw_name', 'raw_subname', 'raw_bone'):
        if hasattr(e, a):
            delattr(e, a)
    return e


# ---------------------------------------------------------------- making new ones (the game's naming)
def new_rect(subname, left, right, bottom, top, code='EDT', n=1):
    g = _fresh(L.GeneralShape('', '', L.MAGIC_1), _name('GeneralRect_', subname), subname)
    g.id = tag_id(code, n)
    g.shape = L.Shape()
    g.shape.type, g.shape.v, g.shape.points = 3, [float(left), float(right), float(bottom), float(top)], []
    g.start = [(left + right) / 2.0, (bottom + top) / 2.0, 0.0]
    return g


def new_circle(subname, x, y, r, code='EDT', n=1):
    g = _fresh(L.GeneralShape('', '', L.MAGIC_1), _name('GeneralCircle_', subname), subname)
    g.id = tag_id(code, n)
    g.shape = L.Shape()
    g.shape.type, g.shape.v, g.shape.points = 2, [float(x), float(y), float(r), 0.0], []
    g.start = [float(x), float(y), 0.0]
    return g


def new_path(subname, points):
    g = _fresh(L.GeneralShape('', '', L.MAGIC_1), _name('GeneralPath_', subname), subname)
    g.id = 0
    g.shape = L.Shape()
    g.shape.type, g.shape.v, g.shape.points = 4, [0.0] * 4, [[float(x), float(y)] for x, y in points]
    g.start = [float(points[0][0]), float(points[0][1]), 0.0]
    return g


def new_point(subname, x, y, z=0.0, code='____', n=0):
    p = _fresh(L.GeneralPoint('', '', L.MAGIC_1), _name('GeneralPoint3D_', subname), subname)
    p.id, p.type, p.x, p.y, p.z, p.pad = tag_id(code, n), 4, float(x), float(y), float(z), bytes(16)
    p.start = [float(x), float(y), float(z)]
    return p


def final_smash_point(which, x, y):
    return new_point(KIRIFUDA_TAG + which, x, y)


# ---------------------------------------------------------------- (1.7) hazards on stage clones
def tag_code(e):
    """('LDR', '0001') of a `_tag_LDR0001...` element, else None"""
    sub = e.subname or ''
    if sub.startswith('_tag_') and len(sub) >= 12 and sub[8:12].isdigit():
        return sub[5:8], sub[8:12]
    return None


def hazard(k, e):
    """what Sm4shCloneTool 2.6 makes of it on a stage clone: 'ladder' / 'spring' / 'water' (a tagged rectangle),
    'spring power' / 'floor settings' (a tagged point), else None"""
    t = tag_code(e)
    if not t:
        return None
    if k == 'shape' and e.shape.type == 3 and t[0] in HAZARDS:
        return HAZARDS[t[0]]
    if k == 'shape' and e.shape.type == 3 and t[0] == 'ARE':                # (1.9)
        return TRIGGER_AREA
    if k == 'shape' and e.shape.type == 3 and t[0] in HAZARDS_18:          # (1.8)
        if t[0] in NAMED and not hazard_name(e):
            return None
        return HAZARDS_18[t[0]]
    if k == 'gpt':
        if t[0] == 'SPR':
            return 'spring power'
        if t[0] in ('DMG', 'DMK') and int(t[1]) in FLOOR_TYPES:
            return 'floor settings'
        if t[0] in POINT_HAZARDS and hazard_name(e) and e.type == 4:        # (1.8)
            return POINT_HAZARDS[t[0]]
        if t[0] == 'STP' and hazard_name(e):                                # (1.9)
            return TRIGGER_PLATFORM
        if t[0] == 'ANM' and hazard_name(e):
            return ANIM_SETTINGS
        if t[0] in HAZARDS_18 or t[0] == 'HRK':
            return 'hazard settings'
        if t[0] == 'LGC':                                                    # (1.11) the logic's program
            return LOGIC
        if t[0] == 'ENM' and e.type == 4:                                    # (1.14) an enemy spawn
            return ENEMY
        if t[0] == 'ENS' and e.type == 4:
            return ENEMY_SETTINGS
        if t[0] == 'TWV' and e.type == 4:                                    # (1.10)
            return TORNADO
        if t[0] in ('TWA', 'TWB') and e.type == 4:
            return TORNADO_PATH
    return None


def hazard_name(e):
    """(1.8) the NAME of a `_tag_XXX0001_NAME` element (the part / link it acts on), or ''"""
    sub = e.subname or ''
    return sub[13:] if len(sub) > 13 and sub[12] == '_' else ''


def settings_point(k, e):
    """a point that holds values, not a place (the damage floors', a spring's power): not drawn in the viewport"""
    return hazard(k, e) in ('spring power', 'floor settings', 'hazard settings', 'hurting damage shapes',
                            'damage shapes taking hits', TRIGGER_PLATFORM, ANIM_SETTINGS, TORNADO, LOGIC,
                            ENEMY_SETTINGS)


# ---------------------------------------------------------------- (1.14) enemies (Sm4shCloneTool 2.11)
ENEMY, ENEMY_SETTINGS = 'enemy spawn', 'enemy settings'
ENEMY_FIELDS = [('interval', 'frames between two of its enemies (when fewer than "at most" live)'),
                ('most', 'at most this many of its kind alive at once (1 - 8)'),
                ('first', 'frames from the match\'s start to its first enemy'),
                ('facing', 'which way it faces when it appears: 1 right, -1 left')]


def enemy_kinds():
    """{name: (kind, category, placement, title)} (Sm4shCloneTool's stage_enemies.ENEMIES)"""
    from sm4shclonetool import stage_enemies as SE
    return SE.ENEMIES


def enemy_settings(lv, e):
    """its settings point (`_tag_ENSnnnn`), or None"""
    t = tag_code(e)
    want = '_tag_ENS' + t[1]
    return next((p for p in lv.points if (p.subname or '')[:12] == want), None)


def enemy_values(lv, e):
    from sm4shclonetool import stage_enemies as SE
    s = enemy_settings(lv, e)
    d = SE.DEFAULTS
    return {'interval': float(s.x) if s else float(d['interval']), 'most': float(s.y) if s else float(d['max']),
            'first': float(s.z) if s else float(d['first']), 'facing': -1.0 if e.z < 0 else 1.0}


def set_enemy_value(lv, e, f, val):
    from sm4shclonetool import stage_enemies as SE
    if f == 'facing':
        e.z = -1.0 if float(val) < 0 else 0.0
        _restart('gpt', e)
        return
    s = enemy_settings(lv, e)
    if s is None:
        n = int(tag_code(e)[1])
        s = SE.points(n, hazard_name(e) or 'Stalfos', 0.0, 0.0)[1]
        lv.points.append(s)
    lim = {'interval': (1, 216000), 'most': (1, 8), 'first': (0, 216000)}[f]
    v = float(max(lim[0], min(lim[1], int(round(float(val))))))
    if f == 'interval':
        s.x = v
    elif f == 'most':
        s.y = v
    else:
        s.z = v
    _restart('gpt', s)


def new_enemy(lv, name, x, y, n=None):
    """(the two points of) a new enemy spawn of kind `name` at (x, y): [place, settings]"""
    from sm4shclonetool import stage_enemies as SE
    if name not in SE.ENEMIES:
        raise ValueError('no enemy named %s (one of %s)' % (name, ', '.join(SE.ENEMIES)))
    if n is None:
        n = next_number(lv, 'ENM')
    return SE.points(n, name, x, y)


def enemy_problems(doc):
    """(severity, text) of the stage's enemy spawns as Sm4shCloneTool 2.11 builds them"""
    from sm4shclonetool import stage_enemies as SE
    out = []
    spawns = [e for e in doc.lvd.points if hazard('gpt', e) == ENEMY]
    if not spawns:
        return out
    names = [hazard_name(e) for e in spawns]
    bad = [n for n in names if n not in SE.ENEMIES]
    for n in bad:
        out.append(('error', 'enemy spawn %r: no such enemy (one of %s): rename it' % (n, ', '.join(SE.ENEMIES))))
    cats = {SE.ENEMIES[n][1] for n in names if n in SE.ENEMIES}
    if len(cats) > 1:
        out.append(('error', 'the enemy spawns mix the Master Fortress minions and the stage bosses: a battle\'s enemy '
                             'manager has one category (sm or ml); keep one kind of them'))
    if len(spawns) > SE.MAX_SPAWNS:
        out.append(('error', '%d enemy spawns: at most %d' % (len(spawns), SE.MAX_SPAWNS)))
    if not getattr(doc, 'clone', None):
        out.append(('info', 'enemy spawns work on a stage clone (Sm4shCloneTool 2.11 builds them into the executable); '
                            'save this stage as a new clone'))
    return out


def new_hazard(what, x, y, n, size=None):
    """a ladder / spring / water rectangle around (x, y) (a ladder: from y up), tag `_tag_<CODE>nnnn_<What>`"""
    code = {v: c for c, v in HAZARDS.items()}[what]
    w, h = size or HAZARD_SIZES[what]
    b = y if what == 'ladder' else y - h / 2.0
    return new_rect('_tag_%s%04d_%s' % (code, n, what.capitalize()), x - w / 2.0, x + w / 2.0, b, b + h, code, n)


def _twin(lv, e, code):
    """the general point with the element's tag (its first 12 characters), code in place of its own"""
    want = '_tag_%s%s' % (code, tag_code(e)[1])
    for p in lv.points:
        if p.subname[:12] == want:
            return p
    return None


def spring_power(lv, e):
    """the spring's power: its point's x, or the game's own 2.0"""
    p = _twin(lv, e, 'SPR')
    return float(p.x) if p is not None else SPRING_POWER


def set_spring_power(lv, e, power):
    p = _twin(lv, e, 'SPR')
    if p is None:
        p = new_point('_tag_SPR%s_Power' % tag_code(e)[1], power, 0.0, 0.0, 'SPR', int(tag_code(e)[1]))
        lv.points.append(p)
    p.x = float(power)
    p.start = [p.x, p.y, p.z]


def floor_settings(lv, typ):
    """{field: value} of a damage floor type (1-3) as the stage clone uses it, or None (no settings: it doesn't hurt)"""
    pts = {}
    for p in lv.points:
        t = tag_code(p)
        if t and t[0] in ('DMG', 'DMK') and int(t[1]) == typ and t[0] not in pts:
            pts[t[0]] = p
    if 'DMG' not in pts:
        return None
    out = dict(FLOOR_DEFAULTS[typ], effect=0)        # without DMK: the generic attack's own (effect 0)
    for f, code, i in FLOOR_FIELDS:
        if code in pts:
            v = (pts[code].x, pts[code].y, pts[code].z)[i]
            out[f] = float(v) if f == 'damage' else int(v)
    return out


def set_floor_settings(lv, typ, values):
    """values {field: value} (missing: the defaults), or None: the type's settings removed (it doesn't hurt)"""
    keep = []
    for p in lv.points:
        t = tag_code(p)
        if not (t and t[0] in ('DMG', 'DMK') and int(t[1]) == typ):
            keep.append(p)
    lv.points[:] = keep
    if values is None:
        return
    v = dict(FLOOR_DEFAULTS[typ], **values)
    name = FLOOR_TYPES[typ].capitalize()
    for code in ('DMG', 'DMK'):
        xyz = [float(v[f]) for f, c, _i in FLOOR_FIELDS if c == code]
        lv.points.append(new_point('_tag_%s%04d_%s' % (code, typ, name), *xyz, code=code, n=typ))


# ---------------------------------------------------------------- (1.8) the stage clones' other hazards
def new_hazard_18(what, n, left, right, bottom, top, name=''):
    """a conveyor / wind / barrel cannon / breaking / falling platform rectangle, tag `_tag_<CODE>nnnn_<NAME>`"""
    code = {v: c for c, v in HAZARDS_18.items()}[what]
    sub = '_tag_%s%04d_%s' % (code, n, name or what.split()[0].capitalize())
    return new_rect(sub, left, right, bottom, top, code, n)


def new_point_hazard(what, n, link, x, y, values=None):
    """a point `_tag_HRT / HITnnnn_<LINK>` making the link's damage shapes hurt / take hits (its values x, y, z)"""
    code = {v: c for c, v in POINT_HAZARDS.items()}[what]
    v = [float((values or {}).get(f, d)) for f, _a, d, _t in SETTINGS[what]]
    p = new_point('_tag_%s%04d_%s' % (code, n, link), x, y, 0.0, code=code, n=n)
    return _with_xyz(p, v)


def _with_xyz(p, v):
    p.x, p.y, p.z = v
    p.start = [p.x, p.y, p.z]
    return p


def settings_of(lv, k, e):
    """(1.8) {field: value} of a 2.7 hazard as the executable reads it (no point: its defaults)"""
    hz = hazard(k, e)
    if hz not in SETTINGS:
        return None
    if k == 'gpt':
        out = {f: float((e.x, e.y, e.z)[a]) for f, a, _d, _t in SETTINGS[hz]}
        if hz == 'hurting damage shapes':
            kp = _twin(lv, e, 'HRK')
            out.update({f: float((kp.x, kp.y, kp.z)[a]) if kp is not None else d for f, a, d, _t in HURT_K})
        return out
    p = _twin(lv, e, tag_code(e)[0])
    return {f: float((p.x, p.y, p.z)[a]) if p is not None else d for f, a, d, _t in SETTINGS[hz]}


def set_settings(lv, k, e, values):
    """(1.8) the hazard's values (some of them) written where the executable reads them"""
    hz = hazard(k, e)
    if hz not in SETTINGS:
        raise ValueError('%s has no such values' % label(k, e))
    fields_ = {f: a for f, a, _d, _t in SETTINGS[hz]}
    kf = {f: a for f, a, _d, _t in HURT_K} if hz == 'hurting damage shapes' else {}
    bad = set(values) - set(fields_) - set(kf)
    if bad:
        raise ValueError('%s has no %s' % (label(k, e), ', '.join(sorted(bad))))
    cur = settings_of(lv, k, e)
    cur.update({f: float(v) for f, v in values.items()})
    code, n = tag_code(e)
    if k == 'gpt':
        p = e
    else:
        p = _twin(lv, e, code)
        if p is None:
            p = new_point('_tag_%s%s_Settings' % (code, n), 0.0, 0.0, 0.0, code=code, n=int(n))
            lv.points.append(p)
    xyz = [0.0, 0.0, 0.0]
    for f, a in fields_.items():
        xyz[a] = cur[f]
    if k == 'gpt':
        p.x, p.y, p.z = xyz
        p.start = [p.x, p.y, p.z]
    else:
        _with_xyz(p, xyz)
    if kf:
        kp = _twin(lv, e, 'HRK')
        if kp is None:
            kp = new_point('_tag_HRK%s_Knockback' % n, 0.0, 0.0, 0.0, code='HRK', n=int(n))
            lv.points.append(kp)
        kxyz = [0.0, 0.0, 0.0]
        for f, a in kf.items():
            kxyz[a] = cur[f]
        _with_xyz(kp, kxyz)


def next_number(lv, code):
    n = 1
    while any(x.subname[:12] == '_tag_%s%04d' % (code, n) for x in lv.shapes + lv.points):
        n += 1
    return n


def barrel_parts(name):
    """the three model folders a barrel cannon NAME uses (Kongo Jungle 64's dyr_Barrel_in_set / _set / _move_set)"""
    return [name + '_in_set', name + '_set', name + '_move_set']


def link_names(lv):
    """the stage's links: rigged collisions' subnames and damage shapes' subnames"""
    out = {c.subname for c in lv.collisions if c.flags[L.FLAG_RIG] and c.subname}
    return out | {d.subname for d in lv.damage if d.subname}


def new_damage(role, shape, subname, x, y, radius, dx=0.0, dy=20.0):
    """role 'damager' (hurts fighters) / 'damagee' (takes hits); shape 'sphere' / 'capsule' (from (x, y) along
    (dx, dy)), as the game's: Cave's trucks (DamagerSphere), Luigi's Mansion's pillars (DamageeCapsule)"""
    prefix = ('Damager' if role == 'damager' else 'Damagee') + ('Sphere_' if shape == 'sphere' else 'Capsule_')
    d = _fresh(L.DamageShape('', '', L.MAGIC_1), _name(prefix, subname), subname)
    d.type = 2 if shape == 'sphere' else 3
    if d.type == 2:
        d.v = [float(x), float(y), 0.0, float(radius), 0.0, 0.0, 0.0, 0.0]
    else:
        d.v = [float(x), float(y), 0.0, float(dx), float(dy), 0.0, float(radius), 0.0]
    d.use_start, d.start = 1, [0.0, 0.0, 0.0]
    d.tail_byte = 0
    return d


# ---------------------------------------------------------------- what each one is
def kirifuda(e):
    """the Final Smash point's name (Pikmin, Ike1 ...) or None"""
    if isinstance(e, L.GeneralPoint) and e.subname.startswith(KIRIFUDA_TAG):
        w = e.subname[len(KIRIFUDA_TAG):]
        return w if w in {k for k, _ in KIRIFUDA} else None
    return None


def shape_kind(k, e):
    if k == 'dmg':
        return DAMAGE_TYPES.get(e.type, 'type %d' % e.type)
    if k == 'shape':
        return SHAPE_TYPES.get(e.shape.type, 'type %d' % e.shape.type)
    return 'point'


def role(k, e):
    if k == 'dmg':
        if e.name.startswith('Damager'):
            return 'damager'
        if e.name.startswith('Damagee'):
            return 'damagee'
        return 'damage'
    return ''


def label(k, e):
    w = kirifuda(e) if k == 'gpt' else None
    if w:
        return 'Final Smash point (%s)' % w
    hz = hazard(k, e)                                    # (1.7)
    if hz in HAZARDS.values():
        return '%s %d' % (hz.capitalize(), int(tag_code(e)[1]))
    if hz == 'spring power':
        return 'Spring %d power' % int(tag_code(e)[1])
    if hz == 'floor settings':
        t = tag_code(e)
        return '%s floor %s' % (FLOOR_TYPES[int(t[1])].capitalize(), 'damage' if t[0] == 'DMG' else 'knockback')
    if hz in HAZARDS_18.values() or hz in POINT_HAZARDS.values():          # (1.8)
        nm = hazard_name(e)
        short = {'hurting damage shapes': 'Hurting shapes', 'damage shapes taking hits': 'Hit shapes'}.get(hz, hz.capitalize())
        return '%s %d%s' % (short, int(tag_code(e)[1]), ' (%s)' % nm if nm else '')
    if hz in (TRIGGER_AREA, TRIGGER_PLATFORM, ANIM_SETTINGS):              # (1.9)
        nm = hazard_name(e)
        return '%s %d%s' % ({TRIGGER_AREA: 'Trigger area', TRIGGER_PLATFORM: 'Trigger platform',
                             ANIM_SETTINGS: 'Animation'}[hz], int(tag_code(e)[1]),
                            ' (%s)' % nm if nm and hz != TRIGGER_AREA else '')
    if hz == TORNADO:                                                       # (1.10)
        return 'Tornado values %d' % int(tag_code(e)[1])
    if hz == ENEMY:                                                         # (1.14)
        nm = hazard_name(e)
        t = enemy_kinds().get(nm)
        return 'Enemy %d: %s' % (int(tag_code(e)[1]), t[3] if t else nm)
    if hz == ENEMY_SETTINGS:
        return 'Enemy %d settings' % int(tag_code(e)[1])
    if hz == TORNADO_PATH:
        t = tag_code(e)
        return 'Tornado path %d %s' % (int(t[1]), 'start' if t[0] == 'TWA' else 'end')
    if hz == 'hazard settings':
        t = tag_code(e)
        return '%s %d values' % ({'HRK': 'Hurting shapes'}.get(t[0], HAZARDS_18.get(t[0], t[0]).capitalize()),
                                 int(t[1]))
    if k == 'dmg':
        r = role(k, e)
        return '%s %s' % (r.capitalize() if r != 'damage' else 'Damage', e.name.split('_', 1)[-1] or e.subname)
    sub = e.subname or e.name
    short = sub.split('_tag_', 1)[-1].lstrip('_') if '_tag_' in sub else sub
    return '%s %s' % ({'dmg': 'Damage', 'shape': 'Shape', 'gpt': 'Point'}[k], short or '(unnamed)')


def live(k, e):
    """read in game on a new stage slot: by the generic stage (the Final Smash points) or, (1.7), on the stage clones
    by Sm4shCloneTool 2.6 (the hazards and their settings)"""
    return (k == 'gpt' and kirifuda(e) is not None) or hazard(k, e) is not None


def status(k, e):
    """('live' | 'code', explanation)"""
    hz = hazard(k, e)
    if hz is not None:                                   # (1.7)
        what = {'ladder': 'a ladder: the game\'s GconEventLadder (as on Angeland and 75m) from the rectangle\'s bottom '
                          'to its top, as wide as it; fighters climb it',
                'spring': 'a spring: the game\'s GconEventSpring (as on Flat Zone X and Windy Hill), its area the '
                          'rectangle; fighters bounce off it with its power (Power)',
                'water': 'water: a GconArea with the game\'s water data (as Delfino Plaza\'s); fighters swim in the '
                         'rectangle',
                'spring power': 'the power of the spring with the same tag (x; the game\'s own is 2.0)',
                'floor settings': 'the attack of the stage\'s %s lines (Stage > Damage floors)'
                                  % FLOOR_TYPES.get(int(tag_code(e)[1]), '?')}.get(hz)
        what18 = {'conveyor': 'a conveyor: the area kind Mario Maker\'s and Peach\'s Castle 64\'s conveyors use; '
                              'fighters (and items) in the rectangle are carried at its speed',
                  'wind': 'wind: the same area kind as a directional push; fighters in the rectangle are pushed its '
                          'way at its strength',
                  'barrel cannon': 'a barrel cannon: Kongo Jungle 64\'s own (its class and data), the models the parts '
                                   '%s; it takes a fighter that touches it and launches them at its angle and power, by '
                                   'itself after its frames or when the player fires; it goes where the NAME_move_set '
                                   'part\'s animation takes it' % ', '.join(barrel_parts(hazard_name(e) or 'NAME')),
                  'breaking platform': 'a breaking platform: the collision link and model %s take hits (spheres along '
                                       'the rectangle) and go when its life or hits run out, back after its frames'
                                       % (hazard_name(e) or '?'),
                  'falling platform': 'a falling platform: stood on for its delay the collision link %s shakes, '
                                      'then falls (carrying who stands on it) and comes back after its frames, with '
                                      'Mario Maker\'s donut blocks\' own values (2.8)' % (hazard_name(e) or '?'),
                  'hurting damage shapes': 'the damage shapes of %s hurt fighters with its attack (StageBase\'s own '
                                           'attacking gimmick)' % (hazard_name(e) or '?'),
                  'damage shapes taking hits': 'the damage shapes of %s take hits; at 0 their part goes (or they set '
                                               'off another hazard)' % (hazard_name(e) or '?'),
                  'hazard settings': 'the values of the hazard with the same tag'}
        what19 = {TRIGGER_AREA: 'an area that tells who touches it (the game\'s water area with its water off, as '
                                'Port Town Aero Dive\'s machines\'): an animation waiting for area %d starts when a '
                                'fighter touches it' % int(tag_code(e)[1]),
                  TRIGGER_PLATFORM: 'the grounds of the collision link %s tell who lands on them (as a falling '
                                    'platform\'s): an animation waiting for platform %d starts when a fighter lands'
                                    % (hazard_name(e) or '?', int(tag_code(e)[1])),
                  ANIM_SETTINGS: 'how the part %s\'s animation plays (once, or from an event): the editor writes it '
                                 'from the part\'s keys' % (hazard_name(e) or '?')}
        if hz in (TORNADO, TORNADO_PATH):                                   # (1.10)
            return 'live', ('Made in game on the stage clones by Sm4shCloneTool 2.9: Hyrule Castle 64\'s own tornado '
                            '(its manager and twister: it comes after a random wait, travels along its path, catches '
                            'fighters, spins them round and launches them, then leaves), its models the parts %s. %s'
                            % (', '.join(TORNADO_PARTS),
                               'Its values (the Properties of a path point).' if hz == TORNADO else
                               'A segment of its path: it picks one of them at random each time it comes, and goes '
                               'back and forth along it.'))
        if hz in (ENEMY, ENEMY_SETTINGS):                               # (1.14)
            t = enemy_kinds().get(hazard_name(e)) if hz == ENEMY else None
            return 'live', ('Made in game on the stage clones by Sm4shCloneTool 2.11 (the game\'s own enemy manager '
                            'makes them: %s): %s.' % (
                                ('category %s, %s' % ('sm (the Master Fortress minions)' if t[1] == 2 else
                                                      'ml (the stage bosses)', 'dropped to the ground below' if t[2] == 1
                                                      else 'where it is placed')) if t else 'its values',
                                'an enemy spawn' if hz == ENEMY else 'its values'))
        if hz in what19:
            return 'live', ('Made in game on the stage clones by Sm4shCloneTool 2.8 (its stage animations\' events, '
                            'the game\'s own model calls): %s.' % what19[hz])
        if what is None:
            return 'live', ('Made in game on the stage clones by Sm4shCloneTool 2.7 (its stage hazards, the game\'s '
                            'own objects and calls): %s.' % what18.get(hz, hz))
        return 'live', ('Made in game on the stage clones by Sm4shCloneTool 2.6 (its stage gimmicks: the game\'s own '
                        'objects, made at the end of the stage\'s setup): %s.' % what)
    if live(k, e):
        w = kirifuda(e)
        what = dict(KIRIFUDA)[w]
        return 'live', ('Read by every stage, a new stage slot\'s too (StageBase\'s lvd setup, 0x03160E78): %s. Its '
                        'place is where that Final Smash happens.' % what)
    if k == 'dmg':
        r = role(k, e)
        what = {'damager': 'a shape that hurts fighters (Cave\'s trucks)',
                'damagee': 'a shape that takes hits (Luigi\'s Mansion\'s pillars, Castle Siege\'s statues, Master '
                           'Fortress\'s weak points)'}.get(r, 'a damage shape')
        return 'code', ('%s. Only a stage\'s own code reads damage shapes (by name, 0x03142A48): a new stage slot (the '
                        'generic stage) keeps it in its file but nothing uses it.%s'
                        % (what[0].upper() + what[1:],
                           ' Linked to %s.' % e.subname if e.use_start and e.subname.startswith(('dyr_', 'dys_', 'stc_'))
                           else ''))
    if k == 'shape':
        return 'code', ('A %s that a stage\'s own code reads by its tag (wind areas, hiding places, paths...): a new '
                        'stage slot keeps it in its file but nothing uses it.' % shape_kind(k, e))
    return 'code', ('A point that a stage\'s own code reads by its tag (barrel cannons, treasure chests, pillars...): '
                    'a new stage slot keeps it in its file but nothing uses it.')


# ---------------------------------------------------------------- geometry (on the fighters' plane)
def center(k, e):
    if k == 'gpt':
        return float(e.x), float(e.y)
    if k == 'dmg':
        if e.type == 3:
            return e.v[0] + e.v[3] / 2.0, e.v[1] + e.v[4] / 2.0
        return float(e.v[0]), float(e.v[1])
    s = e.shape
    if s.type == 3:
        return (s.v[0] + s.v[1]) / 2.0, (s.v[2] + s.v[3]) / 2.0
    if s.type == 4:
        pts = s.points or [[0.0, 0.0]]
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return float(s.v[0]), float(s.v[1])


def _circle(x, y, r, n=32):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def outline(k, e):
    """(points, closed) to draw it with on the plane"""
    if k == 'gpt':
        return [(e.x, e.y)], False
    if k == 'dmg':
        v = e.v
        if e.type == 3:
            (ax, ay), (bx, by), r = (v[0], v[1]), (v[0] + v[3], v[1] + v[4]), abs(v[6])
            ang = math.atan2(by - ay, bx - ax)
            pts = [(bx + r * math.cos(ang - math.pi / 2 + math.pi * i / 12), by + r * math.sin(ang - math.pi / 2 +
                                                                                            math.pi * i / 12))
                   for i in range(13)]
            pts += [(ax + r * math.cos(ang + math.pi / 2 + math.pi * i / 12), ay + r * math.sin(ang + math.pi / 2 +
                                                                                             math.pi * i / 12))
                    for i in range(13)]
            return pts, True
        return _circle(v[0], v[1], abs(v[3])), True
    s = e.shape
    if s.type == 3:
        l, r, b, t = s.v
        return [(l, b), (r, b), (r, t), (l, t)], True
    if s.type == 2:
        return _circle(s.v[0], s.v[1], abs(s.v[2])), True
    if s.type == 4:
        return [tuple(p) for p in s.points], False
    return [(s.v[0], s.v[1])], False


def handles(k, e):
    """[(handle, (x, y))]: what can be dragged ('c' the whole, 'r' the radius, 'e' a capsule's end, 'l' / 'r' / 'b' /
    't' a rectangle's sides as corners 'lb', 'rt', a path's points 0, 1, ...)"""
    if k == 'gpt':
        return [('c', (e.x, e.y))]
    if k == 'dmg':
        v = e.v
        if e.type == 3:
            return [('c', (v[0], v[1])), ('e', (v[0] + v[3], v[1] + v[4])),
                    ('r', (v[0] + v[3] + abs(v[6]), v[1] + v[4]))]
        return [('c', (v[0], v[1])), ('r', (v[0] + abs(v[3]), v[1]))]
    s = e.shape
    if s.type == 3:
        l, r, b, t = s.v
        return [('c', ((l + r) / 2, (b + t) / 2)), ('lb', (l, b)), ('rb', (r, b)), ('rt', (r, t)), ('lt', (l, t))]
    if s.type == 2:
        return [('c', (s.v[0], s.v[1])), ('r', (s.v[0] + abs(s.v[2]), s.v[1]))]
    if s.type == 4:
        return [(i, tuple(p)) for i, p in enumerate(s.points)]
    return [('c', (s.v[0], s.v[1]))]


def _restart(k, e):
    """the entry's start (the game's own keep it at the shape's middle / the point; a linked damage shape at 0)"""
    if k == 'dmg':
        return
    x, y = center(k, e)
    if k == 'shape' and e.shape.type == 4 and e.shape.points:
        x, y = e.shape.points[0]
    z = e.start[2] if len(e.start) > 2 else 0.0
    if k == 'gpt':
        z = e.z
    e.start = [float(x), float(y), float(z)]


def move(k, e, dx, dy):
    if k == 'gpt':
        e.x, e.y = e.x + dx, e.y + dy
    elif k == 'dmg':
        e.v[0] += dx
        e.v[1] += dy
    else:
        s = e.shape
        if s.type == 3:
            s.v = [s.v[0] + dx, s.v[1] + dx, s.v[2] + dy, s.v[3] + dy]
        elif s.type == 4:
            s.points = [[p[0] + dx, p[1] + dy] for p in s.points]
        else:
            s.v[0] += dx
            s.v[1] += dy
    _restart(k, e)


def drag(k, e, h, x, y):
    """handle h of the entry to (x, y)"""
    if h == 'c':
        cx, cy = handles(k, e)[0][1]
        move(k, e, x - cx, y - cy)
        return
    if k == 'dmg':
        v = e.v
        if h == 'e':
            v[3], v[4] = x - v[0], y - v[1]
        elif h == 'r':
            ox, oy = (v[0] + v[3], v[1] + v[4]) if e.type == 3 else (v[0], v[1])
            v[6 if e.type == 3 else 3] = max(0.1, math.hypot(x - ox, y - oy))
        return
    s = e.shape
    if isinstance(h, int):
        s.points[h] = [float(x), float(y)]
    elif s.type == 3 and h in ('lb', 'rb', 'rt', 'lt'):
        l, r, b, t = s.v
        l, r = (x, r) if h[0] == 'l' else (l, x)
        b, t = (y, t) if h[1] == 'b' else (b, y)
        s.v = [min(l, r), max(l, r), min(b, t), max(b, t)]
    elif s.type == 2 and h == 'r':
        s.v[2] = max(0.1, math.hypot(x - s.v[0], y - s.v[1]))
    _restart(k, e)


def transform(k, e, m):
    """moved by a 4x4 world matrix (a parent's move in the scene tree): its places, sizes kept"""
    def tp(x, y):
        return (m[0][0] * x + m[0][1] * y + m[0][3], m[1][0] * x + m[1][1] * y + m[1][3])
    if k == 'shape' and e.shape.type == 4:
        e.shape.points = [list(tp(*p)) for p in e.shape.points]
        _restart(k, e)
        return
    if k == 'dmg' and e.type == 3:
        a = tp(e.v[0], e.v[1])
        b = tp(e.v[0] + e.v[3], e.v[1] + e.v[4])
        e.v[0], e.v[1], e.v[3], e.v[4] = a[0], a[1], b[0] - a[0], b[1] - a[1]
        return
    cx, cy = center(k, e)
    nx, ny = tp(cx, cy)
    move(k, e, nx - cx, ny - cy)


def fields(k, e, lv=None):
    """[(field, value)] Properties edits: x / y (its middle), and its sizes (and, lv given, a spring's power)"""
    out = [('x', center(k, e)[0]), ('y', center(k, e)[1])]
    if k == 'gpt':
        out.append(('z', e.z))
    elif k == 'dmg':
        if e.type == 3:
            out += [('dx', e.v[3]), ('dy', e.v[4]), ('radius', e.v[6])]
        else:
            out.append(('radius', e.v[3]))
    elif e.shape.type == 3:
        out += [('width', e.shape.v[1] - e.shape.v[0]), ('height', e.shape.v[3] - e.shape.v[2])]
        if hazard(k, e) == 'spring' and lv is not None:      # (1.7) its power (a point with its tag)
            out.append(('power', spring_power(lv, e)))
    elif e.shape.type == 2:
        out.append(('radius', e.shape.v[2]))
    if lv is not None and hazard(k, e) in SETTINGS:              # (1.8) its values
        out += list(settings_of(lv, k, e).items())
    if lv is not None and hazard(k, e) == TORNADO_PATH:          # (1.10) the tornado's values
        out.append(('value', e.z))
        out += list((tornado_values(lv) or {}).items())
    if lv is not None and hazard(k, e) == ENEMY:                 # (1.14) the enemy spawn's values
        out = [x for x in out if x[0] != 'z'] + list(enemy_values(lv, e).items())
    return out


def set_field(k, e, f, val, lv=None):
    val = float(val)
    hz = hazard(k, e)
    if hz == ENEMY and lv is not None and f in dict(ENEMY_FIELDS):   # (1.14)
        set_enemy_value(lv, e, f, val)
        return
    if hz == TORNADO_PATH and lv is not None:                       # (1.10)
        if f == 'value':
            e.z = val
            _restart(k, e)
            return
        if f in [x[0] for x in TORNADO_FIELDS + TORNADO_AREA]:
            set_tornado_values(lv, {f: val})
            return
    if lv is not None and hz in SETTINGS and f in [x[0] for x in SETTINGS[hz]] + (
            [x[0] for x in HURT_K] if hz == 'hurting damage shapes' else []):
        set_settings(lv, k, e, {f: val})                         # (1.8)
        return
    if f in {x[0] for v in SETTINGS.values() for x in v} | {x[0] for x in HURT_K} and f != 'power':
        raise ValueError('%s has no %s' % (label(k, e), f))
    if f == 'power':
        if hazard(k, e) != 'spring' or lv is None:
            raise ValueError('only a spring has a power')
        set_spring_power(lv, e, val)
    elif f in ('x', 'y'):
        cx, cy = center(k, e)
        move(k, e, val - cx if f == 'x' else 0.0, val - cy if f == 'y' else 0.0)
    elif f == 'z' and k == 'gpt':
        e.z = val
        _restart(k, e)
    elif k == 'dmg':
        if f == 'radius':
            e.v[6 if e.type == 3 else 3] = max(0.1, val)
        elif f == 'dx':
            cx, cy = center(k, e)
            e.v[3] = val
            e.v[0] = cx - val / 2
        elif f == 'dy':
            cx, cy = center(k, e)
            e.v[4] = val
            e.v[1] = cy - val / 2
    elif f in ('width', 'height') and e.shape.type == 3:
        l, r, b, t = e.shape.v
        cx, cy = (l + r) / 2, (b + t) / 2
        val = max(0.1, val)
        if f == 'width':
            l, r = cx - val / 2, cx + val / 2
        else:
            b, t = cy - val / 2, cy + val / 2
        e.shape.v = [l, r, b, t]
        _restart(k, e)
    elif f == 'radius' and e.shape.type == 2:
        e.shape.v[2] = max(0.1, val)


def in_box(pt, box):
    return box.left < pt[0] < box.right and box.bottom < pt[1] < box.top


# ---------------------------------------------------------------- the checks
def check(lv, Issue, parts=None):
    """the gimmick checks (Issue: collision.Issue; parts: the stage's model folders, for the barrel cannons)"""
    out = check_18(lv, Issue, parts)
    have = {kirifuda(p) for p in lv.points} - {None}
    for k in ('dmg', 'shape', 'gpt'):
        for i, e in enumerate(section(lv, k)):
            ref = (k, i)
            c = center(k, e)
            for b in lv.blast:
                if not in_box(c, b) and not (k == 'dmg' and e.use_start) and not settings_point(k, e):
                    out.append(Issue('warning', '%s is outside the blast zone' % label(k, e), ref))
            if k == 'dmg' and abs(e.v[6 if e.type == 3 else 3]) <= 0:
                out.append(Issue('error', '%s has no radius' % label(k, e), ref))
            if k == 'shape' and e.shape.type == 3 and (e.shape.v[0] >= e.shape.v[1] or e.shape.v[2] >= e.shape.v[3]):
                out.append(Issue('error', '%s is an empty or upside-down rectangle' % label(k, e), ref))
            if k == 'shape' and e.shape.type == 4 and len(e.shape.points) < 2:
                out.append(Issue('warning', '%s is a path of fewer than 2 points' % label(k, e), ref))
            if k == 'gpt' and kirifuda(e):
                if e.type != 4:
                    out.append(Issue('error', '%s: the game reads it only as a 3D point (type 4; it has %d)'
                                     % (label(k, e), e.type), ref))
                ok = any(math.dist(c, v) < 400 for cc in lv.collisions for v in cc.verts) if lv.collisions else True
                if not ok:
                    out.append(Issue('warning', '%s is far from the stage\'s collision' % label(k, e), ref))
    code = sum(1 for k in ('dmg', 'shape', 'gpt') for e in section(lv, k) if not live(k, e))
    if code:
        out.append(Issue('info', '%d gimmick element(s) (damage shapes, general shapes / points) are read only by a '
                                 'stage\'s own code: a new stage slot keeps them but nothing uses them (Gimmicks (1.6))'
                         % code))
    for w in ('Pikmin', 'Ike1', 'Ness'):
        if w not in have:
            out.append(Issue('info', 'no Final Smash point "%s" (the game\'s stages all have one): %s happens where the '
                                     'game falls back to (Stage > Add Final Smash points)' % (w, dict(KIRIFUDA)[w])))
    floors = {}
    for ci, c in enumerate(lv.collisions):
        for li, m in enumerate(c.mats):
            kd = m[L.MAT_KIND]
            if kd in DAMAGE_FLOORS:
                floors.setdefault(kd, []).append((ci, li))
    for kd, where in sorted(floors.items()):
        typ, name = DAMAGE_FLOORS[kd]
        if kd in LIVE_DAMAGE_FLOORS:
            out.append(Issue('info', '%d %s line(s): a new stage slot hurts with the generic stage\'s own attack '
                                     '(damage 25, angle 361, growth 100, base 50: StageBase\'s 0x0314C330)'
                             % (len(where), name), ('line',) + where[0]))
        elif floor_settings(lv, typ) is not None:            # (1.7) Sm4shCloneTool 2.6 answers with the settings
            v = floor_settings(lv, typ)
            out.append(Issue('info', '%d %s line(s): on the stage clones they hurt with Stage > Damage floors\' attack '
                                     '(damage %g, angle %d, growth %d, base %d, set %d, effect %d)'
                             % (len(where), name, v['damage'], v['angle'], v['growth'], v['base'], v['set'],
                                v['effect']), ('line',) + where[0]))
        else:
            out.append(Issue('warning', '%d %s line(s) without an attack: they don\'t hurt (the generic stage has '
                                        'none for %s floors): give them one in Stage > Damage floors (stage clones, '
                                        'Sm4shCloneTool 2.6), or use the Hurt surface (0x1F)' % (len(where), name, name),
                             ('line',) + where[0]))
    for typ, name in sorted(FLOOR_TYPES.items()):
        if floor_settings(lv, typ) is not None and FLOOR_KINDS[typ] not in floors:
            out.append(Issue('info', 'Damage floors: %s has an attack but no line uses the %s surface (0x%X)'
                             % (name, name, FLOOR_KINDS[typ])))
    tags = {}
    for i, e in enumerate(lv.shapes):
        hz = hazard('shape', e)
        if hz:
            tags.setdefault(e.subname[:12], []).append(i)
    for t, idx in sorted(tags.items()):
        if len(idx) > 1:
            out.append(Issue('warning', '%d hazards share the tag %s: each is made, but a spring\'s power point is '
                                        'shared' % (len(idx), t), ('shape', idx[1])))
    for i, p in enumerate(lv.points):
        if hazard('gpt', p) == 'spring power' and not any(e.subname[:12] == '_tag_SPR' + tag_code(p)[1] and
                                                          hazard('shape', e) == 'spring' for e in lv.shapes):
            out.append(Issue('warning', '%s: no spring has its tag (nothing uses it)' % label('gpt', p), ('gpt', i)))
    return out


def check_18(lv, Issue, parts=None):
    """(1.8) the 2.7 hazards' checks: what they name is there"""
    out = []
    rig = {c.subname for c in lv.collisions if c.flags[L.FLAG_RIG] and c.subname}
    roles = {}
    for d in lv.damage:
        roles.setdefault(d.subname, set()).add('damager' if d.name.startswith('Damager') else
                                               'damagee' if d.name.startswith('Damagee') else '')
    for k in ('shape', 'gpt'):
        for i, e in enumerate(section(lv, k)):
            hz, nm = hazard(k, e), hazard_name(e)
            ref = (k, i)
            if hz in ('breaking platform', 'falling platform') and nm not in rig:
                out.append(Issue('warning', '%s: no collision is bound to / rigged as %s: it isn\'t made (bind the '
                                            'platform\'s collision to its part, or make it from Stage > Add gimmick)'
                                 % (label(k, e), nm), ref))
            if hz == 'barrel cannon' and parts is not None:
                miss = [x for x in barrel_parts(nm) if x not in parts]
                if miss:
                    out.append(Issue('warning', '%s: the stage has no %s (Kongo Jungle 64\'s barrel parts): it isn\'t '
                                                'made' % (label(k, e), ', '.join(miss)), ref))
            if hz == 'hurting damage shapes' and 'damager' not in roles.get(nm, ()):
                out.append(Issue('warning', '%s: no damage shape named %s hurts (a Damager): it does nothing'
                                 % (label(k, e), nm), ref))
            if hz == 'damage shapes taking hits':
                if 'damagee' not in roles.get(nm, ()):
                    out.append(Issue('warning', '%s: no damage shape named %s takes hits (a Damagee): it does nothing'
                                     % (label(k, e), nm), ref))
                code = int(round(e.z))
                if code > 0:
                    kind, n = divmod(code, 10000)
                    want = '_tag_%s%04d' % (TRIGGER_KINDS.get(kind, '???'), n)
                    if not any(x.subname[:12] == want and hazard(kk, x) for kk in ('shape', 'gpt')
                               for x in section(lv, kk)):
                        out.append(Issue('warning', '%s: its trigger %d names no hazard (%s)' % (label(k, e), code,
                                                                                                 want), ref))
    out += check_19(lv, Issue, parts)
    return out


def check_19(lv, Issue, parts=None):
    """(1.9) the animations' events: what they name is there"""
    out = []
    rig = {c.subname for c in lv.collisions if c.flags[L.FLAG_RIG] and c.subname}
    tags = {x.subname[:12] for kk in ('shape', 'gpt') for x in section(lv, kk) if hazard(kk, x)}
    anims = {x.subname[:12]: x for x in lv.points if hazard('gpt', x) == ANIM_SETTINGS}
    for i, e in enumerate(lv.points):
        hz, nm = hazard('gpt', e), hazard_name(e)
        ref = ('gpt', i)
        if hz == TRIGGER_PLATFORM and nm not in rig:
            out.append(Issue('warning', '%s: no collision is rigged as %s: nothing tells it who lands' % (label('gpt', e),
                                                                                                         nm), ref))
        if hz != ANIM_SETTINGS:
            continue
        if parts is not None and nm not in parts:
            out.append(Issue('warning', '%s: the stage has no part %s: it does nothing' % (label('gpt', e), nm), ref))
        ev, v = int(round(e.x)), int(round(e.y))
        want = {2: '_tag_ARE%04d' % v, 3: '_tag_STP%04d' % v, 5: '_tag_ANM%04d' % v, 6: '_tag_ARE%04d' % v}.get(ev)
        if ev == 4:
            kind, n = divmod(v, 10000)
            want = '_tag_%s%04d' % (TRIGGER_KINDS.get(kind, '???'), n) if kind in (1, 2, 3) else '_tag_???'
        if want and want not in tags:
            out.append(Issue('warning', '%s: it waits for %s, which the stage doesn\'t have: it never starts'
                             % (label('gpt', e), want[5:]), ref))
        if ev == 5 and want in anims and int(round(anims[want].z)) & 1 == 0:
            out.append(Issue('warning', '%s: it waits for animation %d to end, which loops (never ends): it never starts'
                             % (label('gpt', e), v), ref))
    out += check_110(lv, Issue, parts)
    return out


def check_110(lv, Issue, parts=None):
    """(1.10) the tornado: its values, its path, its parts"""
    out = []
    v = tornado_values(lv)
    segs = tornado_segments(lv)
    ends = [(i, p) for i, p in enumerate(lv.points) if hazard('gpt', p) == TORNADO_PATH]
    first = next((('gpt', i) for i, p in enumerate(lv.points) if hazard('gpt', p) in (TORNADO, TORNADO_PATH)), None)
    if v is None and ends:
        out.append(Issue('warning', 'Tornado path without the tornado\'s values: no tornado is made (add it from Stage > '
                                    'Add gimmick > Hazards > Tornado)', first))
    if v is None:
        return out
    if not segs:
        out.append(Issue('warning', 'Tornado: no path (a segment\'s start and end): no tornado is made', first))
    paired = {k for k, _a, _b in segs}
    for i, p in ends:
        if int(tag_code(p)[1]) not in paired:
            out.append(Issue('warning', '%s: its other end is missing: the segment isn\'t used' % label('gpt', p),
                             ('gpt', i)))
    if parts is not None:
        miss = [x for x in TORNADO_PARTS if x not in parts]
        if miss:
            out.append(Issue('warning', 'Tornado: the stage has no %s (Hyrule Castle 64\'s tornado parts, by their own '
                                        'names): nothing of it is drawn' % ', '.join(miss), first))
    if v['wait_max'] < v['wait_min'] or v['active_max'] < v['active_min']:
        out.append(Issue('warning', 'Tornado: a time\'s most is below its least (the game picks between them)', first))
    if v['speed'] <= 0:
        out.append(Issue('warning', 'Tornado: speed %g: it never travels (its segments take their length / speed '
                                    'frames)' % v['speed'], first))
    if segs:
        out.append(Issue('info', 'Tornado (Hyrule Castle 64\'s, Sm4shCloneTool 2.9): %d path segment(s); it comes '
                                 'after %g - %g frames and stays %g - %g' % (len(segs), v['wait_min'], v['wait_max'],
                                                                           v['active_min'], v['active_max']), first))
    return out


# ---------------------------------------------------------------- enemy generators (read only)
class EnemyGenerator(L.Entry):
    """lvd section 6 (Smash Forge's EnemyGenerator): spawn shapes, zone shapes, an id, spawn ids, zone ids. Only the
    Master Core battle's End_f_enemy_NN.lvd files have them (read by that stage's own code); kept byte for byte."""

    def read(self, r):
        self.read_head(r)
        self.m0 = r.take(2)
        self.spawns = []
        for _ in range(r.i32()):
            m = r.u8()
            s = L.Shape()
            s.read(r)
            self.spawns.append((m, s))
        self.m1 = r.take(2)
        self.zones = []
        for _ in range(r.i32()):
            m = r.u8()
            s = L.Shape()
            s.read(r)
            self.zones.append((m, s))
        self.m2 = r.take(2)
        self.gen_unk1 = r.i32()
        self.m3 = r.take(1)
        self.id = r.i32()
        self.m4 = r.take(1)
        self.spawn_ids = []
        for _ in range(r.i32()):
            self.spawn_ids.append((r.take(1), r.i32()))
        self.m5 = r.take(1)
        self.gen_unk2 = r.i32()
        self.m6 = r.take(1)
        self.zone_ids = []
        for _ in range(r.i32()):
            self.zone_ids.append((r.take(1), r.i32()))

    def write(self):
        import struct
        b = self.head() + self.m0 + struct.pack('>i', len(self.spawns))
        for m, s in self.spawns:
            b += bytes([m]) + s.write()
        b += self.m1 + struct.pack('>i', len(self.zones))
        for m, s in self.zones:
            b += bytes([m]) + s.write()
        b += self.m2 + struct.pack('>i', self.gen_unk1) + self.m3 + struct.pack('>i', self.id) + self.m4
        b += struct.pack('>i', len(self.spawn_ids))
        for m, v in self.spawn_ids:
            b += m + struct.pack('>i', v)
        b += self.m5 + struct.pack('>i', self.gen_unk2) + self.m6 + struct.pack('>i', len(self.zone_ids))
        for m, v in self.zone_ids:
            b += m + struct.pack('>i', v)
        return b


_SECTIONS = [(n, EnemyGenerator if n == 'enemy' else c) for n, c in L.SECTIONS]


class LVD(L.LVD):
    """vendor/lvd.py's LVD that reads the enemy generators too (End_f's enemy files), so the sections after them are
    read as well; everything else as before (a section it can't read stops it, the rest kept as bytes). Its own copy
    of vendor/lvd.py's read / write over this section list (the vendored module's list is left alone)."""

    def read(self, d):
        r = L.R(d)
        self.head = r.take(10)
        self.stop = len(_SECTIONS)
        for k, (name, cls) in enumerate(_SECTIONS):
            start = r.o
            r.u8()
            n = r.i32()
            if n and cls is None:
                r.o = start
                self.stop = k
                break
            items = []
            for _ in range(n):
                e = cls()
                e.read(r)
                items.append(e)
            setattr(self, name, items)
        self.tail = d[r.o:]

    def write(self):
        import struct
        b = bytearray(self.head)
        for name, cls in _SECTIONS[:getattr(self, 'stop', len(_SECTIONS))]:
            items = getattr(self, name)
            if cls is None:
                assert not items
            b += b'\x01' + struct.pack('>i', len(items))
            for e in items:
                b += e.write()
        return bytes(b) + self.tail


def copy_entry(e):
    return copy.deepcopy(e)
