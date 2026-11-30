#!/usr/bin/env python3
"""Cementoss v3.4.1: MHUR's Cascade particle systems (UE4) as Smash 4 eft emitter sets (fighters/cementoss/README.md
"v3.4.1").

Each MHUR ParticleSystem (read from the asset library's props: every module's baked lookup table) becomes one emitter
set of his bank. Each Cascade emitter (LOD 0) is cloned from a Smash template whose shader fits it and given MHUR's
texture (its material instance chain's texture, the channels its texR / G / B / A or alphaR... scalars pick, to the
power PT_Alpha_Power; a SubUV flipbook's brightest early cell), colour / alpha over life, life, spawn (rate, bursts,
duration, loops, delay), size over life, start velocity / radial velocity, start location (box, sphere, cylinder),
sprite rotation and rate, acceleration and drag, camera offset. Units: 0.13048 Smash units per MHUR cm (UNIT); UE's
X Y Z -> the effect's X Z Y (as cementoss_fx's slash: UE's up onto Smash's Y; the calls place the effect's frame).

  sprites (TypeData none / GPU)  -> a billboard (Mario's PtcMarioPumpMax flare1 additive, PtcMarioFireball's smoke
                                    normal); OrientationAxisLock sprites too (the side camera sees a plate edge-on)
  meshes (TypeDataMesh)          -> a type-2 plate mesh (common PtcCommonBombE ring5 additive / impact3 normal): the
                                    mesh stored so the plate's (x, y, z) -> (x, z, -y) draws it in place, its start
                                    size and start rotation baked in, MeshRotationRate as the particle's spin
  Light modules                  -> a soft flash sprite (the light's colour and radius): eft has no dynamic light
  skipped (listed)               : refraction / distortion materials, ribbons, emitters whose LOD 0 is off

HDR colour (MHUR's emissive colours run to 10): eft clamps colour to 1, so a colour over 1 is drawn additively as its
hue (each colour over its brightest channel) with alpha x that channel (at most 1): cementoss_fx's slash rule.
Translucent emitters with colour <= 1 stay normal-blend (smoke, dust); additive materials stay additive.

  python3 -I tools/cementoss_cascade.py build ASSETS COMMON_PTCL IN_EFFECT_DIR OUT_EFFECT_DIR OUT_IDS.json
  python3 -I tools/cementoss_cascade.py dump ASSETS SYSTEM            (what each emitter reads as)
  python3 -I tools/cementoss_cascade.py preview IN_EFFECT_DIR IDS.json OUT.png      (each set alone, side view)
  python3 -I tools/cementoss_cascade.py moves EFFECT_BIN EFFECT_DIR IDS.json MAIN_PAC MODEL_DIR GAME_BIN OUT.png
      (each move with its calls on his posed model: cementoss_fx.py scripts --fx's effect.bin)
IN_EFFECT_DIR: his effect folder after cementoss_fx.py build (the slash set at entry 0x16); the new sets follow.
"""
import json
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

UNIT = 0.13048
BANK = 0x348
FOREVER = 0x7FFFFFFF
TEX = 128                       # texture side (BC4)
FLASH_MAX = 20.0                # a light's flash sprite: at most this wide (units)
FLASH_ALPHA = 0.25              # and this bright at most (additive; eft has no dynamic light)
CEMENT_GREY = np.array([0.56, 0.54, 0.5])   # MHUR's cement debris (lit, its packed _RGBA texture holds no colour)
SOLID_EDGE = 0.35               # a mask this bright along its border is a scrolling band (no scroll here): skipped
MAX_EMITTERS = 16

# MHUR system -> set name (his bank) [, frames]. The order is the efc order (ids 0x0348_0017 on). The frames: MHUR plays
# these through an ANS_PlayEffect notify state, which ends the looping emitters after its duration (attack01_01 0.237 s,
# ActivateLoop 0.267 s, skill03Fire_L4_02 0.541 s): their emission ends that many frames in (no terminate needed; a
# script that runs again (a looping motion) makes them again). skill01Activate_00 (an AN_PlayEffect: MHUR's notify
# gives no end; its glow loops forever) gets attack01_01's 14 (the same glow emitter): Smash 4 never ends a following
# effect at a status change (port_check E12)
SYSTEMS = [
    ('Character/Ch101/Effect/Effect/PS_Ch101_attack01_01', 'PtcCementossHandGlow', 14),
    ('Character/Ch101/Effect/Effect/PS_Ch101_attack01_Light', 'PtcCementossAtkLight'),
    ('Character/Ch101/Effect/Effect/PS_Ch101_attack03_00', 'PtcCementossJab3'),
    ('Character/Ch101/Effect/Effect/PS_Ch101_attack03_01', 'PtcCementossJab3End'),
    ('Character/Ch101/Effect/Effect/PS_Ch101_attack03_Light', 'PtcCementossJab3Light'),
    ('Character/Ch101/Effect/Effect/PS_Ch101_skill01Activate_00', 'PtcCementossBetaHand', 14),
    ('Character/Ch101/Effect/Effect/PS_Ch101_skill01ActivateLoop_00', 'PtcCementossBetaHandLoop', 16),
    ('Character/Ch101/Effect/Effect/PS_Ch101_skill01_Light', 'PtcCementossBetaLight'),
    ('Character/Ch101/Effect/Effect/PS_Ch101_skill01Activate_L3_01', 'PtcCementossBetaSlam'),
    ('Character/Ch101/Effect/Effect/PS_Ch101_skill03Fire_L4_02', 'PtcCementossGammaHold', 32),
    ('Character/Ch101/Effect/Effect/PS_Ch101_skill03Fire_L4_00', 'PtcCementossGammaFire'),
    ('Effect/Common/Effect/PS_ef_Set_Jump02', 'PtcCementossGammaJump'),
    ('Effect/Common/Effect/PS_ef_Set_Dmg00_Dowm_concrete', 'PtcCementossJumpLand'),
]
# not built yet (README "v3.4.1: not yet"): the taunts' P_ef_EmotionAct002 / 003 / 007_01, PS_Ch101_EmotionAct008
# (MHUR's procedural manga-image shaders M_ef_image_00 / 01 and M_ef_shockWave_tr: gradients, dot screens, polar
# patterns, no plain texture to take), the balls' skill02Bullet / skill03Bullet, the blocks' skill02ConcreteAppear /
# spWallBreak_00 / skill03EnvHit_00
# templates: (kind, blend) -> (source, set name, emitter name); source 'his' = his own bank (Mario's), 'common'
TEMPLATES = {('sprite', 1): ('his', 'PtcMarioPumpMax', 'flare1'),
             ('sprite', 0): ('his', 'PtcMarioFireball', 'PtcMarioFireballSmoke_Copy2'),
             ('streak', 1): ('his', 'PtcMarioSupermant2', 'line1'),       # type 3: along its velocity
             ('mesh', 1): ('common', 'PtcCommonBombE', 'ring5'),
             ('mesh', 0): ('common', 'PtcCommonBombE', 'impact3')}
SKIP_MATERIAL = ('stealth', 'distortion', 'Distortion', 'dist_', 'refract')


def C(v):
    """UE X Y Z (cm) -> the effect's X Z Y (units)"""
    v = np.asarray(v, float).ravel()
    if len(v) < 3:                           # an unbaked distribution read as a scalar: none
        v = np.zeros(3)
    return np.array([v[0], v[2], v[1]]) * UNIT


# ---------------------------------------------------------------- UE data
def table(dist, x=0.0):
    """a FRawDistribution's baked table at x: (lo, hi) arrays (Op 2: uniform min / max; else lo = hi)"""
    if not isinstance(dist, dict) or 'Table' not in dist:      # an unbaked distribution: its constant / range
        d = dist if isinstance(dist, dict) else {}
        lo = d.get('MinValueVec', [d.get('MinValue', d.get('Constant', 0.0))])
        hi = d.get('MaxValueVec', [d.get('MaxValue', d.get('Constant', 0.0))])
        return np.array(lo, float), np.array(hi, float)
    t = dist['Table']
    vals = t['Values']
    n = max(int(t.get('EntryCount', 1)), 1)
    stride = int(t.get('EntryStride', 1)) or 1
    sub = int(t.get('SubEntryStride', 0) or 0)
    if n == 1:
        i0 = i1 = 0
        f = 0.0
    else:
        k = (x - t.get('TimeBias', 0.0)) * t.get('TimeScale', 0.0)
        k = min(max(k, 0.0), n - 1.0)
        i0 = int(math.floor(k))
        i1 = min(i0 + 1, n - 1)
        f = k - i0

    def entry(i):
        e = np.array(vals[i * stride:(i + 1) * stride], float)
        if t.get('Op') in (2, 3) and sub:                # uniform / uniform curve: min, max
            return e[:sub], e[sub:2 * sub]
        return e, e
    a0, b0 = entry(i0)
    a1, b1 = entry(i1)
    return a0 * (1 - f) + a1 * f, b0 * (1 - f) + b1 * f


def mean(dist, x=0.0):
    lo, hi = table(dist, x)
    return (lo + hi) / 2


def curve(dist, n=101):
    return np.array([mean(dist, x) for x in np.linspace(0, 1, n)])


class Assets:
    def __init__(self, root):
        self.root = root
        self.index = json.load(open(os.path.join(root, 'index.json')))

    def props(self, path):
        return json.load(open(os.path.join(self.root, 'props', path + '.json')))

    def entry(self, ref):
        p = '/Game/' + ref.split(':/Game/')[1].split('.')[0] if ':/Game/' in ref else ref
        return p, self.index.get(p)

    def png(self, ref):
        p, _e = self.entry(ref)
        f = os.path.join(self.root, p[len('/Game/'):] + '.png')
        return f if os.path.exists(f) else None

    def material(self, ref):
        """the instance chain merged (child over parent): texture / scalar / vector params, the base material's name,
        the blend mode (BasePropertyOverrides, else the base name's _tr / _ad / _ma)"""
        tex, sc, vec, names, blend = {}, {}, {}, [], None
        while ref:
            p, e = self.entry(ref)
            if e is None:
                break
            names.append(p.split('/')[-1])
            for d, k in ((tex, 'texture_params'), (sc, 'scalar_params'), (vec, 'vector_params')):
                for kk, vv in (e.get(k) or {}).items():
                    d.setdefault(kk, vv)
            if blend is None:
                try:
                    pr = self.props(p[len('/Game/'):])[0]['properties']
                    blend = (pr.get('BasePropertyOverrides') or {}).get('BlendMode')
                except (OSError, KeyError, IndexError):
                    pass
            ref = e.get('parent')
        base = names[-1] if names else ''
        if blend is None:
            blend = 'BLEND_Additive' if '_ad' in base.lower() else 'BLEND_Translucent'
        return dict(names=names, tex=tex, scalars=sc, vectors=vec, base=base, blend=blend)


def system(assets, path):
    """[emitter dict] of a ParticleSystem (LOD 0 of each emitter)"""
    d = assets.props(path)

    def ex(ref):
        return d[int(ref.split(':')[1])] if isinstance(ref, str) and ref.startswith('export:') else None
    out = []
    psys = next(e for e in d if e['class'] == 'ParticleSystem')
    for eref in psys['properties']['Emitters']:
        e = ex(eref)
        if e is None or not e['class'].endswith('Emitter'):
            continue
        lods = [ex(r) for r in e['properties']['LODLevels']]
        lod = next((l for l in lods if l['properties'].get('Level', 0) == 0), lods[0])
        lp = lod['properties']
        req = ex(lp['RequiredModule'])['properties']
        mods = []
        for m in lp.get('Modules', []):
            mm = ex(m)
            if mm is None:
                continue
            mods.append((mm['class'].replace('ParticleModule', ''), mm['properties']))
        spawn = ex(lp['SpawnModule'])['properties'] if lp.get('SpawnModule') else {}
        td = ex(lp.get('TypeDataModule'))
        out.append(dict(name=e['properties'].get('EmitterName', 'None'), enabled=lp.get('bEnabled', True),
                        req=req, mods=mods, spawn=spawn,
                        typedata=td['class'].replace('ParticleModuleTypeData', '') if td else None,
                        mesh=td['properties'].get('Mesh', '').split('.')[-1] if td else None,
                        td=td['properties'] if td else {}))
    return out


def mod(em, name):
    """the first enabled module of a class (Size_Seeded counts as Size)"""
    for n, p in em['mods']:
        if n.split('_')[0] == name and p.get('bEnabled', True) is not False:
            return p
    return None


# ---------------------------------------------------------------- the emitter as eft sees it
def read(assets, em):
    """the converted parameters of one Cascade emitter (frames, units, the effect's axes) and the notes"""
    notes = []
    req = em['req']
    mat = assets.material(req['Material'])
    life_lo, life_hi = table(mod(em, 'Lifetime')['Lifetime']) if mod(em, 'Lifetime') else (np.ones(1), np.ones(1))
    life = max(1, int(round(float(life_lo[0] + life_hi[0]) / 2 * 60)))
    life_rand = int(round(abs(float(life_hi[0] - life_lo[0])) * 60))
    # spawn
    sp = em['spawn']
    rate = float(mean(sp['Rate'])[0]) * float(mean(sp['RateScale'])[0]) if sp.get('Rate') else 0.0
    if sp.get('bProcessSpawnRate') is False:
        rate = 0.0
    bursts = [(it.get('Time', 0.0), it.get('Count', 0)) for it in (sp.get('BurstList') or {}).get('items', [])]
    if sp.get('BurstScale'):
        bs = float(mean(sp['BurstScale'])[0])
        if bs > 0:
            bursts = [(t, c * bs) for t, c in bursts]
    dur = float(req.get('EmitterDuration', 1.0))
    loops = int(req.get('EmitterLoops', 1 if 'EmitterLoops' in req else 0))
    delay = float(req.get('EmitterDelay', 0.0))
    # size
    sz = mod(em, 'Size')
    s_lo, s_hi = table(sz['StartSize']) if sz else (np.full(3, 1.0), np.full(3, 1.0))
    size = (s_lo + s_hi) / 2
    size_rand = float(np.max(np.abs(s_hi - s_lo) / np.maximum(np.abs(size), 1e-6))) / 2
    lm = mod(em, 'SizeMultiplyLife')
    mul = curve(lm['LifeMultiplier']) if lm else np.ones((101, 3))
    if mul.ndim == 1:
        mul = np.repeat(mul[:, None], 3, 1)
    if lm:
        for k, f in enumerate(('MultiplyX', 'MultiplyY', 'MultiplyZ')):
            if lm.get(f, True) is False:
                mul[:, k] = 1.0
    # colour / alpha
    col = mod(em, 'ColorOverLife')
    rgb = np.ones((101, 3))
    alpha = np.ones(101)
    if col:
        rgb = curve(col['ColorOverLife']) if 'ColorOverLife' in col else rgb
        alpha = curve(col['AlphaOverLife'])[:, 0] if 'AlphaOverLife' in col else alpha
    c0 = mod(em, 'Color')
    if c0:
        rgb = rgb * mean(c0['StartColor'])[None, :3] if 'StartColor' in c0 else rgb
        alpha = alpha * float(mean(c0['StartAlpha'])[0]) if 'StartAlpha' in c0 else alpha
    cs = mod(em, 'ColorScaleOverLife')
    if cs:
        if cs.get('bEmitterTime'):
            notes.append('colour scale over emitter time taken over the particle life')
        rgb = rgb * curve(cs['ColorScaleOverLife'])[:, :3] if 'ColorScaleOverLife' in cs else rgb
        alpha = alpha * curve(cs['AlphaScaleOverLife'])[:, 0] if 'AlphaScaleOverLife' in cs else alpha
    if rgb.ndim == 1:
        rgb = np.repeat(rgb[:, None], 3, 1)
    rgb = np.clip(rgb, 0, None)
    alpha = np.clip(alpha, 0, None)
    # motion
    vel = np.zeros(3)
    vel_spread = np.zeros(3)
    radial = 0.0
    v = mod(em, 'Velocity')
    if v:
        lo, hi = table(v['StartVelocity']) if 'StartVelocity' in v else (np.zeros(3), np.zeros(3))
        vel = C((lo + hi) / 2) / 60
        vel_spread = np.abs(C((hi - lo) / 2)) / 60
        if 'StartVelocityRadial' in v:
            radial = float(mean(v['StartVelocityRadial'])[0]) * UNIT / 60
    loc = np.zeros(3)
    vol = (0, np.zeros(3))
    lmod = mod(em, 'Location')
    if lmod and 'StartLocation' in lmod:
        lo, hi = table(lmod['StartLocation'])
        loc = C((lo + hi) / 2)
        half = np.abs(C((hi - lo) / 2))
        if half.max() > 0.05:
            vol = (11, half)                     # box (fill)
    for n, p in em['mods']:
        if n.startswith('LocationPrimitiveSphere'):
            r = float(mean(p['StartRadius'])[0]) * UNIT if 'StartRadius' in p else 0.0
            if 'StartLocation' in p:
                loc = loc + C(mean(p['StartLocation']))
            if p.get('Velocity'):
                radial += r * float(mean(p['VelocityScale'])[0]) / 60 if 'VelocityScale' in p else r / 60
            vol = (7 if p.get('SurfaceOnly') is not True else 4, np.full(3, r))
        elif n.startswith('LocationPrimitiveCylinder'):
            r = float(mean(p['StartRadius'])[0]) * UNIT if 'StartRadius' in p else 0.0
            h = float(mean(p['StartHeight'])[0]) * UNIT if 'StartHeight' in p else 0.0
            if 'StartLocation' in p:
                loc = loc + C(mean(p['StartLocation']))
            if p.get('Velocity'):
                radial += r * float(mean(p['VelocityScale'])[0]) / 60 if 'VelocityScale' in p else r / 60
            vol = (3, np.array([r, h / 2, r]))  # a disc (XZ) about the effect's Y (UE's Z)
            if p.get('HeightAxis', 'PMLPC_HEIGHTAXIS_Z') != 'PMLPC_HEIGHTAXIS_Z':
                notes.append('cylinder axis %s taken as up' % p.get('HeightAxis'))
        elif n == 'LocationDirect':
            notes.append('LocationDirect: not converted')
    grav = np.zeros(3)
    for n, p in em['mods']:
        if n in ('AccelerationConstant', 'Acceleration'):
            grav = grav + C(mean(p['Acceleration'])) / 3600
        elif n == 'AccelerationOverLifetime':
            grav = grav + C(curve(p['AccelOverLife']).mean(0)) / 3600
            notes.append('acceleration over life averaged')
    drag = 1.0
    dm = mod(em, 'AccelerationDrag')
    if dm:
        k = float(mean(dm['DragCoefficientRaw'] if 'DragCoefficientRaw' in dm else dm['DragCoefficient'])[0]) \
            if ('DragCoefficientRaw' in dm or 'DragCoefficient' in dm) else 0.0
        drag = float(np.clip(1 - k / 60, 0.5, 1.0))
    rot0, rot_rand, spin, spin_rand = 0.0, 0.0, 0.0, 0.0
    r = mod(em, 'Rotation')
    if r and 'StartRotation' in r:
        lo, hi = table(r['StartRotation'])
        rot0, rot_rand = float(lo[0] + hi[0]) / 2 * 2 * math.pi, float(hi[0] - lo[0]) * 2 * math.pi
    r = mod(em, 'RotationRate')
    if r and 'StartRotationRate' in r:
        lo, hi = table(r['StartRotationRate'])
        spin, spin_rand = float(lo[0] + hi[0]) / 2 * 2 * math.pi / 60, float(hi[0] - lo[0]) * 2 * math.pi / 60
    mrot = np.zeros(3)
    mspin = np.zeros(3)
    r = mod(em, 'MeshRotation')
    if r and 'StartRotation' in r:
        mrot = mean(r['StartRotation'])
        if float(np.max(np.abs(np.subtract(*table(r['StartRotation']))))) > 0.01:
            notes.append('mesh start rotation random: its mean')
    r = mod(em, 'MeshRotationRate')
    if r and 'StartRotationRate' in r:
        mspin = mean(r['StartRotationRate'])
    cam = mod(em, 'CameraOffset')
    cam_off = float(mean(cam['CameraOffset'])[0]) * UNIT if cam and 'CameraOffset' in cam else 0.0
    light = mod(em, 'Light')
    sub = (int(req.get('SubImages_Horizontal', 1)), int(req.get('SubImages_Vertical', 1)))
    subuv = mod(em, 'SubUV')
    sub_index = curve(subuv['SubImageIndex'])[:, 0] if subuv and 'SubImageIndex' in subuv else None
    if mod(em, 'OrientationAxisLock'):
        notes.append('axis lock (%s) drawn as a billboard' % mod(em, 'OrientationAxisLock').get('LockAxisFlags'))
    for n, _p in em['mods']:
        if n in ('VectorFieldLocal', 'Collision', 'PivotOffset', 'SizeScale', 'Attractor', 'Orbit') or \
                n.startswith('VectorField'):
            notes.append(n + ': not converted')
    return dict(mat=mat, life=life, life_rand=life_rand, rate=rate, bursts=bursts, dur=dur, loops=loops,
                delay=delay, size=size, size_rand=size_rand, mul=mul, rgb=rgb, alpha=alpha, vel=vel,
                vel_spread=vel_spread, radial=radial, loc=loc, vol=vol, grav=grav, drag=drag, rot0=rot0,
                rot_rand=rot_rand, spin=spin, spin_rand=spin_rand, mrot=mrot, mspin=mspin, cam=cam_off,
                light=light, sub=sub, sub_index=sub_index, notes=notes,
                screen=req.get('ScreenAlignment', 'PSA_Square'))


def mask(assets, mat, sub=(1, 1), sub_index=None, size=TEX, mesh=False):
    """the material's alpha shape (0..1, size x size): the texture's channels weighted by texR / G / B / A (or an
    alpha texture's by alphaR...), x the colour texture's, ^ PT_Alpha_Power; a SubUV sheet's brightest cell among
    the ones its index curve shows over the first half of the life"""
    from PIL import Image
    sc = mat['scalars']

    def chan(ref, prefix, default):
        f = assets.png(ref) if ref else None
        if f is None:
            return None
        img = np.asarray(Image.open(f).convert('RGBA').resize((512, 512), Image.LANCZOS), float) / 255.0
        w = np.array([sc.get(prefix + c, d) for c, d in zip('RGBA', default)], float)
        if w.sum() <= 0:
            w = np.array(default, float)
        return (img * w[None, None, :]).sum(2)
    tex = mat['tex']
    if opaque(mat, mesh):                    # a lit, opaque (masked) mesh: its silhouette only
        return np.ones((size, size))
    coltex = tex.get('texture') or tex.get('tex') or tex.get('Texture')
    alphatex = tex.get('alpha') or tex.get('aplha') or tex.get('opacity')
    masktex = tex.get('mask_texture') or tex.get('maskTex')
    layers = [chan(alphatex, 'alpha', (1, 0, 0, 0)) if alphatex else None,
              chan(coltex, 'tex', (1, 0, 0, 0)) if coltex else None,
              chan(masktex, 'mask_Tex', (1, 0, 0, 0)) ** (2 if 'mistMask' in masktex else 1) if masktex else None]
    layers = [x for x in layers if x is not None]
    if not layers and tex:
        layers = [chan(next(iter(tex.values())), 'tex', (1, 0, 0, 0))]
    m = None
    for x in layers:
        if x is not None:
            m = x if m is None else m * x
    if m is None:
        m = np.ones((size, size))
    m = np.clip(m, 0, 1) ** float(sc.get('PT_Alpha_Power', 1.0))
    nx, ny = sub
    if nx * ny > 1:
        h, w = m.shape
        cells = [m[j * h // ny:(j + 1) * h // ny, i * w // nx:(i + 1) * w // nx] for j in range(ny) for i in range(nx)]
        idx = sorted(set(int(round(v)) for v in (sub_index[:50] if sub_index is not None else [0])))
        idx = [i for i in idx if 0 <= i < len(cells)] or [0]
        m = max((cells[i] for i in idx), key=lambda c: c.sum())
    img = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    return np.asarray(img, float) / 255.0


def opaque(mat, mesh=True):
    """a lit, opaque mesh (MHUR's rock / cement debris): drawn solid in the cement's grey"""
    return mesh and (mat['blend'] in ('BLEND_Masked', 'BLEND_Opaque') or 'rock' in mat['base'].lower())


def soft_disc(size=64):
    y, x = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    return np.clip(1 - np.sqrt(x * x + y * y), 0, 1) ** 2


def emission(r):
    """eft timing (start, end, interval, rate per emission) from the Cascade spawn: bursts (Time x the duration)
    or the rate (per second) over the duration x loops (0 loops: until the call ends)"""
    delay = int(round(r['delay'] * 60))
    burst_total = sum(c for _t, c in r['bursts'])
    dur_f = r['dur'] * 60
    if r['rate'] > 0 and r['rate'] * r['dur'] >= burst_total:
        per = r['rate'] / 60
        interval = max(0, int(round(1 / per)) - 1) if per < 1 else 0
        each = max(1.0, per) if per >= 1 else 1.0
        end = FOREVER if r['loops'] == 0 else delay + max(1, int(round(dur_f * r['loops'])))
        return delay, end, interval, float(each)
    if r['bursts']:
        t0 = min(t for t, _c in r['bursts'])
        start = delay + int(round(t0 * dur_f))
        return start, start + 1, 0, float(max(1, burst_total))
    return delay, delay + 1, 0, 1.0


# ---------------------------------------------------------------- building
def hdr_split(rgb, alpha):
    """(hue [101, 3], alpha [101], peak): colour over its brightest channel, alpha x it (at most 1)"""
    peak = np.maximum(rgb.max(1), 1e-6)
    return rgb / peak[:, None], np.minimum(alpha * peak, 1.0), float(peak.max())


def mesh_q(assets, name, size, mrot):
    """the mesh (MHUR cm, x the start size, turned by the start rotation in UE's own axes) in the effect's axes, then
    stored for a type-2 plate ((x, y, z) -> (x, z, -y) when drawn: q = (x, -z, y))"""
    import ue4_cooked as UC
    path = [os.path.join(dp, name + '.pskx') for dp, _d, fs in os.walk(os.path.join(assets.root, 'Effect'))
            if name + '.pskx' in fs]
    if not path:
        path = [os.path.join(dp, name + '.pskx') for dp, _d, fs in os.walk(assets.root) if name + '.pskx' in fs]
    m = UC.pskx_mesh(path[0])
    P = m.positions * np.asarray(size, float)
    # UE FRotator from MeshRotation's turns (x roll, y pitch, z yaw)
    import cementoss_fx as F
    R = F.rotator(float(mrot[1]) * 360, float(mrot[2]) * 360, float(mrot[0]) * 360)
    P = P @ R.T
    E = np.stack([C(p) for p in P]) if len(P) else P
    q = np.stack([E[:, 0], -E[:, 2], E[:, 1]], 1)
    tris = np.asarray(m.indices, np.int64).reshape(-1, 3)[:, [0, 2, 1]]       # the axis swap mirrors: winding
    fn = np.cross(q[tris[:, 1]] - q[tris[:, 0]], q[tris[:, 2]] - q[tris[:, 0]])
    nrm = np.zeros_like(q)
    for k in range(3):
        np.add.at(nrm, tris[:, k], fn)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    return q, nrm, np.ones((len(q), 4)), m.uvs[0], tris.reshape(-1)


def convert(p, com, assets, em, r, cache):
    """one eft emitter for Cascade emitter em (read() as r): (bytes, notes) or (None, reason)"""
    import xv2_to_ptcl as X
    notes = list(r['notes'])
    mname = r['mat']['names'][0] if r['mat']['names'] else '?'
    if any(s in mname for s in SKIP_MATERIAL):
        return None, 'refraction material %s' % mname
    if em['typedata'] == 'Ribbon':
        return None, 'ribbon (%s)' % mname
    if r['light'] is None and float(r['rgb'].max()) < 0.05:
        return None, 'colour %.2f: nothing shows' % float(r['rgb'].max())
    if not em['enabled']:
        return None, 'LOD 0 off'
    mesh = em['typedata'] == 'Mesh'
    if opaque(r['mat'], mesh):               # MHUR's lit cement debris: unlit here, in the cement's grey
        r = dict(r, rgb=r['rgb'] * CEMENT_GREY[None, :])
        notes.append('lit debris: unlit, cement grey')
    hue, a_hdr, peak = hdr_split(r['rgb'], r['alpha'])
    additive = (r['mat']['blend'] in ('BLEND_Additive',) or peak > 1.05) and not opaque(r['mat'], mesh)
    is_light = r['light'] is not None
    kind = 'mesh' if em['typedata'] == 'Mesh' and not is_light else 'sprite'
    if kind == 'sprite' and r['screen'] == 'PSA_Velocity' and additive and not is_light:
        kind = 'streak'
    src, sname, ename = TEMPLATES[(kind, 1 if (additive or is_light) else 0)]
    base = p if src == 'his' else com
    si = base.find_set(sname)
    k = [base.emitter_name(e['data']) for e in base.sets[si]['emitters']].index(ename)
    out = p.emitter_bytes(si, k) if src == 'his' else p.import_emitter(com, si, k)
    # texture
    if is_light:
        shape = soft_disc(TEX)
        notes.append('light as a flash sprite')
    else:
        shape = mask(assets, r['mat'], r['sub'], r['sub_index'], mesh=mesh)
        edge = np.r_[shape[0], shape[-1], shape[:, 0], shape[:, -1]].mean()
        if not opaque(r['mat'], mesh) and edge > SOLID_EDGE:
            return None, 'a band texture solid to its border (%.2f: MHUR scrolls it; no scroll here)' % edge
    key = shape.tobytes()
    r8 = (np.clip(shape, 0, 1) * 255 + 0.5).astype(np.uint8)
    rgba = np.stack([r8, r8, r8, r8], 2)
    p.set_texture(out, 0, rgba, 0x34, comp_sel=0)
    cache[key] = True
    for slot in (1, 2):                      # no second texture
        o = 0x40 + 0xD8 * slot
        if p.texres(out, slot)['native_size']:
            struct.pack_into('>HH', out, o, 0, 0)
            struct.pack_into('>IIIIII', out, o + 0x20, 0, 0, 0, 0, 0, 0)
    p.set_field(out, 'tex0_uv_scale', [1.0, 1.0])
    # blend, colour, alpha
    p.set_field(out, 'blend_type', 1 if (additive or is_light) else 0)
    if is_light:
        lc = r['light']
        lcol = curve(lc['ColorScaleOverLife'])[:, :3] if 'ColorScaleOverLife' in lc else np.ones((101, 3))
        bright = curve(lc['BrightnessOverLife'])[:, 0] if 'BrightnessOverLife' in lc else np.ones(101)
        rad = float(mean(lc['RadiusScale'])[0]) if 'RadiusScale' in lc else 1.0
        rgbl = r['rgb'] * lcol
        hue, a_hdr, peak = hdr_split(rgbl, np.clip(FLASH_ALPHA * bright / max(bright.max(), 1e-6), 0, 1))
        lit = float(np.max(r['size'])) * rad                      # the light's radius (cm)
        d = min(lit * 0.3, FLASH_MAX / UNIT)                       # a flash, not the lit area: 0.3 of the
        r = dict(r, size=np.full(3, d))                            # radius, at most FLASH_MAX wide
        notes.append('flash: light radius %.0f cm -> %.1f units wide, peak %.1f' % (lit, d * UNIT, peak))
    if additive or is_light:
        rgb, alpha = hue, a_hdr
    else:
        rgb, alpha = np.clip(r['rgb'], 0, 1), np.clip(r['alpha'], 0, 1)
    keys, secs = X.color_fit(rgb)
    for track in (0, 1):
        if p.field(out, 'color%d_type' % track) == 2:
            p.set_color_keys(out, track, [(*map(float, kk), 1.0) for kk in keys])
        else:
            p.set_color_keys(out, track, [(*map(float, rgb.mean(0)), 1.0)])
    p.set_field(out, 'color_section1', [int(secs[0])] * 2)
    p.set_field(out, 'color_section2', [int(secs[1])] * 2)
    p.set_field(out, 'color_section3', [int(secs[2])] * 2)
    p.set_field(out, 'color_repeat', [1, 1])
    p.set_field(out, 'color_scale', 1.0)
    a0, a1, a2, s1, s2 = (float(np.squeeze(v)) for v in X.three_key(alpha))
    p.set_field(out, 'alpha_init', a0)
    p.set_field(out, 'alpha_diff21', a1 - a0)
    p.set_field(out, 'alpha_diff32', a2 - a1)
    p.set_field(out, 'alpha_section1', s1 / 100)
    p.set_field(out, 'alpha_section2', s2 / 100)
    # size
    if kind == 'mesh':
        prim = mesh_q(assets, em['mesh'], r['size'], r['mrot'])
        pi = p.add_primitive(*prim)
        struct.pack_into('>i', out, 0x2DC, pi)
        base_s = np.ones(2)
        mul = r['mul'][:, :2]
        if np.abs(r['mul'][:, 2] - r['mul'][:, 0]).max() > 0.05:
            notes.append('mesh size over life: X / Y only (eft scales the plate in two axes)')
    else:
        sx = float(r['size'][0]) * UNIT
        sy = float(r['size'][0 if r['screen'] == 'PSA_Square' else 1]) * UNIT
        base_s = np.array([max(sx, 1e-3), max(sy, 1e-3)])
        mul = r['mul'][:, :2] if r['screen'] != 'PSA_Square' else r['mul'][:, [0, 0]]
    top = np.maximum(mul.max(0), 1e-4)
    v0, v1, v2, s1, s2 = X.three_key(mul / top)
    p.set_field(out, 'scale', [float(b * t) for b, t in zip(base_s, top)])
    p.set_field(out, 'scale_init_ratio', [float(v) for v in v0])
    p.set_field(out, 'scale_diff21', [float(v) for v in v1 - v0])
    p.set_field(out, 'scale_diff32', [float(v) for v in v2 - v1])
    p.set_field(out, 'scale_sections', [int(s1), int(s2)])
    p.set_field(out, 'scale_random', [min(r['size_rand'], 0.9)] * 2)
    # rotation
    if kind == 'mesh':
        w = C(r['mspin']) / UNIT * 2 * math.pi / 60 * -1        # the axis swap mirrors: the spin turns over
        p.set_field(out, 'rotation_init', [0.0, 0.0, 0.0])
        p.set_field(out, 'rotation_random', [0.0, 0.0, 0.0])
        p.set_field(out, 'rotation_velocity', [float(x) for x in w])
        p.set_field(out, 'rotation_velocity_random', [0.0, 0.0, 0.0])
    else:
        p.set_field(out, 'rotation_init', [0.0, 0.0, r['rot0'] - r['rot_rand'] / 2])
        p.set_field(out, 'rotation_random', [0.0, 0.0, abs(r['rot_rand'])])
        p.set_field(out, 'rotation_velocity', [0.0, 0.0, r['spin'] - r['spin_rand'] / 2])
        p.set_field(out, 'rotation_velocity_random', [0.0, 0.0, abs(r['spin_rand'])])
    p.set_field(out, 'rotation_attenuation', 1.0)
    # timing
    start, end, interval, each = emission(r)
    X.write_timing(p, out, start, end, interval, each)
    p.set_field(out, 'ptcl_life', r['life'])
    p.set_field(out, 'ptcl_life_random', min(r['life_rand'], max(0, r['life'] - 1)))
    # motion
    vt, vr = r['vol']
    p.set_field(out, 'volume_type', int(vt))
    p.set_field(out, 'volume_radius', [float(x) for x in vr])
    speed = float(np.linalg.norm(r['vel']))
    spread = float(np.linalg.norm(r['vel_spread']))
    p.set_field(out, 'figure_velocity', float(r['radial'] + (spread if speed < 0.5 * spread else 0.0)))
    if speed >= 0.5 * spread and speed > 1e-6:
        p.set_field(out, 'emit_direction', [float(x) for x in r['vel'] / speed])
        p.set_field(out, 'emitter_velocity', speed)
        p.set_field(out, 'dispersion_angle', float(math.degrees(math.atan2(spread, speed))))
        p.set_field(out, 'init_velocity_random', 0.0)
    else:
        p.set_field(out, 'emit_direction', [0.0, 1.0, 0.0])
        p.set_field(out, 'emitter_velocity', 0.0)
        p.set_field(out, 'dispersion_angle', 0.0)
        p.set_field(out, 'init_velocity_random', 0.5 if spread > 1e-6 else 0.0)
        if speed > 1e-6:
            notes.append('a mean velocity under its spread: all directions')
    p.set_field(out, 'gravity', [float(x) for x in r['grav']])
    p.set_field(out, 'air_resistance', float(r['drag']))
    p.set_field(out, 'camera_offset', float(r['cam']))
    p.set_emitter_srt(out, (1, 1, 1), (0.0, 0.0, 0.0), [float(x) for x in r['loc']])
    if p.field(out, 'keyanim_size'):
        p.set_field(out, 'keyanim_size', 0)
    notes += X.sanitize(p, out)
    return out, notes


def build(assets_dir, common_ptcl, in_dir, out_dir, ids_json, systems=SYSTEMS):
    import efc
    import ptcl
    import xv2_to_ptcl as X
    assets = Assets(assets_dir)
    pname = [f for f in os.listdir(in_dir) if f.endswith('.ptcl')][0]
    ename = [f for f in os.listdir(in_dir) if f.endswith('.efc')][0]
    p = ptcl.Ptcl(open(os.path.join(in_dir, pname), 'rb').read())
    com = ptcl.Ptcl(open(common_ptcl, 'rb').read())
    e = efc.Efc(open(os.path.join(in_dir, ename), 'rb').read())
    ids, report = {}, []
    cache = {}
    for path, set_name, *cut in systems:
        ems, names = [], []
        report.append('== %s -> %s' % (path.split('/')[-1], set_name))
        for em in system(assets, path):
            r = read(assets, em)
            out, notes = convert(p, com, assets, em, r, cache)
            if out is None:
                report.append('   %-22s skipped: %s' % (em['name'], notes))
                continue
            if cut and p.field(out, 'end_frame') > p.field(out, 'emit_start') + cut[0]:
                X.write_timing(p, out, p.field(out, 'emit_start'), p.field(out, 'emit_start') + cut[0],
                               p.field(out, 'emit_interval'), p.field(out, 'emit_rate'))
                notes = notes + ['emission ends at %d (the notify state)' % cut[0]]
            if len(ems) == MAX_EMITTERS:
                report.append('   %-22s skipped: over %d emitters' % (em['name'], MAX_EMITTERS))
                continue
            ems.append(out)
            nm = 'Cem_%s_%d' % (em['name'] if em['name'] != 'None' else 'e', len(ems))
            names.append(nm[:31])
            report.append('   %-22s %-6s %s life %d, %s' % (em['name'], em['typedata'] or 'sprite',
                                                          r['mat']['names'][0] if r['mat']['names'] else '?',
                                                          r['life'], '; '.join(notes) or '-'))
        if not ems:
            report.append('   (nothing drawable: no set)')
            continue
        si = p.new_set(set_name, ems, names)
        idx = len(e.entries)
        e.add(si + 1, flags=0)
        ids[path.split('/')[-1]] = dict(set=set_name, id='0x%08X' % ((BANK << 16) | idx), emitters=len(ems))
    p.validate()
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, pname), 'wb').write(p.build())
    open(os.path.join(out_dir, ename), 'wb').write(e.build())
    json.dump(ids, open(ids_json, 'w'), indent=1)
    print('\n'.join(report))
    for k, v in ids.items():
        print('%-40s %s %s (%d)' % (k, v['id'], v['set'], v['emitters']))
    return ids


def dump(assets_dir, path):
    assets = Assets(assets_dir)
    for em in system(assets, path):
        r = read(assets, em)
        print(em['name'], em['typedata'], em['mesh'], r['mat']['names'], r['mat']['blend'], 'life', r['life'],
              'rate', round(r['rate'], 2), 'bursts', r['bursts'], 'dur', r['dur'], 'loops', r['loops'], 'delay',
              r['delay'], 'size', np.round(r['size'], 2), 'peak', round(float(r['rgb'].max()), 2), 'alpha max',
              round(float(r['alpha'].max()), 2), 'vel', np.round(r['vel'], 3), 'radial', round(r['radial'], 3),
              'vol', r['vol'][0], np.round(r['vol'][1], 2), r['notes'])




# ---------------------------------------------------------------- preview: the built emitters, simulated
def _ramp(t, v0, d21, d32, s1, s2):
    return np.interp(t, [0, max(s1, 1e-3), max(s2, 1e-3), 100], [v0 if s1 > 0 else v0 + d21, v0 + d21, v0 + d21,
                                                                 v0 + d21 + d32])


def sim_emitter(p, em, T, rng):
    """[(position, scale xy, rgb, alpha, rotation z)] of emitter em's live particles at frame T (eft's fields)"""
    f = lambda n: p.field(em, n)  # noqa: E731
    start, end, iv, rate = f('emit_start'), f('end_frame'), f('emit_interval') + 1, f('emit_rate')
    life = max(1, f('ptcl_life'))
    out = []
    t = start
    acc = 0.0
    while t <= T and (t < end or not f('one_time')) and t < start + 600:
        acc += rate
        n = int(acc)
        acc -= n
        for _k in range(n):
            age = T - t
            if age >= life:
                continue
            vt, vr = f('volume_type'), np.array(f('volume_radius'))
            u = rng.normal(size=3)
            u /= np.linalg.norm(u)
            pos = np.array(f('emitter_translation'), float)
            if vt in (4, 7):
                pos = pos + u * vr * (1.0 if vt == 4 else rng.random() ** (1 / 3))
            elif vt in (1, 2, 3):
                a = rng.random() * 2 * math.pi
                rr = 1.0 if vt != 3 else math.sqrt(rng.random())
                pos = pos + np.array([math.sin(a) * vr[0], 0, math.cos(a) * vr[2]]) * rr
            elif vt in (10, 11):
                pos = pos + (rng.random(3) * 2 - 1) * vr
            d = np.array(f('emit_direction'), float)
            disp = math.radians(f('dispersion_angle'))
            if disp > 0:
                w = rng.normal(size=3)
                w -= d * (w @ d)
                w /= max(np.linalg.norm(w), 1e-9)
                th = rng.random() * disp
                d = d * math.cos(th) + w * math.sin(th)
            v = d * f('emitter_velocity') + u * f('figure_velocity') * (1 - f('init_velocity_random') * rng.random())
            g = np.array(f('gravity'), float)
            k = f('air_resistance')
            for _a in range(int(age)):
                pos = pos + v
                v = v * k + g
            x = 100.0 * age / life
            sc = np.array(f('scale'), float) * np.array([_ramp(x, f('scale_init_ratio')[i], f('scale_diff21')[i],
                                                                  f('scale_diff32')[i], *f('scale_sections'))
                                                            for i in range(2)])
            keys = p.color_keys(em, 0)
            s1, s2, s3 = f('color_section1')[0], f('color_section2')[0], f('color_section3')[0]
            kk = [np.array(keys[min(i, len(keys) - 1)][:3]) for i in range(3)]
            uu = float(np.interp(x, [s1, s2, s3], [0, 1, 2]))
            rgb = kk[0] + (kk[1] - kk[0]) * min(uu, 1) + (kk[2] - kk[1]) * max(uu - 1, 0)
            al = _ramp(x, f('alpha_init'), f('alpha_diff21'), f('alpha_diff32'), f('alpha_section1') * 100,
                       f('alpha_section2') * 100)
            rot = f('rotation_init')[2] + f('rotation_velocity')[2] * age
            out.append((pos, sc, rgb, float(np.clip(al, 0, 1)), rot, f('rotation_init'), f('rotation_velocity'),
                        age))
        t += iv
    return out


def render_set(p, si, frames, size=220, span=40.0, centre=(0.0, 8.0)):
    """the set's particles at each frame, the effect's X to the right and Y up (side view), additive / alpha"""
    tiles = []
    for T in frames:
        img = np.zeros((size, size, 3)) + np.array([40.0, 42.0, 48.0])
        # a 10-unit grid and the origin
        for gx in range(-100, 101, 10):
            x = int(((gx - centre[0]) / span + 0.5) * size)
            if 0 <= x < size:
                img[:, x] += 6
            y = int((0.5 - (gx - centre[1]) / span) * size)
            if 0 <= y < size:
                img[y, :] += 6
        for e in p.sets[si]['emitters']:
            em = e['data']
            rng = np.random.default_rng(7)
            tex = p.decode_texture(em, 0)[..., 0].astype(float) / 255.0
            add = p.field(em, 'blend_type') == 1
            pi = p.field(em, 'primitive_index')
            for pos, sc, rgb, al, rot, r0, rv, age in sim_emitter(p, em, T, rng):
                if pi >= 0:
                    P, _n, _c, uv, idx = p.primitive(pi)
                    P = np.asarray(P, float) * np.array([sc[0], sc[1], 1.0])
                    P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)        # the plate: (x, y, z) -> (x, z, -y)
                    ang = np.array(r0) + np.array(rv) * age
                    import cementoss_fx as F
                    P = P @ F.rz_ry_rx(*np.degrees(ang)).T + pos
                    uvv = np.asarray(uv)[:, :2]
                    inten = tex[np.clip((uvv[:, 1] * tex.shape[0]).astype(int), 0, tex.shape[0] - 1),
                                np.clip((uvv[:, 0] * tex.shape[1]).astype(int), 0, tex.shape[1] - 1)] * al
                    F._splat(img, P, inten, np.asarray(idx).reshape(-1, 3), rgb, (centre[0], centre[1], span), size,
                             yaw=0.0)
                    continue
                w = max(2, int(sc[0] / span * size))
                h = max(2, int(sc[1] / span * size))
                cx = int(((pos[0] - centre[0]) / span + 0.5) * size)
                cy = int((0.5 - (pos[1] - centre[1]) / span) * size)
                ys, xs = np.mgrid[0:h, 0:w]
                c, s = math.cos(rot), math.sin(rot)
                u = (xs + 0.5) / w - 0.5
                v = (ys + 0.5) / h - 0.5
                uu = c * u + s * v + 0.5
                vv = -s * u + c * v + 0.5
                ok = (uu >= 0) & (uu < 1) & (vv >= 0) & (vv < 1)
                m = np.zeros((h, w))
                m[ok] = tex[(vv[ok] * tex.shape[0]).astype(int), (uu[ok] * tex.shape[1]).astype(int)]
                x0, y0 = cx - w // 2, cy - h // 2
                xa, ya, xb, yb = max(0, x0), max(0, y0), min(size, x0 + w), min(size, y0 + h)
                if xa >= xb or ya >= yb:
                    continue
                mm = m[ya - y0:yb - y0, xa - x0:xb - x0, None] * al
                if add:
                    img[ya:yb, xa:xb] += mm * np.asarray(rgb)[None, None, :] * 255
                else:
                    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - mm) + mm * np.asarray(rgb)[None, None, :] * 255
        tiles.append(np.clip(img, 0, 255).astype(np.uint8))
    return tiles


def preview(in_dir, ids_json, out_png, frames=(2, 6, 12, 20, 32), span=40.0):
    import nud_preview as NP
    import ptcl
    from PIL import Image
    pname = [f for f in os.listdir(in_dir) if f.endswith('.ptcl')][0]
    p = ptcl.Ptcl(open(os.path.join(in_dir, pname), 'rb').read())
    ids = json.load(open(ids_json))
    rows = []
    for sysname, v in ids.items():
        si = p.find_set(v['set'])
        tiles = render_set(p, si, frames, span=span)
        tiles = [NP.label(t, '%s f%d' % (v['set'][len('PtcCementoss'):], f)) for t, f in zip(tiles, frames)]
        rows.append(np.concatenate(tiles, 1))
    Image.fromarray(np.concatenate(rows, 0)).save(out_png)
    print(out_png)


def _draw_particles(img, p, si, T, B, view, size):
    """set si's particles at effect frame T, the effect's frame B (4x4, world) onto img (side camera, yaw 90)"""
    import cementoss_fx as F
    cx, cy, span = view
    Ry = np.array([[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    for e in p.sets[si]['emitters']:
        em = e['data']
        rng = np.random.default_rng(7)
        tex = p.decode_texture(em, 0)[..., 0].astype(float) / 255.0
        add = p.field(em, 'blend_type') == 1
        pi = p.field(em, 'primitive_index')
        for pos, sc, rgb, al, rot, r0, rv, age in sim_emitter(p, em, T, rng):
            if pi >= 0:
                P, _n, _c, uv, idx = p.primitive(pi)
                P = np.asarray(P, float) * np.array([sc[0], sc[1], 1.0])
                P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)
                P = P @ F.rz_ry_rx(*np.degrees(np.array(r0) + np.array(rv) * age)).T + pos
                P = (B[:3, :3] @ P.T).T + B[:3, 3]
                uvv = np.asarray(uv)[:, :2]
                inten = tex[np.clip((uvv[:, 1] * tex.shape[0]).astype(int), 0, tex.shape[0] - 1),
                            np.clip((uvv[:, 0] * tex.shape[1]).astype(int), 0, tex.shape[1] - 1)] * al
                F._splat(img, P, inten * (1.0 if add else 0.6), np.asarray(idx).reshape(-1, 3), rgb, view, size)
                continue
            w = B[:3, :3] @ pos + B[:3, 3]
            q = Ry @ w
            sxy = np.linalg.norm(B[:3, 0]) * np.asarray(sc)
            ww, hh = max(2, int(sxy[0] / span * size)), max(2, int(sxy[1] / span * size))
            x0 = int(((q[0] - cx) / span + 0.5) * size) - ww // 2
            y0 = int((0.5 - (q[1] - cy) / span) * size) - hh // 2
            ys, xs = np.mgrid[0:hh, 0:ww]
            c, sn = math.cos(rot), math.sin(rot)
            u = (xs + 0.5) / ww - 0.5
            v = (ys + 0.5) / hh - 0.5
            uu, vv = c * u + sn * v + 0.5, -sn * u + c * v + 0.5
            ok = (uu >= 0) & (uu < 1) & (vv >= 0) & (vv < 1)
            m = np.zeros((hh, ww))
            m[ok] = tex[(vv[ok] * tex.shape[0]).astype(int), (uu[ok] * tex.shape[1]).astype(int)]
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(size, x0 + ww), min(size, y0 + hh)
            if xa >= xb or ya >= yb:
                continue
            mm = m[ya - y0:yb - y0, xa - x0:xb - x0, None] * al
            if add:
                img[ya:yb, xa:xb] += mm * np.asarray(rgb)[None, None, :] * 255
            else:
                img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - mm) + mm * np.asarray(rgb)[None, None, :] * 255


def moves_preview(effect_bin, fx_dir, ids_json, pac, model_dir, game_bin, out_png, scripts=None, size=300):
    """each move with its MHUR effects: his posed model (the side camera) and the particles of every call (eft's
    fields simulated, cementoss_fx.MHUR_FX's places), four frames from the first call"""
    import acmd
    import cementoss_fx as F
    import nud_preview as NP
    import omo
    import ptcl
    from PIL import Image
    f = acmd.ACMDFile.load(effect_bin)
    gf = acmd.ACMDFile.load(game_bin)
    p = ptcl.Ptcl(open(os.path.join(fx_dir, [x for x in os.listdir(fx_dir) if x.endswith('.ptcl')][0]), 'rb').read())
    ids = json.load(open(ids_json))
    by_id = {int(v['id'], 16): p.find_set(v['set']) for v in ids.values()}
    items, bones, bind = NP.load(model_dir)
    names = [b if isinstance(b, str) else b[0] for b in bones]
    motions = dict(omo.pac_read(pac))
    mot_of = {}
    for e in F.MHUR_FX:
        mot_of.setdefault(e[0], e[1])
    rows = []
    for script in (scripts or list(mot_of)):
        h = acmd.crc(script)
        o = omo.Omo(motions[[n for n in motions if n.endswith('Main%s.omo' % mot_of[script])][0]])
        g, m_of, _r = F.game_clock(gf, h)
        calls, t = [], 0.0
        for c in f.scripts.get(h, []):
            if c.name == 'FRAME':
                t = float(c.params[0])
            elif c.name == 'WAIT':
                t += float(c.params[0])
            elif c.name in ('EFFECT_FOLLOW_FLIP', 'EFFECT_FLIP') and int(c.params[0]) in by_id:
                calls.append((t, c))
        if not calls:
            continue
        g0 = g(calls[0][0])
        shows = [g0 + k for k in (2, 6, 12, 20)]
        mframes = [min(o.frames - 1, int(round(m_of(G)))) for G in shows]
        posed = [NP.pose(items, bones, bind, o, fr) for fr in mframes]
        view = NP.fit(posed[0] + posed[-1], 90, pad=3.0)
        tiles = []
        for G, fr, ps in zip(shows, mframes, posed):
            img = NP.draw(ps, size, view, yaw=90.0).astype(np.float64)
            for m0, c in calls:
                age = G - g(m0)
                if age < 0:
                    continue
                syn = c.info['syntax']
                gp = lambda k: float(c.params[syn.index(k)])  # noqa: E731
                follow = c.name.startswith('EFFECT_FOLLOW')
                W = np.array(omo.world(o, bones, fr if follow else int(m0))[names[int(gp('Bone'))]])
                W[:3, :3] /= np.linalg.norm(W[:3, :3], axis=0)
                L = np.eye(4)
                L[:3, :3] = F.rz_ry_rx(gp('XRot'), gp('YRot'), gp('ZRot'))
                L[:3, 3] = [gp('X'), gp('Y'), gp('Z')]
                _draw_particles(img, p, by_id[int(c.params[0])], age, W @ L, view, size)
            tiles.append(NP.label(np.clip(img, 0, 255).astype(np.uint8), '%s m%d g+%d' % (script, fr, G - g0)))
        rows.append(np.concatenate(tiles, 1))
        print(script, [m for m, _c in calls], mframes)
    Image.fromarray(np.concatenate(rows, 0)).save(out_png)
    print(out_png)


def main():
    a = sys.argv[1:]
    if a[:1] == ['build'] and len(a) == 6:
        build(*a[1:])
    elif a[:1] == ['dump'] and len(a) == 3:
        dump(*a[1:])
    elif a[:1] == ['preview'] and len(a) == 4:
        preview(*a[1:])
    elif a[:1] == ['moves'] and len(a) == 8:
        moves_preview(*a[1:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
