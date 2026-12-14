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
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'sm4shclonetool'))
import moveset_mapper as mm  # noqa: E402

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
        test_csharp(fx, exp, ai)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%d failed' % failed)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
