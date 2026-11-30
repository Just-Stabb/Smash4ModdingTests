#!/usr/bin/env python3
"""Cementoss v3.3: the user's playtest list (fighters/cementoss/README.md "v3.3"), the script and motion side.

  python3 -I tools/cementoss_v33.py scripts GAME_IN GAME_OUT
  python3 -I tools/cementoss_v33.py motions BODY_IN BODY_OUT NESS_BODY_PAC NESS_VBN HIS_VBN
  python3 -I tools/cementoss_v33.py result RESULT_IN RESULT_OUT HIS_VBN      (v3.3.2: the face rest on bodyresult)
GAME_IN: v3.2's game.bin; BODY_IN: v3.2's motion/body/main.pac; NESS_*: vanilla Ness's motion/body/main.pac and
model/body/c00/model.vbn.

scripts (every number one constant below):
- every hitbox of his marks his cement with x2 its damage (CEMENT_ALL; the jabs were x2 already): his blocks take
  double damage from all his moves (the user);
- forward air: its hitboxes Extra hitboxes with the opponent's hitstop x FAIR_HITSTOP (3; his own unchanged);
- jab 3's last hit: KBG JAB3_KBG (105 -> 160);
- up air: the wind-up (frames 0 - 8) slowed so the hit comes UAIR_DELAY (6: the user, "more than 3") frames later
  (Set_Frame_Duration 14 / 8 over 0 - 8, then 1: the motion, the hitbox and the cancel window all move with it); KBG / BKB x UAIR_KB (0.8);
- down throw: angle DTHROW_ANGLE (30), KBG DTHROW_KBG (100 -> 120); v3.3.2 its hit DTHROW_HIT (12), BKB dthrow_fit();
- v3.3.2: the jabs x JAB_SPEED (Set_Frame_Duration); jab 3's finisher BKB + JAB3_FIN_BKB_ADD, KBG JAB3_FIN_KBG;
- down air: the link hits (frames 10 - 12) angle 365 (Smash 4's autolink: the attacker's momentum x 0.5); the
  sweetspot (the chop's legs, IDs 0 - 3) x DAIR_SWEET_SIZE (1.4), and an Extra hitbox whose own hitstop is
  DAIR_SELF_STOP frames (14): his MSC tells the sweetspot by it (cementoss.c cem_dair_sweet: the sourspot gives 5);
- pummels: x PUMMEL_SPEED (1.6) as fast (Set_Frame_Duration 1 / 1.6), the hitbox on the catch bone (ThrowN, joint
  0x1A: where the held fighter is) instead of 10 ahead of his feet, size PUMMEL_SIZE.
motions:
- his attack / damage / KO faces: MHUR's alternate eye plates by motion (EXPRESSIONS below);
- neutral air / up air: centred on his own middle (CENTRED below);
- up air: Ness's head scale curve (his HeadN scale track, frame for frame) on his BustN (peak UAIR_BUST_PEAK) and HeadN
  (peak UAIR_HEAD_PEAK, on top: v3.3.3);
- v3.3.2: every face / type bone keyed in every motion (body and result): at its bind where the motion doesn't key it.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CEMENT_ALL = 2.0
FAIR_HITSTOP = 2.0               # v3.3.2 (the user: "reduce the opponent hitstop on forward air to 2x"; v3.3: 3)
JAB3_KBG = 160
UAIR_DELAY = 6                   # cem_uair_startup_add: frames added to the up air's wind-up (the user: "more than 3")
UAIR_WINDUP = 8                  # the up air's hit frame (the wind-up's end)
UAIR_KB = 0.8
# v3.3.3 (the user: "make Cementoss's upper body larger during up air, like ness during up air. His head may still be
# too small"): Ness's up air scales his HeadN alone (frames 7 - 13: NESS_UAIR_HEAD, peak 1.16 at 7, back to 1 at 14;
# his other bones 1). Cementoss now scales his upper body with that curve's shape and timing: BustN (the chest: the
# shoulders, arms, neck and head are its children) peaking at UAIR_BUST_PEAK, and his HeadN on top of it peaking at
# UAIR_HEAD_PEAK more (its own scale: the head x 1.35 x 1.35 = 1.82 at the peak; v3.3.2's HeadN alone 1.5). The face,
# its plates, HatN and FaceN are HeadN's children (they follow). s -> 1 + (s - 1) x (peak - 1) / (1.16 - 1)
NESS_UAIR_HEAD = {7: 1.16, 8: 1.158, 9: 1.15, 10: 1.126, 11: 1.088, 12: 1.046, 13: 1.013}   # vanilla Ness, rounded
UAIR_BUST_PEAK = 1.35
UAIR_HEAD_PEAK = 1.35


def uair_scale(ness_s, peak):
    return 1.0 + (ness_s - 1.0) * (peak - 1.0) / (max(NESS_UAIR_HEAD.values()) - 1.0)


def uair_head_total(frame):
    """the head's whole scale at a motion frame (BustN's x HeadN's own)"""
    s = NESS_UAIR_HEAD.get(int(frame), 1.0)
    return uair_scale(s, UAIR_BUST_PEAK) * uair_scale(s, UAIR_HEAD_PEAK)
DTHROW_ANGLE = 30
DTHROW_KBG = 120
# v3.3.2 (the user: "reduce the knockback some on down throw but make it do more damage. Currently it KO's around 70% when
# it should KO around 120 at midstage"): its hit on the held fighter 10 -> DTHROW_HIT (12: 14 % with the throw's 2), and
# BKB refit so the launch that KO'd at 70 % comes at 120 %: the knockback at 120 % (+ 14) equals v3.3's at 70 % (+ 12)
# for Mario (weight 98). KBG kept (the same growth: the same shift at every weight within 1 %); see dthrow_fit()
DTHROW_HIT = 12.0
DTHROW_SEEN_KO, DTHROW_WANT_KO = 70.0, 120.0
JAB_SPEED = 1.15                 # v3.3.2 (the user: "speed up all jabs slightly"): Set_Frame_Duration 1 / 1.15 on all
                                 # three: the motion, hit frames, the MSC's chain / input span (motion frames) with it
JAB3_FIN_BKB_ADD = 15            # v3.3.2 (the user: "more kb" on jab 3's finisher): BKB + 15, KBG 160 -> JAB3_FIN_KBG
JAB3_FIN_KBG = 190
DAIR_LINK_ANGLE = 365
DAIR_SWEET_SIZE = 1.4
DAIR_SELF_STOP = 14
# v3.3.3 (the user: the sweetspot on the LEGS, thighs to knees, sending up and bouncing him; the sourspot from the feet /
# ankles up to the knee, a weak spike, no bounce). v3.0 - v3.3.2's chop (cementoss_borrow.DAIR): the sweetspot on the
# thighs AND the shins (joints 4 / 8 LLegJ / RLegJ r 3.6, 5 / 9 LKneeJ / RKneeJ r 2.6, x 1.4: down to the ankle), the
# sourspot only on the feet (6 / 10 LFootJ / RFootJ). Hitbox bones are joint ids (model.jtb: 4 LLegJ, 5 LKneeJ,
# 6 LFootJ, 7 LToeN, 8 RLegJ, 9 RKneeJ, 10 RFootJ), offsets along the bone's X (toward its child). Now (joint, offset,
# base radius): the sweetspot IDs 0 - 3 on the thighs only (3.6 long: by the hip and by the knee), each x
# DAIR_SWEET_SIZE as before; the sourspot IDs 4 - 5 (the move's six IDs kept: no ID past 5 is known to work) on the
# shins (4.36 long) 3.4 down with radius 3.0: from 0.4 under the knee to past the ankle (the foot, 1.85 under it).
# The spheres overlap round the knee, where the lower ID wins (the sweetspot reaches 1.6 under the knee; the rest of
# the shin, the ankle and the foot are sourspot)
DAIR_SWEET = [(4, 1.0, 2.6), (8, 1.0, 2.6), (4, 2.4, 2.0), (8, 2.4, 2.0)]
DAIR_SOUR = [(5, 3.4, 3.0), (9, 3.4, 3.0)]
DAIR_CHOP = 14
PUMMEL_SPEED = 1.6
PUMMEL_SIZE = 6.0
THROW_N = 0x1A                   # ThrowN's joint (his Throw_Applier's bone)
HEAD_J = 0x13                    # HeadN's joint (model.jtb)

EXTRA_DEFAULTS = {'HitBits': 0x3F, 'Unk41': 0, 'CollisionPart': 0xF, 'NoScale': 0, 'Shieldable': 1, 'Reflectable': 0,
                  'Absorbable': 0, 'Rehit': 0, 'IgnoreInvuln': 0, 'HitAllStates': 0, 'FacingRestrict': 3,
                  'NoGrabRelease': 0, 'TeamDamage': 0, 'DisableHitlag': 0, 'NoGFX': 0, 'Flinchless': 0, 'Shape': 0,
                  'HitstunMul': 0.0, 'HitstopMul': 0.0, 'HitstopFrames': 0, 'SelfHitstopMul': 0.0,
                  'SelfHitstopFrames': 0, 'DIMul': 0.0}


def _p(c):
    return dict(zip(c.info.get('syntax') or [], c.params))


def extra(c, **over):
    """a Hitbox / Special_Hitbox / Extra_Special_Hitbox as an Extra_Special_Hitbox with `over` set"""
    from cementoss_build import C
    kw = dict(EXTRA_DEFAULTS)
    kw.update(_p(c))
    kw.update(over)
    return C('Extra_Special_Hitbox', **kw)


def is_hit(c):
    return c.name in ('Hitbox', 'Special_Hitbox', 'Extra_Special_Hitbox')


def dthrow_fit(weight=98.0, bkb_old=90, hit_old=10.0, throw_d=2.0):
    """(BKB, today's KO %% by supamario_sf_build's mid-Battlefield test, the new one) for the down throw: the new BKB
    gives at DTHROW_WANT_KO the knockback v3.3's gave at DTHROW_SEEN_KO (what KO'd in game, the user's 70 %%)"""
    import cementoss_borrow as BR
    import supamario_sf_build as SFB
    old = BR.throw_kb(DTHROW_SEEN_KO + hit_old + throw_d, throw_d, weight, DTHROW_KBG, bkb_old)
    new0 = BR.throw_kb(DTHROW_WANT_KO + DTHROW_HIT + throw_d, throw_d, weight, DTHROW_KBG, 0)
    bkb = int(round(old - new0))
    ko = lambda b, h: SFB.ko_percent(dict(Damage=throw_d, Angle=DTHROW_ANGLE, KBG=DTHROW_KBG, BKB=b, FKB=0), h,  # noqa
                                     'Mario')
    return bkb, ko(bkb_old, hit_old), ko(bkb, DTHROW_HIT)


def scripts(gin, gout):
    import acmd
    import cementoss_borrow as BR
    import cementoss_build as B
    from cementoss_build import C
    g = acmd.ACMDFile.load(gin)
    S = lambda n: g.scripts[acmd.crc(n)]

    def put(n, sc):
        g.scripts[acmd.crc(n)] = sc
    # forward air: the opponent's hitstop x 3
    put('attackairf', [extra(c, HitstopMul=FAIR_HITSTOP) if is_hit(c) else c for c in S('attackairf')])
    # jab 3's last hit
    sc = S('attack13')
    last = [c for c in sc if is_hit(c)][-1]
    BR.set_p(last, 'KBG', JAB3_KBG)
    # up air
    sc = []
    for c in S('attackairhi'):
        if is_hit(c):
            BR.set_p(c, 'KBG', int(round(int(BR.get_p(c, 'KBG')) * UAIR_KB)))
            BR.set_p(c, 'BKB', int(round(int(BR.get_p(c, 'BKB')) * UAIR_KB)))
        if c.name == 'FRAME' and float(c.params[0]) == UAIR_WINDUP:
            sc.append(c)
            sc.append(C('Set_Frame_Duration', Speed=1.0))
            continue
        sc.append(c)
    # v3.3.3: its hitbox (on HeadN) grows with his head: its size x the head's whole scale on its first frame, then
    # each frame after Change_Hitbox_Size to that frame's (the hitbox's motion frames 8 - 11, WAIT 4 at rate 1)
    sc2, hid = [], None
    for c in sc:
        if is_hit(c) and int(BR.get_p(c, 'Bone')) == HEAD_J:
            base = float(BR.get_p(c, 'Size'))
            BR.set_p(c, 'Size', round(base * uair_head_total(UAIR_WINDUP), 3))
            hid = int(BR.get_p(c, 'ID'))
        elif c.name == 'WAIT' and hid is not None:
            for k in range(1, int(float(c.params[0]))):
                sc2.append(C('WAIT', Frames=1.0))
                sc2.append(C('Change_Hitbox_Size', ID=hid, Size=round(base * uair_head_total(UAIR_WINDUP + k), 3)))
            c, hid = C('WAIT', Frames=1.0), None
        sc2.append(c)
    sc = sc2
    put('attackairhi', [C('Set_Frame_Duration', Speed=(UAIR_WINDUP + UAIR_DELAY) / float(UAIR_WINDUP))] + sc)
    # down throw
    for c in S('throwlw'):
        if c.name == 'Throw_Specifier' and int(BR.get_p(c, 'Kind')) == 0:
            BR.set_p(c, 'Angle', DTHROW_ANGLE)
            BR.set_p(c, 'KBG', DTHROW_KBG)
            BR.set_p(c, 'BKB', dthrow_fit()[0])
        if is_hit(c):
            BR.set_p(c, 'Damage', DTHROW_HIT)
    # v3.3.2: the jabs x JAB_SPEED; jab 3's finisher
    for n in ('attack11', 'attack12', 'attack13'):
        sc = S(n)
        if n == 'attack13':
            last = [c for c in sc if is_hit(c)][-1]
            BR.set_p(last, 'BKB', int(BR.get_p(last, 'BKB')) + JAB3_FIN_BKB_ADD)
            BR.set_p(last, 'KBG', JAB3_FIN_KBG)
        put(n, [C('Set_Frame_Duration', Speed=round(1.0 / JAB_SPEED, 4))] + list(sc))
    # down air
    fr, sc = 0.0, []
    chop = [c for c in S('attackairlw') if is_hit(c)]
    tmpl = {'sweet': [c for c in chop if int(BR.get_p(c, 'ID')) == 0][-1],
            'sour': [c for c in chop if int(BR.get_p(c, 'ID')) == 4][-1]}
    for c in S('attackairlw'):
        if c.name == 'FRAME':
            fr = float(c.params[0])
        if is_hit(c) and fr < DAIR_CHOP:
            BR.set_p(c, 'Angle', DAIR_LINK_ANGLE)
        if is_hit(c) and fr >= DAIR_CHOP:
            if int(BR.get_p(c, 'ID')) != 0:
                continue                            # v3.3.3: the chop's hitboxes made again from its ID 0 / 4
            for i, (j, x, r) in enumerate(DAIR_SWEET + DAIR_SOUR):
                sweet = i < len(DAIR_SWEET)
                over = dict(ID=i, Bone=j, X=x, Y=0.0, Z=0.0)
                if sweet:
                    sc.append(extra(tmpl['sweet'], Size=round(r * DAIR_SWEET_SIZE, 3), SelfHitstopFrames=DAIR_SELF_STOP,
                                    **over))
                else:
                    sc.append(extra(tmpl['sour'], Size=r, **over))
            continue
        sc.append(c)
    put('attackairlw', sc)
    # pummels
    for n in ('catchattack', 'catchattack2'):
        sc = [C('Set_Frame_Duration', Speed=round(1.0 / PUMMEL_SPEED, 4))]
        for c in S(n):
            if is_hit(c):
                for k, v in (('Bone', THROW_N), ('X', 0.0), ('Y', 0.0), ('Z', 0.0), ('Size', PUMMEL_SIZE)):
                    BR.set_p(c, k, v)
            sc.append(c)
        put(n, sc)
    # every move x2 on his cement (re-marked after the hitbox edits)
    marked, skipped = B.cement_marks(g, default=CEMENT_ALL)
    g.save(gout)
    print('game.bin: %d scripts marked x%.1f on his cement (%d with blocks skipped)' % (marked, CEMENT_ALL, skipped))


# the borrowed aerials whose source spins its body round its middle (Villager's neutral air flip, Ness's up air):
# retargeted by copying the source's hip place about TransN x the hip ratio (2.01 - 2.97), his hip swung round a circle
# that much bigger, his body rising ~17 units off his origin and snapping back (the user). Now each frame's body is
# moved so its middle (half way from HipN to HeadN) stays where his Fall pose has it (A04Fall frame 0): the turns as
# the source's, round his own middle; no root travel (TransN stays at the origin, as it was)
CENTRED = ['C05AttackAirN', 'C05AttackAirHi']
CENTRED_FLAT = ['C05LandingAirN', 'C05LandingAirHi']   # their landings: the middle kept over his origin (no
                                                        # sideways / depth offset), its height (the crouch) as it was
DRIFT_KEEP = 0.0                # the share of the retargeted middle's drift kept (0: none; 1: v3.0 - v3.2's)


def body_centre(w):
    return (np.array(w['HipN'])[:3, 3] + np.array(w['HeadN'])[:3, 3]) / 2


def centred(data, bones, c_target, flat=False):
    import omo
    import ultimate_fighter as UF
    o = omo.Omo(data)
    names = [n for n, _p, _h in bones]
    hi = names.index('HipN')
    par = names[bones[hi][1]]
    hh = bones[hi][2]
    pos, rot, scl = [], [], []
    for f in range(o.frames):
        w = omo.world(o, bones, f)
        c = body_centre(w)
        d = (DRIFT_KEEP - 1.0) * (c - c_target)
        if flat:
            d[1] = 0.0
        P = np.array(w[par])
        R = P[:3, :3] / np.linalg.norm(P[:3, :3], axis=0)
        p, q, sc = o.sample(hh, f)
        pos.append(np.array(p) + R.T @ d)
        rot.append(q)
        scl.append(sc)
    UF._node(o, hh, np.array(pos), np.array(rot), np.array(scl))
    new = o.nodes.pop()
    o.nodes[[k for k, nd in enumerate(o.nodes) if nd[1] == hh][0]] = new
    return o.encode()


# v3.3 (the user: "Yes, pick by look"): MHUR's alternate face plates (the type bones: in the mesh at 0.01 scale, shown
# at x 100; cementoss_face.py) as his attack / damage / KO faces, keyed by motion (the whole motion): eyetype_A (angry
# brows over the eyes) attacking, eyetype_C (one eye shut: a wince) hurt, eyetype_D (both eyes shut) asleep / lying out /
# drowning. Each plate is moved PLATE_FRONT forward of its own place (the face's front, its local +Y) so it lies clear
# in front of the base eye plate it covers (MHUR hides that one by a material flag Smash 4 hasn't). The mouth plates
# aren't used: their opening would show the closed mouth behind (MHUR hides it the same way)
PLATE_FRONT = 0.6 * 0.13        # 0.6 cm at his scale
EXPRESSIONS = {
    'eyetype_A': ['C00Attack', 'C01Attack', 'C02Attack', 'C03Attack', 'C04Attack', 'C05AttackAir', 'D00Special',
                  'D01Special', 'D02Special', 'D03Special', 'E00CatchAttack', 'E01ThrowB', 'E01ThrowF', 'E01ThrowHi',
                  'E01ThrowLw', 'F03DownAttackU', 'F04DownAttackD', 'G02CliffAttackQuick', 'G03SlipAttack', 'H04Swing',
                  'H06Swing4Bat'],
    'eyetype_C': ['F00Damage', 'F01Damage', 'F02DamageElec', 'F03DownDamageU', 'F04DownDamageD', 'F03DownBoundU',
                  'F04DownBoundD', 'E01Thrown', 'E02CaptureDamageHi', 'E03CaptureDamageLw', 'G00WallDamage',
                  'A04DamageFall'],
    'eyetype_D': ['F07FuraSleep', 'F03DownWaitU', 'F04DownWaitD', 'I01SwimDrown'],
}


def expression_of(motion):
    for bone, prefixes in EXPRESSIONS.items():
        if any(motion.startswith(p) for p in prefixes):
            return bone
    return None


def with_expression(data, bone, bones, hashes):
    """the motion with `bone`'s plate shown (x 100, PLATE_FRONT forward) its whole length"""
    import omo
    import ultimate_fighter as UF
    import cementoss_face as F
    bl, _h, _o = F.bind_locals(HIS_VBN[0])
    q, t = bl[bone]
    o = omo.Omo(data)
    n = o.frames
    t = np.array(t) + np.array([0.0, PLATE_FRONT, 0.0])
    UF._node(o, hashes[bone], np.tile(t, (n, 1)), np.tile(q, (n, 1)), np.full((n, 3), 100.0))
    return o.encode()


HIS_VBN = [None]


# v3.3.2 (the user: "Cementoss' facial animation never gets reset (usually angry after doing an attack)"): Smash 4
# leaves a bone the motion doesn't key at its last pose, so an attack's angry plate (eyetype_A x 100) stayed out in the
# Wait after it. Every motion now keys every face bone (eyelids, cheeks, lips, the eyes, the jaw: everything under his
# `face`) and every type bone (the alternate plates: their bind scale 1 is hidden, the plate in the mesh at 0.01): a
# constant bind track wherever the motion doesn't key it already. Applied last in the motion build (body and result),
# so every later motion gets it; the tracks in vbn order (the joint table's first, as vanilla's)
def face_rest_bones(bones):
    """the face subtree under `face` (eyes, jaw, eyelids, cheeks, lips, the type bones), in vbn order"""
    names = [n for n, _p, _h in bones]
    root = names.index('face')
    out = []
    for i, (n, p, _h) in enumerate(bones):
        k = p
        while 0 <= k < len(bones) and k != root:
            k = bones[k][1]
        if k == root:
            out.append(n)
    return out


def with_face_rest(data, bones, hashes, bind):
    """the motion with every face / type bone it doesn't key held at its bind (constant tracks), nodes in vbn order"""
    import omo
    import ultimate_fighter as UF
    o = omo.Omo(data)
    have = {nd[1] for nd in o.nodes}
    n = o.frames
    added = 0
    for b in face_rest_bones(bones):
        if hashes[b] in have:
            continue
        q, t = bind[b]
        UF._node(o, hashes[b], np.tile(t, (n, 1)), np.tile(q, (n, 1)), np.ones((n, 3)))
        added += 1
    order = {h: i for i, (_n, _p, h) in enumerate(bones)}
    o.nodes.sort(key=lambda nd: order.get(nd[1], len(order)))
    return o.encode(), added


def face_rest_pac(pin, pout, his_vbn):
    """a whole pac (bodyresult) through with_face_rest"""
    import nud_preview as NP
    import omo
    import cementoss_face as F
    hb, _ = NP.vbn_bind(his_vbn)
    hashes = {n: h for n, _p, h in hb}
    bind, _h, _o = F.bind_locals(his_vbn)
    out, total = [], 0
    for name, data in omo.pac_read(pin):
        if name.endswith('.omo'):
            data, k = with_face_rest(data, hb, hashes, bind)
            total += k
        out.append((name, data))
    omo.pac_write(pout, out)
    print('face rest: %d tracks added over %d motions' % (total, sum(1 for nm, _d in out if nm.endswith('.omo'))))


def motions(bin_, bout, ness_pac, ness_vbn, his_vbn):
    import nud_preview as NP
    import omo
    import ultimate_fighter as UF
    nb, _ = NP.vbn_bind(ness_vbn)
    hb, _ = NP.vbn_bind(his_vbn)
    nh = {n: h for n, _p, h in nb}['HeadN']
    hh = {n: h for n, _p, h in hb}['HeadN']
    ness = dict(omo.pac_read(ness_pac))
    no = omo.Omo(ness[[k for k in ness if k.endswith('C05AttackAirHi.omo')][0]])
    out = []
    HIS_VBN[0] = his_vbn
    n_ex = {}
    hashes = {n: h for n, _p, h in hb}
    import cementoss_face as F
    bind, _h, _o = F.bind_locals(his_vbn)
    n_rest = 0
    src = dict(omo.pac_read(bin_))
    fall = omo.Omo(src[[k for k in src if k.endswith('MainA04Fall.omo')][0]])
    c_fall = body_centre(omo.world(fall, hb, 0))
    for name, data in omo.pac_read(bin_):
        if any(name.endswith('Main%s.omo' % m) for m in CENTRED):
            data = centred(data, hb, c_fall)
        if any(name.endswith('Main%s.omo' % m) for m in CENTRED_FLAT):
            data = centred(data, hb, c_fall, flat=True)
        if name.endswith('C05AttackAirHi.omo'):
            o = omo.Omo(data)
            assert o.frames == no.frames, (o.frames, no.frames)
            ns = [no.sample(nh, f)[2][0] for f in range(o.frames)]
            assert all(abs(ns[f] - NESS_UAIR_HEAD.get(f, 1.0)) < 2e-3 for f in range(o.frames)), ns[:16]
            for bone, peak in (('HeadN', UAIR_HEAD_PEAK), ('BustN', UAIR_BUST_PEAK)):
                bh = hashes[bone]
                smp = [o.sample(bh, f) for f in range(o.frames)]
                scl = [tuple(uair_scale(c, peak) for c in no.sample(nh, f)[2]) for f in range(o.frames)]
                UF._node(o, bh, np.array([s[0] for s in smp]), np.array([s[1] for s in smp]), np.array(scl))
                new = o.nodes.pop()
                at = [k for k, nd in enumerate(o.nodes) if nd[1] == bh]
                if at:
                    o.nodes[at[0]] = new
                else:
                    o.nodes.append(new)
                print('C05AttackAirHi: %s scale with Ness\'s HeadN curve, peak %.3f' % (bone, max(max(s) for s in scl)))
            data = o.encode()
        key = name.split('Main', 1)[-1][:-4] if 'Main' in name else ''
        ex = expression_of(key)
        if ex:
            data = with_expression(data, ex, hb, hashes)
            n_ex[ex] = n_ex.get(ex, 0) + 1
        if name.endswith('.omo'):
            data, k = with_face_rest(data, hb, hashes, bind)
            n_rest += k
        out.append((name, data))
    omo.pac_write(bout, out)
    print('expressions: %s motions' % n_ex)
    print('face rest: %d tracks added' % n_rest)


def main():
    a = sys.argv[1:]
    if a[:1] == ['scripts'] and len(a) == 3:
        scripts(*a[1:])
    elif a[:1] == ['motions'] and len(a) == 6:
        motions(*a[1:])
    elif a[:1] == ['result'] and len(a) == 4:
        face_rest_pac(*a[1:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
