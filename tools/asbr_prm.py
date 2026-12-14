#!/usr/bin/env python3
"""ASBR move parameter (PRM) reader: each PL_ANM_* entry's animation, playback speed changes, hitbox and cancel
frames. Read only; nothing in a file is executed.

  python3 -I tools/asbr_prm.py CODEprm.bin.xfbin [CODEprm_gha.bin.xfbin ...] [--json] [--anm NAME ...] [--all]

  import asbr_prm; entries = asbr_prm.load(PATH)       # every motion PRM chunk of the xfbin, in order

The PRM files (`CODEprm.bin.xfbin`, `CODEprm_gha.bin.xfbin`) are xfbin files holding nuccChunkBinary chunks.
A motion PRM chunk (`CODEprm_mot`, `CODEprm_gha`) is little-endian inside:
  - +0x00 u32 (big-endian) the chunk's size - 4;
  - +0x04 u32 1001 (0x3E9), which marks a motion PRM;
  - +0x28 u32 the entry count;
  - the entries from +0x2C.

The other chunks (`_load`, `_sklslot`) are skipped.

Each entry is a 0x9C header followed by its commands:
  - the header: +0x00 the event name (`PL_ANM_ATK_5L`; empty on some), +0x20 the anm it plays (`4fgm01_atk_5l`),
    +0x6C u32 the command count;
  - each command is 0xC8 bytes:
    - +0x08 a name (a bone, model or effect; often empty);
    - +0x30 u16 the anm frame it fires on (0x270E = Start, 0x270F = End);
    - +0x34 u16 the opcode;
    - ME_ANM_SPEED_SET (0x48) has its speed as a float at +0x4C.
  - A command that deals damage carries a 0x1F0 damage block right after it, not counted in the command count. These
    are ME_ATKHIT[2-5]_ON, ME_DAMAGE_SET_DIRECT and ME_GENERIC_TIMING (0xC1). The block holds the DAMAGE_ID_* name
    at +0x18 when it has one.

Every motion PRM chunk of 4fgm01 / 4hws01 (patch220) parses to its exact end with these sizes. The opcode names
are the Love Deluxe toolbox's PRM analyser's names; only the few used here are listed.

The speed is the anm's playback rate from that anm frame on. 1 means one anm frame (1/30 s) per two 60 fps game
frames (docs/xfbin-conversion.md, "Why 30 fps"), so it is the Moveset Mapper's rate for a 30 fps clip.
"""
import argparse
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import xfbin as X  # noqa: E402

MAGIC = 0x3E9
HEADER, COMMAND, TAIL = 0x9C, 0xC8, 0x1F0
START, END = 0x270E, 0x270F
OPS = {0x06: 'ME_FWDVELOCITY_SET', 0x20: 'ME_ATKHIT_ON', 0x21: 'ME_ATKHIT_OFF', 0x22: 'ME_ATKHIT2_ON',
       0x23: 'ME_ATKHIT2_OFF', 0x24: 'ME_ATKHIT3_ON', 0x25: 'ME_ATKHIT3_OFF', 0x26: 'ME_ATKHIT4_ON',
       0x27: 'ME_ATKHIT4_OFF', 0x28: 'ME_ATKHIT5_ON', 0x29: 'ME_ATKHIT5_OFF', 0x30: 'ME_DAMAGE_SET_DIRECT',
       0x48: 'ME_ANM_SPEED_SET', 0x8B: 'ME_CANCEL_OP_ADD', 0x8C: 'ME_CANCEL_OP_SUB', 0x8D: 'ME_CANCEL_OP_SET',
       0xC1: 'ME_GENERIC_TIMING'}
SPEED = 0x48
TAIL_OPS = (0x20, 0x22, 0x24, 0x26, 0x28, 0x30, 0xC1)
HIT_ON = {0x20: 1, 0x22: 2, 0x24: 3, 0x26: 4, 0x28: 5}
HIT_OFF = {0x21: 1, 0x23: 2, 0x25: 3, 0x27: 4, 0x29: 5}
CANCEL = {0x8B: 'add', 0x8C: 'sub', 0x8D: 'set'}


class PrmError(ValueError):
    pass


def _cstr(b):
    return b.split(b'\0')[0].decode('ascii', 'replace')


def frame_label(f):
    return 'Start' if f == START else 'End' if f == END else f


def is_motion_prm(data):
    return len(data) >= 0x2C and struct.unpack_from('<I', data, 4)[0] == MAGIC


def parse_chunk(data, source=''):
    """[entry] of a motion PRM chunk's data; PrmError when the commands do not end exactly at the chunk's end"""
    if not is_motion_prm(data):
        raise PrmError('%s: not a motion PRM chunk' % source)
    count = struct.unpack_from('<I', data, 0x28)[0]
    o, out = 0x2C, []
    for i in range(count):
        if o + HEADER > len(data):
            raise PrmError('%s: entry %d at 0x%X runs past the end' % (source, i, o))
        n = struct.unpack_from('<I', data, o + 0x6C)[0]
        e = dict(index=i, offset=o, event=_cstr(data[o:o + 0x20]), anm=_cstr(data[o + 0x20:o + 0x40]), commands=[])
        o += HEADER
        for _ in range(n):
            if o + COMMAND > len(data):
                raise PrmError('%s: %s: a command at 0x%X runs past the end' % (source, e['event'], o))
            fr, op = struct.unpack_from('<HH', data, o + 0x30)[0], struct.unpack_from('<H', data, o + 0x34)[0]
            c = dict(offset=o, frame=frame_label(fr), opcode=op, op=OPS.get(op, '0x%02X' % op),
                     name=_cstr(data[o + 0x08:o + 0x28]))
            if op == SPEED:
                c['speed'] = struct.unpack_from('<f', data, o + 0x4C)[0]
            if op in HIT_ON:
                c['box'] = struct.unpack_from('<5i', data, o + 0x38) + struct.unpack_from('<f', data, o + 0x4C)
            o += COMMAND
            if op in TAIL_OPS:
                if o + TAIL > len(data):
                    raise PrmError('%s: %s: a damage block at 0x%X runs past the end' % (source, e['event'], o))
                c['damage'] = _cstr(data[o + 0x18:o + 0x40]) or None
                o += TAIL
            e['commands'].append(c)
        out.append(summarise(e))
    if o != len(data):
        raise PrmError('%s: %d entries end at 0x%X, the chunk at 0x%X' % (source, count, o, len(data)))
    return out


def _order(f):
    return -1 if f == 'Start' else 1 << 20 if f == 'End' else f


def summarise(e):
    """adds speeds [(frame, speed)], rates [{from, rate}], hits [{hitbox, from, to}], hitboxes (see hitboxes()),
    cancels [{frame, op}]"""
    cmds = e['commands']
    e['speeds'] = [(c['frame'], c['speed']) for c in cmds if 'speed' in c]
    e['rates'] = rates(e['speeds'])
    hits, open_ = [], {}
    for c in sorted(cmds, key=lambda c: _order(c['frame'])):
        if c['opcode'] in HIT_ON:
            k = HIT_ON[c['opcode']]
            open_[k] = dict(hitbox=k, **{'from': c['frame']}, to=None, damage=c.get('damage'))
            hits.append(open_[k])
        elif c['opcode'] in HIT_OFF and HIT_OFF[c['opcode']] in open_:
            open_.pop(HIT_OFF[c['opcode']])['to'] = c['frame']
    e['hits'] = hits
    e['hitboxes'] = hitboxes(cmds)
    e['cancels'] = [dict(frame=c['frame'], op=CANCEL[c['opcode']]) for c in cmds if c['opcode'] in CANCEL]
    return e


HITBOX_UNSURE = [
    'half_size: +0x38 as the forward half-length is supported (4fgm01_spa_03_02\'s box grows with +0x44 - +0x38 '
    'fixed at 50); +0x3C as the up half-height, +0x40 as the side half-width and the box shape are inferred',
    'fields.f_0x4C: a float, unknown meaning (0, +-10 to +-50)',
    'off: whether the OFF frame itself is still live',
]


def hitboxes(cmds):
    """[{id, group, on, off, bone, offset, shape, half_size, radius, end, damage, fields, unsure}] of an entry's
    ME_ATKHIT[n]_ON commands (frame order; group = n). The box follows the bone's position; its offset and half
    sizes are in the character's frame (+X its left, +Y up, +Z forward; FBX axes at rest, turned with the root bone),
    in cm. off: the frame of the next ME_ATKHIT[n]_OFF, else 'End'."""
    order = sorted(cmds, key=lambda c: _order(c['frame']))
    out = []
    for i, c in enumerate(order):
        if c['opcode'] not in HIT_ON:
            continue
        g = HIT_ON[c['opcode']]
        off = next((d['frame'] for d in order[i + 1:] if HIT_OFF.get(d['opcode']) == g), 'End')
        a, b, cc, fwd, up, f4c = c['box']
        out.append({'id': len(out), 'group': g, 'on': c['frame'], 'off': off, 'bone': c['name'],
                    'offset': [0.0, float(up), float(fwd)], 'shape': 'box',
                    'half_size': [float(cc), float(b), float(a)], 'radius': None, 'end': None,
                    'damage': c.get('damage'),
                    'fields': {'i_0x38': a, 'i_0x3C': b, 'i_0x40': cc, 'i_0x44': fwd, 'i_0x48': up,
                               'f_0x4C': round(f4c, 4), 'command': '0x%06X' % c['offset']},
                    'unsure': list(HITBOX_UNSURE)})
    return out


def resolve_bone(raw, names):
    """a PRM bone name ('spine', 'l foot', '4fgm01t0 l hand') -> the skeleton's name ('4fgm01t0 spine'), or None"""
    if raw in names:
        return raw
    hits = [n for n in names if n.endswith(' ' + raw)]
    return hits[0] if len(hits) == 1 else None


def rates(speeds):
    """[{from, rate}] from (frame, speed) pairs: in frame order (Start = 0; the file order within a frame, the last
    one wins; End ignored: it resets after the anm), starting at frame 0 (rate 1 unless set there), a rate only where
    it changes"""
    at = {}
    for f, s in sorted(speeds, key=lambda p: _order(p[0])):      # sorted() keeps the file order within a frame
        if f == 'End':
            continue
        at[0 if f == 'Start' else f] = float(s)
    out = []
    for f in sorted(at):
        if not out and f > 0:
            out.append({'from': 0, 'rate': 1.0})
        if not out or abs(out[-1]['rate'] - at[f]) > 1e-9:
            out.append({'from': f, 'rate': round(at[f], 6)})
    return out or [{'from': 0, 'rate': 1.0}]


def load(path):
    """every entry of every motion PRM chunk in the xfbin, each with its 'file' and 'chunk'"""
    xf = X.load(path)
    out = []
    for c in xf.chunks:
        if c.type == 'nuccChunkBinary' and is_motion_prm(c.data):
            for e in parse_chunk(c.data, '%s@%s' % (os.path.basename(path), c.name)):
                e['file'], e['chunk'] = os.path.basename(path), c.name
                out.append(e)
    return out


def by_anm(paths):
    """{anm name: [entry]} over the PRM files given, in file order"""
    out = {}
    for p in paths:
        for e in load(p):
            if e['anm']:
                out.setdefault(e['anm'], []).append(e)
    return out


def rate_set(e):
    """an entry as a sidecar's rate set (docs/xfbin-conversion.md)"""
    return {'entry': e['event'] or '(entry %d)' % e['index'],
            'source': '%s@%s 0x%06X' % (e['file'], e['chunk'], e['offset']),
            'rates': e['rates'], 'hits': e['hits'], 'hitboxes': [dict(h) for h in e['hitboxes']],
            'cancels': e['cancels']}


def _text(entries, show_all):
    L = []
    for e in entries:
        if not show_all and not e['commands']:
            continue
        L.append('%s@%s 0x%06X %s -> %s: %d commands' % (
            e['file'], e['chunk'], e['offset'], e['event'] or '(no name)', e['anm'] or '(none)', len(e['commands'])))
        if e['speeds']:
            L.append('    rates  %s' % ', '.join('%s: %g' % (r['from'], r['rate']) for r in e['rates']))
        for h in e['hits']:
            dmg = '  ' + h['damage'] if h['damage'] else ''
            L.append('    hit %d  %s - %s%s' % (h['hitbox'], h['from'], h['to'], dmg))
        if e['cancels']:
            L.append('    cancel %s' % ', '.join('%s %s' % (c['op'], c['frame']) for c in e['cancels']))
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('files', nargs='+')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--anm', nargs='+', help='only the entries playing these anms (or with these event names)')
    ap.add_argument('--all', action='store_true', help='text: also the entries with no commands')
    ap.add_argument('--commands', action='store_true', help='JSON: keep every command')
    a = ap.parse_args()
    entries = [e for p in a.files for e in load(p)]
    if a.anm:
        entries = [e for e in entries if e['anm'] in a.anm or e['event'] in a.anm]
    if a.json:
        if not a.commands:
            for e in entries:
                e.pop('commands')
        json.dump(entries, sys.stdout, indent=1)
        print()
    else:
        print(_text(entries, a.all or bool(a.anm)))


if __name__ == '__main__':
    main()
