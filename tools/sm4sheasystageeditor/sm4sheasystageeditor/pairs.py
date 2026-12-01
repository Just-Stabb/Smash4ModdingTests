"""(1.12) Paired gimmicks: a model part of a vanilla stage that the stage's own code pairs with a gimmick (a ladder, a
spring, water, a barrel cannon, the tornado, damage shapes that hurt / take hits, a conveyor), and the clone-side
equivalent Sm4shCloneTool 2.6 - 2.10 makes of it on a stage clone. Take parts' "Also add its gimmick" brings it over
with the part, placed with it (the 1.11 click-to-place offset included).

Every row was read in the game's code (v288 cross_f.rpx; the internals notes, "Paired gimmicks (1.12)", have the trace
and the words each rests on, which tests/v112_checks.py reads back from the executable). A row says which model
folder(s) it belongs to and where the gimmick's place and size come from: constants in the code, the stage's own
`param/<Name>_stdat.bin` (read with the stage's deserializer's layout), the stage's lvd shapes, or the model.

Places are the game's (the stage's coordinates). A model the stage's code draws at the gimmick's place (75m's and
Palutena's Temple's ladders, Palutena's Temple's spring: their model.nud sits at its origin) has a `code_place`: Take
parts moves the copied model there first, so the model and its gimmick stay together, then (click to place) both go to
the spot clicked.
"""
import re

from . import gimmicks as GM

# ---------------------------------------------------------------- the traced values
# 75m (XDonkey): its ladder object's 10 records, built by the switch at 0x0256A630 (cases 0x0256A65C ...
# 0x0256ADB4: x, y, z, width, height, the model folder), handed to 0x0256FCA4 (copied to the object's +0x54..+0x7B)
# and made a GconEventLadder at 0x0256FD58 (0x02A878D4(0, +0x68 the folder, 0)), its data {0, 0, +0x60, +0x64}
# (vtable +0x94 at 0x0256FDE0), placed at +0x54 (0x02A87C2C at 0x0256FDF4). Run in unicorn on the game's words.
XDONKEY_LADDERS = {
    'stc_HASIGO_01_set': (-126.5, 16.0, 10.0, 40.0), 'stc_HASIGO_02_set': (-116.5, 56.0, 10.0, 48.0),
    'stc_HASIGO_03_set': (-56.5, 40.0, 10.0, 64.0), 'stc_HASIGO_04_set': (-36.5, 40.0, 10.0, 64.0),
    'stc_HASIGO_05_set': (33.5, 80.0, 10.0, 32.0), 'stc_HASIGO_06_set': (123.5, 40.0, 10.0, 15.8),
    'stc_HASIGO_07_set': (93.0, 64.0, 10.0, 32.0), 'stc_HASIGO_08_set': (123.5, 96.0, 10.0, 40.0),
    'stc_HASIGO_09_set': (63.5, 120.0, 10.0, 32.0), 'stc_HASIGO_10_set': (23.5, 152.0, 10.0, 24.0)}
XDONKEY_TABLE = 0x0256A630
# Palutena's Temple (Angeland): GconEventLadder(0, "stc_Ladder_set") at 0x02C91788, data {0, 0, [stage +0x1300],
# [stage +0x1304]} (0x02C91800 - 0x02C91810), placed at [stage +0x12F4..+0x12FC]; the stage's params block is at
# +0x1234 (0x02C90520), filled by its deserializer 0x02C94A34: +0xC0 three words (format 0x1010F992), +0xCC two
# (0x1010F994), the run of 21 values after its seventh list.
ANGELAND_LADDER = (279.5, 233.0, 9.0, 86.0)
# Palutena's Temple's springs: GconEventSpring(0, "dys_Spring_set" 0x1010FC58, ...) at 0x02C90AC8 for each element of
# its params' first list (+0x1234: x, y, z), the data's size [stage +0x1248] / [+0x124C] (+0x14, two words), the place
# threshold and the power from the list at +0x28 (0x02C90B5C, 0x02C90B80 -> +0xAC). The first spring's.
ANGELAND_SPRING = (-211.5, 141.3, 10.0, 10.0, 6.2)
# Wrecking Crew: a pool of [params +0x19C] (50) ladders made at the setup (0x02559434 -> 0x02558B90: GconEventLadder
# with no model, 0x02558CD4, width [params +0x40] = 2.0, the stdat's value 16), each the ladder of a column of ladder
# tiles (stc_hashigo_set, the stdat's layouts: a random one a match). Each frame (0x025590DC) a ladder spans its
# lowest tile's (x, y) to its highest tile's y + 35.0 (0x1006D184), at most 175.0 (0x1006D178, the building's top),
# set with 0x02A87ED8. One tile: a ladder 2 wide, 35 high, from the tile's foot.
WRECKING_LADDER = (2.0, 35.0)
# Delfino Plaza (XDolpic): its water, a GconArea (0x02D06E80) with the water data {0 (0x10119E70), -25 (0x10119EA4),
# 500 (0x10119EA8), 50 (0x10119EAC), on 1, 0, 0, 1} (0x0312893C at 0x02D06EDC), at the area's own place (0, 0): the
# sea's surface stc_XDolpic_Suimen_set (its model at y 0).
XDOLPIC_WATER = (0.0, -25.0, 500.0, 50.0)

PAIR_STAGES = ('XDonkey', 'Angeland', 'Wrecking', 'XDolpic', '64Jungle', 'Hyrule64_f', 'Cave', 'XEmblem',
               'MarioMaker_f')

# the rows: (stage, folder pattern, what, how the place / size are derived, where it was read)
TABLE = [
    ('XDonkey', r'stc_HASIGO_(0[1-9]|10)_set', 'ladder', 'constants in the code (its 10 ladder records)',
     '0x0256A630 switch, 0x0256FCA4, 0x0256FD58 (GconEventLadder 0x02A878D4), data 0x0256FDE0, place 0x0256FDF4'),
    ('Angeland', r'stc_Ladder_set', 'ladder', 'its stdat: params +0xC0 (place), +0xCC / +0xD0 (width, height)',
     '0x02C91788 (GconEventLadder), 0x02C917A0 - 0x02C91810, params at +0x1234 (0x02C90520), deserializer '
     '0x02C94A34 (formats 0x1010F992 / 0x1010F994)'),
    ('Angeland', r'dys_Spring_set', 'spring', 'its stdat: the first list (places), +0x14 (size), the list at +0x28 '
     '(power)', '0x02C90AC8 (GconEventSpring 0x0312B814), 0x02C90B14 / 0x02C90AF0 (size), 0x02C90B80 (power '
     '-> +0xAC), place 0x0312BACC'),
    ('Wrecking', r'(stc|dys)_hashigo(_break)?_set', 'ladder', 'its stdat (width: value 16) and constants (a tile 35 '
     'high, the building\'s top 175): one tile\'s ladder', '0x02559434 pool, 0x02558CD4 (GconEventLadder), '
     '0x025590DC (span: 0x1006D184, 0x104FA414 <- 0x1006D178), 0x02A87ED8'),
    ('XDolpic', r'stc_XDolpic_Suimen_set', 'water', 'constants in the code (its water area)',
     '0x02D06E80 (GconArea), 0x0312893C water data at 0x02D06EDC, 0x10119E70 / 0x10119EA4..0x10119EAC'),
    ('64Jungle', r'dyr_Barrel(_in|_move)?_set', 'barrel cannon', 'Kongo Jungle 64\'s barrel class (its three parts and '
     'its data, 1.8)', '0x023ED76C, 0x023EE9C4 (its data), 0x023EE39C (its path: dyr_Barrel_move_set)'),
    ('Hyrule64_f', r'(dyr_twister_set|stc_twister_p_set|stc_twister_stone_set)', 'tornado',
     'its stdat (Hyrule64_f_stdat.bin: its 22 values, catch area, first segment; 1.10)',
     '0x023E9170 manager, 0x023E8C94 twister, 0x023E7DA4 deserializer, models 0x102FB028'),
    ('Cave', r'dyr_truck0[12]_set', 'hurting damage shapes', 'its lvd damage shapes linked to the part '
     '(DamagerSphere_00_Truck0nFront)', 'its gimmick 0x023F97DC with an attack; the link\'s shapes 0x03142A48'),
    ('XEmblem', r'dyr_S01_Zou[12]_set', 'damage shapes taking hits', 'its lvd damage shapes linked to the part '
     '(DamageeCapsule_01_Zou1 / 2)', '0x02D0E610 / 0x02D0E6B0 (0x03142A48 by the link\'s name)'),
    ('MarioMaker_f', r'stc_Land_(Island|Ground)_\d\d_[ABC]_M[13UW]_Conveyor_set', 'conveyor',
     'its lvd: the course piece\'s Conveyor rectangle (place and size)', 'Conveyor rectangles 0x0247F6F8 - '
     '0x0247F7F0 -> 0x0247D374 -> 0x0248A630: kind 4 at 0x03136F24, direction 50 % random (0x0248A7F8)'),
]

# not paired (why), for the dialog's hint and the notes
NOT_PAIRED = [
    ('Windy Hill, PAC-LAND, Flat Zone X springs', 'GconEventSpring made with no model (0x02CE86F4, 0x02CBBEE0, '
     '0x0244E0B8: model name 0): no part carries them; Stage > Add gimmick > Spring makes one'),
    ('Wuhu Island\'s area', 'an event area (0x02CEB1C0: vtable +0x94 = 0x03128998, event kind 0), not the water data '
     '2.6 makes'),
    ('Peach\'s Castle 64\'s triangles', 'a 2 x 2 kind-4 area (0x023F1100 - 0x023F11C4: 2.0 at 0x10058CB8, speed 0.5) '
     'on each rotating triangle, placed by its code (0x023F1264): not a belt'),
    ('Mario Maker\'s donut blocks', 'their ground is made at run time by the course code (0x0247E618 -> 0x02D49F2C) '
     'and drawn from its common models: no part carries one'),
    ('Luigi\'s Mansion\'s pillars', 'their damage shapes link to collision links (00_LD_Pillar ...), not to a model '
     'folder'),
]


class Pair:
    """a part's gimmick: what, a line for the dialog, its hazards [{'kind', 'rect' (left, right, bottom, top) in the
    stage's coordinates, 'values'}], where the model goes (code_place: (x, y) or None), the special flows ('barrel',
    'tornado'), the damage shapes (the source's lvd damage entries, any of its collision files) and where it was read"""

    def __init__(self, stage, part, what, label, source, how):
        self.stage, self.part, self.what, self.label, self.source, self.how = stage, part, what, label, source, how
        self.hazards = []
        self.code_place = None
        self.special = None
        self.damage = []

    def __repr__(self):
        return 'Pair(%s/%s: %s)' % (self.stage, self.part, self.label)


def row(stage, part):
    for st, pat, what, how, where in TABLE:
        if st == stage and re.fullmatch(pat, part):
            return st, pat, what, how, where
    return None


def _stdat(src):
    raw = src.files.get('param/%s_stdat.bin' % src.name)
    return GM.stdat_tokens(raw) if raw else None


def wrecking_width(src):
    """Wrecking Crew's ladder width: its params +0x40, value 16 of Wrecking_stdat.bin (the deserializer 0x0255E180's
    first run: 17 words, format 0x1006D4C0); the traced 2.0 without the file"""
    tk = _stdat(src)
    try:
        if tk and len(tk) > 16 and tk[16][0] == 7:
            return float(tk[16][1])
    except (TypeError, ValueError):
        pass
    return WRECKING_LADDER[0]


def angeland_values(src):
    """Palutena's Temple's ladder (x, y, width, height) and first spring (x, y, width, height, power) from its stdat
    (the deserializer 0x02C94A34's layout): the spring places are the first list's (3 values each), the spring size
    the run after it, the powers the list at +0x28 (2 values each); the ladder the 21 values after the seventh list
    (+0xA0 .. +0xF0: two, two, two, two, three (the ladder's place), two (its width, height), two, six). The traced
    values without the file"""
    tk = _stdat(src)
    lad, spr = ANGELAND_LADDER, ANGELAND_SPRING
    if not tk:
        return lad, spr
    try:
        lists = [i for i, (t, _v) in enumerate(tk) if t == 0x20]
        if tk[0][0] == 0x20 and tk[0][1] >= 1:
            sx, sy = float(tk[1][1]), float(tk[2][1])
            n = tk[0][1]
            sw, sh = float(tk[1 + 3 * n][1]), float(tk[2 + 3 * n][1])
            pl = lists[1]                         # +0x28: (threshold, power) per spring
            spr = (sx, sy, sw, sh, float(tk[pl + 2][1]))
        sev = lists[6]
        k = sev + 1 + 2 * tk[sev][1]              # its elements (2 values each), then the 21 values
        vals = [v for _t, v in tk[k:k + 21]]
        lad = (float(vals[8]), float(vals[9]), float(vals[11]), float(vals[12]))
    except (IndexError, TypeError, ValueError):
        return ANGELAND_LADDER, ANGELAND_SPRING
    return lad, spr


def find(src, part):
    """the Pair of the part `part` of the StageDoc src (a vanilla stage, by its folder name), or None"""
    if src is None or part not in getattr(src, 'parts', {}):
        return None
    r = row(src.name, part)
    if r is None:
        return None
    stage, _pat, what, how, where = r
    if what == 'ladder' and stage == 'XDonkey':
        x, y, w, h = XDONKEY_LADDERS[part]
        p = Pair(stage, part, what, 'a ladder %g x %g (75m\'s)' % (w, h), where, how)
        p.hazards.append({'kind': 'ladder', 'rect': (x - w / 2, x + w / 2, y, y + h), 'values': {}})
        p.code_place = (x, y)
        return p
    if what == 'ladder' and stage == 'Angeland':
        (x, y, w, h), _s = angeland_values(src)
        p = Pair(stage, part, what, 'a ladder %g x %g (Palutena\'s Temple\'s)' % (w, h), where, how)
        p.hazards.append({'kind': 'ladder', 'rect': (x - w / 2, x + w / 2, y, y + h), 'values': {}})
        p.code_place = (x, y)
        return p
    if what == 'spring':
        _l, (x, y, w, h, power) = angeland_values(src)
        p = Pair(stage, part, what, 'a spring %g x %g, power %g (Palutena\'s Temple\'s first)' % (w, h, power), where,
                 how)
        p.hazards.append({'kind': 'spring', 'rect': (x - w / 2, x + w / 2, y - h / 2, y + h / 2),
                          'values': {'power': power}})
        p.code_place = (x, y)
        return p
    if what == 'ladder' and stage == 'Wrecking':
        w, h = wrecking_width(src), WRECKING_LADDER[1]
        p = Pair(stage, part, what, 'a ladder %g x %g (one of Wrecking Crew\'s ladder tiles)' % (w, h), where, how)
        p.hazards.append({'kind': 'ladder', 'rect': (-w / 2, w / 2, 0.0, h), 'values': {}})
        return p
    if what == 'water':
        x, y, w, h = XDOLPIC_WATER
        p = Pair(stage, part, what, 'water %g x %g (Delfino Plaza\'s sea)' % (w, h), where, how)
        p.hazards.append({'kind': 'water', 'rect': (x - w / 2, x + w / 2, y - h / 2, y + h / 2), 'values': {}})
        return p
    if what == 'barrel cannon':
        need = GM.barrel_parts('dyr_Barrel')
        if any(n not in src.parts for n in need):
            return None
        p = Pair(stage, part, what, 'a barrel cannon (Kongo Jungle 64\'s: its three parts come with it)', where, how)
        p.special = 'barrel'
        return p
    if what == 'tornado':
        if any(n not in src.parts for n in GM.TORNADO_PARTS) or \
                ('param/%s_stdat.bin' % src.name) not in src.files:
            return None
        p = Pair(stage, part, what, 'the tornado (Hyrule Castle 64\'s: its three parts and values come with it)',
                 where, how)
        p.special = 'tornado'
        return p
    if what in ('hurting damage shapes', 'damage shapes taking hits'):
        role = 'damager' if what == 'hurting damage shapes' else 'damagee'
        idx = [d for lvd in _lvds(src) for d in lvd.damage if d.subname == part and GM.role('dmg', d) == role]
        if not idx:
            return None
        p = Pair(stage, part, what, '%s (%d, from its collision file)' % (what, len(idx)), where, how)
        p.damage = idx
        return p
    if what == 'conveyor':
        m = re.fullmatch(r'stc_Land_(Island|Ground)_(\d\d)_([ABC])_M[13UW]_Conveyor_set', part)
        want = 'Land_%s_%s_%s_Conveyor' % m.groups()
        for lvd in _lvds(src):
            for s in lvd.shapes:
                if s.shape.type == 3 and s.subname.endswith(want):
                    l, r, b, t = s.shape.v
                    p = Pair(stage, part, what, 'a conveyor %g x %g (its course piece\'s)' % (r - l, t - b), where,
                             how)
                    p.hazards.append({'kind': 'conveyor', 'rect': (l, r, b, t), 'values': {}})
                    return p
        return None
    return None


def _lvds(src):
    out = [src.lvd]
    for rel in sorted(src.files):
        if rel.lower().endswith('.lvd') and rel != src.lvd_rel:
            try:
                out.append(_read_lvd(src.files[rel]))
            except Exception:       # noqa: BLE001
                pass
    return out


def _read_lvd(raw):
    lv = GM.LVD()
    lv.read(raw)
    return lv


def describe(p):
    """the dialog's line for a pair"""
    return 'Its gimmick: %s. From %s (%s).' % (p.label, p.how, p.source)


# ---------------------------------------------------------------- applying (inside the editor's edit)
def add_rect_hazards(lv, pair, dx, dy):
    """the pair's rectangle hazards added to the stage's collision file lv, moved by (dx, dy); returns the scene
    selections [('shape', i)]"""
    out = []
    for hz in pair.hazards:
        l, r, b, t = hz['rect']
        l, r, b, t = l + dx, r + dx, b + dy, t + dy
        k = hz['kind']
        if k in GM.HAZARDS.values():
            code = {v: c for c, v in GM.HAZARDS.items()}[k]
            n = GM.next_number(lv, code)
            x = (l + r) / 2.0
            y = b if k == 'ladder' else (b + t) / 2.0
            e = GM.new_hazard(k, x, y, n, (r - l, t - b))
            lv.shapes.append(e)
            if k == 'spring' and 'power' in hz['values']:
                GM.set_spring_power(lv, e, hz['values']['power'])
        elif k == 'conveyor':
            n = GM.next_number(lv, 'CNV')
            e = GM.new_hazard_18('conveyor', n, l, r, b, t, 'Belt')
            lv.shapes.append(e)
            if 'speed' in hz['values']:
                GM.set_settings(lv, 'shape', e, {'speed': hz['values']['speed']})
        else:
            raise ValueError('no such paired hazard %r' % k)
        out.append(('shape', len(lv.shapes) - 1))
    return out


def add_damage(lv, src, pair, link, dx, dy):
    """the pair's damage shapes copied from src (linked to `link`, the part's name here), moved by (dx, dy), and made
    to work (a `_tag_HRT` / `_tag_HIT` point: Sm4shCloneTool 2.7)"""
    import numpy as np
    m = np.eye(4)
    m[0, 3], m[1, 3] = dx, dy
    out = []
    for e in pair.damage:
        d = GM.copy_entry(e)
        d.subname = link
        if hasattr(d, 'raw_subname'):
            delattr(d, 'raw_subname')
        GM.transform('dmg', d, m)
        lv.damage.append(d)
        out.append(('dmg', len(lv.damage) - 1))
    if out:
        code = 'HRT' if pair.what == 'hurting damage shapes' else 'HIT'
        x, y = GM.center('dmg', lv.damage[out[0][1]])
        n = GM.next_number(lv, code)
        lv.points.append(GM.new_point_hazard(pair.what, n, link, x, y))
        out.append(('gpt', len(lv.points) - 1))
    return out
