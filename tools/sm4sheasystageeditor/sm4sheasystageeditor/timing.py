"""What plays over time in a stage, for the timeline: each element with the length of its loop and where its timing
comes from.

From the files (the editor plays them, each looping on its own length, all at the game's 60 frames a second):
- a part's bone animation (animation/<part>/*.omo: its frame count);
- a part's material animation (model.mta: colour / opacity curves, UV scrolling, texture swaps, visibility);
- the stage's lighting (animation/light.bin: a record every 3 frames);
- the ambient sound sequence (sound/sequence.bin: sounds started at given frames, a loop point): listed and marked on
  the timeline, not played (the editor plays no sound).
Set by the game's code, not by the files (listed as such, not guessed): a dyr_ part without an animation (its stage's
code moves it), the stage's effects (effect/: placed and timed by code), the stage's own gimmicks (param/*_stdat.bin
holds their parameters). A stage clone is the game's generic stage: it plays every dyr_ folder's animation from the
match's start and loops it; a vanilla stage's own code may start some of them itself (Kongo Jungle 64's barrel)."""
import struct

from . import keyframes as KF


class Element:
    def __init__(self, label, length, source, kind, markers=(), note='', spans=()):
        self.label, self.length, self.source, self.kind = label, int(length), source, kind
        self.markers = list(markers)       # frames to mark (texture swaps, sounds, visibility changes)
        self.note = note
        self.spans = list(spans)           # (1.16) [(f0, f1, title)] of a stage's forms / events (kind 'spans')

    @property
    def by_game(self):
        return self.kind == 'game'


def sequence(data):
    """sound/sequence.bin ('SQB\0', little-endian as the game's: entries of 16 bytes from 0x1C: sound id, 1, frame
    (16-bit), zeros; id -2: the loop, at its frame): [(frame, sound id)], loop frame or None"""
    if not data or data[:4] != b'SQB\0':
        return [], None
    out, loop = [], None
    o = 0x1C
    while o + 8 <= len(data):
        sid, one, frame = struct.unpack('<iHH', data[o:o + 8])
        if sid == -2:
            loop = frame
        elif sid not in (0, -1) and one == 1:
            out.append((frame, sid))
        o += 16
    return out, loop


def elements(doc, lights=None, models=None):
    """[Element]: models {part name: render.PartModel} (for their animations' lengths)"""
    out = []
    if lights is not None and lights.kind == 'animated':
        out.append(Element('Lighting (day / night)', lights.frames, lights.source, 'data',
                           note='light sets 0-15 and the fighters\' lights, a record every %d frames' % lights.step))
    elif lights is not None and lights.kind == 'static':
        out.append(Element('Lighting', 0, lights.source, 'static', note='fixed: no light animation in the files'))
    for name, p in doc.parts.items():
        pm = (models or {}).get(name)
        an = pm.anim if pm is not None else p.animation()
        if an is not None and p.keyed and KF.count(p.keys):
            a = p.keys
            L = a['length']
            marks = KF.all_frames(a)
            if a['mode'] == 'pingpong':
                marks = sorted(set(marks) | {2 * L - f for f in marks})
            out.append(Element('%s: keys (%s)' % (name, KF.MODE_TITLES[a['mode']]), KF.loop_length(an.frames),
                               'animation/%s/ (your keys)' % name, 'data', marks,
                               note='%d key(s), %d frames%s' % (KF.count(a), L, ', there and back' if
                                                                a['mode'] == 'pingpong' else '')))
        elif an is not None:
            # (1.5) the game loops an .omo every frame count - 1 frames (its last frame = its first: keyframes.py)
            out.append(Element('%s: animation' % name, KF.loop_length(an.frames), 'animation/%s/' % name, 'data',
                               note='bones %d; %d frames in the file, the game loops every %d' % (
                                   len(an.nodes), an.frames, KF.loop_length(an.frames))))
        if p.files.get('model.mta'):
            from .render import mta_entries
            mats, vis = mta_entries(p.files['model.mta'], p.texture_ids())
            kinds = set()
            markers = []
            length = 0
            for e in mats.values():
                length = max(length, e['frames'])
                for k, w in (('final', 'colour'), ('eff', 'fade'), ('uv', 'UV scroll'), ('pattern', 'texture swaps')):
                    if e.get(k):
                        kinds.add(w)
                if e.get('pattern'):
                    markers += [f for f, _t in e['pattern'][2]]
            for frames, keys in vis.values():
                length = max(length, frames)
                kinds.add('visibility')
                markers += [f for f, _s in keys]
            if kinds:
                out.append(Element('%s: material (%s)' % (name, ', '.join(sorted(kinds))), length,
                                   'model/%s/model.mta' % name, 'data', sorted(set(markers))[:200]))
        sp = getattr(p, 'stage_pose', None) or {}
        if sp.get('track'):                      # (1.14) its stage's code, emulated: the preview track
            continue
        if an is None and p.dynamic:
            out.append(Element('%s: moves' % name, 0, 'stage code', 'game',
                               note='a dyr_ part with no animation in the files: its stage\'s code moves it'))
    tr = getattr(doc, 'preview_track', None)
    if tr is not None and tr.frames and not getattr(doc, 'clone', None):
        n = sum(1 for p in doc.parts.values() if (getattr(p, 'stage_pose', None) or {}).get('track'))
        if n or tr.grounds:
            out.append(Element('Stage code (emulated): %d part(s)%s' % (
                n, ', %d collision(s)' % len(tr.grounds) if tr.grounds else ''), tr.length, 'the stage\'s code (v288)',
                'data', note='its own code run in an emulator: fixed random seed, no fighters, no items; %s' % (
                    'loops at the end' if tr.status == 'ok' else tr.status)))
        out += form_elements(doc, tr)
    seq = doc.files.get('sound/sequence.bin')
    if seq:
        ev, loop = sequence(seq)
        if ev:
            out.append(Element('Ambient sounds (not played)', loop or max(f for f, _s in ev) + 1, 'sound/sequence.bin',
                               'data', [f for f, _s in ev], note='%d sound(s) started on frames' % len(ev)))
    if any(p.anims for p in doc.parts.values()):
        out.append(Element('When the animations start', 0, 'stage code', 'game',
                           note='a stage clone plays them from the match\'s start and loops them; the original stage\'s '
                                'own code may start some itself'))
    if any(r.startswith('effect/') for r in doc.files):
        out.append(Element('Effects', 0, 'effect/', 'game', note='the always-on ones play from frame 0 (drawn in the '
                                                                   'game view); the rest started by the stage\'s code'))
    if any(r.endswith('_stdat.bin') for r in doc.files):
        out.append(Element('Stage gimmicks', 0, 'param/*_stdat.bin', 'game',
                           note='hazards and events of the original stage: its own code (a clone has none)'))
    return out


def length(els):
    """the timeline's length: the longest element that has one (at least 60 frames)"""
    return max([e.length for e in els if e.kind == 'data'] + [60])


def form_elements(doc, tr):
    """(1.16) the stage's forms and its events / transitions as labelled spans on the timeline (played frames: the
    forms switched off left out), each starting frame marked"""
    from . import forms as FO
    c = getattr(doc, '_forms_cache', None)
    ents = c[1] if c is not None and c[0][0] == id(tr) else FO.entries(doc, tr)
    out = []
    off = set(FO.off_keys(doc))
    for label, kinds in (('Forms (the stage\'s code)', ('form',)), ('Events (the stage\'s code)',
                                                                   ('event', 'transition'))):
        spans = []
        for e in ents:
            if e.kind not in kinds or e.key in off:
                continue
            for a, b in e.spans:
                pa, pb = tr.played(a), tr.played(b)
                if pb > pa:
                    spans.append((pa, pb, e.title))
        if spans:
            out.append(Element(label, tr.length, 'stagesim / forms.py', 'spans', [a for a, _b, _t in spans],
                               note='%d span(s)' % len(spans), spans=sorted(spans)))
    return out