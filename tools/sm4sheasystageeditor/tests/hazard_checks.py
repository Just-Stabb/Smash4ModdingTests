"""P. (1.7) Hazards in game (1.8: and R, Sm4shCloneTool 2.7's conveyors, wind, barrel cannons, damage shapes, breaking /
falling platforms: hazard18_checks, and in game in hazard_game_checks): ladders, springs, water and the damage floors' attack on the stage clones (Sm4shCloneTool
2.6's stage gimmicks; repository tests: run_all.py calls them).

- the editor's side (Battlefield's folder): Stage > Add gimmick > Ladder / Spring / Water make rectangles tagged
  `_tag_LDR / SPR / WTR nnnn` (the next free number), their labels and In game status (live on the stage clones), a
  spring's power (a general point with its tag, x; the game's own 2.0 without one), deleting a spring deletes its power
  point; Damage floors: a type's attack written as the `_tag_DMG000k` / `_tag_DMK000k` points the executable reads
  (and read back), cleared; the collision file written and read back to the same values; the checks (spikes / lava /
  frostbite lines without an attack: a warning; with one: info; an attack no line uses; a power point no spring has);
  undo of everything to the byte;
- in game (with the executable; the project's build): the stage clone's collision file as the editor wrote it, its
  elements laid out as the game reads them (Sm4shCloneTool's tests/stage_gimmicks_test.py machine on the built
  cross_f.rpx): the fighter's floor call answers each type with the editor's values (spikes, lava) or not (frostbite
  without an attack), the setup makes the ladder, the spring (with the power typed) and the water where the editor
  draws them.
"""
import os

TORNADO_TAGS = ('_tag_TWV', '_tag_TWA', '_tag_TWB',   # (1.10) made by Hyrule's classes: checked in W
                '_tag_LGC')                         # (1.11) the logic: checked in Z (its own machine)
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CT_TESTS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'sm4shclonetool', 'tests')

from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import gimmicks as GM  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402
import lvd as L  # noqa: E402


def add_hazards(ed):
    """the hazards the project's stage clone gets (run_all's project checks): a ladder, a spring with power 3.5, water,
    spikes with an attack and a spikes line; returns {what: shape index}"""
    out = {}
    for what, x, y in (('ladder', 30, 0), ('spring', -40, 4), ('water', 0, -40)):
        out[what] = ed.add_gimmick(what, x, y)[1]
    ed.set_gimmick('shape', out['spring'], power=3.5)
    ed.set_damage_floor(1, {'damage': 12.0, 'angle': 45, 'growth': 80, 'base': 30, 'set': 0, 'effect': 5})
    ed.set_damage_floor(2, {'damage': 8.5})
    c = ed.doc.lvd.collisions[0]
    c.mats[0][L.MAT_KIND] = 0x12
    # (1.8) Sm4shCloneTool 2.7's: wind, a conveyor on the first collision's first line, a breaking platform (the
    # second collision, made a link of its own), a Damager that hurts
    out['wind'] = ed.add_wind(0, 120, strength=1.5, angle=30)[1]
    out['conveyor'] = ed.make_conveyor(0, 0, speed=-1.0)[1]
    out['breaking platform'] = ed.make_platform('breaking', ('col', 1))[1]
    dm = ed.add_gimmick('damager-sphere', 20, 20)[1]
    out['hurt'] = ed.make_damage_hazard(dm, damage=12, angle=50, growth=70, base=40)[1]
    ed.set_gimmick('shape', out['breaking platform'], hits=3)
    return out


def hazard_checks(check, work, bf):
    wd = os.path.join(work, 'hazards')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    lv = doc.lvd
    raw = lv.write()
    order = (('ladder', 30, 0), ('spring', -40, 4), ('water', 0, -40), ('ladder', -60, 10))
    made = [ed.add_gimmick(w, x, y)[1] for w, x, y in order]
    sel = {w: ('shape', i) for (w, _x, _y), i in zip(order[:3], made)}
    check('P Add gimmick > Ladder / Spring / Water: rectangles tagged _tag_LDR0001 / SPR0001 / WTR0001, a second ladder '
          'LDR0002 (the next free number)', [lv.shapes[i].subname for i in made],
          ['_tag_LDR0001_Ladder', '_tag_SPR0001_Spring', '_tag_WTR0001_Water', '_tag_LDR0002_Ladder'])
    check('P a ladder: 10 wide, 60 tall from its place up (x 30, y 0); a spring 24 x 8 (Flat Zone X\'s) around its '
          'place; water 160 x 40 around its place', [lv.shapes[i].shape.v for i in made[:3]],
          [[25.0, 35.0, 0.0, 60.0], [-52.0, -28.0, 0.0, 8.0], [-80.0, 80.0, -60.0, -20.0]])
    check('P their labels and In game status: live (made on the stage clones)',
          ([GM.label('shape', lv.shapes[i]) for i in made], {doc.scene.status(doc, 'shape:%d' % i)[0] for i in made}),
          (['Ladder 1', 'Spring 1', 'Water 1', 'Ladder 2'], {'live'}))
    si = sel['spring'][1]
    check('P a spring without a power point: the game\'s own 2.0 (GconEventSpring +0xAC)',
          (GM.spring_power(lv, lv.shapes[si]), dict(GM.fields('shape', lv.shapes[si], lv)).get('power')), (2.0, 2.0))
    ed.set_gimmick('shape', si, power=3.5)
    pw = [p for p in lv.points if GM.hazard('gpt', p) == 'spring power']
    check('P its power typed (3.5): a general point _tag_SPR0001_Power, x 3.5 (what the executable reads); not a place',
          ([(p.subname, p.x, p.type) for p in pw], GM.settings_point('gpt', pw[0])),
          ([('_tag_SPR0001_Power', 3.5, 4)], True))
    try:
        ed.set_gimmick('shape', sel['water'][1], power=2.0)
        refused = False
    except E.EditError:
        refused = True
    check('P a power for water refused', refused, True)
    lv = doc.lvd                            # (a refused edit puts a copy of the file in place)
    # damage floors
    ed.set_damage_floor(1, {'damage': 12.0, 'angle': 45, 'growth': 80, 'base': 30, 'set': 10, 'effect': 5})
    fl = [(p.subname, p.x, p.y, p.z) for p in lv.points if GM.hazard('gpt', p) == 'floor settings']
    check('P Damage floors (spikes): the points the executable reads, _tag_DMG0001 (damage, angle, growth) and '
          '_tag_DMK0001 (base, set, effect)', fl, [('_tag_DMG0001_Spikes', 12.0, 45.0, 80.0),
                                                   ('_tag_DMK0001_Spikes', 30.0, 10.0, 5.0)])
    ed.set_damage_floor(2, {'damage': 8.5})
    check('P lava with only a damage: the other values the generic attack\'s (angle 361, growth 100, base 50, set 0), '
          'effect flame (5)', ed.damage_floor(2), dict(GM.FLOOR_DEFAULTS[2], damage=8.5))
    ed.set_damage_floor(1, {'damage': 20.0})
    check('P spikes set again: still two points (replaced), damage 20', (sum(
        1 for p in lv.points if GM.hazard('gpt', p) == 'floor settings' and p.subname[8:12] == '0001'),
        ed.damage_floor(1)['damage']), (2, 20.0))
    back = GM.LVD()
    back.read(lv.write())
    check('P the collision file written and read back: the same hazards, power and attacks',
          ([s.subname for s in back.shapes if GM.hazard('shape', s)], GM.spring_power(back, back.shapes[si]),
           GM.floor_settings(back, 1), GM.floor_settings(back, 2), GM.floor_settings(back, 3)),
          ([s.subname for s in lv.shapes if GM.hazard('shape', s)], 3.5, ed.damage_floor(1), ed.damage_floor(2), None))
    # the checks
    c0 = lv.collisions[0]
    keep = bytes(c0.mats[0])

    def texts():
        return [(i.severity, i.text) for i in ed.checks()]
    found = {}
    for kind in (0x12, 0x13, 0x14):
        c0.mats[0][L.MAT_KIND] = kind
        name = GM.DAMAGE_FLOORS[kind][1]
        found[name] = [s for s, x in texts() if name + ' line(s)' in x]
    c0.mats[0][:] = keep
    check('P check: spikes / lava lines with an attack are info (they hurt on the stage clones), frostbite without one '
          'a warning', found, {'spikes': ['info'], 'lava': ['info'], 'frostbite': ['warning']})
    check('P check: an attack no line uses (spikes, lava: no line of theirs now) is info',
          sorted(x.split(':')[1].split(' has')[0].strip() for s, x in texts() if 'has an attack but no line' in x),
          ['lava', 'spikes'])
    ed.set_damage_floor(3, None)
    ed.delete_gimmick('shape', si)
    check('P deleting the spring deletes its power point', [p.subname for p in lv.points
                                                             if GM.hazard('gpt', p) == 'spring power'], [])
    ed.set_damage_floor(1, None)
    check('P Damage floors cleared (spikes): its points gone, no attack', (ed.damage_floor(1), sum(
        1 for p in lv.points if GM.hazard('gpt', p) == 'floor settings' and p.subname[8:12] == '0001')), (None, 0))
    while ed.undo_stack:
        ed.undo()
    check('P undo of every step: the collision file byte for byte', doc.lvd.write() == raw, True)


def hazard_game_checks(check, doc, rpx, folder):
    """the build's stage clone, its collision file as written, in the game's code (stage_gimmicks_test's machine)"""
    sys.path.insert(0, CT_TESTS)
    import stage_gimmicks_test as GT
    from sm4shclonetool import stage_gimmicks as G
    from sm4shclonetool.rpx import Rpx
    from sm4shclonetool import exe as X
    lvdname = [f for f in os.listdir(os.path.join(folder, 'param')) if f.endswith('.lvd')][0]
    lv = GM.LVD()
    lv.read(open(os.path.join(folder, 'param', lvdname), 'rb').read())
    base, rec = X.find_marker(Rpx(rpx))
    kinds = [s['kind'] for s in rec['registry']['stages'] if s['name'] == 'EditedField']
    m = GT.M(rpx)

    def elem(e, k):
        if k == 'shape':
            return m.elem(e.subname, e.shape.type, e.shape.v)
        return m.elem(e.subname, e.type, (e.x, e.y, e.z))
    new = tuple(GM.SETTINGS) + ('hazard settings', GM.TRIGGER_AREA, GM.TRIGGER_PLATFORM, GM.ANIM_SETTINGS, GM.TORNADO,
                                GM.TORNADO_PATH, GM.LOGIC)
    old = [e for e in lv.shapes if GM.hazard('shape', e) not in new]     # (1.8's: R, 1.9's: S below, their machines)
    oldp = [e for e in lv.points if GM.hazard('gpt', e) not in new]
    st = m.stage(kinds[0], [m.doc([elem(e, 'shape') for e in old], [elem(e, 'gpt') for e in oldp])])
    van = m.stage(0x15, [])
    got = {}
    for t in (1, 2, 3):
        r, atk = m.floor(st, t)
        got[t] = (r, m.attack(atk))
    want = {}
    for t in (1, 2, 3):
        v = GM.floor_settings(lv, t)
        base_atk = m.attack(m.floor(van, t)[1])
        want[t] = (0, base_atk) if v is None else (1, dict(base_atk, damage=v['damage'], angle=v['angle'],
                                                           growth=v['growth'], base=v['base'], set=v['set'],
                                                           effect=v['effect']))
    check('P in game (the build\'s cross_f.rpx, EditedField kind 0x%X): a fighter on its spikes / lava lines gets the '
          'Damage floors attack, frostbite (no attack) none, as the editor set them' % kinds[0], got, want)
    nb = len(m.bos)
    m.setup(st)
    lad, spr, wat = m.objects(GT.LADDER_VT), m.objects(GT.SPRING_VT), m.objects(GT.AREA_VT)
    hz = {GM.hazard('shape', e): e for e in lv.shapes if GM.hazard('shape', e)}
    l, r, b, t = hz['ladder'].shape.v
    sl, sr, sb, stp = hz['spring'].shape.v
    wl, wr, wb, wt = hz['water'].shape.v
    check('P in game: the setup makes the ladder (bottom centre, top), the spring (centre, power %.1f) and the water '
          '(centre, size) where the editor drew them' % GM.spring_power(lv, hz['spring']),
          (len(m.bos) - nb, m.vec(lad[0] + 0x38, 2), m.vec(lad[0] + 0xA0, 2), m.vec(spr[0] + 0x38, 2),
           round(m.fl(spr[0] + G.SPRING_POWER), 4), m.area(m.bos[nb + 2])[1] if len(m.bos) > nb + 2 else None,
           len(wat)),
          (3, [(l + r) / 2, b], [(l + r) / 2, t], [(sl + sr) / 2, (sb + stp) / 2], 3.5,
           [(wl + wr) / 2, (wb + wt) / 2, wr - wl, wt - wb], 1))


def hazard18_checks(check, work, bf, jungle):
    """R. (1.8) Sm4shCloneTool 2.7's hazards, the editor's side (Battlefield's folder; Kongo Jungle 64's for the barrel)"""
    wd = os.path.join(work, 'hazards18')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    lv = doc.lvd
    raw = lv.write()
    sel = {'wind': ed.add_wind(10, 120)}
    sel['conveyor'] = ed.make_conveyor(0, 0)
    c1 = lv.collisions[1]
    pts1 = [list(p) for p in c1.verts]
    sel['breaking'] = ed.make_platform('breaking', ('col', 1))
    sel['falling'] = ed.make_platform('falling', ('col', 2))
    subs = {w: lv.shapes[i].subname for w, (_k, i) in sel.items()}
    check('R Add gimmick > Hazards: wind, a conveyor on a line, breaking / falling platforms on collisions: rectangles '
          'tagged _tag_WND0001 / CNV0001 / BRK0001_<link> / FAL0001_<link>, the collisions made links of their own '
          '(rig flag, subname the link, their points kept in place)',
          (subs, [(lv.collisions[i].flags[L.FLAG_RIG], lv.collisions[i].subname) for i in (1, 2)]),
          ({'wind': '_tag_WND0001_Wind', 'conveyor': '_tag_CNV0001_Belt',
            'breaking': '_tag_BRK0001_00_Platform01_through', 'falling': '_tag_FAL0001_00_Platform02_through'},
           [(1, '00_Platform01_through'), (1, '00_Platform02_through')]))
    from sm4sheasystageeditor import scene as SC
    check('R the platform\'s collision where it was (its points in the world: its start + its relative points)',
          [[round(a, 3) for a in p] for p in SC.col_world(lv.collisions[1])], [[round(a, 3) for a in p] for p in pts1])
    a = SC.col_world(lv.collisions[0])
    l0, r0 = min(a[0][0], a[1][0]), max(a[0][0], a[1][0])
    check('R the conveyor over its line: as wide, from 2 below to 12 above it',
          lv.shapes[sel['conveyor'][1]].shape.v[:2], [l0, r0])
    st = {w: doc.scene.status(doc, 'shape:%d' % i)[0] for w, (_k, i) in sel.items()}
    check('R their labels and In game status: live (made on the stage clones by Sm4shCloneTool 2.7)',
          ([GM.label('shape', lv.shapes[i]) for _w, (_k, i) in sel.items()], set(st.values())),
          (['Wind 1 (Wind)', 'Conveyor 1 (Belt)', 'Breaking platform 1 (00_Platform01_through)',
            'Falling platform 1 (00_Platform02_through)'], {'live'}))
    check('R their values without a point: the executable\'s own defaults (conveyor 0.5: Peach\'s Castle 64\'s)',
          [ed.hazard_settings(*sel[w]) for w in ('wind', 'conveyor', 'breaking', 'falling')],
          [{'strength': 0.5, 'angle': 0.0}, {'speed': 0.5}, {'life': 0.0, 'hits': 1.0, 'return': 0.0},
           {'delay': 60.0, 'return': 300.0, 'topspeed': 1.0}])
    ed.set_gimmick(*sel['conveyor'], speed=-1.25)
    ed.set_gimmick(*sel['falling'], delay=20, topspeed=4)
    pts = {p.subname: (p.x, p.y, p.z) for p in lv.points if GM.hazard('gpt', p) == 'hazard settings'}
    check('R values typed in Properties: points with their tags (x / y / z what the executable reads); not places',
          (pts, all(GM.settings_point('gpt', p) for p in lv.points if p.subname in pts)),
          ({'_tag_CNV0001_Settings': (-1.25, 0.0, 0.0), '_tag_FAL0001_Settings': (20.0, 300.0, 4.0)}, True))
    try:
        ed.set_gimmick(*sel['wind'], speed=2.0)
        refused = False
    except E.EditError:
        refused = True
    check('R a speed for wind refused (its values are strength and angle)', refused, True)
    lv = doc.lvd
    # damage shapes
    dm = ed.add_gimmick('damager-sphere', 20, 20)[1]
    de = ed.add_gimmick('damagee-capsule', -20, 20)[1]
    hu = ed.make_damage_hazard(dm, damage=12, angle=50, growth=70, base=40, effect=5)
    hi = ed.make_damage_hazard(de, life=25, trigger=20001)
    check('R a Damager made to work in game: _tag_HRT0001_<its name> (damage, angle, growth) and _tag_HRK0001 (base, '
          'set, effect); a Damagee: _tag_HIT0001_<its name> (life, return, trigger)',
          [(p.subname, p.x, p.y, p.z) for p in lv.points if GM.tag_code(p) and GM.tag_code(p)[0] in ('HRT', 'HRK',
                                                                                                    'HIT')],
          [('_tag_HRT0001_' + lv.damage[dm].subname, 12.0, 50.0, 70.0), ('_tag_HRK0001_Knockback', 40.0, 0.0, 5.0),
           ('_tag_HIT0001_' + lv.damage[de].subname, 25.0, 0.0, 20001.0)])
    check('R their Properties fields', ([f for f, _v in GM.fields('gpt', lv.points[hu[1]], lv)],
                                        [f for f, _v in GM.fields('gpt', lv.points[hi[1]], lv)]),
          (['x', 'y', 'z', 'damage', 'angle', 'growth', 'base', 'set', 'effect'], ['x', 'y', 'z', 'life', 'return',
                                                                                     'trigger']))
    # the barrel cannon
    if jungle:
        src = ST.StageDoc.load(jungle)
        sel['barrel'] = ed.add_barrel(src, 0, -30, angle=60, power=130, auto=0)
        sel['barrel2'] = ed.add_barrel(src, 40, -30)
        check('R Barrel cannon: Kongo Jungle 64\'s three parts copied as dyr_Barrel_in_set / _set / _move_set (a second '
              'as dyr_Barrel2_*), their rectangles _tag_BRL0001_dyr_Barrel / BRL0002_dyr_Barrel2 (Kongo Jungle 64\'s 15 '
              'x 15), the first\'s angle 60, power 130, no auto-fire',
              (sorted(p for p in doc.parts if 'Barrel' in p), [lv.shapes[sel[w][1]].subname for w in ('barrel',
                                                                                                   'barrel2')],
               ed.hazard_settings(*sel['barrel'])),
              (sorted(GM.barrel_parts('dyr_Barrel') + GM.barrel_parts('dyr_Barrel2')),
               ['_tag_BRL0001_dyr_Barrel', '_tag_BRL0002_dyr_Barrel2'], {'angle': 60.0, 'power': 130.0, 'auto': 0.0}))
    # the checks

    def warn(sub):
        return sorted(i.text.split(':')[0] for i in ed.checks() if i.severity == 'warning' and sub in i.text)
    check('R checks: nothing missing (every link, damage shape, trigger target and barrel part there)',
          [i.text for i in ed.checks() if i.severity == 'warning' and ('isn\'t made' in i.text or 'does nothing'
                                                                      in i.text or 'names no' in i.text)], [])
    lv.points.append(GM.new_point_hazard('damage shapes taking hits', 7, 'nothing', 0, 0, {'trigger': 10009}))
    lv.shapes.append(GM.new_hazard_18('falling platform', 7, -5, 5, 0, 2, 'nolink'))
    check('R checks: a falling platform naming no link, a Damagee hazard naming no damage shape and a trigger naming no '
          'hazard: warnings', (warn('isn\'t made'), warn('does nothing'), warn('names no')),
          (['Falling platform 7 (nolink)'], ['Hit shapes 7 (nothing)'], ['Hit shapes 7 (nothing)']))
    lv.points.pop()
    lv.shapes.pop()
    back = GM.LVD()
    back.read(lv.write())
    check('R the collision file written and read back: the same hazards and values',
          [(GM.label(k, e), GM.settings_of(back, k, e)) for k in ('shape', 'gpt') for e in GM.section(back, k)
           if GM.hazard(k, e) in GM.SETTINGS],
          [(GM.label(k, e), GM.settings_of(lv, k, e)) for k in ('shape', 'gpt') for e in GM.section(lv, k)
           if GM.hazard(k, e) in GM.SETTINGS])
    n = len(lv.points)
    ed.delete_gimmick(*sel['conveyor'])
    ed.delete_gimmick('gpt', [i for i, p in enumerate(lv.points) if GM.tag_code(p) and GM.tag_code(p)[0] == 'HRT'][0])
    check('R deleting a conveyor deletes its values point, a hurting point its knockback point',
          (n - len(lv.points), [p.subname for p in lv.points if GM.tag_code(p) and GM.tag_code(p)[0] in ('CNV', 'HRK')]),
          (3, []))
    while ed.undo_stack:
        ed.undo()
    check('R undo of every step: the collision file byte for byte', doc.lvd.write() == raw, True)


def hazard18_game_checks(check, rpx, folder):
    """R. (1.8) the build's stage clone's 2.7 hazards as the editor wrote them, in the game's code (Sm4shCloneTool's
    tests/stage_hazards_test.py machine on the built cross_f.rpx): the conveyor and the wind made with the values typed
    and pushing a fighter's area through the game's area reader, the breaking platform's hurt spheres"""
    sys.path.insert(0, CT_TESTS)
    import stage_hazards_test as HT
    from sm4shclonetool.rpx import Rpx
    from sm4shclonetool import exe as X
    lvdname = [f for f in os.listdir(os.path.join(folder, 'param')) if f.endswith('.lvd')][0]
    lv = GM.LVD()
    lv.read(open(os.path.join(folder, 'param', lvdname), 'rb').read())
    base, rec = X.find_marker(Rpx(rpx))
    kinds = [s['kind'] for s in rec['registry']['stages'] if s['name'] == 'EditedField']
    m = HT.M(rpx)
    m.manager()
    shapes = [m.elem(e.subname, e.shape.type, e.shape.v) for e in lv.shapes]
    points = [m.elem(e.subname, e.type, (e.x, e.y, e.z)) for e in lv.points
              if not e.subname.startswith(TORNADO_TAGS)]   # (1.10) the tornado: v110_checks' machine
    st = m.lvd_stage(kinds[0], shapes, points)
    m.setup(st)
    hz = {GM.hazard('shape', e): e for e in lv.shapes if GM.hazard('shape', e)}
    areas = m.made(HT.AREA_VT)
    got = sorted([m.third(a)[1:4] for a in areas if m.third(a)[0]])
    cv, wd = GM.settings_of(lv, 'shape', hz['conveyor']), GM.settings_of(lv, 'shape', hz['wind'])
    check('R in game (the build\'s cross_f.rpx, EditedField kind 0x%X): the conveyor (kind 4, speed %g) and the wind '
          '(kind 2, strength %g, angle %g) made as the editor set them' % (kinds[0], cv['speed'], wd['strength'],
                                                                           wd['angle']),
          got, sorted([(4, abs(cv['speed']), 180.0 if cv['speed'] < 0 else 0.0), (2, wd['strength'], wd['angle'])]))
    pushes = sorted(e for a in areas for e, _v in m.push(a))
    check('R in game: a fighter\'s area on each of them is pushed by the game\'s own area reader (energy 2)', pushes,
          [2, 2])
    l, r, b, t = hz['breaking platform'].shape.v
    sh = m.rec['shape']
    check('R in game: the breaking platform\'s hurt spheres along its rectangle (%d of them, at its middle height)'
          % len(sh), (len(sh) >= 1, all(abs(x[2][1] - (b + t) / 2) < 1e-3 and l <= x[2][0] <= r for x in sh)),
          (True, True))
