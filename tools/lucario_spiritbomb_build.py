#!/usr/bin/env python3
"""Spirit Bomb (Lucario's neutral special) and Super Spirit Bomb (Mega Lucario's): the package's files.

  python3 -I tools/lucario_spiritbomb_build.py LUCARIO_DIR LUCARIOM_DIR ANIM_DIR FX_DIR OUT_DIR

LUCARIO_DIR / LUCARIOM_DIR: fighter/lucario and fighter/lucariom as installed (Lucario Aura v1.2). ANIM_DIR: the
retargets (tools/lucario_spiritbomb_anim.py build: ANIM_DIR/luc/*.pac, ANIM_DIR/lucm/*.pac). FX_DIR:
tools/lucario_spiritbomb_fx.py's OUT_DIR (effect/lucario + spiritbomb_fx.json). Writes OUT_DIR/fighter/lucario and
OUT_DIR/fighter/lucariom with only the files that change:
  script/msc/lucario.mscsb, lucariom.mscsb (fighters/lucario/lucario.c, fighters/lucariom/lucariom.c);
  script/msc/auraball/auraball.mscsb (fighters/lucario[m]/weapons/auraball.c);
  script/animcmd/weapon/auraball/{game,effect,sound}.bin: the charge scripts (motions 4 and 5, 0x556BA434 /
    0x2DCF555F: v1.2, the phases play them in turn) each as vanilla while VAR_0 is 0 (anything but Lucario / Mega
    Lucario's own neutral special: Kirby's copy), the moves' blocks by VAR_0 (each block ends every other look and
    Aura Sphere's own, then makes its own);
  script/animcmd/body/{game,effect,sound}.bin: Lucario's SpecialNStart / NHold / NShoot (the release at SB_RELEASE;
    the aura round his middle, BODY_Y), Mega Lucario's SpecialNStart (v1.2: no GENERATE_ARTICLE: his MSC makes the
    bomb at SSB_GEN by its own count; the effect / sound at their frames);
  motion/body/*.pac (the retargets); effect/lucario (Lucario's only: Mega Lucario draws from his bank).
The sound scripts play XV2's own SEs by the IDs tools/lucario_spiritbomb_sound.py puts them in (its banks:
fighter/lucario[m]/sound/snd_se_Lucario[M].nus3bank, written by that tool, not this one).
The hitbox fields: reference/spreadsheets (Sm4sh_params Hitbox); the Extra fields: docs/acmd-extra-commands.md.
"""
import json
import os
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.append(HERE)
import acmd  # noqa: E402
import lucario_spiritbomb_sound as SND  # noqa: E402

CHARGE = 0x556BA434                 # the weapon's motion 4 (charge v0)
CHARGE1 = 0x2DCF555F                # motion 5 (charge v1): v1.2, the phases play 4 and 5 in turn (the same blocks)
PHASE_SCRIPTS = (CHARGE, CHARGE1)
VANILLA_FX = [0x031E0012, 0x031E000F]   # Aura Sphere's own look (charge / flight): never on Spirit Bomb's balls
BODY_Y = 8.0                        # v1.2: his middle over bone 0 (TransN, at his feet)
SB_HAND_BONE = 0x14                 # v1.3: RHandN (XV2's b_R_Hand: the hand under the ball)
SB_AURA_SIZE = 0.5                  # v1.3: XV2's EEPK 1 scale (Gkd_Aura: ~4.6 units out at 1)
SB_FIRE_SIZE = 0.6                  # v1.3: XV2's EEPK 2 scale (Gkd_Fire: aura_01a ~10 out at 1)
SB_BALL_SIZE = 1.0                  # Gkd_Bas.emo r 2.42 at 1 = the hitbox (2.2 x the ball's scale): both scale with it
SB_BALL_PTCL = 1.0                  # Gkd_Bas.emp ~2.5 - 3.3 out at 1
VAR0 = 0x0F000300                   # VAR_0: the weapon's mode (weapons/auraball.c)
VAR4 = 0x0F000304                   # VAR_4: Spirit Bomb's stage (1-5)
VAR2, VAR3 = 0x0F000302, 0x0F000303  # small / final damage
FOLLOW = 0x00100000

# ---- Spirit Bomb (the stage tables are the MSC's: weapons/auraball.c sb_*_of)
SB_RELEASE = 9                      # SpecialNShoot's release frame (XV2 309 - 295 = 14 at the retarget's 0.64)
SB_R0 = 2.2                         # the hitbox at scale 1 (Aura Sphere's; NoScale 0: the ball's scale sizes it)
SB_REHIT = 6                        # weapons/auraball.c SB_REHIT
SB_SMALL = dict(Angle=90, KBG=100, FKB=20, BKB=0)            # held in place (Hitbox_Hold 2): no knockback travel
SB_FINAL_ANGLE = 87                 # the user's
# per stage 1-5: the final hit's knockback and hitstun (HitstunMul x; 0 = the game's own). v1.4 (the user: "the final
# hit of each charge of spirit bomb has too little hitstun"): v1.3's BKB 50 - 60 / KBG 70 - 80 left stages 1 - 2 out of
# tumble at low percent (Marth at 0 %: KB 67 / 73, under 80). BKB raised, KBG lowered: every stage tumbles from 0 %
# (KB 93 - 143 on Marth, hitstun 37 - 86 frames), growing with the charge, the KO power at 100 % +7 - 21 % (vanilla
# Aura Sphere's full charge: KB 82 at 0 %, 219 at 100 %). lucario_spiritbomb_test.py sb_final_kb_tests
SB_FINAL = [dict(KBG=64, BKB=78, HitstunMul=0.0), dict(KBG=64, BKB=84, HitstunMul=1.1),
            dict(KBG=65, BKB=90, HitstunMul=1.25), dict(KBG=66, BKB=96, HitstunMul=1.35),
            dict(KBG=66, BKB=104, HitstunMul=1.5)]

# ---- Super Spirit Bomb (weapons/auraball.c ssb_*; fighters/lucariom/lucariom.c ssb_*)
SSB_GEN = 75                        # his SpecialNStart frame the bomb is made (v1 - v1.3 XV2 150 x 0.5; v1.4's x1.5
                                    # rise: the end of the rise, XV2 ~132, the bomb forming as he comes to a stop)
SSB_SE_AT = [(0, 'KIDAME'), (40, 'JUMP'), (75, 'ACT')]   # his SpecialNStart sounds: XV2's BAC (0, 80, 150) x 0.5
SSB_BORN = 89                       # Born: XV2 166 (v1.4's timing: lucario_spiritbomb_anim.py SEGMENTS; was 83) (the bomb's script)
SSB_R = 32.76                       # 6.5 m x 5.04 (BSA entries 0 / 1)
SSB_BLAST_R = 35.28                 # 7 m x 5.04 (BSA entry 10)
SSB_SMALL_DMG = 1.2                 # x his aura's power 1.242 = 1.49 a hit
SSB_EVERY = 10
SSB_HIT_DRAWN = 1.2                 # v1.3: a small hit's burst (Gkd_Hit) drawn this much over the hitbox
SSB_FINAL_DMG = 22.5                # x 1.242 = 27.9 (8 x 1.49 + 27.9 = 39.8)
SSB_FINAL = dict(Angle=84, KBG=85, FKB=0, BKB=70)            # 84: XV2 BDM 3's knockback (Y 0.2, Z 0.02)
SSB_SMALL = dict(Angle=90, KBG=100, FKB=10, BKB=0, HitstunMul=-20.0, SDI=0.1)


def cmd(name, *params):
    return acmd.Command(acmd.BY_NAME[name], list(params))


def size(cmds):
    return sum(acmd.INFO[c.ident]['size'] for c in cmds)


def var_param(ident, follow=False):
    return struct.unpack('>f', struct.pack('>I', ident | (FOLLOW if follow else 0)))[0]


def hitbox(**kw):
    d = dict(ID=0, Part=0, Bone=0, Damage=1.0, Angle=0x16E, KBG=100, FKB=0, BKB=0, Size=1.0, X=0.0, Y=0.0, Z=0.0,
             Effect=0x15, Trip=0.0, Hitlag=1.0, SDI=1.0, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=0, SFXType=8,
             **{'Ground/Air': 3, 'Direct/Indirect': 0}, Type=0, HitBits=0x3F, Unk41=0, CollisionPart=0xF, NoScale=0,
             Shieldable=1, Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3,
             NoGrabRelease=0, TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, Shape=0, HitstunMul=0.0,
             HitstopMul=0.0, HitstopFrames=0, SelfHitstopMul=0.0, SelfHitstopFrames=0, DIMul=0.0)
    d.update(kw)
    assert d['ShieldDamage'] >= 0
    ident = acmd.BY_NAME['extra_special_hitbox']
    return acmd.Command(ident, [d[n] for n in acmd.INFO[ident]['syntax']])


def when(var, value, block):
    """block, run when the float variable is value (Float_Var_Compare method 0, ==)"""
    return [cmd('float_var_compare', var, 0, float(value)), cmd('true', 2 + size(block))] + block


def eg(gid, sz, y=0.0, term=1, bone=0):
    return cmd('external_graphic', gid, bone, 0.0, float(y), 0.0, 0.0, 0.0, 0.0, float(sz), term)


def kill(gids):
    # v1.4: (1, 1), vanilla's pairing for ending a held effect at once (Kirby's / Zero Suit Samus's charges; v1-v1.3's
    # (1, 0) is on one vanilla call): the forming bomb's glow no longer outlives the swap to the flying one
    return [cmd('terminate_graphic_effect', g, 1, 1) for g in gids]


# ---------------------------------------------------------------- the weapon
def sb_weapon(fx):
    """Spirit Bomb's blocks (VAR_0 1-6) for the game / effect / sound scripts of motion 4"""
    ids = fx['sb']
    burst = ids['Gkd_Bom2.emp']
    ball = [ids['Gkd_Bas.emo']] + ids['Gkd_Bas.emp']
    final = [ids['Gkd_Bom.emo'], ids['Gkd_Plm.emo']] + ids['Gkd_Bom.emp']
    allfx = ball + final + burst
    small = hitbox(Damage=var_param(VAR2), Size=SB_R0, Rehit=SB_REHIT, Hitlag=0.5, SDI=0.3, Absorbable=1,
                   Reflectable=0, **SB_SMALL)
    game = {2: [small, cmd('hitbox_hold', 0, 2)]}
    fin = [cmd('hit_log_clear', 0)]
    for lv, f in enumerate(SB_FINAL, 1):
        hb = hitbox(Damage=var_param(VAR3), Size=SB_R0, Angle=SB_FINAL_ANGLE, FKB=0, Hitlag=1.2, SFXLevel=2,
                    Absorbable=1, Reflectable=0, **f)
        # made again each frame of its growth (the ball's scale sizes it; one hit: the log isn't cleared again)
        blk = [hb]
        for k in range(1, 4):
            blk += [cmd('frame', float(k)), hb]
        fin += when(VAR4, lv, blk)
    game[3] = fin
    # v1.2: every block makes its whole look (each phase is a motion change: the last phase's Terminate 1 effects are
    # gone), after ending all of them and Aura Sphere's own (VANILLA_FX)
    off = kill(allfx + VANILLA_FX)
    look = [eg(ids['Gkd_Bas.emo'], SB_BALL_SIZE), eg(ids['Gkd_Bas.emp'][0], SB_BALL_PTCL)]
    effect = {1: off + look,                                   # in his hand
              2: off + look,                                   # flying (v1: none: invisible), latched
              3: off + [eg(ids['Gkd_Bom.emo'], 0.235), eg(ids['Gkd_Plm.emo'], 0.25),
                        eg(ids['Gkd_Bom.emp'][0], 0.3)],
              4: off + [eg(g, 0.5, term=0) for g in burst],
              5: off + [eg(g, 0.2, term=0) for g in burst],
              6: off + [eg(g, 0.2, term=0) for g in burst]}
    # XV2's (tools/lucario_spiritbomb_sound.py): Shot_L at the release (BSA entry 0, the ball: at its start) and the
    # final hit (with Shot_Short); the pop / fizzle stop it and play Shot_Short. The small hits' Shot_Short: the MSC
    stop = cmd('stop_sound_effect', SND.SB_SE_SHOT)
    sound = {2: [cmd('sound_effect', SND.SB_SE_SHOT)],
             3: [stop, cmd('sound_effect', SND.SB_SE_HIT), cmd('sound_effect', SND.SB_SE_SHOT)],
             5: [stop, cmd('sound_effect', SND.SB_SE_HIT)], 6: [stop, cmd('sound_effect', SND.SB_SE_HIT)]}
    return game, effect, sound


def ssb_weapon(fx):
    """Super Spirit Bomb's blocks (VAR_0 7-12)"""
    ids = fx['ssb']
    form = [ids['Gkd_Cor.emo'], ids['Gkd_Bas.emp'][0], ids['Gkd_Crg.emp'][0]]
    shot = [ids['Gkd_Shot.emo'], ids['Gkd_Bas2.emp'][0], ids['Gkd_Tail.emp'][0]]
    end = [ids['Gkd_End.emo'], ids['Gkd_End.emp'][0], ids['Gkd_EndPtcl.emp'][0]]
    small = hitbox(Damage=SSB_SMALL_DMG, Size=SSB_R, Rehit=SSB_EVERY, Hitlag=0.3, ShieldDamage=0, **SSB_SMALL)
    blast = hitbox(Damage=SSB_FINAL_DMG, Size=SSB_BLAST_R, Hitlag=1.5, SFXLevel=3, ShieldDamage=0, **SSB_FINAL)
    game = {8: [cmd('hit_log_clear', 0), small, cmd('hitbox_hold', 0, 2)],
            12: [cmd('hit_log_clear', 0), small, cmd('hitbox_hold', 0, 2)],
            9: [cmd('hit_log_clear', 0), blast] + sum(([cmd('frame', float(k)), blast] for k in range(1, 4)), [])}
    # v1.3: sized by each model's own full radius (tools/lucario_spiritbomb_fx.py: XV2 grows Gkd_Cor / Shot / End to
    # ~63 - 71 units, not v1-v1.2's assumed 21.78 bind radius: x1.5 drew a 95-unit blob, 3 x the hitbox) and drawn
    # round their own centre (recentred there): the sphere drawn = the hitbox (SSB_R), the explosion = its blast
    # (SSB_BLAST_R), each small hit's burst SSB_HIT_DRAWN x the hitbox
    def size(model, r):
        return round(r / ids.get(model + ':radius', 21.78), 4)
    off = kill(form + shot + VANILLA_FX)
    flying = [eg(shot[0], size('Gkd_Shot.emo', SSB_R)), eg(shot[1], 1.5), eg(shot[2], 1.5)]
    effect = {7: kill(end) + off + [eg(ids['Gkd_Cor.emo'], size('Gkd_Cor.emo', SSB_R)), eg(form[1], 1.5),
                                    eg(form[2], 1.5)],
              8: off + flying,
              12: off + flying + [eg(ids['Gkd_Hit.emo'], size('Gkd_Hit.emo', SSB_R * SSB_HIT_DRAWN), term=0)],
              9: off + [eg(end[0], size('Gkd_End.emo', SSB_BLAST_R), term=0), eg(end[1], 1.2 * 1.5, term=0),
                        eg(end[2], 1.5, term=0)],
              10: [],
              11: off + [eg(end[1], 0.3, term=0)]}
    # XV2's (tools/lucario_spiritbomb_sound.py), all Mega Lucario's own bank (row 0x867, as his auraball's vanilla
    # sounds): Born at XV2 166 x 0.5 = his frame 83 (made at 75, in this script from 76: its frame 7), Fire from the
    # throw (BSA entry 0), Act each later small hit (the contact's: the MSC), the explosion stops Fire and Born, then
    # End (BSA entry 10: Fire stopped, then cue 5); the fizzle stops both
    stops = [cmd('stop_sound_effect', SND.SSB_SE_FIRE), cmd('stop_sound_effect', SND.SSB_SE_BORN)]
    sound = {7: [cmd('frame', float(SSB_BORN - SSB_GEN - 1)), cmd('sound_effect', SND.SSB_SE_BORN)],
             8: [cmd('sound_effect', SND.SSB_SE_FIRE)], 12: [cmd('sound_effect', SND.SSB_SE_ACT)],
             9: stops + [cmd('sound_effect', SND.SSB_SE_END)], 11: list(stops)}
    return game, effect, sound


def weapon_files(src_dir, blocks, out_dir):
    """the weapon's game / effect / sound: motions 4 and 5's scripts = each one's vanilla script while VAR_0 is 0, then
    the blocks (the same in both: the MSC plays them in turn)"""
    game, effect, sound = blocks
    modes = sorted(set(game) | set(effect) | set(sound))
    for fn, bl in (('game', game), ('effect', effect), ('sound', sound)):
        f = acmd.ACMDFile.load(os.path.join(src_dir, fn + '.bin'))
        for h in PHASE_SCRIPTS:
            van = [c for c in f.scripts.get(h, []) if c.ident != acmd.END]
            body = when(VAR0, 0, van) if van else []
            for mode in sorted(bl):
                if bl[mode]:
                    body += when(VAR0, mode, bl[mode])
            f.scripts[h] = body + [acmd.Command(acmd.END)]
        # v1.4: every other motion's vanilla script (Aura Sphere's charge ball 0x31E0012 in motions 6 / 9, its flight
        # 0x31E000F, hitboxes, sounds) only while VAR_0 is 0 (vanilla: Kirby's copy, a ball that isn't Spirit Bomb's);
        # in a Spirit Bomb / Super Spirit Bomb mode the effect scripts end Aura Sphere's look instead
        for h in list(f.scripts):
            if h in PHASE_SCRIPTS:
                continue
            van = [c for c in f.scripts[h] if c.ident != acmd.END]
            body = when(VAR0, 0, van) if van else []
            if fn == 'effect':
                for mode in modes:
                    body += when(VAR0, mode, kill(VANILLA_FX))
            f.scripts[h] = body + [acmd.Command(acmd.END)]
        f.save(os.path.join(out_dir, fn + '.bin'))


# ---------------------------------------------------------------- the fighters
def strip_end(cs):
    return [c for c in cs if c.ident != acmd.END]


def lucario_body(src, out, fx):
    ids = fx['sb']
    for fn in ('game', 'effect', 'sound'):
        f = acmd.ACMDFile.load(os.path.join(src, fn + '.bin'))
        sc = f.scripts
        if fn == 'game':
            sc[acmd.crc('SpecialNShoot')] = [cmd('frame', float(SB_RELEASE)), cmd('set_exanchored_article_action', 0, 2)]
        elif fn == 'effect':
            # the release's flash at the release (vanilla: a frame after its throw)
            old = strip_end(sc[acmd.crc('SpecialNShoot')])
            assert old[0].ident == acmd.BY_NAME['frame']
            sc[acmd.crc('SpecialNShoot')] = [cmd('frame', float(SB_RELEASE + 1))] + old[1:]
            # XV2's charge aura round him (EEPK 1 Gkd_Aura, 2 Gkd_Fire) from the start, through the hold
            # v1.3: on his right hand (RHandN), the raised one under the ball, at XV2's own scales (its EEPK 1 / 2:
            # b_R_Hand, 0.5 / 0.6); v1.2 drew them round his middle at 2 / 1 ("an effect lodged in his core"), once in
            # Start and again in Hold (two of each). Started once: Start (ground / air: any earlier one ended first),
            # ended at the shot here and by his MSC once he is out of Start / Hold / Max (lucario.c sb_flag_update)
            aura_ids = [ids['Gkd_Aura.emp'][0], ids['Gkd_Fire.emp'][0]]
            aura = kill(aura_ids) + [eg(aura_ids[0], SB_AURA_SIZE, bone=SB_HAND_BONE),
                                     eg(aura_ids[1], SB_FIRE_SIZE, bone=SB_HAND_BONE)]
            sc[acmd.crc('SpecialNStart')] = aura
            sc[acmd.crc('SpecialAirNStart')] = list(aura)
            # v1.3: Aura Sphere's full-charge ball (0x31E001F on ThrowN, the "regular aura sphere on full charge")
            # out of Lucario's Max (Air Max JUMPs to it); the rest of Max (the flash loop) kept. Kirby's copy keeps
            # it: his own scripts
            mx = strip_end(sc[acmd.crc('SpecialNMax')])
            assert mx[0].params[0] == 0x31E001F, mx[0]
            sc[acmd.crc('SpecialNMax')] = mx[1:]
            # the shot ends the aura (the MSC too: a cancel, a hit)
            sc[acmd.crc('SpecialNShoot')] = kill(aura_ids) + strip_end(sc[acmd.crc('SpecialNShoot')])
            if sc.get(acmd.crc('SpecialAirNShoot')) is not None:
                sc[acmd.crc('SpecialAirNShoot')] = kill(aura_ids) + strip_end(sc[acmd.crc('SpecialAirNShoot')])
            else:
                sc[acmd.crc('SpecialAirNShoot')] = kill(aura_ids)
        else:
            old = strip_end(sc[acmd.crc('SpecialNShoot')])
            assert old[0].ident == acmd.BY_NAME['frame']
            sc[acmd.crc('SpecialNShoot')] = [cmd('frame', float(SB_RELEASE))] + old[1:]
            # XV2's Charge at the start (Aura Sphere's charge loop 0x23005F out), then from the MSC (lucario.c
            # sb_charge / sb_se_max) at each stage up and every 36 frames held at full; the Hold keeps its voice
            # (frame 2), Aura Sphere's charge loops (0x2300A1 / A2 / A3) out
            start = [cmd('sound_effect', SND.SB_SE_CHARGE)]
            sc[acmd.crc('SpecialNStart')] = start
            sc[acmd.crc('SpecialAirNStart')] = list(start)
            hold = strip_end(sc[acmd.crc('SpecialNHold')])
            assert [c.name for c in hold[:2]] == ['FRAME', 'Transient_Sound_Effect'] and hold[1].params == [0x560002]
            sc[acmd.crc('SpecialNHold')] = hold[:2]
        for k in list(sc):
            sc[k] = strip_end(sc[k]) + [acmd.Command(acmd.END)]
        f.save(os.path.join(out, fn + '.bin'))


def lucariom_body(src, out, fx):
    ids = fx['ssb']
    for fn in ('game', 'effect', 'sound'):
        f = acmd.ACMDFile.load(os.path.join(src, fn + '.bin'))
        sc = f.scripts
        if fn == 'game':
            # v1.2: nothing here: his MSC makes the bomb at SSB_GEN and shoots it the next frame by its own count
            # (lucariom.c ssb_frame), not the motion's frame (which stops when a shorter motion ends)
            sc[acmd.crc('SpecialNStart')] = []
        elif fn == 'effect':
            # XV2's BAC: EEPK 2 (Gkd_Crg) at 150 -> 75 round his raised hands (over him), the rise's aura
            sc[acmd.crc('SpecialNStart')] = [cmd('frame', float(SSB_GEN)),
                                             cmd('external_graphic', ids['Gkd_Crg.emp'][0], 0, 0.0, 37.8, 7.56, 0.0,
                                                 0.0, 0.0, 1.5, 1)]
            sc[acmd.crc('SpecialAirNStart')] = list(sc[acmd.crc('SpecialNStart')])
        else:
            # XV2's BAC: Kidame (0), Jump (40), Act (75) with his voice (0x91F0002) at the bomb (Aura Sphere's charge
            # loop 0x8670034 out); transient: they end with the move (a hit, KO); Born, Fire, End: the bomb's
            seq = []
            for at, key in SSB_SE_AT:
                if at:
                    seq.append(cmd('frame', float(at)))
                seq.append(cmd('transient_sound_effect', getattr(SND, 'SSB_SE_' + key)))
                if at == SSB_GEN:
                    seq.append(cmd('transient_sound_effect', 0x91F0002))
            sc[acmd.crc('SpecialNStart')] = seq
            sc[acmd.crc('SpecialAirNStart')] = list(seq)
        for k in list(sc):
            sc[k] = strip_end(sc[k]) + [acmd.Command(acmd.END)]
        f.save(os.path.join(out, fn + '.bin'))


def fx_ids(fx_json):
    doc = json.load(open(fx_json))
    out = {}
    for key, sk in doc['skills'].items():
        d = {}
        for emp, v in sk['sets'].items():
            d[emp] = [int(s['id'], 16) for s in v]
        for m, v in sk['models'].items():
            if 'id' in v:
                d[m] = int(v['id'], 16)
            if 'radius' in v:
                d[m + ':radius'] = float(v['radius'])     # v1.3: its biggest drawn radius at size 1 (recentred)
        out[key] = d
    return out


def compile_msc(src, out):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x',
                        os.path.join(HERE, 'mscinfo.xml'), src, '-o', out], capture_output=True, text=True)
    assert r.returncode == 0 and os.path.isfile(out), r.stdout + r.stderr


def main():
    a = sys.argv[1:]
    if len(a) != 5:
        sys.exit(__doc__)
    ldir, mdir, anim, fxdir, out = a
    fx = fx_ids(os.path.join(fxdir, 'spiritbomb_fx.json'))
    for form, src, cfile, anim_sub in (('lucario', ldir, 'fighters/lucario/lucario.c', 'luc'),
                                       ('lucariom', mdir, 'fighters/lucariom/lucariom.c', 'lucm')):
        dst = os.path.join(out, 'fighter', form)
        for sub in ('script/msc/auraball', 'script/animcmd/weapon/auraball', 'script/animcmd/body', 'motion/body'):
            os.makedirs(os.path.join(dst, sub), exist_ok=True)
        compile_msc(os.path.join(ROOT, cfile), os.path.join(dst, 'script/msc', form + '.mscsb'))
        compile_msc(os.path.join(ROOT, 'fighters', form, 'weapons', 'auraball.c'),
                    os.path.join(dst, 'script/msc/auraball/auraball.mscsb'))
        blocks = sb_weapon(fx) if form == 'lucario' else ssb_weapon(fx)
        weapon_files(os.path.join(src, 'script/animcmd/weapon/auraball'), blocks,
                     os.path.join(dst, 'script/animcmd/weapon/auraball'))
        (lucario_body if form == 'lucario' else lucariom_body)(os.path.join(src, 'script/animcmd/body'),
                                                               os.path.join(dst, 'script/animcmd/body'), fx)
        for p in sorted(os.listdir(os.path.join(anim, anim_sub))):
            if p.endswith('.pac'):
                shutil.copyfile(os.path.join(anim, anim_sub, p), os.path.join(dst, 'motion/body', p))
    shutil.copytree(os.path.join(fxdir, 'effect', 'lucario'), os.path.join(out, 'fighter', 'lucario', 'effect',
                                                                           'lucario'), dirs_exist_ok=True)
    print('written', out)


if __name__ == '__main__':
    main()
