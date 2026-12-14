#!/usr/bin/env python3
"""Incineroar's ropes (Ultimate's `rope` article) for Alolan Whip: weapon kind 0x1AA, his article 1
(tools/extra_kinds.json, the executable step tools/gaogaen_rope_cave.py), fighters/gaogaen/README.md "v8".

  python3 tools/gaogaen_rope.py build ULT MARIO BODY OUT     model / motion / animcmd scripts into OUT (fighter/gaogaen)
  python3 tools/gaogaen_rope.py body ULT PAC VBN OUT_PAC   his body main.pac (v7's) re-keyed for the ropes: OUT_PAC
  python3 tools/gaogaen_rope.py info ULT                     the bones' world positions over each motion (Throw_TR)

ULT: Ultimate's fighter/gaogaen (model/rope/c00, motion/rope/c00); MARIO: vanilla Smash 4 fighter/mario (the fireball,
the weapon's base: its model.sb / nhb / xmb and its omo header); BODY: his converted model/body/c00 (the materials
the rope's meshes go on, as master_whip.py does for Byleth's sword).

What is Ultimate's (read from the files):
- the skeleton (model.nusktb): Rot (the root), RopeC under it (y 8), RopeL1 / RopeR1 under RopeC (z +14 / -14), each
  with two more links (+7 x), and Throw_TR under Rot (where the opponent meets the ropes). Their binds and CRC32 name
  hashes here, in Ultimate's order (9 bones);
- the meshes (model.numshb): pCylinder7Shape (the three ropes, skinned to the 7 rope bones) and knotL / knotR /
  beltL / beltL3 / cornerL / cornerR (the posts' fittings, on RopeC); material def_rope_001 (its col / nor / prm
  textures); every costume c00 - c07 the same model;
- the motions (motion/rope/c00): d01specialsappear (16 frames: the ropes rise from the floor), d01specialswait (7, a
  slight sway), d01specialsbend (61: the opponent's weight bends them out, Throw_TR along +Z, and back). Ultimate's
  END status plays the appear motion reversed (weapon status code, set_reverse): the 4th slot is appear reversed;
  d01specialsend (31 frames, not played by the side special's statuses) is not used;
- the rope's Bend game script: WorkModule::set_int(36, REBOUND_FRAME) (its rope.mscsb returns the opponent at bend
  frame 36: REBOUND_FRAME below); its sound script has a frame(12) and no sound; no effect script.

The model faces as Smash 4's weapon models do: its +Z turned to the facing (the rope's MSC sets the facing away from
Incineroar, so the bend pushes away from him, as Ultimate's).
"""
import os
import shutil
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import nud  # noqa: E402
import omo  # noqa: E402
import ultimate_fighter as UF  # noqa: E402

FIGHTER, ARTICLE = 'gaogaen', 'rope'
# the motion slots (the article's motion info, tools/extra_kinds.json "anims", in this order): (pac name, Ultimate's
# motion, reversed, the animcmd script name)
MOTIONS = [('FitGaogaenRopeAppear', 'd01specialsappear', False, 'ropeappear'),
           ('FitGaogaenRopeWait', 'd01specialswait', False, 'ropewait'),
           ('FitGaogaenRopeBend', 'd01specialsbend', False, 'ropebend'),
           ('FitGaogaenRopeEnd', 'd01specialsappear', True, 'ropeend')]
SLOT_APPEAR, SLOT_WAIT, SLOT_BEND, SLOT_END = range(4)
FRAMES = (16, 7, 61, 16)         # each slot's frames (Ultimate's motions; the rope's MSC counts them)
REBOUND_FRAME = 36               # the rope's game_bend: WEAPON_GAOGAEN_ROPE_INSTANCE_WORK_ID_INT_REBOUND_FRAME
MESHES = ('pCylinder7Shape', 'knotLShape', 'knotRShape', 'beltLShape', 'beltL3Shape', 'cornerLShape', 'cornerRShape')


class Rope:
    def __init__(self, ult):
        import ssbh_data_py as s
        self.ult, self.s = ult, s
        sk = s.skel_data.read_skel(os.path.join(ult, 'model/rope/c00/model.nusktb'))
        self.names = [b.name for b in sk.bones]
        self.parent = [b.parent_index if b.parent_index is not None else -1 for b in sk.bones]
        self.bind = [np.array(b.transform, float).T for b in sk.bones]
        self.index = {n: i for i, n in enumerate(self.names)}
        assert self.names[0] == 'Rot' and self.parent[0] == -1 and len(self.names) == 9, self.names
        self.hashes = [zlib.crc32(n.encode()) & 0xFFFFFFFF for n in self.names]
        assert len(set(self.hashes)) == len(self.hashes)
        self._anims = {}

    def world_bind(self):
        w = []
        for i, m in enumerate(self.bind):
            w.append(m if self.parent[i] < 0 else w[self.parent[i]] @ m)
        return w

    def anim(self, name):
        if name not in self._anims:
            a = self.s.anim_data.read_anim(os.path.join(self.ult, 'motion/rope/c00', name + '.nuanmb'))
            n = int(round(a.final_frame_index)) + 1
            tr, _vis = UF.ult_tracks(a, n)
            self._anims[name] = ([tr[nm] if nm in tr else np.broadcast_to(self.bind[i], (n, 4, 4))
                                  for i, nm in enumerate(self.names)], n)
        return self._anims[name]

    def motion(self, slot):
        """[bone: [F, 4, 4] local] and F of motion slot `slot`"""
        _pac, name, rev, _scr = MOTIONS[slot]
        loc, n = self.anim(name)
        if rev:
            loc = [np.ascontiguousarray(m[::-1]) for m in loc]
        return loc, n

    def world(self, slot, f):
        """{bone: world 4x4} of motion slot `slot` at frame f (clamped)"""
        loc, n = self.motion(slot)
        f = int(min(max(f, 0), n - 1))
        w = []
        for i in range(len(self.names)):
            m = loc[i][f]
            w.append(m if self.parent[i] < 0 else w[self.parent[i]] @ m)
        return dict(zip(self.names, w))

    def vbn(self):
        """little-endian model.vbn (' NBV' 2.1, every bone type 0), Ultimate's binds"""
        n = len(self.names)
        out = struct.pack('<4sHHI4I', b' NBV', 2, 1, n, n, 0, 0, 0)
        for name, p, h in zip(self.names, self.parent, self.hashes):
            out += name.encode()[:63].ljust(64, b'\0') + struct.pack('<IiI', 0, 0x0FFFFFFF if p < 0 else p, h)
        for m in self.bind:
            t, r, s = UF.decompose(m)
            out += struct.pack('<9f', *t, *UF.euler_of(r), *s)
        return out


def jtb(n):
    """joints 0x7D0 + k: bone k (Rot, RopeC, ..., Throw_TR)"""
    return struct.pack('>H', n) + struct.pack('>%dH' % n, *range(n))


def build_model(R, body_c00, mario, out_root, log=print):
    import fighter_texture_ids as T
    T.register(FIGHTER, articles=[ARTICLE])
    src = os.path.join(R.ult, 'model/rope/c00')
    tex = UF.Textures(src, T.article_id(FIGHTER, ARTICLE, 0))
    tmpl = UF.templates(nud.read(os.path.join(body_c00, 'model.nud')))
    parts = UF.mesh_parts(src)
    assert set(parts) == set(MESHES), sorted(parts)
    world = R.world_bind()

    class _Sk:                                      # what ultimate_fighter.skin needs
        index = R.index
        ult_parent = dict(zip(R.names, [R.names[p] if p >= 0 else None for p in R.parent]))
        by_name = {'HipN': R.index['RopeC']}        # (a vertex on the root goes to RopeC: none has one)
    polys = []
    for name in MESHES:
        for part in parts[name]:
            pos, nrm, tan, bit, idx, bw = UF.skin(part, _Sk, world)
            p = nud.Polygon()
            p.pos, p.nrm, p.tan, p.bit, p.bones, p.weights = pos, nrm, tan, bit, idx, bw
            p.uvs = [part['uvs']['map1']]
            p.col = np.full((part['n'], 4), UF.WHITE)
            p.idx = part['idx']
            p.materials = [UF.material_for(tex, part['mat'], tmpl, part)]
            polys.append(p)
    meshes = [nud.Mesh('rope_VIS_O_OBJ', polys, bone=-1, bind=4)]
    fb = os.path.join(mario, 'model/fireball/c00')
    nud_b = nud.write(meshes, top_bone=len(R.names) - 1)
    nut_b = tex.nut()
    for c in range(8):
        out = os.path.join(out_root, 'model', ARTICLE, 'c%02d' % c)
        os.makedirs(out, exist_ok=True)
        for f in ('model.sb', 'model.nhb', 'model.xmb'):
            shutil.copy(os.path.join(fb, f), os.path.join(out, f))
        open(os.path.join(out, 'model.mta'), 'wb').close()
        open(os.path.join(out, 'model.vbn'), 'wb').write(R.vbn())
        open(os.path.join(out, 'model.jtb'), 'wb').write(jtb(len(R.names)))
        open(os.path.join(out, 'model.nud'), 'wb').write(nud_b)
        open(os.path.join(out, 'model.nut'), 'wb').write(nut_b)
    log('rope model: %d bones, %d polygons (%d vertices), textures %s, c00 - c07' % (
        len(R.names), len(polys), sum(len(p.pos) for p in polys),
        ', '.join('0x%08X %dx%d' % (i, im.shape[1], im.shape[0]) for i, im in tex.images)))


class _OmoSk:
    def __init__(self, R):
        self.bones = [(n, p, h, None) for n, p, h in zip(R.names, R.parent, R.hashes)]


def build_motions(R, mario, out_root, log=print):
    head = omo.Omo(omo.pac_read(os.path.join(mario, 'motion/fireball/main.pac'))[0][1]).head
    ents = []
    for slot, (pac, _name, _rev, _scr) in enumerate(MOTIONS):
        loc, n = R.motion(slot)
        ents.append((pac + '.omo', UF.omo_bytes(head, loc, _OmoSk(R), n)))
    d = os.path.join(out_root, 'motion', ARTICLE)
    os.makedirs(d, exist_ok=True)
    omo.pac_write(os.path.join(d, 'main.pac'), ents)
    log('rope motions: %s' % ', '.join('%s (%d)' % (p, R.motion(i)[1]) for i, (p, *_r) in enumerate(MOTIONS)))


def build_scripts(out_root, log=print):
    """motion.mtable (a script a slot) and its game / effect / sound / expression: all empty (Ultimate's Bend game
    script's REBOUND_FRAME is the MSC's; its sound script plays nothing)"""
    d = os.path.join(out_root, 'script/animcmd/weapon', ARTICLE)
    os.makedirs(d, exist_ok=True)
    names = [m[3] for m in MOTIONS]
    open(os.path.join(d, 'motion.mtable'), 'wb').write(b''.join(struct.pack('>I', acmd.crc(n)) for n in names))
    for f in ('game.bin', 'effect.bin', 'sound.bin', 'expression.bin'):
        acmd.ACMDFile({acmd.crc(n): [acmd.Command(acmd.END)] for n in names}).save(os.path.join(d, f))
    log('rope scripts: %s' % ', '.join(names))


# ---------------------------------------------------------------- the timeline (fighters/gaogaen/README.md "v8")
# G: game frames since the toss (status 0x15E) began; M: its motion's frame (FitKoopaBodyMainD01SpecialSSquat, slot
# 0x23D). Ultimate's SpecialSThrow game script (lua2cpp / its Smash 4 copy): FT_MOTION_RATE 0.75 from frame 1, 0.5 from 20,
# 1 from 60 (Set_Frame_Duration), FLAG_THROW_ROPE at 37. vl.prc param_special_s: special_s_through_target_speed 11.2
# (the opponent's flight to the ropes), _return_speed 2.8 (its run back), the lariat area special_s_lariat_offset_x1 -24
# to special_s_lariat_end_offset_x1 -10, the failure special_s_failure_offset_x1 -6 (behind him); param_rope back_meter
# 4.0 (x 10: the ropes 40 behind him, FighterSpecializer_Gaogaen::generate_rope, main.bin 0xabe800). The rope's motions:
# Throw_TR (where the opponent meets the ropes) at bend frame 0 and at REBOUND_FRAME (checked against Ultimate's file
# by tools/gaogaen_rope_test.py)
RATES = [(0.0, 1.0), (1.0, 0.75), (20.0, 0.5), (60.0, 1.0)]
THROW_M = 37.0
ROPE_DIST = 40.0
THROW_SPEED = 11.2
RETURN_SPEED = 2.8
AREA_X, AREA_END_X, FAIL_X = -24.0, -10.0, -6.0
THROW_FROM = (0.0, 11.0, -20.5)                # his ThrowN at THROW_M (v7's toss: Ultimate's throw pose)
TR_BEND0 = (-0.008, 6.96, -1.396)               # Throw_TR at bend frame 0 (rope model space)
TR_REBOUND = (2.357, 6.96, 7.634)               # ... at REBOUND_FRAME
LAND = 4.0                                      # frames the opponent takes from the ropes down to the floor (mine)
# the hits: the opponent (held at his ThrowN until the hit lets go) from where the hit begins to HIT_AT behind him at
# the hit's frame (SpecialSLariat 9: its arml hitbox; SpecialSShoulder 10). The Shoulder starts as the opponent enters
# the area (-24); the Lariat anywhere in it (-24 - -10): its pose starts in the middle (LARIAT_FROM, mine); a failure
# (no press) plays the Shoulder from the frame its pose is at -6 (FAIL_FRAME: no slot of its own here)
HIT_AT = -3.0
LARIAT_HIT, SHOULDER_HIT = 9, 10
LARIAT_FROM = 0.5 * (AREA_X + AREA_END_X)
FAIL_FRAME = SHOULDER_HIT * (FAIL_X - AREA_X) / (HIT_AT - AREA_X)


def g_of_m(m):
    g, prev = 0.0, 0.0
    for (a, r), nxt in zip(RATES, [x[0] for x in RATES[1:]] + [1e9]):
        if m <= a:
            break
        seg = min(m, nxt) - a
        g += seg / r
    return g


def m_of_g(g):
    m = 0.0
    for (a, r), nxt in zip(RATES, [x[0] for x in RATES[1:]] + [1e9]):
        span = (nxt - a) / r
        if g <= span:
            return a + g * r
        g -= span
    raise AssertionError


class Timeline:
    """the opponent's path in the toss (his frame: z forward, y up; x across), the rope's commands' frames"""

    def __init__(self, throw_from):
        self.throw_from = np.asarray(throw_from, float)    # his ThrowN at THROW_M (the toss's own pose there)
        self.g_throw = g_of_m(THROW_M)
        land = np.array([-TR_BEND0[0], TR_BEND0[1], -ROPE_DIST - TR_BEND0[2]])
        self.attach = land
        self.g_arrive = self.g_throw + np.linalg.norm(land - self.throw_from) / THROW_SPEED
        self.g_rebound = self.g_arrive + REBOUND_FRAME
        self.f_return = -ROPE_DIST - TR_REBOUND[2]
        self.g_area = self.g_rebound + (AREA_X - self.f_return) / RETURN_SPEED
        self.g_area_end = self.g_rebound + (AREA_END_X - self.f_return) / RETURN_SPEED
        self.g_fail = self.g_rebound + (FAIL_X - self.f_return) / RETURN_SPEED
        self.m_bend = m_of_g(self.g_arrive)
        self.m_area, self.m_area_end, self.m_fail = (m_of_g(g) for g in (self.g_area, self.g_area_end, self.g_fail))

    def consts(self):
        """gaogaen.c's GAO_S_* (toss motion frames)"""
        return dict(GAO_S_BEND='%.4ff' % self.m_bend, GAO_S_AREA_START='%.4ff' % self.m_area,
                    GAO_S_AREA_END='%.4ff' % self.m_area_end, GAO_S_FAIL='%.4ff' % self.m_fail,
                    GAO_S_FAIL_FRAME='%.4ff' % FAIL_FRAME, GAO_ROPE_DIST='%.1ff' % ROPE_DIST)

    def victim(self, g, R=None):
        """(position, facing the ropes) of the opponent at toss frame g (after the throw)"""
        if g <= self.g_arrive:
            t = (g - self.g_throw) / (self.g_arrive - self.g_throw)
            return self.throw_from + (self.attach - self.throw_from) * min(max(t, 0.0), 1.0), True
        if g <= self.g_rebound:
            b = g - self.g_arrive
            tr = rope_tr(R, b) if R is not None else None
            if tr is None:
                tr = np.array(TR_BEND0) + (np.array(TR_REBOUND) - np.array(TR_BEND0)) * b / REBOUND_FRAME
            return np.array([-tr[0], tr[1], -ROPE_DIST - tr[2]]), True
        d = g - self.g_rebound
        k = max(0.0, 1.0 - d / LAND)
        z = min(self.f_return + RETURN_SPEED * d, 0.0)
        return np.array([-TR_REBOUND[0] * k, TR_REBOUND[1] * k, z]), False


def rope_tr(R, b):
    """Throw_TR (rope model space) at fractional bend frame b"""
    a = int(np.floor(b))
    w0 = R.world(SLOT_BEND, a)['Throw_TR'][:3, 3]
    w1 = R.world(SLOT_BEND, a + 1)['Throw_TR'][:3, 3]
    return w0 + (w1 - w0) * (b - a)


# ---------------------------------------------------------------- his body motions (v7's main.pac re-keyed)
TOSS, LARIAT, SHOULDER = ('FitKoopaBodyMainD01SpecialSSquat', 'FitKoopaBodyMainD01SpecialSLanding',
                          'FitKoopaBodyMainD01SpecialSJump')
VICTIM_SLOTS = {'FitKoopaBodyMainE01SpecialSZitabata': '', 'FitKoopaBodyMainE01SpecialSDxZitabata': 'dx',
                'FitKoopaBodyMainE01SpecialSGirlZitabata': 'girl'}
VICTIM_FRAMES = 260
HELD, HELD_FRAMES = 'e02capturepulledhi', 20     # v7's held pose (ultimate_fighter VICTIM_HOLD)
RUN = 'a02run'
TURN = (0.0, 1.0, 0.0, 0.0)                         # 180 about Y: facing back (the ropes), as v7's toss ThrowN


def vbn_bind(path):
    """[(name, parent, hash, 4x4 bind local)] of a Smash 4 model.vbn"""
    d = open(path, 'rb').read()
    e = '<' if d[:4] == b' NBV' else '>'
    n = struct.unpack(e + 'I', d[8:12])[0]
    out = []
    for i in range(n):
        o = 28 + 76 * i
        name = d[o:o + 64].split(b'\0')[0].decode()
        _t, p, h = struct.unpack(e + 'IiI', d[o + 64:o + 76])
        out.append([name, p if 0 <= p < n else -1, h])
    o = 28 + 76 * n
    for i in range(n):
        v = struct.unpack(e + '9f', d[o + 36 * i:o + 36 * i + 36])
        m = np.eye(4)
        m[:3, :3] = UF.euler_mat(*v[3:6]) * np.array(v[6:9])
        m[:3, 3] = v[0:3]
        out[i].append(m)
    return out


def _qm(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _local(o, bone, f):
    _n, _p, h, bind = bone
    s = o.sample(h, f)
    m = bind.copy()
    if s:
        fl = o.node(h)[0]
        if fl & omo.POS:
            m[:3, 3] = s[0]
        if fl & omo.ROT:
            m[:3, :3] = _qm(s[1])
    return m


def world(bones, o, f):
    W = []
    for b in bones:
        m = _local(o, b, f)
        W.append(m if b[1] < 0 else W[b[1]] @ m)
    return W


def rekey_throw(o, bones, targets, upto):
    """ThrowN at frames 0 .. upto: targets(f) -> (position in TransN's frame, quaternion xyzw in it); later frames
    as they are"""
    idx = {b[0]: i for i, b in enumerate(bones)}
    ti, tr = idx['ThrowN'], idx['TransN']
    th = bones[ti][2]
    par = bones[ti][1]
    poss, rots, scls = [], [], []
    for f in range(o.frames):
        p, q, sc = o.sample(th, f)
        if f <= upto:
            pos, quat = targets(f)
            W = world(bones, o, f)
            want = np.eye(4)
            want[:3, :3] = _qm(quat)
            want[:3, 3] = pos
            T = W[tr].copy()
            loc = np.linalg.inv(W[par]) @ T @ want
            p = tuple(loc[:3, 3])
            q = tuple(UF._mat_quat(loc[None, :3, :3])[0])
            if q[3] < 0:
                q = tuple(-c for c in q)
        poss.append(tuple(p))
        rots.append(tuple(q))
        scls.append(tuple(sc))
    omo.set_node(o, th, poss, rots, scls)


def body(ult, pac, vbn, out, log=print):
    """the toss's ThrowN after the throw (the opponent's flight, the ropes, the run back: Timeline), the Lariat's /
    Shoulder's up to their hit, and the three victim slots' poses (the held pose, Ultimate's
    d01gaogaenspecialsthrown(dx / girl) from the throw, a run from the rebound)"""
    import ssbh_data_py as s
    R = Rope(ult)
    bones = vbn_bind(vbn)
    idx = {b[0]: i for i, b in enumerate(bones)}
    ents = omo.pac_read(pac)
    by = {n[:-4]: i for i, (n, _d) in enumerate(ents)}
    o = omo.Omo(ents[by[TOSS]][1])
    W = world(bones, o, int(THROW_M))
    at = W[idx['ThrowN']][:3, 3] - W[idx['TransN']][:3, 3]
    assert np.abs(at - THROW_FROM).max() < 0.05, ('the toss\'s ThrowN at the throw is not THROW_FROM', at)
    tl = Timeline(THROW_FROM)

    def toss(f):
        pos, back = tl.victim(g_of_m(f), R)
        return pos, TURN if back else (0.0, 0.0, 0.0, 1.0)
    # from the throw's frame on (frames before it: v7's, the swing)
    first = int(THROW_M) + 1
    o_keep = omo.Omo(ents[by[TOSS]][1])
    rekey_throw(o, bones, lambda f: toss(f) if f >= first else _keep(o_keep, bones, f), o.frames - 1)
    ents[by[TOSS]] = (ents[by[TOSS]][0], o.encode())
    for name, hit, start in ((LARIAT, LARIAT_HIT, LARIAT_FROM), (SHOULDER, SHOULDER_HIT, AREA_X)):
        o = omo.Omo(ents[by[name]][1])
        rekey_throw(o, bones, lambda f, hit=hit, start=start: (
            np.array([0.0, 0.0, start + (HIT_AT - start) * min(f, hit) / hit]), (0.0, 0.0, 0.0, 1.0)), hit)
        ents[by[name]] = (ents[by[name]][0], o.encode())
    # the victim slots (V = G: the capture and the toss begin on the same frame, the grab's hit)
    head = omo.Omo(ents[by[next(iter(VICTIM_SLOTS))]][1]).head
    body_dir = os.path.join(ult, 'motion/body/c00')

    def tracks(name):
        a = s.anim_data.read_anim(os.path.join(body_dir, name + '.nuanmb'))
        n = int(round(a.final_frame_index)) + 1
        return UF.ult_tracks(a, n)[0], n
    held, nh = tracks(HELD)
    run, nr = tracks(RUN)
    g_throw, g_reb = int(round(tl.g_throw)), int(round(tl.g_rebound))
    for slot, var in VICTIM_SLOTS.items():
        thrown, nt = tracks('d01gaogaenspecialsthrown' + var)
        out_t = {}
        for bone in set(held) | set(thrown) | set(run):
            seq = []
            for v in range(VICTIM_FRAMES):
                if v < g_throw:
                    src, k = held, min(v, nh - 1)
                elif v < g_reb:
                    src, k = thrown, min(v - g_throw, nt - 1)
                else:
                    src, k = run, (v - g_reb) % (nr - 1)
                m = src[bone][k] if bone in src else np.eye(4)
                if src is run and bone in ('Trans', 'Throw'):
                    m = run[bone][0].copy()                 # the run in place (his own root's travel left out)
                    if bone == 'Trans':
                        m[:3, 3] = 0.0
                seq.append(m)
            out_t[bone] = np.array(seq)
        ents[by[slot]] = (ents[by[slot]][0], UF.victim_omo_tracks(out_t, VICTIM_FRAMES, head))
    omo.pac_write(out, ents)
    log('body: toss ThrowN re-keyed from M %d (throw G %.2f, at the ropes G %.2f / M %.2f, rebound G %.2f, area M '
        '%.2f - %.2f, failure M %.2f); Lariat / Shoulder ThrowN to their hit; victim slots: held 0 - %d, thrown %d - %d, '
        'run from %d' % (first, tl.g_throw, tl.g_arrive, tl.m_bend, tl.g_rebound, tl.m_area, tl.m_area_end, tl.m_fail,
                          g_throw - 1, g_throw, g_reb - 1, g_reb))
    return tl


def _keep(o, bones, f):
    """ThrowN's own pose at frame f (TransN's frame)"""
    idx = {b[0]: i for i, b in enumerate(bones)}
    W = world(bones, o, f)
    m = np.linalg.inv(W[idx['TransN']]) @ W[idx['ThrowN']]
    q = tuple(UF._mat_quat(m[None, :3, :3])[0])
    return m[:3, 3], q


def info(ult):
    R = Rope(ult)
    for slot, (pac, *_r) in enumerate(MOTIONS):
        _l, n = R.motion(slot)
        print(pac, n)
        for f in range(0, n, max(1, n // 12)):
            w = R.world(slot, f)
            print('  %3d  Throw_TR %s  RopeC %s  RopeL3 %s' % (f, np.round(w['Throw_TR'][:3, 3], 2),
                                                               np.round(w['RopeC'][:3, 3], 2), np.round(w['RopeL3'][:3, 3], 2)))


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == 'info':
        return info(sys.argv[2])
    if len(sys.argv) == 6 and sys.argv[1] == 'body':
        return body(*sys.argv[2:6])
    if len(sys.argv) != 6 or sys.argv[1] != 'build':
        sys.exit(__doc__)
    ult, mario, body_c00, out = sys.argv[2:6]
    R = Rope(ult)
    build_model(R, body_c00, mario, out)
    build_motions(R, mario, out)
    build_scripts(out)


if __name__ == '__main__':
    main()
