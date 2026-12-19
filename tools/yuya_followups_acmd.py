#!/usr/bin/env python3
"""Yuya's two follow-up motions (bug 1216 G1 / G7, exe step yuya_motions2): their scripts, motion-table rows, vl rows,
and the dash attack follow-up's hit schedule, from ASBR's data.

  python3 -I tools/yuya_followups_acmd.py --asbr P220DEC --spc SPC_TXT --motions yuya_motions.json \
      --cur INSTALL_DIR --out OUT [--table TABLE.txt]
  python3 -I tools/yuya_followups_acmd.py --asbr P220DEC --spc SPC_TXT --motions yuya_motions.json --c
      (the dash follow-up's hit table as yuya.c's yy_dh_* functions)
  python3 -I tools/yuya_followups_acmd.py --asbr P220DEC --spc SPC_TXT --motions yuya_motions.json --check YUYA_C
      (exit 1 unless yuya.c holds exactly that table)
  python3 -I tools/yuya_followups_acmd.py --asbr P220DEC --spc SPC_TXT --motions yuya_motions.json --patch BODY_DIR \
      --out OUT   (1219l: StandOnSpecialNHit's and StandOnAttackDashHit's game scripts and the latter's empty effect
      script onto a shipped body folder's game / effect.bin)

P220DEC: ASBR's decrypted data (4fgm01prm.bin.xfbin, 4hws01prm.bin.xfbin); SPC_TXT: its skill objects as text
(4fgm_skl_spa09_bullet01 - 07.xml); yuya_motions.json: tools/yuya_motions.py --follow-ups' report (the two body
motions' clips and rates). Every ASBR file is only read (asbr_prm / xml parsing; nothing in them is run).
INSTALL_DIR: the install as it is (data/ with fighter/yuya/script/animcmd and param/fighter/fighter_param_vl_yuya.bin);
OUT gets the same paths with:
  body game / effect / sound / expression.bin: standonspecialnhit, standonattackdashhit added (every other script as
    it was); motion.mtable 0x265 -> 0x267 (their CRCs);
  weapon/tico game / effect / sound.bin: hsspecialnhit, hsattackdashhit (empty: Highway Star deals no hit of his own
    in either; ASBR's hits are dealt through Yuya); motion.mtable 148 -> 150;
  fighter_param_vl_yuya.bin: group 1 (m0) 0x265 -> 0x267, 0x265 a copy of ThrowF's (0x78) row, 0x266 of AttackDash's
    (0x56), byte 0 = 1 and byte 2 (the cancel frame) = the motion's length: ASBR's entries set no cancel (CANCEL_OP_SET
    0 at Start), so the whole motion plays.

G1, StandOnSpecialNHit (the command grab's throw, PL_ANM_SPA_S_14 spa_08_hit; Yuya's Throw status plays it in place of
ThrowF while the throw is the command grab's: yuya.c yy_standon_motion). Six hits, as ASBR's counter shows (the
user's clip): the grab's THROW_COMMAND hit (PL_ANM_SPA_S_13, 4hws01 anm 16: dealt on the throw's first frame, ASBR
deals it on the catch), Highway Star's ME_DAMAGE_SET_DIRECT DUMMY_NOREACTION at anm 8 / 24 / 36 / 48 (hits on the
held fighter: Special_Hitbox on ThrowN, NoGrabRelease 1, as the pummel), and the last one at anm 69 (DAMAGE_ID_SMASH,
the launch: Throw_Specifier 0's values, Throw_Applier on that frame). Values by tools/yuya_acmd.py's convert() (damage
x 0.4 to the nearest 0.5; a launch's angle from its vector, KBG by ASBR's level, BKB 40 + 10 x its vertical speed).
Frames through the clip's rates (moveset_mapper.slot_timing, as every slot). ASBR's Yuya steps back (his
ME_FWDVELOCITY_SET -30 x 3 at anm 13): left out (the held fighter hangs on his ThrowN).

G7, StandOnAttackDashHit (the dash attack's follow-up, PL_ANM_SPA_S_16 spa_09_hit; yuya.c yy_dh_*: the dash attack
switches to it the frame Highway Star's lunge hits a fighter). ASBR's Yuya spawns skill objects at the enemy: every
ME_ENTRY_SKILL_ANY 4FGM_SLOT_15 - 22 (4fgm01prm_sklslot: 15 bullet01, 16 bullet02, 17 bullet03, 18 the standoff
effect (no hit), 19 bullet04, 20 bullet05, 21 bullet06, 22 bullet07 the last hit) with its
ME_ENTRY_SKILL_ANY_COORD_TO_ENEMY3D offset (+0x40 / +0x44, cm, from the enemy's spine). Each bullet: bullets 01 - 06
start in action 2 (ELEVATOR, one tick) then action 1 (ARROW, 40 cm a tick, homing on the spine: Inductivity 0.8), the
last one in action 0 (3 ticks) then an ARROW at 35; a tick is 1/30 s (2 game frames), the skill objects' own clock (not
Yuya's anm rates). So a bullet spawned at anm f, d cm from the enemy, hits on game frame real_frame(f) + 2 x (wait +
ceil(d / v)). Every bullet's attack: Amount 2, Strength High, DAMAGE_ID_SMALL_UC, HitStop 0 -> 361, KBG 105, BKB 30,
no hitlag. 31 bullets (+ the lunge = the 32 hits ASBR's counter shows in the user's clip), landing on 7 ticks (game
frames 17 - 31). Smash 4 deals one hit a frame from one hit log, so each tick's bullets are dealt as two hits, on its
two game frames, each with its half's damage summed and converted (0.4 x ASBR's to the nearest 0.5): 13 hits, the
damage and the timing kept, the count not. The last bullet lands on game frame 31, after the 28-frame motion: yuya.c
holds the follow-up's last frame until it has.
"""
import argparse
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import asbr_prm as P  # noqa: E402
import mtable  # noqa: E402
import xfbin as X  # noqa: E402
import yuya_acmd as Y  # noqa: E402

BODY_N, BODY_D = 'StandOnSpecialNHit', 'StandOnAttackDashHit'
TICO_N, TICO_D = 'HsSpecialNHit', 'HsAttackDashHit'
COUNT0, WCOUNT0 = 0x265, 148
THROWN = 26                       # ThrowN (Rosalina's throws' Throw_Applier bone)
SKL = {15: 'bullet01', 16: 'bullet02', 17: 'bullet03', 18: None, 19: 'bullet04', 20: 'bullet05', 21: 'bullet06',
       22: 'bullet07'}


def prm_entries(path):
    """[(event, anm, data, entry)] of every motion PRM chunk"""
    out = []
    for c in X.load(path).chunks:
        if c.type == 'nuccChunkBinary' and P.is_motion_prm(c.data):
            for e in P.parse_chunk(c.data):
                out.append((e['event'], e['anm'], c.data, e))
    return out


def entry(path, event, anm):
    hits = [(d, e) for ev, an, d, e in prm_entries(path) if ev == event and an == anm]
    assert len(hits) == 1, (path, event, anm, len(hits))
    return hits[0]


def damage_block(data, cmd):
    b = data[cmd['offset'] + P.COMMAND:cmd['offset'] + P.COMMAND + P.TAIL]
    lvl, = struct.unpack_from('<I', b, 0)
    hv, vv, _m = struct.unpack_from('<3f', b, 0x60)
    dmg, = struct.unpack_from('<I', b, 0x6C)
    return dict(level_raw=lvl, h=hv, v=vv, dmg=dmg, reaction=cmd.get('damage') or '', frame=cmd['frame'])


def motions_rec(path, motion):
    import json
    d = json.load(open(path))
    r, = [x for x in d['body'] if x['motion'] == 'FitRosettaBodyMain' + motion]
    return r


cmd = Y.cmd


# ---------------------------------------------------------------- G1
def g1(a):
    """the throw's events: [(game frame, what, conv, source)] and the Throw_Specifier 0 conversion"""
    d13, e13 = entry(os.path.join(a.asbr, '4hws01prm.bin.xfbin'), 'PL_ANM_SPA_S_13', '4hws01_spa_08_str')
    grab = [damage_block(d13, c) for c in e13['commands'] if c['opcode'] == 0x20 and c.get('damage') ==
            'DAMAGE_ID_THROW_COMMAND']
    assert len(grab) == 1
    d14, e14 = entry(os.path.join(a.asbr, '4hws01prm.bin.xfbin'), 'PL_ANM_SPA_S_14', '4hws01_spa_08_hit')
    directs = [damage_block(d14, c) for c in e14['commands'] if c['opcode'] == 0x30]
    assert [x['frame'] for x in directs] == [8, 24, 36, 48, 69], directs
    rec = motions_rec(a.motions, 'D00' + BODY_N)
    t = Y.timing_of(rec)
    ev = [(1, 'hit', Y.convert(dict(grab[0], reaction='DAMAGE_ID_DUMMY_NOREACTION'), None),
           '4hws01 SPA_S_13 anm 16 ATKHIT THROW_COMMAND dmg %d (the catch)' % grab[0]['dmg'])]
    for x in directs[:-1]:
        ev.append((t['real_frame'](x['frame']), 'hit', Y.convert(x, None),
                   '4hws01 SPA_S_14 anm %d DAMAGE_SET_DIRECT %s dmg %d' % (x['frame'], x['reaction'][10:], x['dmg'])))
    fin = directs[-1]
    ev.append((t['real_frame'](fin['frame']), 'throw', Y.convert(fin, 'throw'),
               '4hws01 SPA_S_14 anm %d DAMAGE_SET_DIRECT %s dmg %d (%.2g, %.2g)' % (
                   fin['frame'], fin['reaction'][10:], fin['dmg'], fin['h'], fin['v'])))
    for _f, w, c, _s in ev:
        if w == 'throw':
            c.update(dmg=G1_THROW_DMG, kbg=G1_THROW_KBG, bkb=G1_THROW_BKB)
        else:
            c['dmg'] = round(c['dmg'] * G1_DAMAGE_SCALE * 4) / 4.0
    return ev, t['length']


# The user (2026-12-18): the grab's ASBR damage (36 % over its six hits) is too much for a Smash throw: every hit is
# scaled by this, keeping ASBR's spread (0.5: 4 / 4.75 / 3 / 3 / 3 / 0.25 = 18 %, about Bowser's side special).
# 1219l ("Please increase the strength and life steal on Stand on neutral special and make it do more knockback"):
# picked, 0.65 (to the nearest 0.25: 5.25 / 6.25 / 4 / 4 / 4 = 23.5 % before the throw), and the launch (ASBR's 0.5 x
# 0.5 = 0.25 %, KBG 95, BKB 60: knockback about 80 at 0 %, 95 at 100 %) its own damage / KBG / BKB, ASBR's angle kept:
# 3 % / 100 / 70: knockback about 97 at 0 % (the pre-hits' 23.5 % on), 132 at 100 % (weight 100). 26.5 % in all.
# 1219p ("Please increase the knockback growth on the final hit of Stand On neutral special"): KBG 100 -> 130 (BKB 70,
# 3 % kept): knockback about 105 at 0 %, 151 at 100 %, 174 at 150 % (weight 100; 97 / 132 / 150 before).
G1_DAMAGE_SCALE = 0.65
G1_THROW_DMG, G1_THROW_KBG, G1_THROW_BKB = 3.0, 130, 70
# 1219l ("Remove the hit sound and make it play its ASBR sound effects"): the pre-hits are the pummel's hitbox, whose
# SFX (level 0, type 0x10 Magic) played Smash's hit sound on every hit; SFX level / type 0 (type 0 Nothing) here, so only
# the ASBR sounds in its sound script (tools/yuya_asbr_sound.py: std_swing03, energy x 3) play. Special_Hitbox params
# 19 / 20 (reference/spreadsheets Hitbox: SFX Level, SFX Type); the throw's Throw_Specifier SFX (11 / 12) are 0 already
G1_SFX_LEVEL, G1_SFX_TYPE = 0, 0


def g1_script(ev, ros_throwf, pummel):
    """the body game script: Rosalina's ThrowF Throw_Specifiers (0 with the last hit's values), the pre-hits as her
    pummel's hitbox (catchattack: NoGrabRelease 1, the held fighter stays held) moved onto ThrowN, where the held
    fighter is, the throw on the last hit's frame"""
    thr = []
    fin = [c for f, w, c, s in ev if w == 'throw'][0]
    for c in ros_throwf:
        if c.name != 'Throw_Specifier':
            continue
        c = acmd.Command(c.ident, list(c.params))
        if c.params[0] == 0:
            c.params[2] = float(fin['dmg'])
            c.params[3] = 45 if fin['angle'] > 90 else fin['angle']
            c.params[4], c.params[5], c.params[6] = fin['kbg'], 0, fin['bkb']
        thr.append(c)
    assert len(thr) == 2
    tmpl, = [c for c in pummel if c.name == 'Special_Hitbox']
    assert tmpl.params[35] == 1, 'the pummel\'s NoGrabRelease'
    events = [(0, 0, thr)]
    for f, w, c, _s in ev:
        if w == 'hit':
            hb = acmd.Command(tmpl.ident, list(tmpl.params))
            hb.params[2], hb.params[3] = THROWN, float(c['dmg'])
            hb.params[9:12] = [0.0, 0.0, 0.0]
            hb.params[19], hb.params[20] = G1_SFX_LEVEL, G1_SFX_TYPE
            events.append((f - 1, 1, [hb]))
            events.append((f, 0, [cmd('Remove_All_Hitboxes')]))
        else:
            events.append((f - 1, 2, [cmd('Throw_Applier', 0, THROWN, *Y.THROW_VARS), cmd('Remove_All_Hitboxes')]))
    return Y.sequence(events)


# ---------------------------------------------------------------- G7
def bullet(spc, name):
    """(wait ticks before the arrow, arrow speed cm / tick, Amount, Strength) of a bullet's xml (read as text)"""
    s = open(os.path.join(spc, '4fgm_skl_spa09_%s.xml' % name), encoding='utf-8').read()
    first = int(re.search(r'<Actions FirstActionId="(\d+)"', s).group(1))
    acts = {int(m.group(1)): m.group(2) for m in re.finditer(r'<Action id="(\d+)" type="[A-Z_]+">(.*?)</Action>',
                                                                s.split('<GenActions')[0], re.S)}
    a1 = acts[1]
    v = float(re.search(r'<Velocity value="([-0-9.]+)"', a1).group(1))
    att = re.search(r'<SkillAttack [^>]*Amount="([0-9.]+)"[^>]*Strength="(\w+)"[^>]*dmgId="(\w+)"', a1)
    stop = re.search(r'<SkillAttack [^>]*HitStop="([0-9.]+)"', a1).group(1)
    nxt = re.search(r'FRAME_ELAPSED" command="SKILL_EVENT_COMMAND_CHANGE_ACTION" commandParameter="(\d+)" arg="(\d+)"',
                    acts[first])
    assert nxt and int(nxt.group(1)) == 1, (name, first)
    wait = max(1, int(nxt.group(2)))          # an elevator's arg 0: one tick (its first update)
    return dict(wait=wait, v=v, amount=float(att.group(1)), strength=att.group(2), dmg_id=att.group(3),
                hitstop=float(stop), first=first)


def g7(a):
    """[(game frame, bullet, conv, source)] in hit order, the frames de-collided"""
    d16, e16 = entry(os.path.join(a.asbr, '4fgm01prm.bin.xfbin'), 'PL_ANM_SPA_S_16', '4fgm01_spa_09_hit')
    rec = motions_rec(a.motions, 'C00' + BODY_D)
    t = Y.timing_of(rec)
    cmds = e16['commands']
    spawns = []
    for i, c in enumerate(cmds):
        if c['opcode'] != 0x36 or not c['name'].startswith('4FGM_SLOT_'):
            continue
        slot = int(c['name'][10:])
        co = cmds[i + 1]
        assert co['opcode'] == 0x37, (i, co)
        dx, dy = struct.unpack_from('<2i', d16, co['offset'] + 0x40)
        if SKL[slot] is None:
            continue
        spawns.append(dict(slot=slot, name=SKL[slot], anm=max(c['frame'], co['frame']), dx=dx, dy=dy))
    out = []
    for s in spawns:
        b = bullet(a.spc, s['name'])
        d = math.hypot(s['dx'], s['dy'])
        ticks = b['wait'] + max(1, int(math.ceil(d / b['v'] - 1e-9)))
        f = t['real_frame'](s['anm']) + 2 * ticks
        hit = dict(level_raw=21 if b['strength'] == 'High' else 18, h=0.0, v=0.0, dmg=b['amount'],
                   reaction=b['dmg_id'])
        out.append(dict(f=f, s=s, b=b, hit=hit, conv=Y.convert(hit, None), d=d, ticks=ticks))
    out.sort(key=lambda x: (x['f'], x['s']['anm']))
    # Smash 4 deals one hit a frame from one hit log: the bullets landing on one ASBR tick (two game frames, f and
    # f + 1) are dealt as two hits, on f and f + 1, each its half of the bullets' damage summed (ASBR's, then converted: 0.4 x the sum to the nearest 0.5)
    lands = {}
    for x in out:
        lands.setdefault(x['f'], []).append(x)
    hits = []
    for f in sorted(lands):
        xs = lands[f]
        half = (len(xs) + 1) // 2
        for at, part in ((f, xs[:half]), (f + 1, xs[half:])):
            if part:
                assert not hits or at > hits[-1]['at'], ('two ticks overlap', f)
                raw = dict(part[-1]['hit'], dmg=sum(x['hit']['dmg'] for x in part))
                hits.append(dict(at=at, bullets=part, dmg=Y.convert(raw, None)['dmg'], conv=Y.convert(raw, None)))
    off = [c['frame'] for c in cmds if c['op'] == 'ME_STAND_DISAPPEARANCE' and c['frame'] not in ('Start', 'End')]
    assert len(off) == 1, off
    return out, hits, t['length'], (off[0], t['real_frame'](off[0]))


# 1219l, the user (clip 2): "Dash attack has its footprint attacks go by far too fast and the small hits do too low
# knockback. They should be set knockback and send into tumble with the final hit being somewhat weak knockback with a
# low kb cap but always sends into tumble with a decently high hitstun multiplier". Picked (ASBR's bullets are 13
# flinches a frame apart, 361 / KBG 105 / BKB 30): G7_SMALL small hits G7_GAP frames apart from ASBR's first landing,
# yuya.c's MSC boxes on the fighter (set knockback, tumble at every weight: 87 at weight 100, 83 at 135, 95 at 60),
# the fighter carried in his tumble to G7_PLACE in front of Yuya (yuya.c yy_dh_carry, the up special's carry), where
# the final hit, G7_GAP after the last small one, is this script's Extra_Special_Hitbox with the mod's own knockback
# limits and extras (KBMin / KBMax: exe_v46z_ui13 / gkb24, tools/hitbox_kb_cave.py; HitstunMul: acmd_ext): weak growth,
# at least G7_KBMIN (tumble) and at most G7_KBMAX (the low cap), hitstun x G7_STUN. Damage about ASBR's 25 %:
# 5 x 3.5 + 7 = 24.5 %. The follow-up's motion (28 frames) plays at G7_RATE so it lasts to the final hit; this script's
# frames are the motion's (FRAME(x) runs on follow-up frame t, 0 its first, when G7_RATE x t >= x: x = (t - 0.5) x rate)
G7_SMALL, G7_GAP, G7_SMALL_DMG = 5, 5, 3.5
G7_ANGLE, G7_KBG, G7_FKB, G7_BKB = 80, 100, 40, 40
G7_RATE = 0.65
G7_FINAL = dict(dmg=7.0, angle=45, kbg=60, bkb=60, size=7.0, kbmin=81.0, kbmax=100.0, stun=1.5)
G7_PLACE = (14.0, 6.0)      # (forward, up) x his size: where the fighter is carried, his feet (the box 6 above them)


def g7_final_t(first):
    return first + G7_SMALL * G7_GAP


def g7_frame(t):
    return round((t - 0.5) * G7_RATE, 4)


def g7_script(first, tmpl=None):
    """StandOnAttackDashHit's game script: the final hit (Extra_Special_Hitbox with KBMin / KBMax, 49 parameters,
    CRC 0x9E2AF15B), out for two follow-up frames"""
    t = g7_final_t(first)
    fx, fy = G7_PLACE
    f = G7_FINAL
    p = [0, 0, 0, f['dmg'], f['angle'], f['kbg'], 0, f['bkb'], f['size'], 0.0, fy + 6.0, fx,
         0, 0.0, 1.0, 1.0, 1, 1, 0, 2, 2, 3, 1, 6, 63, 0, 15, 0, 1, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0,
         f['stun'], 0.0, 0, 0.0, 0, 0.0, f['kbmin'], f['kbmax']]
    assert len(p) == 49
    return [cmd('FRAME', g7_frame(t)), acmd.Command(EXTRA_KB, p), cmd('FRAME', g7_frame(t + 2)),
            cmd('Remove_All_Hitboxes'), acmd.Command(acmd.END)]


EXTRA_KB = 0x9E2AF15B           # Extra_Special_Hitbox's 49-parameter (KBMin / KBMax) form


def g7_c(hits, off):
    """yuya.c's generated part: ASBR's first landing frame, the bullets' damage (converted), the Stand-off frame, and
    1219l's picked pace / small hits / rate / final frame / place (above)"""
    first = hits[0]['at'] - 1
    L = ['// --- generated by tools/yuya_followups_acmd.py --c (ASBR PL_ANM_SPA_S_16 spa_09_hit\'s bullets): begin',
         '// the follow-up\'s frame (from 0) ASBR\'s first bullets land on (game %d: %s)' % (
             hits[0]['at'], ', '.join('%s anm %d' % (b['s']['name'], b['s']['anm']) for b in hits[0]['bullets'])),
         'float yy_dh_first()', '{', '    return %d.0f;' % first, '}', '',
         '// the %d bullets\' damage (ASBR\'s, x 0.4, as %d hits two a tick: frames %d - %d)' % (
             sum(len(x['bullets']) for x in hits), len(hits), hits[0]['at'], hits[-1]['at']),
         'float yy_dh_asbr_dmg()', '{', '    return %.1ff;' % sum(x['dmg'] for x in hits), '}', '',
         '// ME_STAND_DISAPPEARANCE at anm %d (game %d): the Stand off on this follow-up frame at rate 1 (yy_dh_stand_off)'
         % off,
         'float yy_dh_off_frame()', '{', '    return %d.0f;' % (off[1] - 1), '}', '',
         '// 1219l, picked (G7_*): the small hits (MSC boxes), the motion\'s rate, the final hit\'s frame (the game',
         '// script\'s Extra_Special_Hitbox, FRAME %g: %g %% / %d / KBG %d / BKB %d, KBMin %g, KBMax %g, HitstunMul %g) and' % (
             g7_frame(g7_final_t(first)), G7_FINAL['dmg'], G7_FINAL['angle'], G7_FINAL['kbg'], G7_FINAL['bkb'],
             G7_FINAL['kbmin'], G7_FINAL['kbmax'], G7_FINAL['stun']),
         '// the place the fighter is carried to for it ((forward, up) x his size)',
         'int yy_dh_small()', '{', '    return %d;' % G7_SMALL, '}', '',
         'float yy_dh_gap()', '{', '    return %.1ff;' % G7_GAP, '}', '',
         'float yy_dh_small_dmg()', '{', '    return %.1ff;' % G7_SMALL_DMG, '}', '',
         'int yy_dh_angle()', '{', '    return %d;' % G7_ANGLE, '}', '',
         'int yy_dh_kbg()', '{', '    return %d;' % G7_KBG, '}', '',
         'int yy_dh_fkb()', '{', '    return %d;' % G7_FKB, '}', '',
         'int yy_dh_bkb()', '{', '    return %d;' % G7_BKB, '}', '',
         'float yy_dh_rate()', '{', '    return %gf;' % G7_RATE, '}', '',
         'float yy_dh_final_t()', '{', '    return %d.0f;' % g7_final_t(first), '}', '',
         'float yy_dh_px()', '{', '    return %.1ff;' % G7_PLACE[0], '}', '',
         'float yy_dh_py()', '{', '    return %.1ff;' % G7_PLACE[1], '}',
         '// --- generated: end']
    return '\n'.join(L) + '\n'


# ---------------------------------------------------------------- the files
def build(a):
    cur = a.cur
    bdir = os.path.join(cur, 'fighter', 'yuya', 'script', 'animcmd', 'body')
    tdir = os.path.join(cur, 'fighter', 'yuya', 'script', 'animcmd', 'weapon', 'tico')
    files = {fn: acmd.ACMDFile.load(os.path.join(bdir, fn + '.bin')) for fn in ('game', 'effect', 'sound',
                                                                                 'expression')}
    tfiles = {fn: acmd.ACMDFile.load(os.path.join(tdir, fn + '.bin')) for fn in ('game', 'effect', 'sound')}
    mt = mtable.read(os.path.join(bdir, 'motion.mtable'))
    tmt = mtable.read(os.path.join(tdir, 'motion.mtable'))
    assert len(mt) == COUNT0 and len(tmt) == WCOUNT0, (hex(len(mt)), len(tmt))
    ev, nlen = g1(a)
    game = files['game'].scripts
    game[acmd.crc(BODY_N)] = g1_script(ev, game[acmd.crc('throwf')], game[acmd.crc('catchattack')])
    files['game'].scripts[acmd.crc(BODY_D)] = [acmd.Command(acmd.END)]
    for fn in ('effect', 'sound', 'expression'):
        for n in (BODY_N, BODY_D):
            files[fn].scripts[acmd.crc(n)] = [acmd.Command(acmd.END)]
    for fn in ('game', 'effect', 'sound'):
        for n in (TICO_N, TICO_D):
            tfiles[fn].scripts[acmd.crc(n)] = [acmd.Command(acmd.END)]
    mt += [mtable.crc(BODY_N), mtable.crc(BODY_D)]
    tmt += [mtable.crc(TICO_N), mtable.crc(TICO_D)]
    bullets, hits, dlen, _off = g7(a)
    import fighter_param_vl as V
    vpath = os.path.join(cur, 'param', 'fighter', 'fighter_param_vl_yuya.bin')
    vf = V.load(vpath, 'rosetta')
    V.set_count(vf, 'm0', COUNT0 + 2)

    def byte(i, k, v=None):
        (_p, tt), = V.find(vf, 'm0[%d].%d' % (i, k), '0', {})
        if v is not None:
            tt.set(v)
        return tt.value
    for i, base, n in ((COUNT0, 0x78, nlen), (COUNT0 + 1, 0x56, dlen)):
        for k in range(6):
            byte(i, k, byte(base, k))
        byte(i, 0, 1)
        byte(i, 2, min(255, n))
    ob = os.path.join(a.out, 'fighter', 'yuya', 'script', 'animcmd', 'body')
    ot = os.path.join(a.out, 'fighter', 'yuya', 'script', 'animcmd', 'weapon', 'tico')
    ov = os.path.join(a.out, 'param', 'fighter')
    for d in (ob, ot, ov):
        os.makedirs(d, exist_ok=True)
    for fn, f in files.items():
        f.save(os.path.join(ob, fn + '.bin'))
    for fn, f in tfiles.items():
        f.save(os.path.join(ot, fn + '.bin'))
    open(os.path.join(ob, 'motion.mtable'), 'wb').write(struct.pack('>%dI' % len(mt), *mt))
    open(os.path.join(ot, 'motion.mtable'), 'wb').write(struct.pack('>%dI' % len(tmt), *tmt))
    open(os.path.join(ov, 'fighter_param_vl_yuya.bin'), 'wb').write(vf.build())
    rows = ['G1 %s (body motion 0x265, %d frames, cancel %d; Throw status, ThrowF\'s place)' % (BODY_N, nlen, nlen)]
    for f, w, c, s in ev:
        rows.append('  game %3d  %-5s %5.1f%%  angle %3d  KBG %3d  BKB %3d   %s' % (f, w, c['dmg'], c['angle'],
                                                                                 c['kbg'], c['bkb'], s))
    rows.append('  total %.1f%%' % sum(c['dmg'] for _f, _w, c, _s in ev))
    rows.append('G7 %s (body motion 0x266, %d frames, cancel %d): %d bullets, dealt as %d hits (yuya.c yy_dh_*)' % (
        BODY_D, dlen, dlen, len(bullets), len(hits)))
    for x in bullets:
        rows.append('  bullet lands game %3d  %s  slot %d anm %2d  (%4d, %4d) %5.1f cm  %d ticks  %.1f%%' % (
            x['f'], x['s']['name'], x['s']['slot'], x['s']['anm'], x['s']['dx'], x['s']['dy'], x['d'],
            x['ticks'], x['conv']['dmg']))
    for x in hits:
        rows.append('  hit game %3d  %.1f%%  angle %d KBG %d BKB %d  (%d bullets)' % (
            x['at'], x['dmg'], x['conv']['angle'], x['conv']['kbg'], x['conv']['bkb'], len(x['bullets'])))
    rows.append('  total %.1f%%' % sum(x['dmg'] for x in hits))
    return rows, hits


def patch(a):
    """1219l, onto a body folder as shipped (game / effect.bin with the follow-ups already in): StandOnSpecialNHit's game
    script made again (G1's damage, knockback and SFX above; every other script as it was), StandOnAttackDashHit's
    game script its final hit (g7_script), its effect script emptied (hitfx's per-frame hit polls: yuya.c yy_dh_impact draws the impacts, the hits no longer land
    on the motion's frames 17 - 32)"""
    ev, nlen = g1(a)
    _b, hits, _n, _off = g7(a)
    game = acmd.ACMDFile.load(os.path.join(a.patch, 'game.bin'))
    eff = acmd.ACMDFile.load(os.path.join(a.patch, 'effect.bin'))
    n, d = acmd.crc(BODY_N), acmd.crc(BODY_D)
    assert n in game.scripts and d in eff.scripts
    game.scripts[n] = g1_script(ev, game.scripts[acmd.crc('throwf')], game.scripts[acmd.crc('catchattack')])
    eff.scripts[d] = [acmd.Command(acmd.END)]
    game.scripts[d] = g7_script(hits[0]['at'] - 1)
    os.makedirs(a.out, exist_ok=True)
    game.save(os.path.join(a.out, 'game.bin'))
    eff.save(os.path.join(a.out, 'effect.bin'))
    rows = ['G1 %s (%d frames)' % (BODY_N, nlen)]
    for f, w, c, s in ev:
        rows.append('  game %3d  %-5s %5.2f%%  angle %3d  KBG %3d  BKB %3d   %s' % (f, w, c['dmg'], c['angle'],
                                                                                  c['kbg'], c['bkb'], s))
    rows.append('  total %.2f%%' % sum(c['dmg'] for _f, _w, c, _s in ev))
    rows.append('G7 %s: effect script emptied (yuya.c yy_dh_impact); game script:' % BODY_D)
    for c in game.scripts[d]:
        rows.append('  %s %s' % (c.name, c.params))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--asbr', required=True)
    ap.add_argument('--spc', required=True)
    ap.add_argument('--motions', required=True)
    ap.add_argument('--cur')
    ap.add_argument('--out')
    ap.add_argument('--table')
    ap.add_argument('--c', action='store_true')
    ap.add_argument('--check')
    ap.add_argument('--patch', help='a shipped body folder (game.bin, effect.bin): 1219l\'s G1 / G7 scripts into --out')
    a = ap.parse_args()
    if a.patch:
        print('\n'.join(patch(a)))
        return 0
    if a.c or a.check:
        _b, hits, _n, off = g7(a)
        text = g7_c(hits, off)
        if a.c:
            sys.stdout.write(text)
            return 0
        src = open(a.check).read()
        ok = text in src
        print('%s: the generated yy_dh_* table %s' % (a.check, 'matches' if ok else 'DIFFERS'))
        return 0 if ok else 1
    rows, _h = build(a)
    print('\n'.join(rows))
    if a.table:
        open(a.table, 'w').write('\n'.join(rows) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
