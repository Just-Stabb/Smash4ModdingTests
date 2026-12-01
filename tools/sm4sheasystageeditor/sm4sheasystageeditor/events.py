"""(1.9) When each keyed part's animation starts and how it plays, for the editor's playback and for the game.

In game (Sm4shCloneTool 2.8, its stage_anim_asm.py; the internals notes, "Motion, part 3 (1.9)"): a part
whose animation plays once, or starts on an event, has a general point `_tag_ANMnnnn_<folder>` in the collision file:
x the event (0 the match's start, 1 after y seconds, 2 a fighter touches area y, 3 a fighter lands on platform y, 4 the
1.8 hazard of code y is set off, 5 animation y ends), y its value, z 1 when it plays once. The areas are general
rectangles `_tag_AREnnnn_<name>` (the game's water-off area, which tells who touches it: Port Town Aero Dive's
machines'), the platforms general points `_tag_STPnnnn_<link>` (the link's grounds call back on a landing: Mario
Maker's donut blocks'). The executable holds a waiting part stopped at frame 0 and starts it the frame its event comes;
a once part stops at its last frame (the game's own end of a one-shot animation).

In the editor: each keyed part has its own clock: frame 0 until it starts, then the timeline's frame less its start
(once: held at its last frame). A time is exact (seconds x 60); an area, a platform or a hazard is something the editor
can't see, so the part's `preview` frame stands for it; another animation's end is that one's start + its length (a
looping one never ends)."""
from . import keyframes as KF

AREA, PLATFORM, ANIM = 'ARE', 'STP', 'ANM'


def numbered(doc):
    """{animation number: part name} of the keyed parts"""
    return {p.keys.get('number'): n for n, p in doc.parts.items() if p.keyed and p.keys.get('number')}


def schedule(doc):
    """{part name: the timeline frame its animation starts on, or None (never: it waits for good)} of the keyed
    parts"""
    parts = {n: p for n, p in doc.parts.items() if p.keyed}
    num = numbered(doc)
    out = {}

    def start_of(n, seen):
        if n in out:
            return out[n]
        a = parts[n].keys
        st = KF.start(a)
        ev = st['event']
        if ev == 'start':
            s = 0
        elif ev == 'time':
            s = int(round(st['value'] * 60))
        elif ev == 'logic':                    # (1.11) the logic's preview clock (part_frame) starts it
            s = None
        elif ev == 'anim':
            other = num.get(int(st['value']))
            if other is None or other in seen:
                s = None
            else:
                s0 = start_of(other, seen | {other})
                oa = parts[other].keys
                s = None if s0 is None or oa.get('mode') != 'once' else s0 + oa['length']
        else:
            s = max(0, st['preview'])
        out[n] = s
        return s
    for n in parts:
        start_of(n, {n})
    return out


def part_frame(doc, name, frame, loop=True, sched=None):
    """(the frame the part's own animations show at the timeline's frame, loop): its clock (the timeline's frame
    less its start; 0 before it), not looped when it plays once"""
    from . import logic as LGX                  # (1.11) a part the Logic tab's rules start / stop: their clock
    sm = LGX.sim(doc)
    if sm is not None and name in sm.clock:
        st_ = sm.at(frame)['clock'].get(name)
        if st_ is not None:
            p = doc.parts.get(name)
            once = p is not None and (p.keyed and p.keys.get('mode') == 'once' or
                                      not p.keyed and getattr(p, 'clipset', None) and not p.clipset.get('loop', True))
            return int(st_[1]), (False if once else loop)
    p = doc.parts.get(name)
    if p is not None and not p.keyed and getattr(p, 'clipset', None) is not None:     # (1.13) a part's clip
        return frame, (loop if p.clipset.get('loop', True) else False)
    if p is None or not p.keyed:
        return frame, loop
    s = (sched if sched is not None else schedule(doc)).get(name, 0)
    if s is None:
        return 0, loop
    f = max(0, int(frame) - s)
    st = KF.start(p.keys)
    if KF.restarts(p.keys) and st['event'] == 'time' and st['value'] > 0:   # (1.10) again every y seconds
        f = f % max(1, int(round(st['value'] * 60)))
    if p.keys.get('mode') == 'once':
        return f, False
    return f, loop


def describe(doc, name):
    """a line saying when and how the part's animation plays"""
    p = doc.parts.get(name)
    if p is None or not p.keyed:
        return ''
    a = p.keys
    st = KF.start(a)
    ev, v = st['event'], st['value']
    when = {'start': 'from the match\'s start',
            'time': 'after %g s (frame %d)' % (v, int(round(v * 60))),
            'area': 'when a fighter touches area %d' % int(v),
            'platform': 'when a fighter lands on platform %d' % int(v),
            'hazard': 'when hazard %d is set off' % int(v),
            'anim': 'when animation %d (%s) ends' % (int(v), numbered(doc).get(int(v), 'missing')),
            'item': 'when an item touches area %d' % int(v),
            'logic': 'when the Logic tab\'s rules start it'}[ev]
    how = {'once': 'plays once and holds its last frame', 'pingpong': 'plays there and back, again and again',
           'loop': 'loops'}[a.get('mode', 'loop')]
    s = schedule(doc).get(name)
    pre = '' if ev in ('start', 'time', 'logic') else (' (previewed at frame %d)' % s if s is not None else ' (never starts in '
                                                                                                    'the preview)')
    again = ''
    if KF.restarts(a):                                                   # (1.10)
        again = (' It starts again from frame 0 every %g s.' % v if ev == 'time' else
                 ' It starts again from frame 0 each time the event comes again (the preview shows its first time).')
    return 'Starts %s%s, %s.%s' % (when, pre, how, again)
