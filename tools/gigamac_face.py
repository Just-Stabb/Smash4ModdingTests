#!/usr/bin/env python3
"""Giga Mac's face animation (fighters/gigamac/README.md "GigaMac v24", "His face animates"): his model folder's
material_anime_eye.pac / material_anime_eyelid.pac, built from the vanilla littlemacg and littlemac ones.

  python3 -I tools/gigamac_face.py VAN_LITTLEMACG VAN_LITTLEMAC OUT_MODEL_BODY MOTION_PAC [MOTION_PAC ...]
      [--no-retarget] [--no-blink] [--no-retime]
  python3 -I tools/gigamac_face_check.py OUT_MODEL_BODY/c00 MOTION_PAC [...]      (the check, port_check F5)

VAN_LITTLEMACG / VAN_LITTLEMAC: the vanilla fighter/littlemacg and fighter/littlemac folders (their model/body/c00
material_anime_*.pac and motion/*/main.pac). MOTION_PAC: Giga Mac's installed motion packs (motion/body, bodyentry,
bodyresult main.pac): his motion names and lengths. OUT_MODEL_BODY gets c00/ and l00/ (the same two pacs in each).
tools/gigamac_build.py's folder step runs it on the motions it builds; v24 ran it on v24's (README).

The bug (v3 - v23: his eyes never blink, his face doesn't change on attacks or hits): kind 0x49 plays Little Mac's
motion table, so his motions are FitLittlemacBody* (gigamac_build.py renames v2's FitLittlemacGBody* packs), but his
model folder had vanilla littlemacg's two face pacs as they were: their entries (and material_anime.lst hashes) are
FitLittlemacGBody*, so none of his 319 motions found its entry and only default.mta (static: FaceN + openblink, the
eyes centred) ever played. The face is driven by these two pacs alone (no material_anime_face.pac for him).

1. rename: every FitLittlemacGBody* entry becomes FitLittlemacBody*. The lst's redirects (a motion -> a shared entry;
   its third word is a hash not worked out) are written as real entries (the shared entry under the motion's own
   name) and the lst ships empty (MTAL, 0 rows).
2. blink (--no-blink to skip): the eyelid pac's default.mta is Little Mac's 601-frame idle loop (5 blinks) on Giga
   Mac's meshes, and Giga Mac's static-neutral entries for the motions Little Mac leaves to default.mta (Wait1 ...)
   are dropped, so they blink as Little Mac does. display.mta (the results scene's face, port_check F4) shows FaceN +
   openblink: vanilla littlemacg's hides all 8 face meshes (a faceless head).
3. retarget (--no-retarget to skip): the motions vanilla littlemacg never had (damage, down, capture, ledge, items,
   entry / results: it was only Little Mac's Final Smash) get Little Mac's entries: the eye UV on Giga Mac's two eye
   materials (the V offset x 0.4, the ratio measured on the 74 motions both have), the eyelid expressions mapped onto
   his 8 face meshes (EXPR below; he has no pained / wince art: damage faces reuse TalkA / TalkB / TalkC, approximate).
   v25 (the user: "his eyes never open"): v24 copied Little Mac's UV scale and offsets as they were, so 754 frames in
   52 retargeted entries put the iris outside the eye opening (the Eye material's second texture): the scale is now
   1 (as on all 3679 of vanilla littlemacg's frames) and the offsets are clamped to the ranges of his own entries
   (EYE_U / EYE_V). gigamac_face_check E1 fails any frame whose iris centre falls outside the opening.
4. retime (--no-retime to skip): an entry as long as the motion it was made for (vanilla littlemacg's / littlemac's
   motion of that name) whose motion has another length in Giga Mac's packs (the mod's new walk, jumpsquat, side
   special throw, down special) is stretched to the new length (keys and per-frame values scaled). Entries of another
   length than their own motion (a loop, a hold: a third of vanilla's) are kept as they are.
"""
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mta  # noqa: E402
import omo  # noqa: E402

GM, LM = 'FitLittlemacGBody', 'FitLittlemacBody'
GM_EYE_MATS = (0xC8F3FFD2, 0x1018FA7F)          # LEye00 / REye00 (Giga Mac's model has only these two eye materials)
EYE_V_SCALE = 0.4
EYE_U, EYE_V = (-0.247, 0.19), (-0.034, 0.091)   # v25: the offset ranges of Giga Mac's own entries (vanilla littlemacg)
PACS = ('material_anime_eye.pac', 'material_anime_eyelid.pac')
WHOLE = ['FaceN', 'TalkA', 'TalkB', 'TalkC']    # Giga Mac's whole-face meshes (TalkA-C carry their own eyes)
EYES = ['openblink', 'Blink', 'Halfblink1', 'Halfblink2']   # eye pieces over FaceN's eye holes
G = 'LittlemacG_%s_VIS_O_OBJ'
# Little Mac's eyelid meshes -> Giga Mac's (whole face, eye piece or None)
EXPR = {
    'FaceN': ('FaceN', None), 'Openblink': (None, 'openblink'), 'Blink': (None, 'Blink'),
    'Halfblink1': (None, 'Halfblink1'), 'Halfblink2': (None, 'Halfblink2'),
    'Talk': ('FaceN', 'openblink'), 'Attack': ('FaceN', 'openblink'), 'Escape': ('FaceN', 'openblink'),
    'HeavyAttack': ('TalkC', None), 'Ouch': ('TalkC', None), 'HeavyOuch': ('TalkC', None),
    'HeavyAttack2': ('TalkA', None), 'VoiceA': ('TalkA', None), 'Final': ('TalkA', None), 'Hot': ('TalkA', None),
    'DamageFlyFront': ('TalkA', None),
    'Down': ('TalkB', None), 'Capture': ('TalkB', None), 'Furafura': ('TalkB', None),
}
PRIORITY = ['TalkA', 'TalkB', 'TalkC', 'FaceN']


def lst_hash(name):
    return zlib.crc32(name.encode(), 0xFFFFFFFF)


def lst_rows(d):
    n = struct.unpack('>I', d[12:16])[0]
    return [struct.unpack('>III', d[16 + 12 * i:28 + 12 * i]) for i in range(n)]


EMPTY_LST = b'MTAL' + struct.pack('>IHHI', 1, 1, 1, 0)


def state(keys, fr):
    s = 0
    for k in keys:
        if k[0] <= fr:
            s = k[1]
    return s


def to_keys(states):
    keys = [(0, states[0])]
    for f in range(1, len(states)):
        if states[f] != states[f - 1]:
            keys.append((f, states[f]))
    if keys[-1][0] != len(states) - 1:
        keys.append((len(states) - 1, states[-1]))
    return keys


def resolve(entries, rows, motion, src_prefix):
    """entry bytes for motion (FitLittlemacBody...) in a pac whose names use src_prefix: its own or the lst's"""
    own = src_prefix + motion[len(LM):] + '.mta'
    if own in entries:
        return entries[own]
    by_hash = {lst_hash(n[:-4]): n for n in entries}
    h = lst_hash(src_prefix + motion[len(LM):])
    for a, b, _c in rows:
        if a == h and b in by_hash:
            return entries[by_hash[b]]
    return None


def neutral_eyelid(d):
    m = mta.read(d)
    for v in m['vis']:
        want = 1 if v['name'] in (G % 'FaceN', G % 'openblink') else 0
        if any(k[1] != want for k in v['keys']):
            return False
    return not m['mats']


def retarget_eyelid(d):
    m = mta.read(d)
    n = max(1, m['frames'])
    tracks = {v['name'][len('Littlemac_'):-len('_VIS_O_OBJ')]: v['keys'] for v in m['vis']}
    out = {k: [0] * n for k in WHOLE + EYES}
    for f in range(n):
        whole, eye = set(), set()
        for name, keys in tracks.items():
            if name in EXPR and state(keys, f):
                w, e = EXPR[name]
                if w:
                    whole.add(w)
                if e:
                    eye.add(e)
        face = next((p for p in PRIORITY if p in whole), 'FaceN')
        out[face][f] = 1
        if face == 'FaceN':
            pick = next((e for e in ['Blink', 'Halfblink1', 'Halfblink2', 'openblink'] if e in eye), 'openblink')
            out[pick][f] = 1
    vis = [(G % k, to_keys(out[k])) for k in WHOLE[:1] + EYES + WHOLE[1:]]
    return mta.write(m['frames'], [], m['rate'], m['unk'], vis)


def neutral_display(d):
    """vanilla littlemacg's eyelid display.mta hides all 8 face meshes (a faceless head: port_check F4 reads display.mta
    as the results scene's face); FaceN + openblink shown instead, its eye UV kept"""
    m = mta.read(d)
    vis = [(G % k, [(0, 1 if k in ('FaceN', 'openblink') else 0)]) for k in WHOLE[:1] + EYES + WHOLE[1:]]
    mats = [dict(name=mm['name'], hash=mm['hash'], props=[dict(name=p['name'], values=p['values'], u1=p['u1'],
                 u2=p['u2'], type=p['type']) for p in mm['props']]) for mm in m['mats']]
    return mta.write(m['frames'], mats, m['rate'], m['unk'], vis)


def retarget_eye(d):
    m = mta.read(d)
    mats = []
    for mm in m['mats']:
        if mm['hash'] not in GM_EYE_MATS:
            continue
        props = []
        for p in mm['props']:
            vals = [list(v) for v in p['values']]
            if p['name'] == 'NU_colorSamplerUV':
                for v in vals:
                    # v25: Giga Mac's own entries never scale his eye texture (scale 1 on all of vanilla littlemacg's
                    # 3679 frames) and keep their offsets within EYE_U / EYE_V; Little Mac's pained entries scale his
                    # 1.333 - 1.538 and look 0.41 aside, which put Giga Mac's iris outside his eye opening (no
                    # pupil: blank, unopened eyes on 754 frames of 52 entries in v24; gigamac_face_check E1)
                    v[0] = v[1] = 1.0
                    v[2] = min(max(v[2], EYE_U[0]), EYE_U[1])
                    v[3] = min(max(v[3] * EYE_V_SCALE, EYE_V[0]), EYE_V[1])
            props.append(dict(name=p['name'], values=vals, u1=p['u1'], u2=p['u2'], type=p['type']))
        mats.append(dict(name=mm['name'], hash=mm['hash'], props=props))
    return mta.write(m['frames'], mats, m['rate'], m['unk'])


def motion_lengths(pacs):
    """{motion name: frame count} of every .omo in the packs (OMO +0x10: the frame count)"""
    out = {}
    for p in pacs:
        if os.path.isfile(p):
            for n, d in omo.pac_read(p):
                if n.endswith('.omo'):
                    out[n[:-4]] = struct.unpack('>H', d[0x10:0x12])[0]
    return out


def fighter_motion_pacs(root):
    mdir = os.path.join(root, 'motion')
    return [os.path.join(mdir, d, 'main.pac') for d in sorted(os.listdir(mdir))] if os.path.isdir(mdir) else []


def retime(d, frames):
    """the entry stretched to `frames`: visibility keys at scaled frames, per-frame values resampled (nearest)"""
    m = mta.read(d)
    old = m['frames']
    if old == frames or old < 2 or frames < 2 or any(mm.get('pattern') for mm in m['mats']):
        return d
    k = (frames - 1) / float(old - 1)
    vis = []
    for v in m['vis']:
        keys = []
        for key in v['keys']:
            nf = int(round(key[0] * k))
            if keys and keys[-1][0] == nf:
                keys[-1] = (nf, key[1])
            else:
                keys.append((nf, key[1]))
        vis.append((v['name'], keys))
    mats = []
    for mm in m['mats']:
        props = []
        for p in mm['props']:
            vals = p['values']
            if len(vals) > 1:
                vals = [list(vals[min(len(vals) - 1, int(round(i / k)))]) for i in range(frames)]
            props.append(dict(name=p['name'], values=vals, u1=p['u1'], u2=p['u2'], type=p['type']))
        mats.append(dict(name=mm['name'], hash=mm['hash'], props=props))
    return mta.write(frames, mats, m['rate'], m['unk'], vis)


def build(van_gm, van_lm, motion_pacs, retarget=True, blink=True, retime_on=True):
    """{pac name: ([(entry, bytes)], log)}"""
    gm_dir, lm_dir = (os.path.join(r, 'model/body/c00') for r in (van_gm, van_lm))
    lengths = motion_lengths(motion_pacs)
    motions = [n for n in lengths if n.startswith(LM)]
    src_len = {}
    for n, f in motion_lengths(fighter_motion_pacs(van_gm)).items():
        if n.startswith(GM):
            src_len[('gm', LM + n[len(GM):])] = f
    for n, f in motion_lengths(fighter_motion_pacs(van_lm)).items():
        src_len[('lm', n)] = f
    out = {}
    for pac in PACS:
        gents = dict(omo.pac_read(os.path.join(gm_dir, pac)))
        lents = dict(omo.pac_read(os.path.join(lm_dir, pac)))
        grows = lst_rows(gents.get('material_anime.lst', EMPTY_LST))
        lrows = lst_rows(lents.get('material_anime.lst', EMPTY_LST))
        ents, log = [], {'gm': 0, 'gm_dropped_for_blink': 0, 'lm': 0, 'default': 0, 'retimed': []}

        def timed(m, d, src):
            if retime_on and mta.read(d)['frames'] == src_len.get((src, m)) != lengths[m]:
                log['retimed'].append('%s %d -> %d' % (m[len(LM):], src_len[(src, m)], lengths[m]))
                return retime(d, lengths[m])
            return d

        for m in motions:
            d = resolve(gents, grows, m, GM)
            lm_d = resolve(lents, lrows, m, LM)
            if d is not None:
                if blink and pac.endswith('eyelid.pac') and lm_d is None and neutral_eyelid(d):
                    log['gm_dropped_for_blink'] += 1
                    continue
                ents.append((m + '.mta', timed(m, d, 'gm')))
                log['gm'] += 1
            elif retarget and lm_d is not None:
                r = retarget_eyelid(lm_d) if pac.endswith('eyelid.pac') else retarget_eye(lm_d)
                ents.append((m + '.mta', timed(m, r, 'lm')))
                log['lm'] += 1
            else:
                log['default'] += 1
        for name in ('default.mta', 'display.mta'):
            if name in gents:
                d = gents[name]
                if name == 'default.mta' and blink and pac.endswith('eyelid.pac'):
                    d = retarget_eyelid(lents['default.mta'])
                if name == 'display.mta' and pac.endswith('eyelid.pac'):
                    d = neutral_display(d)
                ents.append((name, d))
        ents.append(('material_anime.lst', EMPTY_LST))
        out[pac] = (ents, log)
    return out


def write(res, out_model_body, costumes=('c00', 'l00')):
    for cdir in costumes:
        os.makedirs(os.path.join(out_model_body, cdir), exist_ok=True)
        for pac, (ents, _log) in res.items():
            omo.pac_write(os.path.join(out_model_body, cdir, pac), ents)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) < 4:
        sys.exit(__doc__)
    res = build(args[0], args[1], args[3:], '--no-retarget' not in sys.argv, '--no-blink' not in sys.argv,
                '--no-retime' not in sys.argv)
    write(res, args[2])
    for pac, (ents, log) in res.items():
        r = log.pop('retimed')
        print(pac, len(ents), 'entries', log, '; retimed %d: %s' % (len(r), ', '.join(r)))


if __name__ == '__main__':
    main()
