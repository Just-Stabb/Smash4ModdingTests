#!/usr/bin/env python3
"""Reads and checks a Moveset Mapper mapping file (tools/MovesetMapper; docs/moveset-mapper.md "The mapping file").

  python3 tools/moveset_mapper.py MAPPING.json [--json] [--quiet]

Checks that everything the file names exists: the base fighter's model.vbn and motion folders, every source FBX file
and the clips (takes) it uses, every frame range inside its clip, the bone map's bones (in the FBX skeletons and the
base's model.vbn), every slot in the base's motion folders (or marked new). Prints a summary, then the errors (the
port can't be built from the file), the warnings and the question list for the user (undecided slots, unused clips,
undecided bones, the slots' notes). --json prints the same as one JSON object. Exit status 1 when there are errors.

Library use: check(path) -> Report (errors, warnings, questions, summary, mapping, bonemap, base, sources);
fbx_info(path) -> the FBX file's skeleton, meshes and clips; base_info(...) -> the base fighter's bones and slots;
slot_group(folder, key) -> the slot's group in the Mapper's list; (v0.5.2) same_as(mapping) -> the slots that are the
same as another move set's (use "inherit") and the slot each plays, motions(mapping) -> the motions the build writes,
once each.
"""
import hashlib
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

FORMAT = 'moveset-mapper'
BONEMAP_FORMAT = 'moveset-mapper-bonemap'
VERSION = 1
TICKS = 46186158000                     # FBX time units a second
FBX_FPS = {0: 30.0, 1: 120.0, 2: 100.0, 3: 60.0, 4: 50.0, 5: 48.0, 6: 30.0, 7: 30.0, 8: 29.97, 9: 29.97, 10: 25.0,
           11: 24.0, 12: 1000.0, 13: 23.976, 15: 96.0, 16: 72.0, 17: 59.94, 18: 119.88}
GROUPS = [('ground', 'Ground attacks'), ('smash', 'Smash attacks'), ('aerial', 'Aerials'), ('special', 'Specials'),
          ('throw', 'Grabs and throws'), ('movement', 'Movement'), ('damage', 'Damage'),
          ('appeal', 'Taunts, entry and wins'), ('other', 'Other')]
GROUP_LABEL = dict(GROUPS)
BONE_KINDS = ('LimbNode', 'Limb', 'Root')
MARK_LISTS = ('hits', 'projectiles', 'effects', 'sounds', 'invincible')
# the base bones every port needs a source bone for (asked about when the bone map leaves them out)
KEY_BONES = ('HipN', 'WaistN', 'BustN', 'NeckN', 'HeadN', 'LShoulderJ', 'LArmJ', 'LHandN', 'RShoulderJ', 'RArmJ',
             'RHandN', 'LLegJ', 'LKneeJ', 'LFootJ', 'RLegJ', 'RKneeJ', 'RFootJ')


class MappingError(Exception):
    pass


# ---------------------------------------------------------------- slots
def script_name(key):
    """the script (Sm4shCommand) name of a motion key: C00Attack11 -> Attack11"""
    return key[3:] if re.match(r'^[A-Z]\d\d', key) else key


def slot_group(folder, key):
    """the group of a slot in the Mapper's list (GROUPS ids)"""
    f = folder.lower()
    if f in ('bodyentry', 'bodyresult'):
        return 'appeal'
    if f != 'body' and f.startswith('body'):
        return 'other'
    m = re.match(r'^([A-Z])(\d\d)(.*)$', key)
    if not m:
        return 'other'
    letter, num, rest = m.group(1), int(m.group(2)), m.group(3)
    if letter == 'C':
        return 'ground' if num <= 2 else 'smash' if num <= 4 else 'aerial'
    if letter == 'D':
        return 'special'
    if letter == 'E':
        return 'damage' if rest.startswith(('Thrown', 'Capture')) else 'throw'
    if letter == 'F':
        return 'damage'
    if letter in 'ABGIK':
        return 'movement'
    if letter == 'J':
        return 'appeal'
    return 'other'


# ---------------------------------------------------------------- FBX
def _s(x):
    return x.decode('latin-1') if isinstance(x, (bytes, bytearray)) else str(x)


def _obj_name(raw):
    s = _s(raw)
    if '\x00\x01' in s:
        return s.split('\x00\x01')[0]
    if '::' in s:
        return s.split('::', 1)[1]
    return s


def _props70(node):
    out = {}
    if node is None:
        return out
    for p70 in [k for k in node[2] if k[0] == 'Properties70']:
        for p in p70[2]:
            if p[0] == 'P' and p[1]:
                out[_s(p[1][0])] = list(p[1][4:])
    return out


def _scalar(p, key, default):
    v = p.get(key)
    return v[0] if v else default


def fbx_nodes(path):
    """(version, kind 'binary' / 'ascii', nodes) of a binary or ASCII FBX 7"""
    with open(path, 'rb') as f:
        head = f.read(32)
    if head[:20] == b'Kaydara FBX Binary  ':
        import fbx_bin
        try:
            ver, nodes = fbx_bin.load(path)
        except (ValueError, struct.error, IndexError) as e:
            raise MappingError('%s: not a readable binary FBX (%s)' % (path, e))
        return ver, 'binary', nodes
    sys.path.insert(0, os.path.join(HERE, 'sm4shclonetool'))
    from sm4shclonetool.anim_import import fbx_ascii, AnimError
    try:
        text = open(path, 'rb').read().decode('utf-8', 'replace')
        if 'FBXHeaderExtension' not in text[:100000] and 'Objects' not in text[:4000000]:
            raise MappingError('%s: neither a binary nor an ASCII FBX' % path)
        ver, nodes = fbx_ascii(text)
    except AnimError as e:
        raise MappingError('%s: %s' % (path, e))
    return ver, 'ascii', nodes


def rig_signature(names):
    """the bone map's rig signature: the first 16 hex digits of the SHA-1 of the sorted bone names, one a line"""
    return hashlib.sha1('\n'.join(sorted(names)).encode('utf-8')).hexdigest()[:16]


def fbx_info(path):
    """{version, kind, fps, up, unit, bones: [{name, parent}], meshes: [names], clips: [{name, start, frames, fps,
    curves}], signature} of an FBX file. Bones: the LimbNode / Limb / Root models and every model a skin cluster
    links; a bone's parent is its nearest bone ancestor. Clips: the animation stacks (takes), LocalStart / LocalStop
    (else ReferenceStart / Stop, else their keys' span), frames = round(span x fps) + 1; frame 0 is the stack's start"""
    ver, kind, nodes = fbx_nodes(path)
    if ver and ver < 7000:
        raise MappingError('%s: FBX %d: export as FBX 7.4 or 7.5' % (path, ver))
    top = {}
    for n in nodes:
        top.setdefault(n[0], n)
    if 'Objects' not in top or 'Connections' not in top:
        raise MappingError('%s: no Objects / Connections (not an FBX 7 scene)' % path)
    gs = _props70(top.get('GlobalSettings'))
    tm = int(_scalar(gs, 'TimeMode', 0))
    fps = float(_scalar(gs, 'CustomFrameRate', 30.0)) if tm == 14 else FBX_FPS.get(tm, 30.0)
    if fps <= 0:
        fps = 30.0
    objs = [n for n in top['Objects'][2] if n[1]]
    byid = {n[1][0]: n for n in objs}
    kind_of = {i: n[0] for i, n in byid.items()}
    conns = [c[1] for c in top['Connections'][2] if c[0] == 'C' and len(c[1]) >= 3]
    models = {n[1][0]: n for n in objs if n[0] == 'Model'}
    mtype = {i: (_s(n[1][2]) if len(n[1]) > 2 else '') for i, n in models.items()}
    clusters = {i for i, n in byid.items() if n[0] == 'Deformer' and len(n[1]) > 2 and _s(n[1][2]) == 'Cluster'}
    parent, children = {}, {}
    linked = set()
    for c in conns:
        how, a, b = _s(c[0]), c[1], c[2]
        if how == 'OO':
            if a in models and b in models:
                parent[a] = b
            if a in models and b in clusters:
                linked.add(a)
            children.setdefault(b, []).append(a)
    bone_ids = [i for i in models if mtype[i] in BONE_KINDS or i in linked]
    bset = set(bone_ids)

    def bone_parent(i):
        p = parent.get(i)
        seen = set()
        while p is not None and p not in bset and p not in seen:
            seen.add(p)
            p = parent.get(p)
        return p if p in bset else None
    name = {i: _obj_name(models[i][1][1]) for i in models}
    bones = [{'name': name[i], 'parent': name[bone_parent(i)] if bone_parent(i) is not None else None}
             for i in bone_ids]
    meshes = sorted(name[i] for i in models if mtype[i] == 'Mesh')
    clips = []
    for st in [n for n in objs if n[0] == 'AnimationStack']:
        sp = _props70(st)
        t0, t1 = _scalar(sp, 'LocalStart', None), _scalar(sp, 'LocalStop', None)
        if t1 is None or (t0 is not None and float(t1) <= float(t0)):
            t0, t1 = _scalar(sp, 'ReferenceStart', None), _scalar(sp, 'ReferenceStop', None)
        layers = [c for c in children.get(st[1][0], []) if kind_of.get(c) == 'AnimationLayer']
        cnodes = set()
        for lay in layers[:1]:
            cnodes |= {c for c in children.get(lay, []) if kind_of.get(c) == 'AnimationCurveNode'}
        if not layers:
            cnodes = {c for c in children.get(st[1][0], []) if kind_of.get(c) == 'AnimationCurveNode'}
        ncurves, span = 0, []
        for c in conns:
            if _s(c[0]) == 'OP' and c[2] in cnodes and kind_of.get(c[1]) == 'AnimationCurve':
                ncurves += 1
                kt = [k for k in byid[c[1]][2] if k[0] == 'KeyTime']
                if kt and kt[0][1] and isinstance(kt[0][1][0], list) and kt[0][1][0]:
                    span += [kt[0][1][0][0], kt[0][1][0][-1]]
        if t1 is None or t0 is None or float(t1) <= float(t0):
            if span:
                t0, t1 = min(span), max(span)
            else:
                t0 = t1 = 0
        s0, s1 = float(t0) / TICKS, float(t1) / TICKS
        clips.append({'name': _obj_name(st[1][1]), 'start': round(s0 * fps, 3),
                      'frames': int(round((s1 - s0) * fps)) + 1, 'fps': fps, 'curves': ncurves})
    up = int(_scalar(gs, 'UpAxis', 1))
    return {'version': ver, 'kind': kind, 'fps': fps, 'up': 'XYZ'[up if 0 <= up < 3 else 1],
            'unit': float(_scalar(gs, 'UnitScaleFactor', 1.0)), 'bones': bones, 'meshes': meshes, 'clips': clips,
            'signature': rig_signature([b['name'] for b in bones])}


# ---------------------------------------------------------------- the base fighter
def _vbn_bones(path):
    d = open(path, 'rb').read()
    if len(d) < 28 or d[:4] not in (b' NBV', b'VBN '):
        raise MappingError('%s: not a model.vbn' % path)
    e = '<' if d[:4] == b' NBV' else '>'
    n = struct.unpack(e + 'I', d[8:12])[0]
    if 28 + 76 * n > len(d):
        raise MappingError('%s: cut short' % path)
    return [d[28 + 76 * i:28 + 76 * i + 64].split(b'\0')[0].decode('latin-1') for i in range(n)]


def _pac_motions(path):
    """{motion key: frames} of a motion .pac (Fit<Name>Body<...>Main<key>.omo), and the file name prefix"""
    b = open(path, 'rb').read()
    if b[:4] != b'KCAP':
        raise MappingError('%s: not a motion .pac' % path)
    n = struct.unpack('>I', b[8:12])[0]
    out, prefix = {}, None
    for i in range(n):
        no, do, size = (struct.unpack('>I', b[0x10 + 4 * (i + k * n):0x14 + 4 * (i + k * n)])[0] for k in range(3))
        nm = b[no:b.index(b'\0', no)].decode('latin-1')
        m = re.match(r'^(.*Main)([A-Z]\d\d.*)\.omo$', nm)
        if not m:
            continue
        prefix = prefix or m.group(1)
        frames = struct.unpack('>H', b[do + 0x10:do + 0x12])[0] if size >= 0x20 and b[do:do + 4] == b'OMO ' else 0
        out[m.group(2)] = frames
    return out, prefix


def _acmd_hashes(path):
    try:
        b = open(path, 'rb').read()
    except OSError:
        return set()
    if b[:4] != b'ACMD':
        return set()
    e = '<' if b[4] == 2 else '>'
    n = struct.unpack(e + 'I', b[8:12])[0]
    return {struct.unpack(e + 'I', b[0x10 + 8 * i:0x14 + 8 * i])[0] for i in range(n) if 0x14 + 8 * i <= len(b)}


def base_info(fighter, model, motion, script=None):
    """{bones: [names], folders: {folder: {key: frames}}, prefix, scripts: set of script hashes in game.bin}"""
    out = {'bones': _vbn_bones(model), 'folders': {}, 'prefix': None, 'scripts': set()}
    if os.path.isdir(motion):
        for f in sorted(os.listdir(motion)):
            pac = os.path.join(motion, f, 'main.pac')
            if f.lower().startswith('body') and os.path.isfile(pac):
                out['folders'][f], prefix = _pac_motions(pac)
                if f == 'body' or out['prefix'] is None:
                    out['prefix'] = prefix or out['prefix']
    if script:
        out['scripts'] = _acmd_hashes(os.path.join(script, 'game.bin'))
    return out


# ---------------------------------------------------------------- the check
class Report:
    def __init__(self):
        self.errors, self.warnings, self.questions, self.summary = [], [], [], []
        self.mapping = self.bonemap = self.base = None
        self.sources = {}

    def as_dict(self):
        return {'errors': self.errors, 'warnings': self.warnings, 'questions': self.questions,
                'summary': self.summary}


def _path(base_dir, p):
    if p is None:
        return None
    p = str(p).replace('\\', '/')
    return os.path.normpath(p if os.path.isabs(p) or re.match(r'^[A-Za-z]:/', p) else os.path.join(base_dir, p))


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _is_num(v):
    return (isinstance(v, (int, float)) and not isinstance(v, bool))


def load_json(path, what):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except OSError as e:
        raise MappingError('%s: can\'t open (%s)' % (what, e))
    except ValueError as e:
        raise MappingError('%s: not valid JSON (%s)' % (what, e))


def check(path):
    r = Report()
    here = os.path.dirname(os.path.abspath(path))
    try:
        m = load_json(path, path)
    except MappingError as e:
        r.errors.append(str(e))
        return r
    r.mapping = m
    if not isinstance(m, dict) or m.get('format') != FORMAT:
        r.errors.append('not a Moveset Mapper file ("format" is not "%s")' % FORMAT)
        return r
    if m.get('version') != VERSION:
        r.errors.append('version %r: this reader knows version %d%s' % (
            m.get('version'), VERSION, ' (written by a newer Mapper)' if _is_int(m.get('version')) and
            m['version'] > VERSION else ''))
        return r

    # ---- the base fighter
    base = m.get('base') or {}
    fighter = _path(here, base.get('fighter'))
    if not fighter or not os.path.isdir(fighter):
        r.errors.append('base.fighter: no folder %s' % (fighter or '(not set)'))
        binfo = None
    else:
        model = _path(fighter, base.get('model') or 'model/body/c00/model.vbn')
        motion = _path(fighter, base.get('motion') or 'motion')
        script = _path(fighter, base['script']) if base.get('script') else None
        binfo = None
        if not os.path.isfile(model):
            r.errors.append('base.model: no file %s' % model)
        elif not os.path.isdir(motion):
            r.errors.append('base.motion: no folder %s' % motion)
        else:
            if script and not os.path.isdir(script):
                r.warnings.append('base.script: no folder %s (script names and timing not checked)' % script)
                script = None
            try:
                binfo = base_info(fighter, model, motion, script)
            except (MappingError, OSError, struct.error) as e:
                r.errors.append('base: %s' % e)
            if binfo is not None and not binfo['folders']:
                r.errors.append('base.motion: no body motion folder (body/main.pac) in %s' % motion)
    r.base = binfo
    base_bones = set(binfo['bones']) if binfo else set()

    # ---- the sources
    src = m.get('sources')
    if not isinstance(src, list) or not src:
        r.errors.append('sources: no FBX files')
        src = []
    infos = {}
    for k, s in enumerate(src):
        sid, f = (s or {}).get('id'), (s or {}).get('file')
        if not sid or not f:
            r.errors.append('sources[%d]: an id and a file are needed' % k)
            continue
        if sid in infos:
            r.errors.append('sources: id %r twice' % sid)
            continue
        p = _path(here, f)
        if not os.path.isfile(p):
            r.errors.append('source %s: no file %s' % (sid, p))
            infos[sid] = None
            continue
        try:
            infos[sid] = fbx_info(p)
        except (MappingError, OSError) as e:
            r.errors.append('source %s: %s' % (sid, e))
            infos[sid] = None
            continue
        model = s.get('model')
        if model is not None and (not isinstance(model, str) or not os.path.isfile(_path(here, model))):
            r.warnings.append('source %s: no model file %s (the preview shows its skeleton only)' % (sid, model))
        have = {c['name']: c for c in infos[sid]['clips']}
        for c in s.get('clips') or []:
            got = have.get(c.get('name'))
            if got is None:
                r.warnings.append('source %s: clip %r was in the file when it was mapped and is gone' % (sid, c.get('name')))
            elif c.get('frames') is not None and c['frames'] != got['frames']:
                r.warnings.append('source %s: clip %r had %s frames when it was mapped, now %d' % (
                    sid, c['name'], c['frames'], got['frames']))
    r.sources = infos
    models = m.get('models', [])
    if not isinstance(models, list):
        r.errors.append('models: a list of model FBX files is needed')
        models = []
    for x in models:
        if not isinstance(x, str) or not os.path.isfile(_path(here, x)):
            r.warnings.append('models: no file %s (the preview leaves that model out)' % (x,))
    src_bones = set()
    sigs = set()
    for i in infos.values():
        if i:
            src_bones |= {b['name'] for b in i['bones']}
            sigs.add(i['signature'])

    # ---- the bone map
    bm_path = m.get('bonemap')
    bm = None
    if not bm_path:
        r.errors.append('bonemap: no bone map file named')
    else:
        try:
            bm = load_json(_path(here, bm_path), 'bonemap %s' % bm_path)
        except MappingError as e:
            r.errors.append(str(e))
    if bm is not None:
        if not isinstance(bm, dict) or bm.get('format') != BONEMAP_FORMAT or bm.get('version') != VERSION:
            r.errors.append('bonemap: not a version-%d bone map ("format": "%s")' % (VERSION, BONEMAP_FORMAT))
            bm = None
    r.bonemap = bm
    if bm is not None:
        entries = bm.get('bones') or {}
        sig = (bm.get('rig') or {}).get('signature')
        if sig and sigs and sig not in sigs:
            r.warnings.append('bonemap: made for another rig (signature %s, the sources have %s): its bones are '
                              'matched by name' % (sig, ', '.join(sorted(sigs))))
        targets = {}
        for sb, e in sorted(entries.items()):
            act = (e or {}).get('action')
            if act not in ('map', 'extra', 'drop'):
                r.errors.append('bonemap %s: action %r (map, extra or drop)' % (sb, act))
                continue
            if src_bones and sb not in src_bones:
                r.warnings.append('bonemap %s: no such bone in the source FBX files' % sb)
            if act == 'map':
                to = e.get('to')
                if not to:
                    r.errors.append('bonemap %s: mapped to no bone' % sb)
                elif base_bones and to not in base_bones:
                    r.errors.append('bonemap %s -> %s: no such bone in the base\'s model.vbn' % (sb, to))
                else:
                    targets.setdefault(to, []).append(sb)
        for to, sbs in sorted(targets.items()):
            if len(sbs) > 1:
                r.warnings.append('bonemap: %s gets %d source bones (%s)' % (to, len(sbs), ', '.join(sbs)))
        undecided = sorted(src_bones - set(entries))
        if undecided:
            r.questions.append('%d source bone(s) have no entry in the bone map (map, extra or drop?): %s' % (
                len(undecided), ', '.join(undecided[:20]) + (' ...' if len(undecided) > 20 else '')))
        missing = [b for b in KEY_BONES if b in base_bones and b not in targets]
        if missing:
            r.questions.append('base bones no source bone is mapped to (they keep the base\'s pose): %s'
                               % ', '.join(missing))
        nmap = sum(1 for e in entries.values() if (e or {}).get('action') == 'map')
        nex = sum(1 for e in entries.values() if (e or {}).get('action') == 'extra')
        ndrop = sum(1 for e in entries.values() if (e or {}).get('action') == 'drop')
        r.summary.append('bone map: %d mapped, %d extra, %d dropped, %d undecided (of %d source bones)' % (
            nmap, nex, ndrop, len(undecided), len(src_bones)))

    # ---- the slots
    slots = m.get('slots') or {}
    if not isinstance(slots, dict):
        r.errors.append('slots: not an object of motion folders')
        slots = {}
    used_clips = set()
    autos = {}
    n_parts = [0]
    timing_lines = []
    notes = []
    folders = binfo['folders'] if binfo else {}

    inherits = []
    pre_id = [MAIN_SET]

    def check_slots(slots, pre):
        """one set of slots (the file's own "slots", or a set's: its messages start with "SET: "); its decisions"""
        decided = {}
        for folder, entries in sorted(slots.items()):
            if binfo and folder not in folders:
                r.errors.append('%sslots: the base has no motion folder %s (it has %s)' % (pre, folder, ', '.join(sorted(folders))))
                continue
            if not isinstance(entries, dict):
                r.errors.append('%sslots.%s: not an object' % (pre, folder))
                continue
            for key, s in sorted(entries.items()):
                where = pre + '%s/%s' % (folder, key)
                if not isinstance(s, dict):
                    r.errors.append('%s: not an object' % where)
                    continue
                new = bool(s.get('new'))
                base_frames = folders.get(folder, {}).get(key)
                if binfo:
                    if new and base_frames is not None:
                        r.errors.append('%s: marked new, but the base has this motion' % where)
                    elif not new and base_frames is None and folder in folders:
                        r.errors.append('%s: the base has no such motion (a new slot needs "new": true)' % where)
                if new and not re.match(r'^[A-Z]\d\d[A-Za-z0-9_]+$', key):
                    r.errors.append('%s: a new slot\'s key is a letter, two digits and a name (e.g. D00SpecialNHold)' % where)
                use = s.get('use')
                if use not in ('source', 'base', 'inherit', None):
                    r.errors.append('%s: use %r (source, base, inherit or null)' % (where, use))
                    continue
                if use == 'inherit':
                    # (v0.5.2) the same as another set's slot (its motion, built once); the set is checked below
                    if s.get('inherit', MAIN_SET) is not None and not isinstance(s.get('inherit', MAIN_SET), str):
                        r.errors.append('%s: inherit %r (the id of another move set)' % (where, s.get('inherit')))
                    else:
                        inherits.append((where, pre_id[0], folder, key, s.get('inherit') or MAIN_SET))
                if use == 'base' and new:
                    r.errors.append('%s: a new slot has no base animation to keep' % where)
                if use:
                    decided[(folder, key)] = use
                if s.get('notes'):
                    notes.append((where, str(s['notes'])))
                if s.get('auto') is not None:
                    _check_auto(r, where, s['auto'], autos)
                if s.get('parts') is not None:
                    n_parts[0] += _check_parts(r, where, s['parts'], src, infos, used_clips, here, False)
                if use == 'source':
                    total = _check_pieces(r, where, s.get('pieces'), src, infos, used_clips)
                    ln = s.get('length', 'source')
                    if not (ln in ('source', 'base') or (_is_int(ln) and ln > 0)):
                        r.errors.append('%s: length %r ("source", "base" or a number of frames)' % (where, ln))
                        ln = 'source'           # (the marks are checked against the clips' length)
                    elif ln == 'base' and base_frames is None:
                        r.errors.append('%s: length "base", but the base has no such motion' % where)
                    for fld in ('yaw', 'height'):
                        if s.get(fld) is not None and not _is_num(s[fld]):
                            r.errors.append('%s: %s %r is not a number' % (where, fld, s[fld]))
                    hold = s.get('hold', 0)
                    if not _is_int(hold) or hold < 0:
                        r.errors.append('%s: hold %r (a number of frames, 0 or more)' % (where, hold))
                        hold = 0
                    rates = _check_rates(r, where, s.get('rates'), s.get('pieces') if total is not None else None)
                    if 'rates_from' in s and s['rates_from'] is not None and not isinstance(s['rates_from'], str):
                        r.errors.append('%s: rates_from %r (the rate data set\'s entry, "" or null)' % (where, s['rates_from']))
                    if total is not None:
                        n = total if ln == 'source' else base_frames if ln == 'base' else ln
                        if n is not None:
                            _check_marks(r, where, s.get('marks'), base_bones, entries_bm(bm), n + (hold or 0))
                        if rates is not None and (ln != 'base' or base_frames is not None):
                            t = slot_timing(s['pieces'], rates, ln, base_frames, hold or 0, lambda p: _fps(infos, p))
                            timing_lines.append('%s: %d real frames (%d source frames, %s fps%s = %d real frames%s%s)' % (
                                where, t['total'], t['n'], '/'.join('%g' % f for f in sorted(set(t['fps']))),
                                ', rates ' + ', '.join('%d: %g' % (x['from'], x['rate']) for x in rates) if rates else '',
                                t['natural'], '' if ln == 'source' else ', fitted to %d (every rate x%s)' % (t['length'], _g(t['scale'])),
                                ', +%d held' % t['hold'] if t['hold'] else ''))
                elif s.get('marks'):
                    _check_marks(r, where, s.get('marks'), base_bones, entries_bm(bm), base_frames)
                if new and use == 'source':
                    r.questions.append('%s: a new slot; its script %s gets a line in ModAnimNames.txt and a motion.mtable '
                                       'entry when it is built' % (where, s.get('name') or script_name(key)))

        return decided

    decided = check_slots(slots, '')
    # ---- (v0.5.0) the move sets: the main one's id / label, then every other set's own slots, checked the same way
    set_decided = []
    sets = m.get('sets')
    if sets is not None:
        if not isinstance(sets, list):
            r.errors.append('sets: a list of move sets ({"id", "label", "slots"}) is needed')
            sets = []
        ids = []
        for i, ms in enumerate(sets):
            if not isinstance(ms, dict) or not isinstance(ms.get('id'), str) or not ms['id']:
                r.errors.append('sets[%d]: a move set needs an "id"' % i)
                continue
            sid = ms['id']
            if sid in ids:
                r.errors.append('sets: the id %r is used twice' % sid)
                continue
            ids.append(sid)
            if ms.get('label') is not None and not isinstance(ms['label'], str):
                r.errors.append('sets %s: label %r is not text' % (sid, ms['label']))
            if sid == 'main':
                if 'slots' in ms:
                    r.errors.append('sets main: the main set\'s slots are the file\'s own "slots", not in its entry')
                continue
            ss = ms.get('slots')
            if not isinstance(ss, dict):
                r.errors.append('sets %s: "slots" (an object of motion folders, as the file\'s own) is needed' % sid)
                continue
            pre_id[0] = sid
            set_decided.append((sid, ms.get('label') or sid, check_slots(ss, (ms.get('label') or sid) + ': ')))
    # ---- (v0.5.2) the slots the same as another set's: that set is there and the chain ends at a slot of its own
    links = same_as(m)
    for where, sid, folder, key, to in inherits:
        if to == sid:
            r.errors.append('%s: inherit %r: a slot can\'t be the same as itself' % (where, to))
        elif to not in _set_ids(m):
            r.errors.append('%s: inherit %r: no such move set (%s)' % (where, to, ', '.join(_set_ids(m))))
        elif links.get((sid, folder, key)) is None:
            r.errors.append('%s: inherit %r: the sets\' "inherit" lead back to this slot' % (where, to))
        else:
            end = links[(sid, folder, key)]
            e = _set_slot(m, *end)
            if e is None or e.get('use') is None:
                r.questions.append('%s: the same as %s, where it is undecided yet' % (where, end[0]))

    # ---- what's left to decide
    if binfo:
        by_group = {}
        total = 0
        for folder in sorted(folders):
            for key in sorted(folders[folder]):
                total += 1
                if (folder, key) not in decided:
                    by_group.setdefault(slot_group(folder, key), []).append(
                        key if folder == 'body' else '%s/%s' % (folder, key))
        und = sum(len(v) for v in by_group.values())
        if und:
            parts = ['%s: %s' % (GROUP_LABEL[g], ', '.join(by_group[g][:12]) + (' ... (%d)' % len(by_group[g])
                                                                                 if len(by_group[g]) > 12 else ''))
                     for g, _l in GROUPS if g in by_group]
            r.questions.append('%d of the base\'s %d slots are undecided (keep the base\'s animation?) -- %s' % (
                und, total, '; '.join(parts)))
        nsrc = sum(1 for v in decided.values() if v == 'source')
        nbase = sum(1 for v in decided.values() if v == 'base')
        r.summary.insert(0, 'base: %s (%s), %d bones, %d slots in %s' % (
            os.path.basename(fighter.rstrip('/\\')), binfo['prefix'] or '?', len(binfo['bones']), total,
            ', '.join(sorted(folders))))
        r.summary.append('slots: %d from the source, %d keep the base, %d undecided, %d new' % (
            nsrc, nbase, und, sum(1 for e in slots.values() if isinstance(e, dict) for s in e.values()
                                  if isinstance(s, dict) and s.get('new'))))
        for sid, label, dec in set_decided:
            n_s = sum(1 for v in dec.values() if v == 'source')
            n_b = sum(1 for v in dec.values() if v == 'base')
            n_i = sum(1 for v in dec.values() if v == 'inherit')
            r.summary.append('move set %s (%s): %d from the source, %d keep the base, %s%d undecided' % (
                sid, label, n_s, n_b, '%d the same as another set\'s (built once), ' % n_i if n_i else '', total - n_s - n_b - n_i))
            if total - n_s - n_b - n_i:
                r.questions.append('move set %s: %d of the base\'s %d slots are undecided' % (label, total - n_s - n_b - n_i, total))
    if inherits:
        mo = motions(m)
        r.summary.append('motions to build: %d from the source, once each (%d slots of other sets are the same as one of them, or as a kept one)' % (
            len(mo), sum(1 for v in links.values() if v is not None)))
    if n_parts[0]:
        r.summary.append('slot parts (a Stand\'s clips / borrowed moves, shown with their slot; the build makes the slot\'s own clips): %d' % n_parts[0])
    if autos:
        r.summary.append('auto-map suggestions: ' + ', '.join('%d %s' % (autos[k], k) for k in AUTO_STATUS if k in autos))
    r.summary.extend(timing_lines)
    for sid, i in infos.items():
        if i:
            r.summary.append('source %s: FBX %s %d, %d bones, %d clips, %d meshes, %g fps' % (
                sid, i['kind'], i['version'], len(i['bones']), len(i['clips']), len(i['meshes']), i['fps']))
            unused = [c['name'] for c in i['clips'] if (sid, c['name']) not in used_clips and c['curves']]
            if unused:
                r.questions.append('source %s: clips no slot uses: %s' % (sid, ', '.join(unused)))
    for where, text in notes:
        r.questions.append('%s notes: %s' % (where, text))
    return r


MAIN_SET = 'main'


def _set_ids(m):
    """the mapping's move set ids: main, then its other sets'"""
    return [MAIN_SET] + [x['id'] for x in (m.get('sets') or []) if isinstance(x, dict) and isinstance(x.get('id'), str) and x['id'] != MAIN_SET]


def _set_slot(m, sid, folder, key):
    """a set's entry for a slot (the main set's: the file's own "slots"), or None"""
    if sid == MAIN_SET:
        slots = m.get('slots') or {}
    else:
        ms = next((x for x in (m.get('sets') or []) if isinstance(x, dict) and x.get('id') == sid), None)
        slots = (ms or {}).get('slots') or {}
    e = (slots.get(folder) or {}).get(key) if isinstance(slots, dict) and isinstance(slots.get(folder), dict) else None
    return e if isinstance(e, dict) else None


def same_as(m):
    """(v0.5.2) every slot that is the same as another set's (use "inherit", "inherit": the set's id, default main):
    {(set, folder, key): (set, folder, key) of the slot whose decision it plays (the end of the chain), or None when
    the chain loops or names no set} (Core/Mapping.cs Resolve)"""
    out = {}
    ids = _set_ids(m)
    for sid in ids:
        ms = m if sid == MAIN_SET else next(x for x in m.get('sets') or [] if isinstance(x, dict) and x.get('id') == sid)
        for folder, entries in sorted((ms.get('slots') or {}).items()):
            if not isinstance(entries, dict):
                continue
            for key, e in sorted(entries.items()):
                if not isinstance(e, dict) or e.get('use') != 'inherit':
                    continue
                at, seen, end = sid, {sid}, None
                for _ in range(8):
                    to = _set_slot(m, at, folder, key).get('inherit') or MAIN_SET
                    if to in seen or to not in ids:
                        break
                    seen.add(to)
                    at = to
                    nxt = _set_slot(m, at, folder, key)
                    if nxt is None or nxt.get('use') != 'inherit':
                        end = (at, folder, key)
                        break
                out[(sid, folder, key)] = end
    return out


def motions(m):
    """(v0.5.2) the motions the build writes, once each: [(set, folder, key)] of every slot from the source (use
    "source"), main's first, then each set's in the file's order. A slot the same as another set's (use "inherit") is
    none of them: it plays the motion same_as(m) names (or that set's kept base animation)"""
    out = []
    for sid in _set_ids(m):
        ms = m if sid == MAIN_SET else next(x for x in m.get('sets') or [] if isinstance(x, dict) and x.get('id') == sid)
        for folder, entries in sorted((ms.get('slots') or {}).items()):
            if isinstance(entries, dict):
                out += [(sid, folder, key) for key, e in sorted(entries.items()) if isinstance(e, dict) and e.get('use') == 'source']
    return out


AUTO_STATUS = ('suggested', 'accepted', 'changed', 'skipped')
AUTO_LEVELS = ('high', 'medium', 'low', 'keep', 'choose')


def _check_auto(r, where, a, counts):
    """a slot's optional "auto" record (what the Moveset Mapper's auto-map suggested and what came of it):
    {rules, use (source / base), clips (the suggested pieces, for source), confidence 0..1, level, why, status}.
    Only informative: anything off is a warning, never an error (the slot's own keys are what gets built)."""
    if not isinstance(a, dict):
        r.warnings.append('%s: auto %r is not an object' % (where, a))
        return
    if a.get('use') not in ('source', 'base'):
        r.warnings.append('%s: auto.use %r (source or base)' % (where, a.get('use')))
    c = a.get('confidence')
    if c is not None and (not _is_num(c) or not 0 <= c <= 1):
        r.warnings.append('%s: auto.confidence %r (a number from 0 to 1)' % (where, c))
    if a.get('level') is not None and a['level'] not in AUTO_LEVELS:
        r.warnings.append('%s: auto.level %r (%s)' % (where, a['level'], ', '.join(AUTO_LEVELS)))
    st = a.get('status', 'suggested')
    if st not in AUTO_STATUS:
        r.warnings.append('%s: auto.status %r (%s)' % (where, st, ', '.join(AUTO_STATUS)))
    else:
        counts[st] = counts.get(st, 0) + 1
    clips = a.get('clips')
    if clips is not None and (not isinstance(clips, list) or
                              any(not isinstance(p, dict) or not p.get('clip') for p in clips)):
        r.warnings.append('%s: auto.clips is not a list of pieces ({"source", "clip", ...})' % where)
    for k in ('rules', 'why', 'entry', 'notes', 'inherit'):
        if a.get(k) is not None and not isinstance(a[k], str):
            r.warnings.append('%s: auto.%s %r is not text' % (where, k, a[k]))
    hf = a.get('hold_frame')
    if hf is not None and (not _is_int(hf) or hf < 0):
        r.warnings.append('%s: auto.hold_frame %r (a source frame, 0 or more)' % (where, hf))
    if a.get('parts') is not None:
        _check_parts(r, where + ' auto', a['parts'], None, None, None, None, True)


def _check_parts(r, where, parts, src, infos, used, here, warn_only):
    """(v0.5.1) a slot's "parts": the other characters shown with it (a Stand's clips, picked by the same PRM
    entry, or a move borrowed from another Smash 4 fighter). A list of {id, label, pieces[, rates_from]} or
    {id, label, borrow: {fighter, hint, script, motion, model, bones}}. The count of good parts."""
    bad = r.warnings if warn_only else r.errors
    if not isinstance(parts, list):
        bad.append('%s: parts %r is not a list' % (where, parts))
        return 0
    good = 0
    for k, pt in enumerate(parts):
        w = '%s part %d' % (where, k + 1)
        if not isinstance(pt, dict):
            bad.append('%s: not an object' % w)
            continue
        if not isinstance(pt.get('id'), str) or not pt['id']:
            bad.append('%s: no id' % w)
            continue
        w = '%s part %s' % (where, pt['id'])
        if pt.get('label') is not None and not isinstance(pt['label'], str):
            bad.append('%s: label %r is not text' % (w, pt['label']))
        b = pt.get('borrow')
        if b is None:
            pieces = pt.get('pieces')
            if warn_only or infos is None:
                if not isinstance(pieces, list) or any(not isinstance(p, dict) or not p.get('clip') for p in pieces):
                    bad.append('%s: pieces is not a list of pieces ({"source", "clip", ...})' % w)
                    continue
            elif _check_pieces(r, w, pieces, src, infos, used) is None:
                continue
            rf = pt.get('rates_from')
            if rf is not None and not isinstance(rf, str):
                bad.append('%s: rates_from %r (the rate data set\'s entry, "" or null)' % (w, rf))
            good += 1
            continue
        if not isinstance(b, dict):
            bad.append('%s: borrow %r is not an object' % (w, b))
            continue
        ok = True
        for key in ('hint', 'script', 'motion'):
            if b.get(key) is not None and not isinstance(b[key], str):
                bad.append('%s: borrow.%s %r is not text' % (w, key, b[key]))
                ok = False
        mo = b.get('motion')
        if isinstance(mo, str) and '/' not in mo:
            bad.append('%s: borrow.motion %r (FOLDER/KEY, e.g. body/AttackAirHi)' % (w, mo))
            ok = False
        bones = b.get('bones') or {}
        if not isinstance(bones, dict):
            bad.append('%s: borrow.bones is not an object (part bone -> {"action", "to"})' % w)
            ok = False
            bones = {}
        for bn, e in sorted(bones.items()):
            act = (e or {}).get('action') if isinstance(e, dict) else None
            if act not in ('map', 'extra', 'drop'):
                bad.append('%s: borrow.bones %s: action %r (map, extra or drop)' % (w, bn, act))
                ok = False
            elif act == 'map' and not e.get('to'):
                bad.append('%s: borrow.bones %s: mapped to no bone' % (w, bn))
                ok = False
        fighter = b.get('fighter')
        if not warn_only:
            if not fighter:
                r.questions.append('%s: borrows %s from %s, but no fighter folder is chosen yet (point it at that '
                                   'fighter\'s folder: its model / motion / script)' % (w, b.get('script') or mo, b.get('hint') or '?'))
            elif not isinstance(fighter, str) or (here is not None and not os.path.isdir(_path(here, fighter))):
                r.warnings.append('%s: borrow.fighter: no folder %s' % (w, fighter))
            model = b.get('model')
            if model and (not isinstance(model, str) or (here is not None and not os.path.isfile(_path(here, model)))):
                r.warnings.append('%s: borrow.model: no file %s (the preview leaves that part out)' % (w, model))
            if fighter and not any((e or {}).get('action') == 'map' for e in bones.values() if isinstance(e, dict)):
                r.questions.append('%s: no part bone is mapped to %s\'s bones yet (the skeleton map, "Map for: %s")' % (
                    w, b.get('hint') or 'the fighter', pt.get('label') or pt['id']))
        if ok:
            good += 1
    return good


def _g(x):
    return ('%.2f' % x).rstrip('0').rstrip('.')


def _fps(infos, piece):
    i = infos.get(piece.get('source'))
    c = [x for x in (i or {}).get('clips', []) if x['name'] == piece.get('clip')]
    return c[0]['fps'] if c and c[0]['fps'] > 0 else 60.0


def _check_rates(r, where, rates, pieces):
    """a slot's motion rate rows: a list of {from, rate[, origin]}; from a whole joined source frame inside the clips'
    frames (the first piece's first .. + the frames - 1), strictly increasing; rate more than 0. The rows (or [] for
    none), None when they are wrong."""
    if rates is None:
        return []
    if not isinstance(rates, list):
        r.errors.append('%s: rates %r (a list of {"from": frame, "rate": r})' % (where, rates))
        return None
    ok = True
    j0 = n = None
    if isinstance(pieces, list) and pieces:
        j0 = pieces[0]['first']
        n = sum(p['last'] - p['first'] + 1 for p in pieces)
    prev = None
    for k, x in enumerate(rates):
        w = '%s rate %d' % (where, k + 1)
        if not isinstance(x, dict) or not _is_int(x.get('from')) or not _is_num(x.get('rate')):
            r.errors.append('%s: %r (an object with a whole "from" frame and a number "rate")' % (w, x))
            ok = False
            continue
        if x['rate'] <= 0:
            r.errors.append('%s: rate %g from frame %d (must be more than 0)' % (w, x['rate'], x['from']))
            ok = False
        if j0 is not None and not j0 <= x['from'] <= j0 + n - 1:
            r.errors.append('%s: from frame %d outside the clips\' frames %d - %d (counted as first / last, joined across '
                            'the clips)' % (w, x['from'], j0, j0 + n - 1))
            ok = False
        if prev is not None and x['from'] <= prev:
            r.errors.append('%s: from frame %d after %d (the rows go in increasing order)' % (w, x['from'], prev))
            ok = False
        if 'origin' in x and x['origin'] is not None and not isinstance(x['origin'], str):
            r.errors.append('%s: origin %r (text)' % (w, x['origin']))
            ok = False
        prev = x['from']
    return rates if ok else None


def slot_timing(pieces, rates, length, base_frames, hold, fps):
    """a slot's timing in 60 fps game frames, as the Mapper's Core/Timing.cs (docs/moveset-mapper.md "Timing"), with
    Sm4shCommand's Hitbox Viewer arithmetic: the animation frame a (joined frames, 0 = the first piece's first) starts at 0
    and each game frame steps by fps / 60 x the rate of the last row whose "from" a has reached (0.001 tolerance) x k;
    the run ends on the first game frame with a >= N - 1 (natural, k = 1). length: natural ("source"), base_frames
    ("base") or N, reached with the least k whose run fits; total = length + hold. "anim": the joined frame (offset from
    the first) each game frame shows; "real_frame(j)": the real frame (1-based) joined frame j is first shown on."""
    fpss, offs = [], []
    j0 = pieces[0]['first']
    rows = sorted((x for x in rates if x['rate'] > 0), key=lambda x: x['from'])
    n = 0
    for p in pieces:
        offs.append(n)
        f = fps(p)
        fpss.append(f if f and f > 0 else 60.0)
        n += p['last'] - p['first'] + 1
    tol = 0.001

    def row_rate(a):
        rr = 1.0
        for x in rows:
            if x['from'] <= j0 + a + tol:
                rr = x['rate']
            else:
                break
        return rr

    def piece_of(j):
        pi = 0
        while pi + 1 < len(offs) and j >= offs[pi + 1]:
            pi += 1
        return pi

    def step(a, k):
        j = max(0, min(n - 1, int(math.floor(a + 1e-9))))
        return fpss[piece_of(j)] / 60.0 * row_rate(a) * k

    def count(k):
        if n <= 1:
            return 1
        a = 0.0
        for g in range(1, 100001):
            if a >= n - 1 - 1e-9:
                return g
            a += step(a, k)
        return 100000

    nat = count(1.0) if n else 0
    ln = base_frames if length == 'base' else length if _is_int(length) else nat
    k = 1.0
    if length != 'source' and ln and ln > 1 and n > 1 and ln != nat:
        if nat > ln:
            hi = 1.0
            while count(hi) > ln and hi < 1e6:
                hi *= 2
            lo = hi / 2
        else:
            lo = 1.0
            while count(lo) <= ln and lo > 1e-6:
                lo /= 2
            hi = lo * 2
        for _ in range(60):
            mid = (lo + hi) / 2
            if count(mid) <= ln:
                hi = mid
            else:
                lo = mid
        k = hi
    anim, a = [], 0.0
    for _g in range(max(1, ln or 0)):
        anim.append(min(a, n - 1) if n else 0.0)
        a += step(a, k) if n else 0

    def real_frame(joined):
        want = max(0, min(n - 1, joined - j0))
        for g, x in enumerate(anim):
            if x >= want - tol:
                return min(max(1, ln or 1), g + 1)
        return max(1, ln or 1)

    return {'n': n, 'natural': nat, 'length': ln, 'hold': hold, 'total': ln + hold, 'fps': fpss, 'scale': k,
            'anim': anim, 'real_frame': real_frame}


def entries_bm(bm):
    return (bm or {}).get('bones') or {}


def _check_pieces(r, where, pieces, src, infos, used):
    """the pieces' frame total, or None when a piece is wrong"""
    if not isinstance(pieces, list) or not pieces:
        r.errors.append('%s: use "source" with no clip pieces' % where)
        return None
    total = 0
    ok = True
    for k, p in enumerate(pieces):
        w = '%s piece %d' % (where, k + 1)
        if not isinstance(p, dict):
            r.errors.append('%s: not an object' % w)
            ok = False
            continue
        sid, clip, first, last = p.get('source'), p.get('clip'), p.get('first'), p.get('last')
        if sid not in infos:
            r.errors.append('%s: no source %r' % (w, sid))
            ok = False
            continue
        if infos[sid] is None:
            ok = False
            continue
        c = [x for x in infos[sid]['clips'] if x['name'] == clip]
        if not c:
            r.errors.append('%s: source %s has no clip %r (it has %s)' % (
                w, sid, clip, ', '.join(x['name'] for x in infos[sid]['clips']) or 'none'))
            ok = False
            continue
        used.add((sid, clip))
        n = c[0]['frames']
        if not _is_int(first) or not _is_int(last):
            r.errors.append('%s: first / last frames must be whole numbers' % w)
            ok = False
        elif not 0 <= first <= last < n:
            r.errors.append('%s: frames %d - %d outside %s (frames 0 - %d)' % (w, first, last, clip, n - 1))
            ok = False
        else:
            total += last - first + 1
    return total if ok else None


def _check_marks(r, where, marks, base_bones, bm_entries, frames):
    """stage 2 marks: the shape, the bones (the base's or a source bone kept as extra) and the frames"""
    if marks is None:
        return
    if not isinstance(marks, dict):
        r.errors.append('%s: marks is not an object' % where)
        return
    extra = {k for k, e in bm_entries.items() if (e or {}).get('action') == 'extra'}
    for key in MARK_LISTS:
        items = marks.get(key, [])
        if not isinstance(items, list):
            r.errors.append('%s: marks.%s is not a list' % (where, key))
            continue
        for k, it in enumerate(items):
            w = '%s marks.%s[%d]' % (where, key, k)
            if not isinstance(it, dict):
                r.errors.append('%s: not an object' % w)
                continue
            bones = ([it['bone']] if it.get('bone') else []) + list(it.get('bones') or [])
            for b in bones:
                if base_bones and b not in base_bones and b not in extra:
                    r.errors.append('%s: no bone %s (the base\'s or an extra bone)' % (w, b))
            fr = [it[f] for f in ('frame', 'first', 'last') if f in it]
            for f in fr:
                if not _is_int(f) or f < 0 or (frames is not None and f >= frames):
                    r.errors.append('%s: frame %r outside the slot (0 - %s)' % (w, f, frames - 1 if frames else '?'))
            if 'first' in it and 'last' in it and _is_int(it['first']) and _is_int(it['last']) and it['first'] > it['last']:
                r.errors.append('%s: first frame after last' % w)
    c = marks.get('cancel')
    if c is not None and (not _is_int(c) or c < 0 or (frames is not None and c > frames)):
        r.errors.append('%s: cancel frame %r outside the slot' % (where, c))


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 1:
        sys.exit(__doc__)
    r = check(args[0])
    if '--json' in argv:
        print(json.dumps(r.as_dict(), indent=1, sort_keys=True))
    else:
        if '--quiet' not in argv:
            for s in r.summary:
                print(s)
        for title, items in (('ERRORS', r.errors), ('warnings', r.warnings), ('questions for the user', r.questions)):
            if items:
                print('\n%s (%d):' % (title, len(items)))
                for i in items:
                    print('  - ' + i)
        if not r.errors:
            print('\nok: the port can be built from this file' + (' once the questions are answered'
                                                                   if r.questions else ''))
    return 1 if r.errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
