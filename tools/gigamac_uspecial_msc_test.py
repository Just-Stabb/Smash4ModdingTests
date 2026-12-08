#!/usr/bin/env python3
"""Giga Mac v27's up special (fighters/gigamac/README.md "GigaMac v27", gigamac.c "GigaMac v27") in his compiled MSC,
frame by frame in the side special test's simulator (tools/gigamac_specials_msc_test.py: the status flow, the MSC
interpreter, the kinetics, the catch flag, the link event mocked), with the other fighters in slots 1 - 3 (position,
situation, status, hitstun: the position variables), the shockwave's hits and the grab box's capture played as the game
would (below), AttackModule / EffectModule / SoundModule / PostureModule calls recorded.

  python3 tools/gigamac_uspecial_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c]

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
Exit 1 on a failure.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_airrun_msc_test as ar  # noqa: E402
import gigamac_specials_msc_test as sp  # noqa: E402

f2i, i2f = ar.f2i, ar.i2f
FAILS = []
CAUGHT = 0x21000011
LEN = {0x279: 66, 0x275: 8, 0x281: 31, 0x291: 45, 0x16: 20, 0x24: 40}
SPEED, RISE_G, KEEP = 5.9, 0.42, 0.15
ANG = {'neutral': 45, 'up': 60, 'forward': 32, 'back': 45}
STICK = {'neutral': (0.0, 0.0), 'up': (0.0, 1.0), 'forward': (1.0, 0.0), 'back': (-1.0, 0.0)}
TAKEOFF, AIR_START = 14, 6
GRAB_ON, GRAB_OFF, GRAB_R, GRAB_Y, GRAB_Z0, GRAB_Z1 = 18, 26, 5.0, 8.0, 7.0, 21.0
WAVE_REACH, WAVE_UP = 28.0, 16.0             # the boxes' reach (z1 + r) each way, up (y + r)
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


class USim(sp.Sim):
    def __init__(self, path, cpath, floor=0.0):
        sp.Sim.__init__(self, path, cpath, floor=floor)
        ar.LEN.update(LEN)
        self.vics = {}
        self.atk, self.fx, self.snd, self.post, self.cams = [], [], [], [], []
        self.caught_slot = None
        self.boxes_seen = False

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
                return 0
            if 0x0f000058 <= i < 0x0f000098 and (i - 0x0f000058) % 8 == 0:
                o = self.vics.get((i - 0x0f000058) // 8)
                if o is not None:
                    o['stun'] = v
                return 0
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
        if not self.boxes_seen and any(a[0] == 0x272c for _t, a in self.atk):
            self.boxes_seen = True
            for o in self.vics.values():
                dx, dy = o['x'] - self.x, o['y'] - self.y
                if o['shield'] or abs(dx) > WAVE_REACH or dy > WAVE_UP or dy < -8.0:
                    continue
                k = math.radians(60.0)
                d = -1.0 if dx > 0 else 1.0                   # toward him
                sp_ = WAVE_KB * 0.03 * o.get('kbmul', 1.0)
                o['vx'], o['vy'], o['sit'], o['st'] = d * sp_ * math.cos(k), sp_ * math.sin(k), 2, 0x46
                o['stun'] = WAVE_KB * 0.4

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
        rec = self.step(**kw)
        rec['lr'] = self.lr
        rec['v'] = {s: (o['x'], o['y'], o['st']) for s, o in self.vics.items()}
        rec['sit'] = self.sit
        self.world(rec)
        return rec


def ustart(c, air=False, height=0.0, floor=0.0, lr=1.0, vics=None, pre=None):
    s = USim(sp.MSC, c, floor=floor)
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
        a = math.radians(ANG[name])
        vx0, vy0 = tr[k]['vx'], tr[k]['vy'] - (-RISE_G)
        check('L: %s (stick %s): the take-off on motion frame %d, %d degrees: X %.3f Y %.3f (%.2f along it), VAR_7 %d'
              % (name, stick, TAKEOFF, ANG[name], vx0, vy0, SPEED, ANG[name]),
              abs(tr[k]['mf'] - TAKEOFF) < 1e-6 and abs(vx0 - SPEED * math.cos(a)) < 1e-3 and
              abs(vy0 - SPEED * math.sin(a)) < 1e-3 and vi(s, 7) == ANG[name] and abs(tr[k]['acc'] + RISE_G) < 1e-6)
    s = ustart(c, lr=-1.0)
    tr = urun(s, TAKEOFF + 2, stick=(-1.0, 0.0))
    k = next(i for i, r in enumerate(tr) if r['sit'] == 2)
    check('L: facing left, the stick left (forward): 32 degrees to the left', vi(s, 7) == 32 and
          abs(tr[k]['vx'] + SPEED * math.cos(math.radians(32))) < 1e-3)
    s = ustart(c, height=0.0)
    tr = urun(s, 120, until=lambda s, r: r['st'] != 0x162)
    ap = next(i for i in range(1, len(tr)) if tr[i]['sit'] == 2 and tr[i]['vy'] <= 0)
    k = next(i for i, r in enumerate(tr) if r['sit'] == 2)
    vx_before = tr[ap]['vx']
    top = max(r['y'] for r in tr)
    check('L: the apex %d frames after the take-off, %.1f up (%.2f of his height 31.3), %.1f ahead; then X x %.2f '
          '(%.3f -> %.3f), his own gravity back' % (ap - k, top, top / 31.3, tr[ap]['x'], KEEP, vx_before,
                                                    tr[ap + 1]['vx']),
          8 <= ap - k <= 10 and abs(tr[ap + 1]['vx'] - vx_before * KEEP) < 1e-3 and
          abs(tr[ap + 1]['acc'] + ar.GRAV) < 1e-6 and 17.0 <= top <= 20.0)
    check('L: a landing after the take-off: Landing (0x16), not FallSpecial', s.G('global4') == 0x16 and
          0x10 not in s.status_log, '%s' % [hex(x) for x in s.status_log])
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
    gx = sorted(a[1] for t, a in s.fx if a[0] == 0x3 and t == t0)
    check('W: its effects on his feet: dust 0x1000006, the shockwave 0x1000001, the crack 0x1000038; the sound 0x120, '
          'a quake', gx == [0x1000001, 0x1000006, 0x1000038] and any(a[:2] == (0x2710, 0x120) for _t, a in s.snd)
          and s.cams, str([hex(g) for g in gx]))
    urun(s, 3)
    offs = [(t, a[1]) for t, a in s.atk if a[0] == 0x2718]
    check('W: off on move frame 3 (out on frames 1 - 2: short)', sorted(i for _t, i in offs) == [0, 1] and
          all(t == 1 for t, _i in offs), str(offs))


# ---------------------------------------------------------------- E: the targets, the suction, the catch
def target_case(c, vics, lr=1.0, stick=(0.0, 0.0), n=40):
    s = ustart(c, lr=lr, vics=vics)
    tr = urun(s, n, stick=stick, until=lambda s, r: s.G('global4') == 0x15f)
    return s, tr


def target_checks(c):
    cases = [('ahead, light, 0 %', {1: fighter(20.0, g=LIGHT)}),
             ('ahead, heavy, 0 %', {1: fighter(20.0, g=HEAVY)}),
             ('ahead, light, the fast launch (150 %: the same knockback, KBG 0; x1.6 as a margin)',
              {1: dict(fighter(20.0, g=LIGHT), kbmul=1.6)}),
             ('ahead, heavy, at its edge (27 ahead)', {1: fighter(27.0, g=HEAVY)}),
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
    urun(s, 2)
    check('E: the target\'s hitstun raised to 30 on move frame 2 (16 from the hit)', abs(s.vics[1]['stun'] - 29.0) < 1.01,
          '%.1f' % s.vics[1]['stun'])
    # the pull's path: inside the box on the grab frames
    for name, x0 in (('ahead', 25.0), ('behind (turned)', -25.0)):
        s = ustart(c, vics={1: fighter(x0)})
        path = [(round(r['mf']), round((r['v'][1][0] - r['x']) * s.lr, 1), round(r['v'][1][1] - r['y'], 1))
                for r in urun(s, 40, until=lambda s, r: s.G('global4') == 0x15f) if r['mot'] == 0x279]
        at = [p for p in path if p[0] == GRAB_ON]
        check('E: the pull (%s): the target off its floor before the take-off, at his grab point (13 ahead, 2 under, '
              'inside the box) on the box\'s first frame (motion %d)' % (name, GRAB_ON), at and
              abs(at[0][1] - 13.0) < 0.6 and abs(at[0][2] + 2.0) < 0.6 and
              all(r['v'][1][1] > 0.0 for r in s.trace[1:TAKEOFF] if 1 in r.get('v', {})), str(path[::3]))


# ---------------------------------------------------------------- H: the hold
def hold_from(c, stick=(0.0, 0.0), air_floor=-1e9, height=300.0, vics=None, lr=1.0):
    """an air up special that catches a fighter (the grab box played: it is put in front at his grab point)"""
    def pre(s):
        pass
    s = ustart(c, air=True, height=height, floor=air_floor, lr=lr, vics=vics or {1: fighter(0.0, y=-500.0)})
    tr = urun(s, GRAB_ON - AIR_START + 1, stick=stick)
    o = s.vics[1]
    o['x'], o['y'], o['sit'], o['st'] = s.x + 13.0 * s.lr, s.y - 2.0, 2, 0x3f
    s.flags.add(CAUGHT)
    s.caught_slot = 1
    tr += urun(s, 2, stick=(0.0, 0.0))
    return s, tr


def hold_checks(c):
    for name in ('neutral', 'up', 'forward'):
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
    tr = urun(s, 300)
    loops = sum(1 for k in range(1, len(tr)) if tr[k]['mot'] == 0x275 and tr[k]['mf'] < tr[k - 1]['mf'])
    check('H: no input, 300 frames in the air: still the hold (0x15F, motion 0x275 looped %d times), the victim still '
          'Thrown, one link event' % loops, all(r['st'] == 0x15f for r in tr) and loops >= 30 and
          s.vics[1]['st'] == 0x44 and len(s.links) == 1)
    for name, stick, pressed in (('attack + back', (-1.0, 0.0), (0,)), ('attack + neutral', (0.0, 0.0), (0,)),
                                 ('forward alone', (1.0, 0.0), ()), ('special + forward', (1.0, 0.0), (1,))):
        s, tr = hold_from(c)
        tr = urun(s, 10, stick=stick, pressed=pressed)
        check('H: %s: nothing (still the hold)' % name, all(r['mot'] == 0x275 for r in tr) and vi(s, 21) == 0)
    s, tr = hold_from(c)
    urun(s, 5)
    tr = urun(s, 3, stick=(1.0, 0.0), pressed=(0,))
    check('H: attack + forward in the air: the weak throw (0x291, VAR_21 2), his gravity and max fall x %.1f, the use '
          'given back (VAR_15 0)' % WEAK_G, s.motion == 0x291 and vi(s, 21) == 2 and abs(s.accel + ar.GRAV * WEAK_G) <
          1e-6 and abs(s.maxf - ar.MAXF * WEAK_G) < 1e-6 and vi(s, 15) == 0 and not blocked(s))
    tr = urun(s, 60, until=lambda s, r: s.G('global4') != 0x15f)
    check('H: the weak throw\'s end: Fall (0xE)', s.G('global4') == 0xe)
    # a second weak throw in the same airtime
    s.shift(0x154)
    tr = urun(s, GRAB_ON - AIR_START + 1)
    o = s.vics[1]
    o['x'], o['y'], o['st'] = s.x + 13.0 * s.lr, s.y - 2.0, 0x3f
    s.flags.add(CAUGHT)
    urun(s, 4)
    urun(s, 2, stick=(1.0, 0.0), pressed=(0,))
    check('H: the second up special in that airtime, a catch, the weak throw again: no use given back (once an '
          'airtime: VAR_17)', s.motion == 0x291 and vi(s, 15) == 1 and blocked(s), 'VAR_15 %d VAR_17 %d' %
          (vi(s, 15), vi(s, 17)))
    # the landing: the finisher
    for name, fl in (('the stage', 0.0), ('a platform (30 up)', 30.0)):
        s, tr = hold_from(c, air_floor=fl, height=fl + 40.0)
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
    s, tr = hold_from(c, air_floor=0.0, height=30.0)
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
    s.sit = 0
    tr = urun(s, 2, stick=(1.0, 0.0), pressed=(0,))
    check('H: attack + forward on the hold\'s first frame on the ground: the weak throw on the ground (ground '
          'kinetics)', s.motion == 0x291 and s.kin == 0xf)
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
    print('== H: the hold')
    hold_checks(c)
    print('== S / N: the other grabs')
    other_grab_checks(c)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
