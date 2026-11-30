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
  python3 -I tools/cementoss_fx.py scripts EFFECT_BIN OUT_EFFECT_BIN MAIN_PAC MODEL_DIR SRC SONIC_EFFECT_BIN [--id ID]
  python3 -I tools/cementoss_fx.py table EFFECT_BIN       the trails table (move, frames, bone) for the README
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


# ---------------------------------------------------------------- the emitter set
def build(assets, common_ptcl, his_dir, out_dir):
    import efc
    import ptcl
    import xv2_to_ptcl as X
    ems = ps_emitters(assets)
    pdir = his_dir
    pname = [f for f in os.listdir(pdir) if f.endswith('.ptcl')][0]
    ename = [f for f in os.listdir(pdir) if f.endswith('.efc')][0]
    his = ptcl.Ptcl(open(os.path.join(pdir, pname), 'rb').read())
    com = ptcl.Ptcl(open(common_ptcl, 'rb').read())
    names = [com.emitter_name(e['data']) for e in com.sets[COMMON_ARC_SET]['emitters']]
    new, new_names = [], []
    for mname, tname in CLONE.items():
        k = names.index(tname)
        em = his.import_emitter(com, COMMON_ARC_SET, k)
        e = ems[mname]
        life, size, rgb, alpha, rot0, rate = emitter_curves(e)
        pi = his.add_primitive(*mesh_prim(assets, e['mesh'], size))
        struct.pack_into('>i', em, 0x2DC, pi)
        frames = int(round(life * 60))
        delay = int(round(e['delay'] * 60))
        his.set_field(em, 'ptcl_life', frames)
        his.set_field(em, 'ptcl_life_random', 0)
        his.set_field(em, 'emit_start', delay)
        his.set_field(em, 'end_frame', delay + 1)
        his.set_field(em, 'emit_rate', 1.0)
        his.set_field(em, 'blend_type', 1)                     # additive (MHUR: translucent, HDR colour)
        his.set_emitter_srt(em)                                 # MHUR's arc unturned (the template's line1_a copies
        # the arc 180 degrees round; MHUR has one)
        # MHUR's colours are HDR (green 10 x alpha 0.2 in a float target, then tone mapped); eft's colour is clamped
        # to 1 before blending. Kept: the hue (each colour over its brightest channel) and the light it adds (alpha
        # x that brightest channel, at most 1), drawn additively
        peak = np.maximum(rgb.max(1), 1e-6)
        hue = rgb / peak[:, None]
        alpha = np.minimum(alpha * peak, 1.0)
        scale = float(peak.max())
        keys, secs = X.color_fit(hue)
        for track in (0, 1):
            his.set_color_keys(em, track, [(*map(float, k), 1.0) for k in keys], typ=2)
        his.set_field(em, 'color_section1', [int(secs[0])] * 2)
        his.set_field(em, 'color_section2', [int(secs[1])] * 2)
        his.set_field(em, 'color_section3', [int(secs[2])] * 2)
        his.set_field(em, 'color_repeat', [1, 1])
        his.set_field(em, 'color_scale', 1.0)
        a0, a1, a2, s1, s2 = (float(np.squeeze(v)) for v in X.three_key(alpha))
        his.set_field(em, 'alpha_init', a0)
        his.set_field(em, 'alpha_diff21', a1 - a0)
        his.set_field(em, 'alpha_diff32', a2 - a1)
        his.set_field(em, 'alpha_section1', s1 / 100)
        his.set_field(em, 'alpha_section2', s2 / 100)
        # MHUR's mesh turn about its own Z (UE yaw; turns) -> about the primitive's Y: X toward Z is -Y in Smash's
        # right-handed frame
        his.set_field(em, 'rotation_init', [0.0, float(-rot0[2] * 2 * math.pi), 0.0])
        his.set_field(em, 'rotation_velocity', [0.0, float(-rate[2] * 2 * math.pi / 60.0), 0.0])
        his.set_field(em, 'rotation_random', [0.0, 0.0, 0.0])
        his.set_field(em, 'rotation_velocity_random', [0.0, 0.0, 0.0])
        his.set_field(em, 'rotation_attenuation', 1.0)
        # the template's one key animation (the emitter alpha 1 -> 0 by its 2nd frame) is left out (import_emitter
        # drops key animations): MHUR's alpha over life drives the fade
        new.append(em)
        new_names.append('Cem_' + mname)
        print('%s <- %s: mesh %s, life %d (delay %d), peak %.2f, hue keys %s at %s, alpha %.2f / %.2f / %.2f (%d - %d%%), '
              'turn %.3f + %.3f turns/s' % (mname, tname, e['mesh'], frames, delay, scale,
                                            [tuple(round(float(c), 2) for c in k) for k in keys], list(secs), a0, a1, a2,
                                            s1, s2, rot0[2], rate[2]))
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


def melee_calls(pac, model_dir, src):
    """{script: (Smash frame, X, Y, Z, XRot, YRot, ZRot)}: MHUR's slash at his own melee notifies, on TransN (bone 0)"""
    import cementoss_build as B
    import cementoss_mhur_timing as T
    import nud_preview as NP
    import omo
    import ue4_fighter as U
    cfg = B.config()
    psk = U.Psk(B.psk_of(src, 'Default'))
    sk = _skeleton(psk, model_dir, cfg)
    bones, _bind = NP.vbn_bind(os.path.join(model_dir, 'model.vbn'))
    motions = dict(omo.pac_read(pac))
    mi = np.diag([1.0, -1.0, 1.0])
    swap = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]])
    out = {}
    for mot, clip, t, off, rot, script in MELEE:
        o = omo.Omo(motions[[n for n in motions if n.endswith('Main%s.omo' % mot)][0]])
        f = T.real(clip, t) * 60.0 - T.real(clip, 0.0) * 60.0
        fr = int(round(f))
        w = omo.world(o, bones, fr)
        rot_n = np.array(w['RotN'])
        tr = np.array(w['TransN'])
        i = sk.by_name['RotN']
        wj_r = (rot_n[:3, :3] / np.linalg.norm(rot_n[:3, :3], axis=0)) @ sk.R[i].T @ sk.ue_bind['jointroot'][0]
        wj_p = rot_n[:3, 3]
        rs, rn = rotator(*SOCKET_ROT), rotator(*rot)
        Q = wj_r @ mi @ rs @ rn @ swap
        P = wj_p + cfg['scale'] * (wj_r @ mi @ rs @ np.asarray(off, float))
        tr_r = tr[:3, :3] / np.linalg.norm(tr[:3, :3], axis=0)
        rel_r = tr_r.T @ Q
        rel_p = tr_r.T @ (P - tr[:3, 3])
        out[script] = (fr,) + tuple(round(float(v), 3) for v in rel_p) + euler_zyx(rel_r)
    return out


def _skeleton(psk, model_dir, cfg):
    import ue4_fighter as U
    base = os.environ.get('CEM_MARIO_C00')
    assert base, 'set CEM_MARIO_C00 to Mario\'s model/body/c00 (the skeleton base)'
    return U.Skeleton(psk, os.path.join(base, 'model.vbn'), open(os.path.join(base, 'model.jtb'), 'rb').read(), cfg)


def scripts(effect_bin, out_bin, pac, model_dir, src, sonic_bin, eid):
    import acmd
    import cementoss_borrow as BR
    f = acmd.ACMDFile.load(effect_bin)
    n_rep = 0
    for h, sc in f.scripts.items():
        for c in sc:
            syn = c.info.get('syntax') or []
            for key in ('Graphic', 'GFXRight', 'GFXLeft'):
                if key in syn and int(BR.get_p(c, key)) in ARC_IDS:
                    was = int(BR.get_p(c, key))
                    BR.set_p(c, key, eid)
                    if key != 'GFXLeft' and 'Size' in syn:
                        BR.set_p(c, 'Size', round(float(BR.get_p(c, 'Size')) * ARC_RATIO, 3))
                    if key != 'GFXLeft' and was in LINE_IDS and 'XRot' in syn:
                        # a straight speed line (a thrust) -> the arc stood up in the thrust's own plane (its YZ:
                        # the call's forward and up), round the call's point
                        r = rz_ry_rx(*(float(BR.get_p(c, a)) for a in ('XRot', 'YRot', 'ZRot'))) @ rz_ry_rx(0, 0, 90)
                        for a, v in zip(('XRot', 'YRot', 'ZRot'), euler_zyx(r)):
                            BR.set_p(c, a, v)
                    n_rep += 1
    # the down air: Sonic's two arcs at 12 (his up air's 0x3220013), turned with the move (180 about X at the hip)
    son = acmd.ACMDFile.load(sonic_bin).scripts[acmd.crc('attackairhi')]
    hip = BR.joints(model_dir)[1]['HipN'][1, 3]
    dl = f.scripts[acmd.crc('attackairlw')]
    adds = []
    for c in son:
        syn = c.info.get('syntax') or []
        if 'GFXRight' in syn and int(BR.get_p(c, 'GFXRight')) == 0x3220013:
            k = acmd.Command(c.ident, list(c.params))
            BR.set_p(k, 'GFXRight', eid)
            BR.set_p(k, 'GFXLeft', eid)
            BR.set_p(k, 'Y', round(2.0 * hip - float(BR.get_p(c, 'Y')), 3))
            BR.set_p(k, 'Z', round(-float(BR.get_p(c, 'Z')), 3))
            r = rz_ry_rx(180.0, 0.0, 0.0) @ rz_ry_rx(*(float(BR.get_p(c, a)) for a in ('XRot', 'YRot', 'ZRot')))
            for a, v in zip(('XRot', 'YRot', 'ZRot'), euler_zyx(r)):
                BR.set_p(k, a, v)
            BR.set_p(k, 'Size', round(float(BR.get_p(c, 'Size')) * ARC_RATIO, 3))
            adds.append(k)
    at = next(i for i, c in enumerate(dl) if c.name == 'FRAME' and float(c.params[0]) == 12.0)
    f.scripts[acmd.crc('attackairlw')] = dl[:at + 1] + adds + dl[at + 1:]
    # his MHUR melee: the slash at MHUR's notify, following TransN (MHUR attaches it to the socket)
    calls = melee_calls(pac, model_dir, src)
    from cementoss_build import C
    for script, (fr, x, y, z, rx, ry, rz) in calls.items():
        sc = [c for c in f.scripts.get(acmd.crc(script), []) if c.name != 'END' and c.ident != acmd.END]
        new = [C('FRAME', Frames=float(fr)),
               C('EFFECT_FOLLOW_FLIP', GFXRight=eid, GFXLeft=eid, Bone=0, X=x, Y=y, Z=z, XRot=rx, YRot=ry, ZRot=rz,
                 Size=1.0, Terminate=1, FlipType=0)]
        f.scripts[acmd.crc(script)] = _merge(sc, new) + [acmd.Command(acmd.END)]
        print('%s: frame %d at (%.2f, %.2f, %.2f) turned (%.1f, %.1f, %.1f)' % (script, fr, x, y, z, rx, ry, rz))
    f.save(out_bin)
    print('%d arc / line calls -> 0x%08X (size x %.3f); down air + 2; melee %d' % (n_rep, eid, ARC_RATIO, len(calls)))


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


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    eid = int(sys.argv[sys.argv.index('--id') + 1], 0) if '--id' in sys.argv else None
    if a[:1] == ['build'] and len(a) == 5:
        build(*a[1:])
    elif a[:1] == ['scripts'] and len(a) >= 7:
        scripts(*a[1:7], eid)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
