"""(2.11) Enemies on the stage clones: the stage file's enemy spawns (general points `_tag_ENMnnnn_<Kind>`, their
settings `_tag_ENSnnnn`) become the game's own enemies, made and run by its own enemy system, as the vanilla stages
with a boss (Pyrosphere's Ridley, Gaur Plain's Metal Face, Wily Castle's Yellow Devil, Mushroom Kingdom U's Nabbit)
and Classic's Master Fortress have it.

What the game does (v288, read in its code):

- The EnemyManager (`*(0x102F98A0)`, ctor 0x02D998CC) is made for a battle only when 0x02D9E1F4 answers 1: Classic's
  boss rounds, the Crazy Hand event, and the stage kinds 0x1C (Wily), 8 (Pyrosphere), 0x13 (Gaur Plain), 3 (Mushroom
  Kingdom U): its last test, 0x02D9E2DC `cmpwi r0, 3` (r0 the stage kind), then 0x02D9E2E0 `bne` to 0x02D9E2FC (0) or
  0x02D9E2E4 (1).
- Its category (0x02D99FD4: 0x02D99FF8 `stw r31, 0x5EC(r3)`, r31 the category, then used to open param/enemy/<it>):
  1 ml (the bosses' and the Fortress's params, param/enemy/ml), 2 sm (the Fortress minions only, param/enemy/sm).
- At the battle's load 0x02D9A454: category 1 sets up the ml accessor (0x02DC66D0(*(0x102F6C00), 0)) and requests the
  stage's boss by the stage kind (0x1C -> 0x5B Yellow Devil, 8 -> 0x5E Ridley, 3 -> 0x60 Nabbit, 0x13 -> 0x5F Metal
  Face: 0x02DAE314(mgr + 0x28, kind): its model, motion, animcmd, sound, effect and its weapons); any other kind leaves
  by 0x02D9A4D4 `bne 0x02D9A56C`. Category 2 sets up the sm accessor (0x02D9A568 `bl 0x02DC66D0`, mode 2: kinds
  0x50-0x5A) and requests nothing.
- Each frame the manager's update 0x02D9B554 runs its category's steps; categories 1 and 2 call 0x02D9B1A8 (at
  0x02D9B6C4 and 0x02D9B6F8). An enemy is made by `id = 0x02D9BCFC(mgr, &EnemyCreateParam)` (-1: not made), the
  create param 0x3C bytes: +0 kind, +4 variation, +8 1.0, +0xC / +0x10 / +0x14 the place, +0x18 the facing (1.0 right,
  -1.0 left), +0x20 the placement (1: dropped to the ground below, 2: where given), the rest 0 (Pyrosphere 0x024B4248:
  Ridley, kind 0x5E, placement 2). The manager counts the live enemies of each kind (a halfword at +0x52A + 2 x kind).

What this part does on the tool's stage clones whose stage file has enemy spawns (the table is made when the
executable is built, from the project's stage files: `attach`):
- A (0x02D9E2DC): the manager is made for those stage kinds too;
- B (0x02D99FF8): its category is the stage's: 1 (ml) for the bosses, 2 (sm) for the Fortress minions;
- C1 (0x02D9A4D4 `bne` -> `b`, category 1: the comparison's eq still goes to 0x02D9A4D8) / C2 (0x02D9A568, category 2): the stage's enemy kinds' resources are requested (and its
  spawns' timers set to their first delay);
- D1 / D2 (0x02D9B6C4 / 0x02D9B6F8): every frame, each spawn whose timer has run out makes its enemy while fewer than
  its "at most" of that kind live, then waits its interval; the manager's own step 0x02D9B1A8 runs after it.

The enemies (kind, name, category, placement):
- the Master Fortress minions (sm): Plasma Wisp 0x57 (2), Darios 0x58 (2), Stalfos 0x59 (1), Zima 0x5A (1);
- the stage bosses (ml): Yellow Devil 0x5B (2), Ridley 0x5E (2), Metal Face 0x5F (2), Nabbit 0x60 (1).
A stage's spawns are all of one category (the manager has one): a stage mixing them is refused.

Not offered: Master Hand / Crazy Hand / the Master Core forms (0x50-0x56: Classic's and the Master Core battle's own
bosses, made by their battles' own sequences); the Smash Run (3DS) kinds below 0x50 (the factory 0x02DB94CC has no
behaviour for them: `kind - 0x50`, 17 cases); the stages' own enemies (PAC-LAND's ghosts, Wrecking Crew's ...: their
stage classes' code, which a clone, running the generic stage, doesn't have).
"""
import struct

from . import _paths  # noqa: F401
from ppcasm import Asm  # noqa: E402

SIZE = 0x1000
STAGE_KIND = 0x1047277C
FIRST_KIND = 0x80
SITE_A, WORD_A = 0x02D9E2DC, 0x2C000003      # cmpwi r0, 3
YES_A, NO_A = 0x02D9E2E4, 0x02D9E2FC
SITE_B, WORD_B = 0x02D99FF8, 0x93E305EC      # stw r31, 0x5EC(r3)
SITE_C1, WORD_C1 = 0x02D9A4D4, 0x40820098    # bne 0x02D9A56C (ml: no stage boss)
C1_OUT = 0x02D9A56C
C1_YES = 0x02D9A4D8                  # (Wily: 0x1C) the request of 0x5B: the cave goes on there on cr0 eq
SITE_C2, WORD_C2 = 0x02D9A568, 0x4802C169    # bl 0x02DC66D0 (sm: the accessor's set-up)
SITE_D1, WORD_D1 = 0x02D9B6C4, 0x4BFFFAE5    # bl 0x02D9B1A8 (ml)
SITE_D2, WORD_D2 = 0x02D9B6F8, 0x4BFFFAB1    # bl 0x02D9B1A8 (sm)
SITES = ((SITE_A, WORD_A), (SITE_B, WORD_B), (SITE_C1, WORD_C1), (SITE_C2, WORD_C2), (SITE_D1, WORD_D1),
         (SITE_D2, WORD_D2))
ACCESSOR_SETUP = 0x02DC66D0
REQUEST = 0x02DAE314
UPDATE_REST = 0x02D9B1A8
SPAWN = 0x02D9BCFC
ALIVE = 0x52A
MAX_SPAWNS = 32

# name -> (kind, category (1 ml, 2 sm), placement (1 dropped to the ground, 2 where given), title)
ENEMIES = {
    'PlasmaWisp': (0x57, 2, 2, 'Plasma Wisp (Master Fortress)'),
    'Darios': (0x58, 2, 2, 'Darios (Master Fortress)'),
    'Stalfos': (0x59, 2, 1, 'Stalfos (Master Fortress)'),
    'Zima': (0x5A, 2, 1, 'Zima (Master Fortress)'),
    'YellowDevil': (0x5B, 1, 2, 'Yellow Devil (Wily Castle)'),
    'Ridley': (0x5E, 1, 2, 'Ridley (Pyrosphere)'),
    'MetalFace': (0x5F, 1, 2, 'Metal Face (Gaur Plain)'),
    'Nabbit': (0x60, 1, 1, 'Nabbit (Mushroom Kingdom U)'),
}
CATEGORY = {1: 'ml', 2: 'sm'}
DEFAULTS = {'interval': 600, 'max': 1, 'first': 180}


class EnemyError(Exception):
    pass


def f2w(v):
    return struct.unpack('>I', struct.pack('>f', float(v)))[0]


# ---------------------------------------------------------------- the stage files
def spawns_of_lvd(raw):
    """[{'kind', 'name', 'x', 'y', 'facing', 'interval', 'max', 'first', 'index'}] of an lvd file's enemy spawns"""
    import lvd as L
    lv = L.LVD()
    lv.read(raw)
    pts = {}
    sets = {}
    for e in getattr(lv, 'points', []) or []:
        sub = e.subname or ''
        if not sub.startswith('_tag_') or len(sub) < 12 or not sub[8:12].isdigit():
            continue
        code, n = sub[5:8], int(sub[8:12])
        if code == 'ENM':
            pts[n] = (sub[13:] if len(sub) > 13 else '', e)
        elif code == 'ENS':
            sets[n] = e
    out = []
    for n in sorted(pts):
        name, e = pts[n]
        if name not in ENEMIES:
            raise EnemyError('enemy spawn %d: no enemy named %r (one of %s)' % (n, name, ', '.join(ENEMIES)))
        x, y, z = float(e.x), float(e.y), float(e.z)
        s = sets.get(n)
        iv, mx, first = (DEFAULTS['interval'], DEFAULTS['max'], DEFAULTS['first']) if s is None else \
            (int(round(float(s.x))), int(round(float(s.y))), int(round(float(s.z))))
        out.append({'index': n, 'name': name, 'kind': ENEMIES[name][0], 'x': x, 'y': y,
                    'facing': -1.0 if z < 0 else 1.0, 'interval': max(1, iv), 'max': max(1, min(mx, 8)),
                    'first': max(0, first)})
    return out


def tags(n, name):
    """the subnames of spawn n's two general points: its place (`_tag_ENMnnnn_<Name>`, z < 0: it faces left) and its
    settings (`_tag_ENSnnnn`: x the interval in frames, y at most this many of its kind alive, z the first delay)"""
    return '_tag_ENM%04d_%s' % (n, name), '_tag_ENS%04d' % n


def tag_id(code, n):
    """the game's id of a `_tag_<CODE><nnnn>` element (the editor's gimmicks.tag_id)"""
    v = 0
    for ch in code.upper()[:3]:
        v = v << 5 | (ord(ch) - 64 if 'A' <= ch <= 'Z' else 0)
    return (v << 14) + int(n)


def points(n, name, x, y, facing=1.0, interval=None, most=None, first=None):
    """spawn n's two general points (vendor lvd.GeneralPoint), as Sm4shEasyStageEditor 1.14 writes them"""
    import lvd as L
    out = []
    vals = ((x, y, -1.0 if facing < 0 else 0.0),
            (DEFAULTS['interval'] if interval is None else interval, DEFAULTS['max'] if most is None else most,
             DEFAULTS['first'] if first is None else first))
    for sub, code, (px, py, pz) in zip(tags(n, name), ('ENM', 'ENS'), vals):
        p = L.GeneralPoint('', '', L.MAGIC_1)
        p.name, p.subname = ('GeneralPoint3D_' + sub)[:31], sub
        for a in ('raw_name', 'raw_subname', 'raw_bone'):
            if hasattr(p, a):
                delattr(p, a)
        p.id, p.type, p.x, p.y, p.z, p.pad = tag_id(code, n), 4, float(px), float(py), float(pz), bytes(16)
        p.start = [float(px), float(py), float(pz)]
        out.append(p)
    return out


def attach(reg, pkg_data, log=print):
    """each stage record of the registry gets its stage file's enemy spawns ('enemies', a list; none: the key is
    left out, so a project without them builds as 2.10 did), read from the package's stage/melee/<name>/ lvd files
    (param/ first)"""
    import os
    for s in (reg or {}).get('stages', []):
        s.pop('enemies', None)
        top = os.path.join(pkg_data, 'stage', 'melee', s['name'])
        if not os.path.isdir(top):
            continue
        files = []
        for root, ds, fs in os.walk(top):
            ds.sort()
            files += [os.path.join(root, f) for f in sorted(fs) if f.lower().endswith('.lvd')]
        files.sort(key=lambda p: (os.path.basename(os.path.dirname(p)) != 'param', p))
        for path in files:
            try:
                sp = spawns_of_lvd(open(path, 'rb').read())
            except EnemyError as e:
                raise EnemyError('%s: %s' % (s['name'], e))
            except Exception:       # noqa: BLE001
                continue
            if sp:
                s['enemies'] = sp
                log('stage %s: %d enemy spawn(s) (%s)' % (s['name'], len(sp), ', '.join(sorted({x['name']
                                                                                              for x in sp}))))
                break
    return reg


def category_of(spawns, name=''):
    cats = {ENEMIES[x['name']][1] for x in spawns}
    if len(cats) > 1:
        raise EnemyError('%s: its enemy spawns mix the Master Fortress minions (category sm) and the stage bosses '
                         '(category ml): a battle\'s enemy manager has one category' % name)
    return cats.pop() if cats else None


def size_for(reg):
    return SIZE if any(s.get('enemies') for s in (reg or {}).get('stages', [])) else 0


# ---------------------------------------------------------------- the code
def one(addr, text):
    a = Asm(addr)
    a.asm(text)
    return a.words()[0]


def check(read):
    """the hooked words are the game's"""
    for a, w in SITES:
        if read(a) != w:
            raise AssertionError('stage enemies: 0x%08X is 0x%08X, expected 0x%08X' % (a, read(a), w))


def rows(stages):
    """[(stage kind, category, [spawn])] of the registry's stages with enemies (both forms' kinds)"""
    out = []
    for i, s in enumerate(stages):
        sp = s.get('enemies') or []
        if not sp:
            continue
        kind = s.get('kind', FIRST_KIND + 2 * i)
        cat = category_of(sp, s.get('name', ''))
        out.append((kind, cat, sp))
        out.append((kind + 1, cat, sp))
    return out


def source(table):
    """the part's code: A, B, C1, C2, D (r3 = mgr at D)"""
    t = []
    # A: r0 = the stage kind; 3 -> yes, else a stage with enemies -> yes
    t.append("""
    cave_a:
        cmpwi r0, 3
        beq.far yes_a""")
    for kind, _c, _s in table:
        t.append("""
        cmpwi r0, 0x%X
        beq.far yes_a""" % kind)
    t.append("""
        b 0x%08X
    yes_a:
        b 0x%08X""" % (NO_A, YES_A))
    # B: r3 = mgr, r31 = the category the game chose; the stage's own on a stage with enemies (r4 / r5 kept)
    t.append("""
    cave_b:
        lis r12, 0x%08X@ha
        lwz r12, 0x%08X@l(r12)""" % (STAGE_KIND, STAGE_KIND))
    for kind, cat, _s in table:
        t.append("""
        cmpwi r12, 0x%X
        bne b_n%X
        li r31, %d
    b_n%X:""" % (kind, kind, cat, kind))
    t.append("""
        stw r31, 0x5EC(r3)
        b 0x%08X""" % (SITE_B + 4))
    # C1: (ml) r12 = the stage kind, r31 = mgr; the boss stages' kinds went elsewhere
    t.append("""
    cave_c1:
        bne c1_go
        b 0x%08X
    c1_go:""" % C1_YES)
    for kind, cat, sp in table:
        if cat != 1:
            continue
        t.append("""
        cmpwi r12, 0x%X
        bne c1_n%X""" % (kind, kind))
        for k in sorted({x['kind'] for x in sp}):
            t.append("""
        addi r3, r31, 0x28
        li r4, 0x%X
        bl 0x%08X""" % (k, REQUEST))
        t.append("""
        bl reset_timers
        b 0x%08X
    c1_n%X:""" % (C1_OUT, kind))
    t.append("""
        b 0x%08X""" % C1_OUT)
    # C2: (sm) the accessor's set-up as the game calls it, then the stage's kinds (r31 = mgr)
    t.append("""
    cave_c2:
        mflr r0
        stwu r1, -0x20(r1)
        stw r0, 0x24(r1)
        bl 0x%08X
        lis r12, 0x%08X@ha
        lwz r12, 0x%08X@l(r12)""" % (ACCESSOR_SETUP, STAGE_KIND, STAGE_KIND))
    for kind, cat, sp in table:
        if cat != 2:
            continue
        t.append("""
        cmpwi r12, 0x%X
        bne c2_n%X""" % (kind, kind))
        for k in sorted({x['kind'] for x in sp}):
            t.append("""
        addi r3, r31, 0x28
        li r4, 0x%X
        bl 0x%08X""" % (k, REQUEST))
        t.append("""
        bl reset_timers
        b c2_done
    c2_n%X:""" % kind)
    t.append("""
    c2_done:
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr""")
    # the stage's row: r9 = its first spawn's record, r10 = their count, r8 = its first timer (0: none); r12 kept
    t.append("""
    find_row:
        lis r11, rows@ha
        addi r11, r11, rows@l
        lis r12, 0x%08X@ha
        lwz r12, 0x%08X@l(r12)
        li r10, 0
    fr_loop:
        lwz r0, 0(r11)
        cmpwi r0, -1
        beq fr_none
        cmpw r0, r12
        beq fr_hit
        addi r11, r11, 12
        b fr_loop
    fr_hit:
        lwz r10, 4(r11)
        lwz r0, 8(r11)
        lis r9, spawns@ha
        addi r9, r9, spawns@l
        mulli r0, r0, 0x24
        add r9, r9, r0
        lwz r0, 8(r11)
        lis r8, timers@ha
        addi r8, r8, timers@l
        slwi r0, r0, 2
        add r8, r8, r0
    fr_none:
        blr""" % (STAGE_KIND, STAGE_KIND))
    # every spawn's timer at its first delay (the battle's load)
    t.append("""
    reset_timers:
        mflr r7
        bl find_row
        mtlr r7
        cmpwi r10, 0
        beq rt_out
        mtctr r10
    rt_loop:
        lwz r0, 0x20(r9)
        stw r0, 0(r8)
        addi r9, r9, 0x24
        addi r8, r8, 4
        bdnz rt_loop
    rt_out:
        blr""")
    # D: r3 = mgr; then the manager's own step 0x02D9B1A8 (r3 = mgr)
    t.append("""
    cave_d:
        mflr r0
        stwu r1, -0x80(r1)
        stw r0, 0x84(r1)
        stw r31, 0x7C(r1)
        stw r30, 0x78(r1)
        stw r29, 0x74(r1)
        stw r28, 0x70(r1)
        mr r31, r3
        bl find_row
        cmpwi r10, 0
        beq d_out
        mr r30, r9
        mr r29, r10
        mr r28, r8
    d_loop:
        lwz r12, 0(r28)
        addi r12, r12, -1
        cmpwi r12, 0
        bgt d_wait
        lwz r11, 0(r30)
        slwi r11, r11, 1
        add r11, r11, r31
        lhz r11, 0x%X(r11)
        lwz r0, 0x1C(r30)
        cmpw r11, r0
        li r12, 0
        bge d_wait
        li r0, 0
        stw r0, 0x20(r1)
        stw r0, 0x24(r1)
        stw r0, 0x28(r1)
        stw r0, 0x2C(r1)
        stw r0, 0x30(r1)
        stw r0, 0x34(r1)
        stw r0, 0x38(r1)
        stw r0, 0x3C(r1)
        stw r0, 0x40(r1)
        stw r0, 0x44(r1)
        stw r0, 0x48(r1)
        stw r0, 0x4C(r1)
        stw r0, 0x50(r1)
        stw r0, 0x54(r1)
        stw r0, 0x58(r1)
        lwz r0, 0(r30)
        stw r0, 0x20(r1)
        lis r0, 0x3F80
        stw r0, 0x28(r1)
        lwz r0, 8(r30)
        stw r0, 0x2C(r1)
        lwz r0, 0xC(r30)
        stw r0, 0x30(r1)
        lwz r0, 0x10(r30)
        stw r0, 0x34(r1)
        lwz r0, 0x14(r30)
        stw r0, 0x38(r1)
        lwz r0, 4(r30)
        stw r0, 0x40(r1)
        mr r3, r31
        addi r4, r1, 0x20
        bl 0x%08X
        lwz r12, 0x18(r30)
    d_wait:
        stw r12, 0(r28)
        addi r30, r30, 0x24
        addi r28, r28, 4
        addi r29, r29, -1
        cmpwi r29, 0
        bne d_loop
    d_out:
        mr r3, r31
        lwz r28, 0x70(r1)
        lwz r29, 0x74(r1)
        lwz r30, 0x78(r1)
        lwz r31, 0x7C(r1)
        lwz r0, 0x84(r1)
        mtlr r0
        addi r1, r1, 0x80
        b 0x%08X""" % (ALIVE, SPAWN, UPDATE_REST))
    return '\n'.join(t)


def data(table):
    """the rows (stage kind, spawns, first spawn's index; -1 ends) and the spawn records (0x24 bytes: kind, placement,
    x, y, z, facing, interval, at most, first delay)"""
    rws, recs = [], []
    for kind, _cat, sp in table:
        rws += [kind, len(sp), len(recs) // 9]
        for x in sp:
            recs += [x['kind'], ENEMIES[x['name']][2], f2w(x['x']), f2w(x['y']), f2w(0.0), f2w(x['facing']),
                     int(x['interval']), int(x['max']), int(x['first'])]
    rws.append(0xFFFFFFFF)
    return rws, recs


def build(read, stages, cave, limit):
    """({address: word}, info) for the registry's stage clones with enemy spawns (none: nothing)"""
    table = rows(stages or [])
    if not table:
        return {}, {'labels': {}}
    check(read)
    n = sum(len(sp) for _k, _c, sp in table)
    if n > 2 * MAX_SPAWNS:
        raise EnemyError('%d enemy spawns: at most %d on a stage' % (n // 2, MAX_SPAWNS))
    a = assemble(table, cave)
    cw = a.words()
    assert cave + 4 * len(cw) <= limit, 'stage enemies part full (%d bytes)' % (4 * len(cw))
    words = {cave + 4 * i: w for i, w in enumerate(cw)}
    L = a.labels
    words[SITE_A] = one(SITE_A, 'b 0x%08X' % L['cave_a'])
    words[SITE_B] = one(SITE_B, 'b 0x%08X' % L['cave_b'])
    words[SITE_C1] = one(SITE_C1, 'b 0x%08X' % L['cave_c1'])
    words[SITE_C2] = one(SITE_C2, 'bl 0x%08X' % L['cave_c2'])
    words[SITE_D1] = one(SITE_D1, 'bl 0x%08X' % L['cave_d'])
    words[SITE_D2] = one(SITE_D2, 'bl 0x%08X' % L['cave_d'])
    return words, {'labels': dict(L), 'stages': [(k, c, len(s)) for k, c, s in table]}


def assemble(table, cave):
    """the part's code and data at cave (labels: the caves, rows, spawns, timers)"""
    rws, recs = data(table)
    a = Asm(cave)
    src = source(table) + '\n    rows:\n' + '\n'.join('        .word 0x%X' % (w & 0xFFFFFFFF) for w in rws)
    src += '\n    spawns:\n' + '\n'.join('        .word 0x%X' % (w & 0xFFFFFFFF) for w in recs)
    src += '\n    timers:\n' + '\n'.join('        .word 0' for _ in range(len(recs) // 9 + 1))
    a.asm(src)
    return a
