#!/usr/bin/env python3
"""Checks of tools/yuya_fx.py (Yuya's effects, fighters/yuya/README.md "Effects (first build)") and of Highway Star's
Stand flashes / aura in tico.c (yy_vis).

  python3 -I tools/yuya_fx_test.py [--bank OUT_EFFECT_DIR] [--scripts OUT_ANIMCMD] [--hitfx OUT_ANIMCMD]
      [--msc TICO.mscsb]

With no option: the pure parts (the texture bakes, the script cleaning with its blocks / loops, the attack effects'
geometry, the Stand Rush call). --bank: yuya_fx.py bank's output (ids, sets, the old entries emptied, no new shader,
the aura model; with the footprints, 0x34A002E / 2F their models, one-shot). --scripts: yuya_fx.py scripts' output (no
Rosalina / Luma effect left, Highway Star's effect commands only Smash's common attack effects and, in the footprint
carriers only, the footprints: no AttackLine there, an impact each hit window, the stomps' prints on their frames).
With the full bank (63 entries): the hit sets, the arm / foot-flame / move-aura / onomatopoeia models, the trail
textures, the distortion emitters on Bayonetta's refraction shader. --hitfx: yuya_fx.py hitfx's output (no AttackImpact,
every hit poll's blocks and sets, QUAKE on heavy hits only, the smears, body 0x266 empty, the Stand Rush
overlay, the onomatopoeia, the arm after-images). --msc: tico.c compiled (the flashes, the STAND ON letters and the aura
through yy_vis, the foot flames and the move aura (yy_fx_moves), run in yuya_msc_test.py's interpreter with the game's
modules mocked).
"""
import argparse
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import omo  # noqa: E402
import yuya_fx as FX  # noqa: E402

FAILS = []


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def C(name, *p):
    return FX.C(name, *p)


def ge2(g, size=1.0):
    return C('Graphic_Effect2', g, 0, 0.0, 1.0, 2.0, 0.0, 0.0, 0.0, size, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)


def words(cmds):
    return sum(FX.words(c) for c in cmds)


def pure():
    # textures
    strip = np.tile(np.linspace(1.0, 0.0, 16)[:, None], (1, 32))          # bright at V 0 (the outer rim)
    ring = FX.polar(strip, 0.5, 1.0, size=64)
    c = 31.5
    check('polar: 0 outside the ring and in its hole', ring[0, 0] == 0.0 and ring[32, 32] == 0.0)
    check('polar: bright at the outer rim, dark at the inner', ring[32, 63 - 1] > 0.8 and ring[32, 32 + 17] < 0.3,
          '%.2f %.2f' % (ring[32, 62], ring[32, 49]))
    soft = FX.polar(strip, 0.5, 1.0, size=64, soft=0.25)
    check('polar soft: the outer rim faded', soft[32, 63] < 0.2 < ring[32, 62], '%.2f' % soft[32, 63])
    q = np.zeros((8, 8))
    q[7, 7] = 1.0
    m = FX.mirror_quarter(q)
    check('mirror_quarter: 2x the size, the bright corner in the middle, symmetric',
          m.shape == (16, 16) and m[7, 7] == 1.0 and m[8, 8] == 1.0 and (m == m[::-1, ::-1]).all())
    del c

    # the aura's placement (ASBR: mesh bone z -80, trall (0, 0, -50) x 0.6, standAuraScale 0.8, on t0 = his RotN)
    o = FX.aura_place(np.array([[0.0, 0.0, 80.0], [0.0, 0.0, 180.0], [10.0, 20.0, 80.0]]))
    check('aura: the mesh bone\'s origin at trall: 50 cm under t0 x 0.8 x 0.1 = 4 units under RotN, on his +Y',
          np.allclose(o[0], [0.0, -4.0, 0.0]), str(o[0]))
    check('aura: +100 cm up the rig (its +Z) = +100 x 0.6 x 0.8 x 0.1 = 4.8 units up RotN\'s +Y (not down: upright)',
          np.allclose(o[1] - o[0], [0.0, 4.8, 0.0]), str(o[1] - o[0]))
    check('aura: the rig\'s X / Y -> RotN\'s Z / X (t0\'s frame change C^T)', np.allclose(o[2] - o[0], [0.96, 0.0, 0.48]),
          str(o[2] - o[0]))
    tu, tv = FX.aura_uv_trans('ecmn_stand_aura00_skin00', 0)
    tu2, tv2 = FX.aura_uv_trans('ecmn_stand_aura00_skin00', FX.AURA_FRAMES - 1)
    su, sv = FX.AURA_UV_SCALE['ecmn_stand_aura00_skin00']
    v = 0.3
    check('aura: the UV transform gives ASBR\'s uv x (2, 0.5) + offset (frame 0: V 0.15; the period\'s end: + (1, 6))',
          abs(1 - sv * (1 - (v + tv)) - sv * v) < 1e-9 and abs((tu2 - tu) * su - 1.0) < 1e-9 and
          abs(sv * (tv2 - tv) - 6.0) < 1e-9, str((tu, tv, tu2, tv2)))
    # the flashes' scrolled billboards: SLICES emitters one after another
    ring = FX.STAND_ON[0]
    parts = FX.slices(ring)
    n = ring.get('slices', FX.SLICES)
    check('flash: the start ring in %d parts covering its life' % n,
          len(parts) == n and parts[0][0] == 0.0 and parts[-1][1] == 1.0 and
          all(a[1] == b[0] for a, b in zip(parts, parts[1:])))
    # docs/asbr-particle-code.md section 7: a UV sample every 2 Smash frames, the start ring's V offset -0.075 a sample
    # to -0.75 at frame 20, held after
    check('flash: the start ring\'s V offset 0 -> -0.75 at frame 20 (a sample every 2 frames), held to its end',
          abs(FX.uv_at(ring, 0.0)[0]) < 1e-9 and abs(FX.uv_at(ring, 20.0 / 24)[0] + 0.75) < 1e-9 and
          abs(FX.uv_at(ring, 1.0)[0] + 0.75) < 1e-9 and abs(FX.uv_at(ring, 10.0 / 24)[0] + 0.375) < 1e-9,
          str((FX.uv_at(ring, 10.0 / 24), FX.uv_at(ring, 1.0))))
    check('flash: every billboard\'s keys are half sizes in units (base 2 / the call\'s 1.15: eft\'s +-0.5 quad)',
          abs(FX.BILL - 2.0 / FX.FLASH_CALL) < 1e-9 and
          all(pc['base'] in (FX.BILL, (FX.BILL, FX.BILL)) for pc in FX.STAND_ON + FX.STAND_OFF))
    check('flash: the start ring\'s radius 12.86 -> 14.14 @0.477 -> 15.43 units (its texture\'s outer edge at RING_OUT)',
          np.allclose([k * FX.RING_OUT for k in ring['scale']], (12.86, 14.14, 15.43)) and ring['smid'] == 0.477 and
          ring['delay'] == 2 and ring['life'] == 24, str(ring['scale']))
    a = FX.alpha_ramp(ring)
    check('flash: the ring cut at its life\'s end with alpha 1 (no FADE_TAIL)', a == (1.0, 1.0, 1.0, 0.5, 1.0), str(a))
    a = FX.alpha_ramp(FX.STAND_ON[1])
    check('flash: the start glow 0.518 -> 0, faded over its last 30 %', a == (0.518, 0.155, 0.0, 0.7, 0.7), str(a))
    off = FX.STAND_OFF
    check('flash: the end shock spawns at frame 14, the end ring at 3',
          [pc['delay'] for pc in off if pc['kind'] in (FX.SHOCK, FX.RING)] == [3, 14] or
          sorted(pc['delay'] for pc in off if pc['kind'] in (FX.SHOCK, FX.RING)) == [3, 14])
    lines = [pc for pc in FX.STAND_ON if pc['kind'] == FX.LINES][0]
    check('flash: 7 - 8 black lines (40 a second over 11 frames), 8 frames each',
          7 <= lines['count'] <= 8 and lines['emit'] == 11 and lines['life'] == 8, str((lines['count'], lines['emit'])))

    # the heavy hits' smoke: a soft round puff, nothing at the quad's edges (report 2026-12-19: the flat cell showed as a
    # grey square)
    st = np.zeros((64, 32))
    st[:, :6] = 1.0                                 # smoke_line00's cell: a streak along its left edge
    pf = FX.smoke_puff(st, size=64)
    edge = np.concatenate([pf[0], pf[-1], pf[:, 0], pf[:, -1]])
    check('smoke_puff: 0 on the texture\'s border, brightest near the centre, round',
          edge.max() == 0.0 and pf[32, 32] > 0.5 and abs(pf[32, 10] - pf[10, 32]) < 0.25,
          '%.2f %.2f %.2f' % (edge.max(), pf[32, 32], abs(pf[32, 10] - pf[10, 32])))

    # clean: flat
    old = [ge2(0x34A0004), C('LAST_EFFECT_SET_COLOR', 1.0, 0.5, 0.5), C('FRAME', 3.0), ge2(0x100008F),
           C('LAST_EFFECT_SET_RATE', 2.0)]
    new = FX.clean(old, FX.own_old)
    check('clean: an old bank id and its LAST_EFFECT_* dropped, a common effect and its own kept',
          [c.name for c in new] == ['FRAME', 'Graphic_Effect2', 'LAST_EFFECT_SET_RATE'])
    check('own_old: 0x34A0000 - 0x34A0029 only', FX.own_old(ge2(0x34A0000)) and FX.own_old(ge2(0x34A0029)) and
          not FX.own_old(ge2(0x34A002A)) and not FX.own_old(ge2(0x1000010)))
    # clean: a loop (Luma's 022F7B09: Set_Loop / WAIT / Graphic_Effect2 / Goto -19)
    loop = [C('FRAME', 2.0), C('Set_Loop', 0xFFFFFFFF), C('WAIT', 5.0), ge2(0x1000010)]
    loop.append(C('Goto', (-(words(loop[2:]))) & 0xFFFFFFFF))
    check('the loop as Luma has it: Goto -19', loop[-1].params[0] == (-19) & 0xFFFFFFFF)
    new = FX.clean(loop, FX.is_effect)
    check('clean in a loop: the Goto shortened by the words dropped (-2: WAIT only)',
          [c.name for c in new] == ['FRAME', 'Set_Loop', 'WAIT', 'Goto'] and new[-1].params[0] == (-2) & 0xFFFFFFFF,
          str(new[-1].params))
    # clean: True / Else blocks (Luma's BC19E90F), and a Goto round them
    t_body = [C('External_Graphic', 0x34A001A, 0, -0.7, 3.5, 0.0, 0.0, 0.0, 0.0, 1.0, 1), C('WAIT', 1.0)]
    e_body = [C('External_Graphic', 0x34A001A, 0, -0.7, 3.5, 0.0, 0.0, 0.0, 0.0, 1.5, 1), C('WAIT', 1.0)]
    cmp_ = C('IS_FLAG', 0x2000000A)
    tr = C('True', 0)
    el = acmd.Command(0x895B9275, [0])        # Else(Offset) (SALT's; acmd.py's 'Else' name is another command)
    blk = [C('Set_Loop', 0xFFFFFFFF), cmp_, tr] + t_body + [el] + e_body
    tr.params[0] = words([tr] + t_body + [el])
    el.params[0] = words([el] + e_body)
    blk.append(C('Goto', (-words(blk[1:])) & 0xFFFFFFFF))
    new = FX.clean(blk, FX.is_effect)
    nt = [c for c in new if c.name == 'True'][0]
    ne = [c for c in new if c.ident == 0x895B9275][0]
    ng = new[-1]
    check('clean in True / Else: each block shortened by its dropped words',
          nt.params[0] == words([tr, t_body[1], el]) and ne.params[0] == words([el, e_body[1]]),
          '%d %d' % (nt.params[0], ne.params[0]))
    check('clean in True / Else: the loop\'s Goto too', ng.params[0] == (-words(new[1:-1])) & 0xFFFFFFFF,
          hex(ng.params[0]))
    check('clean: no effect left, the rest in order', [c.name for c in new] ==
          ['Set_Loop', 'IS_FLAG', 'True', 'WAIT', 'Else', 'WAIT', 'Goto'])

    import port_check as PC
    naive = [c for c in blk if not FX.is_effect(c)]
    check('port_check S41 acmd-blocks: the effects dropped as a plain filter (blocks / Goto as they were) flagged',
          len(PC.acmd_block_errors(naive)) == 3, str(PC.acmd_block_errors(naive)))
    check('port_check S41: clean\'s output and the original pass', not PC.acmd_block_errors(new) and
          not PC.acmd_block_errors(blk) and not PC.acmd_block_errors(FX.clean(loop, FX.is_effect)))

    # timeline
    sc = [C('FRAME', 4.0), ge2(1), C('WAIT', 3.0), ge2(2), C('FRAME', 6.0), ge2(3), acmd.Command(acmd.END)]
    tl = FX.timeline(sc)
    check('timeline: FRAME / WAIT frames', [f for f, _c in tl] == [4.0, 7.0, 7.0], str([f for f, _c in tl]))
    check('timeline: a loop is left alone', FX.timeline(loop) is None)
    back = FX.from_timeline(tl + [(5.0, ge2(9))])
    check('from_timeline: sorted, FRAMEs between', [(c.name, c.params[0]) for c in back] ==
          [('FRAME', 4.0), ('Graphic_Effect2', 1), ('FRAME', 5.0), ('Graphic_Effect2', 9), ('FRAME', 7.0),
           ('Graphic_Effect2', 2), ('Graphic_Effect2', 3)])

    # attack effects
    class FakeFk:
        def __init__(self, p):
            self.p = np.array(p)
            self.by_joint = {}

        def centre(self, slot, f, h):
            return self.p
    hit = C('Hitbox', 0, 0, 0, 12.0, 361, 50, 0, 30, 5.0, 0.0, 6.0, 15.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0, 0, 0, 0, 0)
    fx = FX.attack_effects(FakeFk((0.0, 5.5, 16.0)), 0, [(10.0, [hit])])
    line = [c for f, c in fx if c.params[0] == FX.LINE]
    imp = [(f, c) for f, c in fx if c.params[0] == FX.IMPACT]
    check('attack effects: a line the frame before, the impact on the hit frame',
          len(line) == 1 and [f for f, c in fx] == [9.0, 10.0])
    lc = line[0].params
    xr = math.radians(lc[5])
    end = np.array([lc[3], lc[4]]) + np.array([-math.sin(xr), math.cos(xr)]) * 14.0 * lc[8]
    check('attack effects: AttackLine (along +Z, XRot = -atan2) ends at the hit centre', np.allclose(end, (5.5, 16.0),
          atol=0.05), str(end))
    check('attack effects: the impact at the centre, sized by damage (0.8 + 0.03 x 12)',
          imp[0][1].params[3:5] == [5.5, 16.0] and abs(imp[0][1].params[8] - 1.16) < 1e-9, str(imp[0][1].params[3:9]))
    fx = FX.attack_effects(FakeFk((0.0, 9.5 - 1e-4, 2.0)), 0, [(3.0, [hit])])
    check('attack effects: a hit by his chest gets the impact only', [c.params[0] for f, c in fx] == [FX.IMPACT])
    fx = FX.attack_effects(FakeFk((0.0, 9.5, -1e-4 + 14.0)), 0, [(3.0, [hit]), (5.0, [hit]), (9.0, [hit])])
    check('attack effects: windows under 4 frames apart share one', sum(c.params[0] == FX.IMPACT for f, c in fx) == 2)
    neg = [p for f, c in FX.attack_effects(FakeFk((0.0, 9.5, -0.004)), 0, [(1.0, [hit])]) for p in c.params
           if isinstance(p, float) and math.copysign(1.0, p) < 0 and p == 0.0]
    check('attack effects: no -0.0 (Sm4shCommand compiles its "-0" back to +0)', not neg)

    # the Stand Rush call
    class Rig:
        def world(self, anim, f):
            m = np.eye(4)
            m[:3, 3] = (0.5, 11.32, -2.4)
            return {'SpineN': m}
    fk = FakeFk((0, 0, 0))
    fk.rig, fk.by_joint, fk.slot_anims = Rig(), {FX.RUSH_BONE: 'SpineN'}, {7: 'anim'}
    ph = C('Graphic_Effect2', FX.RUSH_FLASH, FX.RUSH_BONE, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0,
           0.0, 0.0, 0)
    r = FX.rush_call(ph, fk, 7, 3.0)
    check('rush: the placeholder -> 0x34A002C on bone 0 at his spine (forward in X: Terminate 0\'s world axes, '
          '1219p), Y 90 (the streaks on the screen)',
          r.params[:7] == [FX.ID_RUSH, 0, -2.4, 11.32, 0.0, 0.0, 90.0] and words([r]) == words([ph]), str(r.params[:7]))
    r = FX.rush_call(ph, fk, None, 3.0)
    check('rush: no animation: on joint 12 as it was, the id changed', r.params[:2] == [FX.ID_RUSH, FX.RUSH_BONE])


def hitfx_pure():
    # the strength -> the sets (ASBR's level_raw in the SFX level field, params[19]; a rush box: FKB params[6] > 0)
    def box(level, fkb=0):
        b = [0] * 24
        b[3], b[6], b[19] = 5.0, fkb, level
        return C('Hitbox', *b)
    check('hitfx: the strength from the strongest box (SFX level 0 / 1 / 2 -> L / M / H), any rush box -> RUSH',
          [FX.window_level([box(0)]), FX.window_level([box(0), box(1)]), FX.window_level([box(2), box(0)]),
           FX.window_level([box(2), box(0, 100)])] == [FX.HIT_L, FX.HIT_M, FX.HIT_H, FX.HIT_RUSH])
    ids = {lv: [c.params[0] for c in FX.hit_effect_cmds(lv, (0.0, 9.0, 4.0)) if c.name == 'Graphic_Effect2']
           for lv in (FX.HIT_L, FX.HIT_M, FX.HIT_H, FX.HIT_RUSH)}
    check('hitfx: L -> ink 0x34A0034 then 0x34A0030 (the flash made last: drawn over the ink), M -> 0x35 + 0x31, '
          'H -> 0x36 + 0x32, rush -> 0x33 alone',
          ids == {FX.HIT_L: [0x34A0034, 0x34A0030], FX.HIT_M: [0x34A0035, 0x34A0031],
                  FX.HIT_H: [0x34A0036, 0x34A0032], FX.HIT_RUSH: [0x34A0033]}, str(ids))
    quakes = {lv: [c.params for c in FX.hit_effect_cmds(lv, (0.0, 9.0, 4.0)) if c.name == 'QUAKE']
              for lv in (FX.HIT_L, FX.HIT_M, FX.HIT_H, FX.HIT_RUSH)}
    check('hitfx: the shake QUAKE(3) on a heavy hit only (clip e3)', quakes == {
        FX.HIT_L: [], FX.HIT_M: [], FX.HIT_H: [[3]], FX.HIT_RUSH: []}, str(quakes))
    poll = FX.hit_poll(FX.HIT_H, (0.0, 9.0, 4.0))
    names = [c.name for c in poll]
    check('hitfx poll: VAR_13 == 0 True{ Hit_Check(0, 0, 2) True{ the box into VAR_14 / 15, CALL the victim script, '
          'the effects, the shake, VAR_13 = 1 } }',
          names[:2] == ['Float_Var_Compare', 'True'] and names[2:4] == ['Hit_Check', 'True'] and
          names[4:7] == ['SET_FLOAT', 'SET_FLOAT', 'CALL'] and
          poll[6].params == [acmd.crc(FX.VICTIM_SCRIPT['body'].lower())] and
          poll[4].params == [FX.r2(4.0 * FX.BOX_SCALE), FX.VAR_VX] and
          poll[5].params == [FX.r2(9.0 * FX.BOX_SCALE), FX.VAR_PY] and
          names[-1] == 'SET_FLOAT' and poll[-1].params == [1.0, FX.VAR_HIT] and
          poll[0].params == [FX.VAR_HIT, 0, 0.0] and poll[2].params == [0, 0, 2], str(names))
    ge = [c for c in poll if c.name == 'Graphic_Effect2']
    check('hitfx poll: the effects on bone 0, Terminate 0 (world axes: X forward x the facing, Z the depth), at '
          'X = VAR_14, Y = VAR_15, Z 0 (report 2026-12-19: Z was the forward offset, drawn in the camera\'s depth)',
          ge and all(c.params[1] == 0 and c.params[15] == 0 and c.params[2] == FX.var_word(FX.VAR_VX) and
                     c.params[3] == FX.var_word(FX.VAR_PY) and c.params[4] == 0.0 for c in ge),
          str([c.params[1:5] for c in ge]))
    tp = FX.hit_poll(FX.HIT_M, (0.0, 9.0, 4.0), ink=False, kind='tico')
    check('hitfx poll (tico): its own victim script CALLed',
          [c.params for c in tp if c.name == 'CALL'] == [[acmd.crc(FX.VICTIM_SCRIPT['tico'].lower())]])
    for kind in ('body', 'tico'):
        vs = FX.victim_script(kind)
        check('hitfx victim script (%s): sound blocks (port_check S41), no FRAME / WAIT / CALL / effect in it' % kind,
              not PC_errors(vs) and not [c for c in vs if c.name in ('FRAME', 'WAIT', 'CALL') or FX.is_effect(c)])
    sims = victim_sim_cases()
    check('hitfx victim script: the place is the point of the victim\'s body nearest the box (both facings, %d '
          'cases: in front, behind, above, below, the box inside him, deep in him, the box on the attacker)' % len(sims),
          all(ok for ok, _d in sims), str([d for ok, d in sims if not ok][:3]))
    check('hitfx poll: each True\'s offset (its own 2 words + its body) lands on the block\'s end',
          poll[1].params[0] == words(poll[1:]) and poll[3].params[0] == words(poll[3:]),
          '%d %d / %d %d' % (poll[1].params[0], words(poll[1:]), poll[3].params[0], words(poll[3:])))
    import port_check as PC
    check('hitfx poll: port_check S41 passes it (and with an Else)',
          not PC.acmd_block_errors(poll) and not PC.acmd_block_errors(
              FX.block([C('Hit_Check', 0, 0, 2)], [ge2(1)], [ge2(2), ge2(3)])))
    xb = [0] * 47
    xb[3], xb[19] = 5.0, 2
    xs = [C('FRAME', 34.0), C('Extra_Special_Hitbox', *xb), C('FRAME', 36.0), C('Remove_All_Hitboxes'),
          C('FRAME', 44.0), C('Extra_Extended_Special_Hitbox', *([0] * 3 + [5.0] + [0] * 15 + [1] + [0] * 29)),
          C('FRAME', 46.0), C('Remove_All_Hitboxes'), acmd.Command(acmd.END)]
    w = FX.flat_windows(xs)
    check('hitfx: Extra_Special_Hitbox / Extra_Extended_Special_Hitbox windows read (their SFX level as Special_\'s)',
          [(a, b, FX.window_level(bx)) for a, b, bx in w] == [(34.0, 36.0, FX.HIT_H), (44.0, 46.0, FX.HIT_M)], str(w))

    # the trail texture: ASBR's V (along, 0 the newest) -> Smash's U (along, the blade at 1), white
    img = np.zeros((64, 32, 4), np.uint8)
    img[0:4, :, 3] = 255                         # ASBR's newest end (V 0) bright
    t = FX.trail_texture(img)
    check('trail texture: 128 x 128 white, ASBR\'s newest end (V 0) at Smash\'s blade (U 1, the right)',
          t.shape == (128, 128, 4) and (t[..., :3] == 255).all() and t[:, -2:, 3].mean() > 200 and
          t[:, :100, 3].max() < 30, '%.0f %.0f' % (t[:, -2:, 3].mean(), t[:, :100, 3].max()))
    check('trail ids: 53 - 55 named eff_enem_MI_porky_zanzo01 - 03', sorted(FX.TRAIL_NAMES) == [53, 54, 55] and
          sorted(FX.TRAIL_IDS.values()) == [53, 54, 55] and
          all(FX.TRAIL_NAMES[i] == 'eff_enem_MI_porky_zanzo0%d' % (i - 52) for i in (53, 54, 55)))


def PC_errors(cmds):
    import port_check as PC
    return PC.acmd_block_errors(cmds)


class Sim:
    """the hit poll's commands run on a mock world (README "Hit effects on the victim"): this object at (sx, sy)
    facing lr; fighters by player slot at world (x, y); `hit`: Got_Hit_Check's answers {(slot, when): True}; target 2
    (the body's last fighter hit) a slot or None. Commands: Float_Var_Compare / True / Else (the offsets in words, as the
    game jumps), SET_FLOAT (acmd_vars: a variable word in Value, |NEG), SUB_FLOAT_2, CALL (a script of the file),
    Target_Slot_Get, Position_Offset_Get (RelativeTo 1), Got_Hit_Check, Hit_Check (True), Graphic_Effect2 (bone 0,
    Terminate 0: the place in world = (sx + X x lr, sy + Y), Z the depth), QUAKE"""
    def __init__(self, scripts, sx=0.0, sy=0.0, lr=1.0, slots=None, last=None, hit=None):
        self.scripts, self.sx, self.sy, self.lr = scripts, sx, sy, lr
        self.slots, self.last, self.hit = slots or {}, last, hit or {}
        self.v, self.fx = {}, []

    def val(self, x):
        if isinstance(x, float):
            w = struct.unpack('>I', struct.pack('>f', x))[0]
            if 0x01000000 <= (w & ~0x00F00000) < 0x20000000 and w & 0x7F800000 and abs(x) < 1e-18:
                r = self.v.get(w & ~0x00F00000, 0.0)
                return -r if w & FX.VAR_NEG else r
        return float(x)

    def target(self, t):
        if t == 2:
            return self.last
        if 3 <= t <= 10:
            return t - 2 if (t - 2) in self.slots else None
        return None

    def run(self, cmds, depth=0):
        pos, at = [], 0
        for c in cmds:
            pos.append(at)
            at += FX.words(c)
        byw = {w: i for i, w in enumerate(pos)}
        i, cond = 0, True
        while i < len(cmds):
            c = cmds[i]
            n = c.name
            if c.ident == acmd.END:
                return
            if c.ident == FX.TRUE_ID:
                if not cond:
                    i = byw.get(pos[i] + int(c.params[0]), len(cmds))
                    continue
            elif c.ident == FX.ELSE_ID:
                i = byw.get(pos[i] + int(c.params[0]), len(cmds))        # reached from True's body: jump over it
                continue
            elif n == 'Float_Var_Compare':
                a, b = self.val(var(c.params[0])), float(c.params[2])
                cond = [a == b, a != b, a <= b, a >= b, a < b, a > b][c.params[1]]
            elif n == 'Hit_Check':
                cond = True
            elif n == 'Got_Hit_Check':
                cond = bool(self.hit.get((c.params[0] - 2, c.params[1])) and c.params[2] == FX.GOT_HIT_KINDS and
                            c.params[3] == FX.GOT_HIT_FROM_OWNER and (c.params[0] - 2) in self.slots)
            elif n == 'SET_FLOAT':
                self.v[c.params[1]] = self.val(c.params[0])
            elif n == 'SUB_FLOAT_2':
                self.v[c.params[0]] = self.v.get(c.params[0], 0.0) - self.v.get(c.params[1], 0.0)
            elif n == 'CALL':
                assert depth < 4
                self.run(self.scripts[c.params[0]], depth + 1)
            elif n == 'Target_Slot_Get':
                t = self.target(c.params[0])
                self.v[c.params[1]] = float(t or 0)
            elif n == 'Position_Offset_Get':
                t = self.target(c.params[0])
                assert c.params[2] == 1 and c.params[1] in (0, 1)
                if t is None:
                    self.v[c.params[3]] = 0.0
                else:
                    x, y = self.slots[t]
                    self.v[c.params[3]] = (x - self.sx) * self.lr if c.params[1] == 0 else y - self.sy
            elif n == 'Graphic_Effect2':
                assert c.params[1] == 0 and c.params[15] == 0
                self.fx.append((self.sx + self.val(c.params[2]) * self.lr, self.sy + self.val(c.params[3]),
                                self.val(c.params[4])))
            i += 1


def var(x):
    """a Float_Var_Compare variable param (an int id) as SET_FLOAT's float word"""
    return struct.unpack('>f', struct.pack('>I', x))[0] if isinstance(x, int) else x


def near_point(box, vic):
    """the expected place: the box (world x, y) clamped into the victim's body box"""
    bx, by = box
    vx, vy = vic
    return (vx + max(-FX.VICTIM_R, min(FX.VICTIM_R, bx - vx)), vy + max(FX.VICTIM_LO, min(FX.VICTIM_HI, by - vy)))


def sim_poll(kind, poll, box_fwd_up, rel, lr, extra=None):
    """one poll run with the victim at `rel` (forward, up) from this object; (effects, expected, box world)"""
    scripts = {acmd.crc(FX.VICTIM_SCRIPT[kind].lower()): FX.victim_script(kind)}
    sx, sy = 50.0, 10.0
    vic = (sx + rel[0] * lr, sy + rel[1])
    slots = {1: (sx, sy), 2: vic}                      # slot 1 the attacker (Yuya), slot 2 the victim
    if extra:
        slots.update(extra[0])
    hit = {(2, 0): True, (2, 1): True}
    if extra:
        hit.update(extra[1])
    sm = Sim(scripts, sx, sy, lr, slots, last=2, hit=hit)
    sm.v[FX.VAR_HIT] = 0.0
    sm.run(poll)
    bw = (sx + box_fwd_up[0] * lr, sy + box_fwd_up[1])
    return sm.fx, near_point(bw, vic), bw


def victim_sim_cases():
    out = []
    # (box forward, up) in model units, the victim (forward, up) in world units from the attacker
    cases = [((6.0, 9.0), (12.0, 0.0)), ((-7.0, 8.0), (-13.0, 0.0)), ((3.0, 20.0), (4.0, 18.0)),
             ((4.0, 1.0), (6.0, -15.0)), ((11.0, 7.0), (12.0, 0.0)), ((12.0, 5.0), (12.0, 0.0)),
             ((0.0, 9.0), (10.0, 0.0)), ((0.0, 9.0), (2.0, 0.0))]
    for kind in ('body', 'tico'):
        for box, rel in cases:
            for lr in (1.0, -1.0):
                poll = FX.hit_poll(FX.HIT_H, (0.0, box[1], box[0]), ink=kind == 'body', kind=kind)
                fx, want, bw = sim_poll(kind, poll, (box[0] * FX.BOX_SCALE, box[1] * FX.BOX_SCALE), rel, lr)
                ok = fx and all(abs(x - want[0]) < 0.02 and abs(y - want[1]) < 0.02 and z == 0.0 for x, y, z in fx)
                out.append((bool(ok), (kind, box, rel, lr, fx[:1], want)))
    # nobody found (an item hit, an empty slot): the box's centre (the old place), never the attacker's origin
    for kind in ('body', 'tico'):
        poll = FX.hit_poll(FX.HIT_L, (0.0, 8.0, 6.0), kind=kind)
        sm = Sim({acmd.crc(FX.VICTIM_SCRIPT[kind].lower()): FX.victim_script(kind)}, 50.0, 10.0, -1.0,
                 {1: (50.0, 10.0)}, last=None, hit={})
        sm.run(poll)
        want = (50.0 - 6.0 * FX.BOX_SCALE, 10.0 + 8.0 * FX.BOX_SCALE)
        out.append((bool(sm.fx) and all(abs(x - want[0]) < 0.02 and abs(y - want[1]) < 0.02 for x, y, _z in sm.fx),
                    (kind, 'nobody', sm.fx[:1], want)))
    # Highway Star: two fighters, one hit this frame (When 1) and one only earlier in its status (When 0): the one
    # hit this frame wins whichever slot is higher
    for fresh, stale in ((2, 5), (5, 2)):
        poll = FX.hit_poll(FX.HIT_M, (0.0, 9.0, 5.0), ink=False, kind='tico')
        sx, sy = 50.0, 10.0
        slots = {1: (sx, sy), fresh: (sx + 12.0, sy), stale: (sx - 30.0, sy + 8.0)}
        hit = {(fresh, 0): True, (fresh, 1): True, (stale, 0): True}
        sm = Sim({acmd.crc(FX.VICTIM_SCRIPT['tico'].lower()): FX.victim_script('tico')}, sx, sy, 1.0, slots,
                 hit=hit)
        sm.run(poll)
        want = near_point((sx + 5.0 * FX.BOX_SCALE, sy + 9.0 * FX.BOX_SCALE), slots[fresh])
        out.append((bool(sm.fx) and all(abs(x - want[0]) < 0.02 and abs(y - want[1]) < 0.02 for x, y, _z in sm.fx),
                    ('tico fresh', fresh, stale, sm.fx[:1], want)))
    return out


def victim_file(kind, eff):
    """every hit poll of a built file run with a victim placed in front of the box (and behind / above, both
    facings): the effects on the victim's body (the point nearest the box), never at the box's centre when the box is
    outside him, never at the attacker's origin"""
    vh = acmd.crc(FX.VICTIM_SCRIPT[kind].lower())
    check('hitfx %s: the victim script (%s) in the file, as victim_script builds it' % (kind, FX.VICTIM_SCRIPT[kind]),
          vh in eff.scripts and [c.encode() for c in eff.scripts[vh]] ==
          [c.encode() for c in FX.victim_script(kind)])
    bad, n, at_box, at_self = [], 0, 0, 0
    for h, sc in eff.scripts.items():
        if h == vh:
            continue
        i = 0
        while i < len(sc):
            p = FX.old_poll_at(sc, i)
            if p is None:
                i += 1
                continue
            end, level, pos, ink = p
            poll = sc[i:end]
            n += 1
            calls = [c.params[0] for c in poll if c.name == 'CALL']
            ge = [c for c in poll if c.name == 'Graphic_Effect2']
            if calls != [vh] or any(c.params[2] != FX.var_word(FX.VAR_VX) or c.params[3] != FX.var_word(FX.VAR_PY) or
                                    c.params[4] != 0.0 or c.params[15] != 0 for c in ge):
                bad.append(('%08X' % h, i, 'structure'))
            bf, bu = FX.box_world(pos)
            sg = 1.0 if bf >= 0 else -1.0             # the victim beyond the box (away from the attacker)
            for rel in ((bf + 8.0 * sg, bu - 9.0), (bf + 6.0 * sg, bu + 3.0), (bf + 6.0 * sg, bu - 20.0)):
                for lr in (1.0, -1.0):
                    fx, want, bw = sim_poll(kind, poll, (bf, bu), rel, lr)
                    if not fx or any(abs(x - want[0]) > 0.02 or abs(y - want[1]) > 0.02 for x, y, _z in fx):
                        bad.append(('%08X' % h, i, rel, lr, fx[:1], want))
                    if fx and all(abs(x - bw[0]) < 0.02 and abs(y - bw[1]) < 0.02 for x, y, _z in fx):
                        at_box += 1
                    if fx and all(abs(x - 50.0) < 1.0 for x, _y, _z in fx):
                        at_self += 1
            i = end
    check('hitfx %s: %d hit polls, each CALLs the victim script, its effects at X VAR_14 / Y VAR_15 / Z 0, '
          'Terminate 0; run with a victim beside / behind / below each box (both facings): every effect on the '
          'victim\'s body at the point nearest the box, none at the box\'s centre (%d), none at the attacker\'s '
          'origin (%d)' % (kind, n, at_box, at_self), n > 50 and not bad and at_box == 0 and at_self == 0,
          str(bad[:3]))


def bits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def turn_of(c):
    """a print's (XRot, YRot variable, ZRot variable)"""
    return (c.params[5], hex(bits(c.params[6])), hex(bits(c.params[7])))


def feet_turn():
    """the prints' turn: XRot 90, YRot / ZRot his VAR_0 / VAR_1 (VAR_2 for the up kicks), which tico.c yy_fp_turn sets
    to -FOOT_TILT x lr, 90 x lr, (90 + FOOT_UP) x lr; with the game's flag-0 turn (R = Rz Ry Rx, Y + 90 x lr) the mesh's
    sole (+Y) faces up and FOOT_TILT toward the camera (+Z), its toes (+Z) along his facing (and FOOT_UP up)"""
    def R(rx, ry, rz):
        def m(a, i, j):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            r = np.eye(3)
            r[i, i], r[i, j], r[j, i], r[j, j] = c, -s_, s_, c
            return r
        return m(rz, 0, 1) @ m(ry, 2, 0) @ m(rx, 1, 2)
    got = []
    t = math.radians(FX.FOOT_TILT)
    for lr in (1.0, -1.0):
        for aim in (0.0, FX.FOOT_UP):
            ry, rz = -FX.FOOT_TILT * lr, (90.0 + aim) * lr
            M = R(90.0, ry + 90.0 * lr, rz)
            a = math.radians(aim)
            toe = np.array([lr * math.cos(a), math.sin(a), 0.0])
            sole = M @ [0.0, 1.0, 0.0]
            good = np.allclose(M @ [0.0, 0.0, 1.0], toe, atol=1e-6) and abs(sole[2] - math.sin(t)) < 1e-6 and \
                abs(sole @ toe) < 1e-6
            got.append((lr, aim, good, [round(v, 3) for v in sole]))
    check('footprints: the turn (XRot 90, YRot -%g x lr, ZRot (90 + aim) x lr): toes along his facing (and %g up), the '
          'sole tilted %g toward the camera, facing right and left' % (FX.FOOT_TILT, FX.FOOT_UP, FX.FOOT_TILT),
          all(g[2] for g in got), str(got))
    check('footprints: tilted 20 - 30 degrees (the user)', 20.0 <= FX.FOOT_TILT <= 30.0)


def feet_pure():
    sphere = C('Special_Hitbox', 0, 0, 0, 3.0, 361, 100, 0, 30, 2.0, 0.0, 4.0, 10.0, *([0] * 11 + [6] + [0] * 16 + [0]))
    caps = C('Extended_Special_Hitbox', 1, 0, 0, 3.0, 361, 100, 0, 30, 2.0, 0.0, 4.0, 12.0, *([0] * 11 + [6] + [0] * 16
                                                                                                + [0.0, 4.0, 20.0]))
    game = [C('FRAME', 10.0), sphere, caps, C('FRAME', 12.0), C('Remove_All_Hitboxes'), C('FRAME', 14.0), sphere, caps,
            C('FRAME', 16.0), C('Remove_All_Hitboxes'), C('FRAME', 20.0), sphere, C('FRAME', 22.0),
            C('Remove_All_Hitboxes')]
    no = (0.0, '0x0', '0x0')
    got = []
    for aim in (FX.FOOT_UP, 0.0, 'stomp'):
        fx = FX.foot_effects(game, aim)
        got.append([(f, hex(c.params[0]), c.params[3], c.params[4], turn_of(c)) for f, c in fx])
    want = [(10.0, '0x100008f', 4.0, 20.0, no), (14.0, '0x100008f', 4.0, 20.0, no), (20.0, '0x100008f', 4.0, 10.0, no)]
    check('footprints (report 2026-12-18): a carrier\'s script only the impact on each hit window (the farthest end of '
          'the strongest), every aim; no print (tico.c draws and moves them), no AttackLine',
          all(g == want for g in got), str(got))
    mark = ge2(FX.ID_FOOTMARK)
    sole = ge2(FX.ID_FOOTSOLE)
    imp = ge2(FX.IMPACT)

    class Eff:
        pass
    e = Eff()
    e.scripts = {acmd.crc(n): [C('FRAME', 9.0), mark, sole, imp, C('FRAME', 13.0), mark, imp,
                               C('Script_End')] for n in FX.FOOT_AIM}
    e.scripts[acmd.crc('wait1')] = [C('FRAME', 2.0), imp, C('Script_End')]
    done = FX.strip_feet(e, log=lambda *_: None)
    out = {n: [(c.name, c.params[0] if c.params else None) for c in e.scripts[acmd.crc(n)]] for n in FX.FOOT_AIM}
    check('footprints: msc-feet drops the carriers\' prints (3 each), keeps their impacts on their frames, leaves the '
          'other scripts', set(done.values()) == {3} and
          all(o == [('FRAME', 9.0), ('Graphic_Effect2', FX.IMPACT), ('FRAME', 13.0), ('Graphic_Effect2', FX.IMPACT),
                    ('Script_End', None)] for o in out.values()) and len(e.scripts[acmd.crc('wait1')]) == 3,
          str((done, out)))
    e.scripts[acmd.crc('wait1')] = [mark, C('Script_End')]
    try:
        FX.strip_feet(e, log=lambda *_: None)
        bad = False
    except SystemExit:
        bad = True
    check('footprints: msc-feet refuses a print outside the carriers', bad)
    check('footprints: the stomps are told from Luma\'s back air (every hit on bone 0, a kick)',
          FX.is_footprints([sphere]) and not FX.is_footprints([C('Special_Hitbox', *([0, 0, 5] + list(sphere.params[3:])))]))


def near3(a, b, eps=0.03):
    return all(abs(x - y) < eps for x, y in zip(a, b))


def drawn_colours(md, meshes):
    """each mesh's drawn colour: its texture's alpha-weighted mean rgb x its material's NU_effColorGain rgb"""
    import nut
    d, texs = nut.load(os.path.join(md, 'model.nut'))
    img = {t.tex_id: nut.decode(d, t).astype(np.float64) / 255.0 for t in texs}
    out = []
    for m_ in meshes:
        for q in m_.polygons:
            mat = q.materials[0]
            t = img[mat.textures[0]['hash']]
            a = t[..., 3]
            mean = (t[..., :3] * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6)
            gain = dict(mat.props)['NU_effColorGain']
            out.append(tuple(round(float(c * g), 3) for c, g in zip(mean, gain[:3])))
    return out


def bank(d):
    import efc as EFC
    import ptcl as P
    stem = os.path.join(d, 'yuya.010d0000')
    p = P.Ptcl(open(stem + '.ptcl', 'rb').read())
    e = EFC.Efc(open(stem + '.efc', 'rb').read())
    check('bank: ptcl validates', p.validate() == [], str(p.validate()[:3]))
    full = len(e.entries) == FX.OLD_ENTRIES + 22
    feet = len(e.entries) == FX.OLD_ENTRIES + 6 or full
    check('bank: 46 entries (42 + 4), 48 with the footprints, 64 with everything (the stomp volley 0x34A003E: report '
          '2026-12-19; the drain mark 0x34A003F: 1219l)', len(e.entries) == FX.OLD_ENTRIES + 4 or feet,
          str(len(e.entries)))
    if full:
        bank_full(d, p, e)
    if feet:
        import nud
        want = [(FX.ID_FOOTMARK, 'EffYuyaFootmark', FX.VOLLEY_LIFE), (FX.ID_FOOTSOLE, 'EffYuyaFootSole', FX.FOOTSOLE_LIFE)]
        if full:
            want.append((FX.ID_FOOTSTOMP, 'EffYuyaFootStomp', FX.VOLLEY_LIFE))
        for g, name, life in want:
            x = e.entries[g & 0xFFFF]
            md = os.path.join(d, 'model', name)
            o = open(os.path.join(md, 'model.omo'), 'rb').read()
            m = open(os.path.join(md, 'model.mta'), 'rb').read()
            frames = (omo.Omo(o).frames, struct.unpack_from('>I', m, 8)[0])
            check('bank: 0x%X -> the model %s (no set), one-shot (0x100), its files, %d frames (omo, mta)' %
                  (g, name, life), x[0] == FX.FOOT_EFC_FLAGS and x[1] == 0 and x[2] and
                  e.models[x[2] - 1] == name and frames == (life, life) and
                  all(os.path.exists(os.path.join(md, 'model.' + k)) for k in ('nud', 'nut', 'vbn', 'omo', 'mta', 'xmb')),
                  str((x, frames)))
            ms = nud.read(os.path.join(md, 'model.nud'))
            parts = {}
            for m_ in ms:
                parts.setdefault(m_.name.rsplit('_', 1)[1].rstrip('0123456789'), []).append(m_)
            nfeet = 2 if name == 'EffYuyaFootSole' else 3
            dst = {k: {q.materials[0].dst for m_ in v for q in m_.polygons} for k, v in parts.items()}
            check('bank: %s: %d feet (alpha blended), each in its glow rings (alpha blended in ASBR\'s violet, 1219l: '
                  'additive drew white over bright floors)%s' % (
                name, nfeet, '' if nfeet == 2 else ' and with its streak (additive): ASBR\'s foot0x volley'),
                len(parts.get('foot', [])) == nfeet and len(parts.get('glow', [])) == nfeet and
                len(parts.get('streak', [])) == (0 if nfeet == 2 else 3) and dst.get('foot') == {1} and
                dst.get('glow') == {FX.GLOW_DST} == {1} and dst.get('streak', {2}) == {2},
                str({k: (len(v), dst.get(k)) for k, v in parts.items()}))
            check('bank: %s: its glow rings draw ASBR\'s footprints01 violet %s (their texture\'s mean colour x the '
                  'gain), alpha %g x %g' % (name, FX.GLOW_RGB, FX.GLOW_ALPHA, FX.GLOW_RING_ALPHA),
                  all(near3(c, FX.GLOW_RGB) for c in drawn_colours(md, parts.get('glow', []))),
                  str(drawn_colours(md, parts.get('glow', []))))
            ext = [np.ptp(np.concatenate([q.pos for q in m_.polygons]), 0) for m_ in parts['foot']]
            mid = [np.concatenate([q.pos for q in m_.polygons]).mean(0) for m_ in parts['foot']]
            if name == 'EffYuyaFootSole':
                check('bank: %s lies flat (Y, its soles\' normal, under a quarter of its length; the effect commands '
                      'tilt it)' % name, all(x_[1] < 0.25 * max(x_[0], x_[2]) for x_ in ext), str(ext))
            elif name == 'EffYuyaFootmark':
                check('bank: %s, the kick volley: soles toward the camera (thin in X), toes up (long in Y), layered '
                      'along its way (Z: 0 / -7.5 / -3, ASBR\'s 250 / 300 / 270 cm x FOOT_SCALE)' % name,
                      all(x_[0] < 0.3 * x_[1] for x_ in ext) and
                      np.allclose([c[2] - mid[0][2] for c in mid], [0.0, -7.5, -3.0], atol=0.6), str((ext, mid)))
            else:
                check('bank: %s, the stomp volley: soles down its way (thin along Z, tipped %g toward the camera), '
                      'layered along it as the kick' % (name, FX.STOMP_TIP),
                      all(x_[2] < 0.8 * max(x_[0], x_[1]) for x_ in ext) and
                      np.allclose([c[2] - mid[0][2] for c in mid], [0.0, -7.5, -3.0], atol=1.2), str((ext, mid)))
    none = p.find_set('PtcYuyaNone')
    old = e.entries[:FX.OLD_ENTRIES]
    check('bank: every old entry (0x34A0000 - 0x34A0029) on PtcYuyaNone, no model',
          all(x[1] == none + 1 and x[2] == 0 for x in old))
    want = {FX.ID_ON: 'PtcYuyaStandOn', FX.ID_OFF: 'PtcYuyaStandOff', FX.ID_RUSH: 'PtcYuyaStandRush'}
    for g, name in want.items():
        x = e.entries[g & 0xFFFF]
        check('bank: 0x%X -> %s' % (g, name), x[1] == p.find_set(name) + 1 and x[2] == 0)
    x = e.entries[FX.ID_AURA & 0xFFFF]
    check('bank: 0x%X -> the model EffYuyaStandAura (no set)' % FX.ID_AURA,
          x[1] == 0 and x[2] and e.models[x[2] - 1] == 'EffYuyaStandAura', str(x))
    ems = p.sets[none]['emitters']
    check('bank: PtcYuyaNone emits nothing', len(ems) == 1)
    md = os.path.join(d, 'model', 'EffYuyaStandAura')
    check('bank: the aura model\'s files', all(os.path.exists(os.path.join(md, 'model.' + k))
                                              for k in ('nud', 'nut', 'vbn', 'omo', 'mta', 'xmb')))


def bank_full(d, p, e):
    import nud
    import nut
    for g, name in zip(FX.ID_HITS, FX.HIT_SETS):
        x = e.entries[g & 0xFFFF]
        check('bank: 0x%X -> %s, one-shot' % (g, name), x[1] == p.find_set(name) + 1 and x[2] == 0 and x[0] == 0x100,
              str(x))
    models = [(FX.ID_ARM_L, 'EffYuyaArmL', FX.FOOT_EFC_FLAGS), (FX.ID_ARM_R, 'EffYuyaArmR', FX.FOOT_EFC_FLAGS),
              (FX.ID_FOOTFLAME, 'EffYuyaFootFlame', FX.FOOT_EFC_FLAGS),
              (FX.ID_MOVEAURA, 'EffYuyaMoveAura', FX.AURA_EFC_FLAGS)] + \
        [(g, n, FX.FOOT_EFC_FLAGS) for g, (n, _c) in zip((FX.ID_GION_SWING, FX.ID_GION_ATTACK, FX.ID_GION_STANDON),
                                                       FX.GION_MODELS)]
    for g, name, flags in models:
        x = e.entries[g & 0xFFFF]
        md = os.path.join(d, 'model', name)
        check('bank: 0x%X -> the model %s (flags 0x%X), its files' % (g, name, flags),
              x[0] == flags and x[1] == 0 and x[2] and e.models[x[2] - 1] == name and
              all(os.path.exists(os.path.join(md, 'model.' + k)) for k in ('nud', 'nut', 'vbn', 'omo', 'mta', 'xmb')),
              str(x))
    x = e.entries[FX.ID_DRAINMARK & 0xFFFF]
    md = os.path.join(d, 'model', 'EffYuyaDrainMark')
    ok = x[0] == FX.AURA_EFC_FLAGS and x[1] == 0 and x[2] and e.models[x[2] - 1] == 'EffYuyaDrainMark' and \
        all(os.path.exists(os.path.join(md, 'model.' + k)) for k in ('nud', 'nut', 'vbn', 'omo', 'mta', 'xmb'))
    check('bank: 0x%X -> the model EffYuyaDrainMark (flags 0x%X: drawn in front of the fighter), its files' %
          (FX.ID_DRAINMARK, FX.AURA_EFC_FLAGS), ok, str(x))
    if ok:
        ms = nud.read(os.path.join(md, 'model.nud'))
        kinds = sorted(m_.name.rsplit('_', 1)[1].rstrip('0123456789') for m_ in ms)
        disc = [m_ for m_ in ms if m_.name.endswith('_disc')]
        fr = (omo.Omo(open(os.path.join(md, 'model.omo'), 'rb').read()).frames,
              struct.unpack_from('>I', open(os.path.join(md, 'model.mta'), 'rb').read(), 8)[0])
        pos = np.concatenate([q.pos for m_ in ms for q in m_.polygons])
        check('bank: EffYuyaDrainMark: a disc and 3 feet (ASBR\'s drained fighter: three bare feet on his chest), '
              'facing the camera (flat in Z), %d frames (omo, mta: the tick pop)' % FX.MARK_LIFE,
              kinds == ['disc', 'foot', 'foot', 'foot'] and fr == (FX.MARK_LIFE, FX.MARK_LIFE) and
              np.ptp(pos[:, 2]) < 0.3 * min(np.ptp(pos[:, 0]), np.ptp(pos[:, 1])), str((kinds, fr, np.ptp(pos, 0))))
        col = drawn_colours(md, disc)
        check('bank: EffYuyaDrainMark: its disc alpha blended (dst 1) in ASBR\'s footprints01 violet %s' %
              (FX.GLOW_RGB,), {q.materials[0].dst for m_ in disc for q in m_.polygons} == {1} and
              all(near3(c, FX.GLOW_RGB) for c in col), str(col))
    md = os.path.join(d, 'model', 'EffYuyaFootFlame')
    flames = nud.read(os.path.join(md, 'model.nud'))
    col = drawn_colours(md, flames)
    check('bank: EffYuyaFootFlame: alpha blended (dst %d) in ASBR\'s violet %s (1219l: additive drew white)' %
          (FX.FLAME_DST, FX.GLOW_RGB), {q.materials[0].dst for m_ in flames for q in m_.polygons} == {1} and
          col and all(near3(c, FX.GLOW_RGB) for c in col), str(col))
    check('bank: the foot flames one loop (%d frames: renewed every %d by tico.c)' % (FX.FLAME_FRAMES, FX.FLAME_LOOP),
          omo.Omo(open(os.path.join(md, 'model.omo'), 'rb').read()).frames == FX.FLAME_FRAMES)
    for name, _c in FX.GION_MODELS:
        md = os.path.join(d, 'model', name)
        ms = nud.read(os.path.join(md, 'model.nud'))
        culls = {m_.cull for me in ms for q in me.polygons for m_ in q.materials} if hasattr(
            ms[0].polygons[0], 'materials') else None
        raw = open(os.path.join(md, 'model.nud'), 'rb').read()
        fr = omo.Omo(open(os.path.join(md, 'model.omo'), 'rb').read()).frames
        pos = np.concatenate([q.pos for me in ms for q in me.polygons])
        check('bank: %s: a front and a mirrored back mesh, flat (z 0), back faces culled (1029), %d frames, the '
              'texture 0x%X' % (name, FX.GION_LIFE, FX.GION_TEX),
              sorted(me.name[-2:] for me in ms) == ['0b', '0f'] and np.abs(pos[:, 2]).max() < 1e-6 and
              (culls == {1029} if culls is not None else struct.pack('>H', 1029) in raw) and fr == FX.GION_LIFE and
              nut.load(os.path.join(md, 'model.nut'))[1][0].tex_id == FX.GION_TEX,
              str((sorted(me.name for me in ms), fr, culls)))
    for tid, tname in FX.TRAIL_NAMES.items():
        path = os.path.join(d, 'trail', tname + '.nut')
        ok = os.path.exists(path)
        if ok:
            (tex_id, fmt, img), = nut.read_ntp3(open(path, 'rb').read())
            ok = fmt == 2 and img.shape == (128, 128, 4) and img[..., 3].max() > 200
        check('bank: trail/%s.nut (id %d): NTP3 DXT5 128 x 128' % (tname, tid), ok)
    for name in ('PtcYuyaStandOn', 'PtcYuyaStandOff'):
        si = p.find_set(name)
        n = len(p.sets[si]['emitters'])
        em = p.emitter_bytes(si, n - 1)
        sh = p.field(em, 'shader_index')
        check('bank: %s ends in the distortion (Bayonetta\'s refraction shader, the last one: %d of %d), a '
              'one-shot camera-facing mesh, %d frames' % (name, sh, p.shader_count(), FX.DIST_LIFE),
              p.emitter_name(em) == 'distortion' and sh == p.shader_count() - 1 and
              p.field(em, 'ptcl_life') == FX.DIST_LIFE and p.field(em, 'one_time') == 1 and
              p.field(em, 'primitive_index') >= 0, str((p.emitter_name(em), sh, p.field(em, 'ptcl_life'))))
    si = p.find_set('PtcYuyaHitH')
    names = [p.emitter_name(p.emitter_bytes(si, k)) for k in range(len(p.sets[si]['emitters']))]
    rings = [k for k, n in enumerate(names) if n.startswith('ring40_')]
    sizes = [p.texres(p.emitter_bytes(si, k), 0)['size'] for k in rings]
    check('bank (report 2026-12-19): the heavy hit\'s ring (no "yellow dial") %d slices of a %d px thin band, the set '
          '%d emitters (eft\'s most 16)' % (FX.RING_SLICES, FX.RING_TEX, len(names)),
          len(rings) == FX.RING_SLICES and all(list(z) == [FX.RING_TEX, FX.RING_TEX] for z in sizes) and len(names) <= 16,
          str((names, sizes)))
    users = [(si, k) for si in range(len(p.sets)) for k in range(len(p.sets[si]['emitters']))
             if p.field(p.emitter_bytes(si, k), 'shader_index') == p.shader_count() - 1]
    check('bank: the refraction shader only on the two distortion emitters', len(users) == 2, str(users))


def hitfx(d):
    """yuya_fx.py hitfx's output (DIR/body, DIR/weapon/tico: game.bin with effect.bin)"""
    import port_check as PC
    hits = set(FX.ID_HITS)
    for kind, sub in (('body', 'body'), ('tico', os.path.join('weapon', 'tico'))):
        eff = acmd.ACMDFile.load(os.path.join(d, sub, 'effect.bin'))
        imp = [h for h, sc in eff.scripts.items() for c in sc if FX.is_effect(c) and c.params and
               c.params[0] == FX.IMPACT]
        check('hitfx %s: no AttackImpact left (the hit effects replace it)' % kind, not imp, str(imp[:5]))
        line = [h for h, sc in eff.scripts.items() for c in sc if FX.is_effect(c) and c.params and
                c.params[0] == FX.LINE]
        check('hitfx %s: no AttackLine left (Smash\'s swing line; ASBR draws none: report 2026-12-19)' % kind, not line,
              str(line[:5]))
        bad, polls, quake, lone_q, glow = [], 0, 0, [], []
        for h, sc in eff.scripts.items():
            errs = PC.acmd_block_errors(sc)
            if errs:
                bad.append(('%08X' % h, errs[:1]))
            zero = False
            for i, c in enumerate(sc):
                if c.name == 'SET_FLOAT' and c.params == [0.0, FX.VAR_HIT]:
                    zero = True
                if c.name == 'Hit_Check':
                    polls += 1
                    pre = sc[i - 2:i + 2]
                    body = []
                    j = i + 2
                    while j < len(sc) and not (sc[j].name == 'SET_FLOAT' and sc[j].params == [1.0, FX.VAR_HIT]):
                        body.append(sc[j])
                        j += 1
                    gids = [x.params[0] for x in body if x.name == 'Graphic_Effect2']
                    qs = [x for x in body if x.name == 'QUAKE']
                    ok = (zero and pre[0].name == 'Float_Var_Compare' and pre[0].params[0] == FX.VAR_HIT and
                          sc[i + 1].ident == FX.TRUE_ID and j < len(sc) and sc[j].params == [1.0, FX.VAR_HIT] and
                          gids and set(gids) <= hits and
                          (bool(qs) == (0x34A0032 in gids)) and all(q.params == [3] for q in qs))
                    if qs:
                        quake += 1
                    if not ok:
                        bad.append(('%08X' % h, i, gids))
                if c.name == 'QUAKE' and not any(x.name == 'Hit_Check' for x in sc[max(0, i - 8):i]):
                    lone_q.append('%08X' % h)
                if c.name == 'Sword_Glow':
                    glow.append((h, i))
                    rest = sc[i + 1:]
                    if not (c.params[0] in FX.TRAIL_NAMES and any(x.name == 'Terminate_Sword_Glow' for x in rest)):
                        bad.append(('%08X' % h, 'Sword_Glow', c.params[0]))
        check('hitfx %s: every script\'s blocks sound (port_check S41); each poll: VAR_13 zeroed before, VAR_13 == 0 '
              'True{ Hit_Check True{ a hit set (+ ink), QUAKE(3) with the heavy set only, VAR_13 = 1 } }; each '
              'Sword_Glow on ids 53 - 55, ended' % kind, not bad, str(bad[:4]))
        check('hitfx %s: polls written (%d, %d with the shake)' % (kind, polls, quake), polls > 50 and quake > 0)
        check('hitfx %s: no other QUAKE added (a shake only from a hit)' % kind,
              not lone_q or kind == 'tico', str(lone_q[:4]))
        check('hitfx %s: smears drawn (%d Sword_Glow)' % (kind, len(glow)), len(glow) >= 3)
    body = acmd.ACMDFile.load(os.path.join(d, 'body', 'effect.bin'))
    tico = acmd.ACMDFile.load(os.path.join(d, 'weapon', 'tico', 'effect.bin'))
    import mtable
    table = mtable.read(os.path.join(d, 'body', 'motion.mtable'))
    b = body.scripts[table[FX.BULLET_SLOT]]
    # Highway Star's own hit (4hws01_eff_hit01) never emits its splash / ink records (docs/asbr-particle-code.md
    # section 6): yuya_fx.py drop-ink takes PtcYuyaInk* out of his scripts; Yuya's own keep theirs
    ink = lambda f: sum(1 for sc in f.scripts.values() for c in sc if FX.is_effect(c) and c.params and
                        c.params[0] in FX.INK_IDS)
    check('hitfx: Highway Star\'s hits carry no ink (PtcYuyaInk*), Yuya\'s do (%d)' % ink(body),
          ink(tico) == 0 and ink(body) > 0, str(ink(tico)))
    check('hitfx body 0x266 (the dash attack\'s follow-up): its effect script empty (1219l: the motion plays at a rate '
          'and its impacts are drawn by yuya.c yy_dh_impact on each hit that lands)',
          [c.name for c in b] == ['Script_End'] or [c.name for c in b] == [], str([c.name for c in b][:6]))
    for kind, f in (('body', body), ('tico', tico)):
        victim_file(kind, f)
    for n in FX.RUSH_SCRIPTS:
        sc = body.scripts.get(acmd.crc(n), [])
        names = [c.name for c in sc]
        i = names.index('Color_Overlay') if 'Color_Overlay' in names else -1
        ok = i > 0 and sc[i].params == list(FX.RUSH_OVERLAY) and names[i + 1] == 'Change_Overlay' and \
            sc[i + 1].params == [FX.RUSH_FADE] + list(FX.RUSH_OVERLAY[:3]) + [0.0] and 'Terminate_Overlays' in names
        ge = [c for c in sc if c.name == 'Graphic_Effect2' and c.params[0] == FX.ID_RUSH]
        ok = ok and ge and all(abs(c.params[3] - 12.0) < 2.0 for c in ge)
        check('hitfx %s: the Rush flash at spine1, his body greyed then faded back over %g frames, the overlay ended'
              % (n, FX.RUSH_FADE), bool(ok), str([(c.params[2:5]) for c in ge]))
    for g, what in ((FX.ID_GION_SWING, 'swing'), (FX.ID_GION_ATTACK, 'attack')):
        n = sum(1 for f in (body, tico) for sc in f.scripts.values() for c in sc if c.name == 'Graphic_Effect2' and
                c.params[0] == g)
        check('hitfx: the %s onomatopoeia drawn (%d calls, turned Y 90 to the camera)' % (what, n), n >= 1 and all(
            c.params[6] == 90.0 for f in (body, tico) for sc in f.scripts.values() for c in sc
            if c.name == 'Graphic_Effect2' and c.params[0] == g))
    # 1219p: Terminate 0 places on the world axes (X along the facing, Y up, Z the depth: README 1219o "Cause"): the
    # onomatopoeia and the Rush flash on bone 0 have their forward offset in X, none in Z
    place = [c for f in (body, tico) for sc in f.scripts.values() for c in sc if c.name == 'Graphic_Effect2' and
             c.params[0] in (FX.ID_RUSH, FX.ID_GION_SWING, FX.ID_GION_ATTACK, FX.ID_GION_STANDON) and
             int(c.params[1]) == 0 and int(c.params[15]) == 0]
    check('hitfx: the onomatopoeia / Rush flash calls on bone 0, Terminate 0 (%d): the forward offset in X, Z 0 (1219p: '
          'it was in Z, the depth)' % len(place), place and all(float(c.params[4]) == 0 for c in place) and
          any(float(c.params[2]) != 0 for c in place), str([c.params[2:5] for c in place if float(c.params[4])][:4]))
    arms = [(c.params[0], c.params[1]) for sc in tico.scripts.values() for c in sc if c.name == 'Graphic_Effect2' and
            c.params[0] in (FX.ID_ARM_L, FX.ID_ARM_R)]
    check('hitfx tico: the side special\'s fist after-images on his hands (LHandN 0x7DB / RHandN 0x7DD: 0x7D0 + jtb '
          'entry, 0x7DC / 0x7DE up to 1219e), one of each every 2 frames 16 - 38',
          len(arms) % (2 * len(FX.ARM_FRAMES)) == 0 and arms and
          set(arms) == {(FX.ID_ARM_L, 0x7DB), (FX.ID_ARM_R, 0x7DD)}, str((len(arms), set(arms))))
    # every joint his effects name in the game's numbering: 0 or 0x7D0 + one of his 14 jtb entries (the exe's weapon
    # converter 0x030B63A0 reads past the table on 2014: up to 1219e 51 effects were there, the rest one bone down)
    import hitbox_plane as HP
    js = HP.command_joints(tico)
    past = sorted({(c.name, n, j) for _h, _t, c, n, j, _o in js if j and not 2000 <= j <= 2013})
    check('hitfx tico: every effect joint 0 or 2000 - 2013 (%d named)' % len(js), not past, str(past[:8]))


def scripts(d):
    left, tico_ids = [], set()
    for sub in ('body', os.path.join('weapon', 'tico')):
        f = acmd.ACMDFile.load(os.path.join(d, sub, 'effect.bin'))
        for h, sc in f.scripts.items():
            for c in sc:
                if FX.own_old(c):
                    left.append((sub, '%08X' % h, hex(c.params[0])))
                if 'tico' in sub and FX.is_effect(c):
                    tico_ids.add(c.params[0])
            check_end = sc and sc[-1].ident == acmd.END
            if not check_end:
                left.append((sub, '%08X' % h, 'no Script_End'))
    check('scripts: no Rosalina / Luma bank effect left (0x34A0000 - 0x34A0029), every script ends', not left,
          str(left[:5]))
    check('scripts: Highway Star\'s effects only AttackLine / AttackImpact (and the footprints)',
          tico_ids <= {FX.LINE, FX.IMPACT, FX.ID_FOOTMARK, FX.ID_FOOTSOLE}, str(sorted(hex(i) for i in tico_ids)))
    eff = acmd.ACMDFile.load(os.path.join(d, 'weapon', 'tico', 'effect.bin'))
    game = acmd.ACMDFile.load(os.path.join(d, 'weapon', 'tico', 'game.bin'))
    carriers = {acmd.crc(n) for n in FX.FOOT_AIM}
    if not FX.is_footprints(game.scripts.get(acmd.crc('attackairb'), [])):
        check('scripts: no footprints anywhere (not built)', not tico_ids & {FX.ID_FOOTMARK, FX.ID_FOOTSOLE})
        return
    stray = [hex(h) for h, sc in eff.scripts.items() if
             any(FX.is_effect(c) and c.params[0] in (FX.ID_FOOTMARK, FX.ID_FOOTSOLE) for c in sc)]
    check('scripts: no footprint print in any script (report 2026-12-18: tico.c draws them, yy_pm_*)', not stray,
          str(stray))
    for n, aim in FX.FOOT_AIM.items():
        tl = FX.timeline(eff.scripts[acmd.crc(n)])
        win = [f for f, _h in FX.hit_windows(game.scripts[acmd.crc(n)])]
        imp = sorted({f for f, c in tl if c.params[0] == FX.IMPACT})
        ids = {c.params[0] for _f, c in tl}
        prints = sorted({f for f, c in tl if c.params[0] in (FX.ID_FOOTMARK, FX.ID_FOOTSOLE)})
        ok = imp == win and FX.LINE not in ids and not prints and (len(win) == 5 or aim != 'stomp')
        check('scripts: %s: an impact each hit window (%s), no print (report 2026-12-18: tico.c draws and moves them), '
              'no AttackLine' % (n, ' '.join('%g' % w for w in win)), ok, str((imp, prints)))


def msc(path):
    import yuya_msc_test as T
    cpath = os.path.join(os.path.dirname(HERE), 'fighters', 'yuya', 'weapons', 'tico.c')
    L = T.Luma(path, cpath)
    L.run('func_43')

    def fx():                                       # the effect calls but the reads (0x30 the handle, 0x1A is_exist)
        return [c[1] for c in L.calls if c[0] == 0x1C and c[1][0] not in (0x1A, 0x30) and
                not (c[1][0] == 0x2723 and c[1][1] in T.TWINKLE)]   # and yy_twinkle_off's kills (yuya_msc_test TW)
    L.slot(2, x=30.0, y=10.0, on=1.0, claim=1.0)
    L.frame()
    f = fx()
    on = [a for a in f if a[0] == 0x3]
    check('MSC Stand on: shown, the on flash (0x34A002A) at his place, 12.76 up (spine1), then the STAND ON letters '
          '(0x34A003D) 5.8 ahead, size 1.6',
          L.vis == 1 and len(on) == 2 and on[0][1] == FX.ID_ON and on[1][1] == FX.ID_GION_STANDON and
          abs(T.i2f(on[0][2]) - L.pos[0]) < 1e-4 and abs(T.i2f(on[0][3]) - (L.pos[1] + 12.76)) < 1e-4 and
          abs(T.i2f(on[1][2]) - (L.pos[0] + 5.8 * L.lr)) < 1e-4 and abs(T.i2f(on[1][8]) - 1.6) < 1e-6,
          str([hex(a[1]) for a in on]))
    check('MSC Stand on: the aura (0x34A002D) killed (1, 1) then made on RotN (2001: 0x7D0 + his jtb entry 1; 2002 is '
          'HipN, the first build\'s: upside down)',
          [a[:2] for a in f if a[1] == FX.ID_AURA] == [(0x2723, FX.ID_AURA), (0x2712, FX.ID_AURA)] and
          [a for a in f if a[0] == 0x2712][0][2] == 2001)
    h = L.fx_last
    check('MSC Stand on: the aura\'s handle kept (EffectModule 0x30 after its request)',
          L.G('yy_fx_h') == h and L.fx.get(h) == FX.ID_AURA, '%s %s' % (L.G('yy_fx_h'), L.fx))
    L.frame()
    check('MSC held on: nothing new; the aura asked alive by its handle (EffectModule 0x1A)',
          fx() == [] and L.count(0x1C, (0x1A, h)) == 1)
    n = 0
    for _ in range(398):
        L.frame()
        n += len(fx())
    L.frame()
    check('MSC the aura renewed 400 frames after it was made (its model\'s 401 frames), nothing before',
          n == 0 and [a[0] for a in fx()] == [0x2723, 0x2712])
    L.clear_effects()                               # every effect killed (the game's clear-all: Training's Reset)
    L.frame()
    check('MSC the aura gone while shown (the clear-all): made again the next frame, no flash',
          [(a[0], a[1]) for a in fx()] == [(0x2723, FX.ID_AURA), (0x2712, FX.ID_AURA)] and L.vis == 1)
    L.slot(2, x=30.0, y=10.0, on=1.0, hide=1.0, claim=2.0)
    L.frame()
    f = fx()
    check('MSC hidden (a hit): the off flash (0x34A002B, world-placed) and the aura killed at once',
          L.vis == 0 and [(a[0], a[1]) for a in f] == [(0x3, FX.ID_OFF), (0x2723, FX.ID_AURA)] and f[1][2:4] == (1, 1))
    L.frame()
    check('MSC held hidden: nothing new', fx() == [])
    L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0)
    L.frame()
    check('MSC shown again: the on flash, the letters and the aura', [(a[0], a[1]) for a in fx()] ==
          [(0x3, FX.ID_ON), (0x3, FX.ID_GION_STANDON), (0x2723, FX.ID_AURA), (0x2712, FX.ID_AURA)])
    L.slot(2, x=30.0, y=10.0, on=0.0, claim=2.0)
    L.frame()
    check('MSC Stand off: the off flash, the aura killed', [(a[0], a[1]) for a in fx()] ==
          [(0x3, FX.ID_OFF), (0x2723, FX.ID_AURA)])
    msc_moves(L, fx)
    src = open(cpath).read()
    code = '\n'.join(l.split('//')[0] for l in src.splitlines())
    check('MSC tico.c: no EffectModule call on 0x327xxxx (Luma\'s KO effect, its attack effect: gone)',
          'EffectModule(0x3, 0x327' not in code and 'EffectModule(0xb, 0x327' not in code)


def msc_moves(L, fx):
    """the foot flames / the move aura (tico.c yy_fx_moves): Highway Star's motion is read the frame after it is set"""
    import yuya_msc_test as T
    FF, MA = FX.ID_FOOTFLAME, FX.ID_MOVEAURA

    def ops():
        return [(a[0], a[1]) for a in fx()]
    made = [(0x2723, FF), (0x26, 0), (0x1C, 1), (0x2712, FF)]
    L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0)
    L.frame()
    seen = []
    for i in range(3):
        L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0, motion=0x266, frame=float(i + 1))
        L.frame()
        seen.append(ops())
    check('MSC HsAttackDashHit (his motion 149): the foot flames made on TransN (2000) in the effect-sync-free mode, '
          'nothing more the next frame', [x for x in seen if x] == [made] and
          [a for a in fx() if a[0] == 0x2712] == [] and L.G('yy_ff_t') > 0, str(seen))
    n = 0
    for i in range(FX.FLAME_LOOP - 2):
        L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0, motion=0x266, frame=float(i + 4))
        L.frame()
        n += len(fx())
    L.frame()
    check('MSC the foot flames made again every %d frames (one loop of the model), nothing between' % FX.FLAME_LOOP,
          n == 0 and ops() == made, str((n, ops())))
    L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0, motion=0x0)
    L.frame()
    L.frame()
    check('MSC out of it: the flames killed, the effect sync back on (EffectModule 0x26, 1)',
          ops() == [(0x2723, FF), (0x26, 1)] and L.G('yy_ff_t') == 0, str(ops()))
    for i in range(2):
        L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0, motion=0x265, frame=float(i + 1))
        L.frame()
    got = fx()
    check('MSC HsSpecialNHit (his motion 148): the move aura on LLegJ / RLegJ (0x7D3 / 0x7D5), the left\'s handle kept',
          [(a[0], a[1], a[2] if a[0] == 0x2717 else None) for a in got] ==
          [(0x2723, MA, None), (0x2717, MA, 0x7D3), (0x2717, MA, 0x7D5)] and L.fx.get(L.G('yy_ma_h')) == MA,
          str([(hex(a[0]), hex(a[1])) for a in got]))
    L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0, motion=0x265, frame=3.0)
    L.frame()
    check('MSC the move aura held: asked alive by its handle, nothing new', ops() == [] and
          L.count(0x1C, (0x1A, L.G('yy_ma_h'))) == 1)
    L.clear_effects()
    L.frame()
    check('MSC the move aura gone (the clear-all): made again',
          [x[0] for x in ops() if x[1] == MA] == [0x2723, 0x2717, 0x2717], str(ops()))
    L.slot(2, x=30.0, y=10.0, on=1.0, hide=1.0, claim=2.0, motion=0x265, frame=4.0)
    L.frame()
    check('MSC hidden (a hit) in it: the move aura killed first, then the off flash',
          ops()[:2] == [(0x2723, MA), (0x3, FX.ID_OFF)] and L.G('yy_ma_t') == 0, str(ops()))
    L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0)
    L.frame()
    L.frame()
    L.floats[T.KIND + 8 * (2 + 3) + 3] = float(0x78)
    L.frame()
    check('MSC Yuya\'s forward throw (his motion 0x78) with the Stand shown: the move aura', [x[0] for x in ops()] ==
          [0x2723, 0x2717, 0x2717], str(ops()))
    L.floats[T.KIND + 8 * (2 + 3) + 3] = 0.0
    L.frame()
    check('MSC out of the throw: the move aura killed', ops() == [(0x2723, MA)] and L.G('yy_ma_t') == 0, str(ops()))
    L.slot(2, x=30.0, y=10.0, on=0.0, claim=2.0)
    L.frame()
    seen = []
    for i in range(3):
        L.slot(2, x=30.0, y=10.0, on=0.0, claim=2.0, mode=12.0)
        L.frame()
        seen.append(ops())
    check('MSC Stand off, the side / down special\'s runner (Yuya\'s mode 12), hidden: the foot flames once',
          seen == [made, [], []] and L.vis == 0, str(seen))
    L.slot(2, x=30.0, y=10.0, on=0.0, claim=2.0, mode=0.0)
    L.frame()
    check('MSC the runner over: the flames killed, the sync back', ops() == [(0x2723, FF), (0x26, 1)], str(ops()))
    L.slot(2, x=30.0, y=10.0, on=0.0, claim=2.0, mode=12.0)
    L.frame()
    L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0, mode=12.0)
    L.frame()
    got = ops()
    on = got.index((0x3, FX.ID_ON)) if (0x3, FX.ID_ON) in got else -1
    check('MSC shown (Stand on) with the flames up: they are killed (the sync back) before the on flash',
          on > 1 and got[on - 2:on] == [(0x2723, FF), (0x26, 1)] and L.G('yy_ff_t') == 0, str(got))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--bank')
    ap.add_argument('--scripts')
    ap.add_argument('--msc')
    ap.add_argument('--hitfx')
    a = ap.parse_args()
    pure()
    hitfx_pure()
    feet_turn()
    feet_pure()
    if a.bank:
        bank(a.bank)
    if a.scripts:
        scripts(a.scripts)
    if a.hitfx:
        hitfx(a.hitfx)
    if a.msc:
        msc(a.msc)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
