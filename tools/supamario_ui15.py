#!/usr/bin/env python3
"""Supamario's Ultra Instinct v15 (fighters/supamario/README.md "Ultra Instinct v15"): the values of the throw vanish
(tv_*) and the transformed Kamehameha's vanishes (km_*) in fighters/supamario/supamario.c, and how the measured ones
were measured.

  python3 -I tools/supamario_ui15.py measure MARIO_BODY_C00_DIR MAIN_PAC GAME_BIN
      (MARIO_BODY_C00_DIR: a Mario model/body/c00 with model.vbn and model.jtb (Supamario is a Mario copy: the same
      skeleton); MAIN_PAC / GAME_BIN: his built motion/body/main.pac and script/animcmd/body/game.bin): prints each
      aerial's placement hitbox in his model space at its frame (AERIAL below holds them) and checks them against it

1. The throw vanish (the user: "when Supamario has Ultra Instinct, if he presses an attack+direction or tilt input during
   his throws (except down throw) he does a vanish towards the opponent to hit the aerial version of the input"; then
   "make the vanish happen later than pressed so that the throw finishes and the vanish comes a bit after, predicting
   the trajectory of the opponent"; then "the vanish should teleport him behind the opponent no matter what aerial
   vanish is used. Forward air should teleport behind the opponent at a different timing so that the attack can still
   land the sweetspot"). Transformed, in his forward / back / up throw (status 0x3E, motions 0x78 / 0x79 / 0x7A; never
   the down throw 0x7B): attack pressed with the stick past TV_DIR_MIN, or the C-stick flicked past TV_CS_HI (from under
   TV_CS_LO earlier in the throw), queues the aerial of that direction (along his facing at the press: forward / back /
   up / down -> forward / back / up / down air). Nothing fires on the press: his input buffer is emptied every throw
   frame from the press on (the press can't come out as a tilt when the throw ends). The throw plays to its end; then
   TV_DELAY frames later he vanishes (the vanish lines, the vanish sound, hidden) and his own aerial status (0x34, the
   queued motion: its own hitboxes, landing lag, everything) starts where the opponent's predicted path meets the
   aerial's placement hitbox on its frame (AERIAL: forward air's sweetspot, the others' first active frame), behind it.
2. The prediction (tv_go): the thrown fighter's slot (the one in Thrown 0x44 nearest him in the throw), its launch (the
   first frame it isn't in 0x44) and every frame's place after it. At the vanish: its last frame's way v, the frames
   since the launch t, its gravity g / max fall F (TV_GRAV: fighter_param 0x03000018 / 0x03000019 by kind); the
   game's knockback is its own energy, |v_kb| less 0.051 a frame along its line, and its gravity energy apart (0 at the
   launch, g more a frame up to F): v_kb = v + (0, min(g t, F)); then stepped H = 1 + the aerial's frame frames ahead
   (the aerial's first frame is the one after the vanish's request). On the ground (situation 0) it is held at its
   height. The point aimed at: its place + TV_OPP_MID up (the middle of a body; its position is its feet).
3. Behind (the user's rule): s = the side of the predicted point seen from where he stood at the throw's end (his facing
   then if it's within TV_SIDE_EPS above / below him); he goes to its far side: X = point + s b. Facing back toward it
   (-s) for forward / up / down air, his back to it (+s) for back air. b = the placement hitbox's offset toward the
   point (t), at least TV_MIN_BEHIND but never more than half its radius past t (the point stays inside the hitbox):
   forward air exactly its reach; up / down air (hitboxes over / under him) TV_MIN_BEHIND as far as their radius
   lets. Y = point - the hitbox's height - his own fall over those frames (his gravity from rest: the aerial is his
   normal one, gravity and all). Kept only here and in tv_place: one place to change.
4. Cancels: the vanish needs the thrown fighter there (not KO'd / gone: slot empty, Dead / Rebirth / Entry); between
   the throw's end and the vanish he must stay in a passive status (TV_PASSIVE: Wait, Walk, WalkBrake, Turn, Squat ..
   SquatRv, Fall, the teeters): a jump, an attack, a special, a shield / dodge, a dash, a grab, being hit (any damage
   or the autododge) or grabbed (capture) ends it; untransformed it never starts; a KO clears it. Once per throw.

The Kamehameha (neutral special, status 0x152; the user: "when Supamario is in UI, please make Kamehameha teleport a set
distance away and at the same height as an opponent right before firing if it's fully charged but the button isn't
released. Also please make it so tapping a direction teleports Supamario a set distance when charging Kamehameha in UI.
The distance should be short and it should be repeatable with a small cooldown per teleport"; "The tap vanishes should
also be once per airtime but should apply the check right before the beam fires"; "Can you make it so that holding a
direction counts the same way tapping does, but the first vanish should only happen about 8 frames after charging"):
5. km_full: the charge full (KAME_N_FULL) with special still held (the auto fire; a release fires as before): at motion
   frame KAME_N_FIRE_FRAME - KM_LEAD_HIDE the vanish lines and sound, hidden; at KAME_N_FIRE_FRAME - KM_LEAD put KM_DIST
   from the nearest live opponent on his own side of it, at its height, facing it, shown with the vanish lines: the beam
   fires at it. The spot: a solid floor from KM_PROBE_UP over it to KM_GROUND_EPS under it, or a platform from just over
   it to KM_GROUND_EPS under it (Line_Test) -> on that floor (the spot at or under the ground's height: on the ground);
   else in the air. Kept KM_EDGE inside the blast zone. No live opponent: no teleport.
6. km_tap: while charging (the throw held at its charge frame, state 0), from the charge's KM_FIRST-th frame on, the stick
   past KM_DIR_MIN (a tap or a hold: the same) moves him KM_TAP_DIST that way (8 directions: the stick's angle to 45
   degrees, on screen), the vanish lines at both ends and the sound, hidden KM_HIDE frames; one every KM_TAP_CD frames
   (a held direction: a series at that interval); the charge goes on. A direction let go before the KM_FIRST-th frame
   is dropped (nothing buffered). Stopped short of the stage on the way (Line_Test: a floor -> on it, a wall KM_MARGIN
   back, a ceiling KM_HEAD under it; never into the ground) and kept KM_EDGE inside the blast zone.
7. Once per airtime (TIMER_15 UI_V_KM_AIR, -1 used): nothing is used by a charge's start or a teleport; right before
   the beam fires (kame_n_generate), in the air, a charge that made any vanish (a tap or the full-charge one) uses the
   airtime up. Used: no taps and no full-charge vanish in the air until landing or a ledge (a hit doesn't give it back;
   a KO does). A charge left without firing uses nothing. On the ground no limit.
"""
import csv
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)

# ---------------------------------------------------------------- 1. the throw vanish
ST_THROW, ST_THROWN, ST_AIR = 0x3E, 0x44, 0x34
THROW_MOTIONS = (0x78, 0x79, 0x7A)   # ThrowF / ThrowB / ThrowHi (0x7B ThrowLw: never)
AIR_MOTION = {1: 0x69, 2: 0x6A, 3: 0x6B, 4: 0x6C}    # forward / back / up / down air (func_311's)
TV_DELAY = 8                         # frames after the throw's last frame (the user: "a bit after"; asked 6-10)
TV_DIR_MIN = 0.3                     # the stick past this with attack: a direction (under it: neutral, nothing)
TV_CS_LO, TV_CS_HI = 0.25, 0.6       # the C-stick: back under LO once in the throw, then past HI: a flick
TV_FIND_R = 40.0                     # the thrown fighter: in 0x44 within this of him
TV_OPP_MID = 7.0                     # the middle of a body over its position (its feet)
TV_MIN_BEHIND = 3.0
TV_SIDE_EPS = 1.0
TV_MOVED = 0.01                      # the thrown fighter moved this frame (not in hitlag): its flight's frames count
TV_KB_DECAY = 0.051                  # Smash 4's knockback deceleration a frame
TV_FAIL = 3                          # frames the asked aerial may take to start before the vanish is dropped (shown)
TV_PASSIVE = (0x0, 0x1, 0x2, 0x6, 0xE, 0x11, 0x12, 0x13, 0x14, 0x15, 0x7B, 0x7C)   # the MSC's tv_passive (tested)
TV_OFS = 1000.0                      # TIMER_12-14 hold -(value + TV_OFS): negative timers don't count down
# TIMER_8-15: unused by every earlier script; a timer counts down only while above 0 (tools/acmd_ext_cave.py hk_frame:
# v > 0 -> max(0, v - 1)), so the throw vanish keeps its state negative
V_TV_Q, V_TV_SLOT, V_TV_T, V_TV_L, V_TV_PX, V_TV_PY, V_TV_AUX, V_KM_AIR = (0x0F000328 + i for i in range(8))

# the placement hitbox per aerial (kind: name, motion frame, hitbox ID, bone ID, its X / Y / Z, radius; then its centre in
# his model space at that frame: forward (Z) / up (Y), measured by measure() from Supamario's own animations on Mario's
# skeleton). Forward air: the sweetspot (the 14% spike, frames 17-20, IDs 0 / 1: ID 1, the larger, on the forearm);
# back air: its clean hit (10.5%, frames 6-7 = its first active frame; ID 1, the larger, on the thigh); up air: its first
# active frame 4 (one strength; ID 1, the larger, on the knee); down air: the drill's first hit frame 5 (ID 2, the lowest:
# he is above the fighter; its finisher at 25 is the launcher, after the drill)
AERIAL = {1: dict(name='forward air', frame=17, id=1, bone=0x16, off=(3.4, 0.0, 0.0), r=4.6),
          2: dict(name='back air', frame=6, id=1, bone=8, off=(1.6, 0.0, 0.0), r=5.9),
          3: dict(name='up air', frame=4, id=1, bone=9, off=(3.8, 0.0, 0.0), r=5.5),
          4: dict(name='down air', frame=5, id=2, bone=0, off=(0.0, -1.0, 0.0), r=5.0)}
AERIAL_AT = {1: (10.488, 11.174), 2: (-8.185, 6.889), 3: (7.912, 17.801), 4: (0.0, -1.0)}   # measure()'s (forward, up)
SCRIPT_NAME = {1: 'AttackAirF', 2: 'AttackAirB', 3: 'AttackAirHi', 4: 'AttackAirLw'}

# ---------------------------------------------------------------- 2. the Kamehameha's vanishes
KM_DIST = 35.0                       # the full-charge vanish: this far from the opponent (about 2.5 of his heights)
KM_LEAD_HIDE, KM_LEAD = 5, 3         # its vanish / arrival this many frames before the beam (KAME_N_FIRE_FRAME)
KM_GROUND_EPS = 4.0                  # a floor within this under the spot: on it
KM_PROBE_UP = 30.0                   # a solid floor up to this over the spot: on it (the spot under the ground)
KM_EDGE = 30.0                       # kept this far inside the blast zone
KM_FIRST = 8                         # no tap vanish before the charge's 8th frame (the user's "about 8 frames")
KM_TAP_DIST = 15.0                   # a tap: about one of his heights (short)
KM_TAP_CD = 12                       # frames from one tap vanish to the next (a held direction: one every 12)
KM_DIR_MIN = 0.5                     # the stick past this: a direction
KM_TAN = 0.4142                      # tan 22.5 degrees: the 8 directions' borders
KM_HIDE = 2                          # a tap: hidden this many frames
KM_MARGIN = 3.0                      # stopped this far short of a wall
KM_HEAD = 14.0                       # under a ceiling: his feet this far under it
KM_LIFT = 2.0                        # a tap's line from this over his feet

# ---------------------------------------------------------------- the opponents' gravity (fighter_param, by kind)
EXTRA = {0x41: 0x3}                  # extra kinds -> their base (tools/extra_kinds.json; filled by grav_table())


def grav_table():
    """{kind: (gravity, max fall)}: the vanilla fighter_param's (reference/spreadsheets, 0x03000018 / 19) for kinds
    0-0x40; every extra kind of tools/extra_kinds.json at its base's (the clone tool's copy)"""
    rows = list(csv.reader(open(os.path.join(HERE, '..', 'reference', 'spreadsheets', 'csv',
                                             'Sm4sh_params__fighter_param.csv'))))
    ids = rows[1]
    gi, fi = ids.index('0x03000018'), ids.index('0x03000019')
    out = {}
    for r in rows[3:]:
        if len(r) > fi and r[2].startswith('0x'):
            out[int(r[2], 16)] = (float(r[gi]), float(r[fi]))
    import fighter_param as FP
    ek = json.load(open(os.path.join(HERE, 'extra_kinds.json')))
    for k in ek['kinds']:
        base = k['base']
        if base in FP.KINDS and FP.KINDS.index(base) in out:
            out[int(k['kind'], 16)] = out[FP.KINDS.index(base)]
    return out


def fl(v):
    return '%sf' % repr(float(v))


def grav_code(which):
    """the MSC body of tv_grav / tv_fall (k: the kind; v its local): Mario's, then one test a kind"""
    t = grav_table()
    lines = ['    v = %s;' % fl(t[3][which])]
    for k in sorted(t):
        lines.append('    if (k == 0x%X)\n    {\n        v = %s;\n    }' % (k, fl(t[k][which])))
    return '\n'.join(lines)


def msc_values():
    v = {'UI_TV_DELAY': str(TV_DELAY), 'UI_TV_ST_THROW': fl(ST_THROW), 'UI_TV_ST_THROWN': fl(ST_THROWN), 'UI_TV_DIR_MIN': fl(TV_DIR_MIN), 'UI_TV_CS_LO': fl(TV_CS_LO),
         'UI_TV_CS_HI': fl(TV_CS_HI), 'UI_TV_FIND_R2': fl(TV_FIND_R ** 2), 'UI_TV_OPP_MID': fl(TV_OPP_MID),
         'UI_TV_MIN_BEHIND': fl(TV_MIN_BEHIND), 'UI_TV_SIDE_EPS': fl(TV_SIDE_EPS), 'UI_TV_KB_DECAY': fl(TV_KB_DECAY),
         'UI_TV_MOVED': fl(TV_MOVED),
         'UI_TV_FAIL': str(TV_FAIL), 'UI_TV_OFS': fl(TV_OFS),
         'UI_V_TV_Q': '0x%X' % V_TV_Q, 'UI_V_TV_SLOT': '0x%X' % V_TV_SLOT, 'UI_V_TV_T': '0x%X' % V_TV_T,
         'UI_V_TV_L': '0x%X' % V_TV_L, 'UI_V_TV_PX': '0x%X' % V_TV_PX, 'UI_V_TV_PY': '0x%X' % V_TV_PY,
         'UI_V_TV_AUX': '0x%X' % V_TV_AUX, 'UI_V_KM_AIR': '0x%X' % V_KM_AIR,
         'UI_TV_GRAV_TABLE': grav_code(0), 'UI_TV_FALL_TABLE': grav_code(1),
         'UI_KM_DIST': fl(KM_DIST), 'UI_KM_LEAD_HIDE': fl(KM_LEAD_HIDE), 'UI_KM_LEAD': fl(KM_LEAD),
         'UI_KM_GROUND_EPS': fl(KM_GROUND_EPS), 'UI_KM_PROBE_UP': fl(KM_PROBE_UP), 'UI_KM_EDGE': fl(KM_EDGE),
         'UI_KM_FIRST': str(KM_FIRST), 'UI_KM_TAP_DIST': fl(KM_TAP_DIST), 'UI_KM_TAP_CD': fl(KM_TAP_CD),
         'UI_KM_DIR_MIN2': fl(KM_DIR_MIN ** 2), 'UI_KM_TAN': fl(KM_TAN), 'UI_KM_HIDE': fl(KM_HIDE),
         'UI_KM_MARGIN': fl(KM_MARGIN), 'UI_KM_HEAD': fl(KM_HEAD), 'UI_KM_LIFT': fl(KM_LIFT),
         'UI_KM_DIAG': fl(round(KM_TAP_DIST / math.sqrt(2.0), 4))}
    for k, a in AERIAL.items():
        fwd, up = AERIAL_AT[k]
        v['UI_TV_A%d' % k] = str(a['frame'])
        v['UI_TV_F%d' % k] = fl(fwd)
        v['UI_TV_U%d' % k] = fl(up)
        v['UI_TV_R%d' % k] = fl(a['r'])
        v['UI_TV_M%d' % k] = '0x%X' % AIR_MOTION[k]
    return v


# ---------------------------------------------------------------- measuring the placement hitboxes
def skeleton(c00):
    """[(name, parent, hash, (pos, quat, scale) bind)], the jtb's table 0"""
    import omo
    path = os.path.join(c00, 'model.vbn')
    d = open(path, 'rb').read()
    e = '<' if d[:4] == b' NBV' else '>'
    n = struct.unpack(e + 'I', d[8:12])[0]
    bones = omo.vbn_read(path)
    off = 28 + 76 * n
    out = []
    for i, (name, parent, h) in enumerate(bones):
        v = struct.unpack(e + '9f', d[off + 36 * i:off + 36 * i + 36])
        rx, ry, rz = v[3:6]
        cx, sx, cy, sy = math.cos(rx / 2), math.sin(rx / 2), math.cos(ry / 2), math.sin(ry / 2)
        cz, sz = math.cos(rz / 2), math.sin(rz / 2)
        q = (sx * cy * cz - cx * sy * sz, cx * sy * cz + sx * cy * sz, cx * cy * sz - sx * sy * cz,
             cx * cy * cz + sx * sy * sz)
        out.append((name, parent, h, (tuple(v[0:3]), q, tuple(v[6:9]))))
    j = open(os.path.join(c00, 'model.jtb'), 'rb').read()
    n1 = struct.unpack('>H', j[:2])[0]
    t0 = list(struct.unpack('>%dh' % n1, j[4:4 + 2 * n1]))
    return out, t0


def world(anim, sk, fr):
    """every bone's world matrix at frame fr (bones the animation lacks keep their bind pose; Sm4shCommand's viewer)"""
    import omo
    w = []
    for name, parent, h, bind in sk:
        s = anim.sample(h, min(int(fr), anim.frames - 1)) if anim.node(h) else bind
        local = omo.trs(*s)
        w.append(omo.mul(w[parent], local) if 0 <= parent < len(w) else local)
    return w


def hitbox_at(anim, sk, t0, bone, off, fr):
    """a hitbox's centre in model space (X depth, Y up, Z forward); bone: the ACMD joint id (0 TransN, n: jtb[n - 1])"""
    w = world(anim, sk, fr)
    b = 0 if bone == 0 else t0[bone - 1]
    m = w[b]
    return tuple(sum(m[i][k] * (list(off) + [1.0])[k] for k in range(4)) for i in range(3))


def script_check(game_bin):
    """each AERIAL entry's hitbox in his game script (its frame, ID, bone, offsets, size): [mismatches]"""
    import acmd
    f = acmd.ACMDFile.load(game_bin)
    bad = []
    for k, a in AERIAL.items():
        s = f.scripts.get(acmd.crc(SCRIPT_NAME[k]))
        frame, found = 0.0, None
        for c in s:
            if c.name in ('Synchronous_Timer', 'FRAME'):
                frame = float(c.params[0])
            elif c.name in ('Asynchronous_Timer', 'WAIT'):
                frame += float(c.params[0])
            elif c.name in ('Hitbox', 'Special_Hitbox') and found is None and frame >= a['frame'] - 0.01:
                p = dict(zip(acmd.INFO[c.ident]['syntax'], c.params))
                if p['ID'] == a['id']:
                    found = (frame, p['ID'], p['Bone'], (p['X'], p['Y'], p['Z']), p['Size'])
        want = (float(a['frame']), a['id'], a['bone'], a['off'], a['r'])
        if found is None or found[0] != want[0] or found[1:3] != want[1:3] or \
                any(abs(x - y) > 1e-4 for x, y in zip(found[3], want[3])) or abs(found[4] - want[4]) > 1e-4:
            bad.append((SCRIPT_NAME[k], found, want))
    return bad


def measure(c00, main_pac, game_bin=None):
    import omo
    sk, t0 = skeleton(c00)
    pac = dict(omo.pac_read(main_pac))
    out = {}
    for k, a in AERIAL.items():
        name = [n for n in pac if n.endswith('C05%s.omo' % SCRIPT_NAME[k])][0]
        anim = omo.Omo(pac[name])
        x, y, z = hitbox_at(anim, sk, t0, a['bone'], a['off'], a['frame'])
        out[k] = (round(z, 3), round(y, 3), round(x, 3))
    return out, (script_check(game_bin) if game_bin else [])


def main():
    a = sys.argv[1:]
    if a[:1] == ['measure'] and len(a) in (3, 4):
        got, bad = measure(a[1], a[2], a[3] if len(a) > 3 else None)
        for k in sorted(got):
            print('%-12s frame %2d: forward %.3f up %.3f (depth %.3f)  AERIAL_AT %s' % (
                AERIAL[k]['name'], AERIAL[k]['frame'], got[k][0], got[k][1], got[k][2], AERIAL_AT[k]))
        same = all(abs(got[k][0] - AERIAL_AT[k][0]) < 0.01 and abs(got[k][1] - AERIAL_AT[k][1]) < 0.01 for k in got)
        print('AERIAL_AT %s; scripts %s' % ('matches' if same else 'DIFFERS', bad or 'match'))
        sys.exit(0 if same and not bad else 1)
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
