"""(1.9) Where a part is in game, when its files don't say: parts the stage's own code places and poses.

A stage part is drawn where its files put it: its vertices (a still model), its bones' rest (model.vbn) and its own
animation (animation/<folder>/*.omo), its model.xmb's layer. A **skinned** part (meshes weighted to several bones: a
character) with **no animation of its own** has none of that: its stage's code shows it, places it and plays an
animation from another folder on it. Smashville's guests are so (v288: the stage's guest code around `0x025CFDF4`
(the animation's name made with `%s%s`), its table at `0x102FC65C`: `stage/melee/XVillage/animation/dys_common_set`
and the motion names `_wait`,
`_hear`, `_clap`, `_walk`, `_run`, `_sleep`, `_sit`, `_pose_wait`, `_Monban_wait`, `%s%s` with the guest's folder
(`dys_GUEST_..._set`); an animation folder no model has, which the editor keeps as files). Drawn as their files say,
such parts stand in their rest pose at the skeleton's rest place (the stage's origin), all on top of each other: not
where the game shows them. The editor hides them by default (the scene tree's hidden list: Show brings them back),
says why in the scene tree and the checks, and warns what a stage clone does with them: the game's generic stage draws
every model folder of the stage, so on a clone they would stand there in game too (delete them: a deleted part is kept
as a hidden model).

(1.10) Smashville's guests, traced to their places (v288; Smashville is kind 0x26, class 0x025CC17C): its stage params
`param/XVillage_stdat.bin` (deserializer 0x025CBF60: words at +0, lists at +0x48 / +0x5C / +0x70, words at +0x84, a
list at +0xA0, words at +0xB4) hold the guests: +0x48 a list of 39 entries (0x24 bytes: an index, the model folder's
name, the motion rate (model +0xF8), a height offset, a third value), +0x5C which of the 12 motions (the table at
0x102FC65C: `_wait`, `_hear`, `_clap`, `_komari`, `_musu`, `_niko`, `_walk`, `_run`, `_sleep`, `_sit`, `_pose_wait`,
`_Monban_wait`) each may play, +0x70 25 sets of 8 guests (-1 none: a match shows one set), +0xA0 the 8 places (x, y,
z: behind the stage, z -42 to -74). A guest goes to its place (0x025CFFF4: params +0xAC [slot], its world matrix the
place with y + its height offset, turned about y by 0x025CFD0C: 0 at rest, toward the point 0x104FA998 when it looks),
posed with `animation/dys_common_set/dys_common_set<motion>.omo` (the name `%s%s` at 0x025CFE68, 0x025CFDF4;
0x025CFEE0 loads it, 0x0330A314 plays it) at its rate. The editor draws the guests of one set (VILLAGE_SET, the
first: Properties can't choose yet) where the game puts them, in their first allowed motion; the other guests hidden
(not in that match). Smashville's other parts were checked for the same problem: the balloons (dyr_BalloonA..C) are
hidden at the start and flown by its code (0x025CDDB4: identity matrix, +0x118 |= 0x80020000, visibility off); the
skies, taxis, window / stage / platform lights are shown by the clock in 5 periods (lists at 0x102FC598..0x102FC5EC,
light_set_param_01..05); the UFO and Mr. Resetti (dyr_UFO_set, dyr_perio_set: 0x102FC6DC / 0x102FC6E8) are event
objects; each of them has its own animation folder, which the editor plays, so none stands at the origin.
"""
import numpy as np
import struct

from . import formats as FM

VILLAGE_MOTIONS = ['_wait', '_hear', '_clap', '_komari', '_musu', '_niko', '_walk', '_run', '_sleep', '_sit',
                   '_pose_wait', '_Monban_wait']
VILLAGE_ANIM = 'dys_common_set'
VILLAGE_SET = 0


def village(doc):
    """(1.10) Smashville's guests from its stage params (`param/<name>_stdat.bin`, as 0x025CBF60 reads them), or None
    when the stage has none: {'guests': [(index, folder, rate, y offset, third)], 'motions': [[0 / 1] * 12],
    'sets': [[guest index or -1] * 8], 'places': [(x, y, z)] * 8}"""
    from .gimmicks import stdat_tokens
    raw = doc.files.get('param/%s_stdat.bin' % doc.name)
    if not raw or not any(n.startswith('dys_GUEST_') for n in doc.parts):
        return None
    try:
        tk = stdat_tokens(raw)
        i = 0
        while i < len(tk) and tk[i][0] != 0x20:
            i += 1
        n = tk[i][1]
        i += 1
        guests = []
        for _ in range(n):
            g = tk[i:i + 5]
            if g[1][0] != 8:
                return None
            guests.append((int(g[0][1]), g[1][1], float(g[2][1]), float(g[3][1]), float(g[4][1])))
            i += 5

        def lists():
            nonlocal i
            m = tk[i][1]
            i += 1
            out = []
            for _ in range(m):
                k = tk[i][1]
                out.append([int(v) for _t, v in tk[i + 1:i + 1 + k]])
                i += 1 + k
            return out
        motions = lists()
        sets = lists()
        while i < len(tk) and tk[i][0] != 0x20:
            i += 1
        m = tk[i][1]
        i += 1
        places = [tuple(float(tk[i + 3 * j + c][1]) for c in range(3)) for j in range(m)]
        return {'guests': guests, 'motions': motions, 'sets': sets, 'places': places}
    except (IndexError, ValueError, KeyError):
        return None


def guest_poses(doc, which=None):
    """(1.10) {guest folder: (place matrix 4x4 (rows), motion name, rate)} of the set shown (VILLAGE_SET), and the
    folders of the guests it doesn't show; ({}, []) on another stage"""
    v = village(doc)
    if v is None:
        return {}, []
    sets = v['sets']
    if which is None:                    # (1.11) the set chosen in View > Smashville's guests (kept with the project)
        which = village_set(doc)
    k = which % max(1, len(sets))
    shown = {}
    for slot, gi in enumerate(sets[k] if sets else []):
        if gi < 0 or gi >= len(v['guests']) or slot >= len(v['places']):
            continue
        _idx, folder, rate, dy, _third = v['guests'][gi]
        if folder not in doc.parts:
            continue
        flags = v['motions'][gi] if gi < len(v['motions']) else []
        mi = next((j for j, f in enumerate(flags) if f), 0)
        x, y, z = v['places'][slot]
        m = [[1.0, 0.0, 0.0, x], [0.0, 1.0, 0.0, y + dy], [0.0, 0.0, 1.0, z], [0.0, 0.0, 0.0, 1.0]]
        shown[folder] = (m, VILLAGE_MOTIONS[mi] if mi < len(VILLAGE_MOTIONS) else '_wait', rate)
    others = sorted(g[1] for g in v['guests'] if g[1] in doc.parts and g[1] not in shown)
    return shown, others


def village_set(doc):
    """(1.11) the guest set the editor shows (View > Smashville's guests; the first by default)"""
    try:
        return int(doc.scene.data.get('view', {}).get('village_set', VILLAGE_SET))
    except (TypeError, ValueError, AttributeError):
        return VILLAGE_SET


# ---------------------------------------------------------------- (1.13) 75m (XDonkey): what its code places and moves
# Its stage class's table of places (0x02569104: stage +0x12A8 ...; the floats at 0x1006E728 ...):
# +0x12A8 Donkey Kong's place (-91.5, 152.0, -9.0) (its object 0x0256EDB8 for model id 7, the table 0x102FBDF8, placed
#   with vtable +0xCC at 0x02569A30);
# +0x12C0 / +0x12CC, +0x12D8 / +0x12E4 the two lift rails (x -91.507 and -11.507, from y 147.5 down to -4.0, z 0);
# the six lifts (StageXDonkeyAshibaA ... F, 0x02569668 -> 0x0256FF9C, the class 0x0256FE60, vtable 0x1006F8CC): A, B, C
#   on the first rail with the phases 1, 1/3, 2/3 (0x1006E7B8 / 7BC / 7C0), D, E, F on the second with -1/3, -2/3, -1
#   (0x1006E7C4 / 7C8 / 7CC) (vtable +0xA4 at 0x0256991C: object +0x50); speed: the stage's params +0x1180 (its
#   stdat's 17th value, 0.3 a frame; the code's default 0.2 at 0x1006E6D8). Each frame (0x0256FFFC): the first frame
#   places it (state 0: phase > 0, the rail's foot + |phase| x its length; < 0, its top - ...); then (state 1) a
#   positive phase climbs, a negative one goes down, speed x the frame rate (fmadds / fnmsubs at 0x02570200 /
#   0x02570218); past the rail's end (0x02570234 / 0x02570250) the lift is hidden (its model and its ground off),
#   put back at the rail's other end, and waits (state 2) a timer of 1.0 (0x1006F8C0, less the frame rate a frame:
#   0x02570078) before it shows and moves again.
# The ladders' places: pairs.XDONKEY_LADDERS (0x0256A630's ten records).
XDONKEY_DK = (-91.5, 152.0, -9.0)
XDONKEY_RAILS = (((-91.507, 147.5, 0.0), (-91.507, -4.0, 0.0)), ((-11.507, 147.5, 0.0), (-11.507, -4.0, 0.0)))
XDONKEY_LIFTS = ((0, 1.0), (0, 1.0 / 3.0), (0, 2.0 / 3.0), (1, -1.0 / 3.0), (1, -2.0 / 3.0), (1, -1.0))
XDONKEY_SPEED = 0.2                      # the code's default (0x1006E6D8); the stage's stdat gives 0.3
XDONKEY_SPEED_TOKEN = 16
XDONKEY_WAIT = 1.0
XDONKEY_CODE = {
    'stc_StgDonkey_Elevator_set': 'its six lifts, moved by the stage\'s code (traced: placement.py, 0x0256FFFC)',
    'stc_StgDonkey_DonkeyKong_set': 'Donkey Kong, placed by the stage\'s code at (-91.5, 152, -9) (0x02569A30)',
    'dyr_StgDonkey_Fireball_set': 'the fire, moved by the stage\'s code along its waypoints (stage +0x13F8 ...: not '
                                  'traced): not shown',
    'stc_StgDonkey_Suuji_set': 'the score\'s digits, drawn by the stage\'s code at y 195 (stage +0x12F0 ...): not shown',
    'stc_StgDonkey_Score_800_set': 'the 800 points shown by the stage\'s code when an item is taken: not shown'}


def xdonkey_speed(doc):
    from . import gimmicks as GM
    for rel, b in doc.files.items():
        if rel.lower().endswith('xdonkey_stdat.bin'):
            try:
                tk = GM.stdat_tokens(b)
                return float(tk[XDONKEY_SPEED_TOKEN][1])
            except Exception:       # noqa: BLE001
                break
    return XDONKEY_SPEED


class XDonkeyLifts:
    """75m's six lifts frame by frame as its code moves them (float32 as the game's single-precision maths): [(x, y,
    z) or None (hidden)] a frame; frame 0 is the match's first (the lifts placed)"""

    def __init__(self, speed):
        self.speed = np.float32(speed)
        self.state = []
        for rail, ph in XDONKEY_LIFTS:
            top, foot = XDONKEY_RAILS[rail]
            ln = np.float32(top[1] - foot[1])
            y = np.float32(foot[1]) + ln * np.float32(abs(ph)) if ph > 0 else np.float32(top[1]) - ln * np.float32(
                abs(ph))
            self.state.append([rail, ph, np.float32(y), 1, np.float32(0.0)])
        self.frames = [self._snap()]

    def _snap(self):
        out = []
        for rail, _ph, y, st, _t in self.state:
            out.append(None if st == 2 else (XDONKEY_RAILS[rail][0][0], float(y), 0.0))
        return out

    def _step(self):
        for s in self.state:
            rail, ph, y, st, t = s
            top, foot = XDONKEY_RAILS[rail]
            t = max(np.float32(t - np.float32(1.0)), np.float32(0.0))
            if st == 1:
                y = np.float32(y + self.speed) if ph > 0 else np.float32(y - self.speed)
                if (ph > 0 and y > np.float32(top[1])) or (ph < 0 and y < np.float32(foot[1])):
                    y = np.float32(foot[1] if ph > 0 else top[1])
                    t, st = np.float32(XDONKEY_WAIT), 2
            elif st == 2 and t == 0:
                st = 1
            s[2], s[3], s[4] = y, st, t
        self.frames.append(self._snap())

    def at(self, frame):
        frame = max(0, min(int(frame), 216000))
        while len(self.frames) <= frame:
            self._step()
        return self.frames[frame]

    def period(self, k=0):
        """the frames between two starts of lift k (its climb / fall and its wait)"""
        seen = []
        f = 1
        while len(seen) < 3 and f < 20000:
            a, b = self.at(f - 1)[k], self.at(f)[k]
            if a is None and b is not None:
                seen.append(f)
            f += 1
        return seen[1] - seen[0] if len(seen) >= 2 else None


def xdonkey(doc):
    """{part: stage_pose} of 75m's parts its code places / moves, as traced (only on 75m itself: a stage clone runs
    the game's generic stage, which draws every model where its files put it)"""
    if getattr(doc, 'name', '') != 'XDonkey':
        return {}
    from . import pairs as PR
    out = {}
    for n, (x, y, _w, _h) in PR.XDONKEY_LADDERS.items():
        if n in doc.parts:
            out[n] = {'matrix': _tr(x, y, 0.0), 'omo': None, 'why': 'a ladder its code places at (%g, %g) '
                      '(0x0256A630\'s record)' % (x, y)}
    if 'stc_StgDonkey_DonkeyKong_set' in doc.parts:
        out['stc_StgDonkey_DonkeyKong_set'] = {'matrix': _tr(*XDONKEY_DK), 'omo': None,
                                               'why': XDONKEY_CODE['stc_StgDonkey_DonkeyKong_set']}
    if 'stc_StgDonkey_Elevator_set' in doc.parts:
        lifts = XDonkeyLifts(xdonkey_speed(doc))
        out['stc_StgDonkey_Elevator_set'] = {
            'instances': lambda f, lifts=lifts: [None if p is None else _tr(*p) for p in lifts.at(f)],
            'lifts': lifts, 'omo': None, 'why': XDONKEY_CODE['stc_StgDonkey_Elevator_set'] +
            ' at %g a frame' % float(lifts.speed)}
    return out


TRACK_WHY = ('moved by the stage\'s own code, as the game moves it: its code (v288) run in an emulator for %d frames '
             '(%.0f s), the timeline plays and loops it; fixed random seed, no fighters, no items%s')


def track_poses(doc):
    """(1.14) {part: stage_pose} of the parts the stage's preview track moves, hides or copies (doc.preview_track:
    stagesim.Track; only on the vanilla stage itself: a stage clone runs the game's generic stage)"""
    tr = getattr(doc, 'preview_track', None)
    if tr is None or getattr(doc, 'clone', None) or not tr.frames:
        return {}
    out = {}
    for n, copies in tr.parts().items():
        if n not in doc.parts:
            continue
        if not tr.moved(n) and len(copies) < 2:
            continue
        note = '' if tr.status == 'ok' else ' (the emulation %s)' % tr.status
        out[n] = {'instances': (lambda f, n=n, tr=tr: _track_at(doc, tr, n, f)), 'omo': None, 'track': True,
                  'copies': len(copies), 'why': TRACK_WHY % (tr.frames, tr.frames / 60.0, note)}
    return out


def _track_at(doc, tr, n, f):
    """(1.16) the track's models of the folder at the played frame; none shown while a form / event switched off in
    the Forms panel holds it (forms.hidden_parts)"""
    got = tr.at(n, f)
    if got and n in getattr(doc, 'forms_hidden', ()):
        return [None] * len(got)
    return got


def _tr(x, y, z):
    return [[1.0, 0.0, 0.0, float(x)], [0.0, 1.0, 0.0, float(y)], [0.0, 0.0, 1.0, float(z)], [0.0, 0.0, 0.0, 1.0]]


def apply(doc):
    """(1.10) the guests of the set shown get their place and pose (part.stage_pose: the place matrix and the shared
    animation's .omo): the renderer draws them there. (1.13) 75m's ladders, Donkey Kong and lifts where its code puts
    them (xdonkey)"""
    shown, _others = guest_poses(doc)
    try:
        xd = xdonkey(doc)
    except Exception:               # noqa: BLE001
        xd = {}
    tp = track_poses(doc)
    for n, p in doc.parts.items():
        p.stage_pose = None
        if n in tp and not p.keyed and n not in shown:     # (1.14) the stage's own code, emulated (stagesim.py);
            p.stage_pose = tp[n]                           # Smashville's guests keep 1.10's poses (their animation)
            continue
        if n in xd and not p.keyed:
            p.stage_pose = xd[n]
            continue
        if n in shown and not p.keyed:
            m, motion, rate = shown[n]
            rel = 'animation/%s/%s%s.omo' % (VILLAGE_ANIM, VILLAGE_ANIM, motion)
            data = doc.files.get(rel)
            if data is None and motion != '_wait':
                rel = 'animation/%s/%s_wait.omo' % (VILLAGE_ANIM, VILLAGE_ANIM)
                data = doc.files.get(rel)
            p.stage_pose = {'matrix': m, 'omo': data, 'motion': rel.rsplit('/', 1)[-1], 'rate': rate}
    return shown


def shared_animations(doc):
    """the stage's animation folders that no model folder has (posed onto other parts by its code)"""
    out = set()
    for rel in doc.files:
        bits = rel.split('/')
        if len(bits) == 3 and bits[0] == 'animation' and bits[1] not in doc.parts:
            out.add(bits[1])
    return sorted(out)


def code_placed(doc):
    """{part name: why} of the parts whose place and pose in game come from the stage's code, not its files ((1.10)
    Smashville's guests: drawn where its code puts them, the set shown; the others hidden, not in that match)"""
    out = {}
    shared = shared_animations(doc)
    shown, others = guest_poses(doc)
    tracked = track_poses(doc)                     # (1.14) drawn where the emulated code puts them
    tracked = {n: v for n, v in tracked.items() if n not in shown}
    from . import bake as BK                        # (1.16) parts a bake placed: their files carry it
    done = BK.baked(doc)
    tracked.update({n: True for n in done})
    for n in others:
        out[n] = ('a guest of Smashville not in the set the editor shows (its code shows one of its 25 sets of 8 guests '
                  'a match: XVillage_stdat.bin)')
    for n, p in sorted(doc.parts.items()):
        if n in shown or n in out or n in tracked:
            continue
        if p.keyed or not p.files.get('model.nud') or not p.files.get('model.vbn'):
            continue
        if p.animation() is not None:
            continue
        try:
            skinned = bool(FM.nud_skin(p.files['model.nud'])) and len(p.bones()) > 1
        except Exception:           # noqa: BLE001
            continue
        if not skinned:
            continue
        why = ('a skinned model (meshes weighted to its %d bones) with no animation of its own: the stage\'s own code '
               'shows it, places it and poses it' % len(p.bones()))
        if shared:
            why += ' (with the stage\'s shared animation%s %s)' % ('s' if len(shared) > 1 else '', ', '.join(shared))
        out[n] = why
    if getattr(doc, 'name', '') == 'XDonkey':         # (1.13) 75m's parts its code moves that aren't traced yet
        for n in ('dyr_StgDonkey_Fireball_set', 'stc_StgDonkey_Suuji_set', 'stc_StgDonkey_Score_800_set'):
            if n in doc.parts and n not in tracked:
                out.setdefault(n, XDONKEY_CODE[n])
    from . import variants as VR                     # (1.12) helpers, event overlays, animated parts at the origin
    for f in (VR.helpers, VR.overlays, VR.at_origin):
        try:
            for n, why in f(doc).items():
                if n in tracked:         # (1.16) placed / shown by the track (1.14: at_origin only)
                    continue
                out.setdefault(n, why)
        except Exception:           # noqa: BLE001
            pass
    return out


NOT_IN_MATCH = 'a guest of Smashville'
HELPER_WHY = 'a render helper'


def severity(why):
    """(1.16) 'info' for a part that isn't a placement problem: a Smashville guest of another set (not in this match),
    a render helper (the renderer draws it as a pass; never drawn in the editor); 'warning' for the others"""
    return 'info' if why.startswith(NOT_IN_MATCH) or why.startswith(HELPER_WHY) else 'warning'


def generic_stage(doc):
    """(1.16) a game stage whose kind has no class of its own (its track says so): the game draws it with its generic
    stage, every part where its files put it, as the editor does: nothing is code-placed"""
    tr = getattr(doc, 'preview_track', None)
    return bool(tr is not None and not getattr(doc, 'clone', None) and
                str(getattr(tr, 'status', '')).startswith('the stage\'s kind has no class'))


GENERIC_WHY = ('the game draws this stage with its generic stage (its kind has no class of its own): where its files put '
               'it, as the editor shows it')


def unresolved(doc):
    """(1.16) {part: why} of the code-placed parts whose place in game the editor can't resolve (code_placed less the
    notes: severity 'info'; none on a stage the game draws with its generic stage)"""
    if generic_stage(doc):
        return {}
    return {n: w for n, w in code_placed(doc).items() if severity(w) == 'warning'}


def default_hidden(doc):
    """the scene ids hidden by default when a stage opens with no saved tree"""
    return ['part:' + n for n in code_placed(doc)]
