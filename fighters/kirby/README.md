# Kirby

Kirby's MSC is `kirby.c` (`python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/kirby/kirby.c -o
kirby.mscsb`); how it works and every change: `specials.md`. Copy traits: `docs/character-traits.md` and
`kirby_copy_trait()`.

## kirby_copies_v1 (first called kirby_copy_incineroar_gigamac_v1)

Installs over Incineroar v3 and GigaMac v28.5 (the executable is Incineroar v3's 4edb0479 with
`tools/kirby_copy_more_cave.py`). `specials.md` "Added: Incineroar / Giga Mac Flash Fist / Lucario Spirit Bomb copies".

| Copy | What it does | Trait |
| --- | --- | --- |
| Incineroar (`0x43`) | Ultimate's Kirby Darkest Lariat in Bowser's copy status; his hat, voice, sounds, effects | Juggernaut |
| Giga Mac (`0x49`) | Giga Mac's Flash Fist (v18+, with v21's beam and v22's slash); KO punch kept; Little Mac's hat | Juggernaut |
| Lucario (`0x1E`) | Spirit Bomb as Lucario v1.4 (the ball is Lucario's auraball v1.5) | Normal |
| Cementoss (`0x48`) | no cooldown (5 shots a magazine, refilled after every throw) | Shooter |
| Wario (`0x16`) | trait only | Juggernaut (was Normal) |

### Where the values come from

- **Incineroar:** Ultimate's lua2cpp dump of `fighter/gaogaen` (`game_specialn` / `game_specialairn`, its `KIND ==
  KIRBY` branches: the hitboxes, frames, invincibility), its `param_special_n` (the drift), the motion_list cancel
  frame 85 (Incineroar's: Kirby's copy motion_list was not available), Ultimate's Kirby copy effect / sound /
  expression scripts (`kirby copy/GaogaenSpecialN`, `GaogaenSpecialAirN`: effects, sounds, rumble), Ultimate's
  `vc_kirby_copy_gaogaen` and `se_gaogaen` banks (the sounds), the port's own effect bank and per-costume colours
  (`fighters/gaogaen/gaogaen_effects.json`, v3).
- **Giga Mac:** his own MSC (`fighters/gigamac/gigamac.c` `gm_ns_*`) and effect builder
  (`tools/gigamac_neutral_special.py`): every number of the Flash Fist; Kirby's fist height from Kirby's motion
  (RHandN 3.6 - 4.3 above bone 0).
- **Lucario:** Lucario v1.4's MSC (`fighters/lucario/lucario.c` `sb_*`) and auraball (`weapons/auraball.c`).

### Approximated / left out

- Incineroar: the lariat's animation is Incineroar's own motion retargeted onto Kirby (Ultimate's Kirby copy motion
  and hat were not available); the hat is made from his Smash 4 model's head top; his shoulders' intangibility
  (frames 8 - 57) is left out (Kirby's hurtboxes have no shoulders); the per-costume tint is v3's design choice
  (Ultimate's Kirby script sets no colour; `gaok_tint()` 0 gives that). Bowser's and Incineroar's Kirby-copy banks
  share bank id 2088 (as before this package): a Bowser and an Incineroar in one match load two banks of that id.
- Giga Mac: Kirby's line has Clang 0 (Giga Mac's body boxes and clank win are his executable cave, kind `0x49` only);
  no shield stun / slide; no hit burst sound (Little Mac's se bank); the arm outline is reduced to a fist glow.
- Lucario: Kirby's own Aura Sphere animations retimed (not Lucario's XV2 motions); no Aura Charges (native aura).

### Files

`fighter/kirby/script/msc/kirby.mscsb`; `fighter/kirby/model/gaogaencap/c00 - c07`
(`tools/kirby_gao_copy_hat.py`); `fighter/kirby/motion/gaogaenbody/{main,kirbypt1,kirbypt2}.pac`
(`tools/kirby_gao_copy_motions.py`); `fighter/gaogaen/sound/snd_se_vc_Kirby_copy_Gaogaen.nus3bank` and
`sound/config/soundlabeltable.bin` (`tools/kirby_gao_copy_sound.py`, over Incineroar v2's table);
`fighter/lucario/script/msc/auraball/auraball.mscsb` (`fighters/lucario/weapons/auraball.c` v1.5); `code/cross_f.rpx`.

### Tests

`tools/kirby_copies_msc_test.py`, `tools/kirby_copy_more_test.py`, `tools/kirby_newcopy_test.py`,
`tools/kirby_cem_copy_msc_test.py`, `tools/lucario_spiritbomb_test.py`, `tools/lucario_msc_test.py`,
`tools/msc_stack_check.py`; `tools/port_check.py` for gaogaen, gigamac, cementoss (and `--results` lucario / kirby)
with the package last: no error it adds.
