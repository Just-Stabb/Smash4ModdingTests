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
    - ME_ANM_SPEED_SET (0x48) has its speed as a float at +0x4C;
    - ME_CANCEL_OP_ADD / SUB / SET (0x8B / 0x8C / 0x8D) have their cancel mask as a u32 at +0x00.
  - A command that deals damage carries a 0x1F0 damage block right after it, not counted in the command count. These
    are ME_ATKHIT[2-5]_ON, ME_DAMAGE_SET_DIRECT and ME_GENERIC_TIMING (0xC1). The block holds the DAMAGE_ID_* name
    at +0x18 when it has one.

Every motion PRM chunk of 4fgm01 / 4hws01 (patch220) parses to its exact end with these sizes. The opcode names
are the Love Deluxe toolbox's PRM analyser's names; only the few used here are listed.

Stand Rush (`stand_rush`, see stand_rush()): a Stand-mode attack (`PL_ANM_ATK_S_*`, `PL_ANM_SPA_S_*`) allows it
while its cancel mask holds bit 0x4000 (STAND_BUTTON). In 4fgm01prm that bit is open on exactly the two Stand moves
ASBR's movelist calls Stand Rush skills (SPA_S_10 "Highway Star!", SPA_S_12 "Sniff sniff sniff!") and on no other
Stand-mode attack; on the Stand-off normals it is the Stand-button cancel. A Stand's own PRM (4hws01) has no cancel
masks, so its entries take the user's entry of the same event (link_stand_rush()).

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
       0xC1: 'ME_GENERIC_TIMING',
       # (from ASBR.exe's .rdata: its ME_ names are stored in opcode order; every name above sits at its opcode there)
       0x0C: 'ME_VELOCITY_RESET', 0x36: 'ME_ENTRY_SKILL_ANY', 0x37: 'ME_ENTRY_SKILL_ANY_COORD_TO_ENEMY3D',
       0x45: 'ME_DRAWOBJ_DISABLE', 0x46: 'ME_DRAWOBJ_ENABLE',
       0x5B: 'ME_DMGHIT_ON', 0x5C: 'ME_DMGHIT_OFF', 0x5D: 'ME_DMGHIT_SET_SIZE', 0x5E: 'ME_DMGHIT_RESET_SIZE',
       0x5F: 'ME_DMGHIT_SET_OFFSET', 0x60: 'ME_DMGHIT_RESET_OFFSET',
       0x8F: 'ME_STAND_DRAW_ON', 0x90: 'ME_STAND_DRAW_OFF', 0x91: 'ME_STAND_FOLLOW_ON', 0x92: 'ME_STAND_FOLLOW_OFF',
       0x93: 'ME_STAND_MOT_FOLLOW_ON', 0x94: 'ME_STAND_MOT_FOLLOW_OFF', 0x95: 'ME_STAND_ATTACK_START',
       0x96: 'ME_STAND_ATTACK_END', 0x97: 'ME_STAND_APPEARANCE', 0x98: 'ME_STAND_DISAPPEARANCE', 0x99: 'ME_STAND_GOBACK',
       0x9A: 'ME_STAND_ACTION_ON', 0x9B: 'ME_STAND_ACTION_OFF', 0x9C: 'ME_STAND_OFFSET_SET', 0x9D: 'ME_STAND_OFFSET_RESET',
       0x9E: 'ME_STAND_RESET_POS', 0x9F: 'ME_STAND_BODYHIT_SEPARATE_ON', 0xA0: 'ME_STAND_BODYHIT_SEPARATE_OFF',
       0xA1: 'ME_GION_BEGIN', 0xB4: 'ME_FACE_ANM_SET', 0xC7: 'ME_STARE_EYE_ON', 0xC8: 'ME_STARE_EYE_OFF',
       0xC9: 'ME_STARE_EYE_V', 0xCA: 'ME_STARE_EYE_H', 0xF1: 'ME_GUARDRESPONSEHIT_ON', 0xF2: 'ME_GUARDRESPONSEHIT_OFF'}
SPEED = 0x48
TAIL_OPS = (0x20, 0x22, 0x24, 0x26, 0x28, 0x30, 0xC1)
HIT_ON = {0x20: 1, 0x22: 2, 0x24: 3, 0x26: 4, 0x28: 5}
HIT_OFF = {0x21: 1, 0x23: 2, 0x25: 3, 0x27: 4, 0x29: 5}
CANCEL = {0x8B: 'add', 0x8C: 'sub', 0x8D: 'set'}
STAND_BUTTON = 0x4000           # the cancel mask bit read as the Stand (style) button: see stand_rush()
FULL_MASK = 0xFFFFFFFF          # a SET of every bit (resets: BAS_CANCEL_ED, GRD_*, STY_S_OUT): not move-specific
STAND_MODE_ATTACKS = ('PL_ANM_ATK_S_', 'PL_ANM_SPA_S_')
STAND_RUSH_NOTE = ('cancel mask bit 0x4000 (the Stand button) open in a Stand-mode attack. In 4fgm01prm it is open on '
                   'exactly SPA_S_10 and SPA_S_12, the two moves ASBR\'s movelist calls Stand Rush skills ("Highway '
                   'Star!", "Sniff sniff sniff!"), and on no other Stand-mode attack')
STAND_RUSH_UNSURE = ['the bit\'s meaning is inferred from one character (Yuya): it matches the movelist on all 16 of '
                     'his Stand-mode attacks; other characters are unchecked',
                     'windows are anm frames; whether the closing frame itself still allows it is unknown']
STAND_RUSH_NONE = ('no entry of this chunk has a cancel mask (a Stand\'s PRM): the user\'s entry of the same event '
                   'decides; give the user\'s PRM too')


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
            if op in CANCEL:
                c['mask'] = struct.unpack_from('<I', data, o)[0]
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
    if not any(c.get('mask') for e in out for c in e['commands']):       # a Stand's PRM: no cancel masks at all
        for e in out:
            if e['stand_rush']:
                e['stand_rush'].update(allowed=None, windows=[], note=STAND_RUSH_NONE)
    return out


def _order(f):
    return -1 if f == 'Start' else 1 << 20 if f == 'End' else f


def summarise(e):
    """adds speeds [(frame, speed)], rates [{from, rate}], hits [{hitbox, from, to}], hitboxes (see hitboxes()),
    cancels [{frame, op, mask}], stand_rush (see stand_rush())"""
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
    e['cancels'] = [dict(frame=c['frame'], op=CANCEL[c['opcode']], mask='0x%06X' % c['mask'])
                    for c in cmds if c['opcode'] in CANCEL]
    e['stand_rush'] = stand_rush(e)
    return e


def mask_windows(cmds, bit):
    """[{from, to}] where the cancel mask holds bit: the cancel commands in frame order (the file order within a
    frame) on a mask starting at 0; set replaces it, add ors, sub clears. to: the frame that clears it, else 'End'.
    A SET of every bit (FULL_MASK) is not counted."""
    mask, out = 0, []
    for c in sorted((c for c in cmds if c['opcode'] in CANCEL), key=lambda c: _order(c['frame'])):
        op, v = CANCEL[c['opcode']], c['mask']
        if op == 'set':
            mask = 0 if v == FULL_MASK else v
        elif op == 'add':
            mask |= v
        else:
            mask &= ~v
        on = bool(mask & bit)
        if on and (not out or out[-1]['to'] is not None):
            out.append({'from': c['frame'], 'to': None})
        elif not on and out and out[-1]['to'] is None:
            out[-1]['to'] = c['frame']
    for w in out:
        if w['to'] is None:
            w['to'] = 'End'
    return out


def stand_rush(e):
    """None unless the entry is a Stand-mode attack (PL_ANM_ATK_S_* / PL_ANM_SPA_S_*); else {allowed, windows
    [{from, to}] (anm frames), source, note, unsure}. parse_chunk() sets allowed None when no entry of the chunk has a
    cancel mask (a Stand's own PRM): link_stand_rush() then takes the user's entry of the same event."""
    if not e['event'].startswith(STAND_MODE_ATTACKS):
        return None
    w = mask_windows(e['commands'], STAND_BUTTON)
    return {'allowed': bool(w), 'windows': w, 'source': None, 'note': STAND_RUSH_NOTE,
            'unsure': list(STAND_RUSH_UNSURE)}


def link_stand_rush(entries):
    """fills each entry's stand_rush 'source' (file@chunk offset of the entry it was read from), and gives the
    entries with allowed None the stand_rush of an entry of the same event in another file that has cancel masks
    (Highway Star's SPA_S_10 takes Yuya's). Returns entries."""
    owner = {}
    for e in entries:
        sr = e.get('stand_rush')
        if sr and sr['allowed'] is not None:
            sr['source'] = _source(e)
            owner.setdefault(e['event'], sr)
    for e in entries:
        sr = e.get('stand_rush')
        if sr and sr['allowed'] is None and e['event'] in owner:
            o = owner[e['event']]
            e['stand_rush'] = dict(o, windows=[dict(w) for w in o['windows']], unsure=o['unsure'] + [
                'taken from the user\'s entry of the same event: the windows are frames of its anm'])
    return entries


def _source(e):
    return '%s@%s 0x%06X' % (e.get('file', ''), e.get('chunk', ''), e['offset'])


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
    """{anm name: [entry]} over the PRM files given, in file order (stand_rush linked across them)"""
    out = {}
    for e in link_stand_rush([e for p in paths for e in load(p)]):
        if e['anm']:
            out.setdefault(e['anm'], []).append(e)
    return out


def rate_set(e):
    """an entry as a sidecar's rate set (docs/xfbin-conversion.md)"""
    return {'entry': e['event'] or '(entry %d)' % e['index'],
            'source': _source(e),
            'rates': e['rates'], 'hits': e['hits'], 'hitboxes': [dict(h) for h in e['hitboxes']],
            'cancels': e['cancels'], 'stand_rush': e['stand_rush']}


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
            L.append('    cancel %s' % ', '.join('%s %s %s' % (c['op'], c['frame'], c['mask']) for c in e['cancels']))
        sr = e['stand_rush']
        if sr:
            L.append('    stand rush %s%s' % ({True: 'yes', False: 'no', None: 'unknown'}[sr['allowed']], ''.join(
                ' %s-%s' % (w['from'], w['to']) for w in sr['windows'])))
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('files', nargs='+')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--anm', nargs='+', help='only the entries playing these anms (or with these event names)')
    ap.add_argument('--all', action='store_true', help='text: also the entries with no commands')
    ap.add_argument('--commands', action='store_true', help='JSON: keep every command')
    a = ap.parse_args()
    entries = link_stand_rush([e for p in a.files for e in load(p)])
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
