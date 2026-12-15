#!/usr/bin/env python3
"""Tests for tools/moveset_mapper.py (the mapping file checker) and the Moveset Mapper's FBX reading, on the made-up
fixtures of tools/moveset_mapper_fixtures.py (no game data).

  python3 tools/moveset_mapper_test.py
  MOVESET_MAPPER_BIN=DIR python3 tools/moveset_mapper_test.py

fbx_info against the generator's values; the repo's other FBX readers (sm4shclonetool's anim_import, fbx_anim) on the
same files; slot groups; the base fighter; check() on a good mapping and on broken ones. With MOVESET_MAPPER_BIN (the
folder holding MovesetMapper.exe and MapperTest.exe, built from tools/MovesetMapper/mapper_test.cs; mono on PATH):
the C# reader's skeleton, clips, rig signature and every model's local matrix at sampled frames against anim_import's,
the C# skinning against tools/fbx_preview.py's (MOVESET_MAPPER_SKIN_CHECK=MODEL.fbx:ANIM.fbx:FRAME[,...] adds files of
your own, e.g. converted ones: they stay local), and check() on the mapping files the C# tests write.
"""
import copy
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'sm4shclonetool'))
import moveset_mapper as mm  # noqa: E402
import moveset_automap as ma  # noqa: E402

failed = 0


def check(what, got, want):
    global failed
    ok = got == want
    if not ok:
        failed += 1
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))


def near(what, got, want, tol):
    global failed
    ok = abs(got - want) <= tol
    if not ok:
        failed += 1
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r +- %g)' % (got, want, tol)))


def has(what, items, text):
    check(what, any(text in i for i in items), True)
    if not any(text in i for i in items):
        print('      got: %r' % items)


# ---------------------------------------------------------------- the fixtures
def fixtures(out):
    subprocess.run([sys.executable, os.path.join(HERE, 'moveset_mapper_fixtures.py'), out], check=True,
                   stdout=subprocess.DEVNULL)
    with open(os.path.join(out, 'expected.json')) as f:
        return json.load(f)


def test_fbx_info(fx, exp):
    for name, e in sorted(exp['files'].items()):
        info = mm.fbx_info(os.path.join(fx, name))
        check('%s: version, kind, fps' % name, (info['version'], info['kind'].lower(), info['fps']),
              (e['version'], e['kind'], e['fps']))
        check('%s: bones and parents (%d)' % (name, len(e['bones'])),
              [(b['name'], b['parent']) for b in info['bones']], [(b['name'], b['parent']) for b in e['bones']])
        check('%s: meshes' % name, info['meshes'], sorted(e['meshes']))
        check('%s: clips (name, first frame, frames, fps)' % name,
              [(c['name'], c['start'], c['frames'], c['fps']) for c in info['clips']],
              [(c['name'], c['start'], c['frames'], c['fps']) for c in e['clips']])
        check('%s: rig signature' % name, info['signature'], mm.rig_signature([b['name'] for b in e['bones']]))
    sigs = {mm.fbx_info(os.path.join(fx, n))['signature'] for n in exp['files'] if not n.startswith('rig_b')}
    check('rig A: one signature in every file', len(sigs), 1)
    import hashlib
    check('a signature: SHA-1 of the sorted names, one a line, 16 hex digits', mm.rig_signature(['b', 'a']),
          hashlib.sha1(b'a\nb').hexdigest()[:16])


def test_other_readers(fx, exp):
    """the files read by the repo's other FBX readers: anim_import (sm4shclonetool) and fbx_anim"""
    try:
        import numpy as np
        from sm4shclonetool import anim_import
    except ImportError as e:
        print('skip anim_import (%s)' % e)
        return None
    for name, e in sorted(exp['files'].items()):
        path = os.path.join(fx, name)
        for c in e['clips']:
            sc = anim_import.read_fbx(path, c['name'])
            near('anim_import %s %s: frames' % (name, c['name']), round((sc.span[1] - sc.span[0]) * sc.fps) + 1,
                 c['frames'], 0)
            byname = {n.names[0]: n for n in sc.nodes.values()}
            rest = sc.rest_worlds(list(sc.nodes))
            worst = max(float(np.abs(rest[byname[b].id][:3, 3] - np.array(p)).max())
                        for b, p in e['rest_world'].items())
            near('anim_import %s %s: rest world positions' % (name, c['name']), worst, 0, 1e-4)
            frames = sorted({s[3] for s in c['samples']})
            if not frames:
                continue
            times = np.array([sc.span[0] + f / sc.fps for f in frames])
            locs = {n.names[0]: n.local(times) for n in sc.nodes.values()}
            worst, n = 0.0, 0
            for b, prop, ax, f, v in c['samples']:
                if prop == 'Lcl Translation':
                    n += 1
                    worst = max(worst, abs(float(locs[b][frames.index(f)][ax, 3]) - v))
            near('anim_import %s %s: %d translation samples' % (name, c['name'], n), worst, 0, 1e-4)
    import fbx_anim  # tools/fbx_anim.py: the first take, LimbNodes only (weapon_r is a Null)
    bones, frames = fbx_anim.load(os.path.join(fx, 'rig_a.fbx'))
    check('fbx_anim rig_a.fbx: LimbNodes, frames', (len(bones), frames), (36, 40))
    return anim_import


def test_groups():
    cases = [('body', 'C00Attack11', 'ground'), ('body', 'C02AttackLw3', 'ground'), ('body', 'C03AttackS4S', 'smash'),
             ('body', 'C04AttackLw4Hold', 'smash'), ('body', 'C05AttackAirF', 'aerial'), ('body', 'D10SpecialHi', 'special'),
             ('body', 'E01ThrowF', 'throw'), ('body', 'E05ThrownMarioB', 'damage'), ('body', 'E02CaptureWait', 'damage'),
             ('body', 'F00DamageHi1', 'damage'), ('body', 'A00Wait1', 'movement'), ('body', 'B00Guard', 'movement'),
             ('body', 'G01CliffCatch', 'movement'), ('body', 'K00Swim', 'movement'), ('body', 'J01AppealHiR', 'appeal'),
             ('body', 'H00LightGet', 'other'), ('bodyentry', 'J00Entry', 'appeal'), ('bodyresult', 'J02Win1', 'appeal'),
             ('bodyroutemap', 'J01AppealHi', 'other'), ('body', 'Z99Odd', 'other')]
    check('slot groups', [mm.slot_group(f, k) for f, k, _ in cases], [g for _, _, g in cases])
    check('script names', [mm.script_name(k) for k in ('C00Attack11', 'D00SpecialNHold', 'J02Win1Wait')],
          ['Attack11', 'SpecialNHold', 'Win1Wait'])


def test_base(fx, exp):
    f = os.path.join(fx, 'base', 'testbase')
    b = mm.base_info(f, os.path.join(f, 'model/body/c00/model.vbn'), os.path.join(f, 'motion'),
                     os.path.join(f, 'script/animcmd/body'))
    check('base: bones', b['bones'], exp['base']['bones'])
    import zlib
    check('base: slots per folder', {k: len(v) for k, v in b['folders'].items()},
          {k: len(v) for k, v in exp['base']['motions'].items()})
    check('base: AttackS4S frames', b['folders']['body']['C03AttackS4S'], 45)
    check('base: game scripts (AttackS4S yes, Guard no)', (zlib.crc32(b'attacks4s') in b['scripts'], zlib.crc32(b'guard') in b['scripts']),
          (True, False))
    check('base: prefix', b['prefix'], 'FitTestbaseBodyMain')


# ---------------------------------------------------------------- mapping files
def good_mapping(fx, out):
    """a mapping and bone map as the Mapper writes them (paths relative to the mapping file in OUT)"""
    rel = lambda p: os.path.relpath(os.path.join(fx, p), out).replace(os.sep, '/')
    info = {n: mm.fbx_info(os.path.join(fx, n)) for n in ('rig_a.fbx', 'clips/walk.fbx', 'clips/taunt.fbx')}
    names = [b['name'] for b in info['rig_a.fbx']['bones']]
    to = {'root': 'TransN', 'pelvis': 'HipN', 'spine_01': 'WaistN', 'spine_03': 'BustN', 'neck_01': 'NeckN', 'head': 'HeadN'}
    for s in 'lr':
        S = s.upper()
        to.update({'clavicle_' + s: S + 'ShoulderN', 'upperarm_' + s: S + 'ShoulderJ', 'lowerarm_' + s: S + 'ArmJ',
                   'hand_' + s: S + 'HandN', 'thumb_01_' + s: S + 'Thumb1N', 'index_01_' + s: S + 'Index1N',
                   'index_02_' + s: S + 'Index2N', 'index_03_' + s: S + 'Index3N', 'thigh_' + s: S + 'LegJ',
                   'calf_' + s: S + 'KneeJ', 'foot_' + s: S + 'FootJ', 'ball_' + s: S + 'ToeN'})
    to['weapon_r'] = 'RHaveN'
    bones = {}
    for n in names:
        if n in to:
            bones[n] = {'action': 'map', 'to': to[n], 'by': 'name'}
        elif n in ('head_end', 'ik_foot_root', 'ik_foot_l'):
            bones[n] = {'action': 'drop', 'by': 'auto'}
        else:
            bones[n] = {'action': 'extra', 'by': 'auto'}
    bm = {'format': mm.BONEMAP_FORMAT, 'version': 1, 'rig': {'bones': len(names), 'signature': mm.rig_signature(names)},
          'base': 'testbase', 'bones': bones}
    m = {'format': mm.FORMAT, 'version': 1, 'name': 'testport',
         'base': {'fighter': rel('base/testbase'), 'model': 'model/body/c00/model.vbn', 'motion': 'motion',
                  'script': 'script/animcmd/body'},
         'bonemap': 'testport.bonemap.json', 'defaults': {'yaw': 0},
         'sources': [{'id': i, 'file': rel(n), 'clips': [{'name': c['name'], 'frames': c['frames'], 'fps': c['fps']}
                                                          for c in info[n]['clips']]}
                     for i, n in (('rig_a', 'rig_a.fbx'), ('walk', 'clips/walk.fbx'), ('taunt', 'clips/taunt.fbx'))],
         'slots': {
             'body': {
                 'C00Attack11': {'name': 'Attack11', 'use': 'source', 'length': 'source', 'hold': 0, 'yaw': None, 'height': None,
                                 'pieces': [{'source': 'rig_a', 'clip': 'Armature|Attack', 'first': 0, 'last': 29}],
                                 'marks': {'hits': [{'id': 0, 'first': 5, 'last': 8, 'bone': 'RHandN', 'size': 4.5,
                                                     'offset': [0, 0, 0], 'strength': {'damage': 8, 'angle': 361}}],
                                           'cancel': 25}},
                 'A00Wait1': {'name': 'Wait1', 'use': 'source', 'length': 'base', 'hold': 0, 'yaw': None, 'height': None,
                              'pieces': [{'source': 'rig_a', 'clip': 'Armature|Idle', 'first': 0, 'last': 39},
                                         {'source': 'walk', 'clip': 'Armature|Walk', 'first': 4, 'last': 11}]},
                 'C03AttackS4S': {'name': 'AttackS4S', 'use': 'source', 'length': 45, 'hold': 3, 'yaw': 15, 'height': 9.5,
                                  'pieces': [{'source': 'taunt', 'clip': 'Armature|Taunt', 'first': 2, 'last': 17}],
                                  'notes': 'Charges while A is held.'},
                 'A02Run': {'name': 'Run', 'use': 'base'},
                 'D00SpecialNHold': {'name': 'SpecialNHold', 'use': 'source', 'new': True, 'length': 'source', 'hold': 0,
                                     'pieces': [{'source': 'walk', 'clip': 'Armature|Walk', 'first': 0, 'last': 23}]},
             },
             'bodyresult': {'J02Win1': {'name': 'Win1', 'use': 'source', 'length': 'source', 'hold': 0,
                                        'pieces': [{'source': 'taunt', 'clip': 'Armature|Taunt', 'first': 0, 'last': 19}]}},
         }}
    return m, bm


def run_check(out, m, bm, name='t'):
    p = os.path.join(out, name + '.mapping.json')
    with open(p, 'w') as f:
        json.dump(m, f, indent=2)
    if bm is not None:
        with open(os.path.join(out, m.get('bonemap', 'x') if isinstance(m, dict) and m.get('bonemap') else 'x'), 'w') as f:
            json.dump(bm, f, indent=2)
    return mm.check(p)


def test_mappings(fx):
    out = os.path.join(fx, 'py')
    os.makedirs(out, exist_ok=True)
    m, bm = good_mapping(fx, out)
    r = run_check(out, m, bm)
    check('good mapping: no errors', r.errors, [])
    check('good mapping: no warnings', r.warnings, [])
    has('good mapping: the new slot asked about', r.questions, 'body/D00SpecialNHold: a new slot')
    has('good mapping: undecided slots listed', r.questions, '20 of the base\'s 25 slots are undecided')
    has('good mapping: notes become questions', r.questions, 'body/C03AttackS4S notes: Charges while A is held.')
    check('good mapping: every clip with curves used (Armature|Empty has none)', [q for q in r.questions if 'no slot uses' in q], [])
    has('summary: slots', r.summary, 'slots: 5 from the source, 1 keep the base, 20 undecided, 1 new')
    has('summary: bone map', r.summary, 'bone map: 31 mapped, 3 extra, 3 dropped, 0 undecided (of 37 source bones)')
    rc = subprocess.run([sys.executable, os.path.join(HERE, 'moveset_mapper.py'), os.path.join(out, 't.mapping.json'), '--json'],
                        capture_output=True, text=True)
    check('command line --json: exit 0, the same errors', (rc.returncode, json.loads(rc.stdout)['errors']), (0, []))

    def broken(what, change, want, where='errors', bmchange=None, write_bm=True):
        m2, bm2 = copy.deepcopy(m), copy.deepcopy(bm)
        change(m2)
        if bmchange:
            bmchange(bm2)
        r2 = run_check(out, m2, bm2 if write_bm else None, 'broken')
        has(what, getattr(r2, where), want)
        return r2

    def setp(path, value):
        def f(d):
            x = d
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] = value
        return f

    broken('a version from a newer Mapper', setp(['version'], 2), 'written by a newer Mapper')
    r2 = broken('a source\'s preview model missing', setp(['sources', 0, 'model'], 'gone_model.fbx'),
                'source rig_a: no model file gone_model.fbx (the preview shows its skeleton only)', where='warnings')
    check('... only a warning', r2.errors, [])
    broken('an extra model missing', setp(['models'], ['../skinned/prop_model.fbx', 'gone_extra.fbx']),
           'models: no file gone_extra.fbx (the preview leaves that model out)', where='warnings')
    m2 = copy.deepcopy(m)
    m2['models'] = ['../skinned/prop_model.fbx']
    m2['sources'][0]['model'] = '../skinned/model.fbx'
    r2 = run_check(out, m2, bm, 'models')
    check('a source\'s model and extra models that are there: no errors, no warnings', (r2.errors, r2.warnings), ([], []))
    broken('models not a list', setp(['models'], 'x.fbx'), 'models: a list of model FBX files is needed')
    broken('not a mapping file', setp(['format'], 'other'), 'not a Moveset Mapper file')
    broken('no base fighter folder', setp(['base', 'fighter'], 'nowhere'), 'base.fighter: no folder')
    broken('a source file gone', setp(['sources', 1, 'file'], 'gone.fbx'), 'source walk: no file')
    broken('a clip that isn\'t in the file', setp(['slots', 'body', 'C00Attack11', 'pieces', 0, 'clip'], 'Armature|Kick'),
           "source rig_a has no clip 'Armature|Kick'")
    broken('frames past the clip\'s end', setp(['slots', 'body', 'C00Attack11', 'pieces', 0, 'last'], 30),
           'frames 0 - 30 outside Armature|Attack (frames 0 - 29)')
    broken('a negative first frame', setp(['slots', 'body', 'C00Attack11', 'pieces', 0, 'first'], -1), 'outside Armature|Attack')
    broken('an unknown source id', setp(['slots', 'body', 'C00Attack11', 'pieces', 0, 'source'], 'nope'), "no source 'nope'")
    broken('a slot the base hasn\'t (not marked new)', setp(['slots', 'body', 'C09Nothing'], {'use': 'base'}),
           'the base has no such motion (a new slot needs "new": true)')
    broken('a new slot the base has', setp(['slots', 'body', 'C00Attack11', 'new'], True), 'marked new, but the base has this motion')
    broken('a new slot\'s key', setp(['slots', 'body', 'SpecialNHold'], {'use': None, 'new': True}), 'a new slot\'s key is a letter')
    broken('a new slot keeping a base animation', setp(['slots', 'body', 'D00SpecialNHold', 'use'], 'base'),
           'a new slot has no base animation to keep')
    broken('length "base" on a new slot', setp(['slots', 'body', 'D00SpecialNHold', 'length'], 'base'),
           'length "base", but the base has no such motion')
    broken('a bad use', setp(['slots', 'body', 'A02Run', 'use'], 'maybe'), "use 'maybe'")
    broken('source with no pieces', setp(['slots', 'body', 'C00Attack11', 'pieces'], []), 'use "source" with no clip pieces')
    broken('an unused clip asked about', setp(['slots', 'body', 'A00Wait1'], {'use': 'base'}),
           'source rig_a: clips no slot uses: Armature|Idle', where='questions')
    broken('a bad length', setp(['slots', 'body', 'C00Attack11', 'length'], 'long'), "length 'long'")
    broken('a bad hold', setp(['slots', 'body', 'C00Attack11', 'hold'], -2), 'hold -2')
    broken('yaw not a number', setp(['slots', 'body', 'C00Attack11', 'yaw'], 'left'), "yaw 'left' is not a number")
    broken('an unknown motion folder', setp(['slots', 'bodyx'], {}), 'the base has no motion folder bodyx')
    broken('a hit mark on an unknown bone', setp(['slots', 'body', 'C00Attack11', 'marks', 'hits', 0, 'bone'], 'Sword'),
           'no bone Sword')
    broken('a hit mark past the slot', setp(['slots', 'body', 'C00Attack11', 'marks', 'hits', 0, 'last'], 40),
           'frame 40 outside the slot (0 - 29)')
    broken('a cancel frame past the slot', setp(['slots', 'body', 'C00Attack11', 'marks', 'cancel'], 99), 'cancel frame 99 outside the slot')
    broken('marks not an object', setp(['slots', 'body', 'C00Attack11', 'marks'], [1]), 'marks is not an object')
    r3 = broken('a hit on an extra source bone is allowed', setp(['slots', 'body', 'C00Attack11', 'marks', 'hits', 0, 'bone'], 'spine_02'),
                'slots:', where='summary')
    check('  ... with no errors', r3.errors, [])
    # motion rates (docs/moveset-mapper.md "Timing"): rows checked, each source slot's game-frame length in the summary
    rp = ['slots', 'body', 'C00Attack11', 'rates']
    broken('a rate of 0', setp(rp, [{'from': 0, 'rate': 0}]), 'rate 1: rate 0 from frame 0 (must be more than 0)')
    broken('a rate row past the clips', setp(rp, [{'from': 0, 'rate': 2}, {'from': 30, 'rate': 1}]),
           'rate 2: from frame 30 outside the clips\' frames 0 - 29')
    broken('rate rows out of order', setp(rp, [{'from': 5, 'rate': 2}, {'from': 5, 'rate': 1}]), 'rate 2: from frame 5 after 5')
    broken('a rate row without a whole frame', setp(rp, [{'from': 1.5, 'rate': 2}]), 'an object with a whole "from" frame')
    broken('rates not a list', setp(rp, {'0': 2}), 'rates {')
    broken('rates_from not text', setp(['slots', 'body', 'C00Attack11', 'rates_from'], 3), 'rates_from 3')
    r4 = broken('rates in the summary: 30 frames at 60 fps, {0: 2, 10: 0.5}: frame 10 on real frame 6, 19 / 0.5 = 38 more = 44 real frames',
                setp(rp, [{'from': 0, 'rate': 2.0, 'origin': 'a_prm.xfbin'}, {'from': 10, 'rate': 0.5}]),
                'body/C00Attack11: 44 real frames (30 source frames, 60 fps, rates 0: 2, 10: 0.5 = 44 real frames)', where='summary')
    check('  ... with no errors', r4.errors, [])
    has('summary: a fixed length and the hold (16 frames at 30 fps = 31 real frames, fitted to 45, +3 held)', r.summary,
        'body/C03AttackS4S: 48 real frames (16 source frames, 30 fps = 31 real frames, fitted to 45 (every rate x0.68), +3 held)')
    # the worked example as Sm4shCommand's Hitbox Viewer counts it: 10 frames at 30 fps, {0: 2, 3: 1, 5: 1.5}: the frame
    # shown steps 1 (x2 at 30 fps), 0.5 from frame 3, 0.75 from 5; the run ends on the frame that reaches frame 9
    t = mm.slot_timing([{'first': 0, 'last': 9}], [{'from': 0, 'rate': 2}, {'from': 3, 'rate': 1}, {'from': 5, 'rate': 1.5}],
                       'source', None, 0, lambda p: 30.0)
    check('slot_timing: the worked example (natural, total)', (t['natural'], t['total']), (14, 14))
    check('slot_timing: the worked example, the frame each real frame shows', t['anim'],
          [0, 1, 2, 3, 3.5, 4, 4.5, 5, 5.75, 6.5, 7.25, 8, 8.75, 9])
    check('slot_timing: the worked example, the real frame each source frame is first shown on', [t['real_frame'](j) for j in range(10)],
          [1, 2, 3, 4, 6, 8, 10, 11, 12, 14])
    check('slot_timing: no rates: 10 frames at 30 fps = 19 real frames (frame 9 reached on the 19th)',
          mm.slot_timing([{'first': 0, 'last': 9}], [], 'source', None, 0, lambda p: 30.0)['total'], 19)
    t = mm.slot_timing([{'first': 2, 'last': 5, 'fps': 30}, {'first': 10, 'last': 12, 'fps': 60}],
                       [{'from': 2, 'rate': 1}, {'from': 6, 'rate': 2}], 'source', None, 0, lambda p: p['fps'])
    check('slot_timing: two clips joined (frames 2 - 8: 0.5 a frame to frame 6, then 2: 10 real frames)', (t['anim'][-2:], t['total']), ([4.0, 6.0], 10))
    t = mm.slot_timing([{'first': 0, 'last': 15}], [], 45, None, 3, lambda p: 30.0)
    check('slot_timing: a fixed length: the least factor whose run fits (31 -> 45 real frames, +3 held)',
          (t['natural'], t['length'], t['total'], round(t['scale'], 4), len(t['anim']), t['anim'][-1] >= 15 - 1e-9, t['anim'][-2] < 15), (31, 45, 48, 0.6818, 45, True, True))
    broken('the bone map: an unknown base bone', lambda d: None, "bonemap hand_l -> LHandX: no such bone in the base's model.vbn",
           bmchange=setp(['bones', 'hand_l', 'to'], 'LHandX'))
    broken('the bone map: a bad action', lambda d: None, "bonemap hand_l: action 'keep'", bmchange=setp(['bones', 'hand_l', 'action'], 'keep'))
    broken('the bone map: two bones on one', lambda d: None, 'bonemap: HipN gets 2 source bones', where='warnings',
           bmchange=setp(['bones', 'spine_02'], {'action': 'map', 'to': 'HipN'}))
    broken('the bone map: a bone not in the sources', lambda d: None, 'bonemap tail_01: no such bone in the source FBX files',
           where='warnings', bmchange=setp(['bones', 'tail_01'], {'action': 'extra'}))
    broken('the bone map: an undecided bone', lambda d: None, 'source bone(s) have no entry in the bone map', where='questions',
           bmchange=lambda d: d['bones'].pop('spine_02'))
    broken('the bone map: another rig', lambda d: None, 'made for another rig', where='warnings',
           bmchange=setp(['rig', 'signature'], '0000000000000000'))
    broken('the bone map: missing', setp(['bonemap'], 'gone.bonemap.json'), 'gone.bonemap.json', write_bm=False)
    broken('a clip changed since it was mapped', setp(['sources', 0, 'clips', 1, 'frames'], 31),
           "clip 'Armature|Attack' had 31 frames when it was mapped, now 30", where='warnings')
    with open(os.path.join(out, 'bad.mapping.json'), 'w') as f:
        f.write('{"format": "moveset-mapper", ')
    has('not JSON', mm.check(os.path.join(out, 'bad.mapping.json')).errors, 'not valid JSON')
    rc = subprocess.run([sys.executable, os.path.join(HERE, 'moveset_mapper.py'), os.path.join(out, 'bad.mapping.json')],
                        capture_output=True, text=True)
    check('command line: exit 1 on errors', rc.returncode, 1)


# ---------------------------------------------------------------- the auto-map (tools/moveset_automap.py)
def override_rules(fx):
    """a rules folder with asbr.json and a made-up override for the fixtures' character code (pick: jab = 5M; choose:
    up tilt, up smash, back air, neutral air; sets: main "Off" without 2L, "alt" from the atk_5* / atk_2* clips only, the
    rest left to the user); the C# tests write the same one (mapper_test.cs OverrideRules)"""
    d = os.path.join(fx, 'rules_override')
    os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(ma.RULES_DIR, 'asbr.json'), d)
    with open(os.path.join(d, 'asbr_test.json'), 'w', encoding='utf-8') as f:
        json.dump({'format': ma.RULES_FORMAT, 'version': 1, 'name': 'asbr_test', 'extends': 'asbr', 'title': 'a test character',
                   'detect': '^9abc01', 'pick': [{'slots': 'Attack11', 'clip': 'atk_5m', 'why': 'the test character\'s jab is 5M'}],
                   'choose': [{'slots': '^(AttackHi3|AttackHi4.*|AttackAirB|AttackAirN)$', 'why': 'the test leaves these to the user'}],
                   'sets': [{'id': 'main', 'label': 'Off', 'except': '^atk_2l$'},
                            {'id': 'alt', 'label': 'Alt', 'only': '^atk_(5|2)', 'choose_rest': True, 'choose_why': 'alt has its own moves'}]},
                  f, indent=1)
    return d


def test_automap(fx, exp):
    a = exp['automap']
    rules = ma.load_rules(os.path.join(ma.RULES_DIR, 'asbr.json'))
    with open(os.path.join(ma.RULES_DIR, 'asbr.json'), encoding='utf-8') as f:
        raw = json.load(f)
    check('automap rules: the shipped asbr.json has no problems', ma.check_rules(raw), [])
    check('automap rules: every game rules file in the folder reads', sorted(r['name'] for r in ma.all_rules() if r['extends'] is None), ['asbr'])
    overs = [r for r in ma.all_rules() if r['extends'] is not None]
    check('automap rules: the shipped override files extend asbr', sorted(set(r['extends'] for r in overs)), ['asbr'] if overs else [])
    for o in overs:
        with open(o['path'], encoding='utf-8') as f:
            check('automap rules: the override %s has no problems' % os.path.basename(o['path']), ma.check_rules(json.load(f)), [])
    bad = copy.deepcopy(raw)
    bad['rules'][0]['slots'] = {'Attack11': 1.5}
    bad['checks'][0]['height'] = 'sideways'
    bad['rules'].append({'label': 'no match'})
    probs = ma.check_rules(bad)
    has('automap rules: a score over 1 is a problem', probs, 'slot Attack11: a score from 0 to 1')
    has('automap rules: a wrong height is a problem', probs, "height 'sideways'")
    has('automap rules: a rule with no match is a problem', probs, 'no "match"')
    check('automap rules: not a rules file', ma.check_rules({'format': 'x'})[0].startswith('not a Moveset Mapper rules file'), True)
    check('automap rules: a broken regex', len(ma.check_rules(dict(raw, detect='(['))), 1)
    check('automap: the clip name loses the character code; a face is skipped',
          (ma.name_of(rules, '9abc01_atk_5l'), ma.name_of(rules, 'Armature|Walk')), ('atk_5l', 'armature|walk'))
    folder = os.path.join(fx, a['folder'])
    names = [f[:-4] for f in os.listdir(folder) if f.endswith('.fbx')]
    check('automap: the rules are picked by their detect pattern', (ma.best_rules(ma.all_rules(), names) or {}).get('name'), 'asbr')
    check('automap: none fit other names', ma.best_rules(ma.all_rules(), ['walk', 'jump', 'taunt']), None)
    check('automap: no shipped override fits the fixtures (their own character code)', ma.rules_for(ma.all_rules(), names)['applied'], [])
    for o in overs:
        pre = o['detect'].pattern.lstrip('^')
        got = ma.rules_for(ma.all_rules(), [pre + '_atk_5l', pre + '_bas_nut', pre + '_atk_5m'])
        check('automap: the override %s is applied on top of %s for its own clips' % (o['name'], o['extends']),
              (got['name'], got['applied'], len(got['rules']) >= len(rules['rules'])), (o['name'], [o['name']], True))
    facts = ma.folder_facts(folder, rules)
    check('automap: every clip read', sorted(f['raw'] for f in facts), sorted(a['clips']))
    check('automap: the face is skipped', sorted(f['raw'] for f in facts if f['skip']), a['skipped'])
    f5l = [f for f in facts if f['raw'] == '9abc01_atk_5l'][0]
    check('automap facts: 5L first hit (clip frame 4) on real frame 6 with its rates, mid, 1 hit',
          (f5l['first_hit'], f5l['first_hit_real'], f5l['height'], f5l['hits']), (4, 6, 'mid', 1))
    sugs = ma.suggest(rules, facts, ma.base_slots(os.path.join(fx, 'base', 'testbase')))
    got = [{'slot': s['slot'], 'clips': s['clips'], 'confidence': s['confidence'], 'level': s['level']} for s in sugs]
    want = [{k: e[k] for k in ('slot', 'clips', 'confidence', 'level')} for e in a['expected']]
    check('automap: every testbase slot gets the expected suggestion (%d)' % len(want),
          sorted(got, key=lambda x: x['slot']), sorted(want, key=lambda x: x['slot']))
    for slot, why in sorted(a['why'].items()):
        check('automap: the reason for %s' % slot, [s['why'] for s in sugs if s['slot'] == slot], [why])
    smash = ma.suggest(rules, facts, [{'folder': 'body', 'key': k, 'script': k, 'new': False} for k in ma.SMASH_SLOTS])
    for slot, w in sorted(a['smash'].items()):
        sg = [s for s in smash if s['slot'] == slot][0]
        check('automap with every Smash slot: %s' % slot, (sg['clips'], sg['confidence'], sg['level']),
              ([w['clip']], w['confidence'], w['level']))
    rc = subprocess.run([sys.executable, os.path.join(HERE, 'moveset_automap.py'), folder, '--json'], capture_output=True, text=True)
    check('automap command line: exit 0 and JSON', (rc.returncode, json.loads(rc.stdout)['rules']), (0, 'asbr'))
    # a per-character override (v0.5.0): a set pick (the jab is 5M) and slots left to the user (no up / back attacks)
    odir = override_rules(fx)
    allr = ma.all_rules(odir)
    over = ma.rules_for(allr, names)
    check('override: picked for the fixtures\' character code, on top of asbr', (over['name'], over['applied']), ('asbr_test', ['asbr_test']))
    check('override: never picked on its own', ma.best_rules(allr, names)['name'], 'asbr')
    osm = ma.suggest(over, ma.folder_facts(folder, over), [{'folder': 'body', 'key': k, 'script': k, 'new': False} for k in ma.SMASH_SLOTS])
    by = {x['script']: x for x in osm}
    check('override: the set pick wins (jab 1 = 5M, sure)', (by['Attack11']['clips'], by['Attack11']['level'], by['Attack11']['confidence']),
          (['9abc01_atk_5m'], 'high', 1.0))
    check('override: its reason', by['Attack11']['why'], '5M: the test character\'s jab is 5M → jab 1')
    check('override: the slots left to the user get no clip, level "choose"',
          [(by[k]['use'], by[k]['level'], by[k]['clips']) for k in ('AttackHi3', 'AttackHi4', 'AttackAirB', 'AttackAirN')], [('base', 'choose', [])] * 4)
    check('override: a chosen slot says why', by['AttackHi3']['why'], 'you choose up tilt: the test leaves these to the user')
    check('override: the line says "(you choose)"', ma.line(by['AttackAirB']).split(' [')[0], 'body/AttackAirB <- (you choose)')
    plain = {x['script']: x for x in smash}
    check('override: without it the jab is 5L and up smash gets a clip', (plain['Attack11']['clips'], plain['AttackHi4']['use']),
          (['9abc01_atk_5l'], 'source'))
    check('override: a pick whose clip isn\'t there falls back to the rules',
          ma.suggest(ma.with_override(rules, dict(ma.parse_rules({'format': ma.RULES_FORMAT, 'version': 1, 'name': 'x', 'extends': 'asbr',
                                                                   'pick': [{'slots': 'Attack11', 'clip': 'atk_nothing'}]}))),
                     facts, [{'folder': 'body', 'key': 'Attack11', 'script': 'Attack11', 'new': False}])[0]['clips'], ['9abc01_atk_5l'])
    check('override: load_resolved puts it on top of the file it extends', ma.load_resolved(os.path.join(odir, 'asbr_test.json'))['applied'], ['asbr_test'])
    lone = os.path.join(fx, 'rules_lone')
    os.makedirs(lone, exist_ok=True)
    shutil.copy(os.path.join(odir, 'asbr_test.json'), lone)
    try:
        ma.load_resolved(os.path.join(lone, 'asbr_test.json'))
        check('override: one whose base is missing is refused', 'loaded', 'refused')
    except ValueError as e:
        check('override: one whose base is missing is refused', 'extends "asbr", which isn\'t in its folder' in str(e), True)
    # (v0.5.0) move sets: the main one and "alt" (a stance's own moves)
    check('sets: the sets to suggest for', ma.set_ids(over), ['main', 'alt'])
    check('sets: the main set leaves out its excepted clip', [x['clips'] for x in osm if '9abc01_atk_2l' in x['clips']], [])
    alt = {x['script']: x for x in ma.suggest(over, ma.folder_facts(folder, over),
                                              [{'folder': 'body', 'key': k, 'script': k, 'new': False} for k in ma.SMASH_SLOTS], 'alt')}
    check('sets: alt draws only from its clips', sorted(set(c for x in alt.values() for c in x['clips'])),
          sorted(set(c for x in alt.values() for c in x['clips'] if re.match(r'^9abc01_atk_(5|2)', c))))
    check('sets: alt gives some moves a clip', sum(1 for x in alt.values() if x['use'] == 'source') > 2, True)
    check('sets: alt leaves the rest to the user', sorted(set(x['level'] for x in alt.values() if x['use'] == 'base')), ['choose'])
    check('sets: a slot alt leaves to the user says why', alt['Wait1']['why'], 'you choose idle: alt has its own moves')
    check('sets: the main set\'s picks are not alt\'s', alt['Attack11']['why'] != by['Attack11']['why'], True)
    # a set drawn by the clips' PRM entry names (the sidecar's rate sets), as Yuya's Stand-on set is
    prm = {'id': 'prm', 'label': '', 'only': None, 'except': None, 'only_prm': re.compile('^PL_ANM_ATK_5[LM]$'), 'except_prm': None,
           'choose_rest': True, 'choose_why': '', 'picks': [], 'chooses': []}
    check('sets: a set\'s clips by PRM entry (only_prm / except_prm): any entry of the clip counts',
          [ma.draws(prm, {'name': 'spa_05', 'entries': ['PL_ANM_SPA_S_10', 'PL_ANM_ATK_5L']}), ma.draws(prm, {'name': 'atk_5l', 'entries': ['PL_ANM_ATK_5H']}),
           ma.draws(prm, {'name': 'atk_5l'}), ma.draws({'except_prm': re.compile('_S_')}, {'name': 'spa_05', 'entries': ['PL_ANM_SPA_S_10']}),
           ma.draws({'only': re.compile('^spa_09$'), 'only_prm': re.compile('_S_')}, {'name': 'spa_09', 'entries': []})],
          [True, False, False, False, True])
    ofacts = ma.folder_facts(folder, over)
    check('sets: a clip\'s facts hold its PRM entry names', next(c['entries'] for c in ofacts if c['name'] == 'atk_5h'), ['PL_ANM_ATK_5H'])
    over2 = dict(over, sets=over['sets'] + [prm])
    prm_s = ma.suggest(over2, ofacts, [{'folder': 'body', 'key': k, 'script': k, 'new': False} for k in ma.SMASH_SLOTS], 'prm')
    check('sets: a set by PRM entry suggests only its clips', sorted(set(c['name'] for x in prm_s if x['use'] == 'source' for c in x['pieces'])),
          ['atk_5l', 'atk_5m'])
    check('sets: a set the rules don\'t make: no clips are dropped, none left to the user', 
          [x['level'] for x in ma.suggest(over, facts, [{'folder': 'body', 'key': 'Wait1', 'script': 'Wait1', 'new': False}], 'nope')], ['high'])
    probs = ma.check_rules({'format': ma.RULES_FORMAT, 'version': 1, 'name': 'x', 'sets': [{'id': 'a'}, {'id': 'a'}, {'label': 'b'}]})
    check('sets: a repeated id and a set without an id are problems', [x for x in probs if x.startswith('sets')],
          ["sets[1]: the id 'a' is used twice", 'sets[2]: needs an "id"'])
    probs = ma.check_rules({'format': ma.RULES_FORMAT, 'version': 1, 'name': 'x', 'extends': 'asbr', 'pick': [{'slots': 'Attack11'}], 'choose': [{}]})
    check('override: a pick without a clip and a choose without slots are problems', probs, ['pick[0]: needs "slots" and "clip"', 'choose[0]: needs "slots"'])
    # the mapping file's optional "auto" key
    out = os.path.join(fx, 'py')
    os.makedirs(out, exist_ok=True)
    m, bm = good_mapping(fx, out)
    m['slots']['body']['C00Attack11']['auto'] = {'rules': 'asbr', 'use': 'source', 'clips': [{'source': 'a', 'clip': 'x', 'first': 0, 'last': 3}],
                                                  'confidence': 0.95, 'level': 'high', 'why': 'w', 'status': 'accepted'}
    r = run_check(out, m, bm, 'auto')
    check('auto key: a good one is no error or warning', (r.errors, r.warnings), ([], []))
    has('auto key: counted in the summary', r.summary, 'auto-map suggestions: 1 accepted')
    m['slots']['body']['C00Attack11']['auto'].update(confidence=2, status='maybe', use='clip')
    r = run_check(out, m, bm, 'auto')
    check('auto key: wrong values are warnings, not errors', (r.errors, len(r.warnings)), ([], 3))
    m['slots']['body']['C00Attack11']['auto'].update(confidence=1, status='accepted', use='source', level='choose')
    r = run_check(out, m, bm, 'auto')
    check('auto key: level "choose" is fine', (r.errors, r.warnings), ([], []))
    # (v0.5.0) the optional "sets": the main set's label, and another set's own slots, checked as the file's own
    m, bm = good_mapping(fx, out)
    alt = copy.deepcopy(m['slots'])
    del alt['body']['A00Wait1']
    alt['body']['A02Run'] = {'name': 'Run', 'use': 'source', 'length': 'source', 'hold': 0,
                             'pieces': [{'source': 'walk', 'clip': 'Armature|Walk', 'first': 0, 'last': 23}]}
    m['sets'] = [{'id': 'main', 'label': 'Stand off'}, {'id': 'on', 'label': 'Stand on', 'slots': alt}]
    r = run_check(out, m, bm, 'sets')
    check('sets: a good file with two sets: no errors, no warnings', (r.errors, r.warnings), ([], []))
    has('sets: the other set is counted in the summary', r.summary, 'move set on (Stand on): 5 from the source, 0 keep the base, 20 undecided')
    has('sets: its undecided slots are a question', r.questions, 'move set Stand on:')
    m2 = copy.deepcopy(m)
    m2['sets'][1]['slots']['body']['A02Run']['pieces'][0]['last'] = 999
    r = run_check(out, m2, bm, 'sets')
    has('sets: a set\'s slot is checked as the file\'s own (its name in front)', r.errors, 'Stand on: body/A02Run')
    for what, change, want in (
            ('a repeated id', lambda d: d['sets'].append({'id': 'on', 'slots': {}}), "sets: the id 'on' is used twice"),
            ('no id', lambda d: d['sets'].append({'label': 'x', 'slots': {}}), 'sets[2]: a move set needs an "id"'),
            ('the main set with slots', lambda d: d['sets'][0].update(slots={}), 'sets main: the main set\'s slots are the file\'s own'),
            ('a set without slots', lambda d: d['sets'][1].pop('slots'), 'sets on: "slots"'),
            ('not a list', lambda d: d.update(sets={'on': {}}), 'sets: a list of move sets')):
        m2 = copy.deepcopy(m)
        change(m2)
        r = run_check(out, m2, bm, 'sets')
        has('sets: %s is an error' % what, r.errors, want)
    # (v0.5.2) a slot the same as another set's (use "inherit"): built once, the chain checked
    mi = copy.deepcopy(m)
    mi['sets'][1]['slots']['body']['C00Attack11'] = {'name': 'Attack11', 'use': 'inherit', 'inherit': 'main'}
    mi['sets'].append({'id': 'half', 'label': 'Half', 'slots': {'body': {
        'C00Attack11': {'name': 'Attack11', 'use': 'inherit', 'inherit': 'on'},
        'A02Run': {'name': 'Run', 'use': 'inherit'},
        'A03JumpF': {'name': 'JumpF', 'use': 'inherit', 'inherit': 'main'}}}})
    r = run_check(out, mi, bm, 'inherit')
    check('inherit: a good file: no errors, no warnings', (r.errors, r.warnings), ([], []))
    has('inherit: the set\'s inherited slots counted', r.summary,
        'move set on (Stand on): 4 from the source, 0 keep the base, 1 the same as another set\'s (built once), 20 undecided')
    has('inherit: counted in the chained set too', r.summary, 'move set half (Half): 0 from the source, 0 keep the base, 3 the same as another set\'s (built once), 22 undecided')
    has('inherit: the slot the chain ends at undecided is a question', r.questions, 'Half: body/A03JumpF: the same as main, where it is undecided yet')
    check('same_as: each inherited slot plays the slot at the end of its chain (default main)', mm.same_as(mi),
          {('on', 'body', 'C00Attack11'): ('main', 'body', 'C00Attack11'), ('half', 'body', 'C00Attack11'): ('main', 'body', 'C00Attack11'),
           ('half', 'body', 'A02Run'): ('main', 'body', 'A02Run'), ('half', 'body', 'A03JumpF'): ('main', 'body', 'A03JumpF')})
    mo = mm.motions(mi)
    check('motions: an inherited slot is built once (by the set it is the same as)',
          ([x for x in mo if x[2] == 'C00Attack11'], len(mo), len(set(mo))), ([('main', 'body', 'C00Attack11')], 9, 9))
    has('motions: counted in the summary', r.summary, 'motions to build: 9 from the source, once each (4 slots of other sets are the same as one of them, or as a kept one)')
    for what, change, want in (
            ('the main set\'s slot the same as itself', lambda d: d['slots']['body'].update(A02Run={'name': 'Run', 'use': 'inherit'}),
             "body/A02Run: inherit 'main': a slot can't be the same as itself"),
            ('an unknown set', lambda d: d['sets'][2]['slots']['body']['A02Run'].update(inherit='nope'), "Half: body/A02Run: inherit 'nope': no such move set (main, on, half)"),
            ('a loop', lambda d: (d['sets'][1]['slots']['body']['C00Attack11'].update(inherit='half')),
             "Stand on: body/C00Attack11: inherit 'half': the sets' \"inherit\" lead back to this slot"),
            ('an inherit that is no id', lambda d: d['sets'][2]['slots']['body']['A02Run'].update(inherit=3), "Half: body/A02Run: inherit 3 (the id of another move set)")):
        m2 = copy.deepcopy(mi)
        change(m2)
        r = run_check(out, m2, bm, 'inherit')
        has('inherit: %s is an error' % what, r.errors, want)
    m2 = copy.deepcopy(mi)
    m2['sets'][1]['slots']['body']['C00Attack11']['auto'] = {'rules': 'x', 'use': 'base', 'level': 'high', 'why': 'w', 'status': 'accepted', 'inherit': 'main'}
    r = run_check(out, m2, bm, 'inherit')
    check('inherit: an auto record naming the set it inherits from is fine', (r.errors, r.warnings), ([], []))
    # (v0.5.1) slot parts: a clip part, a borrowed move; what the checker says of each
    mp = copy.deepcopy(m)
    del mp['sets']
    j = mp['slots']['body']['C00Attack11']
    j['parts'] = [{'id': 'stand', 'label': 'The Stand', 'pieces': [{'source': 'walk', 'clip': 'Armature|Walk', 'first': 0, 'last': 23}], 'rates_from': None},
                  {'id': 'stand2', 'label': 'The Stand', 'borrow': {'fighter': os.path.relpath(os.path.join(fx, 'base', 'testbase'), out).replace(os.sep, '/'),
                   'hint': 'testbase', 'script': 'AttackS3S', 'motion': 'body/C01AttackS3S', 'model': '../skinned/model.fbx',
                   'bones': {'root': {'action': 'map', 'to': 'TransN', 'by': 'name'}, 'arm': {'action': 'extra'}}}}]
    j['auto'] = {'rules': 'x', 'use': 'source', 'confidence': 1, 'level': 'high', 'why': 'w', 'status': 'accepted', 'entry': 'PL_ANM_ATK_S_5L',
                 'hold_frame': 3, 'notes': 'n', 'parts': copy.deepcopy(j['parts'])}
    r = run_check(out, mp, bm, 'parts')
    check('parts: a good file with a clip part and a borrowed move: no errors, no warnings', (r.errors, r.warnings), ([], []))
    has('parts: counted in the summary', r.summary, 'slot parts (a Stand\'s clips / borrowed moves, shown with their slot; the build makes the slot\'s own clips): 2')
    for what, change, want, where in (
            ('not a list', lambda d: d.update(parts={}), 'body/C00Attack11: parts {} is not a list', 'errors'),
            ('no id', lambda d: d['parts'][0].pop('id'), 'body/C00Attack11 part 1: no id', 'errors'),
            ('a piece of no clip', lambda d: d['parts'][0]['pieces'][0].update(clip='nope'), 'part stand piece 1: source walk has no clip', 'errors'),
            ('a motion without its folder', lambda d: d['parts'][1]['borrow'].update(motion='AttackS3S'), "borrow.motion 'AttackS3S' (FOLDER/KEY", 'errors'),
            ('a bad bone action', lambda d: d['parts'][1]['borrow']['bones'].update(x={'action': 'nope'}), "borrow.bones x: action 'nope'", 'errors'),
            ('no fighter chosen yet', lambda d: d['parts'][1]['borrow'].update(fighter=None), 'no fighter folder is chosen yet', 'questions'),
            ('a missing fighter folder', lambda d: d['parts'][1]['borrow'].update(fighter='../nowhere'), 'borrow.fighter: no folder ../nowhere', 'warnings'),
            ('a missing model', lambda d: d['parts'][1]['borrow'].update(model='../nowhere.fbx'), 'borrow.model: no file ../nowhere.fbx', 'warnings'),
            ('no bone mapped', lambda d: d['parts'][1]['borrow'].update(bones={}), 'no part bone is mapped', 'questions'),
            ('auto: bad parts (only a warning)', lambda d: d['auto'].update(parts='x'), 'body/C00Attack11 auto: parts', 'warnings'),
            ('auto: a bad hold frame', lambda d: d['auto'].update(hold_frame=-1), 'auto.hold_frame -1', 'warnings')):
        m2 = copy.deepcopy(mp)
        change(m2['slots']['body']['C00Attack11'])
        r = run_check(out, m2, bm, 'parts')
        has('parts: %s' % what, getattr(r, where), want)
    m2 = copy.deepcopy(m)
    del m2['sets']
    r = run_check(out, m2, bm, 'sets')
    check('sets: a file without sets is as before', (r.errors, r.warnings, any('move set' in x for x in r.summary)), ([], [], False))


# ---------------------------------------------------------------- (v0.5.1) slot parts: a Stand's clips, a borrowed move
STAND_LINES = {
    'C00Attack11': 'body/C00Attack11 <- 9abc01_atk_s_5l as PL_ANM_ATK_S_5L with The Stand: 9xyz01_atk_s_5l [high 1.00] Stand 5L: the Stand-on jab is 5L → jab 1',
    'C05AttackAirN': 'body/C05AttackAirN <- 9abc01_atk_s_8l as PL_ANM_ATK_S_8M with The Stand: 9xyz01_atk_s_8m [high 1.00] Stand j.L / M / H: the Stand-on neutral air is JM → neutral air',
    'C03AttackS4S': "body/C03AttackS4S <- 9abc01_atk_s_8l (frame 9 held) with The Stand: borrowed AttackS3S from testbase [choose 1.00] you choose forward smash: "
                    "the character holds a pose meanwhile; for now Stand j.L / M / H: the Stand does testbase's forward tilt → forward smash",
    'D00SpecialN': 'body/D00SpecialN <- 9abc01_spa_05 as PL_ANM_SPA_S_10 with The Stand: 9xyz01_spa_05 [high 1.00] Stand special: the Stand-on neutral special → neutral special',
}


def stand_facts(fx, exp, rules):
    folder = os.path.join(fx, exp['stand']['folder'])
    facts = ma.folder_facts(folder, rules)
    return facts + ma.part_folder_facts(folder, rules, facts)


def test_parts(fx, exp):
    path = os.path.join(fx, exp['stand']['rules'])
    with open(path) as f:
        check('parts rules: the fixture\'s override has no problems', ma.check_rules(json.load(f)), [])
    rules = ma.load_resolved(path)
    check('parts rules: the part', [(x['id'], x['label'], x['folder']) for x in rules['parts']], [('stand', 'The Stand', '../stand/anims')])
    facts = stand_facts(fx, exp, rules)
    check('parts: the part\'s clips loaded from its folder, their own kind',
          sorted((f['raw'], f['kind'], f['kind_label']) for f in facts if f['kind'] == 'part'),
          [(n, 'part', 'The Stand') for n in exp['stand']['part']])
    check('parts: none loaded twice', ma.part_folder_facts(os.path.join(fx, exp['stand']['folder']), rules, facts), [])
    slots = ma.base_slots(os.path.join(fx, 'base', 'testbase'))
    lines = {s['slot'].split('/')[-1]: ma.line(s) for s in ma.suggest(rules, facts, slots, 'stand_on') if s['slot'].startswith('body/')}
    for k, want in STAND_LINES.items():
        check('parts: %s (a Stand-on pick by PRM entry)' % k, lines[k], want)
    main = ma.suggest(rules, facts, slots)
    check('parts: part clips are never suggested on their own', [p['raw'] for s in main for p in s['pieces'] if p['raw'].startswith('9xyz01')], [])
    bad = {'format': 'moveset-mapper-rules', 'version': 1, 'name': 'x', 'title': 'x', 'detect': 'x',
           'parts': [{'id': 'stand'}, {'id': 'stand', 'clips': '('}, 'x'],
           'sets': [{'id': 'on', 'parts': ['nope'], 'pick': [{'slots': 'A', 'clip': 'b', 'hold': 'x', 'borrow': {'part': 'nope'}}]}]}
    probs = ma.check_rules(bad)
    for want in ('parts', 'hold', 'borrow'):
        has('parts rules: a bad file\'s problems name %s' % want, probs, want)



# ---------------------------------------------------------------- (v0.5.2) two forms: pair maps, inherit, for_now
FORMS_LINES = {
    (None, 'D00SpecialN'): 'body/D00SpecialN <- 9def01_spa_04 as PL_ANM_SPA_04 with The Stand: 9uvw01_spa_04 [high 1.00] special 4: '
                           'the Stand-off neutral special, with the Stand → neutral special',
    ('stand_on', 'A00Wait1'): 'body/A00Wait1 <- 9def01_bas_nut with The Stand: 9uvw01_bas_s_nut [high 0.90] neutral stance: the Stand-on idle, with the Stand → idle',
    ('stand_on', 'A03JumpF'): 'body/A03JumpF <- 9def01_bas_jump_front with The Stand: 9uvw01_bas_s_jump_front [high 0.80] forward jump: '
                              'the Stand-on jump, with the Stand → jump',
    ('stand_on', 'A04Fall'): 'body/A04Fall <- 9def01_bas_jump_lp with The Stand: 9uvw01_bas_s_fall [high 0.85] falling: the Stand-on fall, with the Stand → fall',
    ('stand_on', 'B00Guard'): 'body/B00Guard <- 9def01_grd_nut_lp with The Stand: 9uvw01_grd_s_nut_lp [high 1.00] guard: the Stand-on shield, with the Stand → shield',
    ('stand_on', 'A01WalkSlow'): 'body/A01WalkSlow <- 9def01_bas_walk_front with The Stand: 9uvw01_bas_s_walk_front [choose 0.75] you choose walk (slow): '
                                 'yours to pick; for now as in Stand off: walk: walking forward → walk (slow)',
    ('stand_on', 'A02Dash'): 'body/A02Dash <- (you choose) [choose 0.00] you choose initial dash: yours to pick; for now as in Stand off: '
                             'no clip looks like initial dash: keep the base\'s own animation',
    ('stand_on', 'B02EscapeF'): 'body/B02EscapeF <- (same as Stand off) (keep the base) [keep 0.00] no clip looks like roll forward: keep the base\'s own animation',
    ('stand_on', 'F00DamageHi1'): 'body/F00DamageHi1 <- (same as Stand off) 9def01_dmg_nut_jl [high 0.85] hit high: hurt, high and light → hurt (high)',
    ('stand_on', 'D00SpecialN'): 'body/D00SpecialN <- (you choose) [choose 0.00] you choose neutral special: not chosen yet',
    ('half', 'F00DamageHi1'): 'body/F00DamageHi1 <- (same as Stand on) 9def01_dmg_nut_jl [high 0.85] hit high: hurt, high and light → hurt (high)',
    ('half', 'A00Wait1'): 'body/A00Wait1 <- 9def01_bas_nut [high 0.90] neutral stance: standing idle → idle',
    ('half', 'B02EscapeF'): 'body/B02EscapeF <- (you choose) [choose 0.00] you choose roll forward: the rest is yours',
}


def forms_facts(fx, exp, rules):
    folder = os.path.join(fx, exp['forms']['folder'])
    facts = ma.folder_facts(folder, rules)
    return facts + ma.part_folder_facts(folder, rules, facts)


def test_forms(fx, exp):
    path = os.path.join(fx, exp['forms']['rules'])
    with open(path) as f:
        raw = json.load(f)
    check('forms rules: the fixture\'s override has no problems', ma.check_rules(raw), [])
    rules = ma.load_resolved(path)
    d = rules['parts'][0]
    check('forms rules: the part\'s entry map and name map',
          ([(rx.pattern, t) for rx, t in d['pair_entry']], [(rx.pattern, t) for rx, t in d['pair']]),
          ([('^PL_ANM_(BAS|GRD)_(.*)$', 'PL_ANM_$1_S_$2')], [('^(bas|grd)_(.*)$', '$1_s_$2')]))
    check('forms rules: the sets\' inherit and inherit_slots',
          [(x['id'], x['inherit'], x['inherit_slots'].pattern if x['inherit_slots'] else None) for x in rules['sets']],
          [('main', None, None), ('stand_on', 'main', None), ('half', 'stand_on', '^Damage')])
    check('forms rules: a choose\'s for_now', [x['for_now'] for x in ma.set_rules(rules, 'stand_on')['chooses']], ['main', None])
    check('forms rules: a pick\'s own parts', [x['parts'] for x in rules['picks'] if x['slots'] == 'SpecialN'], [['stand']])
    facts = forms_facts(fx, exp, rules)
    pc = [c for c in facts if c['kind'] == 'part']
    by = {c['name']: c for c in facts}
    pr = lambda name, entries: (lambda h: h and (h[0]['raw'], h[1]))(ma.pair_part(rules, d, pc, entries, by[name]))
    check('pair: the same entry first (PL_ANM_NUT)', pr('bas_nut', ['PL_ANM_NUT', 'PL_ANM_BAS_NUT']), ('9uvw01_bas_s_nut', 'PL_ANM_NUT'))
    check('pair: by the entry map (PL_ANM_BAS_JUMP_FRONT -> PL_ANM_BAS_S_JUMP_FRONT)', pr('bas_jump_front', ['PL_ANM_BAS_JUMP_FRONT']),
          ('9uvw01_bas_s_jump_front', 'PL_ANM_BAS_S_JUMP_FRONT'))
    check('pair: the entry map wins over the name map (bas_s_fall, not bas_s_jump_lp)', pr('bas_jump_lp', ['PL_ANM_BAS_FALL']),
          ('9uvw01_bas_s_fall', 'PL_ANM_BAS_S_FALL'))
    check('pair: by the name map when no entry pairs it (grd_s_nut_lp: no rates)', pr('grd_nut_lp', ['PL_ANM_GRD_NUT_LP']), ('9uvw01_grd_s_nut_lp', None))
    check('pair: the name map alone (no entries)', pr('bas_jump_lp', []), ('9uvw01_bas_s_jump_lp', None))
    check('pair: nothing pairs a clip neither map reaches', pr('dmg_nut_jl', ['PL_ANM_DMG_NUT_JL']), None)
    nomap = dict(d, pair_entry=[], pair=[])
    nr = dict(rules, parts=[nomap])
    check('pair: without the maps, only the same entry', (ma.pair_part(nr, nomap, pc, ['PL_ANM_BAS_FALL'], by['bas_jump_lp']),
                                                           ma.pair_part(nr, nomap, pc, ['PL_ANM_NUT'], by['bas_nut'])[0]['raw']), (None, '9uvw01_bas_s_nut'))
    slots = ma.base_slots(os.path.join(fx, 'base', 'testbase'))
    got = {}
    for st in (None, 'stand_on', 'half'):
        for sg in ma.suggest(rules, facts, slots, st):
            got[(st, sg['slot'])] = sg
    for (st, k), want in FORMS_LINES.items():
        check('forms: %s %s' % (st or 'main', k), ma.line(got[(st, 'body/' + k)]), want)
    on = {k[1]: v for k, v in got.items() if k[0] == 'stand_on'}
    check('inherit: Stand on\'s inherited slots (the rest: neither picked nor chosen)',
          sorted(k for k, v in on.items() if v.get('inherit')),
          ['body/B02EscapeF', 'body/E01ThrowF', 'body/F00DamageHi1', 'body/G01CliffCatch', 'body/H00LightGet', 'bodyentry/J00Entry',
           'bodyresult/J02Lose', 'bodyresult/J02Win1', 'bodyresult/J02Win1Wait', 'bodyroutemap/A00Wait1', 'bodyroutemap/J01AppealHi'])
    check('inherit: the record names the set and its label', {(v['inherit'], v['inherit_label']) for v in on.values() if v.get('inherit')}, {('main', 'Stand off')})
    check('inherit: the inherited suggestion is the other set\'s (clips, level, why)',
          [(on[k]['clips'], on[k]['level'], on[k]['why']) for k in ('body/F00DamageHi1', 'body/B02EscapeF')],
          [(got[(None, k)]['clips'], got[(None, k)]['level'], got[(None, k)]['why']) for k in ('body/F00DamageHi1', 'body/B02EscapeF')])
    check('inherit_slots: Half inherits only its damage slots (from Stand on, a chain to main)',
          sorted((k[1], v['inherit']) for k, v in got.items() if k[0] == 'half' and v.get('inherit')), [('body/F00DamageHi1', 'stand_on')])
    check('for_now: a choice says "choose" with the other set\'s clip and this set\'s part',
          (on['body/A01WalkSlow']['use'], on['body/A01WalkSlow']['level'], [x['id'] for x in on['body/A01WalkSlow'].get('parts') or []]),
          ('source', 'choose', ['stand']))
    check('pick parts: the main set has no parts of its own (only the pick\'s)',
          [k for k, v in got.items() if k[0] is None and v.get('parts') and k[1] != 'body/D00SpecialN'], [])
    # a loop between two sets' inherit: no recursion forever, the loop's slots are left as the rules have them
    loop = copy.deepcopy(raw)
    loop['sets'] = [{'id': 'a', 'label': 'A', 'inherit': 'b'}, {'id': 'b', 'label': 'B', 'inherit': 'a', 'choose': [{'slots': 'Wait1', 'for_now': 'a'}]}]
    check('forms rules: a loop between two sets is no problem for the checker (the engine stops it)', ma.check_rules(loop), [])
    lpath = os.path.join(os.path.dirname(path), 'loop.json')
    with open(lpath, 'w') as f:
        json.dump(loop, f)
    lr = ma.load_resolved(lpath)
    os.remove(lpath)
    la = {s['slot']: s for s in ma.suggest(lr, facts, slots, 'a')}
    check('inherit: a loop (a -> b -> a) stops at the set it started from', (la['body/A00Wait1'].get('inherit'), la['body/A00Wait1']['level']), ('b', 'choose'))
    # the rules checker on the new keys
    bad = {'format': 'moveset-mapper-rules', 'version': 1, 'name': 'x', 'title': 'x', 'detect': 'x', 'kinds': [{'id': 'x', 'match': 'x'}],
           'parts': [{'id': 'stand', 'clips': 'x', 'pair_entry': [['^(A)$', '$2']], 'pair': 'x'}],
           'pick': [{'slots': 'A', 'clip': 'b', 'parts': ['nope']}, {'slots': 'B', 'clip': 'c', 'parts': 'stand'}],
           'choose': [{'slots': 'C', 'for_now': 'on'}],
           'sets': [{'id': 'on', 'inherit': 'on'}, {'id': 'two', 'inherit': 'nope', 'choose': [{'slots': 'D', 'for_now': 'two'}]}, {'id': 'three', 'inherit': 3}]}
    probs = ma.check_rules(bad)
    for what, want in (('a template naming a missing group', "pair_entry template '$2' names a group"),
                       ('a pair map that is no list of pairs', '"pair" is a list of [pattern, template] pairs'),
                       ('a pick\'s unknown part', "pick[0]: part 'nope' is not in \"parts\""),
                       ('a pick\'s parts that are no list', 'pick[1]: "parts" is a list of part ids'),
                       ('for_now at the top', 'choose[0]: "for_now" belongs in a set\'s own choose'),
                       ('a set inheriting from itself', "sets[0].inherit: a set can't take its own moves"),
                       ('an unknown set', "sets[1].inherit: no set 'nope'"),
                       ('for_now naming its own set', "sets[1].choose[0].for_now: a set can't take its own moves"),
                       ('an inherit that is no id', 'sets[2].inherit: the id of another set')):
        has('forms rules: %s is a problem' % what, probs, want)
    check('forms rules: an override may inherit from a set of its base file', ma.check_rules(dict(bad, extends='asbr', parts=[], pick=[], choose=[], sets=[{'id': 'two', 'inherit': 'x'}])), [])


# ---------------------------------------------------------------- the C# reader and the Mapper's own files
def test_csharp(fx, exp, anim_import):
    bin_dir = os.environ.get('MOVESET_MAPPER_BIN')
    if not bin_dir:
        print('skip the C# cross-check (MOVESET_MAPPER_BIN not set)')
        return
    exe = os.path.join(bin_dir, 'MapperTest.exe')
    import numpy as np
    for name in sorted(exp['files']):
        path = os.path.join(fx, name)
        d = json.loads(subprocess.run(['mono', exe, 'dump', path], capture_output=True, text=True, check=True).stdout)
        info = mm.fbx_info(path)
        check('C# %s: bones, parents, meshes, signature' % name,
              ([(b['name'], b['parent']) for b in d['bones']], d['meshes'], d['signature']),
              ([(b['name'], b['parent']) for b in info['bones']], info['meshes'], info['signature']))
        check('C# %s: clips' % name, [(c['name'], c['frames'], c['fps'], c['curves']) for c in d['clips']],
              [(c['name'], c['frames'], c['fps'], c['curves']) for c in info['clips']])
        if anim_import is None:
            continue
        for c in d['clips']:
            sc = anim_import.read_fbx(path, c['name'])
            times = np.array([sc.span[0] + f / sc.fps for f in c['frames_sampled']])
            near('C# %s %s: start (s) as anim_import' % (name, c['name']), c['start'], sc.span[0], 1e-9)
            worst, where = 0.0, ''
            for n in sc.nodes.values():
                mine = np.array(d['clips'][[x['name'] for x in d['clips']].index(c['name'])]['locals'][n.names[0]]).reshape(-1, 4, 4)
                theirs = n.local(times)
                dif = float(np.abs(mine - theirs).max())
                if dif > worst:
                    worst, where = dif, n.names[0]
            near('C# %s %s: every model\'s local matrix at %d frames as anim_import (worst: %s)' % (
                name, c['name'], len(times), where or '-'), worst, 0, 1e-4)
        sc = anim_import.read_fbx(path, d['clips'][0]['name'])
        rest = sc.rest_worlds(list(sc.nodes))
        worst = max(float(np.abs(np.array(d['rest_world'][n.names[0]]).reshape(4, 4) - rest[n.id]).max())
                    for n in sc.nodes.values())
        near('C# %s: rest world matrices as anim_import' % name, worst, 0, 1e-4)
    # the C# skinning against tools/fbx_preview.py's (the converter's reference) on a triangle model posed by another
    # file's skeleton; MOVESET_MAPPER_SKIN_CHECK=MODEL.fbx:ANIM.fbx:FRAME[,...] adds real files (local only)
    pairs = [(os.path.join(fx, 'skinned', 'prop_model.fbx'), os.path.join(fx, 'skinned', 'anims', 'wave@prop_rig.fbx'), 7)]
    for item in filter(None, os.environ.get('MOVESET_MAPPER_SKIN_CHECK', '').split(',')):
        mp, ap, fr = item.rsplit(':', 2)
        pairs.append((mp, ap, float(fr)))
    import fbx_preview as fp
    for mp, ap, fr in pairs:
        d = json.loads(subprocess.run(['mono', exe, 'skin', mp, ap, repr(fr)], capture_output=True, text=True, check=True).stdout)
        sc, an = fp.Scene(mp), fp.Scene(ap)
        theirs = {it['name']: it['pos'] for it in fp.pose(sc, fp.meshes(sc), an, fr)}
        worst = max(float(np.abs(np.array(d[n]).reshape(-1, 3) - theirs[n]).max()) for n in theirs)
        near('C# skin of %s posed by %s at frame %g as tools/fbx_preview.py (%d meshes)' % (
            os.path.basename(mp), os.path.basename(ap), fr, len(theirs)), worst, 0, 1e-3)
    # the hitboxes of a clip's rate data: the C# placement against tools/fbx_preview.py's hitbox_world (the converter's
    # own), on the fixture's wave (its "character"-space sphere and box) and MOVESET_MAPPER_HITBOX_CHECK=ANIM.fbx:F[:F...][,...]
    # (converted game files, local only); centres within 0.05 cm, the box's axes and half sizes
    checks = [(os.path.join(fx, 'skinned', 'anims', 'wave.fbx'), [2.0, 4.0, 6.0])]
    for item in filter(None, os.environ.get('MOVESET_MAPPER_HITBOX_CHECK', '').split(',')):
        parts = item.split(':')
        checks.append((parts[0], [float(x) for x in parts[1:]]))
    for ap, frames in checks:
        d = json.loads(subprocess.run(['mono', exe, 'hitboxes', ap] + [repr(f) for f in frames], capture_output=True, text=True,
                                      check=True).stdout)
        with open(os.path.splitext(ap)[0].split('@')[0] + '.json') as f:
            sets = json.load(f)['rate_sets']
        an = fp.Scene(ap)
        rest = an.worlds()
        worst, n, missing = 0.0, 0, []
        for fr in frames:
            w = fp.posed_worlds(an, an, fr)
            for si, rs in enumerate(sets):
                for hb in rs['hitboxes']:
                    if hb.get('space', 'character') != 'character' or not fp.live(hb, fr):
                        continue
                    key = '%d#%d' % (si, hb['id'])
                    if key not in d.get('%g' % fr, {}):
                        missing.append('%s@%g' % (key, fr))
                        continue
                    c, ax, half = fp.hitbox_world(an, w, rest, dict(hb, half_size=hb.get('half_size') or [0, 0, 0]))
                    mine = d['%g' % fr][key]
                    worst = max(worst, float(np.abs(np.array(mine['centre']) - c).max()))
                    if 'axes' in mine:
                        worst = max(worst, float(np.abs(np.array(mine['axes']).T - ax).max()) * 100,
                                    float(np.abs(np.array(mine['half']) - half).max()))
                    n += 1
        check('hitboxes of %s: every live one placed' % os.path.basename(ap), missing, [])
        near('hitboxes of %s at %s: C# = fbx_preview.hitbox_world (%d boxes; worst %.2g cm)' % (
            os.path.basename(ap), ', '.join('%g' % f for f in frames), n, worst), worst, 0, 0.05)
    # the mapping files the C# tests write (mapper_test.cs: FX/out/)
    rc = subprocess.run(['mono', exe, fx], capture_output=True, text=True)
    check('C# tests: exit 0', rc.returncode, 0)
    print('      ' + (rc.stdout.strip().splitlines() or ['(no output)'])[-1])
    r = mm.check(os.path.join(fx, 'out', 'testport.mapping.json'))
    check('the C# mapping: no errors, no warnings', (r.errors, r.warnings), ([], []))
    has('the C# mapping: summary', r.summary, 'slots: 5 from the source, 1 keep the base, 20 undecided, 1 new')
    has('the C# mapping: its notes asked', r.questions, 'body/E01ThrowF notes: A command grab? (ask)')
    with open(os.path.join(fx, 'out', 'testport.mapping.json')) as f:
        cm = json.load(f)
    check('the C# mapping: key order', list(cm)[:9],
          ['format', 'version', '_comment', 'name', 'base', 'bonemap', 'defaults', 'sources', 'slots'])
    r = mm.check(os.path.join(fx, 'out', 'skinned.mapping.json'))
    check('the C# mapping with a model and an extra model: no errors, no warnings', (r.errors, r.warnings), ([], []))
    with open(os.path.join(fx, 'out', 'skinned.mapping.json')) as f:
        sm = json.load(f)
    check('the C# mapping: the source\'s model and the extra models', (sm['sources'][0].get('model'), sm.get('models')),
          ('../skinned/model.fbx', ['../skinned/prop_model.fbx']))
    r = mm.check(os.path.join(fx, 'out', 'auto.mapping.json'))
    check('the C# auto-mapped mapping: no errors, no warnings', (r.errors, r.warnings), ([], []))
    has('the C# auto-mapped mapping: its "auto" records counted', r.summary, 'auto-map suggestions:')
    r = mm.check(os.path.join(fx, 'out', 'sets.mapping.json'))
    check('the C# mapping with move sets: no errors', r.errors, [])
    has('the C# mapping with move sets: the other set counted', r.summary, 'move set stand_on (Stand on): 1 from the source, 1 keep the base')
    # the auto-map: the C# engine prints what the Python one does, on the fixtures (testbase) and with every Smash slot
    folder = os.path.join(fx, exp['automap']['folder'])
    rules = ma.load_rules(os.path.join(ma.RULES_DIR, 'asbr.json'))
    facts = ma.folder_facts(folder, rules)
    runs = [([folder, 'base=' + os.path.join(fx, 'base', 'testbase')], ma.base_slots(os.path.join(fx, 'base', 'testbase')))]
    every = ([{'folder': 'body', 'key': k, 'script': k, 'new': False} for k in ma.SMASH_SLOTS] +
             [{'folder': 'bodyresult', 'key': k, 'script': k, 'new': False} for k in ma.RESULT_SLOTS])
    runs.append(([folder, 'slots=' + ','.join(x['folder'] + ':' + x['key'] for x in every)], every))
    over = os.path.join(override_rules(fx), 'asbr_test.json')
    runs.append(([folder, 'rules=' + over, 'slots=' + ','.join(x['folder'] + ':' + x['key'] for x in every)], every))
    runs.append(([folder, 'rules=' + over, 'slots=' + ','.join(x['folder'] + ':' + x['key'] for x in every), 'set=alt'], every))
    for args, slots in runs:
        rc = subprocess.run(['mono', exe, 'automap'] + args, capture_output=True, text=True, encoding='utf-8')
        rs = ma.load_resolved(args[1][6:]) if args[1].startswith('rules=') else rules
        st = [a[4:] for a in args if a.startswith('set=')]
        mine = [ma.line(s) for s in ma.suggest(rs, ma.folder_facts(folder, rs), slots, st[0] if st else None)]
        check('automap: C# = Python (%d slots, %s%s)' % (len(slots), args[1].split('=')[0], ', set ' + st[0] if st else ''),
              rc.stdout.splitlines(), mine)
    # (v0.5.1) the Stand: C# = Python for both sets, the parts on the slots
    srules = os.path.join(fx, exp['stand']['rules'])
    sfolder = os.path.join(fx, exp['stand']['folder'])
    sr = ma.load_resolved(srules)
    sslots = ma.base_slots(os.path.join(fx, 'base', 'testbase'))
    for st in (None, 'stand_on'):
        rc = subprocess.run(['mono', exe, 'automap', sfolder, 'rules=' + srules, 'base=' + os.path.join(fx, 'base', 'testbase')] +
                            (['set=' + st] if st else []), capture_output=True, text=True, encoding='utf-8')
        mine = [ma.line(s) for s in ma.suggest(sr, stand_facts(fx, exp, sr), sslots, st)]
        check('automap with a Stand: C# = Python (%s)' % (st or 'main'), rc.stdout.splitlines(), mine)
    # (v0.5.2) two forms: the pair maps, inherit (a chain), for_now, a pick's own parts: C# = Python for every set, with
    # testbase's slots and with every Smash slot
    frules = os.path.join(fx, exp['forms']['rules'])
    ffolder = os.path.join(fx, exp['forms']['folder'])
    fr = ma.load_resolved(frules)
    ff = forms_facts(fx, exp, fr)
    for slots_arg, fslots in ((['base=' + os.path.join(fx, 'base', 'testbase')], ma.base_slots(os.path.join(fx, 'base', 'testbase'))),
                              (['slots=' + ','.join(x['folder'] + ':' + x['key'] for x in every)], every)):
        for st in (None, 'stand_on', 'half'):
            rc = subprocess.run(['mono', exe, 'automap', ffolder, 'rules=' + frules] + slots_arg + (['set=' + st] if st else []),
                                capture_output=True, text=True, encoding='utf-8')
            mine = [ma.line(s) for s in ma.suggest(fr, ff, fslots, st)]
            check('automap with two forms: C# = Python (%d slots, %s)' % (len(fslots), st or 'main'), rc.stdout.splitlines(), mine)
            if st == 'stand_on' and len(fslots) > 100:
                check('automap with two forms: every Smash slot: some inherited, some for now', (sum(1 for x in mine if '(same as Stand off)' in x) > 40,
                                                                                               sum(1 for x in mine if 'for now as in Stand off' in x) > 10), (True, True))
    r = mm.check(os.path.join(fx, 'out', 'stand_forms.mapping.json'))
    check('the C# mapping with two forms: no errors, no warnings', (r.errors, r.warnings), ([], []))
    has('the C# mapping with two forms: Stand on\'s inherited slots counted', r.summary,
        "move set stand_on (Stand on): 0 from the source, 0 keep the base, 11 the same as another set's (built once), 14 undecided")
    has('the C# mapping with two forms: the motions built once', r.summary, 'motions to build: 2 from the source, once each (12 slots of other sets are the same as one of them, or as a kept one)')
    with open(os.path.join(fx, 'out', 'stand_forms.mapping.json')) as f:
        fm = json.load(f)
    check('the C# mapping with two forms: same_as follows Half to main', mm.same_as(fm)[('half', 'body', 'F00DamageHi1')], ('main', 'body', 'F00DamageHi1'))
    r = mm.check(os.path.join(fx, 'out', 'stand.mapping.json'))
    check('the C# mapping with slot parts: no errors, no warnings', (r.errors, r.warnings), ([], []))
    has('the C# mapping with slot parts: counted', r.summary, 'slot parts (a Stand\'s clips / borrowed moves, shown with their slot; the build makes the slot\'s own clips): 3')
    names = ma.SMASH_SLOTS + ma.RESULT_SLOTS + ['AppealSR', 'SpecialAirHiFall', 'FinalStart', 'FinalAirEnd', 'Finalx', 'Wait9']
    rc = subprocess.run(['mono', exe, 'friendly', ','.join(names)], capture_output=True, text=True, encoding='utf-8')
    check('friendly names: C# SlotGroups.Friendly = moveset_automap.friendly (%d)' % len(names),
          rc.stdout.splitlines(), ['%s\t%s' % (n, ma.friendly(n)) for n in names])
    check('the C# mapping: the Python checker\'s mapping keys are what the Mapper writes',
          sorted(cm['slots']['body']['C03AttackS4S']), sorted(['name', 'use', 'pieces', 'length', 'yaw', 'height', 'hold', 'notes']))


def main():
    tmp = tempfile.mkdtemp(prefix='mm_test_')
    try:
        fx = os.path.join(tmp, 'fx')
        exp = fixtures(fx)
        test_fbx_info(fx, exp)
        ai = test_other_readers(fx, exp)
        test_groups()
        test_base(fx, exp)
        test_mappings(fx)
        test_automap(fx, exp)
        test_parts(fx, exp)
        test_forms(fx, exp)
        test_csharp(fx, exp, ai)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%d failed' % failed)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
