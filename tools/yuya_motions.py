#!/usr/bin/env python3
"""Yuya's and Highway Star's motions from ASBR (phase 3: fighters/yuya/README.md "## Phase 3: motions").

  python3 -I tools/yuya_motions.py --src ASBR_DIR --base PHASE1_FIGHTER --exe RPX \\
      --skeleton body_skeleton.json --vbn body/c00/model.vbn \\
      --tico-skeleton tico_skeleton.json --tico-vbn tico/c00/model.vbn --out OUT [--only REGEX]

ASBR_DIR       the unpacked ASBR files: 4fgm01bod1 / mot* / prm (Yuya), 4hws01bod1 / mot* / prm (Highway Star)
PHASE1_FIGHTER phase 1's data/fighter/yuya (unzipped): its motion/body* folders (Rosalina's motions, the slots)
RPX            a vanilla cross_f.rpx: the motion tables' flags (loop 0x2, move 0x4) of Rosalina (kind 0x27) and Luma
--skeleton ... phase 2's sidecars and model.vbn (tools/xfbin_skeleton.py; the bind frames each motion keys against);
               left out: the build plan's table on ASBR's own skeleton (asbr_anim_to_omo.Target.default)
OUT            gets fighter/yuya/motion/{body,bodyentry,bodyresult,bodyroutemap,tico}/*.pac at their install paths,
               yuya_motions.json (every slot: its clips, entry, frames, loop / root; Highway Star's motion table) and
               yuya_motions.txt (the same as a list), modanimnames.txt (the ModAnimNames section)
--only REGEX   convert only the slot keys it matches (e.g. '^[ABC]': the basics and normals); the others keep
               Rosalina's motion (and Highway Star his idle)
--follow-ups   (bug 1216 G1 / G7) convert only the follow-up motions ASBR plays after a Stand-on move connects
               (FOLLOW_UPS: no Rosalina slot of their own, so not the Mapper's; exe step yuya_motions2's slots 0x265 /
               0x266 and tico 148 / 149) and append them to --body-pac / --tico-pac (the shipped packs; default
               BASE's): OUT gets the two packs and yuya_motions.json with only these records

**Slots.** The Moveset Mapper's rules for Yuya (tools/MovesetMapper/rules/asbr_4fgm01.json) on Rosalina's slots, the
"main" set (Stand off) and "stand_on" (Stand on), through moveset_automap.suggest with each clip's facts read from the
xfbin (asbr_prm's rate sets: the same facts the converter's sidecars carry). A slot with no pick keeps Rosalina's
motion. Stand on: a slot whose Yuya clip (pieces, entry, hold) is Stand off's shares Stand off's body motion; one that
differs gets a new body motion `<group>StandOn<name>` (A00Wait1 -> A00StandOnWait1; script StandOnWait1), which needs
a motion-table slot (phase 4/5: tools/extra_kinds.json "motions", the exe; proposed in yuya_motions.json).

**Highway Star** (motion/tico/main.pac, Luma's article): a full pack, every one of his 140 bones keyed in every
motion (port_check A1). A Stand-on slot's paired clip (ASBR's MOT_FOLLOW: the Stand plays its entry of the same id)
goes under Luma's name for that slot when Luma has one (FitRosettaTicoMainC00Attack11: its index in the exe's tico
motion table 0x10421320 is known), else under a new `<group>Hs<name>` (C01HsAttackS3S); a Stand-off slot's own pairing
(a special where he appears) under `<group>HsOff<name>`. Luma's other names get the Highway Star clip nearest their
meaning (his walk, dash, jump, fall, landing, shield, damage; else his idle). yuya_motions.json "tico" lists each with
its hash, table index (or "new") and the Yuya motions it goes with: the MSC (phase 4/5) plays it when Yuya plays them.

**Highway Star in Yuya's motions.** The proxies HS_TrallN / HS_NeckN / HS_SpineN (Yuya's joints 1002-1004) are keyed
from the paired Highway Star clip (his trall / neck / spine, frame for frame on his own timeline, in Yuya's space: the
clip's placement relative to Yuya, as ASBR stores it), so Yuya's ACMD can put hitboxes and effects on him.

**Timing, loops, travel.** asbr_anim_to_omo: anm frames are 1/30 s, sampled every half frame with the PRM entry's
speeds baked (Yuya's from his entry, Highway Star's from his own, so the two stay in step when ASBR's differ). A slot
whose Rosalina motion loops (flag 0x2) loops (0 .. the clip's end: the last frame its first pose); a slot whose
Rosalina motion moves the fighter (flag 0x4: walks, runs, rolls) gets her TransN travel per frame (ASBR's trall never
moves: ASBR moves its characters in code). lhand / rhand: a converted motion's entry is emptied (Rosalina's finger
poses key LHandN / LHaveN too).

**Phase 2 fixes** (fighters/yuya/README.md "Phase 2 fixes: size, shield, idle"):
- ThrowN (joint 26: the shield bubble's centre, func_456; where a caught fighter is held) in every converted body
  motion is the base motion's own ThrowN relative to TransN (throw_joint_from_base: sized by the hip heights, frame for
  frame when the lengths match, else stretched); ASBR has no such bone and the bind left it at his feet. Needs the
  base's vbn (--base-vbn, default BASE/model/body/c00/model.vbn).
- Wait1 / FreeWait1 (body and Highway Star): LOOP_CYCLES idle cycles in one motion (the second idle's rate).
- Guard (and Highway Star's pair): held on its first frame for the base's 361 frames (the frame is the stick's angle).
"""
import argparse
import json
import math
import os
import re
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import asbr_anim_to_omo as C  # noqa: E402
import asbr_prm  # noqa: E402
import moveset_automap as AM  # noqa: E402
import moveset_mapper as mm  # noqa: E402
import omo  # noqa: E402

RULES = os.path.join(HERE, 'MovesetMapper', 'rules', 'asbr_4fgm01.json')
YUYA, HS = '4fgm01', '4hws01'
ROSA_KIND = 0x27
TICO_TABLE, TICO_COUNT = 0x10421320, 121        # Luma's motion table (0x10183814 = {table, 121}: [hash, flags] each)
BODY_PREFIX, TICO_PREFIX = 'FitRosettaBodyMain', 'FitRosettaTicoMain'
TRANSN = 0x524406E2
FOLDERS = ('body', 'bodyentry', 'bodyresult', 'bodyroutemap')
KEY_RX = re.compile(r'^([A-Z]\d\d)([A-Z].*)$')
PROXIES = {'HS_TrallN': 'trall', 'HS_NeckN': 'neck', 'HS_SpineN': 'spine'}
# idles played several times over in one motion. Wait1's end is where the game rolls for Wait2 / Wait3 (yuya.c
# func_681 / 682 -> FighterUtil 0xd, exe 0x030B029C: a roll 1 - 100 on vl group 2's odds, Rosalina's slots' Wait1 35 /
# Wait2 35 / Wait3 30, only out of Wait1): one ASBR idle (51 anm frames, 101 game frames) made a 125-frame JoJo pose
# every 2.6 s on average (45 % of his standing time); three cycles (301 frames) make it 7.7 s (21 %); Rosalina's own
# 184-frame Wait1 4.7 s (36 %, her variants short). Highway Star's paired Wait1 (played at Yuya's frame) and his
# FreeWait1 get the same three cycles
LOOP_CYCLES = {'A00Wait1': 3, 'A00FreeWait1': 3}
# held on its first frame for the base's length (body and Highway Star's pair): Guard's frame is the stick's angle
# (func_455: MotionModule 0x34, 0 - 360; Rosalina's and every vanilla Guard are 361 frames)
HOLD_BASE = {'B00Guard'}

# the follow-ups (bug 1216 G1 / G7, exe step yuya_motions2): ASBR plays them after a Stand-on move connects, so no
# Rosalina slot holds them and the Mapper's plan never picks them. (body key, Yuya clip, PRM entry, Highway Star key,
# his clip, the base motion whose ThrowN the body motion takes (where the caught fighter is held), Rosalina's slot it
# follows (its README slot name)). Both stand still (motion-table flags 0: no loop, no base travel; ASBR moves Yuya in
# spa_08_hit by ME_FWDVELOCITY_SET -30 x 3 anm frames, left out: the caught fighter hangs on his ThrowN)
FOLLOW_UPS = (
    ('D00StandOnSpecialNHit', '4fgm01_spa_08_hit', 'PL_ANM_SPA_S_14', 'D00HsSpecialNHit', '4hws01_spa_08_hit',
     'E00CatchWait', 'D00SpecialN'),
    ('C00StandOnAttackDashHit', '4fgm01_spa_09_hit', 'PL_ANM_SPA_S_16', 'C00HsAttackDashHit', '4hws01_spa_09_hit',
     'C00AttackDash', 'C00AttackDash'),
)

# Luma's names no Stand-on slot pairs: the Highway Star clip nearest their meaning (first match), else his idle
LUMA_FALLBACK = [
    (r'^D04Final$', 'hha_01'),              # his Final Smash clip (ASBR pairs the Stand's hha_01 with Yuya's)
    (r'Wait|TurnSpot|Rebirth|Entry|Appeal|Happy|Worry|Win|Catch|Special|Final|Attack', 'bas_s_nut'),
    (r'Turn', 'bas_s_nut_turn'), (r'WalkBrake|RunBrake', 'bas_s_nut'), (r'Walk', 'bas_s_walk_front'),
    (r'Dash|Run', 'bas_s_dash_front'), (r'JumpSquat', 'bas_s_nut_jump'), (r'Jump', 'bas_s_jump_front'),
    (r'Fall', 'bas_s_jump_lp'), (r'Landing', 'bas_s_land'), (r'Shield', 'grd_s_nut_lp'),
    (r'DamageFly', 'dmg_s_blow_up'), (r'Damage', 'dmg_s_nut'), (r'DownBound', 'dmg_s_air'),
]


def stand_key(key, tag='StandOn'):
    """A00Wait1 -> A00StandOnWait1 (a Stand-on body motion's key; tag 'Hs' / 'HsOff': Highway Star's new names)"""
    m = KEY_RX.match(key)
    if not m:
        raise ValueError('not a motion key: %r' % key)
    return m.group(1) + tag + m.group(2)


def anim_hash(name):
    """a motion table's hash of an animation (its name without .omo: crc32 seeded 0xFFFFFFFF, port_check X7)"""
    return zlib.crc32(name.encode(), 0xFFFFFFFF) & 0xFFFFFFFF


def script_hash(script):
    return zlib.crc32(script.lower().encode()) & 0xFFFFFFFF


# ---------------------------------------------------------------- inputs
def read_base(fighter):
    """{folder: {pac file: [(name, omo bytes)]}} of phase 1's motion folders"""
    out = {}
    for f in FOLDERS + ('tico',):
        d = os.path.join(fighter, 'motion', f)
        if os.path.isdir(d):
            out[f] = {p: omo.pac_read(os.path.join(d, p)) for p in sorted(os.listdir(d)) if p.endswith('.pac')}
    return out


def table_flags(rpx):
    """({anim hash: flags} of Rosalina's motion table, [(hash, flags)] of Luma's) from the executable"""
    import mtable
    import rpx_patch as R
    body = {h: f for h, f in mtable.motion_table(rpx, ROSA_KIND)['main'] if h}
    d, _a, _b, secs = R.load(rpx)
    cache = {}
    tico = [(R.read_u32(d, secs, TICO_TABLE + 8 * i, cache), R.read_u32(d, secs, TICO_TABLE + 8 * i + 4, cache))
            for i in range(TICO_COUNT)]
    return body, tico


def facts(rules, rigs):
    """the Moveset Mapper's clip facts (moveset_automap.clip_facts) from the xfbin: frames and PRM rate sets"""
    out = []
    for rig in rigs:
        for name in rig.names():
            frames, _loop = rig.length(name)
            n = int(math.floor(frames + 1e-6)) + 1
            es = rig.entries.get(name) or []
            sets = [asbr_prm.rate_set(e) for e in es]
            out.append(AM.clip_facts(rules, name, name, name, n, C.ANM_FPS, sets[0] if sets else None,
                                     [s['entry'] for s in sets]))
    return out


def plan(rules, fx, base):
    """{set id: {slot id 'folder/key': suggestion}} for "main" and "stand_on" on the base's slots"""
    slots = []
    for folder in FOLDERS:
        pac = (base.get(folder) or {}).get('main.pac')
        if not pac:
            continue
        for name, _d in sorted(pac):
            key = name[len(BODY_PREFIX):-4]
            slots.append({'folder': folder, 'key': key, 'script': mm.script_name(key), 'new': False})
    return {s: {g['slot']: g for g in AM.suggest(rules, fx, slots, s)} for s in ('main', 'stand_on')}


# ---------------------------------------------------------------- jobs
class Job:
    """one motion to write: body (Yuya) or tico (Highway Star)"""

    def __init__(self, **kw):
        self.hs = None              # the paired Highway Star clip (pieces, entry) for a body motion
        self.hold = None
        self.slots = []
        self.__dict__.update(kw)

    def name(self):
        return (TICO_PREFIX if self.kind == 'tico' else BODY_PREFIX) + self.key

    def spec(self):
        return (tuple(self.pieces), self.entry, self.hold)


def _pieces(sg):
    return [(p['raw'], int(p.get('first', 0)), int(p.get('last', max(0, int(p['frames']) - 1)))) for p in sg['pieces']]


def _hs_part(sg):
    """the suggestion's Highway Star clip: ([(anm, first, last)], entry) or None (none, or borrowed)"""
    for pt in sg.get('parts') or []:
        if pt.get('pieces'):
            return [(x['source'], int(x['first']), int(x['last'])) for x in pt['pieces']], pt.get('rates_from')
    return None


def _entry(sg):
    if sg.get('entry'):
        return sg['entry']
    es = sg['pieces'][0].get('entries') or [] if sg['pieces'] else []
    return es[0] if es else ''


def make_jobs(sugs, base, only=None):
    """(body jobs {folder: {key: Job}}, Highway Star jobs {key: Job}, skipped notes) from the two sets' suggestions"""
    body = {f: {} for f in FOLDERS}
    tico = {}
    notes = []
    luma = {n[len(TICO_PREFIX):-4] for n, _d in (base.get('tico') or {}).get('main.pac', [])}
    main, on = sugs['main'], sugs['stand_on']
    for sid in sorted(set(main) | set(on)):
        folder, key = sid.split('/', 1)
        if only and not re.search(only, key):
            continue
        m, o = main.get(sid), on.get(sid)
        mj = None
        if m and m['use'] == 'source':
            mj = Job(kind='body', folder=folder, key=key, base_key=key, pieces=_pieces(m), entry=_entry(m),
                     hold=m.get('hold'), why=m['why'], level=m['level'], slots=['Stand off ' + sid])
            body[folder][key] = mj
            hs = _hs_part(m)
            inherited = o is not None and (o.get('inherit') or (o['use'] == 'source' and _pieces(o) == mj.pieces and
                                                                   _entry(o) == mj.entry and o.get('hold') == mj.hold
                                                                   and _hs_part(o) == hs))
            if hs:      # Highway Star in a Stand-off move (a special): Luma's name when Stand on is the same move
                tkey = key if inherited and key in luma else stand_key(key, 'Hs' if inherited else 'HsOff')
                mj.hs = hs
                mj.hs_key = tkey
                tico[tkey] = Job(kind='tico', folder='tico', key=tkey, base_key=key, pieces=hs[0], entry=hs[1] or '',
                                 why='with Yuya\'s ' + mj.name(), level=m['level'], yuya=[mj.name()])
        if not o or o['use'] != 'source' or o.get('inherit'):
            if o and o['use'] == 'base' and o['level'] == 'choose':
                notes.append('Stand on %s: yours to choose (%s)' % (sid, o['why'][:120]))
            if mj is not None and o is not None:
                mj.slots.append('Stand on ' + sid)
            continue
        hs = _hs_part(o)
        if mj is not None and _pieces(o) == mj.pieces and _entry(o) == mj.entry and o.get('hold') == mj.hold:
            oj = mj                 # the same Yuya clip: one body motion; Highway Star's pairing on it
            oj.slots.append('Stand on ' + sid)
        else:
            okey = stand_key(key)
            oj = Job(kind='body', folder=folder, key=okey, base_key=key, pieces=_pieces(o), entry=_entry(o),
                     hold=o.get('hold'), why=o['why'], level=o['level'], slots=['Stand on ' + sid], new=True)
            body[folder][okey] = oj
        if any(pt.get('borrow') for pt in o.get('parts') or []):
            notes.append('Stand on %s: Highway Star borrows %s (not converted: his idle meanwhile)' % (
                sid, ', '.join('%s from %s' % (pt['borrow']['script'], pt['borrow']['hint'])
                               for pt in o['parts'] if pt.get('borrow'))))
        if hs and oj.hs is None:
            tkey = key if key in luma else stand_key(key, 'Hs')
            oj.hs, oj.hs_key = hs, tkey
            if tkey in tico:
                tico[tkey].yuya.append(oj.name())
            else:
                tico[tkey] = Job(kind='tico', folder='tico', key=tkey, base_key=key, pieces=hs[0], entry=hs[1] or '',
                                 why='with Yuya\'s ' + oj.name(), level=o['level'], yuya=[oj.name()])
    for k in sorted(luma):
        if k in tico:
            continue
        clip = next((c for rx, c in LUMA_FALLBACK if re.search(rx, k)), 'bas_s_nut')
        tico[k] = Job(kind='tico', folder='tico', key=k, base_key=k, pieces=[('%s_%s' % (HS, clip), 0, -1)], entry='',
                      why='Luma\'s %s: Highway Star\'s %s' % (k, clip), level='fallback', yuya=[])
    return body, tico, notes


# ---------------------------------------------------------------- conversion
def base_travel(data, n):
    """the base motion's TransN travel per frame (its own curve when the lengths match, else its travel per frame
    carried linearly: ue4_fighter.base_root)"""
    o = omo.Omo(data)
    pos = [np.array((o.sample(TRANSN, f) or ((0.0, 0.0, 0.0),))[0], np.float64) for f in range(o.frames)]
    pos = [p - pos[0] for p in pos]
    if o.frames == n:
        return np.array(pos)
    per = pos[-1] / max(o.frames - 1, 1)
    return np.array([per * i for i in range(n)])


def _fill_last(pieces, rig):
    out = []
    for a, f, last in pieces:
        if last < 0:
            frames, _l = rig.length(a)
            last = int(math.floor(frames + 1e-6))
        out.append((a, f, last))
    return out


def proxy_bake(tgt, hrig, hs_clip, offset=(0.0, 0.0, 0.0)):
    """overrides for Yuya's HS_* joints from a converted Highway Star clip's source worlds: each joint's world is his
    trall / neck / spine's [A R_hs C_p | scale A t_hs] (C_p: the joint's bind frame at his rest), frame k of Yuya's
    motion taking his frame min(k, last)"""
    pre = hrig.prefix
    out = {}
    W = hs_clip.W
    for jn, src in PROXIES.items():
        i = tgt.index.get(jn)
        s = hrig.sk.index.get(pre + src if src != 'trall' else pre + 'trall')
        if i is None or s is None:
            continue
        rest = C.ortho(hrig.sk.world[s][:3, :3])
        cp = (C.A3 @ rest).T @ tgt.bind_R[i]
        rot = np.array([C.A3 @ C.ortho(m) @ cp for m in W[:, s, :3, :3]])
        pos = tgt.scale * np.einsum('ij,nj->ni', C.A3, W[:, s, :3, 3]) + np.asarray(offset)
        out[i] = (rot, pos)
    return out


def repeat_pieces(pieces, cycles):
    """a loop's pieces played `cycles` times in one motion: every cycle but the last drops its final frame (a loop's
    last frame is its first pose again), so the joined clip still ends on the first pose"""
    if cycles <= 1:
        return list(pieces)
    once = list(pieces[:-1]) + [(pieces[-1][0], pieces[-1][1], pieces[-1][2] - 1)]
    return once * (cycles - 1) + list(pieces)


def _chain_world(o, bones, chain, fr):
    """the world matrix of the last bone of `chain` (indices root first) at frame fr; a bone the motion lacks keeps
    the identity, as omo.world"""
    m = np.eye(4)
    for i in chain:
        s = o.sample(bones[i][2], fr)
        m = m @ (np.array(omo.trs(*s)) if s else np.eye(4))
    return m


def _chain(bones, name):
    idx = {b[0]: i for i, b in enumerate(bones)}
    out, i = [], idx[name]
    while 0 <= i < len(bones):
        out.append(i)
        i = bones[i][1]
    return out[::-1]


def throw_joint_from_base(tgt, clip, base_omo, base_bones):
    """ThrowN (ACMD / MSC joint 26: the shield bubble's centre, func_456 scales it by the shield's health; where a
    caught fighter is held) set from the base motion's own ThrowN, relative to TransN, in place of the bind local
    under RotN the conversion gives it (at the feet: phase 2's shield on his feet). ASBR has no such bone. The base's
    track is taken frame for frame when the lengths match (Guard: 361 frames, the frame is the stick's angle), else
    stretched over the motion; sized by k = his HipN height over the base's in the two motions (his guard crouches
    lower than Rosalina's), clamped 0.75 - 1.25. Changes clip in place; returns k"""
    t, h, th = tgt.index['TransN'], tgt.index['HipN'], tgt.index['ThrowN']
    o = omo.Omo(base_omo)
    nb, n = o.frames, clip.frames
    ct, cr, ch = _chain(base_bones, 'TransN'), _chain(base_bones, 'ThrowN'), _chain(base_bones, 'HipN')
    rel_p, rel_r, hip_b = np.zeros((nb, 3)), np.zeros((nb, 3, 3)), np.zeros(nb)
    for f in range(nb):
        wt = np.linalg.inv(_chain_world(o, base_bones, ct, f))
        w = wt @ _chain_world(o, base_bones, cr, f)
        rel_p[f], rel_r[f] = w[:3, 3], C.ortho(w[:3, :3])
        hip_b[f] = (wt @ _chain_world(o, base_bones, ch, f))[1, 3]
    hip_y = np.einsum('nji,nj->ni', clip.R[:, t], clip.P[:, h] - clip.P[:, t])[:, 1]
    k = float(np.clip(hip_y.mean() / max(hip_b.mean(), 1e-6), 0.75, 1.25))
    u = np.arange(n) * ((nb - 1) / max(n - 1, 1)) if nb != n else np.arange(n, dtype=np.float64)
    lo = np.floor(u).astype(int)
    hi = np.minimum(lo + 1, nb - 1)
    a = (u - lo)[:, None]
    p = rel_p[lo] * (1 - a) + rel_p[hi] * a
    clip.P[:, th] = clip.P[:, t] + k * np.einsum('nij,nj->ni', clip.R[:, t], p)
    clip.R[:, th] = np.einsum('nij,njk->nik', clip.R[:, t], rel_r[np.rint(u).astype(int)])
    clip.lp, clip.lq, clip.ls = tgt.locals(clip.R, clip.P, clip.ls)
    return k


def run_job(job, rig, tgt, flags, base_omo, hrig=None, htgt=None, hs_cache=None, base_bones=None, hold_len=None):
    """convert one job; returns (omo bytes, info dict)"""
    pieces = _fill_last(job.pieces, rig)
    fl = flags.get(anim_hash(BODY_PREFIX + job.base_key) if job.kind == 'body' else job.name(), 0)
    if getattr(job, 'fixed_flags', None) is not None:
        fl = job.fixed_flags        # a follow-up (FOLLOW_UPS): its own table flags
    loop = bool(fl & 2)
    move = bool(fl & 4) and job.kind == 'body'
    cycles = LOOP_CYCLES.get(job.key, 1)
    pieces = repeat_pieces(pieces, cycles)
    rates = rig.rates(pieces[0][0], job.entry or None) if not loop else []
    held = hold = None
    if job.hold is not None and job.hold >= 0:
        held = job.hold
        hold = omo.Omo(base_omo).frames if base_omo else 30
    elif job.base_key in HOLD_BASE:
        held = 0
        hold = hold_len or (omo.Omo(base_omo).frames if base_omo else 30)
    n, _p = C.joined(rig, pieces)
    times = C.timeline(n, rates, loop, 'source', hold or 0, held)
    travel = base_travel(base_omo, len(times)) if move and base_omo else None
    overrides = None
    if job.kind == 'body' and job.hs and hrig is not None:
        hc = hs_cache.get(job.hs_key)
        if hc is not None:
            ov = proxy_bake(tgt, hrig, hc)
            m = hc.W.shape[0]
            idx = [min(k, m - 1) for k in range(len(times))]
            overrides = lambda _t: {i: (r[idx], p[idx]) for i, (r, p) in ov.items()}  # noqa: E731
    clip = C.convert(rig, tgt, pieces, rates, loop, 'source', hold or 0, held, root='base' if move else 'keep',
                     base_travel=travel, overrides=overrides)
    throw_k = None
    if job.kind == 'body' and base_omo and base_bones and 'ThrowN' in tgt.index:
        throw_k = throw_joint_from_base(tgt, clip, base_omo, base_bones)
    head = omo.Omo(base_omo).head if base_omo else C.OMO_HEAD
    info = {'motion': job.name(), 'kind': job.kind, 'folder': job.folder, 'slots': job.slots,
            'clips': ['%s[%d-%d]' % p for p in pieces], 'entry': job.entry or '', 'rates': rates,
            'frames': clip.frames, 'loop': loop, 'root': 'base travel' if move else 'in place', 'level': job.level,
            'why': job.why, 'new': bool(getattr(job, 'new', False))}
    if held is not None:
        info['held'] = held
    if cycles > 1:
        info['cycles'] = cycles
    if throw_k is not None:
        info['throw_joint_k'] = round(throw_k, 4)
    if job.kind == 'body' and job.hs:
        info['highway_star'] = TICO_PREFIX + job.hs_key
    if job.kind == 'tico':
        info['yuya'] = job.yuya
    return C.omo_bytes(tgt, clip.lp, clip.lq, clip.ls, head), info, clip


def _hand_dummy(data, ours):
    """a hand-layer entry emptied: one constant node on a base bone the target doesn't have"""
    o = omo.Omo(data)
    h = next((n[1] for n in o.nodes if n[1] not in ours), None)
    if h is None:
        h = 0x0DEAD0FF
    o.nodes = [[omo.ROT | (7 << 12), h, struct.pack('>3f', 0, 0, 0), [b''] * o.frames]]
    return o.encode()


def build(a, log=print):
    base = read_base(a.base)
    yrig = C.SourceRig(a.src, YUYA)
    hrig = C.SourceRig(a.src, HS)
    btgt = C.Target.load(a.skeleton, yrig, C.STANDARD, None, a.vbn)
    ttgt = C.Target.load(a.tico_skeleton, hrig, C.STANDARD_TICO, None, a.tico_vbn)
    for t in (btgt, ttgt):
        log('target %s: %d bones, scale %g%s' % (t.origin, len(t.bones), t.scale, '; vbn agrees within %.2g rad, %.2g'
                                                 % (t.c_error, t.fit_error) if getattr(t, 'vbn', None) else ''))
    bflags, tico_tab = table_flags(a.exe)
    tflags = {}
    tidx = {}
    for i, (h, f) in enumerate(tico_tab):
        if h:
            tflags.setdefault(h, f)
            tidx.setdefault(h, []).append(i)
    rules = AM.load_resolved(a.rules)
    fx = facts(rules, [yrig, hrig])
    sugs = plan(rules, fx, base)
    body, tico, notes = make_jobs(sugs, base, a.only)
    # Highway Star first (the proxies in Yuya's motions come from his clips)
    tflag_by_name = {}
    for k, j in tico.items():
        h = anim_hash(j.name())
        tflag_by_name[j.name()] = tflags.get(h, 0)
    for k, j in tico.items():       # a new Highway Star motion loops when its Yuya motion's slot does
        if anim_hash(j.name()) not in tflags:
            tflag_by_name[j.name()] = bflags.get(anim_hash(BODY_PREFIX + j.base_key), 0) & 2
    report = {'body': [], 'tico': [], 'kept': [], 'notes': notes}
    hs_cache, tico_out = {}, {}
    luma = dict((base.get('tico') or {}).get('main.pac', []))
    rosa = dict((base.get('body') or {}).get('main.pac', []))
    base_vbn = a.base_vbn or os.path.join(a.base, 'model', 'body', 'c00', 'model.vbn')
    base_bones = omo.vbn_read(base_vbn) if os.path.exists(base_vbn) else None
    if base_bones is None:
        log('no base model.vbn (%s): ThrowN keeps its bind local' % base_vbn)
    for k, j in sorted(tico.items()):
        bo = rosa.get(BODY_PREFIX + j.base_key + '.omo')
        hold_len = omo.Omo(bo).frames if j.base_key in HOLD_BASE and bo else None
        data, info, clip = run_job(j, hrig, ttgt, tflag_by_name, luma.get(j.name() + '.omo'), hold_len=hold_len)
        h = anim_hash(j.name())
        info.update(hash='0x%08X' % h, table_index=tidx.get(h, 'new'), script=mm.script_name(k))
        hs_cache[k] = clip
        tico_out[j.name() + '.omo'] = data
        report['tico'].append(info)
    out_root = os.path.join(a.out, 'fighter', 'yuya', 'motion')
    ours = {b['hash'] for b in btgt.bones}
    for folder in FOLDERS:
        pacs = base.get(folder)
        if not pacs:
            continue
        mainpac = pacs['main.pac']
        have = dict(mainpac)
        done = {}
        for key, j in sorted(body[folder].items()):
            bo = have.get(BODY_PREFIX + j.base_key + '.omo')
            data, info, _clip = run_job(j, yrig, btgt, bflags, bo, hrig, ttgt, hs_cache, base_bones)
            info.update(hash='0x%08X' % anim_hash(j.name()), script=mm.script_name(key))
            done[j.name() + '.omo'] = data
            report['body'].append(info)
        entries = [(n, done.get(n, d)) for n, d in mainpac] + sorted((n, d) for n, d in done.items() if n not in have)
        for n, _d in mainpac:
            if n not in done:
                report['kept'].append('%s/%s' % (folder, n[:-4]))
        d = os.path.join(out_root, folder)
        os.makedirs(d, exist_ok=True)
        omo.pac_write(os.path.join(d, 'main.pac'), entries)
        for p, ents in pacs.items():
            if p == 'main.pac':
                continue
            if p in ('lhand.pac', 'rhand.pac'):
                ents = [(n, _hand_dummy(dd, ours) if n in done else dd) for n, dd in ents]
            omo.pac_write(os.path.join(d, p), ents)
        log('%s: %d motions, %d converted (%d new), %d Rosalina\'s' % (
            folder, len(entries), len(done), len([n for n in done if n not in have]), len(mainpac) - len(
                [n for n in done if n in have])))
    d = os.path.join(out_root, 'tico')
    os.makedirs(d, exist_ok=True)
    order = [n for n, _d in (base.get('tico') or {}).get('main.pac', [])]
    omo.pac_write(os.path.join(d, 'main.pac'), [(n, tico_out[n]) for n in order if n in tico_out] +
                  sorted((n, v) for n, v in tico_out.items() if n not in order))
    log('tico: %d motions (%d of Luma\'s names, %d new)' % (len(tico_out), len([n for n in tico_out if n in order]),
                                                          len([n for n in tico_out if n not in order])))
    report['skeleton'] = {'body': btgt.origin, 'tico': ttgt.origin}
    report['motion_table_proposal'] = [
        {'anim': i['motion'], 'hash': i['hash'], 'flags': '0x%X' % ((2 if i['loop'] else 0) | (4 if i['root'] != 'in place' else 0)),
         'script': i['script'], 'for': i['slots']} for i in report['body'] if i['new']]
    report['tico_new'] = [{'anim': i['motion'], 'hash': i['hash'], 'loop': i['loop'], 'yuya': i['yuya']}
                          for i in report['tico'] if i['table_index'] == 'new' and i['yuya']]
    write_report(a.out, report)
    return report


def build_follow_ups(a, log=print):
    """the FOLLOW_UPS motions (--follow-ups): converted as the Stand-on slots are, appended to the shipped packs"""
    base = read_base(a.base)
    yrig = C.SourceRig(a.src, YUYA)
    hrig = C.SourceRig(a.src, HS)
    btgt = C.Target.load(a.skeleton, yrig, C.STANDARD, None, a.vbn)
    ttgt = C.Target.load(a.tico_skeleton, hrig, C.STANDARD_TICO, None, a.tico_vbn)
    rosa = dict((base.get('body') or {}).get('main.pac', []))
    base_vbn = a.base_vbn or os.path.join(a.base, 'model', 'body', 'c00', 'model.vbn')
    base_bones = omo.vbn_read(base_vbn)
    bpac = a.body_pac or os.path.join(a.base, 'motion', 'body', 'main.pac')
    tpac = a.tico_pac or os.path.join(a.base, 'motion', 'tico', 'main.pac')
    bents, tents = omo.pac_read(bpac), omo.pac_read(tpac)
    report = {'body': [], 'tico': [], 'kept': [], 'notes': ['follow-ups only (--follow-ups): appended to %s / %s' % (
        bpac, tpac)]}
    hs_cache, bnew, tnew = {}, [], []
    for key, yclip, entry, hkey, hclip, throw_key, slot in FOLLOW_UPS:
        tj = Job(kind='tico', folder='tico', key=hkey, base_key=slot, pieces=[(hclip, 0, -1)], entry=entry,
                 why='with Yuya\'s ' + BODY_PREFIX + key, level='follow-up', yuya=[BODY_PREFIX + key], fixed_flags=0)
        data, info, clip = run_job(tj, hrig, ttgt, {}, None)
        info.update(hash='0x%08X' % anim_hash(tj.name()), table_index='new', script=mm.script_name(hkey))
        hs_cache[hkey] = clip
        tnew.append((tj.name() + '.omo', data))
        report['tico'].append(info)
        bj = Job(kind='body', folder='body', key=key, base_key=throw_key, pieces=[(yclip, 0, -1)], entry=entry,
                 why='follow-up of Stand on body/%s (%s)' % (slot, entry), level='follow-up',
                 slots=['Stand on body/%s follow-up' % slot], new=True, fixed_flags=0)
        bj.hs, bj.hs_key = ([(hclip, 0, -1)], entry), hkey
        bo = rosa.get(BODY_PREFIX + throw_key + '.omo')
        assert bo is not None, throw_key
        data, info, _c = run_job(bj, yrig, btgt, {}, bo, hrig, ttgt, hs_cache, base_bones)
        info.update(hash='0x%08X' % anim_hash(bj.name()), script=mm.script_name(key), throw_joint_from=throw_key)
        bnew.append((bj.name() + '.omo', data))
        report['body'].append(info)
    have_b, have_t = {n for n, _d in bents}, {n for n, _d in tents}
    root = os.path.join(a.out, 'fighter', 'yuya', 'motion')
    for folder, ents, new, have in (('body', bents, bnew, have_b), ('tico', tents, tnew, have_t)):
        d = os.path.join(root, folder)
        os.makedirs(d, exist_ok=True)
        out = [(n, dict(new).get(n, dd)) for n, dd in ents] + [(n, dd) for n, dd in new if n not in have]
        omo.pac_write(os.path.join(d, 'main.pac'), out)
        log('%s: %d motions (%d follow-ups, %d replaced)' % (folder, len(out), len(new),
                                                             len([n for n, _d in new if n in have])))
    report['skeleton'] = {'body': btgt.origin, 'tico': ttgt.origin}
    report['motion_table_proposal'] = [{'anim': i['motion'], 'hash': i['hash'], 'flags': '0x0', 'script': i['script'],
                                        'for': i['slots']} for i in report['body']]
    report['tico_new'] = [{'anim': i['motion'], 'hash': i['hash'], 'loop': i['loop'], 'yuya': i['yuya']}
                          for i in report['tico']]
    write_report(a.out, report)
    return report


def hs_table_example():
    """a small example of the Highway Star table's shape (tests / docs)"""
    return [{'motion': TICO_PREFIX + 'C00Attack11', 'hash': '0x%08X' % anim_hash(TICO_PREFIX + 'C00Attack11'),
             'table_index': [8], 'yuya': [BODY_PREFIX + 'C00StandOnAttack11']},
            {'motion': TICO_PREFIX + stand_key('C01AttackS3S', 'Hs'), 'table_index': 'new',
             'yuya': [BODY_PREFIX + stand_key('C01AttackS3S')]}]


def modanim_lines(report):
    """the ModAnimNames section: every new Yuya slot's script, Highway Star's new scripts with their animation"""
    out = ['// ---- Yuya (yuya: Rosalina 0x4A; Highway Star = her Luma article tico)',
           '// Phase 3 motions (tools/yuya_motions.py; fighters/yuya/README.md "Phase 3: motions"). Stand-on body motions',
           '// whose Yuya clip differs from Stand off: <group>StandOn<name> in motion/body (motion-table slots: phase 4/5).']
    for i in sorted(report['body'], key=lambda x: x['motion']):
        if i['new']:
            out.append(i['script'])
    out.append('// Highway Star (motion/tico): new animations beside Luma\'s names (Luma\'s keep their scripts). Played by')
    out.append('// the MSC with Yuya\'s motions (yuya_motions.json "tico"): Hs<name> Stand on, HsOff<name> a Stand-off move')
    for i in sorted(report['tico'], key=lambda x: x['motion']):
        if i['table_index'] == 'new' and i['yuya']:
            out.append('%s -> tico/%s.omo' % (i['script'], i['motion']))
    return out


def write_report(out, report):
    with open(os.path.join(out, 'yuya_motions.json'), 'w') as f:
        json.dump(report, f, indent=1)
    lines = ['Yuya motions: %d body (%d new Stand-on), %d Highway Star, %d slots keep Rosalina\'s' % (
        len(report['body']), sum(1 for i in report['body'] if i['new']), len(report['tico']), len(report['kept']))]
    lines.append('\n== Yuya (motion/body*): motion <- clips (entry) frames loop/root [slots]')
    for i in sorted(report['body'], key=lambda x: x['motion']):
        lines.append('%s%s <- %s%s, %d frames%s%s, %s [%s]%s' % (
            i['motion'], ' (new)' if i['new'] else '', ' + '.join(i['clips']), ' as ' + i['entry'] if i['entry'] else '',
            i['frames'], ', loop' if i['loop'] else '', ', held %d' % i['held'] if 'held' in i else '', i['root'],
            '; '.join(i['slots']), ' + Highway Star ' + i['highway_star'] if i.get('highway_star') else ''))
    lines.append('\n== Highway Star (motion/tico): motion [table index] <- clip, frames, with Yuya\'s')
    for i in sorted(report['tico'], key=lambda x: x['motion']):
        lines.append('%s [%s] <- %s%s, %d frames%s; %s' % (
            i['motion'], ','.join(map(str, i['table_index'])) if isinstance(i['table_index'], list) else 'new',
            ' + '.join(i['clips']), ' as ' + i['entry'] if i['entry'] else '', i['frames'],
            ', loop' if i['loop'] else '', ', '.join(i['yuya']) or i['why']))
    lines.append('\n== Still Rosalina\'s (%d)' % len(report['kept']))
    lines += report['kept']
    lines.append('\n== Notes')
    lines += report['notes']
    with open(os.path.join(out, 'yuya_motions.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    with open(os.path.join(out, 'modanimnames.txt'), 'w') as f:
        f.write('\n'.join(modanim_lines(report)) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--src', required=True)
    ap.add_argument('--base', required=True, help="phase 1's data/fighter/yuya")
    ap.add_argument('--exe', required=True, help='a vanilla cross_f.rpx (the motion tables\' flags)')
    ap.add_argument('--skeleton')
    ap.add_argument('--vbn')
    ap.add_argument('--tico-skeleton')
    ap.add_argument('--tico-vbn')
    ap.add_argument('--base-vbn', help="the base's (Rosalina's) body model.vbn, for ThrowN from her motions "
                    "(default: BASE/model/body/c00/model.vbn)")
    ap.add_argument('--rules', default=RULES)
    ap.add_argument('--only')
    ap.add_argument('--follow-ups', action='store_true', help='only the FOLLOW_UPS motions, appended to the packs')
    ap.add_argument('--body-pac', help='--follow-ups: the shipped motion/body/main.pac (default BASE\'s)')
    ap.add_argument('--tico-pac', help='--follow-ups: the shipped motion/tico/main.pac (default BASE\'s)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.follow_ups:
        build_follow_ups(a)
        return
    build(a)


if __name__ == '__main__':
    main()
