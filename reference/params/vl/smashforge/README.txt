Smash Forge labels for Yuya Fungami / Highway Star
==================================================

param_labels\fighter_param_vl_yuya.ini   his vl file (data\param\fighter\fighter_param_vl_yuya.bin)
param_labels\fighter_param_yuya.ini      his row (entry 74) of data\param\fighter\fighter_param.bin

Install: copy the two .ini files into the "param_labels" folder next to Smash Forge.exe (the folder that already
holds fighter_param.ini and fighter_param_vl_xxx.ini). Don't replace or rename Forge's own files. Then close and
reopen the param file (Forge reads the labels when it opens a param file), or restart Forge.

How Forge uses them (PARAMEditor.cs, IniLabels.GetLabels):
- fighter_param_vl_yuya.ini is used for a file named fighter_param_vl_yuya.bin (exact file name). Forge's
  fighter_param_vl_xxx.ini (name=fighter_param_vl_*) loads too; where both name the same thing, the file Forge
  lists first wins (normally xxx, alphabetically): its group names for groups 1, 4, 5, 7-10 and 13-16 ("Neutral
  Special Params" for group 13: that is Yuya's Stand-on stats) and its value names for groups 1, 4, 5, 7-10.
  Every other group, entry and value name comes from this file.
- fighter_param_yuya.ini has name=^fighter_param$, so it loads with Forge's fighter_param.ini for fighter_param.bin.
  Every label in it is for entry 74 (Yuya's row); no other fighter's row changes. Forge's own value names win
  for the values fighter_param.ini names; hover a value for its tooltip.

Reading the names:
  "Stand on: ..."   a Stand-on stat (group 13): Yuya uses it while his Stand is on; -1 = his Stand-off value
  "HS: ..."         read for Highway Star from this file
  "Stand off: ..."  used by a Stand-off special
  "unused: ..."     nothing reads this file's copy for Yuya. "(Rosalina file)": the game reads Rosalina's
                    fighter_param_vl_rosetta.bin for it (Highway Star's hurtbox, the Power Star, ...)
  "? ..."           read by the game, but what it changes for Yuya is not known
Each name ends with the value's path in the sheet (m18.6 = vl member m18, field 6).
Groups 13-16 have 4 entries, the custom slots 0-3 (slot 0 unless a custom special is picked): give the Stand-on
stats (group 13) the same value in all four.
Forge numbers the value types as SALT does (5 = int32), so a u32 value shows signed (0xFFFFFFFF as -1).

The Stand and Highway Star values the MSC used to hard-code (README "Editing Yuya / Highway Star's params"):
  group 13 field 15 and group 16 fields 5, 6, 8-17 (Yuya's toggle, up special travel, charge, side stomps,
  drain, gray health: give all 4 entries the same value), group 17 (Highway Star's offsets from Yuya, travel
  speeds, up special ledge box, smash shake, the Stand-off neutral / down special footprints). The game reads
  them at the match's start: edit, save, start a new match. Units are in each value's tooltip.

Forge hides some values: group 16 shows 18 values an entry and leaves out the last 3 (the category 4 value and
the crawl speeds: unknown / unused); group 23 is cut into entries of 10 values (the labels follow that cut) and its last
2 values are not shown. Group 17's values 55-59 and group 18's values 10-21 are the members after those groups.

Full descriptions, evidence and the values that are not in a param file (Highway Star's scripts, the MSC
constants): Yuya_and_Highway_Star_labels.xlsx / reference/params/vl/Yuya_and_Highway_Star.csv.
