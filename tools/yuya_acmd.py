#!/usr/bin/env python3
"""Yuya Fungami's game scripts from ASBR's move data (fighters/yuya/README.md "Phase 2: hitboxes").

  python3 -I tools/yuya_acmd.py --asbr P220DEC --motions yuya_motions.json --phase1 PHASE1/fighter/yuya \
      --motion P3/fighter/yuya/motion --model P2/fighter/yuya/model --skeleton body_skeleton.json \
      --tico-skeleton tico_skeleton.json --rpx cross_f.rpx --out OUT/fighter/yuya [--table TABLE.txt] [--dump]

Read only on the ASBR side (asbr_prm.py parses the PRM xfbins; nothing in them is executed). Writes, under OUT:
  script/animcmd/body/{game,effect,sound,expression}.bin, motion.mtable (0x265 motions: phase 1's 0x253 + the 18
  Stand-on slots of tools/yuya_motion_cave.py, named by their scripts)
  script/animcmd/weapon/tico/{game,effect,sound}.bin, motion.mtable (148: Luma's 121 + Highway Star's 27)
  param/fighter/fighter_param_vl_yuya.bin (group 1 grown to 0x265, cancel frames of the converted slots)
and TABLE (every hit: frames, damage, angle, BKB / KBG, size, bone, PRM entry, adapted, stand-in).

What comes from where
- Each slot's PRM entry (yuya_motions.json "entry": Yuya's slots read 4fgm01prm, Highway Star's 4hws01prm; the
  first entry of that event playing the slot's clip, else of that event; a special's L / M / H entries: the M one).
- Frames: an ATKHIT ON at anm frame F is live from game frame real_frame(F) (moveset_mapper.slot_timing with the
  slot's own baked rates: the OMO frame is the game frame) to real_frame(OFF) - 1; FRAME(n) is game frame n + 1.
- Position: the box follows its PRM bone's position, offset in the character's frame (forward / up, cm). Its centre
  at the first live frame (forward kinematics of the slot's OMO on phase 2's vbn) is written bone-local to the nearest
  bone with a joint id (the PRM bone itself when it has one), so it moves with that bone afterwards.
- Size: the half sizes x 0.1 (cm -> Smash units, phase 2's scale): a sphere of their geometric mean; a box whose
  forward (or up) half is 1.6x the others' is a capsule along that axis.
- Values: CONVERT below (the rule and its evidence in the README).
"""
import argparse
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import asbr_prm as P  # noqa: E402
import moveset_mapper as mm  # noqa: E402
import omo  # noqa: E402
import xfbin as X  # noqa: E402

import numpy as np  # noqa: E402

# ---------------------------------------------------------------- the conversion rule (README "Phase 2: hitboxes")
# damage: ASBR's damage (its health bar holds 1000) x DMG_K, to the nearest 0.5 %. Least squares of ASBR's damage
# against the Smash 4 move in the same slot: Rosalina alone 0.268, Rosalina + Luma's hit 0.463 (0.435 without the
# up tilt); 0.4 puts ASBR's heavy normals (30 - 34) at 12 - 13.5 %, Rosalina's forward smash 12 %
DMG_K = 0.4
# knockback growth by ASBR's attack level (damage block +0x00: 14 - 16 L, 17 - 19 M, 20 - 22 H): Rosalina's medium
# moves are 90 - 98, her heavy ones 102 - 111
KBG = {'L': 80, 'M': 95, 'H': 105}
STAGGER_BKB = 30                 # a reaction that keeps the victim standing (Rosalina's jab finisher / tilts: 30 - 35)
LAUNCH_BKB0, LAUNCH_BKB_V = 40, 10      # a launch: 40 + 10 x ASBR's vertical launch speed
RUSH = dict(kbg=100, fkb=25, bkb=0)     # a multi-hit's hits (Smash 4's own: set knockback 20 - 30, the finisher launches)
# reactions (damage block +0x18) that keep the victim on his feet: Smash 4's 361 with small knockback
STAGGER = {'DAMAGE_ID_SMALL_UC', 'DAMAGE_ID_RUSH', 'DAMAGE_ID_COLLAPSE', 'DAMAGE_ID_DUMMY_NOREACTION'}
# a launch: the angle of ASBR's launch vector (+0x60 horizontal, +0x64 vertical; negative horizontal = behind)
LAUNCH = {'DAMAGE_ID_TUMBLE', 'DAMAGE_ID_SMASH', 'DAMAGE_ID_SMASH_UP', 'DAMAGE_ID_SMASH_ROLL', 'DAMAGE_ID_RISE',
          'DAMAGE_ID_CRASH_GROUND'}
SIZE_K = 0.1                     # cm -> Smash units (phase 2's model scale)
CAPSULE_RATIO = 1.6

FLAG_COMBO = 0x2100000D          # jab combo window / an aerial's landing-lag window (Rosalina's scripts)
FLAG_RAPID = 0x21000011          # jab 2's way into the rapid jab (Rosalina's attack12 9 - 16)
FLAG_CHARGE = 0x2100001B         # the smash attack's hold frame (Rosalina's attacks4 10, attackhi4 / lw4 4)
CAPTURE_CUT = 0x49FA5BDD
THROW_VARS = (0x11000005, 0x11000006, 0x11000007)

# slot (script) -> how it is built. kind: 'body' Yuya's game.bin, 'tico' Highway Star's
#   hits: the record whose PRM entry gives the hits ('self' = the slot's own record)
#   role: 'move' a hit, 'aerial', 'jab', 'smash', 'grab', 'throw'
#   standin: why the hits are a stand-in (None: converted as they are)
BODY = {
    'Attack11': dict(role='jab'),
    'Attack12': dict(role='jab', standin='jab 2: the plan leaves jab 2 / 3 to the user (phase 3 put 5M here again); '
                                         '5M\'s hit as a placeholder'),
    'AttackHi3': dict(role='move'), 'AttackLw3': dict(role='move'),
    'AttackS4S': dict(role='smash'), 'AttackLw4': dict(role='smash'),
    'AttackAirN': dict(role='aerial'), 'AttackAirF': dict(role='aerial'), 'AttackAirLw': dict(role='aerial'),
    'Catch': dict(role='grab'), 'CatchDash': dict(role='grab'), 'CatchTurn': dict(role='grab'),
    'ThrowF': dict(role='throw'), 'ThrowB': dict(role='throw'),
    # Stand on: Yuya's own clip; his PRM entries for these have no hits (Highway Star's do: TICO). The body script
    # holds the status flags, timed on Highway Star's hits (his motion runs on Yuya's frame)
    'StandOnAttack11': dict(role='jab'), 'StandOnAttackS3S': dict(role='move'), 'StandOnAttackLw3': dict(role='move'),
    'StandOnAttackS4S': dict(role='smash'), 'StandOnAttackLw4': dict(role='smash'),
    'StandOnAttackDash': dict(role='move'),
    'StandOnAttackAirN': dict(role='aerial'), 'StandOnAttackAirF': dict(role='aerial'),
    'StandOnAttackAirLw': dict(role='aerial'),
    'StandOnAttackAirHi': dict(role='aerial', standin='up air: the plan gives it Zero Suit Samus\'s up air on Highway '
                                                      'Star\'s bones; no vanilla ZSS game.bin here and Highway Star has '
                                                      'no motion for it (he idles): Stand JL\'s hit (Highway Star\'s '
                                                      'ATK_S_8L) above Yuya\'s head as a placeholder'),
}
# the Stand-off slot whose (Rosalina's) effect / sound / expression scripts and status flags a Stand-on slot starts from
STANDOFF = {'StandOnAttack11': 'Attack11', 'StandOnAttackS3S': 'attacks3', 'StandOnAttackLw3': 'AttackLw3',
            'StandOnAttackS4S': 'attacks4', 'StandOnAttackLw4': 'AttackLw4', 'StandOnAttackDash': 'AttackDash',
            'StandOnAttackAirN': 'AttackAirN', 'StandOnAttackAirF': 'AttackAirF', 'StandOnAttackAirLw': 'AttackAirLw',
            'StandOnAttackAirHi': 'AttackAirHi',
            'StandOnSpecialN': 'SpecialN', 'StandOnSpecialAirN': 'SpecialAirN', 'StandOnSpecialS': 'SpecialS',
            'StandOnSpecialAirS': 'SpecialAirS', 'StandOnSpecialHi': 'SpecialHi',
            'StandOnSpecialAirHi': 'SpecialAirHi', 'StandOnSpecialLw': 'SpecialLw',
            'StandOnSpecialAirLw': 'SpecialAirLw'}
# Yuya's specials: no hits of his own (his PRM's special entries spawn skill objects, 4FGM_SLOT_*); their statuses
# are still Rosalina's until the specials phase, so her scripts' status flags stay (Set_Frame_Duration dropped: the
# rates are baked) and each Stand-on slot gets its Stand-off one's
SPECIALS = ('SpecialN', 'SpecialAirN', 'SpecialS', 'SpecialAirS', 'SpecialHi', 'SpecialAirHi', 'SpecialLw',
            'SpecialAirLw')
# the Stand-off neutral special's releases (yuya.c yy_no_*): Rosalina's unused (non-looping) neutral-special slots
STANDOFF_N = {'SpecialNChargeStart': 'up (spa_03_01, PL_ANM_SPA_05)',
              'SpecialNReturn': 'forward (spa_03_02, PL_ANM_SPA_06)',
              'SpecialAirNChargeStart': 'low, crouching (spa_03_03, PL_ANM_SPA_07)'}
TICO = {
    'Attack11': dict(role='move'), 'AttackS3S': dict(role='move'), 'AttackLw3': dict(role='move'),
    'AttackS4S': dict(role='move'), 'AttackLw4': dict(role='move'), 'AttackDash': dict(role='move'),
    'AttackAirN': dict(role='move'), 'AttackAirF': dict(role='move'), 'AttackAirLw': dict(role='move'),
    'HsOffSpecialHi': dict(role='special'), 'HsOffSpecialAirHi': dict(role='special'),
    'SpecialS': dict(role='special'), 'HsSpecialAirS': dict(role='special'),
    'SpecialHi': dict(role='special'), 'HsSpecialAirHi': dict(role='special'),
    'SpecialLw': dict(role='special'), 'HsSpecialAirLw': dict(role='special'),
    'HsSpecialN': dict(role='special'), 'HsSpecialAirN': dict(role='special'),
}
# slots that still play Rosalina's animation, the plan's open moves: her script stays as the stand-in
# (port.json base_scripts_kept), its effect / sound / expression scripts emptied
OPEN_KEPT = {
    'attacks3': 'forward tilt (Stand off): open in the plan (user\'s choice); Rosalina\'s animation and hit as a stand-in',
    'attackhi4': 'up smash: open in the plan; Rosalina\'s animation and hit as a stand-in',
    'attackairb': 'back air: open in the plan; Rosalina\'s animation and hit as a stand-in',
    'attackairhi': 'up air (Stand off): open in the plan; Rosalina\'s animation and hit as a stand-in',
    'attack13': 'jab 3: "you choose" in the plan; Rosalina\'s animation and hit as a stand-in',
    'attack100': 'rapid jab: "you choose" in the plan; Rosalina\'s animation and hits as a stand-in',
    'attack100end': 'rapid jab finisher: "you choose" in the plan; Rosalina\'s as a stand-in',
    'attack100sub': 'rapid jab loop hits (CALLed by attack100): "you choose"; Rosalina\'s as a stand-in',
    'attackdash': 'dash attack (Stand off): not in the plan\'s Stand-off table; Rosalina\'s animation and hit as a '
                  'stand-in',
    'attacks4hi': 'angled forward smash (up): Rosalina\'s; Yuya\'s 5H is the straight one only',
    'attacks4lw': 'angled forward smash (down): Rosalina\'s; Yuya\'s 5H is the straight one only',
    'catchattack': 'pummel: open in the plan (grab and throws); Rosalina\'s animation and hit as a stand-in',
    'throwhi': 'up throw: open in the plan; Rosalina\'s animation and throw as a stand-in',
    'throwlw': 'down throw: open in the plan; Rosalina\'s animation and throw as a stand-in',
}


def r_half(x):
    return math.floor(x * 2 + 0.5) / 2.0


def level_of(raw):
    return 'L' if raw <= 16 else 'M' if raw <= 19 else 'H'


# ---------------------------------------------------------------- PRM
def load_prm(path):
    """[{event, anm, index, source, hits: [...], cancels}] with each hit's damage block decoded"""
    out = []
    xf = X.load(path)
    for c in xf.chunks:
        if c.type != 'nuccChunkBinary' or not P.is_motion_prm(c.data):
            continue
        data = c.data
        for e in P.parse_chunk(data):
            P.summarise(e)
            hits = []
            for h in e['hitboxes']:
                off = int(h['fields']['command'], 16)
                b = data[off + P.COMMAND:off + P.COMMAND + P.TAIL]
                lvl, = struct.unpack_from('<I', b, 0)
                hv, vv, meter = struct.unpack_from('<3f', b, 0x60)
                dmg, = struct.unpack_from('<I', b, 0x6C)
                hits.append(dict(h, level_raw=lvl, h=hv, v=vv, dmg=dmg, reaction=h['damage'] or ''))
            directs = []
            for cmd in e['commands']:
                if cmd['opcode'] == 0x30 and cmd.get('damage'):
                    b = data[cmd['offset'] + P.COMMAND:cmd['offset'] + P.COMMAND + P.TAIL]
                    lvl, = struct.unpack_from('<I', b, 0)
                    hv, vv, meter = struct.unpack_from('<3f', b, 0x60)
                    dmg, = struct.unpack_from('<I', b, 0x6C)
                    directs.append(dict(frame=cmd['frame'], level_raw=lvl, h=hv, v=vv, dmg=dmg,
                                        reaction=cmd['damage']))
            out.append(dict(event=e['event'], anm=e['anm'], index=e['index'],
                            source='%s@%s 0x%06X' % (os.path.basename(path), c.name, e['offset']),
                            hits=hits, directs=directs, cancels=e['cancels']))
    return out


def pick_entry(entries, event, anm):
    same = [e for e in entries if e['event'] == event]
    clip = [e for e in same if e['anm'] == anm]
    pool = clip or same
    if not pool:
        return None
    # L / M / H variants of a special (same event, same clip): the middle one
    return pool[1] if len(pool) == 3 and event.startswith('PL_ANM_SPA') else pool[0]


# ---------------------------------------------------------------- skeleton / FK
class Rig:
    def __init__(self, skeleton, vbn, pac):
        sk = json.load(open(skeleton))
        self.joints = sk['joints']                       # name -> joint id
        self.src = {b['source']: b['name'] for b in sk['bones'] if b.get('source')}
        self.bones = omo.vbn_read(vbn)
        self.parent = {n: (self.bones[p][0] if 0 <= p < len(self.bones) else None) for n, p, _h in self.bones}
        self.omos = {n[:-4] if n.endswith('.omo') else n: d for n, d in omo.pac_read(pac)}
        self._cache = {}

    def bone(self, raw):
        """PRM bone name ('spine', '4hws01t0 l hand') -> our bone name"""
        name = P.resolve_bone(raw, list(self.src))
        return self.src.get(name) if name else None

    def attach(self, name):
        n = name
        while n is not None and n not in self.joints:
            n = self.parent.get(n)
        return n or 'TransN'

    def world(self, motion, fr):
        key = (motion, fr)
        if key not in self._cache:
            o = omo.Omo(self.omos[motion])
            fr = max(0, min(o.frames - 1, fr))
            self._cache[key] = {k: np.array(v) for k, v in omo.world(o, self.bones, fr).items()}
        return self._cache[key]


def acmd_joint(entry):
    """a sidecar joint (model.jtb entry: table 0 = 0 .., a weapon's 2000 + entry, table 1 = 1000 + k) -> the ACMD
    bone id: a fighter body's table 0 id n is entry n - 1 (docs/ultimate-fighter-port.md), its table 1's 1000 + k
    as is, and a weapon's 2000 + entry as is: the exe's weapon joint converter 0x030B63A0 is table[joint - 0x7D0]
    (Luma's vanilla scripts use 2000 = his TransN). Up to 1219e this gave a weapon 2000 + entry + 1, which put every
    bone-attached Highway Star hitbox on the next bone of his jtb (tools/yuya_tico_joints.py; README "Hitbox plane")"""
    return entry if entry >= 1000 else entry + 1


def to_local(W, p):
    """p (model space) in the bone's frame: rotation only (scale left out: every bone's is 1 on the live frames)"""
    R = W[:3, :3]
    R = R / np.linalg.norm(R, axis=0, keepdims=True)
    return R.T @ (np.asarray(p) - W[:3, 3])


# ---------------------------------------------------------------- conversion
def convert(hit, role):
    """Smash 4 values of one ASBR hit + the notes of what was adapted"""
    lvl = level_of(hit['level_raw'])
    reac = hit['reaction']
    dmg = r_half(hit['dmg'] * DMG_K)
    notes = []
    if reac in LAUNCH:
        a = math.degrees(math.atan2(hit['v'], abs(hit['h'])))
        a = int(round(180 - a if hit['h'] < 0 else a))
        kbg, fkb, bkb = KBG[lvl], 0, LAUNCH_BKB0 + int(round(LAUNCH_BKB_V * abs(hit['v'])))
        notes.append('launch %s (%.2g, %.2g) -> %d deg' % (reac[10:], hit['h'], hit['v'], a))
    else:
        a, kbg, fkb, bkb = 361, KBG[lvl], 0, STAGGER_BKB
        notes.append('%s -> 361' % (reac[10:] or 'no reaction'))
    if reac == 'DAMAGE_ID_RUSH':
        kbg, fkb, bkb = RUSH['kbg'], RUSH['fkb'], RUSH['bkb']
        notes.append('multi-hit: set knockback %d' % fkb)
    return dict(dmg=max(dmg, 0.5), angle=a, kbg=kbg, fkb=fkb, bkb=bkb, level=lvl, notes=notes)


def region_of(bone):
    b = bone.lower()
    if 'foot' in b or 'leg' in b or 'knee' in b or 'toe' in b:
        return 6, 2                     # KICK, kick sound
    return 4, 1                         # PUNCH, punch sound


def cmd(name, *params):
    return acmd.Command(acmd.BY_NAME[name.lower()], list(params))


def hitbox_cmds(h, rig, motion, timing, hid, part, ground, sizeout):
    """the Special_Hitbox / Extended_Special_Hitbox of one PRM hit, and its row facts"""
    on_g = timing['real_frame'](h['on'])
    bname = rig.bone(h['bone']) or 'TransN'
    at = rig.attach(bname)
    W = rig.world(motion, on_g - 1)
    centre = W[bname][:3, 3] + SIZE_K * np.array([0.0, h['fields']['i_0x48'], h['fields']['i_0x44']])
    side, up, fwd = (SIZE_K * float(x) for x in (h['fields']['i_0x40'], h['fields']['i_0x3C'], h['fields']['i_0x38']))
    ends = None
    if fwd >= CAPSULE_RATIO * max(up, side):
        r = math.sqrt(up * side)
        ends = (centre - [0, 0, fwd - r], centre + [0, 0, fwd - r])
    elif up >= CAPSULE_RATIO * max(fwd, side):
        r = math.sqrt(fwd * side)
        ends = (centre - [0, up - r, 0], centre + [0, up - r, 0])
    else:
        r = (side * up * fwd) ** (1 / 3.0)
    c = convert(h, None)
    reg, sfx = region_of(bname)
    jid = acmd_joint(rig.joints[at])
    if ends is None:
        x, y, z = (round(float(v), 2) for v in to_local(W[at], centre))
    else:
        x, y, z = (round(float(v), 2) for v in to_local(W[at], ends[0]))
        x2, y2, z2 = (round(float(v), 2) for v in to_local(W[at], ends[1]))
    sfxl = {'L': 0, 'M': 1, 'H': 2}[c['level']]
    common = [hid, part, jid, float(c['dmg']), c['angle'], c['kbg'], c['fkb'], c['bkb'], round(r, 2), x, y, z,
              0, 0.0, 1.0, 1.0, 1, 1, 0, sfxl, sfx, 3, 1, reg, 0x3F, 0, 0xF, 0, 1, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0]
    if ends is None:
        out = cmd('Special_Hitbox', *common, 0)
    else:
        out = cmd('Extended_Special_Hitbox', *common, x2, y2, z2)
    sizeout.update(radius=round(r, 2), bone=at, prm_bone=h['bone'], ours=bname, capsule=ends is not None)
    return out, c


def timing_of(rec):
    clip = rec['clips'][0]
    lo, hi = clip[clip.index('[') + 1:-1].split('-')
    n = int(hi) - int(lo) + 1
    return mm.slot_timing([{'first': 0, 'last': n - 1}], list(rec['rates'] or []), 'source', None, 0, lambda p: 30)


def box_key(h):
    return (h['on'], h['bone'], tuple(h['fields'][k] for k in ('i_0x38', 'i_0x3C', 'i_0x40', 'i_0x44', 'i_0x48')))


def plain_hits(entry):
    """the entry's hits with ASBR's strength variants folded: hits on the same frame with the same box are the L / M /
    H (and EX) versions of one hit (a special's three damages: 10 / 15 / 20); the middle one by damage is kept. A
    THROW_COMMAND hit (a command grab) is left out: it needs MSC (returned apart)"""
    keyed, order, skipped = {}, [], []
    for h in entry['hits']:
        if h['reaction'] in ('DAMAGE_ID_THROW_COMMAND', 'DAMAGE_ID_THROW_BEGIN'):
            skipped.append(h)
            continue
        k = box_key(h)
        if k not in keyed:
            keyed[k] = []
            order.append(k)
        keyed[k].append(h)
    out = []
    for k in order:
        vs = sorted(keyed[k], key=lambda h: h['dmg'])
        out.append(dict(vs[len(vs) // 2], variants=[v['dmg'] for v in vs] if len(vs) > 1 else None))
    return out, skipped


def build_hits(rec, hits, rig, motion, timing=None):
    """[(game frame on, game frame off, [cmds], rows)], one group per ON frame. OFF: the hit's ATKHIT OFF (the OFF
    frame itself not live), a hit with no OFF ('End') ends with the others of its frame (else 2 anm frames on), and a
    group of the same ATKHIT number ends where its next ON starts (a multi-hit's re-arm); at least one game frame"""
    t = timing or timing_of(rec)
    nfr = t['length']
    groups = {}
    for h in hits:
        groups.setdefault(0 if h['on'] == 'Start' else h['on'], []).append(h)
    ons = sorted(groups)
    out = []
    for gi, on in enumerate(ons):
        hs = groups[on]
        f_on = t['real_frame'](on)
        own = [h['off'] for h in hs if h['off'] != 'End']
        off_anm = max(own) if own else on + 2
        nxt = [o for o in ons[gi + 1:] if {h['group'] for h in groups[o]} & {h['group'] for h in hs}]
        if nxt:
            off_anm = min(off_anm, nxt[0])
        f_off = t['real_frame'](off_anm) if off_anm < t['n'] else nfr + 1
        f_off = max(f_off, f_on + 1)
        cmds, rows = [], []
        for i, h in enumerate(hs):
            facts = {}
            c, conv = hitbox_cmds(dict(h, on=on), rig, motion, t, i, 0, None, facts)
            cmds.append(c)
            rows.append(dict(facts, conv=conv, h=h, f_on=f_on, f_off=f_off - 1))
        out.append((f_on, f_off, cmds, rows))
    return out, nfr


def script_from(groups, nfr, role, extra_flags=()):
    """FRAME / hitboxes / Remove_All_Hitboxes in order, with the role's flags"""
    events = []
    for f_on, f_off, cmds, _rows in groups:
        events.append((f_on - 1, 1, cmds))
        events.append((f_off - 1, 0, [cmd('Remove_All_Hitboxes')]))
    if groups:
        first, last = groups[0][0], groups[-1][1]
        if role == 'jab':
            events.append((last - 1, 2, [cmd('ON_FLAG', FLAG_COMBO)]))
        elif role == 'smash':
            events.append((max(1, first - 4), 0, [cmd('ON_FLAG', FLAG_CHARGE)]))
        elif role == 'aerial':
            events.append((max(1, min(3, first - 2)), 0, [cmd('ON_FLAG', FLAG_COMBO)]))
            events.append((min(nfr - 2, last + 8), 3, [cmd('OFF_FLAG', FLAG_COMBO)]))
    events += list(extra_flags)
    return sequence(events)


def sequence(events):
    out, cur = [], 0
    merged = {}
    for f, order, cmds in events:
        merged.setdefault(f, []).append((order, cmds))
    for f in sorted(merged):
        if f > cur:
            out.append(cmd('FRAME', float(f)))
            cur = f
        for _o, cmds in sorted(merged[f], key=lambda x: x[0]):
            out += cmds
    out.append(acmd.Command(acmd.END))
    return out


# ---------------------------------------------------------------- build
OWN_FX, OWN_SE = 0x34A, (0x4A4, 0x4A5)  # Rosalina's own effect bank (0x300 + kind) / sound ids (kind 0x4A)
WAND_GLOW = (0x34A0000, 0x34A0001, 0x34A0019)   # her wand's following glows (Yuya has no wand; port_check E12)
HIT_WORDS = ('Hitbox', 'Grab_Collision', 'Throw_')


def acts(cmds):
    return any(any(w in c.name for w in HIT_WORDS) for c in cmds)


def first_frame(cmds, words):
    """the FRAME value the first command whose name holds one of words runs on (None if absent)"""
    f = 0.0
    for c in cmds:
        if c.name == 'FRAME':
            f = float(c.params[0])
        elif c.name == 'WAIT':
            f += float(c.params[0])
        elif any(w in c.name for w in words):
            return f
    return None


JUMPS = ('True', 'False', 'Else', 'Goto')       # their Offset: words from the command to its target (signed)


def drop(cmds, gone):
    """cmds without those for which gone(i, c) is true, every True / False / Else / Goto offset moved to the same
    target (a target whose command went: the next one kept)"""
    pos, p = [], 0
    for c in cmds:
        pos.append(p)
        p += 1 + len(c.params)
    end = p
    keep = [not gone(i, c) or c.name in JUMPS for i, c in enumerate(cmds)]
    newpos, q = {}, 0
    for i, c in enumerate(cmds):
        newpos[pos[i]] = q
        if keep[i]:
            q += 1 + len(c.params)
    newpos[end] = q
    old_starts = pos + [end]

    def moved(t):
        for k, x in enumerate(old_starts):            # the first command at or after the old target that stays
            if x >= t and (k == len(cmds) or keep[k]):
                return newpos[x]
        return q
    out = []
    for i, c in enumerate(cmds):
        if not keep[i]:
            continue
        if c.name in JUMPS and c.params:
            o = c.params[0] - (1 << 32) if c.params[0] & 0x80000000 else c.params[0]
            no = moved(pos[i] + o) - newpos[pos[i]]
            c = acmd.Command(c.ident, [no & 0xFFFFFFFF] + list(c.params[1:]))
        out.append(c)
    return out


def retime(cmds, delta, keep):
    """the commands kept (keep(c) True; FRAME / WAIT / control flow always), every FRAME (and EXECUTE) moved by delta
    (not below 0, never back); a FRAME left with nothing before the next one goes"""
    moved, last = [], 0.0
    for c in cmds:
        if c.name == 'FRAME':
            f = max(last, float(c.params[0]) + delta, 0.0)
            last = f
            c = cmd('FRAME', f)
        elif c.name == 'EXECUTE':
            c = acmd.Command(c.ident, [max(0, int(round(float(c.params[0]) + delta)))])
        moved.append(c)
    gone1 = [not (c.name in ('FRAME', 'WAIT', 'EXECUTE') or c.ident == acmd.END or c.name in JUMPS
                  or c.name in CONTROL or keep(c)) for c in moved]
    out = drop(moved, lambda i, c: gone1[i])
    # FRAMEs with no command before the next FRAME (or the end)
    body = [c for c in out if c.ident != acmd.END]
    idle = [c.name == 'FRAME' and all(d.name in ('FRAME',) for d in body[i + 1:i + 2]) and
            (i + 1 == len(body) or body[i + 1].name == 'FRAME') for i, c in enumerate(body)]
    body = drop(body, lambda i, c: idle[i])
    return body + [acmd.Command(acmd.END)]


CONTROL = ('IS_FLAG', 'IS_RANDOM', 'Float_Compare', 'Set_Loop', 'Loop_Rest', 'WAIT_LOOP_CLR', 'JUMP', 'CALL')


def keep_effect(c):
    if c.params and isinstance(c.params[0], int) and c.params[0] >> 16 == OWN_FX:
        return False                    # Rosalina's own effects (her star trails, sparkles) and their terminates
    return True


def keep_sound(c):
    if 'Voice' in c.name or 'VOICE' in c.name:
        return False                    # her voice
    if c.params and isinstance(c.params[0], int) and c.params[0] >> 16 in OWN_SE:
        return False                    # her own swing sounds (0x4A4....) and voice clips (0x4A5....)
    return True


def drop_rate(cmds):
    return [c for c in cmds if c.name not in ('Set_Frame_Duration',)]


class Motions:
    """motion index <-> anim from the executable's tables (tools/yuya_motion_cave.py's grown ones)"""
    def __init__(self, rpx):
        import kind_expand as K
        import mtable
        img = K.Image(rpx)

        def table(minfo):
            ents, n = img.w(minfo), img.w(minfo + 4)
            return [img.w(ents + 8 * i) for i in range(n)]
        self.body = table(0x04BAC3A8)
        self.tico = table(0x04C2C008)
        self.hash = mtable.anim_hash

    def index(self, kind, motion):
        t = self.body if kind == 'body' else self.tico
        h = self.hash(motion)
        return [i for i, x in enumerate(t) if x == h]


def build(a):
    import mtable
    import fighter_param_vl as V
    d, body, tico = records(a.motions)
    bymotion = {r['motion']: r for r in d['body'] + d['tico']}
    prm = {'body': load_prm(os.path.join(a.asbr, '4fgm01prm.bin.xfbin')),
           'tico': load_prm(os.path.join(a.asbr, '4hws01prm.bin.xfbin'))}
    rigs = {'body': Rig(a.skeleton, os.path.join(a.model, 'body', 'c00', 'model.vbn'),
                        os.path.join(a.motion, 'body', 'main.pac')),
            'tico': Rig(a.tico_skeleton, os.path.join(a.model, 'tico', 'c00', 'model.vbn'),
                        os.path.join(a.motion, 'tico', 'main.pac'))}
    mo = Motions(a.rpx)
    src_b = os.path.join(a.phase1, 'script', 'animcmd', 'body')
    src_t = os.path.join(a.phase1, 'script', 'animcmd', 'weapon', 'tico')
    files = {fn: acmd.ACMDFile.load(os.path.join(src_b, fn + '.bin'))
             for fn in ('game', 'effect', 'sound', 'expression')}
    tfiles = {fn: acmd.ACMDFile.load(os.path.join(src_t, fn + '.bin')) for fn in ('game', 'effect', 'sound')}
    ros = {fn: dict(f.scripts) for fn, f in files.items()}           # phase 1's = Rosalina's, before any change
    mt = mtable.read(os.path.join(src_b, 'motion.mtable'))
    tmt = mtable.read(os.path.join(src_t, 'motion.mtable'))
    ek = json.load(open(os.path.join(HERE, 'extra_kinds.json')))
    yk, = [r for r in ek['kinds'] if r.get('name') == 'yuya']
    # ---- the grown motion tables: the exe's new slots, named by their scripts
    assert len(mt) == 0x253 and len(tmt) == 121, (len(mt), len(tmt))
    prop = {p['anim']: p['script'] for p in d['motion_table_proposal']}
    for m in yk['motions_new']:
        mt.append(mtable.crc(prop[m['anim']]))
    for m in yk['weapon_motions_new']['0x1AB']:
        tmt.append(mtable.crc(bymotion[m['anim']]['script']))
    assert len(mt) == len(mo.body) == 0x265 and len(tmt) == len(mo.tico) == 148, (len(mt), len(mo.body), len(tmt))
    for i in range(0x253, 0x265):
        assert mo.body[i] == mtable.anim_hash(yk['motions_new'][i - 0x253]['anim'])

    def slot(kind, rec):
        """(motion index, script crc) of a record"""
        t, table = (mt, 'body') if kind == 'body' else (tmt, 'tico')
        idx = [i for i in mo.index(table, rec['motion']) if t[i]]
        want = mtable.crc(rec['script'])
        pick = [i for i in idx if t[i] == want] or idx
        assert pick, rec['motion']
        return pick[0], t[pick[0]]

    rows, kept, notes = [], {}, []
    game, tgame = files['game'].scripts, tfiles['game'].scripts
    cancel = {}
    first_hit = {}

    def row(kind, name, r, conv, src, standin=None, extra='', flag=''):
        h = r['h']
        rows.append(dict(kind=kind, slot=name, frames='%d-%d' % (r['f_on'], r['f_off']), dmg=conv['dmg'],
                         angle=conv['angle'], bkb=conv['bkb'], kbg=conv['kbg'], fkb=conv['fkb'], size=r['radius'],
                         capsule=r['capsule'], bone='%s (%d)' % (r['bone'], acmd_joint(rigs[kind].joints[r['bone']])),
                         prm='%s %s ATKHIT%d anm %s-%s %s dmg %g L%d (%s)' % (
                             src['source'], src['event'], h['group'], h['on'], h['off'], h['reaction'][10:], h['dmg'],
                             h['level_raw'], h['bone']) + (' variants %s' % h['variants'] if h.get('variants') else ''),
                         adapted='; '.join(conv['notes']) + extra, standin=standin or '', flag=flag))

    def hits_of(kind, rec):
        clip = rec['clips'][0].split('[')[0]
        e = pick_entry(prm[kind], rec['entry'], clip)
        return e

    # ---- Highway Star's scripts (his hits)
    tgroups = {}
    for name, spec in TICO.items():
        rec = tico[name]
        e = hits_of('tico', rec)
        hits, skipped = plain_hits(e)
        groups, nfr = build_hits(rec, hits, rigs['tico'], rec['motion'])
        i, h = slot('tico', rec)
        tgame[h] = script_from(groups, nfr, 'move')
        tgroups[rec['motion']] = groups
        for g in groups:
            for r in g[3]:
                row('tico', 'Hs ' + name, r, r['conv'], e, None,
                    flag=('special: played over his up-special flight (Stand off: tico.c yy_launch)' if
                          name.startswith('HsOff') else 'special: a plain hit (its special\'s MSC times it)')
                    if spec['role'] == 'special' else '')
        for x in skipped:
            notes.append('tico %s: %s at anm %s (%s) left out: a command grab, needs MSC' % (
                name, x['reaction'][10:], x['on'], e['event']))
    # Luma's hitboxes on any other motion Highway Star plays (yy_hs_motion): emptied
    plays = set()
    for r in d['tico']:
        if r.get('yuya'):
            for i in r.get('table_index') or []:
                if isinstance(i, int):
                    plays.add(i)
    for m in yk['weapon_motions_new']['0x1AB']:
        plays.add(121 + yk['weapon_motions_new']['0x1AB'].index(m))
    for i in sorted(plays):
        h = tmt[i]
        if h and h in tgame and acts(tgame[h]) and h not in [slot('tico', tico[n])[1] for n in TICO]:
            tgame[h] = [acmd.Command(acmd.END)]
            notes.append('tico motion 0x%X: Luma\'s hitboxes emptied (Highway Star plays it)' % i)

    # ---- Yuya's scripts
    generated = set()

    def put(name, rec, cmds, tcrc, delta, i):
        h = mt[i]
        generated.add(h)
        game[h] = cmds
        for fn, keep in (('effect', keep_effect), ('sound', keep_sound), ('expression', lambda c: True)):
            src = ros[fn].get(tcrc)
            files[fn].scripts[h] = retime(src, delta, keep) if src else [acmd.Command(acmd.END)]

    for name, spec in BODY.items():
        rec = body[name]
        i, h = slot('body', rec)
        role = spec['role']
        # Rosalina's scripts of the slot (a Stand-on slot: its Stand-off slot's)
        tcrc = acmd.crc(STANDOFF[name]) if name in STANDOFF else h
        ros_first = first_frame(ros['game'].get(tcrc, []), ('Hitbox', 'Grab_Collision', 'Throw_Applier'))
        t = timing_of(rec)
        nfr = t['length']
        if role == 'grab':
            e = hits_of('body', rec)
            boxes = [x for x in e['hits'] if x['reaction'] == 'DAMAGE_ID_THROW_BEGIN']
            f = [x['fields'] for x in boxes]
            up = SIZE_K * max(x['i_0x3C'] for x in f)
            r = round(up / 2, 2)
            z0 = SIZE_K * min(x['i_0x44'] - x['i_0x38'] for x in f) + r
            z1 = SIZE_K * max(x['i_0x44'] + x['i_0x38'] for x in f) - r
            yc = SIZE_K * min(x['i_0x48'] for x in f) + r
            f_on = t['real_frame'](boxes[0]['on'])
            f_off = max(t['real_frame'](boxes[0]['off']), f_on + 1)
            cmds = sequence([(f_on - 1, 1, [cmd('Extended_Grab_Collision', 0, 0, r, 0.0, round(yc, 2), round(z0, 2),
                                                 0x3F, 3, 0.0, round(yc, 2), round(z1, 2)), cmd('CALL', CAPTURE_CUT)]),
                             (f_off - 1, 0, [cmd('Remove_All_Grab_Collisions'), cmd('ON_FLAG', FLAG_COMBO)])])
            rows.append(dict(kind='body', slot=name, frames='%d-%d' % (f_on, f_off - 1), dmg='grab', angle='', bkb='',
                             kbg='', fkb='', size=r, capsule=True, bone='root (0)',
                             prm='%s %s ATKHIT1-2 anm %s-%s THROW_BEGIN, boxes fwd %s up %s half %s/%s/%s (trall)' % (
                                 e['source'], e['event'], boxes[0]['on'], boxes[0]['off'],
                                 '/'.join(str(x['i_0x44']) for x in f), f[0]['i_0x48'], f[0]['i_0x38'],
                                 f[0]['i_0x3C'], f[0]['i_0x40']),
                             adapted='the two boxes as one capsule over their reach, radius and height = the part of '
                                     'the boxes above the floor (ASBR centres them on trall, at the feet)', standin=''))
            put(name, rec, cmds, tcrc, f_on - 1 - (ros_first or 0), i)
        elif role == 'throw':
            e = hits_of('body', rec)
            fin = [x for x in e['directs'] if x['reaction'] != 'DAMAGE_ID_DUMMY_NOREACTION'][-1]
            pre = [x for x in e['directs'] if x['reaction'] == 'DAMAGE_ID_DUMMY_NOREACTION']
            conv = convert(fin, 'throw')
            spec_t = [c for c in ros['game'][tcrc] if c.name == 'Throw_Specifier']
            thr = []
            for c in spec_t:
                c = acmd.Command(c.ident, list(c.params))
                if c.params[0] == 0:
                    c.params[2] = float(conv['dmg'])
                    c.params[3] = 45 if conv['angle'] > 90 else conv['angle']
                    c.params[4], c.params[5], c.params[6] = conv['kbg'], 0, conv['bkb']
                thr.append(c)
            f_t = t['real_frame'](fin['frame'])
            cmds = sequence([(0, 0, thr), (f_t - 1, 0, [cmd('Throw_Applier', 0, 26, *THROW_VARS),
                                                         cmd('Remove_All_Hitboxes')])])
            back = conv['angle'] > 90
            rows.append(dict(kind='body', slot=name, frames='throw %d' % f_t, dmg=conv['dmg'],
                             angle=45 if back else conv['angle'], bkb=conv['bkb'], kbg=conv['kbg'], fkb=0, size='',
                             capsule=False, bone='ThrowN (26)',
                             prm='%s %s DAMAGE_SET_DIRECT anm %s %s dmg %g L%d' % (
                                 e['source'], e['event'], fin['frame'], fin['reaction'][10:], fin['dmg'],
                                 fin['level_raw']),
                             adapted='; '.join(conv['notes']) + ('; behind: 45 with Rosalina\'s FacingRestriction 4 '
                                                                 '(the back throw\'s own)' if back else '') +
                             '; the %d DUMMY_NOREACTION pre-hits (%s at anm %s) left out: the throw\'s damage is the '
                             'final hit\'s' % (len(pre), '/'.join('%g' % x['dmg'] for x in pre),
                                                '/'.join(str(x['frame']) for x in pre)), standin=''))
            put(name, rec, cmds, tcrc, f_t - 1 - (ros_first or 0), i)
        else:
            standin = spec.get('standin')
            if name == 'StandOnAttackAirHi':
                src = tico['AttackAirN']
                e = hits_of('tico', src)
                hits, _ = plain_hits(e)
                hb = []
                # Highway Star's JL timing on Yuya's held frame, the box above his head
                tt = timing_of(src)
                grp = build_hits(src, hits, rigs['tico'], src['motion'])[0]
                f_on, f_off = grp[0][0], grp[0][1]
                W = rigs['body'].world(rec['motion'], f_on - 1)
                hh = hits[0]
                cv = convert(hh, None)
                rr = round((SIZE_K ** 3 * hh['fields']['i_0x38'] * hh['fields']['i_0x3C'] * hh['fields']['i_0x40'])
                           ** (1 / 3.0), 2)
                head = W['HeadN'][:3, 3] + [0, 6.0, 0]
                x, y, z = (round(float(v), 2) for v in head)
                common = [0, 0, 0, float(cv['dmg']), cv['angle'], cv['kbg'], cv['fkb'], cv['bkb'], rr, x, y, z,
                          0, 0.0, 1.0, 1.0, 1, 1, 0, 1, 1, 3, 1, 4, 0x3F, 0, 0xF, 0, 1, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0]
                groups = [(f_on, f_off, [cmd('Special_Hitbox', *common, 0)],
                           [dict(conv=cv, h=hh, f_on=f_on, f_off=f_off - 1, radius=rr, capsule=False, bone='TransN')])]
                rows.append(dict(kind='body', slot=name, frames='%d-%d' % (f_on, f_off - 1), dmg=cv['dmg'],
                                 angle=cv['angle'], bkb=cv['bkb'], kbg=cv['kbg'], fkb=cv['fkb'], size=rr,
                                 capsule=False, bone='root (0), 6 above HeadN',
                                 prm='%s %s (Highway Star\'s Stand JL) dmg %g' % (e['source'], e['event'], hh['dmg']),
                                 adapted='; '.join(cv['notes']), standin=standin))
                first_hit[name] = groups
            elif name.startswith('StandOn'):
                groups = tgroups[rec['highway_star']]
            else:
                e = hits_of('body', rec)
                hits, _ = plain_hits(e)
                groups, _n = build_hits(rec, hits, rigs['body'], rec['motion'])
                for g in groups:
                    for r in g[3]:
                        row('body', name, r, r['conv'], e, standin)
            if name.startswith('StandOn') and name != 'StandOnAttackAirHi':
                # the flags only: Highway Star's script holds the hitboxes
                sc = script_from([(g[0], g[1], [], g[3]) for g in groups], nfr, role)
                sc = [c for c in sc if c.name != 'Remove_All_Hitboxes']
                sc = sequence_clean(sc)
            else:
                sc = script_from(groups, nfr, role)
            if name == 'Attack12':
                # jab 2 into the rapid jab (Rosalina's attack12: 0x21000011 on 9 - 16), kept while jab 3 / the rapid
                # jab stay hers
                last = groups[-1][1] if groups else 2
                sc = sequence(events_of(sc) + [(last - 1, 1, [cmd('ON_FLAG', FLAG_RAPID)]),
                                               (min(nfr - 1, last + 6), 0, [cmd('OFF_FLAG', FLAG_RAPID)])])
            game[h] = sc
            delta = (groups[0][0] - 1 - ros_first) if groups and ros_first is not None else 0
            put(name, rec, sc, tcrc, delta, i)
        cancel[i] = nfr
    # ---- specials: Rosalina's status flags (rates baked: no Set_Frame_Duration), Stand-on ones = Stand-off's
    for name in SPECIALS:
        rec = body[name]
        if not [i for i in mo.index('body', rec['motion']) if mt[i]]:
            notes.append('body %s: %s has no slot in Rosalina\'s motion table (never plays; the specials phase)'
                         % (name, rec['motion']))
            i = h = None
        else:
            i, h = slot('body', rec)
        if h is None:
            h = slot('body', body[name.replace('Air', '')])[1]     # the ground one's scripts for the Stand-on slot
        elif h in game:
            n = len(game[h])
            game[h] = drop_rate(game[h])
            if len(game[h]) != n:
                notes.append('body %s: Set_Frame_Duration dropped (the rates are baked into the OMO)' % name)
        on = body['StandOn' + name]
        j, hj = slot('body', on)
        for fn in ('game', 'effect', 'sound', 'expression'):
            sc = files[fn].scripts.get(h)
            files[fn].scripts[hj] = list(sc) if sc else [acmd.Command(acmd.END)]
        cancel[j] = timing_of(on)['length']
        if i is not None:
            cancel[i] = timing_of(rec)['length']        # the Stand-off special's own slot: cancel = its motion's end
    # ---- the Stand-off neutral special's releases (Rosalina's unused charge slots, README "Stand-off specials"):
    # Yuya's spa_03_01 / 02 / 03; their hits are the footprints' (Highway Star's hidden carrier, tools/
    # yuya_specials_acmd.py), so Yuya's four scripts are empty (Rosalina's charge loops, her return's hitbox, the air
    # slots' JUMPs to the ground ones: out)
    for name in STANDOFF_N:
        rec = body[name]
        i, h = slot('body', rec)
        generated.add(h)
        for fn in ('game', 'effect', 'sound', 'expression'):
            files[fn].scripts[h] = [acmd.Command(acmd.END)]
        cancel[i] = timing_of(rec)['length']
        notes.append('body %s: %s; its scripts emptied (the footprints carry the hits), cancel %d' % (
            name, STANDOFF_N[name], cancel[i]))
    # ---- every other slot Yuya's animation plays (all his records' motions, custom variants included): Rosalina's
    # own effects (and a LAST_EFFECT_SET_* on one), her voice and own sounds, her dodges' vanish (Visibility) out;
    # the common effects / sounds stay at her frames. Her wand glows out of every script
    ys = set()
    for r in d['body']:
        for i in mo.index('body', r['motion']):
            if i < len(mt) and mt[i]:
                ys.add(mt[i])
    cleaned = {'effect': 0, 'sound': 0, 'expression': 0}

    def fx_gone(cmds, all_own):
        gone, last = [], False
        for c in cmds:
            g = False
            if c.params and isinstance(c.params[0], int) and c.params[0] >> 16 == OWN_FX:
                g = all_own or c.params[0] in WAND_GLOW
                if 'Graphic' in c.name or 'EFFECT' in c.name:
                    last = g
            elif c.name.startswith(('LAST_EFFECT', 'LAST_PARTICLE')):
                g = last
            elif 'Graphic' in c.name or c.name.startswith('EFFECT'):
                last = False
            gone.append(g)
        return gone
    for h, sc in list(files['effect'].scripts.items()):
        g = fx_gone(sc, h in ys and h not in generated)
        if any(g):
            files['effect'].scripts[h] = drop(sc, lambda i, c: g[i])
            cleaned['effect'] += 1
    for h in sorted(ys - generated):
        for fn, gone in (('sound', lambda i, c: not keep_sound(c)),
                         ('expression', lambda i, c: c.name == 'Visibility')):
            sc = files[fn].scripts.get(h)
            if sc and any(gone(i, c) for i, c in enumerate(sc)):
                files[fn].scripts[h] = drop(sc, gone)
                cleaned[fn] += 1
    notes.append('Rosalina\'s own effects / voice / sounds / dodge vanish taken off %d effect, %d sound, %d expression '
                 'scripts of slots that play Yuya\'s animation (her wand glow off every script)' % (
                     cleaned['effect'], cleaned['sound'], cleaned['expression']))
    # ---- the smash holds (Rosalina's charge animations, kept: the plan's "you choose"): her charge flash
    # (0x1000010, the common smash flash) moved from her hand to where Yuya's smash then hits: the spine for his 5H /
    # 2H (forward / down smash), his right hand for her up smash on his body (port_check E13)
    for nm, bone in (('attacks4hold', 12), ('attacklw4hold', 12), ('attackhi4hold', 23)):
        sc = files['effect'].scripts.get(acmd.crc(nm))
        if not sc:
            continue
        new = []
        for c in sc:
            if c.name == 'Graphic_Effect2' and c.params[0] == 0x1000010:
                c = acmd.Command(c.ident, [c.params[0], bone, 0.0, 0.0, 0.0] + list(c.params[5:]))
            new.append(c)
        files['effect'].scripts[acmd.crc(nm)] = new
        notes.append('body %s: the smash flash on joint %d (was Rosalina\'s hand / root)' % (nm, bone))
    # ---- vl: group 1 grown to 0x265 (each Stand-on slot copies its Stand-off slot's bytes), cancel frames
    vf = V.load(a.vl, 'rosetta')
    V.set_count(vf, 'm0', 0x265)

    def byte(i, k, v=None):
        (_p, tt), = V.find(vf, 'm0[%d].%d' % (i, k), '0', {})
        if v is not None:
            tt.set(v)
        return tt.value
    # each new slot's Stand-off slot (the inverse of yy_standon_motion() in fighters/yuya/yuya.c)
    standoff_of = {0x253: 0x50, 0x254: 0x56, 0x255: 0x58, 0x256: 0x5D, 0x257: 0x5F, 0x258: 0x65, 0x259: 0x69,
                   0x25A: 0x6B, 0x25B: 0x6C, 0x25C: 0x68, 0x25D: 0x221, 0x25E: 0x211, 0x25F: 0x235, 0x260: 0x231,
                   0x261: 0x23D, 0x262: 0x23D, 0x263: 0x24D, 0x264: 0x249}
    for i, base in standoff_of.items():
        for k in range(6):
            byte(i, k, byte(base, k))
    for i, n in sorted(cancel.items()):
        byte(i, 0, 1)
        byte(i, 2, min(255, n))
    return dict(files=files, tfiles=tfiles, mt=mt, tmt=tmt, vf=vf, rows=rows, notes=notes, kept=kept)


def events_of(sc):
    """a sequence() script back to (frame, order, [cmds]) events"""
    out, f = [], 0.0
    for c in sc:
        if c.ident == acmd.END:
            continue
        if c.name == 'FRAME':
            f = float(c.params[0])
        else:
            out.append((f, 0, [c]))
    return out


def sequence_clean(sc):
    return sequence(events_of(sc))


# ---------------------------------------------------------------- inputs
def records(motions):
    d = json.load(open(motions))
    body = {r['script']: r for r in d['body'] if r.get('script')}
    tico = {r['script']: r for r in d['tico'] if r.get('script')}
    return d, body, tico


def dump(a):
    d, body, tico = records(a.motions)
    prm = {'body': load_prm(os.path.join(a.asbr, '4fgm01prm.bin.xfbin')),
           'tico': load_prm(os.path.join(a.asbr, '4hws01prm.bin.xfbin'))}
    for kind, recs, slots in (('body', body, BODY), ('tico', tico, TICO)):
        for name in slots:
            r = recs.get(name)
            if not r:
                print(kind, name, 'NO RECORD')
                continue
            clip = r['clips'][0].split('[')[0]
            e = pick_entry(prm[kind], r['entry'], clip)
            t = timing_of(r)
            print('%s %-20s %-22s %-26s frames %d/%d %s' % (kind, name, r['entry'], clip, t['length'], r['frames'],
                                                       e and e['source']))
            for h in (e['hits'] if e else []):
                print('    G%d on %-5s off %-5s g%-3s %-18s %-14s L%d dmg %4g h %5.2g v %5.2g box %s' % (
                    h['group'], h['on'], h['off'], t['real_frame'](h['on'] if h['on'] != 'Start' else 0), h['bone'],
                    h['reaction'][10:], h['level_raw'], h['dmg'], h['h'], h['v'],
                    [h['fields'][k] for k in ('i_0x38', 'i_0x3C', 'i_0x40', 'i_0x44', 'i_0x48')]))
            for x in (e['directs'] if e else []):
                print('    direct f%s %s L%d dmg %g h %g v %g' % (x['frame'], x['reaction'][10:], x['level_raw'],
                                                                 x['dmg'], x['h'], x['v']))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--asbr', required=True)
    ap.add_argument('--motions', required=True)
    ap.add_argument('--phase1')
    ap.add_argument('--motion')
    ap.add_argument('--model')
    ap.add_argument('--skeleton')
    ap.add_argument('--tico-skeleton')
    ap.add_argument('--rpx')
    ap.add_argument('--out')
    ap.add_argument('--table')
    ap.add_argument('--dump', action='store_true')
    ap.add_argument('--vl', help='phase 1\'s param/fighter/fighter_param_vl_yuya.bin')
    ap.add_argument('--vl-out', help='where the grown vl goes (default OUT/../../param/fighter/...)')
    ap.add_argument('--scale', type=float, default=1.0,
                    help="Yuya's fighter_param 44 scale: every body hitbox / grab radius x it (fighters/yuya/README.md "
                         '"Phase 2 fixes": the game scales a fighter\'s hitbox radii by its posture scale, not by 44)')
    a = ap.parse_args()
    if a.dump:
        return dump(a)
    out = build(a)
    write(a, out)
    return 0


# the commands whose Size is a radius in world units (AttackModule: the size x the posture scale, 0x02C0E8D4 with
# [AttackModule + 0xB4], fed from PostureModule vt +0xDC at 0x02BF5938; fighter_param 44 only sizes the ModelModule,
# 0x02BF5070), so a fighter drawn at 44 = S needs them x S to cover the same part of his body. Offsets are left: they
# are taken through the joint's world matrix (0x02C0EAFC), which carries the model's scale
RADIUS_CMDS = ('hitbox', 'special_hitbox', 'extended_hitbox', 'extended_special_hitbox', 'extra_special_hitbox',
               'grab_collision', 'extended_grab_collision', 'search_collision', 'change_hitbox_size')


def scale_radii(f, k):
    """every hitbox / grab / search radius in an ACMD file x k (in place); returns how many"""
    n = 0
    for cmds in f.scripts.values():
        for c in cmds:
            if c.name.lower() not in RADIUS_CMDS:
                continue
            syn = [x.lower() for x in (c.info.get('syntax') or [])]
            for key in ('size', 'radius', 'newsize'):
                if key in syn and syn.index(key) < len(c.params) and c.kind(syn.index(key)) == 1:
                    i = syn.index(key)
                    c.params[i] = round(float(c.params[i]) * k, 3)
                    n += 1
                    break
    return n


def write(a, out):
    import mtable
    b = os.path.join(a.out, 'script', 'animcmd', 'body')
    t = os.path.join(a.out, 'script', 'animcmd', 'weapon', 'tico')
    for d in (b, t):
        os.makedirs(d, exist_ok=True)
    voc, _ = mtable.vocabulary()
    # the base's scripts that stay on purpose: the open moves (Rosalina's animation), the specials (her statuses
    # until the specials phase) and the rest port_check B1 finds; the four files' empty loop-spins (vanilla
    # Rosalina's specialairnshoot* effect scripts JUMP to themselves: S12) emptied
    for h in (0x33A7B0A5, 0x6D62DE30, 0x1A65EEA6):
        if h in out['files']['effect'].scripts:
            out['files']['effect'].scripts[h] = [acmd.Command(acmd.END)]
    if a.scale != 1.0:
        n = scale_radii(out['files']['game'], a.scale)
        out['notes'].append('body game: %d hitbox / grab radii x %g (fighter_param 44)' % (n, a.scale))
    for fn, f in out['files'].items():
        f.save(os.path.join(b, fn + '.bin'))
    for fn, f in out['tfiles'].items():
        f.save(os.path.join(t, fn + '.bin'))
    open(os.path.join(b, 'motion.mtable'), 'wb').write(struct.pack('>%dI' % len(out['mt']), *out['mt']))
    open(os.path.join(t, 'motion.mtable'), 'wb').write(struct.pack('>%dI' % len(out['tmt']), *out['tmt']))
    vo = a.vl_out or os.path.join(a.out, '..', '..', 'param', 'fighter', 'fighter_param_vl_yuya.bin')
    os.makedirs(os.path.dirname(vo), exist_ok=True)
    open(vo, 'wb').write(out['vf'].build())
    if a.table:
        write_table(a.table, out)
    for n in out['notes']:
        print('note:', n)
    print('%d hit rows; body game %d scripts, tico game %d' % (len(out['rows']), len(out['files']['game'].scripts),
                                                                 len(out['tfiles']['game'].scripts)))


def write_table(path, out):
    cols = [('kind', 4), ('slot', 20), ('frames', 10), ('dmg', 5), ('angle', 5), ('bkb', 4), ('kbg', 4), ('fkb', 4),
            ('size', 5), ('bone', 20)]
    L = ['Yuya Fungami: hitboxes from ASBR (tools/yuya_acmd.py). frames: the game frames each hit is live (1 = the '
         'first frame of the move); dmg %; size: radius (c = a capsule); bone: ACMD joint (0 = the root);',
         'prm: the ASBR PRM entry (file@chunk offset), its ATKHIT group, anm on / off frames, ASBR reaction, damage and '
         'level, PRM bone. adapted: what the conversion rule changed (README "Phase 2: hitboxes"). stand-in: why it '
         'is a placeholder.', '']
    L.append('  '.join(n.ljust(w) for n, w in cols))
    for r in out['rows']:
        vals = [str(r[n]) + ('c' if n == 'size' and r.get('capsule') else '') for n, _w in cols]
        L.append('  '.join(v.ljust(w) for v, (_n, w) in zip(vals, cols)))
        L.append('      prm: %s' % r['prm'])
        L.append('      adapted: %s' % (r['adapted'] or '-'))
        if r['standin']:
            L.append('      STAND-IN: %s' % r['standin'])
        if r.get('flag'):
            L.append('      FLAG: %s' % r['flag'])
    L += ['', 'Kept as Rosalina\'s (her animation still plays; the plan leaves the move open): '] + \
        ['  %-14s %s' % kv for kv in sorted(OPEN_KEPT.items())]
    L += ['', 'Notes:'] + ['  ' + n for n in out['notes']]
    open(path, 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    sys.exit(main())
