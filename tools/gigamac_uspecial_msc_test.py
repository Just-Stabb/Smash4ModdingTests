#!/usr/bin/env python3
"""Giga Mac v27's up special (fighters/gigamac/README.md "GigaMac v27", gigamac.c "GigaMac v27") in his compiled MSC,
frame by frame in the side special test's simulator (tools/gigamac_specials_msc_test.py: the status flow, the MSC
interpreter, the kinetics, the catch flag, the link event mocked), with the other fighters in slots 1 - 3 (position,
situation, status, hitstun: the position variables), the shockwave's hits and the grab box's capture played as the game
would (below), AttackModule / EffectModule / SoundModule / PostureModule calls recorded.

  python3 tools/gigamac_uspecial_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [--v27 V27.mscsb V27.c]
      [--weak GAME.bin V27_GAME.bin MOTION.mtable [--v28-game V28_GAME.bin]] [--pac MAIN.pac MODEL.vbn]

What is the game's and played here: the shockwave's hit (each fighter in a box's reach, not shielding: launched at
120 degrees toward him, KBG 0 BKB 40: knockback 40 at any percent and weight, 1.2 a frame, 16 frames of hitstun, Damage
0x46), the fighters' own motion (their speed, gravity LIGHT / HEAVY, their floor), the grab box (the game script's
Extended_Grab_Collision on motion frames GRAB_ON - GRAB_OFF - 1, ahead of him by his facing: a fighter's body in it on
one of those frames is put in the capture (0x3F) and the exe's flag 0x21000011 set, tools/gigamac_uspec_cave.py), the
link event (the victim to Thrown 0x44), the victim held (not moved), his hit / KO (statuses set). Checked:
- L (the leap): the angle by the stick at the take-off (motion frame 14): neutral / back 45, up 60, forward 32; the
  speed 5.5 along it, gravity 0.42 while he rises, at the apex X x 0.15 and his own gravity; the air version from motion
  frame 6 (an 8-frame squat, his fall stopped); facing left mirrored; the whiff ends in Fall (no FallSpecial) and he can
  act; a landing after the take-off: Landing (0x16); one before it (the air squat): the move goes on;
- U (once per airtime): after the take-off func_16 refuses 0x154 in the air; given back on the ground, in a hit (0x45 /
  0x46 / 0x47 / 0x13A), at the ledge (0x73), KO'd (0xB1); other statuses (Fall, an aerial) don't;
- W (the shockwave, ground only): ids 0 / 1 on move frame 1 (120 degrees, KBG 0, BKB 40, ground and air, FacingRestrict
  3 / 4), off on move frame 3; its dust / shockwave / crack effects, sound and quake; none in the air version;
- E (the targets): a fighter hit ahead: no turn, pulled into the grab box and caught; behind only: he turns (the leap and
  the box mirrored), it is caught; both sides: he keeps his facing (the ones ahead win), the one ahead caught, the one
  behind let go; a shielding fighter: not a target (not pulled, no turn); out of the area: not; light / heavy, a slow and
  a fast launch (0 % / 150 %: the same knockback, KBG 0; the fast one as a margin): caught; two ahead: one caught, the
  other let go (its hitstun kept, no more pulling);
- H (the hold, 0x15F with VAR_16 1): the link event once (ThrownF 0x7c, rate 0: the victim held still in Thrown, which
  has no escape: a masher can't get out), the bounce (0.8 ahead, 1.6 up whatever the leap's angle), motion 0x275 looped
  while nothing is pressed (300 frames in the air: still held); attack + forward: the weak throw (0x291, his gravity and
  max fall x 0.5; the use given back once an airtime: a second weak throw in the same airtime doesn't); attack + back /
  neutral, forward alone: nothing; a landing: the finisher (0x281, ground kinetics, the victim put on his floor 14 ahead
  on its frame 2, Wait at its end); a landing on a platform the same; the ground going mid-finisher: the status stays,
  Fall at the end; a catch on the ground: the bounce takes him up, the landing finishes; his hit / KO mid-hold: the end
  lets the catch go (CatchModule 0x2711); the victim KO'd (the blast zone): Fall;
- S (the side special, H's other grab): its victim to Thrown on the throw's first frame (no mash), as v15;
- N (normal grabs): his Catch statuses never send a link event (the victim's own capture: the game's mash rules).
v28 (fighters/gigamac/README.md "GigaMac v28"): the hit played as the game does (HIT_MODEL 'game', below); L the new
angles (up 60, down 32, the rest 45; diagonals, tilts, facing left, read at the take-off) and the X x 1.2; R (with
--v27) v27's failure reproduced in the game's hit model, v28 caught in 44 cases, shield / dodge not; T the hit, hitlag,
launch, pull and catch frame by frame (printed), the pull smooth; D (with --v27) each angle's reach 1.2 x v27's at the
box's end, the peak and the landing, the peak's height and frame kept; G the whiff's landing: LandingFallSpecial 30
frames (stage, platform, the earliest falling frame, the air version), Fall 51 frames after the take-off, a held landing
the finisher; H the early release (a fresh attack / special / smash press once falling; not rising, not held, not
other buttons); F the finisher's end at motion frame 30 (16 after the launch's last); K (with --weak) v28.1 the weak
throw's knockback (and its box's) 0.65 x the forward throw's at 0 / 50 / 100 / 150 %, v27 / v28 compared; M (with --pac) the held fighter on his fist (the built main.pac).
Exit 1 on a failure.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402
import gigamac_specials_msc_test as sp  # noqa: E402

f2i, i2f = ar.f2i, ar.i2f
FAILS = []
CAUGHT = 0x21000011
LEN = {0x279: 71, 0x275: 12, 0x281: 31, 0x291: 45, 0x16: 20, 0x24: 40, 0x2d: 30}
END_FRAME = {0x2d: 29}       # MotionModule(0, m): the game's end frame (the omo's count - 1; LandingFallSpecial: 30)
LAND_LAG = 30                # v28: a whiffed leap's landing: LandingFallSpecial (0x19) this long
LAUNCH_LAST, END_LAG = 13, 16  # v28: the finisher's launch box's last motion frame, then its end lag
KEEP = 0.15
# v28.3 (the user: "make it so Giga Mac can't drift during up special during the lunge and increase the duration of the
# lunge as well as distance by 1.4x"; "adjust the angles slightly on up special's lunge, they all are slightly lower than
# they should be"): the lunge = the take-off (motion 14) to the arms closing (the grab box's end, motion GRAB_OFF 31):
# LUNGE_N frames (v28.2: OLD_LUNGE_N), X constant (LUNGE_X[angle] / LUNGE_N a frame: 1.4 x v28.2's X at the box's end,
# OLD_BOX), the take-off frame's travel along the angle (Y = X tan(a) x N / (N - 1): the frame's gravity comes before
# the move), the rising gravity Y / N (the peak on the lunge's last frame), no air control, no fast fall
LUNGE_N, OLD_LUNGE_N = 17, 12
LUNGE_X = {60: 59.47, 45: 72.19, 32: 72.29}
OLD_BOX = {60: 42.48, 45: 51.565, 32: 51.636}
HOLD_MAX = 50                # v28.3 (the user: "force up special to release opponents from the loop into forward throw
#                              after 80 frames"): the hold's frame (from 0x15F's first) of the forced weak throw; v28.4
#                              (the user: "make Up special's loop force the forward throw after 50 frames"): 50


def lunge_v(a):
    """v28.3: the take-off's (X, Y) speeds and the rising gravity for angle a (degrees)"""
    vx = LUNGE_X[a] / LUNGE_N
    vy = vx * math.tan(math.radians(a)) * LUNGE_N / (LUNGE_N - 1)
    return vx, vy, vy / LUNGE_N
# v28 (the user: "holding up for the high angle, forward, backward or no direction for the mid angle and down for the
# low angle"): up 60, down 32, the rest 45; up / down: the stick's Y past 0.5 and at least its |X| (a diagonal
# within 45 degrees of vertical); read at the take-off (motion frame 14)
ANG = {'neutral': 45, 'up': 60, 'forward': 45, 'back': 45, 'down': 32, 'up-forward (45 deg)': 60,
       'down-back (45 deg)': 32, 'up-forward (shallow: 0.45 up)': 45, 'forward, a little down (0.4)': 45,
       'down, a little forward (-0.7, 0.6)': 32, 'up, half tilt (0.55)': 60, 'up under the tilt (0.45)': 45}
STICK = {'neutral': (0.0, 0.0), 'up': (0.0, 1.0), 'forward': (1.0, 0.0), 'back': (-1.0, 0.0), 'down': (0.0, -1.0),
         'up-forward (45 deg)': (0.7071, 0.7071), 'down-back (45 deg)': (-0.7071, -0.7071),
         'up-forward (shallow: 0.45 up)': (0.89, 0.45), 'forward, a little down (0.4)': (0.9, -0.4),
         'down, a little forward (-0.7, 0.6)': (0.6, -0.7), 'up, half tilt (0.55)': (0.0, 0.55),
         'up under the tilt (0.45)': (0.0, 0.45)}
TAKEOFF, AIR_START = 14, 6
GRAB_ON, GRAB_OFF, GRAB_R, GRAB_Y, GRAB_Z0, GRAB_Z1 = 18, 31, 5.0, 8.0, 7.0, 21.0
WAVE_REACH, WAVE_UP = 23.8, 13.6             # v28.3 the boxes' reach (z1 + r) each way, up (y + r) (v28.2: 28, 16)
SCALE = 1.09                                 # v28.3: his model scale: the boxes' offsets and sizes x it in the world
#                                              (the sim takes each build's own boxes from its AttackModule calls)
WAVE_KB = 40.0
BODY = 6.0                                   # a fighter's body point over its feet
LIGHT, HEAVY = 0.11, 0.075                   # the fighters' gravity (a light fighter falls faster)
BOUNCE_X, BOUNCE_Y, WEAK_G, BURY_X = 0.8, 1.6, 0.5, 14.0


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


class Fighter(dict):
    pass


def fighter(x, y=0.0, st=0x0, g=LIGHT, floor=0.0):
    return Fighter(x=x, y=y, st=st, vx=0.0, vy=0.0, sit=0 if y <= floor else 2, stun=0.0, g=g, floor=floor,
                   writes=0, shield=st == 0x1b)


# v28: the shockwave's hit as the game plays it (HIT_MODEL 'game'): known after move frame 1's collision; both fighters
# in hitlag for floor(damage x 0.3846 + 5) frames (Smash 4's hitlag at Hitlag 1.0: 6 at 3 / 4 %); his motion and
# movement frozen meanwhile, his MSC main still run (MAIN_IN_HITLAG True; False: skipped, the other way the game could
# do it); the victim's damage status at the hit (STATUS_AT_HIT True; False: after its hitlag), the hit's own hitstun
# (16) and launch only when its hitlag ends, overwriting any hitstun written before (the game sets the hit's hitstun
# after the frame the hit is known: docs/position-variables.md, status_trail). 'instant' is v27's sim: the hit's status,
# hitstun and launch all at once at the end of move frame 1 (so a move frame 2 pick always saw them).
HIT_MODEL = 'game'
MAIN_IN_HITLAG = True
STATUS_AT_HIT = True


def hitlag(dmg, mul=1.0):
    return int((dmg * 0.3846154 + 5.0) * mul)


class USim(sp.Sim):
    def __init__(self, path, cpath, floor=0.0):
        sp.Sim.__init__(self, path, cpath, floor=floor)
        ar.LEN.update(LEN)
        self.vics = {}
        self.atk, self.fx, self.snd, self.post, self.cams = [], [], [], [], []
        self.caught_slot = None
        self.boxes_seen = False
        self.stop = 0                    # his hitlag frames left
        self.hit_at = None               # the move frame the shockwave's hit was known after
        self.last_rec = None

    # the other fighters' position variables
    def var(self, v):
        if 0x0f000020 <= v < 0x0f000040:
            s, q = divmod(v - 0x0f000020, 4)
            if s == 0:
                return {0: self.x, 1: self.y, 2: 0.0, 3: 1.0}[q]
            o = self.vics.get(s)
            return 0.0 if o is None else {0: o['x'], 1: o['y'], 2: 0.0, 3: 1.0}[q]
        if 0x0f000058 <= v < 0x0f000098 and (v - 0x0f000058) % 8 == 0:
            o = self.vics.get((v - 0x0f000058) // 8)
            return o['stun'] if o else 0.0
        if 0x0f000058 <= v < 0x0f000098 and (v - 0x0f000058) % 8 == 3:        # in hitstop
            o = self.vics.get((v - 0x0f000058) // 8)
            return 1.0 if o and o.get('stop', 0) > 0 else 0.0
        if 0x0f0000a0 <= v < 0x0f000100 and (v - 0x0f0000a0) % 8 == 2:
            s = (v - 0x0f0000a0) // 8 - 3
            if s == 0:
                return float(self.G('global4'))
            o = self.vics.get(s)
            return float(o['st']) if o else 0.0
        if 0x0f000100 <= v < 0x0f000200 and (v - 0x0f000100) % 0x20 == 0x16:
            s = (v - 0x0f000100) // 0x20 - 3
            if s == 0:
                return float(self.sit)
            o = self.vics.get(s)
            return float(o['sit']) if o else 0.0
        return None

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x17 and len(a) == 2 and a[0] == 0:
            r = self.var(a[1])
            if r is not None:
                return f2i(r)
        if sid == 0x16 and op == 0 and len(a) == 3 and 0x0f000020 <= a[2] < 0x0f000100:
            v, i = i2f(a[1]), a[2]
            if i < 0x0f000040:
                s, q = divmod(i - 0x0f000020, 4)
                o = self.vics.get(s)
                if o is not None and q in (0, 1):
                    o['xy'[q]] = v
                    o['writes'] += 1
                    o.setdefault('wlog', []).append(len(self.trace))
                return 0
            if 0x0f000058 <= i < 0x0f000098 and (i - 0x0f000058) % 8 == 0:
                o = self.vics.get((i - 0x0f000058) // 8)
                if o is not None:
                    o['stun'] = v
                return 0
        if sid == 0x12 and op == 0 and len(a) >= 2 and a[1] in END_FRAME:  # MotionModule(0, m): its end frame
            return END_FRAME[a[1]]
        if sid == 0x14:                                                     # PostureModule
            self.post.append((len(self.trace), op))
            if op == 0x1:
                self.lr = -self.lr
            return 0
        if sid == 0x2E:                                                     # AttackModule
            self.atk.append((len(self.trace), tuple(a)))
            return 0
        if sid == 0x1C:                                                     # EffectModule
            self.fx.append((len(self.trace), tuple(a)))
            return 0
        if sid == 0x1E:                                                     # SoundModule
            self.snd.append((len(self.trace), tuple(a)))
            return 0
        if sid == 0xD and a and a[0] == 0x3:
            self.cams.append((len(self.trace), a[1]))
        if sid == 0x2A and op == 0x271b:                                    # the link event: the caught one Thrown
            self.links.append((len(self.trace), tuple(a)))
            t = self.G('gm_ss_target')
            t = t - (1 << 32) if t & 0x80000000 else t
            if t in self.vics:
                self.vics[t]['st'] = 0x44
            return 0
        return sp.Sim.sys(self, sid, a)

    def kinetic(self, t):
        sp.Sim.kinetic(self, t)
        if t in (0xE, 0xF):          # the ground's MOTION kinetics: no X speed of their own
            self.vx, self.e2x = 0.0, 0.0

    # the game: the fighters move, the shockwave hits, the grab box captures
    def world(self, rec):
        for o in self.vics.values():
            if o['st'] in (0x3f, 0x40, 0x44, 0xb1, 0xb2):
                continue
            if o.get('stop', 0) > 0:                 # in hitlag: frozen; at its end the hit's own status, hitstun, launch
                o['stop'] -= 1
                if o['stop'] == 0 and o.get('pend'):
                    vx, vy, st, stun = o.pop('pend')
                    o['vx'], o['vy'], o['sit'], o['st'], o['stun'] = vx, vy, 2, st, stun
                    o['hitlag_end'] = len(self.trace)
                continue
            o['x'] += o['vx']
            o['y'] += o['vy']
            if o['sit'] == 2:
                o['vy'] -= o['g']
                if o['y'] <= o['floor']:
                    o['y'], o['vy'], o['vx'], o['sit'] = o['floor'], 0.0, 0.0, 0
            if o['stun'] > 0:
                o['stun'] -= 1.0
                if o['stun'] <= 0:
                    o['stun'] = 0.0
                    if o['st'] in (0x45, 0x46):
                        o['st'] = 0xe if o['sit'] == 2 else 0x0
        self.hits()
        self.capture(rec)

    def hits(self):
        boxes = [a for _t, a in self.atk if a[0] == 0x272c]
        if not self.boxes_seen and boxes:
            self.boxes_seen = True
            dmg = i2f(boxes[0][4])
            h = hitlag(dmg, i2f(boxes[0][15]))
            hit = False
            b = boxes[0]
            reach = (max(abs(i2f(b[12])), abs(i2f(b[-1]))) + i2f(b[9])) * SCALE
            up = (i2f(b[11]) + i2f(b[9])) * SCALE
            self.wave_reach = (reach, up)
            for o in self.vics.values():
                dx, dy = o['x'] - self.x, o['y'] - self.y
                if abs(dx) > reach or dy > up or dy < -8.0 or o.get('intan'):
                    continue
                hit = True
                if o['shield']:
                    o['stop'] = h                             # its shield's hitstop: no status, no hitstun
                    continue
                k = math.radians(60.0)
                d = -1.0 if dx > 0 else 1.0                   # toward him
                sp_ = WAVE_KB * 0.03 * o.get('kbmul', 1.0)
                o['dmg'] = o.get('dmg', 0.0) + dmg
                o['hit_at'] = len(self.trace)
                st = 0x46 if o['sit'] == 2 else 0x45
                if HIT_MODEL == 'instant':
                    o['vx'], o['vy'], o['sit'], o['st'] = d * sp_ * math.cos(k), sp_ * math.sin(k), 2, 0x46
                    o['stun'] = WAVE_KB * 0.4
                    continue
                o['stop'] = h
                if STATUS_AT_HIT:
                    o['st'] = st
                o['pend'] = (d * sp_ * math.cos(k), sp_ * math.sin(k), 0x46, WAVE_KB * 0.4)
            if hit and HIT_MODEL == 'game':
                self.stop = h
                self.hit_at = len(self.trace)

    def capture(self, rec):
        if self.G('global4') == 0x162 and self.motion == 0x279 and GRAB_ON <= rec['mf'] < GRAB_OFF \
                and CAUGHT not in self.flags and self.caught_slot is None:
            ax, bx, cy = self.x + self.lr * GRAB_Z0, self.x + self.lr * GRAB_Z1, self.y + GRAB_Y
            lo, hi = min(ax, bx), max(ax, bx)
            best = None
            for s, o in sorted(self.vics.items()):
                if o['st'] in (0x44, 0xb1, 0xb2) or o['shield']:
                    continue
                px, py = o['x'], o['y'] + BODY
                ddx = lo - px if px < lo else (px - hi if px > hi else 0.0)
                if ddx * ddx + (py - cy) ** 2 <= (GRAB_R + 3.0) ** 2 and best is None:
                    best = s
            if best is not None:
                self.flags.add(CAUGHT)
                self.vics[best]['st'] = 0x3f
                self.caught_slot = best

    def ustep(self, **kw):
        if self.stop > 0:                            # his hitlag: motion and movement frozen
            self.stop -= 1
            if MAIN_IN_HITLAG:
                keep = (self.x, self.y, self.vx, self.vy, self.e2x, self.mframe, self.motion)
                rec = self.step(**kw)
                if self.motion == keep[6]:
                    self.x, self.y, self.vx, self.vy, self.e2x, self.mframe = keep[:6]
                    rec = dict(rec, x=self.x, y=self.y, mf=keep[5])
            else:
                rec = dict(self.last_rec or {})       # nothing of his runs: the frame as it was
                rec.update(st=self.G('global4'), mf=self.mframe, mot=self.motion, x=self.x, y=self.y, vx=self.vx, vy=self.vy)
                self.trace.append(rec)
            rec['hitlag'] = True
        else:
            rec = self.step(**kw)
        self.mframe = struct.unpack('<f', struct.pack('<f', self.mframe))[0]   # the game's float32 motion frame (a
        self.last_rec = rec                          # rate like 29 / 30 reaches its end as the game's sum does)
        rec['lr'] = self.lr
        rec['v'] = {s: (o['x'], o['y'], o['st']) for s, o in self.vics.items()}
        rec['stun'] = {s: o['stun'] for s, o in self.vics.items()}
        rec['sit'] = self.sit
        self.world(rec)
        return rec


def ustart(c, air=False, height=0.0, floor=0.0, lr=1.0, vics=None, pre=None, cls=None, path=None):
    s = (cls or USim)(path or sp.MSC, c, floor=floor)
    s.shift(0x0)
    s.lr = lr
    for k, o in (vics or {}).items():
        s.vics[k] = o
    if air:
        s.sit, s.y = 2, height
        s.shift(0xE)
        s.step()                     # a Fall frame: his situation (global18) the air's
    if pre:
        pre(s)
    s.shift(0x154)
    s.hits()                         # the end of move frame 1: the shockwave's hits
    return s


def urun(s, n, until=None, **kw):
    out = []
    for _ in range(n):
        r = s.ustep(**kw)
        out.append(r)
        if until and until(s, r):
            break
    return out


def vi(s, n):
    return int(round(s.floats.get(0x0f000300 + n, 0.0)))


def blocked(s):
    """func_16(0x154) asked now: refused?"""
    s.requests = []
    s.vm.call(s.fn['func_16'], [0x154, 0])
    r = 0x154 not in s.requests
    s.requests = []
    return r


# ---------------------------------------------------------------- L: the leap
def leap_checks(c):
    for name, stick in STICK.items():
        s = ustart(c, height=0.0)
        tr = urun(s, TAKEOFF + 2, stick=stick)
        k = next(i for i, r in enumerate(tr) if r['sit'] == 2)
        ex, ey, eg = lunge_v(ANG[name])
        vx0, vy0 = tr[k]['vx'], tr[k]['vy'] - tr[k]['acc']
        check('L: v28.3 %s (stick %s): the take-off on motion frame %d, %d degrees: X %.3f Y %.3f, rising gravity %.4f '
              '(the lunge: %.2f in %d frames), VAR_7 %d' % (name, stick, TAKEOFF, ANG[name], vx0, vy0, -tr[k]['acc'],
                                                           LUNGE_X[ANG[name]], LUNGE_N, ANG[name]),
              abs(tr[k]['mf'] - TAKEOFF) < 1e-6 and abs(vx0 - ex) < 1e-3 and abs(vy0 - ey) < 1e-3 and
              vi(s, 7) == ANG[name] and abs(tr[k]['acc'] + eg) < 1e-5)
    for stick, ang, what in (((-1.0, 0.0), 45, 'left (forward): 45'), ((1.0, 0.0), 45, 'right (back): 45, no turn'),
                             ((0.0, -1.0), 32, 'down: 32'), ((-0.7071, 0.7071), 60, 'up-left: 60')):
        s = ustart(c, lr=-1.0)
        tr = urun(s, TAKEOFF + 2, stick=stick)
        k = next(i for i, r in enumerate(tr) if r['sit'] == 2)
        check('L: v28 facing left, the stick %s degrees, to the left' % what, vi(s, 7) == ang and s.lr == -1.0 and
              abs(tr[k]['vx'] + lunge_v(ang)[0]) < 1e-3)
    # read at the take-off, not at the input: up + B held through the squat, then down / forward before motion 14
    for first, then, ang, what in (((0.0, 1.0), (0.0, -1.0), 32, 'up + B, then down by the take-off: 32'),
                                   ((0.0, 1.0), (1.0, 0.0), 45, 'up + B, then forward by the take-off: 45'),
                                   ((0.0, -1.0), (0.0, 1.0), 60, 'down, then up by the take-off: 60')):
        s = ustart(c)
        urun(s, TAKEOFF - 2, stick=first)
        urun(s, 4, stick=then)
        check('L: v28 the angle read at the take-off (motion %d): %s' % (TAKEOFF, what), vi(s, 7) == ang, str(vi(s, 7)))
    s = ustart(c, height=0.0)
    tr = urun(s, 120, until=lambda s, r: r['st'] != 0x162)
    k = next(i for i, r in enumerate(tr) if r['sit'] == 2)
    ho = next(i for i in range(k, len(tr)) if tr[i]['mf'] >= GRAB_OFF)
    vx_before = tr[ho - 1]['vx']
    top = max(r['y'] for r in tr)
    ex, ey, eg = lunge_v(45)
    check('L: v28.3 the lunge\'s end (motion %d, the arms closed) %d frames after the take-off: the peak there (%.1f up, '
          '8 x the take-off\'s Y; %.1f ahead), then X x %.2f (%.3f -> %.3f), his own gravity and air control back'
          % (GRAB_OFF, ho - k, top, tr[ho - 1]['x'], KEEP, vx_before, tr[ho]['vx']),
          ho - k == LUNGE_N and abs(tr[ho]['vx'] - vx_before * KEEP) < 1e-3 and abs(tr[ho - 1]['vy']) < 1e-4 and
          abs(tr[ho]['acc'] + ar.GRAV) < 1e-6 and abs(top - 8 * ey) < 1e-2 and abs(tr[ho - 1]['y'] - top) < 1e-6)
    check('L: v28 a landing after the take-off: LandingFallSpecial (0x19, %d frames: section G), not FallSpecial'
          % LAND_LAG, s.G('global4') == 0x19 and 0x10 not in s.status_log, '%s' % [hex(x) for x in s.status_log])
    s = ustart(c, air=True, height=300.0, floor=-1e9)
    tr = urun(s, 3)
    check('L: the air version: motion 0x279 from frame %d, the fall stopped, gravity 0.04, no shockwave' % AIR_START,
          tr[0]['mot'] == 0x279 and abs(tr[0]['mf'] - AIR_START) < 1e-6 and abs(tr[0]['acc'] + 0.04) < 1e-6 and
          not any(a[0] == 0x272c for _t, a in s.atk))
    tr += urun(s, 30)
    k = next(i for i, r in enumerate(tr) if r['vy'] > 1.0)
    check('L: the air version takes off %d frames in (motion %d)' % (k, TAKEOFF), k == TAKEOFF - AIR_START and
          abs(tr[k]['mf'] - TAKEOFF) < 1e-6)
    tr += urun(s, 120, until=lambda s, r: r['st'] != 0x162)
    check('L: the whiff in the air ends in Fall (0xE): no FallSpecial', s.G('global4') == 0xe and
          0x10 not in s.status_log and 0x10 not in s.asked)
    # a landing in the air squat: the move goes on
    s = ustart(c, air=True, height=0.3, floor=0.0)
    tr = urun(s, 12)
    check('L: the air squat lands before the take-off: still the move (ground kinetics), it takes off at motion %d'
          % TAKEOFF, all(r['st'] == 0x162 for r in tr) and s.G('global4') == 0x162 and tr[-1]['sit'] in (0, 2))


# ---------------------------------------------------------------- U: once per airtime
def use_checks(c):
    s = ustart(c)
    urun(s, TAKEOFF + 3)
    check('U: after the take-off (in the air, VAR_15 1): 0x154 refused', vi(s, 15) == 1 and blocked(s))
    s = ustart(c, air=True, height=300.0, floor=-1e9)
    urun(s, 120, until=lambda s, r: s.G('global4') == 0xe)
    urun(s, 3)
    check('U: in Fall after it: still refused', s.G('global4') == 0xe and blocked(s))
    for st, name in ((0x45, 'Damage'), (0x46, 'Damage (air)'), (0x47, 'DamageFly'), (0x13a, 'DamageFly (0x13A)'),
                     (0x73, 'the ledge (CliffWait)'), (0xb1, 'KO (Dead)'), (0x3f, 'grabbed (CapturePulled)')):
        s = ustart(c, air=True, height=300.0, floor=-1e9)
        urun(s, 30)
        s.shift(st)
        s.ustep()
        s.shift(0xe)
        s.ustep()
        check('U: %s (0x%X) gives it back (allowed in the air after)' % (name, st), vi(s, 15) == 0 and not blocked(s))
    s = ustart(c, air=True, height=300.0, floor=-1e9)
    urun(s, 30)
    for st, name in ((0xe, 'Fall'), (0x34, 'an aerial (AttackAir)'), (0x22, 'an air dodge')):
        s.shift(st)
        s.ustep()
        check('U: %s (0x%X) doesn\'t give it back' % (name, st), vi(s, 15) == 1 and blocked(s))
    s.shift(0xe)
    s.sit, s.y, s.floor = 2, 2.0, 0.0
    urun(s, 5)
    check('U: landing gives it back', vi(s, 15) == 0 and not blocked(s))
    s = ustart(c)
    urun(s, 5)
    check('U: on the ground before the take-off: not used yet (VAR_15 0)', vi(s, 15) == 0)


# ---------------------------------------------------------------- W: the shockwave
def wave_checks(c):
    s = ustart(c)
    t0 = len(s.trace)
    boxes = [a for t, a in s.atk if a[0] == 0x272c and t == t0]
    ok = len(boxes) == 2
    det = []
    for b in boxes:
        det.append('id %d ang %d kbg %d bkb %d r %.0f z %.0f -> %.0f fr %d ga %d' % (b[1], b[5], b[6], b[8], i2f(b[9]),
                                                                                  i2f(b[12]), i2f(b[-1]), b[35], b[22]))
        ok = ok and b[5] == 120 and b[6] == 0 and b[8] == 40 and b[22] == 3
    ok = ok and sorted((b[1], b[35]) for b in boxes) == [(0, 3), (1, 4)]
    check('W: move frame 1 (the main): ids 0 / 1, 120 degrees, KBG 0, BKB 40, ground and air, FacingRestrict 3 / 4',
          ok, '; '.join(det))
    # v28 (the user: "I want the shockwave to visibly hit before the grab"): a real hit, seen
    vis = all(abs(i2f(b[4]) - 4.0) < 1e-6 and b[13] == 0 and abs(i2f(b[15]) - 1.0) < 1e-6 and b[20] >= 1 and
              b[21] >= 1 and b[38] == 0 and b[39] == 0 and b[40] == 0 for b in boxes)
    check('W: v28 a visible hit: 4 %% (v27: 3), the normal hit effect (Effect 0, NoGFX 0), its sound (SFXLevel %d, '
          'SFXType %d), hitlag x1 (DisableHitlag 0: %d frames on both), not flinchless' % (
              boxes[0][20], boxes[0][21], hitlag(4.0)), vis)
    gx = sorted(a[1] for t, a in s.fx if a[0] == 0x3 and t == t0)
    dust = sorted(round(i2f(a[2]) - s.x, 1) for t, a in s.fx if a[0] == 0x3 and t == t0 and a[1] == 0x1000006)
    check('W: its effects (v28: on both sides): dust 0x1000006 at his feet and 14 either side (%s), the crack '
          '0x1000038; v28.3 not the blue hit ring 0x1000001 (the user: "remove the blue marks from the ground start '
          'shockwave"); the sound 0x120, a quake' % dust,
          gx == [0x1000006, 0x1000006, 0x1000006, 0x1000038] and dust == [-14.0, 0.0, 14.0] and
          any(a[:2] == (0x2710, 0x120) for _t, a in s.snd) and s.cams, str([hex(g) for g in gx]))
    s2 = ustart(c, lr=-1.0)
    gx2 = sorted(a[1] for t, a in s2.fx if a[0] == 0x3 and t == len(s2.trace))
    check('W: v28 the same effects facing left', gx2 == gx, str([hex(g) for g in gx2]))
    urun(s, 3)
    offs = [(t, a[1]) for t, a in s.atk if a[0] == 0x2718]
    check('W: off on move frame 3 (out on frames 1 - 2: short)', sorted(i for _t, i in offs) == [0, 1] and
          all(t == 1 for t, _i in offs), str(offs))


# ---------------------------------------------------------------- E: the targets, the suction, the catch
def target_case(c, vics, lr=1.0, stick=(0.0, 0.0), n=50, path=None):
    s = ustart(c, lr=lr, vics=vics, path=path)
    tr = urun(s, n, stick=stick, until=lambda s, r: s.G('global4') == 0x15f)
    return s, tr


def target_checks(c):
    cases = [('ahead, light, 0 %', {1: fighter(20.0, g=LIGHT)}),
             ('ahead, heavy, 0 %', {1: fighter(20.0, g=HEAVY)}),
             ('ahead, light, the fast launch (150 %: the same knockback, KBG 0; x1.6 as a margin)',
              {1: dict(fighter(20.0, g=LIGHT), kbmul=1.6)}),
             ('ahead, heavy, at its edge (v28.3 25.5 ahead; v28.2 27)', {1: fighter(25.5, g=HEAVY)}),
             ('ahead, close (6), heavy', {1: fighter(6.0, g=HEAVY)}),
             ('ahead, on a step 10 up, light', {1: fighter(16.0, y=10.0, g=LIGHT, floor=10.0)})]
    for name, vics in cases:
        s, tr = target_case(c, vics)
        t2 = vi(s, 18)
        check('E: one %s: a target, no turn, pulled into the box and caught (0x15F, VAR_16 1, target slot 1)' % name,
              s.G('global4') == 0x15f and vi(s, 16) == 1 and s.G('gm_ss_target') == 1 and s.lr == 1.0 and
              not any(o == 1 for _t, o in s.post), 'status 0x%X, caught on motion %s' %
              (s.G('global4'), tr[-2]['mf'] if len(tr) > 1 else '-'))
    s, tr = target_case(c, {1: fighter(-20.0)})
    leap = [r for r in tr if r['sit'] == 2]
    check('E: one hit behind: he turns (PostureModule 1 + 2 on move frame 2), the leap goes left, it is caught',
          s.lr == -1.0 and [o for _t, o in s.post][:2] == [1, 2] and leap and leap[1]['vx'] < 0 and
          s.G('global4') == 0x15f and s.G('gm_ss_target') == 1, 'post %s' % s.post)
    s, tr = target_case(c, {1: fighter(20.0)}, lr=-1.0)
    check('E: facing left, one hit behind (on his right): he turns right, it is caught', s.lr == 1.0 and
          s.G('global4') == 0x15f)
    s, tr = target_case(c, {1: fighter(20.0), 2: fighter(-20.0)})
    v2 = s.vics[2]
    w = v2['writes']
    urun(s, 5)
    check('E: both sides: he keeps his facing (the ones ahead win; README), both pulled, the one ahead caught (the '
          'nearer the grab point), the one behind let go at the catch (no more pulling, its hitstun kept: %.0f)'
          % v2['stun'], s.lr == 1.0 and s.G('gm_ss_target') == 1 and s.G('global4') == 0x15f and w > 0 and
          v2['writes'] == w and v2['st'] not in (0x3f, 0x44) and v2['stun'] > 0)
    s, tr = target_case(c, {1: fighter(20.0, st=0x1b)})
    check('E: a shielding fighter ahead: not a target (VAR_18 0), not pulled, not caught', vi(s, 18) == 0 and
          s.vics[1]['writes'] == 0 and s.G('global4') != 0x15f)
    s, tr = target_case(c, {1: fighter(-20.0, st=0x1b)})
    check('E: a shielding fighter behind: no turn', s.lr == 1.0 and not any(o == 1 for _t, o in s.post))
    s, tr = target_case(c, {1: fighter(45.0)})
    check('E: a fighter out of the area (45 ahead): not hit, not a target', vi(s, 18) == 0 and
          s.vics[1]['writes'] == 0)
    s, tr = target_case(c, {1: fighter(-20.0), 2: fighter(-45.0)})
    check('E: one behind in the area, one far behind: he turns, the near one caught', s.lr == -1.0 and
          s.G('gm_ss_target') == 1)
    s, tr = target_case(c, {1: fighter(14.0), 2: fighter(24.0)})
    caught = s.G('gm_ss_target')
    other = 2 if caught == 1 else 1
    w = s.vics[other]['writes']
    st = s.vics[other]['stun']
    urun(s, 5)
    check('E: two ahead: one caught (slot %d), the other let go: not pulled after the catch, its hitstun kept (%.0f)'
          % (caught, st), s.G('global4') == 0x15f and caught in (1, 2) and s.vics[other]['writes'] == w and st > 0 and
          s.vics[other]['st'] != 0x44)
    s, tr = target_case(c, {1: fighter(20.0)})
    n0 = len(s.trace)
    tr = urun(s, 300, until=lambda s, r: s.motion == 0x281)
    top = max(r['y'] for r in s.trace)
    check('E: from the ground, the target caught on motion %d: the hold to the landing %d frames (the bounce to %.1f up)'
          ', then the finisher' % (GRAB_ON, len(s.trace) - n0, top), s.motion == 0x281 and 20 <= len(s.trace) - n0 <= 60)
    s = ustart(c, vics={1: fighter(20.0)})
    tr = urun(s, 40, until=lambda s, r: s.G('global4') == 0x15f)
    box = [r for r in tr if r['mot'] == 0x279 and not r.get('hitlag') and 10 <= r['mf'] < GRAB_OFF]
    low = [(round(r['mf']), r['stun'][1]) for r in box if r['stun'][1] < GRAB_OFF - r['mf']]
    check('E: v28 the target\'s hitstun kept past the box\'s end on every frame from the pull to the catch (the hit\'s '
          'own 16 comes after its hitlag and overwrites: topped up every frame; v27 wrote 30 once)', not low and box,
          str(low[:4]))
    # the pull's path: inside the box on the grab frames
    for name, x0 in (('ahead', 25.0), ('behind (turned)', -25.0)):
        s = ustart(c, vics={1: fighter(x0)})
        path = [(round(r['mf']), round((r['v'][1][0] - r['x']) * s.lr, 1), round(r['v'][1][1] - r['y'], 1))
                for r in urun(s, 50, until=lambda s, r: s.G('global4') == 0x15f) if r['mot'] == 0x279 and
                not r.get('hitlag')]
        at = [p for p in path if p[0] == GRAB_ON]
        check('E: the pull (%s): the target off its floor before the take-off (after its hitlag), at his grab point (13 ahead, v28: 2.7 '
              'up, its body on the box\'s axis; +- 1: his own fall that frame comes after the write) on the box\'s first '
              'frame (motion %d)' % (name, GRAB_ON), at and
              abs(at[0][1] - 13.0) < 0.6 and abs(at[0][2] - 2.7) < 1.0 and
              all(r['v'][1][1] > 0.0 for r in s.trace if 1 in r.get('v', {}) and r.get('mot') == 0x279 and
                  not r.get('hitlag') and 2.0 <= r['mf'] < TAKEOFF), str(path[::3]))


# ---------------------------------------------------------------- R (v28): the in-game failure, reproduced
def _caught(c, vics, lr=1.0, path=None):
    s, tr = target_case(c, vics, lr=lr, n=60, path=path)
    return s.G('global4') == 0x15f and s.caught_slot is not None, s


def repro_checks(c, v27=None, old=None):
    """the user (v27): "Up special's grounded shockwave doesn't combo into the grab". v27's sim played the hit at once
    (status, hitstun, launch at the end of move frame 1: 'instant'); the game sets the hit's hitstun after its hitlag
    (both fighters frozen 6 frames, his main still run), so v27's one-frame pick on move frame 2 saw no hitstun"""
    global HIT_MODEL, MAIN_IN_HITLAG, STATUS_AT_HIT
    keep = (HIT_MODEL, MAIN_IN_HITLAG, STATUS_AT_HIT, sp.MSC)
    if v27:
        sp.MSC = v27[0]
        HIT_MODEL = 'instant'
        ok, s = _caught(v27[1], {1: fighter(20.0)})
        check('R: v27 in v27\'s sim (the hit\'s hitstun at once): caught (why the v27 tests passed)', ok)
        HIT_MODEL, MAIN_IN_HITLAG = 'game', True
        res = {}
        for name, vics in (('ground, light, 0 %', {1: fighter(20.0)}), ('ground, heavy', {1: fighter(20.0, g=HEAVY)}),
                           ('in the air', {1: fighter(16.0, y=8.0, floor=0.0)})):
            ok, s = _caught(v27[1], vics)
            res[name] = (ok, vi(s, 18), s.vics[1]['writes'])
        check('R: v27 with the game\'s hit (hitlag, the hit\'s hitstun after it): never caught, nobody a target, '
              'never pulled: the user\'s failure reproduced (%s)' % ', '.join('%s: caught %s, pulled %d frames' % (
                  k, v[0], v[2]) for k, v in res.items()), not any(v[0] for v in res.values()) and
              all(v[2] == 0 for v in res.values()))
        MAIN_IN_HITLAG = False
        ok, s = _caught(v27[1], {1: fighter(20.0)})
        check('R: (v27 with his main skipped in his hitlag instead: move frame 2 comes after it, caught %s: the failure '
              'needs the hitstun after move frame 2, which the game\'s status_trail notes say it is)' % ok, True)
        sp.MSC = keep[3]
    HIT_MODEL = 'game'
    fails = []
    n = 0
    for main_in in (True, False):
        for at_hit in (True, False):
            MAIN_IN_HITLAG, STATUS_AT_HIT = main_in, at_hit
            for name, vics, lr in (('ground light 0 %', {1: fighter(20.0)}, 1.0),
                                   ('ground heavy 0 %', {1: fighter(20.0, g=HEAVY)}, 1.0),
                                   ('ground light 150 %', {1: dict(fighter(20.0), kbmul=1.6)}, 1.0),
                                   ('ground heavy 150 %', {1: dict(fighter(20.0, g=HEAVY), kbmul=1.6)}, 1.0),
                                   ('close (6)', {1: fighter(6.0, g=HEAVY)}, 1.0),
                                   ('edge (25.5: v28.3; v28.2 27)', {1: fighter(25.5)}, 1.0),
                                   ('air light', {1: fighter(16.0, y=8.0, floor=0.0)}, 1.0),
                                   ('air heavy, high (14 up)', {1: fighter(12.0, y=14.0, g=HEAVY, floor=0.0)}, 1.0),
                                   ('behind (turned)', {1: fighter(-20.0)}, 1.0),
                                   ('facing left, ahead', {1: fighter(-20.0)}, -1.0),
                                   ('on a step 10 up', {1: fighter(16.0, y=10.0, floor=10.0)}, 1.0)):
                ok, s = _caught(c, vics, lr)
                n += 1
                if not ok:
                    fails.append('%s (main in hitlag %s, status at hit %s)' % (name, main_in, at_hit))
    check('R: v28 with the game\'s hit: caught in all %d cases (ground / air, light / heavy, 0 / 150 %%, close, edge, '
          'behind, facing left, a step; his main run or skipped in his hitlag, the damage status at the hit or after '
          'its hitlag)' % n, not fails, '; '.join(fails[:5]))
    MAIN_IN_HITLAG, STATUS_AT_HIT = True, True
    for name, o in (('shielding', fighter(20.0, st=0x1b)), ('dodging (intangible: not hit)', dict(fighter(20.0),
                                                                                                   intan=True))):
        ok, s = _caught(c, {1: o})
        check('R: v28 a %s fighter: not a target, not pulled, not caught' % name, not ok and vi(s, 18) == 0 and
              s.vics[1]['writes'] == 0)
    # v28.3 the smaller shockwave: the spacings hit / caught, v28.2's box against v28.3's (the targets' feet)
    if old:
        rows = []
        for name, y0, fl in (('on the floor', 0.0, 0.0), ('in the air 12 up', 12.0, 0.0), ('in the air 16 up', 16.0,
                                                                                            0.0)):
            for dx in (14.0, 18.0, 20.0, 22.0, 24.0, 25.0, 25.5, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0):
                res = []
                for path, cc in ((old[0], old[1]), (sp.MSC, c)):
                    ok, s = _caught(cc, {1: fighter(dx, y=y0, floor=fl)}, path=path)
                    res.append((s.vics[1].get('hit_at') is not None, ok, getattr(s, 'wave_reach', None)))
                rows.append((name, dx, res))
        lost = [(n, dx) for n, dx, r in rows if r[0][0] and not r[1][0]]
        bad = [(n, dx) for n, dx, r in rows if r[1][0] and not r[1][1]]
        gained = [(n, dx) for n, dx, r in rows if r[1][0] and not r[0][0]]
        rch = [r for _n, _d, rr in rows for r in rr if r[2]]
        check('R: v28.3 the smaller shockwave (reach %.1f each way, %.1f up in the world; v28.2 %.1f / %.1f): every '
              'spacing it hits is caught; no longer hit (v28.2 hit): %s' %
              (rch[-1][2][0], rch[-1][2][1], rch[0][2][0], rch[0][2][1],
               ', '.join('%s %g ahead' % (n, dx) for n, dx in lost) or 'none'),
              not bad and not gained and lost, 'hit, not caught: %s' % bad)
        print('   the shockwave by spacing (the target\'s feet; hit / caught): v28.2 -> v28.3')
        for n, dx, r in rows:
            print('   %-18s %5.1f ahead: %s -> %s' % (n, dx, '/'.join('yn'[not x] for x in r[0][:2]),
                                                    '/'.join('yn'[not x] for x in r[1][:2])))
    HIT_MODEL, MAIN_IN_HITLAG, STATUS_AT_HIT = keep[:3]


# ---------------------------------------------------------------- T (v28): hit, hitlag, launch, pull, catch
def timeline(c, vics=None, lr=1.0):
    s = ustart(c, lr=lr, vics=vics or {1: fighter(20.0)})
    rows = [dict(f=1, mf=0.0, hitlag=False, v=(s.vics[1]['x'], s.vics[1]['y'], s.vics[1]['st']), x=s.x, y=s.y,
                 stun=s.vics[1]['stun'], w=False)]
    for k in range(60):
        n = s.vics[1]['writes']
        r = s.ustep()
        rows.append(dict(f=k + 2, mf=r['mf'], hitlag=bool(r.get('hitlag')), v=r['v'][1], x=r['x'], y=r['y'],
                         stun=r['stun'][1], w=s.vics[1]['writes'] > n, st=s.G('global4'), mot=r['mot'],
                         vstop=s.vics[1].get('stop', 0)))
        if s.G('global4') == 0x15f:
            break
    return s, rows


def timeline_checks(c):
    s, rows = timeline(c)
    o = s.vics[1]
    h = hitlag(4.0)
    hl = [r['f'] for r in rows if r['hitlag']]
    check('T: the hit known after move frame 1: 4 %% dealt (%.0f), %d frames of hitlag on both: his motion frozen on '
          'move frames %s, the victim frozen (its place unchanged)' % (o.get('dmg', 0), h, hl),
          abs(o.get('dmg', 0) - 4.0) < 1e-6 and hl == list(range(2, 2 + h)) and
          len(set(r['mf'] for r in rows if r['hitlag'])) == 1 and
          len(set((round(r['v'][0], 3), round(r['v'][1], 3)) for r in rows[:2 + h])) == 1)
    end = 2 + h                                        # the first move frame after the hitlag
    first_w = next(r['f'] for r in rows if r['w'])
    lau = [r for r in rows if end <= r['f'] < first_w]
    rise = lau[-1]['v'][1] - lau[0]['v'][1] if lau else 0.0
    toward = abs(lau[0]['v'][0] - lau[0]['x']) - abs(lau[-1]['v'][0] - lau[-1]['x']) if lau else 0.0
    check('T: no write to the victim on the hit\'s frame nor in its hitlag; the launch seen for %d frames (move %d - %d: '
          '%.1f up, %.1f toward him) before the pull\'s first write (move %d, motion %d)' % (
              len(lau), end, first_w - 1, rise, toward, first_w, next(r['mf'] for r in rows if r['w'])),
          len(lau) >= 8 and rise > 3.0 and toward > 1.5)
    caught = next((r for r in rows if r.get('st') == 0x15f), None)
    box_first = next((r for r in rows if r.get('mot') == 0x279 and r['mf'] >= GRAB_ON and not r['hitlag']), None)
    check('T: then the pull, the catch on the box\'s first frame (motion %d, move %s): hit (1) < hitlag end (%d) < '
          'pull (%d) < catch' % (GRAB_ON, box_first and box_first['f'], end, first_w), caught is not None and
          box_first is not None and caught['f'] == box_first['f'] + 1 and first_w > end)
    pr = [r for r in rows if first_w - 1 <= r['f'] and r.get('st', 0x15e) != 0x15f]
    vs = [math.hypot(b['v'][0] - a['v'][0], b['v'][1] - a['v'][1]) for a, b in zip(pr, pr[1:])]
    hs = [math.hypot(b['x'] - a['x'], b['y'] - a['y']) for a, b in zip(pr, pr[1:])]
    check('T: v28 the pull smooth: the victim\'s step a frame never more than 2.5 over his own (no catching up in one '
          'jump after his take-off): victim %s, him %s' % ([round(v, 1) for v in vs], [round(v, 1) for v in hs]),
          vs and all(v <= h + 2.5 for v, h in zip(vs, hs)))
    print('   the timeline (move frame: his motion frame, the victim x / y over him, status, hitstun, written; '
          'his x / y and the victim\'s on the stage):')
    for r in rows:
        print('   %3d  mf %5.1f%s  victim %+6.1f %+6.1f  0x%-3X stun %4.1f%s  him %+6.1f %+6.1f  victim %+6.1f %+6.1f' % (
            r['f'], r['mf'], ' hitlag' if r['hitlag'] else '       ', (r['v'][0] - r['x']) * s.lr, r['v'][1] - r['y'],
            int(r['v'][2]), r['stun'], ' W' if r['w'] else '  ', r['x'], r['y'], r['v'][0], r['v'][1]))
    return rows


# ---------------------------------------------------------------- H: the hold
def hold_from(c, stick=(0.0, 0.0), air_floor=-1e9, height=300.0, vics=None, lr=1.0, cls=None, path=None):
    """an air up special that catches a fighter (the grab box played: it is put in front at his grab point)"""
    s = ustart(c, air=True, height=height, floor=air_floor, lr=lr, vics=vics or {1: fighter(0.0, y=-500.0)}, cls=cls,
               path=path)
    tr = urun(s, GRAB_ON - AIR_START + 1, stick=stick)
    o = s.vics[1]
    o['x'], o['y'], o['sit'], o['st'] = s.x + 13.0 * s.lr, s.y - 2.0, 2, 0x3f
    s.flags.add(CAUGHT)
    s.caught_slot = 1
    tr += urun(s, 2, stick=(0.0, 0.0))
    return s, tr


def hold_checks(c):
    for name in ('neutral', 'up', 'forward', 'down'):
        s, tr = hold_from(c, stick=STICK[name])
        r = tr[-1]
        check('H: caught after a %s leap: 0x15F in the hold (VAR_16 1), motion 0x275, the bounce %.1f ahead %.1f up '
              '(whatever the angle)' % (name, BOUNCE_X, BOUNCE_Y), s.G('global4') == 0x15f and vi(s, 16) == 1 and
              s.motion == 0x275 and abs(tr[-1]['vx'] - BOUNCE_X) < 1e-4 and
              abs(tr[-1]['vy'] - (BOUNCE_Y - ar.GRAV)) < 1e-4, 'vx %.3f vy %.3f' % (tr[-1]['vx'], tr[-1]['vy']))
    s, tr = hold_from(c)
    check('H: the link event once: ThrownF (0x7c), the victim Thrown (0x44; no escape: a max-rate masher stays in it)',
          len(s.links) == 1 and s.links[0][1][:3] == (0x271b, 0xb, 0x7c) and s.vics[1]['st'] == 0x44, str(s.links))
    check('H: the victim\'s rate 0 (held still)', s.floats.get(0x1000006, 1.0) == 0.0)
    tr = urun(s, HOLD_MAX - 1 - vi(s, 23))
    loops = sum(1 for k in range(1, len(tr)) if tr[k]['mot'] == 0x275 and tr[k]['mf'] < tr[k - 1]['mf'])
    check('H: no input, %d frames in the air: still the hold (0x15F, motion 0x275 looped %d times), the victim still '
          'Thrown, one link event (v27 - v28.2: for ever; v28.3 the forced release at hold frame %d: section Q)'
          % (vi(s, 23), loops, HOLD_MAX), all(r['st'] == 0x15f and r['mot'] == 0x275 for r in tr) and loops >= 4 and
          s.vics[1]['st'] == 0x44 and len(s.links) == 1 and vi(s, 23) == HOLD_MAX - 1)
    release_checks(c)
    # the landing: the finisher
    for name, fl in (('the stage', 0.0), ('a platform (30 up)', 30.0)):
        s, tr = hold_from(c, air_floor=fl, height=fl + 15.0)     # v28.4: a drop the hold's 50 frames reach (v28.3: 40)
        tr = urun(s, 200, until=lambda s, r: s.motion == 0x281)
        k = len(tr)
        tr += urun(s, 3)
        o = s.vics[1]
        check('H: a landing on %s: the finisher (0x281, VAR_21 1, the status kept, ground kinetics), the victim put on '
              'his floor %.0f ahead on its frame 2' % (name, BURY_X), s.G('global4') == 0x15f and vi(s, 21) == 1 and
              s.kin == 0xf and abs(o['x'] - (s.x + BURY_X)) < 1e-3 and abs(o['y'] - fl) < 1e-3,
              'victim at %.1f, %.1f (him %.1f, %.1f)' % (o['x'], o['y'], s.x, s.y))
        tr = urun(s, 60, until=lambda s, r: s.G('global4') != 0x15f)
        check('H: the finisher\'s end on %s: Wait' % name, s.G('global4') in (0x0, 0xa6) and
              any(o == 0x2711 for _t, o in s.catch))
    s, tr = hold_from(c, air_floor=0.0, height=15.0)     # v28.4: (v28.3: 30) under the 50 frames
    urun(s, 200, until=lambda s, r: s.motion == 0x281)
    urun(s, 4)
    s.sit, s.floor = 2, -1e9
    tr = urun(s, 60, until=lambda s, r: s.G('global4') != 0x15f)
    check('H: the ground goes mid-finisher (a platform\'s edge): the status kept, Fall at its end',
          all(r['st'] == 0x15f for r in tr[:-1]) and s.G('global4') == 0xe)
    # a catch on the ground
    s = ustart(c, vics={1: fighter(0.0, y=-500.0)})
    urun(s, 3)
    o = s.vics[1]
    o['x'], o['y'], o['st'] = s.x + 13.0, s.y, 0x3f
    s.flags.add(CAUGHT)
    tr = urun(s, 3)
    check('H: a catch on the ground (before the take-off): the hold, the bounce takes him up', s.G('global4') == 0x15f
          and s.sit == 2 and s.motion == 0x275)
    tr = urun(s, 100, until=lambda s, r: s.motion == 0x281)
    check('H: ... and the landing gives the finisher', s.motion == 0x281 and vi(s, 21) == 1)
    s = ustart(c, vics={1: fighter(0.0, y=-500.0)})
    urun(s, 3)
    o = s.vics[1]
    o['x'], o['y'], o['st'] = s.x + 13.0, s.y, 0x3f
    s.flags.add(CAUGHT)
    s.ustep()
    s.sit, s.vy = 0, 0.0
    tr = urun(s, 2, stick=(1.0, 0.0), pressed=(0,))
    check('H: v28 attack on the hold\'s first frame on the ground (not falling): no weak throw (the landing\'s '
          'finisher)', s.motion == 0x281 and vi(s, 21) == 1)
    # ends
    for name, st in (('his being hit (Damage 0x45)', 0x45), ('his KO (the blast zone: Dead 0xB1)', 0xb1)):
        s, tr = hold_from(c)
        urun(s, 10)
        n = len(s.catch)
        s.shift(st)
        check('H: %s mid-hold: the end lets the catch go (CatchModule 0x2711)' % name,
              any(o == 0x2711 for _t, o in s.catch[n:]), str(s.catch))
    s, tr = hold_from(c)
    urun(s, 10)
    s.vics[1]['st'] = 0xb1
    tr = urun(s, 2)
    check('H: the victim KO\'d (the blast zone): Fall', s.G('global4') == 0xe)
    s, tr = hold_from(c, lr=-1.0)
    check('H: facing left: the bounce to the left', abs(tr[-1]['vx'] + BOUNCE_X) < 1e-4)


# ---------------------------------------------------------------- H (v28): the early release
def _to_fall(s, **kw):
    """steps until his Y speed is under 0 (the bounce's peak passed); the records"""
    return urun(s, 60, until=lambda s, r: s.vy < 0.0, **kw)


def release_checks(c):
    """the user (v28): "make the input for the early up special release any attack button after falling": a fresh
    press (this frame's) of attack (0), special (1) or smash (4: A+B / the C-stick smash), once his Y speed is under 0"""
    # rising: every accepted button pressed every frame: nothing
    s, tr = hold_from(c)
    tr = urun(s, 60, until=lambda s, r: s.vy < 0.0 or s.motion != 0x275, pressed=(0, 1, 4), stick=(1.0, 0.0))
    rise = len(tr)
    check('H: v28 rising (the bounce, %d frames): attack / special / smash pressed on every frame (with forward too): '
          'no weak throw (still the hold, VAR_21 0)' % rise, rise >= 8 and s.motion == 0x275 and vi(s, 21) == 0 and
          all(r['mot'] == 0x275 for r in tr))
    for b, what in ((0, 'attack (A; the C-stick set to attack / smash: its 0x1)'), (1, 'special (B)'),
                    (4, 'smash (A+B smash; the C-stick smash\'s 0x20)')):
        for stick, sw in (((0.0, 0.0), 'neutral'), ((-1.0, 0.0), 'back'), ((0.0, 1.0), 'up')):
            s, tr = hold_from(c)
            _to_fall(s)
            n = s.vy
            urun(s, 2, pressed=(b,), stick=stick)
            check('H: v28 falling (Y speed %.2f): %s, the stick %s: the weak throw (0x291, VAR_21 2)' % (n, what, sw),
                  s.motion == 0x291 and vi(s, 21) == 2)
    for b, what in ((2, 'jump'), (3, 'shield'), (9, 'grab (Z)'), (10, 'the C-stick\'s own bit (0x40)')):
        s, tr = hold_from(c)
        _to_fall(s)
        tr = urun(s, 5, pressed=(b,))
        check('H: v28 falling: %s pressed: nothing (still the hold)' % what, all(r['mot'] == 0x275 for r in tr) and
              vi(s, 21) == 0)
    # the up + B held from the move's start through the fall: no fresh press
    s = ustart(c, air=True, height=300.0, floor=-1e9, vics={1: fighter(0.0, y=-500.0)})
    urun(s, GRAB_ON - AIR_START + 1, held={1}, stick=(0.0, 1.0))
    o = s.vics[1]
    o['x'], o['y'], o['sit'], o['st'] = s.x + 13.0 * s.lr, s.y - 2.0, 2, 0x3f
    s.flags.add(CAUGHT)
    s.caught_slot = 1
    urun(s, 2, held={1}, stick=(0.0, 1.0))
    _to_fall(s, held={1}, stick=(0.0, 1.0))
    tr = urun(s, 20, held={1}, stick=(0.0, 1.0))
    check('H: v28 the up + B that started the move held through the bounce and the fall: no weak throw (a fresh '
          'press only)', all(r['mot'] == 0x275 for r in tr) and vi(s, 21) == 0)
    # pressed while rising and held into the fall: nothing until pressed again
    s, tr = hold_from(c)
    urun(s, 2, pressed=(0,))
    _to_fall(s, held={0})
    tr = urun(s, 10, held={0})
    ok1 = all(r['mot'] == 0x275 for r in tr)
    urun(s, 2, pressed=(0,), held={0})
    check('H: v28 attack pressed while rising, held into the fall: nothing; pressed again: the weak throw',
          ok1 and s.motion == 0x291)
    # the rest as v27: his gravity / max fall x 0.5, the use given back once an airtime, Fall at its end
    s, tr = hold_from(c)
    _to_fall(s)
    tr = urun(s, 3, pressed=(0,))
    check('H: the weak throw in the air: his gravity and max fall x %.1f, the use given back (VAR_15 0)' % WEAK_G,
          s.motion == 0x291 and vi(s, 21) == 2 and abs(s.accel + ar.GRAV * WEAK_G) < 1e-6 and
          abs(s.maxf - ar.MAXF * WEAK_G) < 1e-6 and vi(s, 15) == 0 and not blocked(s))
    tr = urun(s, 60, until=lambda s, r: s.G('global4') != 0x15f)
    check('H: the weak throw\'s end: Fall (0xE)', s.G('global4') == 0xe)
    s.shift(0x154)
    tr = urun(s, GRAB_ON - AIR_START + 1)
    o = s.vics[1]
    o['x'], o['y'], o['st'] = s.x + 13.0 * s.lr, s.y - 2.0, 0x3f
    s.flags.add(CAUGHT)
    urun(s, 2)
    _to_fall(s)
    urun(s, 2, pressed=(1,))
    check('H: the second up special in that airtime, a catch, the weak throw again: no use given back (once an '
          'airtime: VAR_17)', s.motion == 0x291 and vi(s, 15) == 1 and blocked(s), 'VAR_15 %d VAR_17 %d' %
          (vi(s, 15), vi(s, 17)))
    # a landing in the weak throw: it plays out (no landing lag)
    s, tr = hold_from(c, air_floor=0.0, height=12.0)
    _to_fall(s)
    urun(s, 2, pressed=(0,))
    s.floor = s.y - 15.0                         # v28.3: the higher lunge: the floor 15 under the throw's start
    tr = urun(s, 80, until=lambda s, r: s.G('global4') != 0x15f)
    check('H: v28 a landing in the weak throw: it plays out (the status kept, ground kinetics), Wait at its end; no '
          'landing lag (0x19)', s.G('global4') in (0x0, 0xa6) and 0x19 not in s.status_log and
          any(r['sit'] == 0 for r in tr))


# ---------------------------------------------------------------- D (v28.3): the lunge's reach x 1.4 (v28: x 1.2)
def leap_path(c, stick, height=0.0, box_mf=GRAB_OFF - 1, lr=1.0):
    """a whiffed leap from the ground (floor 0); the stick held until the take-off, then let go (no air drift):
    {take-off x, x / y at the box's last frame, the peak (x, y, frames after the take-off), the landing x / frame,
    the take-off frame's own travel's angle (degrees), the take-off speed's direction, the records from the take-off}"""
    s = ustart(c, lr=lr)
    out = []
    while len(out) < 200 and s.G('global4') == 0x162:
        r = s.ustep(stick=stick if not any(q['sit'] == 2 for q in out) else (0.0, 0.0))
        out.append(r)
    k = next(i for i, r in enumerate(out) if r['sit'] == 2)
    x0 = out[k - 1]['x'] if k else 0.0
    y0 = out[k - 1]['y'] if k else 0.0
    box = next(r for r in out if r['mot'] == 0x279 and abs(r['mf'] - box_mf) < 1e-6)
    pk = max(range(len(out)), key=lambda i: out[i]['y'])
    land = len(out) - 1
    trav = math.degrees(math.atan2(out[k]['y'] - y0, (out[k]['x'] - x0) * lr))
    vdir = math.degrees(math.atan2(out[k]['vy'] - out[k]['acc'], out[k]['vx'] * lr))
    return dict(x0=x0, box=(box['x'] - x0) * lr, box_y=box['y'] - y0, peak=(out[pk]['x'] - x0) * lr,
                peak_y=out[pk]['y'] - y0, peak_f=pk - k + 1, land=(out[land]['x'] - x0) * lr, land_f=land - k + 1,
                st=s.G('global4'), trav=trav, vdir=vdir, recs=out[k:], dur=int(round(box_mf - TAKEOFF + 1)))


ANGLES = ((60, (0.0, 1.0), 'high (up)'), (45, (0.0, 0.0), 'mid (neutral / forward / back)'), (32, (0.0, -1.0),
                                                                                           'low (down)'))


def reach_checks(c, old=None):
    if not old:
        print('   (D needs --v282)')
        return
    keep = sp.MSC
    rows = []
    for ang, st, name in ANGLES:
        sp.MSC = old[0]
        a = leap_path(old[1], st, box_mf=TAKEOFF + OLD_LUNGE_N - 1)
        sp.MSC = keep
        b = leap_path(c, st)
        rows.append((ang, name, a, b))
        check('D: v28.3 %s: the lunge (the take-off to the arms closing, the box\'s end) %d -> %d frames (x %.3f: 1.4 '
              '+- 3 %%), the distance at its end %.2f -> %.2f (x %.3f: 1.4 +- 3 %%)'
              % (name, a['dur'], b['dur'], b['dur'] / float(a['dur']), a['box'], b['box'], b['box'] / a['box']),
              abs(b['dur'] / float(a['dur']) - 1.4) <= 0.042 and abs(b['box'] / a['box'] - 1.4) <= 0.042 and
              b['dur'] == LUNGE_N and abs(a['box'] - OLD_BOX[ang]) < 0.01)
        check('D: v28.3 %s: the path\'s angle (the take-off frame\'s travel) %.2f degrees, target %d (+- 1.5; v28.2 '
              '%.2f; the take-off speed\'s direction %.2f, v28.2 %.2f)' % (name, b['trav'], ang, a['trav'], b['vdir'],
                                                                           a['vdir']),
              abs(b['trav'] - ang) <= 1.5)
        check('D: v28.3 %s: the peak at the lunge\'s end (reached %d frames after the take-off, the last frame level: '
              'Y speed 0; v28.2 %d), %.1f up' % (name, b['peak_f'], a['peak_f'], b['peak_y']),
              b['peak_f'] in (LUNGE_N - 1, LUNGE_N) and abs(b['peak_y'] - b['box_y']) < 1e-6)
    print('   the leap (from the ground, the stick let go after the take-off; units from the take-off point):')
    print('   %-30s %-13s %-13s %-15s %-15s %-17s %-17s' % ('angle', 'path angle', 'lunge frames', 'box end X',
                                                         'peak X', 'peak height', 'landing X (frame)'))
    for ang, name, a, b in rows:
        print('   %-30s %5.1f -> %4.1f  %2d -> %2d       %5.1f -> %5.1f  %5.1f -> %5.1f  %4.1f -> %4.1f (f%d)  '
              '%5.1f -> %5.1f (%d -> %d)' % (name, a['trav'], b['trav'], a['dur'], b['dur'], a['box'], b['box'],
                                             a['peak'], b['peak'], a['peak_y'], b['peak_y'], b['peak_f'], a['land'],
                                             b['land'], a['land_f'], b['land_f']))
    return rows


# ---------------------------------------------------------------- Q (v28.3): no drift in the lunge, the forced release
DRIFT = (('left', (-1.0, 0.0), 0xFE), ('right', (1.0, 0.0), 0xFE), ('up', (0.0, 1.0), 0xFE),
         ('down', (0.0, -1.0), 0xFE), ('down, flicked (the fast fall\'s input)', (0.0, -1.0), 1))


def lunge_run(c, take, during, flick=0xFE, n=45, lr=1.0):
    """a leap from the ground with the air control modelled (Sim.full: energy 2 drifts by the stick when it is on): the
    stick `take` until the take-off (it picks the angle), then `during` (and `flick`); the records, each with energy
    2's state and the fast fall's flag"""
    s = ustart(c, lr=lr)
    s.full = True
    out = []
    while len(out) < n and s.G('global4') == 0x162:
        took = any(q['sit'] == 2 for q in out)
        r = s.ustep(stick=during if took else take, flick=flick if took else 0xFE)
        r['e2on'], r['ff'] = s.e2_on, 0x21000001 in s.flags
        out.append(r)
    k = next(i for i, r in enumerate(out) if r['sit'] == 2)
    return s, out, k


def lunge_checks(c, old=None):
    for ang, take, name in ANGLES:
        for lr in (1.0, -1.0):
            s0, base, k = lunge_run(c, take, (0.0, 0.0), lr=lr)
            ho = k + LUNGE_N                         # the hand-over's record (motion GRAB_OFF)
            for dname, st, fl in DRIFT:
                s, tr, k2 = lunge_run(c, take, st, flick=fl, lr=lr)
                d = max(max(abs(tr[i]['x'] - base[i]['x']), abs(tr[i]['y'] - base[i]['y']),
                            abs(tr[i]['vx'] - base[i]['vx']), abs(tr[i]['vy'] - base[i]['vy'])) for i in range(k, ho))
                check('Q: v28.3 %s, facing %s, the stick held %s through the lunge (the take-off to motion %d): his X / '
                      'Y and speeds as with it let go (largest difference %.1e), no air control (energy 2 off), no '
                      'fast fall, the angle kept (%d)' % (name, 'right' if lr > 0 else 'left', dname, GRAB_OFF - 1, d,
                                                         vi(s, 7)),
                      k2 == k and d < 1e-6 and not any(tr[i]['e2on'] or tr[i]['ff'] for i in range(k, ho)) and
                      vi(s, 7) == ang and tr[ho]['mf'] == GRAB_OFF)
            for dname, st in (('forward', (lr, 0.0)), ('back', (-lr, 0.0))):
                s, tr, k2 = lunge_run(c, take, st, lr=lr)
                diff = [(tr[i]['x'] - base[i]['x']) * lr for i in range(ho, min(len(tr), len(base), ho + 12))]
                sgn = 1.0 if dname == 'forward' else -1.0
                check('Q: v28.3 %s, facing %s: drift back after the lunge: the stick held %s: energy 2 on from the '
                      'hand-over (motion %d), his X %.2f %s of the let-go path 10 frames later' %
                      (name, 'right' if lr > 0 else 'left', dname, GRAB_OFF, abs(diff[10]),
                       'ahead' if sgn > 0 else 'behind'),
                      tr[ho]['e2on'] and not tr[ho - 1]['e2on'] and abs(diff[0]) < 1e-6 and diff[10] * sgn > 0.3 and
                      all(x * sgn >= -1e-9 for x in diff))
    s0 = USim(sp.MSC, c)
    msc = [s0.vm.call(s0.fn[f], []) for f in ('gm_uh_takeoff', 'gm_uh_grab_on', 'gm_uh_grab_off', 'gm_uh_lunge_n',
                                              'gm_uh_hold_max')]
    msc[:3] = [i2f(x) if isinstance(x, int) and x > 1000 else x for x in msc[:3]]
    import gigamac_up_special as U
    check('Q: v28.3 the MSC\'s lunge (gm_uh_takeoff %s - gm_uh_grab_off %s: gm_uh_lunge_n %s) and grab box (%s - %s) '
          'match the game script\'s (GRAB_ON %d - GRAB_OFF %d: motion frames %d - %d; LUNGE_N %d)'
          % (msc[0], msc[2], msc[3], msc[1], msc[2], U.GRAB_ON, U.GRAB_OFF, U.GRAB_ON, U.GRAB_OFF - 1, U.LUNGE_N),
          float(msc[2]) - float(msc[0]) == msc[3] == U.LUNGE_N == LUNGE_N and float(msc[1]) == U.GRAB_ON == GRAB_ON
          and float(msc[2]) == U.GRAB_OFF == GRAB_OFF and msc[4] == HOLD_MAX)
    if old:
        keep = sp.MSC
        sp.MSC = old[0]
        o = USim(old[0], old[1])
        oo = [o.vm.call(o.fn[f], []) for f in ('gm_uh_takeoff', 'gm_uh_grab_off')]
        sp.MSC = keep
        oo = [i2f(x) if isinstance(x, int) and x > 1000 else x for x in oo]
        check('Q: v28.2\'s lunge (its MSC: the take-off %s to the box\'s end %s): %d frames' % (oo[0], oo[1],
                                                                                              OLD_LUNGE_N),
              float(oo[1]) - float(oo[0]) == OLD_LUNGE_N)
    # the forced release
    for lr in (1.0, -1.0):
        s, tr = hold_from(c, lr=lr)
        rel = None
        for _ in range(200):
            t = vi(s, 23)
            r = s.ustep()
            if s.motion == 0x291:
                rel = (t + 1, r)
                break
        s2, tr2 = hold_from(c, lr=lr)
        _to_fall(s2)
        urun(s2, 1, pressed=(0,))
        pressed_mf = s2.mframe
        same = rel and (s.motion, vi(s, 21), round(s.accel, 6), round(s.maxf, 6), vi(s, 15), s.vics[1]['st']) == \
            (s2.motion, vi(s2, 21), round(s2.accel, 6), round(s2.maxf, 6), vi(s2, 15), s2.vics[1]['st'])
        # the weak throw played out both ways: the same MSC calls (the throw itself is 0x291's game script: one script)
        n1, n2 = len(s.atk), len(s2.atk)
        f1, f2 = len(s.fx), len(s2.fx)
        urun(s, 60, until=lambda s, r: s.G('global4') != 0x15f)
        urun(s2, 60, until=lambda s, r: s.G('global4') != 0x15f)
        calls = ([a for _t, a in s.atk[n1:]], [a for _t, a in s.fx[f1:]] if s.fx and isinstance(s.fx[0], tuple) else
                 None) == ([a for _t, a in s2.atk[n2:]], [a for _t, a in s2.fx[f2:]] if s2.fx and isinstance(s2.fx[0],
                                                                                                           tuple) else
                           None)
        check('Q: v28.3 facing %s: a hold that never presses and never lands (300 up): the weak forward throw (0x291, '
              'VAR_21 2) on hold frame %s (gm_uh_hold_max %d), as a pressed release\'s (the motion from frame %s, his '
              'gravity x %.1f, the use given back, the victim thrown by 0x291\'s game script: the same knockback; the '
              'MSC\'s calls through the throw the same), Fall at its end' %
              ('right' if lr > 0 else 'left', rel and rel[0], HOLD_MAX, pressed_mf, WEAK_G),
              rel is not None and rel[0] == HOLD_MAX and same and calls and s.G('global4') == 0xe and
              s2.G('global4') == 0xe)
    # a landing first: the finisher (as before): the longest hold before a landing, by the drop under the catch
    rows = []
    for h in (0.0, 10.0, 15.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0, 130.0, 200.0):  # v28.4
        s, tr = hold_from(c, air_floor=0.0, height=h)
        y0, n = s.y, 0
        while n < 200 and s.motion == 0x275:
            t = vi(s, 23)
            s.ustep()
            n += 1
        rows.append((h, y0, t + 1, s.motion))
    fin = [r for r in rows if r[3] == 0x281]
    rel = [r for r in rows if r[3] == 0x291]
    check('Q: v28.3 a landing by hold frame %d (v28.4: a landing on that frame too): the finisher (0x281) as before; the hold\'s length by the drop under '
          'the catch: %s' % (HOLD_MAX, ', '.join('%.0f up: %s %d' % (y0, 'finisher' if m == 0x281 else 'released', t)
                                                for _h, y0, t, m in rows)),
          fin and rel and all(t <= HOLD_MAX for _h, _y, t, _m in fin) and all(t == HOLD_MAX for _h, _y, t, _m in rel)
          and max(r[1] for r in fin) < min(r[1] for r in rel))
    return rows


# ---------------------------------------------------------------- G (v28): the whiff's landing lag
def lag_count(s, n=80):
    """steps from now (the landing frame's next): (LandingFallSpecial's frames before the one that ends it, the
    status after them)"""
    k = 0
    for _ in range(n):
        s.ustep()
        if s.G('global4') != 0x19:
            break
        k += 1
    return k, s.G('global4')


def landing_checks(c):
    cases = []
    s = ustart(c)
    urun(s, 200, until=lambda s, r: s.G('global4') != 0x162)
    cases.append(('the stage, a neutral leap (after the peak)', s))
    s = ustart(c)
    urun(s, 200, stick=(0.0, -1.0), until=lambda s, r: s.G('global4') != 0x162)
    cases.append(('the stage, the low leap', s))
    # a platform 15 up: through it while rising, on it once he falls
    s = ustart(c)
    for _ in range(200):
        if s.y > 15.0 and s.sit == 2:
            s.floor = 15.0
        s.ustep()
        if s.G('global4') != 0x162:
            break
    cases.append(('a platform 15 up (through it rising, on it falling)', s))
    # before the peak: a platform he meets while still rising can't be landed on; the earliest: the first falling frame
    s = ustart(c)
    urun(s, 200, until=lambda s, r: r['sit'] == 2 and s.vy <= 0.0)
    s.floor = s.y + s.vy - 0.01
    urun(s, 5, until=lambda s, r: s.G('global4') != 0x162)
    cases.append(('the first frame he falls (a platform right under him: the earliest landing)', s))
    s = ustart(c, air=True, height=20.0, floor=0.0)
    urun(s, 200, until=lambda s, r: s.G('global4') != 0x162)
    cases.append(('the air version (20 up), the stage', s))
    for name, s in cases:
        st0 = s.G('global4')
        lag = s.floats.get(0x0, None)
        k, after = lag_count(s)
        check('G: v28 a whiffed leap lands, %s: LandingFallSpecial (0x19; the game\'s special landing, work float 0 = %d: '
              'its motion 0x2D (30 frames, end 29) at 29 / 30), %d frames of it, Wait on its frame %d (actionable)'
              % (name, LAND_LAG, k, k + 1), st0 == 0x19 and lag == float(LAND_LAG) and k == LAND_LAG and
              after in (0x0, 0xa6), 'status 0x%X, work float 0 %s, %d frames, then 0x%X' % (st0, lag, k, after))
    # the first frame after the take-off: rising (3.1+ up a frame at every angle): no landing there
    s = ustart(c)
    tr = urun(s, TAKEOFF + 1)
    vy = min(lunge_v(a)[1] - lunge_v(a)[2] for a in (32, 45, 60))
    check('G: the frame after the take-off he rises (at least %.2f a frame, the low leap\'s): a floor at his take-off '
          'height can\'t be landed on there; the earliest landing is the first falling frame (above)' % vy,
          tr[-1]['sit'] == 2 and tr[-1]['vy'] > 2.5)
    # the hand-over to Fall in the air
    s = ustart(c, air=True, height=300.0, floor=-1e9)
    tr = urun(s, 200, until=lambda s, r: s.G('global4') != 0x162)
    k = next(i for i, r in enumerate(tr) if r['vy'] > 1.0)
    check('G: no landing: the move hands over to Fall (0xE) %d frames after the take-off (motion frame %d -> its end %d); '
          'a landing from that Fall is a normal one' % (len(tr) - 1 - k, TAKEOFF, LEN[0x279] - 1),
          s.G('global4') == 0xe and len(tr) - 1 - k == LEN[0x279] - 1 - TAKEOFF)
    # held: the finisher, not the lag
    s, tr = hold_from(c, air_floor=0.0, height=15.0)     # v28.4: (v28.3: 30) under the 50 frames
    tr = urun(s, 200, until=lambda s, r: s.motion == 0x281)
    check('G: v28 a landing with a fighter held: the finisher (0x15F kept, motion 0x281), not the landing lag',
          s.G('global4') == 0x15f and s.motion == 0x281 and 0x19 not in s.status_log)
    # the squat's landing (no take-off yet): the move goes on (L)


# ---------------------------------------------------------------- F (v28): the finisher's end lag
def finisher_checks(c):
    import gigamac_up_special as U
    s0 = USim(sp.MSC, c)
    msc = (s0.vm.call(s0.fn['gm_uh_launch_last'], []), s0.vm.call(s0.fn['gm_uh_end_lag'], []))
    check('F: the MSC\'s launch box end (gm_uh_launch_last %d) is the game script\'s (LAUNCH_ON %d - LAUNCH_OFF %d: '
          'motion frames %d - %d); end lag %d' % (msc[0], U.LAUNCH_ON, U.LAUNCH_OFF, U.LAUNCH_ON - 1, U.LAUNCH_OFF - 2,
                                                  msc[1]),
          msc == (U.LAUNCH_OFF - 2, END_LAG) and LAUNCH_LAST == U.LAUNCH_OFF - 2)
    for name, fl, lr in (('the stage', 0.0, 1.0), ('a platform 30 up', 30.0, 1.0), ('facing left', 0.0, -1.0)):
        s, tr = hold_from(c, air_floor=fl, height=fl + 15.0, lr=lr)
        urun(s, 200, until=lambda s, r: s.motion == 0x281)
        rows = []
        for _ in range(60):
            r = s.ustep()
            rows.append((r['mf'], s.G('global4')))
            if s.G('global4') != 0x15f:
                break
        act = rows[-1][0]
        check('F: v28 %s: the finisher\'s status ends on its motion frame %d (Wait), %d frames after the launch\'s last '
              '(%d): end lag %d, actionable on the %dth frame after it' % (name, act, act - LAUNCH_LAST, LAUNCH_LAST,
                                                                          act - LAUNCH_LAST - 1, act - LAUNCH_LAST),
              act == LAUNCH_LAST + END_LAG + 1 and rows[-1][1] in (0x0, 0xa6) and
              all(st == 0x15f for _m, st in rows[:-1]), str(rows[-3:]))
    print('   the finisher (motion 0x281, LandingAirLw; finisher frame n shows motion frame n - 1): landing = frame 1 '
          '(motion 0), release (Throw_Applier) motion %d, the victim put %d ahead motion %d, bury motion %d - %d, '
          'launch motion %d - %d, end lag motion %d - %d, actionable (Wait) motion %d' % (
              U.RELEASE_AT - 1, BURY_X, 2, U.BURY_ON - 1, U.BURY_OFF - 2, U.LAUNCH_ON - 1, U.LAUNCH_OFF - 2,
              LAUNCH_LAST + 1, LAUNCH_LAST + END_LAG, LAUNCH_LAST + END_LAG + 1))


# ---------------------------------------------------------------- A (v28.2): the finisher's bury and launch, hit by hit
# The game's hit rules for the finisher (the game script's: tools/gigamac_up_special.py finisher_game; motion frame m =
# ACMD frame m + 1): the release (Throw_Applier, motion RELEASE_AT - 1: 4 %, 0 knockback, NoReaction: the victim free at
# once, no hitstun) where ThrowN is (BURY_POINT: 14 ahead on his floor); the bury boxes (Part 0) on motion BURY_ON - 1 to
# BURY_OFF - 2: a grounded victim is buried (Element 0xB: 0xC2 / 0xC3, bury time 10 + 15 x 3 + 1.5 x KB + 0.5 x its %
# after the hit, KB 30: fighter_param_common 366 - 377, 1 a frame and 8 an input off it; at 0 the escape jump, 1.2 a frame
# up, actionable from its frame 12), an airborne one spiked (270 degrees, KB 30: 0.9 a frame down, 12 frames of hitstun
# after the hitlag); the launch boxes (Part 1: tools/gigamac_up_special.py launch_boxes) on motion LAUNCH_ON - 1 to
# LAUNCH_OFF - 2 (a buried victim launched: KB over 70). Hitlag floor((damage x 0.3846 + 5) x 1.5) on both (10 for the
# bury, 12 for the launch): his motion frozen, his MSC still run (MAIN_IN_HITLAG), the hit's own reaction after it. A
# victim's body: its feet to BODY_H over them, radius HURT_R; buried: sunk to BURY_OUT over the floor (a small fighter:
# the worst case). The victim moves after his MSC each frame (its writes first, then its own speed and gravity: the
# order that leaves a written fighter a frame's fall under the point), then the boxes are tested. Its choices once free
# (its inputs on): 'jump' (2.4 up at once, again after any stun), 'dodge' (an air dodge: intangible from its frame 3 for
# 24 frames, cancelled by a landing), 'mash' (MASH inputs a frame in the bury), 'none'
BODY_H, HURT_R, BURY_OUT, MASH, SDI_D, SDI_EVERY, ASDI = {LIGHT: 8.0, HEAVY: 16.0}, 2.5, 4.0, 1.5, 2.0, 4, 1.3


class FSim(USim):
    def __init__(self, path, cpath, floor=0.0):
        USim.__init__(self, path, cpath, floor=floor)
        self.stage = []                  # floor segments (x0, y0, x1, y1) for the line test and the victim
        self.fin = None                  # the finisher's record: hits by part, frames
        self.boxes_seen = True           # (the shockwave's hit model off)
        self.stage_rel = [(-1e4, 0.0, 1e4, 0.0)]   # the floors from his landing x, facing right (set at the finisher)
        self.new_boxes = True

    def floor_at(self, x, y, up=0.5, down=1e9):
        best = None
        for x0, y0, x1, y1 in self.stage:
            if min(x0, x1) <= x <= max(x0, x1):
                h = y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 != x0 else y0
                if y - down <= h <= y + up and (best is None or h > best):
                    best = h
        return best

    def sys(self, sid, a):
        if sid == 0x16 and len(a) == 3 and a[0] == 0:
            v, i = i2f(a[1]), a[2]
            if 0x0f0003d0 <= i <= 0x0f0003d4:          # the line test (floors): exe_v46v_line
                self.floats[i] = v
                if i == 0x0f0003d4:
                    x0, y0, x1, y1 = (self.floats.get(0x0f0003d0 + k, 0.0) for k in range(4))
                    h = self.floor_at(x0, y0, 0.0, y0 - y1)
                    for k in range(4, 9):
                        self.floats[0x0f0003d0 + k] = 0.0
                    if h is not None:
                        self.floats.update({0x0f0003d4: 1.0, 0x0f0003d6: x0, 0x0f0003d7: h, 0x0f0003d8: 1.0})
                return 0
            if 0x0f000100 <= i < 0x0f000200:
                s, q = divmod(i - 0x0f000100, 0x20)
                o = self.vics.get(s - 3)
                if o is not None and q == 0x15:
                    o['inoff'] = v > 0.5
                    o.setdefault('inoff_log', []).append((len(self.trace), v))
                    return 0
                if o is not None and q == 0x16:
                    o['sit'] = 0 if v < 0.5 else 2
                    return 0
            if 0x0f0000a0 <= i < 0x0f000100 and (i - 0x0f0000a0) % 8 == 6:
                o = self.vics.get((i - 0x0f0000a0) // 8 - 3)
                if o is not None:
                    o['gcol'] = int(v)
                    return 0
        return USim.sys(self, sid, a)

    def body(self, o):
        h = BODY_H[o['g']]
        if o['st'] in (0xc2, 0xc3):
            top = o['bfloor'] + BURY_OUT
            return o['x'], top - h, top
        return o['x'], o['y'], o['y'] + h

    def touch(self, o, z, y, r):
        bx, by = self.x + self.lr * z, self.y + y
        x, lo, hi = self.body(o)
        py = min(max(by, lo), hi)
        return math.hypot(bx - x, by - py) <= r + HURT_R

    def act(self, o):
        """the victim's own choice, when it is free (its inputs on, no hitstun / hitlag, not buried / held)"""
        if o.get('inoff') or o['stop'] > 0 or o['stun'] > 0 or o['st'] in (0x44, 0xc2, 0xc3, 0x47):
            return
        if o['st'] == 0xc4 and o['esc'] < 12:
            return
        k = o.get('plan')
        if k == 'jump' and o.get('jumps', 0) < 2:
            o['vy'], o['sit'], o['st'] = 2.4, 2, 0xb
            o['jumps'] = o.get('jumps', 0) + 1
        elif k == 'dodge' and not o.get('dodged') and o['sit'] == 2:
            o['dodged'], o['dodge_t'], o['st'] = True, 0, 0x22

    def world(self, rec):
        if self.fin is None:
            if self.motion == 0x281:
                self.fin = {'parts': {}, 'start': len(self.trace)}
                lr, x0 = self.lr, self.x
                self.stage = [(x0 + lr * a, b, x0 + lr * cc, d) for a, b, cc, d in self.stage_rel]
            else:
                return USim.world(self, rec)
        f, hl = self.fin, rec.get('hitlag', False)
        mf = rec['mf'] if self.motion == 0x281 else 99.0
        for o in self.vics.values():
            o.setdefault('stop', 0)
            if o['st'] == 0x44 and self.motion == 0x281 and not hl and mf >= U.RELEASE_AT - 1:
                o['st'], o['sit'], o['vx'], o['vy'], o['stun'] = 0x46, 2, 0.0, 0.0, 0.0     # the release: free at once
                o['x'], o['y'] = self.x + self.lr * U.BURY_POINT[2], self.y + U.BURY_POINT[1]
                f['release'] = len(self.trace)
                continue
            if o['st'] in (0x44, 0xb1, 0xb2):
                continue
            if o['stop'] > 0:
                o['stop'] -= 1
                if o.get('plan') == 'sdi' and not o.get('inoff') and o.get('sdi_ok'):
                    k = 1.0 if o['x'] >= self.x else -1.0
                    if o['stop'] % SDI_EVERY == 0 or o['stop'] == 0:
                        d = SDI_D if o['stop'] else ASDI
                        if o['st'] in (0xc2, 0xc3) or o['sit'] == 0:
                            o['x'] += k * d
                        else:
                            o['x'] += k * d * 0.7071
                            o['y'] -= d * 0.7071
                if o['stop'] == 0 and o.get('pend'):
                    p = o.pop('pend')
                    o.update(p)
                continue
            self.act(o)
            if o['st'] in (0xc2, 0xc3):                 # buried: the count (1 a frame, 8 an input)
                o['st'] = 0xc3
                o['bury'] -= 1.0 + (8.0 * MASH if o.get('plan') == 'mash' and not o.get('inoff') else 0.0)
                if o['bury'] <= 0:
                    o['st'], o['sit'], o['vy'], o['esc'], o['y'] = 0xc4, 2, 1.2, 0, o['bfloor']
                    f['escaped'] = len(self.trace)
                continue
            if o['st'] == 0xc4:
                o['esc'] += 1
            if o['st'] == 0x22:
                o['dodge_t'] += 1
                o['intan'] = 3 <= o['dodge_t'] < 27
                if o['dodge_t'] >= 27:
                    o['st'], o['intan'] = 0xe, False
            prev = o['y']
            o['x'] += o['vx']
            o['y'] += o['vy']
            if o['sit'] == 2:
                o['vy'] = max(o['vy'] - o['g'], -2.0)
                h = self.floor_at(o['x'], prev, 0.5, prev - o['y'] + 0.5) if o.get('gcol', 5) != 0 else None
                if h is not None and o['y'] <= h:
                    o['y'], o['vy'], o['vx'], o['sit'] = h, 0.0, 0.0, 0
                    if o['st'] == 0x22:
                        o['st'], o['intan'] = 0x0, False
                    if o['st'] in (0xb, 0xe, 0xc4):
                        o['st'] = 0x0
            elif self.floor_at(o['x'], o['y'], 0.5, 0.5) is None and o.get('gcol', 5) != 0:
                o['sit'] = 2                            # walked / placed off its floor
            if o['stun'] > 0:
                o['stun'] -= 1.0
                if o['stun'] <= 0:
                    o['stun'] = 0.0
                    if o['st'] == 0x46:
                        o['st'] = 0xe if o['sit'] == 2 else 0x0
        if self.motion != 0x281 or hl:
            return
        for part, lo, hi, h in ((0, U.BURY_ON - 1, U.BURY_OFF - 2, U.BURY), (1, U.LAUNCH_ON - 1, U.LAUNCH_OFF - 2,
                                                                             U.LAUNCH)):
            if not lo <= mf <= hi:
                continue
            boxes = [(U.HIT_Y, z, U.HIT_R) for z in U.HIT_Z] if part == 0 else \
                [(y, z, r) for _i, y, z, r in (U.launch_boxes() if self.new_boxes else
                                               [(i, U.HIT_Y, z, U.HIT_R) for i, z in enumerate(U.HIT_Z)])]
            for sl, o in self.vics.items():
                if (sl, part) in f['parts'] or o['st'] in (0x44, 0xb1, 0xb2) or o.get('intan'):
                    continue
                if not any(self.touch(o, z, y, r) for y, z, r in boxes):
                    continue
                d = h['Damage']
                p0 = o.get('dmg', 0.0)
                o['dmg'] = p0 + d
                stop = hitlag(d, h['Hitlag'])
                f['parts'][(sl, part)] = (len(self.trace), mf, o['st'], o['sit'], round(o['x'] - self.x, 2),
                                          round(o['y'] - self.y, 2))
                self.stop = max(self.stop, stop)
                o['stop'], o['sdi_ok'] = stop, part == 0
                if part == 0 and o['sit'] == 0:
                    o['st'], o['bfloor'] = 0xc2, o['y']
                    o['bury'] = int(10 + 15 * 3 + 1.5 * h['BKB'] + 0.5 * o['dmg'])
                    o['vx'] = o['vy'] = 0.0
                elif part == 0:
                    o['pend'] = dict(vx=0.0, vy=-0.03 * h['BKB'], st=0x46, stun=h['BKB'] * 0.4)
                    o['st'] = 0x46
                else:
                    kb = knockback_v(p0, d, h['KBG'], h['BKB'])
                    a = math.radians(45.0)
                    o['pend'] = dict(vx=self.lr * 0.03 * kb * math.cos(a), vy=0.03 * kb * math.sin(a), st=0x47,
                                     stun=kb * 0.4, sit=2)
                    o['st'], o['kb'] = 0x47, kb


def knockback_v(p0, d, kbg, bkb):
    return _kb(p0, d, kbg, bkb, 100.0)


import gigamac_up_special as U  # noqa: E402

STAGES = {                       # name: (his landing floor height, segments relative to his landing x (facing right))
    'the stage': (0.0, [(-80.0, 0.0, 80.0, 0.0)]),
    'a platform (its middle, 27 up)': (27.0, [(-80.0, 0.0, 80.0, 0.0), (-15.0, 27.0, 15.0, 27.0)]),
    'a platform\'s end (8 ahead)': (27.0, [(-80.0, 0.0, 80.0, 0.0), (-22.0, 27.0, 8.0, 27.0)]),
    'the ledge (6 ahead)': (0.0, [(-80.0, 0.0, 6.0, 0.0)]),
    'a slope down (0.25)': (0.0, [(-80.0, 0.0, 0.0, 0.0), (0.0, 0.0, 60.0, -15.0)]),
}


def fin_case(path, c, stage, lr=1.0, g=LIGHT, pct=0.0, plan='none', new_boxes=True):
    """a held landing on stage, the finisher played hit by hit: (sim, rows (motion frame, hitlag, victim status, its
    offset ahead / up from him))"""
    fl, segs = STAGES[stage]
    f, tr = hold_from(c, air_floor=fl, height=fl + 15.0, lr=lr, cls=FSim, path=path)
    f.stage_rel, f.new_boxes = segs, new_boxes
    o = f.vics[1]
    o.update(g=g, dmg=pct, plan=plan, stop=0, gcol=5)
    urun(f, 200, until=lambda q, r: q.motion == 0x281)
    rows = []
    for _ in range(80):
        r = f.ustep()
        rows.append((r['mf'], r.get('hitlag', False), o['st'], round(lr * (o['x'] - f.x), 2), round(o['y'] - f.y, 2)))
        if f.G('global4') != 0x15f:
            break
    return f, rows


def fin_hits(f):
    return (1, 0) in f.fin['parts'], (1, 1) in f.fin['parts']


def finisher_hit_checks(c, old=None):
    """v28.2: the launch connects every time (stage, platform, its end, the ledge, a slope; both facings; light and
    heavy; 0 - 150 %; the victim's own choices); v28.1 (old: its mscsb and .c) reproduced missing"""
    cases = [(st, lr, g, pct, plan) for st in STAGES for lr in (1.0, -1.0) for g in (LIGHT, HEAVY)
             for pct in (0.0, 150.0) for plan in ('none', 'jump', 'dodge', 'mash', 'sdi')]
    if old:
        miss = {}
        for st, lr, g, pct, plan in cases:
            f, rows = fin_case(old[0], old[1], st, lr, g, pct, plan, new_boxes=False)
            b, l = fin_hits(f)
            if not l:
                miss.setdefault(st, []).append('%s %s %s %d%% %s' % ('R' if lr > 0 else 'L',
                                                                    'light' if g == LIGHT else 'heavy', plan, pct,
                                                                    'bury hit' if b else 'bury missed'))
        n = sum(len(v) for v in miss.values())
        check('A: v28.1 reproduced: the launch misses in %d of %d cases under the game\'s hit rules' % (n, len(cases)),
              n > 0)
        for st in STAGES:
            print('   v28.1 %-32s misses %2d / %d%s' % (st, len(miss.get(st, [])), len(cases) // len(STAGES),
                                                      (': ' + '; '.join(miss[st][:4])) if st in miss else ''))
    bad, lines = [], []
    for st, lr, g, pct, plan in cases:
        f, rows = fin_case(sp.MSC, c, st, lr, g, pct, plan)
        b, l = fin_hits(f)
        o = f.vics[1]
        rel = o.get('inoff_log', [])
        if not (l and o.get('inoff') is False and o.get('kb')):
            bad.append((st, lr, g, pct, plan, b, l, rows[-30:]))
        if plan == 'none' and pct == 0.0 and g == LIGHT:
            lines.append('   v28.2 %-32s %s: bury %s at motion %s (victim %s), launch at motion %s (victim at %s ahead, '
                         '%s up), KB %.1f; inputs off %d frames' % (
                             st, 'R' if lr > 0 else 'L', 'buried' if f.fin['parts'][(1, 0)][2] in (0xc2, 0xc3) or
                             f.fin['parts'][(1, 0)][3] == 0 else 'spiked', f.fin['parts'][(1, 0)][1],
                             'grounded' if f.fin['parts'][(1, 0)][3] == 0 else 'airborne',
                             f.fin['parts'][(1, 1)][1], round(lr * f.fin['parts'][(1, 1)][4], 2),
                             f.fin['parts'][(1, 1)][5], o['kb'], rel[-1][0] - rel[0][0] if len(rel) > 1 else -1))
    for ln in lines:
        print(ln)
    check('A: v28.2 the launch connects in all %d cases (5 floors x both facings x light / heavy x 0 / 150 %% x the '
          'victim doing nothing / jumping / air dodging / mashing / SDI-ing): its inputs off from the finisher\'s start to after '
          'the launch, back on after' % len(cases), not bad, str(bad[:2]))
    # the bury on a floor; held in the air where there is none
    f, rows = fin_case(sp.MSC, c, 'the stage')
    check('A: on a floor the bury lands (0xC2) and the launch takes it out of the floor',
          f.fin['parts'][(1, 0)][3] == 0 and f.vics[1]['st'] == 0x47)
    f, rows = fin_case(sp.MSC, c, 'the ledge (6 ahead)')
    ys = [r[4] for r in rows if U.BURY_ON - 1 <= r[0] <= U.LAUNCH_ON - 1]
    check('A: no floor 14 ahead (the ledge 6 ahead): the bury spikes it but it is held at his feet\' height (%.2f - %.2f) '
          'to the launch, which connects' % (min(ys), max(ys)), fin_hits(f) == (True, True) and min(ys) > -2.5)
    # the end lag with the hitlag modelled
    for st in ('the stage', 'a platform (its middle, 27 up)'):
        f, rows = fin_case(sp.MSC, c, st)
        hl = sum(1 for r in rows if r[1])
        after = [r for r in rows if r[0] > LAUNCH_LAST and not r[1]]
        check('A: %s: with both hits\' hitlag (%d frames) the status still ends on motion frame %d: %d frames of end lag '
              'after the launch\'s last (v28 counted the status\'s frames: the hitlag ate them)' % (
                  st, hl, LAUNCH_LAST + END_LAG + 1, len(after) - 1),
              rows[-1][0] == LAUNCH_LAST + END_LAG + 1 and len(after) - 1 == END_LAG and hl >= 20, str(rows[-3:]))
    if old:
        f, rows = fin_case(old[0], old[1], 'the stage')
        after = [r for r in rows if r[0] > LAUNCH_LAST and not r[1]]
        print('   v28.1 on the stage: ended on motion frame %s, %d end-lag frames after the launch (hitlag %d)' % (
            rows[-1][0], max(0, len(after) - 1), sum(1 for r in rows if r[1])))
    # his hit mid-finisher: the victim's inputs back
    g, tr = hold_from(c, air_floor=0.0, height=15.0, cls=FSim)
    g.vics[1].update(stop=0, gcol=5)
    urun(g, 200, until=lambda q, r: q.motion == 0x281)
    urun(g, 5)
    was = g.vics[1].get('inoff')
    g.shift(0x45)
    check('A: his being hit mid-finisher (Damage 0x45): the status\'s end gives the victim its inputs back',
          was is True and g.vics[1].get('inoff') is False)
    # the knockback: 1.5 x v28's
    rat = [knockback_v(p, 9, U.LAUNCH['KBG'], U.LAUNCH['BKB']) / knockback_v(p, 9, 40, 72) for p in KB_PCT]
    check('A: the launch\'s knockback (KBG %d, BKB %d, damage %g, 45 degrees, weight 100) / v28\'s (KBG 40, BKB 72) at '
          '0 / 50 / 100 / 150 %%: %s (1.5 +- 0.05)' % (U.LAUNCH['KBG'], U.LAUNCH['BKB'], U.LAUNCH['Damage'],
                                                     ' / '.join('%.3f' % r for r in rat)),
          all(abs(r - 1.5) <= 0.05 for r in rat) and U.LAUNCH['Damage'] == 9 and U.LAUNCH['Angle'] == 45)
    for p in KB_PCT:
        k0, k1 = knockback_v(p, 9, 40, 72), knockback_v(p, 9, U.LAUNCH['KBG'], U.LAUNCH['BKB'])
        print('   %3d %%: knockback %.1f -> %.1f, X travel %.0f -> %.0f, hitstun %d -> %d' % (
            p, k0, k1, _travel(k0), _travel(k1), int(k0 * 0.4), int(k1 * 0.4)))


KB_PCT = (0.0, 50.0, 100.0, 150.0)


# ---------------------------------------------------------------- K (v28): the weak throw's knockback x 3
def _kb(p0, d, kbg, bkb, w=100.0):
    p = p0 + d
    return ((p / 10.0 + p * d / 20.0) * 200.0 / (w + 100.0) * 1.4 + 18.0) * kbg / 100.0 + bkb


def _travel(kb, ang=45.0):
    """the launch's X travel (Smash 4: speed 0.03 x KB, slowed 0.051 a frame along it; no DI, no gravity)"""
    v, x = kb * 0.03, 0.0
    c = math.cos(math.radians(ang))
    while v > 0:
        x += v * c
        v -= 0.051
    return x


def weak_kb_checks(new_game, old_game, mtable, v28_game=None):
    """v28.1 (the user: "Tone it down but make it 35% weaker than original forward throw"): the weak throw's launch
    knockback 0.65 x his forward throw's (throwf in the same game.bin: the user's numbers) at 0 / 50 / 100 / 150 %,
    weight 100 (each throw's own damage counted; neither has Throw_KB_Weight), and its bystander box 0.65 x throwf's;
    v27 (old_game) and v28 (v28_game) compared"""
    import struct
    import re
    import acmd
    import gigamac_up_special as U
    d = open(mtable, 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)

    def num(c, k):
        m = re.search(r'\b%s=(0x[0-9A-Fa-f]+|-?[0-9.]+)' % k, str(c))
        v = m.group(1)
        return float(int(v, 16)) if v.startswith('0x') else float(v)

    def parts(f, h):
        sc = f.scripts[h]
        th = next(c for c in sc if c.name == 'Throw_Specifier' and int(c.params[0]) == 0)
        hb = next(c for c in sc if c.name == 'Special_Hitbox')
        return [(num(c, 'Damage'), num(c, 'KBG'), num(c, 'BKB'), num(c, 'Angle'), str(c)) for c in (th, hb)]
    new = acmd.ACMDFile.load(new_game)
    fwd = parts(new, acmd.crc('throwf'))
    vers = [('v27', parts(acmd.ACMDFile.load(old_game), mt[0x291]))]
    if v28_game:
        vers.append(('v28', parts(acmd.ACMDFile.load(v28_game), mt[0x291])))
    vers.append(('v28.1', parts(new, mt[0x291])))
    check('K: the forward throw (throwf, the user\'s) the same in v27\'s and v28.1\'s game.bin',
          [x[4] for x in parts(acmd.ACMDFile.load(old_game), acmd.crc('throwf'))] == [x[4] for x in fwd])
    P = U.KB_PERCENTS
    for k, what in ((0, 'the throw'), (1, 'its bystander box')):
        fd, fg, fb, fa, _s = fwd[k]
        base = [U.knockback(p, fd, fg, fb) for p in P]
        print('   %s: the forward throw damage %g KBG %d BKB %d angle %d; knockback (weight 100) / its X travel:' % (
            what, fd, fg, fb, fa))
        print('     %-7s %s' % ('forward', '  '.join('%3d %%: %6.1f (%4.0f)' % (p, b, _travel(b, fa)) for p, b in
                                                    zip(P, base))))
        for name, pr in vers:
            wd, wg, wb, wa, _s = pr[k]
            kb = [U.knockback(p, wd, wg, wb) for p in P]
            print('     %-7s %s   (damage %g KBG %d BKB %d)' % (name, '  '.join(
                '%3d %%: %6.1f x%.3f (%4.0f)' % (p, x, x / b, _travel(x, wa)) for p, x, b in zip(P, kb, base)), wd,
                wg, wb))
            if name == 'v27':
                check('K: v27\'s %s ("0.65 of his forward throw": damage, KBG and BKB x 0.65 each) gave %s x the '
                      'forward throw\'s knockback: too weak' % (what, ' / '.join('%.3f' % (x / b) for x, b in
                                                                                 zip(kb, base))),
                      all(x / b < 0.65 for x, b in zip(kb, base)))
            if name == 'v28.1':
                g, bb, e = U.fit_kb(fd, fg, fb, wd)
                check('K: v28.1 %s: knockback 0.65 x the forward throw\'s (+- 0.03) at 0 / 50 / 100 / 150 %%: %s '
                      '(KBG %d BKB %d damage %g angle %d: the best integer fit, worst %.2f %%)' % (
                          what, ' / '.join('%.4f' % (x / b) for x, b in zip(kb, base)), wg, wb, wd, wa, 100 * e),
                      all(abs(x / b - 0.65) <= 0.03 for x, b in zip(kb, base)) and (wg, wb) == (g, bb) and
                      wa == vers[0][1][k][3] and wd == vers[0][1][k][0])


# ---------------------------------------------------------------- M (v28): the held fighter on his fist
def hold_motion_checks(c, pac, vbn):
    import numpy as np
    import omo
    import gigamac_up_special as U
    d = dict(omo.pac_read(pac))
    bones = omo.vbn_read(vbn)
    o = omo.Omo(d[U.PAC_HOLD])
    sc = U.MODEL_SCALE
    body = U.VICTIM_BODY / sc

    def at(o, f):
        w = omo.world(o, bones, f)
        th = np.array(w['ThrowN'])[:3, 3]
        g = (np.array(w[U.HOLD_BONE]) @ np.array(list(U.HOLD_CENTRE) + [1.0]))[:3]
        hb = np.array(w[U.HOLD_BONE])[:3, 3]
        return th, g, hb
    check('M: 0x275 %d frames (the lead-in %d + the loop %d), the test\'s LEN %d' % (
        o.frames, U.HOLD_IN, len(U.HOLD_FRAMES), LEN[0x275]), o.frames == LEN[0x275] == U.HOLD_IN + len(U.HOLD_FRAMES))
    err, bone = [], []
    for f in range(U.HOLD_IN, o.frames):
        th, g, hb = at(o, f)
        err.append(float(np.hypot(th[1] + body - g[1], th[2] - g[2])) * sc)
        bone.append(float(np.hypot(th[1] + body - hb[1], th[2] - hb[2])) * sc)
    check('M: v28 the loop (frames %d - %d): the held fighter\'s body (ThrowN + %.0f) on the forearm and glove every '
          'frame (off by at most %.3f), %.1f - %.1f from the hand bone %s (in game units; depth 0)' % (
              U.HOLD_IN, o.frames - 1, U.VICTIM_BODY, max(err), min(bone), max(bone), U.HOLD_BONE),
          max(err) < 0.05 and max(bone) < 3.0)
    th0 = at(o, 0)[0] * sc
    path = [at(o, f)[0] * sc for f in range(U.HOLD_IN + 1)]
    steps = [float(np.linalg.norm(b - a)) for a, b in zip(path, path[1:])]
    check('M: v28 the lead-in: ThrowN from the MSC\'s grab point (%.1f ahead, %.1f up: where the catch holds a target) '
          'to the glove in %d even steps (%s), no snap' % (th0[2], th0[1], U.HOLD_IN,
                                                          ', '.join('%.1f' % x for x in steps)),
          abs(th0[2] - 13.0) < 0.05 and abs(th0[1] - 2.7) < 0.05 and max(steps) - min(steps) < 0.5 and
          max(steps) < 6.0)
    fo = omo.Omo(d[U.PAC_FINISH])
    th, g, _hb = at(fo, 0)
    t1 = at(fo, 1)[0] * sc
    check('M: v28 the finisher: ThrowN on the glove on frame 0 (%.2f off), at the bury point from frame 1 (%.1f ahead, '
          '%.1f up: the MSC\'s %.0f on his floor)' % (float(np.hypot(th[1] + body - g[1], th[2] - g[2])) * sc, t1[2],
                                                    t1[1], BURY_X),
          float(np.hypot(th[1] + body - g[1], th[2] - g[2])) < 0.05 and abs(t1[2] - BURY_X) < 0.05 and
          abs(t1[1]) < 0.05 and all(np.allclose(at(fo, f)[0], at(fo, 1)[0], atol=1e-3) for f in range(1, fo.frames)))
    wo = omo.Omo(d[U.PAC_WEAK])
    w0 = at(wo, 0)[0]
    h4 = at(o, U.HOLD_IN)[0]
    check('M: v28 the weak throw: ThrowN on frame 0 the hold\'s (the glove at the loop\'s first frame), then to ThrowF\'s '
          'over %d frames' % U.WEAK_BLEND, np.allclose(w0, h4, atol=1e-3))
    # in the game: his position + facing x ThrowN, frame by frame through the MSC's hold (the bounce, the loop
    # restarting at gm_uh_hold_in()), both facings
    for lr in (1.0, -1.0):
        s, tr = hold_from(c, lr=lr)
        tr = urun(s, 40)
        offs, mfs = [], []
        for r in tr:
            if r['mot'] != 0x275:
                continue
            f = int(round(r['mf']))
            mfs.append(f)
            th, g, hb = at(o, f)
            vx, vy = r['x'] + lr * th[2] * sc, r['y'] + th[1] * sc + U.VICTIM_BODY
            gx, gy = r['x'] + lr * g[2] * sc, r['y'] + g[1] * sc
            offs.append(math.hypot(vx - gx, vy - gy))
        rs = [mfs[i] for i in range(1, len(mfs)) if mfs[i] < mfs[i - 1]]
        check('M: v28 facing %s, 40 frames of the hold (the bounce up and the fall): the held fighter\'s body within %.2f '
              'of the glove on every loop frame, the loop restarting at frame %s (never the lead-in again)' % (
                  'right' if lr > 0 else 'left', max(offs[U.HOLD_IN:]) if len(offs) > U.HOLD_IN else -1,
                  sorted(set(rs))),
              len(offs) > 20 and max(offs[U.HOLD_IN:]) < 0.05 and set(rs) == {U.HOLD_IN})

# ---------------------------------------------------------------- S / N: the other grabs
def other_grab_checks(c):
    s, tr = sp.catch_at(c, 3)
    sp.run(s, 2)
    check('S: the side special\'s catch: the victim to Thrown (ThrownLw 0x7f) on the throw\'s first frame (no mash)',
          len(s.links) == 1 and s.links[0][1][2] == 0x7f)
    # N: static, on the source (the catch statuses' functions, run by the game's own flow, can't be stepped here):
    # his Catch statuses' main functions (sv_set_mem slot 1, 0x3B - 0x3E) and what they call never reach the link
    # event's senders (gm_ss_send: only from 0x15F's loops)
    import re
    src = open(c).read()
    bodies = dict(re.findall(r'\n(?:void|int|float) (\w+)\([^)]*\)\n\{(.*?)\n\}', src, re.S))
    seen, todo = set(), [m for m in re.findall(r'sv_set_mem\(0x1, 0x[0-4], 0x3[b-e], (\w+)\)', src)]
    while todo:
        f = todo.pop()
        if f in seen or f not in bodies:
            continue
        seen.add(f)
        todo += [g for g in re.findall(r'\b(\w+)\(', bodies[f]) if g in bodies]
    senders = {f for f, b in bodies.items() if 'gm_ss_send()' in b}
    check('N: his normal grab statuses (Catch, CatchPull, CatchWait, CatchAttack: 0x3B - 0x3E, %d functions reached) '
          'never reach the link event\'s senders (%s): the victim\'s own capture keeps its mash rules'
          % (len(seen), ', '.join(sorted(senders))), seen and not (seen & (senders | {'gm_ss_send'})) and
          senders == {'gm_ss_throw_loop', 'gm_uh_hold_loop'})

def main():
    a = sys.argv[1:]
    v27 = weak = pac = None
    if '--v27' in a:
        i = a.index('--v27')
        v27 = a[i + 1:i + 3]
        del a[i:i + 3]
    if '--weak' in a:
        i = a.index('--weak')
        weak = a[i + 1:i + 4]
        del a[i:i + 4]
        if '--v28-game' in a:
            i = a.index('--v28-game')
            weak.append(a[i + 1])
            del a[i:i + 2]
    old = v282 = None
    if '--v282' in a:
        i = a.index('--v282')
        v282 = a[i + 1:i + 3]
        del a[i:i + 3]
    if '--v281' in a:
        i = a.index('--v281')
        old = a[i + 1:i + 3]
        del a[i:i + 3]
    if '--pac' in a:
        i = a.index('--pac')
        pac = a[i + 1:i + 3]
        del a[i:i + 3]
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    sp.MSC = a[0]
    c = a[1] if len(a) == 2 else os.path.join(os.path.dirname(HERE), 'fighters/gigamac/gigamac.c')
    print('== L: the leap')
    leap_checks(c)
    print('== U: once per airtime')
    use_checks(c)
    print('== W: the shockwave')
    wave_checks(c)
    print('== E: the targets, the suction, the catch')
    target_checks(c)
    print('== R: the in-game failure (v28): the shockwave into the grab')
    repro_checks(c, v27, v282)
    print('== T: hit, hitlag, launch, pull, catch (v28)')
    timeline_checks(c)
    print('== D: the lunge\'s reach and angles (v28.3: x 1.4 over v28.2)')
    reach_checks(c, v282)
    print('== Q: the lunge without drift, the forced release (v28.3)')
    lunge_checks(c, v282)
    print('== G: the whiff\'s landing lag (v28)')
    landing_checks(c)
    print('== H: the hold')
    hold_checks(c)
    print('== F: the finisher\'s end lag (v28)')
    finisher_checks(c)
    print('== A: the finisher\'s bury and launch, hit by hit (v28.2)')
    finisher_hit_checks(c, old)
    if weak:
        print('== K: the weak throw\'s knockback (v28.1: 0.65 x the forward throw\'s)')
        weak_kb_checks(*weak)
    if pac:
        print('== M: the held fighter on his fist (v28)')
        hold_motion_checks(c, *pac)
    print('== S / N: the other grabs')
    other_grab_checks(c)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
