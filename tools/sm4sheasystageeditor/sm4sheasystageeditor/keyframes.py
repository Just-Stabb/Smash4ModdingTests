"""(1.5) Keyframes on your own stage parts: position / rotation / scale keys on a part's bones, eased segments, a length
and a play mode, written as the part's .omo, the animation the game plays for a model folder.

What the game does (v288, read in its code):
- Every model of a stage gets its folder's animation: the stage's model pass (0x0315A970) loads, for each model,
  `animation/<folder>/`'s .omo (0x0315A678: the model's path with /model/ replaced by /animation/) and gives the model
  a motion player (0x03158A70), whose loop flag is set on there unconditionally (0x03158A2C: player +0x36, model
  +0xFC). Only a stage's own code turns it off (0x03159458); the generic stage every new slot runs (StageBaseCafe,
  StageBaseEnd) never calls it (its whole static call graph, 7 calls deep). So in a stage clone **every part's
  animation loops**; nothing in the files picks loop / once / ping-pong (no flag in the .omo header, whose bytes 8-11
  are a date, nor in model.xmb). One-shot can't be written; ping-pong is baked into the frames (forward, then back).
- The loop: each update adds the frame rate (1) to the frame (0x03308ED0); when it reaches the frame count - 1 it is
  set back to 0. The last frame of the file is never shown: the game's own looping parts repeat their first frame
  there (Kongo Jungle 64's platforms: 500 frames, a 499-frame loop; Battlefield's: 7201 frames, 7200). The editor
  writes an animation of length L as L + 1 frames, the last = the first (ping-pong: 2L + 1).
- The .omo reader (0x036CC7D8: 'OMO ', version 1 / 3, the node table, constants and frames at +0x14 / +0x18 /
  +0x1C; 0x036CC984: a node's frame: its position / rotation / scale bits and track types) reads the layout Smash
  Forge's OMO and the game's own stage parts use; the editor writes the stage parts' kind of node (Battlefield's
  0x07087201): position interpolated (16-bit over a range), rotation interpolated (type 5: x, y, z of the quaternion,
  w worked out) or constant (7), scale interpolated (0x081) or constant (0x201).

(1.9) Once and events: Sm4shCloneTool 2.8 (stage_anim_asm.py) plays a stage clone's part once or from an event with
the game's own model calls (Kongo Jungle 64's barrel's one-shot model: its bones' and materials' loop off and stop at
their end, 0x0315949C / 0x03159458 / 0x031593D8 / 0x03159364; held stopped until it starts, then frame 0 and played,
0x031593FC / 0x0315871C / 0x031592B4). A part's play settings are a general point of the collision file,
`_tag_ANMnnnn_<folder>` (x the event, y its value, z 1 once), which the editor writes from the keys' `start` and mode.
Once: the game stops at the last frame (frame count - 1), so a once animation of length L is written as L + 1 frames
whose last is the keys' value at L (held). Material keys (colour gain NU_finalColorGain, effect gain NU_effColorGain,
rgba) and visibility keys (a mesh shown / hidden) are written as the part's model.mta, the material animation the game
plays with the model (same frames as the .omo).

A key is [frame, [x, y, z], ease]: frame a whole number from 0 to the length; the value an offset from the bone's rest
(position: added, in its parent's units; rotation: degrees about x, y, z, turned in that order (Rz Ry Rx, the
skeleton's own order) after the rest's; scale: times the rest's); ease the segment from that key to the next: linear,
in, out, inout, step. The animation (a part's `keys`, plain JSON kept in the undo snapshots and the project notes):
{'version': 1, 'length': L, 'mode': 'loop' | 'pingpong', 'pivot': [x, y, z], 'bones': {bone: {'pos' | 'rot' | 'scl':
[key, ...]}}}; (1.9) 'materials': {material hash (8 hex digits): {'final' | 'eff': [[frame, [r, g, b, a], ease]]}},
'visibility': {mesh name: [[frame, [1 shown / 0 hidden], 'step']]}, 'start': {'event', 'value', 'preview'} (when it
starts; the preview frame of an event the editor can't see), 'number' (its `_tag_ANM` number).
"""
import bisect
import copy
import math
import struct

import numpy as np

from . import _paths  # noqa: F401
from . import formats as FM
import omo as O  # noqa: E402

VERSION = 1
DEFAULT_LENGTH = 120
MAX_FRAMES = 65535                        # the .omo's frame count is 16 bits
EASES = ('linear', 'in', 'out', 'inout', 'step')
EASE_TITLES = {'linear': 'Linear', 'in': 'Ease in', 'out': 'Ease out', 'inout': 'Ease in-out', 'step': 'Step (hold)'}
MODES = ('loop', 'pingpong', 'once')
GAME_MODES = MODES                        # (1.9) once too: Sm4shCloneTool 2.8 turns the loop off (the game's own calls)
MODE_TITLES = {'loop': 'Loop', 'pingpong': 'Ping-pong (baked)', 'once': 'Once (holds its last frame)'}
ONCE_WHY = ('the game loops every stage part\'s animation unless a stage\'s own code turns the loop off: Sm4shCloneTool '
            '2.8 does that on a stage clone (rebuild with it)')
CHANNELS = ('pos', 'rot', 'scl')
CHANNEL_TITLES = {'pos': 'Position', 'rot': 'Rotation', 'scl': 'Scale', 'final': 'Colour gain', 'eff': 'Effect gain'}
UNITS = {'pos': 'units', 'rot': 'degrees', 'scl': 'times', 'final': 'r, g, b, a', 'eff': 'r, g, b, a',
         'vis': '1 shown, 0 hidden'}
DEFAULT = {'pos': (0.0, 0.0, 0.0), 'rot': (0.0, 0.0, 0.0), 'scl': (1.0, 1.0, 1.0), 'final': (1.0, 1.0, 1.0, 1.0),
           'eff': (1.0, 1.0, 1.0, 1.0), 'vis': (1.0,)}
# (1.9) material and visibility keys: a target 'mat:XXXXXXXX' (a material hash) with channels 'final' / 'eff', the target
# 'vis' with a channel per mesh name
MAT_CHANNELS = ('final', 'eff')
MAT_PROPS = {'final': 'NU_finalColorGain', 'eff': 'NU_effColorGain'}
VIS = 'vis'
# (1.9) when the animation starts (Sm4shCloneTool 2.8's events: the `_tag_ANM` point's x)
EVENTS = ('start', 'time', 'area', 'platform', 'hazard', 'anim', 'item',     # (1.10) 6: an item touches area n
          'logic')                                                       # (1.11) 7: started by the Logic tab's rules
EVENT_CODES = {e: i for i, e in enumerate(EVENTS)}
EVENT_TITLES = {'start': 'At the match\'s start', 'time': 'After a time (seconds)',
                'area': 'When a fighter touches area n', 'platform': 'When a fighter lands on platform n',
                'hazard': 'When a 1.8 hazard is set off (its code)', 'anim': 'When animation n ends',
                'item': 'When an item touches area n', 'logic': 'When the Logic tab\'s rules start it'}
PREVIEW = 60                              # the preview frame of an event the editor can't see (a fighter, a hazard)
# the .omo header after 'OMO ': version 1 / 3 (the reader checks it), a date (Nov 30, 12:00: the game's own files have
# their own dates there; nothing reads it), 2 (as every game file)
HEAD = struct.pack('>HHBBBBH', 1, 3, 11, 30, 12, 0, 2)
# what the game's reader (0x036CC984) takes for each track: (flags >> 18) & 0x3F position, (flags >> 12) & 0x3F
# rotation, (flags >> 6) & 0x3F scale (types: 2 interpolated, 8 constant; rotation 5 interpolated, 7 constant)
GAME_TRACK_TYPES = {'pos': (1, 2, 8), 'rot': (5, 6, 7, 9, 10), 'scl': (1, 2, 8)}


class KeyError_(Exception):
    pass


# ---------------------------------------------------------------- the data
def new(length=DEFAULT_LENGTH, mode='loop', pivot=(0.0, 0.0, 0.0)):
    return {'version': VERSION, 'length': int(length), 'mode': mode, 'pivot': [float(v) for v in pivot], 'bones': {}}


def width(ch):
    """how many numbers a key of the channel holds"""
    return len(DEFAULT['vis' if ch not in DEFAULT else ch])


def store(anim, target, create=False):
    """(1.9) the {channel: keys} of a target: a bone's name, 'mat:XXXXXXXX' (a material), 'vis' (the meshes)"""
    if target == VIS:
        if create:
            return anim.setdefault('visibility', {})
        return anim.get('visibility') or {}
    if isinstance(target, str) and target.startswith('mat:'):
        if create:
            return anim.setdefault('materials', {}).setdefault(target[4:].upper(), {})
        return (anim.get('materials') or {}).get(target[4:].upper()) or {}
    if create:
        return anim.setdefault('bones', {}).setdefault(target, {})
    return anim.get('bones', {}).get(target) or {}


def channel_default(ch):
    return DEFAULT.get(ch, DEFAULT['vis'])


def start(anim):
    """(1.9) {'event', 'value', 'preview'} of the animation (the match's start when it has none)"""
    st = dict(anim.get('start') or {})
    ev = st.get('event') if st.get('event') in EVENTS else 'start'
    return {'event': ev, 'value': float(st.get('value', 0.0) or 0.0), 'preview': int(st.get('preview', PREVIEW) or 0),
            'restart': bool(st.get('restart'))}


def restarts(anim):
    """(1.10) whether its animation starts again from frame 0 each time its event comes again (Sm4shCloneTool 2.9: the
    `_tag_ANM` point's z bit 1); the match's start comes once"""
    st = start(anim)
    return st['restart'] and st['event'] != 'start'


def needs_point(anim):
    """(1.9) whether the game needs the part's `_tag_ANM` point: once, or a start other than the match's"""
    return anim.get('mode') == 'once' or start(anim)['event'] != 'start'


def mat_keyed(anim):
    return any(any(ch.values()) for ch in (anim.get('materials') or {}).values()) or \
        any((anim.get('visibility') or {}).values())


def clean(anim):
    """a valid animation from what a project file holds (missing / wrong fields get their defaults), or None"""
    if not isinstance(anim, dict):
        return None
    out = new(anim.get('length', DEFAULT_LENGTH) if isinstance(anim.get('length'), int) else DEFAULT_LENGTH,
              anim.get('mode') if anim.get('mode') in MODES else 'loop', anim.get('pivot') or (0, 0, 0))
    out['length'] = max(1, min(max_length(out['mode']), out['length']))
    def good_keys(keys, n):
        good = []
        for k in keys if isinstance(keys, list) else ():
            try:
                f, v, e = int(k[0]), [float(x) for x in k[1]][:n], k[2] if k[2] in EASES else 'linear'
            except (TypeError, ValueError, IndexError):
                continue
            if len(v) == n and 0 <= f <= out['length']:
                good.append([f, v, e])
        return sorted(good, key=lambda k: k[0])
    for bone, chans in (anim.get('bones') or {}).items():
        if not isinstance(chans, dict):
            continue
        for ch, keys in chans.items():
            if ch not in CHANNELS:
                continue
            good = good_keys(keys, 3)
            if good:
                out['bones'].setdefault(str(bone), {})[ch] = good
    for h, chans in (anim.get('materials') or {}).items():          # (1.9)
        if not isinstance(chans, dict):
            continue
        for ch, keys in chans.items():
            good = good_keys(keys, 4) if ch in MAT_CHANNELS else []
            if good:
                out.setdefault('materials', {}).setdefault(str(h).upper(), {})[ch] = good
    for mesh, keys in (anim.get('visibility') or {}).items():
        good = good_keys(keys, 1)
        if good:
            out.setdefault('visibility', {})[str(mesh)] = good
    if isinstance(anim.get('start'), dict):
        out['start'] = start(anim)
    if isinstance(anim.get('number'), int) and anim['number'] > 0:
        out['number'] = anim['number']
    return out


def max_length(mode):
    """the longest animation the .omo's 16-bit frame count can hold: L + 1 frames, ping-pong 2L + 1"""
    return (MAX_FRAMES - 1) // 2 if mode == 'pingpong' else MAX_FRAMES - 1


def keys(anim, bone, ch):
    return store(anim, bone).get(ch) or []


def _all_stores(anim):
    """[(target, {channel: keys})] of every keyed target: bones, materials, the visibility"""
    out = list(anim.get('bones', {}).items())
    out += [('mat:' + h, chans) for h, chans in (anim.get('materials') or {}).items()]
    if anim.get('visibility'):
        out.append((VIS, anim['visibility']))
    return out


def count(anim):
    return sum(len(v) for _t, chans in _all_stores(anim) for v in chans.values())


def keyed_bones(anim):
    return [b for b, chans in anim.get('bones', {}).items() if any(chans.values())]


def all_frames(anim, bone=None):
    """the frames that have a key (of a bone, or of any)"""
    out = set()
    for b, chans in _all_stores(anim):
        if bone is None or b == bone:
            for ks in chans.values():
                out.update(k[0] for k in ks)
    return sorted(out)


def put(anim, bone, ch, frame, value, ease='linear'):
    """a key (a key on that frame replaced)"""
    if bone == VIS:
        ease = 'step'                     # shown / hidden: held to the next key
    elif ch not in (MAT_CHANNELS if str(bone).startswith('mat:') else CHANNELS):
        raise KeyError_('no channel %r' % ch)
    if ease not in EASES:
        raise KeyError_('no easing %r (%s)' % (ease, ', '.join(EASES)))
    f = int(round(frame))
    if not 0 <= f <= anim['length']:
        raise KeyError_('frame %d is outside the animation (0 to its length, %d)' % (f, anim['length']))
    n = 1 if bone == VIS else width(ch)
    v = [float(x) for x in (value if hasattr(value, '__len__') else [value])][:n]
    if len(v) != n or not all(math.isfinite(x) for x in v):
        raise KeyError_('a key needs %s' % ('one number' if n == 1 else '%d numbers' % n))
    if bone == VIS:
        v = [1.0 if v[0] >= 0.5 else 0.0]
    ks = store(anim, bone, create=True).setdefault(ch, [])
    ks[:] = [k for k in ks if k[0] != f]
    ks.append([f, v, ease])
    ks.sort(key=lambda k: k[0])


def remove(anim, bone, ch, frame):
    ks = keys(anim, bone, ch)
    ks[:] = [k for k in ks if k[0] != int(frame)]
    _prune(anim)


def _prune(anim):
    for b in list(anim['bones']):
        for ch in list(anim['bones'][b]):
            if not anim['bones'][b][ch]:
                del anim['bones'][b][ch]
        if not anim['bones'][b]:
            del anim['bones'][b]
    mats = anim.get('materials')
    if mats is not None:
        for h in list(mats):
            for ch in list(mats[h]):
                if not mats[h][ch]:
                    del mats[h][ch]
            if not mats[h]:
                del mats[h]
        if not mats:
            del anim['materials']
    vis = anim.get('visibility')
    if vis is not None:
        for m in list(vis):
            if not vis[m]:
                del vis[m]
        if not vis:
            del anim['visibility']


# ---------------------------------------------------------------- easing and values
def ease(kind, t):
    """the eased fraction of a segment at t (0 .. 1): linear t; in t^2; out 1 - (1 - t)^2; in-out t^2 doubled to the
    middle then mirrored; step 0 (the key's value is held to the next key)"""
    t = min(1.0, max(0.0, float(t)))
    if kind == 'in':
        return t * t
    if kind == 'out':
        return 1.0 - (1.0 - t) * (1.0 - t)
    if kind == 'inout':
        return 2.0 * t * t if t < 0.5 else 1.0 - 2.0 * (1.0 - t) * (1.0 - t)
    if kind == 'step':
        return 0.0
    return t


def value(anim, bone, ch, frame):
    """a channel's value (3 numbers: the offset from the rest) at a key frame (0 .. length; fractions too). Before the
    first key / after the last: in Loop mode the segment from the last key runs on to the first key one length later
    (eased as the last key says), so the animation joins up; otherwise the first / last key's value is held. No keys:
    the channel's default (no offset)"""
    ks = keys(anim, bone, ch)
    if not ks:
        return np.array(channel_default(ch) if bone != VIS else DEFAULT['vis'], dtype=np.float64)
    f = float(frame)
    L = anim['length']
    loop = anim.get('mode', 'loop') == 'loop' and len(ks) > 1
    frames = [k[0] for k in ks]
    i = bisect.bisect_right(frames, f) - 1
    if i < 0:
        if not loop:
            return np.array(ks[0][1], dtype=np.float64)
        a, b, fa, fb = ks[-1], ks[0], ks[-1][0] - L, ks[0][0]
    elif i >= len(ks) - 1:
        if not loop or ks[-1][0] == f:
            return np.array(ks[-1][1], dtype=np.float64)
        a, b, fa, fb = ks[-1], ks[0], ks[-1][0], ks[0][0] + L
    else:
        a, b, fa, fb = ks[i], ks[i + 1], ks[i][0], ks[i + 1][0]
    if fb <= fa:
        return np.array(a[1], dtype=np.float64)
    u = ease(a[2], (f - fa) / (fb - fa))
    return np.asarray(a[1], dtype=np.float64) + (np.asarray(b[1], dtype=np.float64) - np.asarray(a[1])) * u


def written_frames(anim):
    """the .omo's frame count: L + 1 (its last frame = its first, as the game's looping parts: the game never shows
    it; (1.9) once: the keys' value at L, where the game stops), ping-pong 2L + 1 (forward, then back)"""
    L = anim['length']
    return 2 * L + 1 if anim.get('mode') == 'pingpong' else L + 1


def key_frame(anim, k):
    """the key frame (0 .. L) the .omo's frame k shows: ping-pong's second half back from L; the last frame of a loop
    (k = L, which the game never shows: it loops to 0 there) is frame 0, as the game's own looping parts have it"""
    L = anim['length']
    if anim.get('mode') == 'pingpong' and k > L:
        return 2 * L - k
    if k >= L and anim.get('mode', 'loop') == 'loop':
        return 0
    return k


def game_frame(anim_frames, frame):
    """the .omo frame the game shows at a frame of the match (its loop: frame count - 1; see the docstring)"""
    n = int(anim_frames)
    if n <= 1:
        return 0
    return int(frame) % (n - 1)


def loop_length(anim_frames):
    """how many frames the game's loop of an .omo of anim_frames frames lasts"""
    return max(1, int(anim_frames) - 1)


# ---------------------------------------------------------------- the bones' transforms
def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def local(bone, dpos, drot, dscl):
    """(position, quaternion x y z w, scale) of a bone's local transform: its rest with a key's offsets"""
    p = [float(bone.pos[i]) + float(dpos[i]) for i in range(3)]
    q = quat_mul(FM.euler_quat(bone.rot), FM.euler_quat([math.radians(float(a)) for a in drot]))
    s = [float(bone.scl[i]) * float(dscl[i]) for i in range(3)]
    return p, q, s


def pose(anim, bones, frame):
    """{bone index: (pos, quat, scale)} of the keyed bones at a key frame (exact: the keys, not the .omo)"""
    out = {}
    for i, b in enumerate(bones):
        if b.name in anim['bones']:
            out[i] = local(b, value(anim, b.name, 'pos', frame), value(anim, b.name, 'rot', frame),
                           value(anim, b.name, 'scl', frame))
    return out


def worlds(anim, bones, frame):
    """[4x4 world] per bone at a key frame, from the keys themselves (the editor's exact reference for the .omo)"""
    ps = pose(anim, bones, frame)
    out = []
    for i, b in enumerate(bones):
        loc = FM.trs(*ps[i]) if i in ps else b.local()
        out.append(out[b.parent] @ loc if 0 <= b.parent < len(out) else loc)
    return out


# ---------------------------------------------------------------- the .omo
def bake(anim, bones):
    """the .omo bytes of the animation (None when it has no key): a node per keyed bone (in skeleton order), every
    frame of the file written (written_frames)"""
    names = [b.name for b in bones]
    keyed = [i for i, n in enumerate(names) if n in keyed_bones(anim)]
    if not keyed:
        return None
    n = written_frames(anim)
    om = O.Omo.__new__(O.Omo)
    om.head = HEAD
    om.frames = n
    om.nodes = []
    for i in keyed:
        b = bones[i]
        pos, rot, scl = [], [], []
        cache = {}
        for k in range(n):
            f = key_frame(anim, k)
            if f not in cache:
                cache[f] = local(b, value(anim, b.name, 'pos', f), value(anim, b.name, 'rot', f),
                                 value(anim, b.name, 'scl', f))
            p, q, s = cache[f]
            pos.append(tuple(p))
            rot.append(tuple(q))
            scl.append(tuple(s))
        O.set_node(om, b.hash & 0xFFFFFFFF, pos, rot, scl)
    return om.encode()


def omo_name(part):
    return '%s.omo' % part.name


def track_types(data):
    """[(hash, position type, rotation type, scale type)] of an .omo's nodes as the game's reader takes its flags"""
    nc, = struct.unpack('>H', data[14:16])
    no, = struct.unpack('>I', data[20:24])
    out = []
    for k in range(nc):
        f, h = struct.unpack('>II', data[no + 16 * k:no + 16 * k + 8])
        out.append((h, (f >> 18) & 0x3F if f & O.POS else None, (f >> 12) & 0x3F if f & O.ROT else None,
                    (f >> 6) & 0x3F if f & O.SCL else None))
    return out


def game_readable(data):
    """(ok, why) the header and the tracks the game's .omo reader takes (0x036CC7D8 / 0x036CC984)"""
    if data[:4] != b'OMO ':
        return False, 'not an .omo'
    if struct.unpack('>HH', data[4:8]) != (1, 3):
        return False, 'version %d.%d (the game reads 1.3 only)' % struct.unpack('>HH', data[4:8])
    nc, frames, fs = struct.unpack('>HHH', data[14:20])
    no, co, fo = struct.unpack('>III', data[20:32])
    if not (32 <= no <= co <= fo <= len(data)) or fo + frames * fs != len(data):
        return False, 'the node table / constants / frames don\'t add up'
    for h, pt, rt, st in track_types(data):
        for ch, t in (('pos', pt), ('rot', rt), ('scl', st)):
            if t is not None and t not in GAME_TRACK_TYPES[ch]:
                return False, 'node 0x%08X: %s track type %d' % (h, ch, t)
    return True, ''


# ---------------------------------------------------------------- making a part animatable
def bone_name_for(folder):
    n = folder
    for pre in ('dyr_', 'stc_'):
        if n.startswith(pre):
            n = n[len(pre):]
    return n or folder


def dyr_name(folder):
    """the folder name a keyed part gets: the game's animated parts are all dyr_ folders"""
    if folder.startswith('dyr_'):
        return folder
    if folder.startswith('stc_'):
        return 'dyr_' + folder[4:]
    return 'dyr_' + folder


def mesh_binds(part):
    """[(mesh index, bind, bone)] of the part's model"""
    d, _ = FM.unpack(part.files['model.nud'])
    return [(i, bind, bone) for i, (_o, _n, bind, bone, _p) in enumerate(FM.nud_layout(d))]


def needs_skeleton(part):
    """what making the part animatable changes: (a new one-bone skeleton, meshes to put on bone 0)"""
    bones = part.bones() if part.files.get('model.vbn') else []
    loose = [i for i, b, _bone in mesh_binds(part) if b not in (4, 8)] if part.files.get('model.nud') else []
    return not bones, loose


def centre(part, pm=None):
    """the middle of the part's model as drawn at rest (the default pivot); pm: its render.PartModel when there is one"""
    from .render import PartModel
    pm = pm if pm is not None else PartModel(part)
    lo, hi = pm.bounds(0)
    if not np.all(np.isfinite(lo)):
        return [0.0, 0.0, 0.0]
    return [float(v) for v in (lo + hi) / 2]


def give_skeleton(part, pivot):
    """the part's model on bones (in place), the game's animated parts' layout (Kongo Jungle 64's platforms): a
    one-bone skeleton when it has none (the bone at the pivot), and every mesh that isn't on a bone bound to bone 0
    (bind 8) with its vertices in that bone's space. A part whose skeleton had no mesh on it gets its first bone moved to
    the pivot (its rest turned / scaled as it was). Returns what was done, in words"""
    done = []
    bones = part.bones() if part.files.get('model.vbn') else []
    loose = [i for i, b, _bone in mesh_binds(part) if b not in (4, 8)]
    bound_any = len(loose) < len(mesh_binds(part))
    if not bones:
        name = bone_name_for(part.name)
        bones = [FM.Bone(name, -1, FM.bone_hash(name), 0, pivot)]
        done.append('a one-bone skeleton (bone %s at %.2f, %.2f, %.2f)' % ((name,) + tuple(pivot)))
    elif not bound_any:
        bones[0].pos = [float(v) for v in pivot]
        done.append('its bone %s moved to the pivot %.2f, %.2f, %.2f' % ((bones[0].name,) + tuple(pivot)))
    part.files['model.vbn'] = FM.vbn_write(bones)
    if loose:
        w0 = FM.bone_worlds(bones)[0]
        part.files['model.nud'] = FM.nud_transform(part.files['model.nud'], np.linalg.inv(w0), meshes=set(loose))
        part.files['model.nud'] = FM.nud_bind(part.files['model.nud'], loose, 8, 0)
        done.append('%d mesh(es) put on bone %s' % (len(loose), bones[0].name))
    return done


def as_json(anim):
    return copy.deepcopy(anim)


# ---------------------------------------------------------------- (1.9) material and visibility keys: the model.mta
MTA_UNK = 9                               # the MTA4 header's second word as the vendored writer gives it


def material_targets(part):
    """[(target 'mat:XXXXXXXX', label, shared)] of the part's materials by their NU_materialHash (the MTA's key):
    shared when other materials have the same hash (an import's are all 0: Animate with keys gives each its own)"""
    if not part.files.get('model.nud'):
        return []
    rows = FM.nud_material_hashes(part.files['model.nud'])
    count_ = {}
    for r in rows:
        count_[r[5]] = count_.get(r[5], 0) + 1
    out, seen = [], set()
    for mi, name, pi, k, _off, bits in rows:
        t = 'mat:%08X' % bits
        if t in seen:
            continue
        seen.add(t)
        out.append((t, '%s, polygon %d%s' % (name, pi, '' if k == 0 else ' (pass %d)' % k), count_[bits] > 1))
    return out


def mesh_names(part):
    if not part.files.get('model.nud'):
        return []
    d, _ = FM.unpack(part.files['model.nud'])
    names = []
    for _o, n, _b, _bo, _p in FM.nud_layout(d):
        if n not in names:
            names.append(n)
    return names


def unique_material_hashes(part):
    """the part's model.nud with every NU_materialHash of 0 or shared given its own (a CRC of the folder and the
    material's place, as a float's bits in 0x3F800000..0x407FFFFF: a plain number), so a material key moves one
    material; returns how many changed"""
    import zlib
    rows = FM.nud_material_hashes(part.files['model.nud'])
    seen, change = set(), {}
    for mi, _n, pi, k, off, bits in rows:
        if bits == 0 or bits in seen:
            c = zlib.crc32(('%s/%d/%d/%d' % (part.name, mi, pi, k)).encode())
            nb = 0x3F800000 + (c % 0x01000000)
            while nb in seen:
                nb += 1
            change[off] = nb
            bits = nb
        seen.add(bits)
    if change:
        part.files['model.nud'] = FM.nud_set_material_hashes(part.files['model.nud'], change)
    return len(change)


def bake_mta(anim, part):
    """the model.mta bytes of the material / visibility keys (None without any): every frame of the .omo's count
    (written_frames: the same clock as the bones'), colour / effect gains per material hash, visibility as the frames
    where a mesh's state changes"""
    import mta
    if not mat_keyed(anim):
        return None
    n = written_frames(anim)
    mats = []
    for h, chans in sorted((anim.get('materials') or {}).items()):
        props = []
        for ch in MAT_CHANNELS:
            if chans.get(ch):
                vals = [[float(x) for x in value(anim, 'mat:' + h, ch, key_frame(anim, k))] for k in range(n)]
                props.append(dict(name=MAT_PROPS[ch], values=vals))
        if props:
            mats.append(dict(name='%s_%s' % (part.name, h), hash=int(h, 16), props=props))
    vis = []
    for mesh, ks in sorted((anim.get('visibility') or {}).items()):
        if not ks:
            continue
        prev, out = None, []
        for k in range(n):
            v = 1 if value(anim, VIS, mesh, key_frame(anim, k))[0] >= 0.5 else 0
            if v != prev:
                out.append((k, v))
                prev = v
        vis.append((mesh, out))
    return mta.write(n, mats, rate=60, unk=MTA_UNK, vis=vis)
