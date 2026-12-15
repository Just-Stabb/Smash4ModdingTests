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
  Windows (game frames; yuya.c yy_rush_s_end / yy_rush_lw_end and a frame of slack): side 18 - 47, down 27 - 56.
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

Every changed script is printed; tools/yuya_specials_acmd_test.py checks them and their Sm4shCommand round trip.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402

VAR_30 = 0x0F00031E                     # Yuya's VAR_30 (VAR_24 + 6): Highway Star's SLOTn_SHARED_6
SIDE = (18, 47)                         # FRAME(n) blocks, n in range: yuya.c's window 18 - 44.29 and one frame on
DOWN = (27, 56)                         # 26.5 - 53.19
PAUSE, KEEP = 30, 4                     # World_Stop(Frames, Keep): ASBR's 30-frame start pause, his effects playing
FLASH, FLASH_BONE = 0x1000010, 0xC      # the common smash flash on his spine (joint 12)
GRAB_ON, GRAB_OFF = 28, 30
GRAB_R = 4.64                           # (40 x 50 x 50) ** (1/3) x 0.1
GRAB_Y = round(1.0 + 10.69 - 1.5, 2)    # 10.19
GRAB_Z = round(13.0 - 0.88 + 6.5, 2)    # 18.62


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
           C("Grab_Collision2", 0, 0, round(GRAB_R * scale, 2), 0.0, GRAB_Y, GRAB_Z, 0x3F, 3, 0),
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


def build(base, out, scale):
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
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="tools/yuya_acmd.py's script/animcmd folder")
    ap.add_argument("--out", required=True, help="a new folder: the animcmd with the specials")
    ap.add_argument("--scale", type=float, default=1.0, help="the radius scale yuya_acmd.py --scale used (1.15)")
    a = ap.parse_args()
    for tag, name in build(a.base, a.out, a.scale):
        f = acmd.ACMDFile.load(os.path.join(a.out, "body", tag + ".bin"))
        print("%s %s: %d commands" % (tag, name, len(f.scripts[acmd.crc(name)])))


if __name__ == "__main__":
    main()
