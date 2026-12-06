#!/usr/bin/env python3
"""GigaMac v8 (fighters/gigamac/README.md "GigaMac v8"): the step explosion's charge, the explosion itself, the walking
armor and the edge stop, in his compiled MSC, run in the MSC interpreter of tools/rolloff_hold_test.py with the game's
modules mocked:

  python3 tools/gigamac_bomb_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [FIGHTER_PARAM.bin]

v9 (README "GigaMac v9"): every hitbox facing restriction 3 (launched / a shield pushed the way he faces); the shields an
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
    r = mix(4.5, 47.0)
    y = min(r, 14.0)
    dmg = mix(6.0, 54.0)
    low = t < 300
    sd = rnd(30.0 * k * k)
    lvl = 1 if t < 300 else (2 if t < 900 else 3)
    return {
        0: dict(dmg=dmg, ang=361 if low else 45, kbg=rnd(mix(80, 65)), fkb=0, bkb=rnd(mix(40, 80)), r=r, y=y, sd=sd,
                lvl=lvl),
        1: dict(dmg=dmg * 0.6, ang=361 if low else 40, kbg=rnd(mix(70, 60)), fkb=0, bkb=rnd(mix(30, 60)), r=r * 1.35,
                y=y, sd=sd, lvl=lvl),
        2: dict(dmg=0.0, ang=20, kbg=100, fkb=rnd(mix(30, 100)), bkb=0, r=r * 1.5, y=y, sd=0, lvl=0),
        'sound': 0x51 if t < 400 else (0x50 if t < 900 else 0x52),
        'quake': 1 if t < 300 else 2 if t < 600 else 3 if t < 900 else 4 if t < 1200 else 5,
        'fx': r * 1.35 / 8.0,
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
                         flinchless=v[39], y2=i2f(v[41]) * SCALE, n=len(a))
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
        check('sound / quake with each: 0x52 + XL (5) for the full one, 0x51 + XS (1) at no charge',
              sounds[:2] == [(0x2710, 0x52), (0x2710, 0x51)] and quakes[:2] == [(0x3, 5), (0x3, 1)],
              '%s %s' % (sounds[:2], quakes[:2]))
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
                v['team'] == 0 and abs(v['y2'] - v['y'] - 0.01 * SCALE) < 1e-3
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
        check('charge %4d: sound 0x%X, quake %d, effect size %.2f' % (t, d['sound'], d['quake'], d['fx']),
              snd == [(0x2710, d['sound'])] and qk == [(0x3, d['quake'])] and len(fx) == 1 and
              abs(i2f(fx[0][8]) - d['fx']) < 1e-3, '%s %s %s' % (snd, qk, [i2f(x[8]) for x in fx]))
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


# ---------------------------------------------------------------- v9: the shields an explosion hits
# The game's formulas (README "GigaMac v9", addresses there): hitlag on a shield (0x02C2678C via 0x02E358E0 / the
# attacker's 0x02E3691C): int((damage x 0.3846154 + 5) x hitlag mul), at most 30 (battle_object 35 - 37); the shield
# stun (the shielder's func_460): int(damage x 0.58 + 4) (common 0x20000CC / 0x20000CD), counted down by func_415 in
# frames out of hitstop, func_414 leaving guard damage when it is 0; the pushback (func_460): min(that unrounded x 0.09,
# 1.3) (0x20000D0 / 0x20000D1) the way the side function gives (-(0x100000C)), energy 4 type 0xB (0x02E83EFC: brake =
# its ground_brake (fighter_param 7) x common 0x2000121 (1.0)); shield damage (damage + ShieldDamage) x 1.19 against 50.
NEAR, LEAD, CAP = 12.0, 4, 120
VGUARD = 2.0                    # common 0x200030F: a guard status's cliff stop is off while energy 4 is faster (0x02E780F0)
VMAX = VGUARD * 0.9             # v10: gm_bomb_vmax(), v9's slide at most (v9: 3.0)
WIND_SAFE = 37                  # v10: gm_bomb_wind_safe(), the windbox's set knockback while a shield is in its reach
MARIO_BRAKE, MARIO_SHIELD = 0.045, 9.24 * (0.15 + 1.05 * 0.85)   # fighter_param 7 / 0x2D (x full-HP size, func_456)
LOW_BRAKE = 0.024                                                 # the lowest ground_brake (fighter_param 7)


def hitlag(dmg):
    return min(30, int(dmg * 0.3846154 + 5.0))


def nat_stun(dmg):
    return int(dmg * 0.58 + 4.0)


def nat_push(dmg):
    return min((dmg * 0.58 + 4.0) * 0.09, 1.3)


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
        self.v = dict(x=30.0, y=0.0, lr=-1.0, status=0x1C, hs=0, stun=0, vx=0.0, brake=MARIO_BRAKE, here=True,
                      edge=None, fell=None, vmax=0.0, btn=0.0, sit=0.0)
        self.writes = []          # (frame, 'stun' / 'speed', value) of q 7 on slot 1
        self.t = 0
        self.his_edge = None      # v10: his own floor's end (his Walk's cliff stop holds him there), along his facing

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
                    self.writes.append((self.t, 'stun', v['stun']))
                else:
                    v['vx'] = val
                    self.writes.append((self.t, 'speed', val))
            elif 0x0F0000A0 <= i < 0x0F000100 and (i - 0x0F0000A0) % 8 == 7:
                self.writes.append((self.t, 'other', i))
            return 0
        return Game.sys(self, sid, a)

    def victim_frame(self):
        """the shielder's update: hitstop, else func_415's count down, its energy 4 (speed, then the brake), func_414.
        v10: its floor ends at v['edge'] (None: no end): the guard statuses' cliff stop (ground correction 2) holds it there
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
        sp = abs(v['vx']) - v['brake']
        v['vx'] = math.copysign(sp, v['vx']) if sp > 0 else 0.0
        if v['stun'] == 0:
            v['status'] = 0x1C        # Guard (shield held): it can act from the next frame


def shield_run(path, cpath, p, charge, x0, stick=1.0, order='gm', brake=MARIO_BRAKE, stop_at=None, frames=420,
               edge=None, his_edge=None):
    """Giga Mac walks from motion frame 0 with this charge; the opponent shields x0 in front (centre to centre). Returns
    a dict: the hitbox that hit its shield (or None), hitlag, the game's stun / push, the q 7 writes, the frame it can act
    (first frame out of guard damage), his arrival (first frame his centre is NEAR or less from theirs), the gaps.
    v10: edge = how far past where it stood when hit its floor ends (None: none), his_edge = where his own floor ends,
    from where it stood when hit (default: the same floor, the same end); 'fell' the frame it left the floor."""
    s = Sim(path, cpath, p)
    g = World(p)
    s.vm.game = s.g = g
    v = g.v
    v['x'], v['brake'] = x0, brake
    s.gset('gm_bomb_t', charge)
    s.enter_walk(stick)
    out = dict(hit=None, act=None, arr=None, plant2=None, gap_act=None, gap_plant2=None, writes=None)
    unw, gm_hs, t, plants = 0.0, 0, 0, 0
    x_start = 0.0
    while t < frames:
        g.t = t
        g.x = x_start + walk_dist(unw)
        if g.his_edge is not None and g.x > g.his_edge:
            g.x = g.his_edge                            # his Walk's cliff stop (v8): he steps in place there
        gap = v['x'] - g.x
        if out['hit'] is not None and gap > NEAR + 1.0:
            out['away'] = True                          # pushed away from him (a shield hit close starts nearer)
        if out['arr'] is None and out.get('away') and gap <= NEAR:
            out['arr'] = t
        if out['arr'] is None and out['hit'] is not None and edge is not None and gap <= NEAR and v['hs'] == 0 and \
                t > out['t_hit'] and (v['x'] == v['edge'] or v['vx'] == 0.0):
            out['arr'] = t                              # v10: held at its edge (or stopped) and he is next to it
        if v['status'] != 0x1E and out['hit'] is not None and out['act'] is None and v['hs'] == 0 and v.get('was') == 0x1E:
            out['act'], out['gap_act'] = t, gap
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
                new = []                                # v10: the windbox made again alone (capped) isn't a plant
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
                d = abs(v['x'] - g.x)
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
                    out['nat'] = s.G('gm_bomb_nat')     # the MSC's own stun (the main hitbox's) for this explosion
                    if edge is not None:
                        v['edge'] = v['x'] + edge * g.lr
                    if edge is not None or his_edge is not None:
                        g.his_edge = v['edge'] if his_edge is None else v['x'] + his_edge * g.lr
        if stop_at is not None and t == stop_at:
            out['stop_writes'] = len(g.writes)
            s.update(0x2)                               # he leaves Walk (WalkBrake): the tracker lets go
            out['released'] = g.writes[out['stop_writes']:]
            for _k in range(60):                        # v10: the shield goes on alone (the game's stun, its speed left)
                t += 1
                g.t = t
                g.victim_frame()
                if v['status'] != 0x1E and out['act'] is None and v['fell'] is None:
                    out['act'] = t + 1
            out['fell'], out['vmax'], out['x_end'] = v['fell'], v['vmax'], v['x']
            return out
        t += 1
        if out['arr'] is not None and out['act'] is not None and out['plant2'] is not None:
            break
    out['writes'] = g.writes
    out['x_end'] = v['x']
    out['mask'] = s.G('gm_bomb_mask')
    out['fell'], out['vmax'] = v['fell'], v['vmax']
    out['el'] = s.G('gm_bomb_el')
    return out


def shield_checks(path, cpath, p):
    print('== v9: an explosion on a shield (Mario: ground_brake %.3f, shield %.2f at full HP; "next to" = centres %g '
          'apart; lead %d)' % (MARIO_BRAKE, MARIO_SHIELD, NEAR, LEAD))
    s = Sim(path, cpath, p)
    for name, want in (('gm_bomb_near', NEAR), ('gm_bomb_stepd', GW.STEP_DIST)):
        got = s.vm.call(s.fn[name])
        check('%s() = %g' % (name, want), abs(i2f(got) - want) < 1e-3, '%g' % i2f(got))
    check('gm_bomb_lead() = %d, gm_bomb_cap() = %d' % (LEAD, CAP),
          s.vm.call(s.fn['gm_bomb_lead']) == LEAD and s.vm.call(s.fn['gm_bomb_cap']) == CAP)
    # the MSC's walk model against tools/gigamac_walk.py
    s.vm.game = s.g = World(p)
    bad = []
    for f in (0.0, 10.0, 25.0, 44.0, 49.9, 50.0, 60.0, 70.0, 95.0, 114.0, 125.0, 139.0, 150.0, 184.0, 260.0):
        got = i2f(s.vm.call(s.fn['gm_bomb_dist'], [f2i(f)]))
        if abs(got - walk_dist(f)) > 1e-3:
            bad.append((f, got, walk_dist(f)))
        back = i2f(s.vm.call(s.fn['gm_bomb_frame'], [f2i(walk_dist(f))]))
        if abs(walk_dist(back) - walk_dist(f)) > 2e-3 or back > f + 1e-3 and walk_dist(back - 0.05) >= walk_dist(f) - 1e-5:
            bad.append(('inverse', f, back))
    check('gm_bomb_dist / gm_bomb_frame: his walk\'s displacement and its inverse (the first frame it is reached)',
          not bad, str(bad))
    print('     the game\'s own values per charge (no v9): hitbox | damage | shield dmg (x1.19) | hitlag | stun | '
          'pushback speed (distance at Mario\'s brake)')
    for t in (0, 300, 600, 660, 900):
        s.gset('gm_bomb_t', t)
        s.g.attacks.clear()
        s.call('gm_bomb_go')
        b = boxes(s.g.attacks)
        for i, nm in ((0, 'main'), (1, 'sourspot')):
            d, sd = b[i]['dmg'], b[i]['sd']
            sh = (d + sd) * 1.19
            pv = nat_push(d)
            print('     %4d | %-8s | %5.1f | %5.1f %-8s | %2d | %2d | %.2f (%.1f)' % (
                t, nm, d, sh, '(breaks)' if sh >= 50 else '', hitlag(d), nat_stun(d), pv,
                sum(max(0.0, pv - MARIO_BRAKE * k) for k in range(60))))
    # the timing table
    print('     the timing table (Mario shielding x0 in front; "acts": its first frame out of guard damage; "arrives": his '
          'first frame %g from it; frames after the explosion, both update orders)' % NEAR)
    print('     tilt | charge | x0 | hitbox | hitlag | push to | stun set | acts | arrives | arrive - act | gap when it '
          'acts | gap at his next plant (frame) | next explosion')
    rows = []
    for stick in (1.0, 0.5):
        for charge in (0, 300, 600, 660, 899):
            r_sour = (4.5 + (47.0 - 4.5) * charge / 1200.0) * 1.35
            for x0 in sorted({1.0, NEAR, 20.0, 30.0, 45.0, round(r_sour + MARIO_SHIELD - 0.5, 1)}):
                if x0 > r_sour + MARIO_SHIELD:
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
                stun = [w[2] for w in o['writes'] if w[1] == 'stun']
                nxt = o.get('plant2_reach')
                reach = ''
                if nxt and o['gap_plant2'] is not None:
                    gp = o['gap_plant2']
                    reach = 'sourspot reaches a held shield: %s, the body (half width 4): %s; windbox the body: %s' % (
                        'yes' if gp - MARIO_SHIELD <= nxt[1] else 'no', 'yes' if gp - 4.0 <= nxt[1] else 'no',
                        'yes' if gp - 4.0 <= nxt[2] else 'no')
                print('     %.1f | %4d | %4.1f | %s | %2d | %5.1f | %3s | %3s | %3s | %s | %5.1f | %5.1f (%s) | %s' % (
                    stick, charge, x0, 'main' if o['hit'] == 0 else 'sour', o['hl'], o['x_end'],
                    stun[0] if stun else '-', o['act'], o['arr'], '/'.join(str(x) for x in d),
                    o['gap_act'] if o['gap_act'] is not None else float('nan'),
                    o['gap_plant2'] if o['gap_plant2'] is not None else float('nan'), o['plant2'], reach))
                rows.append((stick, charge, x0, d, o))
    good = [r for r in rows if all(x is not None and 3 <= x <= 6 for x in r[3])]
    check('every shield in front (no break, half and full tilt, both orders): he arrives 3 - 6 frames after it can act',
          len(good) == len(rows) and rows, '%d of %d' % (len(good), len(rows)))
    check('  and they are within the lead +- 1 (%d - %d; the update order is worth 1)' % (LEAD - 1, LEAD + 1),
          all(x is not None and LEAD - 1 <= x <= LEAD + 1 for r in rows for x in r[3]))
    full = [r for r in rows if r[0] == 1.0 and r[4]['plant2'] is not None]
    check('  at full tilt he arrives at his next foot plant (the explosion\'s), next to it (centres %g +- 1.5 apart)' % NEAR,
          full and all(abs(r[4]['gap_plant2'] - NEAR) <= 1.5 for r in full if r[2] < GW.STEP_DIST),
          str([(r[1], r[2], round(r[4]['gap_plant2'], 2)) for r in full]))
    # a low-traction shielder (ground_brake 0.024) and one that started past the push's end
    lo = [shield_run(path, cpath, p, 300, x0, 1.0, 'gm', brake=LOW_BRAKE) for x0 in (5.0, 30.0)]
    check('a low-traction shielder (ground_brake %.3f): the same timing (%s)' % (
        LOW_BRAKE, ', '.join(str(r['arr'] - r['act']) for r in lo)), all(3 <= r['arr'] - r['act'] <= 6 for r in lo))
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
          s2.G('gm_bomb_mask') == 0)
    # he stops walking: the game's own stun, what is left of it
    o = shield_run(path, cpath, p, 300, 20.0, 1.0, 'gm', stop_at=48 + 11 + 5)
    rel = [w for w in o.get('released', []) if w[1] == 'stun']
    el = 48 + 11 + 5 - o['t_hit'] - o['hl']
    want = max(0, o['stun'] - el)
    check('he stops walking 5 frames after the hitlag: it gets the game\'s stun back, what is left (%d - ~%d)' % (o['stun'], el),
          len(rel) == 1 and abs(rel[0][2] - want) <= 1, str(rel))
    # the stun / push values written, per charge, at its first written frame
    print('     written at the first tracked frame (full tilt, x0 20 or the sourspot\'s edge): charge | stun set | '
          'push speed')
    for charge in (0, 300, 600):
        o = shield_run(path, cpath, p, charge, min(20.0, (4.5 + 42.5 * charge / 1200.0) * 1.35 + MARIO_SHIELD - 0.5),
                       1.0, 'gm')
        st = [w for w in o['writes'] if w[1] == 'stun']
        sp = [w for w in o['writes'] if w[1] == 'speed']
        print('     %4d | %s | %s' % (charge, st[0][2] if st else '-', '%.2f' % sp[0][2] if sp else '-'))
        check('charge %d: the stun set never above %d, the push speeds 0 - %.1f forward (v10: under the guard cliff '
              'stop\'s %.1f)' % (charge, CAP, VMAX, VGUARD),
              st and all(0 <= w[2] <= CAP for w in st) and sp and all(0.0 <= w[2] <= VMAX + 1e-4 for w in sp))


# ---------------------------------------------------------------- v10: no shield pushed off an edge
def set_kb(wbkb, weight, kbg=100, bkb=0, rage=1.0):
    """Smash 4's set knockback (weight-based: the damage term is wbkb), x rage"""
    return ((((wbkb * 10.0 / 20.0) + 1.0) * 1.4 * 200.0 / (weight + 100.0) + 18.0) * kbg / 100.0 + bkb) * rage


def edge_checks(path, cpath, p):
    print('== v10: no shield pushed off an edge (its floor ends E past where it stood when hit; the guard statuses\' cliff '
          'stop holds it while its energy 4 is %.1f or slower, common 0x200030F: 0x02E780F0)' % VGUARD)
    s = Sim(path, cpath, p)
    s.vm.game = s.g = World(p)
    check('gm_bomb_vmax() = %.2f (0.9 x the game\'s %.1f), gm_bomb_wind_safe() = %d' % (VMAX, VGUARD, WIND_SAFE),
          abs(i2f(s.call('gm_bomb_vmax')) - VMAX) < 1e-4 and s.call('gm_bomb_wind_safe') == WIND_SAFE)
    # the model's edge rule (the test's own, against the exe's): 3.0 (v9's and Sephiroth's top speed) goes off, 1.8 holds
    for sp, want in ((3.0, True), (2.05, True), (VMAX, False), (1.3, False)):
        g = World(p)
        g.v.update(x=0.0, edge=1.0, status=0x1E, stun=20, vx=sp)
        for _k in range(5):
            g.victim_frame()
        check('the model: a shield 1 from its floor\'s end at speed %.2f %s' % (sp, 'goes off (MissFoot)' if want else
              'is held at the end'), (g.v['fell'] is not None) == want and (want or g.v['x'] == 1.0))
    # the table
    print('     edge table (Mario shielding x0 in front; its floor ends E past where it was hit (his too: the same floor); '
          'frames from the walk\'s start, the explosion at 48; "own end": when the game\'s own stun would end)')
    print('     tilt | charge | x0 | E | hitbox | held at | top speed | fell | acts | own end | arrives | arrive - act '
          '(gm / victim first) | gap when it acts | rule')
    rows = []
    for stick in (1.0, 0.5):
        for charge in (0, 300, 600):
            for x0 in (1.0, 12.0, 20.0):
                for e in (0.0, 6.0, 20.0, 40.0):
                    res = [shield_run(path, cpath, p, charge, x0, stick, order, edge=e) for order in ('gm', 'victim')]
                    o = res[0]
                    if o['hit'] is None or o.get('breaks'):
                        continue
                    own = o['t_hit'] + o['hl'] + o['nat']
                    d = [r['arr'] - r['act'] if r['arr'] is not None and r['act'] is not None else None for r in res]
                    floor = [r['act'] is not None and r['arr'] is not None and r['act'] >= r['t_hit'] + r['hl'] +
                             r['nat'] - 1 and r['arr'] - r['act'] < 3 for r in res]
                    rule = 'own stun (he is there first)' if all(floor) else 'lead' if all(
                        x is not None and LEAD - 1 <= x <= LEAD + 1 for x in d) else '?'
                    print('     %.1f | %4d | %4.1f | %4.1f | %s | %6.1f | %.2f | %s | %3s | %3d | %3s | %s | %5.1f | %s' % (
                        stick, charge, x0, e, 'main' if o['hit'] == 0 else 'sour', o['x_end'] - o['x_hit'],
                        max(r['vmax'] for r in res), 'no' if all(r['fell'] is None for r in res) else 'YES', o['act'],
                        own, o['arr'], '/'.join(str(x) for x in d),
                        o['gap_act'] if o['gap_act'] is not None else float('nan'), rule))
                    rows.append((stick, charge, x0, e, res, rule, d))
    check('no shield leaves its floor (%d cases x 2 orders): its top speed %.2f at most, held at the end (or at the '
          'push\'s end before it)' % (len(rows), VMAX),
          rows and all(r['fell'] is None and r['vmax'] <= VMAX + 1e-4 and r['x_end'] - r['x_hit'] <= e + 1e-3 and
                       (abs(r['x_end'] - r['x_hit'] - e) < 1e-3 or r['x_end'] >= walk_dist(44.0) + GW.STEP_DIST + NEAR - 1.0) for (_s, _c, _x, e, res, _r, _d) in rows for r in res))
    check('every case: he gets to centres %g from it, and it can act' % NEAR,
          all(r['arr'] is not None and r['act'] is not None for row in rows for r in row[4]))
    check('it acts %d - %d frames before he arrives, or (he is there before the game\'s own stun ends) when that ends' % (
          LEAD - 1, LEAD + 1), all(r[5] != '?' for r in rows),
          str([(r[0], r[1], r[2], r[3], r[6]) for r in rows if r[5] == '?']))
    lead = [r for r in rows if r[5] == 'lead']
    check('  edges past %g in front of him keep v9\'s lead (%d of %d cases)' % (NEAR + 2, len(lead), len(rows)),
          all(r[5] == 'lead' for r in rows if r[2] + r[3] > NEAR + 2.0))
    # the game's own pushback alone (before his takeover, and when it isn't tracked): 1.3 at most, held
    g = World(p)
    g.v.update(x=0.0, edge=0.5, status=0x1E, stun=30, vx=nat_push(54.0))
    for _k in range(30):
        g.victim_frame()
    check('the game\'s own pushback (at most %.1f, func_460\'s cap 0x20000D1) is held at the end' % nat_push(54.0),
          g.v['fell'] is None and g.v['x'] == 0.5)
    # he stops walking (WalkBrake) while it slides to an edge: the game's stun back, its speed left under the limit
    for e in (6.0, 20.0):
        o = shield_run(path, cpath, p, 300, 12.0, 1.0, 'gm', stop_at=48 + 11 + 3, edge=e)
        check('he stops walking 3 frames after the hitlag, its floor ending %g on: it slides on alone, held at the end, '
              'acts' % e, o['fell'] is None and o['vmax'] <= VMAX + 1e-4 and abs(o['x_end'] - o['x_hit'] - e) < 1e-3
              and o['act'] is not None, 'x %.2f, act %s' % (o['x_end'] - o['x_hit'], o['act']))
    # a platform (both on it, 30 up): the same (the edge stop is any floor's end; a soft one's too: 0x02D622E4 doesn't
    # test the passable bit 0x2000)
    o = shield_run_y(path, cpath, p, 300, 12.0, 6.0, 30.0)
    check('on a platform (both 30 up), its end 6 on: held there, acts %d - %d frames before he arrives' % (LEAD - 1, LEAD + 1),
          o['fell'] is None and abs(o['x_end'] - o['x_hit'] - 6.0) < 1e-3 and o['arr'] is not None and
          o['act'] is not None and LEAD - 1 <= o['arr'] - o['act'] <= LEAD + 1, '%s %s' % (o['act'], o['arr']))
    # he can't get there: his own floor ends first (another floor, or a wall): stuck, they get the game's stun back
    o = shield_run(path, cpath, p, 300, 12.0, 1.0, 'gm', his_edge=8.0, frames=200)
    rel = [w for w in o['writes'] if w[1] == 'stun']
    check('his floor ends before he can reach it (he steps in place at his edge): the stun still ends (acts at %s, '
          'last stun written %s)' % (o['act'], rel[-1] if rel else None),
          o['act'] is not None and o['mask'] == 0 and o['arr'] is None and o['act'] < 48 + 11 + 60)
    # the windbox
    print('     the windbox: its set knockback (design 30 -> 100 with the charge) while a shield is in its reach: %d; '
          'push speed (KB x 0.03) on weight 60 at full rage: %.2f (design 100 on weight 100: %.2f; the guard limit %.1f)' % (
              WIND_SAFE, set_kb(WIND_SAFE, 60, rage=1.15) * 0.03, set_kb(100, 100) * 0.03, VGUARD))
    check('the capped windbox\'s push stays under gm_bomb_vmax() (weight 60, rage 1.15); the design\'s full one does not',
          set_kb(WIND_SAFE, 60, rage=1.15) * 0.03 <= VMAX and set_kb(100, 100) * 0.03 > VGUARD)
    for what, setup, charge, want in (
            ('a shield (Guard 0x1C) 40 in front', dict(x=40.0, status=0x1C), 1200, WIND_SAFE),
            ('a shield 40 behind', dict(x=-40.0, status=0x1C), 1200, WIND_SAFE),
            ('a shield in guard damage 0x1E', dict(x=30.0, status=0x1E), 900, WIND_SAFE),
            ('a shield on a platform 30 up', dict(x=20.0, y=30.0, status=0x1C), 1200, WIND_SAFE),
            ('the shield button held on the ground (Wait)', dict(x=40.0, status=0x0, btn=1.0, sit=0.0), 1200, WIND_SAFE),
            ('the shield button held in the air', dict(x=40.0, status=0xE, btn=1.0, sit=2.0), 1200, 100),
            ('a shield out of reach (100 on)', dict(x=100.0, status=0x1C), 1200, 100),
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
    # a shield that comes into its reach on its second frame: the windbox made again, capped, nothing else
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
    check('a shield in its reach on the windbox\'s second frame: the windbox alone made again at %d' % WIND_SAFE,
          list(b) == [2] and b[2]['fkb'] == WIND_SAFE and len(new) == 1, str(new))
    s2.call('gm_bomb_walk', [f2i(46.0)])
    check('  and all cleared the frame after (AttackModule(0x2719))', g.attacks[-1][1] == (0x2719,))


def shield_run_y(path, cpath, p, charge, x0, e, y):
    """shield_run on a platform y up (both on it)"""
    orig = World.__init__

    def init(self, params):
        orig(self, params)
        self.y = y
        self.v['y'] = y
    World.__init__ = init
    try:
        return shield_run(path, cpath, p, charge, x0, 1.0, 'gm', edge=e)
    finally:
        World.__init__ = orig


def main():
    a = sys.argv[1:]
    if not a or len(a) > 3:
        sys.exit(__doc__)
    path = a[0]
    cpath = a[1] if len(a) > 1 else os.path.join(HERE, '..', 'fighters', 'gigamac', 'gigamac.c')
    p = WT.params(a[2] if len(a) > 2 else None)
    s = Sim(path, cpath, p)
    timer_checks(s)
    for stick in (1.0, 0.5):
        walk_checks(Sim(path, cpath, p), stick)
    table_checks(Sim(path, cpath, p))
    for stick in (1.0, 0.5):
        armor_checks(Sim(path, cpath, p), stick)
    pre_checks(Sim(path, cpath, p))
    shield_checks(path, cpath, p)
    edge_checks(path, cpath, p)
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
