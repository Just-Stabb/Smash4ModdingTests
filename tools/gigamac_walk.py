#!/usr/bin/env python3
"""Giga Mac's long walk (GigaMac v4): each step covers a third of Smashville's main platform, then he holds the landing
for a moment before the next one. The step and the delay are one constant each (STEP_FRAMES, DELAY_FRAMES below; the
MSC's gm_walk_step() / gm_walk_delay() in fighters/gigamac/gigamac.c must match: `check` compares them).

  python3 tools/gigamac_walk.py build MAIN.pac VBN OUT.pac [--fp FIGHTER_PARAM.bin --fp-out OUT.bin]
      OUT.pac = MAIN.pac (Giga Mac's motion/body/main.pac) with WalkFast / WalkMiddle / WalkSlow replaced by the long
      walk (all three the same animation); --fp: kind 0x49's walk stats set to match (below)
  python3 tools/gigamac_walk.py check MAIN.pac VBN [--lvd XVillage00.lvd] [--fp FIGHTER_PARAM.bin] [--msc gigamac.c]
      measures the shipped walk: distance a step (from the animation's TransN and the fighter's scale), frames a step,
      the delay, how far a planted foot slides, Smashville's platform / 3 (--lvd), the stats (--fp) and the MSC's
      constants (--msc). Exit 1 on a mismatch.

How the walk moves him (fighters/gigamac/README.md "Long walk"):
- Giga Mac's Walk status runs on the MOTION kinetic type (0xF, as WalkBrake and the ground attacks do; Little Mac's
  walk uses the walk energy 0xE): he moves by the animation's TransN, times his scale (fighter_param `scale` 1.09).
  So the feet can't slide (a planted foot is fixed in the animation's ground space), each step is exactly the
  animation's step whatever the stick, and in the delay TransN doesn't move: speed 0.
- The MSC's walk exec (func_766, Little Mac's) keeps its normalised walk speed (work float 0x1000006: 0-1 of the stick)
  and sets the animation's rate = speed x work float 0x1000007, which func_762 sets to walk_speed_max / (the
  animation's TransN length / its end frame). walk_speed_max = the average speed (STEP_DIST / (STEP + DELAY)) makes
  that 1.0 at full tilt; walk_fast_ratio 0 keeps the rate proportional to the stick at every tilt (one tier: the
  three walk motions are the same animation anyway). Giga Mac's own exec (gm_walk_exec in gigamac.c) then forces the
  rate to 1.0 in the delays (a constant DELAY_FRAMES whatever the tilt; v24: DELAY_RATE, the delays' 20 motion
  frames in 15 game frames, the animation unchanged) and restarts the motion in the last delay,
  before the animation's end, so the loop never jumps TransN back.
- Little Mac's WalkBrake picks WalkBrakeL inside [walk_fast_ground_frame_1, _2) (Little Mac's: the left foot planted
  in front); set here to this walk's left-foot window (the three tiers' pairs alike).

The animation (from Giga Mac's own WalkFast, which stays the source of the upper body):
- frames: step 1 (left foot forward) STEP_FRAMES, delay DELAY_FRAMES, step 2 (right foot), delay; one more frame
  equal to frame 0 (TransN 2 steps on), as the game's loops end;
- TransN z: STEP_DIST / scale a step, eased in and out ((1 - cos(pi u)) / 2: peak speed pi / 2 x the step's mean);
  flat in the delays;
- the legs by two-bone IK (thigh and knee kept on the knee's own hinge, the knee's local z, as Giga Mac's animations
  bend it) to feet placed on the ground: in a step the back foot leaves first and swings to its new place in front,
  the front foot pushes off when the hip has passed it by PUSH_REACH and lands behind; both are off the ground in the
  middle of the step (a bounding stride: his legs are ~9.6 units, a step 46), the lead foot lands LAND_REACH ahead
  of TransN, the other just after; planted feet don't move. The hip rises LEAP_HEIGHT in the air, crouches at the
  push-off and the landing and settles back up in the delay;
- the upper body (arms, torso, head) from Giga Mac's WalkFast, one of its half-cycles a step (time-stretched), held
  at the landing pose through the delay.
"""
import argparse
import math
import os
import re
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402

# ---------------------------------------------------------------- the constants (tune here; the MSC's must match)
STEP_FRAMES = 50              # frames a step takes at full tilt (the animation's)
DELAY_FRAMES = 20             # frames he stands still after each step (always, whatever the tilt; v8: 24 -> 20)
DELAY_RATE = 1.3333334        # v24: the rate gm_walk_exec plays the delays at (gm_walk_drate(): 20 motion frames in 15)
STEP_DIST = 139.30 / 3        # game units a step: Smashville's main platform (ledge to ledge, XVillage00.lvd) / 3
SCALE = 1.09                  # fighter_param `scale` of kind 0x49 (Giga Mac's; the game scales TransN by it)
KIND = 0x49

WALKS = ('FitLittlemacBodyMainA01WalkFast.omo', 'FitLittlemacBodyMainA01WalkMiddle.omo',
         'FitLittlemacBodyMainA01WalkSlow.omo')
SRC = WALKS[0]
STANCE = 3.0                  # each foot this far in front of / behind TransN when he stands (model units)
PUSH_REACH = 5.0              # the front foot leaves when TransN is this far past it
LAND_REACH = 4.6              # the lead foot lands this far ahead of TransN
LEAD_LIFT, PUSH_LIFT = 4.0, 2.5   # how high each foot swings (model units)
LEAP_HEIGHT = 3.0             # the hip's rise in the air
CROUCH, LAND_DIP = 0.9, 1.2   # the hip's dips at the push-off / landing
SRC_STEP1 = (85.0, 135.0)     # the source WalkFast's half-cycle for the left foot's step (frames, mod 100)
SRC_STEP2 = (35.0, 85.0)
PLANTED_L, PLANTED_R = 60, 10  # source frames with that foot flat on the ground (its rotation / height / toe)
LEG = {'L': ('LLegJ', 'LKneeJ', 'LFootJ', 'LToeN'), 'R': ('RLegJ', 'RKneeJ', 'RFootJ', 'RToeN')}
LEG_BONES = {b for v in LEG.values() for b in v}


def cycle():
    return STEP_FRAMES + DELAY_FRAMES


def n_frames():
    """the loop's length (the animation has one frame more)"""
    return 2 * cycle()


def avg_speed():
    return STEP_DIST / cycle()


def ease(u):
    return (1 - math.cos(math.pi * u)) / 2


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


# ---------------------------------------------------------------- small numpy math
def q2m(q):
    return np.array(omo.qmat(q), dtype=float)


def m2q(m):
    return omo.mat2q([list(r) for r in m])


def m4(p, q, s=(1, 1, 1)):
    return np.array(omo.trs(p, q, s), dtype=float)


def qlerp(a, b, t):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    if np.dot(a, b) < 0:
        b = -b
    q = a * (1 - t) + b * t
    return tuple(q / np.linalg.norm(q))


def sample(o, h, fr, loop):
    """local (pos, quat, scale) of bone hash h at fractional frame fr (mod loop), linear between frames"""
    fr %= loop
    i = int(math.floor(fr))
    t = fr - i
    a, b = o.sample(h, i), o.sample(h, min(i + 1, o.frames - 1))
    p = tuple(a[0][k] * (1 - t) + b[0][k] * t for k in range(3))
    s = tuple(a[2][k] * (1 - t) + b[2][k] * t for k in range(3))
    return p, qlerp(a[1], b[1], t), s


# ---------------------------------------------------------------- the plan of one frame
def timeline(f):
    """(half 0 / 1 / 2, phase 'step' / 'delay', u in [0, 1))"""
    c = cycle()
    half, r = divmod(f, c)
    if r < STEP_FRAMES:
        return half, 'step', r / STEP_FRAMES
    return half, 'delay', (r - STEP_FRAMES) / DELAY_FRAMES


def step_model():
    return STEP_DIST / SCALE


def body_z(f):
    half, ph, u = timeline(f)
    return step_model() * (half + (ease(u) if ph == 'step' else 1.0))


def inv_ease(p):
    return math.acos(1 - 2 * min(1.0, max(0.0, p))) / math.pi


def phases():
    """(lead foot off, push foot off, lead foot on, push foot on) in step u"""
    s = step_model()
    lead_off = 0.04
    push_off = inv_ease((STANCE + PUSH_REACH) / s)
    lead_on = inv_ease(1 - (LAND_REACH - STANCE) / s)
    push_on = min(0.985, lead_on + 0.05)
    return lead_off, push_off, lead_on, push_on


def hip_dy(f):
    half, ph, u = timeline(f)
    lead_off, a, b, push_on = phases()
    if ph == 'delay':
        return -LAND_DIP * (1 - smoother(u))
    dy = 0.0
    if u < a:
        dy -= CROUCH * math.sin(math.pi * u / a) ** 2
    if a <= u < b:
        dy += LEAP_HEIGHT * math.sin(math.pi * (u - a) / (b - a))
    if u >= b:
        dy -= LAND_DIP * smoother((u - b) / (1 - b))
    return dy


def foot_plan(f, side, ya, x):
    """(ankle position (model space, TransN's ground), planted?, flight progress or None) of foot side at frame f"""
    s = step_model()
    half, ph, u = timeline(f)
    lead = 'L' if half % 2 == 0 else 'R'
    if half == 2:
        half, ph, u, lead = 1, 'delay', 1.0, 'R'
    z0 = s * half
    lead_off, push_off, lead_on, push_on = phases()
    if side == lead:
        start, end, off, on, lift = z0 - STANCE, z0 + s + STANCE, lead_off, lead_on, LEAD_LIFT
    else:
        start, end, off, on, lift = z0 + STANCE, z0 + s - STANCE, push_off, push_on, PUSH_LIFT
    if ph == 'delay' or u >= on:
        return np.array([x, ya, end]), True, None
    if u <= off:
        return np.array([x, ya, start]), True, None
    tau = (u - off) / (on - off)
    z = start + (end - start) * smoother(tau)
    y = ya + lift * math.sin(math.pi * tau)
    return np.array([x, y, z]), False, tau


# ---------------------------------------------------------------- build
def solve_leg(hip_w, leg_loc, knee_loc, foot_loc, target, pole):
    """thigh world rotation R1 and the knee's local z (quaternion type 6: x, y kept) putting the ankle at target.
    leg_loc / knee_loc / foot_loc: the source's local (pos, quat) of the thigh, knee and foot bones; hip_w: HipN's
    world 4x4. Returns (thigh world 3x3, knee local quat, reached ankle position)"""
    H = hip_w[:3, :3] @ np.array(leg_loc[0]) + hip_w[:3, 3]
    pk = np.array(knee_loc[0])
    pf = np.array(foot_loc[0])
    a, b = np.linalg.norm(pk), np.linalg.norm(pf)
    d_vec = target - H
    d = np.linalg.norm(d_vec)
    dmax = (a + b) * 0.999
    if d > dmax:
        d_vec *= dmax / d
        d = dmax
    u = d_vec / d
    v = pole - np.dot(pole, u) * u
    v /= np.linalg.norm(v)
    cos_al = (a * a + d * d - b * b) / (2 * a * d)
    al = math.acos(max(-1.0, min(1.0, cos_al)))
    K = H + a * (math.cos(al) * u + math.sin(al) * v)
    n = np.cross(u, v)
    n /= np.linalg.norm(n)
    R0 = hip_w[:3, :3] @ q2m(leg_loc[1])
    e1 = pk / a
    z = np.array([0.0, 0.0, 1.0])
    e3 = z - np.dot(z, e1) * e1
    e3 /= np.linalg.norm(e3)
    E = np.column_stack([e1, np.cross(e3, e1), e3])
    best = None
    for sgn in (1, -1):
        f1 = (K - H) / a
        f3 = sgn * n - np.dot(sgn * n, f1) * f1
        f3 /= np.linalg.norm(f3)
        F = np.column_stack([f1, np.cross(f3, f1), f3])
        R1 = F @ E.T
        diff = np.arccos(max(-1.0, min(1.0, (np.trace(R1.T @ R0) - 1) / 2)))
        if best is None or diff < best[0]:
            best = (diff, R1)
    R1 = best[1]
    qx, qy = knee_loc[1][0], knee_loc[1][1]

    def foot_at(zc):
        w2 = 1 - qx * qx - qy * qy - zc * zc
        q = (qx, qy, zc, math.sqrt(max(0.0, w2)))
        return K + R1 @ q2m(q) @ pf, q
    zs = np.linspace(-0.95, 0.95, 191)
    errs = [np.linalg.norm(foot_at(zc)[0] - H - d_vec) for zc in zs]
    i = int(np.argmin(errs))
    lo, hi = zs[max(0, i - 1)], zs[min(len(zs) - 1, i + 1)]
    for _ in range(40):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if np.linalg.norm(foot_at(m1)[0] - H - d_vec) < np.linalg.norm(foot_at(m2)[0] - H - d_vec):
            hi = m2
        else:
            lo = m1
    pos, qk = foot_at((lo + hi) / 2)
    return R1, qk, pos


def build_walk(src, bones):
    """the long walk Omo, built on src (Giga Mac's WalkFast Omo)"""
    names = {h: n for n, _p, h in bones}
    hashes = {n: h for n, _p, h in bones}
    parent = {n: (bones[p][0] if 0 <= p < len(bones) else None) for n, p, _h in bones}
    loop = src.frames - 1
    nf = n_frames() + 1
    # the planted references: ankle height, lateral place, world foot rotation, toe
    ref = {}
    for side, fr in (('L', PLANTED_L), ('R', PLANTED_R)):
        w = omo.world(src, bones, fr)
        foot = np.array(w[LEG[side][2]], dtype=float)
        ref[side] = {'ya': foot[1, 3], 'x': foot[0, 3], 'rot': foot[:3, :3] / np.linalg.norm(foot[:3, 0]),
                     'toe': src.sample(hashes[LEG[side][3]], fr)}
    hip_y = np.mean([src.sample(hashes['HipN'], i)[0][1] for i in range(loop)])
    out = {n: [] for n in names.values()}
    for f in range(nf):
        half, ph, u = timeline(f % n_frames()) if f < n_frames() else (0, 'step', 0.0)
        if half == 0:
            m = SRC_STEP1[0] + (SRC_STEP1[1] - SRC_STEP1[0]) * (u if ph == 'step' else 1.0)
        else:
            m = SRC_STEP2[0] + (SRC_STEP2[1] - SRC_STEP2[0]) * (u if ph == 'step' else 1.0)
        loc = {}
        for node in src.nodes:
            n = names.get(node[1])
            if n is None:
                continue
            loc[n] = list(sample(src, node[1], m, loop))
        loc['TransN'][0] = (0.0, 0.0, body_z(f))
        hp = loc['HipN'][0]
        loc['HipN'][0] = (hp[0], hip_y + hip_dy(f % n_frames()), hp[2])
        W = {}
        for n, _p, _h in bones:
            if n not in loc:
                continue
            pn = parent[n]
            mloc = m4(*loc[n])
            W[n] = W[pn] @ mloc if pn in W else mloc
        for side in ('L', 'R'):
            legb, kneeb, footb, toeb = LEG[side]
            target, planted, _tau = foot_plan(f % n_frames() if f < n_frames() else 0, side, ref[side]['ya'],
                                              ref[side]['x'])
            if f == n_frames():
                target = target + np.array([0, 0, 2 * step_model()])
            pole = np.array([0.15 if side == 'L' else -0.15, 0.0, 1.0])
            R1, qk, _pos = solve_leg(W['HipN'], loc[legb], loc[kneeb], loc[footb], target, pole)
            hipR = W['HipN'][:3, :3]
            loc[legb][1] = m2q(hipR.T @ R1)
            loc[kneeb][1] = qk
            Rk = R1 @ q2m(qk)
            if planted:
                Rf = ref[side]['rot']
            else:
                tau = _tau
                ang = math.radians(40) * math.sin(math.pi * min(1.0, tau / 0.35)) * (tau < 0.35) \
                    - math.radians(18) * math.sin(math.pi * max(0.0, (tau - 0.7) / 0.3)) * (tau > 0.7)
                c, s = math.cos(ang), math.sin(ang)
                pitch = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
                Rf = pitch @ ref[side]['rot']
            loc[footb][1] = m2q(Rk.T @ Rf)
            loc[toeb][1] = ref[side]['toe'][1]
        for n in loc:
            out[n].append(loc[n])
    walk = omo.Omo(src.encode())
    walk.frames = nf
    for node in walk.nodes:
        node[3] = [b''] * nf
    for node in list(walk.nodes):
        n = names.get(node[1])
        tr = omo.tracks(src, node[1])
        vals = out[n]
        omo.set_node(walk, node[1], pos=[v[0] for v in vals] if 'pos' in tr else None,
                     rot=[v[1] for v in vals] if 'rot' in tr else None,
                     scl=[v[2] for v in vals] if 'scl' in tr else None)
    return walk


def ground_windows():
    """(frame_1, frame_2) of the left foot's window (Little Mac's WalkBrake: inside it, WalkBrakeL): from the left
    foot's landing in step 1 to its take-off in step 2"""
    lead_off, push_off, lead_on, push_on = phases()
    return round(lead_on * STEP_FRAMES, 1), round(cycle() + push_off * STEP_FRAMES, 1)


def fp_values():
    f1, f2 = ground_windows()
    return {'walk_speed_max': round(avg_speed(), 4), 'walk_fast_ratio': 0.0,
            'walk_slow_ground_frame_1': f1, 'walk_slow_ground_frame_2': f2,
            'walk_middle_ground_frame_1': f1, 'walk_middle_ground_frame_2': f2,
            'walk_fast_ground_frame_1': f1, 'walk_fast_ground_frame_2': f2}


def build(args):
    bones = omo.vbn_read(args.vbn)
    entries = omo.pac_read(args.pac)
    src = omo.Omo(dict(entries)[SRC])
    walk = build_walk(src, bones).encode()
    out = [(n, walk if n in WALKS else d) for n, d in entries]
    omo.pac_write(args.out, out)
    print('%s: %s replaced (%d frames: step %d + delay %d, twice, + 1)' % (args.out, ', '.join(WALKS),
                                                                          n_frames() + 1, STEP_FRAMES, DELAY_FRAMES))
    if args.fp:
        import subprocess
        sets = ['%s=%s' % kv for kv in fp_values().items()]
        subprocess.run([sys.executable, os.path.join(HERE, 'fighter_param.py'), 'set', args.fp, args.fp_out,
                        str(KIND)] + sets, check=True)
        print('%s: kind 0x%X %s' % (args.fp_out, KIND, ' '.join(sets)))


# ---------------------------------------------------------------- check
def measure(walk, bones, scale):
    """{'steps': [(start, end, distance)], 'delays': [(start, end)], 'slide': max planted foot slide (game units)}"""
    hashes = {n: h for n, _p, h in bones}
    z = [walk.sample(hashes['TransN'], f)[0][2] for f in range(walk.frames)]
    moving = [abs(z[f + 1] - z[f]) > 1e-3 for f in range(walk.frames - 1)]
    steps, delays = [], []
    f = 0
    while f < len(moving):
        g = f
        while g < len(moving) and moving[g] == moving[f]:
            g += 1
        (steps if moving[f] else delays).append((f, g))
        f = g
    steps = [(a, b, (z[b] - z[a]) * scale) for a, b in steps]
    slide = 0.0
    feet = {}
    for f in range(walk.frames):
        w = omo.world(walk, bones, f)
        for side, name in (('L', 'LFootJ'), ('R', 'RFootJ')):
            feet.setdefault(side, []).append((w[name][1][3], w[name][2][3], w[name][0][3]))
    for side, ps in feet.items():
        low = min(p[0] for p in ps)
        for f in range(1, len(ps)):
            if ps[f][0] < low + 0.05 and ps[f - 1][0] < low + 0.05:
                d = math.hypot(ps[f][1] - ps[f - 1][1], ps[f][2] - ps[f - 1][2]) * scale
                slide = max(slide, d)
    return {'steps': steps, 'delays': delays, 'slide': slide, 'z': z}


def check(args):
    bad = []

    def ok(what, good, detail=''):
        print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
        if not good:
            bad.append(what)
    bones = omo.vbn_read(args.vbn)
    pac = dict(omo.pac_read(args.pac))
    scale = SCALE
    if args.fp:
        vals = fpm_get(args.fp, ['scale'] + list(fp_values()))
        scale = vals['scale']
        for k, want in fp_values().items():
            ok('fighter_param 0x%X %s' % (KIND, k), abs(vals[k] - want) < 1e-3, '%g (want %g)' % (vals[k], want))
    walks = [pac.get(n) for n in WALKS]
    ok('the three walk motions are the same animation', all(w == walks[0] for w in walks) and walks[0] is not None)
    walk = omo.Omo(walks[0])
    r = measure(walk, bones, scale)
    target = STEP_DIST
    if args.lvd:
        import lvd as L
        width = platform_width(L, args.lvd)
        target = width / 3
        print('     Smashville main platform: %.2f units ledge to ledge, / 3 = %.3f' % (width, target))
    for a, b, d in r['steps']:
        ok('step frames %d-%d: %.3f units in %d frames' % (a, b, d, b - a), abs(d - target) < 0.05 and
           b - a == STEP_FRAMES, 'want %.3f in %d' % (target, STEP_FRAMES))
    inner = [(a, b) for a, b in r['delays'] if b < walk.frames - 1]
    for a, b in inner + [d for d in r['delays'] if d not in inner]:
        ln = b - a
        print('     delay frames %d-%d (%d frames)' % (a, b, ln))
    ok('two steps a cycle', len(r['steps']) == 2, str(len(r['steps'])))
    ok('delays of %d frames' % DELAY_FRAMES, all(b - a == DELAY_FRAMES for a, b in r['delays']),
       ', '.join(str(b - a) for a, b in r['delays']))
    ok('planted feet do not slide', r['slide'] < 0.05, 'max %.4f units a frame' % r['slide'])
    end = walk.frames - 1
    ok('loop: %d frames + the end frame' % n_frames(), end == n_frames(), str(end))
    peak = max(abs(r['z'][f + 1] - r['z'][f]) for f in range(end)) * scale
    print('     speed at full tilt: average %.4f units / frame over a step + delay (%d frames), %.4f within a step, '
          'peak %.4f' % (2 * target / end, cycle(), target / STEP_FRAMES, peak))
    if args.msc:
        src = open(args.msc).read()
        for name, want in (('gm_walk_step', STEP_FRAMES), ('gm_walk_delay', DELAY_FRAMES)):
            m = re.search(r'int\s+%s\(\)\s*\{\s*return\s+([0-9.]+);' % name, src)
            got = float(m.group(1)) if m else None
            ok('%s %s in %s' % (name, got, os.path.basename(args.msc)), got == want, 'want %d' % want)
        m = re.search(r'float\s+gm_walk_drate\(\)\s*\{\s*return\s+([0-9.]+)f;', src)
        got = float(m.group(1)) if m else None
        ok('gm_walk_drate %s in %s (v24)' % (got, os.path.basename(args.msc)), got == DELAY_RATE,
           'want %g' % DELAY_RATE)
    print('%d failed' % len(bad))
    return 1 if bad else 0


def platform_width(L, path):
    """Smashville's main floor: the widest collision's two ledges' distance"""
    lv = L.LVD(path)
    best = 0.0
    for c in lv.collisions:
        xs = [cl.x for cl in c.cliffs]
        if len(xs) >= 2:
            best = max(best, max(xs) - min(xs))
    return best


def fpm_get(path, names):
    import subprocess
    out = subprocess.run([sys.executable, os.path.join(HERE, 'fighter_param.py'), 'get', path, str(KIND)] + names,
                         check=True, capture_output=True, text=True).stdout
    vals = {}
    for line in out.splitlines():
        k, _eq, v = line.partition(' = ')
        if k.strip() in names:
            vals[k.strip()] = float(v)
    return vals


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('pac')
    b.add_argument('vbn')
    b.add_argument('out')
    b.add_argument('--fp')
    b.add_argument('--fp-out')
    c = sub.add_parser('check')
    c.add_argument('pac')
    c.add_argument('vbn')
    c.add_argument('--lvd')
    c.add_argument('--fp')
    c.add_argument('--msc')
    args = ap.parse_args()
    if args.cmd == 'build':
        build(args)
        return 0
    return check(args)


if __name__ == '__main__':
    sys.exit(main())
