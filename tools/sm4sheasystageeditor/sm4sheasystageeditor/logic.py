"""(1.11) Codable hazards: the stage's own logic, "when ... do ..." rules, edited in the Logic tab and run in game by
Sm4shCloneTool 2.10's stage logic interpreter (its stage_logic_asm.py; the internals notes, "Codable hazards (1.11)").

The rules live in the stage's collision file, as general points `_tag_LGCnnnn[_text]` one after another (the program:
x the instruction, op x 1000 + its variant; y, z its values; the text a rule's name, a variable's name or a part's
name). The lvd file is the truth: the editor reads the rules back from those points (`read`) and writes them whole on
every change (`write`), so undo / redo, saving, the project and the build need nothing more. Why there: the game keeps
a stage's lvd files loaded for the whole match, the clone tool's setup already walks their points (2.6 - 2.9), each
element has 0x18 bytes of state the game doesn't use (+0x28..+0x3F: the interpreter's), and a clone's collision file is
written by every route the editor builds with (SD, Aroma, Cemu); a file of its own would need a loader in the game.

The data the editor edits (plain JSON, `read` / `write`):
  {'variables': [{'n': 1, 'name': 'Count', 'value': 0.0}], 'timers': [{'n': 1, 'name': 'Door', 'start': 0.0}],
   'rules': [{'name': 'Open', 'mode': 'becomes' | 'while' | 'once', 'conditions': [{'kind', 'variant', 'not', 'a', 'b'}],
              'actions': [{'kind', 'variant', 'a', 'b', 'part'}]}]}
a: the condition's / action's number or reference (an area number, a hazard code, a variable, seconds...), b its value,
part a part's or link's name. Animations are named by part (the editor gives their `_tag_ANM` points the numbers).
"""
import copy
import re

from . import _paths  # noqa: F401
from . import gimmicks as GM
from sm4shclonetool import stage_logic_asm as LG  # noqa: E402

VERSION = 1
MODES = ('becomes', 'while', 'once')
MODE_TITLES = {'becomes': 'each time it becomes true', 'while': 'every frame while true', 'once': 'once a match'}
MODE_CODES = {'becomes': 0, 'while': 1, 'once': 2}
COMPARE = [(0, '='), (1, '!='), (2, '<'), (3, '<='), (4, '>'), (5, '>=')]
# kind: (op, [(variant, title)], [(field, title, type)]); types: seconds, area, platform, hazard, anim, var, timer,
# percent, number, part
CONDITIONS = {
    'time': (10, [(0, 'the match time is at least'), (1, 'every')], [('a', 'seconds', 'seconds')]),
    'timer': (11, [(0, 'reached 0'), (1, 'is running')], [('a', 'timer', 'timer')]),
    'area': (12, [(0, 'a fighter is in'), (1, 'an item is in'), (2, 'anything is in')], [('a', 'area', 'area')]),
    'platform': (13, [(0, 'a fighter lands on')], [('a', 'platform', 'platform')]),
    'hazard': (14, [(0, 'is set off / broken')], [('a', 'hazard', 'hazard_trig')]),
    'animation': (15, [(0, 'ended'), (1, 'is playing')], [('a', 'animation', 'anim')]),
    'variable': (16, COMPARE, [('a', 'variable', 'var'), ('b', 'value', 'number')]),
    'random': (17, [(0, 'chance (battle random numbers)')], [('a', 'percent', 'percent')]),
    'match': (18, [(0, 'sudden death')], []),
}
ACTIONS = {
    'animation': (30, [(0, 'start'), (1, 'stop'), (2, 'restart')], [('a', 'animation', 'anim')]),
    'part': (31, [(0, 'hide'), (1, 'show'), (2, 'collision off'), (3, 'collision on'), (4, 'remove (both off)'),
                  (5, 'bring back (both on)')], [('part', 'part', 'part')]),
    'hazard': (32, [(0, 'turn off'), (1, 'turn on')], [('a', 'hazard', 'hazard_onoff')]),
    'hazard value': (33, [(0, 'speed / strength'), (1, 'direction / angle'), (2, 'damage'), (3, 'spring power')],
                     [('a', 'hazard', 'hazard_value'), ('b', 'value', 'number')]),
    'variable': (34, [(0, 'set to'), (1, 'add'), (2, 'random below')], [('a', 'variable', 'var'),
                                                                       ('b', 'value', 'number')]),
    'timer': (35, [(0, 'start (seconds)'), (1, 'stop')], [('a', 'timer', 'timer'), ('b', 'seconds', 'seconds')]),
    'trigger': (36, [(0, 'set off')], [('a', 'trigger code', 'hazard_trig4')]),
}
COND_TITLES = {'time': 'Time', 'timer': 'Timer', 'area': 'Area', 'platform': 'Platform', 'hazard': 'Hazard',
               'animation': 'Animation', 'variable': 'Variable', 'random': 'Random', 'match': 'Match'}
ACTION_TITLES = {'animation': 'Animation', 'part': 'Part', 'hazard': 'Hazard on / off',
                 'hazard value': 'Hazard value', 'variable': 'Variable', 'timer': 'Timer', 'trigger': 'Set off'}
OP_COND = {v[0]: k for k, v in CONDITIONS.items()}
OP_ACT = {v[0]: k for k, v in ACTIONS.items()}
# hazard codes (kind x 10000 + number): the tags each kind is
HAZARD_KINDS = {k: v[0] for k, v in LG.HAZARD_KINDS.items()}
HAZARD_TITLES = {1: 'falling platform', 2: 'breaking platform', 3: 'damage shapes taking hits', 4: 'animation',
                 5: 'conveyor', 6: 'wind', 7: 'hurting damage shapes', 8: 'spring', 9: 'water'}
TRIG_KINDS = (1, 2, 3)
ONOFF_KINDS = (5, 6, 7, 8, 9)
VALUE_KINDS = {5: (0, 1), 6: (0, 1), 7: (2,), 8: (3,)}
LOGIC_EVENT = 7                    # an animation's start event: "started by the logic" (keyframes.EVENTS 'logic')
MAX_POINTS = LG.MAX_INSTR
NAME_MAX = 40


class LogicError(Exception):
    pass


def empty():
    return {'variables': [], 'timers': [], 'rules': []}


def _clean(s):
    s = re.sub(r'[^A-Za-z0-9 _\-.]', '', str(s or '')).strip()
    return s[:NAME_MAX]


# ---------------------------------------------------------------- the stage's things a rule can name
def hazards(lv):
    """{code: title} of the stage's hazards a rule can name (kind x 10000 + number)"""
    out = {}
    by_tag = {t: k for k, t in HAZARD_KINDS.items()}
    for e in list(lv.shapes) + list(lv.points):
        t = GM.tag_code(e)
        if not t or t[0] not in by_tag:
            continue
        k = by_tag[t[0]]
        if k == 4:
            continue
        if k in (1, 2, 5, 6, 8, 9) and e not in lv.shapes:
            continue
        if k in (3, 7) and (e not in lv.points or not GM.hazard_name(e)):
            continue
        code = k * 10000 + int(t[1])
        nm = GM.hazard_name(e)
        out[code] = '%s %d%s' % (HAZARD_TITLES[k], int(t[1]), ' (%s)' % nm if nm else '')
    return dict(sorted(out.items()))


def numbered(lv, code, lst='shapes'):
    """{n: name} of the stage's `_tag_<code>nnnn` elements"""
    out = {}
    for e in getattr(lv, lst):
        t = GM.tag_code(e)
        if t and t[0] == code:
            out[int(t[1])] = GM.hazard_name(e) or ''
    return dict(sorted(out.items()))


def areas(lv):
    return numbered(lv, 'ARE', 'shapes')


def platforms(lv):
    return numbered(lv, 'STP', 'points')


def animations(doc):
    """the parts whose animation a rule can start / stop: the animated ones (dyr_ folders, keyed parts)"""
    out = []
    for n, p in doc.parts.items():
        if p.keyed or n.startswith('dyr_') or any(a.lower().endswith('.omo') for a in p.anims):
            out.append(n)
    return out


def part_names(doc):
    """parts and links (collisions bound to a link) a part action can name"""
    out = list(doc.parts)
    for ln in sorted(GM.link_names(doc.lvd)):
        if ln not in out:
            out.append(ln)
    return out


# ---------------------------------------------------------------- read / write (the stage's collision file)
def program_points(lv):
    """[(index in lv.points, number, point)] of the `_tag_LGC` points, by number"""
    out = []
    for i, p in enumerate(lv.points):
        t = GM.tag_code(p)
        if t and t[0] == 'LGC':
            out.append((i, int(t[1]), p))
    return sorted(out, key=lambda x: x[1])


def anim_numbers(doc):
    """{part name: its `_tag_ANM` number} (the keyed parts' own, then the ones the logic gave)"""
    out = {}
    for p in doc.lvd.points:
        t = GM.tag_code(p)
        if t and t[0] == 'ANM' and GM.hazard_name(p):
            out[GM.hazard_name(p)] = int(t[1])
    for n, p in doc.parts.items():
        if p.keyed and p.keys.get('number'):
            out[n] = p.keys['number']
    return out


def read(doc):
    """the logic the stage's collision file holds (empty() without one); raises LogicError for points the editor
    can't read as a program"""
    pts = program_points(doc.lvd)
    if not pts:
        return empty()
    nums = [n for _i, n, _p in pts]
    if nums != list(range(1, len(nums) + 1)):
        raise LogicError('the logic\'s points are not numbered 1..%d' % len(nums))
    head = pts[0][2]
    if int(head.x) != 1 or int(head.y) != len(pts):
        raise LogicError('the logic\'s header says %d points, the file has %d' % (int(head.y), len(pts)))
    anims = {v: k for k, v in anim_numbers(doc).items()}
    out = empty()
    rule = None
    for _i, n, p in pts[1:]:
        code = int(round(p.x))
        op, sub = divmod(code, 1000)
        text = GM.hazard_name(p)
        y, z = float(p.y), float(p.z)
        if op == 1:
            rule = {'name': text, 'mode': MODES[sub] if sub < 3 else 'becomes', 'conditions': [], 'actions': []}
            out['rules'].append(rule)
        elif op == 2:
            out['variables'].append({'n': int(y), 'name': text, 'value': z})
        elif op == 3:
            out['timers'].append({'n': int(y), 'name': text, 'start': z})
        elif op in OP_COND and rule is not None:
            neg = sub >= LG.NOT
            c = {'kind': OP_COND[op], 'variant': sub - LG.NOT if neg else sub, 'not': neg, 'a': y, 'b': z}
            if c['kind'] == 'animation':
                c['a'] = anims.get(int(y), 'animation %d' % int(y))
            out['rules'][-1]['conditions'].append(c)
        elif op in OP_ACT and rule is not None:
            a = {'kind': OP_ACT[op], 'variant': sub, 'a': y, 'b': z, 'part': text}
            if a['kind'] == 'animation':
                a['a'] = anims.get(int(y), 'animation %d' % int(y))
            out['rules'][-1]['actions'].append(a)
        else:
            raise LogicError('point %d: instruction %d isn\'t one the editor knows' % (n, code))
    return out


def referenced_anims(logic):
    """the parts whose animation the rules name"""
    out = []
    for r in logic.get('rules', []):
        for x in r.get('conditions', []) + r.get('actions', []):
            if x.get('kind') == 'animation' and isinstance(x.get('a'), str) and x['a'] not in out:
                out.append(x['a'])
    return out


def compile_points(logic, anim_num):
    """[(subname, x, y, z)] of the program (header, variables, timers, rules); anim_num {part: number}"""
    instrs = []
    for v in logic.get('variables', []):
        instrs.append((2, 0, int(v['n']), float(v.get('value', 0.0)), _clean(v.get('name'))))
    for t in logic.get('timers', []):
        instrs.append((3, 0, int(t['n']), float(t.get('start', 0.0)), _clean(t.get('name'))))
    for r in logic.get('rules', []):
        instrs.append((1, MODE_CODES.get(r.get('mode'), 0), 0, 0.0, _clean(r.get('name'))))
        for c in r.get('conditions', []):
            op = CONDITIONS[c['kind']][0]
            sub = int(c.get('variant', 0)) + (LG.NOT if c.get('not') else 0)
            a = c.get('a', 0)
            if c['kind'] == 'animation':
                a = anim_num.get(a, 0)
            instrs.append((op, sub, float(a or 0), float(c.get('b', 0) or 0), ''))
        for x in r.get('actions', []):
            op = ACTIONS[x['kind']][0]
            a = x.get('a', 0)
            if x['kind'] == 'animation':
                a = anim_num.get(a, 0)
            instrs.append((op, int(x.get('variant', 0)), float(a or 0) if x['kind'] != 'part' else 0.0,
                           float(x.get('b', 0) or 0), _clean(x.get('part')) if x['kind'] == 'part' else ''))
    if not logic.get('rules') and not logic.get('variables') and not logic.get('timers'):
        return []
    return LG.encode(instrs)


def write(doc, logic):
    """the rules into the stage's collision file: its `_tag_LGC` points replaced (appended together, at the end of its
    general points: the interpreter walks them as one array); the animations they name get a `_tag_ANM` point
    (numbered) when they have none. The scene tree is told of the points that went"""
    lv = doc.lvd
    for i, _n, _p in sorted(program_points(lv), key=lambda x: -x[0]):
        lv.points.pop(i)
        doc.scene.shifted('gpt', i)
    refs = referenced_anims(logic)
    for i in reversed(range(len(lv.points))):        # the points an earlier write gave a part no rule names now
        p = lv.points[i]
        t = GM.tag_code(p)
        nm = GM.hazard_name(p)
        if t and t[0] == 'ANM' and nm in doc.parts and not doc.parts[nm].keyed and nm not in refs and \
                (float(p.x), float(p.y), float(p.z)) == (0.0, 0.0, 0.0):
            lv.points.pop(i)
            doc.scene.shifted('gpt', i)
    nums = anim_numbers(doc)
    used = set(nums.values())
    for name in refs:
        if name in nums or name not in doc.parts:
            continue
        k = 1
        while k in used:
            k += 1
        used.add(k)
        nums[name] = k
        lv.points.append(GM.new_point('_tag_ANM%04d_%s' % (k, name), 0.0, 0.0, 0.0, code='ANM', n=k))
    pts = compile_points(logic, nums)
    if len(pts) > MAX_POINTS:
        raise LogicError('the logic needs %d points: the interpreter takes %d (fewer rules, conditions or actions)'
                         % (len(pts), MAX_POINTS))
    for k, (sub, x, y, z) in enumerate(pts):
        lv.points.append(GM.new_point(sub, x, y, z, code='LGC', n=k + 1))
    return len(pts)


# ---------------------------------------------------------------- the checks
def check(doc, logic, Issue):
    """[Issue] of the rules: references the stage hasn't, what the interpreter refuses"""
    out = []
    lv = doc.lvd
    if not logic.get('rules'):
        return out
    hz, ar, pl = hazards(lv), areas(lv), platforms(lv)
    anims = set(animations(doc))
    parts = set(part_names(doc))
    vars_ = {int(v['n']) for v in logic.get('variables', [])}
    tims = {int(t['n']) for t in logic.get('timers', [])}
    n = len(compile_points(logic, anim_numbers(doc)))
    if n > MAX_POINTS:
        out.append(Issue('error', 'The logic needs %d points: the game\'s interpreter takes %d' % (n, MAX_POINTS),
                         ('logic', 0)))
    for v in logic.get('variables', []):
        if not 1 <= int(v['n']) <= LG.MAX_VARS:
            out.append(Issue('error', 'Variable %d: variables are numbered 1 to %d' % (v['n'], LG.MAX_VARS),
                             ('logic', 0)))
    for t in logic.get('timers', []):
        if not 1 <= int(t['n']) <= LG.MAX_TIMERS:
            out.append(Issue('error', 'Timer %d: timers are numbered 1 to %d' % (t['n'], LG.MAX_TIMERS), ('logic', 0)))
    for ri, r in enumerate(logic['rules']):
        who = 'Rule %d (%s)' % (ri + 1, r.get('name') or 'no name')

        def bad(msg, sev='warning'):
            out.append(Issue(sev, '%s: %s (it is switched off in game)' % (who, msg) if sev == 'warning' else
                             '%s: %s' % (who, msg), ('logic', ri)))
        if not r.get('actions'):
            bad('no action: it does nothing', 'info')
        for x in r.get('conditions', []) + r.get('actions', []):
            k, a = x['kind'], x.get('a')
            fields = (CONDITIONS if x in r.get('conditions', []) else ACTIONS)[k][2]
            types = [t for _f, _t, t in fields]
            ia = int(a) if isinstance(a, (int, float)) else 0
            if 'area' in types and ia not in ar:
                bad('area %d isn\'t on the stage (Stage > Add gimmick > Animation triggers > Trigger area)' % ia)
            if 'platform' in types and ia not in pl:
                bad('platform %d isn\'t on the stage (a trigger platform)' % ia)
            if 'anim' in types and a not in anims:
                bad('%s has no animation' % a)
            if 'var' in types and ia not in vars_:
                bad('variable %d isn\'t declared' % ia)
            if 'timer' in types and ia not in tims:
                bad('timer %d isn\'t declared' % ia)
            if 'part' in types and (x.get('part') or '') not in parts:
                bad('no part or link named %r' % (x.get('part') or ''))
            if 'percent' in types and not 0 <= ia <= 100:
                bad('a chance of %d %%: 0 to 100' % ia)
            if 'seconds' in types and k == 'time' and x.get('variant') == 1 and float(a or 0) <= 0:
                bad('every %g seconds: more than 0' % float(a or 0))
            if types and types[0].startswith('hazard'):
                kind = ia // 10000
                ok_kinds = {'hazard_trig': TRIG_KINDS, 'hazard_onoff': ONOFF_KINDS, 'hazard_value': tuple(VALUE_KINDS),
                            'hazard_trig4': TRIG_KINDS + (4,)}[types[0]]
                if kind not in ok_kinds:
                    bad('code %d isn\'t a hazard this takes (%s)' % (ia, ', '.join(HAZARD_TITLES[q] for q in ok_kinds)))
                elif kind == 4:
                    if (ia % 10000) not in set(anim_numbers(doc).values()):
                        bad('trigger %d: no animation %d' % (ia, ia % 10000))
                elif ia not in hz:
                    bad('%s %d isn\'t on the stage' % (HAZARD_TITLES[kind], ia % 10000))
                elif types[0] == 'hazard_value' and x.get('variant') not in VALUE_KINDS[kind]:
                    bad('a %s has no %s' % (HAZARD_TITLES[kind], dict(ACTIONS['hazard value'][1])[x.get('variant')]))
    return out


# ---------------------------------------------------------------- presets
PRESETS = [
    ('falling', 'A platform that falls every 10 seconds',
     'Sets off falling platform 1 every 10 seconds (it falls at once, then comes back after its return time).'),
    ('lava', 'A lava floor that switches on when someone enters an area',
     'Hurting damage shapes 1 are off (and their part hidden) from the start; a fighter in trigger area 1 turns them '
     'on and shows the part.'),
    ('switch', 'A switch: stand in an area 2 seconds to play an animation 3 seconds',
     'Counts the frames a fighter stands in trigger area 1; at 2 seconds the first animated part restarts, plays 3 '
     'seconds and stops.'),
]


def preset(key, doc):
    """(rules to add, variables, timers, what the stage still needs: [str]) of a preset, on the stage's own hazards"""
    lv = doc.lvd
    hz = hazards(lv)
    need = []
    if key == 'falling':
        fal = [c for c in hz if c // 10000 == 1]
        if not fal:
            need.append('a falling platform (Stage > Add gimmick > Hazards > Falling platform)')
        code = fal[0] if fal else 10001
        rules = [{'name': 'Falls every 10 s', 'mode': 'becomes',
                  'conditions': [{'kind': 'time', 'variant': 1, 'not': False, 'a': 10.0, 'b': 0.0}],
                  'actions': [{'kind': 'trigger', 'variant': 0, 'a': float(code), 'b': 0.0, 'part': ''}]}]
        return rules, [], [], need
    if key == 'lava':
        hrt = [c for c in hz if c // 10000 == 7]
        if not hrt:
            need.append('hurting damage shapes (select a Damager damage shape, then Stage > Add gimmick > Hazards > '
                        'Selected damage shape works in game)')
        ar = areas(lv)
        if not ar:
            need.append('a trigger area (made for you at the view\'s middle)')
        code = hrt[0] if hrt else 70001
        part = ''
        for p in lv.points:
            t = GM.tag_code(p)
            if t and t[0] == 'HRT' and 70000 + int(t[1]) == code:
                part = GM.hazard_name(p)
        area = next(iter(ar), 1)
        off = [{'kind': 'hazard', 'variant': 0, 'a': float(code), 'b': 0.0, 'part': ''}]
        on = [{'kind': 'hazard', 'variant': 1, 'a': float(code), 'b': 0.0, 'part': ''}]
        if part:
            off.append({'kind': 'part', 'variant': 0, 'a': 0.0, 'b': 0.0, 'part': part})
            on.append({'kind': 'part', 'variant': 1, 'a': 0.0, 'b': 0.0, 'part': part})
        rules = [{'name': 'Lava off at the start', 'mode': 'once',
                  'conditions': [{'kind': 'time', 'variant': 0, 'not': False, 'a': 0.0, 'b': 0.0}], 'actions': off},
                 {'name': 'Lava on when someone enters', 'mode': 'becomes',
                  'conditions': [{'kind': 'area', 'variant': 0, 'not': False, 'a': float(area), 'b': 0.0}],
                  'actions': on}]
        return rules, [], [], need
    if key == 'switch':
        an = animations(doc)
        if not an:
            need.append('an animated part (a dyr_ part, or Animate with keys)')
        if not areas(lv):
            need.append('a trigger area (made for you at the view\'s middle)')
        part = an[0] if an else ''
        area = next(iter(areas(lv)), 1)
        rules = [{'name': 'Count while someone stands', 'mode': 'while',
                  'conditions': [{'kind': 'area', 'variant': 0, 'not': False, 'a': float(area), 'b': 0.0}],
                  'actions': [{'kind': 'variable', 'variant': 1, 'a': 1.0, 'b': 1.0, 'part': ''}]},
                 {'name': 'Open', 'mode': 'becomes',
                  'conditions': [{'kind': 'variable', 'variant': 5, 'not': False, 'a': 1.0, 'b': 120.0}],
                  'actions': [{'kind': 'timer', 'variant': 0, 'a': 1.0, 'b': 3.0, 'part': ''},
                              {'kind': 'animation', 'variant': 2, 'a': part, 'b': 0.0, 'part': ''},
                              {'kind': 'variable', 'variant': 0, 'a': 1.0, 'b': 0.0, 'part': ''}]},
                 {'name': 'Close', 'mode': 'becomes',
                  'conditions': [{'kind': 'timer', 'variant': 0, 'not': False, 'a': 1.0, 'b': 0.0}],
                  'actions': [{'kind': 'animation', 'variant': 1, 'a': part, 'b': 0.0, 'part': ''}]}]
        return rules, [{'n': 1, 'name': 'Stood', 'value': 0.0}], [{'n': 1, 'name': 'Open', 'start': 0.0}], need
    raise LogicError('no preset %r' % key)


def merge(logic, rules, variables, timers):
    """the preset's rules added; its variables / timers renumbered past the ones there"""
    out = copy.deepcopy(logic)
    vmap, tmap = {}, {}
    for v in variables:
        n = 1
        while any(int(x['n']) == n for x in out['variables']):
            n += 1
        vmap[v['n']] = n
        out['variables'].append(dict(v, n=n))
    for t in timers:
        n = 1
        while any(int(x['n']) == n for x in out['timers']):
            n += 1
        tmap[t['n']] = n
        out['timers'].append(dict(t, n=n))
    for r in copy.deepcopy(rules):
        for x in r['conditions'] + r['actions']:
            if x['kind'] == 'variable':
                x['a'] = float(vmap.get(int(x['a']), int(x['a'])))
            if x['kind'] == 'timer':
                x['a'] = float(tmap.get(int(x['a']), int(x['a'])))
        out['rules'].append(r)
    return out


# ---------------------------------------------------------------- describing a rule
def describe(doc, x, cond=True):
    """a line for a condition / an action"""
    k = x['kind']
    spec = (CONDITIONS if cond else ACTIONS)[k]
    vt = dict(spec[1]).get(x.get('variant', 0), '?')
    a = x.get('a')
    if k == 'time':
        s = '%s %g s' % (vt, float(a or 0))
    elif k in ('timer',) and cond:
        s = 'timer %d %s' % (int(a or 0), vt)
    elif k == 'area':
        s = '%s area %d' % (vt, int(a or 0))
    elif k == 'platform':
        s = '%s platform %d' % (vt, int(a or 0))
    elif k == 'hazard' and cond:
        s = 'hazard %d %s' % (int(a or 0), vt)
    elif k == 'animation':
        s = ('animation of %s %s' if cond else '%s the animation of %s') % ((a, vt) if cond else (vt, a))
    elif k == 'variable' and cond:
        s = 'variable %d %s %g' % (int(a or 0), vt, float(x.get('b') or 0))
    elif k == 'random':
        s = '%g %% chance' % float(a or 0)
    elif k == 'match':
        s = vt
    elif k == 'part':
        s = '%s %s' % (vt, x.get('part') or '?')
    elif k == 'hazard':
        s = '%s hazard %d' % (vt, int(a or 0))
    elif k == 'hazard value':
        s = 'hazard %d: %s %g' % (int(a or 0), vt, float(x.get('b') or 0))
    elif k == 'variable':
        s = 'variable %d: %s %g' % (int(a or 0), vt, float(x.get('b') or 0))
    elif k == 'timer':
        s = 'timer %d: %s' % (int(a or 0), vt) + (' %g s' % float(x.get('b') or 0) if x.get('variant') == 0 else '')
    elif k == 'trigger':
        s = 'set off %d' % int(a or 0)
    else:
        s = k
    return ('not ' if cond and x.get('not') else '') + s


# ---------------------------------------------------------------- the editor's preview (what it can simulate)
PREVIEW_SEED = (0x12345678, 0x9ABCDEF0, 0x0F1E2D3C, 0x4B5A6978)


def _xorshift(s, n):
    x, y, z, w = s
    t = (x ^ (x << 11)) & 0xFFFFFFFF
    w2 = (w ^ (w >> 19) ^ t ^ (t >> 8)) & 0xFFFFFFFF
    return (y, z, w, w2), (w2 % n if n > 0 else 0)


class Sim:
    """the rules frame by frame as the interpreter runs them, with what the editor can see: the time, timers,
    variables, random numbers (a fixed seed: the game's are the battle's), animations' ends; areas, platforms,
    hazards and the match's state are false (no fighter in the preview). Per frame: the parts hidden, the links whose
    collision is off, each logic-driven part's clock (playing, frame)"""

    def __init__(self, doc, logic):
        from . import events as EV
        self.doc, self.logic = doc, logic
        self.frames = [None]
        self.sched = EV.schedule(doc)
        self.var = {int(v['n']): float(v.get('value', 0.0)) for v in logic.get('variables', [])}
        self.tmr = {int(t['n']): [float(t.get('start', 0.0)) * 60.0, float(t.get('start', 0.0)) > 0, False]
                    for t in logic.get('timers', [])}
        self.rng = PREVIEW_SEED
        self.prev = {}
        self.done = set()
        self.hidden, self.coll_off = set(), set()
        self.clock = {}                  # part -> [playing, pos at t0, t0]
        for name in referenced_anims(logic):
            p = doc.parts.get(name)
            if p is None:
                continue
            if p.keyed:
                from . import keyframes as KF
                st = KF.start(p.keys)['event']
                s = self.sched.get(name)
                if st == 'logic' or s is None:
                    self.clock[name] = [False, 0.0, 0]
                else:
                    self.clock[name] = [True, 0.0, s]
            else:
                self.clock[name] = [True, 0.0, 0]
        self.t = 0.0

    def _len(self, name):
        p = self.doc.parts.get(name)
        if p is not None and p.keyed:
            return int(p.keys.get('length', 0)) if p.keys.get('mode') == 'once' else None
        return None

    def _pos(self, name, f):
        c = self.clock[name]
        pos = c[1] + (f - c[2] if c[0] and f >= c[2] else 0)
        ln = self._len(name)
        return min(pos, ln) if ln is not None else pos

    def _cond(self, c, f):
        k, a = c['kind'], c.get('a')
        if k == 'time':
            if c.get('variant') == 1:
                per = float(a or 0) * 60.0
                return per > 0 and int(self.t // per) != int((self.t - 1.0) // per)
            return self.t >= float(a or 0) * 60.0
        if k == 'timer':
            t = self.tmr.get(int(a or 0))
            return bool(t and (t[2] if c.get('variant') == 0 else t[1]))
        if k == 'animation':
            if a not in self.clock:
                return False
            ln = self._len(a)
            ended = ln is not None and self._pos(a, f) >= ln
            return ended if c.get('variant') == 0 else (self.clock[a][0] and not ended)
        if k == 'variable':
            v, b = self.var.get(int(a or 0), 0.0), float(c.get('b') or 0)
            return {0: v == b, 1: v != b, 2: v < b, 3: v <= b, 4: v > b, 5: v >= b}[c.get('variant', 0)]
        if k == 'random':
            self.rng, r = _xorshift(self.rng, 100)
            return r < int(a or 0)
        return False

    def _act(self, x, f):
        k, a, v = x['kind'], x.get('a'), x.get('variant', 0)
        if k == 'animation' and a in self.clock:
            pos = self._pos(a, f)
            if v == 1:
                self.clock[a] = [False, pos, f]
            elif v == 2:
                self.clock[a] = [True, 0.0, f]
            else:
                self.clock[a] = [True, pos, f]
        elif k == 'part':
            nm = x.get('part') or ''
            if v in (0, 4):
                self.hidden.add(nm)
            if v in (1, 5):
                self.hidden.discard(nm)
            if v in (2, 4):
                self.coll_off.add(nm)
            if v in (3, 5):
                self.coll_off.discard(nm)
        elif k == 'variable':
            n = int(a or 0)
            if v == 0:
                self.var[n] = float(x.get('b') or 0)
            elif v == 1:
                self.var[n] = self.var.get(n, 0.0) + float(x.get('b') or 0)
            else:
                self.rng, r = _xorshift(self.rng, int(x.get('b') or 0))
                self.var[n] = float(r)
        elif k == 'timer':
            t = self.tmr.get(int(a or 0))
            if t is not None:
                t[2] = False
                t[1] = v == 0
                if v == 0:
                    t[0] = float(x.get('b') or 0) * 60.0

    def step(self):
        f = len(self.frames)
        self.t += 1.0
        for t in self.tmr.values():
            t[2] = False
            if t[1]:
                t[0] -= 1.0
                if t[0] <= 0:
                    t[0], t[1], t[2] = 0.0, False, True
        for ri, r in enumerate(self.logic.get('rules', [])):
            level = True
            for c in r.get('conditions', []):
                if not level:
                    break
                level = self._cond(c, f) != bool(c.get('not'))
            prev = self.prev.get(ri, False)
            self.prev[ri] = level
            mode = r.get('mode', 'becomes')
            fire = level and (mode == 'while' or (mode == 'becomes' and not prev) or
                              (mode == 'once' and ri not in self.done))
            if fire and mode == 'once':
                self.done.add(ri)
            if fire:
                for x in r.get('actions', []):
                    self._act(x, f)
        self.frames.append({'hidden': set(self.hidden), 'coll_off': set(self.coll_off),
                            'clock': {n: (c[0], self._pos(n, f)) for n, c in self.clock.items()},
                            'var': dict(self.var)})

    def at(self, frame):
        frame = max(0, min(int(frame), 60 * 60 * 10))
        while len(self.frames) <= frame:
            self.step()
        if frame == 0:
            return {'hidden': set(), 'coll_off': set(),
                    'clock': {n: (c[0] and c[2] <= 0, 0.0) for n, c in self.clock.items()}, 'var': {}}
        return self.frames[frame]


def sim(doc):
    """the doc's Sim, kept while its logic is the same (None without rules)"""
    pts = program_points(doc.lvd)
    if not pts:
        return None
    key = tuple((p.subname, p.x, p.y, p.z) for _i, _n, p in pts) + tuple(sorted(anim_numbers(doc).items()))
    s = getattr(doc, '_logic_sim', None)
    if s is not None and s[0] == key:
        return s[1]
    try:
        lg = read(doc)
    except LogicError:
        return None
    if not lg['rules']:
        return None
    obj = Sim(doc, lg)
    doc._logic_sim = (key, obj)
    return obj
