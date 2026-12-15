#!/usr/bin/env python3
"""The Moveset Mapper's auto-map (tools/MovesetMapper Core/AutoMap.cs; docs/moveset-mapper.md "Auto-mapping rules"):
which source clip suits which Smash 4 slot, from a rules file (tools/MovesetMapper/rules/*.json) and what the clips' rate
data (a converter's sidecar ANIM.json "rate_sets") says. The same arithmetic as the Mapper (the tests compare the two).

  python3 tools/moveset_automap.py FOLDER [--rules RULES.json] [--base FIGHTER] [--slots A,B,...] [--set ID] [--json]

FOLDER: the source clips (one clip a .fbx file, its sidecar FILE.json next to it; ANIM@SKELETON.fbx companions are left
out). The rules: --rules (an override file on top of the one it extends), else the best of tools/MovesetMapper/rules/ for
the clips' names, with the override files that fit them on top. --set: one of the slot sets the rules make (a stance's
own moves, e.g. stand_on; default the main set). The slots: the base fighter's
motion slots (--base FIGHTER: its motion folders), --slots script names (folder body), else SMASH_SLOTS. Prints one line a
slot: the slot, the clip(s) or "(keep the base)", the level and confidence, the reason.

Library use: load_rules(path), load_resolved(path), clip_facts(...), folder_facts(folder, rules), suggest(rules, facts,
slots, set_id=None) -> [suggestion dicts], best_rules(rules_list, names), rules_for(rules_list, names), set_ids(rules).
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import moveset_mapper as mm  # noqa: E402

RULES_FORMAT = 'moveset-mapper-rules'
RULES_DIR = os.path.join(HERE, 'MovesetMapper', 'rules')

# the plain-words names of the common scripts (Core/SlotGroups.cs Friendly; the tests keep the two the same)
FRIENDLY = {
    'Wait1': 'idle', 'Wait2': 'idle 2', 'Wait3': 'idle 3', 'WaitItem': 'idle holding an item',
    'Attack11': 'jab 1', 'Attack12': 'jab 2', 'Attack13': 'jab 3', 'Attack100': 'rapid jab',
    'Attack100Start': 'rapid jab start', 'Attack100End': 'rapid jab end', 'AttackDash': 'dash attack',
    'AttackS3S': 'forward tilt', 'AttackS3Hi': 'forward tilt (up)', 'AttackS3Lw': 'forward tilt (down)',
    'AttackHi3': 'up tilt', 'AttackLw3': 'down tilt',
    'AttackS4S': 'forward smash', 'AttackS4Hi': 'forward smash (up)', 'AttackS4Lw': 'forward smash (down)',
    'AttackS4Charge': 'forward smash charge', 'AttackHi4': 'up smash', 'AttackHi4Charge': 'up smash charge',
    'AttackLw4': 'down smash', 'AttackLw4Charge': 'down smash charge',
    'AttackAirN': 'neutral air', 'AttackAirF': 'forward air', 'AttackAirB': 'back air',
    'AttackAirHi': 'up air', 'AttackAirLw': 'down air',
    'LandingAirN': 'neutral air landing', 'LandingAirF': 'forward air landing', 'LandingAirB': 'back air landing',
    'LandingAirHi': 'up air landing', 'LandingAirLw': 'down air landing',
    'Final': 'Final Smash', 'FinalAir': 'Final Smash (air)',
    'Catch': 'grab', 'CatchDash': 'dash grab', 'CatchTurn': 'pivot grab', 'CatchWait': 'holding',
    'CatchAttack': 'pummel', 'CatchCut': 'grab release',
    'ThrowF': 'forward throw', 'ThrowB': 'back throw', 'ThrowHi': 'up throw', 'ThrowLw': 'down throw',
    'AppealHi': 'up taunt', 'AppealS': 'side taunt', 'AppealLw': 'down taunt',
    'Entry': 'entrance', 'Win1': 'victory 1', 'Win2': 'victory 2', 'Win3': 'victory 3',
    'Win1Wait': 'victory 1 (held)', 'Win2Wait': 'victory 2 (held)', 'Win3Wait': 'victory 3 (held)',
    'Lose': 'clapping (lost)',
    'WalkSlow': 'walk (slow)', 'WalkMiddle': 'walk', 'WalkFast': 'walk (fast)', 'Turn': 'turn around',
    'Dash': 'initial dash', 'Run': 'run', 'RunBrakeL': 'run stop', 'RunBrakeR': 'run stop',
    'TurnRun': 'run turn', 'JumpSquat': 'jump squat', 'JumpF': 'jump', 'JumpB': 'jump (backward)',
    'JumpAerialF': 'double jump', 'JumpAerialB': 'double jump (backward)', 'Fall': 'fall',
    'FallSpecial': 'helpless fall', 'LandingLight': 'landing', 'LandingHeavy': 'landing (heavy)',
    'LandingFallSpecial': 'helpless landing', 'Squat': 'crouch', 'SquatWait': 'crouching', 'SquatRv': 'stand up',
    'Guard': 'shield', 'GuardOn': 'shield up', 'GuardOff': 'shield down', 'GuardDamage': 'shield hit',
    'EscapeF': 'roll forward', 'EscapeB': 'roll back', 'EscapeN': 'spot dodge', 'EscapeAir': 'air dodge',
    'CliffCatch': 'ledge grab', 'CliffWait': 'on the ledge', 'CliffAttackQuick': 'ledge attack',
    'CliffClimbQuick': 'ledge climb', 'CliffEscapeQuick': 'ledge roll', 'CliffJumpQuick1': 'ledge jump',
    'Ottotto': 'teeter', 'OttottoWait': 'teetering', 'Pass': 'drop through',
    'DamageHi1': 'hurt (high)', 'DamageN1': 'hurt', 'DamageLw1': 'hurt (low)', 'DamageAir1': 'hurt (air)',
    'DamageFlyHi': 'launched (up)', 'DamageFlyN': 'launched', 'DamageFlyLw': 'launched (down)',
    'DamageFlyRoll': 'launched (tumbling)', 'DownAttackU': 'getup attack (face up)', 'DownAttackD': 'getup attack (face down)',
    'DownStandU': 'getup (face up)', 'DownStandD': 'getup (face down)', 'Passive': 'tech',
    'FuraFura': 'dizzy', 'FuraSleepLoop': 'asleep', 'Swim': 'swimming',
    'DamageHi2': 'hurt (high, 2)',
    'DamageHi3': 'hurt (high, 3)',
    'DamageN2': 'hurt 2',
    'DamageN3': 'hurt 3',
    'DamageLw2': 'hurt (low, 2)',
    'DamageLw3': 'hurt (low, 3)',
    'DamageAir2': 'hurt (air, 2)',
    'DamageAir3': 'hurt (air, 3)',
    'DamageFall': 'tumbling',
    'DownBoundU': 'bounce (face up)',
    'DownBoundD': 'bounce (face down)',
    'DownWaitU': 'lying (face up)',
    'DownWaitD': 'lying (face down)',
    'PassiveStandF': 'tech roll forward',
    'PassiveStandB': 'tech roll back',
    'FuraFuraEnd': 'dizzy end',
    'ShieldBreakFly': 'shield break',
    'FallF': 'fall (forward)',
    'FallB': 'fall (backward)',
    'FallAerial': 'fall after a double jump',
    'FallAerialF': 'fall after a double jump (forward)',
    'FallAerialB': 'fall after a double jump (backward)',
}
SPECIALS = {'N': 'neutral special', 'S': 'side special', 'Hi': 'up special', 'Lw': 'down special'}

# the usual Smash 4 body slots (script names), for a run without a base fighter
SMASH_SLOTS = ['Wait1', 'Wait2', 'Wait3', 'WaitItem', 'WalkSlow', 'WalkMiddle', 'WalkFast', 'Turn', 'Dash', 'Run',
               'TurnRun', 'JumpSquat', 'JumpF', 'JumpB', 'JumpAerialF', 'JumpAerialB', 'Fall', 'FallF', 'FallB',
               'FallAerial', 'FallAerialF', 'FallAerialB', 'LandingLight', 'LandingHeavy', 'Squat', 'SquatWait',
               'SquatRv', 'Guard', 'GuardOn', 'GuardOff', 'GuardDamage', 'EscapeN', 'EscapeF', 'EscapeB', 'EscapeAir',
               'Attack11', 'Attack12', 'Attack13', 'Attack100', 'AttackDash', 'AttackS3S', 'AttackHi3', 'AttackLw3',
               'AttackS4S', 'AttackHi4', 'AttackLw4', 'AttackAirN', 'AttackAirF', 'AttackAirB', 'AttackAirHi',
               'AttackAirLw', 'Catch', 'CatchDash', 'CatchTurn', 'CatchWait', 'CatchAttack', 'CatchCut', 'ThrowF',
               'ThrowB', 'ThrowHi', 'ThrowLw', 'SpecialN', 'SpecialS', 'SpecialHi', 'SpecialLw', 'SpecialAirN',
               'SpecialAirS', 'SpecialAirHi', 'SpecialAirLw', 'Final', 'FinalAir', 'DamageHi1', 'DamageHi2',
               'DamageHi3', 'DamageN1', 'DamageN2', 'DamageN3', 'DamageLw1', 'DamageLw2', 'DamageLw3', 'DamageAir1',
               'DamageAir2', 'DamageAir3', 'DamageFlyHi', 'DamageFlyN', 'DamageFlyLw', 'DamageFlyRoll', 'DamageFall',
               'DownBoundU', 'DownBoundD', 'DownWaitU', 'DownWaitD', 'DownStandU', 'DownStandD', 'Passive',
               'PassiveStandF', 'PassiveStandB', 'FuraFura', 'FuraFuraEnd', 'FuraSleepLoop', 'ShieldBreakFly',
               'AppealHiR', 'AppealHiL', 'AppealSR', 'AppealSL', 'AppealLwR', 'AppealLwL']
RESULT_SLOTS = ['Win1', 'Win1Wait', 'Win2', 'Win2Wait', 'Win3', 'Win3Wait', 'Lose']


def friendly(script):
    """a plain-words name for a script ("" when there is none), as Core/SlotGroups.cs Friendly"""
    if script in FRIENDLY:
        return FRIENDLY[script]
    m = re.match(r'^Appeal(Hi|S|Lw)([RL])$', script or '')
    if m:
        return {'Hi': 'up', 'S': 'side', 'Lw': 'down'}[m.group(1)] + ' taunt (' + ('right' if m.group(2) == 'R' else 'left') + ')'
    m = re.match(r'^Special(Air)?(N|S|Hi|Lw)(.*)$', script or '')
    if m:
        return SPECIALS[m.group(2)] + (' (air)' if m.group(1) else '') + (' - ' + m.group(3) if m.group(3) else '')
    m = re.match(r'^Final(Air)?([A-Z].*)$', script or '')
    if m:
        return 'Final Smash' + (' (air)' if m.group(1) else '') + ' - ' + m.group(2)
    return ''


def _rx(s):
    return re.compile(s) if s else None


def load_rules(path):
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    return parse_rules(d, path)


def parse_rules(d, path=None):
    if not isinstance(d, dict) or d.get('format') != RULES_FORMAT:
        raise ValueError('not a Moveset Mapper rules file ("format" is not "%s")' % RULES_FORMAT)
    if d.get('version') != 1:
        raise ValueError('rules version %r: this reads version 1' % d.get('version'))
    lv = d.get('levels') or {}
    prm = d.get('prm') or {}
    r = {'name': d.get('name') or '', 'title': d.get('title') or '', 'path': path, 'extends': d.get('extends'), 'applied': [],
         'detect': _rx(d.get('detect')), 'strip': _rx(d.get('strip')), 'folders': list(d.get('folders') or []),
         'high': float(lv.get('high', 0.75)), 'medium': float(lv.get('medium', 0.5)),
         'keep_below': float(d.get('keep_below', 0.35)), 'reuse_penalty': float(d.get('reuse_penalty', 0.25)),
         'up_at': float(prm.get('up_at', 40)), 'low_at': float(prm.get('low_at', -40)), 'kinds': [], 'rules': [],
         'checks': []}
    for k in d.get('kinds') or []:
        r['kinds'].append({'id': k.get('id', ''), 'label': k.get('label', k.get('id', '')), 'match': _rx(k.get('match')),
                           'skip': k.get('skip') is True})
    for o in d.get('rules') or []:
        if not o.get('match'):
            continue
        r['rules'].append({'match': re.compile(o['match']), 'label': o.get('label') or '', 'why': o.get('why') or '',
                           'slots': [(k, float(v)) for k, v in (o.get('slots') or {}).items()
                                     if isinstance(v, (int, float)) and not isinstance(v, bool)],
                           'join': [j for j in o.get('join') or [] if isinstance(j, str)], 'share': o.get('share') is True})
    for o in d.get('checks') or []:
        fh = o.get('first_hit')
        r['checks'].append({'slots': _rx(o.get('slots')), 'match': _rx(o.get('match')), 'kind': o.get('kind'),
                            'height': o.get('height'), 'why': o.get('why') or '', 'add': float(o.get('add', 0)),
                            'hits_at_least': int(o.get('hits_at_least', 0)),
                            'first_hit': [float(fh[0]), float(fh[1])] if isinstance(fh, list) and len(fh) == 2 else None,
                            'no_hits': o.get('no_hits') if isinstance(o.get('no_hits'), bool) else None})
    r['picks'] = _picks(d.get('pick'))
    r['chooses'] = _chooses(d.get('choose'))
    r['parts'] = []
    for o in d.get('parts') or []:
        if not isinstance(o, dict) or not o.get('id') or any(x['id'] == o['id'] for x in r['parts']):
            continue
        r['parts'].append({'id': o['id'], 'label': o.get('label') or o['id'], 'clips': _rx(o.get('clips')), 'folder': o.get('folder'),
                           'pair_entry': _pairs(o.get('pair_entry')), 'pair': _pairs(o.get('pair'))})
    r['sets'] = []
    for o in d.get('sets') or []:
        if not isinstance(o, dict) or not o.get('id') or any(x['id'] == o['id'] for x in r['sets']):
            continue
        r['sets'].append({'id': o['id'], 'label': o.get('label') or '', 'only': _rx(o.get('only')), 'except': _rx(o.get('except')),
                          'only_prm': _rx(o.get('only_prm')), 'except_prm': _rx(o.get('except_prm')),
                          'choose_rest': o.get('choose_rest') is True, 'choose_why': o.get('choose_why') or '',
                          'parts': [x for x in o.get('parts') or [] if isinstance(x, str)],
                          'inherit': o.get('inherit') if isinstance(o.get('inherit'), str) and o.get('inherit') else None,
                          'inherit_slots': _rx(o.get('inherit_slots')),
                          'picks': _picks(o.get('pick')), 'chooses': _chooses(o.get('choose'))})
    return r


def _pairs(lst):
    """(v0.5.2) a part's pair map: [[pattern, template], ...] (template with $1 .. $9)"""
    return [(re.compile(x[0]), x[1]) for x in lst or []
            if isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and x[0] and isinstance(x[1], str)]


def _hold(v):
    if v is True:
        return -1
    if isinstance(v, int) and not isinstance(v, bool):
        return max(0, v)
    return None


def _borrow(b):
    if not isinstance(b, dict):
        return None
    return {'part': b.get('part') or '', 'fighter': b.get('fighter') or '', 'motion': b.get('motion') or ''}


def _picks(lst):
    return [{'slots': o.get('slots') or '', 'clip': o.get('clip') or '', 'why': o.get('why') or '',
             'confidence': max(0.0, min(1.0, float(o.get('confidence', 1)))),
             'join': [j for j in o.get('join') or [] if isinstance(j, str)],
             'entry': o.get('entry'), 'hold': _hold(o.get('hold')), 'choose': o.get('choose'),
             'borrow': _borrow(o.get('borrow')), 'notes': o.get('notes') or '',
             'parts': [x for x in o.get('parts') or [] if isinstance(x, str)]}
            for o in lst or [] if isinstance(o, dict) and o.get('slots') and o.get('clip')]


def part_of(rules, raw):
    """the part (a Stand: rules "parts") a clip file belongs to by its lower-case name, or None (the character's own)"""
    n = (raw or '').lower()
    return next((x for x in rules.get('parts', []) if x['clips'] and x['clips'].search(n)), None)


def _chooses(lst):
    return [{'slots': re.compile(o['slots']), 'why': o.get('why') or '',
             'for_now': o.get('for_now') if isinstance(o.get('for_now'), str) and o.get('for_now') else None}
            for o in lst or [] if isinstance(o, dict) and o.get('slots')]


MAIN_SET = 'main'
EMPTY_SET = {'id': None, 'label': '', 'only': None, 'except': None, 'only_prm': None, 'except_prm': None, 'choose_rest': False,
             'choose_why': '', 'parts': [], 'picks': [], 'chooses': [], 'inherit': None, 'inherit_slots': None}


def set_rules(rules, set_id=None):
    """one slot set's rules (Core/AutoMap.cs MapRules.SetRules): its entry; for the main set, with the top-level
    pick / choose after the "main" entry's own; None for a set the rules don't make"""
    set_id = set_id or MAIN_SET
    e = next((x for x in rules.get('sets', []) if x['id'] == set_id), None)
    if set_id != MAIN_SET:
        return e
    m = dict(EMPTY_SET, id=MAIN_SET, parts=[], picks=[], chooses=[])
    if e:
        m.update({k: e[k] for k in ('label', 'only', 'except', 'only_prm', 'except_prm', 'choose_rest', 'choose_why', 'inherit', 'inherit_slots')})
        m['parts'] = list(e.get('parts') or [])
        m['picks'] = list(e['picks'])
        m['chooses'] = list(e['chooses'])
    m['picks'] += rules.get('picks', [])
    m['chooses'] += rules.get('chooses', [])
    return m


def draws(rs, c):
    """whether a set draws a clip (Core/AutoMap.cs RuleSet.Draws): `only` on its stripped name or `only_prm` on one of its
    PRM entry names (the sidecar's rate sets: PL_ANM_SPA_S_10) lets it in (neither given: every clip); `except` /
    `except_prm` keep it out"""
    es = [e for e in c.get('entries') or [] if e]
    if rs.get('only') is None and rs.get('only_prm') is None:
        ok = True
    else:
        ok = bool((rs.get('only') and rs['only'].search(c['name'])) or (rs.get('only_prm') and any(rs['only_prm'].search(e) for e in es)))
    out = bool((rs.get('except') and rs['except'].search(c['name'])) or (rs.get('except_prm') and any(rs['except_prm'].search(e) for e in es)))
    return ok and not out


def set_ids(rules):
    """the sets to suggest for: main, then each other set the rules make"""
    return [MAIN_SET] + [x['id'] for x in rules.get('sets', []) if x['id'] != MAIN_SET]


def with_override(base, over):
    """base with an override file on top (Core/AutoMap.cs MapRules.With): the override's picks, choices, rules and kinds
    first, its checks after the base's; its name and title; everything else the base's"""
    r = dict(base)
    r['name'] = over['name']
    r['title'] = over['title'] or base['title']
    r['kinds'] = over['kinds'] + base['kinds']
    r['rules'] = over['rules'] + base['rules']
    r['checks'] = base['checks'] + over['checks']
    r['picks'] = over['picks'] + base['picks']
    r['chooses'] = over['chooses'] + base['chooses']
    r['parts'] = over.get('parts', []) + [x for x in base.get('parts', []) if not any(y['id'] == x['id'] for y in over.get('parts', []))]
    r['applied'] = base['applied'] + [over['name']]
    osets = {x['id']: x for x in over['sets']}
    r['sets'] = [osets.get(x['id'], x) for x in base['sets']] + [x for x in over['sets'] if not any(y['id'] == x['id'] for y in base['sets'])]
    return r


def check_rules(d):
    """the problems in a rules file's JSON (a list of strings; empty: fine)"""
    p = []
    try:
        r = parse_rules(d)
    except (ValueError, re.error, TypeError, AttributeError) as e:
        return [str(e)]
    for i, o in enumerate(d.get('rules') or []):
        if not o.get('match'):
            p.append('rules[%d]: no "match"' % i)
        for k, v in (o.get('slots') or {}).items():
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 <= v <= 1:
                p.append('rules[%d] (%s): slot %s: a score from 0 to 1' % (i, o.get('match'), k))
        for j in o.get('join') or []:
            try:
                o.get('match') and re.compile(o['match']).groups >= 0 and _expand(re.match('(.*)', 'x'), j)
            except (re.error, IndexError):
                p.append('rules[%d]: join %r' % (i, j))
    for i, o in enumerate(d.get('pick') or []):
        if not isinstance(o, dict) or not o.get('slots') or not o.get('clip'):
            p.append('pick[%d]: needs "slots" and "clip"' % i)
        elif not isinstance(o.get('confidence', 1), (int, float)) or not 0 <= o.get('confidence', 1) <= 1:
            p.append('pick[%d]: confidence from 0 to 1' % i)
    for i, o in enumerate(d.get('choose') or []):
        if not isinstance(o, dict) or not o.get('slots'):
            p.append('choose[%d]: needs "slots"' % i)
    pids = []
    for i, o in enumerate(d.get('parts') or []):
        if not isinstance(o, dict) or not isinstance(o.get('id'), str) or not o['id']:
            p.append('parts[%d]: needs an "id"' % i)
            continue
        if not o.get('clips'):
            p.append('parts[%d] (%s): needs "clips" (a pattern on its clip files\' names)' % (i, o['id']))
        for key in ('pair_entry', 'pair'):
            v = o.get(key)
            if v is None:
                continue
            if not isinstance(v, list) or any(not isinstance(x, list) or len(x) != 2 or not isinstance(x[0], str) or not x[0] or
                                              not isinstance(x[1], str) for x in v):
                p.append('parts[%d] (%s): "%s" is a list of [pattern, template] pairs' % (i, o['id'], key))
                continue
            for x in v:
                n = re.compile(x[0]).groups
                if any(int(g) > n for g in re.findall(r'\$(\d)', x[1])):
                    p.append('parts[%d] (%s): %s template %r names a group its pattern %r lacks' % (i, o['id'], key, x[1], x[0]))
        pids.append(o['id'])
    for where, lst in [('pick', d.get('pick'))] + [('sets[%d].pick' % i, o.get('pick')) for i, o in enumerate(d.get('sets') or []) if isinstance(o, dict)]:
        for j, x in enumerate(lst or []):
            if not isinstance(x, dict):
                continue
            if x.get('hold') is not None and _hold(x.get('hold')) is None:
                p.append('%s[%d]: "hold" is true or a frame' % (where, j))
            b = x.get('borrow')
            if b is not None and (not isinstance(b, dict) or not b.get('part') or not b.get('motion')):
                p.append('%s[%d]: "borrow" needs "part" and "motion"' % (where, j))
            elif b is not None and pids and b['part'] not in pids and not d.get('extends'):
                p.append('%s[%d]: borrow part %r is not in "parts"' % (where, j, b['part']))
            xp = x.get('parts')
            if xp is not None and (not isinstance(xp, list) or any(not isinstance(y, str) for y in xp)):
                p.append('%s[%d]: "parts" is a list of part ids' % (where, j))
            elif xp and pids and not d.get('extends'):
                p.extend('%s[%d]: part %r is not in "parts"' % (where, j, y) for y in xp if y not in pids)
    ids = []
    for i, o in enumerate(d.get('sets') or []):
        if not isinstance(o, dict) or not isinstance(o.get('id'), str) or not o['id']:
            p.append('sets[%d]: needs an "id"' % i)
            continue
        if o['id'] in ids:
            p.append('sets[%d]: the id %r is used twice' % (i, o['id']))
        ids.append(o['id'])
        for j, x in enumerate(o.get('pick') or []):
            if not isinstance(x, dict) or not x.get('slots') or not x.get('clip'):
                p.append('sets[%d].pick[%d]: needs "slots" and "clip"' % (i, j))
        for j, x in enumerate(o.get('choose') or []):
            if not isinstance(x, dict) or not x.get('slots'):
                p.append('sets[%d].choose[%d]: needs "slots"' % (i, j))
    # (v0.5.2) inherit / for_now name another set (main, or one of "sets"; an override's may be its base file's)
    known = set(ids) | {MAIN_SET}
    for i, o in enumerate(d.get('sets') or []):
        if not isinstance(o, dict) or not isinstance(o.get('id'), str):
            continue
        refs = [('inherit', o.get('inherit'))] + [('choose[%d].for_now' % j, x.get('for_now')) for j, x in enumerate(o.get('choose') or [])
                                                  if isinstance(x, dict)]
        for what, v in refs:
            if v is None:
                continue
            if not isinstance(v, str) or not v:
                p.append('sets[%d].%s: the id of another set' % (i, what))
            elif v == o['id']:
                p.append('sets[%d].%s: a set can\'t take its own moves (%r)' % (i, what, v))
            elif v not in known and not d.get('extends'):
                p.append('sets[%d].%s: no set %r' % (i, what, v))
    for i, x in enumerate(d.get('choose') or []):
        if isinstance(x, dict) and x.get('for_now') is not None:
            p.append('choose[%d]: "for_now" belongs in a set\'s own choose (the main set can\'t take its own moves)' % i)
    if d.get('extends') is not None and not isinstance(d.get('extends'), str):
        p.append('"extends": the name of a rules file')
    for i, o in enumerate(d.get('checks') or []):
        if o.get('height') not in (None, 'up', 'mid', 'low'):
            p.append('checks[%d]: height %r (up, mid or low)' % (i, o.get('height')))
    if not r['kinds'] and not r['extends']:
        p.append('no "kinds"')
    return p


def best_rules(rules_list, names):
    """the rules whose "detect" matches the most of the names (at least 30%), or None"""
    best, bs = None, 0.3 - 1e-9
    for r in rules_list:
        if not r['detect'] or not names or r.get('extends') is not None:
            continue
        s = sum(1 for n in names if r['detect'].search(n.lower())) / float(len(names))
        if s > bs:
            best, bs = r, s
    return best


def _share(r, names):
    return sum(1 for n in names if r['detect'] and r['detect'].search(n.lower())) / float(len(names)) if names else 0.0


def rules_for(rules_list, names):
    """the best game rules for the names with every override file that extends it and fits the names (30% at least)
    on top, in file-name order (Core/AutoMap.cs MapRules.For); None when none fits"""
    best = best_rules(rules_list, names)
    if best is None:
        return None
    for o in rules_list:
        if o.get('extends') == best['name'] and _share(o, names) >= 0.3 - 1e-9:
            best = with_override(best, o)
    return best


def load_resolved(path):
    """a rules file by path; an override file comes on top of the file it extends (by name, in its folder)"""
    r = load_rules(path)
    if r.get('extends') is None:
        return r
    base = [b for b in all_rules(os.path.dirname(os.path.abspath(path))) if b['name'] == r['extends'] and b.get('extends') is None]
    if not base:
        raise ValueError('rules %s extends "%s", which isn\'t in its folder' % (r['name'], r['extends']))
    return with_override(base[0], r)


def all_rules(folder=RULES_DIR):
    out = []
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder)):
            if f.endswith('.json'):
                try:
                    out.append(load_rules(os.path.join(folder, f)))
                except (ValueError, OSError, re.error):
                    pass
    return out


def name_of(rules, raw):
    n = (raw or '').lower()
    if rules['strip']:
        n = rules['strip'].sub('', n, count=1)
    return n


def label_of(rules, name):
    for r in rules['rules']:
        if r['label'] and r['match'].search(name):
            return r['label']
    return name


def _frame(x, end):
    if isinstance(x, str) and x.lower() == 'start':
        return 0.0
    if isinstance(x, str) and x.lower() == 'end':
        return end
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _hit_first(h):
    """a hit's first frame, as Core/Timing.cs RateSet.HitOf reads it (a number, [first, last] or an object)"""
    if isinstance(h, (int, float)) and not isinstance(h, bool):
        return float(h)
    if isinstance(h, list) and h:
        return _frame(h[0], float('inf'))
    if isinstance(h, dict):
        for k in ('frame', 'first', 'start', 'from'):
            if k in h:
                return _frame(h[k], float('inf'))
    return None


def clip_facts(rules, source, clip, raw, frames, fps, rate_set, entries=None):
    """what the auto-map knows of a clip (Core/AutoMap.cs ClipFacts.Make); entries: every rate set's PRM entry name
    (default: the given rate set's)"""
    f = {'source': source, 'clip': clip, 'raw': raw, 'frames': frames, 'fps': fps if fps and fps > 0 else 30.0,
         'first_hit': None, 'first_hit_real': None, 'hits': 0, 'height': None, 'entry': None,
         'entries': [e for e in (entries if entries is not None else [(rate_set or {}).get('entry')]) if e]}
    f['name'] = name_of(rules, raw)
    kind = next((k for k in rules['kinds'] if k['match'] and k['match'].search(f['name'])), None)
    f['kind'] = kind['id'] if kind else 'other'
    f['kind_label'] = kind['label'] if kind else 'Other'
    f['skip'] = bool(kind and kind['skip'])
    part = part_of(rules, raw)
    if part is not None:            # (v0.5.1) a part's clip (a Stand's own): its own kind in the gallery
        f['kind'], f['kind_label'] = 'part', part.get('label') or part['id']
    f['label'] = label_of(rules, f['name'])
    if rate_set:
        f['entry'] = rate_set.get('entry') or ''
        hits = [x for x in (_hit_first(h) for h in rate_set.get('hits') or []) if x is not None]
        f['hits'] = len(hits)
        if hits:
            fh = min(hits)
            f['first_hit'] = fh
            last = max(0, frames - 1)
            rows = sorted(({'from': int(round(float(r['from']))), 'rate': float(r['rate'])} for r in rate_set.get('rates') or []
                           if isinstance(r, dict) and r.get('rate') is not None and float(r['rate']) > 0 and r.get('from') is not None),
                          key=lambda r: r['from'])
            # RateSet.RowsFor(0, last, 0): the row in effect at 0, then the rows inside the clip
            use = [r for r in rows if r['from'] <= 0][-1:] + [r for r in rows if 0 < r['from'] <= last]
            if use and use[0]['from'] < 0:
                use[0] = {'from': 0, 'rate': use[0]['rate']}
            t = mm.slot_timing([{'first': 0, 'last': last}], use, 'source', None, 0, lambda p: f['fps'])
            f['first_hit_real'] = t['real_frame'](min(fh, last))
            boxes = []
            for hb in rate_set.get('hitboxes') or []:
                on = _frame(hb.get('on'), 0.0)
                if on is None:
                    continue
                off = _frame(hb.get('off'), float('inf'))
                off = float('inf') if off is None else off
                off_v = hb.get('offset') or [0, 0, 0]
                boxes.append((on, off, float(off_v[1]) if len(off_v) > 1 else 0.0))
            live = [b for b in boxes if fh >= b[0] - 1e-9 and math.floor(fh + 1e-9) <= b[1] + 1e-9] or boxes
            if live:
                y = max(b[2] for b in live)
                f['hit_y'] = y
                f['height'] = 'up' if y >= rules['up_at'] - 1e-9 else 'low' if all(b[2] <= rules['low_at'] + 1e-9 for b in live) else 'mid'
    return f


def folder_facts(folder, rules):
    """facts for every clip file in a folder (companions ANIM@SKELETON.fbx left out), sorted by file name"""
    out = []
    for fn in sorted(os.listdir(folder), key=lambda s: s.lower()):
        if not fn.lower().endswith('.fbx'):
            continue
        stem = fn[:-4]
        if '@' in stem and os.path.exists(os.path.join(folder, stem.split('@')[0] + fn[-4:])):
            continue
        info = mm.fbx_info(os.path.join(folder, fn))
        side = os.path.join(folder, stem + '.json')
        sets = []
        if os.path.exists(side):
            try:
                with open(side, encoding='utf-8') as f:
                    sets = json.load(f).get('rate_sets') or []
            except (ValueError, OSError):
                sets = []
        clips = info.get('clips') or []
        for c in clips:
            raw = stem if len(clips) <= 1 else c['name']
            sid = re.sub(r'[^A-Za-z0-9_\-]+', '_', stem) or 'source'
            out.append(clip_facts(rules, sid, c['name'], raw, c['frames'], c['fps'], sets[0] if sets else None,
                                   [s.get('entry') for s in sets if isinstance(s, dict)]))
    return out


def _expand(m, template):
    """a join template with $1 .. $9 (as .NET's Match.Result)"""
    return re.sub(r'\$(\d)', lambda g: m.group(int(g.group(1))) or '', template)


def _slot_matches(spec, script):
    return script.startswith(spec[:-1]) if spec.endswith('*') else spec == script


def _fill(text, c):
    return (text.replace('{first_hit}', str(c['first_hit_real']) if c['first_hit_real'] is not None else '?')
            .replace('{hits}', str(c['hits'])).replace('{height}', c['height'] or '?').replace('{frames}', str(c['frames'])))


def _applies(k, script, c):
    if k['slots'] and not k['slots'].search(script):
        return False
    if k['match'] and not k['match'].search(c['name']):
        return False
    if k['kind'] is not None and k['kind'] != c['kind']:
        return False
    if k['first_hit'] is not None and not (c['first_hit_real'] is not None and k['first_hit'][0] - 1e-9 <= c['first_hit_real'] <= k['first_hit'][1] + 1e-9):
        return False
    if k['hits_at_least'] > 0 and c['hits'] < k['hits_at_least']:
        return False
    if k['no_hits'] is not None and (c['hits'] == 0) != k['no_hits']:
        return False
    if k['height'] is not None and c['height'] != k['height']:
        return False
    return True


def _round(x):
    """4 places, halves away from zero (Core/AutoMap.cs Round)"""
    return math.floor(x * 10000 + 0.5) / 10000 if x >= 0 else -math.floor(-x * 10000 + 0.5) / 10000


def level_of(rules, s):
    return 'high' if s >= rules['high'] - 1e-9 else 'medium' if s >= rules['medium'] - 1e-9 else 'low'


def _expand_pair(m, template):
    """a pair map's template with $1 .. $9 (Core/AutoMap.cs Expand)"""
    return re.sub(r'\$(\d)', lambda g: (m.group(int(g.group(1))) if int(g.group(1)) <= (m.re.groups or 0) else '') or '', template)


def pair_part(rules, d, part_clips, entries, clip):
    """(v0.5.1 / v0.5.2) the part d's clip played with a clip of the character (Core/AutoMap.cs PairPart): (clip facts,
    the PRM entry its rates come from) or None. 1. the part's clip holding the same entry (the pick's, else the clip's
    first); 2. `pair_entry`: each of the entries (in order) through the part's entry map, the first part clip holding the
    entry it makes; 3. `pair`: the clip's stripped name through the part's name map, the part clip of that name (its
    rates from its own first entry)"""
    mine = sorted((c for c in part_clips if part_of(rules, c['raw']) is d), key=lambda c: c['raw'])
    if entries:
        hit = next((c for c in mine if entries[0] in (c.get('entries') or [])), None)
        if hit is not None:
            return hit, entries[0]
    for e in entries:
        for rx, t in d.get('pair_entry') or []:
            m = rx.search(e)
            if not m:
                continue
            want = _expand_pair(m, t)
            hit = next((c for c in mine if want in (c.get('entries') or [])), None)
            if hit is not None:
                return hit, want
    for rx, t in d.get('pair') or []:
        m = rx.search(clip['name'])
        if not m:
            continue
        want = _expand_pair(m, t)
        hit = next((c for c in mine if c['name'] == want), None)
        if hit is not None:
            return hit, next(iter(hit.get('entries') or []), None)
    return None


def _parts_of(rules, pids, borrow, entries, clip, part_clips):
    """the parts of a suggestion: a borrowed move, else each part's paired clip"""
    out = []
    for pid in pids:
        d = next((x for x in rules.get('parts', []) if x['id'] == pid), None)
        if d is None:
            continue
        if borrow and borrow['part'] == pid:
            out.append({'id': pid, 'label': d['label'], 'borrow': {'hint': borrow['fighter'], 'script': borrow['motion']}})
            continue
        hit = pair_part(rules, d, part_clips, entries, clip)
        if hit is not None:
            pc, ent = hit
            out.append({'id': pid, 'label': d['label'], 'rates_from': ent,
                        'pieces': [{'source': pc['source'], 'clip': pc['clip'], 'first': 0, 'last': max(0, int(pc['frames']) - 1)}]})
    return out


def _uniq(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def suggest(rules, facts, slots, set_id=None, _seen=None):
    """slots: [{'folder', 'key', 'script', 'new'}] in list order -> one suggestion dict a slot (new slots without a match
    are left out): {slot, script, use ('source' / 'base'), clips [names], pieces [facts], confidence, level, why}.
    set_id: a slot set of the rules (None / "main": the main set): its clips, picks and choices (Core/AutoMap.cs Suggest);
    (v0.5.2) a set that inherits (`inherit`) takes that set's suggestion for every slot it neither picks nor leaves to the
    user ("inherit": the set's id), and a choice with `for_now` gives that set's clip for now"""
    rs = set_rules(rules, set_id) or dict(EMPTY_SET, id=set_id, parts=[], picks=[], chooses=[])
    seen = set(_seen or ()) | {rs['id'] or MAIN_SET}
    others = {}

    def other(sid):
        """another set's suggestions by slot id (None: a set this one comes from already, or none)"""
        if sid in seen or (sid != MAIN_SET and set_rules(rules, sid) is None):
            return None
        if sid not in others:
            others[sid] = {x['slot']: x for x in suggest(rules, all_facts, slots, sid, seen)}
        return others[sid]

    def label_of_set(sid):
        e = set_rules(rules, sid)
        return (e and e.get('label')) or sid

    all_facts = facts
    # (v0.5.1) a part's clips (a Stand's) are played with the character's, never suggested on their own
    part_clips = [c for c in facts if part_of(rules, c['raw']) is not None]
    facts = [c for c in facts if part_of(rules, c['raw']) is None and draws(rs, c)]
    by_name = {}
    for c in facts:
        by_name.setdefault(c['name'], c)
    cands = {}
    order = []
    taken, used, chosen, inherited = {}, {}, {}, {}

    def inherits(s):
        return rs.get('inherit') and (rs.get('inherit_slots') is None or rs['inherit_slots'].search(s['script']))

    for si, s in enumerate(slots):
        if rules['folders'] and s['folder'] not in rules['folders']:
            if inherits(s):
                inherited[si] = rs['inherit']
            continue
        pick = next((x for x in rs['picks'] if _slot_matches(x['slots'], s['script']) and name_of(rules, x['clip']) in by_name and
                     (x.get('entry') is None or x['entry'] in by_name[name_of(rules, x['clip'])].get('entries', []))), None)
        if pick is not None:
            pc = by_name[name_of(rules, pick['clip'])]
            pieces = [pc]
            if pick.get('hold') is None:
                for j in pick['join']:
                    jc = by_name.get(name_of(rules, j))
                    if jc is not None and jc not in pieces:
                        pieces.append(jc)
            taken[si] = {'slot': s, 'si': si, 'clip': pc, 'pieces': pieces, 'score': _round(pick['confidence']),
                         'why': pick['why'], 'share': False, 'checks': [], 'pick': pick}
            used[pc['name']] = used.get(pc['name'], 0) + 1
            continue
        ch = next((x for x in rs['chooses'] if x['slots'].search(s['script'])), None)
        if ch is not None:
            chosen[si] = ch
            continue
        if inherits(s):
            inherited[si] = rs['inherit']
            continue
        for c in facts:
            if c['skip']:
                continue
            for r in rules['rules']:
                m = r['match'].search(c['name'])
                if not m:
                    continue
                for spec, score in r['slots']:
                    if not _slot_matches(spec, s['script']):
                        continue
                    key = (si, c['name'])
                    if key in cands and cands[key]['score'] >= score - 1e-12:
                        continue
                    pieces = [c]
                    for j in r['join']:
                        jc = by_name.get(_expand(m, j))
                        if jc is not None and jc not in pieces:
                            pieces.append(jc)
                    if key not in cands:
                        order.append(key)
                    cands[key] = {'slot': s, 'si': si, 'clip': c, 'pieces': pieces, 'score': score, 'why': r['why'],
                                  'share': r['share'], 'checks': []}
    for key in order:
        cd = cands[key]
        for k in rules['checks']:
            if _applies(k, cd['slot']['script'], cd['clip']):
                cd['score'] += k['add']
                if k['why']:
                    cd['checks'].append(_fill(k['why'], cd['clip']))
        cd['score'] = _round(max(0.0, min(1.0, cd['score'])))
    lst = [cands[k] for k in order]
    while True:
        best, bs = None, 0.0
        for cd in lst:
            if cd['si'] in taken:
                continue
            n = used.get(cd['clip']['name'], 0)
            s = _round(cd['score'] - (0 if cd['share'] else rules['reuse_penalty'] * n))
            if best is None or s > bs + 1e-9 or (abs(s - bs) <= 1e-9 and (cd['si'] < best['si'] or
                                                                         (cd['si'] == best['si'] and cd['clip']['name'] < best['clip']['name']))):
                best, bs = cd, s
        if best is None or bs < rules['keep_below'] - 1e-9:
            break
        best['score'] = bs
        taken[best['si']] = best
        used[best['clip']['name']] = used.get(best['clip']['name'], 0) + 1
    out = []
    for si, s in enumerate(slots):
        fr = friendly(s['script']) or s['script']
        sid = s['folder'] + '/' + s['key']
        cd = taken.get(si)
        if cd:
            pk = cd.get('pick')
            yours = pk is not None and pk.get('choose') is not None
            why = [cd['why']] + cd['checks']
            if len(cd['pieces']) > 1:
                why.append('joined with ' + ' and '.join(p['name'] for p in cd['pieces'][1:]))
            sg = {'slot': sid, 'script': s['script'], 'use': 'source',
                  'clips': [p['raw'] for p in cd['pieces']], 'pieces': cd['pieces'], 'confidence': cd['score'],
                  'level': 'choose' if yours else level_of(rules, cd['score']),
                  'why': (('you choose ' + fr + (': ' + pk['choose'] if pk['choose'] else '') + '; for now ') if yours else '') +
                         cd['clip']['label'] + ': ' + ', '.join(x for x in why if x) + ' → ' + fr,
                  'entry': None, 'hold': None, 'parts': [], 'notes': ''}
            if pk is not None:
                sg['entry'] = pk.get('entry')
                if pk.get('hold') is not None:
                    last = max(0, int(cd['clip']['frames']) - 1)
                    sg['hold'] = min(pk['hold'], last) if pk['hold'] >= 0 else last // 2
                sg['notes'] = pk.get('notes') or ''
            # (v0.5.1) the parts: a borrowed move, else each part's clip that the same PRM entry plays (v0.5.2: or that
            # the part's pair maps pair with it); the set's parts, then (v0.5.2) the pick's own
            b = pk.get('borrow') if pk is not None else None
            pids = _uniq(list(rs.get('parts') or []) + (list(pk.get('parts') or []) if pk is not None else []) + ([b['part']] if b else []))
            entries = [sg['entry']] if sg['entry'] else list(cd['clip'].get('entries') or [])
            sg['parts'] = _parts_of(rules, pids, b, entries, cd['clip'], part_clips)
            out.append(sg)
        elif si in chosen:
            if s.get('new'):
                continue
            ch = chosen[si]
            w = ch['why']
            base = {'slot': sid, 'script': s['script'], 'use': 'base', 'clips': [], 'pieces': [], 'confidence': 0.0, 'level': 'choose',
                    'why': 'you choose ' + fr + (': ' + w if w else '')}
            o = other(ch['for_now']) if ch.get('for_now') else None
            src = o.get(sid) if o is not None else None
            if src is not None:
                # (v0.5.2) left to the user, with that set's clip for now (and this set's parts on it)
                base['why'] += '; for now as in ' + label_of_set(ch['for_now']) + ': ' + src['why']
                if src['use'] == 'source':
                    entries = [src['entry']] if src.get('entry') else list(src['pieces'][0].get('entries') or [])
                    base.update({'use': 'source', 'clips': list(src['clips']), 'pieces': list(src['pieces']), 'confidence': src['confidence'],
                                 'entry': src.get('entry'), 'hold': src.get('hold'), 'notes': src.get('notes') or '',
                                 'parts': _parts_of(rules, list(rs.get('parts') or []), None, entries, src['pieces'][0], part_clips)})
            out.append(base)
        elif si in inherited:
            o = other(inherited[si])
            src = o.get(sid) if o is not None else None
            if src is not None:
                out.append(dict(src, inherit=inherited[si], inherit_label=label_of_set(inherited[si])))
            elif not s.get('new'):
                out.append({'slot': sid, 'script': s['script'], 'use': 'base', 'clips': [], 'pieces': [], 'confidence': 0.0,
                            'level': 'keep', 'why': 'no clip looks like %s: keep the base\'s own animation' % fr})
        elif rs['choose_rest'] and not (rules['folders'] and s['folder'] not in rules['folders']):
            if not s.get('new'):
                out.append({'slot': sid, 'script': s['script'], 'use': 'base', 'clips': [],
                            'pieces': [], 'confidence': 0.0, 'level': 'choose',
                            'why': 'you choose ' + fr + ': ' + (rs['choose_why'] or 'no clip of this set fits it')})
        elif not s.get('new'):
            mine = sorted((x for x in lst if x['si'] == si), key=lambda x: (-x['score'], x['clip']['name']))
            if mine:
                why = 'the closest clip (%s, %.2f) is taken or too unsure: keep the base\'s own animation' % (mine[0]['clip']['name'], mine[0]['score'])
            else:
                why = 'no clip looks like %s: keep the base\'s own animation' % fr
            out.append({'slot': sid, 'script': s['script'], 'use': 'base', 'clips': [],
                        'pieces': [], 'confidence': 0.0, 'level': 'keep', 'why': why})
    return out


def line(sg):
    """one suggestion as Core/AutoMap.cs Suggestion.ToString writes it"""
    who = ('(you choose)' if sg['level'] == 'choose' else '(keep the base)') if sg['use'] == 'base' else ' + '.join(sg['clips'])
    if sg.get('inherit'):
        who = '(same as %s) %s' % (sg['inherit_label'], who)
    if sg.get('hold') is not None:
        who += ' (frame %d held)' % sg['hold']
    if sg.get('entry'):
        who += ' as ' + sg['entry']
    for pt in sg.get('parts') or []:
        who += ' with ' + pt['label'] + ': ' + ('borrowed %s from %s' % (pt['borrow']['script'], pt['borrow']['hint']) if pt.get('borrow')
                                              else ' + '.join(x['source'] for x in pt['pieces']))
    return '%s <- %s [%s %.2f] %s' % (sg['slot'], who, sg['level'], sg['confidence'], sg['why'])


def part_folder_facts(folder, rules, facts):
    """the clips of every part the rules know whose `folder` (from the character's clips folder) exists and has none
    loaded yet (Core/Parts.cs AddPartFolders): the files whose names the part's `clips` matches"""
    out = []
    for d in rules.get('parts', []):
        if not d.get('folder') or not d['clips'] or any(part_of(rules, c['raw']) is d for c in facts):
            continue
        pdir = os.path.normpath(os.path.join(folder, d['folder']))
        if os.path.isdir(pdir):
            out += [c for c in folder_facts(pdir, rules) if part_of(rules, c['raw']) is d]
    return out


def base_slots(fighter, motion=None):
    """a base fighter's slots in the Mapper's list order (Core/BaseFighter.cs Load: the body* motion folders by name,
    each one's motions by file name)"""
    motion = motion or os.path.join(fighter, 'motion')
    out = []
    for d in sorted(os.listdir(motion)):
        pac = os.path.join(motion, d, 'main.pac')
        if not d.lower().startswith('body') or not os.path.isfile(pac):
            continue
        keys, _prefix = mm._pac_motions(pac)
        for key in sorted(keys):
            out.append({'folder': d, 'key': key, 'script': mm.script_name(key), 'new': False})
    return out


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    opts = {}
    i = 0
    while i < len(argv):
        if argv[i] in ('--rules', '--base', '--slots', '--set') and i + 1 < len(argv):
            opts[argv[i]] = argv[i + 1]
            args.remove(argv[i + 1])
            i += 2
        else:
            i += 1
    if len(args) != 1:
        print(__doc__)
        return 2
    folder = args[0]
    names = [f[:-4] for f in os.listdir(folder) if f.lower().endswith('.fbx')]
    rules = load_resolved(opts['--rules']) if '--rules' in opts else rules_for(all_rules(), names)
    if rules is None:
        print('no rules file fits these clip names (tools/MovesetMapper/rules/)')
        return 1
    if '--base' in opts:
        slots = base_slots(opts['--base'])
    elif '--slots' in opts:
        slots = [{'folder': 'body', 'key': s, 'script': s, 'new': False} for s in opts['--slots'].split(',') if s]
    else:
        slots = ([{'folder': 'body', 'key': s, 'script': s, 'new': False} for s in SMASH_SLOTS] +
                 [{'folder': 'bodyresult', 'key': s, 'script': s, 'new': False} for s in RESULT_SLOTS])
    facts = folder_facts(folder, rules)
    facts += part_folder_facts(folder, rules, facts)
    sugs = suggest(rules, facts, slots, opts.get('--set'))
    if '--json' in argv:
        print(json.dumps({'rules': rules['name'], 'suggestions': [{k: v for k, v in s.items() if k != 'pieces'} for s in sugs]},
                         indent=1, ensure_ascii=False))
    else:
        print('rules: %s (%s); %d clips, %d slots' % (rules['name'], rules['title'], len(facts), len(slots)))
        for s in sugs:
            print(line(s))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
