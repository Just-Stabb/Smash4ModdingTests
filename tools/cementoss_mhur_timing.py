#!/usr/bin/env python3
"""MHUR's own timing for Cementoss's clips (fighters/cementoss/README.md "v2.2: MHUR's timing"): from the cooked
montages and sequences (MHUR's raw Character/Ch101/Animation/**.uasset, read with tools/ue4_cooked.py), the play
rate over time (the sequence's RateScale x the montage segment's AnimPlayRate x the time-stretch notify states
ANS_AttackAnimSpeed `_defaultRate`), the sections (loops), and the notifies Smash needs (ANS_Attack hit windows,
ANS_AttackComboInputSpan / AN_AttackComboChain combo windows, AN_ReturnToNormal / AN_AttackEnd, projectile / wall
notifies), so a clip plays in Smash at MHUR's real speed (60 fps).

  python3 tools/cementoss_mhur_timing.py dump ANIM_DIR [OUT.json]      (OUT: fighters/cementoss/mhur_timing.json)
  python3 tools/cementoss_mhur_timing.py report [TIMING.json]

ANIM_DIR: MHUR's raw .../Character/Ch101/Animation (uasset / uexp). The JSON holds numbers only (times, rates,
names): it is committed, the game files are not. Times are in the clip's own seconds (MHUR's 30 fps frames / 30).

Functions (the motion builder and the checks use them): real(clip, t) seconds of real play to clip time t;
smash_frame(clip, t, start) = 60 x (real(t) - real(start)); clip_time(clip, r) the inverse.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT = os.path.join(ROOT, 'fighters', 'cementoss', 'mhur_timing.json')
KEEP = ('ANS_Attack', 'ANS_AttackComboInputSpan', 'AN_AttackComboChain', 'AN_ReturnToNormal', 'AN_AttackEnd',
        'BP_ProjectileNotify2_C', 'AN_ProjectileNotify_C', 'AN_AttackDedicatedEvent', 'AN_SetEnableAttackLanding',
        'ANS_AttackChase', 'AN_AttackSetSpeedH')


def _props(path):
    sys.path.insert(0, HERE)
    import ue4_cooked as U
    return U.dump_package(U.Package(path))


def read_clip(adir, sub, name):
    """{len, rate, sections, segments, speed: [[t0, t1, rate]], notes: [[name, t, dur, props]]} of clip `name`
    (its montage when there is one, else its sequence)"""
    seq_path = os.path.join(adir, sub, name + '.uasset')
    mon_path = os.path.join(adir, sub, name + '_Montage.uasset')
    out = {'montage': os.path.exists(mon_path), 'sections': [], 'segments': [], 'speed': [], 'notes': []}
    if os.path.exists(seq_path):
        for e in _props(seq_path):
            if e['class'] == 'AnimSequence':
                p = e['properties']
                out['len'] = p.get('SequenceLength')
                out['frames'] = p.get('NumFrames')
                out['rate'] = p.get('RateScale', 1.0)
    if not out['montage']:
        return out
    exps = {e['name']: e for e in _props(mon_path)}
    mon = next(e['properties'] for e in exps.values() if e['class'] == 'AnimMontage')
    out['montage_rate'] = mon.get('RateScale', 1.0)
    out['montage_len'] = mon.get('SequenceLength')
    for s in mon.get('CompositeSections', {}).get('items', []):
        out['sections'].append([s.get('SectionName'), s.get('NextSectionName'), round(s.get('LinkValue', 0.0), 4)])
    for t in mon.get('SlotAnimTracks', {}).get('items', []):
        for sg in t.get('SlotAnim', t).get('AnimTrack', {}).get('AnimSegments', {}).get('items', []):
            out['segments'].append([str(sg.get('AnimReference')).split('.')[-1], sg.get('AnimStartTime'),
                                    sg.get('AnimEndTime'), sg.get('AnimPlayRate'), sg.get('StartPos')])
    for n in mon.get('Notifies', {}).get('items', []):
        nm = n.get('NotifyName')
        t = round(n.get('LinkValue', n.get('EndLink', {}).get('LinkValue', 0.0)), 4)
        du = round(n.get('Duration', 0.0), 4)
        ref = n.get('NotifyStateClass') or n.get('Notify') or ''
        props = exps.get(ref.split(':')[-1], {}).get('properties', {}) if ref else {}
        if nm == 'ANS_AttackAnimSpeed':
            out['speed'].append([t, round(t + du, 4), props.get('_defaultRate', 1.0)])
        elif nm in KEEP:
            keep = {k: v for k, v in props.items() if k in ('_attackParam', '_generatorDataName', '_eventId', '_flag',
                                                            '_radius', '_height')}
            out['notes'].append([nm, t, du, keep])
    out['speed'].sort()
    out['notes'].sort(key=lambda x: x[1])
    return out


def clips_used(plan_path=os.path.join(ROOT, 'fighters', 'cementoss', 'motions.json')):
    plan = json.load(open(plan_path))
    names = set()
    for v in plan.values():
        if isinstance(v, dict):
            for e in v.values():
                if isinstance(e, dict):
                    for p in e.get('pieces', []):
                        if ':' not in p[0]:
                            names.add(p[0])
    return sorted(names | {'sa011_AttackUniqueAir1_1'})


def dump(adir, out=DEFAULT):
    res = {}
    for name in clips_used():
        sub = name[:2]
        if not os.path.exists(os.path.join(adir, sub, name + '.uasset')):
            continue
        res[name] = read_clip(adir, sub, name)
    json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
    return res


_CACHE = {}


def load(path=DEFAULT):
    if path not in _CACHE:
        _CACHE[path] = json.load(open(path))
    return _CACHE[path]


def rate_at(c, t):
    """the play rate at clip time t: the sequence's RateScale x the montage's x its segment's x the time stretch"""
    r = c.get('rate', 1.0) * c.get('montage_rate', 1.0)
    for t0, t1, k in c.get('speed', []):
        if t0 <= t < t1:
            r *= k
    return r


def real(clip, t, timing=None):
    """seconds of real play from clip time 0 to t"""
    c = (timing or load())[clip]
    edges = sorted({0.0, t} | {x for s in c.get('speed', []) for x in s[:2] if x < t})
    total = 0.0
    for a, b in zip(edges, edges[1:]):
        if b > t:
            b = t
        if b > a:
            total += (b - a) / rate_at(c, (a + b) / 2)
    return total


def clip_time(clip, r, timing=None):
    """the clip time reached after r seconds of real play"""
    lo, hi = 0.0, 100.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if real(clip, mid, timing) < r:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def smash_frame(clip, t, start=0.0, timing=None):
    """the Smash frame (60 fps) of clip time t in a motion that starts at clip time `start`"""
    return 60.0 * (real(clip, t, timing) - real(clip, start, timing))


def report(path=DEFAULT):
    tm = load(path)
    for name, c in sorted(tm.items()):
        n = c.get('len') or 0
        print('%-28s len %.3f s (%s frames at 30) rate %s x %s; time stretch %s -> %.1f Smash frames' % (
            name, n, c.get('frames'), c.get('rate', 1.0), c.get('montage_rate', 1.0), c.get('speed') or '-',
            smash_frame(name, n, 0.0, tm)))
        for nm, t, du, p in c.get('notes', []):
            print('    %-26s %.3f (+%.3f) -> Smash frame %.1f%s %s' % (
                nm, t, du, smash_frame(name, t, 0.0, tm),
                ' - %.1f' % smash_frame(name, t + du, 0.0, tm) if du else '', json.dumps(p, ensure_ascii=False)))
        if c.get('sections') and len(c['sections']) > 1:
            print('    sections %s' % c['sections'])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['dump']:
        r = dump(a[1], a[2] if len(a) > 2 else DEFAULT)
        print('%d clips' % len(r))
    elif a[:1] == ['report']:
        report(a[1] if len(a) > 1 else DEFAULT)
    else:
        sys.exit(__doc__)
