#!/usr/bin/env python3
"""Cementoss's MHUR effects in Smash 4 (fighters/cementoss/README.md "v3.2: trails").

v3.2 builds his melee slash arc, MHUR's PS_Ch101_attack01_00 (Cascade, read from the asset library's props: the
modules' lookup tables), as an emitter set of his own bank, and puts it where his effect scripts swing:

- the set (`PtcCementossSlash`): MHUR's three arc emitters, each a primitive (mesh) emitter cloned from Smash's own
  arc (common PtcCommonAttackArc's line1_b / line1_b_Copy1 / line1_b_Copy2: its shader, texture and sweep), with
  MHUR's mesh as the primitive (SM_ef_locus_001 / 003, x 0.13048 units per cm, the emitter's Size baked in), MHUR's
  colour (HDR: the keys over color_scale) and alpha over life, life, emitter delay. MHUR's mesh lies like Smash's
  arc: both are the same kind of mesh (an arc about the origin, V running along it from its -30 degree end to its
  210 degree end), so UE's X Y Z -> the primitive's X Z Y (UE's arc plane onto Smash's XZ, its opening -Y onto -Z).
  Not converted: wind_loop (colour 0.01: nothing shows) and dist (a refraction pass);
- the calls (effect.bin): every sys_attack_arc / arc_b / line / line_b / impact call in his scripts (the moves borrowed
  in v3.0 and Mario's left-over ones) calls the set instead, at the same frame, bone, offset and turn, its size x
  ARC_RATIO (Smash's arc mesh is 15.41 units round, MHUR's 16.45; a straight speed line's arc stood up in the
  thrust's plane: the call's turn x Rz(90)); the down air's two Sonic arcs (0x3220013, dropped
  by v3.0's borrow: not common effects) come back as the set, turned with the move; his own MHUR melee (jabs 1 / 2,
  forward air) gets the set at MHUR's notify (AN_PlayEffect PS_Ch101_attack01_00 at effectjointroot, its offset and
  rotation), placed from the built motion's own pose at that frame (MHUR clip time -> Smash frame by the montage's
  time stretch, tools/cementoss_mhur_timing.py).

  python3 -I tools/cementoss_fx.py build ASSETS COMMON_PTCL HIS_EFFECT_DIR OUT_EFFECT_DIR
  python3 -I tools/cementoss_fx.py scripts EFFECT_BIN OUT_EFFECT_BIN MAIN_PAC MODEL_DIR SRC GAME_BIN COMMON_PTCL ASSETS
      [--id ID] [--fx IDS.json]   (EFFECT_BIN: his effect.bin before v3.2's trail rewrite, the KF's; CEM_MARIO_C00
      set; IDS.json: tools/cementoss_cascade.py build's, v3.4.1's MHUR_FX calls)
  python3 -I tools/cementoss_fx.py preview EFFECT_BIN MAIN_PAC MODEL_DIR GAME_BIN ASSETS OUT.png [--id ID]
  python3 -I tools/cementoss_fx.py table EFFECT_BIN       the trails table (move, frames, bone) for the README
v3.4 (README "v3.4"): the band slides along the arc as MHUR's material scrolls it, the mesh stored turned by G (the
game's 180-degree turn of polygon-XZ mesh emitters), borrowed trails laid along their limb's swing.
ASSETS: the MHUR asset library; COMMON_PTCL: the game's effect/common/common.010d0000.ptcl; HIS_EFFECT_DIR: his
fighter/cementoss/effect/cementoss (Mario's bank, copied in v1); SRC: his rip (.../Ch101).
"""
import json
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

UNIT = 0.13048                       # Smash units per MHUR cm (the design)
BANK = 0x348                         # his effect bank (0x300 + kind 0x48)
ARC_IDS = {0x100008D: 'sys_attack_line', 0x100008E: 'sys_attack_arc', 0x100008F: 'sys_attack_impact',
           0x1000090: 'sys_attack_arc_b', 0x1000092: 'sys_attack_line_b'}
LINE_IDS = (0x100008D, 0x1000092)   # sys_attack_line / _b: straight speed lines
SET_NAME = 'PtcCementossSlash'
PS = 'Character/Ch101/Effect/Effect/PS_Ch101_attack01_00'
# MHUR emitter -> the Smash arc emitter it is cloned from (PtcCommonAttackArc, common set 8)
CLONE = {'slash01': 'line1_b', 'trail_sub_orange': 'line1_b_Copy1', 'slash_glow_green': 'line1_b_Copy2'}
COMMON_ARC_SET = 8
ARC_SETS = {0x100008E: 8, 0x1000090: 9}   # sys_attack_arc, sys_attack_arc_b: PtcCommonAttackArc, ...ArcB
LINE_SET = 11                        # PtcCommonAttackLine (line_b, set 12, travels alike)
SMASH_ARC_R = 15.41                  # PtcCommonAttackArc's primitive 1: outer radius (units)
MHUR_ARC_R = 126.1 * UNIT            # SM_ef_locus_001 / 003: outer radius
ARC_RATIO = round(SMASH_ARC_R / MHUR_ARC_R, 3)
# his MHUR melee: Smash motion -> (MHUR clip, notify time s, socket bone, offset cm, rotator (pitch, yaw, roll) deg,
# script); the notifies: AN_PlayEffect PS_Ch101_attack01_00 (the clips' own, v3.2 effect_inventory)
MELEE = [('C00Attack11', 'at001_Attack1', 0.300, (-10.0, 0.0, 30.0), (0.0, -30.0, -30.0), 'attack11'),
         ('C00Attack12', 'at002_Attack2', 0.275, (10.0, 0.0, 40.0), (0.0, -6.0, -135.0), 'attack12'),
         ('C05AttackAirF', 'at011_AttackAir1', 0.286, (-20.0, 25.0, 30.0), (0.0, -6.0, 60.0), 'attackairf')]
SOCKET_ROT = (90.0, 90.0, 0.0)       # effectjointroot on jointroot (SK_Ch000_Default_00_Skeleton's socket)


# ---------------------------------------------------------------- UE data
def table(dist, x):
    """a UE FRawDistribution's lookup table at x (life fraction / time): its entries lerped (Op 1), the mean of
    min / max (Op 2: uniform random)"""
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
        if t.get('Op') == 2 and sub:
            e = (e[:sub] + e[sub:2 * sub]) / 2
        return e
    return entry(i0) * (1 - f) + entry(i1) * f


def ps_emitters(assets):
    """{emitter name: {...}} of PS_Ch101_attack01_00's mesh emitters, from the library's props"""
    d = json.load(open(os.path.join(assets, 'props', PS + '.json')))

    def ex(ref):
        return d[int(ref.split(':')[1])] if isinstance(ref, str) and ref.startswith('export:') else None
    out = {}
    for e in d:
        if e['class'] != 'ParticleSpriteEmitter':
            continue
        lods = [ex(r) for r in e['properties']['LODLevels']]
        lod = next(l for l in lods if l['properties'].get('Level', 0) == 0) if any(
            l['properties'].get('Level', 0) == 0 for l in lods) else lods[0]
        lp = lod['properties']
        req = ex(lp['RequiredModule'])['properties']
        mods = {ex(m)['class'].replace('ParticleModule', ''): ex(m)['properties'] for m in lp['Modules']}
        td = ex(lp.get('TypeDataModule'))
        out[e['properties']['EmitterName']] = dict(
            material=req['Material'].split('.')[-1], delay=req.get('EmitterDelay', 0.0),
            mesh=td['properties']['Mesh'].split('.')[-1] if td else None, mods=mods)
    return out


def emitter_curves(em, n=101):
    """(life s, size xyz, rgb [n, 3], alpha [n], start rotation turns xyz, rotation rate turns/s xyz)"""
    m = em['mods']
    life = float(table(m['Lifetime']['Lifetime'], 0.0)[0])
    size = table(m['Size']['StartSize'], 0.0) if 'Size' in m else np.ones(3)
    xs = np.linspace(0, 1, n)
    col = m['ColorOverLife']
    rgb = np.array([table(col['ColorOverLife'], x) for x in xs])
    alpha = np.array([table(col['AlphaOverLife'], x)[0] for x in xs])
    if 'ColorScaleOverLife' in m:
        cs = m['ColorScaleOverLife']
        rgb = rgb * np.array([table(cs['ColorScaleOverLife'], x) for x in xs])
        alpha = alpha * np.array([table(cs['AlphaScaleOverLife'], x)[0] for x in xs])
    rot0 = table(m['MeshRotation']['StartRotation'], 0.0) if 'MeshRotation' in m else np.zeros(3)
    rate = table(m['MeshRotationRate']['StartRotationRate'], 0.0) if 'MeshRotationRate' in m else np.zeros(3)
    return life, size, rgb, alpha, rot0, rate


def mesh_prim(assets, name, size):
    """MHUR's mesh as a Smash primitive: UE X Y Z -> X Z Y (Smash's arc lies in XZ, opening -Z), x UNIT x the emitter's
    Size (UE axes), the winding turned with the axis swap; white vertex colour; its UVs"""
    import ue4_cooked as UC
    path = [os.path.join(dp, name + '.pskx') for dp, _d, fs in os.walk(os.path.join(assets, 'Effect'))
            if name + '.pskx' in fs][0]
    m = UC.pskx_mesh(path)
    P = m.positions * np.asarray(size, float) * UNIT
    pos = P[:, [0, 2, 1]]
    tris = np.asarray(m.indices, np.int64).reshape(-1, 3)[:, [0, 2, 1]]
    fn = np.cross(pos[tris[:, 1]] - pos[tris[:, 0]], pos[tris[:, 2]] - pos[tris[:, 0]])
    nrm = np.zeros_like(pos)
    for k in range(3):
        np.add.at(nrm, tris[:, k], fn)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    col = np.ones((len(pos), 4))
    return pos, nrm, col, m.uvs[0], tris.reshape(-1)


# ---------------------------------------------------------------- v3.4: the sweep
# MHUR draws each slash emitter's mesh through a uv-scroll material (M_ef_uvscrollparam_tr): its alpha texture slides
# along the mesh's V (the arc's length) by the dynamic parameter texV_sp, -1 -> 2.5 over the particle's life (clamped:
# one band crossing the arc), while the mesh spins in its plane (MeshRotationRate). v3.2 kept Smash's arc texture and
# its UV animation (made for a 7-frame life) over MHUR's 24 - 30 frames and no sweep: the whole 240-degree mesh lit
# for half a second, a ring. v3.4 draws MHUR's own alpha texture (each emitter's material instance: `alpha`, the
# channel its alphaX scalars pick; squared where the colour texture is the same mask), scrolled along V by texV_sp
# (eft's slot-0 scroll: uv - (initial + frames x a frame), clamped as the template is), and the spin as the emitter's
# Y rotation keyed over the particle's life (the vanilla arc's own way to sweep: PtcCommonAttackArc line1_b keys
# targets 5 / 6 / 7; the template's vertex program reads no particle rotation, eft_vertex `rot` False).
MASKS = {'slash01': ('Effect/Common/Tex/T_ef_mistMask_00', 2),           # MI_ef_Ch101_uvscrollparam_03: alpha and
         'trail_sub_orange': ('Effect/Common/Tex/T_ef_wind_02_RGBA', 1),  # texture both the mist mask (squared);
         'slash_glow_green': ('Effect/Common/Tex/T_ef_mistMask_00', 2)}   # MII_..._01: wind_02's A (alphaA 1), white
TEX_SIZE = 128
G_FLIP = np.array([-1.0, 1.0, -1.0])
# G_CHECK: vanilla arc calls (PtcCommonAttackArc) and where Smash draws their lit band (unit direction from the call's
# point, model frame: Z ahead, Y up). The band's mean centre (vanilla_models / sweep_stats) turned by the call matches
# all of them only through Ry(180) (cosines 0.62 - 1.0; without it -0.62 - -1.0; a mirror in X or Z: mixed)
G_CHECK = [('mario attacklw3', (0, 0, 0), (0, 0, 1)), ('mario attackhi3', (64, 9, 92), (0, 1, 0)),
           ('mario attackairhi', (0, 25, 90), (0, 1, 0)), ('ness attackairhi', (180, -45, 90), (0, 1, 0)),
           ('mario attacks3hi', (30, -60, 135), (0, 0.5, 0.86)), ('ness attacks3hi', (44, -34, 131), (0, 0.5, 0.86)),
           ('ness attacks3lw', (-62, -75, 232), (0, -0.5, 0.86)), ('mario attacks3lw', (5, -90, 170), (0, -0.5, 0.86))]


def dyn(e, name):
    """an emitter's ParameterDynamic `name` as a function of life fraction (0 when it has none)"""
    for it in e['mods'].get('ParameterDynamic', {}).get('DynamicParams', {}).get('items', []):
        if it['ParamName'] == name:
            return lambda x, d=it['ParamValue']: float(table(d, x)[0])
    return lambda x: 0.0


def arc_models(assets):
    """MHUR's three slash emitters as v3.4 draws them (the build and the previews / sweep alignment share this)"""
    from PIL import Image
    ems = ps_emitters(assets)
    out = []
    for mname, tname in CLONE.items():
        e = ems[mname]
        life, size, rgb, alpha, rot0, rate = emitter_curves(e)
        path, power = MASKS[mname]
        img = Image.open(os.path.join(assets, path + '.png')).convert('RGBA').resize((TEX_SIZE, TEX_SIZE),
                                                                                       Image.LANCZOS)
        tex = (np.asarray(img, float)[..., 3] / 255.0) ** power
        frames = int(round(life * 60))
        sp, st = dyn(e, 'texV_sp'), dyn(e, 'texV_sp_start')
        peak = np.maximum(rgb.max(1), 1e-6)
        out.append(dict(name=mname, template=tname, mesh=mesh_prim(assets, e['mesh'], size), tex=tex, life=frames,
                        delay=int(round(e['delay'] * 60)), sp0=sp(0.0) + st(0.0), dsp=(sp(1.0) - sp(0.0)) / frames,
                        phi0=float(-rot0[2] * 2 * math.pi), dphi=float(-rate[2] * 2 * math.pi / 60.0),
                        hue=rgb / peak[:, None], alpha=np.minimum(alpha * peak, 1.0), peak=float(peak.max())))
    return out


def build(assets, common_ptcl, his_dir, out_dir):
    import efc
    import ptcl
    import xv2_to_ptcl as X
    pdir = his_dir
    pname = [f for f in os.listdir(pdir) if f.endswith('.ptcl')][0]
    ename = [f for f in os.listdir(pdir) if f.endswith('.efc')][0]
    his = ptcl.Ptcl(open(os.path.join(pdir, pname), 'rb').read())
    com = ptcl.Ptcl(open(common_ptcl, 'rb').read())
    names = [com.emitter_name(e['data']) for e in com.sets[COMMON_ARC_SET]['emitters']]
    new, new_names = [], []
    for m in arc_models(assets):
        em = his.import_emitter(com, COMMON_ARC_SET, names.index(m['template']))
        # the game draws a type-4 (polygon XZ) mesh emitter turned 180 degrees about its Y from the call's frame
        # (G = Ry(180): the vanilla arc's lit band lands where Smash draws it, over the head in Mario's / Ness's up
        # tilt / up air, ahead in the forward tilts and the down tilt, only with it: `G_CHECK`); the mesh is stored
        # turned back, so the game draws MHUR's arc where the previews and the call placement put it
        pos, nrm, col, uv, idx = m['mesh']
        pi = his.add_primitive(pos * G_FLIP, nrm * G_FLIP, col, uv, idx)
        struct.pack_into('>i', em, 0x2DC, pi)
        frames, delay = m['life'], m['delay']
        his.set_field(em, 'ptcl_life', frames)
        his.set_field(em, 'ptcl_life_random', 0)
        his.set_field(em, 'emit_start', delay)
        his.set_field(em, 'end_frame', delay + 1)
        his.set_field(em, 'emit_rate', 1.0)
        his.set_field(em, 'blend_type', 1)                     # additive (MHUR: translucent, HDR colour)
        his.set_emitter_srt(em, rotation=(0.0, m['phi0'], 0.0))
        # MHUR's colours are HDR; eft's are clamped to 1 before blending: the hue (each colour over its brightest
        # channel) and the light it adds (alpha x that channel, at most 1), drawn additively (v3.2)
        keys, secs = X.color_fit(m['hue'])
        for track in (0, 1):
            his.set_color_keys(em, track, [(*map(float, k), 1.0) for k in keys], typ=2)
        his.set_field(em, 'color_section1', [int(secs[0])] * 2)
        his.set_field(em, 'color_section2', [int(secs[1])] * 2)
        his.set_field(em, 'color_section3', [int(secs[2])] * 2)
        his.set_field(em, 'color_repeat', [1, 1])
        his.set_field(em, 'color_scale', 1.0)
        a0, a1, a2, s1, s2 = (float(np.squeeze(v)) for v in X.three_key(m['alpha']))
        his.set_field(em, 'alpha_init', a0)
        his.set_field(em, 'alpha_diff21', a1 - a0)
        his.set_field(em, 'alpha_diff32', a2 - a1)
        his.set_field(em, 'alpha_section1', s1 / 100)
        his.set_field(em, 'alpha_section2', s2 / 100)
        for f in ('rotation_init', 'rotation_velocity', 'rotation_random', 'rotation_velocity_random'):
            his.set_field(em, f, [0.0, 0.0, 0.0])
        his.set_field(em, 'rotation_attenuation', 1.0)
        # the texture: MHUR's alpha mask (white, the mask in every channel the template's selector reads)
        rgba = np.zeros((TEX_SIZE, TEX_SIZE, 4), np.uint8)
        rgba[..., :3] = np.clip(m['tex'] * 255.0 + 0.5, 0, 255).astype(np.uint8)[..., None]
        rgba[..., 3] = 255
        his.set_texture(em, 0, rgba)
        # the sweep: slot 0's scroll (eft: s (uv x repeat - 0.5) - (initial + age x a frame) + 0.5), V only; the
        # template's own U scale growth and V scroll (made for its 7 frames) off
        struct.pack_into('>2f', em, 0x508, 1.0, 1.0)
        struct.pack_into('>2f', em, 0x514, 0.0, float(m['dsp']))
        struct.pack_into('>2f', em, 0x51C, 0.0, float(m['sp0']))
        struct.pack_into('>2f', em, 0x524, 0.0, 0.0)
        struct.pack_into('>2f', em, 0x52C, 0.0, 0.0)
        struct.pack_into('>2f', em, 0x534, 1.0, 1.0)
        struct.pack_into('>2f', em, 0x53C, 0.0, 0.0)
        struct.pack_into('>3f', em, 0x544, 0.0, 0.0, 0.0)
        # the spin: the emitter's Y rotation over the particle's life (targets 5 / 6 / 7 together, as the vanilla
        # arc keys them: the emitter matrix is rebuilt from all three)
        t0, t1 = float(delay), float(delay + frames)
        his.set_key_anims(em, [
            {'target': 5, 'keys': [(t0, 0.0), (t1, 0.0)]},
            {'target': 6, 'keys': [(t0, m['phi0']), (t1, m['phi0'] + m['dphi'] * frames)]},
            {'target': 7, 'keys': [(t0, 0.0), (t1, 0.0)]}])
        new.append(em)
        new_names.append('Cem_' + m['name'])
        print('%s <- %s: life %d (delay %d), peak %.2f, alpha %.2f / %.2f / %.2f (%d - %d%%), V scroll %.3f + %.4f a '
              'frame, spin %.1f + %.2f deg a frame' % (m['name'], m['template'], frames, delay, m['peak'], a0, a1, a2,
                                                       s1, s2, m['sp0'], m['dsp'], math.degrees(m['phi0']),
                                                       math.degrees(m['dphi'])))
    si = his.new_set(SET_NAME, new, new_names)
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, pname), 'wb').write(his.build())
    e = efc.Efc(open(os.path.join(pdir, ename), 'rb').read())
    idx = len(e.entries)
    e.add(si + 1, flags=0)
    open(os.path.join(out_dir, ename), 'wb').write(e.build())
    eid = (BANK << 16) | idx
    print('set %d (%s): efc entry 0x%X -> effect id 0x%08X' % (si, SET_NAME, idx, eid))
    return eid


# ---------------------------------------------------------------- the sweep, simulated (alignment, previews)
def sample(tex, uv):
    h, w = tex.shape
    x = np.clip(np.floor(uv[:, 0] * w).astype(int), 0, w - 1)
    y = np.clip(np.floor(uv[:, 1] * h).astype(int), 0, h - 1)
    return tex[y, x]


def _keyval(keys, t):
    return float(np.interp(t, [k[0] for k in keys], [k[1] for k in keys]))


def vanilla_models(common_ptcl, set_index):
    """a common arc / line set's mesh emitters as eft draws them (the same form as arc_models' sim side)"""
    import ptcl
    com = ptcl.Ptcl(open(common_ptcl, 'rb').read()) if isinstance(common_ptcl, str) else common_ptcl
    out = []
    for x in com.sets[set_index]['emitters']:
        em = x['data']
        pi = com.field(em, 'primitive_index')
        if pi < 0 or com.field(em, 'blend_type') != 1:
            continue
        pos, _n, _c, uv, _i = com.primitive(pi)
        ka = {a['target']: a['keys'] for a in com.key_anims(em)}
        g = lambda o: np.array(struct.unpack_from('>2f', em, o))  # noqa: E731
        a0, d21, d32 = (com.field(em, f) for f in ('alpha_init', 'alpha_diff21', 'alpha_diff32'))
        s1, s2 = com.field(em, 'alpha_section1') * 100, com.field(em, 'alpha_section2') * 100
        alpha = np.interp(np.arange(101.0), [0, max(s1, 1e-3), max(s2, 1e-3), 100],
                          [a0 if s1 > 0 else a0 + d21, a0 + d21, a0 + d21, a0 + d21 + d32])
        out.append(dict(name=com.emitter_name(em), mesh=(pos, None, None, uv, None),
                        tex=com.decode_texture(em, 0)[..., 0].astype(float) / 255.0, life=com.field(em, 'ptcl_life'),
                        delay=com.field(em, 'emit_start'), alpha=alpha, emitter_alpha=ka.get(14),
                        phi_keys=ka.get(6), phi0=float(com.field(em, 'emitter_rotation')[1]),
                        s0=g(0x534), sa=g(0x52C), t0=g(0x51C), ta=g(0x514)))
    return out


def model_state(m, T):
    """(mesh positions in the emitter's parent frame, intensity per vertex) at emitter frame T, or None"""
    age = T - m['delay']
    if age < 0 or age >= m['life']:
        return None
    pos, uv = m['mesh'][0], np.asarray(m['mesh'][3])[:, :2]
    if 's0' in m:
        s, sh = m['s0'] + age * m['sa'], m['t0'] + age * m['ta']
        phi = _keyval(m['phi_keys'], T) if m['phi_keys'] else m['phi0']
        ea = _keyval(m['emitter_alpha'], T) if m['emitter_alpha'] else 1.0
    else:
        s, sh = np.ones(2), np.array([0.0, m['sp0'] + age * m['dsp']])
        phi = m['phi0'] + m['dphi'] * age
        ea = 1.0
    u = s * (uv - 0.5) - sh + 0.5
    inten = sample(m['tex'], u) * float(np.interp(100.0 * age / m['life'], np.arange(101.0), m['alpha'])) * ea
    return pos @ rz_ry_rx(0.0, math.degrees(phi), 0.0).T, inten


def blob(models, T):
    """the intensity-weighted centre of everything lit at frame T (parent frame) and its weight"""
    num, w = np.zeros(3), 0.0
    for m in models:
        st = model_state(m, T)
        if st is not None:
            num += (st[0] * st[1][:, None]).sum(0)
            w += float(st[1].sum())
    return (num / w if w > 1e-6 else None), w


def sweep_stats(models, frames=range(0, 48)):
    """(mean time, mean angle atan2(z, x) degrees, mean centre) of the lit band, weighted by its light"""
    tw, zs, cs, ws = 0.0, 0j, np.zeros(3), 0.0
    for T in frames:
        c, w = blob(models, T)
        if c is None:
            continue
        tw += T * w
        zs += w * complex(c[0], c[2]) / max(math.hypot(c[0], c[2]), 1e-6)
        cs += w * c
        ws += w
    return tw / ws, math.degrees(math.atan2(zs.imag, zs.real)), cs / ws


def line_path(common_ptcl):
    """sys_attack_line's streak: (mean frame, mean travel along the call's Z) over its life (translation key 10)"""
    import ptcl
    com = ptcl.Ptcl(open(common_ptcl, 'rb').read()) if isinstance(common_ptcl, str) else common_ptcl
    for x in com.sets[LINE_SET]['emitters']:
        ka = {a['target']: a['keys'] for a in com.key_anims(x['data'])}
        if 10 in ka and com.emitter_name(x['data']) == 'line_main1_add':
            life = com.field(x['data'], 'ptcl_life')
            return (life - 1) / 2.0, float(np.mean([_keyval(ka[10], t) for t in range(life)]))
    raise SystemExit('no sys_attack_line streak in the common bank')


def frame_of(models, T0):
    """a basis for the band at its mean frame: (centre c, tangent d) in the emitter's parent frame"""
    c0, _ = blob(models, T0 - 1)
    c1, _ = blob(models, T0 + 1)
    c, _ = blob(models, T0)
    d = c1 - c0
    return c, d / np.linalg.norm(d)


def basis(x, y):
    """the rotation whose columns are x, y (made orthogonal) and x cross y"""
    x = x / np.linalg.norm(x)
    y = y - x * (x @ y)
    y = y / np.linalg.norm(y)
    return np.stack([x, y, np.cross(x, y)], 1)


# ---------------------------------------------------------------- the calls
def rotator(p, y, r):
    """UE FRotator (pitch, yaw, roll degrees) as a column-vector rotation matrix (FRotationMatrix transposed)"""
    sp, cp = math.sin(math.radians(p)), math.cos(math.radians(p))
    sy, cy = math.sin(math.radians(y)), math.cos(math.radians(y))
    sr, cr = math.sin(math.radians(r)), math.cos(math.radians(r))
    rows = np.array([[cp * cy, cp * sy, sp],
                     [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp],
                     [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]])
    return rows.T


def euler_zyx(R):
    """R = Rz(c) Ry(b) Rx(a) -> (a, b, c) degrees (the EFFECT commands' XRot, YRot, ZRot)"""
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    if abs(math.cos(b)) > 1e-6:
        a = math.atan2(R[2, 1], R[2, 2])
        c = math.atan2(R[1, 0], R[0, 0])
    else:
        a = math.atan2(-R[1, 2], R[1, 1])
        c = 0.0
    return tuple(round(math.degrees(v), 2) for v in (a, b, c))


def rz_ry_rx(a, b, c):
    def rx(t):
        t = math.radians(t)
        return np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])

    def ry(t):
        t = math.radians(t)
        return np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])

    def rz(t):
        t = math.radians(t)
        return np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    return rz(c) @ ry(b) @ rx(a)


UE_SMASH = {'root': 'TransN', 'jointroot': 'RotN', 'R_hand': 'RHandN', 'L_hand': 'LHandN', 'head': 'HeadN'}
SOCKETS = {'effectroot': ('root', (90.0, 90.0, 0.0)), 'effectjointroot': ('jointroot', (90.0, 90.0, 0.0))}


class Placer:
    """MHUR effect notifies placed on his built motions: socket (a bone, or SK_Ch000's effectroot / effectjointroot
    sockets: root / jointroot turned (90, 90, 0)), offset (cm) and rotator, composed in UE (FRotationMatrix; umodel's
    Y-mirrored space for the skeleton) on the Smash bone's pose at that frame, then put relative to a Smash bone"""

    def __init__(self, pac, model_dir, src):
        import cementoss_build as B
        import nud_preview as NP
        import omo
        import ue4_fighter as U
        self.cfg = B.config()
        self.sk = _skeleton(U.Psk(B.psk_of(src, 'Default')), model_dir, self.cfg)
        self.bones, _bind = NP.vbn_bind(os.path.join(model_dir, 'model.vbn'))
        self.names = [b if isinstance(b, str) else b[0] for b in self.bones]
        self.motions = dict(omo.pac_read(pac))
        self._omo = {}

    def motion(self, mot):
        import omo
        if mot not in self._omo:
            self._omo[mot] = omo.Omo(self.motions[[n for n in self.motions if n.endswith('Main%s.omo' % mot)][0]])
        return self._omo[mot]

    def place(self, mot, fr, socket, off, rot, rel='TransN'):
        """(X, Y, Z, XRot, YRot, ZRot) of the effect's frame (UE X Y Z -> X Z Y) relative to Smash bone `rel`"""
        import omo
        ue, srot = SOCKETS.get(socket, (socket, (0.0, 0.0, 0.0)))
        w = omo.world(self.motion(mot), self.bones, int(fr))
        b = np.array(w[UE_SMASH[ue]])
        i = self.sk.by_name[UE_SMASH[ue]]
        mi = np.diag([1.0, -1.0, 1.0])
        swap = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]])
        wj_r = (b[:3, :3] / np.linalg.norm(b[:3, :3], axis=0)) @ self.sk.R[i].T @ self.sk.ue_bind[ue][0]
        rs, rn = rotator(*srot), rotator(*rot)
        Q = wj_r @ mi @ rs @ rn @ swap
        P = b[:3, 3] + self.cfg['scale'] * (wj_r @ mi @ rs @ np.asarray(off, float))
        t = np.array(w[rel])
        tr_r = t[:3, :3] / np.linalg.norm(t[:3, :3], axis=0)
        return tuple(round(float(v), 3) for v in tr_r.T @ (P - t[:3, 3])) + euler_zyx(tr_r.T @ Q)


def melee_calls(pac, model_dir, src):
    """{script: (Smash frame, X, Y, Z, XRot, YRot, ZRot)}: MHUR's slash at his own melee notifies, on TransN (bone 0)"""
    import cementoss_mhur_timing as T
    pl = Placer(pac, model_dir, src)
    out = {}
    for mot, clip, t, off, rot, script in MELEE:
        fr = int(round(T.real(clip, t) * 60.0 - T.real(clip, 0.0) * 60.0))
        out[script] = (fr,) + pl.place(mot, fr, 'effectjointroot', off, rot)
    return out


def _skeleton(psk, model_dir, cfg):
    import ue4_fighter as U
    base = os.environ.get('CEM_MARIO_C00')
    assert base, 'set CEM_MARIO_C00 to Mario\'s model/body/c00 (the skeleton base)'
    return U.Skeleton(psk, os.path.join(base, 'model.vbn'), open(os.path.join(base, 'model.jtb'), 'rb').read(), cfg)


def game_clock(game_file, h):
    """(game frame of motion frame m, its inverse, the rate at m) from the game script's Set_Frame_Duration (each
    motion frame from its FRAME on lasts that many game frames; every script's FRAME waits on the motion's frame)"""
    ch, fr = [(0.0, 1.0)], 0.0
    for c in game_file.scripts.get(h, []):
        if c.name == 'FRAME':
            fr = float(c.params[0])
        elif c.name == 'WAIT':
            fr += float(c.params[0])
        elif c.name == 'Set_Frame_Duration':
            ch.append((fr, float(c.params[0])))

    def g(m):
        out = 0.0
        for i, (f0, r) in enumerate(ch):
            f1 = ch[i + 1][0] if i + 1 < len(ch) else 1e9
            if m > f0:
                out += (min(m, f1) - f0) * r
        return out

    def m_of(t):
        lo, hi = 0.0, 1000.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if g(mid) < t else (lo, mid)
        return lo

    def rate(m):
        return [r for f0, r in ch if f0 <= m][-1]
    return g, m_of, rate


def put(sc, at, cmds):
    """cmds put into script sc at motion frame `at` (its FRAME / WAIT timing kept, a WAIT across `at` split)"""
    import acmd
    from cementoss_build import C
    if at <= 0:
        return list(cmds) + list(sc)
    out, t, done = [], 0.0, False
    for c in sc:
        if not done:
            if c.name == 'FRAME' or c.ident == acmd.END:
                n = float(c.params[0]) if c.name == 'FRAME' else 1e9
                if n > at + 1e-6:
                    out += ([C('FRAME', Frames=float(at))] if at > t + 1e-6 else []) + list(cmds)
                    done = True
                elif abs(n - at) < 1e-6:
                    out += [c] + list(cmds)
                    done, t = True, n
                    continue
                t = n if c.name == 'FRAME' else t
            elif c.name == 'WAIT':
                n = t + float(c.params[0])
                if t < at - 1e-6 < at + 1e-6 < n:
                    out += [C('WAIT', Frames=float(at - t))] + list(cmds) + [C('WAIT', Frames=float(n - at))]
                    done, t = True, n
                    continue
                if abs(n - at) < 1e-6:
                    out += [c] + list(cmds)
                    done, t = True, n
                    continue
                t = n
        out.append(c)
    if not done:
        out += [C('FRAME', Frames=float(at))] + list(cmds)
    return out


LIMBS = ('LHandN', 'RHandN', 'LToeN', 'RToeN', 'HeadN')
# where the swinging part is known (the source move: Ness's up air a headbutt, Mario's back air and Ganondorf's down
# tilt kicks) the limb is picked among these; elsewhere the one moving most
LIMB_PICK = {'attackairhi': ('HeadN',), 'attackairb': ('LToeN', 'RToeN'), 'attacklw3': ('LToeN', 'RToeN')}
# scripts whose motion file is named otherwise (cementoss_borrow SLOT_0x5B; Mario's forward tilt / smash names)
MOTION_OF = {'catchattack2': 'C01AttackS3Lw', 'attacks3': 'C01AttackS3S', 'attacks4': 'C03AttackS4S'}


def band_radius(models):
    """the lit band's mean distance from the arc's axis (its light-weighted vertex radius over the sweep)"""
    num = w = 0.0
    for T in range(0, 48):
        for m in models:
            st = model_state(m, T)
            if st is not None:
                num += float((np.hypot(st[0][:, 0], st[0][:, 2]) * st[1]).sum())
                w += float(st[1].sum())
    return num / w


def limb_path(o, bones, bone, frames):
    import omo
    P = []
    for fr in frames:
        w = omo.world(o, bones, fr)
        P.append((np.linalg.inv(np.array(w['TransN'])) @ np.r_[np.array(w[bone])[:3, 3], 1.0])[:3])
    return np.array(P)


def swing(o, bones, m0, lo=-2, hi=8, limbs=LIMBS):
    """the limb swinging most around motion frame m0 (the vanilla trail's call) and its swing: (bone, frames, path):
    the frames from m0 + lo to m0 + hi where it moves at least a third of its fastest"""
    frs = [f for f in range(int(m0) + lo, int(m0) + hi + 1) if 0 <= f < o.frames]
    best = None
    for bone in limbs:
        P = limb_path(o, bones, bone, frs)
        v = np.linalg.norm(np.diff(P, axis=0), axis=1)
        if best is None or v.sum() > best[0]:
            best = (v.sum(), bone, P, v)
    _s, bone, P, v = best
    k = int(np.argmax(v))

    def sel_of(frac):
        i0 = i1 = k
        while i0 > 0 and v[i0 - 1] >= v[k] / frac:
            i0 -= 1
        while i1 < len(v) - 1 and v[i1 + 1] >= v[k] / frac:
            i1 += 1
        sel = list(range(i0, i1 + 2))
        if len(sel) < 3:
            sel = list(range(max(0, i0 - 1), min(len(frs), i1 + 3)))
        return sel, i0, i1
    sel, i0, i1 = sel_of(3)
    return bone, [frs[i] for i in sel], P[sel], v[i0:i1 + 1]


def band_lead(models, q=0.10):
    """how far (degrees) the band's front runs ahead of its mean place: the angle (the arc's own frame) with a fraction
    q of the band's light over its life still ahead of it (the band travels toward lower atan2(z, x))"""
    bins = np.zeros(360)
    for T in range(0, 48):
        for m in models:
            st = model_state(m, T)
            if st is not None:
                a = (np.floor(np.degrees(np.arctan2(st[0][:, 2], st[0][:, 0]))).astype(int) + 360) % 360
                np.add.at(bins, a, st[1])
    run = np.convolve(np.r_[bins, bins, bins], np.ones(30), 'same')[360:720]
    gap = int(np.argmin(run))
    order = [(gap + k) % 360 for k in range(360)]                  # from the least lit angle on, upward
    cum = np.cumsum(bins[order]) / bins.sum()
    front = order[int(np.searchsorted(cum, q))]
    _tm, am, _c = sweep_stats(models)
    # its mean angular speed (degrees a frame, light-weighted)
    ang, wts = [], []
    for T in range(0, 48):
        c, w = blob(models, T)
        if c is not None:
            ang.append(math.degrees(math.atan2(c[2], c[0])))
            wts.append(w)
    da = np.abs((np.diff(ang) + 180.0) % 360.0 - 180.0)
    omega = float(np.average(da, weights=np.minimum(wts[:-1], wts[1:])))
    return ((am - front) + 180.0) % 360.0 - 180.0, omega


def axis_rot(n, deg):
    n = np.asarray(n, float) / np.linalg.norm(n)
    t = math.radians(deg)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


EDGE_ON = 0.6        # v3.4.1: a swing plane whose normal is within ~53 degrees of edge-on (|n . X| < this) is turned
                     # into the camera plane (the side camera looks along TransN's X)
BAR_DEG = 35.0       # a straight swing (in the camera plane) within this of horizontal and longer than BAR_LEN draws as
BAR_LEN = 15.0       # a bar across the screen: dropped
TURN_DEG = 100.0     # a camera-plane stroke ends where the limb turns back more than this from its fastest step
NO_TRAIL = ('downattacku', 'downattackd')   # the get-up attacks: the limbs spin flat about him (a ring on the floor
                                            # plane); no arc reads from the side camera
FLAT = 0.25          # the path's minor / major spread (camera plane) below this: a straight swing


def circle_fit(P, n):
    """the least-squares circle through P in the plane with normal n: (centre, radius)"""
    n = np.asarray(n, float) / np.linalg.norm(n)
    a = np.cross(n, [1.0, 0, 0] if abs(n[0]) < 0.9 else [0, 1.0, 0])
    a /= np.linalg.norm(a)
    bb = np.cross(n, a)
    q = P - P.mean(0)
    xy = np.stack([q @ a, q @ bb], 1)
    A = np.c_[2 * xy, np.ones(len(xy))]
    sol = np.linalg.lstsq(A, (xy ** 2).sum(1), rcond=None)[0]
    return P.mean(0) + sol[0] * a + sol[1] * bb, math.sqrt(max(sol[2] + sol[0] ** 2 + sol[1] ** 2, 1e-6))


def limb_fit(P, frames, speeds, models, tm, rb, lead=None):
    """a call laying MHUR's arc along a swing (P: the limb's points over `frames`, TransN's frame): the circle through
    them, the band turning about its axis the swing's way (right-handed), its mean place on the swing's middle (the
    speed-weighted frame), its radius the circle's; returns (X, Y, Z, XRot, YRot, ZRot, size, middle frame), or None
    when the swing would only draw as a horizontal bar from the side camera.
    v3.4.1: a plane seen near edge-on (|n . X| < EDGE_ON) is turned into the camera plane (the path flattened onto
    TransN's YZ, cut where it turns back more than TURN_DEG from its fastest step); a long straight swing near
    horizontal on screen is dropped (BAR_DEG, BAR_LEN), a straight camera-plane one gets a circle tangent to it at its
    end; the band's front
    (`lead` = (degrees ahead of its mean, its speed)) never runs past the limb's last point in the camera plane (it
    trails the limb, as MHUR's does), the call that much later"""
    q = P - P.mean(0)
    vt = np.linalg.svd(q)[2]
    n = vt[2]
    ends = None
    camera = lead is not None and abs(n[0]) < EDGE_ON
    flat = level = False
    if lead is not None:
        # what the side camera sees: the path flattened onto TransN's YZ
        Pc = P.copy()
        Pc[:, 0] = Pc[:, 0].mean()
        if camera:                           # the stroke only: cut where it turns back (a slap's return)
            st = np.diff(Pc, axis=0)
            k = int(np.argmax(np.linalg.norm(st, axis=1)))
            u = st[k] / max(np.linalg.norm(st[k]), 1e-9)
            ok = [float(st[i] @ u) >= math.cos(math.radians(TURN_DEG)) * np.linalg.norm(st[i]) for i in range(len(st))]
            i0, i1 = k, k
            while i0 > 0 and ok[i0 - 1]:
                i0 -= 1
            while i1 < len(st) - 1 and ok[i1 + 1]:
                i1 += 1
            Pc, frames = Pc[i0:i1 + 2], list(frames)[i0:i1 + 2]
        Q = Pc[:, 1:] - Pc[:, 1:].mean(0)
        _u, sv, vt2 = np.linalg.svd(Q, full_matrices=False)
        d1 = np.r_[0.0, vt2[0]]
        if d1 @ (Pc[-1] - Pc[0]) < 0:
            d1 = -d1
        L = float(np.ptp(Q @ vt2[0]))
        flat = len(Pc) < 3 or sv[1] < FLAT * sv[0]
        level = flat and math.degrees(math.asin(min(1.0, abs(d1[1])))) < BAR_DEG    # a level line on screen
        if L < 1e-3 or (camera and level and L > BAR_LEN):
            return None                                               # a long horizontal line: a bar on screen
    if camera:
        P = Pc
        if flat:                                                      # a straight swing in the camera plane:
            r = float(np.clip(L / 2.6, 4.0, 10.0))                    # a circle tangent to it at its end
            up = np.array([0, 1.0, 0])
            out = up - d1 * (up @ d1)
            out /= np.linalg.norm(out)
            centre = P[-1] - out * r
            ends = (P[-1] - d1 * L, P[-1])
        else:
            centre, r = circle_fit(P, [1.0, 0, 0])
        n = np.array([1.0, 0, 0])
    else:
        centre, r = circle_fit(P, n)
        # a straight thrust (in 3D, or v3.4.1: a level one on screen fitted wider than the band, which would draw
        # as a bar): a circle its length
        if r > 4 * np.linalg.norm(P[-1] - P[0]) + 1e-6 or not np.isfinite(r) or (level and r > rb):
            r = float(np.clip(np.linalg.norm(P[-1] - P[0]) / 2, 4.0, 10.0))  # the band stays near the thrust
            tdir = (P[-1] - P[0]) / max(np.linalg.norm(P[-1] - P[0]), 1e-6)
            up = np.array([0, 1.0, 0]) if abs(tdir[1]) < 0.9 else np.array([0, 0, 1.0])
            out = up - tdir * (up @ tdir)
            out /= np.linalg.norm(out)
            centre = P.mean(0) - out * r
            n = np.cross(out, tdir)
    a0, a1 = ends or (P[0], P[-1])
    if np.cross(a0 - centre, a1 - centre) @ n < 0:
        n = -n
    sp = np.linalg.norm(np.diff(P, axis=0), axis=1)
    fmid = float(np.average((np.asarray(frames[:-1], float) + np.asarray(frames[1:], float)) / 2,
                            weights=np.maximum(sp, 1e-6)))
    mid = np.array([np.interp(fmid, frames, P[:, k]) for k in range(3)])
    c, _d = frame_of(models, int(round(tm)))
    src = basis(np.array([c[0], 0.0, c[2]]), np.array([0.0, 1.0, 0.0]))
    rad = mid - centre - n * ((mid - centre) @ n)
    dst = basis(rad, n)
    R = dst @ src.T
    late = 0.0
    if camera:                               # (a limb's own arc, fitted in 3D, keeps v3.4's place: the band runs on
                                             # along the limb's circle)
        e = P[-1] - centre - n * ((P[-1] - centre) @ n)
        beta = math.degrees(math.atan2(np.cross(rad, e) @ n, rad @ e))   # the limb's end, ahead of the middle
        if lead[0] > beta:                   # turned back so its front stops at the limb's end, and called that
            R = axis_rot(n, -(lead[0] - beta)) @ R                       # much later (at the band's speed)
            late = (lead[0] - beta) / lead[1]
    size = float(np.clip(np.linalg.norm(rad) / rb, 0.5, 1.6))
    return tuple(round(float(v), 3) for v in centre) + euler_zyx(R) + (round(size, 3), fmid, late)


DAIR_LEGS = [('LToeN', range(11, 14)), ('RToeN', range(11, 14))]   # the scissor chop (both legs: frames 11 - 13)


def scripts(effect_bin, out_bin, pac, model_dir, src, game_bin, common_ptcl, assets, eid, fx_ids=None):
    """v3.4: every sys_attack_arc / arc_b / line / line_b call of his effect scripts (KF's: before v3.2's rewrite)
    becomes MHUR's slash laid along the swing it marked: the limb (hands, toes, head) moving most from 2 frames before
    the call to 8 after, over the frames it moves fastest; the circle through its path; the band turning the swing's
    way about it, its mean place on the swing's middle (speed-weighted) at the middle's game frame (the game script's
    Set_Frame_Duration counted; the call that early, or at 0 sped up by LAST_EFFECT_SET_RATE); following TransN.
    Impact streaks (sys_attack_impact: the hit's flash, not a trail) stay the game's own; the down air's two Sonic
    arcs (a model effect) are the legs' chop; his MHUR melee at MHUR's notify (sped up as the game script speeds the
    motion)."""
    import acmd
    import cementoss_borrow as BR
    import nud_preview as NP
    import omo
    from cementoss_build import C
    f = acmd.ACMDFile.load(effect_bin)
    gf = acmd.ACMDFile.load(game_bin)
    bones, _bind = NP.vbn_bind(os.path.join(model_dir, 'model.vbn'))
    motions = dict(omo.pac_read(pac))
    by_hash = {}
    for n in motions:
        mot = n.split('Main')[-1][:-4]
        by_hash[acmd.crc(mot[3:].lower())] = n
    names = {}
    for script, mot in MOTION_OF.items():
        by_hash[acmd.crc(script)] = [n for n in motions if n.endswith('Main%s.omo' % mot)][0]
    for script in tuple(LIMB_PICK) + NO_TRAIL:
        names[acmd.crc(script)] = script
    mh = arc_models(assets)
    tm, am, _cm = sweep_stats(mh)
    rb = band_radius(mh)
    lead = band_lead(mh)
    for gid, si in ARC_SETS.items():
        tv, av, _ = sweep_stats(vanilla_models(common_ptcl, si))
        print('vanilla %s: band mean frame %.2f, place %.1f deg (as drawn: %.1f)' % (ARC_IDS[gid], tv, av,
                                                                                  (av + 360.0) % 360.0 - 180.0))
    print('MHUR band: mean frame %.2f, place %.1f deg, radius %.2f, front %.1f deg ahead, %.1f deg a frame' % (
        tm, am, rb, lead[0], lead[1]))
    rows = []

    def placed(h, script_frames, m0, kind, cmd_name='EFFECT_FOLLOW_FLIP', bone=None, frames=None):
        o = omo.Omo(motions[by_hash[h]])
        g, m_of, _rate = game_clock(gf, h)
        if bone is None:
            bone, frs, P, v = swing(o, bones, m0, limbs=LIMB_PICK.get(names.get(h), LIMBS))
        else:
            frs = list(frames)
            P = limb_path(o, bones, bone, frs)
            v = np.linalg.norm(np.diff(P, axis=0), axis=1)
        fit = None if names.get(h) in NO_TRAIL else limb_fit(P, frs, v, mh, tm, rb, lead)
        if fit is None:                      # v3.4.1: a horizontal bar from the side camera: no trail
            rows.append((h, kind + ' DROPPED', m0, -1, bone, frs[0], frs[-1], 0.0, 0.0, 0.0, 0.0))
            return None
        x, y, z, rx, ry, rz, size, fmid, late = fit
        G = g(fmid) + late - tm
        new = [C(cmd_name, GFXRight=eid, GFXLeft=eid, Bone=0, X=x, Y=y, Z=z, XRot=rx, YRot=ry, ZRot=rz, Size=size,
                 Terminate=1, FlipType=1)]
        if G >= 0:
            at = float(round(m_of(G)))
        else:
            at = 0.0
            new.append(C('LAST_EFFECT_SET_RATE', Rate=round(float(np.clip(tm / max(g(fmid) + late, 1e-3), 1.0, 3.0)), 3)))
        rows.append((h, kind, m0, at, bone, frs[0], frs[-1], fmid, size, new[-1].params[0] if len(new) > 1 else 1.0, late))
        return at, new

    rate_block = ('Float_Compare', 'True', 'LAST_EFFECT_SET_RATE', 'Else', 'LAST_EFFECT_SET_RATE')
    for h, sc in list(f.scripts.items()):
        keep, moved, t, skip = [], [], 0.0, 0
        for i, c0 in enumerate(sc):
            if skip:
                skip -= 1
                continue
            if c0.name == 'FRAME':
                t = float(c0.params[0])
            elif c0.name == 'WAIT':
                t += float(c0.params[0])
            syn = c0.info.get('syntax') or []
            key = 'GFXRight' if 'GFXRight' in syn else 'Graphic' if 'Graphic' in syn else None
            gid = int(BR.get_p(c0, key)) if key else None
            if c0.name == 'Terminate_Graphic_Effect' and gid in ARC_IDS and gid != 0x100008F:
                continue
            if key is None or gid not in ARC_IDS or gid == 0x100008F or 'XRot' not in syn or h not in by_hash:
                keep.append(c0)
                continue
            pl = placed(h, None, t, ARC_IDS[gid])
            if pl is not None:
                moved.append(pl)
            # the moved trail's own rate (Ganondorf's down tilt: LAST_EFFECT_SET_RATE 1.2 under a test) goes with it:
            # left behind it would retime whatever effect came last
            nxt = tuple(c1.name for c1 in sc[i + 1:i + 6])
            skip = 5 if nxt == rate_block else 1 if nxt[:1] == ('LAST_EFFECT_SET_RATE',) else 0
        for at, new in sorted(moved, key=lambda x: x[0]):
            keep = put(keep, at, new)
        f.scripts[h] = keep
    # the down air: MHUR's arc along each leg's chop
    h = acmd.crc('attackairlw')
    for bone, frs in DAIR_LEGS:
        at, new = placed(h, None, 12.0, 'leg chop', 'EFFECT_FOLLOW_NO_STOP_FLIP', bone, frs)
        f.scripts[h] = put(f.scripts[h], at, new)
    # his MHUR melee: the slash at MHUR's notify, following TransN (MHUR attaches it to the socket)
    calls = melee_calls(pac, model_dir, src)
    for script, (fr, x, y, z, rx, ry, rz) in calls.items():
        h = acmd.crc(script)
        g, m_of, rate = game_clock(gf, h)
        sc = [c0 for c0 in f.scripts.get(h, []) if c0.ident != acmd.END]
        new = [C('EFFECT_FOLLOW_FLIP', GFXRight=eid, GFXLeft=eid, Bone=0, X=x, Y=y, Z=z, XRot=rx, YRot=ry, ZRot=rz,
                 Size=1.0, Terminate=1, FlipType=0)]
        r = rate(fr)
        if abs(r - 1.0) > 1e-3:
            new.append(C('LAST_EFFECT_SET_RATE', Rate=round(1.0 / r, 3)))
        f.scripts[h] = put(sc, float(fr), new) + [acmd.Command(acmd.END)]
        rows.append((h, 'MHUR notify', fr, fr, 'socket', 0, 0, fr, 1.0, round(1.0 / r, 3), 0.0))
        print('%s: frame %d at (%.2f, %.2f, %.2f) turned (%.1f, %.1f, %.1f), rate %.3f' % (script, fr, x, y, z, rx, ry,
                                                                                           rz, 1.0 / r))
    if fx_ids:                               # v3.4.1: the rest of his MHUR effects
        pl = Placer(pac, model_dir, src)
        for script, fr, sysname, how in mhur_fx_calls(f, gf, pl, json.load(open(fx_ids))):
            print('  %-16s frame %3d  %-34s %s' % (script, fr, sysname, how))
    f.save(out_bin)
    for h, what, t0, at, bone, f0, f1, fmid, size, r, late in rows:
        name = by_hash.get(h, '?').split('Main')[-1][:-4] + ('' if h != acmd.crc('catchattack2') else '(pummel 2)')
        print('  %-18s %-16s frame %5.1f -> %5.1f  %-7s swing %2d-%2d (mid %5.2f, +%.1f) size %.3f rate %.3f' % (
            name, what, t0, at, bone, f0, f1, fmid, late, size, r))
    return rows


# v3.4.1: the rest of his MHUR effects (tools/cementoss_cascade.py builds the sets; IDS.json names their ids). Each
# MHUR AN_ / ANS_PlayEffect notify (v3.2 effect_inventory): (script, motion, clip, the motion's first MHUR frame, notify
# time s, system, socket, offset cm, rotator, how): how = 'follow' (EFFECT_FOLLOW_FLIP on the socket's bone: the hands,
# or TransN for the root sockets), 'detached' (EFFECT_FLIP at the place, MHUR's _attached False / _detachTimer), a
# frame '0' prefix (the strip motions: his MSC sets their frames, so only frame 0 is sure to run: the call at 0),
# 'off' (Terminate_Graphic_Effect of that system: the next motion ends a held one). Gamma's hold effect is detached
# (MHUR's follows): it lives 92 frames and Smash 4 never ends a following effect at a status change (port_check E12:
# a hit during the hold would carry it along); he barely moves while holding
MHUR_FX = [
    ('attack11', 'C00Attack11', 'at001_Attack1', 0, 0.303, 'PS_Ch101_attack01_01', 'R_hand', None, None, 'follow'),
    ('attack11', 'C00Attack11', 'at001_Attack1', 0, 0.333, 'PS_Ch101_attack01_Light', 'effectroot', (150, 0, 5), None,
     'detached'),
    ('attack12', 'C00Attack12', 'at002_Attack2', 0, 0.272, 'PS_Ch101_attack01_01', 'L_hand', None, None, 'follow'),
    ('attack12', 'C00Attack12', 'at002_Attack2', 0, 0.337, 'PS_Ch101_attack01_Light', 'effectroot', (150, 0, 5), None,
     'detached'),
    ('attackairf', 'C05AttackAirF', 'at011_AttackAir1', 0, 0.283, 'PS_Ch101_attack01_01', 'R_hand', None, None,
     'follow'),
    ('attackairf', 'C05AttackAirF', 'at011_AttackAir1', 0, 0.329, 'PS_Ch101_attack01_Light', 'effectroot', (150, 0, 5),
     None, 'detached'),
    ('attack13', 'C00Attack13', 'at003_Attack3', 0, 0.350, 'PS_Ch101_attack03_00', 'effectjointroot', (90, 10, 60),
     None, 'follow'),
    ('attack13', 'C00Attack13', 'at003_Attack3', 0, 0.418, 'PS_Ch101_attack03_Light', 'effectroot', (100, 0, 0), None,
     'detached'),
    ('attack13', 'C00Attack13', 'at003_Attack3', 0, 0.528, 'PS_Ch101_attack03_00', 'effectjointroot', (90, 0, 60),
     None, 'follow'),
    ('attack13', 'C00Attack13', 'at003_Attack3', 0, 0.656, 'PS_Ch101_attack03_01', 'effectjointroot', (90, 10, 60),
     None, 'follow'),
    ('specials', 'D01SpecialS', 'sa000_AttackUnique1_0', 0, 0.536, 'PS_Ch101_skill01Activate_00', 'R_hand', None, None,
     'follow'),
    ('specials', 'D01SpecialS', 'sa000_AttackUnique1_0', 0, 0.537, 'PS_Ch101_skill01Activate_00', 'L_hand', None, None,
     'follow'),
    ('specials', 'D01SpecialS', 'sa000_AttackUnique1_0', 0, 0.647, 'PS_Ch101_skill01_Light', 'effectroot', (25, 0, 0),
     None, 'follow'),
    ('specials', 'D01SpecialS', 'sa000_AttackUnique1_0', 0, 0.673, 'PS_Ch101_skill01Activate_L3_01', 'effectroot',
     (60, 0, 0), None, 'detached'),
    ('specialairsdive', 'D01SpecialAirSDive', 'sa011_AttackUniqueAir1_1', 0, 0.0, 'PS_Ch101_skill01ActivateLoop_00',
     'L_hand', None, None, 'follow'),
    ('specialairsdive', 'D01SpecialAirSDive', 'sa011_AttackUniqueAir1_1', 0, 0.0, 'PS_Ch101_skill01ActivateLoop_00',
     'R_hand', None, None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.0, 'PS_Ch101_skill01ActivateLoop_00',
     'L_hand', None, None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.0, 'PS_Ch101_skill01ActivateLoop_00',
     'R_hand', None, None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.267, 'PS_Ch101_skill01ActivateLoop_00',
     'L_hand', None, None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.267, 'PS_Ch101_skill01ActivateLoop_00',
     'R_hand', None, None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.459, 'PS_Ch101_skill01Activate_00',
     'L_hand', None, None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.459, 'PS_Ch101_skill01Activate_00',
     'R_hand', None, None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.566, 'PS_Ch101_skill01_Light',
     'effectroot', (25, 0, 0), None, 'follow'),
    ('specialairsland', 'D01SpecialAirSLand', 'sa012_AttackUniqueAir1_2', 0, 0.567, 'PS_Ch101_skill01Activate_L3_01',
     'effectroot', (60, 0, 0), None, 'detached'),
]
for _g, _a in (('speciallw', 'sa040_AttackUnique3_0'), ('specialairlw', 'sa050_AttackUniqueAir3_0')):
    _s = 'Air' if 'air' in _g else ''
    MHUR_FX.append((_g + 'hold', 'D03Special%sLwHold' % _s, _a, 5, 0.249, 'PS_Ch101_skill03Fire_L4_02',
                    'effectjointroot', (50, 0, 85), (30, 0, 0), '0detached'))
    for _e in ('light', 'heavy'):
        _m = 'D03Special%sLw%s' % (_s, _e.capitalize())
        MHUR_FX.append((_g + _e, _m, _a, 22, 0.249, 'PS_Ch101_skill03Fire_L4_02', None, None, None, '0off'))
        MHUR_FX.append((_g + _e, _m, _a, 22, 0.793, 'PS_Ch101_skill03Fire_L4_00', 'effectjointroot', (70, 0, 120),
                        (30, 0, 0), '0detached'))
        if not _s:
            MHUR_FX.append((_g + _e, _m, _a, 22, 0.793, 'PS_ef_Set_Jump02', 'effectroot', (0, 0, 0), None,
                            '0detached'))
for _scr, _m in (('jumpsquat', 'A03JumpSquat'), ('landinglight', 'A05LandingLight'),
                 ('landingheavy', 'A05LandingHeavy')):
    # MHUR's DT_Set_Jump00_Land00 (co020 0.134 s, co030 0.101 s) -> PS_ef_Set_Dmg00_Dowm_concrete; these motions keep
    # Smash's frame counts (motions.json "frames": "base"): frame 1
    MHUR_FX.append((_scr, _m, None, 0, 1, 'PS_ef_Set_Dmg00_Dowm_concrete', 'effectroot', (0, 0, 0), None, 'detached'))


def mhur_fx_calls(f, gf, pl, ids):
    """MHUR_FX into the effect scripts of f (acmd file); rows for the README"""
    import acmd
    import cementoss_mhur_timing as T
    from cementoss_build import C
    rows = []
    by_script = {}
    for e in MHUR_FX:
        by_script.setdefault(e[0], []).append(e)
    for script, es in by_script.items():
        h = acmd.crc(script)
        g, m_of, rate = game_clock(gf, h)
        adds = []
        for _s, mot, clip, start, t, sysname, socket, off, rot, how in es:
            eid = int(ids[sysname]['id'], 16)
            at0 = how.startswith('0')
            how = how.lstrip('0')
            if clip is None:
                fr = int(t)
            elif at0:
                fr = 0
            else:
                fr = int(round(T.smash_frame(clip, t, start / 30.0)))
            if how == 'off':
                adds.append((fr, [C('Terminate_Graphic_Effect', Graphic=eid, KillParticles=0, KillImmediately=0)]))
                rows.append((script, fr, sysname, 'off'))
                continue
            fr = min(fr, pl.motion(mot).frames - 1)
            bone = 'TransN' if socket in SOCKETS else UE_SMASH[socket]
            x, y, z, rx, ry, rz = pl.place(mot, fr, socket, off or (0, 0, 0), rot or (0, 0, 0), bone)
            if how == 'follow':
                cmd = C('EFFECT_FOLLOW_FLIP', GFXRight=eid, GFXLeft=eid, Bone=pl.names.index(bone), X=x, Y=y, Z=z,
                        XRot=rx, YRot=ry, ZRot=rz, Size=1.0, Terminate=1, FlipType=1)
            else:
                cmd = C('EFFECT_FLIP', GFXRight=eid, GFXLeft=eid, Bone=0, X=x, Y=y, Z=z, XRot=rx, YRot=ry, ZRot=rz,
                        Size=1.0, RandomX=0, RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0,
                        Terminate=0, FlipType=1)
            new = [cmd]
            r = rate(fr)
            if abs(r - 1.0) > 1e-3:
                new.append(C('LAST_EFFECT_SET_RATE', Rate=round(1.0 / r, 3)))
            adds.append((fr, new))
            rows.append((script, fr, sysname, '%s %s (%.2f, %.2f, %.2f) (%.0f, %.0f, %.0f)' % (
                how, bone, x, y, z, rx, ry, rz)))
        sc = [c0 for c0 in f.scripts.get(h, []) if c0.ident != acmd.END]
        for fr, new in sorted(adds, key=lambda a: a[0], reverse=True):
            sc = put(sc, float(fr), new)
        f.scripts[h] = sc + [acmd.Command(acmd.END)]
    return rows


def _merge(sc, new):
    """new (FRAME n, commands) put into script sc at frame n (sc's own FRAME / WAIT timing kept)"""
    import acmd
    if not sc:
        return new
    fr, out, put = 0.0, [], False
    target = float(new[0].params[0])
    for c in sc:
        if c.name == 'FRAME' and not put and float(c.params[0]) > target:
            out += new
            put = True
        out.append(c)
        if c.name == 'FRAME':
            fr = float(c.params[0])
        if c.name == 'FRAME' and not put and fr == target:
            out += new[1:]
            put = True
    if not put:
        out += new
    del acmd
    return out


def trail_table(effect_bin, eid):
    """[(script, frame, command, bone, size)] of every call of the slash"""
    import acmd
    import cementoss_borrow as BR
    f = acmd.ACMDFile.load(effect_bin)
    rows = []
    for h, sc in f.scripts.items():
        fr = 0.0
        for c in sc:
            if c.name == 'FRAME':
                fr = float(c.params[0])
            elif c.name == 'WAIT':
                fr += float(c.params[0])
            syn = c.info.get('syntax') or []
            if any(k in syn and int(BR.get_p(c, k)) == eid for k in ('Graphic', 'GFXRight')):
                rows.append((h, fr, c.name, int(BR.get_p(c, 'Bone')) if 'Bone' in syn else None,
                             float(BR.get_p(c, 'Size')) if 'Size' in syn else None))
    return rows


# ---------------------------------------------------------------- previews
PREVIEW = [('attack11', 'C00Attack11', 'RHandN'), ('attack12', 'C00Attack12', 'LHandN'),
           ('attackairf', 'C05AttackAirF', 'RHandN'), ('attackairhi', 'C05AttackAirHi', 'HeadN'),
           ('attackairlw', 'C05AttackAirLw', 'LToeN'), ('attacklw3', 'C02AttackLw3', 'RToeN'),
           ('attackhi3', 'C02AttackHi3', 'RHandN'), ('attacks4', 'C03AttackS4S', 'LHandN'),
           ('attackairb', 'C05AttackAirB', 'LToeN'), ('catchattack', 'E00CatchAttack', 'LHandN'),
           ('downattacku', 'F03DownAttackU', 'RToeN'), ('downattackd', 'F04DownAttackD', 'RHandN'),
           ('slipattack', 'G03SlipAttack', 'RToeN'), (0xFC753CE8, 'G02CliffAttackQuick', 'RToeN'),
           ('attacks4hi', 'C03AttackS4Hi', 'LHandN'), ('attacks4lw', 'C03AttackS4Lw', 'LHandN'),
           ('catchattack2', 'C01AttackS3Lw', 'LHandN')]


def _calls(f, h, eid):
    """[(motion frame, command, rate)] of the slash in a script"""
    import acmd
    out, t = [], 0.0
    sc = f.scripts.get(h, [])
    for i, c in enumerate(sc):
        if c.name == 'FRAME':
            t = float(c.params[0])
        elif c.name == 'WAIT':
            t += float(c.params[0])
        syn = c.info.get('syntax') or []
        if 'XRot' in syn and any(k in syn and int(c.params[syn.index(k)]) == eid for k in ('Graphic', 'GFXRight')):
            nxt = sc[i + 1] if i + 1 < len(sc) else None
            out.append((t, c, float(nxt.params[0]) if nxt is not None and nxt.name == 'LAST_EFFECT_SET_RATE' else 1.0))
    del acmd
    return out


def _splat(can, P, inten, tri, rgb, view, size, yaw=90.0):
    """additive Gouraud triangles (the band's light) onto the canvas, NP.draw's camera"""
    th = math.radians(yaw)
    R = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
    cx, cy, span = view
    q = P @ R.T
    sx = ((q[:, 0] - cx) / span + 0.5) * size
    sy = (0.5 - (q[:, 1] - cy) / span) * size
    for t in tri:
        if inten[t].max() < 0.01:
            continue
        x0, y0 = sx[t], sy[t]
        area = (x0[1] - x0[0]) * (y0[2] - y0[0]) - (x0[2] - x0[0]) * (y0[1] - y0[0])
        if abs(area) < 1e-9:
            continue
        lx, hx = int(max(0, x0.min())), int(min(size - 1, x0.max()) + 1)
        ly, hy = int(max(0, y0.min())), int(min(size - 1, y0.max()) + 1)
        if hx <= lx or hy <= ly:
            continue
        ys, xs = np.mgrid[ly:hy, lx:hx] + 0.5
        w0 = ((x0[1] - xs) * (y0[2] - ys) - (x0[2] - xs) * (y0[1] - ys)) / area
        w1 = ((x0[2] - xs) * (y0[0] - ys) - (x0[0] - xs) * (y0[2] - ys)) / area
        w2 = 1 - w0 - w1
        ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        i = w0 * inten[t[0]] + w1 * inten[t[1]] + w2 * inten[t[2]]
        yi, xi = (ys - 0.5).astype(int), (xs - 0.5).astype(int)
        can[yi[ins], xi[ins]] += (i[ins][:, None] * np.asarray(rgb)[None, :]) * 255.0


def preview(effect_bin, pac, model_dir, game_bin, assets, out_png, eid=0x03480016, moves=None, size=300):
    """each move's slash on his posed model (the game's side camera, facing right) at four frames of its sweep, the
    swinging limb's path over the move's active frames as dots (yellow: frames up to the shown one)"""
    import acmd
    import nud_preview as NP
    import omo
    from PIL import Image
    f = acmd.ACMDFile.load(effect_bin)
    gf = acmd.ACMDFile.load(game_bin)
    items, bones, bind = NP.load(model_dir)
    motions = dict(omo.pac_read(pac))
    mh = arc_models(assets)
    rows = []
    for script, mot, limb in (moves or PREVIEW):
        h = script if isinstance(script, int) else acmd.crc(script)
        script = 'cliffattack' if isinstance(script, int) else script
        cs = _calls(f, h, eid)
        names = [n for n in motions if n.endswith('Main%s.omo' % mot)]
        if not cs or not names:
            print('skip', script, len(cs), names)
            continue
        o = omo.Omo(motions[names[0]])
        g, m_of, _r = game_clock(gf, h)
        # the frames the band is brightest, in game frames
        span_g = [g(cs[0][0]) + k for k in range(0, 40)]
        wts = []
        for G in span_g:
            w = 0.0
            for m0, c, r in cs:
                age = (G - g(m0)) * r
                if age >= 0:
                    w += blob(mh, age)[1]
            wts.append(w)
        lit = [G for G, w in zip(span_g, wts) if w > 0.15 * max(wts)]
        shows = [lit[int(round(k * (len(lit) - 1) / 3))] for k in range(4)] if lit else span_g[:4]
        mframes = [min(o.frames - 1, int(round(m_of(G)))) for G in shows]
        path_fr = range(max(0, int(cs[0][0]) - 4), min(o.frames, mframes[-1] + 3))
        path = []
        for fr in path_fr:
            w = omo.world(o, bones, fr)
            path.append((fr, np.array(w[limb])[:3, 3]))
        tiles = []
        posed_all = [NP.pose(items, bones, bind, o, fr) for fr in mframes]
        view = NP.fit(posed_all[0] + posed_all[-1], 90, pad=2.2)
        for G, fr, posed in zip(shows, mframes, posed_all):
            img = NP.draw(posed, size, view, yaw=90.0).astype(np.float64)
            for m0, c, r in cs:
                syn = c.info['syntax']
                gp = lambda k: float(c.params[syn.index(k)])  # noqa: E731
                follow = c.name.startswith('EFFECT_FOLLOW')
                B = np.array(omo.world(o, bones, fr if follow else int(m0))['TransN'])
                Rc = rz_ry_rx(gp('XRot'), gp('YRot'), gp('ZRot'))
                off = np.array([gp('X'), gp('Y'), gp('Z')])
                age = (G - g(m0)) * r
                if age < 0:
                    continue
                for m in mh:
                    st = model_state(m, age)
                    if st is None:
                        continue
                    Pl, inten = st
                    Pw = (B[:3, :3] @ (off[:, None] + Rc @ (Pl.T * gp('Size')))).T + B[:3, 3]
                    k = int(np.clip(round(100.0 * (age - m['delay']) / m['life']), 0, 100))
                    _splat(img, Pw, inten, np.asarray(m['mesh'][4]).reshape(-1, 3), m['hue'][k], view, size)
            th = math.radians(90.0)
            Ry = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
            for pf, p in path:
                q = Ry @ p
                x = int(((q[0] - view[0]) / view[2] + 0.5) * size)
                y = int((0.5 - (q[1] - view[1]) / view[2]) * size)
                if 1 <= x < size - 1 and 1 <= y < size - 1:
                    img[y - 1:y + 2, x - 1:x + 2] = (255, 230, 40) if pf <= fr else (120, 120, 255)
            tiles.append(NP.label(np.clip(img, 0, 255).astype(np.uint8),
                                  '%s m%d g%.0f (call m%s)' % (script, fr, G, ','.join('%g' % c[0] for c in cs))))
        rows.append(np.concatenate(tiles, 1))
        print('%s: calls %s, shown motion frames %s' % (script, [c[0] for c in cs], mframes))
    Image.fromarray(np.concatenate(rows, 0)).save(out_png)
    print(out_png)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    eid = int(sys.argv[sys.argv.index('--id') + 1], 0) if '--id' in sys.argv else None
    if a[:1] == ['build'] and len(a) == 5:
        build(*a[1:])
    elif a[:1] == ['scripts'] and len(a) >= 9:
        fx = sys.argv[sys.argv.index('--fx') + 1] if '--fx' in sys.argv else None
        scripts(*[x for x in a[1:] if x != fx][:8], eid, fx)
    elif a[:1] == ['preview'] and len(a) == 7:
        preview(*a[1:7], eid=eid or 0x03480016)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
