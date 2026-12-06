#!/usr/bin/env python3
"""GigaMac v8 (fighters/gigamac/README.md "GigaMac v8"): the step explosion's charge, the explosion itself, the walking
armor and the edge stop, in his compiled MSC, run in the MSC interpreter of tools/rolloff_hold_test.py with the game's
modules mocked:

  python3 tools/gigamac_bomb_msc_test.py GIGAMAC.mscsb [fighters/gigamac/gigamac.c] [FIGHTER_PARAM.bin]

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
Exit 1 on a failure.
"""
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
        self.w = {0x1000006: 0.0, 0x1000007: 1.0}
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
                v['lvl'] == w['lvl'] and v['sd'] >= 0 and v['part'] == 0 and v['bone'] == 0 and v['facing'] == 5 and \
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
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
