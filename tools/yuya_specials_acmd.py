#!/usr/bin/env python3
"""Yuya Fungami's Stand-on specials in his body animcmd (fighters/yuya/README.md "Phase 4: Stand-on specials").

  python3 tools/yuya_specials_acmd.py --base BASE/fighter/yuya/script/animcmd --out OUT/fighter/yuya/script/animcmd \
      [--scale 1.15]

BASE is tools/yuya_acmd.py's output (run with the same --scale: its body radii are already x scale); OUT gets body
game.bin / effect.bin with the scripts below replaced (every other script and file byte for byte BASE's; the
weapon/tico scripts are copied: Highway Star's hits are his paired motions', sized by his posture scale = Yuya's).

game.bin
- standonspecials, standonspecialairs (BASE's JUMPs to "specials", a script the file doesn't have), standonspeciallw,
  standonspecialairlw: the Stand Rush cue. Yuya's
  MSC (yuya.c yy_rush_check) sets VAR_30 to -1 when the shield splits them; on every frame of the window the script
  answers: World_Stop(30, 4) (ASBR's Stand Rush start pause: everyone frozen, his effects playing) and VAR_30 = 1.
  Windows (game frames; yuya.c yy_rush_s_end / yy_rush_lw_end and a frame of slack): side 18 - 47, down 18 - 56
  (the down window's start 26.5 -> 17.5: request 2026-12-19, README "Stand-on tuning").
- standonspecialn: Highway Star's command grab box (4hws01 SPA_S_13 = spa_08_str THROW_COMMAND / ATKHIT at anm 16 =
  game 27.83): Grab_Collision2 on Yuya's bone 0 at FRAME(28), removed at FRAME(30); TargetStatus 0x3F (the capture),
  SituationMask 3. Place: Highway Star's at game 28 (STAND_MODE (40, 10) + SPA_S_13's 90 forward, x 0.1: 13 forward,
  1 up) + his WaistN there (-0.88 forward, 10.69 up) + the ATKHIT offset (65 forward, -15 up, x 0.1); size: its half
  sizes (40, 50, 50) x 0.1, their geometric mean 4.64, x --scale (the posture scale sizes radii, not offsets; the
  offsets go through bone 0's matrix, which carries the model's scale). Rosalina's two frame flags are kept.
- standonspecialairn: its own copy of the ground script without the grab box (Smash's catch is a ground one: the air
  version has no catch, yuya.c yy_n_catch).

effect.bin
- standonspecials / standonspecialairs, standonspeciallw / standonspecialairlw: on the frame the game script answered
  (VAR_30 1) the start flash plays (the common smash flash 0x1000010 on his spine, joint 12, as phase 2's charge
  flash: a placeholder for ASBR's effect 0x36) and VAR_30 = 2 (Yuya's MSC goes on at once).

With --asbr P220DEC --motions yuya_motions.json (README "Stand-off specials"), Highway Star's weapon/tico game.bin
also gets the Stand-off footprints' hits. In Stand off he is hidden; for these moves he is the footprints' carrier
(weapons/tico.c yy_fp_*): his model stays hidden, he is placed where the footprints are and plays one of Luma's
attack slots no Highway Star move uses (never played otherwise), whose game script below holds the hits, on bone 0
(his posture scale = Yuya's size sizes them: no --scale). Not reflectable, not absorbable, shield damage 0:
- attack12 / attack13 / attack100 (tico motions 9 / 10 / 11): the neutral special's footprint kicks, aimed up /
  forward / low. ASBR's own hits: Yuya's PRM entries PL_ANM_SPA_05 / 06 / 07 (spa_03_01 / 02 / 03), every ATKHIT box
  on trall (forward / up offsets x 0.1 -> Z / Y on his bone 0, Yuya's place at no charge), timed on Yuya's release
  motion (his frame, yuya_motions.json's rates: the carrier follows it), converted by tools/yuya_acmd.py's rule
  (convert(), sizes and capsules as hitbox_cmds); kick type and sound.
- attackairb (tico motion 16): the side special's five hits, its own timeline from the footprint's spawn (mode 11):
  ASBR's skill object 4fgm_skl_spa02_bullet (decrypted, data/spc; SPA02_HITS): action 0 (the prints appear) 5 ticks,
  actions 1 - 5 one hit each, 2 ticks (a tick 1/30 s: 2 frames), so hits on 10 / 14 / 18 / 22 / 26, each live its 4
  frames. Amount 8 each (x 0.4: 3 %%); 1 - 4 DAMAGE_ID_RUSH (361, the multi-hit's set knockback), 5 DAMAGE_ID_SMASH
  (ReacXY 1.2, ReacZ 1.5: 51 deg, BKB 55), Strength High (KBG 105), all converted by yuya_acmd.convert. Their OBBs
  (half X 40, Y 25, Z 50 at Z 150 for hit 1; half Z 100 at Z 100 for 2 - 5), turned RotPitch -20 about X (the skill's
  frame: X side, Y back, Z up): hit 1 a sphere (the half sizes' geometric mean) 14 up, 5 back; 2 - 5 a capsule
  (radius sqrt(40 x 25)) from the ground up, leaning back 20 deg.

Every changed script is printed; tools/yuya_specials_acmd_test.py checks them and their Sm4shCommand round trip.
"""
import argparse
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402

VAR_30 = 0x0F00031E                     # Yuya's VAR_30 (VAR_24 + 6): Highway Star's SLOTn_SHARED_6
SIDE = (18, 47)                         # FRAME(n) blocks, n in range: yuya.c's window 18 - 44.29 and one frame on
DOWN = (18, 56)                         # 17.5 - 53.19 (was 27: 26.5; README "Stand-on tuning")
PAUSE, KEEP = 30, 4                     # World_Stop(Frames, Keep): ASBR's 30-frame start pause, his effects playing
FLASH, FLASH_BONE = 0x1000010, 0xC      # the common smash flash on his spine (joint 12)
GRAB_ON, GRAB_OFF = 28, 30
GRAB_R = 4.64                           # (40 x 50 x 50) ** (1/3) x 0.1
GRAB_R_MUL = 1.5                        # the box made bigger (request 2026-12-19: 5.34 -> 8.0 x 1.15)
GRAB_Y = round(1.0 + 10.69 - 1.5, 2)    # 10.19
GRAB_Z = round(13.0 - 0.88 + 6.5, 2)    # 18.62

# ---- Stand off: the footprints' carrier scripts (Highway Star's tico game.bin; README "Stand-off specials")
# carrier script -> (Yuya's release record in yuya_motions.json, angle)
FOOT_N = (('attack12', 'SpecialNChargeStart', 'up'), ('attack13', 'SpecialNReturn', 'forward'),
          ('attack100', 'SpecialAirNChargeStart', 'low'))
FOOT_S = 'attackairb'
# 4fgm_skl_spa02_bullet (README "Stand-off specials"): a tick = 1/30 s = 2 game frames; FRAME_ELAPSED n moves on
# after n + 1 ticks
SPA02_TICK = 2
SPA02_APPEAR = 4 + 1                    # action 0 FRAME_ELAPSED 4: 5 ticks
SPA02_HIT_TICKS = 1 + 1                 # actions 1 - 5 FRAME_ELAPSED 1: 2 ticks each, the hit live through it
SPA02_PITCH = -20.0                     # every action's RotPitch (degrees about the skill's X)
# action: (SkillAttack dmgId, ReacXY, ReacZ, Amount, Strength), OBB half X / Y / Z, HitOffsetZ (cm)
SPA02_HITS = (('DAMAGE_ID_RUSH', 0.8, 0.2, 8, 'High', (40, 25, 50), 150),
              ('DAMAGE_ID_RUSH', 0.8, 0.2, 8, 'High', (40, 25, 100), 100),
              ('DAMAGE_ID_RUSH', 0.8, 0.2, 8, 'High', (40, 25, 100), 100),
              ('DAMAGE_ID_RUSH', 0.8, 0.2, 8, 'High', (40, 25, 100), 100),
              ('DAMAGE_ID_SMASH', 1.2, 1.5, 8, 'High', (40, 25, 100), 100))
STRENGTH_LEVEL = {'Low': 14, 'Middle': 17, 'High': 20}     # -> yuya_acmd.level_of: L / M / H
KICK_REGION, KICK_SFX = 6, 2            # kick hit type / sound (yuya_acmd.region_of on a leg)


def C(name, *p):
    return acmd.Command(acmd.BY_NAME[name.lower()], list(p))


def words(body):
    return sum(acmd.INFO[c.ident]["size"] for c in body)


def when(var, value, body):
    """Float_Var_Compare(var == value) True { body }"""
    return [C("Float_Var_Compare", var, 0, float(value)), C("True", 2 + words(body))] + body


def rush_game(lo, hi):
    out = []
    for n in range(lo, hi + 1):
        out += [C("FRAME", float(n))] + when(VAR_30, -1.0, [C("World_Stop", PAUSE, KEEP), C("SET_FLOAT", 1.0, VAR_30)])
    return out


def rush_effect(lo, hi, before=()):
    """the flash blocks; before: the script's own commands up to its first frame past lo (kept in front)"""
    flash = C("Graphic_Effect2", FLASH, FLASH_BONE, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)
    out = list(before)
    for n in range(lo, hi + 1):
        out += [C("FRAME", float(n))] + when(VAR_30, 1.0, [flash, C("SET_FLOAT", 2.0, VAR_30)])
    return out


def frames_before(script, lo):
    """the script's leading commands while its FRAME(n) waits stay under lo (its own early effects); a later FRAME
    or other timing command ends them (the blocks give every frame of the window)"""
    out = []
    for c in script:
        if c.name == "FRAME" and c.params[0] >= lo:
            break
        if c.name in ("WAIT", "Set_Loop", "Goto", "JUMP") or c.ident == acmd.END:
            break
        out.append(c)
    return out


def grab_box(scale):
    """the command grab's box, FRAME(28) - FRAME(30)"""
    return [C("FRAME", float(GRAB_ON)),
           C("Grab_Collision2", 0, 0, round(GRAB_R * GRAB_R_MUL * scale, 2), 0.0, GRAB_Y, GRAB_Z, 0x3F, 3, 0),
           C("FRAME", float(GRAB_OFF)), C("Remove_All_Grab_Collisions")]


def merge_frames(a, b):
    """two FRAME-ordered command lists as one (each block starts with its FRAME)"""
    def blocks(cmds):
        out, cur, at = [], [], 0.0
        for c in cmds:
            if c.name == "FRAME":
                if cur:
                    out.append((at, cur))
                cur, at = [c], c.params[0]
            else:
                cur.append(c)
        if cur:
            out.append((at, cur))
        return out
    allb = blocks(a) + blocks(b)
    allb.sort(key=lambda t: t[0])
    res, last = [], None
    for at, blk in allb:
        if blk[0].name == "FRAME" and last is not None and at == last:
            res += blk[1:]
        else:
            res += blk
        if blk[0].name == "FRAME":
            last = at
    return res


class _Carrier:
    """yuya_acmd's rig interface for the carrier: every PRM box on his bone 0 (TransN, joint id 0) at its trall offset
    (his place = Yuya's at no charge; ASBR's boxes sit on Yuya's trall)"""
    joints = {'TransN': -1}

    def bone(self, raw):
        return 'TransN'

    def attach(self, name):
        return 'TransN'

    def world(self, motion, fr):
        import numpy as np
        return {'TransN': np.eye(4)}


def spa02_frames():
    """the five hits' first game frames from the spawn (1-based, as FRAME): 10 / 14 / 18 / 22 / 26"""
    return [SPA02_TICK * (SPA02_APPEAR + k * SPA02_HIT_TICKS) for k in range(len(SPA02_HITS))]


def spa02_live():
    return SPA02_TICK * SPA02_HIT_TICKS


def spa02_life():
    """frames from the spawn to the last action's end (tico.c yy_fs_life)"""
    return SPA02_TICK * (SPA02_APPEAR + len(SPA02_HITS) * SPA02_HIT_TICKS)


def spa02_shape(half, off):
    """(radius, end 1, end 2 or None) on Highway Star's bone 0 (Y up, Z forward; units = cm x 0.1): the OBB at
    (0, 0, off) in the skill's frame (X side, Y back, Z up) turned by RotPitch about X (y' = y cos - z sin,
    z' = y sin + z cos): a capsule along its Z when that half is 1.6 x the others (yuya_acmd's rule), else a sphere"""
    import yuya_acmd as YA
    hx, hy, hz = half
    a = math.radians(SPA02_PITCH)

    def at(z):
        back, up = -z * math.sin(a), z * math.cos(a)
        return (0.0, round(up * YA.SIZE_K, 2), round(-back * YA.SIZE_K, 2))
    if hz >= YA.CAPSULE_RATIO * max(hx, hy):
        r = math.sqrt(hx * hy)
        return round(r * YA.SIZE_K, 2), at(off - (hz - r)), at(off + (hz - r))
    return round((hx * hy * hz) ** (1 / 3.0) * YA.SIZE_K, 2), at(off), None


def spa02_hit(hid, k):
    """the Special_Hitbox / Extended_Special_Hitbox of spa02's hit k (0-4) and its converted values"""
    import yuya_acmd as YA
    dmg_id, h, v, amount, strength, half, off = SPA02_HITS[k]
    c = YA.convert(dict(level_raw=STRENGTH_LEVEL[strength], reaction=dmg_id, dmg=float(amount), h=h, v=v), None)
    r, p1, p2 = spa02_shape(half, off)
    sfxl = {'L': 0, 'M': 1, 'H': 2}[c['level']]
    common = [hid, 0, 0, float(c['dmg']), c['angle'], c['kbg'], c['fkb'], c['bkb'], r, p1[0], p1[1], p1[2],
              0, 0.0, 1.0, 1.0, 1, 1, 0, sfxl, KICK_SFX, 3, 1, KICK_REGION, 0x3F, 0, 0xF, 0, 1, 0, 0, 0, 0, 0, 3,
              0, 0, 0, 0, 0]
    if p2 is None:
        return C("Special_Hitbox", *(common + [0])), c, r, False
    return C("Extended_Special_Hitbox", *(common + list(p2))), c, r, True


def foot_scripts(asbr, motions):
    """{carrier script: commands}, rows (one per hit) for the README table"""
    import yuya_acmd as YA
    d, body, _tico = YA.records(motions)
    prm = YA.load_prm(os.path.join(asbr, '4fgm01prm.bin.xfbin'))
    rig = _Carrier()
    out, rows = {}, []
    for script, rec_name, angle in FOOT_N:
        rec = body[rec_name]
        clip = rec['clips'][0].split('[')[0]
        e = YA.pick_entry(prm, rec['entry'], clip)
        hits, skipped = YA.plain_hits(e)
        assert hits and not skipped, (rec_name, len(hits))
        groups, nfr = YA.build_hits(rec, hits, rig, rec['motion'])
        for g in groups:
            for c in g[2]:
                c.params[20], c.params[23] = KICK_SFX, KICK_REGION     # footprints kick: kick type and sound
                assert c.params[18] == 0 and c.params[29] == 0 and c.params[30] == 0   # shield dmg, reflect, absorb
            for r in g[3]:
                rows.append(dict(script=script, angle=angle, frames='%d-%d' % (r['f_on'], r['f_off']),
                                 dmg=r['conv']['dmg'], deg=r['conv']['angle'], kbg=r['conv']['kbg'],
                                 fkb=r['conv']['fkb'], bkb=r['conv']['bkb'], size=r['radius'], capsule=r['capsule'],
                                 prm='%s %s ATKHIT%d anm %s-%s %s dmg %g L%d box %s' % (
                                     e['source'], e['event'], r['h']['group'], r['h']['on'], r['h']['off'],
                                     r['h']['reaction'][10:], r['h']['dmg'], r['h']['level_raw'],
                                     [r['h']['fields'][k] for k in ('i_0x38', 'i_0x3C', 'i_0x40', 'i_0x44', 'i_0x48')])))
        out[script] = YA.script_from(groups, nfr, 'move')
    ev = []
    for k, f in enumerate(spa02_frames()):
        hit, v, r, cap = spa02_hit(0, k)
        dmg_id, rh, rv, amount, strength, half, off = SPA02_HITS[k]
        ev.append((f - 1, 1, [hit]))
        ev.append((f - 1 + spa02_live(), 0, [C("Remove_All_Hitboxes")]))
        rows.append(dict(script=FOOT_S, angle='hit %d' % (k + 1), frames='%d-%d' % (f, f + spa02_live() - 1),
                         dmg=v['dmg'], deg=v['angle'], kbg=v['kbg'], fkb=v['fkb'], bkb=v['bkb'], size=r,
                         capsule=cap, prm='4fgm_skl_spa02_bullet action %d: %s (%g, %g) Amount %d %s, OBB half %s at Z '
                         '%d, RotPitch %g' % (k + 1, dmg_id[10:], rh, rv, amount, strength, list(half), off,
                                              SPA02_PITCH)))
    out[FOOT_S] = YA.sequence(ev)
    return out, rows


def build(base, out, scale, asbr=None, motions=None):
    body_in, body_out = os.path.join(base, "body"), os.path.join(out, "body")
    if os.path.abspath(base) != os.path.abspath(out):
        if os.path.isdir(out):
            raise SystemExit("%s exists: give a new folder" % out)
        shutil.copytree(base, out)
    game = acmd.ACMDFile.load(os.path.join(body_in, "game.bin"))
    eff = acmd.ACMDFile.load(os.path.join(body_in, "effect.bin"))
    changed = []

    def put(f, name, cmds, tag):
        body = [c for c in cmds if c.ident != acmd.END]
        f.scripts[acmd.crc(name)] = body + [acmd.Command(acmd.END)]     # one Script_End, last
        changed.append((tag, name))

    put(game, "standonspecials", rush_game(*SIDE), "game")
    put(game, "standonspecialairs", rush_game(*SIDE), "game")     # (BASE's JUMPs to "specials": no such script)
    put(game, "standonspeciallw", rush_game(*DOWN), "game")
    put(game, "standonspecialairlw", rush_game(*DOWN), "game")
    ground = game.scripts[acmd.crc("standonspecialn")]
    kept = [c for c in ground if c.name not in ("Grab_Collision2", "Remove_All_Grab_Collisions") and c.ident != acmd.END]
    put(game, "standonspecialn", merge_frames(kept, grab_box(scale)), "game")
    put(game, "standonspecialairn", list(kept), "game")
    for name, (lo, hi) in (("standonspecials", SIDE), ("standonspecialairs", SIDE), ("standonspeciallw", DOWN),
                           ("standonspecialairlw", DOWN)):
        put(eff, name, rush_effect(lo, hi, frames_before(eff.scripts.get(acmd.crc(name), []), lo)), "effect")
    game.save(os.path.join(body_out, "game.bin"))
    eff.save(os.path.join(body_out, "effect.bin"))
    if asbr and motions:
        tdir = os.path.join(out, "weapon", "tico")
        tgame = acmd.ACMDFile.load(os.path.join(os.path.join(base, "weapon", "tico"), "game.bin"))
        foot, _rows = foot_scripts(asbr, motions)
        for name, cmds in foot.items():
            assert acmd.crc(name) in tgame.scripts, name
            put(tgame, name, cmds, "tico game")
        tgame.save(os.path.join(tdir, "game.bin"))
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="tools/yuya_acmd.py's script/animcmd folder")
    ap.add_argument("--out", required=True, help="a new folder: the animcmd with the specials")
    ap.add_argument("--scale", type=float, default=1.0, help="the radius scale yuya_acmd.py --scale used (1.15)")
    ap.add_argument("--asbr", help="ASBR's decrypted data folder (4fgm01prm.bin.xfbin): with --motions, the Stand-off "
                    "footprints' carrier scripts too")
    ap.add_argument("--motions", help="tools/yuya_motions.py's yuya_motions.json (the release motions' rates)")
    ap.add_argument("--table", help="write the footprints' hits here")
    a = ap.parse_args()
    for tag, name in build(a.base, a.out, a.scale, a.asbr, a.motions):
        f = acmd.ACMDFile.load(os.path.join(a.out, "weapon", "tico", "game.bin") if tag == "tico game" else
                               os.path.join(a.out, "body", tag + ".bin"))
        print("%s %s: %d commands" % (tag, name, len(f.scripts[acmd.crc(name)])))
    if a.table and a.asbr and a.motions:
        _f, rows = foot_scripts(a.asbr, a.motions)
        with open(a.table, "w") as fh:
            fh.write("Yuya's Stand-off footprints (Highway Star's carrier scripts; tools/yuya_specials_acmd.py)\n")
            for r in rows:
                fh.write("%-10s %-9s %-7s dmg %-4g angle %-3d kbg %-3d fkb %-2d bkb %-3d r %g%s  %s\n" % (
                    r['script'], r['angle'], r['frames'], r['dmg'], r['deg'], r['kbg'], r['fkb'], r['bkb'], r['size'],
                    ' capsule' if r['capsule'] else '', r['prm']))


if __name__ == "__main__":
    main()
