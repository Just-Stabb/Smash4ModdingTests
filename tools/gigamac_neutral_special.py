#!/usr/bin/env python3
"""GigaMac v18: his neutral special's scripts for the Flash Fist (fighters/gigamac/README.md "GigaMac v18"; Jiren's in
DBFZ). The move itself (no charge, the punch on its own on move frame 24, the line, the pull, the body boxes) is his
MSC's (fighters/gigamac/gigamac.c gm_ns_*); this writes what the scripts must do around it:

  python3 tools/gigamac_neutral_special.py ACMD_DIR OUT_DIR [--game-base GAME.bin]

  ACMD_DIR: his animcmd/body folder as installed (GigaMac v14's game / effect / sound / expression .bin) with
            motion.mtable (his v3 one)
  OUT_DIR:  game.bin and effect.bin (sound.bin / expression.bin are not changed: not written)
  GAME.bin: (v24) the game.bin to start from instead of ACMD_DIR's: the user's hand-edited one keeps their hitbox stats
            (tools/gigamac_acmd_base.py); each output is checked to differ from its base only in the scripts written

- game 0x239 specialndash / 0x24D specialairndash (the punch, status 0x15B): empty. Little Mac's hitboxes (28 % / 24 % /
  18 % and the air's 20 % / 14 % on RArmJ) are gone (the MSC makes every box), and so are their Set_Frame_Duration(1)
  (FT_MOTION_RATE): the second one, on motion frame 18, would put the recovery's rate (the MSC's 1.4838) back to 1.
- effect: blue (LAST_EFFECT_SET_COLOR is 0-255 and multiplies each emitter's own colours, docs/native-notes.md; values
  over 255 brighten an additive core to white with blue edges). Little Mac's own effects whose emitters are white or
  cyan (so the set colour makes them blue; PtcLittlemacStraight's flare_add1 starts yellow and ends blue: it goes from
  dark olive to blue):
    0x22D / 0x241 (the startup): PtcLittlemacStraightHold (0x3290002, the charge's gather on the fist, RHandN) in
    HOLD_BLUE; the ground's dash smoke as before (uncoloured: dust).
    0x239 / 0x24D (the punch; ACMD frame 4 = motion frame 3 = move frame 24, the line's first frame):
      - PtcLittlemacStraight (0x3290000, the fist's flash and impact rings) at the fist in FIST_BLUE;
      - the windy shockwave along the fist: common PtcCommonHitNormalShockWave (0x1000001, the hit shock ring and its
        model) turned to face along the punch (XRot 90) and common PtcCommonMagicpotWind (0x10000B0, the Magic Pot's
        gust) ahead of the fist, both in WIND_BLUE. v20 (the user: "point the shockwave towards Giga Mac to form an
        impact cone around the arm and fist, and make it white"): the shockwave's model (EffCommonHitNormalShockWave:
        its impact meshes widen along their +Z from the origin, 11 -> 44 units across by Z 52, its wind crescent
        travels +Z; XRot 90 had pointed it down) turned back toward him (YRot 180), its apex SHOCK_Z_G / SHOCK_Z_A
        just ahead of the fist at the fist's height SHOCK_Y, size SHOCK_SIZE (the cone back past the elbow, about
        +-12 across there), in SHOCK_WHITE (3 x: its materials' own yellow / violet gains clamp to white); the gust
        unchanged;
      - the line: PtcLittlemacStraightLine (0x3290001: a stretched line particle 6 x 20 x the call's size, life 5,
        along Z) LINE_N times along the hitbox's line (LINE_Z0 to past 1100 units, every LINE_STEP) at size LINE_SIZE,
        in LINE_BLUE; ended (Terminate_Graphic_Effect) on ACMD frame 8 (move frame 28, the line's last frame
        27); its particles fade over their 5 frames. v19: it grows with the hitbox (half its length on move frame 24,
        all of it from 25): the LINE_HALF nearest particles on ACMD frame 4 (Z 40 - 530, to 570 with half a
        particle: half of the effect's 1130, the hitbox's half reaching 515), the far ones on ACMD frame 5 (move
        frame 25); the MSC's flash redraws only the part out (gigamac.c gm_ns_fx);
      - the arm's outline (the user's v18 addition), with the line (ACMD frames 4 - 8: move frames 24 - 27, then its
        particles' 5-frame fade): the line's own particle (0x3290001, LINE_BLUE) along his punching arm, one on
        RShoulderJ (0x15) and one on RArmJ (0x16) (each bone's +X points at the next joint: the particle's Z turned
        onto it, YRot 90, centred half the bone's length out: 7.0 / 5.6 model units), and PtcLittlemacStraightHold's
        glow on the fist (RHandN 0x17) in LINE_BLUE. Smash 4's colour overlay is the whole model's, so the arm alone
        takes effects on its bones. On a connection the MSC draws them again white / blue (gigamac.c gm_ns_fx: the
        same places, ARM below);
      - v21 (the user: "add a straight blue line in the middle of the neutral special effect"): a straight beam down
        the line's axis, common PtcCommonDragoonAttack (0x1000070: the Dragoon's beam, one ptype-3 stripe 40 x 400 x
        the call's size along its Z, its texture a thin bright centre line in a streaky glow, emitted every 4 frames
        for 111; its second emitter, a flash, starts on its frame 57: never reached), BEAM_N copies at size BEAM_SIZE
        (each 240 long, 24 across) every BEAM_STEP along Z from BEAM_Z0 (the fist to past 1100, overlapping so the
        centre line runs on), at the line's height, in BEAM_BLUE (a brighter core blue than LINE_BLUE). It grows and
        ends with the line: the near half on ACMD frame 4 (move frame 24, to Z 594 against the hitbox's half 515), the
        far half on ACMD 5, Terminate_Graphic_Effect on ACMD 8 (move frame 28; its particles' 15-frame fade). The
        MSC's flash redraws it with the line (gigamac.c gm_ns_fx: white / BEAM_BLUE, only the near half while the line
        is half out) and fades it when its redraws are over (gm_ns_beam_end: it would otherwise emit for 111 frames);
      - v22 (the user: "add a blue slash effect at the center of the line effect that travels with the line"): a slash
        down the line's centre, common PtcCommonAttackLineB (0x1000092: the thrust's speed slash, its 4 ptype-3
        stripes a sharp white-cored streak that tapers back from a pointed head at +Z, 30 x its size long (-14 ..
        +16) and about 5.5 x across once out, 8 x long on its first frame: it shoots out from its centre, 0.4 -> 1.5
        of its length in a frame; its flare1 a glint at the head; emitted once, living 6 frames, fading over the
        last 2), SLASH_N pieces, unturned (the vanilla jabs' own orientation: along +Z, head forward), on bone 0 at
        the line's height, in SLASH_BLUE: SLASH_NEAR (sizes 2, 3, 4 from the fist: the slash starts thin at the fist,
        Z 10, its first head at 70, and widens), then size SLASH_SIZE every SLASH_STEP from SLASH_Z0 (to 1055),
        each piece's tail over the last one's head. It travels out with the line: the near SLASH_HALF on ACMD frame 4
        (move frame 24: their heads to Z 535 against the hitbox's half 515 and the line's 570), the far ones on ACMD
        5 (move frame 25: the head to 1075 on 25, 1135 on 26, past the hitbox's 1016); each piece stretches forward
        the frame after it appears, so the slash's head runs on ahead; their 6-frame life ends them by move frame
        30 / 31, with the line's particles' fade (a Terminate on ACMD 8 with the line's too). The MSC's flash redraws it with the line (gigamac.c gm_ns_fx: white / SLASH_BLUE, the near half while
        the line is half out);
      - the ground's dash smoke / landing dust (0x1000009 / 0x100008C) as before.
  Heights: the line's (gigamac.c gm_ns_y(): 9.2 on the ground, 5.5 in the air, on bone 0).
- v19: game 0x68 attackairn (his neutral air, README "GigaMac v19"): v14's script with ENABLE_CANCEL() (vanilla
  0x606717F5: CancelModule's window open, the status's loop then takes any air action) right after the hitboxes are
  removed (ACMD frame 3, the frame after the active one, as the user's modded Little Mac's nair has it). Its angles are
  already Little Mac's (the user's modded attackairn: id 0 366, ids 1 / 2 80; Giga Mac's id 3 80): unchanged. The
  MSC speeds up repeated nairs (gigamac.c gm_nr_*).
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
from gigamac_side_special import cmd  # noqa: E402

START_G, START_A, PUNCH_G, PUNCH_A = 0x22D, 0x241, 0x239, 0x24D
NAIR = 0x68                      # attackairn's motion slot (v19)
STRAIGHT, LINE, HOLD = 0x3290000, 0x3290001, 0x3290002
SHOCK, WIND, SMOKE, DUST = 0x1000001, 0x10000B0, 0x1000009, 0x100008C
HOLD_BLUE = (60, 140, 330)       # 0-255, over 255 brightens
FIST_BLUE = (50, 130, 360)
WIND_BLUE = (90, 170, 330)
LINE_BLUE = (40, 120, 380)
Y_G, Y_A = 9.2, 5.5              # gigamac.c gm_ns_y()
FIST_Z = 24.0                    # the vanilla flash's place (bone 0, Z 24: the fist at SpecialNDash frame 4)
LINE_Z0, LINE_STEP, LINE_N, LINE_SIZE = 40.0, 70.0, 16, 2.0   # 40 - 1090 (+ half a particle: 80 long at size 2)
LINE_LAST_FRAME = 8              # ACMD frame of the Terminate (move frame 28)
LINE_HALF = 8                    # v19: the particles out on the hitbox's half-length frame (ACMD 4); the rest on ACMD 5
# v20: the shockwave (0x1000001) turned back toward him (YRot 180: its +Z, the way its cone opens and its wave travels,
# along -punch), its apex just ahead of the fist, at the fist's height (bone 0; the fist's centre, RHaveN, is at Y 9.8
# / Z 22.5 on the ground and 25.2 in the air on the release frame, 7.8 the next), white
SHOCK_Y = 9.2
SHOCK_Z_G, SHOCK_Z_A = 25.0, 27.5
SHOCK_SIZE = 0.25
SHOCK_WHITE = (765, 765, 765)    # 3 x: its model's materials tint it (NU_effColorGain, model.mta: yellow 1.58 / 1.4 / 0.59
                                 # on one mesh, violet 1.09 / 0.82 / 1.6 on the other); every channel past 1: white
# the arm's outline: (effect, bone, X along the bone, YRot, size); gigamac.c gm_ns_fx() draws the same
# v21: the beam down the line's middle (gigamac.c gm_ns_fx() draws the same)
BEAM = 0x1000070                 # common PtcCommonDragoonAttack
BEAM_Z0, BEAM_STEP, BEAM_N, BEAM_SIZE = 144.0, 130.0, 8, 0.6     # centres 144 - 1054: Z 24 (the fist) - 1174
BEAM_HALF = 4                    # out on ACMD 4 (the line's half-length frame); the rest on ACMD 5
BEAM_BLUE = (70, 150, 480)
# v22: the slash down the line's centre (gigamac.c gm_ns_fx() draws the same)
SLASH = 0x1000092                # common PtcCommonAttackLineB
SLASH_NEAR = ((38.0, 2.0), (85.0, 3.0), (155.0, 4.0))   # (centre Z, size): the first three, growing from the fist
SLASH_Z0, SLASH_STEP, SLASH_N, SLASH_SIZE = 245.0, 90.0, 13, 5.0  # then size 5 every 90 from 245: to 1055
SLASH_HALF = 7                   # out on ACMD 4 (the line's half-length frame); the rest on ACMD 5
SLASH_BLUE = (90, 170, 560)
ARM = ((LINE, 0x15, 3.5, 90.0, 0.25), (LINE, 0x16, 2.8, 90.0, 0.22), (HOLD, 0x17, 2.0, 0.0, 0.8))
FLASH_WHITE = (280, 280, 340)    # gm_ns_fx's white (the line particle's second colour is pale yellow: a little blue)


def color(rgb):
    return 'LAST_EFFECT_SET_COLOR(Red=%g, Green=%g, Blue=%g)' % rgb


def eg(graphic, bone, x, y, z, size, xrot=0, yrot=0, zrot=0, terminate=1):
    return ('External_Graphic(Graphic=0x%X, Bone=0x%X, X=%g, Y=%g, Z=%g, XRot=%g, YRot=%g, ZRot=%g, Size=%g, '
            'Terminate=%d)' % (graphic, bone, x, y, z, xrot, yrot, zrot, size, terminate))


def ge3(graphic, x, z, size, rx=0, rz=0):
    return ('Graphic_Effect3(Graphic=0x%X, Bone=0, X=%g, Y=0, Z=%g, XRot=0, YRot=0, ZRot=0, Size=%g, RandomX=%g, '
            'RandomY=0, RandomZ=%g, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)' % (graphic, x, z, size, rx, rz))


def line_z():
    return [LINE_Z0 + LINE_STEP * i for i in range(LINE_N)]


def beam_z():
    return [BEAM_Z0 + BEAM_STEP * i for i in range(BEAM_N)]


def slash_zs():
    """v22: the slash's pieces, (centre Z, size) from the fist out"""
    return list(SLASH_NEAR) + [(SLASH_Z0 + SLASH_STEP * i, SLASH_SIZE) for i in range(SLASH_N - len(SLASH_NEAR))]


def punch(y, ground):
    out = []
    if ground:
        out += ['FRAME(Frames=2)', ge3(SMOKE, -5, 0, 1.6)]
    out += ['FRAME(Frames=4)',
            eg(STRAIGHT, 0, 3, y + 0.3, FIST_Z, 1.7), color(FIST_BLUE),
            eg(SHOCK, 0, 0, SHOCK_Y, SHOCK_Z_G if ground else SHOCK_Z_A, SHOCK_SIZE, yrot=180), color(SHOCK_WHITE),
            eg(WIND, 0, 0, y, FIST_Z + 10, 1.2), color(WIND_BLUE)]
    for z in line_z()[:LINE_HALF]:
        out += [eg(LINE, 0, 0, y, z, LINE_SIZE), color(LINE_BLUE)]
    for z in beam_z()[:BEAM_HALF]:
        out += [eg(BEAM, 0, 0, y, z, BEAM_SIZE), color(BEAM_BLUE)]
    for z, size in slash_zs()[:SLASH_HALF]:
        out += [eg(SLASH, 0, 0, y, z, size), color(SLASH_BLUE)]
    for gfx, bone, x, yrot, size in ARM:
        out += [eg(gfx, bone, x, 0, 0, size, yrot=yrot), color(LINE_BLUE)]
    out += ['FRAME(Frames=5)']             # v19: the far half with the hitbox's full length (move frame 25)
    for z in line_z()[LINE_HALF:]:
        out += [eg(LINE, 0, 0, y, z, LINE_SIZE), color(LINE_BLUE)]
    for z in beam_z()[BEAM_HALF:]:
        out += [eg(BEAM, 0, 0, y, z, BEAM_SIZE), color(BEAM_BLUE)]
    for z, size in slash_zs()[SLASH_HALF:]:
        out += [eg(SLASH, 0, 0, y, z, size), color(SLASH_BLUE)]
    out += ['FRAME(Frames=%d)' % LINE_LAST_FRAME,
            'Terminate_Graphic_Effect(Graphic=0x%X, KillParticles=0, KillImmediately=0)' % LINE,
            'Terminate_Graphic_Effect(Graphic=0x%X, KillParticles=0, KillImmediately=0)' % BEAM,
            'Terminate_Graphic_Effect(Graphic=0x%X, KillParticles=0, KillImmediately=0)' % SLASH,
            'Terminate_Graphic_Effect(Graphic=0x%X, KillParticles=0, KillImmediately=0)' % HOLD]
    if ground:
        out += ['FRAME(Frames=10)', ge3(DUST, 0, 7, 1.2)]
    out += ['FRAME(Frames=13)',
            'Terminate_Graphic_Effect(Graphic=0x%X, KillParticles=0, KillImmediately=0)' % STRAIGHT,
            'Terminate_Graphic_Effect(Graphic=0x%X, KillParticles=0, KillImmediately=0)' % WIND]
    return out


def startup(ground):
    out = [eg(HOLD, 0x17, 0, 0, 0, 1.6), color(HOLD_BLUE)]
    if ground:
        out += ['FRAME(Frames=2)',
                'Set_Loop(Iterations=2)', ge3(SMOKE, -12, 0, 0.9, 2, 4), 'WAIT(Frames=12)', 'Goto(Offset=0xFFFFFFED)']
    return out


def nair():
    """v19: v14's attackairn (game) with ENABLE_CANCEL() after its hitboxes go (ACMD frame 3)"""
    hb = ('Hitbox(ID=%d, Part=0, Bone=0x%X, Damage=4, Angle=%d, KBG=100, FKB=%d, BKB=%d, Size=%g, X=%g, Y=0, Z=%g, '
          'Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=0, ShieldDamage=0, SFXLevel=1, SFXType=1, Ground/Air=3, '
          'Direct/Indirect=1, Type=4)')
    return ['Set_Frame_Duration(Speed=1.25)', 'FRAME(Frames=1)', 'ON_FLAG(Variable=0x2100000D)', 'FRAME(Frames=2)',
            hb % (0, 0x18, 366, 9, 0, 6, 0, 0), hb % (1, 0x10, 80, 0, 5, 5.5, 2, 0), hb % (2, 0xF, 80, 0, 5, 5.5, 2, 0),
            hb % (3, 3, 80, 0, 5, 5.5, 1, -1), 'WAIT(Frames=1)', 'Remove_All_Hitboxes()', 'Set_Frame_Duration(Speed=1)',
            'ENABLE_CANCEL()', 'FRAME(Frames=25)', 'OFF_FLAG(Variable=0x2100000D)']


def scripts():
    return {('game', PUNCH_G): [], ('game', PUNCH_A): [], ('game', NAIR): nair(),
            ('effect', START_G): startup(True), ('effect', START_A): startup(False),
            ('effect', PUNCH_G): punch(Y_G, True), ('effect', PUNCH_A): punch(Y_A, False)}


def build(acmd_dir, out_dir, game_base=None):
    import gigamac_acmd_base as AB
    d = open(os.path.join(acmd_dir, 'motion.mtable'), 'rb').read()
    mt = struct.unpack('>%dI' % (len(d) // 4), d)
    gm = {k: acmd.ACMDFile.load(AB.path(acmd_dir, k, game_base)) for k in ('game', 'effect')}
    for (kind, slot), lines in scripts().items():
        assert mt[slot] in gm[kind].scripts or kind == 'game', (kind, hex(slot))
        gm[kind].scripts[mt[slot]] = [cmd(t) for t in lines] + [acmd.Command(acmd.END)]
    os.makedirs(out_dir, exist_ok=True)
    for k, f in gm.items():
        f.save(os.path.join(out_dir, k + '.bin'))
        AB.check_only(AB.path(acmd_dir, k, game_base), os.path.join(out_dir, k + '.bin'),
                      {mt[sl] for kk, sl in scripts() if kk == k}, 'gigamac_neutral_special')
    return gm, mt


def main():
    import gigamac_acmd_base as AB
    args = sys.argv[1:]
    game_base = AB.pop_option(args, '--game-base')
    if len(args) != 2:
        sys.exit(__doc__)
    gm, mt = build(args[0], args[1], game_base)
    for (kind, slot) in sorted(scripts()):
        print('== %s 0x%X' % (kind, slot))
        print(acmd.fmt_script(gm[kind].script(mt[slot])))


if __name__ == '__main__':
    main()
