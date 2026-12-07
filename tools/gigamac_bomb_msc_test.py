#!/usr/bin/env python3
"""GigaMac v8 (fighters/gigamac/README.md "GigaMac v8"): the step explosion's charge, the explosion itself, the walking
armor and the edge stop, in his compiled MSC, run in the MSC interpreter of tools/rolloff_hold_test.py with the game's
modules mocked:

  python3 tools/gigamac_bomb_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [FIGHTER_PARAM.bin]

v9 (README "GigaMac v9"; its shield scheme replaced by v11's below): every hitbox facing restriction 3 (launched / a shield pushed the way he faces); the shields an
explosion hits: found (guard damage 0x1E, in hitlag, in front, on his level), slid one step + gm_bomb_near() on from
where he stood (the position variables' q 7 speed writes) and their shield stun held (q 7, 1000 + n) until he is
gm_bomb_lead() frames from arriving; the release (the game's own stun back) when he stops walking; and the timing table:
a world run frame by frame (the game's hitlag / shield stun / pushback formulas for the opponent, his compiled MSC for
him, both update orders) giving, per charge and start distance, the frames between their stun's end and his arrival.

- the charge (gm_bomb_update, every frame from func_82): +1 a frame in every grounded status but Walk (Wait, Dash,
  Run, TurnDash, TurnRun, RunBrake, rolls / spot dodge, attacks and their charge, specials, grabs, shield, landing,
  a non-tumble ground flinch), capped at 1200 (20 s); Walk neither builds nor drops it; set to 0 by any air status
  (situation 2, the ledge's 1 too), JumpSquat / Jump on the ground, tumble on the ground and in the air (0x47 - 0x58),
  the shield-break launch and its landing (0x59 - 0x5b), the techs (0x64 - 0x68);
- the explosion (Walk's exec gm_walk_exec -> gm_bomb_walk, the walk animation advanced by the rate the exec leaves,
  full and half tilt): one at each step's lead-foot plant (motion frames 44 and step + delay + 44 = 114), the first
  with the charge built before the walk, the next ones with 0 (the explosion sets it to 0, Walk doesn't build it);
  each: AttackModule(0x272c) ids 0 / 1 / 2 (main, sourspot, windbox), cleared (AttackModule(0x2719)) at the second
  exec after; the effect (0x1000017) / sound / camera quake at the same moment;
- the table at charge 0 / 300 / 600 / 900 / 1200: every value the hitboxes are written with against the design
  (linear in the charge), with the shield damage ((damage + ShieldDamage) x 1.19, shield HP 50) and the knockback on
  a 100-weight fighter at 0 % (Smash 4's formula) for the README; the sound / quake tiers;
- the armor: no DamageModule(0xB) on Walk's first exec (motion frame 0, before the first stride moves him); mode 3,
  17.99 from the first frame past 0, then nothing more for the rest of the walk (steps and pauses); mode 0 at Walk's
  exit (func_768); a new walk (init func_765) starts without it again. A hit checked with the game's rule for mode 3
  (no flinch when damage <= threshold; tools/edge_armor_test.py runs the game's own check): 17 % before the first
  movement flinches, 17 % in the first stride / a pause / a later step doesn't, 18 % always does; the charge's
  per-frame update never touches the armor;
- the pre scripts: Walk (and WalkBrake) ground correction 2 (cliff stop), Walk's attack log (StatusModule(0x2713)'s
  6th value) 0 (the game's power 1.0: never staled), Dash / Run unchanged (3).

v10 (README "GigaMac v10"): no shield pushed off an edge. The shielder's floor ends E past where it was hit (the model:
the guard statuses' cliff stop holds it at the end while its energy 4 is 2.0 or slower, common 0x200030F, the exe's
0x02E780F0; faster, it leaves the floor: MissFoot), his own floor the same (his Walk's cliff stop): the edge table at
E 0 / 6 / 20 / 40, x0 1 / 12 / 20, charges 0 / 300 / 600, full and half tilt, both update orders (never off; the
slide's speeds 1.8 at most; it acts 3 - 5 frames before he arrives, or when the game's own stun ends if an edge left it
next to him); the game's own pushback (1.3 at most) held; he stops walking mid-slide (held, the game's stun); a platform;
his own floor ending first (stuck: the stun still ends); the windbox's set knockback capped at 37 while a fighter in a
guard status (or holding shield on the ground) is in its reach, on its first frame or its second.

v11 (README "GigaMac v11"): v9 / v10's stun count and release are gone. Every shield hit below a break gets STUN (44;
v24: 39) frames of stun and PUSH_D (22) of slide, written once in its hitlag (q 7: 1000 + STUN, and energy 4 made again
with the speed its kind's ground_brake stops after 22: gm_bomb_brake / gm_bomb_v0, the brake table checked against
FIGHTER_PARAM.bin when given); the timing table (charges 0 - 899, distances 1 - the sourspot's edge, full / half tilt,
both orders: the same stun / speed / slide every time, typical contact (centres 12 apart, full tilt) arriving 3 - 5
frames after it can act); other kinds' slides; nothing written once out of hitlag (he stops walking); the edge table
(stopped at the edge, the same stun); the explosion centred at the lead toe's front (6.175 / 6.42: Z of all three
hitboxes, the effect's X, the windbox's reach); the quakes (one-shot kinds 3 - 7, one per explosion, nothing else over
walks, a KO and rebirth) and the full-charge glow's stop.

v15 (README "GigaMac v15"): the hitboxes' radii x FIT (1.2, gm_bomb_fit(): the effect's size x 9.6 at the sourspot's
edge, Nintendo's crate pairing) in every size check (the centres, the effect unchanged; a shield 100 on now in the full
windbox's reach); v15_checks: the side special keeps the charge (whiff, catch and throw, landing mid-throw, 0x161, the
leap's landing; FallSpecial after it), FallSpecial after another special and a hit out of it still reset; a ledge grab
(0x72 / 0x73, from its FallSpecial, the leap, a fall) empties it and turns the glow off; every KO path (Dead in the air /
on the ground / from the side special, 0x14C, Entry) empties it; Rebirth 400 frames in either situation stays 0, then
it builds again after landing; the inits of CliffCatchMove / Dead / Rebirth call gm_bomb_clear().

v25 (README "GigaMac v25", the charge's look): no steam and no tint call up to 360 frames of charge (6 s); from 361 the
tint (ColorBlendModule 0x2711, warm red, priority untouched) every frame with its alpha rising monotonically to 72 at
1200, and a steam puff (common 0x10000CD, 0x272C) every 24 -> 8 frames growing 0.35 -> 1.0 at four spots on his position (bone 0), at most 6
alive; the charge dropped (a jump, the explosion): the tint off once and the steam's emission stopped; building again:
nothing until 360 again; a KO / gm_bomb_clear: the steam killed and the tint off, nothing when already off.
Exit 1 on a failure.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rolloff_hold_test as rh  # noqa: E402
import gigamac_walk as GW  # noqa: E402
import gigamac_walk_msc_test as WT  # noqa: E402
from gigamac_airrun_msc_test import names  # noqa: E402

f2i, i2f = rh.f2i, rh.i2f
FAILS = []
SCALE = 1.09
FIT = 1.2           # v15: the hitboxes' radii over v8 - v14's (gm_bomb_fit(): the sourspot's edge 9.6 x the effect's size)
NONE = 0xFFFFFFFF


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def s32(v):
    return rh.s32(v)


# the design (the README's table): everything linear in k = charge / 1200
def design(t):
    k = t / 1200.0
    mix = lambda a, b: a + (b - a) * k  # noqa: E731
    rnd = lambda v: int(v + 0.5)  # noqa: E731
    r = mix(4.5, 47.0)                  # the effect's base (its size, its centre's height)
    y = min(r, 14.0)
    rb = r * FIT                        # v15: the hitboxes' main radius
    dmg = mix(6.0, 54.0)
    low = t < 300
    sd = rnd(30.0 * k * k)
    lvl = 1 if t < 300 else (2 if t < 900 else 3)
    return {
        0: dict(dmg=dmg, ang=361 if low else 45, kbg=rnd(mix(80, 65)), fkb=0, bkb=rnd(mix(40, 80)), r=rb, y=y, sd=sd,
                lvl=lvl),
        1: dict(dmg=dmg * 0.6, ang=361 if low else 40, kbg=rnd(mix(70, 60)), fkb=0, bkb=rnd(mix(30, 60)), r=rb * 1.35,
                y=y, sd=sd, lvl=lvl),
        2: dict(dmg=0.0, ang=20, kbg=100, fkb=rnd(mix(30, 100)), bkb=0, r=rb * 1.5, y=y, sd=0, lvl=0),
        'sound': 0x51 if t < 400 else (0x50 if t < 900 else 0x52),
        'quake': 3 if t < 300 else 4 if t < 600 else 5 if t < 900 else 6 if t < 1200 else 7,   # v11: one-shots
        'fx': r * 1.35 / 8.0,
        'z': 6.175,                                    # v11: the left toe's front (step 1's plant)
    }


def knockback(dmg, kbg, bkb, pct=0.0, weight=100.0):
    """Smash 4's formula (no 1v1 multiplier, no rage): the victim's % after the hit"""
    p = pct + dmg
    return ((((p / 10.0 + p * dmg / 20.0) * 200.0 / (weight + 100.0) * 1.4) + 18.0) * kbg / 100.0) + bkb


class Game:
    """the modules the scripts use; records the calls"""
    def __init__(self, params):
        self.p = params
        self.stick, self.frame, self.kind, self.sit = 1.0, 0.0, 0xC, 0
        self.w = {0x1000006: 0.0, 0x1000007: 1.0, 0x200030F: 2.0}   # common 0x30F: the guard statuses' cliff-stop speed
        self.rates, self.changes, self.status5, self.status2713 = [], [], [], []
        self.attacks, self.effects, self.sounds, self.camera, self.damage = [], [], [], [], []
        self.blend = []
        self.armor = (0, 0.0)

    def sys(self, sid, a):
        f = i2f
        if sid == 0x17 and len(a) == 2 and a[0] == 0:              # WorkModuleF(0, id)
            v = a[1]
            if v in self.w:
                return f2i(self.w[v])
            if v in self.p:
                return f2i(self.p[v])
            return f2i(1.0 if v in (0x18, 0x2000289) else 0.0)
        if sid == 0x16 and len(a) == 3 and a[0] == 0:              # WorkModule(0, value, id): float set
            self.w[a[2]] = f(a[1])
            return 0
        if sid == 0xF and a == [0]:                                # ControlModuleF(0): stick x
            return f2i(self.stick)
        if sid == 0x15 and len(a) == 1:                            # PostureModuleF: facing right at 0, 0, 0
            return f2i(1.0 if a[0] == 0 else 0.0)
        if sid == 0x13 and a == [0x1]:                             # MotionModuleF(1): frame
            return f2i(self.frame)
        if sid == 0x13 and a == [0]:
            return f2i(float(GW.n_frames()))
        if sid == 0x12 and a == [0x7]:                             # MotionModule(7): kind
            return self.kind
        if sid == 0x12 and len(a) == 2 and a[0] == 0x4:            # MotionModule(4, rate)
            self.rates.append(f(a[1]))
            return 0
        if sid == 0x12 and len(a) >= 3 and a[0] == 0x1:            # MotionModule(1, kind, frame, ...)
            self.changes.append((a[1], f(a[2])))
            return 0
        if sid == 0x12 and len(a) == 2 and a[0] == 0:              # MotionModule(0, kind): end frame
            return GW.n_frames()
        if sid == 0x18:                                            # StatusModule
            if a == [0x1]:
                return self.sit
            if a and a[0] == 0x5:
                self.status5.append(tuple(a))
            if a and a[0] == 0x2713:
                self.status2713.append(tuple(a))
            return 0
        if sid == 0x2E:                                            # AttackModule
            self.attacks.append((self.frame, tuple(a)))
            return 0
        if sid == 0x1C:                                            # EffectModule
            self.effects.append((self.frame, tuple(a)))
            return 0
        if sid == 0x42:                                            # ColorBlendModule (v25: the charge's tint)
            self.blend.append((self.frame, tuple(a)))
            return 0
        if sid == 0x1E:                                            # SoundModule
            self.sounds.append((self.frame, tuple(a)))
            return 0
        if sid == 0xD:                                             # CameraModule
            self.camera.append((self.frame, tuple(a)))
            return 0
        if sid == 0x24:                                            # DamageModule
            self.damage.append((self.frame, tuple(a)))
            if a and a[0] == 0xB:
                self.armor = (a[1], f(a[2]) if a[1] == 3 else 0.0)
            return 0
        return 0

    def flinches(self, dmg):
        """the game's armor check (0x02C24C88) for slot 0: mode 3 armors when damage <= threshold"""
        mode, thr = self.armor
        return not (mode == 1 or (mode == 3 and dmg <= thr))


class Sim:
    def __init__(self, path, cpath, params):
        fns, gls = names(cpath)
        self.vm = vm = rh.VM(path)
        if len(fns) != len(vm.m.scripts):
            raise SystemExit('%d functions in the source, %d scripts' % (len(fns), len(vm.m.scripts)))
        self.fn = {n: vm.m.scripts[i] for i, n in enumerate(fns)}
        self.gi = {n: i for i, n in enumerate(gls)}
        self.g = Game(params)
        vm.game = self.g

    def G(self, n):
        return s32(self.vm.g.get(self.gi[n], 0))

    def Gf(self, n):
        return i2f(self.vm.g.get(self.gi[n], 0))

    def gset(self, n, v):
        self.vm.g[self.gi[n]] = v & 0xFFFFFFFF

    def call(self, name, args=()):
        self.vm.steps = 0           # the runaway guard counts one call's steps, not the whole run's
        return self.vm.call(self.fn[name], list(args))

    def update(self, status, sit=0, n=1):
        self.gset('global4', status)
        self.g.sit = sit
        for _ in range(n):
            self.call('gm_bomb_update')
        return self.G('gm_bomb_t')

    def walk_frame(self):
        """one Walk frame: the per-frame hook's charge update, the exec, then the animation advances by its rate"""
        g = self.g
        self.update(0x1)
        before, nch = len(g.rates), len(g.changes)
        self.call('gm_walk_exec')
        rate = g.rates[-1] if len(g.rates) > before else 1.0
        if len(g.changes) > nch:
            g.frame = g.changes[-1][1]
        else:
            g.frame += rate

    def enter_walk(self, stick):
        g = self.g
        g.stick, g.frame, g.sit = stick, 0.0, 0
        g.w[0x1000006] = 0.0
        self.gset('global4', 0x1)
        self.call('func_765')
        g.frame = 0.0
        g.w[0x1000007] = 1.0   # func_762's rate factor (walk_speed_max / the animation's mean speed: 1.0 by design;
        #                        the mock has no TransN to measure it from)
        g.w[0x1000006] = 0.0


def boxes(attacks):
    """{id: dict} of the AttackModule(0x272c) calls"""
    out = {}
    for _fr, a in attacks:
        if a[0] != 0x272C:
            continue
        v = a[1:]
        out[v[0]] = dict(part=v[1], bone=v[2], dmg=i2f(v[3]), ang=v[4], kbg=v[5], fkb=v[6], bkb=v[7],
                         r=i2f(v[8]) * SCALE, x=i2f(v[9]) * SCALE, y=i2f(v[10]) * SCALE, z=i2f(v[11]) * SCALE,
                         effect=v[12], hitlag=i2f(v[14]), sdi=i2f(v[15]), clang=v[16], rebound=v[17], sd=s32(v[18]),
                         lvl=v[19], sfx=v[20], ga=v[21], direct=v[22], type=v[23], hitbits=v[24],
                         shieldable=v[28], rehit=v[31], facing=v[34], team=v[36], nohitlag=v[37], nogfx=v[38],
                         flinchless=v[39], y2=i2f(v[41]) * SCALE, z2=i2f(v[42]) * SCALE, n=len(a))
    return out


def timer_checks(s):
    print('== the charge')
    s.gset('gm_bomb_t', 0)
    got = s.update(0x0, n=1300)
    check('Wait: +1 a frame, capped at 1200 (20 s)', got == 1200, str(got))
    ticks = [(0x3, 'Dash'), (0x4, 'Run'), (0x7, 'TurnDash'), (0x8, 'TurnRun'), (0x5, 'RunBrake'), (0x6, 'Turn'),
             (0x2, 'WalkBrake'), (0x1F, 'EscapeN (spot dodge)'), (0x20, 'EscapeF (roll)'), (0x21, 'EscapeB (roll)'),
             (0x1B, 'GuardOn'), (0x1C, 'Guard'), (0x16, 'Landing'), (0x17, 'LandingLight'), (0x2B, 'AttackS4Start'),
             (0x2C, 'AttackS4Hold'), (0x35, 'Catch'), (0x45, 'Damage (ground, no tumble)'), (0x112, 'a special')]
    for st, name in ticks:
        s.gset('gm_bomb_t', 100)
        got = s.update(st, 0, n=10)
        check('%s (0x%X) on the ground: ticks (100 -> %d)' % (name, st, got), got == 110)
    s.gset('gm_bomb_t', 500)
    got = s.update(0x1, 0, n=30)
    check('Walk: neither ticks nor resets (500 -> %d over 30 frames)' % got, got == 500)
    resets = [(0xA, 0, 'JumpSquat'), (0xB, 2, 'Jump'), (0xB, 0, 'Jump (its first frame on the ground)'),
              (0xE, 2, 'Fall'), (0x22, 2, 'EscapeAir'), (0x0, 2, 'any status in the air (situation 2)'),
              (0x0, 1, 'on the ledge (situation 1)'), (0x46, 2, 'Damage in the air'),
              (0x47, 0, 'DamageFly on the ground'), (0x47, 2, 'DamageFly in the air'), (0x48, 2, 'DamageFlyRoll'),
              (0x49, 2, 'WallDamage'), (0x4B, 0, 'floor bounce'), (0x4C, 2, 'DamageFall'),
              (0x4C, 0, 'DamageFall on the ground'), (0x4D, 0, 'DownBound'), (0x4E, 0, 'DownSpot'),
              (0x50, 0, 'DownWait'), (0x54, 0, 'DownStand'), (0x55, 0, 'DownForward / Back'),
              (0x56, 0, 'DownAttack'), (0x57, 0, 'DownDamage'), (0x58, 0, '0x58'), (0x59, 0, 'shield-break launch'),
              (0x5A, 2, 'shield-break tumble'), (0x5B, 0, 'shield-break landing'), (0x64, 0, 'tech in place'),
              (0x65, 0, 'tech roll'), (0x66, 2, 'wall tech'), (0x67, 2, 'wall tech jump'), (0x68, 2, 'ceiling tech')]
    for st, sit, name in resets:
        s.gset('gm_bomb_t', 700)
        got = s.update(st, sit)
        check('%s (0x%X, situation %d): resets (700 -> %d)' % (name, st, sit, got), got == 0)
    s.gset('gm_bomb_t', 700)
    got = s.update(0x5C, 0, n=5)
    check('FuraFuraStart (0x5C, the stand-up after the shield-break landing) on the ground: ticks again', got == 705)
    s.gset('gm_bomb_t', 0)
    nd = len(s.g.damage)
    s.update(0x0, 0, n=1300)
    s.update(0x2C, 0, n=5)
    check('the per-frame update never touches the armor (no DamageModule call)', len(s.g.damage) == nd)
    # the full-charge glow
    s.g.effects.clear()
    s.gset('gm_bomb_t', 1199)
    s.update(0x0, 0, n=3)
    on = [e for _f, e in s.g.effects if e[:2] == (0x1F, 0x19)]
    check('the full-charge glow: requested once at 1200 (EffectModule(0x1f, 0x19))', len(on) == 1, str(on))
    s.update(0x3, 0, n=3)
    on = [e for _f, e in s.g.effects if e[:2] == (0x1F, 0x19)]
    check('  again once in a new status', len(on) == 2)
    s.update(0xB, 2)
    off = [e for _f, e in s.g.effects if e[:2] == (0x20, 0x19)]
    check('  off (EffectModule(0x20, 0x19)) when the charge drops', len(off) == 1)


def walk_checks(s, stick):
    g = s.g
    print('== walking at tilt %.1f with a full charge' % stick)
    s.gset('gm_bomb_t', 1200)
    s.enter_walk(stick)
    g.attacks.clear(), g.sounds.clear(), g.camera.clear(), g.effects.clear()
    step, delay = GW.STEP_FRAMES, GW.DELAY_FRAMES
    plants = (44.0, step + delay + 44.0)
    det, clears, frames = [], [], 0
    tail = 3
    while frames < 3 * GW.n_frames() / stick and tail > 0:
        if len(det) >= 4:
            tail -= 1
        fr = g.frame
        na = len(g.attacks)
        s.walk_frame()
        new = g.attacks[na:]
        if any(a[0] == 0x272C for _f, a in new):
            det.append((fr, frames, boxes(new), s.G('gm_bomb_t')))
        if any(a == (0x2719,) for _f, a in new) and not any(a[0] == 0x272C for _f, a in new):
            clears.append(frames)
        frames += 1
    want = [plants[0], plants[1], plants[0] + 2 * (step + delay), plants[1] + 2 * (step + delay)]
    got = [d[0] for d in det]
    # the frame the plant is crossed: the motion frame read that frame >= the plant, the one before < it
    okp = len(det) == 4 and all(0 <= x - w < 1.0 + 1e-6 for x, w in zip(got, [w % (2 * (step + delay)) for w in want]))
    check('an explosion at each lead-foot plant (motion frames %s, the cycle %d)' % (
        '/'.join('%g' % p for p in plants), 2 * (step + delay)), okp,
        'at motion frames ' + ', '.join('%.2f' % x for x in got))
    if len(det) >= 2:
        b0, b1 = det[0][2], det[1][2]
        check('the first with the full charge (54 % main), the next with none (6 %)',
              abs(b0[0]['dmg'] - 54.0) < 1e-3 and abs(b1[0]['dmg'] - 6.0) < 1e-3,
              '%.2f / %.2f' % (b0[0]['dmg'], b1[0]['dmg']))
        check('the charge is 0 after an explosion and stays 0 in Walk', all(d[3] == 0 for d in det))
        check('three hitboxes each (ids 0 / 1 / 2), 44 words with the op', all(sorted(d[2]) == [0, 1, 2] and
              all(v['n'] == 44 for v in d[2].values()) for d in det))
        gaps = [c - d[1] for d in det for c in clears if 0 < c - d[1] <= 3]
        check('the hitboxes cleared (AttackModule(0x2719)) at the second exec after (out for 2 frames)',
              len(gaps) == len(det) and all(x == 2 for x in gaps), str(gaps))
        sounds = [a for _f, a in g.sounds]
        quakes = [a for _f, a in g.camera if a[0] == 0x3]
        check('sound / quake with each: 0x52 + the POW Block\'s one-shot (7) for the full one, 0x51 + S (3) at no charge',
              sounds[:2] == [(0x2710, 0x52), (0x2710, 0x51)] and quakes[:2] == [(0x3, 7), (0x3, 3)],
              '%s %s' % (sounds[:2], quakes[:2]))
        zs = [round(d[2][0]['z'], 3) for d in det]
        check('v11: centred at the lead foot\'s front: the left toe (%.3f) at step 1\'s plant, the right (%.3f) at step '
              '2\'s, all three hitboxes (Z = Z2), the effect there too' % (6.175, 6.42),
              zs == [6.175, 6.42, 6.175, 6.42] and all(abs(v['z'] - d[2][0]['z']) < 1e-4 and abs(v['z2'] - v['z']) < 1e-4
                                                      for d in det for v in d[2].values()), str(zs))
        fx = [a for _f, a in g.effects if a[:2] == (0x3, 0x1000017)]
        check('the Bomb Explosion effect (0x1000017) with each', len(fx) == len(det))


def table_checks(s):
    print('== the explosion at each charge (written values; the game scales the hitbox sizes by 1.09)')
    print('     charge | hitbox    | dmg   | angle | KBG | FKB | BKB | radius | centre y | ShieldDmg | shield dmg '
          '(x1.19) | KB @0%% (w100)')
    for t in (0, 300, 600, 900, 1200):
        s.gset('gm_bomb_t', t)
        g = s.g
        g.attacks.clear(), g.sounds.clear(), g.camera.clear(), g.effects.clear()
        s.gset('global4', 0x1)
        s.call('gm_bomb_go')
        b = boxes(g.attacks)
        d = design(t)
        for i, name in ((0, 'main'), (1, 'sourspot'), (2, 'windbox')):
            w, v = d[i], b.get(i)
            good = v is not None and abs(v['dmg'] - w['dmg']) < 1e-3 and v['ang'] == w['ang'] and \
                v['kbg'] == w['kbg'] and v['fkb'] == w['fkb'] and v['bkb'] == w['bkb'] and \
                abs(v['r'] - w['r']) < 1e-3 and abs(v['y'] - w['y']) < 1e-3 and v['sd'] == w['sd'] and \
                v['lvl'] == w['lvl'] and v['sd'] >= 0 and v['part'] == 0 and v['bone'] == 0 and v['facing'] == 3 and \
                v['team'] == 0 and abs(v['y2'] - v['y'] - 0.01 * SCALE) < 1e-3 and abs(v['z'] - d['z']) < 1e-3 and \
                abs(v['z2'] - d['z']) < 1e-3
            if i == 2:
                good = good and v['flinchless'] == 1 and v['nohitlag'] == 1 and v['nogfx'] == 1 and \
                    v['shieldable'] == 0
            else:
                good = good and v['effect'] == 5 and v['sfx'] == 0xB and v['type'] == 0xC and v['shieldable'] == 1 \
                    and v['flinchless'] == 0 and v['clang'] == 0 and v['rebound'] == 0
            check('charge %4d: %s as designed' % (t, name), good, '' if good else str(v))
            if v:
                shd = (v['dmg'] + v['sd']) * 1.19
                kb = knockback(v['dmg'], v['kbg'], v['bkb']) if i < 2 else v['fkb']
                print('     %6d | %-9s | %5.1f | %5s | %3d | %3d | %3d | %6.2f | %8.2f | %9d | %6.1f %-9s | %s' % (
                    t, name, v['dmg'], 'Sak.' if v['ang'] == 361 else v['ang'], v['kbg'], v['fkb'], v['bkb'], v['r'],
                    v['y'], v['sd'], shd, '(breaks)' if shd >= 50 and i < 2 else '', '%.0f' % kb if i < 2 else
                    'set %d' % kb))
        snd = [a for _f, a in g.sounds]
        qk = [a for _f, a in g.camera]
        fx = [a for _f, a in g.effects if a[:2] == (0x3, 0x1000017)]
        check('charge %4d: sound 0x%X, quake %d, effect size %.2f at the foot (x %.3f ahead)' % (
            t, d['sound'], d['quake'], d['fx'], d['z']),
              snd == [(0x2710, d['sound'])] and qk == [(0x3, d['quake'])] and len(fx) == 1 and
              abs(i2f(fx[0][8]) - d['fx']) < 1e-3 and abs(i2f(fx[0][2]) - d['z']) < 1e-4,
              '%s %s %s' % (snd, qk, [(i2f(x[2]), i2f(x[8])) for x in fx]))
        check('charge %4d: the charge is 0 after it' % t, s.G('gm_bomb_t') == 0)


def armor_checks(s, stick):
    g = s.g
    print('== the walking armor (tilt %.1f)' % stick)
    s.gset('gm_bomb_t', 0)
    s.call('func_768')                       # out of any earlier walk
    s.enter_walk(stick)
    nd = len(g.damage)
    # Walk's first frame: the exec at motion frame 0, before the first stride has moved him
    s.update(0x1)
    s.call('gm_walk_exec')
    check('Walk\'s first exec (motion frame 0, not moved yet): no armor call', len(g.damage) == nd,
          str(g.damage[nd:]))
    check('  a 17 % hit there flinches', g.flinches(17.0))
    g.frame += stick
    step, delay = GW.STEP_FRAMES, GW.DELAY_FRAMES
    seen = {}
    while g.frame < 2 * (step + delay) + 10 - 1:
        s.walk_frame()
        fr = g.frame
        ph = 'first stride' if fr < step else 'pause' if fr < step + delay else 'second step' if fr < 2 * step + delay \
            else 'second pause'
        seen.setdefault(ph, []).append((g.flinches(17.0), g.flinches(18.0)))
        if fr >= 2 * (step + delay) - 2:
            break
    calls = [a for _f, a in g.damage[nd:]]
    check('one armor call in the whole walk: DamageModule(0xB, 3, 17.99) at the first movement',
          len(calls) == 1 and calls[0][:2] == (0xB, 3) and abs(i2f(calls[0][2]) - 17.99) < 1e-4, str(calls))
    for ph in ('first stride', 'pause', 'second step', 'second pause'):
        v = seen.get(ph, [])
        check('  %s: a 17 %% hit doesn\'t flinch, an 18 %% hit does (%d frames)' % (ph, len(v)),
              v and all(not a and b for a, b in v))
    s.call('func_768')
    check('leaving Walk (its exit): DamageModule(0xB, 0, 0): a 17 % hit flinches again',
          g.damage[-1][1][:2] == (0xB, 0) and g.flinches(17.0))
    nd = len(g.damage)
    s.enter_walk(stick)
    s.update(0x1)
    s.call('gm_walk_exec')
    check('a new walk (init again): no armor before the first stride moves him; 17 % flinches',
          len(g.damage) == nd and g.flinches(17.0))
    g.frame += stick
    s.walk_frame()
    check('  on from the first movement', not g.flinches(17.0) and g.flinches(18.0))
    s.call('func_768')


def pre_checks(s):
    g = s.g
    print('== the pre scripts')
    for name, label, want in (('func_698', 'Walk', 2), ('func_699', 'WalkBrake', 2), ('func_700', 'Dash', None)):
        g.status5.clear(), g.status2713.clear()
        s.call(name, [0, 0, 0] if name == 'func_698' else [])
        st = g.status5[-1] if g.status5 else None
        if want is None:
            check('%s: ground correction unchanged (3: runs off edges into the air run)' % label,
                  st is not None and st[3] == 3, str(st))
        else:
            check('%s: ground correction %d (cliff stop: he stops at the edge of the ground he\'s on)' % (label, want),
                  st is not None and st[1] == 0 and st[2] == 0xF and st[3] == want, str(st))
        if name == 'func_698':
            d = g.status2713[-1] if g.status2713 else None
            check('Walk: attack log (StatusModule(0x2713)\'s 6th value) 0: the game\'s attack power 1.0, never staled',
                  d is not None and d[6] == 0, str(d))


# ---------------------------------------------------------------- v11: the shields an explosion hits
# The game's formulas (README "GigaMac v9", addresses there): hitlag on a shield (0x02C2678C via 0x02E358E0 / the
# attacker's 0x02E3691C): int((damage x 0.3846154 + 5) x hitlag mul), at most 30 (battle_object 35 - 37); the shield
# stun (the shielder's func_460): int(damage x 0.58 + 4) (common 0x20000CC / 0x20000CD), counted down by func_415 in
# frames out of hitstop, func_414 leaving guard damage when it is 0; the pushback (func_460): min(that unrounded x 0.09,
# 1.3) (0x20000D0 / 0x20000D1) the way the side function gives (-(0x100000C)), energy 4 type 0xB (0x02E83EFC: brake =
# its ground_brake (fighter_param 7) x common 0x2000121 (1.0)); shield damage (damage + ShieldDamage) x 1.19 against 50.
# v11 (README "GigaMac v11"): every shield hit gets STUN frames and a slide of PUSH_D, written in its hitlag.
STUN, PUSH_D = 39, 22.0         # gm_bomb_stun(), gm_bomb_push_d() (v24: 44 -> 39 with the walk's 5-frame shorter delays)
NEAR = 12.0                     # "right next to": centres this far apart (his chest's front vs a mid-size body)
FOOT1, FOOT2 = 6.175, 6.42      # gm_bomb_foot1 / 2: the lead toe's front ahead of TransN at the plants (44 / 114)
VGUARD = 2.0                    # common 0x200030F: a guard status's cliff stop is off while energy 4 is faster (0x02E780F0)
VMAX = VGUARD * 0.9             # gm_bomb_vmax(): the slide's speed at most (v9: 3.0)
WIND_SAFE = 37                  # v10: gm_bomb_wind_safe(), the windbox's set knockback while a shield is in its reach
MARIO_SHIELD = 9.24 * (0.15 + 1.05 * 0.85)   # fighter_param 0x2D (x full-HP size, func_456)
# ground_brake (fighter_param 7) per fighter kind in the installed fighter_param.bin (GigaMac v8's package)
BRAKES = [0.045, 0.064, 0.045, 0.045, 0.0529, 0.064, 0.0585, 0.0426, 0.0493, 0.06, 0.11, 0.01, 0.05, 0.0546, 0.068,
          0.0577, 0.054, 0.06, 0.055, 0.06, 0.068, 0.065, 0.07, 0.055, 0.0505, 0.07, 0.06, 0.0484, 0.0484, 0.044, 0.0736,
          0.06, 0.0547, 0.04, 0.06, 0.0718, 0.045, 0.055, 0.0505, 0.068, 0.06, 0.07, 0.06, 0.068, 0.055, 0.045, 0.045,
          0.044, 0.045, 0.045, 0.06, 0.04, 0.06, 0.045, 0.06, 0.055, 0.21, 0.065, 0.067, 0.06, 0.07, 0.0736, 0.045, 0.064,
          0.045, 0.045, 0.054, 0.0513, 0.043, 0.05, 0.0396, 0.05625, 0.045, 0.07]
MARIO = 0x3


def hitlag(dmg):
    return min(30, int(dmg * 0.3846154 + 5.0))


def nat_stun(dmg):
    return int(dmg * 0.58 + 4.0)


def nat_push(dmg):
    return min((dmg * 0.58 + 4.0) * 0.09, 1.3)


def v0_for(b):
    """the speed that slides PUSH_D under brake b (move, then brake), at most VMAX"""
    return min(VMAX, (math.sqrt(b * b + 8.0 * b * PUSH_D) - b) / 2.0)


def slide(v, b, frames=10 ** 6):
    """how far energy 4 at speed v moves under brake b in so many frames (a frame moves, then brakes)"""
    d, n = 0.0, 0
    while v > 0 and n < frames:
        d += v
        v = max(0.0, v - b)
        n += 1
    return d, n


def walk_dist(f):
    """his displacement from motion frame 0 to f (unwrapped): tools/gigamac_walk.py body_z x scale"""
    c = GW.cycle()
    k = int(f // c)
    u = (f - c * k) / GW.STEP_FRAMES
    return GW.STEP_DIST * (k + 1 if u >= 1 else k + GW.ease(u))


class World(Game):
    """Game + another fighter (slot 1; Giga Mac is slot 0) for the position variables, MathF, PostureModuleF"""
    def __init__(self, params):
        Game.__init__(self, params)
        self.w[0x20000CC], self.w[0x20000CD] = 0.58, 4.0
        self.x, self.y, self.lr, self.hs = 0.0, 0.0, 1.0, False
        self.v = dict(x=30.0, y=0.0, lr=-1.0, status=0x1C, hs=0, stun=0, vx=0.0, kind=MARIO, here=True,
                      edge=None, fell=None, vmax=0.0, btn=0.0, sit=0.0)
        self.writes = []          # (frame, 'stun' / 'speed', value) of q 7 on slot 1
        self.t = 0
        self.his_edge = None      # v10: his own floor's end (his Walk's cliff stop holds him there), along his facing

    def brake(self):
        k = self.v['kind']
        return BRAKES[k] if 0 <= k < len(BRAKES) else 0.045

    def sys(self, sid, a):
        f = i2f
        v = self.v
        if sid == 0xA:                                             # MathF
            if a[0] == 0:
                return f2i(math.sqrt(max(0.0, f(a[1]))))
            if a[0] == 1:
                return f2i(math.atan2(f(a[1]), f(a[2])))
            if a[0] == 4:
                return f2i(math.cos(f(a[1])))
            if a[0] == 5:
                return f2i(math.sin(f(a[1])))
        if sid == 0x15 and len(a) == 1:                            # PostureModuleF(0 lr / 1 x / 2 y / 3 z)
            return f2i({0: self.lr, 1: self.x, 2: self.y, 3: 0.0}[a[0]])
        if sid == 0x17 and len(a) == 2 and a[0] == 0 and 0x0F000000 <= a[1] < 0x0F000400:
            i = a[1]
            if 0x0F000380 <= i < 0x0F0003C0:
                return f2i(self.w.get(i, 0.0))
            slots = {0: (self.x, self.y, 0.0, self.lr), 1: (v['x'], v['y'], 0.0, v['lr'] if v['here'] else 0.0)}
            if 0x0F000020 <= i < 0x0F000040:
                sl, n = divmod(i - 0x0F000020, 4)
                return f2i(slots[sl][n] if sl in slots else 0.0)
            if i == 0x0F000043:
                return f2i(1.0 if self.hs else 0.0)
            if i == 0x0F00005B + 8:                                # slot 1 (target 4): hitstop
                return f2i(1.0 if v['hs'] > 0 else 0.0)
            if i == 0x0F0000A0 + 8 * 4 + 2:                        # slot 1: status
                return f2i(float(v['status']))
            if i == 0x0F0000A0 + 8 * 4 + 5:                        # slot 1: fighter kind
                return f2i(float(v['kind']))
            if i == 0x0F0000A0 + 8 * 3 + 2:                        # slot 0 (him): Walk
                return f2i(1.0)
            if i == 0x0F000100 + 0x20 * 4 + 3:                     # slot 1: shield button held
                return f2i(v['btn'])
            if i == 0x0F000100 + 0x20 * 4 + 0x16:                  # slot 1: situation
                return f2i(v['sit'])
            return f2i(0.0)
        if sid == 0x16 and len(a) == 3 and a[0] == 0 and 0x0F000000 <= a[2] < 0x0F000400:
            i, val = a[2], f(a[1])
            if 0x0F000380 <= i < 0x0F0003C0:
                self.w[i] = val
            elif i == 0x0F0000A0 + 8 * 4 + 7:                      # slot 1: q 7
                if val >= 1000.0:
                    v['stun'] = int(val - 1000.0)
                    self.writes.append((self.t, 'stun', v['stun'], v['hs']))
                else:
                    v['vx'] = val
                    self.writes.append((self.t, 'speed', val, v['hs']))
            elif 0x0F0000A0 <= i < 0x0F000100 and (i - 0x0F0000A0) % 8 == 7:
                self.writes.append((self.t, 'other', i, 0))
            return 0
        return Game.sys(self, sid, a)

    def victim_frame(self):
        """the shielder's update: hitstop, else func_415's count down, its energy 4 (speed, then the brake), func_414.
        Its floor ends at v['edge'] (None: no end): the guard statuses' cliff stop (ground correction 2) holds it there
        unless its energy 4 is faster than common 0x200030F (2.0: GroundModule vt +0x5E4 0x02E780F0, asked each frame by
        the correction update 0x02C3443C); then it leaves the floor: GuardDamage's func_414 -> MissFoot 0x7D (fell)"""
        v = self.v
        if v['status'] != 0x1E:
            return
        if v['hs'] > 0:
            v['hs'] -= 1
            return
        if v['stun'] > 0:
            v['stun'] -= 1
        v['vmax'] = max(v['vmax'], abs(v['vx']))
        nx = v['x'] + v['vx']
        e = v['edge']
        if e is not None and (nx - e) * math.copysign(1.0, v['vx'] or 1.0) > 0 and (v['x'] - e) * (nx - e) <= 0:
            if abs(v['vx']) > self.w[0x200030F]:
                v['fell'], v['status'], v['x'] = self.t, 0x7D, nx     # off the edge: MissFoot (the edge slip)
                return
            nx = e                                                     # the cliff stop: held at the floor's end
        v['x'] = nx
        sp = abs(v['vx']) - self.brake()
        v['vx'] = math.copysign(sp, v['vx']) if sp > 0 else 0.0
        if v['stun'] == 0:
            v['status'] = 0x1C        # Guard (shield held): it can act from the next frame


def shield_run(path, cpath, p, charge, x0, stick=1.0, order='gm', kind=MARIO, stop_at=None, frames=420, edge=None,
               his_edge=None, y=0.0):
    """Giga Mac walks from motion frame 0 with this charge; the opponent (fighter kind `kind`) shields x0 in front of his
    centre (centre to centre) when his lead foot plants. Returns a dict: the hitbox that hit its shield (or None; the
    explosion is centred at the lead toe's front), hitlag, the q 7 writes, its slide, the frame it can act (first frame
    out of guard damage), his arrival (first frame his centre is NEAR or less from its), the gaps. edge = how far past
    where it stood when hit its floor ends (None: none), his_edge = where his own floor ends, from where it stood when
    hit (default: the same floor, the same end); 'fell' the frame it left the floor. y: both on a floor that high."""
    s = Sim(path, cpath, p)
    g = World(p)
    s.vm.game = s.g = g
    v = g.v
    g.y = v['y'] = y
    v['x'], v['kind'] = x0, kind
    s.gset('gm_bomb_t', charge)
    s.enter_walk(stick)
    out = dict(hit=None, act=None, arr=None, plant2=None, gap_act=None, gap_plant2=None, writes=None)
    unw, gm_hs, t, plants = 0.0, 0, 0, 0
    while t < frames:
        g.t = t
        g.x = walk_dist(unw)
        if g.his_edge is not None and g.x > g.his_edge:
            g.x = g.his_edge                            # his Walk's cliff stop (v8): he steps in place there
        gap = v['x'] - g.x
        if out['hit'] is not None and gap > NEAR + 1.0:
            out['away'] = True                          # pushed away from him (a shield hit close starts nearer)
        if out['arr'] is None and out.get('away') and gap <= NEAR:
            out['arr'], out['arr_f'] = t, g.frame
        if out['arr'] is None and out['hit'] is not None and gap <= NEAR and v['hs'] == 0 and t > out['t_hit'] and \
                v['vx'] == 0.0:
            out['arr'], out['arr_f'] = t, g.frame       # held at its edge (or stopped short) and he is next to it
        if v['status'] != 0x1E and out['hit'] is not None and out['act'] is None and v['hs'] == 0 and v.get('was') == 0x1E:
            out['act'], out['gap_act'], out['x_act'] = t, gap, v['x']
        v['was'] = v['status']
        g.hs = gm_hs > 0
        if order == 'victim':
            g.victim_frame()
        s.update(0x1)                                   # his per-frame hook (charge, glow, the shield tracker)
        new = []
        if gm_hs > 0:
            gm_hs -= 1
        else:
            na, before, nch = len(g.attacks), len(g.rates), len(g.changes)
            f0 = g.frame
            s.call('gm_walk_exec')
            new = [a for _f, a in g.attacks[na:] if a[0] == 0x272C]
            if not any(a[1] == 0 for a in new):
                new = []                                # the windbox made again alone (capped) isn't a plant
            rate = g.rates[-1] if len(g.rates) > before else 1.0
            g.frame = g.changes[-1][1] if len(g.changes) > nch else g.frame + rate
            unw += g.frame - f0 if g.frame >= f0 else GW.n_frames() - f0 + g.frame
        if order == 'gm':
            g.victim_frame()
        if new:
            plants += 1
            b = boxes([(0, a) for a in new])
            if plants == 2:
                out['plant2'], out['gap_plant2'] = t, v['x'] - g.x
                out['plant2_status'] = v['status']
                out['plant2_reach'] = (b[0]['r'], b[1]['r'], b[2]['r'])
            if plants == 1:
                v['x'] = g.x + x0 * g.lr                    # it shields x0 in front of him when his foot plants
                cx = g.x + b[0]['z'] * g.lr                 # the explosion's centre: the lead toe's front
                d = abs(v['x'] - cx)
                out['cx'], out['z'] = cx - g.x, b[0]['z']
                hit = 0 if d <= b[0]['r'] + MARIO_SHIELD else 1 if d <= b[1]['r'] + MARIO_SHIELD else None
                if hit is not None:
                    dmg, sd = b[hit]['dmg'], b[hit]['sd']
                    out.update(hit=hit, dmg=dmg, sd=sd, shield=(dmg + sd) * 1.19, hl=hitlag(dmg),
                               stun=nat_stun(dmg), push=nat_push(dmg), x_hit=v['x'], t_hit=t)
                    if (dmg + sd) * 1.19 >= 50.0:
                        out['breaks'] = True
                        return out
                    v.update(status=0x1E, hs=hitlag(dmg), stun=nat_stun(dmg), vx=nat_push(dmg) * g.lr)
                    gm_hs = hitlag(dmg)
                    if edge is not None:
                        v['edge'] = v['x'] + edge * g.lr
                    if edge is not None or his_edge is not None:
                        g.his_edge = v['edge'] if his_edge is None else v['x'] + his_edge * g.lr
        if stop_at is not None and t == stop_at:
            out['stop_writes'] = len(g.writes)
            s.update(0x2)                               # he leaves Walk (WalkBrake)
            for _k in range(80):                        # the shield goes on alone
                t += 1
                g.t = t
                s.update(0x2)
                g.victim_frame()
                if v['status'] != 0x1E and out['act'] is None and v['fell'] is None:
                    out['act'] = t + 1
            out['after_stop'] = g.writes[out['stop_writes']:]
            out['writes'] = g.writes
            out['fell'], out['vmax'], out['x_end'] = v['fell'], v['vmax'], v['x']
            return out
        t += 1
        if out['arr'] is not None and out['act'] is not None and out['plant2'] is not None and v['vx'] == 0.0:
            break
    out['writes'] = g.writes
    out['x_end'] = v['x']
    out['mask'] = s.G('gm_bomb_mask')
    out['fell'], out['vmax'] = v['fell'], v['vmax']
    return out


def outcome(o):
    """(stun written, speed written, the slide (where it stopped - where it was hit), act - the hitlag's end)"""
    st = sorted({w[2] for w in o['writes'] if w[1] == 'stun'})
    sp = sorted({round(w[2], 6) for w in o['writes'] if w[1] == 'speed'})
    return st, sp, o['x_end'] - o['x_hit'], (o['act'] - o['t_hit'] - o['hl']) if o['act'] is not None else None


def quake_checks(path, cpath, p):
    print('== v11: the screen shake (CameraModule(0x3, kind)) and the full-charge glow')
    src = open(cpath).read()
    bad = [ln.strip() for ln in src.splitlines() if 'CameraModule(0x3, 0x1)' in ln or 'CameraModule(0x3, 0x2)' in ln
           or 'CameraModule(0x3, 1)' in ln or 'CameraModule(0x3, 2)' in ln]
    check('no continuous quake (kind 1: vanilla always stops it with QUAKE_STOP(1); kind 2: unused) asked anywhere in '
          'the source', not bad, str(bad))
    s = Sim(path, cpath, p)
    kinds = {}
    for t in range(0, 1201):
        s.gset('gm_bomb_t', t)
        kinds.setdefault(s.call('gm_bomb_quake'), []).append(t)
    check('gm_bomb_quake(): one-shot kinds only, by size: %s' % ', '.join(
        '%d for %d - %d' % (k, min(v), max(v)) for k, v in sorted(kinds.items())),
        sorted(kinds) == [3, 4, 5, 6, 7] and kinds[3][-1] == 299 and kinds[4][-1] == 599 and kinds[5][-1] == 899 and
        kinds[6][-1] == 1199 and kinds[7] == [1200])
    # a walk with several explosions, then every other status his charge passes through, a KO and his rebirth: one
    # quake per explosion, nothing else ever asks for or stops one
    s = Sim(path, cpath, p)
    g = s.g
    s.gset('gm_bomb_t', 700)
    s.enter_walk(1.0)
    n_ex = 0
    for _k in range(int(3 * GW.n_frames())):
        na = len(g.attacks)
        s.walk_frame()
        if any(a[0] == 0x272C and a[1] == 0 for _f, a in g.attacks[na:]):
            n_ex += 1
    s.call('func_768')
    for st, sit, n in ((0x0, 0, 1300), (0x3, 0, 30), (0xB, 2, 5), (0xE, 2, 60), (0x4C, 2, 30), (0x0, 2, 200),
                       (0x0, 0, 1300), (0x47, 2, 20), (0x0, 0, 40)):
        s.update(st, sit, n)                            # Wait to the full glow, a jump, a KO (tumble, off), rebirth
    cam = [a for _f, a in g.camera if a[0] not in (0x0, 0x1)]  # (0 / 1: Walk's init / exit, Little Mac's own camera)
    check('%d explosions over 3 walk loops (charge 700 first), then Wait / Dash / Jump / Fall / a KO / rebirth: one '
          'quake per explosion, all one-shot, no other camera call (no stop needed, none made): %s' % (n_ex, cam),
          n_ex >= 4 and len(cam) == n_ex and all(a[0] == 0x3 and 3 <= a[1] <= 7 for a in cam))
    fx = [e for _f, e in g.effects if e[:2] in ((0x1F, 0x19), (0x20, 0x19))]
    on = [e for e in fx if e[0] == 0x1F]
    off = [e for e in fx if e[0] == 0x20]
    check('the full-charge glow (EffectModule(0x1f, 0x19)) on at each full charge and off (0x20) each time the charge '
          'drops (the jump, the KO\'s air statuses): %d on, %d off, ending off' % (len(on), len(off)),
          len(on) >= 2 and len(off) >= 2 and fx[-1][0] == 0x20 and s.G('gm_bomb_cue_s') == -1)


def shield_checks(path, cpath, p, fpath):
    print('== v11: an explosion on a shield: %d frames of stun and a %.0f slide every time ("next to" = centres %g '
          'apart)' % (STUN, PUSH_D, NEAR))
    s = Sim(path, cpath, p)
    s.vm.game = s.g = World(p)
    check('gm_bomb_stun() = %d, gm_bomb_push_d() = %g, gm_bomb_vmax() = %.2f' % (STUN, PUSH_D, VMAX),
          s.call('gm_bomb_stun') == STUN and abs(i2f(s.call('gm_bomb_push_d')) - PUSH_D) < 1e-5 and
          abs(i2f(s.call('gm_bomb_vmax')) - VMAX) < 1e-5)
    # the brake table against the installed fighter_param.bin (when given) and the test's copy
    got = [i2f(s.call('gm_bomb_brake', [k])) for k in range(len(BRAKES))]
    ref = BRAKES
    if fpath:
        ref = []
        for k in range(len(BRAKES)):
            out = subprocess_get(fpath, k)
            ref.append(out)
    check('gm_bomb_brake(kind): every kind 0 - 0x49 the installed ground_brake (%s)' % (
        'read from ' + os.path.basename(fpath) if fpath else 'the test\'s copy'),
        all(abs(a - b) < 1e-6 for a, b in zip(got, ref)),
        str([(k, a, b) for k, (a, b) in enumerate(zip(got, ref)) if abs(a - b) >= 1e-6]))
    check('  a kind past the table (0x4A, -1): 0.045', abs(i2f(s.call('gm_bomb_brake', [0x4A])) - 0.045) < 1e-6 and
          abs(i2f(s.call('gm_bomb_brake', [-1 & 0xFFFFFFFF])) - 0.045) < 1e-6)
    print('     the slide per fighter (energy 4 at v0, braked by its ground_brake a frame; the speed under the guard '
          'cliff stop\'s %.1f): ground_brake | v0 | slide | frames to stop | kinds' % VGUARD)
    rows = {}
    for k, b in enumerate(ref):
        rows.setdefault(round(b, 6), []).append(k)
    names_ = list(__import__('fighter_param').KINDS) + ['supamario', 'edge', 'gaogaen', 'pickel', 'brave',
                                                         'pzenigame', 'master', 'cementoss', 'gigamac']
    spread = []
    for b in sorted(rows):
        v = i2f(s.call('gm_bomb_v0', [f2i(b)]))
        d, n = slide(v, b)
        dn, _ = slide(v, b, STUN)
        spread.append((b, v, d, n, dn))
        print('     %.4f | %.3f | %5.2f%s | %2d | %s' % (b, v, d, '' if n <= STUN else ' (%.2f by the stun\'s end)' % dn,
                                                   n, ' '.join(names_[k] for k in rows[b])))
    usual = [r for r in spread if 0.03 <= r[0] <= 0.08]
    check('the slide is %.0f +- 0.1 for every ground_brake 0.03 - 0.08 (%d values, %.4f - %.4f), the speed %.2f - %.2f '
          '(< %.1f), stopped within the stun' % (PUSH_D, len(usual), usual[0][0], usual[-1][0], min(r[1] for r in usual),
                                                 max(r[1] for r in usual), VMAX),
          all(abs(r[2] - PUSH_D) <= 0.1 and r[1] <= VMAX + 1e-6 and r[3] <= STUN for r in usual))
    check('  the formula: v0 = (-b + sqrt(b^2 + 8 b d)) / 2 (move, then brake), capped at %.1f' % VMAX,
          all(abs(r[1] - v0_for(r[0])) < 1e-4 for r in spread))
    # the timing table
    print('     the timing table (Mario shielding x0 in front of his centre when his left foot plants; the explosion '
          'centred %.3f in front; frames from the walk\'s start; "acts": its first frame out of guard damage; '
          '"arrives": his first frame %g from it; both update orders)' % (FOOT1, NEAR))
    print('     tilt | charge | x0 | hitbox | hitlag | stun set | speed | slide | acts | arrives (his motion frame) | '
          'arrive - act | gap when it acts')
    table = []
    for stick in (1.0, 0.5):
        for charge in (0, 300, 600, 660, 899):
            r_sour = (4.5 + (47.0 - 4.5) * charge / 1200.0) * 1.35 * FIT
            for x0 in sorted({1.0, 6.0, NEAR, 20.0, 30.0, 45.0, round(FOOT1 + r_sour + MARIO_SHIELD - 0.5, 1)}):
                if abs(x0 - FOOT1) > r_sour + MARIO_SHIELD:
                    continue
                res = [shield_run(path, cpath, p, charge, x0, stick, order) for order in ('gm', 'victim')]
                o = res[0]
                if o['hit'] is None:
                    continue
                if o.get('breaks'):
                    print('     %.1f | %4d | %4.1f | %s | shield breaks ((%.1f + %d) x 1.19 = %.1f)' % (
                        stick, charge, x0, 'main' if o['hit'] == 0 else 'sour', o['dmg'], o['sd'], o['shield']))
                    continue
                d = [r['arr'] - r['act'] if r['arr'] is not None and r['act'] is not None else None for r in res]
                st, sp, sl, ac = outcome(o)
                print('     %.1f | %4d | %4.1f | %s | %2d | %s | %.4f | %5.2f | %3s | %3s (%5.1f) | %s | %5.1f' % (
                    stick, charge, x0, 'main' if o['hit'] == 0 else 'sour', o['hl'], st, sp[0] if sp else -1, sl,
                    o['act'], o['arr'], o.get('arr_f', -1), '/'.join(str(x) for x in d),
                    o['gap_act'] if o['gap_act'] is not None else float('nan')))
                table.append((stick, charge, x0, d, res))
    allr = [r for row in table for r in row[4]]
    outs = [outcome(r) for r in allr]
    check('every shield hit below a break (%d cases x 2 orders: charges, distances, full / half tilt): stun %d written, '
          'and only that' % (len(table), STUN), table and all(o[0] == [STUN] for o in outs))
    check('  one speed written, v0 = %.4f (Mario, ground_brake 0.045), along his facing, only in its hitlag' % v0_for(0.045),
          all(len(o[1]) == 1 and abs(o[1][0] - v0_for(0.045)) < 1e-5 for o in outs) and
          all(w[3] > 0 for r in allr for w in r['writes'] if w[1] in ('stun', 'speed')))
    check('  the slide %.1f (+- 0.05) and it acts %d frames after its hitlag every time' % (PUSH_D, STUN + 1),
          all(abs(o[2] - PUSH_D) < 0.05 and o[3] == STUN + 1 for o in outs),
          str(sorted({(round(o[2], 2), o[3]) for o in outs})))
    typ = [row for row in table if row[0] == 1.0 and row[2] == NEAR]
    check('typical contact (centres %g apart, full tilt; every charge that hits): he arrives 3 - 5 frames after it can '
          'act (%s)' % (NEAR, ', '.join('%d: %s' % (r[1], '/'.join(map(str, r[3]))) for r in typ)),
          typ and all(x is not None and 3 <= x <= 5 for r in typ for x in r[3]))
    check('  he gets there in his next stride, before its plant (motion frame 73 - 114: %s)' % ', '.join(
          '%.1f' % r[4][0]['arr_f'] for r in typ), all(73.0 <= r[4][0]['arr_f'] < 114.0 for r in typ))
    # other fighters: the same stun, their own v0, the same slide
    for k in (0x1E, 0x46, 0xA, 0xB, 0x38):
        o = shield_run(path, cpath, p, 300, NEAR, 1.0, 'gm', kind=k)
        st, sp, sl, ac = outcome(o)
        b = BRAKES[k]
        dd, _n = slide(v0_for(b), b, STUN)
        check('%s (ground_brake %.4f): stun %s, speed %s (v0 %.3f), slide %.2f (%s), acts %s after its hitlag' % (
            names_[k], b, st, ['%.4f' % x for x in sp], v0_for(b), sl, 'the full %.0f' % PUSH_D if abs(dd - PUSH_D) < 0.1
            else 'by the stun\'s end: its slide is slower than the stun' if b < 0.03 else 'capped at %.1f' % VMAX, ac),
            st == [STUN] and len(sp) == 1 and abs(sp[0] - v0_for(b)) < 1e-5 and ac == STUN + 1 and abs(sl - dd) < 0.05)
    # what isn't tracked
    for what, setup in (('behind him', dict(x=-15.0)), ('on a platform above (12 up)', dict(x=20.0, y=12.0))):
        s2 = Sim(path, cpath, p)
        g = World(p)
        s2.vm.game = s2.g = g
        g.v.update(setup)
        g.v.update(status=0x1E, hs=10)
        s2.gset('gm_bomb_t', 300)
        s2.enter_walk(1.0)
        s2.call('gm_bomb_go')
        for _k in range(4):
            s2.update(0x1)
        check('a shield %s is not tracked (the game\'s own stun / pushback)' % what, s2.G('gm_bomb_mask') == 0 and
              not any(w[1] in ('stun', 'speed') for w in g.writes))
    s2 = Sim(path, cpath, p)
    g = World(p)
    s2.vm.game = s2.g = g
    g.v.update(x=20.0, status=0x1E, hs=0)
    s2.gset('gm_bomb_t', 300)
    s2.enter_walk(1.0)
    s2.call('gm_bomb_go')
    for _k in range(6):
        s2.update(0x1)
    check('a fighter already in guard damage, out of hitlag (not this explosion\'s hit), is not tracked',
          s2.G('gm_bomb_mask') == 0 and not g.writes)
    # between his body and his foot: tracked, pushed forward (facing restriction 3)
    o = shield_run(path, cpath, p, 300, 3.0, 1.0, 'gm')
    st, sp, sl, ac = outcome(o)
    check('a shield between his centre and the explosion\'s (3 in front, the toe at %.2f): tracked, slid %.1f forward '
          '(away from him), stun %s' % (FOOT1, sl, st), st == [STUN] and abs(sl - PUSH_D) < 0.05)
    # he stops walking: nothing more written; the stun and the slide go on as set
    for when in (48 + 2, 48 + 11 + 5):
        o = shield_run(path, cpath, p, 300, NEAR, 1.0, 'gm', stop_at=when)
        st, sp, sl, ac = outcome(o)
        late = [w for w in o['after_stop'] if w[1] in ('stun', 'speed') and w[3] == 0]
        check('he stops walking %d frames after the plant (%s its hitlag): no write once it is out of hitlag, stun %s, '
              'slide %.2f, acts %s after its hitlag' % (when - 48, 'in' if when - 48 < o['hl'] else 'after', st, sl, ac),
              not late and st == [STUN] and abs(sl - PUSH_D) < 0.05 and ac == STUN + 1)
    return table


def subprocess_get(fpath, k):
    import subprocess
    out = subprocess.run([sys.executable, os.path.join(HERE, 'fighter_param.py'), 'get', fpath, str(k),
                          'ground_brake'], check=True, capture_output=True, text=True).stdout
    return float(out.strip().splitlines()[-1].split('=')[1])


# ---------------------------------------------------------------- v10: no shield pushed off an edge
def set_kb(wbkb, weight, kbg=100, bkb=0, rage=1.0):
    """Smash 4's set knockback (weight-based: the damage term is wbkb), x rage"""
    return ((((wbkb * 10.0 / 20.0) + 1.0) * 1.4 * 200.0 / (weight + 100.0) + 18.0) * kbg / 100.0 + bkb) * rage


def edge_checks(path, cpath, p):
    print('== v10 / v11: no shield pushed off an edge (its floor ends E past where it stood when hit; the guard statuses\' '
          'cliff stop holds it while its energy 4 is %.1f or slower, common 0x200030F: 0x02E780F0)' % VGUARD)
    s = Sim(path, cpath, p)
    s.vm.game = s.g = World(p)
    check('gm_bomb_vmax() = %.2f (0.9 x the game\'s %.1f), gm_bomb_wind_safe() = %d' % (VMAX, VGUARD, WIND_SAFE),
          abs(i2f(s.call('gm_bomb_vmax')) - VMAX) < 1e-4 and s.call('gm_bomb_wind_safe') == WIND_SAFE)
    for sp, want in ((3.0, True), (2.05, True), (VMAX, False), (1.3, False)):
        g = World(p)
        g.v.update(x=0.0, edge=1.0, status=0x1E, stun=20, vx=sp)
        for _k in range(5):
            g.victim_frame()
        check('the model: a shield 1 from its floor\'s end at speed %.2f %s' % (sp, 'goes off (MissFoot)' if want else
              'is held at the end'), (g.v['fell'] is not None) == want and (want or g.v['x'] == 1.0))
    print('     edge table (Mario shielding x0 in front; its floor ends E past where it was hit, his too: the same floor): '
          'tilt | charge | x0 | E | held at | top speed | fell | acts after its hitlag | arrives - acts (gm / victim first)')
    rows = []
    for stick in (1.0, 0.5):
        for charge in (0, 300, 600):
            for x0 in (1.0, 12.0, 20.0):
                for e in (0.0, 6.0, 20.0, 40.0):
                    res = [shield_run(path, cpath, p, charge, x0, stick, order, edge=e) for order in ('gm', 'victim')]
                    o = res[0]
                    if o['hit'] is None or o.get('breaks'):
                        continue
                    d = [r['arr'] - r['act'] if r['arr'] is not None and r['act'] is not None else None for r in res]
                    print('     %.1f | %4d | %4.1f | %4.1f | %6.2f | %.2f | %s | %s | %s' % (
                        stick, charge, x0, e, o['x_end'] - o['x_hit'], max(r['vmax'] for r in res),
                         'no' if all(r['fell'] is None for r in res) else 'YES', outcome(o)[3],
                        '/'.join(str(x) for x in d)))
                    rows.append((stick, charge, x0, e, res))
    check('no shield leaves its floor (%d cases x 2 orders): top speed %.2f at most; stopped at the end (E < %.0f) or '
          'after the whole slide' % (len(rows), VMAX, PUSH_D),
          rows and all(r['fell'] is None and r['vmax'] <= VMAX + 1e-4 and
                       abs(r['x_end'] - r['x_hit'] - min(e, PUSH_D)) < 0.05 for (_s, _c, _x, e, res) in rows
                       for r in res))
    check('  the stun the same at every edge (%d written, it acts %d frames after its hitlag)' % (STUN, STUN + 1),
          all(outcome(r)[0] == [STUN] and outcome(r)[3] == STUN + 1 for row in rows for r in row[4]))
    # the game's own pushback alone (when it isn't tracked): 1.3 at most, held
    g = World(p)
    g.v.update(x=0.0, edge=0.5, status=0x1E, stun=30, vx=nat_push(54.0))
    for _k in range(30):
        g.victim_frame()
    check('the game\'s own pushback (at most %.1f, func_460\'s cap 0x20000D1) is held at the end' % nat_push(54.0),
          g.v['fell'] is None and g.v['x'] == 0.5)
    # a platform (both on it, 30 up): the same
    o = shield_run(path, cpath, p, 300, 12.0, 1.0, 'gm', edge=6.0, y=30.0)
    check('on a platform (both 30 up), its end 6 on: held there, the same stun',
          o['fell'] is None and abs(o['x_end'] - o['x_hit'] - 6.0) < 1e-3 and outcome(o)[0] == [STUN] and
          outcome(o)[3] == STUN + 1, '%s' % (outcome(o),))
    # his own floor ends first (he steps in place at its end): nothing changes for the shield
    o = shield_run(path, cpath, p, 300, 12.0, 1.0, 'gm', his_edge=8.0, frames=200)
    check('his floor ends before he reaches it: the same stun and slide (%s)' % (outcome(o),),
          outcome(o)[0] == [STUN] and abs(outcome(o)[2] - PUSH_D) < 0.05 and outcome(o)[3] == STUN + 1)
    # the windbox
    print('     the windbox: its set knockback (design 30 -> 100 with the charge) while a shield is in its reach: %d; '
          'push speed (KB x 0.03) on weight 60 at full rage: %.2f (design 100 on weight 100: %.2f; the guard limit %.1f)' % (
              WIND_SAFE, set_kb(WIND_SAFE, 60, rage=1.15) * 0.03, set_kb(100, 100) * 0.03, VGUARD))
    check('the capped windbox\'s push stays under gm_bomb_vmax() (weight 60, rage 1.15); the design\'s full one does not',
          set_kb(WIND_SAFE, 60, rage=1.15) * 0.03 <= VMAX and set_kb(100, 100) * 0.03 > VGUARD)
    rw = 47.0 * FIT * 1.5 + 14.0    # the full windbox's reach to a body's middle, from the explosion's centre
    for what, setup, charge, want in (
            ('a shield (Guard 0x1C) 40 in front', dict(x=40.0, status=0x1C), 1200, WIND_SAFE),
            ('a shield 40 behind', dict(x=-40.0, status=0x1C), 1200, WIND_SAFE),
            ('a shield in guard damage 0x1E', dict(x=30.0, status=0x1E), 900, WIND_SAFE),
            ('a shield on a platform 30 up', dict(x=20.0, y=30.0, status=0x1C), 1200, WIND_SAFE),
            ('the shield button held on the ground (Wait)', dict(x=40.0, status=0x0, btn=1.0, sit=0.0), 1200, WIND_SAFE),
            ('the shield button held in the air', dict(x=40.0, status=0xE, btn=1.0, sit=2.0), 1200, 100),
            ('a shield just in reach of the explosion\'s centre (%.1f in front)' % (FOOT1 + rw - 0.5),
             dict(x=FOOT1 + rw - 0.5, y=14.0 - 8.0, status=0x1C), 1200, WIND_SAFE),
            ('a shield as far behind him (%.1f): out of reach (the centre is the foot\'s)' % -(rw - 0.5),
             dict(x=-(rw - 0.5), y=14.0 - 8.0, status=0x1C), 1200, 100),
            ('a shield out of reach (120 on; v15: 100 on is in the grown windbox'"'"'s reach)', dict(x=120.0, status=0x1C), 1200, 100),
            ('nobody shielding (Wait 40 on)', dict(x=40.0, status=0x0), 1200, 100),
            ('a shield, charge 0 (30: under the cap)', dict(x=8.0, status=0x1C), 0, 30),
            ('no other fighter', dict(here=False, status=0x1C), 1200, 100)):
        s2 = Sim(path, cpath, p)
        g = World(p)
        s2.vm.game = s2.g = g
        g.v.update(setup)
        if not g.v['here']:
            g.v.update(x=0.0, y=0.0)
        s2.gset('gm_bomb_t', charge)
        s2.enter_walk(1.0)
        s2.call('gm_bomb_go')
        b = boxes(g.attacks)
        check('the windbox with %s: set knockback %d' % (what, want), b[2]['fkb'] == want and b[2]['kbg'] == 100 and
              b[2]['bkb'] == 0, str(b[2]['fkb']))
    s2 = Sim(path, cpath, p)
    g = World(p)
    s2.vm.game = s2.g = g
    g.v.update(x=40.0, status=0x0)
    s2.gset('gm_bomb_t', 1200)
    s2.enter_walk(1.0)
    s2.call('gm_bomb_go')
    n0 = len(g.attacks)
    g.v['status'] = 0x1B                                 # GuardOn
    s2.call('gm_bomb_walk', [f2i(45.0)])
    new = [a for _f, a in g.attacks[n0:]]
    b = boxes([(0, a) for a in new])
    check('a shield in its reach on the windbox\'s second frame: the windbox alone made again at %d, at the foot' % WIND_SAFE,
          list(b) == [2] and b[2]['fkb'] == WIND_SAFE and len(new) == 1 and abs(b[2]['z'] - FOOT1) < 1e-3, str(new))
    s2.call('gm_bomb_walk', [f2i(46.0)])
    check('  and all cleared the frame after (AttackModule(0x2719))', g.attacks[-1][1] == (0x2719,))
    print('     the windbox never moves a shield the main hitbox or the sourspot hit: all three are part 0 (the game hits '
          'a fighter once per part: the lowest id that reaches it); a shield only the windbox reaches gets its capped push')


def v15_checks(s):
    """v15: the charge kept through the side special, emptied by a ledge grab / a KO / the respawn platform; the
    hitboxes' fit"""
    print('== v15: the side special keeps the charge; a ledge grab, a KO, the respawn platform empty it')
    check('gm_bomb_fit() = %.2f (the sourspot\'s edge 9.6 x the effect\'s size r x 1.35 / 8)' % FIT,
          abs(i2f(s.call('gm_bomb_fit')) - FIT) < 1e-6 and abs(FIT * 1.35 / (1.35 / 8.0) - 9.6) < 1e-6)
    paths = {
        'whiff (leap, punch, FallSpecial)': [(0x153, 0, 1), (0x15E, 2, 38), (0x160, 2, 30), (0x10, 2, 40)],
        'whiff from the air': [(0xE, 2, 0), (0x153, 2, 1), (0x15E, 2, 38), (0x160, 2, 30), (0x10, 2, 40)],
        'catch and throw in the air': [(0x153, 0, 1), (0x15E, 2, 20), (0x160, 2, 4), (0x15F, 2, 56)],
        'catch, throw, landing mid-throw': [(0x153, 0, 1), (0x15E, 2, 20), (0x160, 2, 4), (0x15F, 2, 10),
                                            (0x15F, 0, 0)],
        'the punch landing (0x161)': [(0x153, 0, 1), (0x15E, 2, 20), (0x160, 2, 6), (0x161, 0, 0)],
        'the leap landing (LandingFallSpecial)': [(0x153, 0, 1), (0x15E, 2, 10), (0x19, 0, 0)],
    }
    for name, seq in paths.items():
        s.gset('gm_bomb_t', 0)
        s.update(0x0, 0, n=700)
        seen = []
        for st, sit, n in seq:
            if n:
                seen.append(s.update(st, sit, n))
        last = seq[-1]
        base = 701 if seq[0][1] == 0 else 700     # a ground side special's first frame still builds (situation 0)
        check('side special, %s: the charge kept (%d) through it in the air (%s)' % (name, base, seen),
              all(v == base for v in seen))
        if last[1] == 0 or name == 'whiff (leap, punch, FallSpecial)':
            got = s.update(0x19 if last[0] == 0x10 else last[0], 0, n=5)
            check('side special, %s: on the ground after it, the charge builds again (%d -> %d)' % (name, base, got),
                  got == base + 5)
    # v16: the side special ends in Fall (0xE): kept through that Fall to the landing, then it builds; another air status
    # out of that Fall: reset as any air status; a Fall not straight after the side special: reset as before
    for name, seq, want in (
            ('whiff, then Fall, then landing', [(0x153, 0, 1), (0x15E, 2, 38), (0x160, 2, 30), (0xE, 2, 40)], 701),
            ('the throw in the air, then Fall', [(0x153, 0, 1), (0x15E, 2, 20), (0x160, 2, 4), (0x15F, 2, 107),
                                                 (0xE, 2, 30)], 701)):
        s.gset('gm_bomb_t', 0)
        s.update(0x0, 0, n=700)
        got = [s.update(st, sit, n) for st, sit, n in seq]
        land = s.update(0x16, 0, n=5)
        check('v16: side special, %s: kept (%s), builds after the landing (%d)' % (name, got, land),
              all(v == want for v in got) and land == want + 5)
    for name, nxt in (('a double jump (JumpAerial 0xB)', 0xB), ('an aerial (AttackAir 0x33)', 0x33),
                      ('an air dodge (EscapeAir 0x22)', 0x22), ('up special (0x162)', 0x162)):
        s.gset('gm_bomb_t', 0)
        s.update(0x0, 0, n=700)
        for st, sit, n in [(0x153, 0, 1), (0x15E, 2, 38), (0x160, 2, 30), (0xE, 2, 5)]:
            s.update(st, sit, n)
        got = s.update(nxt, 2, n=1)
        got2 = s.update(0xE, 2, n=10)
        check('v16: out of the side special\'s Fall, %s: reset as any air status (%d), and the Fall after it too (%d)'
              % (name, got, got2), got == 0 and got2 == 0)
    s.gset('gm_bomb_t', 0)
    s.update(0x0, 0, n=700)
    got = s.update(0xE, 2, n=3)
    check('v16: a Fall not straight after the side special (walked off): reset as before (%d)' % got, got == 0)
    s.gset('gm_bomb_t', 0)
    s.update(0x0, 0, n=700)
    s.update(0x154, 2, n=20)
    got = s.update(0x10, 2, n=5)
    check('not the side special: FallSpecial after the up special (0x154) in the air: reset as before (%d)' % got,
          got == 0)
    s.gset('gm_bomb_t', 0)
    s.update(0x0, 0, n=700)
    for st, sit, n in [(0x153, 0, 1), (0x15E, 2, 20), (0x160, 2, 4)]:
        s.update(st, sit, n)
    got = s.update(0x46, 2, n=1)
    check('the side special hit out of: Damage in the air: reset as any air status (%d)' % got, got == 0)
    # the ledge grab: from the side special, from a fall; the glow cleared
    for name, seq in (('from the side special\'s FallSpecial', [(0x153, 0, 1), (0x15E, 2, 38), (0x160, 2, 30),
                                                                 (0x10, 2, 5)]),
                      ('from the leap', [(0x153, 0, 1), (0x15E, 2, 10)]),
                      ('from a fall', [(0xE, 2, 0)])):
        for st0 in (0x72, 0x73):
            s.g.effects.clear()
            s.gset('gm_bomb_t', 0)
            s.update(0x0, 0, n=1300)
            glow = [e for _f, e in s.g.effects if e[:2] == (0x1F, 0x19)]
            for st, sit, n in seq:
                if n:
                    s.update(st, sit, n)
            kept = s.G('gm_bomb_t')
            s.g.effects.clear()
            got = s.update(st0, 1)
            off = [e for _f, e in s.g.effects if e[:2] == (0x20, 0x19)]
            check('a ledge grab %s (0x%X, situation 1): the charge (%d) emptied, the full-charge glow off' % (
                name, st0, kept), got == 0 and len(glow) == 1 and len(off) == 1 and s.G('gm_bomb_cue_s') == -1,
                'got %d, glow %d, off %d' % (got, len(glow), len(off)))
            got = s.update(0x74, 1, n=30)
            check('  then CliffWait (0x74, situation 1): stays 0 (%d)' % got, got == 0)
    # the KOs: Dead in every situation (a stamina / sudden-death KO standing on the ground: situation 0), the wait, the
    # respawn platform read as ground (the user saw it charge there), Entry
    for name, seq in (('a blast-zone KO (Dead in the air)', [(0xB1, 2, 1)]),
                      ('a KO on the ground (stamina, Dead with situation 0)', [(0xB1, 0, 1)]),
                      ('a KO from the side special', [(0x153, 0, 1), (0x15E, 2, 10), (0xB1, 2, 1)]),
                      ('the wait for the platform (0x14C)', [(0x14C, 0, 1)]),
                      ('Entry (0x14F)', [(0x14F, 0, 1)])):
        s.g.effects.clear()
        s.gset('gm_bomb_t', 0)
        s.update(0x0, 0, n=1300)
        for st, sit, n in seq:
            got = s.update(st, sit, n)
        check('%s: the charge emptied, the glow off' % name, got == 0 and s.G('gm_bomb_cue_s') == -1 and any(
            e[:2] == (0x20, 0x19) for _f, e in s.g.effects), str(got))
    for sit in (0, 2):
        s.gset('gm_bomb_t', 0)
        s.update(0x0, 0, n=500)
        s.update(0xB1, 2, n=60)
        got = [s.update(0xB2, sit, n=1) for _ in range(400)]
        check('the respawn platform (Rebirth 0xB2, situation %d), 400 frames (stick / buttons do nothing here: no '
              'walking on it): the charge stays 0' % sit, max(got) == 0, 'max %d' % max(got))
        got = s.update(0xE, 2, n=20)
        got2 = s.update(0x16, 0, n=1)
        got3 = s.update(0x0, 0, n=30)
        check('  off the platform (Fall 0xE) 0, landed: builds again (%d, %d, %d)' % (got, got2, got3),
              got == 0 and got2 == 1 and got3 == 31)
    # the init hooks (CliffCatchMove, Dead, Rebirth) call gm_bomb_clear() too (their slot 3, as the game enters them)
    src = open(s.cpath).read() if hasattr(s, 'cpath') else ''
    import re
    hooks = {}
    for fn in ('func_203', 'func_220', 'func_234'):
        m = re.search(r'void %s\(\)\n\{(.*?)\n\}' % fn, src, re.S)
        hooks[fn] = bool(m and 'gm_bomb_clear();' in m.group(1))
    check('the inits of CliffCatchMove (func_203), Dead (func_220), Rebirth (func_234) empty it too', all(
        hooks.values()) if src else True, str(hooks))
    s.gset('gm_bomb_t', 900)
    s.gset('gm_bomb_cue_s', 0)
    s.gset('gm_bomb_fx', 5)
    s.g.effects.clear()
    s.g.blend.clear()
    s.call('gm_bomb_clear')
    check('gm_bomb_clear(): the charge 0, the steam killed by kind (0x2723, 0x10000CD, 1, 1), the glow off once '
          '(EffectModule(0x20, 0x19)), nothing else; the tint off (0x2711 0, 0, 0, 0 and 0x2713) (v25)',
          s.G('gm_bomb_t') == 0 and s.G('gm_bomb_cue_s') == -1 and s.G('gm_bomb_fx') == -1 and
          [e for _f, e in s.g.effects] == [(0x2723, 0x10000CD, 1, 1), (0x20, 0x19)] and
          [e for _f, e in s.g.blend] == [(0x2711, 0, 0, 0, 0), (0x2713,)], '%s %s' % (s.g.effects, s.g.blend))
    s.g.effects.clear()
    s.g.blend.clear()
    s.call('gm_bomb_clear')
    check('  again with the look already off: only the charge (no tint / steam calls)',
          [e for _f, e in s.g.effects] == [] and s.g.blend == [], '%s %s' % (s.g.effects, s.g.blend))


def look_checks(s):
    """v25 (README "GigaMac v25"): the charge's look: steam (common 0x10000CD) and a warm tint, from 6 s (360 frames)"""
    print('== the charge\'s look (v25): steam and tint from 6 s')
    T0, MAX, ID, AMAX = 360, 1200, 0x10000CD, 72.0
    s.gset('gm_bomb_t', 0)
    s.gset('gm_bomb_fx', -1)
    g = s.g
    g.effects.clear()
    g.blend.clear()
    rows = []                                   # (charge after the update, steam puffs, tint alpha or None)
    for k in range(MAX + 60):
        ne, nb = len(g.effects), len(g.blend)
        t = s.update(0x0, 0)
        puffs = [e for _f, e in g.effects[ne:] if e[:2] == (0x272C, ID)]
        tint = [e for _f, e in g.blend[nb:] if e[0] == 0x2711]
        rows.append((t, puffs, i2f(tint[-1][4]) if tint else None, g.blend[nb:], k + 1))
    before = [r for r in rows if r[0] <= T0]
    check('nothing up to %d frames of charge (6 s): no steam, no tint call (%d frames)' % (T0, len(before)),
          all(not r[1] and not r[3] for r in before), str([r for r in before if r[1] or r[3]][:3]))
    after = [r for r in rows if r[0] > T0]
    al = [r[2] for r in after]
    check('the tint from %d: every frame (the overlay op re-set), alpha rising monotonically from ~0 to %.0f at %d, '
          'never above' % (T0 + 1, AMAX, MAX), all(a is not None for a in al) and al[0] < 0.2 and
          all(b >= a - 1e-6 for a, b in zip(al, al[1:])) and abs(al[-1] - AMAX) < 1e-3 and max(al) <= AMAX + 1e-3,
          'first %.3f last %.3f' % (al[0], al[-1]))
    rgb = {tuple(i2f(x) for x in r[3][-1][1][1:4]) for r in after if r[3]}
    check('  warm red (255, 70, 40), priority untouched (no 0x271A: the game\'s flashes show over it)',
          rgb == {(255.0, 70.0, 40.0)} and not any(e[0] == 0x271A for _f, e in g.blend), str(rgb))
    pf = [(r[4], r[1][0]) for r in after if r[1]]                # (the frame of the run, the puff)
    gaps = [b[0] - a[0] for a, b in zip(pf, pf[1:])]
    sizes = [i2f(p[1][9]) for p in pf]
    check('steam: a puff on the first frame past %d, then every 24 -> 8 frames (gaps never growing, %d -> %d)' % (
        T0, gaps[0], gaps[-1]), pf[0][0] == T0 + 1 and gaps[0] == 24 and gaps[-1] == 8 and
        all(b <= a for a, b in zip(gaps, gaps[1:])), str(gaps[:6]) + '...' + str(gaps[-4:]))
    check('  growing: size 0.35 -> 1.0, monotonic', abs(sizes[0] - 0.35) < 0.01 and abs(sizes[-1] - 1.0) < 1e-3 and
          all(b >= a - 1e-6 for a, b in zip(sizes, sizes[1:])), '%.3f -> %.3f' % (sizes[0], sizes[-1]))
    spots = {(p[1][2], round(i2f(p[1][3]), 2), round(i2f(p[1][4]), 2), round(i2f(p[1][5]), 2)) for p in pf}
    check('  on his position (bone 0, upright: the steam rises straight up) at 4 spots (back, shoulders, head: y 16 - '
          '21), white with a faint warmth, the 0x272C layout of his other MSC effects (19 words)',
          spots == {(0, 0.0, 16.0, -3.0), (0, 3.5, 18.0, -1.0), (0, -3.5, 18.0, -1.0), (0, 0.0, 21.0, -1.0)} and
          all(len(p[1]) == 20 and p[1][16] == 1 and tuple(i2f(x) for x in p[1][17:20]) == (255.0, 248.0, 240.0)
              for p in pf), str(sorted(spots)))
    live = max(sum(1 for q in pf if r[4] - 13 - 34 < q[0] <= r[4]) for r in after)
    check('  the pool: at most %d puffs alive at once (13 frames of emission + 34 of life each)' % live, live <= 6)
    # both ways: a jump drops the charge -> emission stopped, the tint off, once
    g.effects.clear()
    g.blend.clear()
    s.update(0xB, 2)
    check('the charge dropped (a jump): the tint off (0x2711 0, 0, 0, 0 + 0x2713) and the steam\'s emission stopped '
          '(0x2723, 0x10000CD, 0, 0: the puffs out play out), once', [e for _f, e in g.blend] ==
          [(0x2711, 0, 0, 0, 0), (0x2713,)] and [e for _f, e in g.effects if e[0] == 0x2723] == [(0x2723, ID, 0, 0)],
          '%s %s' % (g.blend, g.effects))
    g.effects.clear()
    g.blend.clear()
    s.update(0x0, 0, n=T0)
    check('  building again: nothing until %d again' % T0, not g.blend and not [e for _f, e in g.effects if e[1:2] ==
                                                                              (ID,)], '%s' % g.blend[:2])
    s.update(0x0, 0, n=2)
    check('  then the tint and a puff again', any(e[0] == 0x2711 for _f, e in g.blend) and
          any(e[:2] == (0x272C, ID) for _f, e in g.effects))
    # the explosion (gm_bomb_t to 0 in the walk): the next update stops it
    g.effects.clear()
    g.blend.clear()
    s.gset('gm_bomb_t', 0)
    s.update(0x1, 0)
    check('the explosion (the charge set to 0 in Walk): off at the next update, the steam stopped (0, 0)',
          [e for _f, e in g.effects if e[0] == 0x2723] == [(0x2723, ID, 0, 0)] and s.G('gm_bomb_fx') == -1)
    # a KO: gm_bomb_clear kills the steam
    s.gset('gm_bomb_t', 900)
    s.update(0x0, 0, n=3)
    g.effects.clear()
    s.update(0xB1, 0)
    check('a KO (Dead 0xB1): the steam killed (1, 1) and the tint off', [e for _f, e in g.effects if e[0] == 0x2723] ==
          [(0x2723, ID, 1, 1)] and s.G('gm_bomb_fx') == -1, str(g.effects))
    return rows


def main():
    a = sys.argv[1:]
    if not a or len(a) > 3:
        sys.exit(__doc__)
    path = a[0]
    cpath = a[1] if len(a) > 1 else os.path.join(HERE, '..', 'fighters', 'gigamac', 'gigamac.c')
    fpath = a[2] if len(a) > 2 else None
    p = WT.params(fpath)
    s = Sim(path, cpath, p)
    timer_checks(s)
    s.cpath = cpath
    look_checks(Sim(path, cpath, p))
    v15_checks(s)
    for stick in (1.0, 0.5):
        walk_checks(Sim(path, cpath, p), stick)
    table_checks(Sim(path, cpath, p))
    for stick in (1.0, 0.5):
        armor_checks(Sim(path, cpath, p), stick)
    pre_checks(Sim(path, cpath, p))
    quake_checks(path, cpath, p)
    shield_checks(path, cpath, p, fpath)
    edge_checks(path, cpath, p)
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
